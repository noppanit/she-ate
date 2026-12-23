# AGENTS.md

Instructions for coding agents working in this repository.

## Layout

- [`plugin.json`](plugin.json): Agent Plugins v1.0 manifest
- `skills/*/SKILL.md`: one skill per directory
- [`skills/chef-router/references/attribution.md`](skills/chef-router/references/attribution.md): required attribution; keep this file
- [`examples/prompts.md`](examples/prompts.md): prompt cookbook
- [`evals/`](evals/README.md): behavior evals; run them when a skill changes
- [`docs/brand/`](docs/brand/logo.svg): logo source and banner; `assets/icon.png` is rendered from `logo.svg`
- [`scripts/validate.py`](scripts/validate.py): plugin, frontmatter, and relative-link checks
- [`scripts/package.sh`](scripts/package.sh): validates, then writes `dist/she-ate-<version>.zip`
- [`scripts/smoke.py`](scripts/smoke.py): installs the ZIP and the repo with the Codex CLI
- [`.agents/plugins/marketplace.json`](.agents/plugins/marketplace.json): repo marketplace for Codex installs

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
pip install pyyaml  # once, for the validator
python3 scripts/validate.py
./scripts/package.sh
python3 scripts/smoke.py  # needs the codex CLI
```

`python3 scripts/validate.py` must exit 0 before every PR. Do not commit `dist/`.

## Releasing

Bump `version` in `plugin.json` and merge to `main`. `.github/workflows/release.yml` validates, packages, smoke tests, then tags `v<version>` and publishes a GitHub Release with the ZIP. A version that already has a release is skipped. Uploading that ZIP to the OpenAI plugin submission portal is a manual step.
