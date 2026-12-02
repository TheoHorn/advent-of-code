"""Run a solution file, whatever its language and however it opens its input."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

from .paths import PART_STEMS, day_dir, input_path, repo_root

# Solutions that open e.g. "2025/1/input.txt" expect to be run from the repo root;
# the others open "input.txt" and expect to be run from their own day folder.
ROOT_RELATIVE = re.compile(r"""["']\d{4}/""")


class RunError(RuntimeError):
    pass


@dataclass
class RunResult:
    source: Path
    returncode: int
    stdout: str
    seconds: float

    @property
    def answer(self) -> str | None:
        """Last non-empty line printed, which is where every solution prints its answer."""
        lines = [line.strip() for line in self.stdout.splitlines() if line.strip()]
        return lines[-1] if lines else None


def find_solution(year: int, day: int, part: int, root: Path | None = None) -> Path:
    folder = day_dir(year, day, root)
    stem = PART_STEMS[part]
    matches = sorted(p for p in folder.glob(f"{stem}.*") if p.suffix in COMMANDS)
    if not matches:
        raise RunError(f"No part {part} solution ({stem}.*) in {folder}")
    # Prefer Python when a day was solved in several languages.
    return next((p for p in matches if p.suffix == ".py"), matches[0])


def _python(src: Path, _tmp: Path) -> list[str]:
    return [sys.executable, str(src)]


def _go(src: Path, _tmp: Path) -> list[str]:
    return ["go", "run", str(src)]


def _java(src: Path, _tmp: Path) -> list[str]:
    return ["java", str(src)]  # single-file source launcher (JDK 11+)


def _c(src: Path, tmp: Path) -> list[str]:
    exe = tmp / src.stem
    compiler = os.environ.get("CC", "cc")
    subprocess.run([compiler, "-O2", "-o", str(exe), str(src), "-lm"], check=True)
    return [str(exe)]


COMMANDS = {".py": _python, ".go": _go, ".java": _java, ".c": _c}
TOOLS = {".go": "go", ".java": "java"}


def working_dir(src: Path, root: Path | None = None) -> Path:
    text = src.read_text(errors="ignore")
    return (root or repo_root()) if ROOT_RELATIVE.search(text) else src.parent


def run(
    year: int, day: int, part: int, *, echo: bool = True, root: Path | None = None
) -> RunResult:
    """Run a solution, streaming its output live (if echo) while also capturing it."""
    root = root or repo_root()
    src = find_solution(year, day, part, root)
    data = input_path(year, day, root)
    if not data.exists():
        raise RunError(f"Missing {data.relative_to(root)}; run `aoc fetch {year} {day}` first.")
    tool = TOOLS.get(src.suffix)
    if tool and not shutil.which(tool):
        raise RunError(f"{src.name} needs `{tool}` on your PATH.")

    env = {**os.environ, "AOC_INPUT": str(data), "PYTHONPATH": str(root), "PYTHONUNBUFFERED": "1"}
    captured: list[str] = []
    with tempfile.TemporaryDirectory() as tmp, data.open() as stdin:
        cmd = COMMANDS[src.suffix](src, Path(tmp))
        start = time.perf_counter()
        with subprocess.Popen(
            cmd, cwd=working_dir(src, root), env=env, stdin=stdin, stdout=subprocess.PIPE, text=True
        ) as proc:
            assert proc.stdout is not None
            for line in proc.stdout:
                captured.append(line)
                if echo:
                    print(line, end="", flush=True)
        elapsed = time.perf_counter() - start
    return RunResult(src, proc.returncode, "".join(captured), elapsed)
