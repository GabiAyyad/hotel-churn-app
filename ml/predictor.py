"""
ChurnPredictor: loads the trained model and provides prediction +
risk segmentation + campaign recommendation logic.
"""

import joblib
import pandas as pd

from ml.train import DEPOSIT_TYPE_MAP, FEATURE_COLUMNS

# Risk thresholds
HIGH_RISK_THRESHOLD = 0.70
MEDIUM_RISK_THRESHOLD = 0.40

CAMPAIGN_RECOMMENDATIONS = {
    "High Risk": [
        "Offer a 25-30% discount on the next confirmed booking",
        "Enroll customer in the Loyalty Rewards Program immediately",
        "Send a personalized retention email with an exclusive deal",
        "Assign a dedicated customer service representative",
        "Provide a complimentary room upgrade to strengthen commitment",
        "Offer flexible / free cancellation policy to reduce anxiety",
    ],
    "Medium Risk": [
        "Send a promotional email with a 10-15% early-bird discount",
        "Offer a complimentary room upgrade if availability allows",
        "Provide flexible check-in / check-out as a value-add",
        "Run a satisfaction survey and follow up personally",
        "Award bonus loyalty points for a confirmed, non-cancelled stay",
        "Share upcoming hotel events or seasonal packages",
    ],
    "Low Risk": [
        "Send a thank-you message to reinforce the positive relationship",
        "Award loyalty points as a reward for the upcoming stay",
        "Offer optional premium add-ons (spa, dining, excursions)",
        "Request a post-stay review for reputation management",
        "Introduce the referral programme to expand the customer base",
    ],
}


class ChurnPredictor:
    def __init__(self, model_path: str):
        self._model = joblib.load(model_path)

    # ── Public API ─────────────────────────────────────────────────────────

    def predict(self, form_data: dict) -> dict:
        """
        Accept raw form data (strings / numbers), preprocess, run the model,
        and return a result dict ready to be stored in the DB / returned as JSON.
        """
        df = self._build_dataframe(form_data)
        probability = float(self._model.predict_proba(df)[0][1])
        risk_level = self._classify_risk(probability)

        return {
            "churn_probability": probability,
            "risk_level": risk_level,
            "recommendations": CAMPAIGN_RECOMMENDATIONS[risk_level],
        }

    def feature_importance(self) -> dict:
        """Return feature importance as {feature: importance} sorted descending."""
        importance = dict(
            zip(FEATURE_COLUMNS, self._model.feature_importances_)
        )
        return dict(sorted(importance.items(), key=lambda x: x[1], reverse=True))

    # ── Internals ──────────────────────────────────────────────────────────

    @staticmethod
    def _build_dataframe(data: dict) -> pd.DataFrame:
        row = {
            "lead_time": int(data["lead_time"]),
            "adr": float(data["adr"]),
            "adults": int(data["adults"]),
            "children": int(data.get("children", 0)),
            "stays_in_week_nights": int(data["stays_in_week_nights"]),
            "stays_in_weekend_nights": int(data["stays_in_weekend_nights"]),
            "previous_cancellations": int(data.get("previous_cancellations", 0)),
            "booking_changes": int(data.get("booking_changes", 0)),
            "required_car_parking_spaces": int(data.get("required_car_parking_spaces", 0)),
            "total_of_special_requests": int(data.get("total_of_special_requests", 0)),
            "deposit_type": int(data["deposit_type"]),
        }
        row["total_number_of_nights"] = (
            row["stays_in_week_nights"] + row["stays_in_weekend_nights"]
        )
        return pd.DataFrame([row])[FEATURE_COLUMNS]

    @staticmethod
    def _classify_risk(probability: float) -> str:
        if probability >= HIGH_RISK_THRESHOLD:
            return "High Risk"
        if probability >= MEDIUM_RISK_THRESHOLD:
            return "Medium Risk"
        return "Low Risk"
