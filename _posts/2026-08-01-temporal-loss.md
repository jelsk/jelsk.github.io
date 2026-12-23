---
title: "GaussianTalker 프레임 간 떨림을 줄이기 위한 temporal loss 설계"
date: 2026-08-01 12:00:00 +0900
period: "2026.08"
description: "SyncNet loss를 추가한 뒤 심해진 프레임 간 떨림을 줄이기 위해 temporal loss를 설계한 과정"
links:
  - {title: "논문 소개", url: "/projects/aisp2026.html"}
  - {title: "코드(재구현)", url: "https://github.com/jelsk/GaussianTalker/tree/paper-aisp2026"}
---
## Overview

- GaussianTalker에 SyncNet loss를 추가한 뒤 입 주변이 프레임마다 떨리는 현상이 심해짐
- 말할 때 필요한 입 움직임은 유지하면서 떨림만 줄일 수 있는 loss를 설계
- 최종 방식은 AISP 2026 논문에 사용함

## 진행 내용

### SyncNet loss 적용 전후 비교

#### 측정 조건

- 입술 영역의 Gaussian이 인접 프레임 사이에서 얼마나 변하는지 측정함 (Obama 영상 1개, 논문 이전의 예비 실험)

| 항목 | baseline | SyncNet loss 추가 |
|---|---:|---:|
| position | 0.053 | 0.085 |
| rotation | 0.047 | 0.112 |
| opacity | 0.081 | 0.118 |
| color(SH) | 0.145 | 0.237 |

- 모든 항목이 증가했고, rotation이 약 2.4배로 가장 크게 증가
- 단, 이 값에는 떨림뿐 아니라 정상적인 입 움직임도 포함됨
    - 변화량 자체를 줄이는 loss를 쓰면 입 움직임도 같이 줄어들 수 있다고 판단

### Temporal loss 변경 과정

1. Gaussian 변화량의 acceleration 줄이기
    - 변화량이 아니라 변화량이 급격하게 바뀌는 정도를 줄임
    - GT와 비교하지 않기 때문에 빠른 입 움직임과 떨림을 완전히 구분하지 못함
2. GT optical flow와 똑같이 맞추기
    - RAFT로 구한 GT의 optical flow를 정답으로 사용
    - position은 안정됐지만 scale과 opacity의 변화가 커짐. optical flow가 position 변화에 주로 영향을 준 것으로 추정
3. GT보다 많이 움직인 만큼만 penalty 주기
    - GT와 똑같이 맞추는 대신, 생성한 프레임의 변화량이 GT의 변화량보다 클 때만 penalty를 줌
    - GT보다 적게 움직인 경우에는 penalty 없음
4. 3번을 optical flow 대신 픽셀 변화량에 적용
    - position, rotation, scale, opacity, color 중 어떤 값이 변해도 렌더링된 픽셀에는 같이 반영됨
    - → 최종 방식으로 선택

### 최종 loss

#### 계산 방법

<div class="scroll"><math display="block"><msub><mi>L</mi><mi>temp</mi></msub><mo>=</mo><mfrac><mn>1</mn><mrow><mo>|</mo><mi>M</mi><mo>|</mo></mrow></mfrac><munder><mo>∑</mo><mrow><mi>i</mi><mo>∈</mo><mi>M</mi></mrow></munder><mi>max</mi><mo>(</mo><mo>|</mo><mi>Δ</mi><msub><mi>I</mi><mi>pred</mi></msub><mo>(</mo><mi>i</mi><mo>)</mo><mo>|</mo><mo>−</mo><mo>|</mo><mi>Δ</mi><msub><mi>I</mi><mi>gt</mi></msub><mo>(</mo><mi>i</mi><mo>)</mo><mo>|</mo><mo>,</mo><mn>0</mn><mo>)</mo></math></div>

1. 인접 frame의 각 pixel에서 RGB 차이 벡터의 L2 norm 계산
2. 생성 영상과 GT의 변화량 비교
    - GT에서 입을 크게 벌린 경우 → 생성 영상도 GT만큼 변하는 구간에는 penalty가 없음
    - GT에서 움직임이 없는 뺨 영역 → 생성 영상에서 발생한 변화량 전체에 penalty 적용
3. 앞 frame의 얼굴 영역 M에서 평균을 구함
    - [재구현 코드](https://github.com/jelsk/GaussianTalker/blob/paper-aisp2026/aisp2026/losses.py)에서는 연속 구간별로 계산해 서로 다른 구간 사이의 차이를 제외함

#### GT 변화량이 0.10인 경우

| 생성 결과의 변화량 | GT와 똑같이 맞추는 loss | L_temp |
|---:|---:|---:|
| 0.04 | 0.06 | 0 |
| 0.10 | 0 | 0 |
| 0.25 | 0.15 | 0.15 |

#### 연속 구간 하나에 대한 구현 예시

```python
import torch.nn.functional as F

def temporal_loss(pred, gt, mask):
    # pred, gt: [T, 3, H, W] / mask: [T, 1, H, W]
    d_pred = (pred[1:] - pred[:-1]).norm(dim=1, keepdim=True)
    d_gt = (gt[1:] - gt[:-1]).norm(dim=1, keepdim=True)
    m = mask[:-1].float()  # 앞 프레임의 얼굴 영역
    over = F.relu(d_pred - d_gt) * m
    return (over.sum((1, 2, 3)) / m.sum((1, 2, 3)).clamp_min(1)).mean()
```

## 결과

- LoRA, SyncNet loss와 함께 적용한 결과 (Lieu, Macron, May, Obama 평균)

| 지표 | GaussianTalker | 제안 방법 |
|---|---:|---:|
| TWE ×10⁻⁴ ↓ | 2.244 | **2.216** |
| LSE-C ↑ | 5.787 | **6.050** |
| PSNR ↑ | 31.738 | **31.857** |

- SyncNet loss를 추가하면서도 TWE(프레임 간 떨림)는 baseline보다 약 1.2% 감소함. 감소 폭은 크지 않음
- LSE-C(음성-입술 동기화)는 증가했고, PSNR은 비슷한 수준을 유지함

## 한계

- GT보다 적게 움직이는 경우에는 penalty가 없어서, 입이 덜 움직이는 문제는 이 loss로 해결할 수 없음
- 픽셀 기준이라 rotation과 opacity 같은 값의 변화가 서로 상쇄되면 loss에 반영되지 않을 수 있음
- L_temp만 제외한 실험이 논문에 없어서 이 loss만의 효과는 확인하지 못함

### 추가 실험 필요 항목

- L_temp만 제외하고 비교
- 입이 움직인 크기를 같이 측정해서 움직임이 줄어들지 않았는지 확인
