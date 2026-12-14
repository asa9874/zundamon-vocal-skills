"""Lead-vocal treatment and stereo effect returns."""

from dataclasses import dataclass

import numpy as np
from scipy import signal
from scipy.ndimage import gaussian_filter1d

from context import db, frame_level, gain, rms


@dataclass(frozen=True)
class Profile:
    ride_db: float
    ratio: float
    compression_db: float
    reverb_db: float
    decay_s: float
    predelay_ms: float
    duck_db: float
    delay_db: float | None
    delay_beats: float
    phrase_lift_db: float


PROFILES = {
    'clean': Profile(2.7, 2.2, 3.6, -21, .82, 26, 5.5, None, .5, 2.3),
    'intimate': Profile(2.0, 1.8, 2.7, -25, .60, 18, 5.0, None, .5, 1.6),
    'tight': Profile(3.2, 2.8, 4.4, -23, .63, 19, 8.0, -24, .5, 1.8),
    'bloom': Profile(2.6, 2.1, 3.5, -11.5, 2.20, 49, 8.0, -18, .75, 4.4),
}


def filtered(audio, rate, frequency, kind, order=2):
    sections = signal.butter(order, frequency, btype=kind, fs=rate, output='sos')
    return signal.sosfilt(sections, audio, axis=0)


