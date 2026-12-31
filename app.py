import os
import time
import socket
import sqlite3
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import psutil
import requests
import streamlit as st

st.set_page_config(
    page_title="DevOps Monitoring & Alerting Hub",
    page_icon="📊",
    layout="wide",
)

# Custom aesthetic dark-inspired styling
st.markdown("""
<style>
    :root {
        --bg: #080d17;
        --panel: rgba(17, 24, 39, 0.92);
        --panel-border: rgba(148, 163, 184, 0.12);
        --text: #e5edf7;
        --muted: #8b9bb0;
        --cyan: #38bdf8;
        --violet: #8b5cf6;
        --green: #34d399;
        --amber: #fbbf24;
        --red: #fb7185;
    }

    .stApp {
        background:
            radial-gradient(circle at 85% 0%, rgba(56, 189, 248, 0.10), transparent 24rem),
            radial-gradient(circle at 15% 20%, rgba(139, 92, 246, 0.08), transparent 22rem),
            var(--bg);
        color: var(--text);
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stToolbar"] {
        right: 1rem;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(13, 20, 33, 0.98), rgba(8, 13, 23, 0.98));
        border-right: 1px solid var(--panel-border);
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {
        color: var(--text);
        letter-spacing: -0.02em;
    }

    [data-testid="stSidebar"] hr {
        border-color: var(--panel-border);
    }

    .block-container {
        max-width: 1480px;
        padding-top: 2.5rem;
        padding-bottom: 3rem;
    }

    .dashboard-hero {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 1.5rem;
        margin-bottom: 1.25rem;
        padding: 1.35rem 1.5rem;
        border: 1px solid var(--panel-border);
        border-radius: 18px;
        background:
            linear-gradient(135deg, rgba(56, 189, 248, 0.10), rgba(139, 92, 246, 0.06)),
            rgba(11, 18, 31, 0.88);
        box-shadow: 0 18px 50px rgba(0, 0, 0, 0.24);
        backdrop-filter: blur(18px);
    }

    .banner-frame {
        overflow: hidden;
        margin: 0 0 1.25rem;
        border: 1px solid var(--panel-border);
        border-radius: 18px;
        background: rgba(11, 18, 31, 0.88);
        box-shadow: 0 18px 50px rgba(0, 0, 0, 0.24);
    }

    .banner-frame img {
        width: 100%;
        max-height: 330px;
        object-fit: cover;
        display: block;
    }

    .hero-copy h1 {
        margin: 0;
        font-size: clamp(1.55rem, 2.3vw, 2.25rem);
        line-height: 1.1;
        letter-spacing: -0.045em;
        color: #f8fafc;
    }

    .hero-copy p {
        margin: 0.55rem 0 0;
        color: var(--muted);
        font-size: 0.92rem;
    }

    .host-pill {
        flex: 0 0 auto;
        display: flex;
        align-items: center;
        gap: 0.6rem;
        padding: 0.65rem 0.85rem;
        border: 1px solid rgba(52, 211, 153, 0.18);
        border-radius: 999px;
        background: rgba(52, 211, 153, 0.07);
        color: #a7f3d0;
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 0.78rem;
    }

    .host-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: var(--green);
        box-shadow: 0 0 14px rgba(52, 211, 153, 0.9);
    }

    [data-testid="stMetric"] {
        position: relative;
        overflow: hidden;
        min-height: 130px;
        padding: 1.05rem 1.15rem 0.85rem;
        border: 1px solid var(--panel-border);
        border-radius: 16px;
        background:
            linear-gradient(145deg, rgba(30, 41, 59, 0.72), rgba(15, 23, 42, 0.92));
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.16);
    }

    [data-testid="stMetric"]::before {
        content: "";
        position: absolute;
        left: 0;
        top: 0;
        bottom: 0;
        width: 3px;
        background: linear-gradient(180deg, var(--cyan), var(--violet));
    }

    [data-testid="stMetricLabel"] {
        color: var(--muted) !important;
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 700;
    }

    [data-testid="stMetricValue"] {
        color: #f8fafc !important;
        font-size: 2rem;
        letter-spacing: -0.04em;
    }

    [data-testid="stMetricDelta"] {
        color: #94a3b8 !important;
    }

    .alert-box {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        padding: 0.85rem 1rem;
        border-radius: 12px;
        margin: 0.25rem 0 0.85rem;
        font-weight: 650;
        backdrop-filter: blur(12px);
    }

    .alert-crit {
        background: linear-gradient(90deg, rgba(251, 113, 133, 0.13), rgba(251, 113, 133, 0.04));
        border: 1px solid rgba(251, 113, 133, 0.24);
        border-left: 4px solid var(--red);
        color: #fecdd3;
    }

    .alert-ok {
        background: linear-gradient(90deg, rgba(52, 211, 153, 0.13), rgba(52, 211, 153, 0.04));
        border: 1px solid rgba(52, 211, 153, 0.20);
        border-left: 4px solid var(--green);
        color: #a7f3d0;
    }

    [data-testid="stPlotlyChart"],
    [data-testid="stDataFrame"] {
        border: 1px solid var(--panel-border);
        border-radius: 16px;
        background: rgba(12, 18, 31, 0.76);
        box-shadow: 0 14px 34px rgba(0, 0, 0, 0.16);
        overflow: hidden;
    }

    [data-testid="stSubheader"] {
        margin-top: 0.4rem;
    }

    [data-testid="stSubheader"] h3 {
        color: #dbe7f5;
        font-size: 1.05rem;
        letter-spacing: -0.015em;
    }

    [data-testid="stDivider"] hr {
        border-color: var(--panel-border);
        margin: 1.25rem 0;
    }

    [data-baseweb="slider"] div[role="slider"] {
        background-color: var(--cyan) !important;
        box-shadow: 0 0 16px rgba(56, 189, 248, 0.32);
    }

    [data-testid="stTextInput"] input {
        border-radius: 10px;
        border-color: var(--panel-border);
        background: rgba(15, 23, 42, 0.90);
        color: var(--text);
    }

    [data-testid="stButton"] button {
        border: 1px solid rgba(56, 189, 248, 0.22);
        border-radius: 10px;
        background: linear-gradient(135deg, rgba(56, 189, 248, 0.16), rgba(139, 92, 246, 0.12));
        color: #dff6ff;
        font-weight: 700;
        transition: all 160ms ease;
    }

    [data-testid="stButton"] button:hover {
        border-color: rgba(56, 189, 248, 0.48);
        box-shadow: 0 8px 22px rgba(56, 189, 248, 0.12);
        transform: translateY(-1px);
    }

    @media (max-width: 700px) {
        .block-container {
            padding: 1.25rem 0.75rem 2rem;
        }
        .dashboard-hero {
            align-items: flex-start;
            flex-direction: column;
        }
        [data-testid="stMetric"] {
            min-height: 118px;
        }
    }
</style>
""", unsafe_allow_html=True)

