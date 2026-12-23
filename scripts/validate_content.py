"""Check authored pages, skill references and public code mappings before building."""
import argparse
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
from zoneinfo import ZoneInfo

import yaml

from validate_agents import check_agents, front_matter
from validate_links import research_links

SEOUL = ZoneInfo("Asia/Seoul")
REQUIRED = {
    "_posts": ("title", "description", "date"),
    "_projects": ("title", "description", "period", "order"),
    "projects": ("title", "description", "layout", "section", "period"),
    "_tabs": ("title", "order", "icon"),
}
PLACEHOLDER = re.compile(
    r"⟦[^⟧]+⟧|YYYY[.-]MM|OWNER/REPO|\]\(URL\)|"
    r"동일 평가 세트 \| 값 \||그림이 필요한 경우 출처"
)


@dataclass
class Document:
    source: Path
    group: str
    url: str
    published: bool


def document(path, group, meta):
    """Resolve this repository's default routes. Jekyll checks actual destinations too."""
    for key in REQUIRED[group]:
        value = meta.get(key)
        if key == "order":
            if type(value) is not int:
                raise ValueError("order must be an integer")
        elif key != "date" and (not isinstance(value, str) or not value.strip()):
            raise ValueError(f"missing or empty {key}")

    visible = meta.get("published", True)
    if type(visible) is not bool:
        raise ValueError("published must be true or false")
    if group == "_posts":
        match = re.fullmatch(r"(\d{4}-\d\d-\d\d)-(.+)", path.stem)
        if not match:
            raise ValueError("expected YYYY-MM-DD-slug")
        try:
            value = re.sub(r"\s*([+-]\d\d):?(\d\d)$", r"\1:\2", str(meta["date"]))
            stamp = datetime.fromisoformat(value)
        except (KeyError, ValueError):
            raise ValueError("invalid or missing date")
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=SEOUL)
        if stamp.astimezone(SEOUL).date().isoformat() != match[1]:
            raise ValueError("filename and date disagree in Asia/Seoul")
        visible = visible and stamp <= datetime.now(SEOUL)
        default = f"/blog/{meta.get('slug', match[2])}.html"
    elif group == "_tabs":
        default = f"/{path.stem}/"
    elif group == "_projects":
        default = f"/projects/{path.stem}.html"
    else:
        if meta["layout"] != "post" or meta["section"] != "/projects/":
            raise ValueError("detail pages require layout post and section /projects/")
        default = "/" + path.with_suffix(".html").as_posix()
    url = meta.get("permalink", default)
    if not isinstance(url, str) or not url.startswith("/") or urlsplit(url).netloc:
        raise ValueError("expected a local absolute permalink")
    if "?" in url or "#" in url or ".." in unquote(url).split("/"):
        raise ValueError("invalid permalink")
    return Document(path, group, url, visible)


def check_body(path, title, body, errors):
    body = re.sub(r"(?ms)^(```|~~~).*?^\1[^\n]*", "", body)
    depth = 1
    for h in re.finditer(r"^(#+) (.+)|<h([1-6])\b", body, re.M):
        level = int(h[3]) if h[3] else len(h[1])
        if level == 1 or level > 6:
            errors.append(f"{path}: unexpected heading level H{level} after H{depth}")
        elif level > depth + 1:
            print(f"Review heading hierarchy in {path}: H{depth} to H{level}")
        depth = level
    if "?" in title or re.search(r"^(?![-#|]).*(?:했다|이다)\.$", body, re.M):
        print(f"Review writing style in {path}")
    return body


def inventory():
    docs, errors, destinations, orders = [], [], {}, {}
    for group in REQUIRED:
        for path in sorted(Path(group).rglob("*")):
            if path.suffix.lower() not in (".md", ".html") or not path.is_file():
                continue
            try:
                meta, body = front_matter(path.read_text())
                doc = document(path, group, meta)
            except (OSError, ValueError, yaml.YAMLError) as exc:
                errors.append(f"{path}: {exc}")
                continue
            docs.append(doc)
            body = check_body(path, meta["title"], body, errors)
            if (PLACEHOLDER.search(str(meta)) or PLACEHOLDER.search(body)
                    or meta["title"].strip() == "문서 제목"
                    or meta.get("description") == "주요 변경과 결과"
                    or meta.get("kind") in ("소속 및 역할", "글 유형")):
                errors.append(f"{path}: unfilled template")
            if group in ("_tabs", "_projects"):
                order = (group, meta["order"])
                if order in orders:
                    errors.append(f"{path}: duplicate order with {orders[order]}")
                orders[order] = path
            dest = unquote(doc.url)
            if dest.endswith("/"):
                dest += "index.html"
            if dest in destinations:
                errors.append(f"{path} and {destinations[dest]}: duplicate destination {dest}")
            destinations[dest] = path
    if not docs:
        errors.append("No content found")
    return docs, errors


def check_repositories(docs):
    errors = []
    expected = research_links()
    config = Path("_data/repositories.yml")
    actual = yaml.safe_load(config.read_text())
    if not isinstance(actual, dict):
        raise ValueError(f"{config}: expected page mappings")
    urls = {d.url for d in docs}
    for url, path in expected.items():
        if url not in urls:
            errors.append(f"{url}: missing source for research mapping")
        data = actual.get(url)
        if not isinstance(data, dict) or data.get("path") != path:
            errors.append(f"{config}: {url} expected {path}")
            continue
        repo, _, branch = path.partition("/tree/")
        label = data.get("label")
        if (not isinstance(label, str) or repo not in label or
                (branch and branch not in label.split())):
            errors.append(f"{config}: {url} label must identify {path}")
    for url in actual.keys() - expected.keys():
        errors.append(f"{config}: {url} missing from project-history.md")
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="show source, URL and visibility")
    args = parser.parse_args()
    docs, errors = inventory()
    try:
        errors.extend(check_agents())
        errors.extend(check_repositories(docs))
    except (OSError, ValueError, yaml.YAMLError) as exc:
        errors.append(str(exc))
    if args.list:
        for doc in docs:
            print(doc.source, doc.url, "published" if doc.published else "not in production")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Checked {len(docs)} documents, agent configuration and repository mappings")
