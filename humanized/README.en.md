# Expressive singing tuning comparisons

[한국어](README.md) · [Singing experiment samples](../samples/README.en.md#earlier-singing-experiments) · [Reproduce the experiments](../zundamon-vocal-tuning/README.en.md)

## Listen to the comparisons

Each comparison plays the same lyric and melody in three versions: default synthesis, tuned and expressively tuned. Each version runs about seven seconds. The individual three-way recordings are about 22 seconds.

- [Natural comparison MP3](natural-compare.mp3) · [WAV](natural-compare.wav)
- [Ballad comparison MP3](ballad-compare.mp3) · [WAV](ballad-compare.wav)
- [Three-way comparison across 15 styles](three-way.mp3) · [Cue times](three-way-chapters.json)
- [Tuned and expressively tuned versions of a shared score](shared-three-way.mp3) · [Cue times](shared-three-way-chapters.json)

**Voice credit · VOICEVOX:ずんだもん**

## What changed

- Accented the main note of each phrase and adjusted the onset to carry the pitch smoothly from the previous note.
- Opened final sustained notes slightly earlier and introduced gradual vibrato late in sufficiently long vowels.
- Moved note boundaries by up to 42.67 ms while keeping the written pitches, morae, rests and total length.

## Measurements

| Comparison | Tuned | Expressively tuned |
| --- | ---: | ---: |
| Natural pitch edit RMS | 4.53 cents | 21.25 cents |
| Ballad pitch edit RMS | 13.18 cents | 23.20 cents |
| Median across 30 comparisons | 10.91 cents | 26.66 cents |

Pitch changes are relative to the baseline query at the timing of each version. All 30 expressively tuned WAVs were 6.997 seconds long with no clipping. Active-section RMS differed by 0 dB at the reported precision of 0.001 dB.

Absolute pitch error at note centers increased from 8.20 to 11.71 cents in Natural and fell from 8.83 to 8.46 cents in Ballad. Listen to the comparisons for phrasing and pronunciation. [Automated checks](verification.json)

## Render again

```powershell
python zundamon-vocal-tuning/scripts/render.py --humanize --mp3 --profile Ballad --out my-vocal render humanized/09-ballad/score.json
python zundamon-vocal-tuning/scripts/render.py --humanize --out humanized batch
python zundamon-vocal-tuning/scripts/verify.py humanized --humanize
```

Use `--engine-exe` when rendering with the editor closed. Each folder's `human-engine-score.json` records the adjusted timing. Its `analysis.json` lists shifted boundaries and notes with vibrato. [First render and local engine options](../zundamon-vocal-tuning/README.en.md#first-render)