DB_PATH = "metrics_history.db"
BANNER_PATH = os.path.join(os.path.dirname(__file__), "assets", "devops-banner.png")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS metrics (
            timestamp TEXT,
            cpu_pct REAL,
            mem_pct REAL,
            disk_pct REAL,
            net_sent_mb REAL,
            net_recv_mb REAL
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            timestamp TEXT,
            severity TEXT,
            metric TEXT,
            value REAL,
            threshold REAL,
            message TEXT
        )
    """)
    conn.commit()
    conn.close()

def record_metrics(cpu, mem, disk, net_sent, net_recv):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.now().strftime("%H:%M:%S")
    c.execute(
        "INSERT INTO metrics VALUES (?, ?, ?, ?, ?, ?)",
        (now, cpu, mem, disk, net_sent, net_recv),
    )
    conn.commit()
    conn.close()

def record_alert(severity, metric, value, threshold, message):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute(
        "INSERT INTO alerts VALUES (?, ?, ?, ?, ?, ?)",
        (now, severity, metric, value, threshold, message),
    )
    conn.commit()
    conn.close()

def get_recent_metrics(limit=25):
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(f"SELECT * FROM metrics ORDER BY rowid DESC LIMIT {limit}", conn)
    conn.close()
    return df.iloc[::-1] if not df.empty else df

def get_recent_alerts(limit=15):
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(f"SELECT * FROM alerts ORDER BY rowid DESC LIMIT {limit}", conn)
    conn.close()
    return df

def check_endpoint(url, timeout=3):
    try:
        start = time.time()
        r = requests.get(url, timeout=timeout)
        latency = round((time.time() - start) * 1000, 1)
        return r.status_code, latency
    except Exception:
        return None, None

init_db()

# Sidebar
st.sidebar.markdown("### Control Panel")
st.sidebar.caption("Tune monitoring thresholds")
st.sidebar.divider()
cpu_thresh = st.sidebar.slider("CPU Alert Threshold (%)", 20, 95, 75)
mem_thresh = st.sidebar.slider("Memory Alert Threshold (%)", 20, 95, 80)
disk_thresh = st.sidebar.slider("Disk Alert Threshold (%)", 20, 95, 85)
st.sidebar.divider()
endpoint_url = st.sidebar.text_input("Service Health URL", value="https://httpbin.org/status/200")

if st.sidebar.button("Collect New Sample", use_container_width=True):
    st.rerun()

# Header
st.markdown(f"""
<div class="dashboard-hero">
    <div class="hero-copy">
        <h1>Infrastructure Command Center</h1>
        <p>Real-time system telemetry, endpoint health, and automated alerting</p>
    </div>
    <div class="host-pill"><span class="host-dot"></span><span>HOST · {socket.gethostname()}</span></div>
