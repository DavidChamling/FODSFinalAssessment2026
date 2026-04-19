from itertools import count
import os
import matplotlib.pyplot as plt


USERS_FILE = "users.txt"
GRADES_FILE = "grades.txt"
ECA_FILE = "eca.txt"
PASSWORDS_FILE = "passwords.txt"


def initialize_files():
    files = [USERS_FILE, GRADES_FILE, ECA_FILE, PASSWORDS_FILE]
    for file in files:
        if not os.path.exists(file):
            open(file, "w").close()


def load_users():
    users = {}
    try:
        with open(USERS_FILE, "r") as f:
            for line in f:
                line = line.strip()
                if line:
                    uid, name, role = line.split(",")
                    users[uid] = {"name": name, "role": role}
    except:
        pass
    return users


def load_passwords():
    passwords = {}
    try:
        with open(PASSWORDS_FILE, "r") as f:
            for line in f:
                line = line.strip()
                if line:
                    name, pwd = line.split(",", 1)
                    passwords[name] = pwd
    except:
        pass
    return passwords


def load_grades():
    grades = {}
    try:
        with open(GRADES_FILE, "r") as f:
            for line in f:
                line = line.strip()
                if line:
                    parts = line.split(",")
                    uid = parts[0]
                    marks = [int(x) for x in parts[1:6]]
                    grades[uid] = marks
    except:
        pass
    return grades


def load_eca():
    eca = {}
    try:
        with open(ECA_FILE, "r") as f:
            for line in f:
                line = line.strip()
                if line:
                    uid, *activities = line.split(",")
                    activity = ",".join(activities)

                    if uid not in eca:
                        eca[uid] = []

                    eca[uid].append(activity)
    except:
        pass
    return eca


def save_users(users):
    with open(USERS_FILE, "w") as f:
        for uid, info in users.items():
            f.write(f"{uid},{info['name']},{info['role']}\n")


def save_passwords(passwords):
    with open(PASSWORDS_FILE, "w") as f:
        for name, pwd in passwords.items():
            f.write(f"{name},{pwd}\n")


def save_grades(grades):
    with open(GRADES_FILE, "w") as f:
        for uid, marks in grades.items():
            f.write(f"{uid}," + ",".join(map(str, marks)) + "\n")


def save_eca(eca):
    with open(ECA_FILE, "w") as f:
        for uid, acts in eca.items():
            for act in acts:
                f.write(f"{uid},{act}\n")



class User:
    def __init__(self, user_id, name, role):
        self.user_id = user_id
        self.name = name
        self.role = role

    def display(self):
        print("\n--- PROFILE ---")
        print("ID   :", self.user_id)
        print("Name :", self.name)
        print("Role :", self.role)


class Student(User):
    def __init__(self, user_id, name, role, grades=None, eca=None):
        super().__init__(user_id, name, role)
        self.grades = grades if grades else [0] * 5
        self.eca = eca if eca else []

    def view_grades(self):
        print("\n--- GRADES ---")
        subjects = ["Math", "Physics", "Chemistry", "Biology", "English"]

        for sub, mark in zip(subjects, self.grades):
            print(f"{sub:10}: {mark}")

    def view_eca(self):
        print("\n--- ECA ACTIVITIES ---")
        if not self.eca:
            print("No activities found.")
        else:
            for i, act in enumerate(self.eca, 1):
                print(f"{i}. {act}")

    def update_name(self, new_name, users, passwords):
        old_name = self.name
        self.name = new_name
        users[self.user_id]["name"] = new_name

        if old_name in passwords:
            pwd = passwords.pop(old_name)
            passwords[new_name] = pwd

        save_users(users)
        save_passwords(passwords)

        print("Name updated successfully!")


