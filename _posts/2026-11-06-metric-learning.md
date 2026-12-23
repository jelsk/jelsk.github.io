---
title: "Metric Learning을 활용한 유사 CAD 도면의 정답 판별 기준"
description: 형제 CAD 유무에 따른 TMR / FAR 비교 및 검색 결과의 수락 기준 설정
kind: 스터디 · Metric Learning과 Open-set Recognition
period: "2026.11"
date: 2026-11-06 12:00:00 +0900
---
## Overview

- 고객사에서 받은 CAD 중 육안으로 자세히 확인해야 차이점을 구분할 수 있는 형상이 존재했음
    - 전체적인 단면 형상은 거의 동일하고 일부 영역의 홈, 돌기, 벽 두께만 다름
    - 홈이 있는 부품의 정답 CAD가 등록되어 있지 않은 경우
        - 홈이 없는 CAD가 검색 1위로 나올 수 있음
        - 해당 CAD로 검사를 진행하면 설계상 존재하는 홈이 도면과 일치하지 않는 영역으로 잡힘
- **확인할 내용**
    1. Metric Learning을 적용했을 때 비슷한 형상 중 정답 CAD를 1위로 찾을 수 있는지 확인
    2. 정답 CAD가 없는 경우 검색된 CAD를 거절할 수 있도록 평가 지표 및 수락 기준 설정

<figure><img src="/assets/inspection/cad_2_reranking.png" alt="작은 홈만 다른 가상 도형"><figcaption>가상 도형을 겹쳤을 때 홈이 있는 영역에서만 윤곽 차이 발생</figcaption></figure>

## 진행 내용

### Metric Learning

- scan과 CAD를 embedding으로 변환해 같은 부품의 embedding은 가깝게, 다른 부품의 embedding은 멀게 학습
- 학습 전 ImageNet pretrained ResNet-18의 512차원 feature를 L2 정규화한 뒤 cosine similarity로 검색
    - 원본 CAD 13개만 등록했을 때 Top-1이 거의 100%였음
    - 변형 CAD 97개를 추가했을 때 오답 발생
        - 구멍 추가, 칸 분할 등은 대부분 구분함
        - 1 mm 홈, 1 mm 돌기, 벽 두께 ±0.2 mm 차이에서 주로 틀렸음
        - 224×224 입력으로 변환하면 차이가 1 px 이하로 줄어드는 경우가 있었음

#### Triplet Loss

| 구분 | 입력 예시 |
|---|---|
| Anchor | 홈이 있는 부품의 scan |
| Positive | 해당 scan의 정답 CAD |
| Negative | 홈이 없고 나머지 형상이 비슷한 CAD |

- `L = max(d(anchor, positive) − d(anchor, negative) + 0.3, 0)`
    - 정답까지의 거리가 오답까지의 거리보다 0.3 이상 작으면 loss가 0이 됨
    - 정답과 오답이 모두 멀리 떨어져 있어도 위 조건을 만족할 수 있음
        - **margin 0.3**은 두 거리의 차이에 대한 조건임
        - 검색 1위 CAD를 정답으로 인정할 임계값은 별도로 구해야 함

#### Batch 구성에 따른 Top-1 비교

- 기본 CAD 1개와 파생 CAD 2개를 1 family로 구성
    - train 150 family × 3 class = 450 class
        - class당 CAD 1장 + 합성 scan 10장으로 총 4,950장
    - test는 학습에 사용하지 않은 60 family의 합성 scan 1,800장 사용
- **family sampler** 같은 family의 CAD 3종을 한 batch에 포함
    - 비슷한 형상끼리 비교할 수 있도록 구성함
- **random sampler** class를 무작위로 선택

| Framework | Loss | Random | Family |
|---|---|---:|---:|
| PyTorch Metric Learning | Triplet | 93.1% | 98.0% |
| Open Metric Learning | Triplet | 93.0% | 98.9% |
| FastReID | CE + Triplet | 95.6% | 97.2% |

- Triplet을 사용한 세 조합에서 family sampler 적용 시 Top-1이 1.6~5.9%p 증가함
    - Contrastive Loss는 random 95.7%, family 92.9%로 반대 결과가 나왔음
    - 위 표는 seed 1회 결과로 framework별 우열을 판단하기에는 추가 실험 필요

### 평가 지표 재설정

- **query** 검색할 scan
- **gallery** 검색 대상 CAD 목록
- Closed-set에서는 gallery에 정답이 있다고 가정하고 순위 비교
    - 미등록 scan이 들어오는 경우에도 1위는 항상 존재함
    - Open-set 조건에서 정답이 없는 query를 얼마나 거절하는지 확인 필요

