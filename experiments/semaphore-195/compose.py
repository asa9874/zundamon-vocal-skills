"""Score an original 195 BPM Japanese vocal-synth track."""

from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'zundamon-composition' / 'scripts'))
from song_project import write_json, validate
from japanese import alignment_for, moras

BPM = 195
SECTIONS = (
    ('intro', 'Intro', 0, 4, 'F#m D A E'),
    ('verse', 'Aメロ', 4, 16, 'F#m D A/E E F#m D Bm C#7 F#m D A E'),
    ('build', 'Bメロ', 16, 24, 'Bm C#m D E Bm C#7 D E'),
    ('chorus', 'サビ', 24, 40, 'A E/G# F#m D A E D E F#m D A/E E Bm D C#7 F#m'),
    ('break', '間奏', 40, 44, 'F#m E D C#7'),
    ('bridge', 'Cメロ', 44, 52, 'D A/C# Bm F#m D A/E Bm E'),
    ('final', 'ラスサビ', 52, 68, 'A E/G# F#m D A E D E F#m D A/E E Bm D E A'),
    ('outro', 'Outro', 68, 71, 'F#m D A'),
)

# Bass register, close voicings for the pad, and chord roots for power chords.
HARMONY = {
    'F#m': (30, (54, 57, 61, 64), 42), 'D': (38, (54, 57, 62, 64), 38),
    'A': (33, (52, 57, 61, 64), 45), 'E': (28, (52, 56, 59, 66), 40),
    'A/E': (28, (52, 57, 61, 64), 45), 'A/C#': (37, (52, 57, 61, 64), 45),
    'E/G#': (32, (52, 56, 59, 64), 40), 'Bm': (35, (54, 59, 62, 66), 47),
    'C#7': (37, (53, 56, 59, 61), 49), 'C#m': (37, (52, 56, 59, 61), 49),
}

# The hook delays its peak until おい and leaves an answer after せ.
GRID = {
    'verse7': ((.25, .75, 1.25, 2, 3, 4, 5), 6.8),
    'verse8': ((.5, 1, 1.5, 2, 2.75, 3.5, 4.5, 5.5), 7.1),
    'rise7': ((0, .5, 1.25, 2, 3, 4.25, 5), 7.3),
    'rise8': ((0, .5, 1, 1.5, 2.5, 3.25, 4, 5.25), 7.3),
    'hook': ((0, .5, 1.25, 2.5, 3.25, 4.25, 5), 6.6),
    'reply': ((.25, .75, 1.5, 2, 3, 3.5, 4.25, 5.5), 7.3),
    'rush': ((0, .5, 1, 1.5, 2.25, 3, 3.75, 4.5, 5.75), 7.45),
    'bridge8': ((.5, 1.25, 2.25, 3, 4, 4.75, 5.5, 6.25), 7.6),
    'closing': ((0, .5, 1.25, 2, 2.75, 3.5, 4.25), 7.80),
}

