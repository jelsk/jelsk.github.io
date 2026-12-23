"""Verify local links and image paths. No requests to external services."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else '_site').resolve()
errors = []
class Links(HTMLParser):
    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key not in ('href', 'src', 'data-src', 'poster') or not value:
                continue
            u = urlsplit(urljoin(base, value))
            if u.hostname != 'jelsk.github.io':
                continue
            dest = root / unquote(u.path).lstrip('/')
            if dest.is_dir():
                dest /= 'index.html'
            if root not in dest.resolve().parents or not dest.is_file():
                errors.append(f'{page}: {value}')
pages = list(root.rglob('*.html'))
for page in pages:
    base = 'https://jelsk.github.io/' + page.relative_to(root).as_posix()
    Links().feed(page.read_text())
if not pages or errors:
    raise SystemExit('\n'.join(errors) or 'Build the site first')
print(f'Checked links in {len(pages)} pages')
