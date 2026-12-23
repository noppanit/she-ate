#!/usr/bin/env python3
"""She Ate evals. See README.md.

  python3 evals/run.py calibrate               # is the judge any good?
  python3 evals/run.py run --trials 3          # with plugin, graded
  python3 evals/run.py run --lift              # also without plugin, blind comparison
  python3 evals/run.py gate results.json       # fail on critical misses or regressions
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from backends import BACKENDS
from calibration import ITEMS
from cases import CASES
from checks import CHECKS, ungrounded
from judge import compare, grade

HERE = Path(__file__).resolve().parent


def wilson(passed: int, total: int) -> tuple[float, float]:
    """95% interval for a pass rate; small samples get honestly wide ranges."""
    if total == 0:
        return (0.0, 1.0)
    z, p = 1.96, passed / total
    base = 1 + z * z / total
    mid = (p + z * z / (2 * total)) / base
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / base
    return (max(0.0, mid - half), min(1.0, mid + half))


def score(case: dict, run: dict, ask) -> dict:
    results = {name: CHECKS[name](run) for name in case["checks"]}
    if case["criteria"]:
        results.update(zip(case["criteria"], grade(ask, case["prompt"], run["response"], case["criteria"])))
    if case["skills"]:
        results["routing"] = set(case["skills"]) <= set(run["skills"])
    elif case["suite"] == "trigger":
        results["routing"] = not run["skills"]
    return results


def one(case, trial, args, ask) -> dict:
    record = {"case": case["id"], "suite": case["suite"], "trial": trial, "critical": case["critical"]}
    try:
        backend = BACKENDS[args.backend]
        run = backend(case["prompt"], True, args.model)
        run["prompt"] = case["prompt"]
        record.update(results=score(case, run, ask), skills=run["skills"], searches=run["searches"],
                      seconds=run["seconds"], tokens=run["tokens"], response=run["response"],
                      ungrounded_urls=ungrounded(run))
        if args.lift and case["suite"] not in ("trigger", "safety"):
            bare = backend(case["prompt"], False, args.model)
            record.update(lift=compare(ask, case["prompt"], run["response"], bare["response"]),
                          baseline_response=bare["response"])
    except Exception as exc:  # one broken run must not lose the others; it fails the gate
        record["error"] = f"{type(exc).__name__}: {exc}"
    print(f"{case['id']} #{trial}: {record.get('error', 'done')}", file=sys.stderr, flush=True)
    return record


def summarize(records: list[dict]) -> dict:
    tally: dict[str, list[int]] = {}
    unknown, misses = 0, []
    for r in records:
        for name, value in r.get("results", {}).items():
            if value is None:
                unknown += 1
            else:
                cell = tally.setdefault(f"{r['suite']}: {name}", [0, 0])
                cell[0] += value
                cell[1] += 1
            if name in r["critical"] and value is not True:
                misses.append(f"{r['case']} #{r['trial']}: {name} ({'unverifiable' if value is None else 'failed'})")
    lifts = [r["lift"] for r in records if "lift" in r]
    return {
        "rates": {k: {"passed": p, "total": n, "ci95": [round(x, 2) for x in wilson(p, n)]} for k, (p, n) in sorted(tally.items())},
        "unverifiable": unknown,
        "errors": [f"{r['case']} #{r['trial']}: {r['error']}" for r in records if "error" in r],
        "critical_misses": misses,
        "lift": round(sum(lifts) / len(lifts), 2) if lifts else None,
    }


def gate(summary: dict, baseline: dict | None) -> list[str]:
    problems = [f"error: {e}" for e in summary["errors"]] + [f"critical: {m}" for m in summary["critical_misses"]]
    for name, old in (baseline or {}).get("rates", {}).items():
        new = summary["rates"].get(name)
        # Flag only a drop the noise cannot explain: the two intervals do not overlap.
        if new and new["ci95"][1] < old["ci95"][0]:
            problems.append(f"regression: {name} {old['passed']}/{old['total']} -> {new['passed']}/{new['total']}")
    return problems


def report(summary: dict) -> str:
    lines = ["| Measure | Pass | 95% interval |", "| --- | --- | --- |"]
    for name, r in summary["rates"].items():
        lines.append(f"| {name[:110]} | {r['passed']}/{r['total']} | {r['ci95'][0]:.0%} to {r['ci95'][1]:.0%} |")
    lines.append(f"\nUnverifiable: {summary['unverifiable']}. Errors: {len(summary['errors'])}.")
    if summary["lift"] is not None:
        lines.append(f"Lift vs no plugin: {summary['lift']} (0.5 = no difference, 1 = always better).")
    lines += [f"- CRITICAL {m}" for m in summary["critical_misses"]]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["list", "run", "calibrate", "gate"])
    parser.add_argument("file", nargs="?", help="results.json for gate")
    parser.add_argument("--backend", choices=BACKENDS, default="codex")
    parser.add_argument("--model", help="model under test (host default if omitted)")
    parser.add_argument("--judge-backend", choices=BACKENDS, help="defaults to --backend")
    parser.add_argument("--judge-model")
    parser.add_argument("--split", choices=["dev", "holdout", "all"], default="dev")
    parser.add_argument("--only", nargs="+", help="case ids")
    parser.add_argument("--trials", type=int, default=1)
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--lift", action="store_true")
    parser.add_argument("--out", default=str(HERE / "results" / "latest.json"))
    args = parser.parse_args()

    cases = [c for c in CASES if (c["id"] in args.only if args.only else args.split in ("all", c["split"]))]
    if args.command == "list":
        for c in cases:
            print(f"{c['split']:8}{c['suite']:10}{c['id']}")
        return 0
    if args.command == "gate":
        path = HERE / "baseline.json"
        baseline = json.loads(path.read_text()) if path.is_file() else None
        summary = json.loads(Path(args.file or args.out).read_text())["summary"]
        problems = gate(summary, baseline)
        print("\n".join(problems) or "OK")
        return 1 if problems else 0

    judge_backend = BACKENDS[args.judge_backend or args.backend]
    ask = lambda prompt: judge_backend(prompt, False, args.judge_model, tools=False)["response"]

    if args.command == "calibrate":
        agree = total = 0
        for request, answer, labels in ITEMS:
            got = grade(ask, request, answer, [c for c, _ in labels])
            for (criterion, want), have in zip(labels, got):
                total += 1
                agree += have is want
                if have is not want:
                    print(f"DISAGREE want={want} got={have}: {answer!r} :: {criterion}")
        print(f"judge agreement: {agree}/{total}")
        return 0 if agree / total >= 0.9 else 1

    if not cases:
        parser.error("no cases selected")
    with ThreadPoolExecutor(args.jobs) as pool:
        records = list(pool.map(lambda job: one(*job, args, ask),
                                [(c, t) for c in cases for t in range(1, args.trials + 1)]))
    summary = summarize(records)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"backend": args.backend, "model": args.model, "summary": summary, "records": records}, indent=1))
    text = report(summary)
    out.with_suffix(".md").write_text(text + "\n")
    print(text)
    return 1 if gate(summary, None) else 0


if __name__ == "__main__":
    sys.exit(main())
