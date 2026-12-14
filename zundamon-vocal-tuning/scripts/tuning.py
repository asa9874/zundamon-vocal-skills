"""Apply bounded musical gestures to voiced vowel frames before decoding."""

from collections import defaultdict
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Profile:
    articulation: str
    attack: float  # cents, early vowel
    tail: float    # cents, phrase-end vowel
    vibrato: float
    hz: float
    swell: float   # dB, accented beat or sustained crest
    fade: float    # dB, phrase-end release
    merge: float   # signed share of preceding interval


PROFILES = {
    'Natural': Profile('balance', -10, -9, 9, 5.4, 0.8, 0.9, 0.04),
    'Kawaii': Profile('bounce', 26, 13, 10, 6.1, 2.7, 2.5, 0.02),
    'Lazy': Profile('droop', -27, -44, 7, 4.4, 1.2, 3.3, 0.06),
    'Cozy': Profile('legato', -13, -12, 11, 4.8, 1.1, 2.5, 0.08),
    'Happy': Profile('lift', 17, 19, 11, 5.7, 2.5, 1.7, 0.03),
    'Energetic': Profile('pulse', 24, -15, 13, 6.2, 3.7, 2.1, 0.01),
    'Emotional': Profile('bloom', -32, -19, 22, 5.5, 3.2, 3.0, 0.08),
    'Sad': Profile('fall', -23, -37, 15, 4.9, 1.7, 4.3, 0.06),
    'Ballad': Profile('legato', -26, -11, 23, 5.1, 2.2, 3.3, 0.12),
    'Dreamy': Profile('float', -14, 20, 16, 4.3, 2.3, 3.2, 0.07),
    'Dramatic': Profile('bloom', -38, -23, 28, 5.6, 4.5, 2.7, 0.07),
    'Playful': Profile('flip', 31, -37, 8, 6.0, 3.1, 2.9, 0.04),
    'Anime Pop': Profile('lift', -25, 10, 21, 5.8, 3.4, 2.0, 0.06),
    'Denpa': Profile('pulse', 33, 18, 13, 6.5, 4.1, 2.7, 0.01),
    'Vocaloid': Profile('lock', -17, -4, 19, 6.2, 2.6, 0.9, 0.01),
}

VOWELS = {'a', 'i', 'u', 'e', 'o'}


def hz(midi):
    return 440.0 * 2.0 ** ((midi - 69) / 12)


def db_gain(db):
    return 10.0 ** (db / 20)


def smoothstep(values):
    clipped = np.clip(values, 0, 1)
    return clipped * clipped * (3 - 2 * clipped)


def lobe(x, position, width):
    return np.exp(-0.5 * ((x - position) / width) ** 2)


def phoneme_spans(query):
    begin = 0
    for part in query['phonemes']:
        end = begin + part['frame_length']
        yield part, begin, end
        begin = end
    if begin != len(query['f0']) or begin != len(query['volume']):
        raise ValueError('Engine returned inconsistent frame counts')


def phrases(score, rate):
    groups = []
    phrase = []
    frame = 0
    for note in score['notes']:
        if note['key'] is None:
            if phrase:
                groups.append(phrase)
                phrase = []
        else:
            phrase.append((note, frame / rate))
        frame += note['frame_length']
    if phrase:
        groups.append(phrase)
    return groups


def phrase_focus(phrase, rate):
    """Choose one stressed note by register, sustain and position in the line."""
    return max(range(len(phrase)), key=lambda i: (
        phrase[i][0]['key'] + 4 * min(.65, phrase[i][0]['frame_length'] / rate)
        + .8 * i / max(1, len(phrase) - 1)
    ))


