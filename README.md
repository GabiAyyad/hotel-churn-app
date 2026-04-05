# HotelChurnAI — AI-Powered Customer Churn Analysis

> **SPRING 25-26 | Software Engineering Term Project**  
> A web-based application that enables hotel marketing staff to predict customer churn risk and develop targeted marketing strategies.

---

## Features

| Feature | Description |
|---|---|
| **Churn Prediction** | Enter customer booking data and get an instant churn probability |
| **Risk Segmentation** | Customers classified as High / Medium / Low risk |
| **Campaign Recommendations** | Tailored marketing actions per risk segment |
| **Dashboard** | Live charts — risk distribution, churn trend, feature importance |
| **Prediction History** | Full log of all predictions made by the team |
| **Authentication** | Secure login for marketing staff |

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11+, Flask 3, Flask-Login, Flask-SQLAlchemy |
| Database | SQLite (via SQLAlchemy ORM) |
| ML Model | Random Forest (scikit-learn), trained on Hotel Booking Demand Dataset |
| Frontend | Bootstrap 5, Plotly.js, vanilla JS |

---

## Project Structure

```
hotel-churn-app/
├── app.py                  # Flask app factory + startup
├── config.py               # Configuration
├── requirements.txt
├── database/
│   └── models.py           # User & Prediction SQLAlchemy models
├── ml/
│   ├── train.py            # Model training script
│   └── predictor.py        # ChurnPredictor class + recommendations
├── routes/
│   ├── auth.py             # Login / Logout
│   ├── predict.py          # Prediction form + JSON API
│   └── dashboard.py        # Dashboard page + stats API
├── templates/              # Jinja2 HTML templates
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── predict.html
│   └── history.html
├── static/
│   ├── css/style.css
│   └── js/main.js
├── data/                   # Place hotel_bookings.csv here (not tracked by git)
└── model/                  # Trained model saved here (not tracked by git)
```

---

## Quick Start

### 1. Clone the repo
```bash
git clone https://github.com/GabiAyyad/hotel-churn-app.git
cd hotel-churn-app
```

### 2. Create a virtual environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Add the dataset
Download **hotel_bookings.csv** from [Kaggle — Hotel Booking Demand](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) and place it in:
```
data/hotel_bookings.csv
```

### 5. Run the app
```bash
python app.py
```
On first run the app **automatically trains the Random Forest model** (≈ 1–2 min).  
Open your browser at **http://localhost:5000**

---

## Default Accounts

| Username | Password | Role |
|---|---|---|
| `admin` | `admin123` | Admin |
| `staff` | `staff123` | Staff |

---

## ML Model Details

- **Algorithm:** Random Forest Classifier (200 estimators)
- **Features:** Lead time, ADR, adults, children, week/weekend nights, previous cancellations, booking changes, parking spaces, special requests, deposit type
- **Target:** `is_canceled` (1 = churned, 0 = retained)
- **Metrics:** Accuracy, Precision, Recall, F1-Score, ROC-AUC

### Risk Segmentation Thresholds

| Risk Level | Churn Probability |
|---|---|
| High Risk | ≥ 70% |
| Medium Risk | 40% – 69% |
| Low Risk | < 40% |

---

## Team

Built by a team of 4 students — SPRING 25-26 Software Engineering course.
