# 즌다몽 가창 조교 Skill

[English](README.md)

로컬 VOICEVOX의 즌다몽 허밍으로 일본어 노래를 합성하는 Codex Agent Skill이다. 단선율 악보와 모라 단위 가사를 받아 프레이즈마다 피치와 강약을 조교하고, 같은 조건의 기본 가창과 조교 가창을 출력한다. 편집 가능한 악보와 가사, 합성 쿼리, 음표별 파형 측정값을 함께 보존한다.

**음성 크레딧 · VOICEVOX:ずんだもん**

## 음원

- **즌다몽 보컬 FX 29종** · [효과별 느낌과 활용표](zundamon-vocal-effects/README.md) · [영상용 대사](vocal-fx-demos/video-preview.mp3) · [재미용 가창](vocal-fx-demos/fun-preview.mp3)

- **제작 사례 기반 조교** · 음절별 피치와 실제 낭독 자음을 적용한 두 구절. [비교와 조사 기록](producer-study/README.md)

- **강한 조교 비교** · 같은 악보를 기본 → 기존 조교 → 새 조교 순서로 청취. [Natural](humanized/natural-compare.mp3) · [Ballad](humanized/ballad-compare.mp3) · [전체 목록](humanized/README.md)

- **15가지 분위기 조교 전후 모음** · [MP3](samples/before-after.mp3) · [WAV](samples/before-after.wav) · [구간표](samples/before-after-chapters.json)
- **공통 가사·멜로디 비교 모음** · [MP3](samples/shared-comparison.mp3) · [WAV](samples/shared-comparison.wav) · [구간표](samples/shared-comparison-chapters.json) · [공통 Original](samples/shared/original.mp3)

각 샘플은 약 7초이며 즌다몽 가창만 들어 있다. 공통 악보 비교에서는 15가지 분위기 모두 같은 가사 `窓に咲いた　朝の色`와 같은 멜로디를 사용한다.

| 분위기 | 창작 일본어 가사 | 가창 특징 | MP3 전후 비교 | 공통 악보 |
| --- | --- | --- | --- | --- |
| Natural | 朝の窓　風がほどく | 하강하는 응답과 조용한 종지 | [Original](samples/01-natural/original.mp3) · [Tuned](samples/01-natural/tuned.mp3) | [Natural](samples/shared/natural.mp3) |
| Kawaii | 桃の雲に　耳をつけた | 통통 튀는 어택과 밝은 응답 | [Original](samples/02-kawaii/original.mp3) · [Tuned](samples/02-kawaii/tuned.mp3) | [Kawaii](samples/shared/kawaii.mp3) |
| Lazy | まだ靴下が　床で寝てる | 낮은 음역과 늦게 내려가는 모음 | [Original](samples/03-lazy/original.mp3) · [Tuned](samples/03-lazy/tuned.mp3) | [Lazy](samples/shared/lazy.mp3) |
| Cozy | 湯気の輪に　夜をあずける | 완만한 곡선과 부드러운 종지 | [Original](samples/04-cozy/original.mp3) · [Tuned](samples/04-cozy/tuned.mp3) | [Cozy](samples/shared/cozy.mp3) |
| Happy | 坂を越えたら　空が跳ねた | 상행 음계와 고음 악센트 | [Original](samples/05-happy/original.mp3) · [Tuned](samples/05-happy/tuned.mp3) | [Happy](samples/shared/happy.mp3) |
| Energetic | 赤い靴で　坂を駆ける | 짧은 어택과 후반 상승 | [Original](samples/06-energetic/original.mp3) · [Tuned](samples/06-energetic/tuned.mp3) | [Energetic](samples/shared/energetic.mp3) |
| Emotional | 胸の奥で　灯が消えない | 뒤쪽에서 커지는 모음 | [Original](samples/07-emotional/original.mp3) · [Tuned](samples/07-emotional/tuned.mp3) | [Emotional](samples/shared/emotional.mp3) |
| Sad | 雨のあとに　鍵を置いた | 하강하는 선율과 가라앉는 끝음 | [Original](samples/08-sad/original.mp3) · [Tuned](samples/08-sad/tuned.mp3) | [Sad](samples/shared/sad.mp3) |
| Ballad | 月の舟が　岸を離れる | 이어지는 모음과 긴 종지 | [Original](samples/09-ballad/original.mp3) · [Tuned](samples/09-ballad/tuned.mp3) | [Ballad](samples/shared/ballad.mp3) |
| Dreamy | 星の底で　水が光る | 떠 있는 끝음과 넓은 음정 간격 | [Original](samples/10-dreamy/original.mp3) · [Tuned](samples/10-dreamy/tuned.mp3) | [Dreamy](samples/shared/dreamy.mp3) |
| Dramatic | 影を越えて　鐘を鳴らせ | 낮은 시작과 후반 절정 | [Original](samples/11-dramatic/original.mp3) · [Tuned](samples/11-dramatic/tuned.mp3) | [Dramatic](samples/shared/dramatic.mp3) |
| Playful | 猫の帽子が　空を飛んだ | 번갈아 솟고 내려앉는 모음 | [Original](samples/12-playful/original.mp3) · [Tuned](samples/12-playful/tuned.mp3) | [Playful](samples/shared/playful.mp3) |
| Anime Pop | 青い地図に　明日を描く | 상승하는 후크와 긴 응답 | [Original](samples/13-anime-pop/original.mp3) · [Tuned](samples/13-anime-pop/tuned.mp3) | [Anime Pop](samples/shared/anime-pop.mp3) |
| Denpa | ぴかぴか針が　くるくる回るよ | 빠르게 반복하는 짧은 음형 | [Original](samples/14-denpa/original.mp3) · [Tuned](samples/14-denpa/tuned.mp3) | [Denpa](samples/shared/denpa.mp3) |
| Vocaloid | 銀の糸で　空を縫い直す | 안정된 중심 음정과 늦은 비브라토 | [Original](samples/15-vocaloid/original.mp3) · [Tuned](samples/15-vocaloid/tuned.mp3) | [Vocaloid](samples/shared/vocaloid.mp3) |