<figure><img src="/assets/inspection/metric.svg" alt="임계값에 따른 수락 및 거절"><figcaption>scan과 gallery CAD 간 cosine similarity의 최댓값을 임계값과 비교</figcaption></figure>

#### Query의 종류

- 학습에 사용하지 않은 60 family를 45개와 15개로 나눔
    - FastReID에 CE + Triplet, family sampler를 적용한 모델로 평가
    - 정답이 없는 경우를 두 가지로 나눠 test 진행

| 종류 | Query | Gallery | 올바른 동작 |
|---|---|---|---|
| known | 45 family의 scan 1,350장 | CAD 135개 | 정답 CAD 인정 |
| unknown A | 다른 15 family의 scan 450장 | 위와 동일 | 거절 |
| unknown B | known 1,350장 재사용 | query별 정답 1개만 제외한 CAD 134개 | 거절 |

- unknown B는 **정답은 없지만 같은 family의 형제 CAD는 남아 있는 경우**임
    - 처음에 확인한 홈만 다른 도면이 검색되는 상황과 유사함

#### TMR & FAR

- **TMR ↑** 정답으로 인정한 known query 수 / 전체 known query 수
- **FAR ↓** 잘못 인정한 unknown query 수 / 전체 unknown query 수

#### 결과 1. 순위만 비교한 경우

- known 1,350장 중 1,312장에서 1위가 정답이었음(Top-1 97.2%)
    - Top-5 안에는 1,350장 모두 정답이 포함됨

#### 결과 2. 임계값을 0.930으로 고정한 경우

1. 학습 및 test에 사용하지 않은 calibration 데이터의 95%가 통과하는 점수를 구함
2. query별 1위 점수가 0.930 이상이면 인정, 미만이면 거절
3. 인정한 query 중 1위 CAD가 정답인지 확인

##### Known

| 결과 | 장수 |
|---|---:|
| 정답 CAD 인정 | 1,260 |
| 오답 CAD 인정 | 33 |
| 거절 | 57 |

##### Unknown

| 구분 | 잘못 인정한 수 | FAR |
|---|---:|---:|
| A · 다른 family | 8 / 450 | 1.8% |
| B · 형제 CAD 존재 | 282 / 1,350 | **20.9%** |

- 동일한 임계값을 적용했으나 형제 CAD가 남아 있는 경우 오인정률이 높았음
    - 다른 family만 unknown으로 사용하면 유사 도면에서 발생하는 오답을 확인하기 어려움

#### 결과 3. FAR을 약 1% 이내로 제한한 경우

| 기준 | 임계값 | 정답으로 인정한 known | TMR |
|---|---:|---:|---:|
| unknown A | 0.934 | 1,244장 | 92.1% |
| unknown B | 0.978 | 336장 | 24.9% |

- 형제 CAD를 거절하기 위해 임계값을 높이면 정답 CAD도 같이 거절됨

### 실제 CAD로 생성한 합성 scan 평가

- 앞의 family 실험과 별도로 실제 CAD 580종에서 생성한 합성 scan 사용
    - FastReID, CE + Triplet, family sampler 적용
    - 평가에 사용한 CAD 구성이 달라 앞 표와 직접 비교하기 어려움

| 지표 | 결과 |
|---|---:|
| Top-1 | 82.0% |
| FAR 1% 허용 시 TMR | 1.4% |
| FAR 5% 허용 시 TMR | 13.5% |

- 오답을 확인한 결과 모양이 같고 크기만 다른 CAD 간 유사도가 거의 1이 되는 경우가 있었음
    - 동일한 입력 크기로 변환하는 과정에서 실제 mm 단위 크기 정보가 없어짐

## 정리

1. 크기 정보가 사라지기 전에 실제 길이 차이가 ±3% 이내인 후보만 남김
2. Metric Learning으로 학습한 embedding 간 cosine similarity 상위 5개 CAD 선택
3. 각 후보를 scan에 겹쳐 윤곽 간 최대 거리(dmax)가 가장 작은 CAD 선택
    - 작은 홈처럼 차이가 일부 영역에만 있는 경우를 반영하기 위함
4. **최종 후보의 dmax가 해당 CAD의 허용치 이하면 인정, 초과하면 거절**
    - 가장 가까운 다른 CAD와의 dmax 절반을 허용치로 사용하고 0.5~2.0 mm로 제한함
    - 실제 scan에서 허용치를 정한 과정 및 미등록 scan의 오인정률 변화는 [CAD 검색 및 정렬 실험](/projects/search-align.html)에 정리함
