"""Re-render the level-matched mixing study from repository audio and score fixtures."""

import argparse
import json
from pathlib import Path
import sys

import numpy as np

from audio_io import load_audio, matched_levels, write_audio
from context import analyze, db, frame_level, gain, rms
from dsp import PROFILES, choose_profile, process_lead, space
from mix_plan import validate_plan
from mix_vocal import CREDIT, RATE, backing_gain, save_report, stereo, track_metrics
from plan_dsp import band, masking, padded, render_plan, sum_tracks, tonal_balance


ROOT = Path(__file__).resolve().parents[2]
STUDY = ROOT / 'mixing-demos' / 'research'
PERFORMANCE = ROOT / 'zundamon-vocal-performance'
sys.path.append(str(PERFORMANCE / 'scripts'))
from corpus import backing_for

SONGS = ('j-rock', 'anime-pop', 'j-pop', 'denpa', 'ballad')


def load_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def synth_ostinato(song, score, length):
    """Add a bright, aligned stereo chord pattern to the electronic fixture."""
    beat_s = 60 / score['tempo']
    gate = round(.46 * beat_s * RATE)
    time = np.arange(gate) / RATE
    window = np.minimum(time / .018, 1) * np.minimum((time[-1] - time) / .044, 1) * np.exp(-3 * time)
    part = np.zeros((length, 2))
    for bar, (_, chord) in enumerate(song['harmony']):
        voiced = np.zeros((gate, 2))
        for index, midi in enumerate(chord):
            for channel in range(2):
                hz = 440 * 2 ** ((midi + 12 - 69) / 12) * (1 + (-1) ** channel * .0018)
                phase = 2 * np.pi * hz * time + index * 1.3 + channel * .46
                voiced[:, channel] += sum(np.sin(k * phase) / k ** .75 for k in range(1, 10))
        for step in (.25, .75, 1.5, 2., 2.75, 3.25):
            start = round((score['leading_seconds'] + (4 * bar + step) * beat_s) * RATE)
            n = min(gate, len(part) - start)
            if n > 0:
                part[start:start + n] += .046 * voiced[:n] * window[:n, None]
    return band(part, RATE, 700, 5600)


def source(slug, corpus):
    folder = ROOT / 'performance-demos' / 'genres' / slug
    score = load_json(folder / 'score.json')
    dry = load_audio(folder / 'b-dry.mp3', RATE, 1)
    backing = backing_for(corpus[slug], score, len(dry) / RATE)
    if slug == 'anime-pop':
        backing += synth_ostinato(corpus[slug], score, len(dry))
    info, active, phrases = analyze(dry, RATE, score)
    profile = choose_profile(info)
    lead, notes = process_lead(dry, RATE, active, info, PROFILES[profile], backing)
    reverb, delay, ambience = space(lead, RATE, phrases, info, PROFILES[profile], 1.,
                                  notes['backing_mid_band_overlap_db'])
    legacy = stereo(lead, len(reverb)) + reverb + delay
    (_, solo_gain), _ = matched_levels((stereo(dry, len(reverb)), legacy), RATE, -20)
    fader = backing_gain(lead * solo_gain, backing, active, RATE, 1.5)
    inputs = {'lead': stereo(dry, len(dry)) * solo_gain, 'backing': backing * gain(fader)}
    baseline = {'profile': profile, 'backing_fader_db': round(fader, 2),
                'masking': masking(stereo(lead, len(lead)) * solo_gain, inputs['backing'], RATE, active),
                'lead': notes, 'ambience': ambience}
    return inputs, sum_tracks([legacy * solo_gain, inputs['backing']]), info, active, baseline


def build(plan, inputs, info, active):
    validate_plan(plan, set(inputs), info['bpm'], max(map(len, inputs.values())) / RATE)
    tracks, _, processing = render_plan(plan, inputs, RATE, info['bpm'])
    wet = sum_tracks([tracks[key] for key in ('reverb_return', 'delay_return') if key in tracks])
    vocal = sum_tracks([tracks['vocal_bus'], wet])
    return {'audio': sum_tracks([vocal, tracks['backing']]), 'bus': tracks['vocal_bus'], 'wet': wet,
            'processing': processing,
            'masking': masking(tracks['lead'], tracks['backing'], RATE, active)}


def phrase_contrast(take, phrases):
    if not len(take['wet']):
        return []
    rows = []
    for phrase in phrases:
        start, end = (round(phrase[key] * RATE) for key in ('start_seconds', 'end_seconds'))
        dry = take['bus'][start:end]
        wet = take['wet'][start:end]
        rows.append({**phrase, 'dry_bus_rms_dbfs': round(float(db(rms(dry))), 2),
                     'return_to_bus_rms_db': round(float(db(rms(wet) / max(rms(dry), 1e-9))), 2),
                     'return_side_to_mid_db': round(float(db(rms((wet[:, 0] - wet[:, 1]) * .5)
                                                             / max(rms(np.mean(wet, axis=1)), 1e-9))), 2)})
    return rows


