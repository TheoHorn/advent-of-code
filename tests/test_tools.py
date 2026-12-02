from datetime import datetime

import pytest

from aoc_tools import paths, progress, runner, session
from aoc_tools.cli import main
from aoc_tools.client import parse_calendar, parse_total_stars

CALENDAR = """
<header><div class="user">someone <span class="star-count">3*</span></div></header>
<pre class="calendar">
<a aria-label="Day 1, two stars" href="/2015/day/1" class="calendar-day1 calendar-verycomplete">
<a aria-label="Day 2, one star" href="/2015/day/2" class="calendar-day2 calendar-complete">
<a aria-label="Day 3" href="/2015/day/3" class="calendar-day3">
</pre>
"""


@pytest.fixture
def repo(tmp_path, monkeypatch):
    monkeypatch.setenv("AOC_ROOT", str(tmp_path))
    (tmp_path / "README.md").write_text("# Title\n\nIntro.\n")
    return tmp_path


def test_parse_calendar():
    assert parse_calendar(CALENDAR) == {1: 2, 2: 1, 3: 0}
    assert parse_total_stars(CALENDAR) == 3


def test_parse_title():
    assert progress.parse_title("<h2>--- Day 7: Some Assembly Required ---</h2>") == (
        "Some Assembly Required"
    )


def test_calendar_rules():
    assert paths.days_in_year(2024) == 25
    assert paths.days_in_year(2025) == 12
    dec2 = datetime(2026, 12, 2, 8, tzinfo=paths.AOC_TZ)
    assert paths.default_puzzle(dec2) == (2026, 2)
    assert paths.default_puzzle(datetime(2026, 7, 1, tzinfo=paths.AOC_TZ)) is None
    assert paths.latest_year(datetime(2026, 7, 1, tzinfo=paths.AOC_TZ)) == 2025
    assert not paths.is_unlocked(2026, 3, dec2)
    with pytest.raises(ValueError):
        paths.validate(2025, 13)


def test_session_priority(repo, monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "cfg"))
    monkeypatch.setattr(session, "from_browsers", lambda: iter([("firefox", "browser-tok")]))
    monkeypatch.delenv("AOC_SESSION", raising=False)
    assert session.find() == ("firefox browser", "browser-tok")

    session.save("file-tok")
    assert oct(session.config_file().stat().st_mode & 0o777) == "0o600"
    assert session.find()[1] == "file-tok"

    monkeypatch.setenv("AOC_SESSION", "env-tok")
    assert [t for _, t in session.candidates()] == ["env-tok", "file-tok", "browser-tok"]


def test_session_missing(repo, monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "cfg"))
    monkeypatch.delenv("AOC_SESSION", raising=False)
    monkeypatch.setattr(session, "from_browsers", lambda: iter([]))
    with pytest.raises(session.SessionNotFound):
        session.find()


@pytest.mark.parametrize(
    ("source", "cwd_is_root"),
    [
        ('with open("input.txt") as f:\n    print(len(f.read()))\n', False),
        ('with open("2025/1/input.txt") as f:\n    print(len(f.read()))\n', True),
    ],
)
def test_runner_handles_both_input_styles(repo, source, cwd_is_root):
    day = repo / "2025" / "1"
    day.mkdir(parents=True)
    (day / "input.txt").write_text("abcd")
    (day / "ss.py").write_text(source)
    src = runner.find_solution(2025, 1, 1)
    assert (runner.working_dir(src) == repo) is cwd_is_root
    result = runner.run(2025, 1, 1, echo=False)
    assert result.returncode == 0
    assert result.answer == "4"


def test_runner_missing_input(repo):
    day = repo / "2025" / "1"
    day.mkdir(parents=True)
    (day / "ss.py").write_text("print(1)\n")
    with pytest.raises(runner.RunError, match="aoc fetch"):
        runner.run(2025, 1, 1, echo=False)


def test_readme_regeneration_keeps_handwritten_text(repo):
    (repo / "2024" / "1").mkdir(parents=True)
    (repo / "2024" / "1" / "ss.py").write_text("print(1)\n")
    data = {"years": {"2024": {"stars": {"1": 1}, "titles": {"1": "Historian Hysteria"}}}}
    progress.write_all(data)
    progress.write_all(data)  # idempotent

    root = (repo / "README.md").read_text()
    assert root.startswith("# Title\n\nIntro.")
    assert root.count(progress.START) == 1
    assert "| [2024](2024/) | 1 / 50 ⭐" in root

    year = (repo / "2024" / "README.md").read_text()
    assert "[Historian Hysteria](https://adventofcode.com/2024/day/1)" in year
    assert "⭐ [py](1/ss.py)" in year


def test_offline_progress_command(repo):
    (repo / "2015" / "1").mkdir(parents=True)
    (repo / "2015" / "1" / "ss.py").write_text("print(1)\n")
    (repo / "2015" / "1" / "gs.py").write_text("print(2)\n")
    assert main(["progress", "2015", "--offline"]) == 0
    assert progress.load(repo)["years"]["2015"]["stars"] == {"1": 2}
