# 강한 가창 조교 비교

[English](README.en.md) · [가창 실험 자료](../samples/README.md#가창-조교) · [이전 실험 재현](../zundamon-vocal-tuning/README.md)

## 비교 듣기

같은 가사와 멜로디를 **기본 가창 → 기존 조교 → 강한 조교** 순서로 들을 수 있다. 한 버전은 약 7초이고, 아래 비교 음원은 각각 약 22초다.

- [Natural 비교 MP3](natural-compare.mp3) · [WAV](natural-compare.wav)
- [Ballad 비교 MP3](ballad-compare.mp3) · [WAV](ballad-compare.wav)
- [15가지 분위기 3종 비교 MP3](three-way.mp3) · [구간표](three-way-chapters.json)
- [공통 악보의 기존 조교와 강한 조교 비교 MP3](shared-three-way.mp3) · [구간표](shared-three-way-chapters.json)

**음성 크레딧 · VOICEVOX:ずんだもん**

## 조교에서 바꾼 점

- 프레이즈의 중심 음에 강세를 주고 앞 음의 피치가 자연스럽게 이어지도록 진입부를 조정했다.
- 긴 끝음은 조금 일찍 열어 여운을 줬다. 비브라토는 충분히 긴 모음의 후반부에서 서서히 시작한다.
- 음표 사이 경계를 최대 42.67ms 옮겼다. 악보의 음, 모라, 쉼표 위치와 전체 길이는 유지했다.

## 측정 결과

| 비교 | 기존 조교 | 강한 조교 |
| --- | ---: | ---: |
| Natural 피치 조교 RMS | 4.53센트 | 21.25센트 |
| Ballad 피치 조교 RMS | 13.18센트 | 23.20센트 |
| 30개 비교의 중앙값 | 10.91센트 | 26.66센트 |

피치 이동량은 각 버전의 타이밍에 해당하는 기본 쿼리를 기준으로 계산했다. 강한 조교 WAV 30개는 모두 6.997초였고 클리핑은 0건이었다. 활동 구간 RMS 차이는 0.001dB 출력 정밀도에서 0dB였다.

음표 중앙의 음정 절대오차는 Natural에서 8.20센트에서 11.71센트로 늘고, Ballad에서 8.83센트에서 8.46센트로 줄었다. 발음과 프레이징은 위의 비교 음원에서 확인할 수 있다. [자동 검증 결과](verification.json)

## 다시 합성하기

```powershell
python zundamon-vocal-tuning/scripts/render.py --humanize --mp3 --profile Ballad --out my-vocal render humanized/09-ballad/score.json
python zundamon-vocal-tuning/scripts/render.py --humanize --out humanized batch
python zundamon-vocal-tuning/scripts/verify.py humanized --humanize
```

에디터를 닫은 상태에서 렌더링할 때는 `--engine-exe` 옵션을 사용한다. 각 폴더의 `human-engine-score.json`에는 조교 타이밍이, `analysis.json`에는 이동한 경계와 비브라토를 적용한 음표가 기록된다. [첫 렌더링과 로컬 엔진 옵션](../zundamon-vocal-tuning/README.md#첫-렌더링)
