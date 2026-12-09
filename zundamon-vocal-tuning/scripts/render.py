"""Render a score, run local experiments, or build the demonstration catalog."""

import argparse
import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

from audio import match_levels, mp3, read_wav, wav_bytes, waveform_metrics
from engine import engine_session
from score import compile_score, midi_bytes
from tuning import PROFILES, human_timing, tune, tuned_query


ROOT = Path(__file__).resolve().parents[1]
CREDIT = 'VOICEVOX:ずんだもん'


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, suffix='.tmp', delete=False) as handle:
        temporary = Path(handle.name)
        handle.write(data)
    try:
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def write_json(path, payload):
    write(path, (json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode())


class Render:
    def __init__(self, engine, info, cache):
        self.engine = engine
        self.info = info
        self.rate = info['frame_rate']
        self.cache = cache

    def cached(self, endpoint, payload, style):
        identity = json.dumps([endpoint, payload, style, self.info['version'], self.rate],
                              sort_keys=True, allow_nan=False).encode()
        key = hashlib.sha256(identity).hexdigest()
        path = self.cache / (key + ('.wav' if endpoint == 'frame_synthesis' else '.json'))
        is_audio = path.suffix == '.wav'
        if path.exists():
            return path.read_bytes() if is_audio else read_json(path)
        result = self.engine.request(endpoint, payload, style=style)
        if is_audio:
            write(path, result)
        else:
            write_json(path, result)
        return result

    def query(self, score):
        original = self.cached('sing_frame_audio_query', score, self.info['teacher']['id'])
        return {**original, 'outputStereo': False}

    def decode(self, query):
        data = self.cached('frame_synthesis', query, self.info['style']['id'])
        return read_wav(data)

    def prepare_human(self, score, source, guide, strength):
        performed, movements = human_timing(score, source, self.rate, strength)
        diagnostic = {'timing_movements': movements}
        if movements:
            try:
                retimed = self.query(performed)
            except ValueError as error:
                if not str(error).startswith('sing_frame_audio_query: HTTP 400:'):
                    raise
                diagnostic['timing_fallback'] = str(error)
            else:
                original_order, retimed_order = [
                    [(phoneme['phoneme'], phoneme.get('note_id')) for phoneme in query['phonemes']]
                    for query in (guide, retimed)
                ]
                if original_order == retimed_order and len(retimed['f0']) == len(guide['f0']):
                    return performed, retimed, diagnostic
                diagnostic['timing_fallback'] = 'Retiming changed the engine phoneme sequence or total length'
            diagnostic['timing_movements'] = []
        return score, guide, diagnostic

    def performance(self, label, score, source, guide, profile, strength, *, pilot=False, timing=None):
        human = timing is not None
        f0, db, mask, edits = tune(score, source, guide, self.rate, profile, strength,
                                  pilot=pilot, human=human)
        if human:
            edits.update(timing)
        predicted = None
        if self.info['can_predict_volume'] and not pilot and np.any(f0 != guide['f0']):
            predicted = self.cached('sing_frame_volume', {
                'score': score, 'frame_audio_query': {**guide, 'f0': f0.tolist()}
            }, self.info['teacher']['id'])
        if not np.array_equal(np.asarray(guide['f0']) == 0, f0 == 0):
            raise ValueError('Tuning changed the engine voicing mask')
        modified = tuned_query(guide, f0, db, mask, predicted)
        actual_rate, tuned = self.decode(modified)
        edits['pitch_conditioned_volume'] = predicted is not None
        if human and np.any(np.abs(tuned) >= 32766 / 32768):
            modified['volumeScale'] *= .65
            edits['render_volume_scale'] = modified['volumeScale']
            actual_rate, tuned = self.decode(modified)
        guide_f0 = np.asarray(guide['f0'])
        voiced = guide_f0 > 0
        cents = 1200 * np.log2(f0[voiced] / guide_f0[voiced])
        edits['pitch_rms_cents'] = float(np.sqrt(np.mean(cents ** 2))) if cents.size else 0
        print(f'  {label} ({profile})', flush=True)
        return actual_rate, (label, modified, tuned, edits, score)

    def variants(self, source, profiles, out, strength, *, make_mp3=False, pilot=False, human=False):
        out.mkdir(parents=True, exist_ok=True)
        score = compile_score(source, self.rate)
        baseline = self.query(score)
        sample_rate, dry = self.decode(baseline)
        print(f'{out.name}: Original ({len(dry) / sample_rate:.2f} s)', flush=True)
        expected = sum(note['frame_length'] for note in score['notes'])
        if len(dry) == 0 or abs(len(dry) / sample_rate - expected / self.rate) > .04:
            raise ValueError('Decoded audio duration does not agree with the score')
        rendered = [('Original', baseline, dry, {}, score)]
        if human:
            performed, human_guide, timing = self.prepare_human(score, source, baseline, strength)
            write_json(out / 'human-engine-score.json', performed)
            write_json(out / 'human-guide.query.json', human_guide)
        for name in profiles:
            label = name if len(profiles) > 1 else 'Tuned'
            versions = [self.performance(label, score, source, baseline, name, strength)]
            if pilot:
                versions.append(self.performance('Pilot', score, source, baseline, name, strength, pilot=True))
            if human:
                label = f'Human {name}' if len(profiles) > 1 else 'Human'
                versions.append(self.performance(label, performed, source, human_guide, name, strength,
                                                 timing=timing))
            for actual_rate, row in versions:
                if actual_rate != sample_rate or len(row[2]) != len(dry):
                    raise ValueError('Original and tuned PCM shape differs')
                rendered.append(row)
        matched, gain_db = match_levels([row[2] for row in rendered], sample_rate,
                                        [row[1] for row in rendered], self.rate)
        write_json(out / 'score.json', source)
        write_json(out / 'engine-score.json', score)
        write(out / 'score.mid', midi_bytes(source))
        diagnostics = {'credit': CREDIT, 'engine': self.info, 'sample_rate': sample_rate,
                       'lyric': source.get('lyric', ''), 'versions': {}}
        for (label, query, raw, edits, rendered_score), samples, level_db in zip(rendered, matched, gain_db):
            stem = label.lower().replace(' ', '-')
            wav = out / f'{stem}.wav'
            write(wav, wav_bytes(sample_rate, samples))
            if make_mp3:
                mp3(wav, wav.with_suffix('.mp3'))
            write_json(out / f'{stem}.query.json', query)
            metrics = waveform_metrics(samples, sample_rate, query, rendered_score, self.rate)
            metrics['raw_near_clip_samples'] = int(np.count_nonzero(np.abs(raw) >= 32766 / 32768))
            metrics['matched_gain_db'] = round(level_db, 3)
            diagnostics['versions'][label] = {'file': wav.name, 'analysis': metrics, 'edits': edits}
        write_json(out / 'analysis.json', diagnostics)
        return diagnostics


def range_probe(render, out):
    catalog = []
    for key in range(57, 84):
        catalog.extend([{'midi': key, 'beats': .54, 'kana': 'あ'},
                        {'midi': key, 'beats': .43, 'kana': 'い'},
                        {'midi': key, 'beats': .43, 'kana': 'う'},
                        {'midi': None, 'beats': .14, 'kana': ''}])
    score = {'tempo': 60, 'notes': catalog, 'lyric': 'あいう（各半音）', 'credit': CREDIT}
    return render.variants(score, [], out, 0)


def make_mix(out, selections, stem):
    sequences = []
    order = []
    elapsed = 0.0
    sample_rate = None
    for folder, label in selections:
        rate, sequence = read_wav((out / folder / f'{label}.wav').read_bytes())
        if sample_rate is not None and sample_rate != rate:
            raise ValueError('Cannot concatenate different sample rates')
        sample_rate = rate
        order.append({'seconds': round(elapsed, 3), 'sample': folder, 'version': label})
        gap = np.zeros(round(.35 * rate))
        sequences.extend((sequence, gap))
        elapsed += (len(sequence) + len(gap)) / rate
    target = out / f'{stem}.wav'
    write(target, wav_bytes(sample_rate, np.concatenate(sequences[:-1])))
    mp3(target, target.with_suffix('.mp3'))
    write_json(out / f'{stem}-chapters.json', order)


def compile_mixes(out, catalog, *, human=False):
    versions = ('original', 'tuned', 'human') if human else ('original', 'tuned')
    moods = [(source['id'], label) for source in catalog if source['id'] != 'shared'
             for label in versions]
    if human:
        shared = [('shared', 'original')]
        for label in PROFILES:
            stem = label.lower().replace(' ', '-')
            shared.extend([('shared', stem), ('shared', f'human-{stem}')])
        make_mix(out, moods, 'three-way')
        make_mix(out, shared, 'shared-three-way')
        for folder, name in (('01-natural', 'natural-compare'), ('09-ballad', 'ballad-compare')):
            make_mix(out, [(folder, label) for label in versions], name)
        return
    shared = [('shared', label.lower().replace(' ', '-')) for label in ('Original', *PROFILES)]
    make_mix(out, moods, 'before-after')
    make_mix(out, shared, 'shared-comparison')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--engine', default='http://127.0.0.1:50021')
    parser.add_argument('--engine-exe', type=Path, help='Start and stop this installed VOICEVOX engine')
    parser.add_argument('--decoder-style', type=int)
    parser.add_argument('--teacher-style', type=int)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--strength', type=float, default=1.0)
    parser.add_argument('--mp3', action='store_true', help='Also encode MP3 for a single score')
    parser.add_argument('--humanize', action='store_true',
                        help='Add an expressive Human version with bounded performance timing')
    parser.add_argument('--profile', choices=PROFILES, default='Natural')
    parser.add_argument('command', choices=('render', 'batch', 'pilot', 'range', 'mix'))
    parser.add_argument('score', type=Path, nargs='?')
    args = parser.parse_args()
    if not 0 <= args.strength <= 1.25:
        parser.error('--strength must lie in [0, 1.25]')
    if (args.command == 'render') != (args.score is not None):
        parser.error('Supply an input score only for render')
    args.out.mkdir(parents=True, exist_ok=True)
    if args.humanize and args.command not in {'render', 'batch', 'mix'}:
        parser.error('--humanize is available for render, batch, and mix')
    if args.command == 'mix':
        compile_mixes(args.out, read_json(ROOT / 'assets' / 'scores.json'), human=args.humanize)
        return
    with engine_session(args.engine, args.engine_exe, args.out / 'engine.log') as engine:
        info = engine.inspect(args.decoder_style, args.teacher_style)
        print(json.dumps(info, ensure_ascii=False), flush=True)
        write_json(args.out / 'engine.json', info)
        render = Render(engine, info, args.out.parent / '.voicevox-cache')
        if args.command == 'render':
            render.variants(read_json(args.score), [args.profile], args.out, args.strength,
                            make_mp3=args.mp3, human=args.humanize)
            return
        if args.command == 'range':
            range_probe(render, args.out)
            return
        catalog = read_json(ROOT / 'assets' / 'scores.json')
        if args.command == 'pilot':
            for source in catalog:
                if source['profile'] in {'Natural', 'Sad', 'Denpa', 'Dramatic'}:
                    render.variants(source, [source['profile']], args.out / source['id'], args.strength, pilot=True)
            return
        for source in catalog:
            slug = source['id']
            profile = source['profile']
            profiles = list(PROFILES) if slug == 'shared' else [profile]
            render.variants(source, profiles, args.out / slug, args.strength, make_mp3=True, human=args.humanize)
        compile_mixes(args.out, catalog, human=args.humanize)


if __name__ == '__main__':
    main()
