# Mix decisions and operation

## Pick a delivery

| Request or material | Mode | What to listen for |
| --- | --- | --- |
| 엄청 깔끔한 음색, 선명한 리드 | `clean` | Low-mid buildup and harsh sibilants recede while syllable starts stay present. A short stereo return adds a little depth. |
| 가깝고 조용한 보컬 | `intimate` | Quiet details and attacks stay audible, with gentler level control and a smaller room. |
| 촘촘한 가사, 빠른 음표, 팝 훅 | `tight` | A short decay and a small eighth-note echo keep repeated notes distinct. Delays are sent at phrase ends with room for a repeat. |
| 울려 퍼지는 음성, 서정적인 롱톤 | `bloom` | A centered lead and audible stereo decay coexist. Pre-delay and ducking make space for consonants. Dotted-eighth echoes are sent at selected endings. |
| 악보에 맞춰 자동 선택 | `auto` | Uses score note length, density, tempo and gaps. Without a score it uses acoustic estimates. Read the selected mode in `analysis.json`. |

A rising hook over a dense instrumental can still need the tight profile. A sustained note beside a real pause can take more wet gain. Use `--space 0.6` when tails crowd the entry and `--space 0` for a processed center-only export. The default is `1.0`. `--space` scales the returns, and does not change a note's pitch or timing.

## Inputs

- Python 3.11+ with `requirements.txt`. FFmpeg must be on PATH with `loudnorm` and the PCM WAV encoder. MP3 comparison also requires `libmp3lame`.
- Use an isolated vocal with its original leading silence. The renderer centers the incoming vocal and decodes it to 48 kHz. VOICEVOX's self-contained 24 kHz WAVs are accepted. Resampling keeps playback compatible while preserving the input's bandwidth.
- Optional score JSON accepts `tempo`, `leading_seconds`, `trailing_seconds` and `notes` containing `midi` and `beats`. A rest uses `"midi": null`. This is the vocal-tuning skill's native score format. Supply the aligned score for note density and rest cues. If score timing differs substantially from the audio length, cue positions come from the waveform.
- Optional backing is an aligned stereo or mono instrumental with the same time zero. With an instrumental, the renderer estimates masking in the vocal presence band and sets a bounded relative level. `--lead-db` adjusts relative vocal prominence. It writes a song mix and a dry-vocal song comparison alongside the vocal outputs.
- `--bpm` overrides the score tempo for effects. Without an explicit or score tempo, active rhythmic delay uses a declared 100 BPM fallback. Supply the arrangement tempo for tempo-synced delivery.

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

All vocal stems are stereo 48 kHz/24-bit WAVs and share a timeline and tail. Recombining the three processed stems at unity gain reconstructs the mixed vocal to PCM rounding. The default solo review target is −20 LUFS. A common lower target is used when either take needs headroom. It is a review level. Final delivery loudness depends on the project format.

For a fast song, listen across closely spaced consonants before increasing space. For a spacious song, listen to the decay over the next note in stereo and mono. If a vocal has an unwanted pitch or timing contour, make that edit at the synthesis or tuning stage. Re-render the mix from the revised dry vocal.
