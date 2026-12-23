# jelsk.github.io

정인하의 포트폴리오와 블로그입니다. 주소: https://jelsk.github.io

GitHub Actions가 Jekyll로 변환해 배포합니다.

- 글 추가: `_posts/YYYY-MM-DD-제목.md`
- 프로젝트 추가: `_projects/이름.html`
- 메뉴: `_tabs/`

테마: [Chirpy](https://github.com/cotes2020/jekyll-theme-chirpy)(MIT, Cotes Chung). `_layouts`와 `_includes`의 일부를 고쳐 사용합니다.

## 작업 환경

- [AGENTS.md](AGENTS.md)에서 작업별 Skill, 규칙, 예시 및 인계 문서 확인
- Ruby 3.4와 Bundler 사용. 저장소 루트에서 아래 명령 실행
- 로컬 미리보기는 기본적으로 http://127.0.0.1:8012 에서 실행. 포트 변경 시 `PORT=8013 ./scripts/preview.sh` 사용

```sh
bundle install
./scripts/preview.sh
```

## 공개 전 검증

Python 3.11 이상 권장. 서버를 실행한 상태에서 다른 터미널로 화면 검사 진행.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install PyYAML playwright pymupdf
python3 scripts/validate_content.py
python3 scripts/validate_links.py
python3 scripts/validate_layout.py --chrome
python3 scripts/check_publication.py --staged
```

- Chrome이 없는 환경은 `python3 -m playwright install chromium` 실행 후 `--chrome` 생략
- 링크 검사는 기본적으로 `_site` 내부 경로만 확인. 레이아웃 검사는 목록에 연결된 글을 대상으로 실행
- PDF 그림은 `python3 scripts/extract_figures.py --help` 참조. 저장소 밖에서 추출한 뒤 개인정보 및 출처 검토
- 자동 검사는 보조 수단임. 게시할 문서와 이미지, 실제 실험 근거는 직접 확인
- `main` 푸시 시 기존 Pages 워크플로에서 빌드 및 배포 진행
