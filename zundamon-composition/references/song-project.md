# Song Project

[Working example](example-project.json) · [JSON Schema](song-project.schema.json) · [Composition](../SKILL.md) · [Lyric writing](../../zundamon-lyric-writing/SKILL.md)

Write one UTF-8 JSON object for the song. Quarter-note beats measure absolute position from the first musical beat. A score's leading and trailing seconds are independent pre-roll and tail. MIDI arrangement export starts at beat zero. The voice score and backing audition include the leading seconds.

The JSON Schema describes the fields. Run the validator to check references between IDs, ordered ranges and alignment cardinality. Composers can analyze and export pitched material before lyric alignment. Lyric-first projects can use a phrase grid and an empty notes list while drafting readings.

| Field | Contents |
| --- | --- |
| `version`, `title`, `end_beat` | Format version 1, song title, and end of timeline. Optional `ppq` defaults to 480. |
| `tempo_map`, `meter_map` | Ordered cues beginning at zero. Tempo cues have `beat` and `bpm`; meter cues have `beat`, `numerator` and `denominator`. |
| `tracks` | Records with stable `id`, `role`, optional MIDI `program`, `pan` and display `name`. Designate the monophonic lyric lead with `role: "lead"`. Use `role: "drums"` for GM percussion. |
| `sections`, `phrases` | Stable `id`, `start_beat` and `end_beat`. Phrases can link to a `section_id`. Section `label` is printed as a MIDI marker. `role` and other author annotations can describe musical function. |
| `chords` | `id`, `start_beat`, `duration_beats`, display `symbol`, `bass_midi`, explicit MIDI `voicing` and optional authored `roman`. Analysis reports whether the lead shares a pitch class with the voiced chord or bass. Instrumental notes determine the actual arrangement. |
| `notes` | `id`, `track`, `start_beat`, `duration_beats`, `midi`, optional `velocity` (0–1) and `phrase_id`. A timeline gap is a rest. Multiple accompaniment tracks may sound together. |
| `lyrics` | `id`, `phrase_id`, `ja` display line, explicit kana `reading`, optional Korean `ko`, and optional `accent` string of H, L and ? per mora. |
| `alignments` | `id`, `note_ids`, `lyric_id`, zero-based `mora_indices` and `mode`. Retain stable IDs when editing the source. |

`single` maps one mora to one pitched note. `split` maps several morae to one note with explicit `subnote_beats` summing to its duration. The legacy exporter emits successive same-pitch sub-notes. `melisma` represents one mora spanning multiple pitch events. Arrangement MIDI keeps those pitches. The exporter reports a compatibility error for melismas, ties, or a changed tempo or meter map. If the user chooses to revise that phrase, retain the original symbolic project and create a revised vocal export.

Optional accompaniment `patch` choices for the built-in audition are `piano`, `ep`, `strings`, `bell`, `pulse`, `chip`, `drive-guitar`, `clean-guitar`, `sub`, `picked-bass` and `round-bass`. `gain` sets an audition fader. The renderer plays the authored MIDI pitches, durations and velocities. MIDI can be imported into a DAW and assigned its own instruments. The MusicXML lead sheet includes the lead notes, rests, kana labels, chords, meter, tempo, and sections. Full accompaniment events are in the arrangement MIDI and Song Project.

For sampled and VST3 accompaniment, select a catalog `instrument` on each backing track and render from the same Song Project. Pass the aligned WAV to `render_song.py --backing PATH` to combine it with the existing VOICEVOX vocal pipeline. [Virtual instruments and control events](../../virtual-instruments/README.en.md)

## Commands

Run from the repository root with Python and NumPy/SciPy installed. For these commands, replace `song.json` with your project or the [example project](example-project.json).

```powershell
python zundamon-composition/scripts/song_project.py validate song.json
python zundamon-composition/scripts/song_project.py analyze song.json --out composition-review.json
python zundamon-composition/scripts/song_project.py export song.json --out score-out
python zundamon-lyric-writing/scripts/japanese.py align song-without-alignments.json --out song-aligned.json
python zundamon-lyric-writing/scripts/japanese.py prosody song.json --out prosody-review.json
python zundamon-composition/scripts/song_project.py voicevox song.json --frame-rate 93.75 --out score-out
python zundamon-composition/scripts/render_backing.py song.json --out score-out/backing.wav
python zundamon-composition/scripts/render_song.py song.json --out song-render
```

`voicevox` writes the existing mora score, chord pitch classes for Singing Effects, a stable-note-ID mapping and melody MIDI. For harmony, supply at least two distinct pitch classes per chord and start the chord timeline at beat zero. Use the engine manifest's frame rate for this step. The actual render script discovers it before compiling and calls the existing vocal-performance, singing-effects and vocal-mixing code. It preserves an independent dry lead and backing stem. The `--engine` or `--engine-exe` flags use the same local-engine rules as vocal-performance. FFmpeg with libmp3lame and FLAC encoding is needed for audio exports.
