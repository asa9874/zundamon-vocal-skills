# Zundamon Vocal Tuning

[한국어](README.ko.md)

A Codex Agent Skill for tuning dry Japanese singing with the installed VOICEVOX Zundamon voice. It uses a monophonic melody and mora-aligned lyrics to choose pitch and dynamics gestures. The source score, lyrics, engine queries and note-level waveform measurements are preserved.

**Voice credit · VOICEVOX:ずんだもん**

## Listen

- **29 Zundamon vocal effects** · [Effect catalog and use cases](zundamon-vocal-effects/README.md) · [Dialogue effects](vocal-fx-demos/video-preview.mp3) · [Playful singing effects](vocal-fx-demos/fun-preview.mp3)

- **Stronger human phrasing** · Hear Original, Tuned and Human in sequence. [Natural](humanized/natural-compare.mp3) · [Ballad](humanized/ballad-compare.mp3) · [Full comparison](humanized/README.md)

- **15 mood pairs** · [MP3 compilation](samples/before-after.mp3) · [WAV](samples/before-after.wav) · [Chapter times](samples/before-after-chapters.json)
- **Shared score** · [MP3 compilation](samples/shared-comparison.mp3) · [WAV](samples/shared-comparison.wav) · [Chapter times](samples/shared-comparison-chapters.json) · [Shared Original](samples/shared/original.mp3)

Each clip is about 7 seconds and contains only the synthesized Zundamon vocal. The shared score uses the lyric 窓に咲いた　朝の色 and an identical melody for all 15 profiles.

| Mood | Original Japanese lyric | Performance | MP3 pair | Shared score |
| --- | --- | --- | --- | --- |
| Natural | 朝の窓　風がほどく | Sprung pickup, descending answer and quiet cadence | [Original](samples/01-natural/original.mp3) · [Tuned](samples/01-natural/tuned.mp3) | [Natural](samples/shared/natural.mp3) |
| Kawaii | 桃の雲に　耳をつけた | Bouncy repeated notes and bright upward reply | [Original](samples/02-kawaii/original.mp3) · [Tuned](samples/02-kawaii/tuned.mp3) | [Kawaii](samples/shared/kawaii.mp3) |
| Lazy | まだ靴下が　床で寝てる | Low register, drooping steps and staggered entrances | [Original](samples/03-lazy/original.mp3) · [Tuned](samples/03-lazy/tuned.mp3) | [Lazy](samples/shared/lazy.mp3) |
| Cozy | 湯気の輪に　夜をあずける | Connected line with a gentle middle crest | [Original](samples/04-cozy/original.mp3) · [Tuned](samples/04-cozy/tuned.mp3) | [Cozy](samples/shared/cozy.mp3) |
| Happy | 坂を越えたら　空が跳ねた | Rising sequence with a bright second peak | [Original](samples/05-happy/original.mp3) · [Tuned](samples/05-happy/tuned.mp3) | [Happy](samples/shared/happy.mp3) |
| Energetic | 赤い靴で　坂を駆ける | Repeated attacks and a late upward surge | [Original](samples/06-energetic/original.mp3) · [Tuned](samples/06-energetic/tuned.mp3) | [Energetic](samples/shared/energetic.mp3) |
| Emotional | 胸の奥で　灯が消えない | Delayed peak and sustained answer | [Original](samples/07-emotional/original.mp3) · [Tuned](samples/07-emotional/tuned.mp3) | [Emotional](samples/shared/emotional.mp3) |
| Sad | 雨のあとに　鍵を置いた | Falling phrases with a brief semitone tension | [Original](samples/08-sad/original.mp3) · [Tuned](samples/08-sad/tuned.mp3) | [Sad](samples/shared/sad.mp3) |
| Ballad | 月の舟が　岸を離れる | Wide legato arc with a held closing vowel | [Original](samples/09-ballad/original.mp3) · [Tuned](samples/09-ballad/tuned.mp3) | [Ballad](samples/shared/ballad.mp3) |
| Dreamy | 星の底で　水が光る | Suspended intervals and floating tail | [Original](samples/10-dreamy/original.mp3) · [Tuned](samples/10-dreamy/tuned.mp3) | [Dreamy](samples/shared/dreamy.mp3) |
| Dramatic | 影を越えて　鐘を鳴らせ | Low opening against a high accented climax | [Original](samples/11-dramatic/original.mp3) · [Tuned](samples/11-dramatic/tuned.mp3) | [Dramatic](samples/shared/dramatic.mp3) |
| Playful | 猫の帽子が　空を飛んだ | Wide ricochets and a comic downward turn | [Original](samples/12-playful/original.mp3) · [Tuned](samples/12-playful/tuned.mp3) | [Playful](samples/shared/playful.mp3) |
| Anime Pop | 青い地図に　明日を描く | Pickup and syllabic rise into a sustained hook | [Original](samples/13-anime-pop/original.mp3) · [Tuned](samples/13-anime-pop/tuned.mp3) | [Anime Pop](samples/shared/anime-pop.mp3) |
| Denpa | ぴかぴか針が　くるくる回るよ | Fast repeated cells, short accents and a long punchline | [Original](samples/14-denpa/original.mp3) · [Tuned](samples/14-denpa/tuned.mp3) | [Denpa](samples/shared/denpa.mp3) |
| Vocaloid | 銀の糸で　空を縫い直す | Even subdivisions and deliberate pitch locks | [Original](samples/15-vocaloid/original.mp3) · [Tuned](samples/15-vocaloid/tuned.mp3) | [Vocaloid](samples/shared/vocaloid.mp3) |

