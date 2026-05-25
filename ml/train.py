"""
Train the Random Forest churn-prediction model and persist it to disk.
Run standalone:  python -m ml.train
"""

import os

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

FEATURE_COLUMNS = [
    "total_number_of_nights",
    "lead_time",
    "adr",
    "adults",
    "children",
    "stays_in_week_nights",
    "stays_in_weekend_nights",
    "previous_cancellations",
    "booking_changes",
    "required_car_parking_spaces",
    "total_of_special_requests",
    "deposit_type",
]

TARGET_COLUMN = "is_canceled"

DEPOSIT_TYPE_MAP = {
    "No Deposit": 0,
    "Non Refund": 1,
    "Refundable": 2,
}


def prepare_data(csv_path: str) -> tuple:
    df = pd.read_csv(csv_path)

    df["stays_in_week_nights"] = df["stays_in_week_nights"].fillna(0)
    df["stays_in_weekend_nights"] = df["stays_in_weekend_nights"].fillna(0)
    df["children"] = df["children"].fillna(0)
    df["total_number_of_nights"] = (
        df["stays_in_week_nights"] + df["stays_in_weekend_nights"]
    )
    df["deposit_type"] = df["deposit_type"].map(DEPOSIT_TYPE_MAP)

    df = df[[TARGET_COLUMN, *FEATURE_COLUMNS]].dropna()

    X = df[FEATURE_COLUMNS]
    y = df[TARGET_COLUMN]
    return X, y


def train_and_save(
    csv_path: str,
    model_path: str,
    n_estimators: int = 200,
    random_state: int = 42,
) -> RandomForestClassifier:
    X, y = prepare_data(csv_path)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=random_state, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=n_estimators,
        random_state=random_state,
        class_weight="balanced",
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    joblib.dump(model, model_path)
    return model


if __name__ == "__main__":
    import sys
    from config import Config

    csv = sys.argv[1] if len(sys.argv) > 1 else Config.DATA_PATH
    out = sys.argv[2] if len(sys.argv) > 2 else Config.MODEL_PATH
    print(f"Training on {csv} -> {out}")
    train_and_save(csv, out)
    print("Done.")
