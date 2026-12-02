"""`aoc` command line: fetch inputs, run and submit solutions, keep the progress up to date."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from . import __version__, progress, session
from .client import AocError, Client, parse_calendar, parse_total_stars
from .paths import (
    PART_STEMS,
    all_years,
    day_dir,
    days_in_year,
    default_puzzle,
    input_path,
    is_unlocked,
    repo_root,
    validate,
)
from .runner import RunError, run

# -- helpers ---------------------------------------------------------------------------------


def puzzle_from_cwd() -> tuple[int, int] | None:
    try:
        rel = Path.cwd().resolve().relative_to(repo_root())
    except ValueError:
        return None
    parts = rel.parts
    if len(parts) >= 2 and re.fullmatch(r"\d{4}", parts[0]) and parts[1].isdigit():
        return int(parts[0]), int(parts[1])
    return None


def resolve(args: argparse.Namespace) -> tuple[int, int]:
    """YEAR DAY from the arguments, else the folder you are in, else today's puzzle."""
    if args.year is not None and args.day is None:
        raise SystemExit("Give both YEAR and DAY, or neither.")
    if args.year is not None:
        year, day = args.year, args.day
    else:
        guess = puzzle_from_cwd() or default_puzzle()
        if guess is None:
            raise SystemExit("No puzzle today: pass YEAR DAY explicitly.")
        year, day = guess
    try:
        validate(year, day)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    return year, day


def rel(path: Path) -> str:
    try:
        return str(path.relative_to(repo_root()))
    except ValueError:
        return str(path)


def submissions_file() -> Path:
    return repo_root() / ".aoc" / "submissions.json"


def load_submissions() -> dict:
    path = submissions_file()
    return json.loads(path.read_text()) if path.exists() else {}


def record_submission(key: str, answer: str, status: str) -> None:
    data = load_submissions()
    data.setdefault(key, []).append({"answer": answer, "status": status})
    path = submissions_file()
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n")


# -- commands --------------------------------------------------------------------------------


def fetch_one(client: Client, year: int, day: int) -> bool:
    folder = day_dir(year, day)
    folder.mkdir(parents=True, exist_ok=True)
    for stem in PART_STEMS.values():
        if not any(folder.glob(f"{stem}.*")):
            (folder / f"{stem}.py").touch()  # empty file, never overwrites your code
    target = input_path(year, day)
    if target.exists():
        print(f"✓ {rel(target)} already present (inputs are never re-downloaded)")
        return False
    target.write_text(client.fetch_input(year, day))
    print(f"↓ {rel(target)}")
    return True


def cmd_fetch(args: argparse.Namespace) -> int:
    client = Client()
    if args.missing:
        todo = [
            (int(d.parent.name), int(d.name))
            for d in sorted(repo_root().glob("[0-9][0-9][0-9][0-9]/*"))
            if d.is_dir() and d.name.isdigit() and not (d / "input.txt").exists()
        ]
        if not todo:
            print("Every solved day already has its input.")
        for year, day in sorted(todo):
            fetch_one(client, year, day)
        return 0
    year, day = resolve(args)
    if not is_unlocked(year, day):
        raise SystemExit(f"{year} day {day} is not unlocked yet.")
    fetch_one(client, year, day)
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    year, day = resolve(args)
    if not input_path(year, day).exists():
        fetch_one(Client(), year, day)
    parts = [args.part] if args.part else [1, 2]
    status = 0
    for part in parts:
        print(f"── {year} day {day} · part {part} " + "─" * 30)
        try:
            result = run(year, day, part)
        except RunError as exc:
            print(f"  {exc}", file=sys.stderr)
            status = 1
            continue
        print(f"── {rel(result.source)} · {result.seconds:.3f}s · exit {result.returncode}")
        if result.returncode:
            status = result.returncode
        elif args.submit:
            if not result.answer:
                print("Nothing printed, nothing to submit.", file=sys.stderr)
                return 1
            status = submit(year, day, part, result.answer) or status
    return status


def submit(year: int, day: int, part: int, answer: str) -> int:
    key = f"{year}/{day}/{part}"
    history = load_submissions().get(key, [])
    if any(h["status"] == "correct" for h in history):
        print(f"Part {part} is already solved, not submitting.")
        return 0
    if any(h["answer"] == answer and h["status"] == "wrong" for h in history):
        print(f"`{answer}` was already rejected for part {part}, not submitting again.")
        return 1
    print(f"Submitting `{answer}` for {year} day {day} part {part}…")
    result = Client().submit(year, day, part, answer)
    if result.status in ("correct", "wrong"):
        record_submission(key, answer, result.status)
    icon = {"correct": "⭐", "wrong": "✗", "too_soon": "⏳", "already_done": "✓"}.get(
        result.status, "?"
    )
    print(f"{icon} {result.message}")
    return 0 if result.status in ("correct", "already_done") else 1