# One pitch for each written mora. Two-bar phrases are all placed explicitly.
LYRICS = (
    (4, '終電の赤が', 'しゅうでんのあかが', '막차의 붉은 불빛이', 'verse8', (64, 64, 66, 66, 64, 61, 64, 66)),
    (6, '背中で消えた', 'せなかできえた', '등 뒤에서 꺼졌어', 'verse7', (64, 61, 64, 66, 64, 64, 61)),
    (8, '切符の角で', 'きっぷのかどで', '표의 모서리로', 'verse7', (61, 61, 64, 64, 66, 69, 66)),
    (10, '指を鳴らした', 'ゆびをならした', '손가락을 튕겼어', 'verse7', (66, 64, 62, 66, 64, 61, 61)),
    (12, '閉じたシャッターに', 'とじたしゃったあに', '닫힌 셔터에', 'verse8', (61, 64, 66, 69, 69, 66, 66, 64)),
    (14, '靴音が跳ねる', 'くつおとがはねる', '발소리가 튀어 올라', 'verse8', (64, 64, 69, 68, 66, 64, 68, 71)),
    (16, '行き先のない', 'いきさきのない', '갈 곳 없는', 'rise7', (66, 66, 69, 71, 69, 68, 68)),
    (18, '矢印を蹴って', 'やじるしをけって', '화살표를 걷어차고', 'rise8', (66, 69, 71, 69, 66, 71, 71, 68)),
    (20, 'まだ名前のない', 'まだなまえのない', '아직 이름 없는', 'rise8', (69, 69, 71, 74, 71, 69, 68, 68)),
    (22, '明日へ飛び込め', 'あしたえとびこめ', '내일로 뛰어들어', 'rise8', (69, 71, 74, 73, 71, 73, 76, 76)),
    (24, '青を追い越せ', 'あおをおいこせ', '푸른불을 앞질러', 'hook', (73, 76, 76, 78, 76, 74, 71)),
    (26, 'ゼロ時の信号', 'ぜろじのしんごう', '자정의 신호등', 'reply', (73, 73, 76, 73, 74, 74, 76, 74)),
    (28, '消えかけた街を', 'きえかけたまちを', '꺼져 가는 거리를', 'reply', (69, 73, 71, 73, 76, 76, 74, 71)),
    (30, '靴底で鳴らせ', 'くつぞこでならせ', '발바닥으로 울려', 'reply', (74, 74, 73, 71, 69, 71, 73, 76)),
    (32, '青を追い越せ', 'あおをおいこせ', '푸른불을 앞질러', 'hook', (73, 76, 76, 78, 76, 73, 74)),
    (34, '風が追いつくまで', 'かぜがおいつくまで', '바람이 따라잡을 때까지', 'rush', (69, 73, 73, 76, 76, 74, 73, 71, 71)),
    (36, 'ポケットの夜を', 'ぽけっとのよるを', '주머니 속 밤을', 'reply', (71, 74, 74, 76, 74, 73, 71, 73)),
    (38, '朝へ放り投げろ', 'あさえほうりなげろ', '아침을 향해 던져 버려', 'rush', (73, 74, 76, 78, 78, 76, 73, 71, 66)),
    (44, '線路沿いの窓', 'せんろぞいのまど', '철길 옆 창문에', 'bridge8', (62, 62, 66, 66, 69, 69, 68, 66)),
    (46, 'ひとつずつ灯る', 'ひとつずつともる', '하나씩 불이 켜져', 'bridge8', (66, 66, 69, 71, 69, 69, 66, 64)),
    (48, '走ってきたのは', 'はしってきたのわ', '달려온 건', 'bridge8', (62, 66, 66, 69, 69, 71, 73, 71)),
    (50, '私だけじゃない', 'わたしだけじゃない', '나 혼자만이 아니었어', 'rise8', (66, 69, 71, 74, 71, 73, 76, 76)),
    (52, '青を追い越せ', 'あおをおいこせ', '푸른불을 앞질러', 'hook', (73, 76, 76, 78, 76, 74, 71)),
    (54, 'ゼロ時の信号', 'ぜろじのしんごう', '자정의 신호등', 'reply', (73, 73, 76, 73, 74, 74, 76, 74)),
    (56, '振り向いた君が', 'ふりむいたきみが', '뒤돌아본 네가', 'reply', (69, 73, 71, 73, 76, 76, 74, 71)),
    (58, '同じ音で笑う', 'おなじおとでわらう', '나와 같은 소리로 웃어', 'rush', (74, 74, 73, 71, 69, 71, 73, 74, 76)),
    (60, '青を追い越せ', 'あおをおいこせ', '푸른불을 앞질러', 'hook', (73, 76, 76, 78, 76, 73, 74)),
    (62, '風が追いつくまで', 'かぜがおいつくまで', '바람이 따라잡을 때까지', 'rush', (69, 73, 73, 76, 76, 74, 73, 71, 71)),
    (64, 'ポケットの切符を', 'ぽけっとのきっぷを', '주머니 속 표를', 'rush', (71, 74, 74, 76, 74, 73, 73, 71, 73)),
    (66, '朝にかざして', 'あさにかざして', '아침 햇살에 비춰', 'closing', (73, 74, 76, 78, 76, 78, 76)),
)

TRACKS = (
    ('piano', 'grand-piano', -2, -.18), ('pluck', 'synth-pluck', -1, .28),
    ('pulse', 'synth-lead', -5, .06), ('pad', 'synth-pad', -6, 0),
    ('driver', 'gm-overdrive', -4, -.33), ('guitar', 'electric-guitar', -.5, .39),
    ('bass', 'electric-bass', 2, 0), ('kick-snare', 'acoustic-drums', 1, .0),
    ('electro', 'electronic-drums', -6, 0), ('swell', 'transition-fx', -9, .16),
)


def add_note(song, track, key, start, length, velocity, **fields):
    song['notes'].append(dict(id=f'n{len(song["notes"]):04}', track=track, midi=key,
                              start_beat=start, duration_beats=length, velocity=velocity, **fields))


def control(song, track, beat, mode, **fields):
    song['instrument_controls'].append(dict(track=track, beat=beat, type=mode, **fields))


