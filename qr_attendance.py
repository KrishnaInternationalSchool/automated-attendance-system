import csv
import json
import os

import cv2
import qrcode

from email_utils import send_email_with_attachment
from mark_attendance import save_attendance


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STUDENTS_FILE = os.path.join(BASE_DIR, "students.csv")
QR_DIR = os.path.join(BASE_DIR, "qr_codes")


def load_students():
    students = {}

    if not os.path.exists(STUDENTS_FILE):
        return students

    with open(STUDENTS_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            students[row["student_id"]] = row

    return students


def generate_student_qr(student_id):
    students = load_students()

    if student_id not in students:
        return False, "Invalid student ID."

    student = students[student_id]
    os.makedirs(QR_DIR, exist_ok=True)

    qr_data = json.dumps(student)
    qr_image = qrcode.make(qr_data)
    qr_path = os.path.join(QR_DIR, f"student_{student_id}.png")
    qr_image.save(qr_path)

    return True, f"QR code generated: {qr_path}"


def generate_all_qr_codes():
    students = load_students()

    if not students:
        return False, "No students found. Please register students first."

    generated_files = []
    for student_id in students:
        success, message = generate_student_qr(student_id)
        if success:
            generated_files.append(message.split(": ", 1)[1])

    if not generated_files:
        return False, "No QR codes were generated."

    return True, "QR codes generated successfully."


def send_qr_to_student_email(student_id):
    students = load_students()

    if student_id not in students:
        return False, "Invalid student ID."

    student = students[student_id]
    success, message = generate_student_qr(student_id)
    if not success:
        return False, message

    qr_path = os.path.join(QR_DIR, f"student_{student_id}.png")
    subject = "Your Attendance QR Code"
    body = (
        f"Hello {student['name']},\n\n"
        "Attached is your QR code for attendance marking.\n"
        "Please keep it available on your phone or email for scanning.\n\n"
        "Regards,\n"
        "Smart Attendance System"
    )
    return send_email_with_attachment(student.get("email", ""), subject, body, qr_path)


def send_qr_to_all_students():
    students = load_students()

    if not students:
        return False, "No students found. Please register students first."

    sent_count = 0
    failed_messages = []

    for student_id in students:
        success, message = send_qr_to_student_email(student_id)
        if success:
            sent_count += 1
        else:
            failed_messages.append(f"Student {student_id}: {message}")

    if sent_count == 0:
        return False, "\n".join(failed_messages) if failed_messages else "No emails were sent."

    final_message = f"QR emails sent successfully to {sent_count} students."
    if failed_messages:
        final_message += "\n" + "\n".join(failed_messages)

    return True, final_message


def mark_attendance_by_qr():
    students = load_students()
    if not students:
        return False, "No students found. Please register students first."

    detector = cv2.QRCodeDetector()
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        return False, "Could not access webcam."

    print("\nStarting QR attendance camera...")
    print("Show student QR code to camera and press 'q' to stop.")

    session_messages = []

    while True:
        success, frame = camera.read()
        if not success:
            session_messages.append("Failed to capture frame from webcam.")
            break

        data, points, _ = detector.detectAndDecode(frame)

        if data:
            try:
                student = json.loads(data)
                student_id = student.get("student_id")
                if student_id in students:
                    _, message = save_attendance(students[student_id])
                    session_messages.append(message)
                else:
                    session_messages.append("QR belongs to an unknown student.")
            except json.JSONDecodeError:
                session_messages.append("Invalid QR code format.")

            cv2.putText(
                frame,
                "QR Detected",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2,
            )

        if points is not None:
            points = points.astype(int)
            for i in range(len(points[0])):
                pt1 = tuple(points[0][i])
                pt2 = tuple(points[0][(i + 1) % len(points[0])])
                cv2.line(frame, pt1, pt2, (255, 0, 0), 2)

        cv2.imshow("QR Attendance", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()

    if not session_messages:
        return True, "QR attendance session ended."

    return True, "\n".join(session_messages)
