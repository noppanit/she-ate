<p align="center"><img src="docs/brand/banner.png" alt="She Ate: original fine-dining ideas you can cook at home" width="800"></p>

# She Ate

**She Ate** is an open-source ChatGPT plugin and multi-skill culinary R&D system that actively researches Michelin chefs and plating reels across **Instagram, TikTok, and YouTube**, rejects boring cookbook cliches, and invents original modern fine-dining dishes you can actually cook at home.

[![Validate](https://github.com/noppanit/she-ate/actions/workflows/validate.yml/badge.svg)](https://github.com/noppanit/she-ate/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg)](LICENSE)
[![Agent Plugins v1.0](https://img.shields.io/badge/Agent%20Plugins-v1.0-111111.svg)](plugin.json)
[![Skills: 9](https://img.shields.io/badge/Skills-9-2f6f4e.svg)](#the-9-skills)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-1b6b36.svg)](https://github.com/noppanit/she-ate/pulls)

## Try this prompt

> Give me an idea of a dish for Christmas with lamb. I don't want something simple like herb-crusted lamb. Research Michelin chefs on Instagram, TikTok, and YouTube and give me creative, unexpected flavors with modern fine-dining plating.

Worked example: [examples/christmas-lamb-ideas.md](examples/christmas-lamb-ideas.md)

What She Ate does differently:

- **Active creator research.** Searches Instagram, TikTok, and YouTube for Michelin chefs and plating reels, then cites real posts and videos.
- **Anti-cliche rule.** No plain herb-crusted lamb, basic balsamic glaze, or generic parsley/microgreen garnish.
- **Home-achievable output.** Metric recipes plus plating geometry a home cook can execute.
- **Plated-dish picture.** When an idea is developed into a recipe, She Ate generates a picture of the plated dish and labels it as an illustration. If the host cannot generate images, it says so and still describes the plating.

## Quick Start and Install

```bash
git clone https://github.com/noppanit/she-ate.git
cd she-ate
```

This repo is an Agent Plugins package: root [`plugin.json`](plugin.json) plus `skills/`. Install steps below follow public docs checked on 22 December 2026.

### ChatGPT

OpenAI's [Plugins in ChatGPT](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt) help article says a published plugin is installed from the ChatGPT Plugins directory: open Plugins, select the plugin, then select **Install plugin** if shown.

This README cannot confirm that She Ate is listed in that public directory.

The same help article documents ZIP upload, with limits:

- On ChatGPT web, when the upload option is available, open Plugins, select **Add ZIP file**, and choose the ZIP.
- A workspace owner or administrator can upload a ZIP from Admin console, Plugins, Add, **Upload plugin**.

To build a ZIP from this repo:

```bash
./scripts/package.sh
```

That writes `dist/she-ate-<version>.zip` with `plugin.json`, `assets/`, and `skills/` at the archive root. This README does not confirm that ChatGPT will accept that ZIP. Upload availability depends on your plan and workspace.

OpenAI's [Package your plugin](https://developers.openai.com/plugins/build/plugins) guide also documents a local ChatGPT desktop path: copy the plugin folder, add a marketplace file, restart the desktop app, then install from your local source. 

### Codex plugin

The repo is its own plugin marketplace.

```bash
codex plugin marketplace add noppanit/she-ate
codex plugin add she-ate@she-ate
```

### Claude Code

[Claude Code skills](https://code.claude.com/docs/en/skills) load personal skills from `~/.claude/skills/<skill-name>/SKILL.md` and project skills from `.claude/skills/<skill-name>/SKILL.md`. Copy or symlink each folder under `skills/` into one of those directories.

```bash
mkdir -p ~/.claude/skills
cp -R skills/* ~/.claude/skills/
```

Start a new session if a skill does not appear. Claude Code plugins use `.claude-plugin/plugin.json`. This repo does not include that file.

### Codex

Current [Codex skills](https://learn.chatgpt.com/docs/build-skills) docs load user skills from `~/.agents/skills` and repository skills from `.agents/skills`. Copy or symlink each folder under `skills/` into `~/.agents/skills/`.

```bash
mkdir -p ~/.agents/skills
cp -R skills/* ~/.agents/skills/
```

Restart Codex if a new skill does not appear.

### Pi

[Pi skills](https://docs.pi.dev/latest/skills) and [Pi configuration](https://docs.pi.dev/latest/configuration) load user skills from `~/.pi/agent/skills/` and project skills from `.pi/skills/`. Pi also reads `~/.agents/skills/` and `.agents/skills/`. Copy each skill folder into one of those directories.

```bash
mkdir -p ~/.pi/agent/skills
cp -R skills/* ~/.pi/agent/skills/
```

For one session, [Pi CLI](https://docs.pi.dev/latest/cli) accepts `--skill` with a skill directory. The flag is repeatable.

## How it routes

```mermaid
flowchart TD
  router[chef-router]
  router --> research[fine-dining-research]
  router --> video[video-discovery]
  router --> invent[dish-invention]
  router --> flavor[flavor-science]
  router --> tech[modern-techniques]
  router --> plate[plating-design]
  router --> menu[menu-design]
  router --> critic[culinary-critic]
```

## The 9 Skills

| Skill | Role |
| --- | --- |
| [chef-router](skills/chef-router/SKILL.md) | Routes research, invention, recipe, repair, critique, and menu work to the right specialists. |
| [fine-dining-research](skills/fine-dining-research/SKILL.md) | Researches Michelin chefs, tasting-menu trends, and new culinary ideas with cited sources. |
| [video-discovery](skills/video-discovery/SKILL.md) | Finds professional cooking videos, plating reels, and technique demos on YouTube, Instagram, and TikTok. |
| [dish-invention](skills/dish-invention/SKILL.md) | Invents original fine-dining dishes from pantry ingredients or a brief, then prototypes the strongest idea. |
| [flavor-science](skills/flavor-science/SKILL.md) | Analyzes pairings, culinary science, and substitutions while separating established facts from hypotheses. |
| [modern-techniques](skills/modern-techniques/SKILL.md) | Develops modern techniques and practical recipes with weights, endpoints, and safety notes. |
| [plating-design](skills/plating-design/SKILL.md) | Designs restaurant-quality plating with geometry, contrast, and an assembly sequence. |
| [menu-design](skills/menu-design/SKILL.md) | Composes multi-course tasting menus with progression, make-ahead plans, and shopping lists. |
| [culinary-critic](skills/culinary-critic/SKILL.md) | Critiques dishes, recipes, and experiments, then proposes one concrete fix or small test. |

## Starter prompts

These cover the main uses.

**Occasion + ingredient**

```
Give me an idea of a dish for [occasion] with [ingredient]. I don't want something simple like herb-crusted lamb. I want creative, unexpected flavors and modern fine-dining plating.
```

The flagship above is this pattern with Christmas and lamb.

**Fridge ingredients**

```
Invent three original fine-dining dishes from what I have: lamb shoulder, yogurt, preserved lemon, pistachios, honey, and mint. I have a Dutch oven, sheet pan, and blender, and 3 hours. Reject herb-crusted proteins, balsamic glaze, and microgreen garnish.
```

**Plating only**

```
Plate this dish only: coffee-cacao lamb with cultured cream, on a round white plate. Give geometry, sauce placement, temperature contrast, and assembly order. Skip parsley and microgreens. Do not invent a new recipe.
```

**Critique my dish**

```
Critique my dish: herb-crusted rack of lamb with balsamic glaze and microgreens. Flag the most consequential weaknesses in flavor, plating, and feasibility, then propose one concrete fix.
```

Full cookbook: [examples/prompts.md](examples/prompts.md).

## Validation and Packaging

```bash
pip install pyyaml
python3 scripts/validate.py
./scripts/package.sh
```

`validate.py` checks `plugin.json`, skill frontmatter, and relative Markdown links. `package.sh` validates, then writes `dist/she-ate-<version>.zip`. `python3 scripts/smoke.py` installs that ZIP with the Codex CLI and checks that all skills load.

Every run of the Validate workflow also keeps a `she-ate-plugin` download with `plugin.json`, `assets/`, and `skills/` at its root. Open the run under the Actions tab and get it from Artifacts (GitHub sign-in required).

Merging a new `version` in `plugin.json` to `main` tags it `v<version>` and publishes a GitHub Release with the ZIP. Uploading it to the OpenAI plugin submission portal is manual.

## Evals

[`evals/`](evals/README.md) checks routing, link grounding, behavior, safety, and lift over no plugin.

## Attribution and License

Architecture inspired by [DedInc/chef-agentic-skills](https://github.com/DedInc/chef-agentic-skills), copyright 2026 Vladislav Zenkevich, MIT licensed. Workflows in this repo are independently authored. See [skills/chef-router/references/attribution.md](skills/chef-router/references/attribution.md).

She Ate is released under the [MIT License](LICENSE).
