"""Compile authored Song Project events to a shared sample clock and Standard MIDI."""

from collections import defaultdict
from dataclasses import dataclass
import math
from pathlib import Path
import re
import sys

import mido

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'zundamon-composition' / 'scripts'))
from song_project import read_project, seconds_at, validate

RATE = 48000
BLOCK = 256
TRACK_ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}\Z')


@dataclass(frozen=True)
class Event:
    beat: float
    kind: str
    data: tuple


ORDER = {'note_off': 0, 'cc': 1, 'bend': 1, 'switch_off': 2, 'switch_on': 3, 'note_on': 4}


def integer(value, lower, upper, label):
    if type(value) is not int or not lower <= value <= upper:
        raise ValueError(f'{label} must be an integer in [{lower}, {upper}]')
    return value


def number(value, lower, upper, label):
    if type(value) not in (int, float) or not lower <= value <= upper:
        raise ValueError(f'{label} must be a number in [{lower}, {upper}]')
    return value


def onset(project, beat):
    return project.get('leading_seconds', .24) + seconds_at(beat, project['tempo_map'])


def total_seconds(project):
    return onset(project, project['end_beat']) + project.get('trailing_seconds', .18)


def note_events(notes, instrument, end):
    per_key = defaultdict(list)
    switches = {}
    for note in notes:
        key = note['midi']
        lo, hi = instrument['range']
        if not lo <= key <= hi or ('keys' in instrument and key not in instrument['keys']):
            raise ValueError(f'{note["id"]}: MIDI note {key} is outside the documented {instrument["name"]} mapping')
        begin = note['start_beat']
        stop = min(end, begin + note['duration_beats'])
        level = min(127, max(1, round(127 * note.get('velocity', .72))))
        if 'articulation' in note:
            name = note['articulation']
            articulations = instrument.get('articulations', {})
            if name not in articulations:
                raise ValueError(f'{note["id"]}: articulation {name!r} is unavailable for {instrument["name"]}')
            switch = articulations[name]
            if switch is not None:
                if begin in switches and switches[begin] != switch:
                    raise ValueError('A channel cannot switch to two articulations at the same beat')
                switches[begin] = switch
        per_key[key].append((begin, stop, level))
    events, overlaps = [], 0
    for key, spans in per_key.items():
        merged = []
        for begin, stop, level in sorted(spans):
            if merged and begin == merged[-1][0]:
                _, prior_stop, prior_level = merged.pop()
                stop, level = max(prior_stop, stop), max(prior_level, level)
                overlaps += 1
            merged.append((begin, stop, level))
        for i, (begin, stop, level) in enumerate(merged):
            if i + 1 < len(merged) and stop > merged[i + 1][0]:
                stop = merged[i + 1][0]
                overlaps += 1
            events.extend([Event(begin, 'note_on', (key, level)), Event(stop, 'note_off', (key, 0))])
    for beat, key in switches.items():
        events.extend(switch_events(beat, key, end))
    return events, overlaps


def switch_events(beat, key, end):
    stop = min(beat + .08, end)
    if stop <= beat:
        raise ValueError('Keyswitch has no room for a note-off')
    return [Event(beat, 'switch_on', (key, 100)), Event(stop, 'switch_off', (key, 0))]


def controls_for(rows, instrument, end):
    events, lanes = [], defaultdict(list)
    for row in rows:
        at = number(row['beat'], 0, end, 'control beat')
        kind = row['type']
        if kind == 'cc':
            cc = integer(row['cc'], 0, 119, 'MIDI CC')
            if cc not in instrument.get('cc', []):
                raise ValueError(f'CC{cc} is unavailable for {instrument["name"]}')
            events.append(Event(at, 'cc', (cc, integer(row['value'], 0, 127, 'MIDI CC value'))))
        elif kind == 'bend':
            if not instrument.get('pitch_bend'):
                raise ValueError(f'Pitch Bend is unavailable for {instrument["name"]}')
            events.append(Event(at, 'bend', (integer(row['value'], -8192, 8191, 'pitch bend value'),)))
        elif kind == 'keyswitch':
            keys = set(instrument.get('articulations', {}).values()) - {None}
            key = integer(row['midi'], 0, 127, 'keyswitch note')
            if key not in keys:
                raise ValueError(f'MIDI {key} is not a documented keyswitch for {instrument["name"]}')
            events.extend(switch_events(at, key, end))
        elif kind == 'parameter':
            name = row['parameter']
            if instrument['backend'] != 'vst' or name not in instrument.get('parameters', []):
                raise ValueError(f'Parameter {name!r} is unavailable for {instrument["name"]}')
            lanes[name].append((at, number(row['value'], 0, 1, 'parameter value')))
        else:
            raise ValueError(f'Unsupported control type {kind!r}')
    for name, points in lanes.items():
        points.sort()
        if len({at for at, _ in points}) != len(points):
            raise ValueError(f'Automation for {name!r} has duplicate beats')
    return events, dict(lanes)


