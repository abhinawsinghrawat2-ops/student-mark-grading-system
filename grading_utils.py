"""
grading_utils.py
----------------
Helper functions for validating student input and calculating results
for the Student Mark Grading System (NIELIT O Level Python Project).

Concepts used:
- Variables and Data Types
- Lists and Dictionaries
- Loops
- If-Else Statements
- Functions
- Exception Handling
"""

# List of the 5 subjects used across the application
SUBJECTS = ["English", "Mathematics", "Science", "Computer", "Hindi"]

# Maximum marks per subject and total maximum marks
MAX_MARKS_PER_SUBJECT = 100
TOTAL_MAX_MARKS = MAX_MARKS_PER_SUBJECT * len(SUBJECTS)

# Grade scale stored as a list of dictionaries for easy display and reference
GRADE_SCALE = [
    {"range": "90% - 100%", "grade": "A+", "remark": "Outstanding"},
    {"range": "80% - 89%",  "grade": "A",  "remark": "Excellent"},
    {"range": "70% - 79%",  "grade": "B",  "remark": "Very Good"},
    {"range": "60% - 69%",  "grade": "C",  "remark": "Good"},
    {"range": "50% - 59%",  "grade": "D",  "remark": "Average"},
    {"range": "33% - 49%",  "grade": "E",  "remark": "Pass"},
    {"range": "Below 33%",  "grade": "Fail", "remark": "Needs Improvement"},
]


def format_number(value):
    """Return an integer string when whole (e.g., 85.0 -> '85'), else 2 decimals."""
    number = float(value)
    if number.is_integer():
        return str(int(number))
    return f"{number:.2f}"


def calculate_grade(percentage):
    """
    Assign a grade based on percentage using if-elif-else statements.

    Grading rules:
    - 90 to 100% : A+
    - 80 to 89%  : A   (includes values like 89.5%)
    - 70 to 79%  : B
    - 60 to 69%  : C
    - 50 to 59%  : D
    - 33 to 49%  : E
    - Below 33%  : Fail
    """
    if percentage >= 90:
        return "A+"
    elif percentage >= 80:
        return "A"
    elif percentage >= 70:
        return "B"
    elif percentage >= 60:
        return "C"
    elif percentage >= 50:
        return "D"
    elif percentage >= 33:
        return "E"
    else:
        return "Fail"


def calculate_result(marks_dict):
    """
    Calculate total marks, percentage, grade, and Pass/Fail status
    from a dictionary of subject marks.

    Example input:
        {"English": 85, "Mathematics": 90, "Science": 78, "Computer": 92, "Hindi": 80}
    """
    total = 0.0

    # Loop through all subjects to add their marks
    for subject in SUBJECTS:
        total += float(marks_dict[subject])

    percentage = round((total / TOTAL_MAX_MARKS) * 100, 2)
    grade = calculate_grade(percentage)

    # Determine Pass or Fail status
    if percentage >= 33:
        status = "Pass"
    else:
        status = "Fail"

    return {
        "total": round(total, 2),
        "percentage": percentage,
        "grade": grade,
        "status": status,
    }


def validate_student_details(name, roll_no, student_class):
    """
    Validate Name, Roll Number, and Class fields.
    Returns (is_valid, error_message, cleaned_values_dict).
    """
    clean_name = name.strip()
    clean_roll = roll_no.strip()
    clean_class = student_class.strip()

    if not clean_name:
        return False, "Please enter the Student Name.", None

    if not clean_roll:
        return False, "Please enter the Roll Number.", None

    if not clean_class:
        return False, "Please enter the Class.", None

    # Allow letters, spaces, dots, apostrophes, and hyphens in student names
    if not any(ch.isalpha() for ch in clean_name):
        return False, "Student Name must contain letters.", None

    cleaned = {
        "name": clean_name,
        "roll_no": clean_roll,
        "student_class": clean_class,
    }
    return True, "", cleaned


def validate_marks(raw_marks_dict):
    """
    Validate marks for all 5 subjects.
    Ensures no field is empty, every value is a valid number,
    and every mark is between 0 and 100 (inclusive).

    Returns (is_valid, error_message, parsed_marks_dict).
    """
    parsed_marks = {}

    for subject in SUBJECTS:
        raw_value = str(raw_marks_dict.get(subject, "")).strip()

        if raw_value == "":
            return False, f"Please enter marks for {subject}.", None

        # Use exception handling to catch non-numeric inputs
        try:
            score = float(raw_value)
        except ValueError:
            return False, f"Marks for {subject} must be a valid number.", None

        if score < 0 or score > MAX_MARKS_PER_SUBJECT:
            return (
                False,
                f"Marks for {subject} must be between 0 and {MAX_MARKS_PER_SUBJECT}.",
                None,
            )

        parsed_marks[subject] = round(score, 2)

    return True, "", parsed_marks
