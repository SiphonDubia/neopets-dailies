from neodailies.dailies import DAILIES, Daily


def test_names_are_unique():
    names = [d.name for d in DAILIES]
    assert len(names) == len(set(names))


def test_paths_are_site_relative():
    for d in DAILIES:
        assert d.path.startswith("/"), d.name


def test_alternatives_are_well_formed():
    for d in DAILIES:
        for step in d.steps:
            assert step, f"{d.name} has an empty step"
            for alt in step:
                assert alt.strip(), d.name
                if alt.startswith("url:"):
                    assert alt[4:].startswith("/"), d.name


def test_matches_is_case_insensitive():
    d = Daily("Giant Jelly", "/jelly/jelly.phtml")
    assert d.matches(["JELLY"]) and not d.matches(["omelette"])
