# AGENTS.md

Instructions for coding agents working in this repository.

## Layout

- [`plugin.json`](plugin.json): Agent Plugins v1.0 manifest
- `skills/*/SKILL.md`: one skill per directory
- [`skills/chef-router/references/attribution.md`](skills/chef-router/references/attribution.md): required attribution; keep this file
- [`examples/prompts.md`](examples/prompts.md): prompt cookbook
- [`scripts/validate.py`](scripts/validate.py): plugin, frontmatter, and relative-link checks
- [`scripts/package.sh`](scripts/package.sh): validates, then writes `dist/she-ate-0.1.0.zip`

Point Codex, Pi, or other skill loaders at `skills/`, or copy `skills/*` into the agent skills directory.

## Skill authoring

- YAML frontmatter: `name` must match the directory name; keep `description` concise
- Keep instructions lean and practical
- Research actively on Instagram, TikTok, and YouTube; cite real posts and videos
- Reject plain herb-crusted lamb, basic balsamic glaze, and generic microgreen or parsley garnish
- Recipes use metric weights and temperatures in C and F
- Do not use em dashes

## Manifest

Keep `$schema` as `https://agent-plugins.org/schemas/1.0.0/plugin.schema.json`. Keep `extensions["com.openai"].interface` with `displayName`, `shortDescription`, and `defaultPrompt`.

## Commands

```bash
python3 scripts/validate.py
./scripts/package.sh
```

`python3 scripts/validate.py` must exit 0 before every PR. Do not commit `dist/`.
