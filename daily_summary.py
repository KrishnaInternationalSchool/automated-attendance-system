import csv
import os
from datetime import datetime


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STUDENTS_FILE = os.path.join(BASE_DIR, "students.csv")
ATTENDANCE_FILE = os.path.join(BASE_DIR, "attendance.csv")


def load_students():
    if not os.path.exists(STUDENTS_FILE):
        return []

    with open(STUDENTS_FILE, "r", newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def load_today_attendance(current_date):
    if not os.path.exists(ATTENDANCE_FILE):
        return []

    with open(ATTENDANCE_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        return [row for row in reader if row["date"] == current_date]


def show_daily_summary():
    today = datetime.now().strftime("%Y-%m-%d")
    students = load_students()
    attendance_rows = load_today_attendance(today)

    total_students = len(students)
    present_students = len(attendance_rows)
    late_students = sum(1 for row in attendance_rows if row["status"] == "Late")
    on_time_students = sum(1 for row in attendance_rows if row["status"] == "Present")
    absent_students = total_students - present_students

    lines = [
        "Daily Attendance Summary",
        f"Date: {today}",
        f"Total Students: {total_students}",
        f"On-Time Students: {on_time_students}",
        f"Late Students: {late_students}",
        f"Absent Students: {absent_students}",
    ]

    if attendance_rows:
        lines.append("")
        lines.append("Today's Marked Attendance")
        for row in attendance_rows:
            lines.append(
                f"{row['name']} | Roll No: {row['roll_no']} | "
                f"Class: {row['class_name']} | Time: {row['time']} | Status: {row['status']}"
            )
    else:
        lines.append("No attendance has been marked today.")

    summary_text = "\n".join(lines)
    print(f"\n{summary_text}")
    return summary_text
