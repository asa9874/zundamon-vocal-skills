# Zundamon dialogue and singing effects

[한국어](README.md) · [Project home](../README.md) · [Dialogue](#dialogue) · [Singing](#singing) · [Run the effects](#run-the-effects)

The dialogue tool offers 17 individual effects and a combination example. Chain effects or apply them to a selected passage.

## Dialogue

Choose an effect that fits the device, setting or character. For video, check the timing of the effect against the scene and listen for clear consonants. [Original and processed MP3s](../README.md#dialogue-fx) · [Codex skill](../zundamon-dialogue-effects/SKILL.md)

### Voice transformations

| Preset | Sound | Use it for | Controls |
| --- | --- | --- | --- |
| `anonymous-voice` · Anonymous interview voice | Lower pitch and resonance give the voice a broadcast voice-masking sound | An anonymous tipster or witness in a dramatized interview | `semitones`, `formant` |
| `helium` · Helium voice | High, thin resonance | A balloon gag or a character surprised by their own voice | `semitones` |
| `robot-voice` · Robot voice | A fixed-pitch synthetic tone follows the words | Robot dialogue and machine announcements | `root`, `bands` |

### Special effects

| Preset | Sound | Use it for | Controls |
| --- | --- | --- | --- |
| `radio` · Telephone or radio | Narrow, gritty midrange | Phone calls, old radio and playback from a recording | `low`, `high`, `drive` |
| `walkie` · Walkie-talkie | Transmission beeps and static frame the voice | Two-way radio and in-game voice chat | `static`, `tone_hz` |
| `pa-speaker` · PA speaker | Colored loudspeaker voice with distant reflections | Stations, school paging and stadiums | `echo_ms`, `distance` |
| `school-speaker` · School announcement speaker | Narrow, resonant mids with slight breakup on loud syllables | Announcements heard through an old classroom or corridor speaker | `drive` |
| `behind-door` · Behind a door | Reduced highs and softened consonants | Dialogue behind doors or walls and off-screen characters | `cutoff`, `leak` |
| `underwater` · Underwater | Muffled voice that brightens and darkens in waves | Submerged or dreamlike scenes | `cutoff`, `wobble` |
| `helmet` · Inside a helmet | Close voice with short, hollow reflections | Spacesuits, masks and helmets | `cavity_ms`, `strength` |
| `censor` · Censor beep or mute | Replaces a selected interval with a tone or silence | Censored dialogue or a comic interruption | `hz`, `kind=beep` or `kind=mute` |
| `bitcrush` · Bitcrush | Grainy, stepped sound like an old game console | Pixel games, memes and malfunctioning devices | `bits`, `rate` |
| `phone-dropouts` · Phone call dropouts | Short, irregular gaps interrupt syllables in a telephone-band voice | Poor reception or a live transmission from a phone | `hz`, `dropout_ms` |
| `auto-pan` · Auto-pan | Moves the voice across the stereo field | Movement across the screen or a search for a voice | `hz`, `depth` |
| `radio` + `bitcrush` + `ping-pong` | Gritty radio signal that echoes from side to side | Futuristic or fading transmissions | `drive`, `bits`, `beats`, `feedback` |
| `ping-pong` · Stereo delay | Repeats alternate between left and right in time | Rhythmic cuts or emphasis on a phrase ending | `beats`, `feedback`, `repeats` |
| `hall` · Large hall | Broad reverb trails after the line | Empty auditoriums or a voice filling a large space | `decay`, `predelay_ms` |
| `vinyl-stop` · Playback stop | The voice slows and drops in pitch before stopping | Freeze frames, failed momentum or a punchline cut | `stop_ms`, `end_speed` |

## Singing

[Singing effects guide](../zundamon-singing-effects/README.en.md) · [Original and processed singing MP3s](../README.md#singing-fx)

## Run the effects

In Codex, call `$zundamon-dialogue-effects` and provide the input WAV, desired effect and time range.

Run the examples from the repository root with Python 3.11 or later and FFmpeg. The anonymous voice and helium presets use the `rubberband` filter. MP3 comparisons require `libmp3lame`.

```powershell
python -m pip install -r zundamon-vocal-mixing/requirements.txt
python zundamon-vocal-effects/scripts/vocal_fx.py --list
python zundamon-vocal-effects/scripts/vocal_fx.py voice.wav --fx "walkie:static=.45" --out walkie-mix --compare
python zundamon-vocal-effects/scripts/vocal_fx.py voice.wav --region 2.3:3.1 --fx "censor:kind=beep,hz=1047" --out beep-demo
```

- Set the amount of each effect with `mix=0..1`. Use `mix=1` for `censor` to replace all speech in the interval.
- Render separate portions when a line needs different effects. Place each clip at its original time.
- Check `auto-pan` in stereo. Keep any leading silence and reverb tails in mind when aligning to picture.

[Dependencies, controls and outputs](references/effects.md) · [Research and verification](references/research.md) · [Shared-source comparisons and WAVs](../vocal-fx-demos/README.en.md)

**Voice credit · VOICEVOX:ずんだもん**