각 샘플 폴더에는 WAV, Standard MIDI, 입력 악보 JSON, 프레임 단위 엔진 악보, 가창 쿼리와 음표별 측정값이 있다. [창작 악보 원본](zundamon-vocal-tuning/assets/scores.json) · [전체 검증 결과](samples/verification.json)

## 설치 및 사용

1. 설치된 VOICEVOX Editor를 켠다. 기본 접속 주소는 `http://127.0.0.1:50021`이며 다른 포트는 `--engine`으로 지정한다.
2. Python 의존성을 설치한다. MP3가 필요하면 FFmpeg의 `libmp3lame` 지원 빌드를 PATH에 둔다.
3. Codex에서 Skill을 찾을 수 있도록 `zundamon-vocal-tuning` 폴더를 사용자 Skill 디렉터리에 둔다. 진입점 옆에 스크립트, 참고 문서, 예제 악보를 같이 둔다. [SKILL.md](zundamon-vocal-tuning/SKILL.md)

```powershell
python -m pip install -r requirements.txt
python zundamon-vocal-tuning/scripts/render.py --out demo-vocal --profile "Anime Pop" --mp3 render samples/shared/score.json
python zundamon-vocal-tuning/scripts/render.py --out samples batch
python zundamon-vocal-tuning/scripts/verify.py samples
python -m unittest discover -s tests -v
```

에디터를 닫아 둔 경우 `--engine-exe "C:\path\to\VOICEVOX\vv-engine\run.exe" --engine http://127.0.0.1:50132`로 설치 엔진을 직접 호출한다. 스크립트가 시작한 엔진은 스크립트가 종료한다. 중단된 렌더링은 이미 확보한 쿼리와 음원을 재사용한다. 캐시와 분리한 새 렌더링에는 새 부모 폴더를 사용한다.

Codex 요청 예시 · “$zundamon-vocal-tuning으로 118 BPM 멜로디와 일본어 가사를 조교해 줘. 초반은 따뜻하게 부르고 끝부분은 부드럽게 마무리해 줘. 기존 MIDI와 음량이 맞는 무반주 조교 전후 WAV도 남겨 줘.”

## 조교 방식 및 검증

| 항목 | 구현과 결과 |
| --- | --- |
| 환경 조회 | 엔진 API가 제공하는 프레임 레이트, 가창 스타일과 합성 기능을 조회한다. Engine 0.26.2, 93.75fps, 24kHz 모노, 즌다몽 노멀 허밍에서 검증했다. |
| 표현 | 프레이즈 위치, 박, 음정 도약, 최고음, 길이와 모음에 따라 진입과 종지의 피치와 강약을 바꾼다. 긴 모음에 지연 비브라토를 적용할 수 있다. 자음, 휴지, 음소 길이, 지정한 보존 음표는 원본 가이드를 유지한다. |
| 완성 음원 | 6.997초 WAV 46개. PCM 클리핑 0건. 활동 구간 RMS 차이는 보고서의 0.001dB 정밀도에서 0dB였다. 개별 및 모음 MP3 48개를 디코딩해 확인했다. |
| 음정 | 15개 분위기별 음정 중앙 절대오차의 중앙값은 Original 8.09센트, Tuned 9.23센트였다. 6개 분위기에서 오차가 줄었다. 공통 악보에서는 각 프로필이 서로 다른 F0 제어 곡선을 냈다. |
| 범위 | 단선율과 모라가 정렬된 JSON을 사용하고 입력 악보의 음고와 엔진의 음소 길이를 보존한다. 자연스러움, 발음 명료도, 즌다몽 음색 유사도, 분위기 선호는 청취 평가가 필요하다. |

반주 제작이나 MV 편집에는 선행 휴지를 포함한 무반주 WAV를 배치하고, 악보·가사·음소 쿼리를 동기화에 쓸 수 있다. [악보 입력 형식](zundamon-vocal-tuning/references/score.md) · [분위기별 조교](zundamon-vocal-tuning/references/profiles.md)

공식 엔진·에디터 코드, 일본어권 제작 사례, 영·일·한 자료, 음역 시험, 시도한 조교와 수정 결과를 연구 보고서에 정리했다. [연구 보고서](docs/RESEARCH.ko.md) · [출처와 라이선스](docs/LICENSES.md)
