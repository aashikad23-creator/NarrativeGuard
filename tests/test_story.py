from pathlib import Path
from app.story import Studio

BIBLE = (Path(__file__).parents[1] / "examples/bible.yaml").read_text()


def types(issues):
    return {i["type"] for i in issues}


def test_flags_conflicts():
    s = Studio(BIBLE)
    issues = s.commit("canon", "ELIAS: Hello.\nMARA: Whatever. It was sent from the harbor on a smartphone.")
    assert types(issues) == {"timeline", "voice", "knowledge", "world rule"}


def test_branches_are_isolated():
    s = Studio(BIBLE)
    s.fork("canon", "jon-dies")
    assert s.commit("jon-dies", "!dies Jon") == []
    assert types(s.commit("jon-dies", "JON: Morning.")) == {"timeline"}
    assert s.commit("canon", "JON: Morning.") == []


def test_learning_a_fact_allows_it():
    s = Studio(BIBLE)
    assert s.commit("canon", "!learns Mara sent_signal\nMARA: Jon sent the signal.") == []
