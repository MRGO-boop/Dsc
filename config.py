"""
Eco-Pulse Configuration
API keys, city definitions, and application constants.
"""

import os

# ──────────────────────────────────────────────
# API Keys (set via environment variables)
# ──────────────────────────────────────────────
TOMTOM_API_KEY = os.getenv("TOMTOM_API_KEY", "")
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
IQAIR_API_KEY = os.getenv("IQAIR_API_KEY", "")

# ──────────────────────────────────────────────
# City Configurations
# ──────────────────────────────────────────────
CITIES = {
    "Delhi": {
        "lat": 28.6139,
        "lon": 77.2090,
        "zoom": 11,
        "sectors": [
            {"name": "Connaught Place", "lat": 28.6315, "lon": 77.2167},
            {"name": "Chandni Chowk", "lat": 28.6506, "lon": 77.2334},
            {"name": "Karol Bagh", "lat": 28.6514, "lon": 77.1907},
            {"name": "Dwarka", "lat": 28.5921, "lon": 77.0460},
            {"name": "Rohini", "lat": 28.7495, "lon": 77.0565},
            {"name": "Saket", "lat": 28.5244, "lon": 77.2066},
            {"name": "Lajpat Nagar", "lat": 28.5700, "lon": 77.2373},
            {"name": "Nehru Place", "lat": 28.5491, "lon": 77.2533},
            {"name": "Janakpuri", "lat": 28.6219, "lon": 77.0815},
            {"name": "Pitampura", "lat": 28.7029, "lon": 77.1311},
            {"name": "Anand Vihar", "lat": 28.6469, "lon": 77.3164},
            {"name": "ITO", "lat": 28.6280, "lon": 77.2410},
        ],
    },
    "Mumbai": {
        "lat": 19.0760,
        "lon": 72.8777,
        "zoom": 11,
        "sectors": [
            {"name": "Bandra", "lat": 19.0596, "lon": 72.8295},
            {"name": "Andheri", "lat": 19.1136, "lon": 72.8697},
            {"name": "Dadar", "lat": 19.0178, "lon": 72.8478},
            {"name": "Colaba", "lat": 18.9067, "lon": 72.8147},
            {"name": "Worli", "lat": 19.0176, "lon": 72.8150},
            {"name": "Kurla", "lat": 19.0726, "lon": 72.8794},
            {"name": "Borivali", "lat": 19.2307, "lon": 72.8567},
            {"name": "Powai", "lat": 19.1176, "lon": 72.9060},
            {"name": "Juhu", "lat": 19.0883, "lon": 72.8268},
            {"name": "Malad", "lat": 19.1874, "lon": 72.8484},
        ],
    },
    "Bangalore": {
        "lat": 12.9716,
        "lon": 77.5946,
        "zoom": 11,
        "sectors": [
            {"name": "MG Road", "lat": 12.9758, "lon": 77.6045},
            {"name": "Whitefield", "lat": 12.9698, "lon": 77.7499},
            {"name": "Koramangala", "lat": 12.9352, "lon": 77.6245},
            {"name": "Indiranagar", "lat": 12.9784, "lon": 77.6408},
            {"name": "Electronic City", "lat": 12.8399, "lon": 77.6770},
            {"name": "Jayanagar", "lat": 12.9308, "lon": 77.5838},
            {"name": "HSR Layout", "lat": 12.9121, "lon": 77.6446},
            {"name": "Marathahalli", "lat": 12.9591, "lon": 77.6974},
            {"name": "Hebbal", "lat": 13.0358, "lon": 77.5970},
            {"name": "Yeshwanthpur", "lat": 13.0220, "lon": 77.5500},
        ],
    },
    "London": {
        "lat": 51.5074,
        "lon": -0.1278,
        "zoom": 11,
        "sectors": [
            {"name": "City of London", "lat": 51.5155, "lon": -0.0922},
            {"name": "Westminster", "lat": 51.4975, "lon": -0.1357},
            {"name": "Camden", "lat": 51.5290, "lon": -0.1255},
            {"name": "Shoreditch", "lat": 51.5265, "lon": -0.0780},
            {"name": "Brixton", "lat": 51.4613, "lon": -0.1156},
            {"name": "Greenwich", "lat": 51.4769, "lon": -0.0005},
            {"name": "Kensington", "lat": 51.4990, "lon": -0.1938},
            {"name": "Hackney", "lat": 51.5450, "lon": -0.0553},
            {"name": "Islington", "lat": 51.5362, "lon": -0.1033},
            {"name": "Canary Wharf", "lat": 51.5054, "lon": -0.0235},
        ],
    },
    "New York": {
        "lat": 40.7128,
        "lon": -74.0060,
        "zoom": 11,
        "sectors": [
            {"name": "Manhattan Midtown", "lat": 40.7549, "lon": -73.9840},
            {"name": "Times Square", "lat": 40.7580, "lon": -73.9855},
            {"name": "Brooklyn Bridge", "lat": 40.7061, "lon": -73.9969},
            {"name": "Harlem", "lat": 40.8116, "lon": -73.9465},
            {"name": "SoHo", "lat": 40.7233, "lon": -74.0030},
            {"name": "East Village", "lat": 40.7265, "lon": -73.9815},
            {"name": "Upper West Side", "lat": 40.7870, "lon": -73.9754},
            {"name": "Chelsea", "lat": 40.7465, "lon": -74.0014},
            {"name": "Queens", "lat": 40.7282, "lon": -73.7949},
            {"name": "Bronx", "lat": 40.8448, "lon": -73.8648},
        ],
    },
    "Ahmedabad": {
        "lat": 23.0225,
        "lon": 72.5714,
        "zoom": 11,
        "sectors": [
            {"name": "SG Highway", "lat": 23.0300, "lon": 72.5070},
            {"name": "CG Road", "lat": 23.0258, "lon": 72.5660},
            {"name": "Ashram Road", "lat": 23.0350, "lon": 72.5850},
            {"name": "Maninagar", "lat": 22.9950, "lon": 72.6020},
            {"name": "Navrangpura", "lat": 23.0370, "lon": 72.5560},
            {"name": "Vastrapur", "lat": 23.0380, "lon": 72.5290},
            {"name": "Satellite", "lat": 23.0170, "lon": 72.5130},
            {"name": "Bopal", "lat": 22.9710, "lon": 72.4710},
            {"name": "Gandhinagar Highway", "lat": 23.0720, "lon": 72.5830},
            {"name": "Naroda", "lat": 23.0780, "lon": 72.6510},
            {"name": "Paldi", "lat": 23.0130, "lon": 72.5650},
            {"name": "Ellis Bridge", "lat": 23.0310, "lon": 72.5700},
            {"name": "Prahlad Nagar", "lat": 23.0120, "lon": 72.5070},
            {"name": "Thaltej", "lat": 23.0500, "lon": 72.4970},
            {"name": "Chandkheda", "lat": 23.1080, "lon": 72.5880},
            {"name": "Gota", "lat": 23.1020, "lon": 72.5430},
            {"name": "Nikol", "lat": 23.0420, "lon": 72.6680},
            {"name": "Vastral", "lat": 22.9930, "lon": 72.6550},
            {"name": "Sabarmati", "lat": 23.0700, "lon": 72.5550},
            {"name": "Shahibaug", "lat": 23.0560, "lon": 72.5950},
        ],
    },
}

# ──────────────────────────────────────────────
# AQI Thresholds (US EPA Standard)
# ──────────────────────────────────────────────
AQI_LEVELS = {
    "Good": (0, 50),
    "Moderate": (51, 100),
    "Unhealthy for Sensitive Groups": (101, 150),
    "Unhealthy": (151, 200),
    "Very Unhealthy": (201, 300),
    "Hazardous": (301, 500),
}

# AQI color mapping (Green → Dark Red)
AQI_COLORS = {
    "Good": [0, 228, 0, 180],
    "Moderate": [255, 255, 0, 180],
    "Unhealthy for Sensitive Groups": [255, 126, 0, 180],
    "Unhealthy": [255, 0, 0, 180],
    "Very Unhealthy": [143, 63, 151, 180],
    "Hazardous": [126, 0, 35, 180],
}

# ──────────────────────────────────────────────
# Application Constants
# ──────────────────────────────────────────────
DEFAULT_REFRESH_MINUTES = 15
PREDICTION_HORIZON_MINUTES = 60
HISTORY_HOURS = 24
POLLUTANTS = ["PM2.5", "PM10", "NO2", "CO", "O3", "SO2"]
DEFAULT_POLLUTANT = "PM2.5"
