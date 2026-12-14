"""Render MIDI and Song Projects with catalogued SF2, SFZ and VST3 instruments."""

import argparse
from importlib.util import find_spec
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
import soundfile as sf

from samplers import render_sampler
from timeline import ROOT, RATE, compile_tracks, import_midi, onset, read_project, total_seconds, write_midi

HERE = Path(__file__).resolve().parent
CATALOG = HERE / 'catalog.json'
sys.path.insert(0, str(ROOT / 'zundamon-vocal-mixing' / 'scripts'))
from audio_io import meters, write_audio


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def json_report(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def resolve(path, root):
    resolved = (root / path).resolve()
    if not resolved.exists():
        raise FileNotFoundError(f'Instrument asset missing: {resolved}. Run setup.py or edit the catalog path.')
    return resolved


def render_vst(project, item, plug, root, frames):
    track, _, instrument, events, lanes, _ = item
    with TemporaryDirectory(prefix='zundamon-vst-') as directory:
        work = Path(directory)
        audio, midi = work / 'out.wav', work / 'input.mid'
        # Both exported and worker MIDI come from the same note/control events.
        write_midi(midi, project, [item], clock_midi=True)
        leading = project.get('leading_seconds', .24)
        pre_beats = leading * project['tempo_map'][0]['bpm'] / 60
        tempo = [[0, project['tempo_map'][0]['bpm']]] + [
            [row['beat'] + pre_beats, row['bpm']] for row in project['tempo_map'][1:]]
        duration_beats = project['end_beat'] + pre_beats + (frames / RATE - onset(project, project['end_beat'])) * tempo[-1][1] / 60
        request = {
            'plugin': str(plug), 'midi': str(midi), 'audio': str(audio), 'frames': frames,
            'tempo': tempo, 'clock_beats': duration_beats,
            'note_events': sum(event.kind in ('note_on', 'note_off', 'switch_on', 'switch_off') for event in events),
            'latency_samples': round(track['latency_ms'] * RATE / 1000) if 'latency_ms' in track else None,
            'settings': instrument.get('settings', {}),
            'automation': {name: [(round(onset(project, at) * RATE), value) for at, value in points]
                           for name, points in lanes.items()},
        }
        for option in ('state', 'vstpreset'):
            if option in instrument:
                request[option] = str(resolve(instrument[option], root))
        json_report(work / 'request.json', request)
        process = subprocess.run([sys.executable, str(HERE / 'vst_worker.py'), str(work / 'request.json'), str(work / 'result.json')],
                                 capture_output=True, check=False, timeout=max(80, frames / RATE * 4))
        if process.returncode or not audio.exists():
            detail = (process.stderr or process.stdout).decode('utf-8', errors='replace').strip()[-2200:]
            raise RuntimeError(f'{track["id"]} VST render failed (exit {process.returncode}): {detail}')
        pcm, rate = sf.read(audio, dtype='float32', always_2d=True)
        if rate != RATE or pcm.shape != (frames, 2):
            raise ValueError(f'VST rendered wrong sample rate or length for {track["id"]}')
        result = read(work / 'result.json')
        diagnostics = process.stderr.decode('utf-8', errors='replace').strip()
        if diagnostics:
            result['engine_messages'] = diagnostics[-1000:]
        return pcm, result


def observe(audio, project, events):
    peak = float(np.max(np.abs(audio)))
    norm = float(np.sqrt(np.mean(np.square(audio, dtype=np.float64))))
    if not np.isfinite(audio).all() or peak < .00001:
        raise ValueError('Renderer produced silence or non-finite audio')
    note_ons = sorted({round(onset(project, event.beat) * RATE) for event in events if event.kind == 'note_on'})
    monitor = max(2e-5, peak * .001)
    length = len(audio)
    empty = [at for at in note_ons if np.max(np.abs(audio[at:min(length, at + round(.28 * RATE))]), initial=0) < monitor]
    active_samples = np.flatnonzero(np.max(np.abs(audio), axis=1) >= monitor)
    first_active = int(active_samples[0]) if len(active_samples) else None
    delay = (first_active - note_ons[0]) * 1000 / RATE if first_active is not None else None
    return {'raw_peak_dbfs': round(20 * np.log10(peak), 3), 'raw_rms_dbfs': round(20 * np.log10(norm), 3),
            'unique_scheduled_onsets': len(note_ons), 'first_expected_sample': note_ons[0],
            'first_active_sample': first_active, 'first_onset_delta_ms': round(delay, 3) if delay is not None else None,
            'potentially_silent_onset_seconds': [round(x / RATE, 5) for x in empty]}


def render_track(project, item, catalog, root, frames):
    track, instrument_id, instrument, events, lanes, overlaps = item
    patch = resolve(instrument['asset'], root)
    fmt = instrument['backend']
    if fmt == 'vst':
        pcm, details = render_vst(project, item, patch, root, frames)
    else:
        binary = resolve(catalog['tools'][fmt], root)
        trim = round(track.get('latency_ms', 0) * RATE / 1000)
        pcm = render_sampler(project, events, instrument, binary, patch, frames + trim)[trim:]
        details = {'compensated_latency_samples': trim}
    stats = observe(pcm, project, events)
    decision = {'instrument': instrument_id, 'backend': fmt, 'name': instrument['name'],
                'asset': instrument['asset'], 'source': instrument['source'],
                'notes': sum(event.kind == 'note_on' for event in events),
                'keyswitches': sum(event.kind == 'switch_on' for event in events),
                'controllers': sorted({event.data[0] for event in events if event.kind == 'cc'}),
                'pitch_bend_events': sum(event.kind == 'bend' for event in events),
                'same_pitch_overlaps_resolved': overlaps, **details, **stats}
    volume = track.get('gain', 1.) * 10 ** (track.get('gain_db', 0) / 20)
    pan = track.get('pan', 0.)
    balance = (np.sqrt(1 - max(pan, 0)), np.sqrt(1 + min(pan, 0)))
    control = np.asarray(balance, dtype=np.float32) * volume
    pcm *= control
    return pcm, decision


def render(project, catalog, root, out, *, extra_tail=0., strict=False):
    tracks = compile_tracks(project, catalog)
    frames = round((total_seconds(project) + extra_tail) * RATE)
    mixes, decisions = {}, {}
    sum_pcm = np.zeros((frames, 2), dtype=np.float64)
    for item in tracks:
        name = item[0]['id']
        pcm, decision = render_track(project, item, catalog, root, frames)
        if strict and decision['potentially_silent_onset_seconds']:
            raise ValueError(f'{name}: signal missing near authored onsets {decision["potentially_silent_onset_seconds"]}')
        mixes[name] = pcm
        decisions[name] = decision
        sum_pcm += pcm

    highest = max(float(np.max(np.abs(sum_pcm))), *(float(np.max(np.abs(pcm))) for pcm in mixes.values()))
    if not highest:
        raise ValueError('The exported mix is silent after faders')
    true_peak = meters(sum_pcm, RATE)['true_peak_dbtp']
    factor = min(1., 10 ** (-1.25 / 20) / highest, 10 ** ((-1.25 - true_peak) / 20) if true_peak is not None else 1.)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'stems').mkdir(exist_ok=True)
    for item in tracks:
        name = item[0]['id']
        sf.write(out / 'stems' / f'{name}.wav', mixes[name] * factor, RATE, subtype='PCM_24')
        write_midi(out / 'midi' / f'{name}.mid', project, [item])
    write_midi(out / 'arrangement.mid', project, tracks)
    final = sum_pcm * factor
    sf.write(out / 'backing.wav', final, RATE, subtype='PCM_24')
    write_audio(out / 'backing.mp3', final, RATE, 'Original virtual instrument arrangement')
    report = {'title': project['title'], 'sample_rate': RATE, 'duration_s': len(final) / RATE,
              'first_score_beat_seconds': project.get('leading_seconds', .24),
              'tempo_map': project['tempo_map'], 'meter_map': project['meter_map'],
              'master_trim_db': round(20 * np.log10(factor), 3),
              'output_meters': meters(final, RATE), 'stems': decisions}
    json_report(out / 'render.json', report)
    return report


