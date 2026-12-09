# 가창 조교 시작하기

[프로젝트 홈](../README.ko.md) · [가창 샘플](../samples/README.md#가창-조교) · [Codex Skill](SKILL.md)

단선율 악보와 모라 단위 일본어 가사를 넣으면 로컬 VOICEVOX가 기본 가창과 조교 가창을 합성한다. 조교는 프레이즈 위치, 박, 음정 도약, 모음 길이를 보고 피치와 강약을 바꾼다.

## 첫 렌더링

VOICEVOX Editor를 열고 저장소 루트에서 아래 명령을 실행한다. 기본 엔진 주소는 `http://127.0.0.1:50021`이다. WAV는 Python 의존성을 설치하면 생성할 수 있다. MP3 출력에는 `libmp3lame`을 지원하는 FFmpeg가 필요하다.

```powershell
python -m pip install -r requirements.txt
python zundamon-vocal-tuning/scripts/render.py --out demo-vocal --profile "Anime Pop" --mp3 render samples/shared/score.json
```

다른 주소의 엔진은 `--engine`으로 지정한다. 에디터가 닫혀 있으면 `--engine-exe "C:\path\to\VOICEVOX\vv-engine\run.exe" --engine http://127.0.0.1:50132`를 추가한다. 스크립트가 시작한 엔진은 렌더 후 종료한다. 이미 확보한 쿼리와 음원은 `.voicevox-cache`에서 재사용한다.

## 내 악보에 적용하기

| 원하는 작업 | 볼 문서 |
| --- | --- |
| MIDI나 멜로디와 가사를 입력 JSON으로 옮기기 | [악보 형식과 일본어 모라](references/score.md) |
| 15가지 조교 분위기 중 고르기 | [분위기별 조교와 강도](references/profiles.md) |
| WAV와 쿼리가 어떻게 달라졌는지 확인하기 | [조교 결과 확인과 문제 해결](references/verification.md) |

`--humanize`를 추가하면 기본·조교 가창에 더해 긴 모음의 표현과 프레이즈 내부 타이밍을 바꾼 버전이 생성된다. 기존 가창을 살릴 음표는 입력에 `"preserve": true`를 붙인다. 반주나 MV에서 사용할 때는 선행 휴지를 포함한 드라이 WAV와 MIDI·가사·쿼리를 함께 전달한다.

Codex에 요청할 때는 “이 악보를 `$zundamon-vocal-tuning`으로 조교하고, 기존 MIDI와 음량이 맞는 조교 전후 WAV를 남겨줘”처럼 입력과 산출물을 같이 지정한다. 로컬 Skill 폴더에 설치할 때는 이 디렉터리의 스크립트, 참고 문서, 예제 악보를 `SKILL.md`와 함께 둔다.

## 다시 만들고 검증하기

```powershell
python zundamon-vocal-tuning/scripts/render.py --out samples batch
python zundamon-vocal-tuning/scripts/verify.py samples
python -m unittest discover -s tests -v
```

VOICEVOX Engine 0.26.2에서 생성한 기본 및 조교 WAV 46개는 각각 6.997초였다. PCM 클리핑은 0건이고, 활동 구간 RMS 차이는 0.001dB 정밀도에서 0dB였다. 15가지 분위기의 중앙 음정 절대오차 중앙값은 기본 8.09센트, 조교 9.23센트였으며 6가지에서 오차가 줄었다. 자연스러움과 발음 명료도는 청취 평가가 필요하다. [실험 방법과 검증 결과](../docs/RESEARCH.ko.md)

[강한 조교 비교](../humanized/README.md) · [제작 사례 기반 조교](../producer-study/README.md)
