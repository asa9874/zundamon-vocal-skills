# 보컬 믹싱 시작하기

[English](README.en.md) · [프로젝트 홈](../README.ko.md) · [믹싱 샘플](../mixing-demos/README.md) · [Codex Skill](SKILL.md)

드라이 보컬을 받아 음량 편차와 치찰음을 다듬고, 멜로디에 맞춰 리버브와 딜레이를 붙인다. 악보가 있으면 음표 길이와 밀도를 참고한다. 반주가 있으면 보컬과 반주를 같은 타임라인에 배치한 비교 음원도 만든다.

## 첫 믹싱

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
- DAW에서 따로 조절할 때는 `lead-clean.wav`, `reverb.wav`, `delay.wav`를 같은 위치에 놓는다.
- 완성 보컬은 `vocal-mixed.wav`에 있다. `--backing`을 지정했다면 반주를 포함한 `song-mix.wav`도 나온다.

[출력 파일과 확인 방법](references/mix-decisions.md#outputs-and-checks) · [믹싱 기법과 검증 근거](references/research.md)
