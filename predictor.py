"""
Eco-Pulse Predictor
Simple Time-Series forecasting for 60-minute pollution prediction.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from sklearn.linear_model import LinearRegression


def predict_aqi_next_60min(historical_df: pd.DataFrame, current_aqi: float) -> dict:
    """Predict AQI for the next 60 minutes using linear regression."""
    if len(historical_df) < 3:
        return _fallback_prediction(current_aqi)

    recent = historical_df.tail(6).copy()
    recent["time_idx"] = range(len(recent))

    X = recent["time_idx"].values.reshape(-1, 1)
    y = recent["avg_aqi"].values

    model = LinearRegression()
    model.fit(X, y)

    future_steps = np.array([len(recent) + i * 0.25 for i in range(1, 5)]).reshape(-1, 1)
    predictions = np.clip(model.predict(future_steps), 0, 500)

    now = datetime.now()
    forecast = []
    for i, pred in enumerate(predictions):
        forecast.append({
            "time": (now + timedelta(minutes=(i + 1) * 15)).strftime("%H:%M"),
            "predicted_aqi": round(float(pred), 1),
            "minutes_ahead": (i + 1) * 15,
        })

    slope = model.coef_[0]
    if slope > 5:
        trend, trend_color = "Rising Sharply ⬆️", "#ff4444"
    elif slope > 1:
        trend, trend_color = "Rising ↗️", "#ff8800"
    elif slope < -5:
        trend, trend_color = "Falling Sharply ⬇️", "#00cc44"
    elif slope < -1:
        trend, trend_color = "Falling ↘️", "#44bb44"
    else:
        trend, trend_color = "Stable ➡️", "#888888"

    max_predicted = max(predictions)
    alerts = []
    if max_predicted > 200:
        alerts.append({"level": "CRITICAL", "message": f"AQI predicted to reach {int(max_predicted)} (Very Unhealthy) within 60 minutes!", "color": "#ff0000"})
    elif max_predicted > 150:
        alerts.append({"level": "WARNING", "message": f"AQI predicted to reach {int(max_predicted)} (Unhealthy) within 60 minutes.", "color": "#ff8800"})
    elif max_predicted > 100:
        alerts.append({"level": "CAUTION", "message": f"AQI predicted to reach {int(max_predicted)} (Unhealthy for Sensitive Groups).", "color": "#ffaa00"})

    return {
        "forecast": forecast, "trend": trend, "trend_color": trend_color,
        "slope": round(float(slope), 2), "max_predicted_aqi": round(float(max_predicted), 1),
        "alerts": alerts, "model_r2": round(float(model.score(X, y)), 3),
    }


def _fallback_prediction(current_aqi: float) -> dict:
    """Fallback when insufficient data."""
    now = datetime.now()
    forecast = [{"time": (now + timedelta(minutes=i * 15)).strftime("%H:%M"), "predicted_aqi": round(current_aqi + np.random.randint(-5, 5), 1), "minutes_ahead": i * 15} for i in range(1, 5)]
    return {"forecast": forecast, "trend": "Stable ➡️", "trend_color": "#888888", "slope": 0, "max_predicted_aqi": current_aqi, "alerts": [], "model_r2": 0.0}
