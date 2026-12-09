# 즌다몽 보컬 FX

[프로젝트 홈](../README.ko.md) · [FX 샘플 모음](../samples/README.md#보컬-fx) · [Codex Skill](SKILL.md)

즌다몽의 노래와 대사에 **단독 효과 29종**을 적용할 수 있다. 효과를 여러 개 겹치거나 원하는 구절만 처리할 수 있다.

[목소리와 캐릭터](#목소리와-캐릭터) · [영상 속 장소와 장치](#영상-속-장소와-장치) · [재미와 음악적 연출](#재미와-음악적-연출) · [쓰는 법](#쓰는-법)

[30가지 효과별 원본·변조 MP3](../README.ko.md#변조특수효과-mp3) · [기존 개별 WAV·MP3와 연속 미리듣기](../vocal-fx-demos/README.md)

## 목소리와 캐릭터

| 효과 | 어떤 느낌인가 | 활용 예 | 조절 옵션 |
| --- | --- | --- | --- |
| `giant` · 거인 | 음이 낮고 체격이 커진 듯 묵직하다 | 보스, 괴물, 과장된 저음 개그 | `semitones`, `formant` |
| `chipmunk` · 하이톤 | 작은 캐릭터처럼 가늘고 높다 | 미니 캐릭터, 놀라는 리액션 | `semitones`, `formant` |
| `formant` · 포먼트 변조 | 멜로디는 대체로 같은 높이에서 입과 목의 크기감이 달라진다 | 같은 곡에서 다른 캐릭터색, 밝은 톤과 어두운 톤 | `semitones` |
| `vocoder` · 보코더 | 가사가 고정 음정의 신스 안에서 말하는 듯하다 | 로봇 대사, 일렉트로닉 훅, AI 등장 | `root`, `bands` |
| `ring` · 금속 변조 | 목소리 주변에 금속 떨림과 불협화음이 생긴다 | 고장 난 드로이드, 괴물 통신 | `hz` |
| `whisper` · 속삭임풍 | 음정의 결이 사라지고 가사 리듬을 따라 바람 소리가 난다 | 비밀 대사, 귓속말, 공포 직전 | `bands`, `air` |
| `ghost` · 유령 | 높은 목소리가 멀리 떠 있고 앞에서 잔향이 먼저 차오른다 | 귀신 출현, 회상 속 대사, 꿈 | `semitones`, `decay` |
| `announcer` · 방송 진행자 | 피치가 살짝 낮고 목소리가 앞으로 모인다. 짧은 반사가 붙는다 | 채널 오프닝, 가짜 광고, 내레이션 강조 | `drive`, `semitones` |

## 영상 속 장소와 장치

| 효과 | 어떤 느낌인가 | 활용 예 | 조절 옵션 |
| --- | --- | --- | --- |
| `radio` · 전화기/라디오 | 얇고 거친 중음만 또렷하게 남는다 | 전화 통화, 구형 라디오, 녹음 재생 | `low`, `high`, `drive` |
| `walkie` · 무전기 | 대사 앞뒤로 짧은 송수신음이 나고 말하는 동안 잡음이 섞인다 | 무전 교신, 게임 팀 보이스 연출 | `static`, `tone_hz` |
| `pa-speaker` · 장내 방송 | 확성기 같은 목소리 뒤에 넓게 떨어진 반사음이 들린다 | 역 안내, 학교 방송, 경기장 | `echo_ms`, `distance` |
| `behind-door` · 문 너머 | 고음과 자음이 줄고 낮고 답답한 목소리가 남는다 | 닫힌 문이나 벽 너머의 대사, 화면 밖 인물 | `cutoff`, `leak` |
| `underwater` · 수중 | 먹먹한 목소리가 물결처럼 열렸다 닫힌다 | 물속, 잠기는 장면, 몽롱한 시점 | `cutoff`, `wobble` |
| `helmet` · 헬멧 내부 | 목소리가 가깝고 앞쪽에 단단한 통 울림이 붙는다 | 우주복, 마스크, 투구 시점 | `cavity_ms`, `strength` |
| `censor` · 검열음/무음 | 지정한 구간을 짧은 삐 소리나 무음으로 교체한다 | 방송 검열, 의도적으로 말을 가리는 개그 | `hz`, `kind=beep` 또는 `kind=mute` |
| `ping-pong` · 좌우 딜레이 | 보컬이 박자에 맞춰 좌우를 번갈아 반복한다 | 리듬감 있는 자막 전환, 끝말 강조 | `beats`, `feedback`, `repeats` |
| `hall` · 대형 홀 | 음이 끝나도 넓은 잔향이 길게 남는다 | 빈 강당, 웅장한 장면, 마지막 롱톤 | `decay`, `predelay_ms` |
| `reverse` · 리버스 리버브 | 말이 나오기 전에 숨을 들이쉬듯 잔향이 먼저 올라온다 | 등장 컷, 반전 직전, 이름을 말하기 전 | `decay` |

## 재미와 음악적 연출

| 효과 | 어떤 느낌인가 | 활용 예 | 조절 옵션 |
| --- | --- | --- | --- |
| `bitcrush` · 비트크러시 | 음성이 각지고 자글거리며 옛 게임기처럼 들린다 | 픽셀 게임, 밈, 기기 고장 | `bits`, `rate` |
| `tape` · 테이프 흔들림 | 오래된 녹음처럼 음이 느리게 흔들리고 고음이 둥글어진다 | 회상, 홈비디오, 복고 | `wow_ms`, `flutter_ms` |
| `broken-signal` · 통신 끊김 | 불규칙하게 음이 비고 일부 음절이 짧게 되감기듯 반복된다 | 연결 불량, 깨진 통화, 글리치 컷 | `hz`, `dropout_ms` |
| `cartoon-wobble` · 카툰 떨림 | 음높이가 크게 흔들려 당황하거나 정신이 없는 듯하다 | 놀람, 휘청거림, 만취 개그 | `hz`, `depth_ms` |
| `auto-pan` · 좌우 이동 | 목소리가 스테레오 좌우로 왕복한다 | 화면을 가로지르는 캐릭터, 소리 찾기 | `hz`, `depth` |
| `vinyl-stop` · 재생 정지 | 속도와 음높이가 함께 떨어지다가 멈춘다 | 영상 정지, 실패, 웃음 포인트에서 컷 | `stop_ms`, `end_speed` |
| `freeze` · 음성 동결 | 마지막 모음의 질감이 한 지점에 걸려 계속 이어진다 | 시간 정지, 글자 등장, 끝말을 붙잡는 연출 | `hold`, `grain_ms` |
| `reverse-voice` · 음성 역재생 | 말과 음 자체가 거꾸로 흘러간다 | 되감기, 주문, 일부러 뜻을 모르게 하는 개그 | 구간 `--region` |
| `chorus` · 움직이는 더블 | 여러 번 겹쳐 부른 듯 넓고 살짝 출렁인다 | 후렴 강화, 유령 합창, 스테레오 보컬 | `depth_ms`, `rate` |
| `octaves` · 옥타브 레이어 | 위아래 옥타브가 붙어 목소리가 두껍게 갈라진다 | 주문 외치기, 단체 등장, 강한 후렴 | `lower`, `upper` |
| `stutter` · 박자 스터터 | 음절 조각이 지정한 박자 간격으로 끊기고 반복된다 | 드롭 직전, 자막과 맞춘 리듬, 리믹스 | `beats`, `duty` |

## 쓰는 법

Codex에서 `$zundamon-vocal-effects`를 호출하고 파일, 원하는 효과, 적용 구간을 알려준다. “1.3초부터 2.6초까지만 무전기처럼 하고, 마지막 말에 핑퐁 딜레이를 넣어줘”처럼 요청할 수 있다.

명령어 예제는 저장소 루트에서 실행한다. Python 3.11 이상과 FFmpeg가 필요하다. 음높이와 포먼트 효과에는 FFmpeg의 `rubberband` 필터가, MP3 비교에는 `libmp3lame`이 필요하다.

```powershell
python -m pip install -r zundamon-vocal-mixing/requirements.txt
python zundamon-vocal-effects/scripts/vocal_fx.py --list
python zundamon-vocal-effects/scripts/vocal_fx.py voice.wav --fx "walkie:static=.45" --out walkie-mix --compare
python zundamon-vocal-effects/scripts/vocal_fx.py voice.wav --region 2.3:3.1 --fx "censor:kind=beep,hz=1047" --out beep-demo
python zundamon-vocal-effects/scripts/vocal_fx.py voice.wav --score score.json --fx "radio" --fx "ping-pong:mix=.48" --out stereo-radio
```

- `mix=0..1`은 단계별 효과 비율이다. `censor`로 말소리를 완전히 교체하려면 `mix=1`을 사용한다.
- 구간마다 효과가 다르면 각각 렌더링해서 원래 타임라인에 맞춰 배치한다.
- `auto-pan`의 좌우 이동은 스테레오에서 확인한다. 영상 컷에 맞출 때는 FX 출력의 앞 여백과 잔향 길이를 함께 확인한다.
- [실행 환경·매개변수·출력 파일](references/effects.md) · [조사 자료와 검증 결과](references/research.md)

음성 크레딧 **VOICEVOX:ずんだもん**
