# 즌다몽 보컬 믹싱 비교

[English](README.en.md) · [보컬 믹싱 샘플](../samples/README.md#보컬-믹싱) · [보컬 믹싱 사용 가이드](../zundamon-vocal-mixing/README.md)

곡의 전개에 맞춘 믹스 계획과 기존 자동 믹스를 비교하려면 [새 믹싱 데모](research/README.md)에서 장르별 MP3와 효과별 비교를 확인한다.

## 비교 듣기

드라이 원본 → 선명한 `clean` → 울림이 긴 `bloom` 순서다. 세 버전의 청취 음량은 약 −20 LUFS로 맞췄다.

| 소재 | 들어보기 | 선택 결과 |
| --- | --- | --- |
| 공통 멜로디 「窓に咲いた　朝の色」 | [세 버전 비교](dry-clean-bloom.mp3) | 같은 보컬에서 Clean은 약 0.81초, Bloom은 약 2.16초의 리버브 감쇄로 설계했다. 원음 대비 공간계 RMS는 Bloom이 Clean보다 약 8.45dB 높았다. |
| Ballad 「月の舟が　岸を離れる」 | [드라이 → 믹싱](ballad-auto/compare.mp3) | 중앙 음표 길이 0.44초. 자동으로 Bloom을 골랐고, 두 구절의 끝에 딜레이를 보냈다. |
| Denpa 「ぴかぴか針が　くるくる回るよ」 | [드라이 → 믹싱](denpa-auto/compare.mp3) | 중앙 음표 길이 0.27초. 자동으로 Tight를 골랐고, 리버브는 약 0.61초로 짧게 설계했다. |

## WAV 스템과 기록

리드, 리버브, 딜레이는 시작점과 길이가 같다. `analysis.json`에서 적용한 설정과 측정값을 확인할 수 있다. [출력 파일 설명](../zundamon-vocal-mixing/references/mix-decisions.md#outputs-and-checks)

| 믹스 | 파일 | 처리 기록 |
| --- | --- | --- |
| 공통 멜로디 · Clean | [WAV 스템](shared-clean/) | [JSON](shared-clean/analysis.json) |
| 공통 멜로디 · Bloom | [WAV 스템](shared-bloom/) | [JSON](shared-bloom/analysis.json) |
| Ballad · 자동 | [WAV 스템](ballad-auto/) | [JSON](ballad-auto/analysis.json) |
| Denpa · 자동 | [WAV 스템](denpa-auto/) | [JSON](denpa-auto/analysis.json) |

## 검증 결과

네 믹스 모두 드라이와 믹스의 음량 차이가 0.01 LU 이하였다. 리드, 리버브, 딜레이 WAV의 합은 24비트 양자화 오차 범위에서 최종 믹스와 일치했다. 비교 음원은 무반주 가창이며, 반주 믹싱 경로는 별도 테스트 신호로 확인했다.

음성 크레딧 **VOICEVOX:ずんだもん**
