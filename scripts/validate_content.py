"""Check front matter, heading levels and skill references from the repository root."""
from pathlib import Path
import re
import yaml

errors = []
urls = set()
for directory in ('_posts', '_projects'):
    for path in sorted(Path(directory).glob('*')):
        if path.suffix not in ('.md', '.html'):
            continue
        parts = path.read_text().split('---\n', 2)
        if len(parts) != 3 or parts[0]:
            errors.append(f'{path}: missing front matter')
            continue
        meta = yaml.safe_load(parts[1]) or {}
        for field in ('title', 'description', 'date' if directory == '_posts' else 'order'):
            if meta.get(field) in (None, ''):
                errors.append(f'{path}: missing {field}')
        slug = re.sub(r'^\d{4}-\d\d-\d\d-', '', path.stem)
        if directory == '_posts' and slug == path.stem:
            errors.append(f'{path}: expected YYYY-MM-DD-slug')
        url = meta.get('permalink', f'{directory}/{slug}')
        if url in urls:
            errors.append(f'{path}: duplicate {url}')
        urls.add(url)
        body = re.sub(r'(?ms)^```.*?^```[^\n]*', '', parts[2])
        level = 1
        for h in re.finditer(r'^(#+) (.+)|<h([1-6])\b', body, re.M):
            depth = int(h[3]) if h[3] else len(h[1])
            if depth == 1 or depth > level + 1 or depth > 6:
                print(f'Review heading depth in {path}: {h[0][:70]}')
            level = depth
        if '?' in str(meta['title']) or re.search(r'^(?![-#|]).*(?:했다|이다)\.$', body, re.M):
            print(f'Review writing style in {path}')
for path in Path('.agents/skills').glob('*/SKILL.md'):
    meta = yaml.safe_load(path.read_text().split('---\n', 2)[1])
    if meta.get('name') != path.parent.name or not meta.get('description'):
        errors.append(f'{path}: invalid skill name or description')
for path in [Path('AGENTS.md'), *Path('.agents').rglob('*.md')]:
    if 'templates' in path.parts:
        continue
    for target in re.findall(r'\]\(([^)]+)\)', path.read_text()):
        if not target.startswith(('https:', '#')) and not (path.parent / target).exists():
            errors.append(f'{path}: missing {target}')
if not urls or errors:
    raise SystemExit('\n'.join(errors) or 'No content found')
print(f'Checked {len(urls)} documents')