def topline(song):
    for number, (bar, ja, reading, ko, rhythm, pitches) in enumerate(LYRICS, 1):
        at = bar * 4
        phrase = f'p{number:02}'
        section = next(row for row in song['sections'] if row['start_beat'] <= at < row['end_beat'])
        song['phrases'].append(dict(id=phrase, section_id=section['id'], start_beat=at, end_beat=at + 8))
        song['lyrics'].append(dict(id=f'l{number:02}', phrase_id=phrase, ja=ja, reading=reading, ko=ko))
        starts, end = GRID[rhythm]
        units = moras(reading)
        for i, (key, onset, stop, unit) in enumerate(zip(pitches, starts, (*starts[1:], end), units, strict=True)):
            gap = stop - onset
            # Keep the word together and leave space at the end of the phrase.
            length = gap if unit in ('っ', 'ん') else min(gap, 1.04 if i < len(starts) - 1 else gap)
            strength = .71 + .08 * (onset % 1 == 0) + .06 * (rhythm == 'hook' and i in (0, 3))
            add_note(song, 'lead', key, at + onset, length, strength, phrase_id=phrase)


def drums(song, scene, bar, section_bar):
    at = bar * 4
    if bar >= 69 or scene == 'bridge' and section_bar < 2:
        return
    if scene in ('chorus', 'final', 'break'):
        kicks = (0, .75, 2, 2.75) if section_bar % 2 else (0, 1.5, 2, 3.5)
    elif scene == 'build':
        kicks = (0, 1.75, 2.5)
    else:
        kicks = (0, 2.5) if section_bar % 2 else (0, 2, 2.75)
    stop = 3.01 if bar in (23, 51) else 4
    for j, hit in enumerate(kicks):
        if hit < stop:
            add_note(song, 'kick-snare', 36, at + hit, .12, .88 if j == 0 else .78)
    for hit in ((2,) if scene == 'bridge' else (1, 3)):
        add_note(song, 'kick-snare', 38, at + hit, .14, .91 if scene in ('chorus', 'final') else .77)
        if scene in ('chorus', 'final', 'break'):
            add_note(song, 'electro', 39, at + hit + .014, .11, .70)
    if scene != 'bridge':
        for j in range(8 if stop == 4 else 7):
            key = 46 if j == 7 and section_bar % 2 else 42
            add_note(song, 'kick-snare', key, at + j * .5 + .009 * (j % 2), .11, .49 + .13 * (j % 2))
    if scene in ('intro', 'chorus', 'final', 'break') and section_bar % 4 == 0:
        add_note(song, 'kick-snare', 49, at, .19, .82 if section_bar == 0 else .66)
    if section_bar % 4 == 3 and stop == 4 and bar < 68:
        for j, pitch in enumerate((38, 48, 45, 43)):
            add_note(song, 'kick-snare', pitch, at + 3 + .25*j, .10, .61 + .08*j)


