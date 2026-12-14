"""Voice treatments that place the source in a scene or transmission path."""

import numpy as np

from effects import RATE, Wet, radio, room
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


def school_speaker(audio, bpm, drive):
    mono = np.repeat(np.mean(audio, axis=1, keepdims=True), 2, axis=1)
    body = filtered(mono, RATE, (530, 3550), 'bandpass', order=3)
    cone = filtered(body, RATE, (1420, 2380), 'bandpass')
    ceiling = max(.004, 4.8 * rms(body))
    overloaded = np.clip((body + .72 * cone) * gain(drive), -ceiling, ceiling)
    speaker = filtered(overloaded, RATE, (520, 3700), 'bandpass', order=3)
    return Wet(slap(slap(speaker, 23, .16, .12), 54, .07, .13))


def phone_dropouts(audio, bpm, hz, dropout_ms):
    track = radio(audio, bpm, 335, 3150, 5).audio
    rng = np.random.default_rng(349)
    for first, last in audible_phrases(audio):
        span = last - first
        count = max(1, round(span * hz / RATE))
        starts = first + (np.arange(count) + rng.uniform(.20, .67, count)) * span / count
        for point in starts:
            start = int(point)
            duration = dropout_ms / 1000 * rng.uniform(.68, 1.32)
            length = min(last - start, round(duration * RATE))
            clock = np.arange(length) / RATE
            fade = smoothstep(clock / .003) * smoothstep((length / RATE - clock) / .007)
            track[start:start + length] *= (1 - fade)[:, None]
    return Wet(track)


def censor(audio, bpm, hz, kind):
    if kind == 'mute':
        return Wet(np.zeros_like(audio))
    clock = np.arange(len(audio)) / RATE
    tone = np.sin(2 * np.pi * hz * clock)
    taper = smoothstep(clock / .010) * smoothstep((clock[-1] - clock) / .010)
    amplitude = np.clip(rms(audio) * 1.35, .022, .15)
    return Wet(np.repeat((tone * taper * amplitude)[:, None], 2, axis=1))
