# 즌다몽 제작 사례를 적용한 조교

[English](README.en.md) · [가창 실험 자료](../samples/README.md#가창-조교) · [이전 실험 재현](../zundamon-vocal-tuning/README.md)

## 비교 듣기

가장 짧은 예시는 「咲いた」에서 「朝」까지다. 직전 강한 조교와 이번 조교를 약 3초씩 들을 수 있다. [6초 구절 비교 MP3](renders/shared-excerpt.mp3)

| 악보 | 기본 → 강한 조교 → 제작 사례 적용 | 자음 편집 전후 |
| --- | --- | --- |
| 공통 악보 | [전체 비교 MP3](renders/shared-compare.mp3) | [편집 전](renders/shared/drawn-only.mp3) · [편집 후](renders/shared/studio.mp3) |
| Ballad | [전체 비교 MP3](renders/ballad-compare.mp3) | [편집 전](renders/ballad/drawn-only.mp3) · [편집 후](renders/ballad/studio.mp3) |

음성 크레딧 **VOICEVOX:ずんだもん**

## 참고한 작업 방식

| 출처 | 실제 제작기에서 확인한 방식 | 이 실험에 적용한 방식 |
| --- | --- | --- |
| [なみぐる의 즌다몽 제작기](https://www.namigroove.com/movie/movie-706/) | VOICEVOX 낭독을 내보내 음정을 잡고, 발음이 흐린 곳은 다른 단어의 발음이나 자음 조각을 사용한다. | 같은 가사를 로컬 즌다몽 노멀 낭독으로 다시 뽑았다. 가창의 자음과 대응하는 구간만 잘라 음량을 제한하고 짧은 크로스페이드로 붙였다. |
| [Ratechi의 즌다몽 커버 제작기](https://note.com/ramen_housetype/n/n13d2c2cf6152) | 가창에서 일부 구간을 분할해 직접 옮기고 특정 피치 전환을 크게 그린다. 해당 제작기는 가창에 NEUTRINO, 일부 발화에 VOICEVOX를 쓴다. | 이 실험에서는 동일한 VOICEVOX 가창의 특정 음절에 수동으로 피치 진입과 끝음 궤적을 설계했다. |
| [도쿄대 합성음성 동아리의 조교 사례 정리](https://note.com/ut_synth_voice/n/n4c18be6fc80f) | 숨 쉴 위치 앞의 음을 줄이고 자음 길이를 따로 편집하는 사례를 정리했다. | 첫 구절의 마지막 모음을 짧게 닫아 실제 휴지 시간을 늘렸다. 일부 자음은 앞 음소에서 프레임을 빌려 길게 했다. |
| [VOICEVOX 엔진 소스](https://github.com/VOICEVOX/voicevox_engine/blob/master/voicevox_engine/tts_pipeline/tts_engine.py) | 낭독 쿼리는 자음·모음 길이를 프레임에 반올림해 디코딩한다. | 직접 합성한 낭독 WAV에서 자음 프레임을 잘라 같은 시간의 가창 구간에 맞췄다. |

공개 제작 사례에서 음원을 가져오지 않았다. 이 저장소의 창작 악보를 사용해 VOICEVOX가 직접 합성한 단일 즌다몽 보컬이다. 가창과 낭독 모두 로컬 엔진 0.26.2의 즌다몽 노멀 스타일로 합성했다.

## 실제로 달라진 지점

| 비교 | Ballad | 공통 악보 |
| --- | --- | --- |
| 첫 구절 뒤의 쉼 | 약 107ms 증가 | 128ms 증가 |
| 낭독에서 가져온 자음 | 「月」의 첫소리 및 「岸」의 두 자음 | 「咲いた」의 두 자음 및 「朝」의 /s/ |
| 수동 피치 최대 이동량 | 약 140센트 | 약 170센트 |
| 모든 버전의 길이 | 6.997초 | 6.997초 |

발화 구간 RMS를 각 세트 안에서 맞췄고 출력 PCM 클리핑은 0건이었다. 공통 악보의 새 쉼 안에서 기존 조교와 새 조교의 동일 시점 98ms를 비교했을 때 RMS가 약 19dB 낮아졌다. 피치 이동량은 엔진에 준 제어량이다. 사용한 피치와 자음 위치는 해당 두 가창에 수동으로 작성했다. 청취자 대상의 자연스러움 평가는 수행하지 않았다.

음절별 입력과 편집 위치는 [수동 조교 데이터](gestures.json)에 있다. [Ballad 측정 결과](renders/ballad/analysis.json) · [공통 악보 측정 결과](renders/shared/analysis.json)

## 다시 합성하기

기존 `humanized` 렌더와 Python 의존성, 로컬 VOICEVOX, FFmpeg를 준비한 뒤 저장소 루트에서 아래 명령을 실행한다.

```powershell
python producer-study/study.py
```

에디터가 닫혀 있으면 `--engine http://127.0.0.1:50132 --engine-exe "C:\path\to\VOICEVOX\vv-engine\run.exe"`를 추가한다.
