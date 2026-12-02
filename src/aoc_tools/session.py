"""Find the adventofcode.com session cookie without ever storing it in the repository.

Lookup order:
  1. ``AOC_SESSION`` environment variable
  2. ``~/.config/aoc/session`` (written by ``aoc login``)
  3. legacy ``session_cookie.txt`` at the repo root (git-ignored)
  4. any local browser where you are logged in to adventofcode.com (via browser-cookie3)
"""

from __future__ import annotations

import os
import sys
from collections.abc import Callable, Iterator
from pathlib import Path

from .paths import repo_root

DOMAIN = "adventofcode.com"
ENV_VAR = "AOC_SESSION"


class SessionNotFound(RuntimeError):
    pass


def config_file() -> Path:
    base = os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
    return Path(base) / "aoc" / "session"


def legacy_file() -> Path:
    return repo_root() / "session_cookie.txt"


def save(token: str) -> Path:
    path = config_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(token.strip() + "\n")
    path.chmod(0o600)
    return path


def _read(path: Path) -> str | None:
    try:
        token = path.read_text().strip()
    except OSError:
        return None
    return token or None


def from_browsers() -> Iterator[tuple[str, str]]:
    """Yield (browser_name, token) for every browser holding an AoC session cookie."""
    try:
        import browser_cookie3
    except ImportError:  # pragma: no cover - dependency is declared, but stay graceful
        return

    loaders: list[tuple[str, Callable]] = [
        (name, getattr(browser_cookie3, name))
        for name in (
            "chrome",
            "firefox",
            "safari",
            "brave",
            "edge",
            "arc",
            "chromium",
            "opera",
            "vivaldi",
        )
        if hasattr(browser_cookie3, name)
    ]
    for name, loader in loaders:
        hint = " (approve the Keychain prompt if one appears)" if name != "firefox" else ""
        print(f"Looking for an adventofcode.com session in {name}{hint}…", file=sys.stderr)
        try:
            jar = loader(domain_name=DOMAIN)
        except Exception:  # browser missing, locked DB, keychain denied, ...
            continue
        for cookie in jar:
            if cookie.name == "session" and cookie.value and DOMAIN in cookie.domain:
                yield name, cookie.value


def candidates(include_browsers: bool = True) -> Iterator[tuple[str, str]]:
    """Yield (source, token) pairs in priority order, without duplicates."""
    seen: set[str] = set()

    def fresh(token: str | None) -> bool:
        if not token or token in seen:
            return False
        seen.add(token)
        return True

    env = os.environ.get(ENV_VAR, "").strip()
    if fresh(env):
        yield f"${ENV_VAR}", env
    for path in (config_file(), legacy_file()):
        token = _read(path)
        if fresh(token):
            yield str(path), token  # type: ignore[misc]
    if include_browsers:
        for browser, token in from_browsers():
            if fresh(token):
                yield f"{browser} browser", token


def find(include_browsers: bool = True) -> tuple[str, str]:
    for source, token in candidates(include_browsers):
        return source, token
    raise SessionNotFound(
        "No adventofcode.com session found. Log in to adventofcode.com in your browser, "
        f"or set ${ENV_VAR}, or run `aoc login`."
    )
