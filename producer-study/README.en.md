# Zundamon vocal tuning case study

[한국어](README.md) · [Singing experiment samples](../samples/README.en.md#earlier-singing-experiments) · [Reproduce the experiments](../zundamon-vocal-tuning/README.en.md)

## Listen to the comparisons

The shortest example runs from 「咲いた」 to 「朝」. It plays roughly three seconds each from the preceding expressive tuning pass and this production pass. [Six-second phrase comparison](renders/shared-excerpt.mp3)

| Score | Default → expressive tuning → production pass | Before and after consonant edits |
| --- | --- | --- |
| Shared score | [Full comparison MP3](renders/shared-compare.mp3) | [Before](renders/shared/drawn-only.mp3) · [After](renders/shared/studio.mp3) |
| Ballad | [Full comparison MP3](renders/ballad-compare.mp3) | [Before](renders/ballad/drawn-only.mp3) · [After](renders/ballad/studio.mp3) |

**Voice credit · VOICEVOX:ずんだもん**

## Production techniques

| Technique in the source | How this study used it |
| --- | --- |
| Export VOICEVOX speech and tune it to pitch. Use pronunciations or consonant fragments from other words where diction is unclear. [Namigroove's production notes](https://www.namigroove.com/movie/movie-706/) | Synthesized the same lyric as speech with local Zundamon Normal. Extracted only the corresponding consonants, limited their levels and attached them with short crossfades. |
| Split and move some vocal sections by hand and draw larger pitch transitions. The cover uses NEUTRINO for singing and VOICEVOX for some speech. [Ratechi's cover notes](https://note.com/ramen_housetype/n/n13d2c2cf6152) | Drew pitch onsets and releases for selected syllables in the VOICEVOX singing take. |
| Shorten notes before breaths and edit consonant lengths separately. [University of Tokyo synthesis club's tuning notes](https://note.com/ut_synth_voice/n/n4c18be6fc80f) | Shortened the final vowel of the first phrase and lengthened some consonants using frames from the preceding phoneme. |
| Convert consonant and vowel durations to decoder frames. [VOICEVOX engine source](https://github.com/VOICEVOX/voicevox_engine/blob/master/voicevox_engine/tts_pipeline/tts_engine.py) | Extracted consonant frames from local speech renders and aligned them with the sung segments. |

The examples use this repository's original scores and a single Zundamon vocal synthesized with local VOICEVOX Engine 0.26.2. Speech and singing both use the Normal style.

## Measured changes

| Comparison | Ballad | Shared score |
| --- | --- | --- |
| Rest after the first phrase | About 107 ms longer | 128 ms longer |
| Consonants taken from speech | The onset of 「月」 and both consonants of 「岸」 | Two consonants in 「咲いた」 and the /s/ in 「朝」 |
| Largest manual pitch change | About 140 cents | About 170 cents |
| Duration of all versions | 6.997 s | 6.997 s |

Active-section RMS was matched within each set, with no PCM clipping. In the shared score, the 98 ms window inside the new rest measured about 19 dB lower than the same window in the preceding version. Pitch adjustments are the changes supplied to the engine. The pitch and consonant cue points were written by hand for these two excerpts. The study did not run a listener evaluation of naturalness.

[Manual tuning data](gestures.json) · [Ballad analysis](renders/ballad/analysis.json) · [Shared score analysis](renders/shared/analysis.json)

## Render again

With the original `humanized` renders, Python dependencies, a local VOICEVOX engine and FFmpeg available, run this from the repository root.

```powershell
python producer-study/study.py
```

If the editor is closed, add `--engine http://127.0.0.1:50132 --engine-exe "C:\path\to\VOICEVOX\vv-engine\run.exe"`.