class Admin(User):

    
    def add_user(self, users, passwords, grades, eca):
        print("\n--- ADD USER ---")

        uid = input("Enter User ID: ")

        if uid in users:
            print("ID already exists!")
            return

        name = input("Enter Name: ")

        if name in passwords:
            print("Username already exists!")
            return

        role = input("Enter Role (admin/student): ").lower()
        password = input("Enter Password: ")

        users[uid] = {"name": name, "role": role}
        passwords[name] = password
        grades[uid] = [0, 0, 0, 0, 0]
        eca[uid] = []

        save_users(users)
        save_passwords(passwords)
        save_grades(grades)
        save_eca(eca)

        print("User added successfully!")

    def delete_user(self, users, passwords, grades, eca):
        uid = input("Enter User ID to delete: ")

        if uid not in users:
            print("User not found!")
            return

        name = users[uid]["name"]

        users.pop(uid)
        passwords.pop(name, None)
        grades.pop(uid, None)
        eca.pop(uid, None)

        save_users(users)
        save_passwords(passwords)
        save_grades(grades)
        save_eca(eca)

        print("User deleted successfully!")

    def update_student_grades(self, grades):
        uid = input("Enter Student ID: ")

        if uid not in grades:
            print("Student not found!")
            return

        subjects = ["Math", "Physics", "Chemistry", "Biology", "English"]
        new_marks = []

        for sub in subjects:
            mark = int(input(f"Enter {sub} marks: "))
            new_marks.append(mark)

        grades[uid] = new_marks
        save_grades(grades)

        print("Grades updated!")

    def update_eca(self, eca):
        uid = input("Enter Student ID: ")
        activity = input("Enter New Activity: ")

        if uid not in eca:
            eca[uid] = []

        eca[uid].append(activity)
        save_eca(eca)

        print("ECA updated successfully!")

    def generate_insights(self, users, grades, eca):
        print("\n========== PERFORMANCE INSIGHTS ==========")

        subjects = ["Math", "Physics", "Chemistry", "Biology", "English"]

        total = [0] * 5
        student_count = 0

        for uid, marks in grades.items():
            if uid in users and users[uid]["role"] == "student":
                for i in range(5):
                    total[i] += marks[i]
                student_count += 1

        if student_count > 0:
            averages = [round(x / student_count, 1) for x in total]

            print("\nAverage Marks Per Subject:")
            for sub, avg in zip(subjects, averages):
                print(f"{sub:10}: {avg}")

        print("\n========== PERFORMANCE ALERTS ==========")

        found = False

        for uid, marks in grades.items():
            if uid in users and users[uid]["role"] == "student":

                avg = sum(marks) / 5

                if avg < 50:
                    found = True
                    name = users[uid]["name"]

                    print(f"\n{name} (ID: {uid})")
                    print(f"Average Score: {avg:.1f}")
                    print("Suggested Interventions:")

                    if avg < 35:
                        print("- Immediate tutoring")
                        print("- Parent meeting")
                        print("- Weekly monitoring")
                    else:
                        print("- Extra assignments")
                        print("- Counseling support")
                        print("- Study timetable")

        if not found:
            print("No students below threshold.")

    def visualize_data(self, grades, eca, users):
        while True:
            print("\n===== VISUALIZATION DASHBOARD =====")
            print("1. Grade Trends (Average Grades)")
            print("2. Individual Grade Trends")
            print("3. ECA Impact")
            print("4. Back")

            choice = input("Choose option: ")

            if choice == "1":
                self.plot_average_grades(grades, users)

            elif choice == "2":
                uid = input("Enter Student ID: ")
                if uid in grades:
                    self.plot_student_grades(uid, grades, users)
                else:
                    print("Student not found!")

            elif choice == "3":
                self.plot_eca_impact(grades, eca, users)

            elif choice == "4":
                break

            else:
                print("Invalid choice!")

    def plot_average_grades(self, grades, users):
        total = [0] * 5
        count = 0

        for uid, marks in grades.items():
            if uid in users and users[uid]["role"] == "student":
                for i in range(5):
                    total[i] += marks[i]
                count += 1

        averages = [x / count for x in total] if count else [0] * 5
        subjects = ["Math", "Physics", "Chemistry", "Biology", "English"]

        plt.figure(figsize=(8, 5))
        plt.bar(subjects, averages, color="skyblue")
        plt.title("Average Grades of All Students")
        plt.ylabel("Marks")
        plt.ylim(0, 100)
        plt.show()

    def plot_student_grades(self, uid, grades, users):
        marks = grades[uid]
        name = users[uid]["name"]

        subjects = ["Math", "Physics", "Chemistry", "Biology", "English"]

        plt.figure(figsize=(8, 5))
        plt.bar(subjects, marks, color="lightgreen")
        plt.title(f"Grades of {name}")
        plt.ylabel("Marks")
        plt.ylim(0, 100)
        plt.show()

    def plot_eca_impact(self, grades, eca, users):
        with_eca = []
        without_eca = []

        for uid, marks in grades.items():
            if uid in users and users[uid]["role"] == "student":

                avg = sum(marks) / 5

                if uid in eca and len(eca[uid]) > 0:
                    with_eca.append(avg)
                else:
                    without_eca.append(avg)

        labels = ["With ECA", "Without ECA"]

        values = [
            sum(with_eca) / len(with_eca) if with_eca else 0,
            sum(without_eca) / len(without_eca) if without_eca else 0
        ]

        plt.figure(figsize=(7, 4))
        plt.bar(labels, values, color=["green", "orange"])
        plt.title("ECA Impact on Academic Performance")
        plt.ylabel("Average Grade")
        plt.ylim(0, 100)
        plt.show()


