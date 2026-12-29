---
title: "치수 측정을 위한 BiRefNet 파인튜닝과 U-Net 경량화"
date: 2026-12-29 09:20:00 +0900
period: "2026.12"
topic: Model Optimization
permalink: /projects/finetuning-lightweight.html
description: "단면의 경계를 유지하면서 추론 시간을 줄이기 위해 BiRefNet의 출력을 0.13M U-Net에 증류함."
kind: 단면 검사 · 실험 기록
links:
  - {title: "단면 검사 프로젝트", url: "/projects/inspection.html"}
---
## 1. 구조를 줄여도 남는 연산

- 고해상도 스캔을 타일로 잘라 입력하자 사전 학습된 BiRefNet이 실제 6장 모두에서 단면을 분리하지 못함. [합성 데이터로 파인튜닝](/blog/subpixel-boundary.html)한 뒤 모듈별 시간을 측정함
- A40에서 타일 한 장에 걸린 1.19초 중 backbone이 70%를 차지함(PyTorch FP32)
- 기존 모델의 구조만 줄여서는 시간 단축에 한계가 있어 작은 모델을 따로 학습함

<figure class="paper-figure"><img src="/assets/inspection/lightweight.svg" width="760" height="130" alt="BiRefNet 파인튜닝과 구조 축소, U-Net 출력 증류 과정"><figcaption>파인튜닝 → 구조 축소 → 출력 증류 순서로 진행함</figcaption></figure>

## 2. 출력 확률맵으로 학습한 이유

- 중간 특징의 모양을 맞출 필요가 없어 6단계 U-Net의 구조를 자유롭게 정할 수 있었음
- Teacher의 오차까지 배우는 것을 줄이기 위해 **출력 확률맵과 합성 정답을 절반씩 섞음**
- 경계에서 ±4 px 이내에는 손실 가중치를 10배로 줌

## 3. 모델 크기를 줄인 뒤 경계 오차 확인

| 측정 항목 | Teacher | U-Net |
|---|---:|---:|
| 파라미터 | 214M | 0.13M |
| 후처리 후 경계 오차 표준편차 | 0.165 px | 0.164 px |
| 실제 스캔 6장 추론 합계 | 8.50초 | **1.63초** |
| 최대 VRAM | 6.00 GiB | 1.38 GiB |

- 경계 오차는 합성 검증 영상 100장, 추론 시간과 메모리는 RTX 4090 · TensorRT FP16 기준임
- 실제 치수를 대조할 수 있는 스캔은 6장뿐이었음. 안쪽 모서리의 회색 영역까지 단면으로 잡는 경우를 확인해 학습 데이터와 후처리를 보완함

### 배경 먼지로 인한 오검출

- 합성 검증 이미지 100장 중 40장에서 단면과 떨어진 작은 영역이 검출됨. 합성할 때 넣은 먼지 위치와 대조해 보니 오검출 97개가 모두 먼지였음
- 면적이 150 px² 미만인 영역을 제거하자 해당 오검출이 모두 사라졌고 경계 오차는 달라지지 않았음

<figure><img src="/assets/inspection/seg_4_false_detection.png" alt="단면과 떨어진 배경 먼지를 제거하기 전과 후의 비교"><figcaption>면적을 기준으로 작은 영역을 제거한 예시(가상 이미지)</figcaption></figure>

[TensorRT 변환 중 NaN이 발생한 과정](/blog/tensorrt-nan.html)
