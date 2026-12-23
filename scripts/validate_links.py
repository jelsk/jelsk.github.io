"""Check generated links and the research repositories actually shown in headers."""
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urljoin, urlsplit

HISTORY = Path(".agents/memory/project-history.md")
GITHUB = "https://github.com/"


def research_links():
    """Read the public research table shared with the writing skills."""
    expected = {}
    for line in HISTORY.read_text().splitlines():
        if not line.startswith("|") or GITHUB not in line:
            continue
        repo = re.search(r"\]\(https://github\.com/([^)]+)\)", line)
        pages = re.findall(r"`(/[^`]+)`", line)
        if not repo or not pages:
            raise ValueError(f"{HISTORY}: malformed research mapping")
        for url in pages:
            if url in expected:
                raise ValueError(f"{HISTORY}: duplicate {url}")
            expected[url] = repo[1]
    if not expected:
        raise ValueError(f"{HISTORY}: missing research mappings")
    return expected


class Links(HTMLParser):
    def __init__(self, root, page, errors):
        super().__init__()
        self.root, self.page, self.errors = root, page, errors
        self.base = "https://jelsk.github.io/" + page.relative_to(root).as_posix()
        self.in_repo = False
        self.repos = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "p":
            self.in_repo = "repo-line" in (attrs.get("class") or "").split()
        if tag == "a" and self.in_repo:
            self.repos.append(attrs.get("href"))
        for key in ("href", "src", "data-src", "poster"):
            value = attrs.get(key)
            if not value:
                continue
            url = urlsplit(urljoin(self.base, value))
            if url.hostname != "jelsk.github.io":
                continue
            dest = self.root / unquote(url.path).lstrip("/")
            if dest.is_dir():
                dest /= "index.html"
            if self.root not in dest.resolve().parents or not dest.is_file():
                self.errors.append(f"{self.page}: missing local target {url.path}")

    def handle_endtag(self, tag):
        if tag == "p":
            self.in_repo = False


def check_links(root):
    root = root.resolve()
    errors = []
    expected = research_links()
    pages = sorted(root.rglob("*.html"))
    for page in pages:
        parser = Links(root, page, errors)
        parser.feed(page.read_text())
        url = "/" + page.relative_to(root).as_posix()
        path = expected.pop(url, None)
        if path and parser.repos != [GITHUB + path]:
            errors.append(f"{url}: expected one header link to {path}")
    errors.extend(f"{url}: missing research page" for url in expected)
    if not pages:
        errors.append("Build the site first")
    return len(pages), errors


if __name__ == "__main__":
    try:
        count, errors = check_links(Path(sys.argv[1] if len(sys.argv) > 1 else "_site"))
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc))
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Checked links in {count} pages")
