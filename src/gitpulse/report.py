"""Render a summary dict as text, markdown or JSON."""
from __future__ import annotations

import json

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def _bar(n: int, mx: int, width: int = 24) -> str:
    return "#" * (round(n / mx * width) if mx else 0)


def render(s: dict, fmt: str = "text") -> str:
    if fmt == "json":
        return json.dumps(s, indent=2)
    md = fmt == "markdown"
    h = (lambda t: f"## {t}") if md else (lambda t: f"{t}\n{'-' * len(t)}")
    out = [("# gitpulse report" if md else "gitpulse report"), ""]
    out += [f"Commits: {s['total_commits']}  |  Bus factor: {s['bus_factor']}  |  "
            f"Longest streak: {s['longest_streak_days']} day(s)", ""]
    out += [h("Authors")]
    for a, n in s["authors"].items():
        out.append(f"- {a}: {n}" if md else f"  {a:<24}{n}")
    out += ["", h("Commits by weekday"), "```" if md else ""]
    mx = max(s["by_weekday"], default=0)
    out += [f"{d} {n:>4} {_bar(n, mx)}" for d, n in zip(DAYS, s["by_weekday"])]
    if md:
        out.append("```")
    out += ["", h("Hotspots (most-changed files)")]
    for x in s["hotspots"]:
        line = f"{x['path']} - {x['changes']} changes, {x['lines']} lines"
        out.append(f"- {line}" if md else f"  {line}")
    return "\n".join(out) + "\n"
