"""Collecting a single daily, and running the whole list."""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from neodailies.browser import Browser, human_pause
from neodailies.dailies import Daily
from neodailies.state import DayState

log = logging.getLogger(__name__)

# Phrases that mean "you already did this today" (or "come back later").
ALREADY_DONE = (
    "already", "come back tomorrow", "come back later", "come back in", "only once", "you have been here",
    "try again tomorrow", "no more", "once per day", "once a day", "you can only", "please wait",
    "have to wait", "wait a while", "too soon", "not hungry", "fully healed", "tomorrow",
)
MAINTENANCE = ("site is undergoing maintenance", "down for maintenance")


class Status(str, Enum):
    DONE = "done"
    SKIP = "skip"
    FAIL = "fail"


@dataclass
class Result:
    daily: Daily
    status: Status
    note: str


def collect(browser: Browser, daily: Daily, logs_dir: Path) -> Result:
    """Opens one daily and clicks through its steps."""
    browser.open(daily.path)
    human_pause(2.5, 5)

    if "login" in browser.url.lower():
        return Result(daily, Status.FAIL, "got logged out")
    text = browser.page_text().lower()
    if any(p in text for p in MAINTENANCE):
        return Result(daily, Status.SKIP, "Neopets is under maintenance")
    if not daily.steps:
        return Result(daily, Status.DONE, "visited")

    for alternatives in daily.steps:
        el = browser.find(alternatives)

        if el is None:                                   # "url:" alternative: just open the link
            link = next((a[4:] for a in alternatives if a.startswith("url:")), None)
            if link:
                browser.open(link)
                human_pause(2.5, 5)
                continue
        if el is None and daily.any_submit:
            el = browser.find_submit()
        if el is None:
            if any(p in browser.page_text().lower() for p in ALREADY_DONE):
                return Result(daily, Status.DONE, "already done today")
            if daily.if_missing:
                return Result(daily, Status.SKIP, daily.if_missing)
            saved = browser.snapshot(logs_dir, daily.name)
            return Result(daily, Status.SKIP, f"nothing to click - probably done (page saved: {saved})")

        browser.click(el)
        human_pause(3.0, 6.0)

    if daily.wait:
        log.info("       waiting %ss for %s...", int(daily.wait), daily.name)
        time.sleep(daily.wait)
    return Result(daily, Status.DONE, browser.page_text()[:140])


def run_all(browser: Browser, dailies: list[Daily], state: DayState, logs_dir: Path, force: bool = False) -> list[Result]:
    """Runs every daily in order. One failure never stops the rest."""
    results: list[Result] = []
    for daily in dailies:
        if state.is_done(daily.name) and not force:
            results.append(Result(daily, Status.SKIP, "done earlier today"))
            continue
        try:
            result = collect(browser, daily, logs_dir)
        except Exception as exc:  # noqa: BLE001 - keep going whatever happens on one page
            result = Result(daily, Status.FAIL, (str(exc).splitlines() or ["error"])[0][:100])
        if result.status is Status.DONE:
            state.mark_done(daily.name)
        results.append(result)
        log.info("  %-4s %-30s %s", {"done": "OK", "skip": "--", "fail": "FAIL"}[result.status.value],
                 daily.name, result.note)
        human_pause()
    return results
