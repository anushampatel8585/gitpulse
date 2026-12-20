# gitpulse

[![CI](https://github.com/anushampatel8585/gitpulse/actions/workflows/ci.yml/badge.svg)](https://github.com/anushampatel8585/gitpulse/actions)

A fast, **zero-dependency** command-line tool that turns any git repository's history into
actionable insights: who works on what, when the team commits, which files churn the most,
and how risky the project's **bus factor** is.

## Why

Code review and retros need data, not gut feeling. `gitpulse` answers questions like
*"Which files are change-magnets that deserve refactoring?"* and *"How many people could leave
before nobody understands this codebase?"* in one command.

## Install

```bash
git clone https://github.com/anushampatel8585/gitpulse.git
cd gitpulse
pip install -e .
```

Requires Python 3.9+ and `git` on your PATH.

## Usage

```bash
gitpulse                          # analyze the current repo
gitpulse path/to/repo --since "6 months ago" --top 5
gitpulse . --format markdown > REPORT.md
gitpulse . --format json | jq .bus_factor
```

Sample output:

```
gitpulse report

Commits: 128  |  Bus factor: 2  |  Longest streak: 6 day(s)

Authors
-------
  Ann                     71
  Bob                     57

Commits by weekday
Mon   20 ########
...
```

## Metrics

| Metric | Meaning |
| --- | --- |
| Bus factor | Smallest number of authors who own at least 50% of all changed lines |
| Hotspots | Files ranked by how often they change, then by lines churned |
| Streak | Longest run of consecutive days with a commit |
| Weekday / hour | When commits happen |

## Design

- `core.py` – parses `git log --numstat` into dataclasses; pure functions for each metric
- `report.py` – text / markdown / JSON renderers
- `cli.py` – argparse front end with clean exit codes (`2` on git errors)

## Development

```bash
pip install -e .[dev]
pytest
```

CI runs the suite on Linux and Windows across Python 3.9 and 3.12.

## License

MIT
