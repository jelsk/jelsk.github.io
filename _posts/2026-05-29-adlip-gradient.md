---
title: "ADLip의 동기화 손실과 적대적 손실 간 Gradient 불균형"
date: 2026-05-29 09:50:00 +0900
period: "2026.05"
topic: Deep Learning
kind: ADLip · 실험 기록
description: "Discriminator loss는 빠르게 0에 가까워졌지만 Generator의 adversarial loss는 높게 유지됐음."
links:
  - {title: "ADLip 프로젝트", url: "/projects/adlip.html"}
---
## 1. 판별기가 너무 쉽게 구분하는 상황

- 생성한 입술을 확대하면 경계가 흐리고 치아의 세부 형태가 뭉개졌음
- Discriminator의 채널 수를 64 → 32, 블록 수를 5 → 3으로 줄임
- 판별 손실이 0에 붙는 현상은 완화됐지만 생성 영상은 여전히 흐렸음

## 2. 두 손실의 가중치를 함께 변경

| 중간 실험 | 변경 전 | 변경 후 |
|---|---:|---:|
| 동기화 손실 가중치 | 0.4 | 0.25 |
| 적대적 손실 가중치 | 0.01 | 0.045 |
| LSE-C ↑ | 4.466 | **5.663** |

- 동기화 점수는 올랐으나 영상을 확인했을 때 입술의 질감은 뚜렷하게 개선되지 않았음
- 저장한 checkpoint에서 각 손실이 Generator에 전달하는 gradient의 크기를 비교함. 가중치를 바꿔도 두 신호의 불균형이 남았음

## 3. 다음으로 확인할 지점

- Discriminator는 복원한 이미지에서 흐림을 구분하지만, Generator가 수정하는 값은 VAE의 `4×12×12` latent임
- 이 과정에서 미세한 질감을 표현하기 어렵거나, decoder를 거치며 적대적 손실의 신호가 약해졌을 가능성이 있음
- 두 가설을 구분하려면 같은 샘플에서 decoder 출력과 입력에 전달된 gradient를 각각 확인할 필요가 있음

위 수치는 가중치 조정 실험의 결과임. [캡스톤 최종 평가](/projects/adlip.html#캡스톤-실험-결과)에서는 동기화 손실의 조합을 비교함.
