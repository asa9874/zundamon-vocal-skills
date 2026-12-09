"""Measure the vocal and read optional musical context for mix decisions."""

import math

import numpy as np
from scipy import signal


def db(amp):
    return 20 * np.log10(np.maximum(amp, 1e-9))


def gain(level):
    return np.power(10.0, np.asarray(level) / 20)


def rms(audio):
    return float(np.sqrt(np.mean(audio ** 2))) if len(audio) else 0.0


def frame_level(audio, rate, window=.025):
    hop = round(.010 * rate)
    centers = np.arange(0, len(audio), hop)
    half = max(1, round(window * rate / 2))
    start = np.maximum(0, centers - half)
    stop = np.minimum(len(audio), centers + half)
    energy = np.r_[0., np.cumsum(audio ** 2)]
    return db(np.sqrt(np.maximum(0., energy[stop] - energy[start]) / (stop - start)))


def sections(level, rate, clip_length):
    threshold = max(-66., np.percentile(level, 90) - 28)
    active = level > threshold
    edges = np.diff(np.r_[False, active, False].astype(int))
    hop = round(.010 * rate)
    spans = []
    for start, stop in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1), strict=True):
        if spans and start - spans[-1][1] < 15:
            spans[-1] = (spans[-1][0], stop)
        else:
            spans.append((start, stop))
    phrases = [(max(0, a * hop - hop), min(clip_length, b * hop)) for a, b in spans if b - a >= 8]
    return active, phrases


def approximate_pitch(audio, level, rate):
    """Median acoustic F0 estimate for filter safety where MIDI is absent."""
    valid = np.flatnonzero(level > max(-42., np.percentile(level, 68)))
    if not len(valid):
        return None
    selected = valid[np.linspace(0, len(valid) - 1, min(24, len(valid)), dtype=int)]
    hop, half = round(.010 * rate), round(.024 * rate)
    lags = np.arange(round(rate / 900), round(rate / 100))
    frequencies = []
    for frame in selected:
        center = frame * hop
        clip = audio[max(0, center - half):center + half]
        if len(clip) < 2 * lags[-1]:
            continue
        clip = clip - np.mean(clip)
        raw = signal.correlate(clip, clip, mode='full', method='fft')[len(clip) - 1:]
        energy = np.r_[0., np.cumsum(clip ** 2)]
        score = raw[lags] / np.sqrt(np.maximum(1e-18, energy[len(clip) - lags] * (energy[-1] - energy[lags])))
        peaks, _ = signal.find_peaks(score, height=.68)
        if len(peaks):
            strong = peaks[score[peaks] >= .91 * np.max(score[peaks])]
            frequencies.append(rate / lags[strong[0]])
    return float(np.median(frequencies)) if frequencies else None


def acoustic_density(audio, rate, duration):
    window = min(2048, len(audio))
    _, _, spectrum = signal.stft(audio, fs=rate, nperseg=window, noverlap=window - window // 4)
    weighted = np.log1p(150. * np.abs(spectrum))
    flux = np.mean(np.maximum(0., np.diff(weighted, axis=1)), axis=0)
    peaks, _ = signal.find_peaks(flux, prominence=max(.009, np.percentile(flux, 75)),
                                  distance=max(1, round(.12 * rate / (window // 4))))
    return max(1, len(peaks) + 1) / max(.25, duration)


def score_features(score):
    tempo = float(score['tempo'])
    if not math.isfinite(tempo) or not 30 <= tempo <= 300:
        raise ValueError('score tempo must lie in [30, 300] BPM')
    lengths, keys, rests = [], [], []
    clock = float(score.get('leading_seconds', .24))
    tail = float(score.get('trailing_seconds', .18))
    if not all(math.isfinite(padding) and padding >= 0 for padding in (clock, tail)):
        raise ValueError('score padding must be finite and nonnegative')
    for note in score['notes']:
        seconds = float(note['beats']) * 60 / tempo
        if not math.isfinite(seconds) or seconds <= 0:
            raise ValueError('every score note must have positive duration')
        if note['midi'] is not None:
            key = note['midi']
            if type(key) is not int or not 0 <= key <= 127:
                raise ValueError('each pitched score note needs a MIDI integer in [0, 127]')
            lengths.append(seconds)
            keys.append(key)
        elif lengths and seconds >= .09:
            rests.append((clock, clock + seconds))
        clock += seconds
    if not keys:
        raise ValueError('the score must contain pitched notes')
    return (tempo, float(np.median(lengths)), len(keys) / sum(lengths),
            440 * 2 ** ((float(np.median(keys)) - 69) / 12), rests, clock + tail)


def split_on_rests(phrases, rests, level, rate):
    """Use score gaps when the measured voice also falls around that cue."""
    used = 0
    hop = round(.010 * rate)
    for onset, release in rests:
        left, right = round(onset * rate), round(release * rate)
        for i, (start, end) in enumerate(phrases):
            if not (start + .10 * rate < left < right < end - .10 * rate):
                continue
            middle = round((left + right) / (2 * hop))
            sample = level[max(0, middle - 3):middle + 4]
            if not len(sample) or np.min(sample) > np.percentile(level, 80) - 16:
                continue
            phrases[i:i + 1] = [(start, left), (right, end)]
            used += 1
            break
    return used


def analyze(audio, rate, score=None, bpm=None):
    level = frame_level(audio, rate)
    active, phrases = sections(level, rate, len(audio))
    if not len(phrases) or rms(audio) < 1e-5:
        raise ValueError('The input has no usable sung phrase')
    score_rest_splits = 0
    if score is not None:
        tempo, sustain, density, f0, rests, expected = score_features(score)
        if abs(expected - len(audio) / rate) <= max(.24, .025 * expected):
            score_rest_splits = split_on_rests(phrases, rests, level, rate)
        source = 'score'
    else:
        tempo, sustain = None, None
        f0 = approximate_pitch(audio, level, rate)
        duration = sum(end - start for start, end in phrases) / rate
        density = acoustic_density(audio, rate, duration)
        source = 'waveform estimate'
    gaps = [(right[0] - left[1]) / rate for left, right in zip(phrases, phrases[1:])]
    actual_bpm = bpm if bpm is not None else tempo
    return {
        'source': source,
        'bpm': actual_bpm,
        'median_pitch_hz': f0,
        'median_note_seconds': sustain,
        'notes_or_onsets_per_second': density,
        'phrase_count': len(phrases),
        'score_rest_splits': score_rest_splits,
        'phrases': [{'start_seconds': round(a / rate, 4), 'end_seconds': round(b / rate, 4)} for a, b in phrases],
        'median_internal_gap_seconds': float(np.median(gaps)) if gaps else None,
        'voiced_occupancy': float(np.mean(active)),
    }, active, phrases
