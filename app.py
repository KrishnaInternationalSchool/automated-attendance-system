from register_student import register_student
from capture_faces import capture_faces
from daily_summary import show_daily_summary
from mark_attendance import mark_attendance
from train_model import train_model


def main():
    while True:
        print("\nAutomated Attendance System for Rural School")
        print("1. Register Student")
        print("2. Capture Face Images")
        print("3. Train Model")
        print("4. Mark Attendance")
        print("5. Show Daily Summary")
        print("6. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            register_student()
        elif choice == "2":
            capture_faces()
        elif choice == "3":
            train_model()
        elif choice == "4":
            mark_attendance()
        elif choice == "5":
            show_daily_summary()
        elif choice == "6":
            print("Exiting application.")
            break
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
