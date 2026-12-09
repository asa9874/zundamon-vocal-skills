# 즌다몽 보컬 FX 테스트

[English](README.en.md) · [FX 샘플 모음](../samples/README.md#보컬-fx) · [FX 카탈로그와 사용법](../zundamon-vocal-effects/README.md) · [개별 샘플](#개별-샘플)

## 일반 대화

효과별로 다른 VOICEVOX 원본에 적용했다. [대화 비교 18쌍](../README.ko.md#일반-대화-fx) · [대본·효과 설정](scene-recipes.json) · [대화 검증](scenes/verification.json) · [노래 비교 5쌍](../README.ko.md#노래-fx)

VOICEVOX Editor를 켠 상태에서 저장소 루트에서 실행한다. Python 의존성은 믹싱 Skill의 `requirements.txt`를 설치한다. FFmpeg의 `rubberband`와 `libmp3lame`이 필요하다.

```powershell
python zundamon-vocal-effects/scripts/render_scenes.py vocal-fx-demos/scene-recipes.json --out vocal-fx-demos/scenes
```

## 미리듣기

아래 연속 재생 파일은 한 음성에 여러 효과를 차례로 입힌 기존 비교다.

| 음원 | 듣는 순서 | 구간표 |
| --- | --- | --- |
| [영상용 대사](video-preview.mp3) | 원본 → 무전기 → 장내 방송 → 문 너머 → 수중 → 헬멧 → 학교 방송 스피커 → 검열음 | [JSON](video-preview-chapters.json) |
| [재미용 대사](fun-preview.mp3) | 원본 → 전화 통화 끊김 → 재생 정지 | [JSON](fun-preview-chapters.json) |
| [변조 비교](quick-contrast.mp3) | 원본 → 익명 인터뷰 음성 모자이크 → 헬륨 목소리 → 로봇 목소리 → 라디오 | [JSON](quick-contrast-chapters.json) |
| [전체 효과](all-effects.mp3) | 대화용 단독 효과 17종과 조합 1종 | [JSON](all-effects-chapters.json) |

영상용 대사에는 새로 합성한 「こちら、ずんだもん。聞こえるのだ？」를 사용했다.

## 개별 샘플

같은 가사와 멜로디에 효과를 하나씩 적용했다. 길게 울리는 효과는 잔향까지 담았고, 개별 음원의 통합 음량은 약 −19 LUFS다. [음원별 측정값](verification.json)

| 효과 | 바로 듣기 | 들어볼 지점 |
| --- | --- | --- |
| 드라이 원본 | [MP3](dry.mp3) · [WAV](dry.wav) | 기준 가창 |
| 라디오·무전기 | [MP3](radio.mp3) · [WAV](radio.wav) | 가는 대역과 거친 중음 |
| 비트크러시 | [MP3](bitcrush.mp3) · [WAV](bitcrush.wav) | 옛 게임기 같은 계단형 질감 |
| 익명 인터뷰 음성 모자이크 | [MP3](anonymous-voice.mp3) · [WAV](anonymous-voice.wav) | 방송 인터뷰에서 변조한 듯 낮아진 목소리 |
| 헬륨 목소리 | [MP3](helium.mp3) · [WAV](helium.wav) | 헬륨을 마신 듯 높아진 음과 가는 공명 |
| 로봇 목소리 | [MP3](robot-voice.mp3) · [WAV](robot-voice.wav) | 발음을 따라 말하는 고정 음정의 기계음 |
| 핑퐁 딜레이 | [MP3](ping-pong.mp3) · [WAV](ping-pong.wav) | 왼쪽과 오른쪽으로 번갈아 남는 반복 |
| 대형 홀 | [MP3](hall.mp3) · [WAV](hall.wav) | 음이 끝난 뒤 길게 남는 스테레오 잔향 |
| 무전기 송수신 | [MP3](walkie.mp3) · [WAV](walkie.wav) | 켜지고 꺼질 때의 삑 소리와 전송 잡음 |
| 장내 방송 | [MP3](pa-speaker.mp3) · [WAV](pa-speaker.wav) | 멀리 퍼지는 확성기와 떨어진 반사음 |
| 문 너머 | [MP3](behind-door.mp3) · [WAV](behind-door.wav) | 고음이 줄어 먹먹하게 들리는 목소리 |
| 수중 | [MP3](underwater.mp3) · [WAV](underwater.wav) | 물결처럼 밝기가 흔들리는 낮은 소리 |
| 헬멧 내부 | [MP3](helmet.mp3) · [WAV](helmet.wav) | 작은 통 안의 짧고 단단한 울림 |
| 학교 방송 스피커 | [MP3](school-speaker.mp3) · [WAV](school-speaker.wav) | 교실 스피커의 좁은 중음과 큰 음절에 붙는 찢어짐 |
| 검열음 | [MP3](censor.mp3) · [WAV](censor.wav) | 짧은 한 구간이 삐 소리로 교체됨 |
| 전화 통화 끊김 | [MP3](phone-dropouts.mp3) · [WAV](phone-dropouts.wav) | 전화 수화기처럼 들리는 목소리의 음절 사이사이가 순간적으로 끊김 |
| 좌우 이동 | [MP3](auto-pan.mp3) · [WAV](auto-pan.wav) | 목소리가 화면을 좌우로 지나는 듯한 움직임 |
| 재생 정지 | [MP3](vinyl-stop.mp3) · [WAV](vinyl-stop.wav) | 마지막 소절이 천천히 낮아지며 멈춤 |
| 라디오 + 비트크러시 + 딜레이 | [MP3](radio-echo.mp3) · [WAV](radio-echo.wav) | 라디오 질감이 좌우로 이어지는 복합 효과 |

샘플의 음량, 피크, 원본과의 파형 차이, 파일 디코딩을 확인했다. 헤드폰에서는 좌우 이동을, 스피커에서는 가운데 남는 보컬을 비교할 수 있다. [자료와 검증 방법](../zundamon-vocal-effects/references/research.md)

음성 크레딧 **VOICEVOX:ずんだもん**
