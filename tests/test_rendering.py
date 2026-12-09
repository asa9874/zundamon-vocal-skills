import copy
import json
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'zundamon-vocal-tuning' / 'scripts'))

from score import compile_score, midi_bytes
from tuning import human_timing, hz, tune, tuned_query


class SingingContract(unittest.TestCase):
    def setUp(self):
        self.source = {'tempo': 120, 'notes': [{'midi': 69, 'beats': 1, 'kana': 'きゃ'},
                                               {'midi': 67, 'beats': 1, 'kana': 'あ', 'preserve': True}]}
        self.rate = 100
        self.score = compile_score(self.source, self.rate)
        spans = [('pau', 24, 'lead'), ('ky', 7, '0'), ('a', 43, '0'), ('a', 50, '1'),
                 ('pau', 18, 'tail')]
        self.base = {'phonemes': [{'phoneme': p, 'frame_length': n, 'note_id': i} for p, n, i in spans],
                     'f0': [440.] * 74 + [hz(67)] * 50 + [0.] * 18,
                     'volume': [.03] * 124 + [-.001] * 18}

    def test_duration_and_midi_handoff(self):
        self.assertEqual([24, 50, 50, 18], [x['frame_length'] for x in self.score['notes']])
        midi = midi_bytes(self.source)
        self.assertEqual(midi[:4], b'MThd')
        self.assertIn('きゃ'.encode(), midi)
        self.assertIn('あ'.encode(), midi)

    def test_original_and_nonvowel_frames_unchanged(self):
        saved = copy.deepcopy(self.base)
        f0, db, mask, edits = tune(self.score, self.source, self.base, self.rate, 'Emotional', 1)
        modified = tuned_query(self.base, f0, db, mask, [-.01] * len(f0))
        self.assertEqual(self.base, saved)
        self.assertEqual(modified['phonemes'], saved['phonemes'])
        self.assertEqual(edits['edited_notes'], ['0'])
        for plane in ('f0', 'volume'):
            self.assertEqual(modified[plane][:31], saved[plane][:31])
            self.assertEqual(modified[plane][74:], saved[plane][74:])
            self.assertNotEqual(modified[plane][31:74], saved[plane][31:74])
        np.testing.assert_array_equal(f0 == 0, np.asarray(saved['f0']) == 0)

    def test_zero_strength_uses_entire_guide(self):
        f0, db, mask, _ = tune(self.score, self.source, self.base, self.rate, 'Denpa', 0)
        self.assertEqual(tuned_query(self.base, f0, db, mask), self.base)

    def test_human_timing_moves_boundary_without_moving_rests_or_reading(self):
        doc = copy.deepcopy(self.source)
        del doc['notes'][1]['preserve']
        performed, moves = human_timing(self.score, doc, self.rate, 1)
        self.assertEqual(len(moves), 1)
        self.assertLessEqual(abs(moves[0]['milliseconds']), 44)
        self.assertEqual(performed['notes'][0], self.score['notes'][0])
        self.assertEqual(performed['notes'][-1], self.score['notes'][-1])
        self.assertEqual(sum(n['frame_length'] for n in performed['notes']),
                         sum(n['frame_length'] for n in self.score['notes']))
        self.assertEqual([n['lyric'] for n in performed['notes']], ['', 'きゃ', 'あ', ''])

    def test_humanize_respects_protected_note_and_closes_vibrato(self):
        self.assertEqual(human_timing(self.score, self.source, self.rate, 1), (self.score, []))
        source = copy.deepcopy(self.source)
        del source['notes'][1]['preserve']
        f0, db, mask, edits = tune(self.score, source, self.base, self.rate, 'Natural', 1, human=True)
        modified = tuned_query(self.base, f0, db, mask)
        self.assertEqual(edits['late_vibrato_notes'], ['1'])
        self.assertEqual(modified['f0'][123:], self.base['f0'][123:])
        self.assertEqual(modified['volume'][:31], self.base['volume'][:31])

    def test_catalog_is_valid_with_engine_frame_rate(self):
        path = Path(__file__).resolve().parents[1] / 'zundamon-vocal-tuning' / 'assets' / 'scores.json'
        sources = json.loads(path.read_bytes())
        self.assertEqual(len(sources), 16)
        for source in sources:
            duration = sum(n['frame_length'] for n in compile_score(source, 93.75)['notes']) / 93.75
            self.assertAlmostEqual(duration, 7, places=1)


if __name__ == '__main__':
    unittest.main()