</div>
""", unsafe_allow_html=True)

if os.path.exists(BANNER_PATH):
    st.markdown('<div class="banner-frame">', unsafe_allow_html=True)
    st.image(BANNER_PATH, use_column_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# Live telemetry
cpu_pct = psutil.cpu_percent(interval=0.4)
mem = psutil.virtual_memory()
disk = psutil.disk_usage("/")
net = psutil.net_io_counters()
net_sent_mb = round(net.bytes_sent / (1024 * 1024), 2)
net_recv_mb = round(net.bytes_recv / (1024 * 1024), 2)

record_metrics(cpu_pct, mem.percent, disk.percent, net_sent_mb, net_recv_mb)

# Check thresholds & log alerts
active_alerts = []
if cpu_pct >= cpu_thresh:
    msg = f"High CPU usage detected: {cpu_pct:.1f}% (threshold {cpu_thresh}%)"
    active_alerts.append(("CRITICAL", "CPU", cpu_pct, cpu_thresh, msg))
    record_alert("CRITICAL", "CPU", cpu_pct, cpu_thresh, msg)
if mem.percent >= mem_thresh:
    msg = f"High Memory usage detected: {mem.percent:.1f}% (threshold {mem_thresh}%)"
    active_alerts.append(("CRITICAL", "Memory", mem.percent, mem_thresh, msg))
    record_alert("CRITICAL", "Memory", mem.percent, mem_thresh, msg)
if disk.percent >= disk_thresh:
    msg = f"High Disk usage detected: {disk.percent:.1f}% (threshold {disk_thresh}%)"
    active_alerts.append(("WARNING", "Disk", disk.percent, disk_thresh, msg))
    record_alert("WARNING", "Disk", disk.percent, disk_thresh, msg)

# KPI Row
k1, k2, k3, k4 = st.columns(4)
k1.metric("CPU Utilization", f"{cpu_pct:.1f}%", delta="Normal" if cpu_pct < cpu_thresh else "High", delta_color="normal" if cpu_pct < cpu_thresh else "inverse")
k2.metric("Memory Usage", f"{mem.percent:.1f}%", delta=f"{mem.used/(1024**3):.1f}/{mem.total/(1024**3):.1f} GB")
k3.metric("Disk Usage (/)", f"{disk.percent:.1f}%", delta=f"{disk.free/(1024**3):.1f} GB free")

status_code, latency = check_endpoint(endpoint_url)
if status_code == 200:
    k4.metric("Endpoint Health", f"UP ({status_code})", delta=f"{latency} ms")
else:
    k4.metric("Endpoint Health", "DOWN", delta="Check service", delta_color="inverse")

st.divider()

# Active Alert Banner
if active_alerts:
    for sev, met, val, thr, msg in active_alerts:
        st.markdown(f'<div class="alert-box alert-crit">🚨 [{sev}] {msg}</div>', unsafe_allow_html=True)
else:
    st.markdown('<div class="alert-box alert-ok">✅ All system metrics are within healthy thresholds. No active alerts.</div>', unsafe_allow_html=True)

# Gauge & Trend Charts
c1, c2, c3 = st.columns(3)
def make_gauge(title, value, threshold):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={"text": title},
        gauge={
            "axis": {"range": [0, 100]},
            "bar": {"color": "#f85149" if value >= threshold else "#58a6ff"},
            "steps": [
                {"range": [0, threshold], "color": "#21262d"},
                {"range": [threshold, 100], "color": "#3d1418"},
            ],
            "threshold": {"line": {"color": "yellow", "width": 3}, "thickness": 0.75, "value": threshold},
        }
    ))
    fig.update_layout(height=250, margin=dict(l=20, r=20, t=40, b=10))
    return fig

with c1:
    fig = make_gauge("CPU (%)", cpu_pct, cpu_thresh)
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font={"color": "#dbe7f5"})
    st.plotly_chart(fig, use_container_width=True)
with c2:
    fig = make_gauge("Memory (%)", mem.percent, mem_thresh)
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font={"color": "#dbe7f5"})
    st.plotly_chart(fig, use_container_width=True)
with c3:
    fig = make_gauge("Disk (%)", disk.percent, disk_thresh)
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font={"color": "#dbe7f5"})
    st.plotly_chart(fig, use_container_width=True)

hist_df = get_recent_metrics(25)
if not hist_df.empty:
    st.subheader("Live System Utilization Trend")
    fig_line = px.line(
        hist_df,
        x="timestamp",
        y=["cpu_pct", "mem_pct", "disk_pct"],
        markers=True,
        labels={"value": "Usage (%)", "timestamp": "Time", "variable": "Metric"},
        color_discrete_sequence=["#38bdf8", "#8b5cf6", "#34d399"],
    )
    fig_line.update_layout(
        height=340,
        legend_title_text="Resource",
        paper_bgcolor="rgba(12,18,31,0)",
        plot_bgcolor="rgba(12,18,31,0)",
        font={"color": "#a9b7c9"},
        hovermode="x unified",
        margin=dict(l=20, r=20, t=30, b=20),
    )
    fig_line.update_xaxes(showgrid=False, zeroline=False, linecolor="rgba(148,163,184,0.16)")
    fig_line.update_yaxes(gridcolor="rgba(148,163,184,0.10)", zeroline=False, range=[0, 100])
    st.plotly_chart(fig_line, use_container_width=True)

# Alert Logs
st.subheader("Alert History Log (SQLite)")
alerts_df = get_recent_alerts(15)
if alerts_df.empty:
    st.info("No historical alerts triggered yet. Lower a threshold slider in the sidebar to test automated alerting.")
else:
    st.dataframe(alerts_df, use_container_width=True)
