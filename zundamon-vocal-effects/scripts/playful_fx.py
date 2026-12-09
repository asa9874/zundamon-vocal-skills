"""Rhythmic, unstable and time-bending voice effects."""

import numpy as np

from effects import RATE, Wet, bitcrush
from context import approximate_pitch, frame_level, rms
from dsp import filtered, smoothstep


def fractional_delay(audio, seconds):
    positions = np.arange(len(audio), dtype=float)
    return np.column_stack([
        np.interp(positions - RATE * seconds[:, side], positions, audio[:, side], left=0.)
        for side in (0, 1)
    ])


def tape(audio, bpm, wow_ms, flutter_ms):
    t = np.arange(len(audio)) / RATE
    motion = np.column_stack([
        (.020 + .001 * wow_ms * np.sin(2 * np.pi * .74 * t + phase)
         + .001 * flutter_ms * np.sin(2 * np.pi * 6.2 * t + phase))
        for phase in (0., .38)
    ])
    wavy = filtered(fractional_delay(audio, motion), RATE, (110, 5600), 'bandpass')
    amplitude = max(.004, 2.45 * rms(wavy))
    return Wet(amplitude * np.tanh(wavy / amplitude * 1.45))


def cartoon(audio, bpm, hz, depth_ms):
    depth = min(depth_ms / 1000, .82 / (2 * np.pi * hz))
    t = np.arange(len(audio)) / RATE
    motion = np.column_stack([depth + .004 + depth * np.sin(2 * np.pi * hz * t + phase)
                               for phase in (0., .82)])
    return Wet(fractional_delay(audio, motion))


def auto_pan(audio, bpm, hz, depth):
    clock = np.arange(len(audio)) / RATE
    angle = np.pi / 4 * (1 + depth * np.sin(2 * np.pi * hz * clock - .5))
    mono = np.mean(audio, axis=1)
    return Wet(np.column_stack((np.cos(angle) * mono, np.sin(angle) * mono)))


def broken_signal(audio, bpm, hz, dropout_ms):
    crushed = bitcrush(audio, bpm, 5, 6100).audio
    track = .42 * audio + .58 * crushed
    rng = np.random.default_rng(349)
    cycles = max(1, int(len(audio) / RATE * hz))
    points = (np.arange(cycles) + rng.uniform(.18, .82, cycles)) * len(audio) / cycles
    for i, point in enumerate(points):
        start = int(point)
        duration = dropout_ms / 1000 * rng.uniform(.63, 1.5)
        length = min(len(audio) - start, max(1, round(duration * RATE)))
        clock = np.arange(length) / RATE
        edge = smoothstep(clock / .003) * smoothstep((clock[-1] - clock) / .005)
        if i % 3 == 0:
            width = max(1, round(.019 * RATE))
            begin = max(0, start - width)
            repeat = begin + np.arange(length) % max(1, start - begin)
            track[start:start + length] *= (1 - edge)[:, None]
            track[start:start + length] += .81 * crushed[repeat] * edge[:, None]
        else:
            track[start:start + length] *= (1 - edge * .988)[:, None]
    return Wet(track)


def last_voice_end(audio):
    level = frame_level(np.mean(audio, axis=1), RATE)
    active = np.flatnonzero(level > max(-58, np.percentile(level, 80) - 24))
    return min(len(audio), int(active[-1] + 1) * round(.01 * RATE)) if len(active) else len(audio)


def vinyl_stop(audio, bpm, stop_ms, end_speed):
    frames = max(1, round(stop_ms * RATE / 1000))
    start = max(0, last_voice_end(audio) - round(frames * .76))
    span = np.linspace(0, 1, frames)
    velocity = end_speed + (1 - end_speed) * (1 - span) ** 1.31
    positions = start + np.r_[0., np.cumsum(velocity[:-1])]
    out = np.zeros((max(len(audio), start + frames), 2))
    out[:start] = audio[:start]
    t = np.arange(frames) / RATE
    release = smoothstep((t[-1] - t) / .055)
    for side in (0, 1):
        out[start:start + frames, side] = np.interp(positions, np.arange(len(audio)), audio[:, side],
                                                   right=0.) * release
    return Wet(out)


def freeze(audio, bpm, hold, grain_ms):
    end = last_voice_end(audio)
    grain_size = min(end, round(grain_ms * RATE / 1000))
    if not grain_size:
        return Wet(audio.copy())
    cursor = int(np.clip(end - round(.10 * RATE), grain_size, end))
    grain = audio[cursor - grain_size:cursor]
    hop = max(1, grain_size // 4)
    mono = np.mean(grain, axis=1)
    pitch = approximate_pitch(mono, frame_level(mono, RATE), RATE)
    if pitch:
        period = RATE / pitch
        cycles = max(1, round(hop / period))
        hop = min(max(1, grain_size // 2), max(1, round(period * cycles)))
    length = round(hold * RATE)
    held = np.zeros((length + grain_size, 2))
    weight = np.zeros(length + grain_size)
    window = np.hanning(grain_size)
    for frame in range(0, length, hop):
        held[frame:frame + grain_size] += grain * window[:, None]
        weight[frame:frame + grain_size] += window
    held = held[:length] / np.maximum(weight[:length], .15)[:, None]
    held *= np.clip(rms(grain) / max(1e-8, rms(held)), .6, 2.4)
    clock = np.arange(length) / RATE
    wet_fade = smoothstep(clock / .037) * smoothstep((clock[-1] - clock) / .18)
    out = np.zeros((max(len(audio), cursor + length), 2))
    out[:len(audio)] = audio
    out[cursor:cursor + length] *= (1 - smoothstep(clock / .037))[:, None]
    out[cursor:cursor + length] += held * wet_fade[:, None]
    return Wet(out)


def reverse_voice(audio, bpm):
    return Wet(audio[::-1].copy())
