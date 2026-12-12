"""Mix a dry Zundamon vocal with melody-aware dynamics and ambience."""

import argparse
import json
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

import numpy as np

from audio_io import load_audio, matched_levels, meters, write_audio
from context import analyze, db, frame_level, gain, rms
from dsp import PROFILES, choose_profile, process_lead, space
from mix_plan import RESERVED, validate_plan
from plan_dsp import masking, padded, render_plan, sound_metrics, sum_tracks, tonal_balance


RATE = 48000
CREDIT = 'VOICEVOX:ずんだもん'


def stereo(mono, length):
    return np.repeat(np.pad(mono, (0, length - len(mono)))[:, None], 2, axis=1)


def pad(samples, length):
    return np.pad(samples, ((0, length - len(samples)), (0, 0)))


def backing_gain(vocal, backing, active, rate, lead_db):
    n = min(len(vocal), len(backing))
    vocal_levels = frame_level(vocal[:n], rate)
    backing_levels = frame_level(np.sqrt(np.mean(backing[:n] ** 2, axis=1)), rate)
    selected = active[:len(vocal_levels)] & (backing_levels > -63)
    if not np.any(selected):
        return 0.
    wanted = np.median(vocal_levels[selected] - backing_levels[selected]) - lead_db
    return float(np.clip(wanted, -24, 12))


def save_report(path, report):
    with NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, suffix='.tmp',
                            delete=False, newline='\n') as handle:
        temporary = Path(handle.name)
        json.dump(report, handle, indent=2, ensure_ascii=False, allow_nan=False)
        handle.write('\n')
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def run(args):
    dry = load_audio(args.vocal, RATE, 1)
    back = load_audio(args.backing, RATE, 2) if args.backing else None
    score = json.loads(args.score.read_text(encoding='utf-8-sig')) if args.score else None
    info, active, phrases = analyze(dry, RATE, score, args.bpm)
    if args.plan or args.analyze_only:
        run_planned(args, dry, back, info, active)
        return
    chosen = choose_profile(info) if args.mode == 'auto' else args.mode
    profile = PROFILES[chosen]
    lead, processing = process_lead(dry, RATE, active, info, profile, back)
    reverb, delay, effects = space(lead, RATE, phrases, info, profile, args.space,
                                  processing['backing_mid_band_overlap_db'])
    length = len(reverb)
    lead = stereo(lead, length)
    original = stereo(dry, length)
    mixed = lead + reverb + delay
    (original_gain, vocal_gain), level = matched_levels((original, mixed), RATE, args.target_lufs)
    stems = {
        'dry-reference.wav': original * original_gain,
        'lead-clean.wav': lead * vocal_gain,
        'reverb.wav': reverb * vocal_gain,
        'delay.wav': delay * vocal_gain,
        'vocal-mixed.wav': mixed * vocal_gain,
    }
    listening_pair = ('dry-reference.wav', 'vocal-mixed.wav')
    backing_fader = None
    if back is not None:
        backing_fader = backing_gain(lead[:len(dry), 0] * vocal_gain, back, active, RATE, args.lead_db)
        song_length = max(len(back), length)
        backing_stem = pad(back, song_length) * gain(backing_fader)
        first = pad(stems[listening_pair[0]], song_length) + backing_stem
        second = pad(stems[listening_pair[1]], song_length) + backing_stem
        # One trim for the two song mixes preserves the backing level.
        peaks = [meters(take, RATE)['true_peak_dbtp'] for take in (first, second)]
        trim = gain(min(0, -1.20 - max(peaks)))
        listening_pair = ('song-dry-reference.wav', 'song-mix.wav')
        stems.update({listening_pair[0]: first * trim, listening_pair[1]: second * trim})
    checked = {name: meters(stems[name], RATE) for name in
               dict.fromkeys(['dry-reference.wav', 'vocal-mixed.wav', *listening_pair])}
    wet = stems['reverb.wav'] + stems['delay.wav']
    tail = wet[phrases[-1][1]:]
    wet_during = wet[:len(dry)]
    side = .5 * (stems['vocal-mixed.wav'][:, 0] - stems['vocal-mixed.wav'][:, 1])
    report = {
        'credit': args.credit,
        'input_vocal': args.vocal.name,
        'input_backing': args.backing.name if args.backing else None,
        'mode_requested': args.mode,
        'mode_used': chosen,
        'sample_rate': RATE,
        'input_seconds': round(len(dry) / RATE, 4),
        'vocal_stem_seconds': round(length / RATE, 4),
        'context': info,
        'lead': processing,
        'ambience': effects,
        'comparison': {
            'target_lufs': args.target_lufs,
            'matched_solo_lufs': round(level, 2),
            'backing_fader_db': None if backing_fader is None else round(backing_fader, 2),
            'vocal_fx_to_center_db': round(float(db(rms(wet_during) / max(rms(stems['lead-clean.wav'][:len(dry)]), 1e-9))), 2),
            'fx_peak_after_last_phrase_dbfs': round(float(db(np.max(np.abs(tail), initial=0))), 2),
            'stereo_side_rms_dbfs': round(float(db(rms(side))), 2),
            'outputs': checked,
            'mp3_order': list(listening_pair) if args.compare else [],
        },
    }
    args.out.mkdir(parents=True, exist_ok=True)
    outputs = {*stems, 'analysis.json', *(['compare.mp3'] if args.compare else [])}
    sources = {path.resolve() for path in (args.vocal, args.backing, args.score) if path is not None}
    if sources.intersection((args.out / name).resolve() for name in outputs):
        raise ValueError('An output path would overwrite one of the input files')
    for name, audio in stems.items():
        write_audio(args.out / name, audio, RATE, args.credit)
    if args.compare:
        compare = np.concatenate((stems[listening_pair[0]], np.zeros((round(.40 * RATE), 2)),
                                  stems[listening_pair[1]]))
        write_audio(args.out / 'compare.mp3', compare, RATE, args.credit)
    save_report(args.out / 'analysis.json', report)
    print(f'{args.out} | {chosen} | vocal {level:.2f} LUFS | {len(phrases)} phrases', flush=True)


