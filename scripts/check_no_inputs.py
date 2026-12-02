#!/usr/bin/env python3
"""Fail if a puzzle input (or the session cookie) is about to be committed.

Advent of Code asks that inputs are not redistributed:
https://adventofcode.com/about#faq_copying

Usage: check_no_inputs.py [FILE ...]   (no arguments: checks every tracked file)
"""

from __future__ import annotations

import re
import subprocess
import sys

FORBIDDEN = re.compile(r"(^|/)(input[^/]*\.txt|session_cookie\.txt|\.aoc/.*)$")


def main(argv: list[str]) -> int:
    files = (
        argv
        or subprocess.run(
            ["git", "ls-files"], capture_output=True, text=True, check=True
        ).stdout.splitlines()
    )
    bad = [f for f in files if FORBIDDEN.search(f.replace("\\", "/"))]
    for f in bad:
        print(f"✗ {f}: puzzle inputs and session cookies must not be committed", file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
