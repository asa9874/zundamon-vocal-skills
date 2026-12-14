"""Score-aware backing vocals and musical effects returns."""

from bisect import bisect_right
from itertools import product
import math

import numpy as np
from scipy.signal import fftconvolve

from context import frame_level, gain, rms
from dsp import filtered, follow, frame_curve, smoothstep


RATE = 48000
VOICE_RANGE = range(57, 77)


def note_spans(notes):
    position = 0.
    for note in notes:
        end = position + note['beats']
        yield position, end, note
        position = end


def chord_map(score):
    beats, tones = [], []
    for event in score.get('chords', []):
        beat = float(event['beat'])
        classes = event['tones']
        if (not math.isfinite(beat) or beat < 0 or (beats and beat <= beats[-1])
                or len(set(classes)) < 2 or any(type(pc) is not int or not 0 <= pc < 12 for pc in classes)):
            raise ValueError('Chords need increasing beats and distinct MIDI pitch classes 0–11')
        beats.append(beat)
        tones.append(set(classes))
    if not beats or beats[0] != 0:
        raise ValueError('Harmony requires a chord timeline starting at beat 0')
    return beats, tones


def candidates(lead, tones, sides):
    pitches = [
        [key for key in VOICE_RANGE if 3 <= (key - lead) * side <= 10
         and key % 12 in tones and key % 12 != lead % 12]
        for side in sides
    ]
    options = [
        combo for combo in product(*(part + [None] for part in pitches))
        if len({key % 12 for key in combo if key is not None}) == sum(key is not None for key in combo)
    ]
    voices = max(sum(key is not None for key in option) for option in options)
    return [option for option in options if sum(key is not None for key in option) == voices]


def voicing_cost(lead, voicing):
    notes = [key for key in voicing if key is not None]
    return sum(.34 * abs(abs(key - lead) - 4) for key in notes)


def movement(previous, current):
    steps = [abs(a - b) for a, b in zip(previous, current, strict=True)
             if a is not None and b is not None]
    return sum(.30 * step + .65 * max(0, step - 2) for step in steps)


def harmony_parts(score, stack, side):
    boundaries, chords = chord_map(score)
    sides = (-1, 1) if stack else (side,)
    empty = (None,) * len(sides)
    last_cost = {empty: 0.}
    history = []
    enter = float(score.get('harmony_start_beat', 0))
    if not math.isfinite(enter) or enter < 0:
        raise ValueError('harmony_start_beat must be non-negative')
    for start, end, note in note_spans(score['notes']):
        pitch = note['midi']
        if pitch is None or start < enter - 1e-8:
            options = [empty]
        else:
            first = bisect_right(boundaries, start + 1e-8) - 1
            last = bisect_right(boundaries, end - 1e-8)
            tones = set.intersection(*chords[first:last])
            options = candidates(pitch, tones, sides)
        costs, parents = {}, {}
        for voicing in options:
            previous = min(last_cost, key=lambda state: last_cost[state] + movement(state, voicing))
            parents[voicing] = previous
            costs[voicing] = last_cost[previous] + movement(previous, voicing) + voicing_cost(pitch, voicing)
        history.append(parents)
        last_cost = costs
    state = min(last_cost, key=last_cost.get)
    selected = []
    for parents in reversed(history):
        selected.append(state)
        state = parents[state]
    tracks = zip(*reversed(selected), strict=True)
    parts = {}
    for label, pitches in zip(('lower' if side < 0 else 'upper' for side in sides), tracks, strict=True):
        notes = [{**note, 'midi': pitch, 'kana': note['kana'] if pitch is not None else ''}
                 for note, pitch in zip(score['notes'], pitches, strict=True)]
        if any(note['midi'] is not None for note in notes):
            parts[label] = notes
    if not parts or (stack and len(parts) < 2):
        raise ValueError('No usable harmony in the target range. Check the lead register and chord tones.')
    return parts


def answer_part(score):
    notes = score.get('response_notes', [])
    active = [(start, end) for start, end, note in note_spans(score['notes']) if note['midi'] is not None]
    responses = [(start, end) for start, end, note in note_spans(notes) if note['midi'] is not None]
    if not responses:
        raise ValueError('Call and response needs at least one response note')
    if any(start < lead_end + .08 and end > lead_start - .08
           for start, end in responses for lead_start, lead_end in active):
        raise ValueError('Place response notes in lead rests with at least .08 beats of clearance')
    return notes