def cmd_submit(args: argparse.Namespace) -> int:
    validate(args.year, args.day)
    return submit(args.year, args.day, args.part, str(args.answer).strip())


def local_estimate(year: int) -> dict[str, int]:
    """Rough guess from files on disk, used when adventofcode.com can't be reached."""
    stars = {}
    for day in range(1, days_in_year(year) + 1):
        found = progress.solutions(year, day)
        if found:
            stars[str(day)] = max(found)
    # The last day's second star is free once every other star is collected.
    last = str(days_in_year(year))
    if stars.get(last) == 1 and sum(stars.values()) == progress.max_stars(year) - 1:
        stars[last] = 2
    return stars


def cmd_progress(args: argparse.Namespace) -> int:
    data = progress.load()
    years = [args.year] if args.year else all_years()
    client = None if args.offline else Client()
    public = Client(token="anonymous")  # puzzle titles don't need a login
    for year in years:
        entry = progress.year_entry(data, year)
        if client:
            try:
                html = client.get(f"/{year}")
            except AocError as exc:
                print(f"  {year}: {exc}", file=sys.stderr)
                continue
            per_day = {str(d): s for d, s in parse_calendar(html).items() if s}
            declared = parse_total_stars(html)
            if declared is not None and declared != sum(per_day.values()):
                print(
                    f"  {year}: calendar shows {sum(per_day.values())} stars but header says "
                    f"{declared}; keeping the calendar count",
                    file=sys.stderr,
                )
            entry["stars"] = per_day
        elif not entry["stars"]:
            entry["stars"] = local_estimate(year)
        if args.titles:
            for day in range(1, days_in_year(year) + 1):
                key = str(day)
                wanted = key in entry["stars"] or progress.solutions(year, day)
                if wanted and key not in entry["titles"] and is_unlocked(year, day):
                    title = progress.parse_title(public.get(f"/{year}/day/{day}", auth=False))
                    if title:
                        entry["titles"][key] = title
        print(f"  {year}: {progress.total(entry):>2} / {progress.max_stars(year)} ⭐")
    progress.save(data)
    progress.write_all(data)
    print(f"Updated {rel(progress.stars_file())} and the README files.")
    return 0


def cmd_login(args: argparse.Namespace) -> int:
    client = Client()
    if args.token:
        if not client.check(args.token):
            raise SystemExit("That token was rejected by adventofcode.com.")
        print(f"Saved to {session.save(args.token)}")
        return 0
    source, _ = client.login()
    print(f"Logged in using the session from {source}.")
    print(f"Cached in {session.config_file()} (outside the repo, mode 600).")
    return 0


# -- entry point -----------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="aoc", description="Advent of Code helper: fetch, run, submit, track progress."
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    def puzzle_args(p: argparse.ArgumentParser) -> None:
        p.add_argument(
            "year",
            type=int,
            nargs="?",
            help="defaults to the folder you're in, or today's puzzle in December",
        )
        p.add_argument("day", type=int, nargs="?")

    p = sub.add_parser("fetch", help="download a puzzle input and create empty ss.py / gs.py")
    puzzle_args(p)
    p.add_argument(
        "--missing",
        action="store_true",
        help="fetch the input of every day folder that doesn't have one",
    )
    p.set_defaults(func=cmd_fetch)

    p = sub.add_parser("run", help="run a day's solutions against its input")
    puzzle_args(p)
    p.add_argument("-p", "--part", type=int, choices=(1, 2))
    p.add_argument(
        "-s", "--submit", action="store_true", help="submit the last printed line as the answer"
    )
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("submit", help="submit an answer")
    p.add_argument("year", type=int)
    p.add_argument("day", type=int)
    p.add_argument("part", type=int, choices=(1, 2))
    p.add_argument("answer")
    p.set_defaults(func=cmd_submit)

    p = sub.add_parser("progress", help="refresh stars.json and regenerate the READMEs")
    p.add_argument("year", type=int, nargs="?")
    p.add_argument(
        "--offline",
        action="store_true",
        help="don't fetch stars from adventofcode.com (no login needed)",
    )
    p.add_argument("--titles", action="store_true", help="also fetch missing puzzle titles")
    p.set_defaults(func=cmd_progress)

    p = sub.add_parser("login", help="find your session cookie (browser, env, file) and cache it")
    p.add_argument("--token", help="store this session token instead of searching for one")
    p.set_defaults(func=cmd_login)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (AocError, session.SessionNotFound, RunError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
