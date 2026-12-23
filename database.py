"""
database.py
-----------
SQLite database module for the Student Mark Grading System.
Stores and manages student records in a local file named 'students.db'.

Concepts used:
- SQLite3 database operations (CREATE, INSERT, SELECT, DELETE)
- Parameterized queries (safe against SQL injection)
- Exception Handling (try / except sqlite3.Error)
- Lists and Dictionaries
- Functions
"""

import os
import sqlite3

# Save the database file inside the same folder as this Python script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "students.db")


def get_connection(db_path=None):
    """Create and return a connection to the SQLite database."""
    target_path = db_path if db_path is not None else DB_PATH
    conn = sqlite3.connect(target_path)
    # Return rows like dictionaries so columns can be accessed by name
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path=None):
    """Create the 'students' table if it does not already exist."""
    conn = get_connection(db_path)
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                roll_no       TEXT PRIMARY KEY COLLATE NOCASE,
                name          TEXT NOT NULL,
                student_class TEXT NOT NULL,
                english       REAL NOT NULL,
                mathematics   REAL NOT NULL,
                science       REAL NOT NULL,
                computer      REAL NOT NULL,
                hindi         REAL NOT NULL,
                total         REAL NOT NULL,
                percentage    REAL NOT NULL,
                grade         TEXT NOT NULL,
                status        TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def _row_to_dict(row):
    """Convert an sqlite3.Row object into a plain Python dictionary."""
    if row is None:
        return None
    return {
        "roll_no": row["roll_no"],
        "name": row["name"],
        "student_class": row["student_class"],
        "english": row["english"],
        "mathematics": row["mathematics"],
        "science": row["science"],
        "computer": row["computer"],
        "hindi": row["hindi"],
        "total": row["total"],
        "percentage": row["percentage"],
        "grade": row["grade"],
        "status": row["status"],
    }


def add_student(student_record, db_path=None):
    """
    Insert a new student record into the database.
    Returns (success, message).
    """
    conn = get_connection(db_path)
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO students (
                roll_no, name, student_class,
                english, mathematics, science, computer, hindi,
                total, percentage, grade, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                student_record["roll_no"],
                student_record["name"],
                student_record["student_class"],
                student_record["english"],
                student_record["mathematics"],
                student_record["science"],
                student_record["computer"],
                student_record["hindi"],
                student_record["total"],
                student_record["percentage"],
                student_record["grade"],
                student_record["status"],
            ),
        )
        conn.commit()
        return True, "Student record saved successfully!"
    except sqlite3.IntegrityError:
        return (
            False,
            f"Roll Number '{student_record['roll_no']}' already exists! Please use a unique Roll Number.",
        )
    except sqlite3.Error as error:
        return False, f"Database error occurred: {error}"
    finally:
        conn.close()


def get_student_by_roll(roll_no, db_path=None):
    """Search and return a single student dictionary by roll number (or None)."""
    clean_roll = roll_no.strip()
    if not clean_roll:
        return None

    conn = get_connection(db_path)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM students WHERE roll_no = ? COLLATE NOCASE",
            (clean_roll,),
        )
        row = cursor.fetchone()
        return _row_to_dict(row)
    finally:
        conn.close()


def get_all_students(db_path=None):
    """Fetch and return a list of all student dictionaries."""
    conn = get_connection(db_path)
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students ORDER BY roll_no ASC")
        rows = cursor.fetchall()
        # Convert each database row to a dictionary using a loop
        students = []
        for row in rows:
            students.append(_row_to_dict(row))
        return students
    finally:
        conn.close()


def delete_student(roll_no, db_path=None):
    """
    Delete a student record by roll number.
    Returns (success, message).
    """
    clean_roll = roll_no.strip()
    if not clean_roll:
        return False, "Please provide a valid Roll Number to delete."

    conn = get_connection(db_path)
    try:
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM students WHERE roll_no = ? COLLATE NOCASE",
            (clean_roll,),
        )
        conn.commit()
        if cursor.rowcount > 0:
            return True, f"Student with Roll Number '{clean_roll}' deleted successfully."
        return False, f"No student found with Roll Number '{clean_roll}'."
    except sqlite3.Error as error:
        return False, f"Database error occurred: {error}"
    finally:
        conn.close()


def get_dashboard_stats(db_path=None):
    """
    Calculate and return summary statistics for the Home Dashboard:
    - total_students
    - average_marks (out of 500)
    - average_percentage
    - passed_count
    - failed_count
    """
    conn = get_connection(db_path)
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                COUNT(*) AS total_students,
                AVG(total) AS average_marks,
                AVG(percentage) AS average_percentage,
                SUM(CASE WHEN status = 'Pass' THEN 1 ELSE 0 END) AS passed_count,
                SUM(CASE WHEN status = 'Fail' THEN 1 ELSE 0 END) AS failed_count
            FROM students
            """
        )
        row = cursor.fetchone()
        return {
            "total_students": row["total_students"] or 0,
            "average_marks": round(row["average_marks"], 2) if row["average_marks"] is not None else 0.0,
            "average_percentage": round(row["average_percentage"], 2) if row["average_percentage"] is not None else 0.0,
            "passed_count": row["passed_count"] or 0,
            "failed_count": row["failed_count"] or 0,
        }
    finally:
        conn.close()
