---
title: "LatentSync: 모델이 음성을 듣지 않고 입 모양을 맞히는 문제"
date: 2026-02-01 12:00:00 +0900
period: "2026.02"
description: "LatentSync가 다룬 shortcut learning 문제와, ADLip에서 같은 문제를 다룬 과정"
kind: 논문 읽기
links:
  - {title: "논문", url: "https://arxiv.org/abs/2412.09262"}
  - {title: "ADLip 소개", url: "/projects/adlip.html"}
  - {title: "ADLip 코드", url: "https://github.com/jelsk/ADLip"}
---
## Overview

- LatentSync 논문에서 다룬 shortcut learning 문제와 ADLip에서 유사한 문제가 발생한 조건 비교
    - LatentSync는 입을 가린 영상에서 주변 얼굴 정보만으로 입 모양을 추정할 수 있었음
    - ADLip은 같은 영상의 다른 시점 입술을 reference로 사용해 reference를 그대로 출력하는 경우가 있었음
- **확인할 내용**
    1. 입력에서 어느 영역까지 가려야 음성에 의존하게 되는지 확인
    2. SyncNet loss를 latent와 복원한 image에 각각 적용했을 때 결과 비교

## 진행 내용

### LatentSync

#### 입력 영역에 따른 shortcut learning


- 입을 가려도 볼, 눈, 얼굴 근육은 보이기 때문에 음성 없이도 입 모양을 어느 정도 예측할 수 있음
- 가리는 영역을 넓힐수록 음성에 의존하게 되어 sync 점수가 올라감

<figure><img src="/assets/blog/latentsync-shortcut.png" alt="가린 영역 네 가지와 sync 점수. SyncNet이 없으면 2.5, 4.3, 4.6, 6.7이고 있으면 8.3, 8.6, 8.9, 9.1"><figcaption>가린 영역별 sync 점수. 높을수록 좋음. 출처: Li et al., <a href="https://arxiv.org/abs/2412.09262v2">LatentSync</a> Figure 2, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></figcaption></figure>

- SyncNet loss를 쓰면 가린 영역의 크기와 관계없이 점수가 높게 유지됨

#### SyncNet loss 적용 위치

<figure><img src="/assets/blog/latentsync-framework.png" alt="LatentSync 전체 구조"><figcaption>전체 구조. 오른쪽 점선 안이 학습할 때만 쓰는 부분. 출처: Li et al., <a href="https://arxiv.org/abs/2412.09262v2">LatentSync</a> Figure 3, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></figcaption></figure>

- SyncNet loss: 생성한 16프레임과 음성이 맞는지 평가해 학습에 사용
    - latent가 아니라 decode한 이미지에 적용. VAE encoding에서 입술 정보가 손실되기 때문
- 2단계 학습: 1단계는 화면 복원, 2단계는 temporal layer와 audio layer만 학습
- TREPA: VideoMAE-v2 feature를 GT와 비교해 프레임 간 떨림을 줄임

| 설정 (HDTF) | Sync_conf ↑ | FVD ↓ |
|---|---:|---:|
| SyncNet 없음 | 4.6 | 220.37 |
| latent에 적용 | 7.9 | 180.45 |
| 이미지에 적용 | 8.9 | 162.74 |

#### SyncNet 학습 조건

<figure id="latentsync-stability" class="paper-figure" style="max-width:540px"><img src="/assets/figures/latentsync-stability.png" width="1210" height="768" alt="Wav2Lip SyncNet과 StableSyncNet의 학습 step별 loss 곡선"><figcaption><b><a href="https://arxiv.org/abs/2412.09262v2">LatentSync</a> · 발표 자료 19쪽</b>　동일 step에서 Wav2Lip SyncNet(파란색)과 StableSyncNet(주황색)의 loss 비교 · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></figcaption></figure>

- loss가 0.69에서 줄지 않는 문제가 있음. 맞음/틀림을 반반으로 찍는 수준
- batch size 1024, 16프레임, embedding 2048에서 안정적으로 수렴
    - embedding은 클수록 좋은 것이 아니라 4096, 6144에서는 오히려 수렴이 어려워짐

### ADLip 적용 과정

#### Reference와 audio 입력을 변경한 실험

- 같은 audio를 입력하고 reference만 바꾼 경우 → 발화에 따른 입 움직임은 유지되어야 함
- reference를 고정하고 audio를 바꾼 경우 → 음성에 따라 입 모양이 달라져야 함

#### 학습 방법 변경 순서

1. 정답과 다른 시점의 입술을 ref로 사용 (2026.03)
    - 정답을 그대로 출력하는 경우를 막음. [공개 코드](https://github.com/jelsk/ADLip/blob/main/data/dataset.py)에서는 정답과 기준 구간의 시작점을 최소 50프레임 떨어뜨림
2. 음성을 쓰지 않으면 loss가 커지게 변경 (2026.03)
    - 같은 음성, 다른 ref → 결과가 비슷해야 함
    - 정상 음성과 무음 → 결과가 달라야 함
3. 무음 대신 다른 샘플의 음성과 비교 (2026.03)
    - 무음보다 자연스러운 비교 대상이라고 판단
    - 무음일 때는 ref를 유지하는 loss도 추가
4. SyncNet loss 추가 (2026.04)
    - 음성에 맞는 입 모양을 직접 가이드하는 신호가 없어서 shortcut 문제가 발생한다고 판단
    - 이후 LatentSync의 SyncNet으로 변경해 생성한 16프레임에 적용

#### ADLip 실험 결과

| 설정 | LSE-C ↑ | LSE-D ↓ |
|---|---:|---:|
| sync loss 없음 | 0.083 | 14.983 |
| LatentSync의 SyncNet 사용 | 5.472 | 9.071 |

- LatentSync의 SyncNet 적용 후 LSE-C가 0.083 → 5.472로 증가함
    - 앞의 1~3번 조건은 각각의 효과를 분리해 비교한 결과가 없음
    - 동일 reference에서 음성만 바꿨을 때의 변화량은 별도로 측정할 필요가 있음

## 정리

- 음성을 조건으로 넣는 것만으로는 모델이 음성을 사용한다고 볼 수 없음
- 음성에 맞는 입 모양을 직접 가이드하는 loss가 필요하다고 판단
