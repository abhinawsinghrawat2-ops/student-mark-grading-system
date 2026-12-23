# Student Mark Grading System

A simple, beginner-friendly desktop application built with **Python 3**, **Tkinter**, and **SQLite** for the **NIELIT O Level Python Programming** practical project.

## Features

1. **Home Dashboard**
   - Displays **Total Students**, **Average Marks (out of 500)**, **Average Percentage**, and **Passed / Failed** counts.
   - Includes Quick Action buttons and a **Grading Scale Reference** table.
2. **Add Student Details**
   - Accepts **Student Name**, **Roll Number**, **Class**, and marks for 5 subjects:
     - English, Mathematics, Science, Computer, Hindi
   - Validates empty fields, non-numeric values, marks range (`0`–`100`), and duplicate roll numbers.
3. **Calculate Results**
   - Automatically calculates **Total Marks**, **Percentage**, **Grade**, and **Pass / Fail** status.
   - Includes a **Calculate Result** button to preview results before saving.
4. **Result Display**
   - Shows student details, subject-wise marks, total marks, percentage, grade, and color-coded Pass/Fail status.
   - Opens automatically after saving a student, during search, and when double-clicking any row in the table.
5. **Search Student**
   - Search any student by **Roll Number** (case-insensitive).
6. **View All Students**
   - Displays all saved student records in a clean table (`ttk.Treeview`) with scrollbars.
7. **Delete Student**
   - Delete a student from either the **Search Student** page or the **View All Students** table with confirmation.

## Grading Scale

| Percentage | Grade | Status |
|---|---|---|
| 90% – 100% | A+ | Pass |
| 80% – 89% | A | Pass |
| 70% – 79% | B | Pass |
| 60% – 69% | C | Pass |
| 50% – 59% | D | Pass |
| 33% – 49% | E | Pass |
| Below 33% | Fail | Fail |

> **Note:** Decimal percentages such as `89.5%` are handled cleanly using `>=` conditions (e.g., `89.5%` receives grade `A`).

## Project Structure

```text
python project/
├── main.py            # Main Tkinter GUI application
├── database.py        # SQLite database functions (CRUD & dashboard stats)
├── grading_utils.py   # Input validation, grade & result calculation functions
├── students.db        # Created automatically when the app runs
└── README.md          # Project documentation and run instructions
```

## Requirements

- **Python 3.8 or higher** (tested with Python 3.11.6 on Windows)
- **No external packages required!** Both `tkinter` and `sqlite3` are built into the standard Python installer on Windows.

## How to Run on Windows

1. Open **Command Prompt** or **PowerShell** inside the project folder (`python project`).
2. Run:
   ```bash
   python main.py
   ```
3. The application window will open, and `students.db` will be created automatically inside the same folder.

## Python Concepts Used (NIELIT O Level)

- **Variables & Data Types**: `str`, `int`, `float`, `bool`
- **Input & Output**: Tkinter `Entry`, `Label`, `messagebox`, `Treeview`
- **If-Elif-Else Statements**: Grade assignment, Pass/Fail check, validation
- **Loops (`for`)**: Creating form inputs, iterating subjects, populating table rows
- **Functions**: Modular code across `grading_utils.py`, `database.py`, and `main.py`
- **Lists & Dictionaries**: `SUBJECTS`, `GRADE_SCALE`, `marks_dict`, `student_record`
- **Exception Handling**: `try / except ValueError`, `sqlite3.IntegrityError`, `sqlite3.Error`
- **Database Handling**: `sqlite3` with parameterized SQL queries (`?`)
- **GUI Programming**: `tkinter` and `ttk` widgets with a clean blue-and-white theme

## Quick Viva Explanation Points

- **Why SQLite?** It is lightweight, requires no separate server installation, and stores all records safely in a single local file (`students.db`).
- **How are duplicate roll numbers prevented?** `roll_no` is defined as `PRIMARY KEY COLLATE NOCASE` in SQLite, and the app also checks before inserting and catches `sqlite3.IntegrityError`.
- **Why use `?` placeholders in SQL queries?** Parameterized queries prevent SQL injection and safely handle special characters in student names.
- **How are marks validated?** `validate_marks()` checks that fields are not empty, converts input using `float()` inside `try/except ValueError`, and verifies `0 <= score <= 100`.
