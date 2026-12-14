"""Render an authored Song Project through the repository's existing vocal chain."""

import argparse
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

from render_backing import RATE, backing_audio
from song_project import ROOT, arrangement_midi, lead_sheet, read_project, voicevox, write_json

sys.path[:0] = [str(ROOT / name / 'scripts') for name in ('zundamon-vocal-performance', 'zundamon-singing-effects')]
from render_performance import Render, command_parser, engine_session, native_query, synthesize
from audio_io import ffmpeg, load_audio, matched_levels, meters, pcm_options, write_audio
from context import analyze, gain
from dsp import PROFILES, process_lead
from performance import apply_plan
from plan_dsp import sound_metrics, sum_tracks
from score import compile_score, midi_bytes
from song_fx import plate_return

CREDIT = 'VOICEVOX:ずんだもん'


def file_hash(path):
    with path.open('rb') as handle:
        return sha256(handle.read()).hexdigest()


def constant_loudness(audio, lufs):
    measured = meters(audio, RATE)['integrated_lufs']
    if measured is None:
        raise ValueError('Vocal or backing was too quiet to meter')
    return audio * gain(lufs - measured)


def review_plan(score):
    # An identical conservative performance policy is used for every condition.
    # Shape the interior of each phrase and leave the score's releases and timing intact.
    curve = [[0., -.22], [.42, .55], [.78, .2], [1., -.24]]
    return {'pcenter': 'engine', 'phrases': [{'first': row['first'], 'last': row['last'],
                                             'gain_curve': curve}
                                            for row in score['phrases'] if len(row['notes']) > 1]}


def stem(path, audio):
    temporary = path.with_suffix('.tmp.flac')
    try:
        ffmpeg(['-y', '-v', 'error', *pcm_options(audio, RATE), '-c:a', 'flac',
                '-sample_fmt', 's32', '-bits_per_raw_sample', '24', '-compression_level', '4',
                '-metadata', f'artist={CREDIT}', str(temporary)], audio=audio)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def save_lyrics(project, folder):
    phrases = {item['id']: item for item in project['phrases']}
    sections = {item['id']: item for item in project['sections']}
    rows = [f'# {project["title"]}', '', '**음성 · VOICEVOX:ずんだもん**', '',
            '| 구간 | 日本語 | 한국어 |', '| --- | --- | --- |']
    def cell(text):
        return str(text).replace('|', '\\|').replace('\n', '<br>')

    for lyric in project['lyrics']:
        section = sections[phrases[lyric['phrase_id']]['section_id']]
        rows.append('| ' + ' | '.join(map(cell, (section['label'], lyric['ja'], lyric.get('ko', '')))) + ' |')
    (folder / 'lyrics.md').write_text('\n'.join(rows) + '\n', encoding='utf-8')


def premaster(dry, backing, score):
    analysis, active, _ = analyze(dry, RATE, score)
    lead, mixes = process_lead(dry, RATE, active, analysis, PROFILES['clean'], None)
    plate, effect = plate_return(lead)
    center = np.repeat(lead[:, None], 2, axis=1)
    voice = constant_loudness(sum_tracks([center, plate * .28]), -23.)
    return sum_tracks([voice, backing]), mixes, effect


def write_mix(song, path, target):
    trims, level = matched_levels([song], RATE, target)
    write_audio(path, song * trims[0], RATE, CREDIT)
    decoded = load_audio(path, RATE, 2)
    return round(len(decoded) / RATE, 4), {**meters(decoded, RATE), **sound_metrics(decoded, RATE)}, level


def remaster_from_stems(folder, target):
    # A quieter review gain can be set without another lossy encoding pass or engine run.
    import json

    dry = load_audio(folder / 'lead-dry.flac', RATE, 1)
    backing = load_audio(folder / 'backing.flac', RATE, 2)
    score = json.loads((folder / 'score.json').read_text(encoding='utf-8'))
    report_path = folder / 'render.json'
    report = json.loads(report_path.read_text(encoding='utf-8'))
    song, _, _ = premaster(dry, backing, score)
    seconds, reading, level = write_mix(song, folder / 'mix.mp3', target)
    report.update(seconds=seconds, mix=reading, headroom_bounded_target=level,
                  paired_review_target_lufs=target)
    report['artifact_sha256']['mix.mp3'] = file_hash(folder / 'mix.mp3')
    write_json(report_path, report)
    return reading


