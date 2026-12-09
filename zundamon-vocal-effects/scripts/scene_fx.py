"""Voice treatments that place the source in a scene or transmission path."""

import numpy as np

from effects import RATE, Wet, radio, reverse_swell, room, shift_pitch
from context import frame_level, gain, rms, sections
from dsp import filtered, smoothstep


def audible_phrases(audio):
    _, spans = sections(frame_level(np.mean(audio, axis=1), RATE), RATE, len(audio))
    return spans


def slap(audio, delay_ms, left, right):
    before = round(RATE * delay_ms / 1000)
    out = np.zeros((len(audio) + before, 2))
    out[:len(audio)] = audio
    out[before:] += np.mean(audio, axis=1)[:, None] * [left, right]
    return out


def walkie(audio, bpm, static, tone_hz):
    vocal = radio(audio, bpm, 510, 2800, 15).audio
    size = len(vocal) + round(.19 * RATE)
    noise = np.random.default_rng(1405).standard_normal(size)
    noise = filtered(noise, RATE, (690, 3100), 'bandpass')
    noise /= max(rms(noise), .01)
    centered = np.zeros(size)
    centered[:len(vocal)] = np.mean(vocal, axis=1)
    strength = max(.004, rms(centered))
    for start, stop in audible_phrases(audio):
        left = max(0, start - round(.077 * RATE))
        right = min(size, stop + round(.139 * RATE))
        clock = np.arange(right - left) / RATE
        edge = smoothstep(clock / .012) * smoothstep((clock[-1] - clock) / .020)
        centered[left:right] += noise[left:right] * edge * static * strength
        for cue, frequency, length in ((left, tone_hz * 1.18, .037), (stop + round(.023 * RATE), tone_hz, .072)):
            length = min(round(length * RATE), size - cue)
            if length < 4:
                continue
            t = np.arange(length) / RATE
            contour = smoothstep(t / .004) * np.exp(-t / .026) * smoothstep((t[-1] - t) / .008)
            burst = np.sin(2 * np.pi * frequency * t) + .31 * noise[cue:cue + length]
            centered[cue:cue + length] += .95 * strength * contour * burst
    return Wet(np.repeat(centered[:, None], 2, axis=1))


def pa_speaker(audio, bpm, echo_ms, distance):
    horn = radio(audio, bpm, 490, 3700, 17).audio
    first = slap(horn, echo_ms, .39, .14)
    second = slap(first, echo_ms * 1.74, .11, .33)
    space = room(horn, .66, 26)
    length = max(len(second), len(space))
    result = np.zeros((length, 2))
    result[:len(second)] += second * (1 - .48 * distance)
    result[:len(space)] += space * (.23 + .44 * distance)
    return Wet(result)


def behind_door(audio, bpm, cutoff, leak):
    blocked = filtered(audio, RATE, cutoff, 'lowpass', order=3)
    clarity = filtered(audio, RATE, (1050, 2800), 'bandpass')
    return Wet(slap(blocked + leak * clarity, 39, .15, .23))


def underwater(audio, bpm, cutoff, wobble):
    mellow = filtered(audio, RATE, cutoff * .72, 'lowpass', order=3)
    open_ = filtered(audio, RATE, cutoff * 1.58, 'lowpass', order=3)
    clock = np.arange(len(audio)) / RATE
    field = np.zeros_like(audio)
    for side, phase in enumerate((0., 1.45)):
        blend = .5 + .5 * np.sin(2 * np.pi * wobble * clock + phase)
        colored = mellow[:, side] * (1 - blend) + open_[:, side] * blend
        cursor = (clock - .021 - .008 * np.sin(2 * np.pi * wobble * 1.7 * clock + phase)) * RATE
        field[:, side] = np.interp(cursor, np.arange(len(audio)), colored, left=0.)
    return Wet(slap(field, 87, .14, .22))


def helmet(audio, bpm, cavity_ms, strength):
    center = filtered(audio, RATE, (185, 5050), 'bandpass')
    shifted = center
    for index, factor in enumerate((1, 2.52, 4.17)):
        scale = (.44 - .085 * index) * strength
        shifted = slap(shifted, cavity_ms * factor, scale, scale * (-.81 if index == 1 else .72))
    return Wet(shifted)


def whisper(audio, bpm, bands, air):
    """Follow band envelopes with unpitched noise instead of a harmonic carrier."""
    source = np.mean(audio, axis=1)
    noise = np.random.default_rng(941).standard_normal(len(source))
    edges = np.geomspace(235, 10100, int(bands) + 1)
    out = np.zeros(len(source))
    for low, high in zip(edges[:-1], edges[1:], strict=True):
        tone = filtered(source, RATE, (low, high), 'bandpass')
        noisy = filtered(noise, RATE, (low, high), 'bandpass')
        contour = np.sqrt(np.maximum(0., filtered(tone ** 2, RATE, 65, 'lowpass')))
        color = (min(high, 6800) / 2400) ** air
        out += color * contour * noisy / max(.008, rms(noisy))
    out *= min(3., rms(source) / max(rms(out), 1e-8))
    return Wet(np.repeat(out[:, None], 2, axis=1))


def ghost(audio, bpm, semitones, decay):
    pale = shift_pitch(audio, 2 ** (semitones / 12), 'preserved')
    pale = filtered(pale, RATE, (360, 5200), 'bandpass')
    reversed_tail = reverse_swell(pale, bpm, decay)
    floating = reversed_tail.audio * .78
    trigger = reversed_tail.lead_in
    floating[trigger:trigger + len(pale)] += pale * [.53, .66]
    return Wet(floating, trigger)


def announcer(audio, bpm, drive, semitones):
    delivered = shift_pitch(audio, 2 ** (semitones / 12), 'preserved')
    body = filtered(delivered, RATE, (95, 8500), 'bandpass')
    presence = filtered(body, RATE, (1000, 3500), 'bandpass')
    weight = filtered(body, RATE, (155, 380), 'bandpass')
    level = max(.004, 2.6 * rms(body))
    bright = body + .38 * presence + .31 * weight
    dense = level * np.tanh(bright * gain(drive) / level)
    return Wet(slap(dense, 62, .15, .21))


def censor(audio, bpm, hz, kind):
    if kind == 'mute':
        return Wet(np.zeros_like(audio))
    clock = np.arange(len(audio)) / RATE
    tone = np.sin(2 * np.pi * hz * clock)
    taper = smoothstep(clock / .010) * smoothstep((clock[-1] - clock) / .010)
    amplitude = np.clip(rms(audio) * 1.35, .022, .15)
    return Wet(np.repeat((tone * taper * amplitude)[:, None], 2, axis=1))
