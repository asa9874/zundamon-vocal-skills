# 즌다몽 노래 FX

[English](README.en.md) · [원본·효과 비교](../README.ko.md#노래-fx) · [대화 FX](../zundamon-vocal-effects/README.md#일반-대화) · [Codex Skill](SKILL.md)

| 구분 | 모드 | 어울리는 상황 | 입력 |
| --- | --- | --- | --- |
| 화음 편곡 | `harmony` · 2성 화음 | 리드에 가까운 아래 또는 위 성부를 붙일 때 | 가창 악보, 코드 진행 |
| 화음 편곡 | `three-part` · 후렴 3성 화음 | 후렴에서 위·아래 성부를 함께 넣을 때 | 가창 악보, 코드 진행, 화음이 시작할 박 |
| 보컬 편곡 | `response` · 콜 앤 리스폰스 | 리드가 쉬는 사이 다른 가사나 선율이 답할 때 | 리드 악보와 응답 악보 |
| 공간·리듬 FX | `delay-throw` · 구절 끝 딜레이 | 끝말만 박자에 맞춰 반복할 때 | 악보 또는 드라이 WAV와 BPM |
| 공간·리듬 FX | `plate` · 보컬 플레이트 | 롱톤 뒤로 밀도 높은 잔향이 퍼지게 할 때 | 드라이 WAV 또는 가창 악보 |

## 실행

저장소 루트에서 Python 3.11 이상, FFmpeg와 `libmp3lame`을 준비한다. 악보로 합성할 때는 로컬 VOICEVOX Editor를 켜거나 `--engine-exe`와 `--engine`을 지정한다. 화음·응답은 VOICEVOX가 성부를 각각 합성한다.

```powershell
python -m pip install -r requirements.txt
python zundamon-singing-effects/scripts/render_fx.py zundamon-singing-effects/assets/harmony.json --mode harmony --out my-harmony
python zundamon-singing-effects/scripts/render_fx.py --dry singing.wav --bpm 126 --mode delay-throw --amount .8 --out my-delay
python zundamon-singing-effects/scripts/render_fx.py --dry singing.wav --mode plate --out my-plate
```

## 악보와 조절

- [가창 악보 형식](../zundamon-vocal-tuning/references/score.md)의 `tempo`, 모라별 `notes`, 시작·끝 여백을 사용한다. 이미 합성한 WAV는 `--dry`로 지정하고 악보의 시간 0에 맞춘다.
- `chords`는 0박부터 코드가 바뀌는 지점을 적는다. `{"beat": 0, "tones": [0, 4, 7]}`은 C·E·G다. C를 0으로 하는 피치 클래스다. `--side upper`로 2성 화음의 위 성부를 고른다. `harmony_start_beat`는 합류 시점이다. [2성 악보](assets/harmony.json) · [3성 악보](assets/three-part.json)
- `response_notes`는 리드와 같은 시간 0을 쓰는 독립 악보다. 앞쪽 쉼표로 답이 들어올 자리를 만든다. [응답 악보](assets/response.json)
- `send_beats`는 끝말을 보낼 범위를 `[[시작 박, 끝 박]]`으로 지정한다. 생략하면 악보의 쉼표 앞이나 WAV에서 감지한 구절 끝을 쓴다. `--amount`로 화음과 FX 스템의 상대 음량을 조절한다. [딜레이 악보](assets/delay-throw.json) · [플레이트 악보](assets/plate.json)

## 결과 파일

`original.mp3`와 `effect.mp3`는 음량을 맞춘 비교 파일이다. `lead-stem.wav`와 `fx-stem.wav`를 같은 위치에 놓으면 `processed.wav`가 된다. 화음·응답 모드는 개별 성부 스템도 출력한다. `analysis.json`에 효과 설정, 생성 성부, 음량과 피크가 기록된다. [설계와 검증 기록](references/research.md)

음성 크레딧 **VOICEVOX:ずんだもん**