def render_project(project, run, folder, target=-17, *, backing_path=None):
    info = run.info
    score, mapping = voicevox(project, run.rate)
    accompaniment = backing_audio(project) if backing_path is None else load_audio(backing_path, RATE, 2)
    compiled = compile_score(score, run.rate)
    planned_seconds = sum(row['frame_length'] for row in compiled['notes']) / run.rate
    if backing_path is not None and abs(len(accompaniment) / RATE - planned_seconds) > .12:
        raise ValueError('Backing and VOICEVOX score lengths differ by more than 120 ms. Export the same timeline.')
    plan = review_plan(score)
    query, delivery = apply_plan(native_query(run, compiled), score, compiled, run.rate, plan)
    dry_stereo = synthesize(run, query)
    dry = dry_stereo[:, 0]
    backing = constant_loudness(accompaniment, -24.)
    song, mixes, effect = premaster(dry, backing, score)

    folder.mkdir(parents=True, exist_ok=True)
    seconds, reading, level = write_mix(song, folder / 'mix.mp3', target)
    stem(folder / 'lead-dry.flac', dry)
    stem(folder / 'backing.flac', backing)
    write_json(folder / 'project.json', project)
    write_json(folder / 'score.json', score)
    write_json(folder / 'note-map.json', mapping)
    write_json(folder / 'performance-plan.json', plan)
    (folder / 'melody.mid').write_bytes(midi_bytes(score))
    (folder / 'arrangement.mid').write_bytes(arrangement_midi(project))
    (folder / 'lead-sheet.musicxml').write_bytes(lead_sheet(project))
    save_lyrics(project, folder)

    report = {'engine': info, 'target_lufs': target, 'headroom_bounded_target': level, 'credit': CREDIT,
              'seconds': seconds, 'mix': reading,
              'performance_limited': delivery.get('limited', []), 'lead_processing': mixes,
              'effect': effect, 'plate_return_gain': .28, 'mix_profile': 'clean (lead insert only)',
              'lead_target_lufs': -23, 'backing_target_lufs': -24,
              'artifact_sha256': {name: file_hash(folder / name) for name in ('mix.mp3', 'lead-dry.flac', 'backing.flac')}}
    if backing_path is not None:
        report['backing_source'] = {'file': backing_path.name, 'sha256': file_hash(backing_path),
                                    'seconds': round(len(accompaniment) / RATE, 5),
                                    'voicevox_first_beat_seconds': compiled['notes'][0]['frame_length'] / run.rate,
                                    'authored_first_beat_seconds': score['leading_seconds']}
    write_json(folder / 'render.json', report)
    return report


def main():
    parser = command_parser(__doc__)
    parser.add_argument('project', type=Path)
    parser.add_argument('--backing', type=Path, help='Optional aligned WAV or other FFmpeg-supported instrumental')
    parser.add_argument('--target-lufs', type=float, default=-17)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    project = read_project(args.project)
    if args.project.resolve() == (args.out / 'project.json').resolve():
        parser.error('Use a separate output folder')
    if args.backing and args.backing.resolve() in {
        (args.out / name).resolve() for name in ('backing.flac', 'mix.mp3', 'lead-dry.flac')
    }:
        parser.error('Use a separate output folder for renders that load an existing backing')
    with engine_session(args.engine, args.engine_exe, args.out / 'engine.log') as engine:
        info = engine.inspect(args.style, args.teacher)
        render_project(project, Render(engine, info, args.out / '.voicevox-cache'), args.out, args.target_lufs,
                       backing_path=args.backing)


if __name__ == '__main__':
    main()
