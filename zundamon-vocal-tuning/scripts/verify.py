"""Verify the delivered catalog against its scores and engine frame queries."""

import argparse
from itertools import combinations
from pathlib import Path

import numpy as np

from audio import read_wav, waveform_metrics
from render import ROOT, read_json, write_json
from score import compile_score
from tuning import PROFILES, VOWELS, phoneme_spans


def require(condition, context):
    if not condition:
        raise ValueError(context)


def verify_file(folder, original, version, score, rates, report, protected):
    path = folder / version['file']
    query = read_json(path.with_suffix('.query.json'))
    wav_rate, samples = read_wav(path.read_bytes())
    frame_rate, sample_rate = rates
    f0 = np.asarray(query['f0'])
    baseline = np.asarray(original['f0'])
    volume = np.asarray(query['volume'])
    original_volume = np.asarray(original['volume'])
    require(wav_rate == sample_rate and abs(len(samples) / wav_rate - len(f0) / frame_rate) < .04, str(path))
    require(6.96 <= len(samples) / wav_rate <= 7.04, f'{path}: expected about seven seconds')
    require(query['phonemes'] == original['phonemes'], f'{path}: engine timing changed')
    require(({key: value for key, value in query.items() if key not in {'f0', 'volume'}}
             == {key: value for key, value in original.items() if key not in {'f0', 'volume'}}), str(path))
    require(np.array_equal(f0 == 0, baseline == 0), f'{path}: engine voicing changed')
    require(np.array_equal(f0[protected], baseline[protected])
            and np.array_equal(volume[protected], original_volume[protected]), f'{path}: protected frame changed')
    require(np.max(np.abs(samples)) <= .892, f'{path}: PCM has insufficient peak headroom')
    require(path.with_suffix('.mp3').stat().st_size > 2000, f'{path}: missing MP3')
    data = waveform_metrics(samples, wav_rate, original, score, frame_rate)
    require(data['vowels_checked'] > 0, f'{path}: no waveform data validated')
    require(version['analysis']['raw_near_clip_samples'] == 0, f'{path}: original synth clipped before matching')
    require(data['mostly_untracked_vowels'] <= report['mostly_untracked_vowels'] + 1,
            f'{path}: loss of periodic vowels')
    require(len(f0) == sum(note['frame_length'] for note in score['notes']), f'{path}: score frame count differs')
    changed = f0 != baseline
    offset = np.zeros_like(f0)
    offset[changed] = 1200 * np.log2(f0[changed] / baseline[changed])
    centroids = {row['id']: row['spectral_centroid_hz'] for row in report['notes']}
    centroid_deltas = [abs(row['spectral_centroid_hz'] / centroids[row['id']] - 1) * 100 for row in data['notes']
                       if centroids.get(row['id'], 0) > 0]
    return {'duration': data['duration_seconds'], 'peak_dbfs': data['peak_dbfs'],
            'median_abs_center_cents': data['median_abs_center_cents'],
            'median_center_spread_cents': data['median_center_spread_cents'],
            'mostly_untracked_vowels': data['mostly_untracked_vowels'],
            'quiet_vowel_windows': data['quiet_vowel_windows'],
            'median_absolute_centroid_shift_percent': (round(float(np.median(centroid_deltas)), 2)
                                                        if centroid_deltas else None),
            'matched_rms_delta_db': round(data['active_rms_dbfs'] - report['active_rms_dbfs'], 3),
            'max_query_change_cents': round(float(np.max(np.abs(offset))), 2)}, offset


def verify_catalog(out):
    catalog = read_json(ROOT / 'assets' / 'scores.json')
    report = {}
    for source in catalog:
        slug = source['id']
        folder = out / slug
        data = read_json(folder / 'analysis.json')
        frame_rate = data['engine']['frame_rate']
        score = read_json(folder / 'engine-score.json')
        require(read_json(folder / 'score.json') == source, f'{slug}: saved score changed')
        require(compile_score(source, frame_rate) == score, f'{slug}: engine score changed')
        require((folder / 'score.mid').read_bytes().startswith(b'MThd'), f'{slug}: invalid MIDI header')
        expected = {'Original', *PROFILES} if slug == 'shared' else {'Original', 'Tuned'}
        require(data['versions'].keys() == expected, f'{slug}: variant list differs')
        original = read_json(folder / 'original.query.json')
        protected = np.ones(len(original['f0']), dtype=bool)
        for part, start, end in phoneme_spans(original):
            if part['phoneme'] in VOWELS:
                protected[start:end] = False
        sample_rate, wave = read_wav((folder / 'original.wav').read_bytes())
        require(sample_rate == data['sample_rate'], f'{slug}: reported sample rate differs')
        base_report = waveform_metrics(wave, sample_rate, original, score, frame_rate)
        offsets = {}
        report[slug] = {}
        for name, version in data['versions'].items():
            metrics, offset = verify_file(folder, original, version, score,
                                          (frame_rate, data['sample_rate']), base_report, protected)
            require(abs(metrics['matched_rms_delta_db']) <= .10, f'{slug}: rms matching drift')
            if name != 'Original':
                require(np.any(offset) and metrics['max_query_change_cents'] <= 65.01,
                        f'{slug}: pitch edits missing or outside the bound')
            report[slug][name] = metrics
            offsets[name] = offset
        if slug == 'shared':
            pairwise = [float(np.sqrt(np.mean((offsets[left] - offsets[right]) ** 2)))
                        for left, right in combinations(PROFILES, 2)]
            require(min(pairwise) > .05, 'Shared score has indistinguishable pitch controls')
            report['shared_query_pairwise_rmse_cents'] = {
                'min': round(min(pairwise), 3), 'median': round(float(np.median(pairwise)), 3),
                'max': round(max(pairwise), 3), 'pairs': len(pairwise),
            }
    moods = [(source['id'], version) for source in catalog if source['id'] != 'shared'
             for version in ('original', 'tuned')]
    shared = [('shared', label.lower().replace(' ', '-')) for label in ('Original', *PROFILES)]
    for stem, expected in (('before-after', moods), ('shared-comparison', shared)):
        chapters = read_json(out / f'{stem}-chapters.json')
        require([(chapter['sample'], chapter['version']) for chapter in chapters] == expected,
                f'{stem}: comparison sequence differs from the requested order')
        rate, sequence = read_wav((out / f'{stem}.wav').read_bytes())
        require(abs(len(sequence) / rate - chapters[-1]['seconds'] - 7) < .04, f'{stem}: duration differs')
        require((out / f'{stem}.mp3').stat().st_size > 2000, f'{stem}: missing compilation MP3')
    return report


