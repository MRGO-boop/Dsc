"""
Eco-Pulse Map Renderer
3D PyDeck map layers with AQI color gradients and traffic extrusions.
"""

import pydeck as pdk
import pandas as pd
from utils import get_aqi_color, calculate_elevation


def render_3d_map(traffic_df: pd.DataFrame, aqi_df: pd.DataFrame, city_config: dict) -> pdk.Deck:
    """Render the 3D spatiotemporal map with traffic towers and AQI colors."""
    # Merge traffic and AQI data
    merged = pd.merge(traffic_df, aqi_df, on="sector", suffixes=("_t", "_a"))
    merged["elevation"] = merged["traffic_flow"].apply(lambda x: calculate_elevation(x / 800))
    merged["color"] = merged["aqi"].apply(get_aqi_color)
    # Separate RGB components for PyDeck
    merged["color_r"] = merged["color"].apply(lambda c: c[0])
    merged["color_g"] = merged["color"].apply(lambda c: c[1])
    merged["color_b"] = merged["color"].apply(lambda c: c[2])
    merged["color_a"] = merged["color"].apply(lambda c: c[3])

    # 3D Column Layer — traffic density towers with AQI color
    column_layer = pdk.Layer(
        "ColumnLayer",
        data=merged,
        get_position=["lon_t", "lat_t"],
        get_elevation="elevation",
        elevation_scale=1,
        radius=400,
        get_fill_color=["color_r", "color_g", "color_b", "color_a"],
        pickable=True,
        auto_highlight=True,
        extruded=True,
    )

    # Scatterplot Layer — ground-level AQI indicators
    scatter_layer = pdk.Layer(
        "ScatterplotLayer",
        data=merged,
        get_position=["lon_t", "lat_t"],
        get_fill_color=["color_r", "color_g", "color_b", 120],
        get_radius=800,
        pickable=True,
    )

    # Text Layer — sector labels
    text_layer = pdk.Layer(
        "TextLayer",
        data=merged,
        get_position=["lon_t", "lat_t"],
        get_text="sector",
        get_size=14,
        get_color=[255, 255, 255, 200],
        get_angle=0,
        get_text_anchor='"middle"',
        get_alignment_baseline='"bottom"',
    )

    view_state = pdk.ViewState(
        latitude=city_config["lat"],
        longitude=city_config["lon"],
        zoom=city_config["zoom"],
        pitch=45,
        bearing=0,
    )

    tooltip = {
        "html": (
            "<b>{sector}</b><br/>"
            "🚗 Traffic Flow: {traffic_flow}<br/>"
            "🚦 Congestion: {congestion_level}%<br/>"
            "🏎️ Avg Speed: {avg_speed_kmh} km/h<br/>"
            "💨 AQI: {aqi}<br/>"
            "🌫️ PM2.5: {PM2.5} µg/m³<br/>"
            "🔬 NO2: {NO2} µg/m³"
        ),
        "style": {
            "backgroundColor": "#1a1a2e",
            "color": "#e0e0e0",
            "fontSize": "13px",
            "borderRadius": "8px",
            "padding": "10px",
            "border": "1px solid #333366",
        },
    }

    deck = pdk.Deck(
        layers=[scatter_layer, column_layer, text_layer],
        initial_view_state=view_state,
        tooltip=tooltip,
        map_style="mapbox://styles/mapbox/dark-v11",
    )

    return deck
