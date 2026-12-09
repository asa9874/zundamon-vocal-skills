# 강한 가창 조교 비교

같은 가사와 멜로디를 **기본 가창 → 기존 조교 → 강한 조교** 순서로 들을 수 있다. 한 버전은 약 7초이고, 아래 비교 음원은 각각 약 22초다.

- [Natural 비교 MP3](natural-compare.mp3) · [WAV](natural-compare.wav)
- [Ballad 비교 MP3](ballad-compare.mp3) · [WAV](ballad-compare.wav)
- [15가지 분위기 3종 비교 MP3](three-way.mp3) · [구간표](three-way-chapters.json)
- [공통 악보의 기존 조교와 강한 조교 비교 MP3](shared-three-way.mp3) · [구간표](shared-three-way-chapters.json)

**음성 크레딧 · VOICEVOX:ずんだもん**

### 어떤 동작을 바꿨는지

한 프레이즈 안에서 중심 음을 골라 모음에 강세를 주고, 앞 음에서 피치가 이어지도록 진입부를 조정했다. 긴 종지 음은 조금 일찍 열어 여운을 주고, 비브라토는 충분히 긴 모음의 후반부에서 서서히 시작한다. 음표 사이 경계는 최대 42.67ms 움직였고, 악보의 음과 모라, 쉼표의 위치와 전체 길이는 유지했다.

| 비교 | 기존 조교 | 강한 조교 |
| --- | ---: | ---: |
| Natural 피치 조교 RMS | 4.53센트 | 21.25센트 |
| Ballad 피치 조교 RMS | 13.18센트 | 23.20센트 |
| 30개 비교의 중앙값 | 10.91센트 | 26.66센트 |

각 버전에서 해당 타이밍의 기본 가창 쿼리를 기준으로 계산한 피치 이동량이다. 강한 조교 WAV 30개는 모두 6.997초였고 클리핑은 없었다. 활동 구간 RMS 차이는 출력 정밀도 0.001dB에서 0dB였다. Natural은 음표 중앙 음정의 절대오차가 기존 8.20센트에서 11.71센트로 커졌고 Ballad는 8.83센트에서 8.46센트로 줄었다. 자연스러움은 음정 수치만으로 판단할 수 없어 청취 비교용 파일을 별도로 제공한다. [자동 검증 결과](verification.json)

### 다시 합성하기

```powershell
python zundamon-vocal-tuning/scripts/render.py --humanize --mp3 --profile Ballad --out my-vocal render humanized/09-ballad/score.json
python zundamon-vocal-tuning/scripts/render.py --humanize --out humanized batch
python zundamon-vocal-tuning/scripts/verify.py humanized --humanize
```

에디터를 닫은 상태에서 렌더링할 때는 [기본 README](../README.ko.md)의 `--engine-exe` 옵션을 사용한다. 각 폴더의 `human-engine-score.json`에 조교 타이밍이, `analysis.json`에 움직인 경계와 비브라토가 적용된 음표가 기록된다.
