"""Render the one-minute Zundamon dialogue and a cappella duet."""

import argparse
import json
from pathlib import Path
import sys

import numpy as np
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parents[1]
PROJECT = Path(__file__).resolve().parent
for package in ('zundamon-vocal-tuning', 'zundamon-vocal-effects'):
    sys.path.insert(0, str(ROOT / package / 'scripts'))

from audio import read_wav
from engine import engine_session
from score import compile_score, midi_bytes
from vocal_fx import CREDIT, RATE, apply_chain, load_audio, meters, parse_effect, write_audio
from audio_io import ffmpeg, pcm_options
from context import gain, rms
from dsp import smoothstep


def json_file(path):
    return json.loads(path.read_text(encoding='utf-8'))


def voice_ids(engine, route, names):
    character = next(item for item in engine.request(route) if item['name'] == 'ずんだもん')
    allowed = {'talk', 'streaming_talk'} if route == 'speakers' else {'frame_decode', 'sing'}
    choices = {row['name']: row['id'] for row in character['styles']
               if row.get('type', 'talk') in allowed}
    if not set(names.values()) <= choices.keys():
        raise ValueError(f'Missing Zundamon styles for {route}: {set(names.values()) - choices.keys()}')
    return {key: {'name': name, 'id': choices[name]} for key, name in names.items()}


def decode_mono(data):
    rate, samples = read_wav(data)
    if rate != 24000 or not np.any(samples) or np.max(np.abs(samples)) >= .9999:
        raise ValueError('Expected unclipped, non-silent 24 kHz VOICEVOX audio')
    return resample_poly(samples, 2, 1)


def speak(engine, text, style, speed):
    query = engine.request('audio_query', {}, style=style, params={'text': text})
    query.update(speedScale=speed, volumeScale=.81, prePhonemeLength=.10, postPhonemeLength=.10,
                 outputSamplingRate=24000, outputStereo=False)
    return decode_mono(engine.request('synthesis', query, style=style))


def stereo(audio, pan):
    theta = (pan + 1) * np.pi / 4
    position = np.sqrt(2) * np.array([np.cos(theta), np.sin(theta)])
    return audio * position if audio.ndim == 2 else audio[:, None] * position


def change_tempo(audio, factor):
    output = ffmpeg(['-v', 'error', *pcm_options(audio, RATE), '-af', f'atempo={factor:.7f}',
                     '-f', 'f32le', 'pipe:1'], audio=audio)
    return np.frombuffer(output.stdout, '<f4').astype(float)