def human_timing(score, document, rate, strength):
    """Move internal boundaries while preserving phrase and rest positions."""
    if not strength or any(note.get('preserve') for note in document['notes']):
        return score, []
    performed = {note['id']: dict(note) for note in score['notes']}
    movements = []
    for phrase in phrases(score, rate):
        focus = phrase_focus(phrase, rate)
        for i in range(1, len(phrase)):
            before, after = phrase[i - 1][0], phrase[i][0]
            rise = after['key'] - before['key']
            if i == len(phrase) - 1 and after['frame_length'] / rate >= .42:
                seconds = -.042  # open the cadence vowel slightly early
            elif i - 1 == focus:
                seconds = .046
            elif i == focus and rise >= 2:
                seconds = .024
            else:
                seconds = -.023 if rise >= 1 else .014
            short = min(before['frame_length'], after['frame_length'])
            bound = min(round(.044 * rate), int(short * .13))
            frames = int(np.clip(round(seconds * strength * rate), -bound, bound))
            if not frames:
                continue
            performed[before['id']]['frame_length'] += frames
            performed[after['id']]['frame_length'] -= frames
            movements.append({'before_note': after['id'], 'frames': frames,
                              'milliseconds': round(1000 * frames / rate, 2)})
    return {**score, 'notes': list(performed.values())}, movements


def expressive_vowel(x, time, leap, index, focus, last, length, vowel, profile):
    """Shape a connected vowel, a phrase crest and a late voiced release."""
    first = index == 0
    accent = index == focus
    distance = index - focus
    centered = (length - 1) / max(1, length)
    entry = .11 if time[-1] > .4 else .18
    turn = -52 if first else float(np.clip(-leap * 25, -95, 80))
    pitch = turn * lobe(x, entry, .11 if accent else .13)
    if accent:
        pitch += (21 if leap >= 0 else -14) * lobe(x, .31, .16)
    if last:
        pitch -= 55 * smoothstep((x - .68) / .26)

    # Follow one breath arc through the line. Hold back the intervening short notes.
    emphasis = 3.6 if accent else -1.8 + 1.7 * np.exp(-abs(distance) * .7)
    crest = .46 if accent else .35
    volume = emphasis * lobe(x, crest, .31)
    if first and not accent:
        volume -= 1.1 * lobe(x, .18, .19)
    if last:
        volume -= (3.6 + centered) * smoothstep((x - .56) / .37)

    vibrato_used = (last or accent) and time[-1] >= .49
    if vibrato_used:
        start = max(.26, time[-1] * (.50 if last else .56))
        phase_time = np.maximum(time - start, 0)
        depth = (28 + .30 * profile.vibrato) * (.83 if vowel in {'i', 'u'} else 1)
        envelope = smoothstep(phase_time / .16) * (1 - smoothstep((x - .93) / .07))
        phase = 2 * np.pi * ((profile.hz - .22) * phase_time + .37 * phase_time ** 2)
        pitch += depth * envelope * np.sin(phase)
    return pitch, volume, vibrato_used


def gestures(kind, features, x):
    """Choose gesture placement and shape according to musical role."""
    first, last, leap, peak, on_beat, ordinal, progress = features
    picked = on_beat or first or peak
    if kind == 'bounce':
        return (1 if picked else 0.40) * lobe(x, .20, .13), lobe(x, .23, .19)
    if kind == 'droop':
        return lobe(x, .53, .27), -lobe(x, .4, .32) * (1 - .5 * peak)
    if kind == 'legato':
        return (0.9 if first or leap else .36) * lobe(x, .27, .20), np.sin(np.pi * x) * (.4 + .6 * peak)
    if kind == 'lift':
        return (1 if peak or leap > 0 else .35) * lobe(x, .24, .15), lobe(x, .46, .33) * (.55 + .45 * peak)
    if kind == 'pulse':
        accent = 1 if picked else .24
        return accent * lobe(x, .15, .14), accent * lobe(x, .21, .22) - .3 * smoothstep((x - .65) / .25)
    if kind == 'bloom':
        return (1 if peak or first or leap >= 3 else .25) * lobe(x, .24, .18), lobe(x, .64, .25) * (.3 + .7 * peak)
    if kind == 'fall':
        return (0.85 if leap < 0 or last else .36) * lobe(x, .59, .27), lobe(x, .36, .25) - .6 * progress
    if kind == 'float':
        return (0.6 * np.sin(2 * np.pi * x - ordinal * .65) + .4 * lobe(x, .45, .27)), lobe(x, .64, .31)
    if kind == 'flip':
        return (1 if ordinal % 2 == 0 else -.74) * lobe(x, .24, .18), (1 if ordinal % 2 == 0 else -.4) * lobe(x, .32, .25)
    if kind == 'lock':
        return .65 * lobe(x, .17, .10), (.9 if picked else .38) * lobe(x, .31, .24)
    return (.73 if picked else .3) * lobe(x, .26, .16), (.8 if peak else .4) * np.sin(np.pi * x)


