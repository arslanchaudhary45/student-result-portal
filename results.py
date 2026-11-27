#!/usr/bin/env python3
"""Student Result Portal — subject-wise marks, grades and transcripts.

Service layer: pure functions owning the data and rules. The CLI and
the Flask app (``app.py``) both call these functions.

Grade scale: A 4.0 (85+), A- 3.7 (80+), B+ 3.3 (75+), B 3.0 (70+),
B- 2.7 (65+), C+ 2.3 (60+), C 2.0 (55+), C- 1.7 (50+), D 1.0 (40+),
F 0.0 (below 40). Data lives in ``results.json``. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "results.json")

GRADE_SCALE = ((85, "A", 4.0), (80, "A-", 3.7), (75, "B+", 3.3),
               (70, "B", 3.0), (65, "B-", 2.7), (60, "C+", 2.3),
               (55, "C", 2.0), (50, "C-", 1.7), (40, "D", 1.0),
               (0, "F", 0.0))


class ResultError(ValueError):
    """Raised on invalid input or a missing record."""


def demo_data() -> dict:
    """Small realistic demo dataset (clearly marked demo data)."""
    return {
        "students": [
            {"id": 1, "name": "Arslan Nasir", "roll": "FA23-BSE-020",
             "program": "BS Software Engineering", "semester": 7},
            {"id": 2, "name": "Ayesha Khan", "roll": "FA23-BSE-021",
             "program": "BS Software Engineering", "semester": 7},
            {"id": 3, "name": "Bilal Ahmed", "roll": "FA23-BSE-022",
             "program": "BS Software Engineering", "semester": 7},
        ],
        "subjects": [
            {"id": 1, "code": "CSC337", "title": "Advanced Web Technologies",
             "credits": 3, "semester": 7},
            {"id": 2, "code": "CSC334", "title": "Parallel & Distributed Computing",
             "credits": 3, "semester": 7},
            {"id": 3, "code": "CSC335", "title": "Operating Systems",
             "credits": 3, "semester": 7},
            {"id": 4, "code": "HUM121", "title": "Communication Skills",
             "credits": 2, "semester": 7},
        ],
        "marks": [
            {"id": 1, "student_id": 1, "subject_id": 1,
             "obtained": 88, "total": 100},
            {"id": 2, "student_id": 1, "subject_id": 2,
             "obtained": 76, "total": 100},
            {"id": 3, "student_id": 1, "subject_id": 3,
             "obtained": 82, "total": 100},
            {"id": 4, "student_id": 1, "subject_id": 4,
             "obtained": 91, "total": 100},
            {"id": 5, "student_id": 2, "subject_id": 1,
             "obtained": 72, "total": 100},
            {"id": 6, "student_id": 2, "subject_id": 2,
             "obtained": 68, "total": 100},
            {"id": 7, "student_id": 3, "subject_id": 1,
             "obtained": 45, "total": 100},
        ],
    }


def empty_data() -> dict:
    """Return an empty store."""
    return {"students": [], "subjects": [], "marks": []}


def load_data() -> dict:
    """Load the store, seeding demo data on first run."""
    if not os.path.exists(DATA_FILE):
        data = demo_data()
        save_data(data)
        return data
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            print(f"Warning: {DATA_FILE} is corrupted; starting fresh.",
                  file=sys.stderr)
            return empty_data()
    for key in empty_data():
        data.setdefault(key, [])
    return data


def save_data(data: dict) -> None:
    """Persist the store as indented JSON."""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def _next_id(items: list[dict]) -> int:
    return max((i["id"] for i in items), default=0) + 1


def _find(items: list[dict], item_id: int) -> dict | None:
    return next((i for i in items if i["id"] == item_id), None)


def _require(items: list[dict], item_id: int, what: str) -> dict:
    item = _find(items, item_id)
    if item is None:
        raise ResultError(f"No {what} with id {item_id}.")
    return item


def grade_for_percentage(percentage: float) -> tuple[str, float]:
    """Return ``(letter grade, grade points)`` for a percentage."""
    for boundary, grade, points in GRADE_SCALE:
        if percentage >= boundary:
            return grade, points
    return "F", 0.0


def percentage(obtained: float, total: float) -> float:
    """Return the percentage for obtained/total marks."""
    if total <= 0:
        raise ResultError("Total marks must be greater than 0.")
    if obtained < 0 or obtained > total:
        raise ResultError(
            f"Obtained marks {obtained} must be between 0 and {total}.")
    return round(100 * obtained / total, 1)


# ---------------------------------------------------------------------------
# Students & subjects
# ---------------------------------------------------------------------------

def add_student(name: str, roll: str, program: str,
                semester: int) -> dict:
    """Add a student and return them."""
    name, roll = (name or "").strip(), (roll or "").strip()
    program = (program or "").strip()
    if not name or not roll or not program:
        raise ResultError("Name, roll number and program are required.")
    if semester < 1 or semester > 12:
        raise ResultError("Semester must be between 1 and 12.")
    data = load_data()
    if any(s["roll"].lower() == roll.lower() for s in data["students"]):
        raise ResultError(f"Roll number {roll!r} already exists.")
    student = {"id": _next_id(data["students"]), "name": name, "roll": roll,
               "program": program, "semester": semester}
    data["students"].append(student)
    save_data(data)
    return student


def add_subject(code: str, title: str, credits: int,
                semester: int) -> dict:
    """Add a subject and return it."""
    code, title = (code or "").strip(), (title or "").strip()
    if not code or not title:
        raise ResultError("Subject code and title are required.")
    if credits < 1 or credits > 6:
        raise ResultError("Credits must be between 1 and 6.")
    if semester < 1 or semester > 12:
        raise ResultError("Semester must be between 1 and 12.")
    data = load_data()
    if any(s["code"].lower() == code.lower() for s in data["subjects"]):
        raise ResultError(f"Subject code {code!r} already exists.")
    subject = {"id": _next_id(data["subjects"]), "code": code.upper(),
               "title": title, "credits": credits, "semester": semester}
    data["subjects"].append(subject)
    save_data(data)
    return subject


def list_students() -> list[dict]:
    """Return all students."""
    return load_data()["students"]


def list_subjects() -> list[dict]:
    """Return all subjects."""
    return load_data()["subjects"]


# ---------------------------------------------------------------------------
# Marks & transcripts
# ---------------------------------------------------------------------------

def add_marks(student_id: int, subject_id: int, obtained: float,
              total: float = 100) -> dict:
    """Record (or update) marks for a student in a subject."""
    data = load_data()
    _require(data["students"], student_id, "student")
    _require(data["subjects"], subject_id, "subject")
    percentage(obtained, total)  # validates the range
    existing = next((m for m in data["marks"]
                     if m["student_id"] == student_id
                     and m["subject_id"] == subject_id), None)
    if existing is not None:
        existing["obtained"] = obtained
        existing["total"] = total
        save_data(data)
        return existing
    mark = {"id": _next_id(data["marks"]), "student_id": student_id,
            "subject_id": subject_id, "obtained": obtained, "total": total}
    data["marks"].append(mark)
    save_data(data)
    return mark


def delete_marks(mark_id: int) -> dict:
    """Delete a marks record."""
    data = load_data()
    mark = _require(data["marks"], mark_id, "marks record")
    data["marks"].remove(mark)
    save_data(data)
    return mark


def transcript(student_id: int) -> dict:
    """Return a student's full transcript with GPA and standing."""
    data = load_data()
    student = _require(data["students"], student_id, "student")
    rows, points, credits = [], 0.0, 0
    for mark in data["marks"]:
        if mark["student_id"] != student_id:
            continue
        subject = _find(data["subjects"], mark["subject_id"])
        if subject is None:
            continue
        pct = percentage(mark["obtained"], mark["total"])
        grade, gp = grade_for_percentage(pct)
        rows.append({"subject": subject, "obtained": mark["obtained"],
                     "total": mark["total"], "percentage": pct,
                     "grade": grade, "points": gp, "mark_id": mark["id"]})
        points += gp * subject["credits"]
        credits += subject["credits"]
    gpa = round(points / credits, 2) if credits else None
    if gpa is None:
        standing = "No marks recorded yet"
    elif gpa >= 3.5:
        standing = "Dean's List"
    elif gpa >= 3.0:
        standing = "Good Standing"
    elif gpa >= 2.0:
        standing = "Satisfactory"
    else:
        standing = "Academic Probation"
    failed = [r for r in rows if r["grade"] == "F"]
    return {"student": student, "rows": rows, "gpa": gpa,
            "credits": credits, "standing": standing,
            "failed": len(failed)}