def dialogue(engine, document):
    ids = voice_ids(engine, 'speakers', document['voices'])
    turns = document['turns']
    seconds = document['seconds']
    gaps = sum(row['gap'] for row in turns)
    budget = seconds - gaps - 1.

    def record(speed):
        return [speak(engine, row['text'], ids[row['voice']]['id'], row['speed'] * speed)
                for row in turns]

    takes = record(1.)
    initial = sum(map(len, takes)) / RATE
    speed = float(np.clip(initial / budget, .90, 1.22))
    if abs(speed - 1.) > .025:
        takes = record(speed)
    speech_seconds = sum(map(len, takes)) / RATE
    if speech_seconds > budget + .22:
        correction = (speech_seconds + .08) / budget
        if correction > 1.12:
            raise ValueError('Shorten the dialogue to fit without rushed timing')
        takes = [change_tempo(audio, correction) for audio in takes]
    else:
        correction = 1.

    available = seconds - sum(map(len, takes)) / RATE - 1.
    gap_scale = np.clip(available / gaps, .6, 1.8) if gaps else 1.
    output = np.zeros((round(seconds * RATE), 2))
    info = []
    onset = round(.15 * RATE)
    for row, dry in zip(turns, takes, strict=True):
        preset = [parse_effect(effect) for effect in row['fx']]
        voice = np.repeat(dry[:, None], 2, axis=1)
        wet, lead_in = apply_chain(voice, preset, 120.)
        if lead_in:
            raise ValueError('The dialogue schedule requires aligned effect starts')
        if onset + len(dry) > len(output):
            raise ValueError('Dialogue does not fit before the end of the export')
        # Keep each effect tail out of the next speaker's words.
        pause = round(row['gap'] * gap_scale * RATE)
        wet = wet[:len(dry) + pause + round(.08 * RATE)].copy()
        length = min(len(wet), len(output) - onset)
        edge = min(round(.025 * RATE), length // 2)
        wet[length-edge:length] *= np.linspace(1, 0, edge)[:, None]
        pan = -.22 if row['voice'] == 'mame' else .22
        output[onset:onset+length] += stereo(wet[:length], pan)
        info.append({**row, 'start_seconds': round(onset / RATE, 3),
                     'spoken_seconds': round(len(dry) / RATE, 3)})
        onset += len(dry) + pause
    return output, {'styles': ids, 'speech_rate_multiplier': round(speed * correction, 4), 'turns': info}


def append_note(notes, midi, kana, beats):
    if midi is None and notes and notes[-1]['midi'] is None:
        notes[-1]['beats'] += beats
    else:
        notes.append({'midi': midi, 'kana': kana if midi is not None else '', 'beats': beats})


def score_for(track, document):
    notes = []
    for phrase in document['phrases']:
        if phrase['voice'] == track:
            line = phrase['lead']
        elif 'second' in phrase:
            line = phrase['second']
        else:
            append_note(notes, None, '', 8.)
            continue
        for midi, kana, beats in zip(line, phrase['kana'], phrase['beats'], strict=True):
            append_note(notes, midi, kana, beats)
        append_note(notes, None, '', 8. - sum(phrase['beats']))
    return {'tempo': document['tempo'], 'leading_seconds': .20, 'trailing_seconds': .18, 'notes': notes}


def shape_vowels(query, frame_rate, part):
    f0 = np.array(query['f0'])
    volume = np.array(query['volume'])
    index = 0
    # Small long-vowel motion leaves mora boundaries and consonants intact.
    for phoneme in query['phonemes']:
        frames = phoneme['frame_length']
        if phoneme['phoneme'] in {'a', 'i', 'u', 'e', 'o'} and frames / frame_rate > .66:
            clock = np.arange(frames) / frame_rate
            rise = smoothstep((clock - .32) / .27)
            release = smoothstep((clock[-1] - clock) / .09)
            hz = 5.15 if part == 'mame' else 5.55
            cents = (17 if part == 'mame' else 12) * rise * release * np.sin(2*np.pi*hz*clock)
            f0[index:index+frames] *= 2 ** (cents / 1200)
            volume[index:index+frames] *= 1 + .10 * rise * release
        index += frames
    return {**query, 'f0': f0.tolist(), 'volume': volume.tolist(), 'volumeScale': .80, 'outputStereo': False}


def duet(engine, document):
    voices = voice_ids(engine, 'singers', document['voices'])
    first = engine.inspect(decoder_style=voices['mame']['id'])
    rate, teacher = first['frame_rate'], first['teacher']['id']
    seconds = document['seconds']
    if not np.isclose(8 * len(document['phrases']) * 60 / document['tempo'], seconds):
        raise ValueError('The phrase grid does not match the duet duration')
    tracks = {}
    scores = {}
    for track in voices:
        score = score_for(track, document)
        compiled = compile_score(score, rate)
        query = engine.request('sing_frame_audio_query', compiled, style=teacher)
        shaped = shape_vowels(query, rate, track)
        samples = decode_mono(engine.request('frame_synthesis', shaped, style=voices[track]['id']))
        length = round(seconds * RATE)
        samples = samples[:length].copy()
        if len(samples) < length:
            samples = np.pad(samples, (0, length - len(samples)))
        samples[-round(.055 * RATE):] *= np.linspace(1, 0, round(.055 * RATE))
        active = np.abs(samples) > .065 * np.max(np.abs(samples))
        samples *= .095 / rms(samples[active])
        scores[track] = score
        tracks[track] = samples
    panning = {'mame': -.36, 'tsun': .36}
    stereo_tracks = {name: stereo(audio, panning[name]) for name, audio in tracks.items()}
    combined = stereo_tracks['mame'] + stereo_tracks['tsun']
    phrases = [
        {**{field: row[field] for field in ('voice', 'lyric')}, 'harmony': 'second' in row,
         'start_seconds': round(index * 8 * 60 / document['tempo'] + .20, 2)}
        for index, row in enumerate(document['phrases'])
    ]
    return combined, {'styles': voices, 'teacher': first['teacher_character'],
                      'tempo': document['tempo'], 'instrumental_tracks': 0,
                      'phrases': phrases}, stereo_tracks, scores


def encode(track, file, target, trim_dialogue_peaks=False):
    source = meters(track, RATE)
    if trim_dialogue_peaks:
        prepared = track * gain(target - source['integrated_lufs'])
        limited = ffmpeg(['-v', 'error', *pcm_options(prepared, RATE), '-af',
                          'alimiter=limit=.75:attack=4:release=63:level=disabled:latency=1',
                          '-f', 'f32le', 'pipe:1'], audio=prepared)
        track = np.frombuffer(limited.stdout, '<f4').astype(float).reshape(-1, 2)
        if len(track) != len(prepared):
            raise ValueError('The dialogue peak limiter changed the duration')
        source = meters(track, RATE)
    db_change = min(target - source['integrated_lufs'], -1.55 - source['true_peak_dbtp'])
    write_audio(file, track * gain(db_change), RATE, CREDIT)
    decoded = load_audio(file, RATE, 2)
    return {'seconds': round(len(decoded) / RATE, 4), **meters(decoded, RATE)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--engine', default='http://127.0.0.1:50021')
    parser.add_argument('--engine-exe', type=Path)
    parser.add_argument('--stems', action='store_true', help='Write isolated duet WAV and MIDI in the output folder')
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    conversation = json_file(PROJECT / 'dialogue.json')
    song = json_file(PROJECT / 'duet.json')
    with engine_session(args.engine, args.engine_exe, args.out / 'engine.log') as engine:
        engine_version = engine.request('version')
        talk_mix, talk_info = dialogue(engine, conversation)
        talk_info['output'] = encode(talk_mix, args.out / 'dialogue.mp3', -18., trim_dialogue_peaks=True)
        print('Dialogue', talk_info['output'], flush=True)
        song_mix, song_info, voices, scores = duet(engine, song)
        song_info['output'] = encode(song_mix, args.out / 'duet-acapella.mp3', -18.)
        print('Duet', song_info['output'], flush=True)
    if args.stems:
        for name, audio in voices.items():
            write_audio(args.out / f'{name}.wav', audio, RATE, CREDIT)
            (args.out / f'{name}.mid').write_bytes(midi_bytes(scores[name]))
    report = {'credit': CREDIT, 'engine_version': engine_version, 'dialogue': talk_info, 'duet': song_info}
    (args.out / 'analysis.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
