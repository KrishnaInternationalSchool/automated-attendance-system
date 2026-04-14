import csv
import os


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STUDENTS_FILE = os.path.join(BASE_DIR, "students.csv")


def get_next_student_id():
    if not os.path.exists(STUDENTS_FILE):
        return 1

    with open(STUDENTS_FILE, "r", newline="", encoding="utf-8") as file:
        rows = list(csv.reader(file))

    if len(rows) <= 1:
        return 1

    last_row = rows[-1]
    try:
        return int(last_row[0]) + 1
    except (ValueError, IndexError):
        return len(rows)


def register_student_record(name, roll_no, class_name, email):
    if not name or not roll_no or not class_name or not email:
        return None, "All fields are required."

    student_id = get_next_student_id()
    file_exists = os.path.exists(STUDENTS_FILE)

    with open(STUDENTS_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if not file_exists or os.path.getsize(STUDENTS_FILE) == 0:
            writer.writerow(["student_id", "name", "roll_no", "class_name", "email"])
        writer.writerow([student_id, name, roll_no, class_name, email])

    return {
        "student_id": str(student_id),
        "name": name,
        "roll_no": roll_no,
        "class_name": class_name,
        "email": email,
    }, f"Student registered successfully. Assigned ID: {student_id}"


def register_student():
    print("\nStudent Registration")

    name = input("Enter student name: ").strip()
    roll_no = input("Enter roll number: ").strip()
    class_name = input("Enter class: ").strip()
    email = input("Enter student email: ").strip()

    _, message = register_student_record(name, roll_no, class_name, email)
    print(message)
