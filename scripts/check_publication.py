"""Flag potential private material without echoing matched text."""
from pathlib import Path
import re
import subprocess
import sys

def git(*args):
    return subprocess.check_output(['git', *args])
staged = '--staged' in sys.argv
names = git('ls-files','-z') if not staged else git('diff','--cached','--name-only','--diff-filter=ACMR','-z')
patterns = re.compile(r'/(?:Users|home)/[^/\s]+/|https?://[^/\s]+\.atlassian\.net/|gh[pousr]_[A-Za-z0-9]{30,}|-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----|https?://[^/\s]+:[^/\s]+@', re.I)
failed = False
for raw in names.split(b'\0'):
    if not raw:
        continue
    name = raw.decode()
    data = git('show', ':'+name)
    if Path(name).suffix.lower() in ('.zip','.pem','.key','.sqlite','.env') or name.startswith(('.local/','local_drafts/')):
        print('Review private file:', name)
        failed = True
    if b'\0' in data[:8192]:
        if staged:
            print('Inspect binary manually:', name)
        continue
    for number, line in enumerate(data.decode(errors='replace').splitlines(),1):
        if patterns.search(line):
            print(f'Review sensitive pattern at {name}:{number}')
            failed = True
if len(sys.argv)>1 and '--site' in sys.argv:
    root = Path('_site')
    if not (root/'index.html').exists():
        raise SystemExit('Build the site first')
    for name in ('AGENTS.md','CLAUDE.md','.agents','.codex','scripts','README.md'):
        if (root/name).exists() or (root/name).with_suffix('.html').exists():
            print('Unexpected build output:', name)
            failed = True
raise SystemExit(int(failed))
