# 가상악기 렌더링

[English](README.en.md) · [악기 카탈로그](catalog.json) · [연주 샘플](demos/README.md) · [측정 결과](demos/validation.json) · [라이선스](LICENSES.md)

Song Project에 악기 이름과 연주 이벤트를 적으면 SF2, SFZ, VST3에서 48 kHz 스테레오 반주와 스템을 렌더링한다. 제작자가 음표, 타이밍, 벨로시티, 아티큘레이션과 음색을 직접 설계한다. 각 악기는 카탈로그에 등록된 제어만 받는다.

## Windows x64 환경 설치

Python 3.13.6 x64와 FFmpeg 9.1에서 검증했다. `ffmpeg`와 `ffprobe`를 PATH에 둔 뒤 저장소 루트에서 실행한다.

```powershell
python virtual-instruments/setup.py
python virtual-instruments/setup.py --verify
$vi = ".\virtual-instruments\.venv\Scripts\python.exe"
& $vi virtual-instruments/render_instruments.py list violin
```

설치 스크립트는 공식 배포본 12개의 SHA-256을 검증하고 `virtual-instruments/.assets/`에 풀어 놓는다. Python 패키지는 프로젝트의 `.venv/`에 설치한다. 기본 구성에는 관리자 설치, 로그인, 초기 인증 및 DAW 창을 여는 단계가 없다. 처음 설치할 때 악기 자료를 내려받을 인터넷 연결과 압축 파일을 포함한 디스크 공간이 필요하다. 라이브러리와 플러그인 바이너리는 Git에서 제외한다. [설치 버전과 출처](downloads.win-x64.json)

| 구성 요소 | 용도와 확인 범위 |
| --- | --- |
| FluidSynth 2.6.3 | SF2 샘플, 뱅크·프로그램, CC와 벤드를 오프라인으로 처리했다. |
| sfizz 1.2.3 | SFZ를 freewheeling 모드에서 읽었다. 피아노 페달, 현악기 키스위치와 CC1을 실제 파형으로 확인했다. 명령형 `sfizz_render.exe`도 배포본에 들어 있다. |
| DawDreamer 0.9.0 | Windows CPython 3.13 휠로 Surge XT 1.3.4의 VST3를 별도 프로세스에서 로드했다. 벤드, 필터 자동화 및 템포 변경을 테스트했다. |
| Mido 1.3.3 | MIDI를 읽고 쓴다. 템포·박자표와 MIDI 컨트롤을 보존한다. |
| pretty_midi 0.2.11 | 별도 설치해 출력 MIDI의 노트를 읽었다. 렌더러에서 사용하는 MIDI 입출력 라이브러리는 Mido다. |
| SoundFile 0.14.0, NumPy 2.2.6, SciPy 1.16.3, FFmpeg 9.1 | 스테레오 PCM 24비트 WAV, 수치 분석, MP3 인코딩과 음량·트루피크 측정에 사용했다. |

다른 운영체제에서는 각 렌더러의 해당 바이너리와 플러그인을 준비하고 새 카탈로그의 경로를 지정한다. 이 저장소에서 자동 설치와 렌더링을 함께 검증한 환경은 Windows x64다. Windows sfizz 1.2.3은 로컬 코드 페이지로 경로를 받으므로, 시스템 문자 집합에 없는 이름이 경로에 들어가면 라이브러리를 ASCII 경로로 옮기고 카탈로그를 수정한다.

## 연주와 렌더링

```powershell
& $vi virtual-instruments/render_instruments.py render virtual-instruments/demos/projects/j-pop.json --out my-render --strict
& $vi virtual-instruments/render_instruments.py midi phrase.mid --instrument grand-piano --out my-phrase
& $vi virtual-instruments/render_instruments.py midi arrangement.mid --map instruments.json --out my-arrangement
```

MIDI 매핑 파일은 `{"1:0": "grand-piano", "2:9": "acoustic-drums"}`처럼 작성한다. 키는 0부터 세는 MIDI 트랙 번호와 채널 번호다. Type 0/1 파일에서 템포, 박자표, 노트, CC, 벤드와 해당 프리셋의 키스위치를 가져온다. 구간마다 악기가 바뀌는 MIDI는 프로그램별 트랙으로 분리한다.

