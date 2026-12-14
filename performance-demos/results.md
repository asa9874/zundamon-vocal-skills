# Vocal performance verification

[한국어](results.ko.md) · [All comparison audio](README.en.md) · [Research evidence and scope](../zundamon-vocal-performance/references/evidence.md)

## Controls

Separate ephemeral `gpt-5.6-sol` sessions received the same basic direction, score summary, lyrics, beat positions and arrangement notes. A received the legacy workflow and profile choices. B received the new skill's direction, evidence summary and control specification. Both sessions returned choices without calling tools. The comparison tests the skill's guidance and controls together. [Protocol](protocol.json) · [A decisions](decisions-a.json) · [B decisions](decisions-b.json)

All files were synthesized on local VOICEVOX Engine 0.26.2 with the same Normal Zundamon decoder and Namine Ritsu query teacher. The manifest reported 93.75 frames per second. Each pair shares the score, sung words, BPM, backing and mix settings. Static gain matches complete takes while retaining internal dynamics. Creative vocal FX were off in both conditions. The written backing lead-in is 240 ms, compared with the 22-frame (234.67 ms) engine lead-in.

All 42 MP3s decoded successfully. The maximum loudness spread within any dry or backed comparison was 0.05 LU. The highest true peak was −5.83 dBTP.

## Feature comparisons

The native query placed all 28 ordinary vowels on their grid positions. The phoneme timing condition lengthened three selected consonant leads by 10.67–21.33 ms with their vowels held on the beat. The acoustic window for 「け」 fell from 370 ms to 210 ms in the articulation condition. The phrasing condition increased the gaps after 「ら」 and 「で」 from 256 to 448 ms and from about 235 to 395 ms. Dynamics raised the waveform RMS in the center of 「ど」 by 3.17 dB. Microtiming delayed the first hook mora 「き」 by 74.67 ms and reduced the delay across the next two morae. [Per-note results](ablation/analysis.json) · [Values and rationale](ablation/plans.json)

| Condition | Median absolute pitch error (cents) | Vowel-to-grid P90 (ms) | Median vowel window (ms) | Gap P90 (ms) | Inter-vowel RMS SD (dB) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | 13.81 | 0.00 | 293.33 | 241.07 | 3.22 |
| Phonemes | 13.90 | 0.00 | 293.33 | 234.67 | 3.24 |
| Articulation | 14.66 | 0.00 | 282.67 | 241.07 | 3.22 |
| Phrasing | 14.66 | 0.00 | 293.33 | 410.67 | 3.23 |
| Dynamics | 13.84 | 0.00 | 293.33 | 241.07 | 3.46 |
| Microtiming | 13.63 | 32.00 | 288.00 | 218.67 | 3.21 |
| Combined · smooth phrasing | 13.73 | 0.00 | 293.33 | 237.87 | 3.45 |

The revised combined take keeps the vowel releases and adjusts dynamics and two phrase entries. The earlier combined take introduced gaps of about 43–139 ms after 「ど」「け」「は」「え」. Their assigned gaps are now zero, and waveform energy returned in those intervals. The notated rests still separate phrases.

## Genre comparisons

| Genre | Length (s) | Median absolute pitch error A → B (cents) | Vowel-to-grid P90 A → B (ms) | Median vowel window A → B (ms) | Gap P90 A → B (ms) | Inter-vowel RMS SD A → B (dB) |
| --- | ---: | --- | --- | --- | --- | --- |
| J-POP | 15.41 | 10.25 → 14.39 | 42.67 → 6.40 | 272.00 → 293.33 | 237.87 → 485.33 | 3.64 → 3.72 |
| Anime Pop | 14.97 | 12.57 → 13.81 | 42.67 → 0.00 | 234.67 → 245.33 | 264.53 → 268.80 | 3.67 → 4.05 |
| Denpa Song | 15.41 | 13.16 → 17.89 | 21.33 → 0.00 | 186.67 → 186.67 | 1013.33 → 1109.33 | 3.57 → 3.00 |
| Ballad | 15.05 | 15.72 → 20.95 | 42.67 → 21.33 | 405.33 → 437.33 | 544.00 → 704.00 | 3.30 → 3.59 |
| J-ROCK | 15.41 | 15.43 → 18.29 | 32.00 → 0.00 | 245.33 → 245.33 | 309.33 → 290.13 | 4.19 → 4.22 |
| Jazz | 14.97 | 14.52 → 22.51 | 0.00 → 10.67 | 240.00 → 229.33 | 592.00 → 592.00 | 3.27 → 2.77 |
| R&B | 15.11 | 10.41 → 8.22 | 32.00 → 21.33 | 384.00 → 352.00 | 586.67 → 682.67 | 4.68 → 4.92 |

B had higher median note-center pitch error on six of seven excerpts. Jazz showed the largest rise at about eight cents. R&B's error fell by about 2.2 cents. Phoneme order, note IDs and total frames matched across pairs. The renderer limited some B edits in Denpa, J-ROCK and Jazz to prevent boundary conflicts. Both Jazz takes had the same 42.67 ms vowel below the 45 ms acoustic measurement threshold. All eligible ordinary vowels registered in the waveforms. [Per-song scores and reports](README.en.md#genre-comparisons)

## Interpretation

- Vowel-to-grid and gap values come from the query. P90 is the 90th percentile of the absolute onset deviation or of the gap length. Deliberate departures from the grid can serve the phrase.
- Acoustic windows use 5 ms energy measurements inside assigned vowel intervals. Pitch estimates use the center of the vowel relative to the written MIDI pitch. Inter-vowel RMS SD compares center levels across notes.
- Phoneme identity and waveform coverage check detectable regressions. Fluent Japanese diction, perceived timing, timbre and naturalness need listener ratings. The files allow direct comparison on each criterion.

## Render again

```powershell
python zundamon-vocal-performance/scripts/render_experiments.py --out performance-rerender --decisions-a performance-demos/decisions-a.json --decisions-b performance-demos/decisions-b.json
```

The command reuses the saved directions and builds the accompaniment from the [authored song fixtures](../zundamon-vocal-performance/assets/corpus.json). It requires local VOICEVOX, Python and FFmpeg.
