# 즌다몬 장르별 가창 비교 영상

[원본 비교 음원](../performance-demos/README.md#장르별-비교) · [측정 결과와 한계](../performance-demos/results.ko.md) · [스킬 사용법](../zundamon-vocal-performance/SKILL.md)

각 장르에서 무반주와 반주 포함 비교를 차례로 보여 준다. 각 화면은 A(기존 제작 방식)를 먼저 들려주고, 짧은 간격을 둔 다음 B(가창 스킬 적용)를 들려준다. 두 파형은 원본 MP3를 48 kHz PCM으로 디코딩한 뒤 시간 구간별 최소·최대 진폭으로 그린다. 한 화면의 두 파형은 시간축과 진폭 스케일을 공유한다.

화면 하단의 수치는 B 연출을 기록한 [결정 파일](../performance-demos/decisions-b.json), 곡별 분석의 실제 적용값과 제한 기록을 함께 사용한다. 모음–박 편차와 음정 오차는 악보를 기준으로 측정한 값이다.

| 시작 | 장르 |
| --- | --- |
| 00:00.0 | J-POP |
| 01:05.5 | Anime Pop |
| 02:09.1 | Denpa Song |
| 03:14.6 | Ballad |
| 04:18.7 | J-ROCK |
| 05:24.1 | Jazz |
| 06:27.8 | R&B |

## 열기와 렌더링

Node.js와 FFmpeg가 설치된 상태에서 이 폴더에서 실행한다.

[공식 일러스트 배포 페이지](https://zunko.jp/con_illust.html#illust_00400)에서 이용 조건을 확인하고 즌다몬 일러스트를 `public/zundamon.png`에 둔다.

```powershell
npm ci
npm run prepare-data
npm run dev
npm run render
```

Studio에서 `GenreComparisons`를 연다. 1920×1080, 60fps, H.264/AAC MP4는 `out/zundamon-genre-comparison.mp4`에 저장된다.

## 비교 음원 추가

1. `../performance-demos/genres/<slug>/`에 기존 형식과 같은 `score.json`, `analysis.json`, 무반주·반주 A/B MP3 쌍을 넣는다.
2. [장르 데이터](data/genres.json)에 `slug`와 화면 하단에 표시할 기술 설명 세 줄을 추가한다.
3. `npm run prepare-data`를 실행하면 음원과 파형을 다시 가져온다. [비교 컴포넌트](src/Composition.tsx)의 재생 화면과 길이는 음원 데이터에 맞춰 바뀐다.

## 크레딧

- 음성 **VOICEVOX:ずんだもん**. [저장소 음원 크레딧](../docs/LICENSES.md)
- 캐릭터 이미지 **© SSS LLC**, 캐릭터 디자인 **江戸村ににこ**. [공식 일러스트 배포](https://zunko.jp/con_illust.html#illust_00400) · [사용 가이드라인](https://zunko.jp/guideline.html)
- 영상 구현은 [Remotion 공식 Agent Skills](https://www.remotion.dev/docs/agents/skills)를 사용했다.
