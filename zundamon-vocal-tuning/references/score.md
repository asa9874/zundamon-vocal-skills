# Score and Japanese reading

The render command accepts UTF-8 JSON containing a constant-tempo monophonic score. Keep this JSON and any incoming MIDI, MusicXML or composition document. The renderer emits a MIDI file with UTF-8 lyric events for handoff. Some MIDI editors ignore Japanese lyric events, so keep the JSON with the reading.

```json
{
  "tempo": 110,
  "lyric": "今日",
  "leading_seconds": 0.24,
  "trailing_seconds": 0.18,
  "notes": [
    {"midi": 67, "beats": 1, "kana": "きょ"},
    {"midi": 65, "beats": 1, "kana": "お", "preserve": true},
    {"midi": null, "beats": 0.5, "kana": ""}
  ]
}
```

- `beats` are quarter-note beats. Represent gaps as rests. Use a monophonic lane, merge tied notes with the same pitch and reading, and keep the original note order. For tempo-changing input, convert each elapsed inter-boundary duration into beats at one reference tempo and keep the original tempo map separately.
- Give each pitched note one kana mora. Keep the original lyric in `lyric`. A contracted mora such as `きょ` or `しゃ` stays together. `ん` has its own mora. `っ` needs room for closure and the next consonant. Verify these in the installed engine's phoneme output. For prolonged vowels and melismas, use the intended vowel kana and check for extra attacks. For example, written `きょう` can use `きょ` and `お` to hold /o/ over two notes.
- Use `preserve: true` on notes whose guide already works, or whose delivery needs a closer comparison. The algorithm leaves consonants, `N`, rests and uppercase devoiced vowel labels untouched. The prediction may contain positive F0 in rests, so use the phoneme labels to identify those regions.
- Notes shorter than three engine frames are rejected. The engine can reject other kana/timing combinations. Leading and trailing rests reserve space for the engine and keep the relative positions inside the phrase.
- For MV or accompaniment handoff, line up the dry WAV's leading rest with the score and keep the MIDI/JSON and reading for animation cues. Use project-level mixing outside the tuning stage.
