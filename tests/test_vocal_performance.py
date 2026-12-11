import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "zundamon-vocal-performance" / "scripts"))

from performance import apply_plan, grid, inspect_notes


class PerformanceTest(unittest.TestCase):
    def setUp(self):
        self.rate = 100.
        self.document = {"tempo": 120, "meter": [4, 4], "notes": [
            {"midi": 69, "kana": "か", "beats": 1},
            {"midi": 70, "kana": "い", "beats": 1},
            {"midi": 70, "kana": "ん", "beats": 1},
        ]}
        self.score = {"notes": [
            {"frame_length": 20}, {"frame_length": 50, "lyric": "か", "key": 69},
            {"frame_length": 50, "lyric": "い", "key": 70},
            {"frame_length": 50, "lyric": "ん", "key": 70}, {"frame_length": 15},
        ]}
        rows = [("pau", 16, "lead"), ("k", 4, "0"), ("a", 50, "0"), ("i", 50, "1"),
                ("N", 50, "2"), ("pau", 15, "tail")]
        count = sum(size for _, size, _ in rows)
        self.original = {
            "phonemes": [{"phoneme": label, "frame_length": size, "note_id": key}
                         for label, size, key in rows],
            "f0": [440.] * count, "volume": [1.] * count,
        }

    def shape(self, plan):
        return apply_plan(self.original, self.document, self.score, self.rate, plan)

    def test_default_and_engine_cv_anticipation(self):
        changed, _ = self.shape({"pcenter": "vowel_on_grid"})
        self.assertEqual(changed, self.original)
        self.assertEqual([row["frame"] for row in grid(self.document, self.score)], [20, 70, 120])
        self.assertEqual(inspect_notes(self.document, self.score, changed, self.rate)[0]["consonant_lead_ms"], 40.)

    def test_consonant_and_vowel_can_move_independently(self):
        plan = {"notes": {"0": {"consonant_delta_frames": 2}, "1": {"offset_ms": 30}}}
        changed, details = self.shape(plan)
        self.assertEqual([p["frame_length"] for p in changed["phonemes"]], [14, 6, 53, 47, 50, 15])
        notes = inspect_notes(self.document, self.score, changed, self.rate, details)
        self.assertEqual(notes[0]["vowel_minus_grid_ms"], 0)
        self.assertEqual(notes[1]["vowel_minus_grid_ms"], 30)
        self.assertEqual(len(changed["f0"]), len(self.original["f0"]))

    def test_release_is_separate_from_phoneme_boundaries(self):
        plan = {"notes": {"0": {"release_ratio": .68, "accent_db": 3}},
                "phrases": [{"first": "0", "last": "1", "breath_ms": 130}]}
        shaped, details = self.shape(plan)
        self.assertEqual(shaped["phonemes"], self.original["phonemes"])
        self.assertAlmostEqual(shaped["volume"][32], 10 ** (3 / 20))
        self.assertTrue(np.all(np.array(shaped["volume"][54:70]) == 0))
        self.assertEqual(details["release_frames"], {"0": 54, "1": 107})

    def test_protected_mora_and_overlapping_phrases(self):
        changed, details = self.shape({"notes": {"2": {"offset_ms": 50, "accent_db": 4}}})
        self.assertEqual(changed, self.original)
        self.assertEqual(details["limited"][0]["reason"], "protected mora")
        with self.assertRaises(ValueError):
            self.shape({"phrases": [{"first": "0", "last": "1"}, {"first": "1", "last": "2"}]})


if __name__ == "__main__":
    unittest.main()
