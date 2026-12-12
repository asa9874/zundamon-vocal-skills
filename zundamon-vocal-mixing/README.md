# 보컬 믹싱 시작하기

[English](README.en.md) · [프로젝트 홈](../README.ko.md) · [믹싱 샘플](../mixing-demos/README.md) · [Codex Skill](SKILL.md)

드라이 보컬과 반주를 분석하고, 어떤 대역을 비울지와 어느 프레이즈에서 밀도·거리·폭을 바꿀지 계획한다. 이미 제작한 더블과 하모니는 같은 타임라인에서 별도 스템으로 조절할 수 있다. [기존 믹스와 새 믹스 비교 듣기](../mixing-demos/research/README.md)

## 분석하고 믹싱 계획 적용하기

Python 3.11 이상과 FFmpeg가 필요하다. 저장소 루트에서 다음 명령을 실행한다.

```powershell
python -m pip install -r zundamon-vocal-mixing/requirements.txt
python zundamon-vocal-mixing/scripts/mix_vocal.py producer-study/renders/shared/studio.wav --score samples/shared/score.json --analyze-only --out mix-inspection
python zundamon-vocal-mixing/scripts/mix_vocal.py producer-study/renders/shared/studio.wav --score samples/shared/score.json --plan zundamon-vocal-mixing/references/example-mix.json --out planned-mix --compare
```

반주는 `--backing instrumental.wav`, 기존 더블 등은 `--stem double_l=double-l.wav`로 지정한다. 파일 시작점을 서로 맞춘 뒤 넣는다. 보컬을 사이드체인 키로 지정하면 반주에서 겹치는 대역을 줄일 수 있다. 플레이트·룸·홀, 딜레이, EQ, 컴프레션, 새추레이션, 스테레오 폭을 곡의 큐에 맞춰 선택한다. [계획과 파라미터](references/mix-plan.md) · [상황별 의사결정](references/mix-decisions.md) · [연구 근거](references/research.md)

## 기존 프로파일로 빠르게 믹싱하기

Python 3.11 이상과 FFmpeg가 필요하다. 아래 예제는 저장소 루트에서 실행한다. 반주와 함께 렌더하려면 시작점이 맞는 파일을 `--backing instrumental.wav`로 지정한다.

```powershell
python -m pip install -r zundamon-vocal-mixing/requirements.txt
python zundamon-vocal-mixing/scripts/mix_vocal.py producer-study/renders/shared/studio.wav --score samples/shared/score.json --mode auto --out my-mix --compare
```

| 원하는 소리 | 모드 |
| --- | --- |
| 악보나 파형을 보고 공간감 선택 | `auto` |
| 앞에 붙는 선명한 목소리 | `clean` |
| 조용하고 가까운 목소리 | `intimate` |
| 빠른 음절과 팝 훅에 맞는 짧은 울림 | `tight` |
| 긴 음 뒤에 넓게 퍼지는 울림 | `bloom` |

모드별 차이는 [믹싱 모드와 입력 옵션](references/mix-decisions.md)에서 확인한다. 같은 목소리에 적용한 차이는 [드라이 → Clean → Bloom MP3](../mixing-demos/dry-clean-bloom.mp3)로 들을 수 있다.

## 출력 확인

- `compare.mp3`에서 드라이와 믹싱한 보컬을 같은 음량으로 비교한다.
- 계획 믹스는 `vocal-bus.wav`, `reverb.wav`, `delay.wav`를 합하면 `vocal-mixed.wav`가 된다. 기존 프로파일은 보컬 버스 대신 `lead-clean.wav`를 사용한다.
- 완성 보컬은 `vocal-mixed.wav`에 있다. `--backing`을 지정했다면 반주를 포함한 `song-mix.wav`도 나온다.

[출력 파일과 확인 방법](references/mix-decisions.md#outputs-and-checks) · [믹싱 기법과 검증 근거](references/research.md)