def find_by_roll(roll: str) -> dict | None:
    """Find a student by roll number (case-insensitive)."""
    roll = (roll or "").strip().lower()
    return next((s for s in load_data()["students"]
                 if s["roll"].lower() == roll), None)


def class_ranking() -> list[dict]:
    """Return all students with marks, ranked by GPA (highest first)."""
    data = load_data()
    rows = []
    for student in data["students"]:
        t = transcript(student["id"])
        if t["gpa"] is not None:
            rows.append({"student": student, "gpa": t["gpa"],
                         "credits": t["credits"]})
    rows.sort(key=lambda r: -r["gpa"])
    return rows


def stats() -> dict[str, int]:
    """Return headline counts."""
    data = load_data()
    return {"students": len(data["students"]),
            "subjects": len(data["subjects"]),
            "marks": len(data["marks"])}


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def cmd_student(args) -> int:
    try:
        if args.action == "add":
            s = add_student(args.name, args.roll, args.program,
                            args.semester)
            print(f"Added student [{s['id']}] {s['name']} ({s['roll']}).")
        else:
            students = list_students()
            if not students:
                print("No students yet.")
            for s in students:
                print(f"[{s['id']}] {s['name']} ({s['roll']}) — "
                      f"{s['program']}, semester {s['semester']}")
    except ResultError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


