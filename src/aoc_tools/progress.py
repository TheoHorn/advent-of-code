"""Star tracking and README generation.

Stars are stored in ``stars.json`` (committed, contains no puzzle input) and rendered into
the root README and each ``YYYY/README.md``. Generated regions sit between marker comments,
so anything you write outside them is preserved.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from bs4 import BeautifulSoup

from .paths import PART_STEMS, all_years, day_dir, days_in_year, repo_root

START, END = "<!-- progress:start -->", "<!-- progress:end -->"
LANGUAGES = {".py": "Python", ".go": "Go", ".java": "Java", ".c": "C"}


def stars_file(root: Path | None = None) -> Path:
    return (root or repo_root()) / "stars.json"


def load(root: Path | None = None) -> dict:
    path = stars_file(root)
    if not path.exists():
        return {"years": {}}
    return json.loads(path.read_text())


def save(data: dict, root: Path | None = None) -> None:
    data["years"] = dict(sorted(data["years"].items()))
    stars_file(root).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def year_entry(data: dict, year: int) -> dict:
    entry = data["years"].setdefault(str(year), {})
    entry.setdefault("stars", {})
    entry.setdefault("titles", {})
    return entry


def max_stars(year: int) -> int:
    return 2 * days_in_year(year)


def total(entry: dict) -> int:
    return sum(entry.get("stars", {}).values())


def parse_title(html: str) -> str | None:
    h2 = BeautifulSoup(html, "html.parser").find("h2")
    if not h2:
        return None
    match = re.match(r"-+\s*Day\s+\d+:\s*(.*?)\s*-+$", h2.get_text().strip())
    return match.group(1) if match else None


def solutions(year: int, day: int, root: Path | None = None) -> dict[int, list[Path]]:
    """Non-empty solution files per part for one day."""
    folder = day_dir(year, day, root)
    found: dict[int, list[Path]] = {}
    for part, stem in PART_STEMS.items():
        files = sorted(
            p for p in folder.glob(f"{stem}.*") if p.suffix in LANGUAGES and p.stat().st_size
        )
        if files:
            found[part] = files
    return found


# -- rendering -------------------------------------------------------------------------------


def bar(value: int, maximum: int, width: int = 10) -> str:
    filled = round(width * value / maximum) if maximum else 0
    return "█" * filled + "░" * (width - filled)


def render_overview(data: dict, root: Path | None = None) -> str:
    rows = [
        "| Year | Stars | Progress | |",
        "|:----:|------:|:---------|:-:|",
    ]
    grand = grand_max = 0
    for year in all_years():
        entry = data["years"].get(str(year), {})
        got, most = total(entry), max_stars(year)
        grand, grand_max = grand + got, grand_max + most
        pct = 100 * got // most
        mark = " 🏆" if got == most else ""
        rows.append(
            f"| [{year}]({year}/) | {got} / {most} ⭐ | `{bar(got, most)}` {pct}%{mark} "
            f"| [puzzles](https://adventofcode.com/{year}) |"
        )
    rows.append(f"| **Total** | **{grand} / {grand_max} ⭐** | | |")
    badge = (
        f"![Stars](https://img.shields.io/badge/stars-{grand}%20%E2%AD%90-yellow?style=flat-square)"
    )
    return badge + "\n\n" + "\n".join(rows)


def render_year(year: int, data: dict, root: Path | None = None) -> str:
    root = root or repo_root()
    entry = data["years"].get(str(year), {})
    stars, titles = entry.get("stars", {}), entry.get("titles", {})
    got, most = total(entry), max_stars(year)
    lines = [
        f"**{got} / {most} ⭐** &nbsp; `{bar(got, most, 20)}` {100 * got // most}%",
        "",
        "| Day | Puzzle | Part 1 | Part 2 | Language |",
        "|----:|:-------|:------:|:------:|:---------|",
    ]
    any_day = False
    for day in range(1, days_in_year(year) + 1):
        found = solutions(year, day, root)
        count = stars.get(str(day), 0)
        if not found and not count:
            continue
        any_day = True
        title = titles.get(str(day)) or f"Day {day}"
        cells = []
        for part in (1, 2):
            done = count >= part
            files = found.get(part, [])
            link = " ".join(f"[{p.suffix[1:]}]({day}/{p.name})" for p in files)
            cells.append(("⭐ " if done else "") + (link or ("" if done else "·")))
        langs = sorted({LANGUAGES[p.suffix] for fs in found.values() for p in fs})
        lines.append(
            f"| {day} | [{title}](https://adventofcode.com/{year}/day/{day}) "
            f"| {cells[0]} | {cells[1]} | {', '.join(langs)} |"
        )
    if not any_day:
        lines[2:] = ["_Not started yet._"]
    return "\n".join(lines)


def replace_block(text: str, block: str) -> str:
    generated = f"{START}\n{block}\n{END}"
    if START in text and END in text:
        before, rest = text.split(START, 1)
        after = rest.split(END, 1)[1]
        return before + generated + after
    return text.rstrip() + "\n\n" + generated + "\n"


def write_year_readme(year: int, data: dict, root: Path | None = None) -> Path:
    root = root or repo_root()
    path = root / str(year) / "README.md"
    path.parent.mkdir(exist_ok=True)
    if path.exists() and START in path.read_text():
        text = path.read_text()
    else:
        text = f"# Advent of Code {year}\n\n{START}\n{END}\n"
        if (path.parent / "progress.png").exists():
            text += f"\n![{year} calendar](./progress.png)\n"
        text += "\n[← All years](../README.md)\n"
    path.write_text(replace_block(text, render_year(year, data, root)))
    return path


def write_all(data: dict, root: Path | None = None) -> list[Path]:
    root = root or repo_root()
    written = []
    readme = root / "README.md"
    readme.write_text(replace_block(readme.read_text(), render_overview(data, root)))
    written.append(readme)
    for year in all_years():
        written.append(write_year_readme(year, data, root))
    return written
