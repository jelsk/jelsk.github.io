---
topic: Computer Vision
title: "Metric Learning을 활용한 유사 CAD 도면의 정답 판별 기준"
description: "도면 목록에서 정답만 뺐을 때, 비슷한 도면을 잘못 수락한 비율이 20.9%였음."
kind: 스터디 · Metric Learning과 Open-set Recognition
period: "2026.11"
date: 2026-11-06 12:00:00 +0900
---
## 1. 작은 홈 하나로 달라지는 정답

- 실제 부품 중에는 눈으로 자세히 봐야 홈이나 돌기의 차이가 보이는 형상이 있었음
- 같은 기본 형상에서 일부만 바꾼 도면을 한 그룹(family)으로 묶음
- Triplet Loss로 스캔과 정답 도면은 가깝게, 비슷하지만 다른 도면은 멀게 학습함

<figure><img src="/assets/inspection/cad_2_reranking.png" alt="작은 홈만 다른 가상 도형"><figcaption>가상 도형을 겹쳤을 때 홈이 있는 영역에서만 윤곽 차이 발생</figcaption></figure>

## 2. 정답 도면을 목록에서 빼고 비교

- 유사한 도면을 한 batch에 넣자 Triplet을 사용한 세 설정에서 Top-1이 1.6~5.9%p 개선됨. 설정별 1회 결과임
- 정답이 없어도 항상 1위가 나오므로 **틀린 도면을 얼마나 거절하는지** 추가로 확인함
- 학습에 쓰지 않은 60개 그룹의 합성 스캔으로 평가함. 별도 보정 데이터의 95%가 통과하는 유사도 0.930을 기준으로 삼음

<figure class="paper-figure"><img src="/assets/inspection/metric.svg" width="760" height="240" alt="스캔과 CAD의 임베딩 유사도를 임계값과 비교하는 과정"><figcaption>유사도가 가장 높은 도면을 찾은 뒤 그 값이 임계값보다 낮으면 거절함</figcaption></figure>

| 도면 목록 구성 | 잘못 수락한 수 | 오수락률(FAR) |
|---|---:|---:|
| A · 다른 그룹만 있음 | 8 / 450 | 1.8% |
| B · 정답만 빼고 유사 도면은 남김 | 282 / 1,350 | **20.9%** |

## 3. 유사도 임계값만 높였을 때

미등록 스캔의 FAR을 약 1%로 제한한 뒤, 정답이 있는 스캔 1,350장의 정답 수락률(TMR)을 비교함.

| 임계값을 정한 조건 | 임계값 | 정답 수락률 |
|---|---:|---:|
| A | 0.934 | 92.1% |
| B | 0.978 | 24.9% |

- B에 맞추면 정답이 있는 경우까지 많이 거절함
- 최종적으로 크기를 바꾸기 전에 실제 길이를 비교하고, 임베딩 상위 5개 후보의 윤곽을 겹쳐 [도면별 최대 거리로 수락 여부를 결정함](/projects/search-align.html)

[단면 검사 프로젝트](/projects/inspection.html)
