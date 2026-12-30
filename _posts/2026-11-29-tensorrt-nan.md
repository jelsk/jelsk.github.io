---
title: "TensorRT FP16 변환 후 출력 전체가 NaN이 된 경우"
date: 2026-11-29 09:30:00 +0900
period: "2026.11"
topic: Model Optimization
description: "BiRefNet을 TensorRT로 변환하면서 정밀도 설정을 바꿔 정상 출력을 확인한 과정."
kind: 단면 검사 · 실험 기록
links:
  - {title: "단면 검사 프로젝트", url: "/projects/inspection.html"}
---
## 1. BF16으로 바꿔도 같은 증상

- FP16 엔진의 출력 전체가 NaN이었음
- 표현 범위를 넘었을 가능성을 먼저 의심해 BF16으로 변경했으나 같은 현상이 발생함

## 2. 연산별로 정밀도를 나눔

PyTorch에서 autocast를 적용한 뒤 ONNX를 내보낼 때 아래와 같이 정밀도를 지정함.

| 연산 | 정밀도 |
|---|---|
| LayerNorm, softmax | FP32 |
| 행렬곱, 합성곱 | FP16 |

ONNX에 지정한 정밀도를 반영해 TensorRT 엔진을 다시 생성하자 정상 출력이 나왔음.

## 3. 확인한 범위

- **혼합 정밀도로 정상 출력이 나온 설정**을 확인함
- 여러 연산의 정밀도를 동시에 변경했으므로 처음 NaN이 발생한 연산은 특정하지 못함
- 원인을 더 좁히려면 같은 입력으로 연산별 중간 출력을 비교할 필요가 있음

[분할 모델 경량화 실험](/projects/finetuning-lightweight.html)