Song Project는 기존 `tempo_map`, `meter_map`, `tracks`, `notes`를 그대로 사용한다. 악기 트랙에 `"instrument": "violin"`을 지정한다. 기존 `patch`도 [카탈로그의 aliases](catalog.json)에서 매핑한다. 새 카탈로그는 `--catalog local-catalog.json`으로, 그 안의 상대 경로 기준은 `--asset-root PATH`로 지정한다.

| 원하는 제어 | 입력 |
| --- | --- |
| 음표, 스타트·종료, 강약 | `notes[]`의 `midi`, `start_beat`, `duration_beats`, `velocity`(0–1). 스트로크는 여러 줄의 시작점을 조금씩 다르게 적는다. |
| 프리셋 | `tracks[].instrument`에 카탈로그 ID를 넣는다. SF2는 뱅크·프로그램, SFZ는 패치 파일, VST3는 정규화된 초기 설정 또는 `.vstpreset`/DawDreamer 상태 파일을 쓴다. |
| 연주법 | `notes[].articulation`에 지원되는 이름을 지정하거나 `instrument_controls`에 `type: "keyswitch"`와 `midi`를 쓴다. 음표 직전에 같은 채널의 키스위치를 전달한다. |
| 페달·표현·모듈레이션 | `instrument_controls`에 `track`, `beat`, `type: "cc"`, `cc`, `value`(0–127). VPO 현악·관악 패치의 CC1은 볼륨을 바꾼다. |
| 피치 벤드 | `type: "bend"`, `value`(−8192–8191). 0이 원래 음높이이며 반음 범위는 악기 설정에 따른다. |
| VST 파라미터 | `type: "parameter"`, `parameter`(정확한 이름), `value`(0–1). 여러 `beat` 점을 직선으로 이어 자동화한다. 표준 MIDI와 함께 Song Project JSON을 보존한다. |
| 스템 레벨·팬·고정 지연 | `tracks[]`의 `gain`(선형), `gain_db`, `pan`(−1…1), `latency_ms`. VST는 플러그인이 보고한 고정 지연을 적용하며 `latency_ms`로 덮어쓸 수 있다. |

```json
{
  "instrument_controls": [
    {"track": "piano", "beat": 0, "type": "cc", "cc": 64, "value": 127},
    {"track": "piano", "beat": 3.75, "type": "cc", "cc": 64, "value": 0},
    {"track": "violin", "beat": 7.75, "type": "keyswitch", "midi": 41},
    {"track": "pad", "beat": 8, "type": "parameter", "parameter": "A Filter 1 Cutoff", "value": 0.63}
  ]
}
```

출력은 `backing.wav`, `backing.mp3`, `arrangement.mid`, `stems/*.wav`, `midi/*.mid`, `render.json`이다. 스템은 같은 프레임 길이와 시작점을 가지며, 같은 마스터 게인을 사용해 합산하면 반주가 된다. 이 렌더러의 MIDI는 WAV와 위치가 맞도록 앞 여백을 포함한다. 합본 MIDI의 한 포트는 최대 15개 멜로디 채널을 쓰며 드럼은 포트별 10번 채널을 사용한다. 같은 음높이가 같은 채널에서 겹치면 뒤의 재타격이 유지되도록 앞 음의 종료 시점을 정리하고 그 횟수를 기록한다. `--strict`는 연주 시작 근처에 신호가 없는 경우 오류를 낸다. 느린 샘플 어택 자체는 고정 플러그인 지연과 별개다.

## VOICEVOX와 연결

```powershell
& $vi zundamon-composition/scripts/render_song.py virtual-instruments/demos/projects/j-pop.json --backing my-render/backing.wav --out singer-mix
```

반주와 가창은 같은 Song Project와 앞 여백을 쓴다. VOICEVOX를 실행해 둔 뒤 이 명령을 실행하거나 `--engine-exe`를 지정한다. 가창, 이펙트 및 믹싱은 기존 파이프라인을 사용한다. 기존 작곡 렌더러는 같은 CLI에서 `--backing`을 생략하면 내장 오디션 방식으로 동작한다.

## 재현과 검증

```powershell
& $vi virtual-instruments/demos/build.py
& $vi -m unittest discover -s tests
```

개별 샘플과 반주 재생 파일은 [데모 표](demos/README.md)에 있다. 마지막 보컬 믹스 및 측정 결과까지 재현하는 명령도 같은 페이지에서 찾을 수 있다.