def planned_inputs(dry, back, stem_options):
    tracks = {'lead': stereo(dry, len(dry))}
    if back is not None:
        tracks['backing'] = back
    paths = []
    for option in stem_options:
        name, separator, value = option.partition('=')
        if not separator or not value or not re.fullmatch(r'[a-z][a-z0-9_-]{0,30}', name):
            raise ValueError('--stem needs NAME=PATH with a lower-case track name')
        if name in RESERVED or name in tracks:
            raise ValueError(f'--stem track name is reserved or duplicated: {name}')
        path = Path(value)
        tracks[name] = load_audio(path, RATE, 2)
        paths.append(path)
    return tracks, paths


def track_metrics(audio, rate):
    return {**meters(audio, rate), **sound_metrics(audio, rate), 'seconds': round(len(audio) / rate, 4)}


def render_outputs(tracks, layers, inputs, target):
    length = max(map(len, tracks.values()))
    dry_vocal = sum_tracks([audio for name, audio in inputs.items() if name != 'backing'])
    returns = {kind: tracks.get(kind + '_return', np.zeros((0, 2))) for kind in ('reverb', 'delay')}
    vocal = padded(sum_tracks([tracks['vocal_bus'], *returns.values()]), length)
    dry_vocal = padded(dry_vocal, length)
    if 'backing' in tracks:
        dry_song = sum_tracks([dry_vocal, inputs['backing']])
        wet_song = sum_tracks([vocal, tracks['backing']])
        pairs = (dry_song, wet_song)
        review = ('song-dry-reference.wav', 'song-mix.wav')
    else:
        pairs = (dry_vocal, vocal)
        review = ('dry-reference.wav', 'vocal-mixed.wav')
    (a_gain, b_gain), review_lufs = matched_levels(pairs, RATE, target)
    # Keep every exported component in PCM range and preserve linear stem sums.
    a_peak = np.max(np.abs(dry_vocal)) * a_gain
    b_peak = max(np.max(np.abs(item), initial=0.)
                 for item in (vocal, layers, *returns.values(), *tracks.values())) * b_gain
    trim = min(1., float(gain(-.3)) / max(a_peak, b_peak, 1e-9))
    a_gain *= trim
    b_gain *= trim
    review_lufs += float(db(trim))
    stems = {'dry-reference.wav': dry_vocal * a_gain, 'vocal-mixed.wav': vocal * b_gain,
             'lead-clean.wav': padded(tracks['lead'], length) * b_gain,
             'vocal-bus.wav': padded(tracks['vocal_bus'], length) * b_gain}
    stems.update({kind + '.wav': padded(audio, length) * b_gain for kind, audio in returns.items()})
    if len(layers):
        stems['supporting-vocals.wav'] = padded(layers, length) * b_gain
    if 'backing' in tracks:
        stems.update({'backing-mixed.wav': padded(tracks['backing'], length) * b_gain,
                      review[0]: dry_song * a_gain, review[1]: wet_song * b_gain})
    return stems, review, review_lufs, (a_gain, b_gain)


