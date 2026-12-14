"""Ordered vocal tracks, bus, inserts, and independent spatial sends."""

import numpy as np
from scipy import signal
from scipy.ndimage import gaussian_filter1d

from context import db, frame_level, gain, rms
from dsp import filtered, follow, frame_curve, smoothstep, stereo_room
from mix_plan import PARAMETERS, SENDS, envelope


MASK_BANDS = ((200, 550), (550, 1400), (1400, 3000), (3000, 5000), (5000, 9500))


def sum_tracks(tracks):
    length = max(map(len, tracks), default=0)
    result = np.zeros((length, 2))
    for track in tracks:
        result[:len(track)] += track
    return result


def padded(track, length):
    return np.pad(track, ((0, length - len(track)), (0, 0))) if len(track) < length else track


def channel_level(audio, rate, window=.025):
    return frame_level(np.sqrt(np.mean(audio ** 2, axis=1)), rate, window)


def band(audio, rate, low, high):
    sos = signal.butter(2, (low, high), btype='bandpass', fs=rate, output='sos')
    return signal.sosfiltfilt(sos, audio, axis=0)


def masking(lead, backing, rate, active, bands=MASK_BANDS):
    if backing is None:
        return []
    length = min(len(lead), len(backing))
    valid = active[:len(channel_level(lead[:length], rate))]
    rows = []
    for low, high in bands:
        voice = channel_level(band(lead[:length], rate, low, high), rate)[valid]
        bed = channel_level(band(backing[:length], rate, low, high), rate)[valid]
        if len(voice):
            rows.append({'hz': [low, high], 'lead_dbfs': round(float(np.median(voice)), 2),
                         'backing_dbfs': round(float(np.median(bed)), 2),
                         'lead_minus_backing_db': round(float(np.median(voice - bed)), 2),
                         'backing_louder_percent': round(float(np.mean(bed > voice) * 100), 1)})
    return rows


def tonal_balance(audio, rate, active):
    return [{'hz': [low, high],
             'median_dbfs': round(float(np.median(
                 channel_level(band(audio, rate, low, high), rate)[active])), 2)}
            for low, high in (*MASK_BANDS, (9500, 16000))]


def eq_filter(audio, rate, shape, hz, q, db_gain):
    if shape in ('lowpass', 'highpass'):
        return filtered(audio, rate, hz, shape)
    # RBJ peaking and shelving biquads. Shelves use a fixed monotonic slope.
    a = 10 ** (db_gain / 40)
    w = 2 * np.pi * hz / rate
    c, s = np.cos(w), np.sin(w)
    if shape == 'bell':
        alpha = s / (2 * q)
        b = [1 + alpha * a, -2 * c, 1 - alpha * a]
        d = [1 + alpha / a, -2 * c, 1 - alpha / a]
    else:
        t = s * np.sqrt(2 * a)
        hi, lo = a + 1, a - 1
        if shape == 'low_shelf':
            b = a * np.array([hi - lo*c + t, 2*(lo - hi*c), hi - lo*c - t])
            d = [hi + lo*c + t, -2*(lo + hi*c), hi + lo*c - t]
        else:
            b = a * np.array([hi + lo*c + t, -2*(lo + hi*c), hi + lo*c - t])
            d = [hi - lo*c + t, 2*(lo - hi*c), hi - lo*c - t]
    return signal.lfilter(b, d, audio, axis=0)


def compressor(audio, rate, p, threshold, makeup, mix):
    level = channel_level(audio, rate, .020)
    offset = level - threshold
    knee = p['knee_db']
    above = np.maximum(0, offset)
    if knee:
        above = np.where(offset >= knee / 2, above, np.maximum(0, offset + knee / 2) ** 2 / (2 * knee))
    reduction = np.minimum(above * (1 - 1 / p['ratio']), p['max_gr_db'])
    reduction = follow(reduction, p['attack_ms'], p['release_ms'])
    wet = audio * gain(-frame_curve(reduction, rate, len(audio))[:, None] + makeup)
    return audio + mix * (wet - audio), reduction


