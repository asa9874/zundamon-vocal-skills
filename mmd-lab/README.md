# 로컬 MMD 개발 환경

TypeScript로 PMX 모델과 VMD 모션을 불러오고, Bullet WASM으로 물리를 계산한 뒤 Playwright와 FFmpeg로 MP4를 만든다. 예제는 로봇의 뼈 모션, 스프링으로 연결한 안테나, GSAP 카메라, GLSL·WGSL 바닥 효과, 합성 오디오를 사용한다. 설치 이후 렌더 검증은 브라우저의 외부 요청을 차단하고 로컬 빌드로 실행한다.

## 설치

Windows x64와 PowerShell 7에서 실행한다. Node.js 22.12 이상인 22 LTS 또는 24·26 LTS, npm, 일반 CPython 3.13 x64, `libx264`와 AAC 인코더를 제공하는 FFmpeg 및 `ffprobe`가 필요하다. 이 PC의 Node 22.18.0, npm 11.8.0, Python 3.13.6, FFmpeg 9.1 Essentials를 사용했다. 다른 PC에서는 동일한 런타임 계열을 사용하고, FFmpeg 9.1 Windows 빌드의 `bin`을 PATH에 추가한다. [Node.js 릴리스](https://nodejs.org/en/about/previous-releases) · [Python Windows 배포](https://www.python.org/downloads/windows/) · [FFmpeg Windows 빌드](https://ffmpeg.org/download.html#build-windows)

```powershell
cd mmd-lab
pwsh -File .\setup.ps1
```

스크립트는 `npm ci`로 JS 의존성을 설치하고, Playwright 버전에 해당하는 Chromium을 `.cache/playwright`에 받는다. Python 가상환경은 `.venv`에 만들고 Windows x64용 `requirements.lock`에 기록된 휠 해시와 모든 전이 의존성을 확인한다. PMX·VMD·WAV를 생성한 뒤 TypeScript 타입 검사와 Vite 빌드를 실행한다. 설치 다운로드에는 인터넷 연결이 필요하다. Python 실행 파일을 직접 지정하려면 `pwsh -File .\setup.ps1 -Python C:\Python313\python.exe`를 실행한다.

## 기술 스택과 호환성

2026-12-09 기준으로 공식 문서, GitHub 릴리스, npm 및 PyPI의 배포 메타데이터를 확인했다. npm 직접 의존성과 Python 분석 패키지는 아래 안정 버전으로 고정했다. Node 26과 Python 3.15는 최신 안정 계열이다. Windows x64 CPython 3.13용 휠과 기존 로컬 런타임으로 설치와 검증을 수행했다. [Node.js 릴리스](https://nodejs.org/en/about/previous-releases) · [Python 릴리스](https://www.python.org/doc/versions/)

| 구성 | 고정 버전과 사용 방식 |
| --- | --- |
| TypeScript · Vite | 7.0.2 · 8.4.2. Vite 배포본의 Node 지원 범위는 `^20.19.0 \|\| >=22.12.0`이며 이 프로젝트는 22·24·26 LTS를 대상으로 한다. [TypeScript 릴리스](https://github.com/microsoft/TypeScript/releases) · [Vite 문서](https://vite.dev/guide/) |
| Babylon.js · babylon-mmd | `@babylonjs/core` 9.39.0 · `babylon-mmd` 1.3.0. 설치본의 peer 범위 `^9.15.0`을 충족한다. [Babylon.js 릴리스](https://github.com/BabylonJS/Babylon.js/releases/tag/9.39.0) · [babylon-mmd 릴리스](https://github.com/noname0310/babylon-mmd/releases/tag/v1.3.0) |
| Bullet Physics WASM | babylon-mmd 1.3.0에 포함된 단일 스레드 `MmdWasmInstanceTypeSPR`와 `MmdWasmPhysics`. Vite가 패키지의 WASM 바이너리를 제공한다. [babylon-mmd WASM 런타임](https://noname0310.github.io/babylon-mmd/docs/reference/runtime/mmd-webassembly-runtime/) |
| GLSL · WGSL | WebGL2는 GLSL, WebGPU는 네이티브 WGSL을 사용한다. 예제는 브라우저에서 셰이더 변환기 다운로드 없이 동작한다. [Babylon.js WGSL 문서](https://doc.babylonjs.com/setup/support/webGPU/webGPUWGSL) |
| GSAP · Zod | 3.15.1 · 4.6.7. 일시 정지한 타임라인을 프레임 시간에 맞춰 평가하고, JSON 렌더 명령을 엄격한 스키마로 검증한다. [GSAP Timeline](https://gsap.com/docs/v3/GSAP/Timeline/) · [Zod 문서](https://zod.dev/) |
| librosa · NumPy · SciPy | 1.0.1 · 2.5.5 · 1.18.1. librosa의 전이 의존성인 Numba 0.68.1도 고정했다. 실제 분석 실행과 `pip check`를 통과했다. [librosa](https://pypi.org/project/librosa/1.0.1/) · [NumPy](https://pypi.org/project/numpy/2.5.5/) · [SciPy](https://pypi.org/project/scipy/1.18.1/) |
| Playwright · Chromium | 1.65.2 · Chromium 159.0.8154.6, 브라우저 리비전 1255. 전체 Chromium으로 헤드리스 검증을 실행한다. [Playwright 브라우저 설치](https://playwright.dev/docs/browsers) |
| FFmpeg · ffprobe | 9.1 Essentials에서 PNG 시퀀스와 WAV를 H.264/AAC MP4로 합성하고, 스트림과 디코딩을 확인했다. [FFmpeg 9.1 변경 내역](https://github.com/FFmpeg/FFmpeg/blob/master/Changelog) |

## 실행

```powershell
npm run dev
npm run probe
npm run verify -- --backend webgl
npm run verify -- --backend webgpu
.\.venv\Scripts\python.exe scripts/analyze.py
```

- `dev`에 표시된 주소에서 `Play preview`로 모션을 재생한다. 주소에 `?backend=webgpu`를 추가하면 WebGPU를 사용한다. 미리보기는 영상만 재생하고 오디오는 MP4 인코딩 단계에서 합성한다.
- `probe`는 WebGL2 렌더러, WebGPU 어댑터와 디바이스 생성 결과, Chromium의 GPU 기능 상태를 `out/gpu-default.json`에 기록한다. GPU를 사용할 수 없는 머신의 점검에는 `npm run probe -- --software`와 `npm run verify -- --backend webgl --software`로 Chromium의 SwiftShader 경로를 명시적으로 선택할 수 있다.
- `verify`는 기존 `dist/` 빌드를 사용한다. 소스 수정 후에는 `npm run build`를 먼저 실행한다. 실행마다 새 `out/<backend>-*/` 폴더에 PNG, `orbit.mp4`, `report.json`을 기록한다.
- `analyze.py`는 `out/audio-analysis.json`을 저장한다. `--motion-report <report.json 경로>`를 추가하면 캡처 시 기록한 VMD Root 위치에서 방향이 바뀐 시점을 찾고, 가까운 오디오 온셋과의 시간차를 계산한다.

[`render.example.json`](render.example.json)을 복사해 해상도, FPS, 백엔드, 물리 활성화를 변경할 수 있다. `npm run verify -- --command ./my-render.json`으로 실행한다. 해상도는 짝수 픽셀 단위이고 FPS는 24, 30, 60을 지원한다. VMD 키 시간은 30fps이며 물리는 120Hz로 순차 계산한다. 프레임 번호가 VMD, 카메라, 셰이더의 평가 시간을 결정한다.

## 검증 결과

| 항목 | 결과 |
| --- | --- |
| GPU | Intel Arc 140V, 드라이버 32.0.101.8626. WebGL2는 ANGLE/D3D11을 사용했고, WebGPU는 Intel `xe-2lpg` 비폴백 어댑터에서 디바이스 생성에 성공했다. SwiftShader에서도 두 API를 초기화했고 WebGL2로 MP4까지 생성했다. |
| PMX · VMD | 뼈 3개, 재질 3개, 강체 2개, 조인트 1개를 읽었다. VMD 15프레임에서 Root가 X축으로 약 0.68 이동했다. |
| Bullet · GSAP | 물리를 켠 실행과 끈 대조 실행에서 Root 이동은 일치했고, 안테나 뼈 변환 행렬은 달라졌다. GSAP 카메라의 각도 변화도 확인했다. |
| GLSL · WGSL | 두 셰이더가 각각 WebGL2와 WebGPU에서 바닥 그리드 및 펄스를 렌더링했다. PNG의 색상과 프레임 간 이미지 변화를 확인했다. |
| Playwright · FFmpeg | 두 백엔드 모두 640×360, 30fps, 120 PNG 프레임과 4초 길이의 H.264/AAC MP4를 생성했다. `ffprobe` 스트림 검사와 FFmpeg 디코딩을 통과했다. 인코딩은 CPU의 `libx264`를 사용한다. |
| Python | 22,050Hz 합성 오디오에서 첫 박자 이후 온셋 7개를 검출했다. 추정 템포는 120.19 BPM이다. VMD Root가 방향을 바꾼 네 시점은 가까운 검출 온셋과 7.8–12.0ms 차이였다. |

Vite 개발 서버의 미리보기 재생도 두 백엔드에서 확인했다. WebGPU는 360×640, 24fps에서 96프레임, WebGL2는 640×360, 60fps에서 240프레임의 MP4 출력도 통과했다. 빌드는 완료되며 Vite가 Babylon.js와 MMD 코드가 포함된 큰 JS 청크에 대해 경고를 출력한다.

## 예제 확장 지점과 에셋

- [`src/scene.ts`](src/scene.ts)는 PMX/VMD 교체, 카메라 타임라인, 단계별 렌더링을 시작하는 위치다. [`src/command.ts`](src/command.ts)는 제작 명령의 최소 스키마다.
- [`src/stage.frag.glsl`](src/stage.frag.glsl)과 [`src/stage.frag.wgsl`](src/stage.frag.wgsl)은 같은 바닥 효과를 각 백엔드에서 구현한다.
- [`scripts/fixtures.py`](scripts/fixtures.py)가 `orbit.pmx`, `orbit.vmd`, `pulse.wav`를 매번 생성한다. 모두 이 저장소의 원본 합성 에셋이며 [MIT 라이선스](../LICENSE)로 이용 및 재배포할 수 있다. 다른 PMX·VMD·음원을 추가할 때는 해당 에셋이 영상 제작과 배포를 허용하는지 확인한다.

## 즌다몬 춤 예제 · Bean Step

QUAPPA-EL의 무료 팬메이드 PMX `EL-FPr240 v1.0.5`를 사용한다. 캐릭터 권리는 동북 즌코·즌다몬 프로젝트(SSS LLC.)에 있다. 동봉된 `readme.pdf` 제5조와 캐릭터 가이드라인에 따라 비상업 팬 영상으로 제작했다. 영상에 모델러와 캐릭터 권리자를 표기했다. PMX·텍스처는 로컬 `.cache/zundamon/`에 두며 Playwright가 이 예제를 캡처할 때만 읽는다. [제작자 배포 페이지](https://www.quappael.com/distribute-fanfiction) · [캐릭터 이용 가이드라인](https://zunko.jp/guideline.html)

설치 후 제작자 페이지에서 `EL-FPr240_v1_0_5.zip`을 내려받아 `mmd-lab/.cache/quappa-zundamon.zip`에 저장한다. `mmd-lab/`에서 아래 명령을 실행하면 배포본의 SHA-256을 확인하고 VMD와 WAV를 작성한다.

```powershell
.\.venv\Scripts\python.exe scripts/zundamon.py .cache/quappa-zundamon.zip
npm run build
npm run dance
```

8초, 120 BPM에 맞춰 발 IK 스텝, 팔과 손목, 표정 모프를 VMD에 담았다. Bullet WASM은 귀와 의상에 연결된 강체를 계산한다. 타임라인 카메라와 함께 1280×720, 30fps H.264/AAC로 출력하며, 결과는 `out/zundamon-webgl-*/`에 `zundamon-bean-step.mp4`와 `bean-step.vmd`로 저장된다.
