"""Build and render the original audition phrases and the J-POP arrangement fixture."""

import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from render_instruments import CATALOG, json_report, read, render
from timeline import ROOT, validate

CHORDS = ((57, 60, 64, 71), (53, 60, 64, 69), (55, 62, 64, 69), (55, 59, 62, 67), (57, 60, 64, 69))
ROOT_BASS = (33, 41, 31, 31, 33)


def new_project(name):
    role = 'drums' if 'drums' in name or name == 'hand-percussion' else 'instrument'
    return {'version': 1, 'title': name.replace('-', ' ').title(), 'end_beat': 20, 'leading_seconds': .24,
            'trailing_seconds': 1.20, 'tempo_map': [{'beat': 0, 'bpm': 108}],
            'meter_map': [{'beat': 0, 'numerator': 4, 'denominator': 4}],
            'tracks': [{'id': name, 'role': role, 'instrument': name}], 'notes': [], 'instrument_controls': []}


def note(project, key, at, beats, vel, art=None, track=None):
    n = {'id': f'vi-{len(project["notes"]):04}', 'track': track or project['tracks'][0]['id'], 'midi': key,
         'start_beat': at, 'duration_beats': beats, 'velocity': vel}
    if art:
        n['articulation'] = art
    project['notes'].append(n)


def cc(project, at, number, value, track=None):
    project['instrument_controls'].append({'track': track or project['tracks'][0]['id'], 'beat': at,
                                           'type': 'cc', 'cc': number, 'value': value})


def bend(project, at, value):
    project['instrument_controls'].append({'track': project['tracks'][0]['id'], 'beat': at,
                                           'type': 'bend', 'value': value})


def curve(project, parameter, points, track=None):
    project['instrument_controls'] += [{'track': track or project['tracks'][0]['id'], 'beat': at,
                                        'type': 'parameter', 'parameter': parameter, 'value': value}
                                       for at, value in points]


def keys(project, electric=False):
    for bar, chord in enumerate(CHORDS):
        at = bar * 4
        if electric:
            for position, length, velocity in ((0., .80, .57), (1.5, .52, .72), (2.75, .92, .83)):
                for lane, pitch in enumerate(chord):
                    note(project, pitch, at + position + lane * .027, length, velocity - lane * .028)
        else:
            note(project, ROOT_BASS[bar] + 12, at, 2.75, .72)
            for i, pick in enumerate((0, 2, 1, 3, 2, 1)):
                note(project, chord[pick], at + .48 + i * .47, .38, .45 + .07 * i)
            if bar == 4:
                for i, key in enumerate(chord):
                    note(project, key, 19.28 + i * .035, .58, .71)
    for at in (0.10, 4.04, 8.04, 12.04, 16.04):
        cc(project, at, 64, 127)
        cc(project, at + 3.79, 64, 0)
    if electric:
        cc(project, .05, 11, 85)
        cc(project, 7.96, 11, 114)


def guitars(project, electric=False):
    voicings = ((45, 52, 57, 60, 64), (41, 48, 53, 57, 60), (43, 50, 55, 57, 62),
                (43, 50, 55, 59, 62), (45, 52, 57, 60, 64))
    for bar, tones in enumerate(voicings):
        at = 4 * bar
        if bar in (0, 2, 4):
            for hit, ordering, level in ((.10, tones, .70), (1.52, tones[::-1], .52), (2.76, tones, .79)):
                for i, pitch in enumerate(ordering):
                    note(project, pitch, at + hit + i * .032, .62 if i else .72, level - .035 * i)
        else:
            for i, pitch in enumerate((tones[0], tones[2], tones[4], tones[3], tones[1], tones[4], tones[2])):
                note(project, pitch, at + i * .51, .32 if electric else .49, .54 + .04 * (i % 3))
    if electric:
        note(project, 64, 18.25, .64, .86)
        for at, value in ((18.25, 0), (18.43, 3900), (18.64, 2200), (18.89, 0)):
            bend(project, at, value)


