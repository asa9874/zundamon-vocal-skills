"""Validate, analyze and export an authored Song Project."""

import argparse
from collections import Counter, defaultdict
from itertools import pairwise
import json
import math
from pathlib import Path
import struct
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / name / 'scripts') for name in ('zundamon-lyric-writing', 'zundamon-vocal-tuning')]
from japanese import engine_units, moras, vowel
from lead_sheet import musicxml
from score import compile_score, midi_bytes


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def read_project(path):
    document = json.loads(path.read_text(encoding='utf-8-sig'))
    validate(document)
    return document


def bounded(value, low, high, name):
    if type(value) not in (int, float) or not low <= value <= high:
        raise ValueError(f'{name} must be between {low:g} and {high:g}')
    return value


def indexed(rows, label):
    indexed_rows = {}
    for row in rows:
        name = row['id']
        if not isinstance(name, str) or not name or name in indexed_rows:
            raise ValueError(f'Duplicate or invalid {label} ID {name!r}')
        indexed_rows[name] = row
    return indexed_rows


def midi(value):
    if type(value) is not int or not 0 <= value <= 127:
        raise ValueError(f'{value!r} is not a MIDI note or program in [0,127]')
    return value


def validate(project):
    if type(project['version']) is not int or project['version'] != 1:
        raise ValueError('Song Project version must be 1')
    stop = bounded(project['end_beat'], .01, 100000, 'end_beat')
    ppq = project.get('ppq', 480)
    if type(ppq) is not int or not 24 <= ppq <= 32767:
        raise ValueError('Invalid MIDI PPQ')
    for name in ('tempo_map', 'meter_map'):
        points = project[name]
        beats = [bounded(cue['beat'], 0, stop, name) for cue in points]
        if not beats or beats[0] != 0 or any(a >= b for a, b in pairwise(beats)):
            raise ValueError(f'{name} must begin at zero and increase')
    for cue in project['tempo_map']:
        bounded(cue['bpm'], 4, 600, 'BPM')
    for cue in project['meter_map']:
        if (type(cue['numerator']) is not int or not 1 <= cue['numerator'] <= 255
                or type(cue['denominator']) is not int or cue['denominator'] not in (1, 2, 4, 8, 16, 32)):
            raise ValueError('Meter requires an integer numerator and power-of-two denominator')
    tracks = indexed(project['tracks'], 'track')
    sections = indexed(project.get('sections', []), 'section')
    phrases = indexed(project.get('phrases', []), 'phrase')
    lyrics = indexed(project.get('lyrics', []), 'lyric')
    notes = indexed(project['notes'], 'note')
    indexed(project.get('chords', []), 'chord')
    lead = [key for key, track in tracks.items() if track['role'] == 'lead']
    if len(lead) > 1:
        raise ValueError('Use one lead track and label additional tracks as accompaniment')
    for track in tracks.values():
        midi(track.get('program', 0))
        bounded(track.get('pan', 0), -1, 1, 'pan')
    for group in (sections, phrases):
        for row in group.values():
            if bounded(row['start_beat'], 0, stop, row['id']) >= bounded(row['end_beat'], 0, stop, row['id']):
                raise ValueError(f'{row["id"]} must have positive length')
            if 'section_id' in row:
                section = sections[row['section_id']]
                if not section['start_beat'] <= row['start_beat'] < row['end_beat'] <= section['end_beat']:
                    raise ValueError(f'{row["id"]} extends beyond its section')
    for left, right in pairwise(sorted(sections.values(), key=lambda row: row['start_beat'])):
        if left['end_beat'] > right['start_beat']:
            raise ValueError('Sections overlap')
    for left, right in pairwise(sorted(project.get('chords', []), key=lambda row: row['start_beat'])):
        if note_end(left) > right['start_beat'] + 1e-8:
            raise ValueError('Chord timeline contains overlapping regions')
    for row in (*notes.values(), *project.get('chords', [])):
        at = bounded(row['start_beat'], 0, stop, row['id'])
        if not .0 < bounded(row['duration_beats'], 0, stop, row['id']) <= stop - at + 1e-8:
            raise ValueError(f'{row["id"]} has an invalid duration')
        if 'track' in row:
            if row['track'] not in tracks:
                raise ValueError(f'{row["id"]} references an unknown track')
            midi(row['midi'])
            bounded(row.get('velocity', .72), .001, 1, 'velocity')
            if 'phrase_id' in row:
                phrase = phrases[row['phrase_id']]
                if at < phrase['start_beat'] or note_end(row) > phrase['end_beat'] + 1e-8:
                    raise ValueError(f'{row["id"]} extends beyond its phrase')
        else:
            midi(row['bass_midi'])
            for pitch in row.get('voicing', []):
                midi(pitch)
    for lyric in lyrics.values():
        if lyric['phrase_id'] not in phrases:
            raise ValueError(f'{lyric["id"]} references an unknown phrase')
        if lyric.get('reading'):
            units = moras(lyric['reading'])
            if 'accent' in lyric and (len(units) != len(lyric['accent']) or set(lyric['accent']) - {'H', 'L', '?'}):
                raise ValueError('Manual accent must have one H, L or ? per mora')
    claimed = set()
    used_moras = set()
    for link in indexed(project.get('alignments', []), 'alignment').values():
        lyric = lyrics[link['lyric_id']]
        indices = link['mora_indices']
        note_ids = link['note_ids']
        units = moras(lyric['reading'])
        if not note_ids or not indices or len(note_ids) != len(set(note_ids)) or len(indices) != len(set(indices)):
            raise ValueError(f'{link["id"]} needs unique note and mora indices')
        if any(type(x) is not int or not 0 <= x < len(units) for x in indices) or list(indices) != sorted(indices):
            raise ValueError(f'{link["id"]} has out-of-range or unordered mora indices')
        mode = link['mode']
        if ((mode == 'single' and (len(note_ids), len(indices)) != (1, 1))
                or (mode == 'split' and (len(note_ids) != 1 or len(indices) < 2))
                or (mode == 'melisma' and (len(note_ids) < 2 or len(indices) != 1))
                or mode not in {'single', 'split', 'melisma'}):
            raise ValueError(f'{link["id"]} has an invalid alignment mode or cardinality')
        if claimed.intersection(note_ids) or used_moras.intersection((lyric['id'], x) for x in indices):
            raise ValueError(f'{link["id"]} repeats a note or mora alignment')
        for note_id in note_ids:
            if notes[note_id]['track'] not in lead or notes[note_id].get('phrase_id') != lyric['phrase_id']:
                raise ValueError(f'{link["id"]} crosses a phrase or uses a non-lead note')
        if mode == 'split':
            split_durations(link, notes[note_ids[0]])
        if mode == 'melisma' and any(note_end(notes[a]) > notes[b]['start_beat'] for a, b in pairwise(note_ids)):
            raise ValueError(f'{link["id"]} melisma notes must be in non-overlapping musical order')
        claimed.update(note_ids)
        used_moras.update((lyric['id'], x) for x in indices)


