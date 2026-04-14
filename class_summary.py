import csv
import os


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STUDENTS_FILE = os.path.join(BASE_DIR, "students.csv")
ATTENDANCE_FILE = os.path.join(BASE_DIR, "attendance.csv")


def get_class_wise_summary():
    if not os.path.exists(STUDENTS_FILE):
        return "No students found."

    with open(STUDENTS_FILE, "r", newline="", encoding="utf-8") as file:
        students = list(csv.DictReader(file))

    attendance_rows = []
    if os.path.exists(ATTENDANCE_FILE):
        with open(ATTENDANCE_FILE, "r", newline="", encoding="utf-8") as file:
            attendance_rows = list(csv.DictReader(file))

    class_totals = {}
    class_present = {}
    class_late = {}

    for student in students:
        class_name = student["class_name"]
        class_totals[class_name] = class_totals.get(class_name, 0) + 1

    for row in attendance_rows:
        class_name = row["class_name"]
        class_present[class_name] = class_present.get(class_name, 0) + 1
        if row["status"] == "Late":
            class_late[class_name] = class_late.get(class_name, 0) + 1

    lines = ["Class-wise Attendance Summary"]
    for class_name in sorted(class_totals):
        total = class_totals.get(class_name, 0)
        present = class_present.get(class_name, 0)
        late = class_late.get(class_name, 0)
        absent = total - present
        lines.append(
            f"{class_name} | Total: {total} | Present: {present} | Late: {late} | Absent: {absent}"
        )

    return "\n".join(lines)
