# 즌다몬 보컬 믹싱 연구 데모

[English](README.en.md) · [검증 결과와 재현 방법](results.ko.md) · [믹싱 스킬](../../zundamon-vocal-mixing/README.md) · [이전 데모](../README.md)

## 기존 자동 믹스와 계획 믹스

같은 즌다몬 가창과 반주를 사용했다. 비교 MP3는 **기존 자동 믹스 A → 0.45초 → 새 계획 믹스 B** 순서다. A와 B는 전체 프로그램 기준 약 −18 LUFS로 맞췄다.

| 음악적 상황 | A 기존 | B 새 계획 | 연속 비교 | 적용 내용 |
| --- | --- | --- | --- | --- |
| J-ROCK 「火花の向こう」 | [MP3](j-rock/a-legacy.mp3) | [MP3](j-rock/b-planned.mp3) | [A → B](j-rock/compare.mp3) | 리프와 겹치는 저중역을 줄이고, 마지막 두 프레이즈에서 플레이트·병렬 압축·스테레오 폭을 확장했다. [계획](plans/j-rock.json) · [측정](j-rock/analysis.json) |
| 전자음이 촘촘한 Anime Pop 「空の境界線」 | [MP3](anime-pop/a-legacy.mp3) | [MP3](anime-pop/b-planned.mp3) | [A → B](anime-pop/compare.mp3) | 공통 반주에 싱코페이션 신스 코드를 더했다. 보컬이 활성일 때 신스와 겹치는 950–3350 Hz를 줄이고, 높은 프레이즈에서 홀을 키웠다. [계획](plans/anime-pop.json) · [측정](anime-pop/analysis.json) |
| J-POP 「窓をあけて」 | [MP3](j-pop/a-legacy.mp3) | [MP3](j-pop/b-planned.mp3) | [A → B](j-pop/compare.mp3) | 중간 프레이즈를 넓게 보내고, 마지막 프레이즈 시작 전 플레이트 센드를 낮춰 보컬이 가까워지도록 설계했다. [계획](plans/j-pop.json) · [측정](j-pop/analysis.json) |
| Denpa 「ぴかっと豆信号」 | [MP3](denpa/a-legacy.mp3) | [MP3](denpa/b-planned.mp3) | [A → B](denpa/compare.mp3) | 빠른 모라 아래에 짧은 룸만 남기고, 가사가 쉬는 지점에 스테레오 슬랩을 배치했다. [계획](plans/denpa.json) · [측정](denpa/analysis.json) |
| Ballad 「灯りを置いて」 | [MP3](ballad/a-legacy.mp3) | [MP3](ballad/b-planned.mp3) | [A → B](ballad/compare.mp3) | 첫 구절은 가까이 두고, 긴 모음 뒤에는 2.45초 홀과 4분음표 딜레이를 남겼다. [계획](plans/ballad.json) · [측정](ballad/analysis.json) |

## 효과별 비교

J-ROCK의 같은 가창·반주를 사용했다. 각 MP3의 앞부분은 공통 드라이 믹스다. 리버브 폭 행은 양쪽 모두 같은 플레이트를 사용했다.

| 효과 | 들어보기 | 확인할 부분 |
| --- | --- | --- |
| 톤 EQ | [비교 MP3](isolated/tone-eq/compare.mp3) | 저역 정리, 프레즌스와 에어 · [설정과 측정](isolated/tone-eq/analysis.json) |
| 디에서 | [비교 MP3](isolated/de-ess/compare.mp3) | 강한 자음에서만 5.1–9.2 kHz 감쇄 · [설정과 측정](isolated/de-ess/analysis.json) |
| 병렬 압축 | [비교 MP3](isolated/parallel-compression/compare.mp3) | 눌린 보컬을 섞어 작은 모음과 큰 피크의 대비를 바꿈 · [설정과 측정](isolated/parallel-compression/analysis.json) |
| 대역 제한 새추레이션 | [비교 MP3](isolated/saturation/compare.mp3) | 370–6500 Hz가 구동하는 소프트 클리핑을 병렬로 섞음 · [설정과 측정](isolated/saturation/analysis.json) |
| 반주 동적 EQ | [비교 MP3](isolated/backing-carve/compare.mp3) | 보컬의 저중역을 키로 반주의 300–1280 Hz 감쇄 · [설정과 측정](isolated/backing-carve/analysis.json) |
| 덕킹 플레이트 | [비교 MP3](isolated/ducked-plate/compare.mp3) | 활성 가사 아래에서 줄어드는 플레이트 잔향 · [설정과 측정](isolated/ducked-plate/analysis.json) |
| 딜레이 스로 | [비교 MP3](isolated/delay-throw/compare.mp3) | 9.5초와 14.5초 전후 프레이즈 끝의 점8분음표 반복 · [설정과 측정](isolated/delay-throw/analysis.json) |
| 리버브 폭 | [비교 MP3](isolated/return-width/compare.mp3) | 공통 플레이트 → 같은 플레이트의 320 Hz 위 사이드 폭 확장 · [설정과 측정](isolated/return-width/analysis.json) |

## 처리 단계 비교

[드라이 → 기본 체인 → 고정 믹스 → 자동화 믹스 MP3](stages/compare.mp3) · [측정](stages/analysis.json)

| 재생 지점 | 처리 |
| --- | --- |
| 0:00 | 드라이 보컬과 반주 |
| 0:17.11 | 기본 EQ·라이딩·압축·디에서 |
| 0:34.23 | 전체 처리 체인을 기본값으로 고정 |
| 0:51.34 | 같은 체인에 구간별 자동화 적용 |

자동화 구간에서는 첫 프레이즈와 마지막 두 프레이즈의 거리 차이를 들어볼 수 있다. 기존·신규 비교와 효과 비교에 대한 청취 평가 절차는 [한국어 실험 보고서](results.ko.md)에 있다.

**음성 크레딧 · VOICEVOX:ずんだもん**
