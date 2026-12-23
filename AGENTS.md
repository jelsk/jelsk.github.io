# 정인하 포트폴리오 작업 지침

한국어로 작업하고 사용자 요청 범위를 우선함. GitHub Pages와 저장소 모두 공개됨.

## 세션 시작

1. `git status --short --branch`, `git log -1 --oneline`으로 현재 상태 확인. 기존 미커밋 작업 보존.
2. [.agents/memory/handoff.md](.agents/memory/handoff.md)와 [결정 기록](.agents/memory/decisions.md) 확인. 기록과 실제 파일이 다르면 최신 사용자 지시와 현재 파일 기준으로 판단.
3. 아래 작업에 맞는 `.agents/skills/<이름>/SKILL.md`만 열고 연결된 규칙과 예시 참고. 자동 탐색을 지원하지 않는 환경에서는 직접 읽기.

| 요청 | Skill |
|---|---|
| 콘텐츠 분류, 소개 및 메뉴 | portfolio-writing |
| 프로젝트와 연구 성과 | project-writing |
| 스터디, 논문 리뷰, 실험 과정 | blog-writing |
| 수치, 논문, 코드 대조 | research-review |
| PDF 그림 추출과 배치 | paper-figure |
| 연구 저장소 README | github-readme |
| Jekyll 빌드 및 화면 확인 | chirpy-preview |
| 변경 검토 및 공개 준비 | portfolio-review |

## 작업 기준

- 글 작성 전 [문체](.agents/rules/writing-style.md), [Markdown](.agents/rules/markdown-style.md), [예시](.agents/examples/content-index.md) 확인. 제목과 본문을 함께 검토.
- 수치와 그림은 자료에서 확인하고 출처, 실험 조건, 기여 범위를 기록. [연구 기록](.agents/rules/research-integrity.md) 참고.
- [공개 범위](.agents/rules/confidentiality.md)와 [Git 절차](.agents/rules/git-workflow.md) 준수. 로컬 작업과 외부 공개 권한을 구분.
- 필요시 `.codex/agents/`의 역할별 검토 기준 활용. 위임은 사용자가 요청하거나 적용 지침에서 명시한 경우에만 진행.
- 변경 후 관련 검사 실행. 글별 변경점은 표로 보고하고 미리보기 링크와 미검증 사항 명시. 푸시한 경우 원격 SHA와 배포 상태 구분.
- 지속할 결정이 생기면 공개 가능한 범위만 memory에 기록. 임시 경로와 대화 원문 제외.
