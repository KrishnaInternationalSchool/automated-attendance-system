import csv
import os
from datetime import datetime

import pandas as pd
import streamlit as st


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STUDENTS_FILE = os.path.join(BASE_DIR, "students.csv")
ATTENDANCE_FILE = os.path.join(BASE_DIR, "attendance.csv")
DATASET_DIR = os.path.join(BASE_DIR, "dataset")
QR_DIR = os.path.join(BASE_DIR, "qr_codes")
TRAINER_DIR = os.path.join(BASE_DIR, "trainer")


def ensure_csv(file_path, headers):
    if os.path.exists(file_path) and os.path.getsize(file_path) > 0:
        return

    with open(file_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(headers)


def load_students_df():
    ensure_csv(STUDENTS_FILE, ["student_id", "name", "roll_no", "class_name", "email"])
    return pd.read_csv(STUDENTS_FILE)


def load_attendance_df():
    ensure_csv(
        ATTENDANCE_FILE,
        ["student_id", "name", "roll_no", "class_name", "date", "time", "status"],
    )
    return pd.read_csv(ATTENDANCE_FILE)


def get_next_student_id(students_df):
    if students_df.empty:
        return 1
    return int(students_df["student_id"].max()) + 1


def add_student(name, roll_no, class_name, email):
    students_df = load_students_df()
    student_id = get_next_student_id(students_df)

    new_row = pd.DataFrame(
        [
            {
                "student_id": student_id,
                "name": name.strip(),
                "roll_no": roll_no.strip(),
                "class_name": class_name.strip(),
                "email": email.strip(),
            }
        ]
    )

    updated_df = pd.concat([students_df, new_row], ignore_index=True)
    updated_df.to_csv(STUDENTS_FILE, index=False)
    return student_id


def mark_manual_attendance(student_id):
    students_df = load_students_df()
    attendance_df = load_attendance_df()
    today = datetime.now().strftime("%Y-%m-%d")

    student_row = students_df[students_df["student_id"] == student_id]
    if student_row.empty:
        return False, "Student not found."

    if not attendance_df.empty:
        already_marked = attendance_df[
            (attendance_df["student_id"] == student_id)
            & (attendance_df["date"] == today)
        ]
        if not already_marked.empty:
            return False, "Attendance already marked for today."

    now = datetime.now()
    status = "Late" if (now.hour, now.minute) > (9, 0) else "Present"
    student = student_row.iloc[0]
    new_entry = pd.DataFrame(
        [
            {
                "student_id": int(student["student_id"]),
                "name": student["name"],
                "roll_no": student["roll_no"],
                "class_name": student["class_name"],
                "date": now.strftime("%Y-%m-%d"),
                "time": now.strftime("%H:%M:%S"),
                "status": status,
            }
        ]
    )

    updated_df = pd.concat([attendance_df, new_entry], ignore_index=True)
    updated_df.to_csv(ATTENDANCE_FILE, index=False)
    return True, f"Attendance marked successfully. Status: {status}"


def delete_student(student_id):
    students_df = load_students_df()
    attendance_df = load_attendance_df()

    updated_students = students_df[students_df["student_id"] != student_id]
    updated_attendance = attendance_df[attendance_df["student_id"] != student_id]

    if len(updated_students) == len(students_df):
        return False, "Student ID not found."

    updated_students.to_csv(STUDENTS_FILE, index=False)
    updated_attendance.to_csv(ATTENDANCE_FILE, index=False)
    return True, "Student deleted successfully."


def get_today_metrics(students_df, attendance_df):
    today = datetime.now().strftime("%Y-%m-%d")
    today_df = attendance_df[attendance_df["date"] == today] if not attendance_df.empty else attendance_df
    total_students = len(students_df)
    present_students = len(today_df)
    late_students = len(today_df[today_df["status"] == "Late"]) if not today_df.empty else 0
    on_time_students = len(today_df[today_df["status"] == "Present"]) if not today_df.empty else 0
    absent_students = max(total_students - present_students, 0)
    return today, total_students, present_students, on_time_students, late_students, absent_students


def get_artifact_count(path):
    if not os.path.isdir(path):
        return 0
    return len(os.listdir(path))


st.set_page_config(
    page_title="Automated Attendance System for Rural School",
    page_icon="A",
    layout="wide",
)

st.title("Automated Attendance System for Rural School")
st.caption("Deployment-ready project dashboard for Milestone 2 demonstration")

students_df = load_students_df()
attendance_df = load_attendance_df()
today, total_students, present_students, on_time_students, late_students, absent_students = get_today_metrics(
    students_df, attendance_df
)

overview_tab, students_tab, attendance_tab, submission_tab = st.tabs(
    ["Overview", "Student Registry", "Attendance", "Submission Kit"]
)

with overview_tab:
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Total Students", total_students)
    col2.metric("Present Today", present_students)
    col3.metric("On Time", on_time_students)
    col4.metric("Late", late_students)
    col5.metric("Absent", absent_students)

    st.markdown(f"**Report Date:** `{today}`")

    asset_col1, asset_col2, asset_col3 = st.columns(3)
    asset_col1.metric("Dataset Folders", get_artifact_count(DATASET_DIR))
    asset_col2.metric("QR Codes", get_artifact_count(QR_DIR))
    asset_col3.metric("Trainer Files", get_artifact_count(TRAINER_DIR))

    st.info(
        "This deployed website is intended for project presentation, dataset visibility, attendance records, "
        "and workflow demonstration. Full face-recognition capture remains best suited to the local desktop app."
    )

    if not attendance_df.empty:
        st.subheader("Recent Attendance Records")
        recent_df = attendance_df.sort_values(by=["date", "time"], ascending=False).head(10)
        st.dataframe(recent_df, use_container_width=True)
    else:
        st.warning("No attendance records found yet.")

with students_tab:
    st.subheader("Register Student")
    with st.form("add_student_form", clear_on_submit=True):
        name = st.text_input("Student Name")
        roll_no = st.text_input("Roll Number")
        class_name = st.text_input("Class")
        email = st.text_input("Email")
        add_submitted = st.form_submit_button("Add Student")

        if add_submitted:
            if not all([name.strip(), roll_no.strip(), class_name.strip(), email.strip()]):
                st.error("All fields are required.")
            else:
                student_id = add_student(name, roll_no, class_name, email)
                st.success(f"Student registered successfully. Assigned ID: {student_id}")
                st.rerun()

    st.subheader("Registered Students")
    if students_df.empty:
        st.warning("No students registered yet.")
    else:
        st.dataframe(students_df.sort_values(by="student_id"), use_container_width=True)

        delete_options = {
            f"{row.student_id} - {row.name} ({row.class_name})": int(row.student_id)
            for row in students_df.itertuples()
        }
        selected_label = st.selectbox("Select student to delete", list(delete_options.keys()))
        if st.button("Delete Student"):
            success, message = delete_student(delete_options[selected_label])
            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

with attendance_tab:
    st.subheader("Mark Demo Attendance")
    if students_df.empty:
        st.warning("Please add at least one student first.")
    else:
        student_options = {
            f"{row.student_id} - {row.name} ({row.class_name})": int(row.student_id)
            for row in students_df.itertuples()
        }
        selected_student = st.selectbox("Select student", list(student_options.keys()))
        if st.button("Mark Attendance"):
            success, message = mark_manual_attendance(student_options[selected_student])
            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    st.subheader("Attendance Records")
    if attendance_df.empty:
        st.warning("No attendance entries available.")
    else:
        sorted_df = attendance_df.sort_values(by=["date", "time"], ascending=False)
        st.dataframe(sorted_df, use_container_width=True)

        class_summary = (
            attendance_df.groupby("class_name")
            .agg(
                total_marked=("student_id", "count"),
                late_students=("status", lambda col: (col == "Late").sum()),
            )
            .reset_index()
        )
        st.subheader("Class-wise Attendance Summary")
        st.dataframe(class_summary, use_container_width=True)

with submission_tab:
    st.subheader("Milestone 2 Checklist")
    st.markdown(
        """
        - Deployment as a website for project demonstration
        - GitHub repository with source code and dataset files
        - PPT file for final presentation
        - Project report document
        - Additional assets such as screenshots or QR samples if required
        """
    )
    st.subheader("Recommended Repository Structure")
    st.code(
        """project/
|- streamlit_app.py
|- gui_app.py
|- requirements.txt
|- README.md
|- DEPLOYMENT.md
|- PROJECT_REPORT.docx
|- PRESENTATION.pptx
|- students.csv
|- attendance.csv
|- dataset/
|- qr_codes/
|- trainer/
""",
        language="text",
    )
    st.subheader("Suggested Public Link Format")
    st.code("https://<your-app-name>.streamlit.app", language="text")
