# 즌다몽 대화·노래 FX

[English](README.en.md) · [프로젝트 홈](../README.ko.md) · [일반 대화](#일반-대화) · [노래](#노래) · [쓰는 법](#쓰는-법)

대화용 단독 효과 17종과 조합 예시 1종이 있다. 여러 효과를 겹치거나 원하는 구절만 처리할 수 있다.

## 일반 대화

기기, 장소, 캐릭터에 맞게 대사를 바꾼다. 영상과 함께 사용할 때는 적용 구간과 자음의 명료도를 확인한다.

[원본·효과 MP3 비교](../README.ko.md#일반-대화-fx) · [Codex Skill](../zundamon-dialogue-effects/SKILL.md)

### 일반 대화 음성 변조

| 효과 | 어떤 느낌인가 | 활용 예 | 조절 옵션 |
| --- | --- | --- | --- |
| `anonymous-voice` · 익명 인터뷰 음성 모자이크 | 방송 인터뷰에서 변조한 듯 음높이와 공명이 낮아진다 | 익명 제보자나 증언자 연출 | `semitones`, `formant` |
| `helium` · 헬륨 목소리 | 헬륨을 마신 듯 음이 높아지고 공명이 가늘어진다 | 풍선 개그나 갑자기 목소리가 바뀌는 리액션 | `semitones` |
| `robot-voice` · 로봇 목소리 | 고정 음정의 합성음이 대사를 따라 말한다 | 로봇 대사, 기계 안내 음성 | `root`, `bands` |

### 일반 대화 특수효과

| 효과 | 어떤 느낌인가 | 활용 예 | 조절 옵션 |
| --- | --- | --- | --- |
| `radio` · 전화기/라디오 | 얇고 거친 중음만 또렷하게 남는다 | 전화 통화, 구형 라디오, 녹음 재생 | `low`, `high`, `drive` |
| `walkie` · 무전기 | 대사 앞뒤로 짧은 송수신음이 나고 말하는 동안 잡음이 섞인다 | 무전 교신, 게임 팀 보이스 연출 | `static`, `tone_hz` |
| `pa-speaker` · 장내 방송 | 확성기 같은 목소리 뒤에 넓게 떨어진 반사음이 들린다 | 역 안내, 학교 방송, 경기장 | `echo_ms`, `distance` |
| `school-speaker` · 학교 방송 스피커 | 좁은 중음역이 도드라지고 큰 음절에서 스피커가 살짝 찢어진다 | 교실이나 복도에서 듣는 낡은 교내 방송 | `drive` |
| `behind-door` · 문 너머 | 고음과 자음이 줄고 낮고 답답한 목소리가 남는다 | 닫힌 문이나 벽 너머의 대사, 화면 밖 인물 | `cutoff`, `leak` |
| `underwater` · 수중 | 먹먹한 목소리가 물결처럼 열렸다 닫힌다 | 물속, 잠기는 장면, 몽롱한 시점 | `cutoff`, `wobble` |
| `helmet` · 헬멧 내부 | 목소리가 가깝고 앞쪽에 단단한 통 울림이 붙는다 | 우주복, 마스크, 투구 시점 | `cavity_ms`, `strength` |
| `censor` · 검열음/무음 | 지정한 구간을 짧은 삐 소리나 무음으로 교체한다 | 방송 검열, 의도적으로 말을 가리는 개그 | `hz`, `kind=beep` 또는 `kind=mute` |
| `bitcrush` · 비트크러시 | 음성이 각지고 자글거리며 옛 게임기처럼 들린다 | 픽셀 게임, 밈, 기기 고장 | `bits`, `rate` |
| `phone-dropouts` · 전화 통화 끊김 | 전화기 대역으로 좁아진 목소리가 음절 중간에 불규칙하게 비었다 돌아온다 | 신호가 불안한 통화나 휴대폰 생중계 | `hz`, `dropout_ms` |
| `auto-pan` · 좌우 이동 | 목소리가 스테레오 좌우로 왕복한다 | 화면을 가로지르는 캐릭터, 소리 찾기 | `hz`, `depth` |
| `radio` + `bitcrush` + `ping-pong` · 라디오 조합 | 거친 통신 음성이 좌우에서 반복된다 | 미래 통신, 사라지는 신호 | `drive`, `bits`, `beats`, `feedback` |
| `ping-pong` · 좌우 딜레이 | 대사가 박자에 맞춰 좌우를 번갈아 반복한다 | 리듬감 있는 자막 전환, 끝말 강조 | `beats`, `feedback`, `repeats` |
| `hall` · 대형 홀 | 말이 끝나도 넓은 잔향이 길게 남는다 | 빈 강당, 웅장한 장면, 멀리 울리는 대사 | `decay`, `predelay_ms` |
| `vinyl-stop` · 재생 정지 | 속도와 음높이가 함께 떨어지다가 멈춘다 | 영상 정지, 실패, 웃음 포인트에서 컷 | `stop_ms`, `end_speed` |

## 노래

화음과 음악 FX는 [노래 FX 사용법](../zundamon-singing-effects/README.md)에서 볼 수 있다. [가창 원본·효과 비교](../README.ko.md#노래-fx)

## 쓰는 법

Codex에서 `$zundamon-dialogue-effects`를 호출한다. 입력 WAV, 원하는 효과, 적용 구간을 알려준다.

명령어 예제는 저장소 루트에서 실행한다. Python 3.11 이상과 FFmpeg가 필요하다. 익명 인터뷰와 헬륨 목소리에는 FFmpeg의 `rubberband` 필터가, MP3 비교에는 `libmp3lame`이 필요하다.

```powershell
python -m pip install -r zundamon-vocal-mixing/requirements.txt
python zundamon-vocal-effects/scripts/vocal_fx.py --list
python zundamon-vocal-effects/scripts/vocal_fx.py voice.wav --fx "walkie:static=.45" --out walkie-mix --compare
python zundamon-vocal-effects/scripts/vocal_fx.py voice.wav --region 2.3:3.1 --fx "censor:kind=beep,hz=1047" --out beep-demo
```

- `mix=0..1`은 단계별 효과 비율이다. `censor`로 말소리를 완전히 교체하려면 `mix=1`을 사용한다.
- 구간마다 효과가 다르면 각각 렌더링해서 원래 타임라인에 맞춰 배치한다.
- `auto-pan`의 좌우 이동은 스테레오에서 확인한다. 영상 컷에 맞출 때는 FX 출력의 앞 여백과 잔향 길이를 함께 확인한다.
- [실행 환경·매개변수·출력 파일](references/effects.md) · [조사 자료와 검증 결과](references/research.md) · [공통 음원 비교와 WAV](../vocal-fx-demos/README.md)

음성 크레딧 **VOICEVOX:ずんだもん**
