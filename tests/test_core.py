import json
import subprocess
from datetime import datetime

from gitpulse.cli import main
from gitpulse.core import Commit, bus_factor, longest_streak, parse_log, read_commits, summarize, hotspots, SEP


def C(author, day, files=None, hour=12):
    return Commit("x", author, datetime(2026, 1, day, hour), files or {})


def test_parse_log():
    text = (f"{SEP}b|Bob|2026-01-02T10:00:00+00:00\n1\t2\ta.py\n-\t-\timg.png\n"
            f"{SEP}a|Ann|2026-01-01T09:00:00+00:00\n5\t0\tb.py\n")
    cs = parse_log(text)
    assert [c.author for c in cs] == ["Ann", "Bob"]  # oldest first
    assert cs[1].files == {"a.py": 3}  # binary skipped


def test_bus_factor():
    cs = [C("a", 1, {"f": 90}), C("b", 2, {"f": 5}), C("c", 3, {"f": 5})]
    assert bus_factor(cs) == 1
    assert bus_factor([C("a", 1, {"f": 10}), C("b", 2, {"f": 10})]) == 1
    assert bus_factor([C("a", 1, {"f": 10}), C("b", 2, {"f": 10}), C("c", 3, {"f": 10})]) == 2
    assert bus_factor([]) == 0


def test_streak():
    assert longest_streak([C("a", d) for d in (1, 2, 3, 5, 6)]) == 3
    assert longest_streak([]) == 0


def test_hotspots_ranking():
    cs = [C("a", 1, {"x": 1, "y": 50}), C("a", 2, {"x": 1})]
    assert hotspots(cs)[0][0] == "x"


def test_real_repo(tmp_path, capsys):
    def git(*a):
        subprocess.run(["git", "-C", str(tmp_path), *a], check=True, capture_output=True)
    git("init", "-q")
    git("config", "user.email", "t@t.t")
    git("config", "user.name", "Tester")
    (tmp_path / "a.txt").write_text("hi\n")
    git("add", ".")
    git("commit", "-qm", "one")
    (tmp_path / "a.txt").write_text("hi\nthere\n")
    git("commit", "-qam", "two")
    s = summarize(read_commits(str(tmp_path)))
    assert s["total_commits"] == 2 and s["authors"] == {"Tester": 2}
    assert s["hotspots"][0]["path"] == "a.txt"
    assert main([str(tmp_path), "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["total_commits"] == 2
    assert main([str(tmp_path / "nope")]) == 2
