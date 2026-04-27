"""
Eco-Pulse Data Fetcher
Fetches real-time traffic and air quality data from APIs.
Falls back to realistic simulated data when API keys are not configured.
"""

import numpy as np
import pandas as pd
import requests
from datetime import datetime, timedelta
from config import TOMTOM_API_KEY, OPENWEATHER_API_KEY, IQAIR_API_KEY, CITIES


# ──────────────────────────────────────────────
# Simulated Data Generator (fallback)
# ──────────────────────────────────────────────

def _get_time_factor():
    """Get a traffic multiplier based on current hour (rush hour pattern)."""
    hour = datetime.now().hour
    # Morning rush: 7-10, Evening rush: 17-20
    if 7 <= hour <= 10:
        return 0.7 + 0.3 * np.sin((hour - 7) * np.pi / 3)
    elif 17 <= hour <= 20:
        return 0.7 + 0.3 * np.sin((hour - 17) * np.pi / 3)
    elif 0 <= hour <= 5:
        return 0.15 + 0.05 * hour / 5
    else:
        return 0.4 + 0.1 * np.random.random()


def generate_simulated_traffic(city_name: str) -> pd.DataFrame:
    """Generate realistic simulated traffic data for a city's sectors."""
    city = CITIES[city_name]
    sectors = city["sectors"]
    time_factor = _get_time_factor()
    np.random.seed(int(datetime.now().timestamp()) % 10000)

    records = []
    for sector in sectors:
        base_traffic = np.random.randint(200, 800)
        traffic_flow = int(base_traffic * time_factor * (0.8 + 0.4 * np.random.random()))
        congestion = min(100, int(traffic_flow / 8 + np.random.randint(-5, 15)))
        speed = max(5, int(60 - congestion * 0.5 + np.random.randint(-5, 5)))

        records.append({
            "sector": sector["name"],
            "lat": sector["lat"] + np.random.uniform(-0.005, 0.005),
            "lon": sector["lon"] + np.random.uniform(-0.005, 0.005),
            "traffic_flow": traffic_flow,
            "congestion_level": congestion,
            "avg_speed_kmh": speed,
            "timestamp": datetime.now(),
        })

    return pd.DataFrame(records)


def generate_simulated_aqi(city_name: str, traffic_df: pd.DataFrame) -> pd.DataFrame:
    """
    Generate simulated AQI data correlated with traffic.
    Higher traffic → higher pollution, with some lag and randomness.
    """
    records = []
    for _, row in traffic_df.iterrows():
        # Base AQI correlated with traffic congestion
        base_aqi = 30 + row["congestion_level"] * 1.5 + np.random.randint(-15, 25)
        base_aqi = max(10, min(400, base_aqi))

        # Individual pollutant levels scaled from AQI
        pm25 = base_aqi * (0.8 + 0.4 * np.random.random())
        pm10 = pm25 * (1.2 + 0.6 * np.random.random())
        no2 = base_aqi * (0.3 + 0.3 * np.random.random())
        co = base_aqi * (0.05 + 0.05 * np.random.random())
        o3 = max(5, 80 - base_aqi * 0.2 + np.random.randint(-10, 10))
        so2 = base_aqi * (0.1 + 0.1 * np.random.random())

        records.append({
            "sector": row["sector"],
            "lat": row["lat"],
            "lon": row["lon"],
            "aqi": int(base_aqi),
            "PM2.5": round(pm25, 1),
            "PM10": round(pm10, 1),
            "NO2": round(no2, 1),
            "CO": round(co, 2),
            "O3": round(o3, 1),
            "SO2": round(so2, 1),
            "timestamp": datetime.now(),
        })

    return pd.DataFrame(records)


def generate_historical_data(city_name: str, hours: int = 24) -> pd.DataFrame:
    """Generate 24-hour historical data for time-series charts."""
    city = CITIES[city_name]
    now = datetime.now()
    records = []

    for h in range(hours, 0, -1):
        ts = now - timedelta(hours=h)
        hour = ts.hour

        # Time-based traffic pattern
        if 7 <= hour <= 10:
            traffic_mult = 0.7 + 0.3 * np.sin((hour - 7) * np.pi / 3)
        elif 17 <= hour <= 20:
            traffic_mult = 0.7 + 0.3 * np.sin((hour - 17) * np.pi / 3)
        elif 0 <= hour <= 5:
            traffic_mult = 0.15
        else:
            traffic_mult = 0.4

        avg_traffic = int(500 * traffic_mult * (0.9 + 0.2 * np.random.random()))
        # Pollution lags traffic by ~30 mins (modeled as slight shift)
        lag_hour = max(0, hour - 0.5)
        if 7.5 <= lag_hour <= 10.5:
            pollution_mult = 0.7 + 0.3 * np.sin((lag_hour - 7.5) * np.pi / 3)
        elif 17.5 <= lag_hour <= 20.5:
            pollution_mult = 0.7 + 0.3 * np.sin((lag_hour - 17.5) * np.pi / 3)
        elif 0 <= lag_hour <= 5:
            pollution_mult = 0.15
        else:
            pollution_mult = 0.4

        avg_aqi = int(60 + 140 * pollution_mult * (0.8 + 0.4 * np.random.random()))
        pm25 = avg_aqi * (0.8 + 0.4 * np.random.random())
        no2 = avg_aqi * (0.3 + 0.3 * np.random.random())

        records.append({
            "timestamp": ts,
            "avg_traffic_flow": avg_traffic,
            "avg_congestion": min(100, int(avg_traffic / 5)),
            "avg_aqi": min(350, avg_aqi),
            "PM2.5": round(pm25, 1),
            "NO2": round(no2, 1),
        })

    return pd.DataFrame(records)


