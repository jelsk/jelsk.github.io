# Git 작업 절차

1. 원격 저장소, branch, 사용자 설정, 미커밋 작업 확인. 기존 변경이 있으면 대상 경로만 스테이징하거나 깨끗한 worktree에서 작업.
2. 관련 검사를 실행하고 git diff --cached --stat 및 git diff --cached --check 확인. 생성물, 로컬 전용 자료 제외.
3. 사용자가 허용한 범위에서 커밋·푸시. main 푸시는 Pages 자동 배포를 유발할 수 있음. 미리보기만 요청한 경우 로컬에서 종료.
4. 원격 변경이 있으면 먼저 차이 확인. 자동 강제 푸시 금지. 저장소 공개 설정, 외부 문서 변경도 해당 요청이 있는 경우에만 진행.
5. git rev-parse HEAD 결과를 git ls-remote origin refs/heads/main과 대조. 해당 SHA의 Actions 실행 결과와 페이지 반영 상태를 구분해 보고.
