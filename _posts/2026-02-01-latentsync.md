---
topic: Generative Models
title: "LatentSync: 모델이 음성을 듣지 않고 입 모양을 맞히는 문제"
date: 2026-02-01 12:00:00 +0900
period: "2026.02"
description: "기준 입술을 바꾸면 결과가 달라졌음. 모델이 실제로 음성을 참조하는지 입력을 나눠 확인함."
kind: 논문 읽기
links:
  - {title: "논문", url: "https://arxiv.org/abs/2412.09262"}
  - {title: "ADLip 소개", url: "/projects/adlip.html"}
  - {title: "ADLip 코드", url: "https://github.com/jelsk/ADLip"}
---
## 1. 입을 가려도 남는 단서

- LatentSync에서는 입을 가려도 볼과 얼굴 근육의 움직임으로 입 모양을 추측할 수 있었음
- 같은 모델에서 가리는 범위를 넓히자 음성 동기화 점수가 올라갔음

<figure><img src="/assets/blog/latentsync-shortcut.png" alt="가린 영역 네 가지와 sync 점수. SyncNet이 없으면 2.5, 4.3, 4.6, 6.7이고 있으면 8.3, 8.6, 8.9, 9.1"><figcaption>가린 영역별 sync 점수. 높을수록 좋음. 출처: Li et al., <a href="https://arxiv.org/abs/2412.09262v2">LatentSync</a> Figure 2, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></figcaption></figure>

## 2. ADLip에서 입력을 하나씩 바꾼 이유

기준 입술을 그대로 따라 그리면 복원 오차가 작아도 음성과 맞지 않을 수 있었음.

| 고정한 입력 | 바꾼 입력 | 확인할 내용 |
|---|---|---|
| 음성 | 기준 입술 | 기준 입술이 달라도 발음이 유지되는지 |
| 기준 입술 | 음성 | 입 모양이 발음에 맞게 바뀌는지 |

- 정답과 같은 순간의 입술을 참조하지 않도록 [두 구간의 시작점](https://github.com/jelsk/ADLip/blob/main/data/dataset.py)을 최소 50프레임 떨어뜨림
- 처음에는 음성을 0으로 만든 경우와 비교했고, 이후 다른 샘플의 음성도 사용함
- [세 샘플을 확인한 실험](/blog/adlip-attention.html)에서 음성을 바꾸면 출력도 달라졌으나, 한 샘플은 음성을 뺐을 때 정답에 더 가까웠음

## 3. 발음과 입 모양을 직접 비교

<figure><img src="/assets/blog/latentsync-framework.png" alt="LatentSync 전체 구조"><figcaption>전체 구조. 오른쪽 점선 안이 학습할 때만 쓰는 부분. 출처: Li et al., <a href="https://arxiv.org/abs/2412.09262v2">LatentSync</a> Figure 3, <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></figcaption></figure>

- LatentSync 논문의 HDTF 실험에서 SyncNet을 적용한 위치에 따라 동기화 점수(Sync_conf)가 달라졌음
    - 미적용 4.6 → latent에 적용 7.9 → 복원한 이미지에 적용 8.9
- ADLip에서도 생성한 입술을 원래 얼굴에 합성하고 연속 16프레임과 음성을 SyncNet에 입력함
- **LatentSync의 SyncNet으로 학습한 ADLip의 LSE-C는 5.472였음.** 비교를 위해 동기화 손실을 제외하면 0.083이었음

### SyncNet 학습 안정성

- LatentSync 논문에서는 SyncNet의 loss가 0.69 부근에서 더 줄지 않는 경우가 있었음. Batch size 1024, 연속 16프레임, embedding 차원 2048을 사용했을 때 안정적으로 수렴함

<figure id="latentsync-stability" class="paper-figure" style="max-width:540px"><img src="/assets/figures/latentsync-stability.png" width="1210" height="768" alt="Wav2Lip SyncNet과 StableSyncNet의 학습 step별 loss 곡선"><figcaption><b><a href="https://arxiv.org/abs/2412.09262v2">LatentSync</a> · 발표 자료 19쪽</b>　동일 step에서 Wav2Lip SyncNet(파란색)과 StableSyncNet(주황색)의 loss 비교 · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a></figcaption></figure>

[ADLip 전체 실험 결과](/projects/adlip.html#캡스톤-실험-결과)
