import json
from datetime import datetime

from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default="staff")  # admin | staff
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    predictions = db.relationship("Prediction", backref="user", lazy=True)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def __repr__(self) -> str:
        return f"<User {self.username}>"


class Prediction(db.Model):
    __tablename__ = "predictions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    # ── Input features ──────────────────────────────────────────────────────
    lead_time = db.Column(db.Integer, nullable=False)
    adr = db.Column(db.Float, nullable=False)
    adults = db.Column(db.Integer, nullable=False)
    children = db.Column(db.Integer, nullable=False, default=0)
    stays_in_week_nights = db.Column(db.Integer, nullable=False)
    stays_in_weekend_nights = db.Column(db.Integer, nullable=False)
    previous_cancellations = db.Column(db.Integer, nullable=False, default=0)
    booking_changes = db.Column(db.Integer, nullable=False, default=0)
    required_car_parking_spaces = db.Column(db.Integer, nullable=False, default=0)
    total_of_special_requests = db.Column(db.Integer, nullable=False, default=0)
    deposit_type = db.Column(db.Integer, nullable=False, default=0)  # 0/1/2

    # ── Output ──────────────────────────────────────────────────────────────
    churn_probability = db.Column(db.Float, nullable=False)
    risk_level = db.Column(db.String(20), nullable=False)          # High / Medium / Low
    recommendations = db.Column(db.Text, nullable=False, default="[]")  # JSON list

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # ── Helpers ─────────────────────────────────────────────────────────────
    @property
    def total_nights(self) -> int:
        return self.stays_in_week_nights + self.stays_in_weekend_nights

    def get_recommendations(self) -> list:
        return json.loads(self.recommendations)

    def set_recommendations(self, items: list) -> None:
        self.recommendations = json.dumps(items)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "lead_time": self.lead_time,
            "adr": self.adr,
            "adults": self.adults,
            "children": self.children,
            "stays_in_week_nights": self.stays_in_week_nights,
            "stays_in_weekend_nights": self.stays_in_weekend_nights,
            "total_nights": self.total_nights,
            "previous_cancellations": self.previous_cancellations,
            "booking_changes": self.booking_changes,
            "required_car_parking_spaces": self.required_car_parking_spaces,
            "total_of_special_requests": self.total_of_special_requests,
            "deposit_type": self.deposit_type,
            "churn_probability": round(self.churn_probability * 100, 1),
            "risk_level": self.risk_level,
            "recommendations": self.get_recommendations(),
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M"),
            "user": self.user.username,
        }

    def __repr__(self) -> str:
        return f"<Prediction id={self.id} risk={self.risk_level} prob={self.churn_probability:.2f}>"
