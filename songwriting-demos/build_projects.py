"""Expand the study authors' shorthand into inspectable Song Projects."""

import argparse
from bisect import bisect_right
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[1]
STUDY = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / 'zundamon-composition' / 'scripts'))
from song_project import validate, write_json
from japanese import alignment_for, moras

FAMILIES = ('composition', 'lyrics', 'integrated')
CONDITIONS = ('a', 'b')
# Timbral assignments are controls of the listening experiment. The scores carry all events.
TIMBRES = {
    'kawaii': [('pulse', 81), ('bell', 10), ('sub', 38)],
    'j-pop': [('piano', 0), ('clean-guitar', 27), ('round-bass', 33)],
    'anime': [('drive-guitar', 29), ('bell', 10), ('picked-bass', 34)],
    'ballad': [('piano', 0), ('strings', 48), ('round-bass', 33)],
    'denpa': [('pulse', 81), ('chip', 80), ('sub', 38)],
    'rock': [('drive-guitar', 29), ('clean-guitar', 27), ('picked-bass', 34)],
    'jazz-rnb': [('ep', 4), ('clean-guitar', 27), ('round-bass', 33)],
}


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def melodic_events(score):
    offset = Fraction()
    events = []
    for token in score.split():
        pitch, length = token.split(':')
        duration = Fraction(length)
        if duration <= 0:
            raise ValueError(f'Invalid melody duration {token}')
        if pitch.lower() != 'r':
            events.append((int(pitch), float(offset), float(duration)))
        offset += duration
    if abs(offset - 8) > Fraction(1, 100000):
        raise ValueError(f'Melody totals {float(offset):g} beats instead of 8: {score}')
    return events


def vocal_cells(source):
    return [source['cells'][cell] for section in source['sections'] for cell in section['cells']
            if 'melody' in source['cells'][cell]]


def fixed_text_key(source):
    return [tuple(cell[key] for key in ('ja', 'reading', 'ko')) for cell in vocal_cells(source)]


def merge(family, shared, condition):
    if family == 'integrated':
        return deepcopy(condition)
    result = deepcopy(shared)
    result['title'] = condition['title']
    fields = {'melody', 'chords'} if family == 'composition' else {'ja', 'reading', 'ko'}
    for cell, edits in condition['cells'].items():
        if set(edits) - fields or cell not in result['cells']:
            raise ValueError(f'{family}: unpermitted edit in cell {cell!r}')
        result['cells'][cell].update(edits)
    if family == 'composition':
        for field in ('sections', 'grooves'):
            if field in condition:
                result[field] = deepcopy(condition[field])
        if fixed_text_key(shared) != fixed_text_key(result):
            raise ValueError('Composition comparison changed fixed lyric sequence')
    return result


