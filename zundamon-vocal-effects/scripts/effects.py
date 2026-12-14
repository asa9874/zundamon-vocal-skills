"""Creative vocal inserts and sends built from verified DSP primitives."""

from dataclasses import dataclass
from pathlib import Path
import sys

import numpy as np
from scipy import signal


MIXER = Path(__file__).resolve().parents[2] / 'zundamon-vocal-mixing' / 'scripts'
if not (MIXER / 'audio_io.py').is_file():
    raise SystemExit('Place zundamon-vocal-mixing next to zundamon-vocal-effects.')
sys.path.insert(0, str(MIXER))

from audio_io import ffmpeg, pcm_options
from context import gain, rms
from dsp import filtered, stereo_room


RATE = 48000


@dataclass(frozen=True)
class Wet:
    audio: np.ndarray
    lead_in: int = 0


def radio(audio, bpm, low, high, drive):
    if low >= high:
        raise ValueError('radio low must be lower than high')
    band = filtered(audio, RATE, (low, high), 'bandpass', order=3)
    mid = filtered(band, RATE, (950, 1680), 'bandpass')
    scale = max(rms(band) * 3.0, .002)
    clipped = scale * np.tanh((band + .42 * mid) * gain(drive) / scale)
    return Wet(filtered(clipped, RATE, (low, high), 'bandpass'))


def bitcrush(audio, bpm, bits, rate):
    stride = RATE / rate
    taps = np.minimum(np.floor(np.floor(np.arange(len(audio)) / stride) * stride).astype(int),
                      len(audio) - 1)
    peak = float(np.max(np.abs(audio), initial=0))
    if peak == 0:
        return Wet(audio.copy())
    levels = 2 ** (int(bits) - 1) - 1
    quantized = np.round(audio[taps] * levels / peak) * peak / levels
    return Wet(quantized)


def shift_pitch(audio, ratio, formant):
    if ratio == 1:
        return audio.copy()
    command = (f'rubberband=tempo=1:pitch={ratio:.10f}:formant={formant}:'
               'transients=smooth:pitchq=quality:channels=together')
    # The streaming filter can drop its final processing window at EOF.
    padded = np.pad(audio, ((0, round(.30 * RATE)), (0, 0)))
    response = ffmpeg(['-v', 'error', *pcm_options(padded, RATE), '-af', command,
                       '-f', 'f32le', '-ar', str(RATE), '-ac', '2', 'pipe:1'], audio=padded)
    output = np.frombuffer(response.stdout, dtype='<f4').astype(float).reshape(-1, 2)
    if len(output) < len(audio):
        raise ValueError('Rubber Band produced unexpected timing drift')
    return output[:len(audio)].copy()


def pitch(audio, bpm, semitones, formant='shifted'):
    return Wet(shift_pitch(audio, 2 ** (semitones / 12), formant))


def harmonics(frequency, duration):
    t = np.arange(duration) / RATE
    carrier = np.zeros(duration)
    for partial in range(1, int(9500 / frequency) + 1):
        carrier += np.sin(2 * np.pi * frequency * partial * t) / partial
    return carrier


def vocoder(audio, bpm, root, bands):
    center = np.mean(audio, axis=1)
    frequency = 440 * 2 ** ((root - 69) / 12)
    fundamental = harmonics(frequency, len(audio))
    fifth = harmonics(frequency * 1.5, len(audio))
    noise = np.random.default_rng(6339).standard_normal(len(audio))
    frequencies = np.geomspace(105, 9700, int(bands) + 1)
    out = np.zeros_like(audio)
    for low, high in zip(frequencies[:-1], frequencies[1:], strict=True):
        tracked = filtered(center, RATE, (low, high), 'bandpass')
        envelope = np.sqrt(np.maximum(0., filtered(tracked * tracked, RATE, 46, 'lowpass')))
        carrier_a = filtered(fundamental, RATE, (low, high), 'bandpass')
        carrier_b = filtered(fifth, RATE, (low, high), 'bandpass')
        if high >= 3800:
            unvoiced = .24 * filtered(noise, RATE, (low, high), 'bandpass')
            carrier_a += unvoiced
            carrier_b += unvoiced
        peak_a = carrier_a / max(.004, rms(carrier_a))
        peak_b = carrier_b / max(.004, rms(carrier_b))
        out[:, 0] += envelope * (.76 * peak_a + .24 * peak_b)
        out[:, 1] += envelope * (.56 * peak_a + .44 * peak_b)
    makeup = np.clip(rms(center) / max(1e-8, rms(out)), .15, 3.)
    return Wet(out * makeup)


def echoes(audio, bpm, beats, feedback, repeats):
    step = round(RATE * 60 / bpm * beats)
    repeats = int(repeats)
    wet = np.zeros((len(audio) + step * repeats, 2))
    centered = np.mean(audio, axis=1)
    for index in range(repeats):
        cutoff = max(1100, 6100 * (.80 ** index))
        color = filtered(centered, RATE, (200, cutoff), 'bandpass')
        start = step * (index + 1)
        window = wet[start:start + len(audio)]
        window[:, index % 2] += color * feedback ** index
        window[:, 1 - index % 2] += .12 * color * feedback ** index
    return Wet(wet)


def room(audio, decay, pre_ms):
    # Keep both input channels audible, and retain spatial energy from earlier inserts.
    tone = filtered(audio, RATE, (180, 6500), 'bandpass')
    mid, side = np.mean(tone, axis=1), .5 * (tone[:, 0] - tone[:, 1])
    ir = stereo_room(RATE, decay, pre_ms / 1000, 4700)
    return np.column_stack([
        signal.fftconvolve(mid + .42 * side, ir[:, 0]),
        signal.fftconvolve(mid - .42 * side, ir[:, 1]),
    ])


def hall(audio, bpm, decay, predelay_ms):
    return Wet(room(audio, decay, predelay_ms))
