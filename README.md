# Student Result Portal

Allow students to view subject-wise marks, grades, and transcripts. Data is stored in `results.json` next to the code. Use it from the
command line or from the web app below. The project ships with a
small amount of realistic demo data so the interface is not empty
on first run.

## Web app

```bash
cd student-result-portal
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000 in your browser. Add students and subjects; record marks; look up any student by roll number to see their full transcript with GPA and academic standing; see the class ranking by GPA. Set the `PORT`
environment variable to run on a different port.

## Requirements

- Python 3.12+
- Flask (for the web app only; see `requirements.txt`)

## Command line

```bash
cd student-result-portal
python3 results.py --help
```

## Commands

### Students and subjects

```bash
python3 results.py student add --name "Arslan Nasir" --roll FA23-BSE-020 --program "BS Software Engineering" --semester 7
python3 results.py student list
python3 results.py subject add --code CSC337 --title "Advanced Web Technologies" --credits 3 --semester 7
python3 results.py subject list
```

### Marks

```bash
python3 results.py marks add --student 1 --subject 1 --obtained 88 --total 100
python3 results.py marks list
python3 results.py marks delete --id 1
```

### Transcripts and ranking

```bash
python3 results.py transcript --student 1
python3 results.py transcript --roll FA23-BSE-020
python3 results.py ranking
```

## Tests

```bash
pip install pytest
python3 -m pytest tests/ -q
```

## Data

Data is saved in `results.json` in this folder: students, subjects and marks. Grades: A 85+, A- 80+, B+ 75+, B 70+, B- 65+, C+ 60+, C 55+, C- 50+, D 40+, F below 40. Standing: Dean's List (GPA 3.5+), Good Standing (3.0+), Satisfactory (2.0+), Academic Probation (below 2.0).
