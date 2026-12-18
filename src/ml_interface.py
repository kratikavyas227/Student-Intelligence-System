
import tkinter as tk
from tkinter import ttk, messagebox

import prediction

BG = "#F1F5F9"
NAVY = "#172554"
BLUE = "#2563EB"
WHITE = "#FFFFFF"


def show_prediction(parent):

    for widget in parent.winfo_children():
        widget.destroy()

    prediction.create_history_table()

    heading = tk.Label(
        parent,
        text="Student Performance Prediction",
        font=("Arial", 22, "bold"),
        bg=BG,
        fg=NAVY
    )

    heading.pack(anchor="w", pady=15)

    # INPUT FORM
    form = tk.Frame(
        parent,
        bg=WHITE,
        padx=30,
        pady=20
    )

    form.pack(fill="x", pady=10)

    tk.Label(
        form,
        text="Enter Student Information",
        font=("Arial", 16, "bold"),
        bg=WHITE,
        fg=NAVY
    ).pack(anchor="w", pady=(0, 15))

    fields = [
        ("Study Hours Per Day", "5"),
        ("Attendance Percentage", "85"),
        ("Previous Marks", "75")
    ]

    entries = {}

    for field, default in fields:

        tk.Label(
            form,
            text=field,
            font=("Arial", 11, "bold"),
            bg=WHITE,
            fg=NAVY
        ).pack(anchor="w", pady=(8, 3))

        entry = tk.Entry(
            form,
            font=("Arial", 12),
            width=35
        )

        entry.insert(0, default)
        entry.pack(anchor="w", pady=3)

        entries[field] = entry

    result_label = tk.Label(
        form,
        text="Your prediction will appear here.",
        font=("Arial", 15, "bold"),
        bg=WHITE,
        fg=BLUE
    )

    result_label.pack(anchor="w", pady=20)

    # HISTORY TABLE
    history_frame = tk.Frame(parent, bg=BG)
    history_frame.pack(
        fill="both",
        expand=True,
        pady=10
    )

    tk.Label(
        history_frame,
        text="Prediction History",
        font=("Arial", 16, "bold"),
        bg=BG,
        fg=NAVY
    ).pack(anchor="w", pady=8)

    columns = (
        "ID",
        "Study Hours",
        "Attendance",
        "Previous Marks",
        "Predicted Marks",
        "Date"
    )

    table = ttk.Treeview(
        history_frame,
        columns=columns,
        show="headings",
        height=7
    )

    for column in columns:
        table.heading(column, text=column)
        table.column(
            column,
            width=125,
            anchor="center"
        )

    scrollbar = ttk.Scrollbar(
        history_frame,
        orient="vertical",
        command=table.yview
    )

    table.configure(yscrollcommand=scrollbar.set)

    table.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    def refresh_history():

        for item in table.get_children():
            table.delete(item)

        records = prediction.get_prediction_history()

        for record in records:
            table.insert(
                "",
                "end",
                values=record
            )

    def run_prediction():

        try:

            study_hours = float(
                entries["Study Hours Per Day"].get()
            )

            attendance = float(
                entries["Attendance Percentage"].get()
            )

            previous_marks = float(
                entries["Previous Marks"].get()
            )

            if not 0 <= study_hours <= 24:
                raise ValueError(
                    "Study hours must be between 0 and 24."
                )

            if not 0 <= attendance <= 100:
                raise ValueError(
                    "Attendance must be between 0 and 100."
                )

            if not 0 <= previous_marks <= 100:
                raise ValueError(
                    "Previous marks must be between 0 and 100."
                )

            result = prediction.predict_performance(
                study_hours,
                attendance,
                previous_marks
            )

            prediction.save_prediction(
                study_hours,
                attendance,
                previous_marks,
                result
            )

            if result >= 75:
                category = "High predicted performance"
            elif result >= 50:
                category = "Moderate predicted performance"
            elif result >= 40:
                category = "Developing performance"
            else:
                category = "Needs academic support"

            result_label.config(
                text=(
                    f"Predicted Marks: {result}/100\n"
                    f"Category: {category}"
                ),
                fg=BLUE
            )

            refresh_history()

        except ValueError as error:

            messagebox.showerror(
                "Invalid Input",
                str(error)
            )

        except Exception as error:

            messagebox.showerror(
                "Prediction Error",
                str(error)
            )

    tk.Button(
        form,
        text="PREDICT PERFORMANCE",
        command=run_prediction,
        bg=BLUE,
        fg=WHITE,
        font=("Arial", 11, "bold"),
        padx=20,
        pady=12,
        relief="flat"
    ).pack(anchor="w", pady=10)

    tk.Label(
        parent,
        text=(
            "Prototype model trained using synthetic demonstration data. "
            "Predictions are not validated academic assessments."
        ),
        font=("Arial", 9),
        bg=BG,
        fg="#64748B",
        wraplength=850
    ).pack(anchor="w", pady=8)

    refresh_history()