def note_end(note):
    return note['start_beat'] + note['duration_beats']


def lead_notes(project):
    lead_ids = {track['id'] for track in project['tracks'] if track['role'] == 'lead'}
    return sorted((n for n in project['notes'] if n['track'] in lead_ids), key=lambda n: n['start_beat'])


def split_durations(link, note):
    durations = link.get('subnote_beats')
    if not durations or len(durations) != len(link['mora_indices']) or any(
        type(x) not in (int, float) or not math.isfinite(x) or x <= 0 for x in durations
    ) or not math.isclose(sum(durations), note['duration_beats'], abs_tol=1e-8):
        raise ValueError(f'{note["id"]}: explicit positive subnote_beats must sum to the note duration')
    return durations


def seconds_at(beat, tempo):
    return sum(max(0, min(beat, end) - cue['beat']) * 60 / cue['bpm']
               for cue, end in zip(tempo, [cue['beat'] for cue in tempo[1:]] + [beat], strict=True))


def voicevox(project, rate):
    """Compile an explicitly singable, constant-tempo arrangement without changing its source."""
    if len(project['tempo_map']) != 1 or len(project['meter_map']) != 1:
        raise ValueError('Legacy singing score needs one tempo and meter. Export original maps to arrangement MIDI.')
    lyrics = indexed(project.get('lyrics', []), 'lyric')
    links = {key: item for item in project.get('alignments', []) for key in item['note_ids']}
    tempo = project['tempo_map'][0]['bpm']
    meter = project['meter_map'][0]
    doc = {'title': project['title'], 'tempo': tempo, 'meter': [meter['numerator'], meter['denominator']],
           'leading_seconds': project.get('leading_seconds', .24), 'trailing_seconds': project.get('trailing_seconds', .18),
           'notes': [], 'phrases': [], 'lyrics': []}
    doc['chords'] = [{'beat': row['start_beat'], 'tones': sorted({key % 12 for key in
                     [row['bass_midi'], *row.get('voicing', [])]}), 'symbol': row['symbol']}
                     for row in sorted(project.get('chords', []), key=lambda chord: chord['start_beat'])]
    edges = defaultdict(list)
    mapping = {}
    used_units = defaultdict(list)
    cursor = 0
    for note in lead_notes(project):
        start = note['start_beat']
        if start < cursor - 1e-8:
            raise ValueError(f'Lead is polyphonic at {note["id"]}')
        if start > cursor + 1e-8:
            doc['notes'].append({'midi': None, 'kana': '', 'beats': start - cursor})
        link = links.get(note['id'])
        if not link:
            raise ValueError(f'Lead note {note["id"]} has no explicit lyric alignment')
        if link['mode'] == 'melisma' or note.get('tie'):
            raise ValueError(f'{note["id"]}: a tie or melisma requires a verified engine encoding')
        lyric = lyrics[link['lyric_id']]
        reading = engine_units(moras(lyric['reading']))
        indices = link['mora_indices']
        durations = split_durations(link, note) if link['mode'] == 'split' else [note['duration_beats']]
        mapping[note['id']] = []
        for index, beats in zip(indices, durations, strict=True):
            note_id = str(len(doc['notes']))
            scored = {'midi': note['midi'], 'kana': reading[index], 'beats': beats}
            if note.get('preserve'):
                scored['preserve'] = True
            doc['notes'].append(scored)
            mapping[note['id']].append(note_id)
            edges[note['phrase_id']].append(note_id)
        used_units[lyric['id']].extend(indices)
        cursor = note_end(note)
    for lyric in lyrics.values():
        if used_units[lyric['id']] != list(range(len(moras(lyric['reading'])))):
            raise ValueError(f'{lyric["id"]} has unassigned or out-of-order morae')
    if cursor < project['end_beat'] - 1e-8:
        doc['notes'].append({'midi': None, 'kana': '', 'beats': project['end_beat'] - cursor})
    texts = defaultdict(list)
    for item in lyrics.values():
        texts[item['phrase_id']].append(item['ja'])
    for phrase in sorted(project.get('phrases', []), key=lambda row: row['start_beat']):
        ids = edges[phrase['id']]
        if ids:
            text = ' '.join(texts[phrase['id']])
            doc['phrases'].append({'id': phrase['id'], 'first': ids[0], 'last': ids[-1], 'notes': ids, 'text': text})
            doc['lyrics'].append(text)
    compile_score(doc, rate)
    return doc, mapping