def compile_tracks(project, catalog, alias=True):
    notes, controls = defaultdict(list), defaultdict(list)
    for note in project['notes']:
        notes[note['track']].append(note)
    for row in project.get('instrument_controls', []):
        controls[row['track']].append(row)
    tracks = [track for track in project['tracks'] if track['role'] != 'lead']
    unknown = set(controls) - {track['id'] for track in tracks}
    if unknown:
        raise ValueError(f'Instrument controls refer to missing or vocal tracks: {sorted(unknown)}')
    compiled = []
    for track in tracks:
        name = track['id']
        if not TRACK_ID.fullmatch(name):
            raise ValueError(f'Use a filename-safe ID for instrument track {name!r}')
        instrument_id = track.get('instrument')
        if not instrument_id and alias:
            fallback = 'drums' if track['role'] == 'drums' else track.get('patch', '')
            instrument_id = catalog.get('aliases', {}).get(fallback)
        if not instrument_id or instrument_id not in catalog['instruments']:
            raise ValueError(f'{name}: select an instrument from the catalog')
        instrument = catalog['instruments'][instrument_id]
        if not notes[name]:
            raise ValueError(f'{name}: track has no notes')
        events, overlaps = note_events(notes[name], instrument, project['end_beat'])
        edits, lanes = controls_for(controls[name], instrument, project['end_beat'])
        number(track.get('latency_ms', 0), 0, 2000, 'track latency')
        number(track.get('gain_db', 0), -90, 24, 'track gain in dB')
        number(track.get('gain', 1), 0, 10, 'track gain')
        ordered = sorted(events + edits, key=lambda item: (item.beat, ORDER[item.kind]))
        compiled.append((track, instrument_id, instrument, ordered, lanes, overlaps))
    if not compiled:
        raise ValueError('No accompaniment track to render')
    return compiled


def midi_message(event, channel):
    if event.kind == 'cc':
        control, value = event.data
        return mido.Message('control_change', channel=channel, control=control, value=value)
    if event.kind == 'bend':
        return mido.Message('pitchwheel', channel=channel, pitch=event.data[0])
    key, level = event.data
    kind = 'note_off' if event.kind.endswith('_off') else 'note_on'
    return mido.Message(kind, channel=channel, note=key, velocity=level)


def append_track(file, ordered):
    last = 0
    track = file.add_track()
    for tick, message in sorted(ordered, key=lambda pair: pair[0]):
        track.append(message.copy(time=tick - last))
        last = tick


def write_midi(path, project, tracks, clock_midi=False):
    """Retain tempo/meter in exports and use a seconds clock for the VST worker."""
    ppq = 24000 if clock_midi else max(960, project.get('ppq', 480))
    midi = mido.MidiFile(type=1, ticks_per_beat=ppq, charset='utf-8')
    tempo = project['tempo_map']
    lead_beats = project.get('leading_seconds', .24) * tempo[0]['bpm'] / 60

    def tick(beat):
        return round((onset(project, beat) if clock_midi else lead_beats + beat) * ppq)

    cues = [(0, mido.MetaMessage('set_tempo', tempo=1_000_000 if clock_midi else mido.bpm2tempo(tempo[0]['bpm'])))]
    if not clock_midi:
        for change in tempo[1:]:
            cues.append((tick(change['beat']), mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(change['bpm']))))
        for meter in project['meter_map']:
            at = 0 if meter['beat'] == 0 else tick(meter['beat'])
            cues.append((at, mido.MetaMessage('time_signature', numerator=meter['numerator'], denominator=meter['denominator'])))
        for section in project.get('sections', []):
            cues.append((tick(section['start_beat']), mido.MetaMessage('marker', text=section.get('label', section['id']))))
        cues.append((tick(project['end_beat']), mido.MetaMessage('end_of_track')))
    append_track(midi, cues)
    available = iter([*range(9), *range(10, 16)])
    drum_port = 0
    for track, _, instrument, events, _, _ in tracks:
        channel = 9 if not clock_midi and instrument.get('drum_kit') else next(available, None)
        if channel is None:
            raise ValueError('MIDI file needs at most 15 melodic channels')
        packet = [(0, mido.MetaMessage('track_name', name=track.get('name', track['id'])))]
        if not clock_midi:
            if channel == 9:
                packet.append((0, mido.MetaMessage('midi_port', port=drum_port)))
                drum_port += 1
            bank = instrument.get('bank', 0)
            mode = mido.Message
            preset = instrument.get('program', track.get('program', 0))
            # GM drum mode comes from channel 10. Its kit number is a program change.
            if bank and channel != 9:
                packet += [(0, mode('control_change', channel=channel, control=0, value=bank >> 7)),
                           (0, mode('control_change', channel=channel, control=32, value=bank & 127))]
            packet.append((0, mode('program_change', channel=channel, program=preset)))
        packet.extend((tick(event.beat), midi_message(event, channel)) for event in events)
        append_track(midi, packet)
    path.parent.mkdir(parents=True, exist_ok=True)
    midi.save(path)