def bass(project, synth=False):
    lines = ((33, 33, 40, 43, 36), (41, 41, 45, 43, 40), (31, 38, 40, 43, 38),
             (31, 35, 38, 41, 40), (33, 36, 40, 45, 33))
    for bar, line in enumerate(lines):
        for key, (at, length, velocity) in zip(line, ((0., .60, .90), (.73, .29, .63), (1.5, .46, .76),
                                                      (2.13, .38, .73), (3., .76, .82)), strict=True):
            note(project, key + (0 if not synth else (12 if bar == 3 else 0)), bar * 4 + at, length, velocity)


def drums(project, electronic=False):
    for bar in range(5):
        at = 4 * bar
        for i in range(8):
            note(project, 46 if (i == 7 and bar % 2) else 42, at + i / 2 + (0.018 if i % 2 else 0),
                 .14, .50 + (.15 if i % 2 == 0 else .0))
        for kick in ((0, 1.75, 2.5) if electronic else (0, 2, 2.75)):
            note(project, 36, at + kick, .19, .88 if kick == 0 else .76)
        for snare in (1, 3):
            note(project, 38, at + snare, .15, .81 if snare == 3 else .76)
        if bar in (0, 4):
            note(project, 49, at, .18, .69)
    for i, pitch in enumerate((38, 50, 48, 47, 45, 43)):
        note(project, pitch, 18.50 + .235 * i, .15, .68 + i * .035)


def orchestra(project, name):
    if name == 'strings':
        for bar, harmony in enumerate(CHORDS):
            for i, pitch in enumerate(harmony):
                note(project, pitch, 4 * bar + .08 + i * .017, 3.4, .76 if i % 2 else .71, 'sustain')
        for i, at in enumerate((0., 3, 6, 9, 12, 15, 18, 19.3)):
            cc(project, at, 1, (49, 63, 79, 115, 56, 83, 111, 62)[i])
        return
    base = {'violin': 67, 'cello': 45, 'flute': 67, 'trumpet': 60}[name]
    for at, delta, length, vel in ((.14, 0, 2.0, .64), (2.48, 4, 1.18, .67), (4.1, 7, 2.5, .61),
                                   (7.0, 6, .6, .71), (8.0, 4, .29, .76), (8.6, 6, .27, .72),
                                   (9.38, 7, .26, .75), (10.19, 9, .30, .87),
                                   (12.1, 7, 1.29, .70), (14.0, 4, 1.38, .72),
                                   (16.12, 2, .90, .73), (17.43, 0, 1.8, .65)):
        art = 'staccato' if 8 <= at < 12 else 'sustain'
        if name in ('violin', 'cello') and 12 <= at < 16:
            art = 'pizzicato'
        if name == 'violin' and at == 4.1:
            art = 'tremolo'
        note(project, base + delta, at, length, vel, art)
    for at, value in ((0., 59), (1., 82), (2., 103), (4., 63), (5.2, 102), (6.25, 116),
                      (8., 105), (12., 86), (15.7, 74), (17., 108), (18.8, 52)):
        cc(project, at, 1, value)


