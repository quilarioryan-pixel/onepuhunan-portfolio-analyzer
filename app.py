import streamlit as st
import pandas as pd
import io
import os

st.set_page_config(page_title="OnePuhunan Portfolio Analyzer", page_icon="📊", layout="wide")

# Custom CSS Theme (Executive Navy, Emerald & Slate)
st.markdown("""
<style>
    .stApp { background-color: #f4f6f9; }
    .hero-banner {
        background: linear-gradient(135deg, #0f2c59 0%, #1d4ed8 100%);
        padding: 22px 28px;
        border-radius: 12px;
        color: white;
        margin-bottom: 20px;
        box-shadow: 0 4px 12px rgba(15, 44, 89, 0.15);
    }
    .hero-banner h1 { margin: 0; font-size: 26px; font-weight: 700; color: #ffffff; }
    .hero-banner p { margin: 6px 0 0 0; font-size: 14px; color: #dbeafe; }
    .kpi-card {
        background: white;
        padding: 16px 20px;
        border-radius: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        border-left: 5px solid #1d4ed8;
        margin-bottom: 12px;
    }
    .kpi-active { border-left-color: #10b981; }
    .kpi-pdp { border-left-color: #f59e0b; }
    .kpi-pdnp { border-left-color: #ef4444; }
    .kpi-total { border-left-color: #0f2c59; }
    .kpi-title { font-size: 12px; font-weight: 600; color: #64748b; text-transform: uppercase; letter-spacing: 0.5px; }
    .kpi-value { font-size: 22px; font-weight: 700; color: #0f172a; margin: 4px 0; }
    .kpi-sub { font-size: 13px; color: #475569; }
    span[data-baseweb="tag"] { background-color: #1e40af !important; color: white !important; }
    .stDownloadButton > button {
        background-color: #059669 !important;
        color: white !important;
        font-weight: 600 !important;
        border-radius: 8px !important;
        border: none !important;
        padding: 8px 20px !important;
    }
    .stDownloadButton > button:hover { background-color: #047857 !important; }
</style>
""", unsafe_allow_html=True)

APP_PASSWORD = os.environ.get("APP_PASSWORD", "onepuhunan2027")

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.markdown('<div class="hero-banner"><h1>OnePuhunan Portfolio Analyzer</h1><p>Secure Branch Access Portal</p></div>', unsafe_allow_html=True)
    col_l, _ = st.columns([1, 2])
    with col_l:
        pwd = st.text_input("Enter Branch Access Password:", type="password")
        if st.button("Login", type="primary"):
            if pwd == APP_PASSWORD:
                st.session_state.authenticated = True
                st.rerun()
            else:
                st.error("Incorrect password.")
    st.stop()

MASTER_FILE = "centers_master.xlsx"
CENTER_COLS = [
    "Loan group customer effective name",
    "Sales Officer",
    "Collection time",
    "Relation officer",
    "Senior Account officer"
]

def clean_val(val):
    s = str(val).strip()
    return "" if s.lower() in ("nan", "none", "#n/a", "nat") else s

def format_time_12h(val):
    s = clean_val(val)
    if not s:
        return ""
    try:
        return pd.to_datetime(s).strftime("%I:%M %p").lstrip("0")
    except Exception:
        return s

if "df_centers" not in st.session_state:
    if os.path.exists(MASTER_FILE):
        df_c = pd.read_excel(MASTER_FILE).fillna("")
        for col in CENTER_COLS:
            if col not in df_c.columns:
                df_c[col] = ""
        df_c = df_c[CENTER_COLS].map(clean_val)
        df_c["Collection time"] = df_c["Collection time"].apply(format_time_12h)
        st.session_state.df_centers = df_c
    else:
        st.session_state.df_centers = pd.DataFrame(columns=CENTER_COLS)

st.markdown("""
<div class="hero-banner">
    <h1>OnePuhunan — Center Manager & Loan Portfolio Analyzer</h1>
    <p>Executive Portfolio Breakdown • Officer & Branch PAR Monitoring • Automated HTL Classification</p>
</div>
""", unsafe_allow_html=True)

tab1, tab2 = st.tabs(["📊 1. Loan Portfolio Analyzer", "🏢 2. Center & Officer Master List"])
