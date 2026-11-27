"""Tests for results.py core logic."""

import pytest

import results
from results import (
    ResultError, add_marks, add_student, add_subject, class_ranking,
    grade_for_percentage, percentage, transcript,
)


@pytest.fixture(autouse=True)
def _tmp_data(tmp_path, monkeypatch):
    monkeypatch.setattr(results, "DATA_FILE", str(tmp_path / "results.json"))
    monkeypatch.setattr(results, "demo_data", results.empty_data)


def _setup():
    s = add_student("Arslan", "FA23-BSE-020", "BSSE", 7)
    sub = add_subject("CSC337", "Web Tech", 3, 7)
    return s, sub


def test_grade_scale():
    assert grade_for_percentage(90) == ("A", 4.0)
    assert grade_for_percentage(82) == ("A-", 3.7)
    assert grade_for_percentage(30) == ("F", 0.0)


def test_percentage_validates():
    assert percentage(88, 100) == 88.0
    with pytest.raises(ResultError):
        percentage(120, 100)
    with pytest.raises(ResultError):
        percentage(50, 0)


def test_transcript_gpa_and_standing():
    s, sub = _setup()
    add_marks(s["id"], sub["id"], 88, 100)
    t = transcript(s["id"])
    assert t["gpa"] == 4.0
    assert t["standing"] == "Dean's List"
    assert t["rows"][0]["grade"] == "A"


def test_marks_update_instead_of_duplicating():
    s, sub = _setup()
    add_marks(s["id"], sub["id"], 50, 100)
    add_marks(s["id"], sub["id"], 90, 100)
    t = transcript(s["id"])
    assert len(t["rows"]) == 1
    assert t["rows"][0]["percentage"] == 90.0


def test_ranking_orders_by_gpa():
    s1, sub = _setup()
    s2 = add_student("Ayesha", "FA23-BSE-021", "BSSE", 7)
    add_marks(s1["id"], sub["id"], 60, 100)
    add_marks(s2["id"], sub["id"], 95, 100)
    ranking = class_ranking()
    assert ranking[0]["student"]["id"] == s2["id"]


def test_duplicate_roll_rejected():
    _setup()
    with pytest.raises(ResultError):
        add_student("Someone", "FA23-BSE-020", "BSSE", 7)
