import os
from collections import Counter

from flask import Blueprint, jsonify, render_template
from flask_login import login_required

from config import Config
from database.models import Prediction

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
@login_required
def index():
    return render_template("dashboard.html")


@dashboard_bp.route("/api/stats")
@login_required
def api_stats():
    """Summary KPI cards."""
    all_preds = Prediction.query.all()
    total = len(all_preds)
    if total == 0:
        return jsonify({
            "total": 0, "high": 0, "medium": 0, "low": 0, "avg_probability": 0
        })

    risk_counts = Counter(p.risk_level for p in all_preds)
    avg_prob = sum(p.churn_probability for p in all_preds) / total

    return jsonify({
        "total": total,
        "high": risk_counts.get("High Risk", 0),
        "medium": risk_counts.get("Medium Risk", 0),
        "low": risk_counts.get("Low Risk", 0),
        "avg_probability": round(avg_prob * 100, 1),
    })


@dashboard_bp.route("/api/risk-distribution")
@login_required
def api_risk_distribution():
    """Pie chart data — risk level breakdown."""
    all_preds = Prediction.query.all()
    risk_counts = Counter(p.risk_level for p in all_preds)
    return jsonify({
        "labels": ["High Risk", "Medium Risk", "Low Risk"],
        "values": [
            risk_counts.get("High Risk", 0),
            risk_counts.get("Medium Risk", 0),
            risk_counts.get("Low Risk", 0),
        ],
    })


@dashboard_bp.route("/api/churn-trend")
@login_required
def api_churn_trend():
    """Line chart — average churn probability per day (last 30 predictions)."""
    preds = (
        Prediction.query
        .order_by(Prediction.created_at.asc())
        .limit(100)
        .all()
    )
    dates = [p.created_at.strftime("%Y-%m-%d %H:%M") for p in preds]
    probs = [round(p.churn_probability * 100, 1) for p in preds]
    return jsonify({"dates": dates, "probabilities": probs})


@dashboard_bp.route("/api/feature-importance")
@login_required
def api_feature_importance():
    """Bar chart — feature importance from the trained model."""
    if not os.path.exists(Config.MODEL_PATH):
        return jsonify({"features": [], "importance": []})

    from ml.predictor import ChurnPredictor
    predictor = ChurnPredictor(Config.MODEL_PATH)
    fi = predictor.feature_importance()

    readable = {
        "total_number_of_nights": "Total Nights",
        "lead_time": "Lead Time",
        "adr": "Avg Daily Rate",
        "adults": "Adults",
        "children": "Children",
        "stays_in_week_nights": "Week Nights",
        "stays_in_weekend_nights": "Weekend Nights",
        "previous_cancellations": "Prev. Cancellations",
        "booking_changes": "Booking Changes",
        "required_car_parking_spaces": "Parking Spaces",
        "total_of_special_requests": "Special Requests",
        "deposit_type": "Deposit Type",
    }

    return jsonify({
        "features": [readable.get(k, k) for k in fi],
        "importance": [round(v * 100, 2) for v in fi.values()],
    })
