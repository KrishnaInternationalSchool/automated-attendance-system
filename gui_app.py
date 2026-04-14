import csv
import os
import tkinter as tk
from tkinter import messagebox, scrolledtext, simpledialog, ttk

from PIL import Image, ImageTk

from class_summary import get_class_wise_summary
from capture_faces import capture_faces
from daily_summary import show_daily_summary
from mark_attendance import mark_attendance
from qr_attendance import (
    generate_all_qr_codes,
    generate_student_qr,
    mark_attendance_by_qr,
    send_qr_to_all_students,
    send_qr_to_student_email,
)
from register_student import register_student_record
from student_management import delete_student
from train_model import train_model


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STUDENTS_FILE = os.path.join(BASE_DIR, "students.csv")
ATTENDANCE_FILE = os.path.join(BASE_DIR, "attendance.csv")


class AttendanceApp:
    def __init__(self, root):
        self.bg_color = "#f4f8f4"
        self.card_color = "#ffffff"
        self.accent_color = "#1f6f50"
        self.accent_dark = "#174f3a"
        self.soft_green = "#e4f1ea"
        self.text_color = "#183a23"
        self.muted_text = "#617b6b"

        self.root = root
        self.root.title("Attendance Portal")
        self.root.geometry("1240x800")
        self.root.minsize(1120, 720)
        self.root.configure(bg=self.bg_color)

        self.name_var = tk.StringVar()
        self.roll_var = tk.StringVar()
        self.class_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.student_id_lookup_var = tk.StringVar()
        self.student_email_lookup_var = tk.StringVar()
        self.student_qr_photo = None

        self.build_ui()
        self.refresh_students()

    def build_ui(self):
        title = tk.Label(
            self.root,
            text="Attendance Portal",
            font=("Segoe UI", 24, "bold"),
            bg=self.bg_color,
            fg=self.accent_dark,
        )
        title.pack(pady=(18, 8))

        subtitle = tk.Label(
            self.root,
            text="Teacher and Student access separated for a cleaner school workflow",
            font=("Segoe UI", 11),
            bg=self.bg_color,
            fg=self.muted_text,
        )
        subtitle.pack()

        credit = tk.Label(
            self.root,
            text="Developed by Aval Tuteja | BTech AI | Bennett University",
            font=("Segoe UI", 10, "bold"),
            bg=self.bg_color,
            fg=self.accent_dark,
        )
        credit.pack(pady=(4, 14))

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Portal.TNotebook", background=self.bg_color, borderwidth=0)
        style.configure(
            "Portal.TNotebook.Tab",
            padding=(22, 12),
            font=("Segoe UI", 10, "bold"),
            background=self.soft_green,
            foreground=self.accent_dark,
        )
        style.map(
            "Portal.TNotebook.Tab",
            background=[("selected", self.accent_color)],
            foreground=[("selected", "#ffffff")],
        )
        style.configure(
            "Portal.Treeview",
            background="#fbfcfb",
            fieldbackground="#fbfcfb",
            rowheight=30,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Portal.Treeview.Heading",
            background=self.soft_green,
            foreground=self.accent_dark,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
        )

        notebook = ttk.Notebook(self.root, style="Portal.TNotebook")
        notebook.pack(fill="both", expand=True, padx=20, pady=(0, 18))

        teacher_tab = tk.Frame(notebook, bg=self.bg_color)
        student_tab = tk.Frame(notebook, bg=self.bg_color)
        notebook.add(teacher_tab, text="Teacher Portal")
        notebook.add(student_tab, text="Student Portal")

        main_frame = tk.Frame(teacher_tab, bg=self.bg_color)
        main_frame.pack(fill="both", expand=True, padx=12, pady=12)

        left_frame = tk.Frame(main_frame, bg=self.card_color, bd=0, highlightthickness=1, highlightbackground="#cfe0d2")
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        right_frame = tk.Frame(main_frame, bg=self.card_color, bd=0, highlightthickness=1, highlightbackground="#cfe0d2")
        right_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))

        self.build_registration_panel(left_frame)
        self.build_actions_panel(right_frame)
        self.build_student_portal(student_tab)

    def build_registration_panel(self, parent):
        tk.Label(
            parent,
            text="Teacher Controls",
            font=("Segoe UI", 17, "bold"),
            bg=self.card_color,
            fg=self.text_color,
        ).pack(pady=12)

        form = tk.Frame(parent, bg=self.card_color)
        form.pack(fill="x", padx=20, pady=10)

        self.create_labeled_entry(form, "Student Name", self.name_var)
        self.create_labeled_entry(form, "Roll Number", self.roll_var)
        self.create_labeled_entry(form, "Class", self.class_var)
        self.create_labeled_entry(form, "Student Email", self.email_var)

        tk.Button(
            parent,
            text="Register Student",
            command=self.register_student,
            bg=self.accent_color,
            fg="white",
            font=("Segoe UI", 11, "bold"),
            width=20,
            relief="flat",
        ).pack(pady=10)

        tk.Label(
            parent,
            text="Registered Students",
            font=("Segoe UI", 13, "bold"),
            bg=self.card_color,
            fg=self.text_color,
        ).pack(pady=(20, 8))

        columns = ("ID", "Name", "Roll No", "Class", "Email")
        self.tree = ttk.Treeview(parent, columns=columns, show="headings", height=10, style="Portal.Treeview")
        for column in columns:
            self.tree.heading(column, text=column)
            self.tree.column(column, width=120, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    def build_actions_panel(self, parent):
        tk.Label(
            parent,
            text="Teacher Dashboard",
            font=("Segoe UI", 17, "bold"),
            bg=self.card_color,
            fg=self.text_color,
        ).pack(pady=12)

        button_frame = tk.Frame(parent, bg=self.card_color)
        button_frame.pack(fill="x", padx=20, pady=10)

        buttons = [
            ("Capture Face Images", self.capture_faces_for_student),
            ("Train Face Model", self.run_training),
            ("Mark Attendance by Face", self.run_face_attendance),
            ("Mark Attendance by QR", self.run_qr_attendance),
            ("View Attendance Overview", self.run_attendance_overview),
            ("Show Class-wise Summary", self.run_class_summary),
            ("Generate All QR Codes", self.run_generate_all_qr),
            ("Generate QR for One Student", self.run_generate_one_qr),
            ("Send QR to One Email", self.run_send_one_qr_email),
            ("Send QR to All Emails", self.run_send_all_qr_email),
            ("Delete Student", self.run_delete_student),
            ("Refresh Students", self.refresh_students),
            ("Refresh Attendance Records", self.refresh_attendance_records),
        ]

        for index, (text, command) in enumerate(buttons):
            row = index // 2
            column = index % 2
            tk.Button(
                button_frame,
                text=text,
                command=command,
                bg=self.soft_green,
                fg=self.text_color,
                font=("Segoe UI", 10, "bold"),
                relief="flat",
                activebackground="#c9dfcf",
                width=22,
                pady=6,
            ).grid(row=row, column=column, padx=6, pady=6, sticky="ew")

        button_frame.grid_columnconfigure(0, weight=1)
        button_frame.grid_columnconfigure(1, weight=1)

        tk.Label(
            parent,
            text="System Output",
            font=("Segoe UI", 13, "bold"),
            bg=self.card_color,
            fg=self.text_color,
        ).pack(pady=(20, 8))

        self.output_box = scrolledtext.ScrolledText(
            parent,
            wrap="word",
            height=10,
            font=("Consolas", 10),
            bg="#fbfcfb",
            fg="#173325",
            relief="flat",
        )
        self.output_box.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        tk.Label(
            parent,
            text="Today's Attendance Records",
            font=("Segoe UI", 13, "bold"),
            bg=self.card_color,
            fg=self.text_color,
        ).pack(pady=(0, 8))

        attendance_columns = ("Name", "Roll No", "Class", "Time", "Status")
        self.attendance_tree = ttk.Treeview(parent, columns=attendance_columns, show="headings", height=7, style="Portal.Treeview")
        for column in attendance_columns:
            self.attendance_tree.heading(column, text=column)
            self.attendance_tree.column(column, width=95, anchor="center")
        self.attendance_tree.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    def build_student_portal(self, parent):
        wrapper = tk.Frame(parent, bg=self.bg_color)
        wrapper.pack(fill="both", expand=True, padx=16, pady=16)

        top_card = tk.Frame(wrapper, bg=self.card_color, bd=0, highlightthickness=1, highlightbackground="#cfe0d2")
        top_card.pack(fill="x", pady=(0, 14))

        tk.Label(
            top_card,
            text="Student Portal",
            font=("Segoe UI", 18, "bold"),
            bg=self.card_color,
            fg=self.text_color,
        ).pack(pady=(16, 6))

        tk.Label(
            top_card,
            text="Students can access only their own QR, attendance methods, and personal status.",
            font=("Segoe UI", 10),
            bg=self.card_color,
            fg=self.muted_text,
        ).pack(pady=(0, 14))

        form = tk.Frame(top_card, bg=self.card_color)
        form.pack(fill="x", padx=24, pady=(0, 18))
        self.create_labeled_entry(form, "Student ID", self.student_id_lookup_var)
        self.create_labeled_entry(form, "College Email", self.student_email_lookup_var)

        action_row = tk.Frame(top_card, bg=self.card_color)
        action_row.pack(fill="x", padx=24, pady=(0, 16))

        tk.Button(
            action_row,
            text="Generate My QR",
            command=self.run_view_my_qr,
            bg=self.accent_color,
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            width=16,
            pady=6,
        ).pack(side="left", padx=(0, 10))

        tk.Button(
            action_row,
            text="Mark Attendance by Face",
            command=self.run_student_face_attendance,
            bg=self.soft_green,
            fg=self.text_color,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            width=20,
            pady=6,
        ).pack(side="left", padx=(0, 10))

        tk.Button(
            action_row,
            text="Mark Attendance by QR",
            command=self.run_student_qr_attendance,
            bg=self.soft_green,
            fg=self.text_color,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            width=20,
            pady=6,
        ).pack(side="left", padx=(0, 10))

        tk.Button(
            action_row,
            text="View My Status",
            command=self.run_view_my_status,
            bg=self.soft_green,
            fg=self.text_color,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            width=16,
            pady=6,
        ).pack(side="left")

        bottom_row = tk.Frame(wrapper, bg=self.bg_color)
        bottom_row.pack(fill="both", expand=True)

        qr_card = tk.Frame(bottom_row, bg=self.card_color, bd=0, highlightthickness=1, highlightbackground="#cfe0d2")
        qr_card.pack(side="left", fill="both", expand=True, padx=(0, 8))

        info_card = tk.Frame(bottom_row, bg=self.card_color, bd=0, highlightthickness=1, highlightbackground="#cfe0d2")
        info_card.pack(side="right", fill="both", expand=True, padx=(8, 0))

        tk.Label(
            qr_card,
            text="My QR Code",
            font=("Segoe UI", 14, "bold"),
            bg=self.card_color,
            fg=self.text_color,
        ).pack(pady=(14, 10))

        self.student_qr_label = tk.Label(
            qr_card,
            text="Enter your Student ID and Email,\nthen click Generate My QR",
            font=("Segoe UI", 11),
            bg="#f8fbf9",
            fg=self.muted_text,
            width=28,
            height=14,
            relief="groove",
            bd=1,
        )
        self.student_qr_label.pack(padx=24, pady=(0, 18), fill="both", expand=True)

        tk.Label(
            info_card,
            text="Student Information",
            font=("Segoe UI", 14, "bold"),
            bg=self.card_color,
            fg=self.text_color,
        ).pack(pady=(14, 10))

        self.student_info_box = scrolledtext.ScrolledText(
            info_card,
            wrap="word",
            height=18,
            font=("Consolas", 10),
            bg="#fbfcfb",
            fg="#173325",
            relief="flat",
        )
        self.student_info_box.pack(fill="both", expand=True, padx=20, pady=(0, 18))
        self.student_info_box.insert(
            tk.END,
            "Only limited student actions are available here:\n"
            "- View personal QR code\n"
            "- Use QR attendance\n"
            "- View your latest attendance status",
        )
        self.student_info_box.config(state="disabled")

    def create_labeled_entry(self, parent, label_text, variable):
        tk.Label(parent, text=label_text, bg=parent["bg"], fg=self.text_color, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(8, 2))
        tk.Entry(
            parent,
            textvariable=variable,
            font=("Segoe UI", 11),
            relief="flat",
            bg="#f8fbf9",
            highlightthickness=1,
            highlightbackground="#d3e0d7",
            highlightcolor=self.accent_color,
        ).pack(fill="x", pady=(0, 6), ipady=6)

    def log(self, message):
        self.output_box.insert(tk.END, f"{message}\n")
        self.output_box.see(tk.END)

    def refresh_students(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        if not os.path.exists(STUDENTS_FILE):
            self.log("students.csv not found yet.")
            return

        with open(STUDENTS_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                self.tree.insert(
                    "",
                    tk.END,
                    values=(
                        row["student_id"],
                        row["name"],
                        row["roll_no"],
                        row["class_name"],
                        row.get("email", ""),
                    ),
                )

        self.log("Student list refreshed.")
        self.refresh_attendance_records()

    def refresh_attendance_records(self):
        for item in self.attendance_tree.get_children():
            self.attendance_tree.delete(item)

        if not os.path.exists(ATTENDANCE_FILE):
            self.log("attendance.csv not found yet.")
            return

        with open(ATTENDANCE_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            rows = list(reader)[-10:]

        for row in rows:
            self.attendance_tree.insert(
                "",
                tk.END,
                values=(row["name"], row["roll_no"], row["class_name"], row["time"], row["status"]),
            )

        self.log("Attendance records refreshed.")

    def register_student(self):
        student, message = register_student_record(
            self.name_var.get().strip(),
            self.roll_var.get().strip(),
            self.class_var.get().strip(),
            self.email_var.get().strip(),
        )
        self.log(message)

        if student is None:
            messagebox.showerror("Registration Error", message)
            return

        self.name_var.set("")
        self.roll_var.set("")
        self.class_var.set("")
        self.email_var.set("")
        self.refresh_students()
        messagebox.showinfo("Success", message)

    def get_student_by_credentials(self):
        student_id = self.student_id_lookup_var.get().strip()
        email = self.student_email_lookup_var.get().strip().lower()

        if not student_id or not email:
            return None, "Student ID and Email are required."

        if not os.path.exists(STUDENTS_FILE):
            return None, "students.csv not found."

        with open(STUDENTS_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row["student_id"] == student_id and row.get("email", "").strip().lower() == email:
                    return row, "Student verified successfully."

        return None, "Student ID and email do not match."

    def set_student_info(self, message):
        self.student_info_box.config(state="normal")
        self.student_info_box.delete("1.0", tk.END)
        self.student_info_box.insert(tk.END, message)
        self.student_info_box.config(state="disabled")

    def capture_faces_for_student(self):
        student_id = simpledialog.askstring("Capture Faces", "Enter student ID:")
        if not student_id:
            return

        self.log(f"Starting face capture for student ID {student_id}...")
        success, message = capture_faces(student_id=student_id.strip())
        self.log(message)
        if not success:
            messagebox.showerror("Face Capture", message)

    def run_training(self):
        self.log("Training face model...")
        success, message = train_model()
        self.log(message)
        if not success:
            messagebox.showerror("Training", message)

    def run_delete_student(self):
        student_id = simpledialog.askstring("Delete Student", "Enter student ID to delete:")
        if not student_id:
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Do you want to delete student ID {student_id}?\nThis removes student data, QR, dataset, and attendance records.",
        )
        if not confirm:
            return

        success, message = delete_student(student_id.strip())
        self.log(message)
        self.refresh_students()
        self.refresh_attendance_records()

        if success:
            messagebox.showinfo("Delete Student", message)
        else:
            messagebox.showerror("Delete Student", message)

    def run_face_attendance(self):
        self.log("Starting face attendance...")
        success, message = mark_attendance()
        self.log(message)
        self.refresh_attendance_records()
        if not success:
            messagebox.showerror("Face Attendance", message)

    def run_generate_all_qr(self):
        success, message = generate_all_qr_codes()
        self.log(message)
        if success:
            messagebox.showinfo("QR Codes", message)
        else:
            messagebox.showerror("QR Codes", message)

    def run_generate_one_qr(self):
        student_id = simpledialog.askstring("Generate QR", "Enter student ID:")
        if not student_id:
            return

        success, message = generate_student_qr(student_id.strip())
        self.log(message)
        if success:
            messagebox.showinfo("QR Code", message)
        else:
            messagebox.showerror("QR Code", message)

    def run_send_one_qr_email(self):
        student_id = simpledialog.askstring("Send QR Email", "Enter student ID:")
        if not student_id:
            return

        success, message = send_qr_to_student_email(student_id.strip())
        self.log(message)
        if success:
            messagebox.showinfo("Send QR Email", message)
        else:
            messagebox.showerror("Send QR Email", message)

    def run_send_all_qr_email(self):
        success, message = send_qr_to_all_students()
        self.log(message)
        if success:
            messagebox.showinfo("Send All QR Emails", message)
        else:
            messagebox.showerror("Send All QR Emails", message)

    def run_qr_attendance(self):
        self.log("Starting QR attendance...")
        success, message = mark_attendance_by_qr()
        self.log(message)
        self.refresh_attendance_records()
        if not success:
            messagebox.showerror("QR Attendance", message)

    def run_daily_summary(self):
        summary = show_daily_summary()
        self.log(summary)
        messagebox.showinfo("Daily Summary", summary)

    def run_attendance_overview(self):
        summary = show_daily_summary()
        self.log(summary)
        messagebox.showinfo("Attendance Overview", summary)

    def run_class_summary(self):
        summary = get_class_wise_summary()
        self.log(summary)
        messagebox.showinfo("Class-wise Summary", summary)

    def run_view_my_qr(self):
        student, message = self.get_student_by_credentials()
        if student is None:
            self.set_student_info(message)
            messagebox.showerror("Student Portal", message)
            return

        success, qr_message = generate_student_qr(student["student_id"])
        if not success:
            self.set_student_info(qr_message)
            messagebox.showerror("Student Portal", qr_message)
            return

        qr_path = os.path.join(BASE_DIR, "qr_codes", f"student_{student['student_id']}.png")
        image = Image.open(qr_path).resize((250, 250))
        self.student_qr_photo = ImageTk.PhotoImage(image)
        self.student_qr_label.configure(image=self.student_qr_photo, text="")

        info = (
            f"Name: {student['name']}\n"
            f"Student ID: {student['student_id']}\n"
            f"Roll No: {student['roll_no']}\n"
            f"Class: {student['class_name']}\n"
            f"Email: {student.get('email', '')}\n\n"
            "This QR can be used for attendance scanning."
        )
        self.set_student_info(info)

    def run_student_face_attendance(self):
        student, message = self.get_student_by_credentials()
        if student is None:
            self.set_student_info(message)
            messagebox.showerror("Student Portal", message)
            return

        self.log(f"Student {student['name']} started face attendance.")
        success, result_message = mark_attendance()
        self.log(result_message)
        self.refresh_attendance_records()
        if not success:
            messagebox.showerror("Student Face Attendance", result_message)

    def run_student_qr_attendance(self):
        student, message = self.get_student_by_credentials()
        if student is None:
            self.set_student_info(message)
            messagebox.showerror("Student Portal", message)
            return

        self.log(f"Student {student['name']} started QR attendance.")
        success, result_message = mark_attendance_by_qr()
        self.log(result_message)
        self.refresh_attendance_records()
        if not success:
            messagebox.showerror("Student QR Attendance", result_message)

    def run_view_my_status(self):
        student, message = self.get_student_by_credentials()
        if student is None:
            self.set_student_info(message)
            messagebox.showerror("Student Portal", message)
            return

        latest_rows = []
        if os.path.exists(ATTENDANCE_FILE):
            with open(ATTENDANCE_FILE, "r", newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                latest_rows = [row for row in reader if row["student_id"] == student["student_id"]]

        if not latest_rows:
            info = (
                f"Name: {student['name']}\n"
                f"Student ID: {student['student_id']}\n\n"
                "No attendance record found yet."
            )
            self.set_student_info(info)
            return

        latest = latest_rows[-1]
        info = (
            f"Name: {student['name']}\n"
            f"Student ID: {student['student_id']}\n"
            f"Last Attendance Date: {latest['date']}\n"
            f"Last Attendance Time: {latest['time']}\n"
            f"Status: {latest['status']}"
        )
        self.set_student_info(info)


def main():
    root = tk.Tk()
    app = AttendanceApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
