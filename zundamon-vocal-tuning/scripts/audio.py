"""PCM handling, level-matched comparisons and independent waveform checks."""

import io
import math
import shutil
import subprocess
import wave
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
from scipy.signal import correlate

from tuning import VOWELS, db_gain, hz, phoneme_spans


def read_wav(data):
    with wave.open(io.BytesIO(data), 'rb') as wav:
        if wav.getsampwidth() != 2 or wav.getnchannels() != 1:
            raise ValueError('Expected mono 16-bit PCM from VOICEVOX')
        samples = np.frombuffer(wav.readframes(wav.getnframes()), dtype='<i2').astype(float) / 32768
        return wav.getframerate(), samples


def wav_bytes(rate, samples):
    output = io.BytesIO()
    with wave.open(output, 'wb') as wav:
        wav.setparams((1, 2, rate, 0, 'NONE', 'not compressed'))
        pcm = np.clip(np.rint(samples * 32768), -32768, 32767).astype('<i2')
        wav.writeframes(pcm.tobytes())
    return output.getvalue()


def mp3(source, final):
    ffmpeg = shutil.which('ffmpeg')
    if ffmpeg is None:
        raise ValueError('ffmpeg with libmp3lame is required for MP3 export')
    with NamedTemporaryFile(dir=final.parent, suffix='.tmp.mp3', delete=False) as handle:
        temporary = Path(handle.name)
    try:
        subprocess.run([ffmpeg, '-nostdin', '-v', 'error', '-y', '-i', str(source),
                        '-codec:a', 'libmp3lame', '-q:a', '2', '-metadata',
                        'artist=VOICEVOX:ずんだもん', str(temporary)], check=True)
        temporary.replace(final)
    finally:
        temporary.unlink(missing_ok=True)


def db(value):
    return 20 * math.log10(max(1e-9, value))


def rms(samples):
    return float(np.sqrt(np.mean(samples ** 2))) if len(samples) else 0.0


def sample_index(frame, rate, frame_rate):
    return round(frame * rate / frame_rate)


def active_samples(samples, rate, query, frame_rate):
    groups = [samples[sample_index(start, rate, frame_rate):sample_index(end, rate, frame_rate)]
              for part, start, end in phoneme_spans(query) if part['phoneme'] not in {'pau', 'sil'}]
    return np.concatenate(groups)


def match_levels(recordings, rate, queries, frame_rate):
    rms_values = [rms(active_samples(samples, rate, query, frame_rate))
                  for samples, query in zip(recordings, queries, strict=True)]
    if min(rms_values) < 0.0001:
        raise ValueError('VOICEVOX returned a silent or almost silent recording')
    # Match to the original where all versions have headroom. Never amplify the raw original.
    headroom = float(db_gain(-1))
    targets = [level * headroom / np.max(np.abs(samples))
               for samples, level in zip(recordings, rms_values)]
    target = min(rms_values[0], *targets)
    gains = [target / level for level in rms_values]
    return [samples * gain for samples, gain in zip(recordings, gains)], [db(gain) for gain in gains]


def estimate_pitch(segment, rate, reference):
    segment = segment - np.mean(segment)
    if rms(segment) < .0005:
        return None
    min_lag = max(2, int(rate / 1150))
    max_lag = min(int(rate / 85), len(segment) // 2)
    if max_lag - min_lag < 3:
        return None
    corr = correlate(segment, segment, mode='full', method='fft')[len(segment)-1:]
    lags = np.arange(max_lag + 1)
    squares = np.r_[0.0, np.cumsum(segment ** 2)]
    energy = np.sqrt(squares[len(segment) - lags] * (squares[-1] - squares[lags]))
    scores = corr[:max_lag + 1] / np.maximum(energy, 1e-12)
    eligible = np.arange(min_lag, max_lag)
    peaks = eligible[(scores[eligible] >= scores[eligible - 1]) & (scores[eligible] > scores[eligible + 1])]
    if len(peaks) == 0:
        return None
    strong = peaks[scores[peaks] >= max(.70, np.max(scores[peaks]) - .075)]
    if len(strong) == 0:
        return None
    # Reference breaks octave ties between already-periodic peaks.
    lag = strong[np.argmin(np.abs(np.log2(rate / strong / reference)))]
    left, center, right = scores[lag-1:lag+2]
    denominator = 2 * (left - 2 * center + right)
    refined = lag + ((left - right) / denominator if denominator else 0)
    return rate / refined


def waveform_metrics(samples, rate, query, score, frame_rate):
    note_keys = {note['id']: note['key'] for note in score['notes']}
    errors = []
    note_metrics = []
    energy = []
    cents_shape = []
    missing = 0
    checked = 0
    quiet_windows = 0
    for part, start, end in phoneme_spans(query):
        note_id = part.get('note_id')
        key = note_keys.get(note_id)
        if part['phoneme'] not in VOWELS or key is None or (end - start) / frame_rate < .085:
            continue
        checked += 1
        target = hz(key)
        half = max(1, round(.018 * rate))
        values = []
        for frac in (.33, .45, .55, .65, .74):
            center = sample_index(start + frac * (end - start), rate, frame_rate)
            segment = samples[max(0, center-half):center+half]
            frequency = estimate_pitch(segment, rate, target)
            if frequency is not None:
                values.append(1200 * math.log2(frequency / target))
        if not values:
            missing += 1
            continue
        error = float(np.median(values))
        errors.append(error)
        cents_shape.append(float(np.std(values)))
        lower, upper = (sample_index(frame, rate, frame_rate) for frame in (start + .2*(end-start),
                                                                            end - .2*(end-start)))
        part_signal = samples[lower:upper]
        part_rms = db(rms(part_signal))
        energy.append(part_rms)
        block = max(1, round(.020 * rate))
        quiet_windows += sum(rms(part_signal[i:i+block]) < .000316
                             for i in range(0, len(part_signal) - block + 1, block))
        spectrum = np.abs(np.fft.rfft(part_signal * np.hanning(len(part_signal)))) ** 2
        centroid = float(np.dot(spectrum, np.fft.rfftfreq(len(part_signal), 1 / rate))
                         / max(1e-12, np.sum(spectrum)))
        note_metrics.append({'id': note_id, 'midi': key, 'phoneme': part['phoneme'],
                             'center_cents': round(error, 2), 'voiced_windows': len(values),
                             'vowel_rms_dbfs': round(part_rms, 2),
                             'spectral_centroid_hz': round(centroid, 2)})
    active = active_samples(samples, rate, query, frame_rate)
    y = np.absolute(np.diff(samples))
    peaks = np.count_nonzero(np.abs(samples) >= 32766 / 32768)
    return {'duration_seconds': round(len(samples) / rate, 5), 'peak_dbfs': round(db(np.max(np.abs(samples))), 3),
            'active_rms_dbfs': round(db(rms(active)), 3), 'near_clip_samples': int(peaks),
            'max_sample_step': round(float(y.max(initial=0)), 4),
            'mostly_untracked_vowels': missing, 'vowels_checked': checked,
            'quiet_vowel_windows': quiet_windows,
            'median_abs_center_cents': round(float(np.median(np.abs(errors))), 2) if errors else None,
            'median_center_spread_cents': round(float(np.median(cents_shape)), 2) if cents_shape else None,
            'inter_vowel_rms_sd_db': round(float(np.std(energy)), 2) if energy else None,
            'notes': note_metrics}
