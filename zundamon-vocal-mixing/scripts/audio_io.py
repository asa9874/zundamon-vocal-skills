"""Floating-point FFmpeg transport and level-matched export."""

import json
import math
from pathlib import Path
import shutil
import subprocess
from tempfile import NamedTemporaryFile

import numpy as np

from context import gain


def ffmpeg(args, *, audio=None):
    binary = shutil.which('ffmpeg')
    if binary is None:
        raise RuntimeError('FFmpeg is required on PATH with the loudnorm filter')
    data = None if audio is None else np.asarray(audio, dtype='<f4').tobytes()
    result = subprocess.run([binary, '-nostdin', '-hide_banner', *args], input=data,
                            capture_output=True, check=False)
    if result.returncode:
        raise RuntimeError(result.stderr.decode('utf-8', errors='replace').strip())
    return result


def load_audio(path, rate, channels):
    raw = ffmpeg(['-v', 'error', '-i', str(path), '-map', '0:a:0', '-vn',
                  '-f', 'f32le', '-ar', str(rate), '-ac', str(channels), 'pipe:1']).stdout
    samples = np.frombuffer(raw, dtype='<f4').astype(float)
    if len(samples) < channels * round(.12 * rate) or not np.isfinite(samples).all():
        raise ValueError(f'{path}: need at least 120 ms of finite audio')
    return samples if channels == 1 else samples.reshape(-1, channels)


def pcm_options(audio, rate):
    channels = 1 if audio.ndim == 1 else audio.shape[1]
    return ['-f', 'f32le', '-ar', str(rate), '-ac', str(channels), '-i', 'pipe:0']


def meters(audio, rate):
    result = ffmpeg(['-v', 'info', *pcm_options(audio, rate), '-af',
                     'loudnorm=I=-20:TP=-1:LRA=7:print_format=json', '-f', 'null', '-'],
                    audio=audio)
    log = result.stderr.decode('utf-8', errors='replace')
    start, stop = log.rfind('{'), log.rfind('}')
    readings = json.loads(log[start:stop + 1])
    integrated = float(readings['input_i'])
    peak = float(readings['input_tp'])
    return {'integrated_lufs': integrated if math.isfinite(integrated) else None,
            'true_peak_dbtp': peak if math.isfinite(peak) else None}


def matched_levels(tracks, rate, target):
    measures = [meters(track, rate) for track in tracks]
    if any(row['integrated_lufs'] is None or row['true_peak_dbtp'] is None for row in measures):
        raise ValueError('Audio is too short or too quiet for a measured loudness comparison')
    ceiling = -1.20  # margin for a subsequent lossy encode
    feasible = [row['integrated_lufs'] + ceiling - row['true_peak_dbtp'] for row in measures]
    normal = min(target, *feasible)
    return [float(gain(normal - row['integrated_lufs'])) for row in measures], normal


def write_audio(path, audio, rate, credit):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, suffix=path.suffix, delete=False) as handle:
        temporary = Path(handle.name)
    encoder = ['-c:a', 'pcm_s24le'] if path.suffix == '.wav' else ['-c:a', 'libmp3lame', '-q:a', '2']
    try:
        ffmpeg(['-v', 'error', '-y', *pcm_options(audio, rate), *encoder, '-metadata',
                f'artist={credit}', str(temporary)], audio=audio)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
