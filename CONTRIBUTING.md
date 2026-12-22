# Contributing

Propose or refine a skill in a small, focused pull request.

1. Add or edit `skills/<name>/SKILL.md`. Frontmatter `name` must match the directory name. Keep `description` concise and the body lean.
2. Preserve [`skills/chef-router/references/attribution.md`](skills/chef-router/references/attribution.md).
3. Follow the authoring rules in [`AGENTS.md`](AGENTS.md) and [`CLAUDE.md`](CLAUDE.md): real Instagram, TikTok, and YouTube citations, the anti-cliche rule, metric weights, C and F temperatures, and no em dashes.
4. Run `python3 scripts/validate.py` and confirm it exits 0.
5. Do not commit `dist/`.

Open one PR per change. Describe the skill or fix, and include the validator output.
