# 즌다몽 가창 비교

[English](README.en.md) · [프로젝트 홈](../README.ko.md) · [가창 연출 스킬](../zundamon-vocal-performance/SKILL.md) · [검증 결과](results.ko.md)

## 장르별 비교

A는 저장소의 기존 가창 방식, B는 새 가창 연출 스킬을 사용한다. 각 곡은 같은 가사·악보, 같은 즌다몽 노멀 음색과 동일한 반주를 쓴다. 각 그룹은 약 −20 LUFS로 맞췄다. MIDI에는 가사와 원래 리듬을 담아 가창과 분리해서 확인할 수 있다.

| 장르와 곡 | A 무반주 | B 무반주 | A 반주 포함 | B 반주 포함 | 멜로디와 자료 |
| --- | --- | --- | --- | --- | --- |
| J-POP · 窓をあけて | [MP3](genres/j-pop/a-dry.mp3) | [MP3](genres/j-pop/b-dry.mp3) | [MP3](genres/j-pop/a-backed.mp3) | [MP3](genres/j-pop/b-backed.mp3) | [MIDI](genres/j-pop/melody.mid) · [악보](genres/j-pop/score.json) · [측정](genres/j-pop/analysis.json) |
| Anime Pop · 空の境界線 | [MP3](genres/anime-pop/a-dry.mp3) | [MP3](genres/anime-pop/b-dry.mp3) | [MP3](genres/anime-pop/a-backed.mp3) | [MP3](genres/anime-pop/b-backed.mp3) | [MIDI](genres/anime-pop/melody.mid) · [악보](genres/anime-pop/score.json) · [측정](genres/anime-pop/analysis.json) |
| Denpa Song · ぴかっと豆信号 | [MP3](genres/denpa/a-dry.mp3) | [MP3](genres/denpa/b-dry.mp3) | [MP3](genres/denpa/a-backed.mp3) | [MP3](genres/denpa/b-backed.mp3) | [MIDI](genres/denpa/melody.mid) · [악보](genres/denpa/score.json) · [측정](genres/denpa/analysis.json) |
| Ballad · 灯りを置いて | [MP3](genres/ballad/a-dry.mp3) | [MP3](genres/ballad/b-dry.mp3) | [MP3](genres/ballad/a-backed.mp3) | [MP3](genres/ballad/b-backed.mp3) | [MIDI](genres/ballad/melody.mid) · [악보](genres/ballad/score.json) · [측정](genres/ballad/analysis.json) |
| J-ROCK · 火花の向こう | [MP3](genres/j-rock/a-dry.mp3) | [MP3](genres/j-rock/b-dry.mp3) | [MP3](genres/j-rock/a-backed.mp3) | [MP3](genres/j-rock/b-backed.mp3) | [MIDI](genres/j-rock/melody.mid) · [악보](genres/j-rock/score.json) · [측정](genres/j-rock/analysis.json) |
| Jazz · 雨上がりの角 | [MP3](genres/jazz/a-dry.mp3) | [MP3](genres/jazz/b-dry.mp3) | [MP3](genres/jazz/a-backed.mp3) | [MP3](genres/jazz/b-backed.mp3) | [MIDI](genres/jazz/melody.mid) · [악보](genres/jazz/score.json) · [측정](genres/jazz/analysis.json) |
| R&B · 夜のすきま | [MP3](genres/rnb/a-dry.mp3) | [MP3](genres/rnb/b-dry.mp3) | [MP3](genres/rnb/a-backed.mp3) | [MP3](genres/rnb/b-backed.mp3) | [MIDI](genres/rnb/melody.mid) · [악보](genres/rnb/score.json) · [측정](genres/rnb/analysis.json) |

## 기능별 비교

같은 J-POP 악보에 기능을 하나씩 적용하고 조합했다. 독립 조건과 조합을 하나의 청취 음량으로 맞췄다.

| 조건 | 무반주 | 반주 포함 | 적용 |
| --- | --- | --- | --- |
| 기본 가창 | [MP3](ablation/base-dry.mp3) | [MP3](ablation/base-backed.mp3) | 기본 VOICEVOX 쿼리 |
| 음소 타이밍 | [MP3](ablation/phonemes-dry.mp3) | [MP3](ablation/phonemes-backed.mp3) | 세 곳의 자음 시작을 조정하고 모음은 박에 유지 |
| 아티큘레이션 | [MP3](ablation/articulation-dry.mp3) | [MP3](ablation/articulation-backed.mp3) | 선택한 짧은 음의 모음을 일찍 닫음 |
| 프레이징 | [MP3](ablation/phrasing-dry.mp3) | [MP3](ablation/phrasing-backed.mp3) | 첫 구절과 세 번째 구절 뒤의 여백을 확장 |
| 강약 | [MP3](ablation/dynamics-dry.mp3) | [MP3](ablation/dynamics-backed.mp3) | 일부 모라에 강세를 넣고 두 구절의 음량을 곡선으로 조절 |
| 미세 타이밍 | [MP3](ablation/microtiming-dry.mp3) | [MP3](ablation/microtiming-backed.mp3) | 후렴 진입은 늦추고 마지막 구절은 앞당김 |
| 음소·아티큘레이션·프레이징 | [MP3](ablation/timing-and-phrasing-dry.mp3) | [MP3](ablation/timing-and-phrasing-backed.mp3) | 구절과 음절 경계 편집을 조합 |
| 타이밍·프레이징·강약 | [MP3](ablation/with-dynamics-dry.mp3) | [MP3](ablation/with-dynamics-backed.mp3) | 구절 편집에 강약을 더함 |
| 전체 조합 | [MP3](ablation/all-dry.mp3) | [MP3](ablation/all-backed.mp3) | 구절 편집과 강약, 미세 타이밍을 합침 |

[기능별 수치와 선택 근거](ablation/plans.json) · [음표별 검증](ablation/analysis.json) · [악보](ablation/score.json) · [MIDI](ablation/melody.mid)

각 곡에서 A와 B의 박자감, 프레이징, 일본어 명료도와 전반적인 자연스러움을 각각 비교할 수 있다. 정량 측정은 음원 길이, 음소 배열, 파형의 음정·음량과 구간의 변화를 확인한다. 청취 점수는 포함하지 않았다.

**음성 크레딧 · VOICEVOX:ずんだもん**
