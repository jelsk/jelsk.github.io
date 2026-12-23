# 정인하 포트폴리오 작업 지침

한국어로 작업하고 사용자 요청 범위를 우선함. GitHub 저장소와 Pages 모두 공개됨.

## 작업 시작

1. 가능하면 이 저장소를 작업 폴더로 열기. 상위 폴더에서 시작했다면 대상 저장소의 `AGENTS.md`를 직접 열고 이후 경로와 명령의 기준을 그 루트로 맞춤. `git remote -v`, `git status --short --branch`, `git log -1 --oneline`으로 대상과 기존 변경 확인.
2. [인계](.agents/memory/handoff.md)와 [결정 기록](.agents/memory/decisions.md) 확인. 과거 기록이 다르면 최신 사용자 지시와 현재 파일을 기준으로 판단.
3. 요청에 해당하는 Skill부터 열고 필요한 규칙과 예시만 따라감. Codex에서 아래 이름이 목록에 없거나 Claude Code에서 자동 인식되지 않으면 링크로 직접 읽음. 적용할 Skill과 핵심 규칙이 요청과 맞는지 확인.

| 요청 | Skill |
|---|---|
| 콘텐츠 분류, 소개 및 메뉴 | [portfolio-writing](.agents/skills/portfolio-writing/SKILL.md) |
| 프로젝트와 연구 성과 | [project-writing](.agents/skills/project-writing/SKILL.md) |
| 스터디, 논문 리뷰, 실험 과정 | [blog-writing](.agents/skills/blog-writing/SKILL.md) |
| 기존 글 수정·통합, 관련 문서 동기화, 정기 점검 | [content-maintenance](.agents/skills/content-maintenance/SKILL.md) |
| 수치, 논문, 코드 대조 | [research-review](.agents/skills/research-review/SKILL.md) |
| PDF 그림 추출과 배치 | [paper-figure](.agents/skills/paper-figure/SKILL.md) |
| 연구 저장소 README | [github-readme](.agents/skills/github-readme/SKILL.md) |
| Jekyll 빌드 및 화면 확인 | [chirpy-preview](.agents/skills/chirpy-preview/SKILL.md) |
| 변경 검토 및 공개 준비 | [portfolio-review](.agents/skills/portfolio-review/SKILL.md) |

## 작성과 검토

- 글 작성 전 [문체](.agents/rules/writing-style.md), [Markdown](.agents/rules/markdown-style.md), [예시](.agents/examples/content-index.md) 확인. 제목과 본문을 함께 검토.
- 수치와 그림은 [연구 기록](.agents/rules/research-integrity.md)에 따라 출처, 조건, 기여 범위를 대조. 확인되지 않은 원인과 수치를 만들지 않음.
- [공개 범위](.agents/rules/confidentiality.md)와 [Git 절차](.agents/rules/git-workflow.md) 준수. 검토 통과와 공개 권한을 구분.
- 변경 유형에 따라 [문체](.codex/agents/writing-reviewer.toml), [연구](.codex/agents/research-reviewer.toml), [화면](.codex/agents/frontend-reviewer.toml), [공개](.codex/agents/publication-reviewer.toml) 기준을 직접 적용. 위임은 사용자 요청이나 적용 지침이 명시한 경우에만 진행.
- 검토만 요청받으면 발견 사항부터 보고. 변경 후에는 글별 변경점, 검사 대상·결과, 실제 확인한 미리보기와 미검증 사항을 보고. 푸시한 경우 원격 SHA와 배포 결과 구분.
- 장기 결정만 공개 가능한 범위에서 memory에 남김. 원자료, 대화 원문, 임시 경로 제외.

## 검사 진입점

저장소 루트에서 Python 3.11 이상과 PyYAML 사용. Python 3.9~3.10에서는 tomli 추가. [설치 안내](README.md) 참조.

- 콘텐츠·설정 검사 `python3 scripts/validate_content.py`
- 자동 검사 회귀 테스트 `python3 -m unittest discover -s scripts/tests -v`. Playwright 화면 테스트까지 실행할 때는 명령 앞에 `BROWSER_TESTS=chrome` 또는 `BROWSER_TESTS=chromium` 지정.
- 화면과 링크는 [미리보기 절차](.agents/skills/chirpy-preview/SKILL.md), 공개 전 판단은 [통합 검토 절차](.agents/skills/portfolio-review/SKILL.md) 참조.
