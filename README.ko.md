# 즌다몽 보컬 Skill

[English](README.md) · [샘플 모음](samples/README.md) · [MIT 라이선스](LICENSE) · [음원 이용 조건과 크레딧](docs/LICENSES.md)

로컬 VOICEVOX로 즌다몽의 일본어 대화와 노래를 만든다. 작곡·작사, 가상악기 편곡, 가창 연출, 보컬 믹싱과 효과를 지원한다.

이 저장소는 프로젝트 개발을 마무리한 최종 통합본이다. 기존 도구와 데모, 이후 제작한 J-POP 편곡 스킬과 참고자료를 한곳에 모았다. [제작 참고자료](research/phase-1/README.md) · [프로젝트 보존 기록과 실험](docs/V1-ARCHIVE.md)

[작곡·작사 완성곡](songwriting-demos/README.md) · [가창 연출 비교](#가창-연출-비교) · [노멀·츤츤 1분 음원](#노멀츤츤-1분-음원) · [변조·특수효과 MP3](#변조특수효과-mp3) · [사용 가이드](#사용-가이드)

## 작곡·작사 완성곡

멜로디·화성·편곡과 일본어 가사를 공통 Song Project에서 작성하고 VOICEVOX 가창으로 연결한다. 일곱 장르에서 작곡, 작사, 통합 창작을 각각 약 90초짜리 완성곡으로 비교할 수 있다. [A/B MP3, 작사 번역, MIDI와 스템](songwriting-demos/README.md)

## 가창 연출 비교

LLM이 악보, 일본어 가사와 반주를 읽고 가창 타이밍, 음의 끝, 구절 사이 여백과 강약을 설계하는 스킬이다. 오리지널 7곡의 스킬 사용 전후를 각각 무반주와 같은 반주로 들을 수 있다. [장르별 A/B MP3 28개, MIDI와 기능별 비교](performance-demos/README.md) · [정량 검증](performance-demos/results.ko.md)

## 노멀·츤츤 1분 음원

마메(ノーマル)와 츤(ツンツン)은 즌다몽의 두 공식 음성을 쓴 별개 인물이다. 두 음원은 각각 1분이다.

| 작품 | 듣기 | 구성 |
| --- | --- | --- |
| 달맞이 방송국 문 소동 | [2인 대화 MP3](zundamon-duo-demos/dialogue.mp3) | 라디오·문 너머·무전기·장내 방송 등으로 장면을 구분했다. |
| 달까지 닿아라 | [무반주 듀엣 MP3](zundamon-duo-demos/duet-acapella.mp3) | 두 사람이 한 소절씩 주고받다가 후렴에서 2성으로 부른다. |

[대본·가사와 재생 시간표](zundamon-duo-demos/README.md)

## 변조·특수효과 MP3

일반 대화 18쌍과 노래 5쌍을 각각 비교할 수 있다. 같은 행의 원본과 효과 적용본은 같은 VOICEVOX 대사나 가창을 사용했고, 듣는 음량을 맞췄다.

### 일반 대화 FX

| 분류 | 효과 | 대사 또는 가사 | 원본 | 효과 적용 | 들어볼 차이 |
| --- | --- | --- | --- | --- | --- |
| 음성 변조 | 익명 인터뷰 음성 모자이크 | 「匿名でお願いします。あの日、裏口の明かりがついていたんです。」 | [원본 MP3](vocal-fx-demos/scenes/anonymous-voice/original.mp3) | [효과 MP3](vocal-fx-demos/scenes/anonymous-voice/effect.mp3) | 낮아진 음과 공명으로 익명 제보자나 증언자의 방송 인터뷰를 연출한다. |
| 음성 변조 | 헬륨 목소리 | 「あれっ、ぼくの声、こんなに高かったっけ？ もう一回しゃべるのだ！」 | [원본 MP3](vocal-fx-demos/scenes/helium/original.mp3) | [효과 MP3](vocal-fx-demos/scenes/helium/effect.mp3) | 헬륨을 마신 듯 목소리가 가늘고 높아지는 장면에 쓴다. |
| 음성 변조 | 로봇 목소리 | 「ビー。ずんだロボ、起動完了。枝豆を三粒、補給してください。」 | [원본 MP3](vocal-fx-demos/scenes/robot-voice/original.mp3) | [효과 MP3](vocal-fx-demos/scenes/robot-voice/effect.mp3) | 일정한 음정의 기계음이 말 모양을 따라가 로봇 대사나 기계 응답에 어울린다. |
| 특수효과 | 전화기·라디오 | 「もしもし、こちら古い受信機。聞こえたら、ダイヤルはそのままなのだ。」 | [원본 MP3](vocal-fx-demos/scenes/radio/original.mp3) | [효과 MP3](vocal-fx-demos/scenes/radio/effect.mp3) | 저음과 고음이 줄고 거친 중음이 남는다. |
| 특수효과 | 무전기 송수신 | 「こちら枝豆一号。入口に着いたのだ。異常なし、どうぞ。」 | [원본 MP3](vocal-fx-demos/scenes/walkie/original.mp3) | [효과 MP3](vocal-fx-demos/scenes/walkie/effect.mp3) | 송수신 때 짧게 삑 소리가 나고 목소리 사이로 잡음이 섞인다. |
| 특수효과 | 장내 방송 | 「ご案内します。三番線に、ずんだ行きの急行列車がまいります。」 | [원본 MP3](vocal-fx-demos/scenes/pa-speaker/original.mp3) | [효과 MP3](vocal-fx-demos/scenes/pa-speaker/effect.mp3) | 확성기처럼 거친 목소리 뒤에 멀리 떨어진 반사음이 들린다. |
| 특수효과 | 학교 방송 스피커 | 「校内放送です。落とし物の水筒を、職員室まで取りに来てください。」 | [원본 MP3](vocal-fx-demos/scenes/school-speaker/original.mp3) | [효과 MP3](vocal-fx-demos/scenes/school-speaker/effect.mp3) | 낡은 교내 스피커처럼 중음이 좁고 큰 음절이 살짝 찢어지는 복도·교실 방송에 쓴다. |
| 특수효과 | 문 너머 | 「おーい、ドアの向こうだよ！ 鍵をそっちに置いたのだ！」 | [원본 MP3](vocal-fx-demos/scenes/behind-door/original.mp3) | [효과 MP3](vocal-fx-demos/scenes/behind-door/effect.mp3) | 고음과 자음이 약해져 닫힌 문 건너에서 들리는 듯하다. |
| 특수효과 | 수중 | 「ぶくぶく。海の底で、光る枝豆を見つけたのだ。」 | [원본 MP3](vocal-fx-demos/scenes/underwater/original.mp3) | [효과 MP3](vocal-fx-demos/scenes/underwater/effect.mp3) | 먹먹한 목소리의 밝기가 물결처럼 변한다. |
| 특수효과 | 헬멧 내부 | 「宇宙服、密閉よし。酸素よし。これより船の外に出るのだ。」 | [원본 MP3](vocal-fx-demos/scenes/helmet/original.mp3) | [효과 MP3](vocal-fx-demos/scenes/helmet/effect.mp3) | 가까운 목소리에 작은 통 같은 짧은 울림이 붙는다. |
| 특수효과 | 검열음 | 「秘密の合言葉は……まめパンチ。って、言っちゃったのだ！」 | [원본 MP3](vocal-fx-demos/scenes/censor/original.mp3) | [효과 MP3](vocal-fx-demos/scenes/censor/effect.mp3) | 합성한 암호 문구 「まめパンチ」만 삐 소리로 바뀐다. |
| 특수효과 | 비트크러시 | 「ピコッ！ ずんだクエスト、ステージクリア！ コインを拾うのだ！」 | [원본 MP3](vocal-fx-demos/scenes/bitcrush/original.mp3) | [효과 MP3](vocal-fx-demos/scenes/bitcrush/effect.mp3) | 옛 게임기처럼 각지고 자글거리는 소리가 난다. |
| 특수효과 | 전화 통화 끊김 | 「もしもし？ 聞こえる？ 電波が悪いから、あとでかけ直すのだ。」 | [원본 MP3](vocal-fx-demos/scenes/phone-dropouts/original.mp3) | [효과 MP3](vocal-fx-demos/scenes/phone-dropouts/effect.mp3) | 전화 신호가 불안정해 음절 중간이 잠깐씩 끊기는 통화 장면에 쓴다. |
| 특수효과 | 좌우 이동 | 「右へ、左へ！ ぼくはどこだ？ こっちなのだー！」 | [원본 MP3](vocal-fx-demos/scenes/auto-pan/original.mp3) | [효과 MP3](vocal-fx-demos/scenes/auto-pan/effect.mp3) | 헤드폰에서 목소리가 좌우로 오가는 게 들린다. |
| 특수효과 | 라디오 + 비트크러시 + 딜레이 | 「未来のぼくから、最後の通信。ずんだの種を、忘れないで。」 | [원본 MP3](vocal-fx-demos/scenes/radio-echo/original.mp3) | [효과 MP3](vocal-fx-demos/scenes/radio-echo/effect.mp3) | 거친 라디오 질감이 좌우에서 반복된다. |
| 특수효과 | 핑퐁 딜레이 | 「こっち！ ……そっち！ ……ほら、声を追いかけるのだ！」 | [원본 MP3](vocal-fx-demos/scenes/ping-pong/original.mp3) | [효과 MP3](vocal-fx-demos/scenes/ping-pong/effect.mp3) | 같은 음절이 왼쪽과 오른쪽에서 번갈아 돌아온다. |
| 특수효과 | 대형 홀 | 「この大聖堂に、ずんだの祝福を！ ああ……」 | [원본 MP3](vocal-fx-demos/scenes/hall/original.mp3) | [효과 MP3](vocal-fx-demos/scenes/hall/effect.mp3) | 음이 끝난 뒤 넓은 스테레오 잔향이 길게 남는다. |
| 특수효과 | 재생 정지 | 「それじゃ最後のナンバー、ずんだダンスをどうぞー！」 | [원본 MP3](vocal-fx-demos/scenes/vinyl-stop/original.mp3) | [효과 MP3](vocal-fx-demos/scenes/vinyl-stop/effect.mp3) | 마지막 대사의 속도와 음높이가 함께 떨어지며 멈춘다. |

### 노래 FX

| 분류 | 효과 | 가사 | 원본 | 효과 적용 | 들어볼 차이 |
| --- | --- | --- | --- | --- | --- |
| 화음 편곡 | 2성 화음 | 「あさの ひかり きみへ とどく ほら あさ」 | [원본 MP3](vocal-fx-demos/singing/harmony/original.mp3) | [효과 MP3](vocal-fx-demos/singing/harmony/effect.mp3) | 리드 아래에 코드에 맞춰 움직이는 성부가 붙는다. |
| 화음 편곡 | 후렴 3성 화음 | 「ひとりの こえが みんなの うたに」 | [원본 MP3](vocal-fx-demos/singing/three-part/original.mp3) | [효과 MP3](vocal-fx-demos/singing/three-part/effect.mp3) | 첫 구절 뒤 위·아래 성부가 좌우에서 합류한다. |
| 보컬 편곡 | 콜 앤 리스폰스 | 「ねえ きこえる？」 → 「きこえるよ」 | [원본 MP3](vocal-fx-demos/singing/response/original.mp3) | [효과 MP3](vocal-fx-demos/singing/response/effect.mp3) | 리드가 쉬는 시간에 다른 가사와 선율이 답한다. |
| 공간·리듬 FX | 구절 끝 딜레이 | 「よるを こえて、きみに とどけ」 | [원본 MP3](vocal-fx-demos/singing/delay-throw/original.mp3) | [효과 MP3](vocal-fx-demos/singing/delay-throw/effect.mp3) | 끝말만 점8분음표 간격으로 반복된다. |
| 공간·리듬 FX | 보컬 플레이트 | 「ゆきの あした、ひかりが さす」 | [원본 MP3](vocal-fx-demos/singing/plate/original.mp3) | [효과 MP3](vocal-fx-demos/singing/plate/effect.mp3) | 롱톤 뒤로 밝은 스테레오 잔향이 퍼진다. |

[대화 대본·검증](vocal-fx-demos/README.md#일반-대화) · [노래 FX 이론·검증](zundamon-singing-effects/references/research.md)

## 사용 가이드

| 원하는 작업 | 입력 | 사용 안내 |
| --- | --- | --- |
| 작곡 | 창작 요구사항, 기존 가사 또는 악보 | [작곡 스킬](zundamon-composition/SKILL.md) · [Song Project와 MIDI](zundamon-composition/references/song-project.md) |
| J-POP 편곡 | 멜로디, 코드, 보컬 또는 Song Project | [편곡 스킬](zundamon-arrangement/SKILL.md) · [악기별 역할과 연주](zundamon-arrangement/references/instrument-parts.md) |
| 가상악기 반주 | Song Project 또는 MIDI | [설치·렌더링](virtual-instruments/README.md) · [개별 악기·J-POP 데모](virtual-instruments/demos/README.md) |
| 일본어 작사 | 창작 요구사항 또는 멜로디 | [작사 스킬](zundamon-lyric-writing/SKILL.md) · [모라와 음표 정렬](zundamon-lyric-writing/references/text-setting.md) |
| 가창 연출 | 모라 단위 가창 악보, 선택적으로 반주 | [가창 연출 스킬](zundamon-vocal-performance/SKILL.md) · [파라미터와 실행 방법](zundamon-vocal-performance/references/parameters.md) |
| 보컬 믹싱 | 보컬 WAV, 선택적으로 악보·반주·보컬 스템 | [보컬 믹싱 시작하기](zundamon-vocal-mixing/README.md) · [기존 믹스와 새 믹스 비교 MP3](mixing-demos/research/README.md) |
| 일반 대화 FX | 대사 WAV | [대화 효과와 사용법](zundamon-vocal-effects/README.md#일반-대화) · [대화 FX Skill](zundamon-dialogue-effects/SKILL.md) |
| 노래 FX | 가창 WAV, 효과에 따라 악보·코드·BPM | [노래 효과와 사용법](zundamon-singing-effects/README.md) · [노래 FX Skill](zundamon-singing-effects/SKILL.md) |

## 처음 실행하기

1. 위에서 할 작업을 골라 사용 안내의 설치 조건과 예제 명령을 확인한다.
2. Codex로 실행할 때는 해당 안내에 연결된 `SKILL.md`를 참조한다.
3. 렌더링 결과에서 WAV와 비교 MP3를 확인한다. 2인 대화, 듀엣, 믹싱 스템은 [샘플 모음](samples/README.md)에서 찾을 수 있다.

믹싱과 FX의 설계·검증 기록은 각 사용 안내에서 열 수 있다.

**음성 크레딧 · VOICEVOX:ずんだもん**

MIT 라이선스는 자체 소프트웨어와 기술 문서에 적용됩니다. 샘플 음원, 대사·가사·멜로디, 외부 구성 요소는 각각의 이용 조건을 따릅니다. [라이선스 적용 범위와 음원 크레딧](docs/LICENSES.md)
