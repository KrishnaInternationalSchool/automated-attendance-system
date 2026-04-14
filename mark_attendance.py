import csv
import os
from datetime import datetime

import cv2


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STUDENTS_FILE = os.path.join(BASE_DIR, "students.csv")
ATTENDANCE_FILE = os.path.join(BASE_DIR, "attendance.csv")
MODEL_FILE = os.path.join(BASE_DIR, "trainer", "trainer.yml")
CASCADE_FILE = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")
UNKNOWN_DIR = os.path.join(BASE_DIR, "unknown_faces")
RECOGNITION_THRESHOLD = 85
SCHOOL_START_HOUR = 9
SCHOOL_START_MINUTE = 0


def load_students():
    students = {}

    if not os.path.exists(STUDENTS_FILE):
        return students

    with open(STUDENTS_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            students[int(row["student_id"])] = row

    return students


def attendance_already_marked(student_id, current_date):
    if not os.path.exists(ATTENDANCE_FILE):
        return False

    with open(ATTENDANCE_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            if row["student_id"] == str(student_id) and row["date"] == current_date:
                return True

    return False


def save_attendance(student):
    now = datetime.now()
    current_date = now.strftime("%Y-%m-%d")
    current_time = now.strftime("%H:%M:%S")
    status = "Present"

    if (now.hour, now.minute) > (SCHOOL_START_HOUR, SCHOOL_START_MINUTE):
        status = "Late"

    if attendance_already_marked(student["student_id"], current_date):
        message = f"Attendance already marked today for {student['name']}."
        print(message)
        return False, message

    file_exists = os.path.exists(ATTENDANCE_FILE)

    with open(ATTENDANCE_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if not file_exists or os.path.getsize(ATTENDANCE_FILE) == 0:
            writer.writerow(["student_id", "name", "roll_no", "class_name", "date", "time", "status"])

        writer.writerow([
            student["student_id"],
            student["name"],
            student["roll_no"],
            student["class_name"],
            current_date,
            current_time,
            status,
        ])

    message = f"Attendance marked for {student['name']} at {current_time}. Status: {status}"
    print(message)
    return True, message


def save_unknown_face(face_image):
    os.makedirs(UNKNOWN_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    image_path = os.path.join(UNKNOWN_DIR, f"unknown_{timestamp}.jpg")
    cv2.imwrite(image_path, face_image)
    print(f"Unknown face snapshot saved: {image_path}")


def mark_attendance():
    if not os.path.exists(MODEL_FILE):
        print("Trained model not found. Please train the model first.")
        return False, "Trained model not found. Please train the model first."

    students = load_students()
    if not students:
        print("No students found. Please register students first.")
        return False, "No students found. Please register students first."

    if not os.path.exists(CASCADE_FILE):
        print("OpenCV face detector file was not found.")
        return False, "OpenCV face detector file was not found."

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(MODEL_FILE)

    face_cascade = cv2.CascadeClassifier(CASCADE_FILE)
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("Could not access webcam.")
        return False, "Could not access webcam."

    print("\nStarting attendance camera...")
    print("Press 'q' to stop.")

    marked_students = set()
    last_unknown_saved_at = None

    while True:
        success, frame = camera.read()
        if not success:
            print("Failed to capture frame from webcam.")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)

        for (x, y, w, h) in faces:
            face = gray[y:y + h, x:x + w]
            face = cv2.resize(face, (200, 200))
            face = cv2.equalizeHist(face)

            predicted_id, confidence = recognizer.predict(face)

            if confidence < RECOGNITION_THRESHOLD and predicted_id in students:
                student = students[predicted_id]
                display_score = max(0, min(100, round(100 - (confidence / RECOGNITION_THRESHOLD) * 100)))
                label = f"{student['name']} Match:{display_score}%"

                if predicted_id not in marked_students:
                    save_attendance(student)
                    marked_students.add(predicted_id)
            else:
                label = "Unknown Face"
                now = datetime.now()
                if (
                    last_unknown_saved_at is None
                    or (now - last_unknown_saved_at).total_seconds() >= 5
                ):
                    save_unknown_face(face)
                    last_unknown_saved_at = now

            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(
                frame,
                label,
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2,
            )

        cv2.imshow("Mark Attendance", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    camera.release()
    cv2.destroyAllWindows()
    print("Attendance session ended.")
    return True, "Attendance session ended."