def variable_length(value):
    result = [value & 127]
    while value > 127:
        value >>= 7
        result.append(128 | (value & 127))
    return bytes(reversed(result))


def meta(kind, data):
    return bytes((255, kind)) + variable_length(len(data)) + data


def midi_track(events, end):
    output = bytearray()
    last = 0
    for tick, _, frame in sorted(events):
        output.extend(variable_length(tick - last) + frame)
        last = tick
    output.extend(variable_length(max(0, end - last)) + meta(47, b''))
    return b'MTrk' + len(output).to_bytes(4, 'big') + output


def lyric_units_by_note(project):
    lyrics = indexed(project.get('lyrics', []), 'lyric')
    readings = {key: moras(row['reading']) for key, row in lyrics.items() if row.get('reading')}
    return {link['note_ids'][0]: ''.join(readings[link['lyric_id']][i] for i in link['mora_indices'])
            for link in project.get('alignments', [])}


def lead_sheet(project):
    return musicxml(project, lead_notes(project), lyric_units_by_note(project))


def arrangement_midi(project):
    ppq = project.get('ppq', 480)
    def tick(beat):
        return round(beat * ppq)

    cues = [(tick(cue['beat']), 0, meta(81, round(60_000_000 / cue['bpm']).to_bytes(3, 'big')))
            for cue in project['tempo_map']]
    cues += [(tick(cue['beat']), 1, meta(88, bytes((cue['numerator'], int(math.log2(cue['denominator'])), 24, 8))))
             for cue in project['meter_map']]
    cues += [(tick(row['start_beat']), 2, meta(6, row.get('label', row['id']).encode()))
             for row in project.get('sections', [])]
    lyric_labels = lyric_units_by_note(project)
    end = tick(project['end_beat'])
    parts = [midi_track(cues, end)]
    channels = iter([*range(9), *range(10, 16)])
    for track in project['tracks']:
        drumming = track['role'] == 'drums'
        channel = 9 if drumming else next(channels, None)
        if channel is None:
            raise ValueError('MIDI file has more pitched tracks than available channels')
        events = [(0, -3, meta(3, track.get('name', track['id']).encode()))]
        if not drumming:
            events.append((0, -2, bytes((0xc0 | channel, track.get('program', 0)))))
        events.append((0, -1, bytes((0xb0 | channel, 10, round(63.5 * (1 + track.get('pan', 0)))))))
        for note in project['notes']:
            if note['track'] != track['id']:
                continue
            start = tick(note['start_beat'])
            key = note['midi']
            if note['id'] in lyric_labels:
                events.append((start, 1, meta(5, lyric_labels[note['id']].encode())))
            events.append((start, 2, bytes((0x90 | channel, key, max(1, round(note.get('velocity', .72) * 127))))))
            events.append((max(start + 1, tick(note_end(note))), 0, bytes((0x80 | channel, key, 0))))
        parts.append(midi_track(events, end))
    return b'MThd' + struct.pack('>IHHH', 6, 1, len(parts), ppq) + b''.join(parts)


