"""Render matched strong-effect demonstrations from a single vocal performance."""

import argparse
import json
from pathlib import Path

import numpy as np

from vocal_fx import CREDIT, PRESETS, RATE, apply_region, parse_effect, read_bpm
from audio_io import load_audio, matched_levels, meters, write_audio
from context import analyze, db, rms
from dsp import smoothstep


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def montage(folder, stem, selections):
    chunks, chapters = [], []
    elapsed = 0
    gap = np.zeros((round(.38 * RATE), 2))
    for name, audio in selections:
        chapters.append({'seconds': round(elapsed / RATE, 4), 'name': name})
        chunks.extend((audio, gap))
        elapsed += len(audio) + len(gap)
    write_audio(folder / f'{stem}.mp3', np.concatenate(chunks[:-1]), RATE, CREDIT)
    write_json(folder / f'{stem}-chapters.json', chapters)


def preview(folder, stem, source, recipes, bpm):
    rendered = []
    for name, specs, region in recipes:
        audio, _, _ = apply_region(source, [parse_effect(spec) for spec in specs], bpm, region)
        length = min(len(audio) // 2, round(.024 * RATE))
        if length:
            audio = audio.copy()
            audio[:length] *= np.linspace(0, 1, length)[:, None]
            audio[-length:] *= np.linspace(1, 0, length)[:, None]
        rendered.append((name, audio))
    gains, _ = matched_levels([audio for _, audio in rendered], RATE, -19)
    montage(folder, stem, ((name, audio * gain) for (name, audio), gain in zip(rendered, gains, strict=True)))


def censor_target(audio, phrase_start):
    start = min(phrase_start + round(.42 * RATE), len(audio) - round(.12 * RATE))
    return max(0, start), min(len(audio), start + round(.43 * RATE))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('vocal', type=Path)
    parser.add_argument('--score', type=Path)
    parser.add_argument('--bpm', type=float)
    parser.add_argument('--dialogue', type=Path, help='Optional short spoken take for the video preview')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    source = load_audio(args.vocal, RATE, 2)
    bpm, bpm_source = read_bpm(args.bpm, args.score)
    _, _, phrases = analyze(np.mean(source, axis=1), RATE)
    start = phrases[min(1, len(phrases) - 1)][0]
    reverse_target = (start, min(len(source), start + round(.67 * RATE)))
    regions = {'censor': censor_target(source, phrases[0][0])}
    if reverse_target[1] - reverse_target[0] > .15 * RATE:
        regions['reverse'] = reverse_target
    specs = [(name, [name], regions.get(name)) for name in PRESETS]
    specs.append(('radio-echo', ['radio', 'bitcrush:bits=6,mix=.46', 'ping-pong:mix=.57'], None))

    presets = {'dry': (source, source, 0, [], None)}
    for name, chain, region in specs:
        stages = [parse_effect(spec) for spec in chain]
        signal, aligned, offset = apply_region(source, stages, bpm, region)
        presets[name] = (signal, aligned, offset, chain, region)
        print(f'{name}: {len(signal) / RATE:.2f}s', flush=True)
    volume, normalized = matched_levels([item[0] for item in presets.values()], RATE, -19)
    args.out.mkdir(parents=True, exist_ok=True)
    report = {'credit': CREDIT, 'source': args.vocal.name, 'bpm': bpm,
              'bpm_source': bpm_source, 'level_lufs': round(normalized, 2), 'versions': {}}
    gallery = {}
    for (name, (signal, aligned, offset, chain, region)), level in zip(presets.items(), volume, strict=True):
        audio = signal * level
        gallery[name] = audio
        write_audio(args.out / f'{name}.wav', audio, RATE, CREDIT)
        write_audio(args.out / f'{name}.mp3', audio, RATE, CREDIT)
        reference = aligned * volume[0]
        report['versions'][name] = {**meters(audio, RATE), 'duration': round(len(audio) / RATE, 4),
                                    'original_offset_seconds': offset / RATE, 'recipe': chain,
                                    'region_seconds': None if region is None else [s / RATE for s in region],
                                    'difference_rms_relative_to_dry_db': round(float(db(
                                        rms(audio - reference) / max(1e-9, rms(reference)))), 2)}
    montage(args.out, 'all-effects', gallery.items())

    # Compare the same up-front phrase against several high-contrast treatments.
    names = ('dry', 'giant', 'chipmunk', 'vocoder', 'radio', 'stutter')
    end = min(len(source), round(2.89 * RATE))
    edge = np.arange(end) / RATE
    envelope = smoothstep((edge[-1] - edge) / .022)
    clips = [gallery[name][:end] * envelope[:, None] for name in names]
    gains, _ = matched_levels(clips, RATE, -19.)
    montage(args.out, 'quick-contrast', ((name, clip * constant)
                                         for name, clip, constant in zip(names, clips, gains, strict=True)))
    start, end = phrases[-1]
    from_sample = max(start, end - round(2.38 * RATE))
    to_sample = min(len(source), end + round(.13 * RATE))
    fun = ('cartoon-wobble', 'tape', 'broken-signal', 'vinyl-stop', 'freeze', 'reverse-voice', 'ghost')
    preview(args.out, 'fun-preview', source[from_sample:to_sample],
            [('dry', [], None), *((name, [name], None) for name in fun)], bpm)

    dialogue = load_audio(args.dialogue, RATE, 2) if args.dialogue else source[:round(3.5 * RATE)]
    _, _, spoken = analyze(np.mean(dialogue, axis=1), RATE)
    names = ('walkie', 'pa-speaker', 'behind-door', 'underwater', 'helmet', 'whisper', 'announcer')
    video = [('dry', [], None), *((name, [name], None) for name in names),
             ('censor', ['censor'], censor_target(dialogue, spoken[0][0]))]
    preview(args.out, 'video-preview', dialogue, video, bpm)
    report['video_preview_source'] = args.dialogue.name if args.dialogue else args.vocal.name
    write_json(args.out / 'verification.json', report)


if __name__ == '__main__':
    main()
