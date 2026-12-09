# 샘플 모음

[프로젝트 홈](../README.ko.md) · [English home](../README.md)

[가창 조교](#가창-조교) · [보컬 믹싱](#보컬-믹싱) · [보컬 FX](#보컬-fx)

## 가창 조교

[가창 조교 사용 안내](../zundamon-vocal-tuning/README.md)

| 비교 | 바로 듣기 | 전체 자료 |
| --- | --- | --- |
| 15가지 분위기 · 기본 가창 → 조교 | [MP3](before-after.mp3) · [WAV](before-after.wav) | [구간표](before-after-chapters.json) |
| 공통 악보 · 같은 가사와 멜로디의 분위기별 차이 | [MP3](shared-comparison.mp3) · [WAV](shared-comparison.wav) | [구간표](shared-comparison-chapters.json) · [공통 Original](shared/original.mp3) |
| 강한 조교 · 기본 가창 → 기존 조교 → 강한 조교 | [Natural MP3](../humanized/natural-compare.mp3) · [Ballad MP3](../humanized/ballad-compare.mp3) | [강한 조교 샘플과 측정값](../humanized/README.md) |
| 제작 사례 기반 · 낭독 자음과 수동 피치 적용 | [6초 비교 MP3](../producer-study/renders/shared-excerpt.mp3) | [제작 사례와 가창 비교](../producer-study/README.md) |

### 분위기별 개별 음원

각 음원은 약 7초의 무반주 가창이다. 공통 악보 열에서는 같은 가사 `窓に咲いた　朝の色`와 같은 멜로디를 사용한다. 각 분위기 폴더에는 WAV, MIDI, 원본 및 엔진용 악보 JSON, 가창 쿼리, 음표별 측정값이 함께 있다.

| 분위기 | 창작 일본어 가사 | 가창 특징 | 조교 전후 MP3 | 공통 악보 |
| --- | --- | --- | --- | --- |
| Natural | 朝の窓　風がほどく | 하강하는 응답과 조용한 종지 | [Original](01-natural/original.mp3) · [Tuned](01-natural/tuned.mp3) | [Natural](shared/natural.mp3) |
| Kawaii | 桃の雲に　耳をつけた | 통통 튀는 어택과 밝은 응답 | [Original](02-kawaii/original.mp3) · [Tuned](02-kawaii/tuned.mp3) | [Kawaii](shared/kawaii.mp3) |
| Lazy | まだ靴下が　床で寝てる | 낮은 음역과 늦게 내려가는 모음 | [Original](03-lazy/original.mp3) · [Tuned](03-lazy/tuned.mp3) | [Lazy](shared/lazy.mp3) |
| Cozy | 湯気の輪に　夜をあずける | 완만한 곡선과 부드러운 종지 | [Original](04-cozy/original.mp3) · [Tuned](04-cozy/tuned.mp3) | [Cozy](shared/cozy.mp3) |
| Happy | 坂を越えたら　空が跳ねた | 상행 음계와 고음 악센트 | [Original](05-happy/original.mp3) · [Tuned](05-happy/tuned.mp3) | [Happy](shared/happy.mp3) |
| Energetic | 赤い靴で　坂を駆ける | 짧은 어택과 후반 상승 | [Original](06-energetic/original.mp3) · [Tuned](06-energetic/tuned.mp3) | [Energetic](shared/energetic.mp3) |
| Emotional | 胸の奥で　灯が消えない | 뒤쪽에서 커지는 모음 | [Original](07-emotional/original.mp3) · [Tuned](07-emotional/tuned.mp3) | [Emotional](shared/emotional.mp3) |
| Sad | 雨のあとに　鍵を置いた | 하강하는 선율과 가라앉는 끝음 | [Original](08-sad/original.mp3) · [Tuned](08-sad/tuned.mp3) | [Sad](shared/sad.mp3) |
| Ballad | 月の舟が　岸を離れる | 이어지는 모음과 긴 종지 | [Original](09-ballad/original.mp3) · [Tuned](09-ballad/tuned.mp3) | [Ballad](shared/ballad.mp3) |
| Dreamy | 星の底で　水が光る | 떠 있는 끝음과 넓은 음정 간격 | [Original](10-dreamy/original.mp3) · [Tuned](10-dreamy/tuned.mp3) | [Dreamy](shared/dreamy.mp3) |
| Dramatic | 影を越えて　鐘を鳴らせ | 낮은 시작과 후반 절정 | [Original](11-dramatic/original.mp3) · [Tuned](11-dramatic/tuned.mp3) | [Dramatic](shared/dramatic.mp3) |
| Playful | 猫の帽子が　空を飛んだ | 번갈아 솟고 내려앉는 모음 | [Original](12-playful/original.mp3) · [Tuned](12-playful/tuned.mp3) | [Playful](shared/playful.mp3) |
| Anime Pop | 青い地図に　明日を描く | 상승하는 후크와 긴 응답 | [Original](13-anime-pop/original.mp3) · [Tuned](13-anime-pop/tuned.mp3) | [Anime Pop](shared/anime-pop.mp3) |
| Denpa | ぴかぴか針が　くるくる回るよ | 빠르게 반복하는 짧은 음형 | [Original](14-denpa/original.mp3) · [Tuned](14-denpa/tuned.mp3) | [Denpa](shared/denpa.mp3) |
| Vocaloid | 銀の糸で　空を縫い直す | 안정된 중심 음정과 늦은 비브라토 | [Original](15-vocaloid/original.mp3) · [Tuned](15-vocaloid/tuned.mp3) | [Vocaloid](shared/vocaloid.mp3) |

[창작 악보 원본 JSON](../zundamon-vocal-tuning/assets/scores.json) · [측정 결과 JSON](verification.json) · [조교 연구 보고서](../docs/RESEARCH.ko.md)

## 보컬 믹싱

같은 보컬의 드라이, Clean, Bloom을 이어서 듣거나 발라드·Denpa의 자동 믹싱을 비교할 수 있다. [드라이 → Clean → Bloom MP3](../mixing-demos/dry-clean-bloom.mp3)

[비교 음원과 리드·리버브·딜레이 스템](../mixing-demos/README.md) · [보컬 믹싱 사용 안내](../zundamon-vocal-mixing/README.md)

## 보컬 FX

효과마다 다른 대사나 가창을 사용한 30쌍은 [효과별 원본·변조 MP3 비교표](../README.ko.md#변조특수효과-mp3)에서 들을 수 있다.

| 비교 | 바로 듣기 |
| --- | --- |
| 목소리 변조 · 원본과 하이톤, 로봇, 무전기 등 | [19초 비교 MP3](../vocal-fx-demos/quick-contrast.mp3) |
| 영상용 대사 · 무전기, 문 너머, 수중, 방송 등 | [37초 비교 MP3](../vocal-fx-demos/video-preview.mp3) |
| 재미용 가창 · 카툰 떨림, 통신 끊김, 음성 동결 등 | [26초 비교 MP3](../vocal-fx-demos/fun-preview.mp3) |

[개별 WAV·MP3 및 구간표](../vocal-fx-demos/README.md) · [효과별 활용 안내](../zundamon-vocal-effects/README.md)

**음성 크레딧 · VOICEVOX:ずんだもん** · [라이선스](../docs/LICENSES.md)
