
import tkinter as tk
import pandas as pd
import matplotlib

matplotlib.use("TkAgg")

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import database

BG = "#F1F5F9"
NAVY = "#172554"
BLUE = "#2563EB"
WHITE = "#FFFFFF"


def show_analytics(parent):

    for widget in parent.winfo_children():
        widget.destroy()

    records = database.get_students()

    if not records:
        tk.Label(
            parent,
            text="No student data available.\nPlease register students first.",
            font=("Arial", 17, "bold"),
            bg=BG,
            fg=NAVY
        ).pack(pady=100)
        return

    columns = [
        "Student ID", "Name", "Age", "Gender",
        "Department", "Semester", "Attendance", "Marks"
    ]

    df = pd.DataFrame(records, columns=columns)

    total = len(df)
    avg_marks = df["Marks"].mean()
    avg_attendance = df["Attendance"].mean()
    pass_rate = (df["Marks"] >= 40).mean() * 100

    # METRIC CARDS
    metrics = [
        ("TOTAL STUDENTS", str(total)),
        ("AVERAGE MARKS", f"{avg_marks:.2f}%"),
        ("AVERAGE ATTENDANCE", f"{avg_attendance:.2f}%"),
        ("PASS RATE", f"{pass_rate:.2f}%")
    ]

    card_frame = tk.Frame(parent, bg=BG)
    card_frame.pack(fill="x", pady=15)

    for title, value in metrics:

        card = tk.Frame(
            card_frame,
            bg=WHITE,
            highlightbackground="#CBD5E1",
            highlightthickness=1
        )

        card.pack(
            side="left",
            expand=True,
            fill="both",
            padx=6
        )

        tk.Label(
            card,
            text=title,
            font=("Arial", 9, "bold"),
            bg=WHITE,
            fg="#64748B"
        ).pack(pady=(20, 8))

        tk.Label(
            card,
            text=value,
            font=("Arial", 19, "bold"),
            bg=WHITE,
            fg=BLUE
        ).pack(pady=(0, 20))

    # CHARTS
    figure = Figure(
        figsize=(11, 6),
        dpi=90,
        facecolor=WHITE
    )

    # Chart 1
    ax1 = figure.add_subplot(221)

    department_counts = df["Department"].value_counts()

    ax1.bar(
        department_counts.index,
        department_counts.values
    )

    ax1.set_title("Students by Department")
    ax1.set_ylabel("Number of Students")
    ax1.tick_params(axis="x", rotation=25)

    # Chart 2
    ax2 = figure.add_subplot(222)

    ax2.hist(
        df["Marks"],
        bins=10,
        edgecolor="black"
    )

    ax2.set_title("Marks Distribution")
    ax2.set_xlabel("Marks")
    ax2.set_ylabel("Students")

    # Chart 3
    ax3 = figure.add_subplot(223)

    ax3.scatter(
        df["Attendance"],
        df["Marks"]
    )

    ax3.set_title("Attendance vs Marks")
    ax3.set_xlabel("Attendance (%)")
    ax3.set_ylabel("Marks (%)")

    # Chart 4
    ax4 = figure.add_subplot(224)

    department_average = (
        df.groupby("Department")["Marks"].mean()
    )

    ax4.barh(
        department_average.index,
        department_average.values
    )

    ax4.set_title("Average Marks by Department")
    ax4.set_xlabel("Average Marks")

    figure.tight_layout(pad=3)

    chart_frame = tk.Frame(parent, bg=WHITE)
    chart_frame.pack(fill="both", expand=True, pady=15)

    canvas = FigureCanvasTkAgg(
        figure,
        master=chart_frame
    )

    canvas.draw()

    canvas.get_tk_widget().pack(
        fill="both",
        expand=True
    )

    tk.Label(
        parent,
        text=(
            f"Students: {total}  |  "
            f"Average Marks: {avg_marks:.2f}%  |  "
            f"Pass Rate: {pass_rate:.2f}%"
        ),
        font=("Arial", 10, "bold"),
        bg=BG,
        fg=NAVY
    ).pack(pady=10)
