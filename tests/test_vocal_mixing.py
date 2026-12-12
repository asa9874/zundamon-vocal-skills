import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'zundamon-vocal-mixing'
sys.path.insert(0, str(SKILL / 'scripts'))

from audio_io import load_audio, meters, write_audio
from context import rms
from mix_plan import envelope, schema, validate_plan
from plan_dsp import band, render_plan


RATE = 48000


def op(kind, target, **params):
    return {'type': kind, 'target': target, 'params': params}


class MixPlanTests(unittest.TestCase):
    def setUp(self):
        time = np.arange(RATE) / RATE
        vocal = .18 * np.sin(2 * np.pi * 2460 * time) * np.sin(np.pi * time) ** 2
        self.lead = np.column_stack((vocal, vocal))
        self.p = {'version': 1, 'operations': []}

    def render(self, operations, **tracks):
        self.p['operations'] = operations
        inputs = {'lead': self.lead, **tracks}
        validate_plan(self.p, set(inputs), 120, 1.)
        return render_plan(self.p, inputs, RATE, 120)[0]

    def test_schema_matches_runtime(self):
        self.assertEqual(json.loads((SKILL / 'references' / 'mix-plan.schema.json').read_text()), schema())

    def test_invalid_targets_timing_and_filter_bands(self):
        cases = [
            [op('reverb', 'backing')],
            [op('gain', 'reverb_return')],
            [op('gain', 'vocal_bus'), op('gain', 'lead')],
            [op('pan', 'lead')],
            [op('dynamic_eq', 'backing', low_hz=5000, high_hz=4000)],
            [op('delay', 'lead', taps=1.5)],
            [op('delay', 'lead', beats=.5, ms=70)],
            [{**op('gain', 'lead'), 'automation': {'db': [{'time_s': .5, 'value': 0},
                                                         {'time_s': .5, 'value': 4}]}}],
            [{**op('gain', 'lead'), 'automation': {'db': [{'time_s': .7, 'value': 0},
                                                         {'time_s': 1.2, 'value': 4}]}}],
        ]
        for operations in cases:
            with self.subTest(operations=operations), self.assertRaises(ValueError):
                validate_plan({'version': 1, 'operations': operations}, {'lead', 'backing'}, 120, 1.)
        with self.assertRaisesRegex(ValueError, 'tempo delay'):
            validate_plan({'version': 1, 'operations': [op('delay', 'lead')]}, {'lead'}, None, 1.)

    def test_sidechain_cuts_only_the_backing_and_recovers(self):
        time = np.arange(2 * RATE) / RATE
        backing = (.08 * np.sin(2*np.pi*2460*time) + .08 * np.sin(2*np.pi*100*time))[:, None]
        backing = np.repeat(backing, 2, axis=1)
        effect = op('dynamic_eq', 'backing', source='lead', low_hz=1900, high_hz=3300,
                    threshold_dbfs=-38, max_cut_db=5, release_ms=90)
        changed = self.render([effect], backing=backing)
        np.testing.assert_array_equal(changed['lead'], self.lead)
        raw_mid = band(backing, RATE, 1900, 3300)
        wet_mid = band(changed['backing'], RATE, 1900, 3300)
        center = slice(RATE // 3, 2 * RATE // 3)
        self.assertLess(rms(wet_mid[center]), .62 * rms(raw_mid[center]))
        self.assertAlmostEqual(rms(wet_mid[-RATE//4:]), rms(raw_mid[-RATE//4:]), delta=2e-6)
        self.assertAlmostEqual(rms(band(changed['backing'], RATE, 60, 180)[center]),
                               rms(band(backing, RATE, 60, 180)[center]), places=4)

    def test_automation_stops_send_and_preserves_existing_tail(self):
        points = [{'time_s': .1, 'value': 0}, {'time_s': .4, 'value': .25},
                  {'time_s': .5, 'value': .25}, {'time_s': .63, 'value': 0}]
        curve = envelope(points, RATE, RATE)
        self.assertEqual(curve[round(.4 * RATE)], .25)
        self.assertEqual(curve[-1], 0)
        self.assertLess(max(abs(np.diff(curve))), .0001)
        effect = {**op('delay', 'lead', beats=.5, feedback=.5, taps=4, duck_db=0),
                  'automation': {'send': points}}
        wet = self.render([effect])['delay_return']
        self.assertEqual(rms(wet[:round(.33 * RATE)]), 0)
        self.assertGreater(rms(wet[RATE:]), 1e-5)
        self.assertTrue(np.all(np.isfinite(wet)))

    def test_panned_existing_layers_keep_center_fold_and_bus_order(self):
        pan = op('pan', 'double', pan=-.7)
        width = op('width', 'vocal_bus', width=1.65)
        base = self.render([pan], double=self.lead * .46)
        wide = self.render([pan, width], double=self.lead * .46)
        np.testing.assert_allclose(base['vocal_bus'].mean(axis=1), wide['vocal_bus'].mean(axis=1), atol=1e-14)
        self.assertGreater(rms(np.diff(wide['vocal_bus'], axis=1)), rms(np.diff(base['vocal_bus'], axis=1)))
        np.testing.assert_array_equal(wide['lead'], self.lead)

    @unittest.skipUnless(shutil.which('ffmpeg'), 'requires FFmpeg')
    def test_cli_mix_stems_sum_and_legacy_entry_point(self):
        with TemporaryDirectory() as folder:
            folder = Path(folder)
            output = folder / 'out'
            dry = folder / 'vocal.wav'
            write_audio(dry, self.lead, RATE, 'test')
            backing = folder / 'back.wav'
            write_audio(backing, self.lead * .52, RATE, 'test')
            plan = folder / 'plan.json'
            plan.write_text(json.dumps({'version': 1, 'operations': [
                op('pan', 'double', pan=-.7), op('delay', 'vocal_bus', ms=100),
                op('reverb', 'lead', color='room', decay_s=.4)]}), encoding='utf-8')
            command = [sys.executable, str(SKILL / 'scripts' / 'mix_vocal.py'), str(dry),
                       '--backing', str(backing), '--out', str(output), '--compare']
            result = subprocess.run([*command, '--plan', str(plan), '--stem', f'double={dry}'],
                                    capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr.decode(errors='replace'))
            expected = load_audio(output / 'song-mix.wav', RATE, 2)
            total = sum(load_audio(output / f'{name}.wav', RATE, 2)
                        for name in ('vocal-bus', 'reverb', 'delay', 'backing-mixed'))
            np.testing.assert_allclose(expected, total, atol=5e-7)
            a = meters(load_audio(output / 'song-dry-reference.wav', RATE, 2), RATE)
            b = meters(expected, RATE)
            self.assertLessEqual(abs(a['integrated_lufs'] - b['integrated_lufs']), .10)
            subprocess.run([*command, '--out', str(folder / 'legacy')], check=True, capture_output=True)
            self.assertTrue((folder / 'legacy' / 'compare.mp3').is_file())
            self.assertFalse((folder / 'legacy' / 'vocal-bus.wav').exists())


if __name__ == '__main__':
    unittest.main()
