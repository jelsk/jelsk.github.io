---
name: chirpy-preview
description: "Jekyll 사이트를 로컬에서 빌드하고 모바일 및 데스크톱 화면을 확인할 때 사용"
---

# Chirpy 미리보기

저장소 루트에서 Ruby 3.4, `bundle check`, Python 환경과 Chrome을 확인. 기존 서버의 경로와 포트를 확인하고 포트가 사용 중이면 다른 포트를 지정. 별도 작업 트리의 서버와 혼동하지 않음.

- `./scripts/preview.sh`는 기본적으로 배포 조건의 미리보기. `PORT=8013 ./scripts/preview.sh`로 포트를 바꾸면 화면 검사에도 `--port 8013` 사용.
- `./scripts/preview.sh --drafts`는 로컬 초안·미래 날짜 글 확인용. 작업 트리에 둔 원자료와 비공개 글은 GitHub에 추가하지 않음. 미래 글은 게시일이 지난 뒤 실제 배포 빌드가 필요함.
- `./scripts/preview.sh --build`는 서버 없이 배포 조건으로 빌드. 동시에 두 서버가 같은 `_site`를 쓰지 않도록 함.

## 배포 전 확인

1. `python3 scripts/validate_content.py --list`로 등록된 본문·탭과 경로를 확인. 배포 조건으로 서버를 시작하고 다른 터미널에서 아래 검사 실행.
2. `python3 scripts/validate_links.py`와 `python3 scripts/check_publication.py --site`로 내부 경로, 연구 코드 연결, 공개 범위를 확인. 외부 접근 가능 여부는 필요한 링크만 별도로 확인.
3. `python3 scripts/validate_layout.py --chrome` 실행. Playwright Chromium을 설치한 경우 `--chrome` 생략. 필수 CSS가 누락되면 먼저 환경을 확인. 외부 요청을 막는 자동 검사에서는 외부 스크립트의 상호작용을 보장하지 않음.
4. [화면 기준](../../rules/design-system.md)과 [Markdown 규칙](../../rules/markdown-style.md)에 따라 실제 브라우저에서 긴 제목, 표·수식 스크롤, 확대, 캡션을 확인. 실패 시 대상 URL과 너비, 사용한 모드, 미확인 항목을 구분해 보고.