def synth(project, name):
    if name == 'synth-pad':
        for bar, chord in enumerate(CHORDS):
            for i, pitch in enumerate(chord):
                note(project, pitch - (12 if i == 0 else 0), bar * 4 + i * .038, 3.34, .66 + .04 * i)
        curve(project, 'A Filter 1 Cutoff', [(0, .42), (5.25, .57), (10.7, .68), (17, .54), (20, .40)])
    elif name == 'synth-pluck':
        for bar, chord in enumerate(CHORDS):
            for i, at in enumerate((.18, .75, 1.50, 2.25, 2.75, 3.38)):
                note(project, chord[(2*i+bar+i//2) % 4] + (12 if i in (2, 5) else 0), bar * 4 + at, .26, .46 + .08 * (i % 4))
        curve(project, 'A Filter 1 Cutoff', [(0, .48), (6, .69), (11, .82), (16, .61), (20, .79)])
    else:
        for i, (at, pitch, duration) in enumerate(((.16, 69, .69), (1, 72, .48), (1.64, 76, .92), (3.14, 74, .72),
                                                    (4., 72, .46), (4.66, 76, .53), (5.4, 79, 1.44), (7.25, 76, .52),
                                                    (8.18, 74, .62), (9., 72, .52), (10., 69, 1.47), (12.04, 71, .51),
                                                    (12.76, 74, .57), (13.56, 77, .68), (14.5, 79, 1.05), (16.2, 81, .95),
                                                    (17.46, 76, .46), (18.09, 69, 1.47))):
            note(project, pitch, at, duration, .67 + .05 * (i % 4))
        curve(project, 'A Filter 1 Cutoff', [(0, .54), (6, .79), (11, .57), (16, .79), (20, .55)])
        for at, value in ((5.45, 0), (5.64, 3200), (6.02, 1400), (6.31, 0), (16.21, -3600), (16.54, 0)):
            bend(project, at, value)


def audition(name):
    p = new_project(name)
    if name in ('grand-piano', 'electric-piano'):
        keys(p, name == 'electric-piano')
    elif name in ('acoustic-guitar', 'electric-guitar', 'gm-overdrive'):
        guitars(p, name != 'acoustic-guitar')
    elif name in ('electric-bass', 'gm-electric-bass', 'gm-synth-bass'):
        bass(p, name == 'gm-synth-bass')
    elif 'drums' in name:
        drums(p, name == 'electronic-drums')
    elif name in ('strings', 'violin', 'cello', 'flute', 'trumpet'):
        orchestra(p, name)
    elif name.startswith('synth-'):
        synth(p, name)
    elif name == 'hand-percussion':
        for bar in range(5):
            for at, pitch, vel in ((0., 64, .72), (.52, 69, .47), (.92, 60, .71), (1.42, 62, .59),
                                    (1.93, 70, .53), (2.38, 63, .74), (3.11, 60, .78), (3.68, 61, .56)):
                note(p, pitch, bar * 4 + at, .13, vel)
    elif name == 'transition-fx':
        for at, pitch, vel in ((.10, 56, .62), (4.5, 60, .75), (9.2, 58, .84), (14.75, 62, .92), (17, 69, .76)):
            note(p, pitch, at, 2.45, vel)
    elif name == 'glockenspiel':
        for bar, chord in enumerate(CHORDS):
            for i, at in enumerate((.25, 1.25, 2.05, 2.87, 3.62)):
                note(p, chord[(i+bar) % 4] + 12, 4 * bar + at, .28, .57 + .055 * i)
    else:
        raise ValueError(f'Unscored demo instrument: {name}')
    validate(p)
    return p


def j_pop():
    p = read(ROOT / 'songwriting-demos' / 'tracks' / 'integrated' / 'j-pop' / 'b' / 'project.json')
    p['title'] += ' — Virtual Instruments'
    p['trailing_seconds'] = 1.15
    p['instrument_controls'] = []
    assignment = {'keys': ('grand-piano', 1.38, -.16), 'arp': ('electric-guitar', 1.35, .31),
                  'bass': ('electric-bass', 1.21, 0), 'drums': ('acoustic-drums', 1.03, 0)}
    for track in p['tracks']:
        if track['id'] in assignment:
            instrument, fader, pan = assignment[track['id']]
            track.update(instrument=instrument, gain=fader, pan=pan)
    for n in p['notes']:
        if n['track'] == 'bass' and n['midi'] > 46:
            n['midi'] -= 12
        if n['track'] == 'drums' and n['midi'] not in (36, 37, 38, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 53, 55, 57, 59):
            n['midi'] = 38 if n['midi'] == 39 else 42
    p['tracks'] += [
        {'id': 'strings-section', 'role': 'strings', 'instrument': 'strings', 'gain': 1.49, 'pan': -.09},
        {'id': 'horizon', 'role': 'pad', 'instrument': 'synth-pad', 'gain': .29, 'pan': .15},
        {'id': 'flute-reply', 'role': 'winds', 'instrument': 'flute', 'gain': 1.41, 'pan': -.28},
        {'id': 'machine-accents', 'role': 'drums', 'instrument': 'electronic-drums', 'gain': .39, 'pan': .11},
    ]
    for chord in p['chords']:
        at, duration = chord['start_beat'], chord['duration_beats']
        if 48 <= at < 96 or 132 <= at < 160:
            for i, pitch in enumerate(chord['voicing'][:3]):
                note(p, pitch, at + .09 + i * .02, duration - .21, .70, 'sustain', 'strings-section')
        if 64 <= at < 96 or 136 <= at < 160:
            for pitch in chord['voicing'][1:3]:
                note(p, pitch, at + .17, duration - .37, .68, track='horizon')
        if 136 <= at < 160:
            for offset, key, velocity in ((.52, 42, .59), (2.26, 36, .66), (3.48, 46, .67)):
                note(p, key, at + offset, .13, velocity, track='machine-accents')
    for at, key, duration, art in ((2.1, 71, .69, 'sustain'), (3.0, 74, 1.65, 'sustain'),
                                    (9.9, 76, .38, 'staccato'), (10.55, 74, .43, 'staccato'),
                                    (11.12, 71, 1.55, 'sustain'), (97.2, 74, .67, 'sustain'),
                                    (98.0, 76, .48, 'staccato'), (98.69, 79, 1.28, 'sustain'),
                                    (100.22, 76, .53, 'sustain'), (101.02, 74, .68, 'sustain'),
                                    (102.1, 69, 1.35, 'sustain'), (163.2, 67, 2.30, 'sustain')):
        note(p, key, at, duration, .71, art, 'flute-reply')
    for at, value in ((0, 74), (8, 91), (48, 66), (54, 78), (61, 108), (73, 94),
                      (90, 74), (96, 99), (129, 62), (136, 104), (152, 84), (160, 62)):
        cc(p, at, 1, value, 'strings-section')
        cc(p, at, 1, value, 'flute-reply')
    for at in (0.05, 4.05, 8.05, 12.05, 120.05, 124.05, 128.05, 132.05, 160.05, 164.05):
        cc(p, at, 64, 127, 'keys')
        cc(p, at + 3.73, 64, 0, 'keys')
    curve(p, 'A Filter 1 Cutoff', [(0, .42), (63, .43), (73, .55), (88, .63), (96, .48),
                                 (135, .40), (144, .62), (159, .54)], 'horizon')
    validate(p)
    return p


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only', action='append', help='Render a catalog ID or j-pop')
    parser.add_argument('--projects-only', action='store_true')
    args = parser.parse_args()
    catalog = read(CATALOG)
    failures = []
    for name in args.only or [*catalog['instruments'], 'j-pop']:
        try:
            project = j_pop() if name == 'j-pop' else audition(name)
            path = HERE / 'projects' / (name + '.json')
            path.parent.mkdir(parents=True, exist_ok=True)
            json_report(path, project)
            if not args.projects_only:
                report = render(project, catalog, HERE.parent, HERE / 'rendered' / name, strict=True)
                print(f'{name}: {report["duration_s"]:.2f}s | {len(report["stems"])} part(s)', flush=True)
        except (ValueError, OSError, RuntimeError, KeyError) as error:
            failures.append(name)
            print(f'FAILED {name}: {error}', file=sys.stderr, flush=True)
    if failures:
        parser.exit(1, f'{len(failures)} demo renders failed: {", ".join(failures)}\n')


if __name__ == '__main__':
    main()
