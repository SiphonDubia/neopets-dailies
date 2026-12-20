"""Remembers which dailies were collected during the current Neopian day."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

NST = ZoneInfo("America/Los_Angeles")  # Neopian Standard Time = US Pacific


def nst_now() -> datetime:
    return datetime.now(NST)


def nst_date(now: datetime | None = None) -> str:
    return (now or nst_now()).strftime("%Y-%m-%d")


@dataclass
class DayState:
    """`{"date": "2026-12-15", "done": {"Giant Jelly": "16:31"}}` - resets every NST day."""

    path: Path
    date: str = field(default_factory=nst_date)
    done: dict[str, str] = field(default_factory=dict)

    @classmethod
    def load(cls, path: Path, today: str | None = None) -> "DayState":
        today = today or nst_date()
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
            if raw.get("date") == today and isinstance(raw.get("done"), dict):
                return cls(path, today, dict(raw["done"]))
        except (OSError, ValueError):
            pass
        return cls(path, today, {})

    def is_done(self, name: str) -> bool:
        return name in self.done

    def mark_done(self, name: str, when: datetime | None = None) -> None:
        self.done[name] = (when or nst_now()).strftime("%H:%M")
        self.save()

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps({"date": self.date, "done": self.done}, indent=2), encoding="utf-8")
