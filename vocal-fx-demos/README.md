# 즌다몽 보컬 FX 테스트

[FX 샘플 모음](../samples/README.md#보컬-fx) · [FX 카탈로그와 사용법](../zundamon-vocal-effects/README.md) · [개별 샘플](#개별-샘플)

## 효과별 맞춤 대사와 가창

효과에 어울리는 원본을 각각 새로 합성했다. 30쌍의 원본·변조 MP3와 대사는 [README 비교표](../README.ko.md#변조특수효과-mp3)에 있다. 일본어 대사 26개와 짧은 가창 4개를 사용했다. [대사·악보·효과 설정](scene-recipes.json) · [음량·피크·합성 스타일 기록](scenes/verification.json)

VOICEVOX Editor를 켠 상태에서 저장소 루트에서 실행한다. Python 의존성은 믹싱 Skill의 `requirements.txt`를 설치한다. FFmpeg의 `rubberband`와 `libmp3lame`이 필요하다.

```powershell
python zundamon-vocal-effects/scripts/render_scenes.py vocal-fx-demos/scene-recipes.json --out vocal-fx-demos/scenes
```

## 미리듣기

아래 연속 재생 파일은 한 음성에 여러 효과를 차례로 입힌 기존 비교다.

| 음원 | 듣는 순서 | 구간표 |
| --- | --- | --- |
| [영상용 대사 · 37초](video-preview.mp3) | 원본 → 무전기 → 장내 방송 → 문 너머 → 수중 → 헬멧 → 속삭임 → 방송 진행자 → 검열음 | [JSON](video-preview-chapters.json) |
| [재미용 가창 · 26초](fun-preview.mp3) | 원본 → 카툰 떨림 → 오래된 테이프 → 통신 끊김 → 재생 정지 → 음성 동결 → 역재생 → 유령 | [JSON](fun-preview-chapters.json) |
| [변조 비교 · 19초](quick-contrast.mp3) | 원본 → 낮고 큰 목소리 → 높고 작은 목소리 → 보코더 → 무전기 → 스터터 | — |
| [전체 효과](all-effects.mp3) | 단독 효과 29종과 조합 1종 | [JSON](all-effects-chapters.json) |

영상용 대사에는 새로 합성한 「こちら、ずんだもん。聞こえるのだ？」를 사용했다.

## 개별 샘플

같은 가사와 멜로디에 효과를 하나씩 적용했다. 길게 울리는 효과는 잔향까지 담았고, 개별 음원의 통합 음량은 약 −19 LUFS다. [음원별 측정값](verification.json)

| 효과 | 바로 듣기 | 들어볼 지점 |
| --- | --- | --- |
| 드라이 원본 | [MP3](dry.mp3) · [WAV](dry.wav) | 기준 가창 |
| 라디오·무전기 | [MP3](radio.mp3) · [WAV](radio.wav) | 가는 대역과 거친 중음 |
| 비트크러시 | [MP3](bitcrush.mp3) · [WAV](bitcrush.wav) | 옛 게임기 같은 계단형 질감 |
| Giant | [MP3](giant.mp3) · [WAV](giant.wav) | 피치와 포먼트를 함께 낮춘 큰 목소리 |
| Chipmunk | [MP3](chipmunk.mp3) · [WAV](chipmunk.wav) | 피치와 포먼트를 함께 높인 작은 목소리 |
| 포먼트 변조 | [MP3](formant.mp3) · [WAV](formant.wav) | 음정은 대체로 그 자리에 두면서 더 어둡게 바뀐 음색 |
| 옥타브 레이어 | [MP3](octaves.mp3) · [WAV](octaves.wav) | 아래위 옥타브가 함께 붙는 겹보컬 |
| 스테레오 코러스 | [MP3](chorus.mp3) · [WAV](chorus.wav) | 좌우에서 조금씩 다르게 흔들리는 더블 |
| 보코더 | [MP3](vocoder.mp3) · [WAV](vocoder.wav) | 가사를 따라 말하는 고정 음정의 신스 |
| 링 모듈레이션 | [MP3](ring.mp3) · [WAV](ring.wav) | 자음과 모음에 같이 붙는 금속성 울림 |
| 핑퐁 딜레이 | [MP3](ping-pong.mp3) · [WAV](ping-pong.wav) | 왼쪽과 오른쪽으로 번갈아 남는 반복 |
| 대형 홀 | [MP3](hall.mp3) · [WAV](hall.wav) | 음이 끝난 뒤 길게 남는 스테레오 잔향 |
| 리버스 리버브 | [MP3](reverse.mp3) · [WAV](reverse.wav) | 약 3.4초의 「朝」 앞에 들어오는 역방향 잔향 |
| 스터터 | [MP3](stutter.mp3) · [WAV](stutter.wav) | 박자에 맞춰 잘렸다 반복되는 음절 |
| 무전기 송수신 | [MP3](walkie.mp3) · [WAV](walkie.wav) | 켜지고 꺼질 때의 삑 소리와 전송 잡음 |
| 장내 방송 | [MP3](pa-speaker.mp3) · [WAV](pa-speaker.wav) | 멀리 퍼지는 확성기와 떨어진 반사음 |
| 문 너머 | [MP3](behind-door.mp3) · [WAV](behind-door.wav) | 고음이 줄어 먹먹하게 들리는 목소리 |
| 수중 | [MP3](underwater.mp3) · [WAV](underwater.wav) | 물결처럼 밝기가 흔들리는 낮은 소리 |
| 헬멧 내부 | [MP3](helmet.mp3) · [WAV](helmet.wav) | 작은 통 안의 짧고 단단한 울림 |
| 속삭임풍 | [MP3](whisper.mp3) · [WAV](whisper.wav) | 음성의 모양을 따르는 바람 소리 |
| 유령 | [MP3](ghost.mp3) · [WAV](ghost.wav) | 음 앞에서 먼저 차오르는 높은 잔향 |
| 방송 진행자 | [MP3](announcer.mp3) · [WAV](announcer.wav) | 낮고 앞으로 모이는 오프닝 톤 |
| 검열음 | [MP3](censor.mp3) · [WAV](censor.wav) | 짧은 한 구간이 삐 소리로 교체됨 |
| 오래된 테이프 | [MP3](tape.mp3) · [WAV](tape.wav) | 느린 흔들림과 둥근 고음 |
| 통신 끊김 | [MP3](broken-signal.mp3) · [WAV](broken-signal.wav) | 불규칙한 누락과 짧은 반복 |
| 카툰 떨림 | [MP3](cartoon-wobble.mp3) · [WAV](cartoon-wobble.wav) | 과장된 휘청임 |
| 좌우 이동 | [MP3](auto-pan.mp3) · [WAV](auto-pan.wav) | 목소리가 화면을 좌우로 지나는 듯한 움직임 |
| 재생 정지 | [MP3](vinyl-stop.mp3) · [WAV](vinyl-stop.wav) | 마지막 소절이 천천히 낮아지며 멈춤 |
| 음성 동결 | [MP3](freeze.mp3) · [WAV](freeze.wav) | 마지막 모음이 한 지점에 고정된 듯 남음 |
| 음성 역재생 | [MP3](reverse-voice.mp3) · [WAV](reverse-voice.wav) | 발음과 멜로디 전체를 되감음 |
| 무전기 + 비트크러시 + 딜레이 | [MP3](radio-echo.mp3) · [WAV](radio-echo.wav) | 무전기 질감이 좌우로 이어지는 복합 효과 |

샘플의 음량, 피크, 원본과의 파형 차이, 파일 디코딩을 확인했다. 헤드폰에서는 좌우 이동을, 스피커에서는 가운데 남는 보컬을 비교할 수 있다. [자료와 검증 방법](../zundamon-vocal-effects/references/research.md)

음성 크레딧 **VOICEVOX:ずんだもん**
