"""Thin, polite HTTP client for adventofcode.com.

Follows the automation guidelines from the AoC FAQ: inputs are cached locally and never
re-downloaded, requests are throttled, and a descriptive User-Agent is sent.
"""

from __future__ import annotations

import os
import re
import time
from dataclasses import dataclass

import requests
from bs4 import BeautifulSoup

from . import __version__, session
from .paths import latest_year

BASE_URL = "https://adventofcode.com"
# Set AOC_USER_AGENT to add your own contact details if you like.
DEFAULT_USER_AGENT = f"advent-of-code-cli/{__version__} (personal tooling; python-requests)"
MIN_INTERVAL = 1.0  # seconds between requests


class AocError(RuntimeError):
    pass


@dataclass
class SubmitResult:
    status: str  # "correct" | "wrong" | "too_soon" | "already_done" | "unknown"
    message: str


def _is_logged_in(html: str) -> bool:
    return "/auth/logout" in html or 'class="user"' in html


class Client:
    def __init__(self, token: str | None = None, source: str | None = None) -> None:
        self._token = token
        self.source = source if token else None
        self._last_request = 0.0
        self.http = requests.Session()
        self.http.headers["User-Agent"] = os.environ.get("AOC_USER_AGENT", DEFAULT_USER_AGENT)

    # -- authentication -------------------------------------------------------------------

    def _request(self, method: str, url: str, token: str, **kwargs) -> requests.Response:
        wait = MIN_INTERVAL - (time.monotonic() - self._last_request)
        if wait > 0:
            time.sleep(wait)
        try:
            return self.http.request(
                method,
                url,
                cookies={"session": token} if token else None,
                timeout=20,
                allow_redirects=False,
                **kwargs,
            )
        except requests.RequestException as exc:
            raise AocError(f"Network error talking to adventofcode.com: {exc}") from exc
        finally:
            self._last_request = time.monotonic()

    def check(self, token: str) -> bool:
        resp = self._request("GET", f"{BASE_URL}/{latest_year()}", token)
        return resp.status_code == 200 and _is_logged_in(resp.text)

    def login(self) -> tuple[str, str]:
        """Return the first working (source, token), remembering browser-found tokens."""
        if self._token:
            return self.source or "explicit token", self._token
        tried = []
        for source, token in session.candidates():
            tried.append(source)
            if self.check(token):
                if source.endswith("browser"):
                    session.save(token)  # skip the browser/keychain lookup next time
                self._token, self.source = token, source
                return source, token
        if tried:
            raise AocError(
                "Found session cookies in " + ", ".join(tried) + " but none are valid any more. "
                "Log in again at https://adventofcode.com and retry."
            )
        return session.find()  # nothing found at all: raises SessionNotFound with help text

    @property
    def token(self) -> str:
        return self._token or self.login()[1]

    # -- endpoints ------------------------------------------------------------------------

    def get(self, path: str, auth: bool = True) -> str:
        """GET a page; auth=False for public pages (puzzle text, calendars without stars)."""
        resp = self._request("GET", BASE_URL + path, self.token if auth else "")
        if resp.status_code == 404:
            raise AocError(f"{path}: not found (puzzle not unlocked yet?)")
        if resp.status_code in (400, 401, 302, 303):
            raise AocError(f"{path}: session rejected, log in again at adventofcode.com")
        if resp.status_code != 200:
            raise AocError(f"{path}: HTTP {resp.status_code}")
        return resp.text

    def fetch_input(self, year: int, day: int) -> str:
        return self.get(f"/{year}/day/{day}/input")

    def submit(self, year: int, day: int, part: int, answer: str) -> SubmitResult:
        resp = self._request(
            "POST",
            f"{BASE_URL}/{year}/day/{day}/answer",
            self.token,
            data={"level": str(part), "answer": answer},
        )
        if resp.status_code != 200:
            raise AocError(f"Submission failed: HTTP {resp.status_code}")
        article = BeautifulSoup(resp.text, "html.parser").find("article")
        text = " ".join(article.get_text(" ").split()) if article else resp.text[:500]
        if "That's the right answer" in text:
            status = "correct"
        elif "That's not the right answer" in text:
            status = "wrong"
        elif "You gave an answer too recently" in text:
            status = "too_soon"
        elif "You don't seem to be solving the right level" in text:
            status = "already_done"
        else:
            status = "unknown"
        text = re.sub(r"\s*\[Return to Day \d+\]\s*$", "", text)
        return SubmitResult(status, text)

    def stars(self, year: int) -> dict[int, int]:
        """Stars per day for a year, read from the event calendar page."""
        return parse_calendar(self.get(f"/{year}"))


def parse_calendar(html: str) -> dict[int, int]:
    """Map day -> stars (0, 1 or 2) from an adventofcode.com/{year} calendar page."""
    soup = BeautifulSoup(html, "html.parser")
    result: dict[int, int] = {}
    for link in soup.select('a[class*="calendar-day"]'):
        classes = link.get("class") or []
        days = [
            int(c[len("calendar-day") :]) for c in classes if re.fullmatch(r"calendar-day\d+", c)
        ]
        if not days:
            continue
        label = (link.get("aria-label") or "").lower()
        if "calendar-verycomplete" in classes or "two stars" in label:
            stars = 2
        elif "calendar-complete" in classes or "one star" in label:
            stars = 1
        else:
            stars = 0
        result[days[0]] = stars
    return dict(sorted(result.items()))


def parse_total_stars(html: str) -> int | None:
    match = re.search(r'class="star-count">\s*(\d+)\*', html)
    return int(match.group(1)) if match else None