def available(path, catalog):
    for key, instrument in catalog['instruments'].items():
        backend = instrument['backend']
        asset = (path / instrument['asset']).exists()
        engine = bool(find_spec('dawdreamer')) if backend == 'vst' else (path / catalog['tools'][backend]).exists()
        yield key, {**instrument, 'asset_found': asset, 'engine_found': engine}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', type=Path, default=CATALOG)
    parser.add_argument('--asset-root', type=Path, help='Resolve catalog paths relative to this directory')
    sub = parser.add_subparsers(dest='action', required=True)
    ls = sub.add_parser('list', help='Show catalog instruments and discovered paths')
    ls.add_argument('instrument', nargs='?')
    for action in ('render', 'midi'):
        action_parser = sub.add_parser(action)
        action_parser.add_argument('source', type=Path)
        action_parser.add_argument('--out', type=Path, required=True)
        action_parser.add_argument('--tail', type=float, default=0., help='Additional aligned audio tail in seconds')
        action_parser.add_argument('--strict', action='store_true', help='Fail when a scheduled onset window is silent')
        if action == 'midi':
            action_parser.add_argument('--instrument', help='Catalog instrument to assign to each playing MIDI track')
            action_parser.add_argument('--map', type=Path, help='JSON mapping zero-based track:channel to catalog instrument')
    args = parser.parse_args()
    try:
        catalog = read(args.catalog)
        root = args.asset_root or args.catalog.resolve().parent
        if args.action == 'list':
            items = dict(available(root, catalog))
            print(json.dumps(items[args.instrument] if args.instrument else items, ensure_ascii=False, indent=2))
        else:
            if not 0 <= args.tail <= 30:
                raise ValueError('Additional tail must lie in [0, 30] seconds')
            project = (read_project(args.source) if args.action == 'render'
                       else import_midi(args.source, read(args.map) if args.map else {}, args.instrument, catalog))
            outputs = {args.out / name for name in ('backing.wav', 'backing.mp3', 'arrangement.mid', 'render.json')}
            outputs.update(args.out / 'midi' / (track['id'] + '.mid') for track in project['tracks'])
            outputs.update(args.out / 'stems' / (track['id'] + '.wav') for track in project['tracks'])
            if args.source.resolve() in {dest.resolve() for dest in outputs}:
                raise ValueError('The output would overwrite the input')
            report = render(project, catalog, root, args.out, extra_tail=args.tail, strict=args.strict)
            print(f'Rendered {len(report["stems"])} tracks | {report["duration_s"]:.2f} s')
    except (OSError, ValueError, TypeError, KeyError, RuntimeError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f'{parser.prog}: {error}\n')


if __name__ == '__main__':
    main()
