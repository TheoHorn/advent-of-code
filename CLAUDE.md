# Instructions for AI assistants

This is a personal Advent of Code repo. **The owner solves every puzzle by hand, with no AI help.**

## Hard rules

- **Never write, complete, fix, refactor, reformat, optimise or explain how to solve anything in a
  `YYYY/D/` folder** (`ss.*`, `gs.*` and any helper next to them). Do not suggest algorithms or
  hints for a puzzle unless the owner asks for one explicitly.
- Never read, print, paste or commit `input*.txt` files or the session cookie
  (`AOC_SESSION`, `~/.config/aoc/session`, `session_cookie.txt`). AoC inputs must not be shared.
- Don't run `aoc submit` or `aoc run --submit` unless asked.

## What you may work on

Tooling only: `src/aoc_tools/` (the `aoc` CLI), `tests/`, `scripts/`, `.github/`, docs and config.

## Commands

```bash
uv sync                                   # install
uv run pytest                             # tests (tooling only)
uv run ruff check src tests scripts       # lint (solutions are excluded on purpose)
uv run ruff format src tests scripts
uv run aoc progress --offline             # re-render READMEs from stars.json
```

Generated regions in the READMEs sit between `<!-- progress:start -->` and `<!-- progress:end -->`.
Edit `src/aoc_tools/progress.py`, not those regions.
