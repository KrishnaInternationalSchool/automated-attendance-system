# Deployment Guide

This project can be deployed as a website using Streamlit Cloud.

## Recommended Deployment Platform

- Streamlit Cloud
- Public link example: `https://your-app-name.streamlit.app`

## Files Needed

- `streamlit_app.py`
- `requirements.txt`
- `students.csv`
- `attendance.csv`
- `dataset/` if you want to show sample data
- `qr_codes/` if you want to show generated QR assets

## GitHub Steps

1. Create a new repository on GitHub
2. Upload the full project folder
3. Make sure `email_config.py` is not committed
4. Commit and push the files

## Streamlit Cloud Steps

1. Go to [https://share.streamlit.io](https://share.streamlit.io)
2. Sign in with GitHub
3. Click `New app`
4. Choose your repository
5. Set branch to `main`
6. Set main file path to `streamlit_app.py`
7. Click `Deploy`

## What to Submit

- GitHub repository link
- Streamlit deployment link
- PPT file
- Project report document

## Important Limitation

The public deployed website is best for:

- project demo
- student records
- attendance logs
- class summaries
- milestone presentation

The face-recognition webcam flow is still best run locally through `gui_app.py`, because cloud hosting does not reliably support the same desktop camera pipeline.
