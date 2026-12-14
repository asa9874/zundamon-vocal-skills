# 가상악기 연주 샘플

[설치·사용 가이드](../README.md) · [악기 카탈로그](../catalog.json) · [출처·라이선스](../LICENSES.md) · [측정 JSON](validation.json)

## 개별 악기

샘플마다 악기에 맞는 5마디 연주를 작성했다. 파일 재생 길이는 각각 12.55초이며, 반주와 스템은 48 kHz PCM 24비트 스테레오로 출력했다. 각 출력 폴더에는 연주 데이터와 트랙별 MIDI가 함께 있다.

| 악기 | 연주에서 사용한 요소 | 재생·악보 |
| --- | --- | --- |
| 그랜드 피아노 | Salamander Yamaha C5, 코드·아르페지오, 벨로시티 변화와 CC64 페달 | [MP3](rendered/grand-piano/backing.mp3) · [MIDI](rendered/grand-piano/arrangement.mid) |
| 일렉트릭 피아노 | Tine EP, 엇박 코드와 CC11 표현 | [MP3](rendered/electric-piano/backing.mp3) · [MIDI](rendered/electric-piano/arrangement.mid) |
| 어쿠스틱 기타 | FreePats 나일론, 현별 타이밍을 둔 스트로크·아르페지오 | [MP3](rendered/acoustic-guitar/backing.mp3) · [MIDI](rendered/acoustic-guitar/arrangement.mid) |
| 일렉트릭 기타 | FSBS 클린 브리지, 스트로크·분산화음·벤드 | [MP3](rendered/electric-guitar/backing.mp3) · [MIDI](rendered/electric-guitar/arrangement.mid) |
| 일렉트릭 베이스 | Picked Bass YR, 짧은 리듬과 저역 이동 | [MP3](rendered/electric-bass/backing.mp3) · [MIDI](rendered/electric-bass/arrangement.mid) |
| 어쿠스틱 드럼 | Black Pearl, 하이햇·킥·스네어, 탐 필인 | [MP3](rendered/acoustic-drums/backing.mp3) · [MIDI](rendered/acoustic-drums/arrangement.mid) |
| 전자 드럼 | GeneralUser Electronic, 싱코페이션과 짧은 필인 | [MP3](rendered/electronic-drums/backing.mp3) · [MIDI](rendered/electronic-drums/arrangement.mid) |
| 솔로 바이올린 | VPO, 지속음·스타카토·피치카토·트레몰로, CC1 | [MP3](rendered/violin/backing.mp3) · [MIDI](rendered/violin/arrangement.mid) |
| 솔로 첼로 | VPO, 지속음·스타카토·피치카토, CC1 | [MP3](rendered/cello/backing.mp3) · [MIDI](rendered/cello/arrangement.mid) |
| 스트링 앙상블 | VPO 섹션, 지속 화음과 CC1 스웰 | [MP3](rendered/strings/backing.mp3) · [MIDI](rendered/strings/arrangement.mid) |
| 플루트 | VPO, 짧은 어택·지속음, CC1 | [MP3](rendered/flute/backing.mp3) · [MIDI](rendered/flute/arrangement.mid) |
| 트럼펫 | VPO, 악센트·짧은 어택·지속음, CC1 | [MP3](rendered/trumpet/backing.mp3) · [MIDI](rendered/trumpet/arrangement.mid) |
| 신스 Lead | Surge XT, 단선율, 벤드와 필터 컷오프 | [MP3](rendered/synth-lead/backing.mp3) · [MIDI](rendered/synth-lead/arrangement.mid) |
| 신스 Pad | Surge XT, 긴 화음과 필터 컷오프 변화 | [MP3](rendered/synth-pad/backing.mp3) · [MIDI](rendered/synth-pad/arrangement.mid) |
| 신스 Pluck | Surge XT, 짧은 코드와 엇박, 필터 컷오프 | [MP3](rendered/synth-pluck/backing.mp3) · [MIDI](rendered/synth-pluck/arrangement.mid) |
| 손 타악기 | GeneralUser, 콩가·봉고·보조 타악기 | [MP3](rendered/hand-percussion/backing.mp3) · [MIDI](rendered/hand-percussion/arrangement.mid) |
| 전환 효과음 | GeneralUser 리버스 심벌을 길이와 음높이로 조절 | [MP3](rendered/transition-fx/backing.mp3) · [MIDI](rendered/transition-fx/arrangement.mid) |
| 글로켄슈필 | GeneralUser, 악센트가 있는 짧은 타격 | [MP3](rendered/glockenspiel/backing.mp3) · [MIDI](rendered/glockenspiel/arrangement.mid) |
| GM 표준 드럼 | GeneralUser, 표준 드럼 맵의 그루브와 필인 | [MP3](rendered/gm-standard-drums/backing.mp3) · [MIDI](rendered/gm-standard-drums/arrangement.mid) |
| GM 오버드라이브 기타 | GeneralUser, 코드 스트로크와 분산화음 | [MP3](rendered/gm-overdrive/backing.mp3) · [MIDI](rendered/gm-overdrive/arrangement.mid) |
| GM 핑거 베이스 | GeneralUser, 핑거 베이스 리듬과 필 | [MP3](rendered/gm-electric-bass/backing.mp3) · [MIDI](rendered/gm-electric-bass/arrangement.mid) |
| GM 신스 베이스 | GeneralUser, 반복 서브 베이스 라인 | [MP3](rendered/gm-synth-bass/backing.mp3) · [MIDI](rendered/gm-synth-bass/arrangement.mid) |

