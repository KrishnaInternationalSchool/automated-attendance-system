# Automated Attendance System for Rural School

Developed by Aval Tuteja | BTech AI | Bennett University

## Overview

This project is a Python-based attendance system designed for rural school use. It includes:

- Teacher Portal
- Student Portal
- Face recognition attendance
- QR code generation and QR attendance
- Email-based QR sharing
- Daily attendance overview
- Class-wise summary
- Deployment-ready Streamlit website for Milestone 2 demonstration

## Tech Stack

- Python
- Tkinter
- Streamlit
- OpenCV
- NumPy
- CSV
- qrcode
- Pillow
- SMTP email

## Main Files

- `gui_app.py` - main desktop application
- `streamlit_app.py` - web deployment dashboard
- `register_student.py` - student registration
- `capture_faces.py` - face image capture
- `train_model.py` - face model training
- `mark_attendance.py` - attendance by face
- `qr_attendance.py` - QR generation, scanning, and email
- `daily_summary.py` - attendance overview
- `class_summary.py` - class-wise report

## Run

```powershell
pip install -r requirements.txt
python gui_app.py
```

## Run Web Version

```powershell
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Deployment

You can deploy the web version on Streamlit Cloud and get a public link for submission.

1. Upload this project to a GitHub repository
2. Open Streamlit Cloud
3. Connect your GitHub account
4. Select this repository
5. Set the main file path to `streamlit_app.py`
6. Deploy and copy the generated public link

Detailed deployment steps are available in `DEPLOYMENT.md`.

## Important Note

Do not upload your personal sender email password to GitHub.

- Keep `email_config.py` local only
- Use `email_config.example.py` as the shared template
- Add `PROJECT_REPORT.docx` and `PRESENTATION.pptx` before final submission
