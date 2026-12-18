
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import hashlib
import os

import database
import analytics
import ml_interface
import export_data
import pdf_report


# ================= COLORS =================

NAVY = "#14213D"
BLUE = "#2563EB"
BG = "#F3F6FB"
WHITE = "#FFFFFF"
GREEN = "#15803D"
RED = "#DC2626"
PURPLE = "#7C3AED"

database.create_database()

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "students.db")

current_user = None
current_role = None


# ================= AUTH DATABASE =================

def create_auth_table():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def hash_password(password):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        b"StudentIntelligenceSalt",
        200000
    ).hex()


def register_user(username, password):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]

    role = "Admin" if user_count == 0 else "Faculty"

    try:
        cursor.execute("""
            INSERT INTO users (username, password_hash, role)
            VALUES (?, ?, ?)
        """, (username, hash_password(password), role))

        conn.commit()
        return role

    except sqlite3.IntegrityError:
        return None

    finally:
        conn.close()


def verify_login(username, password):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT username, password_hash, role
        FROM users
        WHERE username = ?
    """, (username,))

    result = cursor.fetchone()
    conn.close()

    if result and result[1] == hash_password(password):
        return result[0], result[2]

    return None


create_auth_table()


# ================= LOGIN WINDOW =================

login_root = tk.Tk()
login_root.title("Student Intelligence System - Login")
login_root.geometry("500x570")
login_root.configure(bg=BG)
login_root.resizable(False, False)


def clear_login():
    for widget in login_root.winfo_children():
        widget.destroy()


def show_login():

    clear_login()

    tk.Label(
        login_root,
        text="STUDENT INTELLIGENCE",
        font=("Arial", 21, "bold"),
        bg=BG,
        fg=NAVY
    ).pack(pady=(55, 8))

    tk.Label(
        login_root,
        text="ADMIN & FACULTY PORTAL",
        font=("Arial", 11),
        bg=BG,
        fg="#64748B"
    ).pack(pady=5)

    card = tk.Frame(login_root, bg=WHITE, padx=35, pady=30)
    card.pack(fill="x", padx=45, pady=30)

    tk.Label(
        card,
        text="Login",
        font=("Arial", 19, "bold"),
        bg=WHITE,
        fg=NAVY
    ).pack(pady=10)

    tk.Label(
        card,
        text="Username",
        bg=WHITE,
        font=("Arial", 10, "bold")
    ).pack(anchor="w", pady=(12, 4))

    username = tk.Entry(card, font=("Arial", 12))
    username.pack(fill="x", ipady=7)

    tk.Label(
        card,
        text="Password",
        bg=WHITE,
        font=("Arial", 10, "bold")
    ).pack(anchor="w", pady=(15, 4))

    password = tk.Entry(card, font=("Arial", 12), show="*")
    password.pack(fill="x", ipady=7)

    def login():

        global current_user, current_role

        user = username.get().strip()
        pwd = password.get()

        if not user or not pwd:
            messagebox.showwarning(
                "Missing Information",
                "Enter username and password."
            )
            return

        result = verify_login(user, pwd)

        if result:

            current_user, current_role = result

            login_root.destroy()
            launch_application()

        else:

            messagebox.showerror(
                "Login Failed",
                "Incorrect username or password."
            )

    tk.Button(
        card,
        text="LOGIN",
        command=login,
        bg=BLUE,
        fg=WHITE,
        font=("Arial", 11, "bold"),
        pady=11
    ).pack(fill="x", pady=20)

    tk.Button(
        card,
        text="Create New Account",
        command=show_register,
        bg=WHITE,
        fg=BLUE,
        relief="flat",
        font=("Arial", 10, "bold")
    ).pack()

    tk.Label(
        login_root,
        text="Secure Academic Management Portal",
        bg=BG,
        fg="#64748B",
        font=("Arial", 9)
    ).pack(pady=5)


# ================= REGISTRATION =================

def show_register():

    clear_login()

    tk.Label(
        login_root,
        text="CREATE ACCOUNT",
        font=("Arial", 21, "bold"),
        bg=BG,
        fg=NAVY
    ).pack(pady=35)

    card = tk.Frame(login_root, bg=WHITE, padx=35, pady=25)
    card.pack(fill="x", padx=45)

    tk.Label(
        card,
        text="Username",
        bg=WHITE,
        font=("Arial", 10, "bold")
    ).pack(anchor="w", pady=5)

    username = tk.Entry(card, font=("Arial", 12))
    username.pack(fill="x", ipady=6)

    tk.Label(
        card,
        text="Password",
        bg=WHITE,
        font=("Arial", 10, "bold")
    ).pack(anchor="w", pady=(12, 5))

    password = tk.Entry(card, font=("Arial", 12), show="*")
    password.pack(fill="x", ipady=6)

    tk.Label(
        card,
        text="Confirm Password",
        bg=WHITE,
        font=("Arial", 10, "bold")
    ).pack(anchor="w", pady=(12, 5))

    confirm = tk.Entry(card, font=("Arial", 12), show="*")
    confirm.pack(fill="x", ipady=6)

    def register():

        user = username.get().strip()
        pwd = password.get()
        confirm_pwd = confirm.get()

        if not user or not pwd or not confirm_pwd:
            messagebox.showwarning(
                "Missing Information",
                "Complete all fields."
            )
            return

        if len(user) < 3:
            messagebox.showwarning(
                "Invalid Username",
                "Username must have at least 3 characters."
            )
            return

        if len(pwd) < 8:
            messagebox.showwarning(
                "Weak Password",
                "Password must have at least 8 characters."
            )
            return

        if pwd != confirm_pwd:
            messagebox.showerror(
                "Password Error",
                "Passwords do not match."
            )
            return

        role = register_user(user, pwd)

        if role:

            messagebox.showinfo(
                "Registration Successful",
                f"Account created successfully!\nYour role: {role}"
            )

            show_login()

        else:

            messagebox.showerror(
                "Registration Failed",
                "This username already exists."
            )

    tk.Button(
        card,
        text="REGISTER",
        command=register,
        bg=GREEN,
        fg=WHITE,
        font=("Arial", 11, "bold"),
        pady=11
    ).pack(fill="x", pady=20)

    tk.Button(
        card,
        text="Back to Login",
        command=show_login,
        bg=WHITE,
        fg=BLUE,
        relief="flat"
    ).pack()


# ================= MAIN APPLICATION =================

def launch_application():

    root = tk.Tk()
    root.title("Student Intelligence System")
    root.geometry("1250x750")
    root.minsize(1000, 650)
    root.configure(bg=BG)

    sidebar = tk.Frame(root, bg=NAVY, width=230)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    main_area = tk.Frame(root, bg=BG)
    main_area.pack(side="right", fill="both", expand=True)

    header = tk.Frame(main_area, bg=WHITE, height=70)
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(
        header,
        text="STUDENT INTELLIGENCE SYSTEM",
        font=("Arial", 16, "bold"),
        bg=WHITE,
        fg=NAVY
    ).pack(side="left", padx=20, pady=20)

    tk.Label(
        header,
        text=f"{current_user} | {current_role}",
        font=("Arial", 10, "bold"),
        bg=WHITE,
        fg=GREEN
    ).pack(side="right", padx=20)

    dashboard = tk.Frame(main_area, bg=BG)
    dashboard.pack(fill="both", expand=True, padx=20, pady=20)

    # ================= HELPERS =================

    def clear_dashboard():
        for widget in dashboard.winfo_children():
            widget.destroy()

    def heading(title, subtitle=""):
        tk.Label(
            dashboard,
            text=title,
            font=("Arial", 23, "bold"),
            bg=BG,
            fg=NAVY
        ).pack(anchor="w", pady=5)

        if subtitle:
            tk.Label(
                dashboard,
                text=subtitle,
                bg=BG,
                fg="#64748B"
            ).pack(anchor="w", pady=(0, 15))

    def card(parent, title, value, color):
        frame = tk.Frame(parent, bg=WHITE, padx=20, pady=20)
        frame.pack(side="left", fill="both", expand=True, padx=8)

        tk.Label(
            frame,
            text=title,
            bg=WHITE,
            fg="#64748B"
        ).pack()

        tk.Label(
            frame,
            text=str(value),
            bg=WHITE,
            fg=color,
            font=("Arial", 24, "bold")
        ).pack(pady=8)

    # ================= DASHBOARD =================

    def show_dashboard():

        clear_dashboard()
        heading("Dashboard Overview", "Academic performance summary")

        records = database.get_students()
        total = len(records)

        if total:
            average = sum(float(r[7] or 0) for r in records) / total
            passed = sum(1 for r in records if float(r[7] or 0) >= 40)
            pass_rate = passed / total * 100
        else:
            average = 0
            pass_rate = 0

        cards = tk.Frame(dashboard, bg=BG)
        cards.pack(fill="x", pady=15)

        card(cards, "Total Students", total, BLUE)
        card(cards, "Average Marks", f"{average:.2f}", GREEN)
        card(cards, "Pass Rate", f"{pass_rate:.1f}%", PURPLE)

        tk.Label(
            dashboard,
            text="Welcome to the Student Intelligence System",
            bg=BG,
            fg=NAVY,
            font=("Arial", 17, "bold")
        ).pack(anchor="w", pady=30)

        tk.Label(
            dashboard,
            text="Manage student records, view analytics, predict performance "
                 "and export academic reports.",
            bg=BG,
            fg="#64748B",
            font=("Arial", 11)
        ).pack(anchor="w")

    # ================= ADD STUDENT =================

    def add_student():

        clear_dashboard()
        heading("Add New Student", "Enter academic information")

        form = tk.Frame(dashboard, bg=WHITE, padx=25, pady=20)
        form.pack(fill="x")

        fields = {}

        def entry_field(label, key):
            tk.Label(
                form,
                text=label,
                bg=WHITE,
                font=("Arial", 10, "bold")
            ).pack(anchor="w", pady=(7, 2))

            item = tk.Entry(form, font=("Arial", 11), width=45)
            item.pack(anchor="w", ipady=4)
            fields[key] = item

        def dropdown(label, key, values):
            tk.Label(
                form,
                text=label,
                bg=WHITE,
                font=("Arial", 10, "bold")
            ).pack(anchor="w", pady=(7, 2))

            item = ttk.Combobox(
                form,
                values=values,
                state="readonly",
                width=42
            )
            item.pack(anchor="w", ipady=3)
            fields[key] = item

        entry_field("Student ID", "Student ID")
        entry_field("Student Name", "Student Name")
        entry_field("Age", "Age")

        dropdown("Gender", "Gender", ["Male", "Female", "Other"])

        dropdown(
            "Department",
            "Department",
            [
                "Computer Science",
                "Information Technology",
                "Mechanical",
                "Civil",
                "Electrical",
                "Electronics",
                "Computational Materials Engineering"
            ]
        )

        dropdown("Semester", "Semester", [str(i) for i in range(1, 9)])

        entry_field("Attendance (%)", "Attendance (%)")
        entry_field("Average Marks", "Average Marks")

        def save():

            try:
                data = {key: value.get().strip() for key, value in fields.items()}

                if any(value == "" for value in data.values()):
                    messagebox.showwarning("Missing Data", "Complete all fields.")
                    return

                age = int(data["Age"])
                semester = int(data["Semester"])
                attendance = float(data["Attendance (%)"])
                marks = float(data["Average Marks"])

                if age <= 0 or not 1 <= semester <= 8:
                    raise ValueError("Check age and semester.")

                if not 0 <= attendance <= 100 or not 0 <= marks <= 100:
                    raise ValueError("Attendance and marks must be 0 to 100.")

                database.add_student(data)

                messagebox.showinfo("Success", "Student added successfully.")
                show_dashboard()

            except sqlite3.IntegrityError:
                messagebox.showerror("Duplicate ID", "Student ID already exists.")

            except ValueError as error:
                messagebox.showerror("Invalid Input", str(error))

            except Exception as error:
                messagebox.showerror("Error", str(error))

        tk.Button(
            form,
            text="SAVE STUDENT",
            command=save,
            bg=BLUE,
            fg=WHITE,
            font=("Arial", 10, "bold"),
            padx=20,
            pady=10
        ).pack(anchor="w", pady=18)

    # ================= STUDENT RECORDS =================

    def show_records():

        clear_dashboard()
        heading("Student Records", "Search and manage student data")

        controls = tk.Frame(dashboard, bg=BG)
        controls.pack(fill="x", pady=10)

        search_var = tk.StringVar()
        dept_var = tk.StringVar(value="All Departments")

        tk.Label(controls, text="Search:", bg=BG).pack(side="left")

        search = tk.Entry(controls, textvariable=search_var, width=25)
        search.pack(side="left", padx=8, ipady=4)

        departments = [
            "All Departments",
            "Computer Science",
            "Information Technology",
            "Mechanical",
            "Civil",
            "Electrical",
            "Electronics",
            "Computational Materials Engineering"
        ]

        dept = ttk.Combobox(
            controls,
            textvariable=dept_var,
            values=departments,
            state="readonly",
            width=28
        )
        dept.pack(side="left", padx=8)

        table_frame = tk.Frame(dashboard, bg=WHITE)
        table_frame.pack(fill="both", expand=True)

        columns = (
            "ID", "Name", "Age", "Gender",
            "Department", "Semester", "Attendance", "Marks"
        )

        tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        for column in columns:
            tree.heading(column, text=column)
            tree.column(column, width=115, anchor="center")

        scroll = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=tree.yview
        )

        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        def load():

            for item in tree.get_children():
                tree.delete(item)

            for record in database.get_students():

                text = search_var.get().lower()
                selected_dept = dept_var.get()

                if text and text not in str(record[0]).lower() and text not in str(record[1]).lower():
                    continue

                if selected_dept != "All Departments" and record[4] != selected_dept:
                    continue

                tree.insert("", "end", values=record)

        def delete_student():

            if current_role != "Admin":
                messagebox.showerror("Access Denied", "Only Admin can delete records.")
                return

            selected = tree.selection()

            if not selected:
                messagebox.showwarning("Select Student", "Select a student first.")
                return

            values = tree.item(selected[0], "values")

            if not messagebox.askyesno("Confirm", f"Delete {values[0]}?"):
                return

            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()

            cursor.execute(
                "DELETE FROM students WHERE student_id=?",
                (values[0],)
            )

            conn.commit()
            conn.close()

            load()
            messagebox.showinfo("Deleted", "Student deleted.")

        def edit_student():

            selected = tree.selection()

            if not selected:
                messagebox.showwarning("Select Student", "Select a student first.")
                return

            values = tree.item(selected[0], "values")

            window = tk.Toplevel(root)
            window.title("Edit Student")
            window.geometry("400x580")

            labels = [
                "Name", "Age", "Gender", "Department",
                "Semester", "Attendance", "Marks"
            ]

            entries = {}

            for i, label in enumerate(labels):

                tk.Label(window, text=label).pack(anchor="w", padx=20, pady=(8, 2))

                item = tk.Entry(window)
                item.pack(fill="x", padx=20)
                item.insert(0, values[i + 1])
                entries[label] = item

            def update():

                try:
                    name = entries["Name"].get().strip()
                    age = int(entries["Age"].get())
                    gender = entries["Gender"].get().strip()
                    department = entries["Department"].get().strip()
                    semester = int(entries["Semester"].get())
                    attendance = float(entries["Attendance"].get())
                    marks = float(entries["Marks"].get())

                    if not name or not gender or not department:
                        raise ValueError("Complete all fields.")

                    if age <= 0 or not 1 <= semester <= 8:
                        raise ValueError("Invalid age or semester.")

                    if not 0 <= attendance <= 100 or not 0 <= marks <= 100:
                        raise ValueError("Attendance and marks must be 0 to 100.")

                    conn = sqlite3.connect(DB_PATH)
                    cursor = conn.cursor()

                    cursor.execute("""
                        UPDATE students
                        SET name=?, age=?, gender=?, department=?,
                            semester=?, attendance=?, marks=?
                        WHERE student_id=?
                    """, (
                        name, age, gender, department,
                        semester, attendance, marks, values[0]
                    ))

                    conn.commit()
                    conn.close()

                    window.destroy()
                    load()
                    messagebox.showinfo("Updated", "Student updated.")

                except Exception as error:
                    messagebox.showerror("Update Error", str(error))

            tk.Button(
                window,
                text="UPDATE",
                command=update,
                bg=BLUE,
                fg=WHITE
            ).pack(pady=15)

        search.bind("<KeyRelease>", lambda event: load())
        dept.bind("<<ComboboxSelected>>", lambda event: load())

        buttons = tk.Frame(dashboard, bg=BG)
        buttons.pack(fill="x", pady=10)

        tk.Button(
            buttons,
            text="EDIT SELECTED",
            command=edit_student,
            bg=BLUE,
            fg=WHITE,
            padx=15,
            pady=8
        ).pack(side="left", padx=5)

        if current_role == "Admin":
            tk.Button(
                buttons,
                text="DELETE SELECTED",
                command=delete_student,
                bg=RED,
                fg=WHITE,
                padx=15,
                pady=8
            ).pack(side="left", padx=5)

        tk.Button(
            buttons,
            text="REFRESH",
            command=load,
            bg=GREEN,
            fg=WHITE,
            padx=15,
            pady=8
        ).pack(side="left", padx=5)

        load()

    # ================= ANALYTICS =================

    def show_analytics():

        clear_dashboard()

        try:
            analytics.show_analytics(dashboard)
        except Exception as error:
            messagebox.showerror("Analytics Error", str(error))

    # ================= ML PREDICTION =================

    def show_prediction():

        clear_dashboard()

        try:
            ml_interface.show_prediction(dashboard)
        except Exception as error:
            messagebox.showerror("ML Error", str(error))

    # ================= EXPORT =================

    def show_settings():

        clear_dashboard()
        heading("Data Export Center", "Download academic reports")

        frame = tk.Frame(dashboard, bg=WHITE, padx=30, pady=25)
        frame.pack(fill="x")

        options = [
            (
                "Student Records - Excel",
                "Export all student information.",
                export_data.export_students,
                BLUE
            ),
            (
                "ML Prediction History - Excel",
                "Export machine learning prediction history.",
                export_data.export_predictions,
                GREEN
            ),
            (
                "Academic Performance - PDF",
                "Generate a PDF report for all students.",
                pdf_report.generate_student_report,
                PURPLE
            )
        ]

        for title, description, action, color in options:

            tk.Label(
                frame,
                text=title,
                bg=WHITE,
                fg=NAVY,
                font=("Arial", 13, "bold")
            ).pack(anchor="w", pady=(12, 3))

            tk.Label(
                frame,
                text=description,
                bg=WHITE,
                fg="#64748B"
            ).pack(anchor="w")

            tk.Button(
                frame,
                text="EXPORT",
                command=action,
                bg=color,
                fg=WHITE,
                padx=20,
                pady=9
            ).pack(anchor="w", pady=8)

    # ================= ADMIN USER MANAGEMENT =================

    def show_user_management():
        if current_role != "Admin":
            messagebox.showerror("Access Denied", "Only Admin can manage users.")
            return

        clear_dashboard()
        heading("User Management", "Create accounts and manage user roles")

        form = tk.Frame(dashboard, bg=WHITE, padx=20, pady=15)
        form.pack(fill="x", pady=(5, 15))

        tk.Label(
            form, text="Create Faculty Account",
            bg=WHITE, fg=NAVY, font=("Arial", 13, "bold")
        ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 10))

        tk.Label(form, text="Username", bg=WHITE).grid(row=1, column=0, sticky="w")
        username_entry = tk.Entry(form, width=22)
        username_entry.grid(row=2, column=0, padx=(0, 12), pady=5)

        tk.Label(form, text="Temporary Password", bg=WHITE).grid(row=1, column=1, sticky="w")
        password_entry = tk.Entry(form, width=22, show="*")
        password_entry.grid(row=2, column=1, padx=(0, 12), pady=5)

        def create_faculty():
            username = username_entry.get().strip()
            password = password_entry.get()

            if len(username) < 3:
                messagebox.showwarning("Invalid Username", "Username must have at least 3 characters.")
                return
            if len(password) < 8:
                messagebox.showwarning("Weak Password", "Password must have at least 8 characters.")
                return

            conn = sqlite3.connect(DB_PATH)
            try:
                conn.execute(
                    "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                    (username, hash_password(password), "Faculty")
                )
                conn.commit()
            except sqlite3.IntegrityError:
                messagebox.showerror("Duplicate Username", "This username already exists.")
                return
            finally:
                conn.close()

            username_entry.delete(0, "end")
            password_entry.delete(0, "end")
            load_users()
            messagebox.showinfo("Account Created", f"Faculty account '{username}' was created.")

        tk.Button(
            form, text="CREATE FACULTY", command=create_faculty,
            bg=BLUE, fg=WHITE, padx=15, pady=7
        ).grid(row=2, column=2, padx=5)

        table_frame = tk.Frame(dashboard, bg=WHITE)
        table_frame.pack(fill="both", expand=True)

        columns = ("Username", "Role")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
        tree.heading("Username", text="Username")
        tree.heading("Role", text="Role")
        tree.column("Username", width=300, anchor="w")
        tree.column("Role", width=180, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def load_users():
            for item in tree.get_children():
                tree.delete(item)

            conn = sqlite3.connect(DB_PATH)
            rows = conn.execute(
                "SELECT id, username, role FROM users ORDER BY username"
            ).fetchall()
            conn.close()

            for user_id, username, role in rows:
                tree.insert("", "end", iid=str(user_id), values=(username, role))

        def change_role():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Select User", "Select a user first.")
                return

            user_id = int(selected[0])
            username, old_role = tree.item(selected[0], "values")

            if username == current_user:
                messagebox.showwarning(
                    "Protected Account",
                    "You cannot change your own role while logged in."
                )
                return

            new_role = "Faculty" if old_role == "Admin" else "Admin"
            if not messagebox.askyesno(
                "Confirm Role Change",
                f"Change {username} from {old_role} to {new_role}?"
            ):
                return

            conn = sqlite3.connect(DB_PATH)
            conn.execute("UPDATE users SET role=? WHERE id=?", (new_role, user_id))
            conn.commit()
            conn.close()
            load_users()
            messagebox.showinfo("Role Updated", f"{username} is now {new_role}.")

        def delete_user():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Select User", "Select a user first.")
                return

            user_id = int(selected[0])
            username, role = tree.item(selected[0], "values")

            if username == current_user:
                messagebox.showwarning(
                    "Protected Account",
                    "You cannot delete the account currently logged in."
                )
                return

            if not messagebox.askyesno(
                "Confirm Deletion",
                f"Delete the account '{username}'? This cannot be undone."
            ):
                return

            conn = sqlite3.connect(DB_PATH)
            conn.execute("DELETE FROM users WHERE id=?", (user_id,))
            conn.commit()
            conn.close()
            load_users()
            messagebox.showinfo("Account Deleted", f"Account '{username}' was deleted.")

        actions = tk.Frame(dashboard, bg=BG)
        actions.pack(fill="x", pady=10)

        tk.Button(
            actions, text="CHANGE ROLE (ADMIN / FACULTY)",
            command=change_role, bg=PURPLE, fg=WHITE, padx=12, pady=8
        ).pack(side="left", padx=5)

        tk.Button(
            actions, text="DELETE SELECTED USER",
            command=delete_user, bg=RED, fg=WHITE, padx=12, pady=8
        ).pack(side="left", padx=5)

        tk.Button(
            actions, text="REFRESH",
            command=load_users, bg=GREEN, fg=WHITE, padx=12, pady=8
        ).pack(side="left", padx=5)

        load_users()

    # ================= NAVIGATION =================

    tk.Label(
        sidebar,
        text="STUDENT\nINTELLIGENCE",
        font=("Arial", 18, "bold"),
        bg=NAVY,
        fg=WHITE,
        justify="left"
    ).pack(pady=25, padx=15, anchor="w")

    def nav_button(title, action):
        tk.Button(
            sidebar,
            text=title,
            command=action,
            bg=NAVY,
            fg=WHITE,
            activebackground=BLUE,
            activeforeground=WHITE,
            relief="flat",
            anchor="w",
            padx=20,
            pady=13,
            font=("Arial", 11)
        ).pack(fill="x", padx=8, pady=3)

    nav_button("Dashboard", show_dashboard)
    nav_button("Add Student", add_student)
    nav_button("Student Records", show_records)
    nav_button("Analytics", show_analytics)
    nav_button("ML Prediction", show_prediction)
    nav_button("Settings / Export", show_settings)

    if current_role == "Admin":
        nav_button("User Management", show_user_management)

    def logout():

        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            root.destroy()
            os.execl(
                os.sys.executable,
                os.sys.executable,
                os.path.abspath(__file__)
            )

    tk.Button(
        sidebar,
        text="LOGOUT",
        command=logout,
        bg=RED,
        fg=WHITE,
        font=("Arial", 10, "bold"),
        padx=15,
        pady=10
    ).pack(side="bottom", fill="x", padx=12, pady=25)

    tk.Label(
        sidebar,
        text=f"Logged in: {current_role}",
        bg=NAVY,
        fg="#CBD5E1"
    ).pack(side="bottom", pady=5)

    show_dashboard()
    root.mainloop()


# ================= START =================

show_login()
login_root.mainloop()
