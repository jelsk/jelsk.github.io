---
name: portfolio-review
description: "콘텐츠 변경을 검토하거나 GitHub 게시 전 공개 범위와 렌더링을 점검할 때 사용"
---

# 통합 검토

작업 전 `git status --short --branch`, 작업 트리와 인덱스 diff, 새 파일을 확인. 검토 전용 요청에서는 수정하지 않음. 기존 문제와 이번 변경으로 생긴 문제를 분리함.

## 검토 범위

- 글·제목·설명 변경은 [문체](../../../.codex/agents/writing-reviewer.toml), 수치·논문·기여·코드는 [연구](../../../.codex/agents/research-reviewer.toml) 기준 적용.
- 이미지·표·수식·탭·레이아웃 변경은 [화면](../../../.codex/agents/frontend-reviewer.toml) 기준으로 [배포 조건 검사](../chirpy-preview/SKILL.md) 진행.
- 게시 대상 전체에는 [공개](../../../.codex/agents/publication-reviewer.toml) 기준과 [공개 규칙](../../rules/confidentiality.md) 적용. 역할별 위임 없이도 기준을 직접 사용.
- `python3 scripts/validate_content.py`로 설정과 문서를 검사. 검사기 변경 시 `python3 -m unittest discover -s scripts/tests -v` 실행. 스테이징 대상은 [Git 절차](../../rules/git-workflow.md)에 따라 별도로 대조.

## 판단과 보고

| 판정 | 기준 | 처리 |
|---|---|---|
| 게시 보류 | 공개 근거 불명, 잘못된 연구 결과, URL 충돌 | 해당 자료를 제외하거나 근거를 확인하고 재검사 |
| 수정 필요 | 잘못된 branch, 표시 불가, 필수 항목 누락 | 변경 범위 내에서 수정 후 실패한 검사 반복 |
| 확인 필요 | 원자료 부족, 필수 도구 미실행 | 한계와 필요한 질문을 명시. 공개 여부에 영향을 주면 보류 |
| 개선 권장 | 설명 순서, 경미한 표현 중복 | 선택 가능한 수정안 제시 |
| 검토 완료 | 변경 범위의 필수 근거와 검사 확인 | 완료 범위를 명시 |

문제마다 판정, 파일·행 또는 URL, 근거, 영향, 수정안, 검증 상태를 보고. 가장 높은 위험을 먼저 표시하며 범위 밖의 기존 문제는 별도 기록. 최종적으로 검토 결과와 요청받은 외부 작업 범위를 구분. 검토 통과만으로 커밋·푸시하지 않음.
