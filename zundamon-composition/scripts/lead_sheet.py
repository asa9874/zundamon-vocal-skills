"""Create an editable MusicXML lead sheet from the authored beat timeline."""

from bisect import bisect_right
import re
import xml.etree.ElementTree as xml

SPELLING = (('C', 0), ('C', 1), ('D', 0), ('E', -1), ('E', 0), ('F', 0),
            ('F', 1), ('G', 0), ('A', -1), ('A', 0), ('B', -1), ('B', 0))
KINDS = {'': 'major', 'm': 'minor', '4': 'suspended-fourth', 'sus4': 'suspended-fourth',
         'sus2': 'suspended-second', '7': 'dominant', 'm7': 'minor-seventh', 'maj7': 'major-seventh',
         '6': 'major-sixth', 'm6': 'minor-sixth', 'dim': 'diminished', 'dim7': 'diminished-seventh',
         'aug': 'augmented', 'm7b5': 'half-diminished', '9': 'dominant-ninth',
         'maj9': 'major-ninth', 'm9': 'minor-ninth'}


def node(parent, tag, content=None, **attrs):
    element = xml.SubElement(parent, tag, attrs)
    if content is not None:
        element.text = str(content)
    return element


def harmony(measure, event, offset):
    symbol = event['symbol']
    match = re.fullmatch(r'([A-G])([#b]?)([^/]*)(?:/([A-G])([#b]?))?', symbol)
    if not match:
        direction = node(measure, 'direction')
        node(node(direction, 'direction-type'), 'words', symbol)
        node(direction, 'offset', offset)
        return
    step, accidental, suffix, bass_step, bass_accidental = match.groups()
    entry = node(measure, 'harmony')
    root = node(entry, 'root')
    node(root, 'root-step', step)
    alterations = {'#': 1, 'b': -1}
    if accidental:
        node(root, 'root-alter', alterations[accidental])
    node(entry, 'kind', KINDS.get(suffix, 'other'), text=suffix if suffix else '')
    if bass_step:
        bass = node(entry, 'bass')
        node(bass, 'bass-step', bass_step)
        if bass_accidental:
            node(bass, 'bass-alter', alterations[bass_accidental])
    elif event['bass_midi'] % 12 != ('C D EF G A B'.index(step) + alterations.get(accidental, 0)) % 12:
        bass = node(entry, 'bass')
        name, alter = SPELLING[event['bass_midi'] % 12]
        node(bass, 'bass-step', name)
        if alter:
            node(bass, 'bass-alter', alter)
    if offset:
        node(entry, 'offset', offset)


def write_note(measure, duration, source=None, tie_in=False, tie_out=False, kana=None):
    entry = node(measure, 'note')
    if source is None:
        node(entry, 'rest')
    else:
        key = source['midi']
        pitch = node(entry, 'pitch')
        step, alter = SPELLING[key % 12]
        node(pitch, 'step', step)
        if alter:
            node(pitch, 'alter', alter)
        node(pitch, 'octave', key // 12 - 1)
    node(entry, 'duration', duration)
    ties = [kind for kind, enabled in [('stop', tie_in), ('start', tie_out)] if enabled]
    for kind in ties:
        node(entry, 'tie', type=kind)
    if ties:
        notation = node(entry, 'notations')
        for kind in ties:
            node(notation, 'tied', type=kind)
    if kana:
        node(node(entry, 'lyric'), 'text', kana)


def measures(project, ppq):
    def ticks(beat):
        return round(beat * ppq)

    cues = project['meter_map']
    start, end = 0, ticks(project['end_beat'])
    for index, meter in enumerate(cues):
        limit = ticks(cues[index + 1]['beat']) if index + 1 < len(cues) else end
        full = max(1, ticks(meter['numerator'] * 4 / meter['denominator']))
        while start < limit:
            stop = min(limit, start + full)
            yield start, stop, meter, stop - start != full
            start = stop


def musicxml(project, lead, lyric_units):
    ppq = project.get('ppq', 480)
    def tick(beat):
        return round(beat * ppq)

    score = xml.Element('score-partwise', version='4.0')
    node(score, 'movement-title', project['title'])
    plist = node(score, 'part-list')
    node(node(plist, 'score-part', id='P1'), 'part-name', 'Lead vocal')
    part = node(score, 'part', id='P1')
    tempo = {tick(row['beat']): row['bpm'] for row in project['tempo_map']}
    sections = {tick(row['start_beat']): row.get('label', row['id']) for row in project.get('sections', [])}
    chords = {tick(row['start_beat']): row for row in project.get('chords', [])}
    cues = sorted(set(tempo) | set(sections) | set(chords))
    pitched = sorted([(tick(n['start_beat']), max(tick(n['start_beat']) + 1,
                      tick(n['start_beat'] + n['duration_beats'])), n) for n in lead], key=lambda row: row[0])
    for (_, previous, _), (at, _, row) in zip(pitched, pitched[1:]):
        if previous > at:
            raise ValueError(f'Lead sheet requires monophonic notes at {row["id"]}')
    stops = [end for _, end, _ in pitched]
    last_meter = None
    for number, (left, right, meter, partial) in enumerate(measures(project, ppq), 1):
        attrs = {'number': str(number)}
        if partial:
            attrs['implicit'] = 'yes'
        measure = node(part, 'measure', **attrs)
        if last_meter != meter:
            settings = node(measure, 'attributes')
            if last_meter is None:
                node(settings, 'divisions', ppq)
            time = node(settings, 'time')
            node(time, 'beats', meter['numerator'])
            node(time, 'beat-type', meter['denominator'])
            if last_meter is None:
                clef = node(settings, 'clef')
                node(clef, 'sign', 'G')
                node(clef, 'line', 2)
            last_meter = meter
        for point in cues:
            if not left <= point < right:
                continue
            if point in sections:
                marker = node(measure, 'direction', placement='above')
                node(node(marker, 'direction-type'), 'rehearsal', sections[point])
                node(marker, 'offset', point - left)
            if point in tempo:
                mark = node(measure, 'direction', placement='above')
                metro = node(node(mark, 'direction-type'), 'metronome')
                node(metro, 'beat-unit', 'quarter')
                node(metro, 'per-minute', tempo[point])
                node(mark, 'offset', point - left)
                node(mark, 'sound', tempo=str(tempo[point]))
            if point in chords:
                harmony(measure, chords[point], point - left)
        cursor = left
        for a, b, event in pitched[bisect_right(stops, left):]:
            if a >= right:
                break
            start, end = max(left, a), min(right, b)
            if start > cursor:
                write_note(measure, start - cursor)
            kana = lyric_units.get(event['id']) if a == start else None
            write_note(measure, end - start, event, a < left, b > right, kana)
            cursor = end
        if cursor < right:
            write_note(measure, right - cursor)
    xml.indent(score)
    return xml.tostring(score, encoding='utf-8', xml_declaration=True)
