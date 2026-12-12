# Zundamon vocal mixing study

[한국어](README.md) · [Methods and results in Korean](results.ko.md) · [Mixing skill](../../zundamon-vocal-mixing/README.en.md) · [Earlier demos](../README.en.md)

## Legacy automatic mix and planned mix

These excerpts share the vocal takes and backing tracks. Each comparison plays **legacy A → 0.45 s gap → planned B**. The full mixes are matched at about −18 LUFS.

| Musical situation | Legacy A | Planned B | Continuous comparison | Mix decisions |
| --- | --- | --- | --- | --- |
| J-ROCK 「火花の向こう」 | [MP3](j-rock/a-legacy.mp3) | [MP3](j-rock/b-planned.mp3) | [A → B](j-rock/compare.mp3) | Makes room around the riff, then opens the plate, parallel compression and stereo return at the last phrases. [Plan](plans/j-rock.json) · [Measurements](j-rock/analysis.json) |
| Dense Anime Pop 「空の境界線」 | [MP3](anime-pop/a-legacy.mp3) | [MP3](anime-pop/b-planned.mp3) | [A → B](anime-pop/compare.mp3) | A shared syncopated synth pattern competes with the lead. The mix carves 950–3350 Hz from the backing during vocals and opens a hall on high phrases. [Plan](plans/anime-pop.json) · [Measurements](anime-pop/analysis.json) |
| J-POP 「窓をあけて」 | [MP3](j-pop/a-legacy.mp3) | [MP3](j-pop/b-planned.mp3) | [A → B](j-pop/compare.mp3) | The center phrases grow wider, then the plate send falls before the final entrance. [Plan](plans/j-pop.json) · [Measurements](j-pop/analysis.json) |
| Denpa 「ぴかっと豆信号」 | [MP3](denpa/a-legacy.mp3) | [MP3](denpa/b-planned.mp3) | [A → B](denpa/compare.mp3) | Short room reflections sit under fast morae. Stereo slap appears in selected gaps. [Plan](plans/denpa.json) · [Measurements](denpa/analysis.json) |
| Ballad 「灯りを置いて」 | [MP3](ballad/a-legacy.mp3) | [MP3](ballad/b-planned.mp3) | [A → B](ballad/compare.mp3) | The first phrase stays close. Later sustained vowels feed a 2.45 s hall and quarter-note echoes. [Plan](plans/ballad.json) · [Measurements](ballad/analysis.json) |

## Isolated effects

Each track uses the same J-ROCK excerpt. The first take is the common dry mix. The width comparison uses a common plate in both takes.

| Effect | Listen | Cue |
| --- | --- | --- |
| Tone EQ | [Comparison MP3](isolated/tone-eq/compare.mp3) | Low cut, presence and air. [Settings and measurements](isolated/tone-eq/analysis.json) |
| De-essing | [Comparison MP3](isolated/de-ess/compare.mp3) | High-band reduction when consonant bursts cross the threshold. [Settings and measurements](isolated/de-ess/analysis.json) |
| Parallel compression | [Comparison MP3](isolated/parallel-compression/compare.mp3) | Blend a compressed copy into the lead to reshape density. [Settings and measurements](isolated/parallel-compression/analysis.json) |
| Band-limited saturation | [Comparison MP3](isolated/saturation/compare.mp3) | Blend soft clipping driven from 370–6500 Hz. [Settings and measurements](isolated/saturation/analysis.json) |
| Backing carve | [Comparison MP3](isolated/backing-carve/compare.mp3) | Use the lead as a key to reduce 300–1280 Hz in the backing. [Settings and measurements](isolated/backing-carve/analysis.json) |
| Ducked plate | [Comparison MP3](isolated/ducked-plate/compare.mp3) | The plate return falls under active words. [Settings and measurements](isolated/ducked-plate/analysis.json) |
| Delay throw | [Comparison MP3](isolated/delay-throw/compare.mp3) | Dotted-eighth echoes at phrase endings around 9.5 s and 14.5 s. [Settings and measurements](isolated/delay-throw/analysis.json) |
| Return width | [Comparison MP3](isolated/return-width/compare.mp3) | Common plate → same plate with more side above 320 Hz. [Settings and measurements](isolated/return-width/analysis.json) |

## Comparison by processing stage

[Dry → core chain → static full mix → automated full mix MP3](stages/compare.mp3) · [Measurements](stages/analysis.json)

The four J-ROCK takes start at 0:00, 0:17.11, 0:34.23 and 0:51.34. The static mix uses the full plan's base settings. The automated mix uses its time-varying lanes.

**Voice credit · VOICEVOX:ずんだもん**