def import_midi(path, assignments, default=None, catalog=None):
    try:
        midi = mido.MidiFile(path, charset='utf-8')
    except UnicodeDecodeError:
        midi = mido.MidiFile(path, charset='latin-1')
    if midi.type == 2 or midi.ticks_per_beat < 1:
        raise ValueError('Use a time-synchronous Type 0/1 MIDI with PPQ')
    channels = defaultdict(list)
    tempo = {0: 120.}
    meter = {0: (4, 4)}
    end = 0
    for index, track in enumerate(midi.tracks):
        cursor = 0
        for event in track:
            cursor += event.time
            beat = cursor / midi.ticks_per_beat
            if event.type == 'set_tempo':
                tempo[beat] = mido.tempo2bpm(event.tempo)
            elif event.type == 'time_signature':
                meter[beat] = (event.numerator, event.denominator)
            elif event.type in ('note_on', 'note_off', 'control_change', 'pitchwheel', 'program_change'):
                channels[f'{index}:{event.channel}'].append((beat, event))
        end = max(end, cursor / midi.ticks_per_beat)
    project = {'version': 1, 'title': path.stem, 'end_beat': end, 'leading_seconds': 0.,
               'trailing_seconds': .6, 'tracks': [], 'notes': [],
               'instrument_controls': [], 'ppq': max(24, midi.ticks_per_beat),
               'tempo_map': [{'beat': beat, 'bpm': bpm} for beat, bpm in sorted(tempo.items()) if beat < end],
               'meter_map': [{'beat': beat, 'numerator': value[0], 'denominator': value[1]}
                             for beat, value in sorted(meter.items()) if beat < end]}
    used = set()
    for key, events in channels.items():
        if not any(msg.type == 'note_on' and msg.velocity for _, msg in events):
            continue
        name = 'midi-' + key.replace(':', '-')
        instrument_id = assignments.get(key, default)
        if not instrument_id:
            raise ValueError(f'Pass an instrument mapping for MIDI track:channel {key}')
        used.add(key)
        role = 'drums' if key.endswith(':9') else 'instrument'
        project['tracks'].append({'id': name, 'role': role, 'instrument': instrument_id})
        instrument = catalog['instruments'].get(instrument_id, {}) if catalog else {}
        switches = set(instrument.get('articulations', {}).values()) - {None}
        pending = defaultdict(list)
        programs = set()
        for at, msg in events:
            if msg.type in ('note_on', 'note_off') and msg.note in switches:
                if msg.type == 'note_on' and msg.velocity:
                    project['instrument_controls'].append({'track': name, 'beat': at, 'type': 'keyswitch',
                                                           'midi': msg.note})
            elif msg.type == 'note_on' and msg.velocity:
                pending[msg.note].append((at, msg.velocity))
            elif msg.type in ('note_on', 'note_off'):
                if not pending[msg.note]:
                    raise ValueError(f'{key}: unmatched MIDI note-off for {msg.note}')
                start, velocity = pending[msg.note].pop(0)
                project['notes'].append({'id': f'{name}-{len(project["notes"])}', 'track': name, 'midi': msg.note,
                                         'start_beat': start, 'duration_beats': at - start, 'velocity': velocity / 127})
            elif msg.type == 'program_change':
                programs.add(msg.program)
            elif msg.type == 'control_change' and msg.control not in (0, 32):
                project['instrument_controls'].append({'track': name, 'beat': at, 'type': 'cc',
                                                       'cc': msg.control, 'value': msg.value})
            elif msg.type == 'pitchwheel':
                project['instrument_controls'].append({'track': name, 'beat': at, 'type': 'bend', 'value': msg.pitch})
        if any(pending.values()):
            raise ValueError(f'{key}: MIDI has unterminated notes')
        if len(programs) > 1:
            raise ValueError(f'{key}: split MIDI program changes into separate tracks before assigning presets')
    if unused := set(assignments) - used:
        raise ValueError(f'MIDI instrument mappings have no notes: {sorted(unused)}')
    validate(project)
    return project