## J-POP 「帰りの灯」

저장소의 오리지널 곡을 8개 악기로 편곡했다. 그랜드 피아노, 클린 일렉트릭 기타, 일렉트릭 베이스, 어쿠스틱 드럼, 스트링, 신스 Pad, 플루트, 전자 드럼을 사용했다. 가창은 VOICEVOX 0.26.2의 **VOICEVOX:ずんだもん**으로 합성해 기존 보컬 파이프라인에서 믹싱했다.

| 듣기 | 데이터 |
| --- | --- |
| [91.39초 반주 MP3](rendered/j-pop/backing.mp3) | [편곡 MIDI](rendered/j-pop/arrangement.mid) · [트랙별 MIDI](rendered/j-pop/midi/) · [Song Project](projects/j-pop.json) |
| [93.20초 즌다몬 보컬 포함 MP3](rendered/j-pop/with-zundamon.mp3) | [보컬 렌더 보고서](rendered/j-pop/vocal-render.json) · [반주 WAV와 8개 WAV 스템 생성](#다시-렌더링) |

## 자동 계측

- 실제 샘플과 플러그인을 초기화해 악기 22개를 렌더링했다. 데모의 사용 음높이와 연주법 조합은 단독 발음으로도 신호를 확인했다.
- MP3를 다시 디코딩해 무음과 클리핑을 검사했다. 테스트곡 반주는 −24.09 LUFS, 트루피크 −6.74 dBTP였다. 8개 스템의 합과 반주의 최대 오차는 선형 진폭 약 0.00000072였다.
- 피아노 CC64 페달, EP CC11 표현, VPO 바이올린 CC1과 피치카토 키스위치, Surge 피치 벤드 및 필터 컷오프 자동화를 파형에서 확인했다. 자동화 검증의 고역 에너지 비중은 0.00225에서 0.29039로 변했다.
- MIDI를 다시 가져왔을 때 플루트 음표 12개와 키스위치 12개를 확인했다. 템포 변경 뒤 VST 음의 검출 지점은 목표보다 0.65 ms 늦었고, SF2는 12 ms 지연 보정과 −6 dB 레벨, 오른쪽 끝 패닝을 재현했다. VOICEVOX 첫 박자 격자는 반주보다 5.33 ms 앞섰으며 엔진의 한 프레임 이내다. 악기별 음향 어택은 샘플의 상승 시간에도 영향을 받는다.
- 위 검사는 렌더 작동, 출력 신호와 시간 정렬을 다룬다. 음색·편곡의 청취 품질은 재생 파일로 평가할 수 있다.

## 다시 렌더링

저장소 루트에서 실행한다. VOICEVOX가 기본 포트에서 실행 중이어야 한다. 필요하면 `render_song.py` 명령에 `--engine` 또는 `--engine-exe`를 지정한다. J-POP 반주 WAV는 `rendered/j-pop/backing.wav`, 8개 WAV 스템은 `rendered/j-pop/stems/`에 생성된다.

```powershell
$vi = ".\virtual-instruments\.venv\Scripts\python.exe"
& $vi virtual-instruments/demos/build.py
$demo = "virtual-instruments/demos/rendered/j-pop"
& $vi zundamon-composition/scripts/render_song.py virtual-instruments/demos/projects/j-pop.json --backing "$demo/backing.wav" --out "$demo/vocal"
Copy-Item "$demo/vocal/mix.mp3" "$demo/with-zundamon.mp3"
Copy-Item "$demo/vocal/render.json" "$demo/vocal-render.json"
& $vi virtual-instruments/verify.py
```
