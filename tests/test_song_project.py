import copy
import json
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as xml

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / 'zundamon-composition' / 'scripts'
sys.path.insert(0, str(SCRIPTS))
from song_project import analyze, arrangement_midi, lead_notes, lead_sheet, prosody, read_project, seconds_at, validate, voicevox
from japanese import alignment_for, engine_units, moras, vowel
from score import compile_score


class SongProjectTests(unittest.TestCase):
    def setUp(self):
        self.project = read_project(SCRIPTS.parent / 'references' / 'example-project.json')

    def test_mora_segmentation_and_long_vowel_export(self):
        units = moras('チャット、ラーメン、ﾃｨｰ')
        self.assertEqual(units, ['ちゃ', 'っ', 'と', 'ら', 'ー', 'め', 'ん', 'てぃ', 'ー'])
        self.assertEqual(engine_units(units), ['ちゃ', 'っ', 'と', 'ら', 'あ', 'め', 'ん', 'てぃ', 'い'])
        self.assertEqual(vowel('きょ'), 'お')
        with self.assertRaisesRegex(ValueError, 'explicit kana'):
            moras('明日')
        with self.assertRaisesRegex(ValueError, 'Unattached'):
            moras('あ、ゃ')

    def test_forward_alignment_and_voicevox_contract(self):
        original = copy.deepcopy(self.project)
        self.project['alignments'] = alignment_for(self.project)
        doc, note_map = voicevox(self.project, 93.75)
        engine_score = compile_score(doc, 93.75)
        self.assertEqual(['ま', 'ど', 'お', 'あ', 'け', 'る'], [n['lyric'] for n in engine_score['notes'] if n['key'] is not None])
        self.assertEqual('lead', engine_score['notes'][0]['id'])
        self.assertEqual(len(note_map), len(lead_notes(self.project)))
        self.assertEqual(self.project['notes'], original['notes'])
        self.assertAlmostEqual(sum(n['beats'] for n in doc['notes']), 8.)
        self.assertEqual(doc['phrases'][0]['first'], note_map['n1'][0])
        self.assertEqual(doc['chords'][0]['beat'], 0)
        self.assertEqual(doc['chords'][0]['tones'], [4, 7, 11])

    def test_project_does_not_silently_change_tempo_or_melisma(self):
        self.project['tempo_map'].append({'beat': 4, 'bpm': 120})
        validate(self.project)
        self.assertAlmostEqual(seconds_at(8, self.project['tempo_map']), 4 * 60 / 92 + 2)
        payload = arrangement_midi(self.project)
        self.assertIn(b'\xff\x51\x03\x07\xa1\x20', payload)
        with self.assertRaisesRegex(ValueError, 'one tempo'):
            voicevox(self.project, 93.75)
        self.project['tempo_map'].pop()
        self.project['alignments'].pop(1)
        self.project['alignments'][0].update(mode='melisma', note_ids=['n1', 'n2'])
        validate(self.project)
        with self.assertRaisesRegex(ValueError, 'tie or melisma'):
            voicevox(self.project, 93.75)

    def test_explicit_split_must_fit_and_use_correct_engine_index(self):
        line = self.project['lyrics'][0]
        line['reading'] = 'まどのおあける'
        links = self.project['alignments']
        for index, link in enumerate(links[1:], 2):
            link['mora_indices'] = [index]
        links[0].update(mode='split', mora_indices=[0, 1], subnote_beats=[.25, .25])
        validate(self.project)
        exported, mapping = voicevox(self.project, 93.75)
        compiled = compile_score(exported, 93.75)
        self.assertEqual(['ま', 'ど'], [compiled['notes'][int(i) + 1]['lyric'] for i in mapping['n1']])
        subnotes = prosody(self.project)['rows'][:2]
        self.assertEqual([.75, 1.0], [row['start_beat'] for row in subnotes])
        self.assertEqual([.163, .163], [row['seconds'] for row in subnotes])
        links[0]['subnote_beats'] = [.25, .50]
        with self.assertRaisesRegex(ValueError, 'must sum'):
            voicevox(self.project, 93.75)

    def test_diagnostics_leave_melody_intact(self):
        original = json.dumps(self.project, sort_keys=True)
        report = analyze(self.project)
        line = prosody(self.project)
        self.assertEqual(report['lead']['range'], [62, 69])
        self.assertEqual(len(report['harmony']), 6)
        self.assertEqual(line['aligned_moras'], 6)
        self.assertIn('vowel', line['rows'][0])
        self.assertEqual(original, json.dumps(self.project, sort_keys=True))

    def test_musicxml_preserves_bars_lyrics_and_written_measure_crossing(self):
        next(note for note in self.project['notes'] if note['id'] == 'n3')['duration_beats'] = 2.25
        sheet = xml.fromstring(lead_sheet(self.project))
        measures = sheet.findall('./part/measure')
        self.assertEqual(len(measures), 2)
        self.assertTrue(all(sum(int(row.text) for row in measure.findall('note/duration')) == 1920
                            for measure in measures))
        self.assertEqual(measures[0].find('./note/tie').get('type'), 'start')
        self.assertEqual(measures[1].find('./note/tie').get('type'), 'stop')
        self.assertEqual([node.text for node in sheet.findall('.//note/lyric/text')], list('まどおあける'))
        self.assertEqual(sheet.findall('.//harmony/root/root-step')[1].text, 'C')

    def test_reject_partial_alignment_and_mora_count_mismatch(self):
        self.project['lyrics'][0]['reading'] = 'いまだけ'
        with self.assertRaisesRegex(ValueError, 'morae for'):
            alignment_for(self.project)
        self.project = read_project(SCRIPTS.parent / 'references' / 'example-project.json')
        self.project['alignments'].pop(2)
        with self.assertRaisesRegex(ValueError, 'no explicit lyric alignment'):
            voicevox(self.project, 93.75)


if __name__ == '__main__':
    unittest.main()