# ──────────────────────────────────────────────
# Live API Fetchers
# ──────────────────────────────────────────────

def fetch_traffic_live(city_name: str) -> pd.DataFrame:
    """Fetch live traffic data from TomTom API."""
    if not TOMTOM_API_KEY:
        return generate_simulated_traffic(city_name)

    city = CITIES[city_name]
    records = []

    for sector in city["sectors"]:
        try:
            url = (
                f"https://api.tomtom.com/traffic/services/4/flowSegmentData/"
                f"absolute/10/json?point={sector['lat']},{sector['lon']}"
                f"&key={TOMTOM_API_KEY}"
            )
            resp = requests.get(url, timeout=10)
            if resp.status_code == 200:
                data = resp.json().get("flowSegmentData", {})
                records.append({
                    "sector": sector["name"],
                    "lat": sector["lat"],
                    "lon": sector["lon"],
                    "traffic_flow": data.get("currentTravelTime", 0),
                    "congestion_level": max(0, 100 - int(data.get("currentSpeed", 60) / data.get("freeFlowSpeed", 60) * 100)),
                    "avg_speed_kmh": data.get("currentSpeed", 0),
                    "timestamp": datetime.now(),
                })
            else:
                # Fallback for this sector
                sim = generate_simulated_traffic(city_name)
                sector_sim = sim[sim["sector"] == sector["name"]]
                if not sector_sim.empty:
                    records.append(sector_sim.iloc[0].to_dict())
        except Exception:
            sim = generate_simulated_traffic(city_name)
            sector_sim = sim[sim["sector"] == sector["name"]]
            if not sector_sim.empty:
                records.append(sector_sim.iloc[0].to_dict())

    if not records:
        return generate_simulated_traffic(city_name)
    return pd.DataFrame(records)


def fetch_aqi_live(city_name: str, traffic_df: pd.DataFrame) -> pd.DataFrame:
    """Fetch live AQI data from OpenWeather API."""
    if not OPENWEATHER_API_KEY:
        return generate_simulated_aqi(city_name, traffic_df)

    city = CITIES[city_name]
    records = []

    for sector in city["sectors"]:
        try:
            url = (
                f"http://api.openweathermap.org/data/2.5/air_pollution"
                f"?lat={sector['lat']}&lon={sector['lon']}"
                f"&appid={OPENWEATHER_API_KEY}"
            )
            resp = requests.get(url, timeout=10)
            if resp.status_code == 200:
                data = resp.json()["list"][0]
                components = data["components"]
                # Convert US EPA AQI from components
                pm25 = components.get("pm2_5", 0)
                aqi = _pm25_to_aqi(pm25)

                records.append({
                    "sector": sector["name"],
                    "lat": sector["lat"],
                    "lon": sector["lon"],
                    "aqi": aqi,
                    "PM2.5": round(pm25, 1),
                    "PM10": round(components.get("pm10", 0), 1),
                    "NO2": round(components.get("no2", 0), 1),
                    "CO": round(components.get("co", 0) / 1000, 2),  # Convert µg/m³ to mg/m³
                    "O3": round(components.get("o3", 0), 1),
                    "SO2": round(components.get("so2", 0), 1),
                    "timestamp": datetime.now(),
                })
            else:
                sim = generate_simulated_aqi(city_name, traffic_df)
                sector_sim = sim[sim["sector"] == sector["name"]]
                if not sector_sim.empty:
                    records.append(sector_sim.iloc[0].to_dict())
        except Exception:
            sim = generate_simulated_aqi(city_name, traffic_df)
            sector_sim = sim[sim["sector"] == sector["name"]]
            if not sector_sim.empty:
                records.append(sector_sim.iloc[0].to_dict())

    if not records:
        return generate_simulated_aqi(city_name, traffic_df)
    return pd.DataFrame(records)


def _pm25_to_aqi(pm25: float) -> int:
    """Convert PM2.5 concentration to US EPA AQI."""
    breakpoints = [
        (0, 12.0, 0, 50),
        (12.1, 35.4, 51, 100),
        (35.5, 55.4, 101, 150),
        (55.5, 150.4, 151, 200),
        (150.5, 250.4, 201, 300),
        (250.5, 500.4, 301, 500),
    ]
    for bp_lo, bp_hi, aqi_lo, aqi_hi in breakpoints:
        if bp_lo <= pm25 <= bp_hi:
            return int((aqi_hi - aqi_lo) / (bp_hi - bp_lo) * (pm25 - bp_lo) + aqi_lo)
    return 500


# ──────────────────────────────────────────────
# Unified Fetch Function
# ──────────────────────────────────────────────

def fetch_all_data(city_name: str):
    """
    Fetch all data for a city.
    Returns: (traffic_df, aqi_df, historical_df)
    """
    traffic_df = fetch_traffic_live(city_name)
    aqi_df = fetch_aqi_live(city_name, traffic_df)
    historical_df = generate_historical_data(city_name)
    return traffic_df, aqi_df, historical_df
