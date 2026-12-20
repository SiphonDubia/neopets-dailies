from neodailies.cli import build_parser, select_dailies


def test_advent_calendar_only_in_december():
    names_dec = {d.name for d in select_dailies(None, 12)}
    names_jun = {d.name for d in select_dailies(None, 6)}
    assert "Advent Calendar" in names_dec and "Advent Calendar" not in names_jun


def test_only_filters_and_disabled_are_skipped():
    picked = select_dailies(["jelly", "grave"], 6)
    assert [d.name for d in picked] == ["Giant Jelly"]       # Grave Danger is disabled


def test_parser_defaults():
    a = build_parser().parse_args([])
    assert not a.force and not a.list and a.only is None and a.data_dir.name == "NEO"


def test_neopass_is_the_default_login():
    assert not build_parser().parse_args([]).classic_login
    assert build_parser().parse_args(["--classic-login"]).classic_login
