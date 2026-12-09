"""Reproduce two Zundamon tuning trials with drawn gestures and speech consonants."""

import argparse
from pathlib import Path
import sys

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'zundamon-vocal-tuning' / 'scripts'))

from audio import match_levels, mp3, read_wav, rms, sample_index, wav_bytes, waveform_metrics
from engine import engine_session
from render import CREDIT, Render, make_mix, read_json, write, write_json
from tuning import VOWELS, db_gain, hz, phoneme_spans, smoothstep


HERE = Path(__file__).resolve().parent
VOICELESS_ONSETS = {'k', 's', 'sh', 't', 'ts'}


def hand_drawn(guide, score, recipe, rate):
    """Edit phoneme boundaries and explicit cents/dB curves on selected vowels."""
    parts = [dict(phoneme) for phoneme in guide['phonemes']]
    original_spans = list(phoneme_spans(guide))
    keys = {note['id']: note['key'] for note in score['notes']}
    movements = []

    for i, part in enumerate(parts):
        owner = part.get('note_id')
        label = part['phoneme']
        if owner in recipe['consonants'] and label in VOICELESS_ONSETS and i > 0:
            before = parts[i - 1]
            if before['phoneme'] not in VOWELS | {'pau'}:
                continue
            frames = min(round(recipe['consonants'][owner] * rate / 1000),
                         before['frame_length'] - round(.075 * rate))
            if frames > 0:
                before['frame_length'] -= frames
                part['frame_length'] += frames
                movements.append({'note': owner, 'phoneme': label, 'consonant_extension_frames': frames})
        if label in VOWELS and owner in recipe['pauses'] and i + 1 < len(parts):
            after = parts[i + 1]
            if after['phoneme'] == 'pau':
                frames = min(round(recipe['pauses'][owner] * rate / 1000),
                             part['frame_length'] - round(.14 * rate))
                if frames > 0:
                    part['frame_length'] -= frames
                    after['frame_length'] += frames
                    movements.append({'note': owner, 'pause_extension_frames': frames})

    f0_parts = []
    volume_parts = []
    gesture_stats = []
    for part, (_, start, end) in zip(parts, original_spans, strict=True):
        old_len = end - start
        new_len = part['frame_length']
        positions = np.linspace(0, 1, old_len)
        x = np.linspace(0, 1, new_len)
        if new_len == 0:
            continue
        if old_len == 0:
            raise ValueError('Cannot extend a phoneme without source frames')
        f0 = np.interp(x, positions, guide['f0'][start:end])
        volume = np.interp(x, positions, guide['volume'][start:end])
        note_id = part.get('note_id')
        if part['phoneme'] in VOWELS and new_len >= 8 and note_id in recipe['pitch_cents']:
            anchors, cents = np.asarray(recipe['pitch_cents'][note_id]).T
            drawn = np.interp(x, anchors, cents)
            target = hz(keys[note_id])
            voiced = f0 > 0
            original = 1200 * np.log2(f0[voiced] / target)
            edge = smoothstep(x[voiced] / .10) * smoothstep((1 - x[voiced]) / .065)
            blend = edge * (.45 + .55 * smoothstep(np.abs(drawn[voiced]) / 65))
            delta = blend * (drawn[voiced] - .68 * np.clip(original, -120, 120))
            f0[voiced] *= np.exp2(delta / 1200)
            gesture_stats.append({'note': note_id, 'max_pitch_delta_cents': float(np.max(np.abs(delta), initial=0)),
                                  'pitch_delta_over_75_frames': int(np.count_nonzero(np.abs(delta) > 75))})
        if part['phoneme'] in VOWELS and new_len >= 8 and note_id in recipe['gain_db']:
            anchors, levels = np.asarray(recipe['gain_db'][note_id]).T
            volume *= db_gain(np.interp(x, anchors, levels))
        f0_parts.extend(f0.tolist())
        volume_parts.extend(volume.tolist())
    if len(f0_parts) != len(guide['f0']):
        raise ValueError('Manual edit changed total frame count')
    return {**guide, 'f0': f0_parts, 'volume': volume_parts, 'phonemes': parts}, movements, gesture_stats


