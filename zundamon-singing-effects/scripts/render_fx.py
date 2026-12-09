"""Render arranged VOICEVOX singing effects and matched A/B files."""

import argparse
from contextlib import nullcontext
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.signal import resample_poly


ROOT = Path(__file__).resolve().parents[2]
for package in ('zundamon-vocal-tuning', 'zundamon-vocal-mixing'):
    sys.path.insert(0, str(ROOT / package / 'scripts'))

from audio import read_wav
from audio_io import load_audio, matched_levels, meters, write_audio
from context import analyze, db, rms
from engine import engine_session
from score import compile_score
from song_fx import RATE, answer_part, delay_throw, harmony_parts, plate_return, vocal_stem


CREDIT = 'VOICEVOX:ずんだもん'
MODES = ('harmony', 'three-part', 'response', 'delay-throw', 'plate')


def synthesize(engine, singer, score):
    compiled = compile_score(score, singer['frame_rate'])
    query = engine.request('sing_frame_audio_query', compiled, style=singer['teacher']['id'])
    query.update(outputStereo=False, volumeScale=.82)
    rate, samples = read_wav(engine.request('frame_synthesis', query, style=singer['style']['id']))
    divisor = math.gcd(rate, RATE)
    return resample_poly(samples, RATE // divisor, rate // divisor)


def add_parts(engine, singer, score, lead, mode, side):
    names = {'response': answer_part(score)} if mode == 'response' else harmony_parts(
        score, stack=mode == 'three-part', side=-1 if side == 'lower' else 1)
    positions = (
        {'lower': (-8.5, -.56, 13), 'upper': (-10., .56, 21)}
        if mode == 'three-part' else {'lower': (-6.5, -.31, 12), 'upper': (-6.5, .31, 12)}
    )
    stems = {}
    for name, notes in names.items():
        layer = synthesize(engine, singer, {**score, 'notes': notes})
        stems[name] = vocal_stem(layer, lead, *positions.get(name, (-3.5, .39, 0)))
    length = max(len(lead), *(len(layer) for layer in stems.values()))
    return sum(pad(layer, length) for layer in stems.values()), names, stems


def pad(layer, length):
    return np.pad(layer, ((0, length - len(layer)), (0, 0)))


def build(args, score):
    layered = args.mode in {'harmony', 'three-part', 'response'}
    needs_engine = layered or args.dry is None
    if args.engine_exe and not needs_engine:
        raise ValueError('An engine is only needed when synthesizing the lead or backing voices')
    session = (engine_session(args.engine, args.engine_exe, args.out / 'engine.log')
               if needs_engine else nullcontext())
    with session as engine:
        singer = engine.inspect() if needs_engine else None
        if args.dry:
            lead = load_audio(args.dry, RATE, 1)
            if 'notes' in score:
                total_beats = sum(note['beats'] for note in score['notes'])
                end = score.get('leading_seconds', .24) + total_beats * 60 / score['tempo']
                end += score.get('trailing_seconds', .18)
                if abs(len(lead) / RATE - end) > .12:
                    raise ValueError('Dry vocal and score durations differ by more than 120 ms')
        else:
            lead = synthesize(engine, singer, score)
        if not np.isfinite(lead).all() or not np.any(lead):
            raise ValueError('The lead is silent or invalid')
        if layered:
            result, parts, stems = add_parts(engine, singer, score, lead, args.mode, args.side)
            settings = {'parts': parts}
        else:
            if args.mode == 'delay-throw' and 'notes' not in score:
                tempo = score['tempo']
                _, _, phrases = analyze(lead, RATE, bpm=tempo)
                bounds = [[max(start, end - round(.29 * RATE)), end] for start, end in phrases]
                score = {**score, 'leading_seconds': 0., 'send_beats': [
                    [sample * tempo / (60 * RATE) for sample in span]
                    for span in bounds if span[1] - span[0] >= round(.05 * RATE)]}
            result, settings = delay_throw(lead, score) if args.mode == 'delay-throw' else plate_return(lead)
            stems = {}
    return lead, result, stems, settings, singer


def export(args, score):
    lead, effect, stems, settings, singer = build(args, score)
    length = max(len(lead), len(effect))
    lead = pad(np.repeat(lead[:, None], 2, axis=1), length)
    wet = pad(effect, length) * args.amount
    (dry_gain, mixed_gain), target = matched_levels((lead, lead + wet), RATE, -19.)
    tracks = {
        'original.mp3': lead * dry_gain,
        'effect.mp3': (lead + wet) * mixed_gain,
        'dry.wav': lead * dry_gain,
        'lead-stem.wav': lead * mixed_gain,
        'fx-stem.wav': wet * mixed_gain,
        'processed.wav': (lead + wet) * mixed_gain,
    }
    for name, layer in stems.items():
        tracks[f'{name}-stem.wav'] = pad(layer, length) * (args.amount * mixed_gain)
    for name, audio in tracks.items():
        write_audio(args.out / name, audio, RATE, CREDIT)
    report = {
        'mode': args.mode, 'credit': CREDIT, 'tempo': score.get('tempo'), 'amount': args.amount,
        'source': args.dry.name if args.dry else 'locally synthesized VOICEVOX',
        'engine': singer, 'target_lufs': round(target, 2),
        **settings,
        'original': meters(load_audio(args.out / 'original.mp3', RATE, 2), RATE),
        'effect': meters(load_audio(args.out / 'effect.mp3', RATE, 2), RATE),
        'fx_stem_relative_rms_db': round(float(db(rms(wet) / rms(lead))), 2),
    }
    (args.out / 'analysis.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(f'{args.mode} | {length / RATE:.2f}s | {target:.2f} LUFS', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('score', type=Path, nargs='?', help='JSON score aligned to the original vocal')
    parser.add_argument('--mode', choices=MODES, required=True)
    parser.add_argument('--dry', type=Path, help='Optional isolated lead WAV aligned to the score')
    parser.add_argument('--bpm', type=float, help='Tempo for a delay throw from a dry WAV without a score')
    parser.add_argument('--side', choices=('lower', 'upper'), default='lower', help='Harmony part direction')
    parser.add_argument('--amount', type=float, default=1.)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--engine', default='http://127.0.0.1:50021')
    parser.add_argument('--engine-exe', type=Path)
    args = parser.parse_args()
    if not .15 <= args.amount <= 1.6:
        parser.error('--amount must be between .15 and 1.6')
    outputs = {'original.mp3', 'effect.mp3', 'dry.wav', 'lead-stem.wav', 'fx-stem.wav',
               'processed.wav', 'lower-stem.wav', 'upper-stem.wav', 'response-stem.wav',
               'analysis.json', 'engine.log'}
    if any(source and source.resolve().parent == args.out.resolve() and source.name.lower() in outputs
           for source in (args.score, args.dry)):
        parser.error('An output would overwrite an input')
    try:
        if args.score:
            score = json.loads(args.score.read_text(encoding='utf-8-sig'))
            if args.bpm is not None:
                score['tempo'] = args.bpm
            compile_score(score, 93.75)
        elif args.dry and args.mode == 'plate':
            score = {}
        elif args.dry and args.mode == 'delay-throw' and args.bpm is not None:
            score = {'tempo': args.bpm}
        else:
            raise ValueError('Supply a JSON score, or use --dry for plate and --dry plus --bpm for delay-throw')
        if 'tempo' in score and not 35 <= score['tempo'] <= 280:
            raise ValueError('Tempo must lie in [35, 280] BPM')
        args.out.mkdir(parents=True, exist_ok=True)
        export(args, score)
    except (ValueError, OSError, KeyError, RuntimeError, TypeError, OverflowError) as error:
        parser.exit(1, f'{parser.prog}: {error}\n')


if __name__ == '__main__':
    main()
