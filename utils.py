"""
Eco-Pulse Utility Functions
Caching, color helpers, and shared utilities.
"""

import numpy as np
from config import AQI_LEVELS, AQI_COLORS


def get_aqi_level(aqi_value: float) -> str:
    """Return the AQI category for a given AQI value."""
    for level, (low, high) in AQI_LEVELS.items():
        if low <= aqi_value <= high:
            return level
    return "Hazardous"


def get_aqi_color(aqi_value: float) -> list:
    """Return RGBA color list based on AQI value using smooth gradient."""
    if aqi_value <= 50:
        t = aqi_value / 50
        return interpolate_color([0, 228, 0, 180], [255, 255, 0, 180], t)
    elif aqi_value <= 100:
        t = (aqi_value - 50) / 50
        return interpolate_color([255, 255, 0, 180], [255, 126, 0, 180], t)
    elif aqi_value <= 150:
        t = (aqi_value - 100) / 50
        return interpolate_color([255, 126, 0, 180], [255, 0, 0, 180], t)
    elif aqi_value <= 200:
        t = (aqi_value - 150) / 50
        return interpolate_color([255, 0, 0, 180], [143, 63, 151, 180], t)
    elif aqi_value <= 300:
        t = (aqi_value - 200) / 100
        return interpolate_color([143, 63, 151, 180], [126, 0, 35, 180], t)
    else:
        return [126, 0, 35, 180]


def interpolate_color(c1: list, c2: list, t: float) -> list:
    """Linearly interpolate between two RGBA colors."""
    return [int(c1[i] + (c2[i] - c1[i]) * t) for i in range(4)]


def get_aqi_color_hex(aqi_value: float) -> str:
    """Return a hex color string for a given AQI value."""
    rgba = get_aqi_color(aqi_value)
    return "#{:02x}{:02x}{:02x}".format(rgba[0], rgba[1], rgba[2])


def normalize_traffic_flow(flow_value: float, max_flow: float = 1000) -> float:
    """Normalize traffic flow to 0-1 range."""
    return min(max(flow_value / max_flow, 0), 1)


def calculate_elevation(traffic_density: float, max_elevation: float = 500) -> float:
    """Calculate 3D extrusion height based on traffic density."""
    return traffic_density * max_elevation


def format_aqi_badge(aqi_value: float) -> str:
    """Return styled HTML badge for AQI level."""
    level = get_aqi_level(aqi_value)
    color = get_aqi_color_hex(aqi_value)
    return f'<span style="background:{color};color:#fff;padding:2px 10px;border-radius:12px;font-weight:600;">{level} ({int(aqi_value)})</span>'