def login(passwords, users):
    while True:
        name = input("\nEnter Username: ")
        password = input("Enter Password: ")

        if name in passwords and passwords[name] == password:

            for uid, data in users.items():
                if data["name"] == name:
                    print("Login Successful!")
                    return uid, data["role"], name

        else:
            print("Wrong credentials!")


def student_menu(student, users, grades, eca, passwords):
    while True:
        print("\n===== STUDENT MENU =====")
        print("1. View Profile, Grades and ECA")
        print("2. View Grades")
        print("3. View ECA")
        print("4. Update username")
        print("5. Logout")

        choice = input("Choose: ")

        if choice == "1":
            student.display()
            student.view_grades()
            student.view_eca()

        elif choice == "2":
            student.view_grades()

        elif choice == "3":
            student.view_eca()

        elif choice == "4":
            new_name = input("Enter New Name: ")
            student.update_name(new_name, users, passwords)

        elif choice == "5":
            break


def admin_menu(admin, users, passwords, grades, eca):
    while True:
        print("\n===== ADMIN MENU =====")
        print("1. Add User")
        print("2. Update Grades")
        print("3. Update ECA")
        print("4. Delete User")
        print("5. Generate Insights")
        print("6. Visualization Dashboard")
        print("7. Logout")

        choice = input("Choose: ")

        if choice == "1":
            admin.add_user(users, passwords, grades, eca)

        elif choice == "2":
            admin.update_student_grades(grades)

        elif choice == "3":
            admin.update_eca(eca)

        elif choice == "4":
            admin.delete_user(users, passwords, grades, eca)

        elif choice == "5":
            admin.generate_insights(users, grades, eca)

        elif choice == "6":
            admin.visualize_data(grades, eca, users)

        elif choice == "7":
            break


def main():
    initialize_files()

    users = load_users()
    passwords = load_passwords()
    grades = load_grades()
    eca = load_eca()

    print("===== Welcome to the STUDENT PROFILE MANAGEMENT SYSTEM  =====")

    uid, role, name = login(passwords, users)

    if role == "admin":
        admin = Admin(uid, name, role)
        admin_menu(admin, users, passwords, grades, eca)

    else:
        student = Student(uid, name, role, grades.get(uid), eca.get(uid))
        student_menu(student, users, grades, eca, passwords)


if __name__ == "__main__":
    main()