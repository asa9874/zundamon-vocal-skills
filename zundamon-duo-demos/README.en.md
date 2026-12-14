# Normal and Tsun Tsun duo recordings

[한국어](README.md) · [Project home](../README.md) · [Sample library](../samples/README.en.md)

Mame, the excitable host, uses Zundamon's Normal (`ノーマル`) voice. Tsun, the prickly co-host, uses Tsun Tsun (`ツンツン`). Each character keeps the same voice style in dialogue and song.

| Track | Listen | Format |
| --- | --- | --- |
| **The moon-viewing station's door mishap** · 月見放送局のドア騒動 | [Dialogue MP3 · 1:00](dialogue.mp3) | 14 Japanese lines and eight effects covering broadcast equipment, spaces and signal problems |
| **To the Moon** · 月までとどけ | [A cappella duet MP3 · 1:00](duet-acapella.mp3) | The two characters trade phrases and sing separate parts in the refrain |

## The moon-viewing station's door mishap

Mame starts a live snack broadcast while Tsun is locked out in the hallway. In trying to open the door, Mame activates the PA and tells the entire station about the mochi tasting at his desk.

| Time | Character | Japanese dialogue | Effect |
| ---: | --- | --- | --- |
| 0:00.1 | Mame | こちら、月見放送局。おやつ中継を始めるのだ！ | Radio |
| 0:04.7 | Tsun | 始める前に開けてよ。廊下に閉め出されたんだけど！ | Muffled voice behind a door |
| 0:08.6 | Mame | こちらマメ、聞こえる？ 合言葉は、みどりのもちなのだ。 | Walkie-talkie |
| 0:13.1 | Tsun | 合言葉を放送するな！ それに鍵なら、ぼくが持ってる。 | — |
| 0:17.5 | Mame | 待つのだ。ドアの横に、でっかいボタンがあるのだ。 | — |
| 0:21.5 | Tsun | やめろ！ そのボタンは、館内放送だ！ | — |
| 0:24.9 | Mame | 全館のみなさま、おもちの試食会は、ぼくの机で開催するのだ！ | PA speaker and short reflections |
| 0:30.4 | Tsun | 私物を放送するな！ ……って、鍵が滑った！ | — |
| 0:34.5 | Mame | 鍵が転がっていくのだ！ 右、左、そっちなのだ！ | Stereo panning |
| 0:39.0 | Tsun | 拾った！ マイクを返せ。ここからは、ぼくが仕切る。 | Slightly distorted school speaker |
| 0:43.4 | Mame | 携帯で中継してるけど、電波が悪いのだ。 | Phone call dropouts |
| 0:47.3 | Tsun | こちらツン。中継は……あれ？ おもちだけは、あるからな！ | Radio and playback stop |
| 0:52.7 | Mame | というわけで、いただきます、なのだ。 | — |
| 0:56.0 | Tsun | 食べながらしゃべるな！ ……でも、うまい。 | — |

## To the Moon

An original 24-bar Japanese a cappella song at 96 BPM. Mame sits slightly left and Tsun slightly right. At 0:30 the voices begin to answer one another late in each phrase. At 0:40 they sing the two parts of the refrain together. [Official VOICEVOX model list](https://github.com/VOICEVOX/voicevox_vvm#ソング)

| Cue | Lead | Japanese lyric |
| ---: | --- | --- |
| 0:00 | Mame | つきの よるに |
| 0:05 | Tsun | まだ ねむく ない |
| 0:10 | Mame | こえを あわせ |
| 0:15 | Tsun | おくれるなよ |
| 0:20 | Mame | ほしの あいず |
| 0:25 | Tsun | ちゃんと きいた |
| 0:30 | Mame | ひとつ ふたつ |
| 0:35 | Tsun | よるが ひらく |
| 0:40 | Mame | つきまで とどけ |
| 0:45 | Mame | ふたりの こえ |
| 0:50 | Tsun | あしたも うたおう |
| 0:55 | Mame | またね またね |

## Source files and rendering

[Dialogue script and effect settings](dialogue.json) · [Lyrics and score](duet.json) · [Render and loudness report](analysis.json)

Start VOICEVOX on its default port and run this command from the repository root. The renderer requires Python, NumPy, SciPy, FFmpeg and FFprobe.

```powershell
python zundamon-duo-demos/render.py --out rendered-duo
```

**Voice credit · VOICEVOX:ずんだもん**
