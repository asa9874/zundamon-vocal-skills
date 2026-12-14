# Zundamon singing effects

[한국어](README.md) · [Original and processed audio](../README.md#singing-fx) · [Dialogue effects](../zundamon-vocal-effects/README.en.md#dialogue) · [Codex skill](SKILL.md)

| Type | Mode | When to use it | Input |
| --- | --- | --- | --- |
| Vocal harmony | `harmony` · two-part harmony | Add a close lower or upper voice to the lead | Vocal score and chord progression |
| Vocal harmony | `three-part` · three-part chorus | Bring in upper and lower voices for the refrain | Vocal score, chord progression and harmony entry beat |
| Vocal arrangement | `response` · call and response | Answer the lead with a different lyric or melody during a rest | Lead and response scores |
| Space and rhythm | `delay-throw` · phrase-end delay | Have the ends of phrases repeat in time | Score or dry WAV with BPM |
| Space and rhythm | `plate` · vocal plate | Add dense, diffuse reverb behind sustained notes | Dry WAV or vocal score |

## Render

Use Python 3.11 or later and FFmpeg with `libmp3lame`. Run these commands from the repository root. For score-based synthesis, start VOICEVOX Editor or provide `--engine-exe` and `--engine`. VOICEVOX synthesizes each harmony or response part separately.

```powershell
python -m pip install -r requirements.txt
python zundamon-singing-effects/scripts/render_fx.py zundamon-singing-effects/assets/harmony.json --mode harmony --out my-harmony
python zundamon-singing-effects/scripts/render_fx.py --dry singing.wav --bpm 126 --mode delay-throw --amount .8 --out my-delay
python zundamon-singing-effects/scripts/render_fx.py --dry singing.wav --mode plate --out my-plate
```

## Score and controls

- Use the [vocal score format](../zundamon-vocal-tuning/references/score.md) with `tempo`, one mora per sung note, and optional leading and trailing time. Pass an already rendered WAV with `--dry` and align it to the score's time zero.
- Enter chord changes in `chords` from beat zero. The pitch classes in `{"beat": 0, "tones": [0, 4, 7]}` represent C, E and G. Add `--side upper` to choose an upper harmony. Set `harmony_start_beat` to the entry beat. [Two-part score](assets/harmony.json) · [Three-part score](assets/three-part.json)
- Write `response_notes` as a separate score starting at the same time as the lead. Use rests before the answer. [Response score](assets/response.json)
- Set `send_beats` to beat ranges such as `[[start, end]]` to send only selected words to the delay. By default, the renderer detects phrase endings before score rests or from the WAV. Set `--amount` to adjust the level of the other voices or effects stem. [Delay score](assets/delay-throw.json) · [Plate score](assets/plate.json)

## Output files

`original.mp3` and `effect.mp3` are loudness-matched. Summing the aligned `lead-stem.wav` and `fx-stem.wav` yields `processed.wav`. Harmony and response modes also export separate voice stems. Find effect settings, generated parts, loudness and peak levels in `analysis.json`. [Design and verification](references/research.md)

**Voice credit · VOICEVOX:ずんだもん**
