# 즌다몽 보컬 Skill

[English](README.md) · [샘플 모음](samples/README.md) · [MIT 라이선스](LICENSE) · [음원 이용 조건과 크레딧](docs/LICENSES.md)

로컬 VOICEVOX로 즌다몽 일본어 가창을 만들고, 보컬을 믹싱하거나 대사에 특수효과를 적용한다.

[조교 전후 MP3](#조교-전후-mp3) · [변조·특수효과 MP3](#변조특수효과-mp3) · [사용 가이드](#사용-가이드)

## 조교 전후 MP3

같은 가사와 멜로디를 기본 가창과 조교 버전으로 들어볼 수 있다. 한 버전은 약 7초다.

- [15가지 분위기 연속 비교 MP3](samples/before-after.mp3)에서는 각 분위기의 기본 가창과 조교 버전이 차례로 나온다.
- [Natural 3단계 MP3](humanized/natural-compare.mp3)와 [Ballad 3단계 MP3](humanized/ballad-compare.mp3)는 각각 약 22초다. **기본 → 기존 조교 → 강한 조교** 순서로 듣고 음이 들어오는 순간과 긴 끝음의 비브라토를 비교해 보자.

| 분위기 | 조교 전 | 조교 후 | 들어볼 차이 |
| --- | --- | --- | --- |
| Natural | [기본 MP3](samples/01-natural/original.mp3) | [조교 MP3](samples/01-natural/tuned.mp3) | 음이 내려올 때 힘을 빼는 느낌과 차분한 끝음 |
| Kawaii | [기본 MP3](samples/02-kawaii/original.mp3) | [조교 MP3](samples/02-kawaii/tuned.mp3) | 음이 시작될 때 톡 튀는 강세 |
| Lazy | [기본 MP3](samples/03-lazy/original.mp3) | [조교 MP3](samples/03-lazy/tuned.mp3) | 낮은 음역에서 느리게 가라앉는 모음 |
| Cozy | [기본 MP3](samples/04-cozy/original.mp3) | [조교 MP3](samples/04-cozy/tuned.mp3) | 부드럽게 이어지는 음과 끝음 |
| Happy | [기본 MP3](samples/05-happy/original.mp3) | [조교 MP3](samples/05-happy/tuned.mp3) | 밝게 올라가는 선율과 높은 음의 강세 |
| Energetic | [기본 MP3](samples/06-energetic/original.mp3) | [조교 MP3](samples/06-energetic/tuned.mp3) | 짧고 힘 있는 진입과 후반 상승 |
| Emotional | [기본 MP3](samples/07-emotional/original.mp3) | [조교 MP3](samples/07-emotional/tuned.mp3) | 길게 끄는 모음의 후반에 커지는 강세 |
| Sad | [기본 MP3](samples/08-sad/original.mp3) | [조교 MP3](samples/08-sad/tuned.mp3) | 하강하는 선율과 가라앉는 끝음 |
| Ballad | [기본 MP3](samples/09-ballad/original.mp3) | [조교 MP3](samples/09-ballad/tuned.mp3) | 길게 이어지는 모음과 종지의 여운 |
| Dreamy | [기본 MP3](samples/10-dreamy/original.mp3) | [조교 MP3](samples/10-dreamy/tuned.mp3) | 넓은 음정 도약과 떠 있는 듯한 끝음 |
| Dramatic | [기본 MP3](samples/11-dramatic/original.mp3) | [조교 MP3](samples/11-dramatic/tuned.mp3) | 낮은 시작에서 후반 절정으로 올라가는 흐름 |
| Playful | [기본 MP3](samples/12-playful/original.mp3) | [조교 MP3](samples/12-playful/tuned.mp3) | 번갈아 솟고 가라앉는 음의 움직임 |
| Anime Pop | [기본 MP3](samples/13-anime-pop/original.mp3) | [조교 MP3](samples/13-anime-pop/tuned.mp3) | 위로 치고 올라가는 후크와 긴 끝음 |
| Denpa | [기본 MP3](samples/14-denpa/original.mp3) | [조교 MP3](samples/14-denpa/tuned.mp3) | 짧은 음이 빠르게 반복될 때의 강세 |
| Vocaloid | [기본 MP3](samples/15-vocaloid/original.mp3) | [조교 MP3](samples/15-vocaloid/tuned.mp3) | 또렷한 음정과 끝부분에 들어오는 비브라토 |

## 변조·특수효과 MP3

효과마다 어울리는 일본어 대사나 짧은 멜로디를 따로 만들었다. 각 행의 원본과 변조 후는 동일한 VOICEVOX 가창·대사에서 나온 한 쌍이며 청취 음량을 맞췄다. **♪**는 가창이다.

| 효과 | 대사 또는 가사 | 원본 | 변조 후 | 들어볼 차이 |
| --- | --- | --- | --- | --- |
| 거인 | 「ここは我が山だ。小さき旅人よ、通りたければ名を名乗るのだ！」 | [원본 MP3](vocal-fx-demos/scenes/giant/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/giant/effect.mp3) | 음과 포먼트가 함께 내려가 크고 묵직하게 들린다. |
| 하이톤 | 「わっ、どんぐり見つけた！ この帽子、ぼくにぴったりなのだ！」 | [원본 MP3](vocal-fx-demos/scenes/chipmunk/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/chipmunk/effect.mp3) | 음과 포먼트가 함께 올라가 작고 가늘게 들린다. |
| 포먼트 변조 | 「あいうえお。ふしぎな仮面をかぶったら、ぼくの声が変わったのだ。」 | [원본 MP3](vocal-fx-demos/scenes/formant/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/formant/effect.mp3) | 멜로디 높이는 대체로 유지하면서 음색이 어두워진다. |
| 보코더 | 「ビー。ずんだロボ、起動完了。枝豆を三粒、補給してください。」 | [원본 MP3](vocal-fx-demos/scenes/vocoder/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/vocoder/effect.mp3) | 고정 음정의 신스가 가사에 맞춰 말하는 듯하다. |
| 링 모듈레이션 | 「ガガッ。金属炉、臨界寸前。冷却弁を、今すぐ開けるのだ！」 | [원본 MP3](vocal-fx-demos/scenes/ring/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/ring/effect.mp3) | 자음과 모음에 금속성 떨림이 붙는다. |
| 속삭임풍 | 「しーっ。足音がするのだ。宝箱のことは、ふたりだけの秘密なのだ。」 | [원본 MP3](vocal-fx-demos/scenes/whisper/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/whisper/effect.mp3) | 가사 리듬을 따라 숨소리 같은 질감이 남는다. |
| 유령 | 「うふふふ。ずんだ幽霊なのだ。今夜は、おどかしに来たのだ。」 | [원본 MP3](vocal-fx-demos/scenes/ghost/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/ghost/effect.mp3) | 웃음과 첫마디 앞에서 잔향이 차오르고 목소리가 높고 멀게 바뀐다. |
| 방송 진행자 | 「さあ始まりました、ずんだナイト！ 今夜も枝豆の時間なのだ！」 | [원본 MP3](vocal-fx-demos/scenes/announcer/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/announcer/effect.mp3) | 살짝 낮고 단단한 목소리가 앞쪽으로 모인다. |
| 전화기·라디오 | 「もしもし、こちら古い受信機。聞こえたら、ダイヤルはそのままなのだ。」 | [원본 MP3](vocal-fx-demos/scenes/radio/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/radio/effect.mp3) | 저음과 고음이 줄고 거친 중음이 남는다. |
| 무전기 송수신 | 「こちら枝豆一号。入口に着いたのだ。異常なし、どうぞ。」 | [원본 MP3](vocal-fx-demos/scenes/walkie/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/walkie/effect.mp3) | 송수신 때 짧게 삑 소리가 나고 목소리 사이로 잡음이 섞인다. |
| 장내 방송 | 「ご案内します。三番線に、ずんだ行きの急行列車がまいります。」 | [원본 MP3](vocal-fx-demos/scenes/pa-speaker/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/pa-speaker/effect.mp3) | 확성기처럼 거친 목소리 뒤에 멀리 떨어진 반사음이 들린다. |
| 문 너머 | 「おーい、ドアの向こうだよ！ 鍵をそっちに置いたのだ！」 | [원본 MP3](vocal-fx-demos/scenes/behind-door/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/behind-door/effect.mp3) | 고음과 자음이 약해져 닫힌 문 건너에서 들리는 듯하다. |
| 수중 | 「ぶくぶく。海の底で、光る枝豆を見つけたのだ。」 | [원본 MP3](vocal-fx-demos/scenes/underwater/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/underwater/effect.mp3) | 먹먹한 목소리의 밝기가 물결처럼 변한다. |
| 헬멧 내부 | 「宇宙服、密閉よし。酸素よし。これより船の外に出るのだ。」 | [원본 MP3](vocal-fx-demos/scenes/helmet/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/helmet/effect.mp3) | 가까운 목소리에 작은 통 같은 짧은 울림이 붙는다. |
| 검열음 | 「秘密の合言葉は……まめパンチ。って、言っちゃったのだ！」 | [원본 MP3](vocal-fx-demos/scenes/censor/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/censor/effect.mp3) | 합성한 암호 문구 「まめパンチ」만 삐 소리로 바뀐다. |
| 핑퐁 딜레이 | 「こっち！ ……そっち！ ……ほら、声を追いかけるのだ！」 | [원본 MP3](vocal-fx-demos/scenes/ping-pong/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/ping-pong/effect.mp3) | 같은 음절이 왼쪽과 오른쪽에서 번갈아 돌아온다. |
| 대형 홀 | 「この大聖堂に、ずんだの祝福を！ ああ……」 | [원본 MP3](vocal-fx-demos/scenes/hall/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/hall/effect.mp3) | 음이 끝난 뒤 넓은 스테레오 잔향이 길게 남는다. |
| 리버스 리버브 | 「静かに。……目覚めよ、枝豆の精霊！」 | [원본 MP3](vocal-fx-demos/scenes/reverse/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/reverse/effect.mp3) | 「目覚めよ」가 나오기 직전 잔향이 먼저 차오른다. |
| 비트크러시 | 「ピコッ！ ずんだクエスト、ステージクリア！ コインを拾うのだ！」 | [원본 MP3](vocal-fx-demos/scenes/bitcrush/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/bitcrush/effect.mp3) | 옛 게임기처럼 각지고 자글거리는 소리가 난다. |
| 오래된 테이프 | 「これは昔のカセット。夏の庭で、みんなと遊んだ日の声なのだ。」 | [원본 MP3](vocal-fx-demos/scenes/tape/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/tape/effect.mp3) | 음이 천천히 흔들리고 고음이 둥글어진다. |
| 통신 끊김 | 「映像が乱れているのだ。聞こえる？ 今から座標を送るのだ！」 | [원본 MP3](vocal-fx-demos/scenes/broken-signal/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/broken-signal/effect.mp3) | 음이 불규칙하게 빠지고 일부 음절이 짧게 반복된다. |
| 카툰 떨림 | 「うわわわっ、足がー！ 床がつるつるなのだー！」 | [원본 MP3](vocal-fx-demos/scenes/cartoon-wobble/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/cartoon-wobble/effect.mp3) | 음높이가 크게 출렁여 캐릭터가 휘청이는 듯하다. |
| 좌우 이동 | 「右へ、左へ！ ぼくはどこだ？ こっちなのだー！」 | [원본 MP3](vocal-fx-demos/scenes/auto-pan/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/auto-pan/effect.mp3) | 헤드폰에서 목소리가 좌우로 오가는 게 들린다. |
| 재생 정지 | 「それじゃ最後のナンバー、ずんだダンスをどうぞー！」 | [원본 MP3](vocal-fx-demos/scenes/vinyl-stop/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/vinyl-stop/effect.mp3) | 마지막 소절의 속도와 음높이가 함께 떨어지며 멈춘다. |
| 음성 동결 | ♪ 「ときよ、とまれー」 | [원본 MP3](vocal-fx-demos/scenes/freeze/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/freeze/effect.mp3) | 「とまれー」의 마지막 모음이 길게 고정된다. |
| 음성 역재생 | 「まめよ、めざめよ。ずんだの扉よ、ひらくのだ。」 | [원본 MP3](vocal-fx-demos/scenes/reverse-voice/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/reverse-voice/effect.mp3) | 음절과 멜로디가 거꾸로 흘러간다. |
| 스테레오 코러스 | ♪ 「そらへ うたおう」 | [원본 MP3](vocal-fx-demos/scenes/chorus/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/chorus/effect.mp3) | 살짝 다른 타이밍의 목소리가 양옆에서 출렁인다. |
| 옥타브 레이어 | ♪ 「まめの ちからよ」 | [원본 MP3](vocal-fx-demos/scenes/octaves/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/octaves/effect.mp3) | 위아래 옥타브가 동시에 붙어 목소리가 두꺼워진다. |
| 스터터 | ♪ 「ずんだ ビートで おどろう」 | [원본 MP3](vocal-fx-demos/scenes/stutter/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/stutter/effect.mp3) | 「ずんだビート」의 모음이 박자에 맞춰 끊기고 반복된다. |
| 무전기 + 비트크러시 + 딜레이 | 「未来のぼくから、最後の通信。ずんだの種を、忘れないで。」 | [원본 MP3](vocal-fx-demos/scenes/radio-echo/original.mp3) | [변조 후 MP3](vocal-fx-demos/scenes/radio-echo/effect.mp3) | 거친 무전기 질감이 좌우에서 반복된다. |

[대사·악보·효과 설정](vocal-fx-demos/scene-recipes.json) · [렌더링 검증](vocal-fx-demos/scenes/verification.json) · [같은 음성으로 만든 기존 비교 모음](vocal-fx-demos/README.md#미리듣기)

## 사용 가이드

| 원하는 작업 | 입력 | 사용 안내 |
| --- | --- | --- |
| 가창 합성·조교 | 멜로디와 모라 단위 일본어 가사 | [가창 조교 시작하기](zundamon-vocal-tuning/README.md) |
| 보컬 믹싱 | 보컬 WAV, 선택적으로 악보와 반주 | [보컬 믹싱 시작하기](zundamon-vocal-mixing/README.md) · [원본 → Clean → Bloom MP3](mixing-demos/dry-clean-bloom.mp3) |
| 음성 변조·특수효과 | 가창 또는 대사 WAV | [29가지 보컬 FX와 활용표](zundamon-vocal-effects/README.md) |

## 처음 실행하기

1. 위에서 할 작업을 골라 사용 안내의 설치 조건과 예제 명령을 확인한다.
2. Codex로 실행할 때는 해당 안내에 연결된 `SKILL.md`를 참조한다.
3. 렌더링 결과에서 WAV와 비교 MP3를 확인한다. 분위기별 음원, 영상용 대사, 믹싱 스템은 [샘플 모음](samples/README.md)에서 찾을 수 있다.

조교의 자료 조사와 검증 결과는 [가창 조교 연구 보고서](docs/RESEARCH.ko.md)에 정리했다. 믹싱과 FX의 설계·검증 기록은 각 사용 안내에서 열 수 있다.

**음성 크레딧 · VOICEVOX:ずんだもん**

MIT 라이선스는 자체 소프트웨어와 기술 문서에 적용됩니다. 샘플 음원, 대사·가사·멜로디, 외부 구성 요소는 각각의 이용 조건을 따릅니다. [라이선스 적용 범위와 음원 크레딧](docs/LICENSES.md)