def arrangement(source, slug, brief):
    lead = {'id': 'lead', 'role': 'lead', 'pan': 0, 'program': 53, 'name': 'Zundamon lead'}
    tracks = [lead]
    for role, (patch, program), pan, fader in zip(('keys', 'arp', 'bass'), TIMBRES[slug],
                                                (-.22, .31, 0), (.25, .26, .34), strict=True):
        tracks.append({'id': role, 'role': role, 'patch': patch, 'program': program,
                       'pan': pan, 'gain': fader, 'name': f'{role} ({patch})'})
    tracks.append({'id': 'drums', 'role': 'drums', 'patch': 'kit', 'program': 0, 'pan': 0, 'gain': .47})
    end = brief['bars'] * 4
    numerator, denominator = brief['meter']
    project = {'version': 1, 'title': source['title'], 'genre': brief['genre'], 'target_key': brief['pitch_center'],
               'end_beat': end, 'tempo_map': [{'beat': 0, 'bpm': brief['bpm']}],
               'meter_map': [{'beat': 0, 'numerator': numerator, 'denominator': denominator}],
               'tracks': tracks, 'sections': [], 'phrases': [], 'chords': [], 'notes': [], 'lyrics': []}

    def add_note(track, note_id, at, duration, pitch, velocity, **info):
        project['notes'].append({'id': note_id, 'track': track, 'start_beat': round(at, 9),
                                 'duration_beats': round(duration, 9), 'midi': pitch,
                                 'velocity': velocity, **info})

    at = 0
    for ordinal, section in enumerate(source['sections'], 1):
        name = f's{ordinal:02d}'
        section_end = at + 8 * len(section['cells'])
        project['sections'].append({'id': name, 'label': section['name'], 'role': section['role'],
                                    'start_beat': at, 'end_beat': section_end})
        groove = source['grooves'][section['groove']]
        for cell_no, cell_id in enumerate(section['cells'], 1):
            identifier = f'{name}-{cell_no:02d}'
            cell = source['cells'][cell_id]
            if 'melody' in cell:
                melody = melodic_events(cell['melody'])
                count = len(moras(cell['reading']))
                if len(melody) != count:
                    raise ValueError(f'{slug}/{cell_id}: melody has {len(melody)} sung notes for {count} morae')
                project['phrases'].append({'id': identifier, 'section_id': name,
                                           'start_beat': at, 'end_beat': at + 8, 'source_cell': cell_id})
                project['lyrics'].append({'id': identifier + '-lyric', 'phrase_id': identifier,
                                          **{key: cell[key] for key in ('ja', 'reading', 'ko')}})
                for index, (pitch, offset, duration) in enumerate(melody, 1):
                    add_note('lead', f'{identifier}-note{index:02d}', at + offset, duration, pitch,
                             .73, phrase_id=identifier)
            chord_starts, local = [], 0.
            for index, chord in enumerate(cell['chords']):
                symbol, bass, voicing, *data = chord
                length = float(Fraction(str(data[0]))) if data else 4.
                part = {'id': f'{identifier}-chord{index}', 'start_beat': at + local, 'duration_beats': length,
                        'symbol': symbol, 'bass_midi': bass, 'voicing': voicing}
                project['chords'].append(part)
                chord_starts.append(local)
                local += length
            if abs(local - 8) > 1e-6:
                raise ValueError(f'{slug}/{cell_id}: chord durations need to total eight beats')
            for bar in (0, 4):
                for track in ('bass', 'keys', 'arp', 'drums'):
                    for index, event in enumerate(groove.get(track, [])):
                        t = bar + float(Fraction(str(event[0])))
                        if not bar <= t < bar + 4:
                            raise ValueError(f'{slug}/{section["groove"]}: bar-local event out of bounds')
                        chord = cell['chords'][bisect_right(chord_starts, t + 1e-8) - 1]
                        symbol, bass, voicing = chord[:3]
                        duration = min(float(Fraction(str(event[-2]))), end - at - t)
                        velocity = event[-1]
                        if track == 'keys':
                            pitches = voicing
                            velocity /= max(1, len(pitches) ** .48)
                        elif track == 'arp':
                            pitch_index = int(event[1])
                            if not 0 <= pitch_index < len(voicing) or pitch_index != event[1]:
                                raise ValueError(f'{slug}/{cell_id}: arp pitch index not found in {symbol}')
                            pitches = [voicing[pitch_index]]
                        elif track == 'drums':
                            pitches = [event[1]]
                        else:
                            pitches = [bass + event[1]]
                        for lane, pitch in enumerate(pitches):
                            tag = f'{identifier}-{bar}-{track}-{index}-{lane}'
                            if int(pitch) != pitch:
                                raise ValueError(f'{slug}/{cell_id}: accompaniment pitch must be an integer')
                            add_note(track, tag, at + t, duration, int(pitch), velocity)
            at += 8
    if at != end:
        raise ValueError(f'{slug}: form length is {at} beats instead of {end}')
    project['alignments'] = alignment_for(project)
    validate(project)
    return project


def load_take(family, condition, slug):
    brief = read(STUDY / 'briefs.json')[slug]
    edited = read(STUDY / 'authoring' / f'{condition}-{family}.json')[slug]
    shared = read(STUDY / 'authoring' / 'shared.json')[slug] if family != 'integrated' else None
    return arrangement(merge(family, shared, edited), slug, brief)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=STUDY / 'tracks')
    parser.add_argument('--family', choices=FAMILIES, action='append')
    parser.add_argument('--condition', choices=CONDITIONS, action='append')
    parser.add_argument('--genre', action='append')
    args = parser.parse_args()
    for family in args.family or FAMILIES:
        for slug in args.genre or TIMBRES:
            for condition in args.condition or CONDITIONS:
                project = load_take(family, condition, slug)
                write_json(args.out / family / slug / condition / 'project.json', project)


if __name__ == '__main__':
    main()
