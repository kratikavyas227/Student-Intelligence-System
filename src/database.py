
import sqlite3
import os

# Find project directory
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

# Database location
DB_PATH = os.path.join(
    BASE_DIR,
    "database",
    "students.db"
)


def create_database():

    os.makedirs(
        os.path.dirname(DB_PATH),
        exist_ok=True
    )

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            department TEXT,
            semester INTEGER,
            attendance REAL,
            marks REAL
        )
    """)

    conn.commit()
    conn.close()


def add_student(data):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO students (
            student_id,
            name,
            age,
            gender,
            department,
            semester,
            attendance,
            marks
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["Student ID"],
        data["Student Name"],
        int(data["Age"]),
        data["Gender"],
        data["Department"],
        int(data["Semester"]),
        float(data["Attendance (%)"]),
        float(data["Average Marks"])
    ))

    conn.commit()
    conn.close()


def get_students():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT student_id, name, age, gender,
               department, semester, attendance, marks
        FROM students
        ORDER BY id DESC
    """)

    records = cursor.fetchall()

    conn.close()

    return records


def get_student_count():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM students"
    )

    count = cursor.fetchone()[0]

    conn.close()

    return count
