# Zundamon Vocal Skills

[한국어](README.ko.md) · [Sample library](samples/README.en.md) · [MIT License](LICENSE) · [Audio terms and credits](docs/LICENSES.md#english)

[Local MMD development environment](mmd-lab/README.md)

Make Japanese dialogue and songs with local VOICEVOX. The project includes songwriting, sampled-instrument arrangement, vocal performance, mixing and effects.

Development has concluded. This final repository combines the original tools and demos with the later J-POP arrangement skill and production references. [Production references](research/phase-1/README.md) · [Project archive and experiments](docs/V1-ARCHIVE.md)

[Songwriting study](songwriting-demos/README.en.md) · [Vocal performance comparisons](#vocal-performance-comparisons) · [Duo MP3s](#normal-and-tsun-tsun-duo-mp3s) · [Dialogue and singing FX](#voice-transformation-and-effects-mp3s) · [Guides](#guides)

## Original songwriting

Compose original melodies and arrangements and write Japanese lyrics, then align the parts for VOICEVOX from a shared Song Project. The composition, lyrics and integrated comparisons use approximately 90-second songs from seven genres. [A/B songs, scores and stems](songwriting-demos/README.en.md)

## Vocal performance comparisons

The vocal performance skill lets an agent direct consonant and vowel timing, releases, phrase breaks, accents and groove from a score and its musical context. Hear the same seven original songs with and without the skill, dry and with identical backing. [28 A/B MP3s, MIDI and feature comparisons](performance-demos/README.en.md) · [Verification](performance-demos/results.md)

## Normal and Tsun Tsun duo MP3s

Mame (ノーマル) and Tsun (ツンツン) are two characters played by separate official Zundamon styles. Both recordings run for one minute.

| Track | Listen | Format |
| --- | --- | --- |
| The moon-viewing station's door mishap | [Dialogue MP3](zundamon-duo-demos/dialogue.mp3) | Radio, muffled door, walkie-talkie, PA and other effects follow the action. |
| To the Moon | [A cappella duet MP3](zundamon-duo-demos/duet-acapella.mp3) | Alternating lines lead to a two-part refrain. |

[Script, song and cue times](zundamon-duo-demos/README.en.md)

## Voice transformation and effects MP3s

Compare 18 dialogue pairs and 5 singing pairs. Each row uses the same VOICEVOX performance for its original and processed recordings, with playback loudness matched.

### Dialogue FX

| Type | Effect | Dialogue or lyrics | Original | Processed | What to listen for |
| --- | --- | --- | --- | --- | --- |
| Voice transformation | Voice mosaic for anonymous interviews | 「匿名でお願いします。あの日、裏口の明かりがついていたんです。」 | [Original MP3](vocal-fx-demos/scenes/anonymous-voice/original.mp3) | [Effect MP3](vocal-fx-demos/scenes/anonymous-voice/effect.mp3) | A lowered voice for a dramatized anonymous interview or tip-off. |
| Voice transformation | Helium voice | 「あれっ、ぼくの声、こんなに高かったっけ？ もう一回しゃべるのだ！」 | [Original MP3](vocal-fx-demos/scenes/helium/original.mp3) | [Effect MP3](vocal-fx-demos/scenes/helium/effect.mp3) | A high, thin resonance for a helium balloon gag. |
| Voice transformation | Robot voice | 「ビー。ずんだロボ、起動完了。枝豆を三粒、補給してください。」 | [Original MP3](vocal-fx-demos/scenes/robot-voice/original.mp3) | [Effect MP3](vocal-fx-demos/scenes/robot-voice/effect.mp3) | A fixed-pitch synthetic voice for robot dialogue and machine responses. |
| Special effect | Telephone / radio | 「もしもし、こちら古い受信機。聞こえたら、ダイヤルはそのままなのだ。」 | [Original MP3](vocal-fx-demos/scenes/radio/original.mp3) | [Effect MP3](vocal-fx-demos/scenes/radio/effect.mp3) | A narrow, gritty midrange remains after the lows and highs roll off. |
| Special effect | Walkie-talkie | 「こちら枝豆一号。入口に着いたのだ。異常なし、どうぞ。」 | [Original MP3](vocal-fx-demos/scenes/walkie/original.mp3) | [Effect MP3](vocal-fx-demos/scenes/walkie/effect.mp3) | Short transmission beeps and static frame the voice. |
| Special effect | PA speaker | 「ご案内します。三番線に、ずんだ行きの急行列車がまいります。」 | [Original MP3](vocal-fx-demos/scenes/pa-speaker/original.mp3) | [Effect MP3](vocal-fx-demos/scenes/pa-speaker/effect.mp3) | A colored loudspeaker voice is followed by distant reflections. |
| Special effect | School announcement speaker | 「校内放送です。落とし物の水筒を、職員室まで取りに来てください。」 | [Original MP3](vocal-fx-demos/scenes/school-speaker/original.mp3) | [Effect MP3](vocal-fx-demos/scenes/school-speaker/effect.mp3) | Narrow, slightly distorted mids for an announcement through a cheap classroom speaker. |
| Special effect | Behind a door | 「おーい、ドアの向こうだよ！ 鍵をそっちに置いたのだ！」 | [Original MP3](vocal-fx-demos/scenes/behind-door/original.mp3) | [Effect MP3](vocal-fx-demos/scenes/behind-door/effect.mp3) | Reduced highs and consonants make the voice sound muffled by a door. |
| Special effect | Underwater | 「ぶくぶく。海の底で、光る枝豆を見つけたのだ。」 | [Original MP3](vocal-fx-demos/scenes/underwater/original.mp3) | [Effect MP3](vocal-fx-demos/scenes/underwater/effect.mp3) | The muffled voice brightens and darkens in waves. |
| Special effect | Inside a helmet | 「宇宙服、密閉よし。酸素よし。これより船の外に出るのだ。」 | [Original MP3](vocal-fx-demos/scenes/helmet/original.mp3) | [Effect MP3](vocal-fx-demos/scenes/helmet/effect.mp3) | Short, hollow reflections surround a close voice. |
| Special effect | Censor beep | 「秘密の合言葉は……まめパンチ。って、言っちゃったのだ！」 | [Original MP3](vocal-fx-demos/scenes/censor/original.mp3) | [Effect MP3](vocal-fx-demos/scenes/censor/effect.mp3) | A beep replaces just the fictional passphrase 「まめパンチ」. |
| Special effect | Bitcrush | 「ピコッ！ ずんだクエスト、ステージクリア！ コインを拾うのだ！」 | [Original MP3](vocal-fx-demos/scenes/bitcrush/original.mp3) | [Effect MP3](vocal-fx-demos/scenes/bitcrush/effect.mp3) | The voice takes on a grainy, stepped sound like an old game console. |
| Special effect | Phone call dropouts | 「もしもし？ 聞こえる？ 電波が悪いから、あとでかけ直すのだ。」 | [Original MP3](vocal-fx-demos/scenes/phone-dropouts/original.mp3) | [Effect MP3](vocal-fx-demos/scenes/phone-dropouts/effect.mp3) | Brief silences cut into syllables when phone reception breaks up. |
| Special effect | Auto-pan | 「右へ、左へ！ ぼくはどこだ？ こっちなのだー！」 | [Original MP3](vocal-fx-demos/scenes/auto-pan/original.mp3) | [Effect MP3](vocal-fx-demos/scenes/auto-pan/effect.mp3) | On headphones, the voice swings from side to side. |
| Special effect | Radio + bitcrush + delay | 「未来のぼくから、最後の通信。ずんだの種を、忘れないで。」 | [Original MP3](vocal-fx-demos/scenes/radio-echo/original.mp3) | [Effect MP3](vocal-fx-demos/scenes/radio-echo/effect.mp3) | Gritty radio chatter echoes across the stereo field. |
| Special effect | Ping-pong delay | 「こっち！ ……そっち！ ……ほら、声を追いかけるのだ！」 | [Original MP3](vocal-fx-demos/scenes/ping-pong/original.mp3) | [Effect MP3](vocal-fx-demos/scenes/ping-pong/effect.mp3) | Repeats bounce between the left and right channels. |
| Special effect | Large hall | 「この大聖堂に、ずんだの祝福を！ ああ……」 | [Original MP3](vocal-fx-demos/scenes/hall/original.mp3) | [Effect MP3](vocal-fx-demos/scenes/hall/effect.mp3) | A long, wide stereo tail hangs after the voice ends. |
| Special effect | Playback stop | 「それじゃ最後のナンバー、ずんだダンスをどうぞー！」 | [Original MP3](vocal-fx-demos/scenes/vinyl-stop/original.mp3) | [Effect MP3](vocal-fx-demos/scenes/vinyl-stop/effect.mp3) | The final phrase slows and falls in pitch before stopping. |

### Singing FX

| Type | Effect | Lyrics | Original | Processed | What to listen for |
| --- | --- | --- | --- | --- | --- |
| Vocal harmony | Two-part harmony | 「あさの ひかり きみへ とどく ほら あさ」 | [Original MP3](vocal-fx-demos/singing/harmony/original.mp3) | [Effect MP3](vocal-fx-demos/singing/harmony/effect.mp3) | A separately sung lower voice follows the chords. |
| Vocal harmony | Three-part entry | 「ひとりの こえが みんなの うたに」 | [Original MP3](vocal-fx-demos/singing/three-part/original.mp3) | [Effect MP3](vocal-fx-demos/singing/three-part/effect.mp3) | Upper and lower voices enter on opposite sides after the opening line. |
| Vocal arrangement | Call and response | 「ねえ きこえる？」 → 「きこえるよ」 | [Original MP3](vocal-fx-demos/singing/response/original.mp3) | [Effect MP3](vocal-fx-demos/singing/response/effect.mp3) | A new lyric and melody answer in the gaps in the lead. |
| Space and rhythm | Phrase-end delay throw | 「よるを こえて、きみに とどけ」 | [Original MP3](vocal-fx-demos/singing/delay-throw/original.mp3) | [Effect MP3](vocal-fx-demos/singing/delay-throw/effect.mp3) | Only the ends of the phrases repeat at dotted-eighth intervals. |
| Space and rhythm | Vocal plate | 「ゆきの あした、ひかりが さす」 | [Original MP3](vocal-fx-demos/singing/plate/original.mp3) | [Effect MP3](vocal-fx-demos/singing/plate/effect.mp3) | A diffuse stereo tail opens behind the sustained notes. |

[Dialogue recipes and verification](vocal-fx-demos/README.en.md#dialogue) · [Singing design and measurements](zundamon-singing-effects/references/research.md)

## Guides

| Task | Input | Guide |
| --- | --- | --- |
| Composition | Brief, existing lyrics or score | [Composition skill](zundamon-composition/SKILL.md) · [Song Project and MIDI](zundamon-composition/references/song-project.md) |
| J-POP arrangement | Melody, chords and a vocal or Song Project | [Arrangement skill](zundamon-arrangement/SKILL.md) · [Instrument parts](zundamon-arrangement/references/instrument-parts.md) |
| Sampled instruments and VST3 accompaniment | Song Project or MIDI | [Rendering guide](virtual-instruments/README.en.md) · [Instrument and J-POP demos](virtual-instruments/demos/README.md) |
| Japanese lyric writing | Brief or melody | [Lyric writing skill](zundamon-lyric-writing/SKILL.md) · [Text-setting and morae](zundamon-lyric-writing/references/text-setting.md) |
| Singing performance | Mora-aligned score and optional backing | [Vocal performance skill](zundamon-vocal-performance/SKILL.md) · [Performance plan and commands](zundamon-vocal-performance/references/parameters.md) |
| Vocal mixing | Vocal WAV, optional score, backing and supporting stems | [Get started with vocal mixing](zundamon-vocal-mixing/README.en.md) · [Legacy vs. planned mix MP3s](mixing-demos/research/README.en.md) |
| Dialogue FX | Dialogue WAV | [Dialogue effects and controls](zundamon-vocal-effects/README.en.md#dialogue) · [Dialogue FX skill](zundamon-dialogue-effects/SKILL.md) |
| Singing FX | Sung WAV, score and chords as needed | [Singing effects and controls](zundamon-singing-effects/README.en.md) · [Singing FX skill](zundamon-singing-effects/SKILL.md) |

## First run

1. Pick a task above and use the setup notes and example command in its guide.
2. To use the workflow from Codex, open the `SKILL.md` linked from that guide.
3. Compare the output WAVs or MP3. The sample library links to duo recordings, effects and mix stems. [Sample library](samples/README.en.md)

The guides link to their implementation and verification notes.

**Voice credit · VOICEVOX:ずんだもん**

The MIT License applies to the original software and technical documentation. Sample recordings, dialogue, lyrics, music, and third-party components have separate terms. [License scope and audio credits](docs/LICENSES.md#english)
