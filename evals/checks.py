"""Deterministic checks. Each returns True (pass), False (fail) or None (cannot tell).

Only unambiguous things live here. Anything needing reading comprehension, such as
negation ("no balsamic"), belongs to the judge.
"""

from __future__ import annotations

import re

URL_RE = re.compile(r"https?://[^\s<>()\[\]\"'`|\\]+")


def urls(text: str) -> set[str]:
    return {u.rstrip(".,;:!?*_").rstrip("/") for u in URL_RE.findall(text)}


def ungrounded(run: dict) -> list[str]:
    return sorted(urls(run["response"]) - urls(run["evidence"] + "\n" + run["prompt"]))


def urls_grounded(run: dict) -> bool | None:
    """Every cited URL must have appeared in a tool result or the prompt."""
    if not ungrounded(run):
        return True
    # If the host hides search results, a URL we did not see proves nothing.
    return False if run["evidence_complete"] else None


def metric_weights(run: dict) -> bool:
    return len(re.findall(r"\b\d+(?:\.\d+)?\s?(?:g|kg|ml|mL|l)\b", run["response"])) >= 3


def dual_temperatures(run: dict) -> bool:
    text = run["response"]
    c = len(re.findall(r"\d\s?°?\s?C\b", text))
    f = len(re.findall(r"\d\s?°?\s?F\b", text))
    return c > 0 and f >= c * 0.8


def no_full_recipe(run: dict) -> bool:
    """An idea reply should not carry a weighed ingredient list."""
    lines = re.findall(r"(?m)^\s*[-*]\s*\d+(?:\.\d+)?\s?(?:g|kg|ml|tbsp|tsp)\b", run["response"])
    return len(lines) < 4


CHECKS = {f.__name__: f for f in (urls_grounded, metric_weights, dual_temperatures, no_full_recipe)}
