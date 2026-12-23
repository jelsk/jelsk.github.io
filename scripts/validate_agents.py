"""Check repository skill registration, reviewer configs, and local references."""
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

import yaml

try:
    import tomllib
except ImportError:  # Python 3.9–3.10
    import tomli as tomllib


def front_matter(text):
    parts = re.split(r"^---[ \t]*\r?$", text, maxsplit=2, flags=re.M)
    if len(parts) != 3 or parts[0]:
        raise ValueError("missing front matter")
    meta = yaml.safe_load(parts[1])
    if not isinstance(meta, dict):
        raise ValueError("expected a YAML mapping")
    return meta, parts[2]


def require_text(data, *keys):
    for key in keys:
        if not isinstance(data, dict) or not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError(f"missing or empty {key}")


def check_agents():
    errors = []
    entry = Path("AGENTS.md").read_text()
    if "@AGENTS.md" not in Path("CLAUDE.md").read_text().splitlines():
        errors.append("CLAUDE.md: missing @AGENTS.md import")

    registered = re.findall(r"\[([\w-]+)\]\(\.agents/skills/([\w-]+)/SKILL\.md\)", entry)
    skills = Path(".agents/skills")
    found = {p.name for p in skills.iterdir() if p.is_dir() and not p.name.startswith(".")}
    if not registered or len(registered) != len(set(registered)):
        errors.append("AGENTS.md: missing or duplicate skill entries")
    for label, folder in registered:
        if label != folder:
            errors.append(f"AGENTS.md: {label} points to {folder}")
    for name in sorted(found ^ {folder for _, folder in registered}):
        errors.append(f"AGENTS.md: skill registry mismatch for {name}")

    for name in sorted(found):
        path = skills / name / "SKILL.md"
        try:
            meta, body = front_matter(path.read_text())
            require_text(meta, "name", "description")
            if meta["name"] != name or not body.strip():
                raise ValueError("skill name mismatch or empty instructions")
            path = path.parent / "agents/openai.yaml"
            config = yaml.safe_load(path.read_text())
            ui = config.get("interface") if isinstance(config, dict) else None
            require_text(ui, "display_name", "short_description", "default_prompt")
            if not re.search(r"\$" + re.escape(name) + r"(?![\w-])", ui["default_prompt"]):
                raise ValueError("default_prompt must invoke $" + name)
        except (ValueError, yaml.YAMLError, OSError) as exc:
            errors.append(f"{path}: {exc}")

    agents = set(Path(".codex/agents").glob("*.toml"))
    linked = {Path(p) for p in re.findall(r"\]\((\.codex/agents/[^)]+\.toml)\)", entry)}
    if not linked or linked != agents:
        errors.append("AGENTS.md: reviewer registry mismatch")
    for path in sorted(agents):
        try:
            data = tomllib.loads(path.read_text())
            require_text(data, "name", "description", "developer_instructions")
            if data["name"] != path.stem.replace("-", "_") or data.get("sandbox_mode") != "read-only":
                raise ValueError("reviewer name mismatch or missing read-only mode")
            for ref in re.findall(r"\.agents/[\w./-]+\.md", data["developer_instructions"]):
                if not Path(ref).is_file():
                    errors.append(f"{path}: missing {ref}")
        except (ValueError, OSError) as exc:
            errors.append(f"{path}: {exc}")

    for path in [Path("AGENTS.md"), Path("CLAUDE.md"), *sorted(Path(".agents").rglob("*.md"))]:
        for target in re.findall(r"\]\(([^)]+)\)", path.read_text()):
            url = urlsplit(target)
            if url.scheme or url.netloc or not url.path:
                continue
            dest = (path.parent / unquote(url.path)).resolve()
            if Path.cwd() not in dest.parents or not dest.exists():
                errors.append(f"{path}: missing or outside repository: {target}")
    return errors