def export(out, takes, target, separate=False):
    length = max(map(len, takes.values()))
    audio = {name: padded(row, length) for name, row in takes.items()}
    trims, level = matched_levels(tuple(audio.values()), RATE, target)
    report, items = {}, []
    for (name, row), trim in zip(audio.items(), trims, strict=True):
        row *= trim
        if separate:
            path = out / f'{name}.mp3'
            write_audio(path, row, RATE, CREDIT)
            # Recheck the delivered codec, not just the input to the encoder.
            decoded = load_audio(path, RATE, 2)
            report[name] = {'master_trim_db': round(float(db(trim)), 2), **track_metrics(decoded, RATE)}
        else:
            report[name] = {'master_trim_db': round(float(db(trim)), 2)}
        items.append(row)
    gap = np.zeros((round(.45 * RATE), 2))
    comparison = np.concatenate([part for row in items for part in (row, gap)][:-1])
    path = out / 'compare.mp3'
    write_audio(path, comparison, RATE, CREDIT)
    playback = load_audio(path, RATE, 2)
    for i, name in enumerate(audio):
        start = i * (length + len(gap))
        playback_metrics = track_metrics(playback[start:start + length], RATE)
        if separate:
            report[name]['combined_mp3_lufs'] = playback_metrics['integrated_lufs']
        else:
            report[name] = {'master_trim_db': report[name]['master_trim_db'], **playback_metrics}
    return {'matched_lufs': level, 'comparison_order': list(audio), 'take_seconds': round(length / RATE, 4),
            'gap_seconds': .45, 'metrics': report}


def run(out, inspect, requested):
    corpus = load_json(PERFORMANCE / 'assets' / 'corpus.json')
    plans = STUDY / 'plans'
    for slug in requested:
        inputs, legacy, info, active, baseline = source(slug, corpus)
        entry = out / slug
        entry.mkdir(parents=True, exist_ok=True)
        findings = {'context': info, 'legacy': baseline, 'input_masking': masking(inputs['lead'], inputs['backing'], RATE, active),
                    'input_tone': tonal_balance(inputs['lead'], RATE, active),
                    'input_level_dbfs': {name: round(float(db(rms(row))), 2) for name, row in inputs.items()}}
        if not inspect:
            plan = load_json(plans / f'{slug}.json')
            mixed = build(plan, inputs, info, active)
            findings.update({'plan': plan, 'processing': mixed['processing'], 'processed_masking': mixed['masking'],
                             'phrase_contrast': phrase_contrast(mixed, info['phrases']),
                             'ab': export(entry, {'a-legacy': legacy, 'b-planned': mixed['audio']}, -18, separate=True)})
            if slug == 'j-rock':
                render_controls(plans, out, inputs, info, active, plan)
        save_report(entry / 'analysis.json', findings)
        print(f'{slug}: {"analysis" if inspect else "comparison"}', flush=True)


def render_controls(plans, out, inputs, info, active, full):
    controls = load_json(plans / 'j-rock-controls.json')
    original = sum_tracks(list(inputs.values()))
    core = build({'version': 1, 'operations': full['operations'][:controls['core_count']]}, inputs, info, active)
    static = {'version': 1, 'operations': [{key: value for key, value in op.items() if key != 'automation'}
                                          for op in full['operations']]}
    full_mix = build(full, inputs, info, active)
    static_mix = build(static, inputs, info, active)
    stages = {'dry': original, 'core': core['audio'], 'static': static_mix['audio'], 'automated': full_mix['audio']}
    stage_report = export(out / 'stages', stages, -18)
    stage_report['phrase_contrast'] = {name: phrase_contrast(take, info['phrases'])
                                       for name, take in (('static', static_mix), ('automated', full_mix))}
    save_report(out / 'stages' / 'analysis.json', stage_report)
    for name, operations in controls['isolated'].items():
        plan = {'version': 1, 'operations': operations}
        take = build(plan, inputs, info, active)
        target = out / 'isolated' / name
        reference = {'dry': original}
        if name == 'return-width':
            reference = {'plate': build({'version': 1, 'operations': operations[:-1]}, inputs, info, active)['audio']}
        report = export(target, {**reference, 'processed': take['audio']}, -18)
        save_report(target / 'analysis.json', {'plan': plan, 'processing': take['processing'], **report})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=STUDY)
    parser.add_argument('--inspect', action='store_true', help='Measure the shared source before writing a plan')
    parser.add_argument('--song', action='append', choices=SONGS)
    args = parser.parse_args()
    if args.inspect and args.out.resolve() == STUDY.resolve():
        parser.error('--inspect requires a separate --out for source reports')
    run(args.out, args.inspect, args.song or SONGS)


if __name__ == '__main__':
    main()
