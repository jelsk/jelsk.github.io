---
title: About
icon: fas fa-user
order: 1
permalink: /
---
가톨릭대학교 데이터사이언스학과에 재학 중이며, 컴퓨터 비전 연구실에서 음성에 맞춰 얼굴과 입술 영상을 생성하는 모델을 연구함

## 하고 싶은 것

AI Engineer. 한 분야로 한정하지 않고 데이터 준비, 모델 구현, 학습, 평가까지 전체 과정에 관심이 있음

## 할 수 있는 것

- **생성 모델**: 3DGS 기반 발화자 얼굴 생성 모델에 LoRA와 sync loss를 적용하고 평가해 본 경험이 있음
- **모델 설계**: 음성으로 입술 latent의 변화량을 예측하는 attention 생성기를 PyTorch로 구현해 본 경험이 있음
- **데이터**: HDTF 영상 약 400개의 얼굴 정렬, 입술 영역 추출, audio feature 정렬 과정을 구현해 본 경험이 있음
- **평가**: PSNR, SSIM, LPIPS, LSE-C/D, Temporal Warping Error로 화질, 동기화, 시간적 안정성을 비교해 본 경험이 있음

AI 코딩 도구로 실험 코드를 작성하고 결과를 분석했으며, 채택 여부는 측정값을 직접 확인하고 결정함

## 프로젝트

{% for p in site.projects %}
- [{{ p.short | default: p.title }}]({{ p.url | relative_url }}) ({{ p.period }})
{%- endfor %}
