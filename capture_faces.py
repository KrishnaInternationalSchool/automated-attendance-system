import csv
import os

import cv2


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STUDENTS_FILE = os.path.join(BASE_DIR, "students.csv")
DATASET_DIR = os.path.join(BASE_DIR, "dataset")
CASCADE_FILE = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")


def load_students():
    students = {}

    if not os.path.exists(STUDENTS_FILE):
        return students

    with open(STUDENTS_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            students[row["student_id"]] = row

    return students


def capture_faces(student_id=None):
    students = load_students()

    if not students:
        print("No students found. Please register a student first.")
        return False, "No students found. Please register a student first."

    print("\nRegistered Students")
    for student_id, student in students.items():
        print(
            f"ID: {student_id} | Name: {student['name']} | "
            f"Roll No: {student['roll_no']} | Class: {student['class_name']}"
        )

    if student_id is None:
        student_id = input("\nEnter student ID for face capture: ").strip()

    if student_id not in students:
        print("Invalid student ID.")
        return False, "Invalid student ID."

    if not os.path.exists(CASCADE_FILE):
        print("OpenCV face detector file was not found.")
        return False, "OpenCV face detector file was not found."

    os.makedirs(DATASET_DIR, exist_ok=True)
    student_folder = os.path.join(DATASET_DIR, student_id)
    os.makedirs(student_folder, exist_ok=True)

    face_cascade = cv2.CascadeClassifier(CASCADE_FILE)
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("Could not access webcam.")
        return False, "Could not access webcam."

    print("\nStarting camera...")
    print("Look at the camera and press 'q' to stop early.")

    image_count = 0
    max_images = 30

    while True:
        success, frame = camera.read()
        if not success:
            print("Failed to capture frame from webcam.")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)

        for (x, y, w, h) in faces:
            image_count += 1
            face = gray[y:y + h, x:x + w]
            face = cv2.resize(face, (200, 200))
            face = cv2.equalizeHist(face)

            image_path = os.path.join(student_folder, f"{image_count}.jpg")
            cv2.imwrite(image_path, face)

            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(
                frame,
                f"Images Captured: {image_count}/{max_images}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2,
            )
            break

        cv2.imshow("Face Capture", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

        if image_count >= max_images:
            break

    camera.release()
    cv2.destroyAllWindows()

    message = (
        f"Face capture completed for {students[student_id]['name']}.\n"
        f"Saved {image_count} images in: {student_folder}"
    )
    print(message)
    return True, message