def dynamic_eq(audio, key, rate, p, limit):
    low, high = p['low_hz'], p['high_hz']
    key_band = band(key, rate, low, high)
    if len(key_band) != len(audio):
        key_band = padded(key_band[:len(audio)], len(audio))
    above = np.maximum(0, channel_level(key_band, rate, .018) - p['threshold_dbfs'])
    reduction = follow(above * .65, p['attack_ms'], p['release_ms'])
    cut = np.minimum(frame_curve(reduction, rate, len(audio))[:, None], limit)
    return audio + (gain(-cut) - 1) * band(audio, rate, low, high), cut


def saturate(audio, rate, p, mix):
    colored = band(audio, rate, p['low_hz'], p['high_hz'])
    up = signal.resample_poly(colored, 2, 1, axis=0)
    drive = float(gain(p['drive_db']))
    # Preserve the small-signal slope. Only the nonlinear difference is mixed in.
    clipped = np.tanh(up * drive) / drive
    difference = signal.resample_poly(clipped - up, 1, 2, axis=0)
    return audio + mix * ((audio + difference) * gain(p['trim_db']) - audio)


def room_return(feed, rate, p):
    scale, diffusion = {'room': (.65, .036), 'plate': (1., .064),
                        'hall': (1.75, .16)}[p['color']]
    ir = stereo_room(rate, p['decay_s'], p['predelay_ms'] / 1000, p['damping_hz'],
                     early=p['early'], reflection_scale=scale, diffusion_s=diffusion)
    return np.column_stack([signal.oaconvolve(feed[:, ch], ir[:, ch]) for ch in range(2)])


def delay_return(feed, rate, bpm, p, use_ms):
    delay = p['ms'] / 1000 if use_ms else p['beats'] * 60 / bpm
    lag = round(rate * delay)
    taps = p['taps'] if p['feedback'] else 1
    skew = round(rate * .023) if p['style'] == 'stereo' else 0
    echo = np.zeros((len(feed) + lag * taps + skew, 2))
    if p['style'] == 'mono':
        feed = np.repeat(np.mean(feed, axis=1, keepdims=True), 2, axis=1)
    for i in range(taps):
        start = lag * (i + 1)
        amp = p['feedback'] ** i
        if p['style'] == 'pingpong':
            ch = i % 2
            echo[start:start + len(feed), ch] += feed[:, ch] * amp
            echo[start:start + len(feed), 1 - ch] += feed[:, 1 - ch] * (amp * .24)
        else:
            echo[start:start + len(feed), 0] += feed[:, 0] * amp
            echo[start + skew:start + skew + len(feed), 1] += feed[:, 1] * amp
    return echo


def duck(wet, lead, rate, amount):
    level = channel_level(lead, rate, .024)
    start = np.percentile(level, 85) - 23
    request = amount * smoothstep((level - start) / 18)
    lookahead = np.r_[request[2:], 0., 0.]
    detector = np.pad(lookahead, (0, max(0, round(len(wet) / (.01 * rate)) + 1 - len(lookahead))))
    control = follow(detector, 8, 130)
    return wet * gain(-frame_curve(control, rate, len(wet)))[:, None]


def sound_metrics(audio, rate):
    mid = (audio[:, 0] + audio[:, 1]) * .5
    side = (audio[:, 0] - audio[:, 1]) * .5
    left, right = (audio - np.mean(audio, axis=0)).T
    scale = rms(left) * rms(right)
    levels = channel_level(audio, rate, .10)
    audible = levels[levels > max(-65, np.max(levels) - 35)]
    return {
        'crest_db': round(float(db(np.max(np.abs(audio)) / max(rms(audio), 1e-9))), 2),
        'active_100ms_rms_p90_minus_p10_db': round(float(np.ptp(np.percentile(audible, [10, 90]))), 2) if len(audible) else None,
        'stereo_correlation': round(float(np.clip(np.mean(left * right) / scale, -1, 1)), 4) if scale > 1e-16 else None,
        'side_to_mid_rms_db': round(float(db(rms(side) / max(rms(mid), 1e-9))), 2),
        'mono_fold_vs_stereo_rms_db': round(float(db(rms(mid) / max(rms(audio), 1e-9))), 2),
        'clipped_samples': int(np.count_nonzero(np.abs(audio) >= 1)),
    }


