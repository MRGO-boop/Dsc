"""
Eco-Pulse Analytics Engine
Pearson Correlation, Lag-Time Analysis, and Impact Score computation.
"""

import numpy as np
import pandas as pd
from scipy import stats


def compute_pearson_correlation(traffic_df: pd.DataFrame, aqi_df: pd.DataFrame) -> dict:
    """
    Compute Pearson correlation between traffic congestion and AQI.
    Returns correlation coefficient and p-value.
    """
    # Merge on sector
    merged = pd.merge(traffic_df, aqi_df, on="sector", suffixes=("_traffic", "_aqi"))

    if len(merged) < 3:
        return {"correlation": 0.0, "p_value": 1.0, "strength": "Insufficient Data"}

    corr, p_val = stats.pearsonr(merged["congestion_level"], merged["aqi"])

    # Classify strength
    abs_corr = abs(corr)
    if abs_corr >= 0.7:
        strength = "Strong"
    elif abs_corr >= 0.4:
        strength = "Moderate"
    elif abs_corr >= 0.2:
        strength = "Weak"
    else:
        strength = "Negligible"

    return {
        "correlation": round(corr, 4),
        "p_value": round(p_val, 6),
        "strength": strength,
        "significant": p_val < 0.05,
    }


def compute_impact_score(correlation: float, avg_aqi: float) -> dict:
    """
    Compute a dynamic Impact Score combining statistical correlation
    with current pollution severity.
    Score ranges from 0-100.
    """
    # Correlation component (0-50 points)
    corr_score = abs(correlation) * 50

    # Severity component (0-50 points) — scaled by AQI
    if avg_aqi <= 50:
        severity_score = avg_aqi / 50 * 10
    elif avg_aqi <= 100:
        severity_score = 10 + (avg_aqi - 50) / 50 * 15
    elif avg_aqi <= 200:
        severity_score = 25 + (avg_aqi - 100) / 100 * 15
    else:
        severity_score = 40 + min(10, (avg_aqi - 200) / 100 * 10)

    total = min(100, corr_score + severity_score)

    # Classify risk level
    if total >= 75:
        risk = "Critical"
        emoji = "🔴"
    elif total >= 50:
        risk = "High"
        emoji = "🟠"
    elif total >= 25:
        risk = "Moderate"
        emoji = "🟡"
    else:
        risk = "Low"
        emoji = "🟢"

    return {
        "score": round(total, 1),
        "risk_level": risk,
        "emoji": emoji,
        "corr_component": round(corr_score, 1),
        "severity_component": round(severity_score, 1),
    }


def lag_time_analysis(historical_df: pd.DataFrame) -> dict:
    """
    Analyze the lag between traffic peaks and pollution peaks.
    Returns the estimated lag in minutes and cross-correlation data.
    """
    if len(historical_df) < 6:
        return {"lag_minutes": 30, "confidence": "Low", "cross_corr": []}

    traffic = historical_df["avg_traffic_flow"].values
    pollution = historical_df["avg_aqi"].values

    # Normalize
    traffic_norm = (traffic - traffic.mean()) / (traffic.std() + 1e-8)
    pollution_norm = (pollution - pollution.mean()) / (pollution.std() + 1e-8)

    # Cross-correlation for lags 0 to 4 hours (assuming hourly data)
    max_lag = min(4, len(traffic) // 3)
    cross_corr = []
    for lag in range(max_lag + 1):
        if lag == 0:
            corr = np.corrcoef(traffic_norm, pollution_norm)[0, 1]
        else:
            corr = np.corrcoef(traffic_norm[:-lag], pollution_norm[lag:])[0, 1]
        cross_corr.append({"lag_hours": lag, "correlation": round(corr, 4)})

    # Find optimal lag
    best_lag = max(cross_corr, key=lambda x: abs(x["correlation"]))
    lag_minutes = best_lag["lag_hours"] * 60

    # Confidence based on correlation strength at best lag
    abs_corr = abs(best_lag["correlation"])
    if abs_corr >= 0.6:
        confidence = "High"
    elif abs_corr >= 0.3:
        confidence = "Medium"
    else:
        confidence = "Low"

    return {
        "lag_minutes": lag_minutes,
        "best_lag_hours": best_lag["lag_hours"],
        "best_correlation": best_lag["correlation"],
        "confidence": confidence,
        "cross_corr": cross_corr,
    }


def get_sector_rankings(traffic_df: pd.DataFrame, aqi_df: pd.DataFrame) -> pd.DataFrame:
    """Rank sectors by combined traffic + pollution severity."""
    merged = pd.merge(traffic_df, aqi_df, on="sector", suffixes=("_traffic", "_aqi"))

    # Combined score
    merged["severity_score"] = (
        merged["congestion_level"] / 100 * 0.4
        + merged["aqi"] / 300 * 0.6
    ) * 100

    merged = merged.sort_values("severity_score", ascending=False)
    merged["rank"] = range(1, len(merged) + 1)

    return merged[["rank", "sector", "congestion_level", "aqi", "severity_score"]].reset_index(drop=True)