def speech_material(engine, style, recipe, score, singing, speech_rate, sample_rate):
    """Render the same words as speech and collect matching unvoiced consonants."""
    notes = score['notes']
    groups = []
    group = []
    for note in notes:
        if note['key'] is None:
            if group:
                groups.append(group)
                group = []
        else:
            group.append(note)
    authored = set(recipe['speech_splices'])
    targets = {part['note_id']: (part['phoneme'], a, b) for part, a, b in phoneme_spans(singing)
               if part['phoneme'] in VOICELESS_ONSETS and part.get('note_id') in authored}
    speech_queries = []
    selections = {}
    for phrase, group in zip(recipe['phrases'], groups, strict=True):
        query = engine.request('audio_query', {}, style=style, params={'text': phrase})
        moras = [mora for accent in query['accent_phrases'] for mora in accent['moras']]
        if len(moras) != len(group) or any(accent['pause_mora'] for accent in query['accent_phrases']):
            raise ValueError(f'Speech reading differs from the score in {phrase!r}')
        for note, mora in zip(group, moras, strict=True):
            reading = ''.join(chr(ord(c) + 96) if 'ぁ' <= c <= 'ゖ' else c for c in note['lyric'])
            if mora['text'].replace('ヲ', 'オ') != reading.replace('ヲ', 'オ'):
                raise ValueError(f'Unexpected speech pronunciation {mora["text"]!r} for {reading!r}')
            target = targets.get(note['id'])
            if target and mora['consonant'] == target[0]:
                mora['consonant_length'] = (target[2] - target[1]) / speech_rate
        query.update({'speedScale': 1.0, 'outputSamplingRate': sample_rate, 'outputStereo': False})
        rate, speech = read_wav(engine.request('synthesis', query, style=style,
                                              params={'enable_interrogative_upspeak': 'false'}))
        if rate != sample_rate:
            raise ValueError('Speech and singing sample rates differ')
        frame = round(query['prePhonemeLength'] * speech_rate)
        for note, mora in zip(group, moras, strict=True):
            cl = round((mora['consonant_length'] or 0) * speech_rate)
            target = targets.get(note['id'])
            if target and mora['consonant'] == target[0]:
                first = sample_index(frame, rate, speech_rate)
                last = sample_index(frame + cl, rate, speech_rate)
                selections[note['id']] = (target, speech[first:last])
            frame += cl + round(mora['vowel_length'] * speech_rate)
        total_frames = frame + round(query['postPhonemeLength'] * speech_rate)
        if abs(len(speech) - sample_index(total_frames, rate, speech_rate)) > 2:
            raise ValueError('Speech decoder returned a different length from its phoneme grid')
        speech_queries.append({'phrase': phrase, 'query': query})
    return selections, speech_queries


def splice_consonants(singing, selections, sample_rate, frame_rate):
    mixed = singing.copy()
    ledger = []
    for note_id, ((phoneme, start, stop), donor) in selections.items():
        a, b = (sample_index(frame, sample_rate, frame_rate) for frame in (start, stop))
        if abs(len(donor) - (b - a)) > 1 or len(donor) < 16:
            raise ValueError(f'Consonant fragment for {note_id} has the wrong duration')
        donor = np.interp(np.linspace(0, 1, b - a), np.linspace(0, 1, len(donor)), donor)
        original = singing[a:b]
        if rms(donor) < .001:
            continue
        gain = min(3.0, (1.35 * rms(original) + .006) / rms(donor))
        time = np.arange(b - a) / sample_rate
        envelope = .92 * smoothstep(time / .008) * smoothstep((time[-1] - time) / .009)
        mixed[a:b] = (1 - envelope) * original + envelope * gain * donor
        ledger.append({'note': note_id, 'consonant': phoneme, 'start_seconds': round(a / sample_rate, 4),
                       'milliseconds': round(1000 * (b - a) / sample_rate, 2)})
    return mixed, ledger