def prosody(project):
    lyrics = indexed(project.get('lyrics', []), 'lyric')
    note_rows = indexed(lead_notes(project), 'lead note')
    aligned = {}
    for link in project.get('alignments', []):
        notes = [note_rows[n] for n in link['note_ids']]
        first = notes[0]
        position = first['start_beat']
        if link['mode'] == 'split':
            durations = split_durations(link, first)
        else:
            durations = [note_end(notes[-1]) - position]
        for i, duration in zip(link['mora_indices'], durations, strict=True):
            aligned[(link['lyric_id'], i)] = (first, position, duration)
            position += duration
    rows = []
    contours = Counter()
    per_line = []
    authored_high = float(np.percentile([row['midi'] for row in note_rows.values()], 85)) if note_rows else None
    phrases = indexed(project.get('phrases', []), 'phrase')
    tempo = project['tempo_map']
    for lyric in lyrics.values():
        units = moras(lyric.get('reading', ''))
        sung = engine_units(units)
        accent = lyric.get('accent', '?' * len(units))
        phrase = phrases[lyric['phrase_id']]
        phrase_duration = seconds_at(phrase['end_beat'], tempo) - seconds_at(phrase['start_beat'], tempo)
        per_line.append({'id': lyric['id'], 'ja': lyric['ja'], 'reading': lyric.get('reading', ''),
                         'mora_count': len(units), 'phrase_seconds': round(phrase_duration, 4),
                         'morae_per_phrase_second': round(len(units) / phrase_duration, 3)})
        for index, unit in enumerate(units):
            alignment = aligned.get((lyric['id'], index))
            if alignment is None:
                rows.append({'lyric_id': lyric['id'], 'index': index, 'mora': unit, 'unassigned': True})
                continue
            note, start, duration = alignment
            seconds = seconds_at(start + duration, tempo) - seconds_at(start, tempo)
            previous = aligned.get((lyric['id'], index - 1))
            mismatch = False
            if previous and accent[index - 1] in 'HL' and accent[index] in 'HL':
                accent_delta = 'HL'.index(accent[index - 1]) - 'HL'.index(accent[index])
                pitch_delta = note['midi'] - previous[0]['midi']
                contour = 'up' if pitch_delta > 0 else 'down' if pitch_delta < 0 else 'level'
                contours[f'{accent[index - 1]}{accent[index]}/{contour}'] += 1
                mismatch = pitch_delta * accent_delta < 0
            rows.append({'lyric_id': lyric['id'], 'index': index, 'mora': unit, 'engine_mora': sung[index],
                         'vowel': vowel(sung[index]), 'note_id': note['id'], 'midi': note['midi'],
                         'start_beat': round(start, 6), 'seconds': round(seconds, 4), 'accent_vs_melody_review': mismatch,
                         'upper_register_in_this_score': note['midi'] >= authored_high,
                         'sustained_half_second_or_more': seconds >= .5,
                         'long_special_review': unit in ('っ', 'ん') and seconds > .28,
                         'short_mora_review': seconds < .095})
    return {'aligned_moras': len(aligned), 'upper_register_p85_midi': authored_high,
            'manual_accent_vs_melody': dict(contours), 'phrases': per_line, 'rows': rows}


