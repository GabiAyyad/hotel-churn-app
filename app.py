import os
from flask import Flask, redirect, url_for
from flask_login import LoginManager
from config import Config
from database.models import db, User


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)

    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please log in to access this page."
    login_manager.login_message_category = "warning"

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    from routes.auth import auth_bp
    from routes.predict import predict_bp
    from routes.dashboard import dashboard_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(predict_bp, url_prefix="/predict")
    app.register_blueprint(dashboard_bp, url_prefix="/dashboard")

    with app.app_context():
        db.create_all()
        _seed_default_users()
        _ensure_model_trained()

    return app


def _seed_default_users():
    if not User.query.filter_by(username="admin").first():
        admin = User(username="admin", email="admin@hotel.com", role="admin")
        admin.set_password("admin123")
        db.session.add(admin)

    if not User.query.filter_by(username="staff").first():
        staff = User(username="staff", email="staff@hotel.com", role="staff")
        staff.set_password("staff123")
        db.session.add(staff)

    db.session.commit()


def _ensure_model_trained():
    model_path = Config.MODEL_PATH
    if not os.path.exists(model_path):
        data_path = Config.DATA_PATH
        if not os.path.exists(data_path):
            print(
                f"[WARNING] Dataset not found at {data_path}. "
                "Place hotel_bookings.csv in the data/ folder and restart."
            )
            return
        print("[INFO] Model not found — training Random Forest model (this may take a moment)...")
        from ml.train import train_and_save
        train_and_save(data_path, model_path)
        print("[INFO] Model trained and saved successfully.")


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