def tune(score, document, query, rate, name, strength, *, pilot=False, human=False):
    profile = PROFILES[name]
    f0 = np.asarray(query['f0'], dtype=float)
    volume = np.asarray(query['volume'], dtype=float)
    if not np.all(np.isfinite(f0) & (f0 >= 0)) or not np.all(np.isfinite(volume)):
        raise ValueError('Engine produced invalid pitch or volume')
    spans = defaultdict(list)
    for part, begin, end in phoneme_spans(query):
        if part['phoneme'] in VOWELS and part.get('note_id') is not None:
            spans[part['note_id']].append((part['phoneme'], begin, end))
    if not spans:
        raise ValueError('Engine returned no note-linked vowels for tuning')
    pitch_change = np.zeros_like(f0)
    gain_db = np.zeros_like(volume)
    eligible = np.zeros_like(f0)
    center_notes = []
    edited_notes = []
    vibrato_notes = set()
    focus_notes = []
    for phrase in phrases(score, rate):
        peak_key = max(n['key'] for n, _ in phrase)
        focus = phrase_focus(phrase, rate) if human else None
        if human:
            focus_notes.append(phrase[focus][0]['id'])
        for index, (note, onset) in enumerate(phrase):
            mapping = document['notes'][int(note['id'])]
            if mapping.get('preserve', False):
                continue
            first, last = index == 0, index == len(phrase) - 1
            leap = 0 if first else note['key'] - phrase[index - 1][0]['key']
            peak = note['key'] == peak_key
            beat = (onset - score['notes'][0]['frame_length'] / rate) * document['tempo'] / 60
            on_beat = abs(beat - round(beat)) < .055
            features = (first, last, leap, peak, on_beat, index, index / max(1, len(phrase) - 1))
            target = hz(note['key'])
            note_changed = False
            for phoneme, start, stop in spans[note['id']]:
                frames = stop - start
                if frames < 7:
                    continue
                time = np.arange(frames) / rate
                x = np.linspace(0, 1, frames)
                base = f0[start:stop]
                body = (x >= .35) & (x <= .72) & (base > 0)
                if np.count_nonzero(body) < 3:
                    continue
                error = 1200 * np.log2(np.median(base[body]) / target)
                center_notes.append({'id': note['id'], 'phoneme': phoneme, 'target_hz': round(target, 3),
                                     'engine_center_cents': round(float(error), 2)})
                if abs(error) > 120:
                    continue
                attack, energy = gestures(profile.articulation, features, x)
                cents = profile.attack * attack
                if leap and abs(leap) <= 7:
                    cents -= leap * 100 * profile.merge * lobe(x, .15, .13)
                release = smoothstep((x - .63) / .24)
                if last:
                    cents += profile.tail * release
                if human:
                    pitch, power, vibrato_used = expressive_vowel(x, time, leap, index, focus, last,
                                                                  len(phrase), phoneme, profile)
                    cents = .62 * cents + pitch
                    if vibrato_used and strength:
                        vibrato_notes.add(note['id'])
                if not pilot:
                    # Keep the note body near its guide while allowing entry and exit gestures.
                    body_bias = float(np.median(cents[body]))
                    cents -= .86 * body_bias * lobe(x, .53, .19)
                if pilot or abs(error) > 12 or profile.articulation == 'lock':
                    correction = -np.clip(error, -48 if pilot else -25, 48 if pilot else 25)
                    cents += (.8 if pilot or profile.articulation == 'lock' else .40) * correction * lobe(x, .50, .23)
                if profile.articulation == 'lock':
                    residual = 1200 * np.log2(np.maximum(base, 1e-9) / target) - error
                    cents -= .18 * np.clip(residual, -30, 30) * lobe(x, .53, .21)
                if pilot or (not human and time[-1] >= .42 and (last or peak or profile.articulation == 'float')):
                    start_vib = .07 if pilot else max(.20, time[-1] * (.46 if last else .55))
                    vib = smoothstep((time - start_vib) / .12) * (1 - smoothstep((x - .87) / .13))
                    cents += profile.vibrato * vib * np.sin(2 * np.pi * profile.hz * (time - start_vib))
                db = profile.swell * energy - (profile.fade if last else profile.fade * .24) * release
                if profile.articulation in {'bloom', 'legato', 'float', 'lift'}:
                    db += .65 * features[-1] * np.sin(np.pi * x)
                if human:
                    db = .70 * db + power
                # Protect narrow and unvoiced intervals. A shorter edge keeps fast attacks usable.
                edge = .012 if pilot else min(.035, time[-1] * .25)
                mask = smoothstep(time / edge) * smoothstep((time[-1] - time) / edge)
                mask *= base > 0
                if not pilot:
                    # The teacher can predict F0 even through silence. Protect decaying tails.
                    voice_energy = volume[start:stop]
                    reference_energy = max(.001, float(np.median(voice_energy[body])))
                    mask *= smoothstep((voice_energy / reference_energy - .18) / .22)
                sensitive = .80 if phoneme in {'i', 'u'} and not pilot else 1.0
                amount = strength * sensitive * (1.75 if pilot else 1.0)
                pitch_limit, gain_limit = (105, 7) if human else ((115, 7) if pilot else (65, 4.5))
                pitch_change[start:stop] = mask * np.clip(amount * cents, -pitch_limit, pitch_limit)
                gain_db[start:stop] = mask * np.clip(amount * db, -gain_limit, gain_limit)
                eligible[start:stop] = mask * min(1, abs(strength))
                note_changed |= bool(np.any(mask > 0) and strength > 0)
            if note_changed:
                edited_notes.append(note['id'])
    changes = {'edited_notes': edited_notes, 'centers': center_notes, 'profile': name,
               'articulation': profile.articulation, 'strength': strength,
               'max_cents': float(np.max(np.abs(pitch_change))),
               'max_envelope_db': float(np.max(np.abs(gain_db)))}
    if human:
        changes.update({'phrase_focus_notes': focus_notes, 'late_vibrato_notes': sorted(vibrato_notes, key=int)})
    return f0 * np.exp2(pitch_change / 1200), gain_db, eligible, changes


def tuned_query(query, f0, db, eligibility, predicted_volume=None):
    volume = np.asarray(query['volume'], dtype=float)
    multiplier = db_gain(db)
    if predicted_volume is not None:
        predicted = np.asarray(predicted_volume, dtype=float)
        if predicted.shape != volume.shape or not np.all(np.isfinite(predicted)):
            raise ValueError('Engine returned invalid recomputed volume')
        ratio = np.divide(predicted, volume, out=np.ones_like(volume), where=volume > .001)
        multiplier *= 1.0 + .35 * eligibility * (np.clip(ratio, .77, 1.29) - 1.0)
    return {**query, 'f0': f0.tolist(), 'volume': (volume * multiplier).tolist()}
