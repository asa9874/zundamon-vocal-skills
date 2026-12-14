# Zundamon vocal effects demos

[한국어](README.md) · [Vocal effects samples](../samples/README.en.md#vocal-effects) · [Effects catalog](../zundamon-vocal-effects/README.en.md) · [Individual samples](#individual-samples)

## Dialogue

Each effect has its own VOICEVOX recording. [18 dialogue pairs](../README.md#dialogue-fx) · [Scripts and effect recipes](scene-recipes.json) · [Dialogue measurements](scenes/verification.json) · [Five singing pairs](../README.md#singing-fx)

Run this from the repository root with VOICEVOX Editor open. Install the Python dependencies from the [mixer's requirements](../zundamon-vocal-mixing/requirements.txt) and use FFmpeg with `rubberband` and `libmp3lame`.

```powershell
python zundamon-vocal-effects/scripts/render_scenes.py vocal-fx-demos/scene-recipes.json --out vocal-fx-demos/scenes
```

## Previews

These montages play the same source with different effects in succession.

| Track | Playback order | Cue times |
| --- | --- | --- |
| [Dialogue for video](video-preview.mp3) | Dry → walkie-talkie → PA → behind a door → underwater → inside a helmet → school speaker → censor beep | [JSON](video-preview-chapters.json) |
| [Comic dialogue](fun-preview.mp3) | Dry → phone dropouts → playback stop | [JSON](fun-preview-chapters.json) |
| [Voice transformations](quick-contrast.mp3) | Dry → anonymous interview voice → helium → robot → radio | [JSON](quick-contrast-chapters.json) |
| [All effects](all-effects.mp3) | Dry, 17 individual effects and one combination | [JSON](all-effects-chapters.json) |

The video preview uses the spoken line 「こちら、ずんだもん。聞こえるのだ？」 (“This is Zundamon. Can you hear me?”).

## Individual samples

Each effect is applied to the same vocal melody and lyric. The files include any reverb tails and are matched to about −19 LUFS. [Sample measurements](verification.json)

| Effect | Listen | What to listen for |
| --- | --- | --- |
| Dry reference | [MP3](dry.mp3) · [WAV](dry.wav) | The original singing take |
| Radio | [MP3](radio.mp3) · [WAV](radio.wav) | Narrow, gritty midrange |
| Bitcrush | [MP3](bitcrush.mp3) · [WAV](bitcrush.wav) | Grainy, stepped texture |
| Anonymous interview voice | [MP3](anonymous-voice.mp3) · [WAV](anonymous-voice.wav) | A lowered, broadcast-masked voice |
| Helium voice | [MP3](helium.mp3) · [WAV](helium.wav) | High sound with a thin resonance |
| Robot voice | [MP3](robot-voice.mp3) · [WAV](robot-voice.wav) | A fixed-pitch tone that follows the words |
| Ping-pong delay | [MP3](ping-pong.mp3) · [WAV](ping-pong.wav) | Repeats that alternate between left and right |
| Large hall | [MP3](hall.mp3) · [WAV](hall.wav) | A long stereo tail |
| Walkie-talkie | [MP3](walkie.mp3) · [WAV](walkie.wav) | Transmission beeps and static |
| PA speaker | [MP3](pa-speaker.mp3) · [WAV](pa-speaker.wav) | Loudspeaker coloration with distant reflections |
| Behind a door | [MP3](behind-door.mp3) · [WAV](behind-door.wav) | Softened consonants and reduced highs |
| Underwater | [MP3](underwater.mp3) · [WAV](underwater.wav) | Muffled tone that opens and closes in waves |
| Inside a helmet | [MP3](helmet.mp3) · [WAV](helmet.wav) | Short, hollow reflections |
| School announcement speaker | [MP3](school-speaker.mp3) · [WAV](school-speaker.wav) | Narrow mids and slight breakup on loud syllables |
| Censor beep | [MP3](censor.mp3) · [WAV](censor.wav) | A beep replacing a short interval |
| Phone call dropouts | [MP3](phone-dropouts.mp3) · [WAV](phone-dropouts.wav) | Brief interruptions in a telephone-band voice |
| Auto-pan | [MP3](auto-pan.mp3) · [WAV](auto-pan.wav) | The voice moves across the stereo field |
| Playback stop | [MP3](vinyl-stop.mp3) · [WAV](vinyl-stop.wav) | The final phrase slows and drops in pitch |
| Radio + bitcrush + delay | [MP3](radio-echo.mp3) · [WAV](radio-echo.wav) | A gritty radio sound echoing across the stereo field |

The verification checks loudness, peak levels, waveform differences and decoding. Listen on headphones to hear panning and use speakers to check what stays centered. [Research and verification methods](../zundamon-vocal-effects/references/research.md)

**Voice credit · VOICEVOX:ずんだもん**
