
import os
import sqlite3
import numpy as np
import joblib

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

MODEL_DIR = os.path.join(BASE_DIR, "models")
MODEL_PATH = os.path.join(
    MODEL_DIR, "student_performance_model.pkl"
)

DB_PATH = os.path.join(
    BASE_DIR, "database", "students.db"
)

os.makedirs(MODEL_DIR, exist_ok=True)


def train_model():

    np.random.seed(42)

    samples = 1000

    study_hours = np.random.uniform(0, 10, samples)
    attendance = np.random.uniform(40, 100, samples)
    previous_marks = np.random.uniform(20, 100, samples)

    noise = np.random.normal(0, 5, samples)

    final_marks = (
        0.35 * previous_marks
        + 2.5 * study_hours
        + 0.30 * attendance
        + noise
    )

    final_marks = np.clip(final_marks, 0, 100)

    X = np.column_stack((
        study_hours,
        attendance,
        previous_marks
    ))

    y = final_marks

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestRegressor(
        n_estimators=150,
        random_state=42
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)
    r2 = r2_score(y_test, predictions)

    joblib.dump(model, MODEL_PATH)

    return round(mae, 2), round(r2, 3)


def get_model():

    if not os.path.exists(MODEL_PATH):
        train_model()

    return joblib.load(MODEL_PATH)


def predict_performance(
    study_hours,
    attendance,
    previous_marks
):

    model = get_model()

    features = [[
        float(study_hours),
        float(attendance),
        float(previous_marks)
    ]]

    result = model.predict(features)[0]

    return round(float(np.clip(result, 0, 100)), 2)


def create_history_table():

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS prediction_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            study_hours REAL,
            attendance REAL,
            previous_marks REAL,
            predicted_marks REAL,
            prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


def save_prediction(
    study_hours,
    attendance,
    previous_marks,
    predicted_marks
):

    create_history_table()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO prediction_history (
            study_hours,
            attendance,
            previous_marks,
            predicted_marks
        )
        VALUES (?, ?, ?, ?)
    """, (
        study_hours,
        attendance,
        previous_marks,
        predicted_marks
    ))

    conn.commit()
    conn.close()


def get_prediction_history():

    create_history_table()

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            study_hours,
            attendance,
            previous_marks,
            predicted_marks,
            prediction_date
        FROM prediction_history
        ORDER BY id DESC
    """)

    records = cursor.fetchall()
    conn.close()

    return records


if __name__ == "__main__":

    create_history_table()

    mae, r2 = train_model()

    print("Model trained successfully!")
    print("Mean Absolute Error:", mae)
    print("R2 Score:", r2)

    result = predict_performance(5, 85, 75)

    print("Example predicted marks:", result)

    save_prediction(5, 85, 75, result)

    print("Prediction saved successfully!")
