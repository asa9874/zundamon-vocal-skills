from copy import deepcopy
import importlib.util
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
VI = ROOT / 'virtual-instruments'
MIDO_AVAILABLE = importlib.util.find_spec('mido') is not None
if MIDO_AVAILABLE:
    sys.path.insert(0, str(VI))
    import mido
    from timeline import compile_tracks, import_midi, onset, write_midi
    from song_project import read_project


@unittest.skipUnless(MIDO_AVAILABLE, 'requires the virtual-instruments Python environment')
class InstrumentTimelineTests(unittest.TestCase):
    def setUp(self):
        import json
        self.catalog = json.loads((VI / 'catalog.json').read_text(encoding='utf-8'))
        self.source = {'version': 1, 'title': 'Clock', 'leading_seconds': .24, 'end_beat': 7,
                       'tempo_map': [{'beat': 0, 'bpm': 120}, {'beat': 2, 'bpm': 90}],
                       'meter_map': [{'beat': 0, 'numerator': 4, 'denominator': 4},
                                     {'beat': 4, 'numerator': 3, 'denominator': 4}],
                       'tracks': [{'id': 'strings', 'role': 'instrument', 'instrument': 'violin'}],
                       'notes': [{'id': 'n1', 'track': 'strings', 'midi': 67, 'start_beat': 1,
                                  'duration_beats': .5, 'velocity': .61, 'articulation': 'sustain'},
                                 {'id': 'n2', 'track': 'strings', 'midi': 70, 'start_beat': 4,
                                  'duration_beats': 1.5, 'articulation': 'pizzicato'}],
                       'instrument_controls': [{'track': 'strings', 'type': 'cc', 'beat': 1, 'cc': 1, 'value': 90}]}

    def test_midi_round_trip_preserves_clock_controllers_and_keyswitches(self):
        with TemporaryDirectory() as folder:
            output = Path(folder) / 'out.mid'
            items = compile_tracks(self.source, self.catalog)
            write_midi(output, self.source, items)
            midi = mido.MidiFile(output)
            self.assertEqual([msg.numerator for msg in midi.tracks[0] if msg.type == 'time_signature'], [4, 3])
            imported = import_midi(output, {}, 'violin', self.catalog)
            self.assertEqual([item['midi'] for item in imported['notes']], [67, 70])
            self.assertEqual([c['type'] for c in imported['instrument_controls']].count('keyswitch'), 2)
            self.assertIn(90, [row.get('value') for row in imported['instrument_controls']])
            for old, new in zip(self.source['notes'], imported['notes'], strict=True):
                self.assertAlmostEqual(onset(self.source, old['start_beat']), onset(imported, new['start_beat']), delta=.001)
            self.assertAlmostEqual(onset(self.source, self.source['end_beat']),
                                   onset(imported, imported['end_beat']), delta=.001)

    def test_keyswitch_and_cc_precede_same_beat_note_on(self):
        events = compile_tracks(self.source, self.catalog)[0][3]
        self.assertEqual([item.kind for item in events if item.beat == 1.], ['cc', 'switch_on', 'note_on'])

    def test_wrong_controller_and_out_of_range_are_actionable(self):
        self.source['instrument_controls'][0]['cc'] = 64
        with self.assertRaisesRegex(ValueError, 'CC64 is unavailable'):
            compile_tracks(self.source, self.catalog)
        self.source['instrument_controls'] = []
        self.source['notes'][0]['midi'] = 20
        with self.assertRaisesRegex(ValueError, 'outside the documented'):
            compile_tracks(self.source, self.catalog)

    def test_polyphonic_same_midi_retriggers_after_early_off(self):
        self.source['notes'][0]['duration_beats'] = 5
        note = self.source['notes'][1]
        note['midi'] = self.source['notes'][0]['midi']
        original = deepcopy(self.source)
        _, _, _, events, _, overlap = compile_tracks(self.source, self.catalog)[0]
        self.assertEqual(overlap, 1)
        self.assertEqual([e.kind for e in events if e.beat == 4.], ['note_off', 'switch_on', 'note_on'])
        self.assertEqual(original, self.source)

    def test_vst_automation_validation_and_midi_file_boundary(self):
        self.source['tracks'][0]['instrument'] = 'synth-lead'
        self.source['instrument_controls'] = [
            {'track': 'strings', 'type': 'parameter', 'beat': 0, 'parameter': 'A Filter 1 Cutoff', 'value': .33},
            {'track': 'strings', 'type': 'parameter', 'beat': 4, 'parameter': 'A Filter 1 Cutoff', 'value': .72},
        ]
        for note in self.source['notes']:
            note.pop('articulation')
        item = compile_tracks(self.source, self.catalog)[0]
        self.assertEqual(item[4]['A Filter 1 Cutoff'], [(0, .33), (4, .72)])
        self.source['instrument_controls'][1]['beat'] = 0
        with self.assertRaisesRegex(ValueError, 'duplicate beats'):
            compile_tracks(self.source, self.catalog)

    def test_existing_song_project_patches_remain_accepted(self):
        src = ROOT / 'songwriting-demos' / 'tracks' / 'integrated' / 'j-pop' / 'b' / 'project.json'
        tracks = compile_tracks(read_project(src), self.catalog)
        self.assertEqual([item[0]['id'] for item in tracks], ['keys', 'arp', 'bass', 'drums'])
        self.assertEqual([item[1] for item in tracks], ['grand-piano', 'electric-guitar',
                                                       'gm-electric-bass', 'gm-standard-drums'])


if __name__ == '__main__':
    unittest.main()
