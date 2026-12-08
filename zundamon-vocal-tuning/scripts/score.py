"""Read a monophonic, mora-aligned score without changing the source."""

import math
import re
import struct


MORA = re.compile(r'[ぁ-ゖァ-ヺ](?:[ゃゅょぁぃぅぇぉゎャュョァィゥェォヮ])?\Z')


def compile_score(document, rate):
    tempo = document['tempo']
    if not math.isfinite(tempo) or tempo <= 0:
        raise ValueError('tempo must be a positive BPM')
    notes = document['notes']
    if not notes or not any(note['midi'] is not None for note in notes):
        raise ValueError('At least one pitched note is required')
    lead = document.get('leading_seconds', 0.24)
    tail = document.get('trailing_seconds', 0.18)
    if any(not math.isfinite(x) or x <= 0 for x in (lead, tail)):
        raise ValueError('Leading and trailing rests must be positive')
    rows = [{'id': 'lead', 'key': None, 'frame_length': max(3, round(lead * rate)), 'lyric': ''}]
    previous = 0
    beats = 0.0
    for index, note in enumerate(notes):
        key = note['midi']
        kana = note['kana']
        duration = note['beats']
        if not math.isfinite(duration) or duration <= 0:
            raise ValueError(f'Note {index + 1}: beats must be positive')
        if key is None:
            if kana:
                raise ValueError(f'Note {index + 1}: a rest requires empty kana')
        elif type(key) is not int or not 0 <= key <= 127 or not MORA.fullmatch(kana):
            raise ValueError(f'Note {index + 1}: provide a MIDI key and one Japanese kana mora')
        beats += duration
        boundary = round(beats * 60 / tempo * rate)
        frames = boundary - previous
        if frames < 3:
            raise ValueError(f'Note {index + 1}: shorter than three engine frames')
        rows.append({'id': str(index), 'key': key, 'frame_length': frames, 'lyric': kana})
        previous = boundary
    rows.append({'id': 'tail', 'key': None, 'frame_length': max(3, round(tail * rate)), 'lyric': ''})
    return {'notes': rows}


def midi_bytes(document):
    """Type 0, one track with tempo, note events and UTF-8 lyric metadata."""
    def variable_length(number):
        chunks = [number & 127]
        while number > 127:
            number >>= 7
            chunks.append(128 | (number & 127))
        return bytes(reversed(chunks))

    ppq = 480
    clock = round(60_000_000 / document['tempo'])
    if not 0 < clock < 2 ** 24:
        raise ValueError('Tempo is outside Standard MIDI File range')
    track = bytearray(b'\x00\xff\x51\x03' + clock.to_bytes(3, 'big'))
    beats = document.get('leading_seconds', 0.24) * document['tempo'] / 60
    last = 0
    for note in document['notes']:
        start = round(beats * ppq)
        beats += note['beats']
        end = round(beats * ppq)
        key = note['midi']
        if key is None:
            continue
        lyric = note['kana'].encode('utf-8')
        track.extend(variable_length(start - last) + b'\xff\x05' + variable_length(len(lyric)) + lyric)
        track.extend(bytes((0, 0x90, key, 80)))
        track.extend(variable_length(end - start) + bytes((0x80, key, 0)))
        last = end
    final = round((beats + document.get('trailing_seconds', 0.18) * document['tempo'] / 60) * ppq)
    track.extend(variable_length(final - last) + b'\xff\x2f\x00')
    return b'MThd' + struct.pack('>IHHH', 6, 0, 1, ppq) + b'MTrk' + struct.pack('>I', len(track)) + track
