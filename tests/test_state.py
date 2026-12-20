import json
from datetime import datetime, timezone

from neodailies.state import NST, DayState, nst_date


def test_resets_on_a_new_neopian_day(tmp_path):
    f = tmp_path / "neo_done.json"
    f.write_text(json.dumps({"date": "2000-01-01", "done": {"Giant Jelly": "08:00"}}))
    s = DayState.load(f, today="2000-01-02")
    assert s.done == {}


def test_keeps_progress_within_the_same_day(tmp_path):
    f = tmp_path / "neo_done.json"
    s = DayState.load(f, today="2000-01-01")
    s.mark_done("Giant Jelly", datetime(2000, 1, 1, 9, 30, tzinfo=NST))
    again = DayState.load(f, today="2000-01-01")
    assert again.is_done("Giant Jelly") and again.done["Giant Jelly"] == "09:30"


def test_survives_a_corrupt_file(tmp_path):
    f = tmp_path / "neo_done.json"
    f.write_text("{not json")
    assert DayState.load(f).done == {}


def test_nst_date_uses_pacific_time():
    utc_morning = datetime(2026, 12, 15, 5, 0, tzinfo=timezone.utc)   # 9 PM the day before in NST
    assert nst_date(utc_morning.astimezone(NST)) == "2026-12-14"
