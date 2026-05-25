import os

from flask import Blueprint, current_app, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from config import Config
from database.models import Prediction, db

predict_bp = Blueprint("predict", __name__)

_predictor_instance = None


def _get_predictor():
    """Lazy-load and cache the ChurnPredictor — loads the model from disk only once."""
    global _predictor_instance
    if _predictor_instance is None:
        from ml.predictor import ChurnPredictor
        _predictor_instance = ChurnPredictor(Config.MODEL_PATH)
    return _predictor_instance


@predict_bp.route("/", methods=["GET"])
@login_required
def index():
    return render_template("predict.html")


@predict_bp.route("/api", methods=["POST"])
@login_required
def api_predict():
    """JSON endpoint — receives form data, returns prediction result."""
    data = request.get_json(force=True)

    if not os.path.exists(Config.MODEL_PATH):
        return jsonify({"error": "Model not trained yet. Place hotel_bookings.csv in data/ and restart."}), 503

    try:
        predictor = _get_predictor()
        result = predictor.predict(data)
    except (ValueError, KeyError) as exc:
        return jsonify({"error": str(exc)}), 400

    # Persist to database
    pred = Prediction(
        user_id=current_user.id,
        lead_time=int(data["lead_time"]),
        adr=float(data["adr"]),
        adults=int(data["adults"]),
        children=int(data.get("children", 0)),
        stays_in_week_nights=int(data["stays_in_week_nights"]),
        stays_in_weekend_nights=int(data["stays_in_weekend_nights"]),
        previous_cancellations=int(data.get("previous_cancellations", 0)),
        booking_changes=int(data.get("booking_changes", 0)),
        required_car_parking_spaces=int(data.get("required_car_parking_spaces", 0)),
        total_of_special_requests=int(data.get("total_of_special_requests", 0)),
        deposit_type=int(data["deposit_type"]),
        churn_probability=result["churn_probability"],
        risk_level=result["risk_level"],
    )
    pred.set_recommendations(result["recommendations"])
    db.session.add(pred)
    db.session.commit()

    return jsonify({
        "id": pred.id,
        "churn_probability": round(result["churn_probability"] * 100, 1),
        "risk_level": result["risk_level"],
        "recommendations": result["recommendations"],
    })


@predict_bp.route("/history")
@login_required
def history():
    query = Prediction.query
    if current_user.role != "admin":
        query = query.filter_by(user_id=current_user.id)
    predictions = query.order_by(Prediction.created_at.desc()).limit(200).all()
    return render_template("history.html", predictions=predictions)
