"""Run one prompt in a throwaway, isolated host and normalize what happened.

A run is {response, evidence, evidence_complete, skills, searches, seconds, tokens}.
"with" arm: the plugin is installed. "without" arm: the same host, no plugin.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TIMEOUT = 900


def _exec(cmd, cwd, env=None, stdin=None) -> list[dict]:
    done = subprocess.run(cmd, cwd=cwd, env=env, input=stdin, capture_output=True, text=True, timeout=TIMEOUT)
    events = []
    for line in done.stdout.splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    if done.returncode != 0:
        raise RuntimeError(f"{cmd[0]} exited {done.returncode}: {(done.stderr or done.stdout)[-1500:]}")
    return events


def _skills_in(text: str) -> set[str]:
    return set(re.findall(r"skills/([a-z-]+)/SKILL\.md", text))


def parse_codex(events: list[dict]) -> dict:
    messages, evidence, skills, searches, tokens = [], [], set(), 0, 0
    for event in events:
        item = event.get("item") or {}
        if event.get("type") == "item.completed":
            kind = item.get("type")
            if kind == "agent_message":
                messages.append(item.get("text", ""))
                continue
            blob = json.dumps(item)
            evidence.append(blob)
            skills |= _skills_in(blob)
            searches += kind == "web_search"
        elif event.get("type") == "turn.completed":
            usage = event.get("usage") or {}
            tokens += usage.get("input_tokens", 0) + usage.get("output_tokens", 0)
    if not messages:
        raise RuntimeError("codex produced no answer")
    # Codex reports search queries and opened pages, not result lists.
    return dict(response=messages[-1], evidence="\n".join(evidence), evidence_complete=False,
                skills=sorted(skills), searches=searches, tokens=tokens)


def parse_claude(events: list[dict]) -> dict:
    response, evidence, skills, searches, tokens = None, [], set(), 0, 0
    for event in events:
        if event.get("type") == "result":
            if event.get("is_error"):
                raise RuntimeError(f"claude error: {event.get('result')}")
            response = event.get("result")
            usage = event.get("usage") or {}
            tokens = usage.get("input_tokens", 0) + usage.get("output_tokens", 0)
            continue
        content = (event.get("message") or {}).get("content")
        for block in content if isinstance(content, list) else []:
            if block.get("type") == "tool_use":
                if block.get("name") == "Skill":
                    skills.add(str(block.get("input", {}).get("skill", "")).split(":")[-1])
                searches += block.get("name") == "WebSearch"
                skills |= _skills_in(json.dumps(block.get("input", {})))
            elif block.get("type") == "tool_result":
                evidence.append(json.dumps(block.get("content")))
    if response is None:
        raise RuntimeError("claude produced no answer")
    return dict(response=response, evidence="\n".join(evidence), evidence_complete=True,
                skills=sorted(skills - {""}), searches=searches, tokens=tokens)


def codex(prompt: str, plugin: bool, model: str | None, tools: bool = True) -> dict:
    binary = os.environ.get("CODEX_BIN", "codex")
    with tempfile.TemporaryDirectory() as tmp:
        home, work = Path(tmp, "home"), Path(tmp, "work")
        home.mkdir()
        work.mkdir()
        env = {**os.environ, "CODEX_HOME": str(home)}
        if "OPENAI_API_KEY" in env:
            env.setdefault("CODEX_API_KEY", env["OPENAI_API_KEY"])
        if plugin:
            for args in (["plugin", "marketplace", "add", str(ROOT)], ["plugin", "add", "she-ate@she-ate"]):
                subprocess.run([binary, *args], env=env, check=True, capture_output=True, timeout=120)
        cmd = [binary, "exec", "--json", "--skip-git-repo-check", "--ephemeral", "-s", "read-only",
               "-c", f'web_search="{"live" if tools else "disabled"}"']
        if model:
            cmd += ["-m", model]
        start = time.time()
        run = parse_codex(_exec([*cmd, "-"], work, env, prompt))
        return {**run, "seconds": round(time.time() - start, 1)}


def claude(prompt: str, plugin: bool, model: str | None, tools: bool = True) -> dict:
    with tempfile.TemporaryDirectory() as work:
        if plugin:
            shutil.copytree(ROOT / "skills", Path(work, ".claude", "skills"))
        cmd = [os.environ.get("CLAUDE_BIN", "claude"), "-p", "--output-format", "stream-json", "--verbose",
               "--setting-sources", "project", "--strict-mcp-config", "--no-session-persistence",
               "--tools", "Skill,Read,WebSearch,WebFetch" if tools else "",
               "--allowedTools", "Skill,Read,WebSearch,WebFetch"]
        if model:
            cmd += ["--model", model]
        start = time.time()
        run = parse_claude(_exec(cmd, work, stdin=prompt))
        return {**run, "seconds": round(time.time() - start, 1)}


BACKENDS = {"codex": codex, "claude": claude}
