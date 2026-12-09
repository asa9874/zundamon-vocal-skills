"""Musical constraints and return timing for the singing FX."""

import json
from pathlib import Path
import sys
import unittest

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'zundamon-vocal-mixing' / 'scripts'))
sys.path.insert(0, str(ROOT / 'zundamon-singing-effects' / 'scripts'))

from song_fx import RATE, answer_part, delay_throw, harmony_parts, note_spans, plate_return


def load_score(name):
    path = ROOT / 'zundamon-singing-effects' / 'assets' / f'{name}.json'
    return json.loads(path.read_text(encoding='utf-8'))


class SingingEffects(unittest.TestCase):
    def test_three_part_enters_on_cue_and_keeps_distinct_chord_tones(self):
        score = load_score('three-part')
        parts = harmony_parts(score, stack=True, side=-1)
        self.assertEqual(set(parts), {'lower', 'upper'})
        three_voice_notes = 0
        for index, (start, _, note) in enumerate(note_spans(score['notes'])):
            lead = note['midi']
            low, high = (parts[name][index]['midi'] for name in ('lower', 'upper'))
            if lead is None or start < score['harmony_start_beat']:
                self.assertIsNone(low)
                self.assertIsNone(high)
                continue
            if low is not None and high is not None:
                self.assertLess(low, lead)
                self.assertLess(lead, high)
                self.assertEqual(len({midi % 12 for midi in (low, lead, high)}), 3)
                three_voice_notes += 1
            chord = next(event for event in reversed(score['chords']) if event['beat'] <= start)
            for midi in (low, high):
                if midi is not None:
                    self.assertIn(midi % 12, chord['tones'])
        self.assertGreaterEqual(three_voice_notes, 6)

    def test_held_harmony_uses_common_tone_through_chord_change(self):
        score = {
            'notes': [{'midi': 64, 'kana': 'あ', 'beats': 2}],
            'chords': [{'beat': 0, 'tones': [0, 4, 7]}, {'beat': 1, 'tones': [0, 5, 9]}],
        }
        self.assertEqual(harmony_parts(score, stack=False, side=-1)['lower'][0]['midi'], 60)

    def test_response_rejects_overlap_with_lead(self):
        score = load_score('response')
        self.assertEqual(answer_part(score), score['response_notes'])
        score['response_notes'][0]['beats'] = 1
        with self.assertRaisesRegex(ValueError, 'lead rests'):
            answer_part(score)

    def test_delay_and_plate_leave_a_dry_attack_before_the_returns(self):
        time = np.arange(RATE * 2) / RATE
        lead = np.sin(2 * np.pi * 620 * time) * ((time >= .55) & (time < .94)) * .1
        delay, settings = delay_throw(lead, {'tempo': 120, 'leading_seconds': 0., 'send_beats': [[1., 2.]]})
        self.assertEqual(settings['first_repeat_ms'], 375)
        self.assertFalse(np.any(delay[:round(.375 * RATE)]))
        self.assertGreater(np.max(np.abs(delay[round(.92 * RATE):])), .015)
        plate, settings = plate_return(lead)
        self.assertEqual(settings['predelay_ms'], 56)
        self.assertLess(np.max(np.abs(plate[:round(.54 * RATE)])), 1e-8)
        self.assertGreater(np.max(np.abs(plate[round(RATE):])), 1e-4)
        self.assertFalse(np.allclose(plate[:, 0], plate[:, 1]))
