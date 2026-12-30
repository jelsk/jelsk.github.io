---
title: "음성 특징으로 입 모양 7가지를 구분한 실험"
date: 2026-07-29 10:00:00 +0900
period: "2026.07"
topic: Generative Models
kind: GaussianTalker · 실험 기록
description: "음성이 달라져도 입 모양이 비슷해졌음. 렌더링을 거치기 전의 음성 특징에 입 모양을 구분할 정보가 있는지 확인함."
links:
  - {title: "Gaussian 분리 제어 연구", url: "/projects/correspondence.html"}
---
## 1. 입 모양을 선택하는 단계 분리

- 입 벌림 정도에 손실을 주는 LipOpen과 입술만 담당하는 출력층을 추가한 LipHead를 실험함
- 음성으로 상태 하나를 고르는 Router와 정답 상태를 직접 넣는 Router Oracle을 구성함
- 음성 특징 자체의 분류 성능도 확인하기 위해 작은 MLP를 따로 학습함

## 2. 검증 구간을 바꿔 본 이유

- ResFix checkpoint에서 인물 한 명의 7,272프레임에 해당하는 음성 특징을 추출함
- 얼굴의 3차원 형상에서 구한 입 모양을 7개로 묶어 정답으로 사용함
- 무작위로 나누면 바로 옆 프레임이 학습에 들어갈 수 있어 마지막 구간을 통째로 남긴 조건도 비교함

| 검증 데이터 | 분류 정확도 |
|---|---:|
| 무작위 20% | 31.0% |
| 마지막 20% | **28.5%** |
| 7개 중 균등하게 하나 선택 | 14.3% |

## 3. 어디까지 판단할 수 있었는지

- 두 조건 모두 무작위 선택보다 높았지만 시간순으로 나눈 조건에서는 열 번 중 세 번도 맞히지 못함
- 이 실험만으로는 음성 특징과 상태를 나눈 기준 중 어느 쪽이 문제였는지 알기 어려움
- 다음 비교에서는 같은 음성 특징을 유지한 채 입 모양을 나누는 기준을 바꿔 볼 수 있음

[분류 결과 JSON](https://github.com/jelsk/GaussianTalker/blob/research-main/diagnostics/results/audio_to_geolip_k7_consistency/results_k7_consistency.json) · [실제 생성 영상](/projects/correspondence.html#correspondence-video)