def insert(audio, kind, p, automated, rate, lead):
    def value(name):
        return automated.get(name, p[name])

    measurements = {}
    if kind == 'gain':
        audio = audio * gain(value('db'))
    elif kind == 'pan':
        pan = np.atleast_1d(value('pan'))
        audio = audio * np.concatenate((np.sqrt(1 - np.maximum(pan, 0)),
                                        np.sqrt(1 + np.minimum(pan, 0))), axis=-1)
    elif kind == 'width':
        side = (audio[:, :1] - audio[:, 1:]) * .5
        delta = filtered(side, rate, p['above_hz'], 'highpass') * (value('width') - 1)
        audio = audio + np.concatenate((delta, -delta), axis=1)
    elif kind == 'eq':
        wet = eq_filter(audio, rate, p['shape'], p['hz'], p['q'], p['db'])
        audio = audio + value('mix') * (wet - audio)
    elif kind == 'ride':
        level = channel_level(audio, rate, .045)
        reference = np.percentile(level, 74)
        correction = np.clip((reference - level) * p['strength'], -p['range_db'], p['range_db'])
        correction *= smoothstep((level - reference + 28) / 16)
        correction = gaussian_filter1d(correction, 5., mode='nearest')
        audio = audio * gain(frame_curve(correction, rate, len(audio)))[:, None]
        measurements['max_abs_gain_db'] = round(float(np.max(np.abs(correction))), 2)
    elif kind == 'compress':
        threshold = value('threshold_dbfs')[::round(.01 * rate), 0] if 'threshold_dbfs' in automated else p['threshold_dbfs']
        audio, reduction = compressor(audio, rate, p, threshold, value('makeup_db'), value('mix'))
        measurements['max_detector_reduction_db'] = round(float(np.max(reduction)), 2)
    elif kind == 'dynamic_eq':
        key = lead if p['source'] == 'lead' else audio
        audio, cut = dynamic_eq(audio, key, rate, p, value('max_cut_db'))
        measurements['max_band_cut_control_db'] = round(float(np.max(cut)), 2)
    elif kind == 'saturate':
        audio = saturate(audio, rate, p, value('mix'))
    return audio, measurements


def render_plan(plan, inputs, rate, bpm):
    tracks = dict(inputs)
    notifications = []
    supports = [name for name in inputs if name not in {'lead', 'backing'}]
    raw_lead = tracks['lead']
    for operation in plan['operations']:
        kind, target = operation['type'], operation['target']
        if target == 'vocal_bus' and target not in tracks:
            tracks[target] = sum_tracks([tracks[name] for name in ['lead', *supports]])
        audio = tracks[target]
        p = {key: spec[0] for key, spec in PARAMETERS[kind].items()}
        p.update(operation.get('params', {}))
        automated = {key: envelope(points, rate, len(audio))[:, None]
                     for key, points in operation.get('automation', {}).items()}
        metrics = {}
        if kind in SENDS:
            feed = band(audio, rate, p['low_hz'], p['high_hz']) * automated.get('send', p['send'])
            use_ms = 'ms' in operation.get('params', {})
            wet = room_return(feed, rate, p) if kind == 'reverb' else delay_return(feed, rate, bpm, p, use_ms)
            wet = duck(wet, raw_lead, rate, p['duck_db'])
            name = kind + '_return'
            tracks[name] = sum_tracks([tracks[name], wet]) if name in tracks else wet
            metrics['return_rms_dbfs'] = round(float(db(rms(wet))), 2)
        else:
            tracks[target], metrics = insert(audio, kind, p, automated, rate, raw_lead)
        settings = dict(p)
        if kind == 'delay':
            settings['resolved_delay_ms'] = settings['ms'] if use_ms else settings['beats'] * 60000 / bpm
            del settings['beats' if use_ms else 'ms']
        notifications.append({'type': kind, 'target': target, 'settings': settings, **metrics})
    layers = sum_tracks([tracks[name] for name in supports])
    if 'vocal_bus' not in tracks:
        tracks['vocal_bus'] = sum_tracks([tracks['lead'], layers])
    return tracks, layers, notifications
