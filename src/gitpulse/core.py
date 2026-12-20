"""Parse git history and compute statistics."""
from __future__ import annotations

import subprocess
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List

SEP = "\x1e"  # record separator marking the start of each commit


@dataclass
class Commit:
    sha: str
    author: str
    when: datetime
    files: Dict[str, int] = field(default_factory=dict)  # path -> lines changed


class GitError(RuntimeError):
    pass


def read_commits(repo: str, since: str | None = None) -> List[Commit]:
    """Return commits (oldest first) from the repo at ``repo``."""
    cmd = ["git", "-C", repo, "log", "--numstat", "--no-merges",
           f"--pretty=format:{SEP}%H|%an|%aI"]
    if since:
        cmd.append(f"--since={since}")
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise GitError(proc.stderr.strip() or "git log failed")
    return parse_log(proc.stdout)


def parse_log(text: str) -> List[Commit]:
    commits: List[Commit] = []
    for block in text.split(SEP):
        block = block.strip("\n")
        if not block:
            continue
        head, *rest = block.split("\n")
        sha, author, iso = head.split("|", 2)
        c = Commit(sha, author, datetime.fromisoformat(iso))
        for line in rest:
            parts = line.split("\t")
            if len(parts) != 3:
                continue
            added, removed, path = parts
            if added == "-":  # binary file
                continue
            c.files[path] = int(added) + int(removed)
        commits.append(c)
    commits.reverse()
    return commits


def commits_by_author(commits: List[Commit]) -> Counter:
    return Counter(c.author for c in commits)


def commits_by_weekday(commits: List[Commit]) -> List[int]:
    out = [0] * 7
    for c in commits:
        out[c.when.weekday()] += 1
    return out


def commits_by_hour(commits: List[Commit]) -> List[int]:
    out = [0] * 24
    for c in commits:
        out[c.when.hour] += 1
    return out


def hotspots(commits: List[Commit], top: int = 10):
    """Files ranked by (times changed, lines churned)."""
    times: Counter = Counter()
    churn: Counter = Counter()
    for c in commits:
        for path, n in c.files.items():
            times[path] += 1
            churn[path] += n
    ranked = sorted(times, key=lambda p: (-times[p], -churn[p], p))[:top]
    return [(p, times[p], churn[p]) for p in ranked]


def bus_factor(commits: List[Commit], threshold: float = 0.5) -> int:
    """Smallest number of authors who together own >= threshold of all changed lines."""
    owned: Counter = Counter()
    for c in commits:
        owned[c.author] += sum(c.files.values()) or 1
    total = sum(owned.values())
    if not total:
        return 0
    running = 0
    for i, (_, n) in enumerate(owned.most_common(), 1):
        running += n
        if running / total >= threshold:
            return i
    return len(owned)


def longest_streak(commits: List[Commit]) -> int:
    """Longest run of consecutive calendar days with at least one commit."""
    days = sorted({c.when.date() for c in commits})
    best = cur = 0
    prev = None
    for d in days:
        cur = cur + 1 if prev and d - prev == timedelta(days=1) else 1
        best = max(best, cur)
        prev = d
    return best


def summarize(commits: List[Commit], top: int = 10) -> dict:
    return {
        "total_commits": len(commits),
        "first_commit": commits[0].when.isoformat() if commits else None,
        "last_commit": commits[-1].when.isoformat() if commits else None,
        "authors": dict(commits_by_author(commits).most_common()),
        "by_weekday": commits_by_weekday(commits),
        "by_hour": commits_by_hour(commits),
        "hotspots": [{"path": p, "changes": t, "lines": n} for p, t, n in hotspots(commits, top)],
        "bus_factor": bus_factor(commits),
        "longest_streak_days": longest_streak(commits),
    }
