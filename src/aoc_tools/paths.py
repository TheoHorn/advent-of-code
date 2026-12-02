"""Repository layout and Advent of Code calendar rules."""

from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Puzzles unlock at midnight US Eastern (UTC-5, AoC ignores DST since it runs in December).
AOC_TZ = timezone(timedelta(hours=-5))
FIRST_YEAR = 2015
# From 2025 on, the event runs for 12 days instead of 25.
SHORT_EVENT_SINCE = 2025

PART_STEMS = {1: "ss", 2: "gs"}  # ss = silver star, gs = gold star


def repo_root() -> Path:
    """Root of the repository (overridable with AOC_ROOT, mainly for tests)."""
    override = os.environ.get("AOC_ROOT")
    if override:
        return Path(override).resolve()
    return Path(__file__).resolve().parents[2]


def day_dir(year: int, day: int, root: Path | None = None) -> Path:
    return (root or repo_root()) / str(year) / str(day)


def input_path(year: int, day: int, root: Path | None = None) -> Path:
    return day_dir(year, day, root) / "input.txt"


def days_in_year(year: int) -> int:
    return 12 if year >= SHORT_EVENT_SINCE else 25


def now() -> datetime:
    return datetime.now(AOC_TZ)


def unlock_time(year: int, day: int) -> datetime:
    return datetime(year, 12, day, tzinfo=AOC_TZ)


def is_unlocked(year: int, day: int, at: datetime | None = None) -> bool:
    return (at or now()) >= unlock_time(year, day)


def latest_year(at: datetime | None = None) -> int:
    """Most recent year with at least one unlocked puzzle."""
    at = at or now()
    return at.year if at.month == 12 else at.year - 1


def all_years(at: datetime | None = None) -> list[int]:
    return list(range(FIRST_YEAR, latest_year(at) + 1))


def default_puzzle(at: datetime | None = None) -> tuple[int, int] | None:
    """Today's puzzle while an event is running, otherwise None."""
    at = at or now()
    if at.month == 12 and at.day <= days_in_year(at.year):
        return at.year, at.day
    return None


def validate(year: int, day: int) -> None:
    if year < FIRST_YEAR:
        raise ValueError(f"Advent of Code started in {FIRST_YEAR}, got {year}.")
    if not 1 <= day <= days_in_year(year):
        raise ValueError(f"{year} has days 1-{days_in_year(year)}, got {day}.")
