# Effect selection and controls

[FX guide and catalog](../README.md) · [Research and verification](research.md)

## Choose the sound

Use the [dialogue catalog](../README.md#일반-대화) for use cases and parameter names. Each stage accepts `mix=0..1` and blends against its own input. Musical harmony, vocal responses and song effects use the [singing skill](../../zundamon-singing-effects/README.md).

- Time parameter names ending in `_ms` are milliseconds. `hold` and `decay` are seconds. A `beats` value of .75 is a dotted eighth, and .25 is one sixteenth. Tempo-based entries should line up with the intended grid.
- `semitones` controls pitch. `anonymous-voice` can use `formant=preserved` to retain more source resonance, while `helium` raises both pitch and resonance. `robot-voice:root` is a fixed MIDI note.
- For dialogue masking, select the whole syllable plus any breath or transition that should be hidden. Use `censor:kind=beep,mix=1` or `censor:kind=mute,mix=1`. Full mix replaces the selected speech waveform and fades the audio just outside its boundary. Replay the finished clip with any other audio tracks when verifying a production edit.
- When editing to picture, keep the source start offset from `analysis.json` with the WAV. Echoes can extend past the selected input.

## Run the renderer

Run from the repository root. Use a local Python 3.11+ environment with the mixer's NumPy and SciPy dependencies and FFmpeg on PATH. The anonymous interview and helium presets require the `rubberband` filter. MP3 export requires `libmp3lame`.

```powershell
python zundamon-vocal-effects/scripts/vocal_fx.py --list
python zundamon-vocal-effects/scripts/vocal_fx.py dialogue.wav --fx "anonymous-voice:semitones=-8" --out interview --compare
python zundamon-vocal-effects/scripts/vocal_fx.py dialogue.wav --fx "robot-voice:root=48,mix=.94" --fx "hall:mix=.26" --out robot --compare
python zundamon-vocal-effects/scripts/vocal_fx.py dialogue.wav --region 3.4:5.1 --fx "phone-dropouts:hz=2.7,dropout_ms=115" --out dropped-call --compare
python zundamon-vocal-effects/scripts/vocal_fx.py dialogue.wav --region 2.3:3.1 --fx "censor:kind=beep" --out bleep
```

## Timeline and outputs

- Effects run left to right in the order requested. A score supplies tempo unless `--bpm` takes precedence. With neither, timed effects use 120 BPM and the report records that fallback.
- A region applies the chain to that feed only. Delay can extend past the region. Outside the effect tails and the short boundary fades of a full replacement, the original waveform is preserved before overall gain.
- `effect.wav` and `dry-reference.wav` use a shared timeline at 48 kHz, 24-bit stereo. `analysis.json` records source alignment, output length, effect settings, LUFS and true peak.
- `compare.mp3` plays dry and then processed. It uses constant gain and shared peak headroom so the effect doesn't win by loudness alone.
- The [demo guide](../../vocal-fx-demos/README.md) covers the tailored dialogue pairs and the shared-vocal montages.
