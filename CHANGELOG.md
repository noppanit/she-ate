# Changelog

## Unreleased

- New logo and README banner
- Behavior evals with routing, grounding, safety and lift measures
- Merging a new version to `main` publishes its GitHub Release automatically
- The Validate workflow keeps the packaged plugin as a downloadable artifact and can be run by hand
- Release workflow, Codex install smoke test, and repo marketplace
- Shorter starter prompts and short description, and a plugin icon, to meet directory submission limits
- `CLAUDE.md` now imports `AGENTS.md`

## 0.1.0 - 2026-12-22

Initial release of She Ate.

- Nine skills: `chef-router`, `fine-dining-research`, `video-discovery`, `dish-invention`, `flavor-science`, `modern-techniques`, `plating-design`, `menu-design`, and `culinary-critic`
- Agent Plugins v1.0 manifest in [`plugin.json`](plugin.json)
- Validation CI via [`scripts/validate.py`](scripts/validate.py) and [`.github/workflows/validate.yml`](.github/workflows/validate.yml)
- Packaging script [`scripts/package.sh`](scripts/package.sh)
- Prompt cookbook in [`examples/prompts.md`](examples/prompts.md)
- Community docs: [`CLAUDE.md`](CLAUDE.md), [`AGENTS.md`](AGENTS.md), [`CONTRIBUTING.md`](CONTRIBUTING.md), issue templates, and a pull request template
