# Zundamon vocal performance comparisons

[한국어](README.md) · [Project home](../README.md) · [Vocal performance skill](../zundamon-vocal-performance/SKILL.md) · [Verification](results.md)

## Genre comparisons

A uses the existing singing workflow. B uses the vocal performance skill. Each song shares the lyric, score, Normal voice and accompaniment across both takes. The dry pair and backing pair are each loudness-matched at about −20 LUFS. The MIDI carries the written rhythm and lyrics for evaluating the melody separately.

| Genre and title | A dry | B dry | A with backing | B with backing | Melody and source |
| --- | --- | --- | --- | --- | --- |
| J-POP · 窓をあけて | [MP3](genres/j-pop/a-dry.mp3) | [MP3](genres/j-pop/b-dry.mp3) | [MP3](genres/j-pop/a-backed.mp3) | [MP3](genres/j-pop/b-backed.mp3) | [MIDI](genres/j-pop/melody.mid) · [Score](genres/j-pop/score.json) · [Measurements](genres/j-pop/analysis.json) |
| Anime Pop · 空の境界線 | [MP3](genres/anime-pop/a-dry.mp3) | [MP3](genres/anime-pop/b-dry.mp3) | [MP3](genres/anime-pop/a-backed.mp3) | [MP3](genres/anime-pop/b-backed.mp3) | [MIDI](genres/anime-pop/melody.mid) · [Score](genres/anime-pop/score.json) · [Measurements](genres/anime-pop/analysis.json) |
| Denpa Song · ぴかっと豆信号 | [MP3](genres/denpa/a-dry.mp3) | [MP3](genres/denpa/b-dry.mp3) | [MP3](genres/denpa/a-backed.mp3) | [MP3](genres/denpa/b-backed.mp3) | [MIDI](genres/denpa/melody.mid) · [Score](genres/denpa/score.json) · [Measurements](genres/denpa/analysis.json) |
| Ballad · 灯りを置いて | [MP3](genres/ballad/a-dry.mp3) | [MP3](genres/ballad/b-dry.mp3) | [MP3](genres/ballad/a-backed.mp3) | [MP3](genres/ballad/b-backed.mp3) | [MIDI](genres/ballad/melody.mid) · [Score](genres/ballad/score.json) · [Measurements](genres/ballad/analysis.json) |
| J-ROCK · 火花の向こう | [MP3](genres/j-rock/a-dry.mp3) | [MP3](genres/j-rock/b-dry.mp3) | [MP3](genres/j-rock/a-backed.mp3) | [MP3](genres/j-rock/b-backed.mp3) | [MIDI](genres/j-rock/melody.mid) · [Score](genres/j-rock/score.json) · [Measurements](genres/j-rock/analysis.json) |
| Jazz · 雨上がりの角 | [MP3](genres/jazz/a-dry.mp3) | [MP3](genres/jazz/b-dry.mp3) | [MP3](genres/jazz/a-backed.mp3) | [MP3](genres/jazz/b-backed.mp3) | [MIDI](genres/jazz/melody.mid) · [Score](genres/jazz/score.json) · [Measurements](genres/jazz/analysis.json) |
| R&B · 夜のすきま | [MP3](genres/rnb/a-dry.mp3) | [MP3](genres/rnb/b-dry.mp3) | [MP3](genres/rnb/a-backed.mp3) | [MP3](genres/rnb/b-backed.mp3) | [MIDI](genres/rnb/melody.mid) · [Score](genres/rnb/score.json) · [Measurements](genres/rnb/analysis.json) |

## Feature comparisons

The same J-POP score is used to hear each individual technique and several combinations. A common playback level is used within each set.

| Condition | Dry | With backing | Edit |
| --- | --- | --- | --- |
| Engine default | [MP3](ablation/base-dry.mp3) | [MP3](ablation/base-backed.mp3) | Native VOICEVOX query |
| Phoneme timing | [MP3](ablation/phonemes-dry.mp3) | [MP3](ablation/phonemes-backed.mp3) | Adjust three consonant starts while retaining the vowel anchors |
| Articulation | [MP3](ablation/articulation-dry.mp3) | [MP3](ablation/articulation-backed.mp3) | Release selected short vowels earlier |
| Phrasing | [MP3](ablation/phrasing-dry.mp3) | [MP3](ablation/phrasing-backed.mp3) | Extend the gaps after the first and third phrases |
| Dynamics | [MP3](ablation/dynamics-dry.mp3) | [MP3](ablation/dynamics-backed.mp3) | Accent selected morae and shape dynamics in two phrases |
| Microtiming | [MP3](ablation/microtiming-dry.mp3) | [MP3](ablation/microtiming-backed.mp3) | Delay the hook entry and lead into the final phrase |
| Timing, articulation and phrasing | [MP3](ablation/timing-and-phrasing-dry.mp3) | [MP3](ablation/timing-and-phrasing-backed.mp3) | Combine phrase, articulation and phoneme edits |
| Timing, phrasing and dynamics | [MP3](ablation/with-dynamics-dry.mp3) | [MP3](ablation/with-dynamics-backed.mp3) | Add dynamics to the phrase and timing edits |
| All controls | [MP3](ablation/all-dry.mp3) | [MP3](ablation/all-backed.mp3) | Combine phrasing, dynamics and selected onset shifts |

[Feature settings and rationale](ablation/plans.json) · [Note-level measurements](ablation/analysis.json) · [Score](ablation/score.json) · [MIDI](ablation/melody.mid)

Compare A and B on timing against the backing, phrasing, Japanese intelligibility and overall naturalness. Measurements cover time, phoneme identity, waveform pitch and level. Listener ratings remain open.

**Voice credit · VOICEVOX:ずんだもん**
