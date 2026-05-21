from pathlib import Path
from runner import classify_expectation


def test_classify_expectation_reads_comment():
    md = "<!-- regression: good - clear differentiator -->\n---\n..."
    assert classify_expectation(md) == "good"

    md2 = "<!-- regression: bad - missing differentiator -->\n---\n..."
    assert classify_expectation(md2) == "bad"