def arrangement(song, scene, bar, section_bar, chord):
    at = bar * 4
    bass, voicing, root = HARMONY[chord]
    song['chords'].append(dict(id=f'c{bar:02}', start_beat=at, duration_beats=4,
                               symbol=chord, bass_midi=bass, voicing=list(voicing)))
    busy = scene in ('chorus', 'final', 'break')
    ending = bar in (23, 51)
    if busy:
        fifth = bass + 7 if bass + 7 <= 46 else bass - 5
        bassline = ((0, bass, .68), (.75, bass, .40), (1.5, bass, .35), (2, bass, .52),
                    (2.75, fifth, .36), (3.25, bass, .37), (3.75, bass, .20))
    elif scene in ('build', 'verse'):
        bassline = ((0, bass, 1.30), (1.50, bass, .41), (2.5, bass, .61), (3.5, bass, .40))
    else:
        bassline = ((0, bass, 2.55),)
    for hit, key, length in bassline:
        if not (ending and hit >= 3):
            add_note(song, 'bass', key, at + hit, length, .86 if hit == 0 else .72)

    if busy and (not (scene in ('chorus', 'final') and section_bar == 0) or scene == 'break'):
        for hit, length in ((0, .66), (.75, .38), (1.5, .37), (2.5, .56), (3.25, .44)):
            for i, pitch in enumerate((root + (12 if root < 40 else 0), root + 12 if root >= 40 else root + 19)):
                add_note(song, 'driver', pitch, at + hit + i*.019, length, .75 - .09*i)

    if scene in ('verse', 'bridge') or busy and section_bar % 2:
        for i, hit in enumerate((.5, 1.25, 2.5, 3.25)):
            add_note(song, 'guitar', voicing[(section_bar + 2*i) % 4] + (12 if i == 2 else 0),
                     at + hit + .018, .35 if busy else .56, .62 + .06*(i == 2))

    if scene in ('intro', 'bridge', 'outro', 'build') or busy and section_bar % 2 == 0:
        if scene in ('bridge', 'outro'):
            for i, pitch in enumerate((bass + 24, voicing[1] + 12, voicing[2] + 12, voicing[3] + 12)):
                add_note(song, 'piano', pitch, at + i*.19, 2.45 if scene == 'outro' else 1.2, .57 + .035*i)
            control(song, 'piano', at, 'cc', cc=64, value=110)
            control(song, 'piano', at + 3.65, 'cc', cc=64, value=0)
        else:
            for hit in ((.5, 1.5, 2.5) if ending else (.5, 2.25, 3.5)):
                for i, pitch in enumerate(voicing[1:]):
                    add_note(song, 'piano', pitch + 12, at + hit + i*.024, .40, .59 + .045*(hit < 1))

    if scene in ('intro', 'build', 'bridge', 'outro') or busy:
        for i, pitch in enumerate(voicing):
            add_note(song, 'pad', pitch, at + i*.022, 2.85 if ending else 3.90 - i*.022, .56 + .10*busy)

    if scene in ('intro', 'break', 'outro'):
        # Each statement follows the same attack rhythm, with its pitches responding to the chord.
        signal = (73, 76, 78, 76, 73) if chord in ('F#m', 'A') else (74, 76, 78, 76, 74) if chord == 'D' else (71, 73, 76, 73, 71)
        for i, (hit, key) in enumerate(zip((0, .75, 1.50, 2.5, 3.25), signal, strict=True)):
            if scene != 'outro' or bar != 70 or i < 3:
                add_note(song, 'pulse', key, at + hit, (.36, .48, .72, .33, .52)[i], .75 + .08*(i == 2))
    elif busy and section_bar % 2:
        for j, key in enumerate((voicing[0] + 24, voicing[2] + 24, voicing[1] + 24)):
            add_note(song, 'pluck', key, at + 2.75 + .375*j, .24, .69 + j*.046)
    else:
        for j, hit in enumerate((.25, 1.75, 2.75)):
            add_note(song, 'pluck', voicing[(j + section_bar) % 4] + 12, at + hit, .27, .59)

    drums(song, scene, bar, section_bar)


def compose():
    song = {
        'version': 1, 'title': '青を追い越せ', 'end_beat': 284,
        'leading_seconds': .24, 'trailing_seconds': .56,
        'tempo_map': [{'beat': 0, 'bpm': BPM}],
        'meter_map': [{'beat': 0, 'numerator': 4, 'denominator': 4}],
        'sections': [{'id': name, 'label': label, 'start_beat': lo * 4, 'end_beat': hi * 4}
                     for name, label, lo, hi, _ in SECTIONS],
        'tracks': [{'id': 'lead', 'role': 'lead', 'name': 'VOICEVOX ずんだもん'}] + [
            {'id': name, 'role': 'drums' if name in ('kick-snare', 'electro') else 'instrument',
             'instrument': patch, 'gain_db': gain, 'pan': pan}
            for name, patch, gain, pan in TRACKS],
        'phrases': [], 'lyrics': [], 'chords': [], 'notes': [], 'instrument_controls': [],
    }
    topline(song)
    for scene, _, start, end, chord_sequence in SECTIONS:
        for bar, chord in zip(range(start, end), chord_sequence.split(), strict=True):
            arrangement(song, scene, bar, bar - start, chord)
    for boundary in (16, 24, 40, 52, 68):
        add_note(song, 'swell', 60 if boundary in (24, 52) else 65, boundary*4 - 3, 2.91, .78)
    for beat, value in ((0, .43), (61, .48), (90, .66), (96, .74), (155, .54),
                        (176, .38), (200, .56), (208, .73), (268, .63), (282, .39)):
        control(song, 'pad', beat, 'parameter', parameter='A Filter 1 Cutoff', value=value)
    for beat, value in ((0, .82), (16, .58), (64, .68), (96, .78), (159, .64),
                        (176, .40), (205, .60), (208, .78), (272, .67)):
        control(song, 'pluck', beat, 'parameter', parameter='A Filter 1 Cutoff', value=value)
    for beat, value in ((.05, .57), (4, .79), (15, .63), (160, .86), (173.8, .64), (274, .53), (283, .32)):
        control(song, 'pulse', beat, 'parameter', parameter='A Filter 1 Cutoff', value=value)
    song['alignments'] = alignment_for(song)
    validate(song)
    return song


if __name__ == '__main__':
    write_json(HERE / 'project.json', compose())