def cmd_subject(args) -> int:
    try:
        if args.action == "add":
            s = add_subject(args.code, args.title, args.credits,
                            args.semester)
            print(f"Added subject [{s['id']}] {s['code']} — {s['title']}.")
        else:
            subjects = list_subjects()
            if not subjects:
                print("No subjects yet.")
            for s in subjects:
                print(f"[{s['id']}] {s['code']} {s['title']} "
                      f"({s['credits']} cr, semester {s['semester']})")
    except ResultError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


def cmd_marks(args) -> int:
    try:
        if args.action == "add":
            m = add_marks(args.student, args.subject, args.obtained,
                          args.total)
            pct = percentage(m["obtained"], m["total"])
            grade, _ = grade_for_percentage(pct)
            print(f"Recorded {m['obtained']}/{m['total']} ({pct}%, "
                  f"grade {grade}) for student {args.student}.")
        elif args.action == "delete":
            delete_marks(args.id)
            print(f"Deleted marks record [{args.id}].")
        else:
            data = load_data()
            if not data["marks"]:
                print("No marks recorded yet.")
            for m in data["marks"]:
                print(f"[{m['id']}] student {m['student_id']} — subject "
                      f"{m['subject_id']}: {m['obtained']}/{m['total']}")
    except ResultError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


def cmd_transcript(args) -> int:
    try:
        student = None
        if args.roll:
            student = find_by_roll(args.roll)
            if student is None:
                print(f"Error: no student with roll {args.roll!r}.",
                      file=sys.stderr)
                return 1
        t = transcript(args.student or student["id"])
        s = t["student"]
        print(f"Transcript — {s['name']} ({s['roll']})")
        print(f"{s['program']}, semester {s['semester']}")
        if not t["rows"]:
            print("No marks recorded yet.")
            return 0
        for row in t["rows"]:
            sub = row["subject"]
            print(f"  {sub['code']} {sub['title']}: "
                  f"{row['obtained']}/{row['total']} ({row['percentage']}%) "
                  f"— {row['grade']} ({row['points']})")
        print(f"GPA: {t['gpa']} ({t['credits']} credits) — {t['standing']}")
    except ResultError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


def cmd_ranking(args) -> int:
    rows = class_ranking()
    if not rows:
        print("No students with marks yet.")
        return 0
    for i, row in enumerate(rows, 1):
        s = row["student"]
        print(f"{i}. {s['name']} ({s['roll']}): GPA {row['gpa']}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="results.py",
        description="Student Result Portal — subject-wise marks, grades "
                    "and transcripts.")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("student", help="Add or list students.")
    p.add_argument("action", choices=("add", "list"))
    p.add_argument("--name"); p.add_argument("--roll")
    p.add_argument("--program"); p.add_argument("--semester", type=int, default=1)
    p.set_defaults(func=cmd_student)

    p = sub.add_parser("subject", help="Add or list subjects.")
    p.add_argument("action", choices=("add", "list"))
    p.add_argument("--code"); p.add_argument("--title")
    p.add_argument("--credits", type=int, default=3)
    p.add_argument("--semester", type=int, default=1)
    p.set_defaults(func=cmd_subject)

    p = sub.add_parser("marks", help="Record, list or delete marks.")
    p.add_argument("action", choices=("add", "list", "delete"))
    p.add_argument("--student", type=int); p.add_argument("--subject", type=int)
    p.add_argument("--obtained", type=float); p.add_argument("--total",
                                                            type=float, default=100)
    p.add_argument("--id", type=int)
    p.set_defaults(func=cmd_marks)

    p = sub.add_parser("transcript", help="Show a student's transcript.")
    p.add_argument("--student", type=int)
    p.add_argument("--roll", help="Look up by roll number instead.")
    p.set_defaults(func=cmd_transcript)

    p = sub.add_parser("ranking", help="Rank students by GPA.")
    p.set_defaults(func=cmd_ranking)
    return parser


def main(argv: list[str] | None = None) -> int:
    """Entry point for the command-line app."""
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