def verify_human_catalog(out):
    report = {}
    for source in read_json(ROOT / 'assets' / 'scores.json'):
        slug = source['id']
        folder = out / slug
        data = read_json(folder / 'analysis.json')
        frame_rate = data['engine']['frame_rate']
        original = read_json(folder / 'original.query.json')
        score = read_json(folder / 'engine-score.json')
        performed = read_json(folder / 'human-engine-score.json')
        guide = read_json(folder / 'human-guide.query.json')
        require(compile_score(source, frame_rate) == score, f'{slug}: original score changed')
        starts_before = starts_after = 0
        for left, right in zip(score['notes'], performed['notes'], strict=True):
            require(all(left[key] == right[key] for key in ('id', 'lyric', 'key')),
                    f'{slug}: timing changed a score event')
            if left['key'] is None:
                require(starts_before == starts_after and left['frame_length'] == right['frame_length'],
                        f'{slug}: a rest moved')
            require(right['frame_length'] >= 3, f'{slug}: a note became too short')
            require(abs(starts_after - starts_before) <= round(.044 * frame_rate),
                    f'{slug}: an onset exceeded its timing bound')
            starts_before += left['frame_length']
            starts_after += right['frame_length']
        require(starts_before == starts_after, f'{slug}: overall duration changed')
        original_order, performed_order = [
            [(part['phoneme'], part.get('note_id')) for part in query['phonemes']]
            for query in (original, guide)
        ]
        require(original_order == performed_order, f'{slug}: syllable changed')
        protected = np.ones(len(guide['f0']), dtype=bool)
        for part, start, end in phoneme_spans(guide):
            if part['phoneme'] in VOWELS:
                protected[start:end] = False
        root_rate, dry = read_wav((folder / 'original.wav').read_bytes())
        require(root_rate == data['sample_rate'], f'{slug}: sample rate differs')
        base_report = waveform_metrics(dry, root_rate, original, score, frame_rate)
        pairings = ([(name, f'Human {name}') for name in PROFILES] if slug == 'shared'
                    else [('Tuned', 'Human')])
        report[slug] = {}
        for standard_name, human_name in pairings:
            variant = data['versions'][human_name]
            metrics, _ = verify_file(folder, guide, variant, performed,
                                     (frame_rate, root_rate), base_report, protected)
            require(abs(metrics['matched_rms_delta_db']) <= .10, f'{slug}: rms matching drift')
            require(metrics['max_query_change_cents'] <= 105.01, f'{slug}: outside human pitch bound')
            standard = data['versions'][standard_name]['edits']['pitch_rms_cents']
            edits = variant['edits']
            require(edits['pitch_rms_cents'] > standard and edits['timing_movements'],
                    f'{slug}: fixture is missing a stronger pitch or timing edit')
            report[slug][human_name] = {**metrics, 'standard_pitch_rms_cents': round(standard, 3),
                                        'human_pitch_rms_cents': round(edits['pitch_rms_cents'], 3),
                                        'moved_boundaries': len(edits['timing_movements']),
                                        'late_vibrato_notes': edits['late_vibrato_notes']}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('samples', type=Path)
    parser.add_argument('--humanize', action='store_true', help='Verify the Human comparison catalog')
    args = parser.parse_args()
    if args.humanize:
        report = verify_human_catalog(args.samples)
        write_json(args.samples / 'verification.json', report)
        print(f'Verified {sum(len(profiles) for profiles in report.values())} Human performances')
        return
    report = verify_catalog(args.samples)
    write_json(args.samples / 'verification.json', report)
    print(f'Verified {len(report) - 2} mood pairs, {len(PROFILES)} shared-score variations and both compilations')


if __name__ == '__main__':
    main()
