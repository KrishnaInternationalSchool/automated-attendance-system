import os

import cv2
import numpy as np


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")
TRAINER_DIR = os.path.join(BASE_DIR, "trainer")
MODEL_FILE = os.path.join(TRAINER_DIR, "trainer.yml")


def train_model():
    if not os.path.exists(DATASET_DIR):
        print("Dataset folder not found. Please capture faces first.")
        return False, "Dataset folder not found. Please capture faces first."

    faces = []
    ids = []

    for student_id in os.listdir(DATASET_DIR):
        student_folder = os.path.join(DATASET_DIR, student_id)

        if not os.path.isdir(student_folder):
            continue

        try:
            numeric_id = int(student_id)
        except ValueError:
            continue

        for image_name in os.listdir(student_folder):
            image_path = os.path.join(student_folder, image_name)
            image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)

            if image is None:
                continue

            image = cv2.equalizeHist(image)

            faces.append(image)
            ids.append(numeric_id)

    if not faces:
        print("No face images found for training.")
        return False, "No face images found for training."

    os.makedirs(TRAINER_DIR, exist_ok=True)

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.train(faces, np.array(ids))
    recognizer.write(MODEL_FILE)

    message = (
        "Model training completed successfully.\n"
        f"Trained model saved at: {MODEL_FILE}"
    )
    print(message)
    return True, message
