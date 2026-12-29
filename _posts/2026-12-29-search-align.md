---
title: "CAD 검색의 도면별 수락 기준과 정렬 시간 단축"
date: 2026-12-29 09:40:00 +0900
period: "2026.12"
topic: Computer Vision
permalink: /projects/search-align.html
description: "실제 스캔 238장에서 1위는 모두 정답이었지만 합성 데이터로 정한 허용치에서는 전부 거절됐음."
kind: 단면 검사 · 실험 기록
links:
  - {title: "단면 검사 프로젝트", url: "/projects/inspection.html"}
---
<figure class="paper-figure"><img src="/assets/inspection/pipeline.svg" width="760" height="330" alt="검색에서 구한 회전각과 이동량을 정렬 단계로 전달하는 과정"><figcaption>도면 후보를 겹칠 때 구한 회전각과 이동량을 마지막 ICP 정렬에 재사용함</figcaption></figure>

## 1. 도면의 작은 홈까지 비교

- 실제 길이가 ±3% 이내인 후보 중 [임베딩 유사도](/blog/metric-learning.html) 상위 5개를 스캔에 겹침
- 두 윤곽 사이의 거리를 양방향으로 구함. 95백분위수로 비교하면 작은 홈의 차이가 사라질 수 있어 최대 거리(dmax)를 사용함

## 2. 정답이어도 거절된 이유

- 합성 데이터에서 구한 허용치는 0.133 mm였지만 실제 부품은 모서리나 면 위치가 도면과 0.2~0.4 mm씩 달랐음
- 도면마다 가장 가까운 다른 도면과의 dmax를 구해 절반을 허용치로 정하고 0.5~2.0 mm로 제한함

<figure><img src="/assets/inspection/cad_3_tolerance.png" alt="도면 간 거리에 따라 달라지는 수락 범위"><figcaption>인접한 CAD와의 거리에 따른 수락 범위 비교(개념도)</figcaption></figure>

| 평가 조건 | 고정 0.5 mm | 도면별 허용치 |
|---|---:|---:|
| 실제 7종 451장 · 정답 수락 | 194장 | **447장** |
| 정답을 뺀 합성 2,297장 · 오수락률 | 1.1% | **6.6%** |

- 실제 부품을 더 많이 수락하는 대신 미등록 부품을 잘못 수락하는 비율도 높아졌음
- 실제 7종에는 비슷한 도면이 없었고 허용치 설정과 평가에 일부 같은 데이터를 사용함. 신규 부품에서 재검증이 필요함

## 3. 검색에서 이미 구한 자세로 정렬 시작

<figure><img src="/assets/inspection/cad_4_alignment.png" alt="정렬 단계 비교"><figcaption>기하 재정렬 단계의 자세를 초기값으로 사용하면서 생략한 과정(가상 도형)</figcaption></figure>

- 후보 비교 단계에서 회전각과 이동량을 구했는데 정렬 단계에서 다시 방향을 찾고 있었음
- 이 값을 초깃값으로 넘겨 후보 생성과 비교를 생략하고 마지막 ICP 정합만 수행함
- 개발 서버의 스캔 304장 기준 장당 평균 정렬 시간이 **0.525초 → 0.083초**로 줄었음

[엣지 장비 238장의 전체 검사 결과](/projects/inspection.html)