def motif_groups(notes):
    repeats = defaultdict(list)
    for size in (3, 4, 5):
        for i in range(len(notes) - size + 1):
            group = notes[i:i + size]
            if len({n.get('phrase_id') for n in group}) != 1:
                continue
            unit = group[0]['duration_beats']
            pitch = tuple(b['midi'] - a['midi'] for a, b in pairwise(group))
            rhythm = tuple(round((b['start_beat'] - a['start_beat']) / unit, 3) for a, b in pairwise(group))
            durations = tuple(round(row['duration_beats'] / unit, 3) for row in group)
            repeats[(pitch, rhythm, durations)].append(group[0]['id'])
    recurring = sorted(((k, v) for k, v in repeats.items() if len(v) > 1), key=lambda row: (-len(row[1]), -len(row[0][0])))
    return [{'intervals': k[0], 'onset_ratios': k[1], 'duration_ratios': k[2], 'count': len(v), 'first_notes': v}
            for k, v in recurring[:35]]


def analyze(project):
    notes = lead_notes(project)
    tempo = project['tempo_map']
    roles = indexed(project['tracks'], 'track')
    chords = sorted(project.get('chords', []), key=lambda row: row['start_beat'])
    relation = []
    chord_pos = -1
    for i, note in enumerate(notes):
        at = note['start_beat']
        while chord_pos + 1 < len(chords) and chords[chord_pos + 1]['start_beat'] <= at:
            chord_pos += 1
        if chord_pos < 0 or note_end(chords[chord_pos]) <= at:
            continue
        chord = chords[chord_pos]
        voiced = {n % 12 for n in [chord['bass_midi'], *chord.get('voicing', [])]}
        kind = 'voiced_chord_tone' if note['midi'] % 12 in voiced else 'unvoiced_tension'
        if kind == 'unvoiced_tension' and 0 < i < len(notes) - 1:
            a, b = notes[i - 1], notes[i + 1]
            d1, d2 = note['midi'] - a['midi'], b['midi'] - note['midi']
            if a.get('phrase_id') == note.get('phrase_id') == b.get('phrase_id') and 0 < abs(d1) <= 2 and 0 < abs(d2) <= 2:
                if d1 * d2 > 0:
                    kind = 'possible_passing_tone'
                elif a['midi'] == b['midi']:
                    kind = 'possible_neighbor_tone'
        relation.append({'id': note['id'], 'symbol': chord['symbol'], 'bass': chord['bass_midi'],
                         'roman': chord.get('roman'), 'relation': kind})

    def characteristics(rows, start, end):
        pitches = [note['midi'] for note in rows]
        times = [seconds_at(note_end(n), tempo) - seconds_at(n['start_beat'], tempo) for n in rows]
        seconds = seconds_at(end, tempo) - seconds_at(start, tempo)
        return {'notes': len(rows), 'range': [min(pitches), max(pitches)] if pitches else None,
                'tessitura_p05_p50_p95': np.percentile(pitches, [5, 50, 95]).tolist() if pitches else None,
                'duration_p10_p50_p90_s': np.round(np.percentile(times, [10, 50, 90]), 4).tolist() if times else None,
                'notes_per_second': round(len(rows) / seconds, 3),
                'unoccupied_beat_fraction': round(max(0., 1 - sum(min(end, note_end(n)) - n['start_beat'] for n in rows) / (end - start)), 3),
                'onset_subdivision_counts': dict(Counter(str(round(n['start_beat'] % 1, 3)) for n in rows))}

    end = project['end_beat']
    sections = []
    for section in project.get('sections', []):
        a, b = section['start_beat'], section['end_beat']
        sections.append({**section, **characteristics([n for n in notes if a <= n['start_beat'] < b], a, b),
                         'chord_changes': sum(a <= n['start_beat'] < b for n in chords),
                         'arrangement_events': dict(Counter(roles[n['track']]['role'] for n in project['notes']
                                                            if a <= n['start_beat'] < b))})
    return {'title': project['title'], 'seconds': round(seconds_at(end, tempo), 4),
            'tempo_map': tempo, 'meter_map': project['meter_map'], 'sections': sections,
            'authored_tonal_center': project.get('target_key'),
            'chord_events_per_minute': round(60 * len(chords) / seconds_at(end, tempo), 2),
            'lead': characteristics(notes, 0, end),
            'highest_note_position': round(max(notes, key=lambda n: n['midi'])['start_beat'] / end, 4) if notes else None,
            'phrase_entries': [{'id': row['id'], 'start': row['start_beat'],
                                'first_onset': next((n['start_beat'] for n in notes if n.get('phrase_id') == row['id']), None)}
                               for row in project.get('phrases', [])],
            'intervals': dict(sorted(Counter(b['midi'] - a['midi'] for a, b in pairwise(notes)).items())),
            'pitch_classes': dict(sorted(Counter(n['midi'] % 12 for n in notes).items())),
            'motifs': motif_groups(notes), 'harmony': relation}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('validate', 'analyze', 'export', 'voicevox'))
    parser.add_argument('song', type=Path)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--frame-rate', type=float, default=93.75,
                        help='Singing rate from your engine manifest')
    args = parser.parse_args()
    try:
        project = read_project(args.song)
        if args.action == 'validate':
            print('Song Project valid')
        elif args.action == 'analyze':
            report = analyze(project)
            if args.out:
                if args.out.resolve() == args.song.resolve():
                    parser.error('Write the analysis to a different file')
                write_json(args.out, report)
            else:
                print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            if not args.out:
                parser.error('Export requires --out DIRECTORY')
            args.out.mkdir(parents=True, exist_ok=True)
            if args.action == 'export':
                (args.out / 'arrangement.mid').write_bytes(arrangement_midi(project))
                (args.out / 'lead-sheet.musicxml').write_bytes(lead_sheet(project))
            else:
                score, mapping = voicevox(project, args.frame_rate)
                if (args.out / 'score.json').resolve() == args.song.resolve():
                    parser.error('Write the legacy score to a different file')
                write_json(args.out / 'score.json', score)
                write_json(args.out / 'note-map.json', mapping)
                (args.out / 'melody.mid').write_bytes(midi_bytes(score))
    except (ValueError, TypeError, KeyError, OSError) as err:
        parser.exit(1, f'{parser.prog}: {err}\n')


if __name__ == '__main__':
    main()
