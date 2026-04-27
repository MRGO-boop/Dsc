"""
Eco-Pulse — Real-Time Traffic & Air Quality Correlation Dashboard
Main Streamlit Application
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import datetime

from config import CITIES, POLLUTANTS, DEFAULT_POLLUTANT, AQI_LEVELS
from data_fetcher import fetch_all_data
from analytics import (
    compute_pearson_correlation,
    compute_impact_score,
    lag_time_analysis,
    get_sector_rankings,
)
from predictor import predict_aqi_next_60min
from map_renderer import render_3d_map
from utils import get_aqi_color_hex, get_aqi_level, format_aqi_badge

# ──────────────────────────────────────────────
# Page Configuration
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="Eco-Pulse | Traffic & Air Quality Dashboard",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────
# Custom CSS — Eco-Dark Theme
# ──────────────────────────────────────────────
st.markdown("""
<style>
    /* Main background */
    .stApp {
        background: linear-gradient(135deg, #0a0a1a 0%, #0d1117 50%, #0a0f1a 100%);
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1117 0%, #161b22 100%);
        border-right: 1px solid #21262d;
    }

    /* Headers */
    h1, h2, h3 {
        color: #e6edf3 !important;
        font-family: 'Inter', sans-serif !important;
    }

    /* Metric cards */
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #161b22, #1c2333);
        border: 1px solid #21262d;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
    }

    div[data-testid="stMetric"] label {
        color: #8b949e !important;
    }

    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #e6edf3 !important;
    }

    /* Alert box */
    .alert-box {
        background: linear-gradient(135deg, #2d1b1b, #1a0a0a);
        border: 1px solid #ff4444;
        border-radius: 12px;
        padding: 16px;
        margin: 8px 0;
        animation: pulse-alert 2s infinite;
    }

    @keyframes pulse-alert {
        0%, 100% { box-shadow: 0 0 5px rgba(255, 68, 68, 0.3); }
        50% { box-shadow: 0 0 20px rgba(255, 68, 68, 0.6); }
    }

    /* Impact score */
    .impact-card {
        background: linear-gradient(135deg, #161b22, #1c2333);
        border-radius: 16px;
        padding: 24px;
        text-align: center;
        border: 1px solid #21262d;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
    }

    .impact-score {
        font-size: 48px;
        font-weight: 800;
        background: linear-gradient(135deg, #ff6b6b, #ffa502);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    /* Prediction card */
    .prediction-card {
        background: linear-gradient(135deg, #0d1117, #161b22);
        border-radius: 12px;
        padding: 16px;
        border-left: 4px solid #58a6ff;
        margin: 8px 0;
    }

    /* Legend */
    .legend-item {
        display: inline-flex;
        align-items: center;
        margin-right: 16px;
        font-size: 13px;
        color: #8b949e;
    }

    .legend-dot {
        width: 12px;
        height: 12px;
        border-radius: 50%;
        margin-right: 6px;
        display: inline-block;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background: #161b22;
        border-radius: 8px;
        padding: 4px;
    }

    .stTabs [data-baseweb="tab"] {
        color: #8b949e;
        border-radius: 6px;
    }

    /* Divider */
    hr {
        border-color: #21262d !important;
    }
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# Sidebar
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🌍 Eco-Pulse")
    st.markdown("*Traffic & Air Quality Correlation*")
    st.markdown("---")

    selected_city = st.selectbox("🏙️ Select City", list(CITIES.keys()), index=0)
    refresh_rate = st.select_slider(
        "🔄 Refresh Rate",
        options=[5, 10, 15, 30, 60],
        value=15,
        format_func=lambda x: f"{x} min",
    )
    selected_pollutant = st.selectbox("🌫️ Pollutant Filter", POLLUTANTS, index=0)

    st.markdown("---")
    st.markdown("### 🎨 AQI Legend")
    for level, (low, high) in AQI_LEVELS.items():
        color = get_aqi_color_hex((low + high) / 2)
        st.markdown(
            f'<div class="legend-item">'
            f'<span class="legend-dot" style="background:{color};"></span>'
            f'{level} ({low}-{high})'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown("---")
    from config import TOMTOM_API_KEY, OPENWEATHER_API_KEY
    is_live = bool(TOMTOM_API_KEY and OPENWEATHER_API_KEY)
    st.markdown(f"📡 Data Mode: **{'Live API' if is_live else 'Simulated'}**")
    st.markdown(f"⏰ Last Updated: **{datetime.now().strftime('%H:%M:%S')}**")

    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()


# ──────────────────────────────────────────────
# Data Loading
# ──────────────────────────────────────────────
@st.cache_data(ttl=refresh_rate * 60)
def load_data(city: str):
    return fetch_all_data(city)

traffic_df, aqi_df, historical_df = load_data(selected_city)

# Compute analytics
correlation = compute_pearson_correlation(traffic_df, aqi_df)
impact = compute_impact_score(correlation["correlation"], aqi_df["aqi"].mean())
lag_analysis = lag_time_analysis(historical_df)
predictions = predict_aqi_next_60min(historical_df, aqi_df["aqi"].mean())
rankings = get_sector_rankings(traffic_df, aqi_df)


# ──────────────────────────────────────────────
# Header
# ──────────────────────────────────────────────
st.markdown(f"# 🌍 Eco-Pulse — {selected_city}")
st.markdown(f"*Real-Time Traffic & Air Quality Correlation Dashboard*")

# ──────────────────────────────────────────────
# Danger Zone Alerts
# ──────────────────────────────────────────────
if predictions["alerts"]:
    for alert in predictions["alerts"]:
        st.markdown(
            f'<div class="alert-box">'
            f'<strong>⚠️ {alert["level"]} ALERT</strong><br/>'
            f'{alert["message"]}'
            f'</div>',
            unsafe_allow_html=True,
        )

# ──────────────────────────────────────────────
# Top Metrics Row
# ──────────────────────────────────────────────
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    avg_aqi = int(aqi_df["aqi"].mean())
    st.metric("Avg AQI", avg_aqi, delta=f"{get_aqi_level(avg_aqi)}")

with col2:
    avg_traffic = int(traffic_df["traffic_flow"].mean())
    st.metric("Avg Traffic Flow", f"{avg_traffic}", delta=f"{int(traffic_df['congestion_level'].mean())}% congestion")

with col3:
    st.metric("Correlation (r)", f"{correlation['correlation']:.3f}", delta=correlation["strength"])

with col4:
    st.metric(
        f"{impact['emoji']} Impact Score",
        f"{impact['score']}/100",
        delta=impact["risk_level"],
    )

with col5:
    st.metric("🕐 Pollution Lag", f"{lag_analysis['lag_minutes']} min", delta=f"Confidence: {lag_analysis['confidence']}")


# ──────────────────────────────────────────────
# Main 3D Map
# ──────────────────────────────────────────────
st.markdown("---")
st.markdown("### 🗺️ 3D Spatiotemporal Map")
st.markdown("*Tower height = Traffic density  |  Color = AQI level (Green → Red)*")

city_config = CITIES[selected_city]
deck = render_3d_map(traffic_df, aqi_df, city_config)
st.pydeck_chart(deck, use_container_width=True, height=550)


# ──────────────────────────────────────────────
# Bottom Tray — Analytics Charts
# ──────────────────────────────────────────────
st.markdown("---")
st.markdown("### 📊 Analytics & Predictions")

tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Traffic vs Pollution (24h)",
    "🔮 60-Min Forecast",
    "📊 Lag-Time Analysis",
    "🏆 Sector Rankings",
])

# ── TAB 1: Dual-axis time-series ──
with tab1:
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(
        go.Scatter(
            x=historical_df["timestamp"],
            y=historical_df["avg_traffic_flow"],
            name="Traffic Flow",
            line=dict(color="#58a6ff", width=2),
            fill="tozeroy",
            fillcolor="rgba(88,166,255,0.1)",
        ),
        secondary_y=False,
    )

    pollutant_col = selected_pollutant if selected_pollutant in historical_df.columns else "avg_aqi"
    fig.add_trace(
        go.Scatter(
            x=historical_df["timestamp"],
            y=historical_df[pollutant_col],
            name=f"{selected_pollutant} Level" if pollutant_col != "avg_aqi" else "AQI",
            line=dict(color="#f85149", width=2),
            fill="tozeroy",
            fillcolor="rgba(248,81,73,0.1)",
        ),
        secondary_y=True,
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=350,
        margin=dict(l=40, r=40, t=30, b=40),
        legend=dict(orientation="h", y=1.12),
        hovermode="x unified",
    )
    fig.update_xaxes(title_text="Time", gridcolor="#21262d")
    fig.update_yaxes(title_text="Traffic Flow", secondary_y=False, gridcolor="#21262d")
    fig.update_yaxes(title_text=selected_pollutant, secondary_y=True, gridcolor="#21262d")

    st.plotly_chart(fig, use_container_width=True)

    st.markdown(
        f"**Lag-Time Insight:** Traffic congestion impacts air quality with an estimated "
        f"**{lag_analysis['lag_minutes']}-minute lag** (Confidence: {lag_analysis['confidence']})"
    )

# ── TAB 2: 60-min Forecast ──
with tab2:
    pred_col1, pred_col2 = st.columns([2, 1])

    with pred_col1:
        forecast_df = pd.DataFrame(predictions["forecast"])
        fig_pred = go.Figure()

        # Add current AQI marker
        fig_pred.add_trace(go.Scatter(
            x=["Now"], y=[int(aqi_df["aqi"].mean())],
            mode="markers+text",
            marker=dict(size=14, color="#58a6ff"),
            text=[f"Current: {int(aqi_df['aqi'].mean())}"],
            textposition="top center",
            name="Current AQI",
        ))

        # Add forecast line
        colors = [get_aqi_color_hex(v) for v in forecast_df["predicted_aqi"]]
        fig_pred.add_trace(go.Scatter(
            x=forecast_df["time"],
            y=forecast_df["predicted_aqi"],
            mode="lines+markers",
            line=dict(color=predictions["trend_color"], width=3, dash="dash"),
            marker=dict(size=10, color=colors),
            name="Predicted AQI",
        ))

        # Unhealthy threshold line
        fig_pred.add_hline(y=150, line_dash="dot", line_color="#ff4444",
                          annotation_text="Unhealthy Threshold", annotation_position="top left")

        fig_pred.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=300,
            margin=dict(l=40, r=40, t=30, b=40),
            xaxis_title="Time",
            yaxis_title="Predicted AQI",
        )
        st.plotly_chart(fig_pred, use_container_width=True)

    with pred_col2:
        st.markdown(
            f'<div class="prediction-card">'
            f'<h4>🔮 Prediction Summary</h4>'
            f'<p><strong>Trend:</strong> {predictions["trend"]}</p>'
            f'<p><strong>Max AQI (60 min):</strong> {predictions["max_predicted_aqi"]}</p>'
            f'<p><strong>Model R²:</strong> {predictions["model_r2"]}</p>'
            f'</div>',
            unsafe_allow_html=True,
        )

        if predictions["alerts"]:
            for alert in predictions["alerts"]:
                st.warning(f"**{alert['level']}:** {alert['message']}")
        else:
            st.success("✅ No alerts — AQI expected to remain within safe levels.")

# ── TAB 3: Lag-Time Analysis ──
with tab3:
    if lag_analysis["cross_corr"]:
        lag_df = pd.DataFrame(lag_analysis["cross_corr"])
        fig_lag = go.Figure()
        fig_lag.add_trace(go.Bar(
            x=lag_df["lag_hours"],
            y=lag_df["correlation"],
            marker_color=["#58a6ff" if abs(c) == max(abs(lag_df["correlation"])) else "#21262d" for c in lag_df["correlation"]],
        ))
        fig_lag.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=300,
            xaxis_title="Lag (hours)",
            yaxis_title="Cross-Correlation",
            margin=dict(l=40, r=40, t=30, b=40),
        )
        st.plotly_chart(fig_lag, use_container_width=True)
        st.info(f"**Best lag:** {lag_analysis['best_lag_hours']} hour(s) with correlation {lag_analysis['best_correlation']:.4f}")

# ── TAB 4: Sector Rankings ──
with tab4:
    st.markdown("**Sectors ranked by combined traffic congestion + air pollution severity:**")

    # Color-code the table
    def highlight_severity(val):
        if val >= 70:
            return "background-color: rgba(255,0,0,0.3)"
        elif val >= 50:
            return "background-color: rgba(255,165,0,0.3)"
        elif val >= 30:
            return "background-color: rgba(255,255,0,0.2)"
        return "background-color: rgba(0,200,0,0.15)"

    styled = rankings.style.applymap(highlight_severity, subset=["severity_score"])
    styled = styled.format({"severity_score": "{:.1f}", "congestion_level": "{:.0f}", "aqi": "{:.0f}"})
    st.dataframe(styled, use_container_width=True, hide_index=True)


# ──────────────────────────────────────────────
# Impact Score Card
# ──────────────────────────────────────────────
st.markdown("---")
col_left, col_center, col_right = st.columns([1, 2, 1])
with col_center:
    st.markdown(
        f'<div class="impact-card">'
        f'<p style="color:#8b949e;font-size:14px;">TRAFFIC → POLLUTION IMPACT SCORE</p>'
        f'<div class="impact-score">{impact["score"]}</div>'
        f'<p style="color:#e6edf3;font-size:18px;">{impact["emoji"]} {impact["risk_level"]} Risk</p>'
        f'<p style="color:#8b949e;font-size:12px;">'
        f'Correlation: {correlation["correlation"]:.3f} ({correlation["strength"]}) | '
        f'Avg AQI: {int(aqi_df["aqi"].mean())} | '
        f'p-value: {correlation["p_value"]:.4f}'
        f'</p>'
        f'</div>',
        unsafe_allow_html=True,
    )

# ──────────────────────────────────────────────
# Footer
# ──────────────────────────────────────────────
st.markdown("---")
st.markdown(
    '<p style="text-align:center;color:#484f58;font-size:12px;">'
    'Eco-Pulse v1.0 | Built with Streamlit + PyDeck | '
    'Data sources: TomTom, OpenWeather (simulated fallback active)'
    '</p>',
    unsafe_allow_html=True,
)
