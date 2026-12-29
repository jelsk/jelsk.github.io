---
title: "IoU 0.998인 단면에서 치수 오차가 컸던 이유"
date: 2026-12-29 09:10:00 +0900
period: "2026.12"
topic: Computer Vision
description: "치수 오차는 0.050 mm로 목표인 0.030 mm를 넘었음. 경계가 픽셀 안의 어디를 지나는지 따로 측정함."
kind: 단면 검사 · 실험 기록
links:
  - {title: "단면 검사 프로젝트", url: "/projects/inspection.html"}
---
## 1. 경계가 조금 밀려도 면적은 비슷했음

- 면적이 큰 부품에서는 가장자리가 조금 어긋나도 두 마스크가 대부분 겹침
- 경계 오차를 1 px까지 허용한 F-score도 학습 초반에 1.000이 돼 모델을 구분하기 어려웠음

## 2. 픽셀 안에서 부품이 차지하는 비율을 정답으로 사용

<figure class="paper-figure"><img src="/assets/inspection/synth.svg" width="760" height="220" alt="같은 단면 도형에서 스캔 이미지와 픽셀별 면적 비율 정답을 만드는 과정"><figcaption>같은 도형에서 입력과 정답을 생성하고, 블러와 먼지 등은 입력에만 적용함</figcaption></figure>

- 합성 도형 하나에서 스캔 이미지와 정답을 함께 만듦. 한 픽셀의 30%가 부품이면 정답도 0.3으로 둠
- 모델 출력이 0.5를 지나는 위치를 소수점 단위로 구함
- 한쪽으로 치우친 정도와 오차가 흩어진 정도를 분리하고, 모델 선택에는 경계 오차의 표준편차를 사용함

<figure><img src="/assets/inspection/seg_2_soft_label.png" alt="화소 안의 경계를 면적 비율로 표현한 가상 도형"><figcaption>경계가 걸친 pixel 내 단면 면적 비율을 GT로 사용한 예시(가상 도형)</figcaption></figure>

## 3. 정답 형식을 바꾼 뒤의 차이

| 학습 정답 | 합성 경계 오차 표준편차 | 장비 A 치수 오차 | 장비 B 치수 오차 |
|---|---:|---:|---:|
| 0 또는 1 | 0.199 px | 0.0239 mm | 0.0215 mm |
| 면적 비율 | **0.167 px** | **0.0222 mm** | **0.0194 mm** |

학습 데이터도 함께 다시 만들었으므로 감소 폭 전체를 정답 형식의 효과로 해석하기는 어려움.

[경량화 이후의 오차](/projects/finetuning-lightweight.html)
