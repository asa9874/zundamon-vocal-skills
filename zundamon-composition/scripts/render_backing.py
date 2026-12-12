"""Render the authored instrumental events with a small deterministic audition synth."""

import argparse
from functools import lru_cache
from pathlib import Path
import sys

import numpy as np
from scipy import signal

from song_project import ROOT, read_project, seconds_at

sys.path.insert(0, str(ROOT / 'zundamon-vocal-mixing' / 'scripts'))
from audio_io import write_audio

RATE = 48000
PATCHES = {'piano', 'ep', 'strings', 'bell', 'pulse', 'chip', 'drive-guitar', 'clean-guitar',
           'sub', 'picked-bass', 'round-bass'}


def edge(time, seconds, attack, release):
    return np.clip(time / attack, 0, 1) * np.clip((seconds - time) / release, 0, 1)


@lru_cache(maxsize=128)
def voice(patch, midi, count):
    time = np.arange(count) / RATE
    duration = count / RATE
    hz = 440 * 2 ** ((midi - 69) / 12)
    p = 2 * np.pi * hz * time
    fundamental = np.sin(p)
    if patch in ('sub', 'round-bass', 'picked-bass'):
        overtones = {'sub': (.16, .06), 'round-bass': (.28, .13), 'picked-bass': (.42, .25)}[patch]
        wave = fundamental + overtones[0] * np.sin(2*p) + overtones[1] * np.sin(3*p)
        note = wave * edge(time, duration, .009, .04) * (.62 + .38 * np.exp(-time * 8))
        return np.column_stack((note, note))
    if patch in ('piano', 'ep', 'bell', 'clean-guitar'):
        overtone = {'piano': 2.004, 'ep': 2.001, 'bell': 3.08, 'clean-guitar': 2.002}[patch]
        index = {'piano': .77, 'ep': 1.17, 'bell': 1.83, 'clean-guitar': .65}[patch]
        decay = {'piano': 1.9, 'ep': 1.45, 'bell': 2.8, 'clean-guitar': 3.8}[patch]
        env = edge(time, duration, .006, .052) * np.exp(-time * decay)
        harmonic = np.sin(p + index * np.exp(-time * 8) * np.sin(p * overtone))
        body = .23 * np.sin(p * (2.008 if patch == 'piano' else 2))
        note = env * (harmonic + body * np.exp(-time * 4))
        separation = .12 * env * np.sin((p * 1.0018) + .9)
        return np.column_stack((note + separation, note - separation))
    tones = []
    for detune in (.998, 1.002):
        phase = p * detune
        harmonics = np.sin(phase) + .43 * np.sin(2*phase) + .23 * np.sin(3*phase)
        if patch == 'drive-guitar':
            harmonics += .18 * np.sin(4 * phase) + .12 * np.sin(7 * phase)
            note = np.tanh(1.73 * harmonics) * (.57 + .43 * np.exp(-time * 8))
            attack, release = .006, .033
        elif patch == 'strings':
            note = .78 * harmonics + .14 * np.sin(phase * 4 + .8)
            attack, release = .14, .15
        else:
            harmonics = .82 * np.sin(phase) + (.26 if patch == 'chip' else .38) * np.sin(3 * phase)
            note = harmonics + .13 * np.sin(5 * phase + time * 8)
            attack, release = .006, .037
        tones.append(note * edge(time, duration, min(attack, duration * .4), min(release, duration * .35)))
    return np.column_stack(tones)


@lru_cache(maxsize=32)
def drum(midi):
    time = np.arange(round(.55 * RATE)) / RATE
    raw = np.random.default_rng(127 + midi).standard_normal(len(time))
    def noise(lo, hi):
        filt = signal.butter(2, (lo, hi), 'bandpass', fs=RATE, output='sos')
        return signal.sosfilt(filt, raw)

    if midi in (35, 36):
        p = 2 * np.pi * (49 * time + 1.9 * (1 - np.exp(-time * 48)))
        hit = .98 * np.sin(p) * np.exp(-time * 17) + .19 * noise(1800, 7100) * np.exp(-time * 110)
    elif midi in (37, 38, 39, 40):
        shell = .26 * np.sin(2 * np.pi * 183 * time) * np.exp(-time * 34)
        grit = .64 * noise(750, 8500) * np.exp(-time * (51 if midi in (37, 39) else 33))
        hit = shell + grit
    elif midi in (42, 44, 46, 49, 51, 53, 57, 59):
        length = 68 if midi in (42, 44) else (19 if midi == 46 else 12)
        metal = .16 * np.sin(2 * np.pi * 6179 * time) + .12 * np.sin(2 * np.pi * 7837 * time)
        hit = (.55 * noise(4500, 16500) + metal) * np.exp(-time * length)
    else:
        hz = 108 + max(0, midi - 43) * 11
        hit = .56 * np.sin(2 * np.pi * hz * time) * np.exp(-time * 31) + .15 * noise(1250, 6000) * np.exp(-time * 45)
    return hit * edge(time, time[-1], .002, .028)


def backing_audio(project):
    tempo = project['tempo_map']
    lead_in = project.get('leading_seconds', .24)
    total = seconds_at(project['end_beat'], tempo) + lead_in + project.get('trailing_seconds', .18)
    out = np.zeros((round(total * RATE), 2), dtype=np.float32)
    labels = {row['id']: row for row in project['tracks']}
    latch = {}
    def sample(beat):
        if beat not in latch:
            latch[beat] = round((lead_in + seconds_at(beat, tempo)) * RATE)
        return latch[beat]

    reverb_feed = np.zeros_like(out)
    last = len(out)
    for note in project['notes']:
        track = labels[note['track']]
        role = track['role']
        if role == 'lead':
            continue
        start_beat = note['start_beat']
        end_beat = start_beat + note['duration_beats']
        start = sample(start_beat)
        rate_amp = note.get('velocity', .72) ** 1.15 * track.get('gain', .32)
        pan = track.get('pan', 0)
        if role == 'drums':
            sound = drum(note['midi'])[:, None]
            if note['midi'] in (42, 44, 46, 51, 53, 59):
                pan += .24
        else:
            count = max(2, sample(end_beat) - start)
            patch = track.get('patch', 'piano')
            if patch not in PATCHES:
                raise ValueError(f'Unknown backing synth patch {patch!r}')
            sound = voice(patch, note['midi'], count)
            if role in ('keys', 'arp'):
                pan += (note['midi'] - 62) * .007
        n = min(len(sound), last - start)
        balance = np.sqrt([1 - np.clip(pan, -1, 1), 1 + np.clip(pan, -1, 1)])
        item = sound[:n] * (rate_amp * balance)
        out[start:start + n] += item
        if role in ('keys', 'arp'):
            reverb_feed[start:start + n] += item
    for delay, wet, flipped in ((.021, .14, True), (.039, .10, False), (.073, .055, True), (.114, -.035, False)):
        samples = round(delay * RATE)
        source = reverb_feed[:-samples, ::-1] if flipped else reverb_feed[:-samples]
        out[samples:] += wet * source
    ending = min(len(out), round(.18 * RATE))
    out[-ending:] *= np.linspace(1, 0, ending)[:, None]
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.out.suffix != '.wav' or args.out.resolve() == args.project.resolve():
        parser.error('Choose a separate .wav file for the backing')
    write_audio(args.out, backing_audio(read_project(args.project)), RATE, 'Original arrangement')


if __name__ == '__main__':
    main()
