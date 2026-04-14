import csv
import os
import shutil


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STUDENTS_FILE = os.path.join(BASE_DIR, "students.csv")
ATTENDANCE_FILE = os.path.join(BASE_DIR, "attendance.csv")
DATASET_DIR = os.path.join(BASE_DIR, "dataset")
QR_DIR = os.path.join(BASE_DIR, "qr_codes")


def delete_student(student_id):
    if not os.path.exists(STUDENTS_FILE):
        return False, "students.csv not found."

    with open(STUDENTS_FILE, "r", newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    student_row = None
    remaining_rows = []
    for row in rows:
        if row["student_id"] == str(student_id):
            student_row = row
        else:
            remaining_rows.append(row)

    if student_row is None:
        return False, "Student ID not found."

    fieldnames = ["student_id", "name", "roll_no", "class_name", "email"]
    with open(STUDENTS_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(remaining_rows)

    if os.path.exists(ATTENDANCE_FILE):
        with open(ATTENDANCE_FILE, "r", newline="", encoding="utf-8") as file:
            attendance_rows = list(csv.DictReader(file))

        remaining_attendance = [
            row for row in attendance_rows if row["student_id"] != str(student_id)
        ]

        attendance_fields = ["student_id", "name", "roll_no", "class_name", "date", "time", "status"]
        with open(ATTENDANCE_FILE, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=attendance_fields)
            writer.writeheader()
            writer.writerows(remaining_attendance)

    student_dataset_dir = os.path.join(DATASET_DIR, str(student_id))
    if os.path.isdir(student_dataset_dir):
        shutil.rmtree(student_dataset_dir)

    qr_file = os.path.join(QR_DIR, f"student_{student_id}.png")
    if os.path.exists(qr_file):
        os.remove(qr_file)

    message = (
        f"Student {student_row['name']} (ID: {student_id}) deleted successfully.\n"
        "Please run Train Face Model again to refresh the recognizer."
    )
    return True, message
