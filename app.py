#!/usr/bin/env python3
"""Student Result Portal — web UI (Flask).

Reuses the logic in results.py; this file only adds HTTP routes and
pages. Run it with:

    pip install -r requirements.txt
    python app.py

Then open http://127.0.0.1:5000 in your browser.
Set the PORT environment variable to use a different port.
The command-line app still works: python3 results.py --help
"""

import os
import sys

from flask import Flask, flash, redirect, render_template, request, url_for

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import results

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-key")

APP_NAME = "Student Result Portal"
APP_TAGLINE = "Subject-wise marks, grades and transcripts"


@app.context_processor
def inject_globals():
    return {"app_name": APP_NAME, "app_tagline": APP_TAGLINE}


@app.route("/")
def index():
    return render_template("index.html", stats=results.stats(),
                           students=results.list_students(),
                           subjects=results.list_subjects(),
                           ranking=results.class_ranking())


@app.route("/student/add", methods=["POST"])
def add_student():
    try:
        student = results.add_student(
            request.form.get("name", ""), request.form.get("roll", ""),
            request.form.get("program", ""),
            int(request.form.get("semester", 1) or 1))
        flash(f"Added student [{student['id']}] {student['name']}.",
              "success")
    except (results.ResultError, ValueError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("index"))


@app.route("/subject/add", methods=["POST"])
def add_subject():
    try:
        subject = results.add_subject(
            request.form.get("code", ""), request.form.get("title", ""),
            int(request.form.get("credits", 3) or 3),
            int(request.form.get("semester", 1) or 1))
        flash(f"Added subject [{subject['id']}] {subject['code']}.",
              "success")
    except (results.ResultError, ValueError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("index"))


@app.route("/marks/add", methods=["POST"])
def add_marks():
    try:
        mark = results.add_marks(
            int(request.form.get("student_id", 0) or 0),
            int(request.form.get("subject_id", 0) or 0),
            float(request.form.get("obtained", "") or 0),
            float(request.form.get("total", 100) or 100))
        pct = results.percentage(mark["obtained"], mark["total"])
        grade, _ = results.grade_for_percentage(pct)
        flash(f"Recorded {mark['obtained']}/{mark['total']} "
              f"({pct}%, grade {grade}).", "success")
    except (results.ResultError, ValueError) as exc:
        flash(str(exc), "error")
    return redirect(url_for("index"))


@app.route("/marks/<int:mark_id>/delete", methods=["POST"])
def delete_marks(mark_id):
    try:
        results.delete_marks(mark_id)
        flash(f"Deleted marks record [{mark_id}].", "success")
    except results.ResultError as exc:
        flash(str(exc), "error")
    return redirect(url_for("index"))


@app.route("/transcript/<int:student_id>")
def transcript(student_id):
    try:
        t = results.transcript(student_id)
    except results.ResultError as exc:
        flash(str(exc), "error")
        return redirect(url_for("index"))
    return render_template("transcript.html", t=t)


@app.route("/transcript", methods=["POST"])
def transcript_by_roll():
    roll = request.form.get("roll", "").strip()
    student = results.find_by_roll(roll)
    if student is None:
        flash(f"No student with roll {roll!r}.", "error")
        return redirect(url_for("index"))
    return redirect(url_for("transcript", student_id=student["id"]))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="127.0.0.1", port=port)
