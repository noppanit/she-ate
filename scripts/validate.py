#!/usr/bin/env python3
"""Validate plugin.json, required skills, skill frontmatter, and relative Markdown links."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
SEMVER_RE = re.compile(r"\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?(\+[0-9A-Za-z.-]+)?")
MAX_PROMPTS = 3
MAX_PROMPT_LEN = 128
LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
SKIP_PREFIXES = ("http://", "https://", "mailto:")
REQUIRED_SKILLS = (
    "chef-router",
    "fine-dining-research",
    "video-discovery",
    "dish-invention",
    "flavor-science",
    "modern-techniques",
    "plating-design",
    "menu-design",
    "culinary-critic",
)


def error(errors: list[str], message: str) -> None:
    errors.append(message)


def require_str(errors: list[str], obj: dict, key: str, where: str) -> str | None:
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        error(errors, f"{where}: missing or empty {key}")
        return None
    return value


def validate_plugin(errors: list[str]) -> None:
    path = ROOT / "plugin.json"
    if not path.is_file():
        error(errors, "plugin.json: file not found")
        return
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        error(errors, f"plugin.json: invalid JSON ({exc})")
        return
    if not isinstance(data, dict):
        error(errors, "plugin.json: root must be an object")
        return

    schema = require_str(errors, data, "$schema", "plugin.json")
    if schema is not None and schema != SCHEMA:
        error(errors, f"plugin.json: $schema must be {SCHEMA}")

    name = require_str(errors, data, "name", "plugin.json")
    if name is not None and not NAME_RE.fullmatch(name):
        error(errors, "plugin.json: name must match ^[a-z0-9][a-z0-9-]*$")

    for key in ("version", "description", "license", "homepage", "repository"):
        require_str(errors, data, key, "plugin.json")

    extensions = data.get("extensions")
    if not isinstance(extensions, dict):
        error(errors, "plugin.json: missing extensions")
        return
    openai = extensions.get("com.openai")
    if not isinstance(openai, dict):
        error(errors, "plugin.json: missing extensions.com.openai")
        return
    interface = openai.get("interface")
    if not isinstance(interface, dict):
        error(errors, "plugin.json: missing extensions.com.openai.interface")
        return
    for key in ("displayName", "shortDescription", "developerName"):
        require_str(errors, interface, key, "plugin.json interface")

    validate_limits(errors, data, interface)


def validate_limits(errors: list[str], data: dict, interface: dict) -> None:
    """Limits from OpenAI's plugin submission docs and plugin-creator spec."""
    version = data.get("version")
    if isinstance(version, str) and not (
        len(version) <= 64 and SEMVER_RE.fullmatch(version)
    ):
        error(errors, "plugin.json: version must be semantic, at most 64 characters")

    author = data.get("author")
    author_name = author.get("name") if isinstance(author, dict) else None
    if not isinstance(author_name, str) or not 0 < len(author_name.strip()) <= 120:
        error(errors, "plugin.json: author.name must be 1 to 120 characters")

    for key, limit in (("name", 64), ("description", 1024)):
        value = data.get(key)
        if isinstance(value, str) and len(value) > limit:
            error(errors, f"plugin.json: {key} must be at most {limit} characters")

    prompts = interface.get("defaultPrompt")
    if isinstance(prompts, str):
        prompts = [prompts]
    if not isinstance(prompts, list) or not 0 < len(prompts) <= MAX_PROMPTS:
        error(errors, f"plugin.json: defaultPrompt needs 1 to {MAX_PROMPTS} prompts")
        return
    for i, prompt in enumerate(prompts):
        if not isinstance(prompt, str) or not 0 < len(prompt.strip()) <= MAX_PROMPT_LEN:
            error(
                errors,
                f"plugin.json: defaultPrompt[{i}] must be 1 to {MAX_PROMPT_LEN} characters",
            )


def validate_marketplace(errors: list[str]) -> None:
    where = ".agents/plugins/marketplace.json"
    try:
        data = json.loads((ROOT / where).read_text(encoding="utf-8"))
        manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
        entry = data["plugins"][0]
        if data["name"] != manifest["name"] or entry["name"] != manifest["name"]:
            error(errors, f"{where}: names must match plugin.json name")
        if entry["source"] != {"source": "local", "path": "./"}:
            error(errors, f"{where}: source must be the repo root")
    except (OSError, ValueError, KeyError, IndexError, TypeError) as exc:
        error(errors, f"{where}: unreadable or incomplete ({exc!r})")


def parse_frontmatter(text: str) -> dict[str, str] | None:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    end = None
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            end = i
            break
    if end is None:
        return None
    data: dict[str, str] = {}
    for line in lines[1:end]:
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
            value = value[1:-1]
        data[key.strip()] = value
    return data


def validate_skills(errors: list[str]) -> int:
    for name in REQUIRED_SKILLS:
        path = ROOT / "skills" / name / "SKILL.md"
        if not path.is_file():
            error(errors, f"skills/{name}/SKILL.md: required skill file not found")
    skill_files = sorted(ROOT.glob("skills/*/SKILL.md"))
    if not skill_files:
        error(errors, "skills: expected at least 1 skills/*/SKILL.md")
        return 0
    for path in skill_files:
        rel = path.relative_to(ROOT).as_posix()
        folder = path.parent.name
        frontmatter = parse_frontmatter(path.read_text(encoding="utf-8"))
        if frontmatter is None:
            error(errors, f"{rel}: missing YAML frontmatter")
            continue
        name = frontmatter.get("name", "").strip()
        description = frontmatter.get("description", "").strip()
        if not name:
            error(errors, f"{rel}: missing or empty name")
        elif name != folder:
            error(errors, f"{rel}: name {name!r} does not match folder {folder!r}")
        if not description:
            error(errors, f"{rel}: missing or empty description")
    return len(skill_files)


def markdown_files() -> list[Path]:
    files = list(ROOT.glob("*.md"))
    files.extend(ROOT.glob("skills/**/*.md"))
    files.extend(ROOT.glob("examples/**/*.md"))
    return sorted(set(files))


def link_target(raw: str) -> str:
    target = raw.strip()
    if target.startswith("<") and ">" in target:
        target = target[1 : target.index(">")]
    else:
        target = target.split()[0] if target else target
    return target


def validate_links(errors: list[str]) -> int:
    checked = 0
    for path in markdown_files():
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        for match in LINK_RE.finditer(text):
            target = link_target(match.group(2))
            if not target or target.startswith("#"):
                continue
            lowered = target.lower()
            if lowered.startswith(SKIP_PREFIXES):
                continue
            file_part = target.split("#", 1)[0].split("?", 1)[0]
            if not file_part:
                continue
            checked += 1
            resolved = (path.parent / file_part).resolve()
            if not resolved.exists():
                error(errors, f"{rel}: missing link target {target}")
    return checked


def main() -> int:
    errors: list[str] = []
    validate_plugin(errors)
    validate_marketplace(errors)
    skill_count = validate_skills(errors)
    link_count = validate_links(errors)
    if errors:
        for message in errors:
            print(message, file=sys.stderr)
        return 1
    print(
        f"OK: plugin.json valid, {skill_count} skills validated, "
        f"{link_count} relative links checked"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
