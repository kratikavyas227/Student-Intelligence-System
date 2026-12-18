
import os
import sqlite3
import pandas as pd
from tkinter import filedialog, messagebox

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DB_PATH = os.path.join(
    BASE_DIR, "database", "students.db"
)


def export_students():

    conn = sqlite3.connect(DB_PATH)

    query = """
        SELECT
            student_id AS Student_ID,
            name AS Student_Name,
            age AS Age,
            gender AS Gender,
            department AS Department,
            semester AS Semester,
            attendance AS Attendance,
            marks AS Average_Marks
        FROM students
    """

    df = pd.read_sql_query(query, conn)
    conn.close()

    if df.empty:
        messagebox.showwarning(
            "No Data",
            "No student records available."
        )
        return

    path = filedialog.asksaveasfilename(
        defaultextension=".xlsx",
        filetypes=[("Excel Workbook", "*.xlsx")],
        initialfile="Student_Records.xlsx"
    )

    if not path:
        return

    df.to_excel(path, index=False)

    messagebox.showinfo(
        "Export Successful",
        "Student records exported successfully!"
    )


def export_predictions():

    conn = sqlite3.connect(DB_PATH)

    query = """
        SELECT
            id AS Prediction_ID,
            study_hours AS Study_Hours,
            attendance AS Attendance,
            previous_marks AS Previous_Marks,
            predicted_marks AS Predicted_Marks,
            prediction_date AS Prediction_Date
        FROM prediction_history
    """

    try:
        df = pd.read_sql_query(query, conn)
    except sqlite3.Error as error:
        conn.close()
        messagebox.showerror("Export Error", str(error))
        return

    conn.close()

    if df.empty:
        messagebox.showwarning(
            "No Data",
            "No prediction history available."
        )
        return

    path = filedialog.asksaveasfilename(
        defaultextension=".xlsx",
        filetypes=[("Excel Workbook", "*.xlsx")],
        initialfile="Prediction_History.xlsx"
    )

    if not path:
        return

    df.to_excel(path, index=False)

    messagebox.showinfo(
        "Export Successful",
        "Prediction history exported successfully!"
    )