def vocal_stem(samples, lead, level_db, pan, delay_ms=0):
    samples = filtered(samples, RATE, (150, 5700), 'bandpass')
    voiced = np.abs(samples) > np.max(np.abs(samples)) * .075
    lead_voiced = np.abs(lead) > np.max(np.abs(lead)) * .075
    if not np.any(voiced) or not np.any(lead_voiced):
        raise ValueError('Both vocal parts need voiced audio')
    level = rms(lead[lead_voiced]) / max(rms(samples[voiced]), 1e-8)
    angle = (pan + 1.) * np.pi / 4
    audio = samples[:, None] * np.array([np.cos(angle), np.sin(angle)]) * (np.sqrt(2) * level * gain(level_db))
    return np.pad(audio, ((round(delay_ms / 1000 * RATE), 0), (0, 0)))


def duck(field, lead, depth, release):
    control = frame_level(np.pad(lead, (0, len(field) - len(lead))), RATE, .026)
    threshold = np.percentile(frame_level(lead, RATE), 82) - 22
    request = depth * smoothstep((control - threshold) / 19.)
    request = np.r_[request[2:], 0., 0.]
    attenuation = follow(request, 12., release)
    return field * gain(-frame_curve(attenuation, RATE, len(field)))[:, None]


def delay_throw(lead, score):
    beat_time = 60 / score['tempo']
    intro = score.get('leading_seconds', .24)
    spans = score.get('send_beats')
    if spans is None:
        notes = list(note_spans(score['notes']))
        spans = [[max(start, end - .68), end] for index, (start, end, note) in enumerate(notes)
                 if note['midi'] is not None and (index == len(notes) - 1 or
                    (notes[index + 1][2]['midi'] is None and notes[index + 1][2]['beats'] >= .36))]
    feed = np.zeros_like(lead)
    for start, end in spans:
        if not 0 <= start < end:
            raise ValueError('send_beats requires positive ranges on the score timeline')
        left, right = (round((intro + t * beat_time) * RATE) for t in (start, end))
        if right > len(lead) or right - left < .04 * RATE:
            raise ValueError('Send windows must fit within the dry vocal and be at least 40 ms')
        ramp = max(1, min((right - left) // 2, round(.018 * RATE)))
        mask = np.ones(right - left)
        mask[:ramp] = smoothstep(np.linspace(0., 1., ramp))
        mask[-ramp:] = mask[:ramp][::-1]
        feed[left:right] = lead[left:right] * mask
    if not np.any(feed):
        raise ValueError('No voiced audio at the throw positions')
    lag = round(.75 * beat_time * RATE)
    field = np.zeros((len(lead) + 3 * lag, 2))
    for number, balance in enumerate(((.76, .96), (.87, .57), (.47, .73)), 1):
        tap = filtered(feed, RATE, (210, 6000 - 900 * number), 'bandpass')
        field[number * lag:number * lag + len(lead)] += tap[:, None] * balance * (.81 * .59 ** (number - 1))
    return duck(field, lead, 12., 83.), {'send_beats': spans, 'first_repeat_ms': round(lag / RATE * 1000, 2)}


def plate_return(lead):
    pre_delay = .056
    decay = 1.65
    t = np.arange(round(decay * 1.06 * RATE)) / RATE
    diffuse = smoothstep(t / .014)
    rng = np.random.default_rng(2247)
    feed = filtered(lead, RATE, (185, 6800), 'bandpass')
    paths = []
    for _ in range(2):
        low = filtered(rng.standard_normal(len(t)), RATE, (280, 2550), 'bandpass')
        high = filtered(rng.standard_normal(len(t)), RATE, (2550, 5700), 'bandpass')
        ir = diffuse * (low * np.exp(-6.91 * t / decay) + .43 * high * np.exp(-6.91 * t / 1.05))
        ir /= np.linalg.norm(ir)
        paths.append(fftconvolve(feed, np.pad(ir, (round(pre_delay * RATE), 0))) * .48)
    return duck(np.column_stack(paths), lead, 9., 116.), {'predelay_ms': 56, 'design_rt60_seconds': decay}