def write_excerpt(out, name, previous, studio, bounds, rate):
    start, stop = (round(seconds * rate) for seconds in bounds)
    time = np.arange(stop - start) / rate
    fade = smoothstep(time / .016) * smoothstep((time[-1] - time) / .016)
    gap = np.zeros(round(.35 * rate))
    excerpt = np.concatenate((previous[start:stop] * fade, gap, studio[start:stop] * fade))
    path = out / f'{name}-excerpt.wav'
    write(path, wav_bytes(rate, excerpt))
    mp3(path, path.with_suffix('.mp3'))


def run_study(engine, info, out):
    decoder = Render(engine, info, ROOT / '.voicevox-cache')
    frame_rate = info['frame_rate']
    speakers = engine.request('speakers')
    styles = [s['id'] for speaker in speakers if speaker['name'] == 'ずんだもん'
              for s in speaker['styles'] if s['name'] == 'ノーマル'
              and s.get('type', 'talk') in {'talk', 'streaming_talk'}]
    if not styles:
        raise ValueError('The installed engine does not expose Zundamon Normal speech')
    style = styles[0]
    for name, recipe in read_json(HERE / 'gestures.json').items():
        source = ROOT / 'humanized' / recipe['source']
        original = read_json(source / 'original.query.json')
        prior = read_json(source / f'{recipe["human"]}.query.json')
        score = read_json(source / 'engine-score.json')
        human_score = read_json(source / 'human-engine-score.json')
        drawn, timing, gestures = hand_drawn(original, score, recipe, frame_rate)
        rate, performed = decoder.decode(drawn)
        if np.any(np.abs(performed) >= 32766 / 32768):
            drawn['volumeScale'] *= .7
            rate, performed = decoder.decode(drawn)
        selections, speech_queries = speech_material(engine, style, recipe, score, drawn, frame_rate, rate)
        spliced, splices = splice_consonants(performed, selections, rate, frame_rate)
        if not splices:
            raise ValueError(f'No matched Zundamon consonant fragments for {name}')
        takes = [('original', original, score, *read_wav((source / 'original.wav').read_bytes())),
                 ('previous', prior, human_score, *read_wav((source / f'{recipe["human"]}.wav').read_bytes())),
                 ('drawn-only', drawn, score, rate, performed),
                 ('studio', drawn, score, rate, spliced)]
        if any(sample_rate != rate or len(wave) != len(performed) for _, _, _, sample_rate, wave in takes):
            raise ValueError('Comparison recordings differ in rate or duration')
        matched, _ = match_levels([take[4] for take in takes], rate, [take[1] for take in takes], frame_rate)
        folder = out / name
        metrics = {}
        for (label, query, used_score, _, _), samples in zip(takes, matched, strict=True):
            target = folder / f'{label}.wav'
            write(target, wav_bytes(rate, samples))
            mp3(target, target.with_suffix('.mp3'))
            metrics[label] = waveform_metrics(samples, rate, query, used_score, frame_rate)
            if metrics[label]['near_clip_samples']:
                raise ValueError(f'Clipped comparison audio for {name}/{label}')
        write_json(folder / 'studio.query.json', drawn)
        write_json(folder / 'speech-queries.json', speech_queries)
        write_json(folder / 'analysis.json', {'credit': CREDIT, 'engine': info, 'speech_style': style,
                                             'timing': timing, 'gestures': gestures, 'splices': splices,
                                             'takes': metrics})
        make_mix(out, [(name, label) for label in ('original', 'previous', 'studio')], f'{name}-compare')
        if 'excerpt_seconds' in recipe:
            write_excerpt(out, name, matched[1], matched[3], recipe['excerpt_seconds'], rate)
        print(f'{name}: {len(splices)} speech consonants, {len(timing)} timing edits', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--engine', default='http://127.0.0.1:50021')
    parser.add_argument('--engine-exe', type=Path)
    parser.add_argument('--out', type=Path, default=HERE / 'renders')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with engine_session(args.engine, args.engine_exe, args.out / 'engine.log') as engine:
        run_study(engine, engine.inspect(), args.out)


if __name__ == '__main__':
    main()
