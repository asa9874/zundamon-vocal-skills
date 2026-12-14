"""Synthesize a separate VOICEVOX performance for each effect and render MP3 pairs."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy.signal import resample_poly

from vocal_fx import CREDIT, PRESETS, RATE, apply_region, parse_effect
from audio_io import load_audio, matched_levels, meters, write_audio
from context import db, rms
from render_demo import write_json


TUNER = Path(__file__).resolve().parents[2] / 'zundamon-vocal-tuning' / 'scripts'
sys.path.insert(0, str(TUNER))

from audio import read_wav
from engine import engine_session
from score import compile_score


def speech(engine, scene, style):
    lines = scene.get('lines', [scene['text']])
    gap = np.zeros(round(scene.get('gap_seconds', .18) * 24000))
    chunks, bounds, cursor = [], [], 0
    for line in lines:
        query = engine.request('audio_query', {}, style=style, params={'text': line})
        query.update(scene.get('voice', {}))
        query.update(outputSamplingRate=24000, outputStereo=False,
                     prePhonemeLength=.08, postPhonemeLength=.12)
        rate, samples = read_wav(engine.request('synthesis', query, style=style))
        if rate != 24000:
            raise ValueError('Expected the requested 24 kHz speech waveform')
        chunks.extend((samples, gap))
        bounds.append((cursor, cursor + len(samples)))
        cursor += len(samples) + len(gap)
    region = None
    if 'target' in scene:
        start, end = bounds[scene['target']]
        limit = scene.get('target_limit_seconds')
        if limit is not None:
            end = min(end, start + round(limit * rate))
        region = (round(start * RATE / rate), round(end * RATE / rate))
    return rate, np.concatenate(chunks[:-1]), region


def singing(engine, scene, singer):
    score = compile_score({
        'tempo': scene['bpm'],
        'notes': [{'kana': kana, 'midi': midi, 'beats': beats}
                  for kana, midi, beats in scene['notes']],
    }, singer['frame_rate'])
    query = engine.request('sing_frame_audio_query', score, style=singer['teacher']['id'])
    query.update(outputStereo=False, volumeScale=.8)
    rate, samples = read_wav(engine.request('frame_synthesis', query, style=singer['style']['id']))
    return rate, samples, None


def render_pair(folder, scene, rate, samples, region):
    divisor = math.gcd(rate, RATE)
    mono = resample_poly(samples, RATE // divisor, rate // divisor)
    source = np.repeat(mono[:, None], 2, axis=1)
    stages = [parse_effect(spec) for spec in scene['fx']]
    bpm = scene.get('bpm', 120)
    wet, aligned, offset = apply_region(source, stages, bpm, region)
    (dry_gain, wet_gain), target = matched_levels((source, wet), RATE, -19.)

    report = {}
    for name, audio in (('original', source * dry_gain), ('effect', wet * wet_gain)):
        path = folder / f'{name}.mp3'
        write_audio(path, audio, RATE, CREDIT)
        decoded = load_audio(path, RATE, 2)
        report[name] = {'seconds': round(len(decoded) / RATE, 3), **meters(decoded, RATE)}

    return {
        'text': scene['text'],
        'source_pcm_sha256': hashlib.sha256(np.asarray(samples, dtype='<f4').tobytes()).hexdigest(),
        'bpm': bpm,
        'effects': [{'name': name, **settings} for name, settings in stages],
        'region_seconds': [round(point / RATE, 3) for point in region] if region else None,
        'source_start_offset_seconds': round(offset / RATE, 3),
        'target_lufs': round(target, 2),
        'difference_rms_relative_to_original_db': round(float(db(
            rms(wet * wet_gain - aligned * dry_gain) / rms(aligned * dry_gain))), 2),
        **report,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('recipes', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--engine', default='http://127.0.0.1:50021')
    parser.add_argument('--engine-exe', type=Path)
    args = parser.parse_args()
    scenes = json.loads(args.recipes.read_text(encoding='utf-8-sig'))
    if set(scenes) != set(PRESETS) | {'radio-echo'}:
        parser.error('Recipes must cover each preset and the radio-echo combination')

    args.out.mkdir(parents=True, exist_ok=True)
    with engine_session(args.engine, args.engine_exe, args.out / 'engine.log') as engine:
        speaker = next(item for item in engine.request('speakers') if item['name'] == 'ずんだもん')
        styles = {style['name']: style['id'] for style in speaker['styles']}
        singer = engine.inspect() if any('notes' in scene for scene in scenes.values()) else None
        version = engine.request('version')
        report = {}
        for name, scene in scenes.items():
            if 'notes' in scene:
                voice = {'mode': 'singing', 'style': singer['style'], 'teacher': singer['teacher_character']}
                recording = singing(engine, scene, singer)
            else:
                style = scene.get('style', 'ノーマル')
                voice = {'mode': 'speech', 'style': style, 'id': styles[style]}
                recording = speech(engine, scene, styles[style])
            report[name] = {'voice': voice, **render_pair(args.out / name, scene, *recording)}
            print(f'{name}: {report[name]["original"]["seconds"]:.2f}s → '
                  f'{report[name]["effect"]["seconds"]:.2f}s', flush=True)
    write_json(args.out / 'verification.json', {'credit': CREDIT, 'engine_version': version, 'scenes': report})


if __name__ == '__main__':
    main()