def smoothstep(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def choose_profile(context):
    density = context['notes_or_onsets_per_second']
    note = context['median_note_seconds']
    gap = context['median_internal_gap_seconds']
    if density > 2.55 or (note is not None and note < .30 and density > 2.25):
        return 'tight'
    if note is not None and note >= .38 and (gap is None or gap >= .085):
        return 'bloom'
    if note is None and density < 1.85 and gap is not None and gap > .22:
        return 'bloom'
    return 'clean'


def frame_curve(values, rate, length):
    return np.interp(np.arange(length), np.arange(len(values)) * round(.01 * rate), values)


def follow(values, attack_ms, release_ms):
    attack = 1 - np.exp(-10 / attack_ms)
    release = 1 - np.exp(-10 / release_ms)
    output = np.empty_like(values, dtype=float)
    hold = 0.
    for i, value in enumerate(values):
        hold += (attack if value > hold else release) * (value - hold)
        output[i] = hold
    return output


def control_band(audio, rate, band_hz, active, limit, *, sibilance=False):
    band = filtered(audio, rate, band_hz, 'bandpass')
    band_level = frame_level(band, rate, .014 if sibilance else .025)
    broadband = frame_level(audio, rate, .014 if sibilance else .025)
    relative = band_level - broadband
    if sibilance:
        threshold = max(-24., float(np.percentile(relative[active], 70)) + 3.)
        reduction = np.clip((relative - threshold) * .56, 0, limit)
        reduction *= smoothstep((band_level + 66) / 15)
        attack, release = 5, 45
    else:
        threshold = float(np.percentile(relative[active], 76)) + 1.8
        reduction = np.clip((relative - threshold) * .34, 0, limit)
        reduction *= smoothstep((broadband + 62) / 16)
        attack, release = 18, 100
    envelope = follow(reduction, attack, release)
    output = audio + (gain(-frame_curve(envelope, rate, len(audio))) - 1) * band
    return output, float(np.max(envelope)), int(np.count_nonzero(envelope > .6))


def backing_overlap(vocal, backing, rate, active):
    if backing is None:
        return None
    n = min(len(vocal), len(backing))
    if n < .08 * rate:
        return None
    active = active[:len(frame_level(vocal[:n], rate))]
    if not np.any(active):
        return None
    back = np.mean(backing[:n], axis=1)
    back_mid = frame_level(filtered(back, rate, (1300, 3600), 'bandpass'), rate)
    back_all = frame_level(back, rate)
    lead_mid = frame_level(filtered(vocal[:n], rate, (1300, 3600), 'bandpass'), rate)
    lead_all = frame_level(vocal[:n], rate)
    valid = active & (back_all > -54)
    if not np.any(valid):
        return None
    return float(np.median(((back_mid - back_all) - (lead_mid - lead_all))[valid]))


def process_lead(vocal, rate, active, info, profile, backing):
    f0 = info['median_pitch_hz']
    highpass = float(np.clip(.36 * f0 if f0 else 82., 56, 105))
    dry = filtered(vocal, rate, highpass, 'highpass')
    level = frame_level(dry, rate, .045)
    reference = np.median(level[active])
    correction = np.clip(.34 * (reference - level), -profile.ride_db, profile.ride_db)
    correction *= smoothstep((level - reference + 28) / 16)
    correction = gaussian_filter1d(correction, 5.0, mode='nearest')
    dry *= gain(frame_curve(correction, rate, len(dry)))

    dry, body, _ = control_band(dry, rate, (220, 530), active, 1.8)
    dry, bite, _ = control_band(dry, rate, (2500, 4600), active, 2.3)
    level = frame_level(dry, rate, .020)
    threshold = np.percentile(level[active], 62) - 1.8
    over = level - threshold
    # Six-decibel soft knee around the threshold.
    above = np.where(over > 3., over, np.maximum(0., over + 3.) ** 2 / 12)
    reduction = np.clip(above * (1 - 1 / profile.ratio), 0, profile.compression_db)
    release = float(np.clip(60000 / (info['bpm'] or 105) / 5, 72, 170))
    gr = follow(reduction, 15., release)
    dry *= gain(-frame_curve(gr, rate, len(dry)))

    overlap = backing_overlap(dry, backing, rate, active)
    presence = 0. if overlap is None else float(np.clip((overlap + 4.) * .15, 0, 1.25))
    if presence:
        dry += (gain(presence) - 1) * filtered(dry, rate, (1300, 3600), 'bandpass')
    deess_band = (4600, 9600) if f0 is not None and f0 < 315 else (5100, 10000)
    dry, deess, deess_frames = control_band(dry, rate, deess_band, active, 4.5, sibilance=True)
    return dry, {
        'high_pass_hz': round(highpass, 2),
        'gain_ride_peak_db': round(float(np.max(np.abs(correction))), 2),
        'dynamic_body_cut_peak_db': round(body, 2),
        'dynamic_presence_cut_peak_db': round(bite, 2),
        'compression_ratio': profile.ratio,
        'compressor_threshold_dbfs': round(float(threshold), 2),
        'compression_peak_db': round(float(np.max(gr)), 2),
        'compressor_release_ms': round(release, 1),
        'de_ess_hz': deess_band,
        'de_ess_peak_db': round(deess, 2),
        'de_ess_frames_above_0_6_db': deess_frames,
        'backing_mid_band_overlap_db': None if overlap is None else round(overlap, 2),
        'backing_adaptive_presence_db': round(presence, 2),
    }


def stereo_room(rate, length_s, predelay, color, early=None, reflection_scale=1.,
                diffusion_s=.078):
    """Decorrelated early reflections and damped diffusion, with unit IR energy."""
    size = round(rate * (length_s + predelay + .015))
    ir = np.zeros((size, 2))
    start = round(rate * predelay)
    t = np.arange(size - start) / rate
    rng = np.random.default_rng(7813)
    for channel, taps in enumerate(((.008, .021, .034, .056), (.012, .026, .043, .063))):
        raw = filtered(rng.standard_normal(len(t)), rate, color, 'lowpass')
        envelope = smoothstep((t - .013 * reflection_scale) / diffusion_s)
        envelope *= np.exp(-np.log(1000) * t / length_s)
        ir[start:, channel] = raw * envelope / (np.linalg.norm(raw * envelope) + 1e-12)
        if early is not None:
            ir[:, channel] *= np.sqrt(1 - early)
            normalization = np.linalg.norm([.23, -.16, .13, -.10])
        else:
            normalization = 1.
        for delay, amplitude in zip(taps, (.23, -.16, .13, -.10), strict=True):
            weight = amplitude if early is None else np.sqrt(early) * amplitude / normalization
            ir[start + round(rate * delay * reflection_scale), channel] += weight
        ir[:, channel] /= np.linalg.norm(ir[:, channel])
    return ir


def phrase_sends(phrases, length, rate, profile):
    lift = np.ones(length)
    throws = np.zeros(length)
    used = 0
    for index, (start, end) in enumerate(phrases):
        gap = (phrases[index + 1][0] - end) / rate if index + 1 < len(phrases) else 1.
        seconds = min(.26, (end - start) / rate * .32)
        begin = end - round(seconds * rate)
        if end <= begin:
            continue
        x = np.linspace(0., 1., end - begin)
        window = smoothstep(x / .42) * (1 - smoothstep((x - .83) / .17))
        space = .30 + .70 * np.clip(gap / .30, 0, 1)
        lift[begin:end] = gain(profile.phrase_lift_db * space * window)
        if profile.delay_db is not None and gap >= .115:
            throws[begin:end] = window
            used += 1
    return lift, throws, used


def space(dry, rate, phrases, info, profile, space_scale, backing_overlap_db):
    bpm = info['bpm']
    beat = 60 / (bpm or 100)
    predelay = np.clip(profile.predelay_ms / 1000 * (beat / .60) ** .45, .012, .085)
    decay = np.clip(profile.decay_s * (beat / .60) ** .27, .43, 3.1)
    lag = round(beat * profile.delay_beats * rate)
    crowding = np.clip(backing_overlap_db or 0., 0., 12.)
    reverb_db = profile.reverb_db - max(0, info['notes_or_onsets_per_second'] - 2.45) * 1.7 - .22 * crowding
    color = 5000 if profile.decay_s > 1.4 else 6200
    ir = stereo_room(rate, decay, predelay, color)
    length = len(dry) + max(len(ir), lag * 3 + round(.12 * rate) if profile.delay_db is not None else 0)
    lift, throws, count = phrase_sends(phrases, len(dry), rate, profile)
    wet_input = filtered(filtered(dry, rate, 190, 'highpass'), rate, color + 1800, 'lowpass') * lift
    field = np.zeros((length, 2))
    echo = np.zeros_like(field)
    if space_scale > 0:
        for channel in range(2):
            result = signal.fftconvolve(wet_input, ir[:, channel])
            field[:len(result), channel] = result * space_scale * gain(reverb_db)
        if count:
            feed = filtered(filtered(dry, rate, 290, 'highpass'), rate, 3800, 'lowpass') * throws
            for number in (1, 2, 3):
                start = lag * number
                amount = space_scale * gain(profile.delay_db) * .43 ** (number - 1)
                side = (number - 1) % 2
                echo[start:start + len(feed), side] += amount * feed
                echo[start:start + len(feed), 1 - side] += .34 * amount * feed

    level = frame_level(np.pad(dry, (0, length - len(dry))), rate, .026)
    vocal_level = np.percentile(frame_level(dry, rate), 80)
    request = profile.duck_db * smoothstep((level - (vocal_level - 24)) / 20)
    # Move the sidechain ahead by two frames so consonants arrive over a clear return.
    request = np.r_[request[2:], 0., 0.]
    ducker = follow(request, 13., 124.)
    wet_gain = gain(-frame_curve(ducker, rate, length))[:, None]
    return field * wet_gain, echo * wet_gain, {
        'reverb_pre_delay_ms': round(predelay * 1000, 2),
        'reverb_design_rt60_seconds': round(decay, 3),
        'reverb_send_db': round(reverb_db, 2) if space_scale else None,
        'reverb_damping_filter_hz': color,
        'ducking_peak_db': round(float(np.max(ducker)), 2) if space_scale else 0.,
        'phrase_end_delay_sends': count if space_scale else 0,
        'delay_first_repeat_ms': round(1000 * lag / rate, 2) if count and space_scale else None,
        'delay_used_bpm': (bpm or 100) if count and space_scale else None,
        'delay_bpm_assumed': bpm is None and bool(count and space_scale),
        'space_scale': space_scale,
    }
