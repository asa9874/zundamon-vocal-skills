# 노래 FX 설계와 검증

[사용 가이드](../README.md) · [원본·효과 비교](../../README.ko.md#노래-fx)

| 방식 | 적용한 이론과 구현 |
| --- | --- |
| 2성 화음 | 리드와 3~10반음 떨어진 코드톤 중 가까운 3도를 우선한다. 다음 음까지 이동 비용을 계산해 공통음과 순차 진행을 선호한다. 하나의 음이 코드 경계를 넘으면 공통 코드톤만 고른다. [Open Music Theory의 화음 배치](https://viva.pressbooks.pub/openmusictheory/chapter/chords-in-satb-style/) · [성부 진행](https://viva.pressbooks.pub/openmusictheorycopy/chapter/melodic-keyboard-style-voice-leading/) |
| 후렴 3성 화음 | 위·아래 성부를 따로 작곡·합성하고 합류 박부터 배치한다. 리드와 두 성부에 같은 피치 클래스를 겹치지 않으며, 위·아래 보컬을 좌우로 두고 레벨을 다르게 잡는다. [Sound On Sound의 팝 백킹 보컬](https://www.soundonsound.com/techniques/crafting-perfect-pop-backing-vocals) |
| 콜 앤 리스폰스 | 첫 구절의 질문에 독립 가사와 선율로 답한다. 답가는 리드의 쉼표에 배치하며 악보가 겹치면 입력을 다시 맞춘다. [Carnegie Hall의 콜 앤 리스폰스](https://www.carnegiehall.org/Education/Programs/Link-Up/National-Program/The-Orchestra-Swings/Communicating-Through-Swing) · [Sound On Sound의 백킹 편곡](https://www.soundonsound.com/techniques/mix-rescue-nerve-9) |
| 구절 끝 딜레이 | 끝말만 점8분음표 간격으로 세 번 반복한다. 반복마다 고음을 줄이고 다음 리드 진입에서 리턴을 낮춘다. [Sound On Sound의 보컬 딜레이 사례](https://www.soundonsound.com/people/mix-review-0518) |
| 보컬 플레이트 | 초기 반사 탭을 쓰지 않는 밀집형 스테레오 확산 모델이다. 56ms 프리딜레이와 1.65초 설계 감쇠를 적용한다. 고역을 더 빨리 감쇠시키고 노래하는 동안 리턴을 낮춰 자음을 살린다. [Sound On Sound의 플레이트 특성](https://www.soundonsound.com/techniques/choosing-right-reverb) · [iZotope의 보컬 리버브](https://www.izotope.com/en/learn/essential-tips-for-using-reverb-on-vocals) |

화음은 MIDI 57~76에서 보조 성부를 고르는 팝 편곡 규칙이다. 엄격한 합창 작법의 병진행·경향음 해결 규칙 전체를 적용하지 않는다.

## 검증 자료

로컬 VOICEVOX로 다섯 개의 원본을 합성했다. 각 예제의 두 MP3는 동일한 리드에서 출발한다. MP3를 다시 디코딩해 음량과 피크를 측정하고, WAV 스템의 합이 24비트 반올림 범위 안에서 완성본과 일치하는지 확인했다.

[2성 화음](../../vocal-fx-demos/singing/harmony/analysis.json) · [후렴 3성 화음](../../vocal-fx-demos/singing/three-part/analysis.json) · [응답 보컬](../../vocal-fx-demos/singing/response/analysis.json) · [구절 끝 딜레이](../../vocal-fx-demos/singing/delay-throw/analysis.json) · [플레이트](../../vocal-fx-demos/singing/plate/analysis.json)