def run_planned(args, dry, back, info, active):
    inputs, sources = planned_inputs(dry, back, args.stem)
    report = {'credit': args.credit, 'sample_rate': RATE, 'context': info,
              'input_metrics': {name: track_metrics(audio, RATE) for name, audio in inputs.items()},
              'lead_active_band_balance': tonal_balance(inputs['lead'], RATE, active),
              'masking_input': masking(inputs['lead'], back, RATE, active)}
    stems = {}
    if not args.analyze_only:
        plan = json.loads(args.plan.read_text(encoding='utf-8-sig'))
        validate_plan(plan, set(inputs), info['bpm'], max(map(len, inputs.values())) / RATE)
        tracks, layers, processing = render_plan(plan, inputs, RATE, info['bpm'])
        stems, review, level, (a_gain, b_gain) = render_outputs(tracks, layers, inputs, args.target_lufs)
        report.update({'plan': plan, 'processing': processing,
                       'masking_processed': masking(tracks['lead'], tracks.get('backing'), RATE, active),
                       'comparison': {'target_lufs': args.target_lufs, 'matched_review_lufs': round(level, 2),
                                      'reference_trim_db': round(float(db(a_gain)), 2),
                                      'mix_trim_db': round(float(db(b_gain)), 2),
                                      'outputs': {name: track_metrics(stems[name], RATE) for name in
                                                  dict.fromkeys(['dry-reference.wav', 'vocal-mixed.wav', *review])},
                                      'mp3_order': list(review) if args.compare else []}})
        if args.compare:
            stems['compare.mp3'] = np.concatenate((stems[review[0]], np.zeros((round(.40 * RATE), 2)), stems[review[1]]))
    sources.extend(path for path in (args.vocal, args.backing, args.score, args.plan) if path is not None)
    source_paths = {path.resolve() for path in sources}
    if source_paths.intersection((args.out / name).resolve() for name in {*stems, 'analysis.json'}):
        raise ValueError('An output path would overwrite one of the input files')
    args.out.mkdir(parents=True, exist_ok=True)
    for name, audio in stems.items():
        write_audio(args.out / name, audio, RATE, args.credit)
    save_report(args.out / 'analysis.json', report)
    print(f'{args.out} | {"analysis only" if args.analyze_only else "mix plan"}', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('vocal', type=Path, help='Isolated vocal file supported by FFmpeg')
    parser.add_argument('--score', type=Path, help='Optional score JSON from zundamon-vocal-tuning')
    parser.add_argument('--backing', type=Path, help='Optional time-aligned instrumental')
    parser.add_argument('--mode', choices=('auto', *PROFILES), default='auto')
    parser.add_argument('--bpm', type=float, help='Tempo override for the effects')
    parser.add_argument('--space', type=float, default=1., help='Reverb and delay return scale, 0 to 1.6')
    parser.add_argument('--lead-db', type=float, default=1.5, help='Desired lead gain over active backing')
    parser.add_argument('--target-lufs', type=float, default=-20., help='Matched solo review loudness')
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--compare', action='store_true', help='Export dry-then-mixed MP3')
    parser.add_argument('--credit', default=CREDIT)
    method = parser.add_mutually_exclusive_group()
    method.add_argument('--plan', type=Path, help='Render an ordered JSON mix plan')
    method.add_argument('--analyze-only', action='store_true', help='Write input diagnostics for mix planning')
    parser.add_argument('--stem', action='append', default=[], metavar='NAME=PATH',
                        help='Aligned existing supporting vocal stem (repeatable with --plan or --analyze-only)')
    args = parser.parse_args()
    ranges = [('bpm', 30, 300), ('space', 0, 1.6), ('lead_db', -12, 14), ('target_lufs', -36, -12)]
    for name, lower, upper in ranges:
        value = getattr(args, name)
        if value is not None and not lower <= value <= upper:
            parser.error(f'--{name.replace("_", "-")} must lie in [{lower}, {upper}]')
    if args.stem and not (args.plan or args.analyze_only):
        parser.error('--stem requires --plan or --analyze-only')
    if args.analyze_only and args.compare:
        parser.error('--compare requires a render')
    try:
        run(args)
    except (KeyError, TypeError, ValueError, OSError, RuntimeError) as error:
        parser.exit(1, f'{parser.prog}: {error}\n')


if __name__ == '__main__':
    main()
