"""Command-line interface: `python -m neodailies [--only ...] [--force] [--list] [--classic-login]`."""

from __future__ import annotations

import argparse
import logging
from pathlib import Path

from neodailies import __version__
from neodailies.dailies import DAILIES, Daily
from neodailies.state import DayState, nst_now

log = logging.getLogger("neodailies")
DEFAULT_DATA_DIR = Path.cwd() / "NEO"


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="neodailies", description="Collect your Neopets dailies in one browser window.")
    p.add_argument("--only", nargs="+", metavar="WORD", help="only run dailies whose name contains these words")
    p.add_argument("--force", action="store_true", help="redo dailies already collected today")
    p.add_argument("--list", action="store_true", help="show every daily and whether it's done today")
    p.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR,
                   help="where progress and failure screenshots are kept (default: ./NEO)")
    p.add_argument("--classic-login", action="store_true",
                   help="use the old Neopets username/password login instead of NeoPass")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def select_dailies(only: list[str] | None, month: int) -> list[Daily]:
    return [d for d in DAILIES
            if d.enabled
            and (not only or d.matches(only))
            and (not d.months or month in d.months)]


def print_list(state: DayState) -> None:
    for d in DAILIES:
        flag = "off " if not d.enabled else ("done" if state.is_done(d.name) else "todo")
        print(f"  [{flag}] {d.name}")


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(message)s")

    state = DayState.load(args.data_dir / "neo_done.json")
    if args.list:
        print_list(state)
        return 0

    todo = select_dailies(args.only, nst_now().month)
    if not todo:
        log.error("No dailies match %s", args.only)
        return 1

    from neodailies.browser import Browser          # imported here so --list/--help work without Chrome
    from neodailies.runner import Status, run_all

    browser = Browser.launch(logs_dir=args.data_dir / "neo_logs")
    try:
        if not browser.wait_for_login(neopass=not args.classic_login):
            return 1
        log.info("Neopian date %s - %d dailies\n", state.date, len(todo))
        results = run_all(browser, todo, state, args.data_dir / "neo_logs", force=args.force)
        done = sum(r.status is Status.DONE for r in results)
        failed = sum(r.status is Status.FAIL for r in results)
        log.info("\n%d done, %d failed. Progress is kept in %s", done, failed, args.data_dir)
        input("\nPress Enter to close the browser... ")
        browser.close()
        return 0 if failed == 0 else 2
    except KeyboardInterrupt:
        log.info("\nStopped. The browser window stays open.")
        return 130
