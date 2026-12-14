"""Rhythmic, unstable and time-bending voice effects."""

import numpy as np

from effects import RATE, Wet
from context import frame_level
from dsp import smoothstep


def auto_pan(audio, bpm, hz, depth):
    clock = np.arange(len(audio)) / RATE
    angle = np.pi / 4 * (1 + depth * np.sin(2 * np.pi * hz * clock - .5))
    mono = np.mean(audio, axis=1)
    return Wet(np.column_stack((np.cos(angle) * mono, np.sin(angle) * mono)))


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