Each sample directory also holds the WAV files, Standard MIDI, editable and engine-ready scores, frame queries and acoustic measurements. [Authoring scores](zundamon-vocal-tuning/assets/scores.json) · [Objective verification](samples/verification.json)

## Install and render

1. Use the installed VOICEVOX Editor with its Engine active. The default loopback URL is `http://127.0.0.1:50021`. Use `--engine` to specify another port.
2. Install the Python dependencies. MP3 export requires FFmpeg with `libmp3lame` on PATH.
3. For Codex discovery, put the `zundamon-vocal-tuning` folder in your user skills directory. Keep the scripts, references and assets with the entry point. [SKILL.md](zundamon-vocal-tuning/SKILL.md)

```powershell
python -m pip install -r requirements.txt
python zundamon-vocal-tuning/scripts/render.py --out demo-vocal --profile "Anime Pop" --mp3 render samples/shared/score.json
python zundamon-vocal-tuning/scripts/render.py --out samples batch
python zundamon-vocal-tuning/scripts/verify.py samples
python -m unittest discover -s tests -v
```

To run an installed engine with the editor closed, add `--engine-exe "C:\path\to\VOICEVOX\vv-engine\run.exe" --engine http://127.0.0.1:50132`. The renderer stops the instance it starts. It caches completed queries and audio in the sibling `.voicevox-cache` directory. Use a new output parent to make a fresh render.

Example Codex request · “Use $zundamon-vocal-tuning on my 118 BPM melody and kana reading. Start warm and let the final phrase fade softly. Give me a dry, level-matched Original/Tuned pair and keep the original MIDI.”

## Technique and evidence

| Component | Implementation and results |
| --- | --- |
| Engine | Discovers the local engine's frame rate, styles and singing endpoints. Verified with Engine 0.26.2, 93.75 fps and 24 kHz mono Zundamon Normal Humming. |
| Phrasing | Selects attack, transition and release shapes using beat, interval, length, phrase position and linked vowel. Eligible long vowels can take delayed vibrato. Consonants, rests, phoneme lengths and user-protected notes keep their guide data. |
| Audio | 46 WAV clips at 6.997 s with zero clipped samples. Active RMS matched to the report's 0.001 dB precision. Both compilations and 46 individual MP3s decoded successfully. |
| Pitch | The median of the 15 clips' absolute center-error medians was 8.09 cents for Original and 9.23 cents for Tuned. Six moods showed lower error. All 15 profiles produced distinct F0 controls on the shared score. |
| Scope | Direct input uses monophonic note-and-kana JSON. The renderer preserves source pitch and phoneme durations. Intelligibility, Zundamon voice similarity, musical feel and preference still need listening evaluation. |

For arrangement and MV workflows, use the lead rest to align the dry WAV with its source. The note grid and phoneme timings can supply lyric animation cues. [Score format](zundamon-vocal-tuning/references/score.md) · [Performance profiles](zundamon-vocal-tuning/references/profiles.md)

The separate report covers source review, Japanese production practice, singing research, the range probe, tuning revisions, and final measurements. [Research report (Korean)](docs/RESEARCH.ko.md) · [Licenses and credits](docs/LICENSES.md)
