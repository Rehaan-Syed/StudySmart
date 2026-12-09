
from pathlib import Path

import joblib
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


DATA_PATH = Path("data/training_data.csv")
MODEL_DIR = Path("models")
MODEL_PATH = MODEL_DIR / "performance_model.joblib"

FEATURES = [
    "study_hours",
    "previous_score",
    "previous_average",
    "previous_attempts"
]

TARGET = "future_score"


def load_training_data():
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            "Training data not found. Run the dataset generation step first."
        )

    return pd.read_csv(DATA_PATH)


def train_and_evaluate_model(data):
    X = data[FEATURES]
    y = data[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42
    )

    model = RandomForestRegressor(
        n_estimators=200,
        random_state=42,
        min_samples_leaf=2
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)
    rmse = np.sqrt(mean_squared_error(y_test, predictions))
    r2 = r2_score(y_test, predictions)

    return model, mae, rmse, r2


def save_model(model):
    MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    print(f"\nModel saved successfully at: {MODEL_PATH}")


if __name__ == "__main__":
    print("\n========== STUDYSMART ML MODEL ==========\n")

    training_data = load_training_data()

    print("Training dataset loaded.")
    print("Number of records:", len(training_data))

    model, mae, rmse, r2 = train_and_evaluate_model(training_data)

    print("\n========== MODEL EVALUATION ==========")
    print(f"Mean Absolute Error (MAE): {mae:.2f}")
    print(f"Root Mean Squared Error (RMSE): {rmse:.2f}")
    print(f"R² Score: {r2:.3f}")

    save_model(model)

    print("\nModel training completed!")
