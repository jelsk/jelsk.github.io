"""Inspect the Git index or generated site without printing sensitive matches."""
import argparse
from pathlib import Path
import re
import subprocess

SENSITIVE = re.compile(
    r"/(?:Users|home)/[^/\s]+/|https?://[^/\s]+\.atlassian\.net/|"
    r"(?:gh[pousr]_|github_pat_)[A-Za-z0-9_]{30,}|"
    r"-----BEGIN (?:RSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY-----|"
    r"https?://[^/\s]+:[^/\s]+@", re.I
)
ENV_SAMPLES = {".env.example", ".env.sample", ".env.template"}
PRIVATE_EXTENSIONS = {".zip", ".pem", ".key", ".sqlite", ".p12", ".pfx", ".env"}
MEDIA = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".pdf", ".mp4", ".webm"}
EXCLUDED = {"AGENTS.md", "CLAUDE.md", "README.md", "AGENTS.html", "CLAUDE.html",
            "README.html", ".agents", ".codex", "scripts", ".local", ".venv"}


def git(*args):
    return subprocess.check_output(["git", *args])


def inspect(path, data, staged=False, reviewed=False):
    errors = []
    name = path.name.lower()
    env = name == ".env" or (name.startswith(".env.") and name not in ENV_SAMPLES)
    if (env or path.suffix.lower() in PRIVATE_EXTENSIONS
            or any(part in (".local", "local_drafts") for part in path.parts)):
        errors.append(f"Review private file: {path}")

    binary = b"\0" in data[:8192]
    if staged and not reviewed and (binary or path.suffix.lower() in MEDIA):
        errors.append(f"Manual media review required: {path}")
    if not binary:
        for number, line in enumerate(data.decode(errors="replace").splitlines(), 1):
            if SENSITIVE.search(line):
                errors.append(f"Review sensitive pattern at {path}:{number}")
    return errors


def check_index(staged, reviewed):
    names = (git("diff", "--cached", "--name-only", "--diff-filter=ACMRT", "-z")
             if staged else git("ls-files", "-z"))
    errors = []
    paths = [Path(raw.decode()) for raw in names.split(b"\0") if raw]
    for path in paths:
        # Read the object that will be committed, even on partially staged files.
        data = git("show", ":" + path.as_posix())
        if path in reviewed and (not path.is_file() or path.is_symlink() or path.read_bytes() != data):
            errors.append(f"Reviewed file differs from staged media: {path}")
        errors.extend(inspect(path, data, staged, path in reviewed))
    if staged and not paths:
        print("No added or modified files staged")
    return errors


def check_site(root):
    if not (root / "index.html").is_file():
        return ["Build the site first"]
    errors = []
    for path in root.rglob("*"):
        relative = path.relative_to(root)
        if relative.parts[0] in EXCLUDED:
            errors.append(f"Unexpected build output: {relative}")
        elif path.is_symlink():
            errors.append(f"Review site symlink: {relative}")
        elif path.is_file():
            # Scan generated text (including feeds and the search index) and raw filenames.
            data = b"" if path.suffix.lower() in MEDIA - {".svg"} else path.read_bytes()
            errors.extend(inspect(relative, data))
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--staged", action="store_true", help="inspect additions and changes in the index")
    modes.add_argument("--site", action="store_true", help="inspect generated output separately")
    parser.add_argument("--reviewed-media", action="append", type=Path, default=[],
                        help="one staged file already checked manually, repeat for each")
    args = parser.parse_args()
    if args.reviewed_media and not args.staged:
        parser.error("--reviewed-media requires --staged")
    errors = (check_site(Path("_site")) if args.site
              else check_index(args.staged, set(args.reviewed_media)))
    if errors:
        raise SystemExit("\n".join(errors))
    print("Public file checks passed")
