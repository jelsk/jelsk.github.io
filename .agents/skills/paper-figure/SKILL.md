---
name: paper-figure
description: "PDF에서 관련 그림을 추출해 프로젝트와 블로그에 배치할 때 사용"
---

# 논문 그림 배치

저장소 루트의 AGENTS.md 기준 적용.

1. 캡션과 주변 본문을 확인해 페이지와 영역 결정. scripts/extract_figures.py --help 확인
2. 원본 저장소 밖에서 먼저 추출하고 학번, 저자 연락처, 주변 문단, 잘린 라벨 점검
3. 검토된 그림만 assets에 옮기고 alt와 출처 추가. 실제 화면에서 비율과 확대 확인

## 참고 자료

- [rules/design-system.md](../../rules/design-system.md)
- [rules/confidentiality.md](../../rules/confidentiality.md)
