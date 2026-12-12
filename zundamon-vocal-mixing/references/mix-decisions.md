# Mix decisions and operation

[Mixing guide](../README.md) · [Implementation and evidence](research.md)

## Plan a mix around the song

1. Listen for a specific conflict in the full mix. Compare the same words in solo and with backing. Check whether the issue follows individual morae, louder sections, a particular backing instrument, or a wet return. Use `analysis.json` to find candidate frequency bands and phrase boundaries. Confirm musical sections against the actual recording or score.
2. Correct first. If the tone requires it, use a conservative high-pass and a narrow or modest broad cut before compression. Try gentle gain riding for unstable syllables. A slower compressor attack can retain mora edges. A second parallel stage or the vocal bus can add density where the song asks for it.
3. Compare additive and subtractive options. If the lead is bright and still buried, try carving the competing backing band during active words. If the tone lacks air in solo, lift a high shelf and reassess sibilants and fatigue in the mix. If clipped consonants or changes in note articulation already exist in the dry file, revisit vocal-performance.
4. Design space relative to the next lyric. Start with a filtered, quiet send. Choose pre-delay from how much direct attack should be heard. Use a short room for fast text, space around long notes or section transitions for longer returns, and phrase-ending delay throws where the next line has space. For an intentionally tight final entrance, automate the send down before the entrance and monitor the existing tail under ducking.
5. For extra width, keep the direct lead centered. Pan and darken independently recorded layers as appropriate. Increase the side component of existing stereo layers or returns. If mono loses the hook or changes the vocal placement, return to the centered signal and reduce the layer or the widening.
6. Compare at matched integrated loudness. Audition dry, core, and automated versions against the same backing and the same lyric locations. Recheck sibilants after saturation or a shelf, check for pumping after adding a sidechain, and compare the first and last phrase at low playback volume.

Plan format and controls are in [Mix plans](mix-plan.md). Production references and the limits of what was measured are in [Implementation and evidence](research.md).

## Pick a legacy profile

| Request or material | Mode | What to listen for |
| --- | --- | --- |
| 엄청 깔끔한 음색, 선명한 리드 | `clean` | Low-mid buildup and harsh sibilants recede while syllable starts stay present. A short stereo return adds a little depth. |
| 가깝고 조용한 보컬 | `intimate` | Quiet details and attacks stay audible, with gentler level control and a smaller room. |
| 촘촘한 가사, 빠른 음표, 팝 훅 | `tight` | A short decay and a small eighth-note echo keep repeated notes distinct. Delays are sent at phrase ends with room for a repeat. |
| 울려 퍼지는 음성, 서정적인 롱톤 | `bloom` | A centered lead and audible stereo decay coexist. Pre-delay and ducking make space for consonants. Dotted-eighth echoes are sent at selected endings. |
| 악보에 맞춰 자동 선택 | `auto` | Uses score note length, density, tempo and gaps. Without a score it uses acoustic estimates. Read the selected mode in `analysis.json`. |

Choose `tight` when the next phrase or a busy instrumental leaves little room for decay. A sustained note followed by a pause can take a stronger return. Use `--space 0.6` to reduce reverb and delay, or `--space 0` for a processed center-only export. The default return scale is `1.0`.

## Inputs

| Input | What to supply |
| --- | --- |
| Vocal | An isolated vocal with its original leading silence. The renderer centers the input and converts it to 48 kHz. It accepts the 24 kHz WAV from VOICEVOX. |
| Score | Optional tuning score JSON with `tempo`, `leading_seconds`, `trailing_seconds` and `notes`. Each note has `midi` and `beats`. A rest uses `"midi": null`. An aligned score supplies note density and rest cues. The renderer reads cues from the waveform if the lengths differ substantially. |
| Backing | Optional mono or stereo instrumental aligned to the same start time. The renderer estimates overlap in the vocal presence band to set the relative level within a bounded range. Use `--lead-db` to adjust vocal prominence. |
| Tempo | `--bpm` overrides the score tempo. Supply the arrangement tempo for synchronized delay. Without either value, rhythmic delay uses 100 BPM and records the fallback. |

Run from the skill folder. Install the Python 3.11+ dependencies and put FFmpeg on PATH with `loudnorm` and a PCM WAV encoder. MP3 comparisons also require `libmp3lame`.

```powershell
python -m pip install -r requirements.txt
python scripts/mix_vocal.py vocal.wav --mode clean --out clean --compare
python scripts/mix_vocal.py vocal.wav --score score.json --backing instrumental.wav --mode bloom --out song --compare
```

## Outputs and checks

| File | Use |
| --- | --- |
| `dry-reference.wav` | Centered dry vocal at matched solo loudness. |
| `lead-clean.wav` | Gain riding, EQ, compression and de-essing with no send printed into it. |
| `reverb.wav`, `delay.wav` | Stereo wet-only returns. |
| `vocal-mixed.wav` | Sum of processed center, reverb and delay. |
| `song-mix.wav` | Lead, returns and instrumental when supplied. The companion dry song version uses the same backing level. |
| `compare.mp3` | Dry followed by mixed, separated by 0.4 seconds. With backing, both takes contain the instrumental. |
| `analysis.json` | Source of timing cues, profile, gain reduction, effects timing, vocal LUFS and true peak. |

All vocal stems are stereo 48 kHz/24-bit WAVs with a shared timeline and tail. Summing the processed lead and both returns at unity gain reconstructs the mixed vocal to PCM rounding. The solo comparison targets −20 LUFS and lowers both versions together when either needs more headroom.

For a fast song, listen across closely spaced consonants before increasing space. For a spacious song, listen to the decay over the next note in stereo and mono. If a vocal has an unwanted pitch or timing contour, make that edit at the synthesis or tuning stage. Re-render the mix from the revised dry vocal.
