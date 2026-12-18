
import os
import sqlite3
from tkinter import filedialog, messagebox

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

DB_PATH = os.path.join(
    BASE_DIR,
    "database",
    "students.db"
)


def generate_student_report():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT student_id, name, age, gender,
               department, semester, attendance, marks
        FROM students
        ORDER BY name
    """)

    students = cursor.fetchall()
    conn.close()

    if not students:
        messagebox.showwarning(
            "No Data",
            "Please add student records first."
        )
        return

    student_ids = [
        f"{student[0]} - {student[1]}"
        for student in students
    ]

    selected = filedialog.asksaveasfilename(
        defaultextension=".pdf",
        filetypes=[("PDF Files", "*.pdf")],
        initialfile="Student_Performance_Report.pdf"
    )

    if not selected:
        return

    try:
        document = SimpleDocTemplate(
            selected,
            pagesize=A4,
            rightMargin=40,
            leftMargin=40,
            topMargin=40,
            bottomMargin=40
        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Title"],
            fontSize=21,
            textColor=colors.HexColor("#14213D"),
            alignment=TA_CENTER,
            spaceAfter=15
        )

        subtitle_style = ParagraphStyle(
            "Subtitle",
            parent=styles["Normal"],
            fontSize=10,
            textColor=colors.HexColor("#64748B"),
            alignment=TA_CENTER
        )

        story = []

        story.append(
            Paragraph(
                "STUDENT INTELLIGENCE SYSTEM",
                title_style
            )
        )

        story.append(
            Paragraph(
                "Academic Performance Report",
                subtitle_style
            )
        )

        story.append(Spacer(1, 25))

        total = len(students)

        average_marks = sum(
            float(s[7] or 0) for s in students
        ) / total

        average_attendance = sum(
            float(s[6] or 0) for s in students
        ) / total

        passed = sum(
            1 for s in students
            if float(s[7] or 0) >= 40
        )

        pass_rate = (passed / total) * 100

        summary_data = [
            ["Total Students", "Average Marks",
             "Average Attendance", "Pass Rate"],

            [
                str(total),
                f"{average_marks:.2f}",
                f"{average_attendance:.2f}%",
                f"{pass_rate:.2f}%"
            ]
        ]

        summary_table = Table(
            summary_data,
            colWidths=[125, 125, 125, 125]
        )

        summary_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0),
                 colors.HexColor("#14213D")),

                ("TEXTCOLOR", (0, 0), (-1, 0),
                 colors.white),

                ("BACKGROUND", (0, 1), (-1, 1),
                 colors.HexColor("#EAF1FF")),

                ("TEXTCOLOR", (0, 1), (-1, 1),
                 colors.HexColor("#14213D")),

                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
                ("TOPPADDING", (0, 0), (-1, -1), 12),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey)
            ])
        )

        story.append(summary_table)
        story.append(Spacer(1, 25))

        story.append(
            Paragraph(
                "Student Performance Details",
                styles["Heading2"]
            )
        )

        story.append(Spacer(1, 10))

        table_data = [[
            "Student ID",
            "Name",
            "Department",
            "Semester",
            "Attendance",
            "Marks",
            "Status"
        ]]

        for student in students:

            marks = float(student[7] or 0)

            status = "Pass" if marks >= 40 else "Below 40"

            table_data.append([
                str(student[0]),
                str(student[1]),
                str(student[4]),
                str(student[5]),
                f"{float(student[6] or 0):.1f}%",
                f"{marks:.1f}",
                status
            ])

        details_table = Table(
            table_data,
            repeatRows=1,
            colWidths=[65, 85, 105, 45, 65, 45, 65]
        )

        details_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0),
                 colors.HexColor("#2563EB")),

                ("TEXTCOLOR", (0, 0), (-1, 0),
                 colors.white),

                ("FONTNAME", (0, 0), (-1, 0),
                 "Helvetica-Bold"),

                ("FONTSIZE", (0, 0), (-1, -1), 7),

                ("ALIGN", (0, 0), (-1, -1), "CENTER"),

                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),

                ("ROWBACKGROUNDS", (0, 1), (-1, -1),
                 [colors.white, colors.HexColor("#F1F5F9")]),

                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

                ("TOPPADDING", (0, 0), (-1, -1), 8),

                ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
            ])
        )

        story.append(details_table)
        story.append(Spacer(1, 25))

        story.append(
            Paragraph(
                "Note: Pass status uses a demonstration threshold "
                "of 40 marks out of 100. This threshold should be "
                "adjusted to the institution's actual grading policy.",
                styles["Italic"]
            )
        )

        document.build(story)

        messagebox.showinfo(
            "PDF Generated",
            "Student performance PDF created successfully!"
        )

    except Exception as error:
        messagebox.showerror(
            "PDF Export Error",
            str(error)
        )
