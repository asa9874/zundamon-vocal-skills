"""Mix a dry Zundamon vocal with melody-aware dynamics and ambience."""

import argparse
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

from audio_io import load_audio, matched_levels, meters, write_audio
from context import analyze, db, frame_level, gain, rms
from dsp import PROFILES, choose_profile, process_lead, space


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
    args = parser.parse_args()
    ranges = [('bpm', 30, 300), ('space', 0, 1.6), ('lead_db', -12, 14), ('target_lufs', -36, -12)]
    for name, lower, upper in ranges:
        value = getattr(args, name)
        if value is not None and not lower <= value <= upper:
            parser.error(f'--{name.replace("_", "-")} must lie in [{lower}, {upper}]')
    try:
        run(args)
    except (KeyError, TypeError, ValueError, OSError, RuntimeError) as error:
        parser.exit(1, f'{parser.prog}: {error}\n')


if __name__ == '__main__':
    main()
