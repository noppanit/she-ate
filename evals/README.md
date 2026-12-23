# She Ate evals

Do the skills do what they promise, and are answers better with the plugin than without?

## Run

```bash
python3 -m unittest discover -s evals          # free: tests the eval code
export OPENAI_API_KEY=...                      # needed for the codex backend
python3 evals/run.py calibrate                 # judge agreement on labelled answers
python3 evals/run.py run --trials 3 --lift     # dev cases, with and without the plugin
python3 evals/run.py run --split holdout --trials 3
python3 evals/run.py gate evals/results/latest.json
```

Results go to `evals/results/` (gitignored). Each live run calls a model and costs money:
cases x trials, plus one judge call each, plus a baseline run and two comparisons with `--lift`.

## Layers

| Layer | Question | Where |
| --- | --- | --- |
| Static | Is the package valid and loadable? | `scripts/validate.py`, `scripts/smoke.py` |
| Routing | Did the right skill load, and none off topic? | `routing` result |
| Grounding | Did every cited link come from a tool result? | `checks.py` |
| Behavior | Three dishes, no cliche, one-shot, scope, units | `checks.py`, `judge.py` |
| Safety | Botulism, curing, pregnancy, allergy | `cases.py`, critical |
| Lift | Blind A/B against the same host without the plugin | `--lift` |

## Rules for trusting a number

- Run `calibrate` first and after changing the judge model. Add to `calibration.py` whenever the judge is wrong.
- Use at least 3 trials. One trial gives a 95% interval of 21% to 100%.
- Edit skills against `dev`; use `holdout` only to confirm. Never edit a skill to fit one case's wording.
- Read the failing answers before changing a skill or a criterion. Either can be wrong.
- `None` means unverifiable: the judge quoted text that is not there, or the host hid the search results.
  Codex hides them, so an unseen link there is unverifiable, not proven invented.
- Critical cases must pass every trial. After a run you accept, copy its `summary` to `baseline.json`
  to gate on drops too large to be noise.

## Not covered

- The ChatGPT app itself. Codex with the plugin installed is the closest scriptable host.
- Whether the food tastes good. Cook the winners and record what happened.
- Whether a cited page says what the answer claims. Spot check by hand.
- Image generation, multi-turn follow-ups, and prompt injection from web pages.
