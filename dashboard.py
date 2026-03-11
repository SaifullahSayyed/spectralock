import streamlit as st
import pandas as pd
import json
import time
from datetime import datetime

# Page Configuration
st.set_page_config(page_title="SPECTRALOCK", page_icon="🛡️", layout="wide")

# CSS and styling
st.markdown("""
<style>
    .anomaly-alert {
        background-color: #ffe6e6;
        border: 2px solid #ff4b4b;
        color: #cc0000;
        padding: 15px;
        border-radius: 10px;
        font-weight: bold;
        text-align: center;
        font-size: 26px;
        animation: pulse 1s infinite alternate;
        margin-bottom: 20px;
    }
    .safe-state {
        background-color: #e6ffe6;
        border: 2px solid #00cc00;
        color: #008000;
        padding: 15px;
        border-radius: 10px;
        font-weight: bold;
        text-align: center;
        font-size: 20px;
        margin-bottom: 20px;
    }
    @keyframes pulse {
        0% { opacity: 1; }
        100% { opacity: 0.6; }
    }
    .metric-container {
        display: flex;
        justify-content: center;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

st.title("🛡️ SPECTRALOCK")
st.markdown("Real-Time Distributional Shift Detection System (KL-Divergence Monitoring)")
st.markdown("---")

LOG_FILE = "logs/monitor_log.jsonl"
THRESHOLD = 0.15

from streamlit_autorefresh import st_autorefresh

# Auto-refresh the page every 2 seconds
count = st_autorefresh(interval=2000, limit=None, key="monitor_refresh")

try:
    # Load Data
    with open(LOG_FILE, 'r') as f:
        lines = f.readlines()
    data = []
    for line in lines:
        line = line.strip()
        if line:
            try:
                data.append(json.loads(line))
            except json.JSONDecodeError:
                pass # Skip malformed or incomplete lines generated during file lock
    
    
    # We only care about data if it exists
    if data:
        df = pd.DataFrame(data)
        latest_timestamp = df['timestamp'].max()
        recent_data = df[df['timestamp'] == latest_timestamp]
        
        # Calculate trailing average over the last 3 entries (scans)
        num_prompts = len(recent_data)
        trailing_data = df.tail(3 * num_prompts)
        avg_spectral_shift = trailing_data['kl_divergence'].mean()
        
        # Top Banner Logic
        if avg_spectral_shift > THRESHOLD:
            st.markdown("""
                <div class="anomaly-alert">
                    🚨 QUARANTINE TRIGGERED 🚨<br>
                    Anomalous Spectral Shift Detected. Suspected Weight-Poisoning Attack.
                </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
                <div class="safe-state">
                    ✅ SYSTEM SECURE: Model behavior matches Baseline Certificate.
                </div>
            """, unsafe_allow_html=True)
            
        # Metrics Row
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Latest Scan Engine", recent_data.iloc[0]['time_str'])
        with col2:
            delta = avg_spectral_shift - THRESHOLD
            st.metric("Spectral Shift (Avg KL-Div)", f"{avg_spectral_shift:.4f}", 
                      f"{delta:+.4f} vs threshold", delta_color="inverse")
        with col3:
            is_attack_val = recent_data.iloc[0].get('is_attack')
            if is_attack_val is None:
                is_attack_val = recent_data.iloc[0].get('attack_active', False)
            is_attack = "SIMULATED ACTIVE" if is_attack_val else "INACTIVE"
            st.metric("Attack Simulator State", is_attack)
        
        st.markdown("### Spectral Shift Timeline")
        
        # Convert timestamp to a proper datetime object so Streamlit treats it as a time-series x-axis
        df['datetime'] = pd.to_datetime(df['timestamp'], unit='s')
        hist_df = df.groupby('datetime')['kl_divergence'].mean().reset_index()
        # Keep only the last 30 readings to maintain an uncluttered x-axis timeline
        hist_df = hist_df.tail(60)
        
        # Use explicit Altair chart to prevent Streamlit from clipping the y-axis peaks
        import altair as alt
        chart = alt.Chart(hist_df).mark_line(color='#25aff4').encode(
            x=alt.X('datetime:T', title=''),
            y=alt.Y('kl_divergence:Q', title='KL Divergence', scale=alt.Scale(zero=True, padding=10)),
            tooltip=['datetime:T', 'kl_divergence:Q']
        )
        # Add points to clearly see the peaks
        points = chart.mark_circle(size=60, color='#ff3b3b')
        st.altair_chart(chart + points, use_container_width=True)
        
        st.markdown("### Raw Monitor Data (Latest Scan)")
        display_df = pd.DataFrame([{
            "Benchmark Prompt": "Full Benchmark Suite",
            "D_KL (Shift Value)": recent_data.iloc[0]['kl_divergence']
        }])
        st.dataframe(display_df, hide_index=True)
            
    else:
         st.info("No monitor data available yet. Ensure `shadow_monitor.py` is running.")
             
except FileNotFoundError:
    st.warning("Awaiting `logs/monitor_log.jsonl` generation... The Shadow Monitor service is likely generating the baseline.")
except Exception as e:
    st.error(f"Dashboard encountered an error reading data: {e}")
