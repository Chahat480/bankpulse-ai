"""
BankPulse AI - Banking Financial Intelligence Platform (v11.0 - Kinetic Motion & Aurora Glass UI)
Early-warning analytics for bank financial health (ANCP, Team T01).
Team: Jigyas Nira Borah, Chatleen Kaur, George Thomas
Run: streamlit run capstone_final_project_4.py
"""
import io
import os
import json
import re
import zlib
import threading
import time
import urllib.request
import urllib.error
import hashlib
import html
import textwrap
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone, timedelta

import warnings
import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio

px.defaults.template = "plotly_dark"
warnings.filterwarnings("ignore")

# ============================================================
# SECTION 1: PAGE CONFIGURATION & FILE PATHS
# ============================================================

st.set_page_config(
    page_title="BankPulse AI | Kinetic Institutional Banking Intelligence",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE, "D4", "D4_Annual_Modelling_Dataset_v2.csv")
if not os.path.exists(DATA_FILE) and os.path.exists(os.path.join(BASE, "D4_Annual_Modelling_Dataset_v2.csv")):
    DATA_FILE = os.path.join(BASE, "D4_Annual_Modelling_Dataset_v2.csv")

PILLAR3_FILE = os.path.join(BASE, "D4", "D4_Pillar3_Ratios.csv")
OUTPUT = os.path.join(BASE, "BankPulse_AI_Outputs")
EXTERNAL_DATA_DIR = os.path.join(BASE, "BankPulse_AI_External_Data")
SOURCE_CONFIG_FILE = os.path.join(EXTERNAL_DATA_DIR, "source_config.json")
FETCH_LOG_FILE = os.path.join(EXTERNAL_DATA_DIR, "fetch_log.csv")

NEWS_CACHE_FILE = os.path.join(EXTERNAL_DATA_DIR, "Live_Financial_News.csv")
NEWS_FETCH_LOG_FILE = os.path.join(EXTERNAL_DATA_DIR, "Live_News_Fetch_Log.csv")

OFFICIAL_NEWS_FEEDS = [
    {"name": "RBI Press Releases", "url": "https://www.rbi.org.in/pressreleases_rss.xml"},
    {"name": "RBI Notifications", "url": "https://www.rbi.org.in/notifications_rss.xml"},
    {"name": "NSE Announcements", "url": "https://nsearchives.nseindia.com/content/RSS/Online_announcements.xml"},
    {"name": "NSE Corporate Actions", "url": "https://nsearchives.nseindia.com/content/RSS/Corporate_action.xml"},
    {"name": "BSE Notices", "url": "https://www.bseindia.com/data/xml/notices.xml"},
    {"name": "SEBI Updates", "url": "https://www.sebi.gov.in/sebirss.xml"},
]
STOCK_PRICE_FILE = os.path.join(BASE, "D6", "Stock_Data", "D6_Stock_Prices.xlsx")
os.makedirs(EXTERNAL_DATA_DIR, exist_ok=True)

TOP_FILE = os.path.join(OUTPUT, "BankPulse_Top_10_Percent_Anomalies.csv")
ALL_FILE = os.path.join(OUTPUT, "BankPulse_All_Anomaly_Results.csv")

# ============================================================
# SECTION 2: KINETIC AURORA GLASS DESIGN SYSTEM (v11.0)
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');

:root {
  --bg: #080b14;
  --panel: #0f1526;
  --panel2: #151d33;
  --ink: #f1f5f9;
  --muted: #94a3b8;
  --line: rgba(56, 189, 248, 0.22);
  --emerald: #22d3ee;
  --violet: #a855f7;
  --gold: #f5c76b;
  --glow: rgba(34, 211, 238, 0.22);
  --spring: cubic-bezier(0.16, 1, 0.3, 1);
  --ease: cubic-bezier(0.4, 0, 0.2, 1);
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    color: var(--ink);
    -webkit-font-smoothing: antialiased;
}

::selection { background: rgba(34, 211, 238, 0.35); color: #ffffff; }

* { scrollbar-width: thin; scrollbar-color: #1e293b transparent; }
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #1e293b; border-radius: 99px; }
::-webkit-scrollbar-thumb:hover { background: #22d3ee; }

.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stMainBlockContainer"] {
    background: #080b14 !important;
    color: var(--ink) !important;
}

/* Living Multi-Layered Cyber Cyan, Violet & Gold Aurora Mesh Background */
[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(ellipse 75% 48% at 50% -8%, rgba(34, 211, 238, 0.20), transparent 70%),
        radial-gradient(ellipse 46% 36% at 94% 14%, rgba(168, 85, 247, 0.16), transparent 65%),
        radial-gradient(ellipse 42% 38% at 4% 62%, rgba(245, 199, 107, 0.10), transparent 68%),
        linear-gradient(rgba(255, 255, 255, 0.022) 1px, transparent 1px) 0 0 / 48px 48px,
        linear-gradient(90deg, rgba(255, 255, 255, 0.022) 1px, transparent 1px) 0 0 / 48px 48px,
        #080b14 !important;
    overflow-x: hidden;
}

.bp-aurora-bg {
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    overflow: hidden;
}
.bp-orb {
    position: absolute;
    border-radius: 50%;
    filter: blur(95px);
    opacity: 0.34;
    will-change: transform;
}
.bp-orb-1 {
    width: 440px; height: 440px;
    top: -90px; left: 14%;
    background: radial-gradient(circle, rgba(34, 211, 238, 0.42), transparent 70%);
    animation: bpOrbFloat1 16s ease-in-out infinite alternate;
}
.bp-orb-2 {
    width: 380px; height: 380px;
    top: 32%; right: 6%;
    background: radial-gradient(circle, rgba(168, 85, 247, 0.35), transparent 70%);
    animation: bpOrbFloat2 20s ease-in-out infinite alternate;
}
.bp-orb-3 {
    width: 420px; height: 420px;
    bottom: 4%; left: 8%;
    background: radial-gradient(circle, rgba(245, 199, 107, 0.25), transparent 70%);
    animation: bpOrbFloat3 18s ease-in-out infinite alternate;
}

@keyframes bpOrbFloat1 {
    0%   { transform: translate3d(0, 0, 0) scale(1); }
    100% { transform: translate3d(95px, 65px, 0) scale(1.18); }
}
@keyframes bpOrbFloat2 {
    0%   { transform: translate3d(0, 0, 0) scale(1.05); }
    100% { transform: translate3d(-110px, -75px, 0) scale(0.92); }
}
@keyframes bpOrbFloat3 {
    0%   { transform: translate3d(0, 0, 0) scale(0.95); }
    100% { transform: translate3d(85px, -60px, 0) scale(1.14); }
}

[data-testid="stMainBlockContainer"] {
    position: relative;
    z-index: 1;
    max-width: 1580px;
    padding-top: 4.5rem !important;
    padding-bottom: 4rem;
    animation: bpPageSlideIn 0.55s var(--spring) both;
}

@keyframes bpPageSlideIn {
    from { opacity: 0; transform: translateY(16px) scale(0.992); filter: blur(4px); }
    to   { opacity: 1; transform: translateY(0) scale(1); filter: blur(0); }
}

@keyframes bpCardCascade {
    from { opacity: 0; transform: translateY(22px) scale(0.975); }
    to   { opacity: 1; transform: translateY(0) scale(1); }
}

@keyframes bpShimmerSweep {
    0%   { transform: translateX(-140%) skewX(-20deg); }
    50%  { transform: translateX(280%) skewX(-20deg); }
    100% { transform: translateX(280%) skewX(-20deg); }
}

@keyframes bpTickerScroll {
    0%   { transform: translate3d(0, 0, 0); }
    100% { transform: translate3d(-50%, 0, 0); }
}

@keyframes bpFloatBob {
    0%, 100% { transform: translateY(0px); }
    50%      { transform: translateY(-5px); }
}

@keyframes bpGradientFlow {
    0%   { background-position: 0% 50%; }
    50%  { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

@keyframes bpPulseRing {
    0%   { box-shadow: 0 0 0 0 rgba(34, 211, 238, 0.65); }
    70%  { box-shadow: 0 0 0 10px rgba(34, 211, 238, 0); }
    100% { box-shadow: 0 0 0 0 rgba(34, 211, 238, 0); }
}

/* Top Header */
[data-testid="stHeader"] {
    background: rgba(8, 11, 20, 0.65) !important;
    backdrop-filter: blur(18px) saturate(155%);
    -webkit-backdrop-filter: blur(18px) saturate(155%);
    border-bottom: 1px solid rgba(34, 211, 238, 0.16);
}
[data-testid="stDecoration"], [data-testid="stAppDeployButton"], .stAppDeployButton, .stDeployButton, [data-testid="stDeployButton"] { display: none !important; }
#MainMenu { visibility: hidden; }
footer { visibility: hidden; height: 0; }

/* Sidebar */
[data-testid="stSidebar"] {
    background:
        radial-gradient(ellipse at 0% 0%, rgba(34, 211, 238, 0.16), transparent 55%),
        radial-gradient(ellipse at 100% 100%, rgba(168, 85, 247, 0.12), transparent 50%),
        linear-gradient(180deg, #080b14 0%, #0f1526 55%, #151d33 100%) !important;
    border-right: 1px solid var(--line);
}
[data-testid="stSidebar"] * { color: #f1f5f9; }
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: 10px 12px;
    border: 1px solid transparent;
    border-radius: 12px;
    margin: 3px 0;
    font-weight: 600;
    transition: all 0.25s var(--spring);
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(34, 211, 238, 0.12);
    border-color: var(--line);
    transform: translateX(6px);
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
    background: linear-gradient(100deg, rgba(34, 211, 238, 0.22), rgba(168, 85, 247, 0.14));
    border-color: rgba(34, 211, 238, 0.48);
    box-shadow: inset 3px 0 0 #22d3ee, 0 8px 20px rgba(0, 0, 0, 0.35);
}

/* Typography */
h1, h2, h3, h4 {
    font-family: 'Plus Jakarta Sans', 'DM Sans', sans-serif;
    color: #f8fafc !important;
    letter-spacing: -0.5px;
}
h1 { font-size: 2.25rem !important; font-weight: 800 !important; }
h2 { font-size: 1.44rem !important; font-weight: 750 !important; }
h3 { font-size: 1.08rem !important; font-weight: 700 !important; }
.stMainBlockContainer h3 {
    display: flex;
    align-items: center;
    gap: 10px;
}
.stMainBlockContainer h3:before {
    content: "";
    width: 4px;
    height: 1.1em;
    border-radius: 4px;
    background: linear-gradient(180deg, #22d3ee, #a855f7, #f5c76b);
    box-shadow: 0 0 14px rgba(34, 211, 238, 0.65);
    flex-shrink: 0;
}
hr {
    border: 0 !important;
    height: 1px !important;
    background: linear-gradient(90deg, transparent, rgba(34, 211, 238, 0.42), rgba(168, 85, 247, 0.35), rgba(245, 199, 107, 0.28), transparent) !important;
    margin: 1.4rem 0 !important;
}

/* Live Terminal Ticker Ribbon */
.bp-ticker-wrap {
    width: 100%;
    overflow: hidden;
    background: linear-gradient(90deg, rgba(15, 21, 38, 0.94), rgba(21, 29, 51, 0.95), rgba(15, 21, 38, 0.94));
    backdrop-filter: blur(12px);
    border: 1px solid rgba(34, 211, 238, 0.26);
    border-radius: 14px;
    padding: 9px 0;
    margin-bottom: 18px;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.06);
    position: relative;
}
.bp-ticker-wrap:before, .bp-ticker-wrap:after {
    content: "";
    position: absolute;
    top: 0; bottom: 0; width: 48px;
    z-index: 2;
    pointer-events: none;
}
.bp-ticker-wrap:before { left: 0; background: linear-gradient(90deg, #080b14, transparent); }
.bp-ticker-wrap:after  { right: 0; background: linear-gradient(270deg, #080b14, transparent); }
.bp-ticker-track {
    display: flex;
    width: max-content;
    animation: bpTickerScroll 38s linear infinite;
}
.bp-ticker-wrap:hover .bp-ticker-track { animation-play-state: paused; }
.bp-ticker-item {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 0 22px;
    border-right: 1px solid rgba(255, 255, 255, 0.08);
    font-family: 'JetBrains Mono', monospace;
    font-size: 11.5px;
    white-space: nowrap;
    transition: transform 0.2s ease, background 0.2s ease;
}
.bp-ticker-item:hover { transform: scale(1.04); }
.bp-tk-sym { color: #f8fafc; font-weight: 700; }
.bp-tk-val { color: #22d3ee; font-weight: 600; }
.bp-tk-gold { color: #f5c76b; font-weight: 600; }
.bp-tk-tag {
    font-size: 9.5px;
    padding: 2px 6px;
    border-radius: 5px;
    background: rgba(34, 211, 238, 0.16);
    color: #22d3ee;
    font-weight: 700;
}

/* Staggered Cascade Entrance on Columns */
[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(1) { animation: bpCardCascade 0.55s var(--spring) 0.03s both; }
[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(2) { animation: bpCardCascade 0.55s var(--spring) 0.09s both; }
[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(3) { animation: bpCardCascade 0.55s var(--spring) 0.15s both; }
[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:nth-child(4) { animation: bpCardCascade 0.55s var(--spring) 0.21s both; }

/* Metric Cards with Interactive Spotlight & Spring Lift */
[data-testid="stMetric"] {
    background: linear-gradient(155deg, rgba(21, 29, 51, 0.94) 0%, rgba(15, 21, 38, 0.96) 100%) !important;
    border: 1px solid var(--line) !important;
    border-top: 1px solid rgba(34, 211, 238, 0.30) !important;
    border-radius: 18px !important;
    padding: 18px 20px !important;
    min-height: 115px;
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.06);
    position: relative;
    overflow: hidden;
    transition: transform 0.32s var(--spring), border-color 0.25s var(--ease), box-shadow 0.32s var(--ease);
}
[data-testid="stMetric"]:hover {
    transform: translateY(-6px) scale(1.015);
    border-color: rgba(34, 211, 238, 0.72) !important;
    box-shadow: 0 22px 46px rgba(0, 0, 0, 0.54), 0 0 28px rgba(34, 211, 238, 0.18);
}
[data-testid="stMetric"]:before {
    content: "";
    position: absolute;
    left: 0; top: 0; width: 4px; height: 100%;
    background: linear-gradient(180deg, #22d3ee, #a855f7, #f5c76b);
}
[data-testid="stMetric"]:after {
    content: "";
    position: absolute;
    top: 0; left: 0; width: 45%; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.05), transparent);
    transform: translateX(-140%) skewX(-20deg);
    transition: transform 0.7s ease;
    pointer-events: none;
}
[data-testid="stMetric"]:hover:after { transform: translateX(280%) skewX(-20deg); }
[data-testid="stMetricLabel"] {
    color: #94a3b8 !important;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 1.1px;
    text-transform: uppercase;
}
[data-testid="stMetricValue"] {
    color: #f8fafc !important;
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 1.75rem;
    font-weight: 800;
    letter-spacing: -0.7px;
    font-variant-numeric: tabular-nums;
}

/* Bento Chart Containers */
[data-testid="stPlotlyChart"] {
    background: linear-gradient(155deg, rgba(15, 21, 38, 0.92), rgba(10, 14, 26, 0.96)) !important;
    backdrop-filter: blur(10px);
    border: 1px solid var(--line) !important;
    border-top: 1px solid rgba(255, 255, 255, 0.09) !important;
    border-radius: 20px !important;
    padding: 14px 14px 8px !important;
    box-shadow: 0 16px 38px rgba(0, 0, 0, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.05);
    animation: bpCardCascade 0.6s var(--spring) both;
    transition: transform 0.32s var(--spring), border-color 0.25s var(--ease), box-shadow 0.32s var(--ease);
}
[data-testid="stPlotlyChart"]:hover {
    transform: translateY(-4px);
    border-color: rgba(168, 85, 247, 0.55) !important;
    box-shadow: 0 24px 50px rgba(0, 0, 0, 0.52), 0 0 34px rgba(168, 85, 247, 0.14);
}

/* Buttons & Magnetic Hover */
.stButton button, .stDownloadButton button, [data-testid="stFormSubmitButton"] button {
    background: linear-gradient(160deg, rgba(21, 32, 59, 0.94) 0%, rgba(15, 21, 38, 0.96) 100%) !important;
    color: #f1f5f9 !important;
    border: 1px solid rgba(34, 211, 238, 0.42) !important;
    border-radius: 14px !important;
    font-weight: 700 !important;
    padding: 0.65rem 1.1rem !important;
    min-height: 2.65rem !important;
    height: auto !important;
    white-space: normal !important;
    backdrop-filter: blur(8px);
    box-shadow: 0 6px 18px rgba(8, 11, 20, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.12) !important;
    position: relative;
    overflow: hidden;
    transition: transform 0.25s var(--spring), box-shadow 0.25s var(--ease), border-color 0.2s var(--ease);
}
.stButton button:hover, .stDownloadButton button:hover {
    background: linear-gradient(160deg, rgba(34, 211, 238, 0.22) 0%, rgba(168, 85, 247, 0.22) 100%) !important;
    border-color: #22d3ee !important;
    transform: translateY(-3px) scale(1.015);
    box-shadow: 0 14px 30px rgba(34, 211, 238, 0.28), inset 0 1px 0 rgba(255, 255, 255, 0.22) !important;
}
.stButton button:active { transform: translateY(0px) scale(0.98); }

.stButton button[kind="primary"], .stButton button[data-testid="stBaseButton-primary"],
.stDownloadButton button[kind="primary"] {
    background: linear-gradient(135deg, #22d3ee 0%, #a855f7 50%, #22d3ee 100%) !important;
    background-size: 200% 200% !important;
    animation: bpGradientFlow 5s ease infinite;
    color: #060913 !important;
    border: 1px solid rgba(255, 255, 255, 0.35) !important;
    box-shadow: 0 10px 28px rgba(34, 211, 238, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.5) !important;
}
.stButton button[kind="primary"] *, .stButton button[data-testid="stBaseButton-primary"] * { color: #060913 !important; font-weight: 800 !important; }

/* Top Pill Navigation Bar + Integrated Quick-Jump Dropdown */
div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"]:nth-child(8)) {
    position: relative !important;
    z-index: 50 !important;
    overflow: visible !important;
    align-items: center !important;
    gap: 0.4rem !important;
    padding: 6px 10px;
    background: rgba(15, 21, 38, 0.92);
    border: 1px solid rgba(56, 189, 248, 0.28);
    border-radius: 999px;
    backdrop-filter: blur(16px);
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.06);
    margin-bottom: 14px;
}
div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"]:nth-child(8)) > div[data-testid="stColumn"] {
    overflow: visible !important;
}
div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"]:nth-child(8)) div.stButton > button {
    position: relative;
    z-index: 2;
    background: transparent !important;
    border: 1px solid transparent !important;
    color: #cbd5e1 !important;
    border-radius: 999px !important;
    padding: 0.35rem 0.65rem !important;
    min-height: 2.35rem !important;
    height: 2.35rem !important;
    white-space: nowrap !important;
    box-shadow: none !important;
    transition: all 0.22s ease !important;
}
div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"]:nth-child(8)) div.stButton > button * {
    white-space: nowrap !important;
    font-size: 0.8rem !important;
}
div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"]:nth-child(8)) div.stButton > button:hover {
    background: rgba(34, 211, 238, 0.14) !important;
    color: #ffffff !important;
    transform: translateY(-1px);
}
/* Active Pill Button: High-Contrast Dark Navy Text on Cyan-Violet Gradient (Never Hidden) */
div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"]:nth-child(8)) div.stButton > button[kind="primary"],
div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"]:nth-child(8)) div.stButton > button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(135deg, #38bdf8 0%, #22d3ee 100%) !important;
    border: 1px solid rgba(255, 255, 255, 0.4) !important;
    box-shadow: 0 0 22px rgba(34, 211, 238, 0.48) !important;
}
div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"]:nth-child(8)) div.stButton > button[kind="primary"] *,
div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"]:nth-child(8)) div.stButton > button[data-testid="stBaseButton-primary"] *,
div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"]:nth-child(8)) div.stButton > button[kind="primary"] p,
div[data-testid="stHorizontalBlock"]:has(> div[data-testid="stColumn"]:nth-child(8)) div.stButton > button[data-testid="stBaseButton-primary"] p {
    color: #060913 !important;
    -webkit-text-fill-color: #060913 !important;
    font-weight: 800 !important;
    opacity: 1 !important;
    visibility: visible !important;
}


/* Navbar */
.bp-navbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 18px;
    padding: 12px 14px 12px 18px;
    background: linear-gradient(100deg, rgba(15, 21, 38, 0.95), rgba(21, 29, 51, 0.92));
    backdrop-filter: blur(18px) saturate(145%);
    border: 1px solid rgba(34, 211, 238, 0.28);
    border-radius: 999px;
    margin-bottom: 12px;
    box-shadow: 0 14px 36px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    position: relative;
    overflow: hidden;
}
.bp-navbar:before {
    content: "";
    position: absolute;
    left: 0; top: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(34, 211, 238, 0.85), rgba(168, 85, 247, 0.75), rgba(245, 199, 107, 0.7), transparent);
}
.bp-navbar:after {
    content: "";
    position: absolute;
    top: 0; left: 0;
    width: 35%; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(34, 211, 238, 0.12), transparent);
    animation: bpShimmerSweep 6s ease-in-out infinite;
    pointer-events: none;
}
.bp-brand {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 19px;
    font-weight: 800;
    color: #ffffff;
    display: flex;
    align-items: center;
    gap: 11px;
    letter-spacing: -0.4px;
    white-space: nowrap;
}
.bp-brand-star {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 34px; height: 34px;
    border-radius: 11px;
    background: linear-gradient(145deg, #22d3ee 0%, #a855f7 100%);
    color: #060913;
    font-size: 17px;
    box-shadow: 0 6px 18px rgba(34, 211, 238, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.5);
    animation: bpFloatBob 3.8s ease-in-out infinite;
}
.bp-nav-meta {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 10.5px;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: #94a3b8;
    padding: 8px 16px;
    background: rgba(34, 211, 238, 0.08);
    border: 1px solid rgba(34, 211, 238, 0.24);
    border-radius: 999px;
    white-space: nowrap;
}
.bp-nav-meta:before {
    content: "";
    flex-shrink: 0;
    width: 7px; height: 7px;
    border-radius: 50%;
    background: #22d3ee;
    animation: bpPulseRing 2.2s infinite;
}

/* Kinetic Hero Section */
.bp-hero-modern {
    background:
        radial-gradient(circle at 50% 0%, rgba(34, 211, 238, 0.24), transparent 56%),
        radial-gradient(circle at 12% 100%, rgba(168, 85, 247, 0.28), transparent 55%),
        radial-gradient(circle at 90% 15%, rgba(245, 199, 107, 0.16), transparent 48%),
        linear-gradient(180deg, #0f1526 0%, #080b14 100%);
    border: 1px solid rgba(34, 211, 238, 0.34);
    border-top: 1px solid rgba(168, 85, 247, 0.48);
    border-radius: 28px;
    padding: 46px 36px 40px;
    margin: 0 0 22px;
    text-align: center;
    box-shadow: 0 30px 70px rgba(0, 0, 0, 0.55), 0 0 65px rgba(34, 211, 238, 0.10), inset 0 1px 0 rgba(255, 255, 255, 0.1);
    position: relative;
    overflow: hidden;
    isolation: isolate;
    animation: bpCardCascade 0.7s var(--spring) both;
}
.bp-hero-modern:after {
    content: "";
    position: absolute;
    top: 0; left: 0;
    width: 30%; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.04), transparent);
    animation: bpShimmerSweep 8s ease-in-out infinite;
    pointer-events: none;
}
.bp-hero-kicker {
    display: inline-flex;
    align-items: center;
    gap: 9px;
    background: rgba(245, 199, 107, 0.11);
    border: 1px solid rgba(245, 199, 107, 0.42);
    color: #f5c76b;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
    text-transform: uppercase;
    padding: 7px 16px;
    border-radius: 999px;
    margin-bottom: 16px;
}
.bp-hero-kicker:before {
    content: "";
    width: 7px; height: 7px;
    border-radius: 50%;
    background: #22d3ee;
    animation: bpPulseRing 2.2s infinite;
}
.bp-hero-headline {
    font-family: 'Plus Jakarta Sans', sans-serif;
    background: linear-gradient(120deg, #ffffff 15%, #22d3ee 45%, #a855f7 72%, #f5c76b 90%, #ffffff 100%);
    background-size: 220% auto;
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: bpGradientFlow 8s linear infinite;
    font-size: 41px;
    font-weight: 800;
    line-height: 1.15;
    letter-spacing: -1.4px;
    max-width: 840px;
    margin: 0 auto 14px;
}
.bp-hero-sub {
    color: #94a3b8;
    font-size: 15.5px;
    line-height: 1.7;
    max-width: 700px;
    margin: 0 auto 22px;
}
.bp-float-pills { display: flex; flex-wrap: wrap; justify-content: center; gap: 10px; margin-top: 10px; }
.bp-float-pill {
    background: rgba(15, 21, 38, 0.88);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(56, 189, 248, 0.28);
    color: #e2e8f0;
    padding: 8px 15px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    gap: 7px;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.35);
    animation: bpFloatBob 4.2s ease-in-out infinite;
    transition: transform 0.25s var(--spring), border-color 0.25s ease, box-shadow 0.25s ease;
}
.bp-float-pill:nth-child(2) { animation-delay: 0.45s; }
.bp-float-pill:nth-child(3) { animation-delay: 0.9s; }
.bp-float-pill:nth-child(4) { animation-delay: 1.35s; }
.bp-float-pill:nth-child(5) { animation-delay: 1.8s; }
.bp-float-pill:hover {
    transform: translateY(-6px) scale(1.04);
    border-color: rgba(168, 85, 247, 0.72);
    box-shadow: 0 12px 26px rgba(168, 85, 247, 0.22);
}
.bp-float-pill span { color: #f5c76b; font-weight: 800; }

/* 3D Tiltable Bento Feature Cards */
.bp-feature-card, .bp-feature-card-highlight {
    border-radius: 22px;
    padding: 26px 24px;
    height: 100%;
    position: relative;
    overflow: hidden;
    transform-style: preserve-3d;
    will-change: transform;
    transition: transform 0.28s var(--spring), border-color 0.28s var(--ease), box-shadow 0.28s var(--ease);
}
.bp-feature-card {
    background: linear-gradient(165deg, rgba(21, 29, 51, 0.95) 0%, rgba(15, 21, 38, 0.97) 100%);
    border: 1px solid rgba(56, 189, 248, 0.22);
    border-top: 1px solid rgba(255, 255, 255, 0.09);
    box-shadow: 0 16px 36px rgba(0, 0, 0, 0.38), inset 0 1px 0 rgba(255, 255, 255, 0.04);
}
.bp-feature-card:hover {
    border-color: rgba(34, 211, 238, 0.65);
    box-shadow: 0 26px 54px rgba(0, 0, 0, 0.52), 0 0 42px rgba(34, 211, 238, 0.16);
}
.bp-feature-card-highlight {
    background:
        radial-gradient(circle at 100% 0%, rgba(245, 199, 107, 0.18), transparent 50%),
        radial-gradient(circle at 0% 100%, rgba(168, 85, 247, 0.25), transparent 55%),
        linear-gradient(165deg, #171f38 0%, #0f1526 100%);
    border: 1px solid rgba(168, 85, 247, 0.56);
    border-top: 1px solid rgba(245, 199, 107, 0.5);
    box-shadow: 0 20px 44px rgba(168, 85, 247, 0.22);
}
.bp-card-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 38px; height: 38px;
    border-radius: 12px;
    background: linear-gradient(145deg, rgba(34, 211, 238, 0.22), rgba(168, 85, 247, 0.22));
    border: 1px solid rgba(34, 211, 238, 0.45);
    color: #22d3ee;
    font-weight: 800;
    font-size: 15px;
    margin-bottom: 16px;
}
.bp-card-title { font-family: 'Plus Jakarta Sans', sans-serif; font-size: 18px; font-weight: 800; color: #ffffff; margin-bottom: 6px; letter-spacing: -0.3px; }
.bp-card-role { font-size: 11px; font-weight: 700; color: #f5c76b; text-transform: uppercase; letter-spacing: 1.3px; margin-bottom: 10px; }
.bp-card-desc { font-size: 13.5px; color: #94a3b8; line-height: 1.65; }

.bp-editorial-box {
    background:
        radial-gradient(circle at 0% 0%, rgba(34, 211, 238, 0.14), transparent 50%),
        linear-gradient(135deg, #0f1526 0%, #080b14 100%);
    border: 1px solid rgba(56, 189, 248, 0.24);
    border-left: 4px solid #a855f7;
    border-radius: 22px;
    padding: 30px 34px;
    margin: 20px 0;
    box-shadow: 0 18px 40px rgba(0, 0, 0, 0.38);
    transition: transform 0.3s var(--spring), border-color 0.3s ease;
}
.bp-editorial-box:hover { transform: translateY(-3px); border-color: rgba(168, 85, 247, 0.55); }
.bp-editorial-quote {
    font-family: 'Plus Jakarta Sans', sans-serif;
    font-size: 22px;
    font-weight: 700;
    line-height: 1.42;
    color: #f8fafc;
    letter-spacing: -0.5px;
}
.bp-editorial-quote span { color: #94a3b8; }

.bp-card {
    background: linear-gradient(145deg, #151d33, #0f1526 80%);
    border: 1px solid var(--line);
    border-top: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    padding: 16px 20px;
    margin-bottom: 12px;
    box-shadow: 0 8px 22px rgba(0, 0, 0, 0.32);
    transition: transform 0.25s var(--spring), border-color 0.25s ease;
}
.bp-card:hover { transform: translateY(-2px); border-color: rgba(34, 211, 238, 0.48); }
.bp-small { color: #94a3b8; font-size: 12px; }
.bp-trust {
    display: flex; align-items: center; gap: 10px;
    background: linear-gradient(100deg, rgba(34, 211, 238, 0.14), rgba(168, 85, 247, 0.10));
    border: 1px solid rgba(34, 211, 238, 0.38);
    color: #67e8f9;
    padding: 12px 16px;
    border-radius: 14px;
    font-size: 12.5px;
    font-weight: 700;
    margin: 4px 0 18px;
}
.bp-dot {
    height: 8px; width: 8px; border-radius: 50%;
    background: #22d3ee; display: inline-block;
    animation: bpPulseRing 2.2s infinite;
}
.bp-pagehead {
    padding: 20px 24px;
    border-radius: 20px;
    background:
        radial-gradient(circle at 95% 20%, rgba(168, 85, 247, 0.16), transparent 45%),
        linear-gradient(100deg, rgba(21, 29, 51, 0.94), rgba(15, 21, 38, 0.88));
    border: 1px solid var(--line);
    border-left: 4px solid #22d3ee;
    margin: 0 0 18px;
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.34);
}
.bp-pagehead .eyebrow { font-size: 10px; letter-spacing: 2px; color: #22d3ee; font-weight: 800; text-transform: uppercase; }
.bp-pagehead .headline { font-family: 'Plus Jakarta Sans', sans-serif; font-size: 26px; color: #f8fafc; font-weight: 800; margin: 3px 0 2px; letter-spacing: -0.5px; }
.bp-pagehead .sub { font-size: 12.5px; color: #94a3b8; }

.bp-investor-banner {
    background: linear-gradient(135deg, rgba(34, 211, 238, 0.16), rgba(168, 85, 247, 0.14));
    border: 1px solid rgba(245, 199, 107, 0.45);
    border-radius: 16px;
    padding: 16px 20px;
    margin-bottom: 14px;
}

/* Chat & Tables */
[data-testid="stChatMessage"] {
    background: linear-gradient(145deg, #151d33, #0f1526) !important;
    border: 1px solid rgba(56, 189, 248, 0.25) !important;
    border-radius: 18px !important;
    padding: 18px 22px !important;
    margin-bottom: 14px !important;
    color: #f1f5f9 !important;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.32), inset 0 1px 0 rgba(255, 255, 255, 0.05);
    animation: bpCardCascade 0.45s var(--spring) both;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    background: linear-gradient(145deg, rgba(168, 85, 247, 0.22), rgba(15, 21, 38, 0.95)) !important;
    border-color: rgba(168, 85, 247, 0.42) !important;
}
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li,
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li { color: #f1f5f9 !important; line-height: 1.68 !important; }
[data-testid="stChatMessage"] table, [data-testid="stMarkdownContainer"] table {
    width: 100% !important; border-collapse: separate !important; border-spacing: 0 !important;
    margin: 14px 0 !important; background: #0b101d !important; border: 1px solid rgba(56, 189, 248, 0.24) !important;
    border-radius: 14px !important; overflow: hidden !important;
}
[data-testid="stChatMessage"] th, [data-testid="stMarkdownContainer"] th {
    background: linear-gradient(180deg, #18223d, #11182c) !important;
    color: #22d3ee !important; font-weight: 700 !important; padding: 11px 14px !important;
    border-bottom: 1px solid rgba(56, 189, 248, 0.28) !important; font-size: 11.5px !important; text-transform: uppercase;
}
[data-testid="stChatMessage"] td, [data-testid="stMarkdownContainer"] td {
    color: #f1f5f9 !important; padding: 10px 14px !important; border-bottom: 1px solid rgba(255, 255, 255, 0.05) !important;
    font-size: 13.5px !important; font-variant-numeric: tabular-nums;
}
[data-testid="stChatMessage"] tr:hover td, [data-testid="stMarkdownContainer"] tr:hover td {
    background: rgba(34, 211, 238, 0.10) !important;
}

.stTextInput input, .stTextArea textarea, [data-testid="stChatInput"] textarea {
    background: #0b101d !important; border: 1px solid var(--line) !important;
    border-radius: 12px !important; color: #f8fafc !important;
}
.stSelectbox [data-baseweb="select"] > div, .stMultiSelect [data-baseweb="select"] > div {
    background: #0f1526 !important; border: 1px solid var(--line) !important;
    color: #f1f5f9 !important; border-radius: 12px !important;
}
span[data-baseweb="tag"] {
    background: linear-gradient(145deg, rgba(34, 211, 238, 0.22) 0%, rgba(168, 85, 247, 0.22) 100%) !important;
    border: 1px solid rgba(34, 211, 238, 0.5) !important;
    border-radius: 10px !important; color: #f8fafc !important; font-weight: 700 !important;
}
[data-testid="stTabs"] button[aria-selected="true"] {
    color: #22d3ee !important; border-bottom-color: #22d3ee !important;
    background: linear-gradient(180deg, transparent, rgba(34, 211, 238, 0.12));
}

@media (max-width: 900px) {
    .bp-hero-headline { font-size: 29px; }
    .bp-navbar { border-radius: 22px; flex-wrap: wrap; }
    .bp-nav-meta { display: none; }
}
@media (prefers-reduced-motion: reduce) {
    *, *:before, *:after { animation: none !important; transition: none !important; }
}
</style>
<div class="bp-aurora-bg">
    <div class="bp-orb bp-orb-1"></div>
    <div class="bp-orb bp-orb-2"></div>
    <div class="bp-orb bp-orb-3"></div>
</div>
""", unsafe_allow_html=True)

# ============================================================
# [MOTION LAYER] INTERACTIVE 3D TILT & CURSOR SPOTLIGHT ENGINE
# ============================================================

def inject_kinetic_motion_engine():
    """Attaches 3D perspective tilt, cursor spotlight, and Verdelo-style GSAP elastic slidePill navigation."""
    components.html(
        """
        <script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>
        <script>
        (function() {
            const doc = window.parent.document;

            function bindTilt() {
                const targets = doc.querySelectorAll(
                    '.bp-feature-card, .bp-feature-card-highlight, [data-testid="stMetric"], .bp-editorial-box'
                );
                targets.forEach(card => {
                    if (card.dataset.bpTiltBound) return;
                    card.dataset.bpTiltBound = '1';
                    card.addEventListener('mousemove', (e) => {
                        const rect = card.getBoundingClientRect();
                        const x = e.clientX - rect.left;
                        const y = e.clientY - rect.top;
                        const cx = rect.width / 2;
                        const cy = rect.height / 2;
                        const rotX = ((y - cy) / cy) * -4.2;
                        const rotY = ((x - cx) / cx) * 4.2;
                        card.style.transform = `perspective(900px) rotateX(${rotX.toFixed(2)}deg) rotateY(${rotY.toFixed(2)}deg) translateY(-5px)`;
                        card.style.backgroundImage = `radial-gradient(circle 240px at ${x}px ${y}px, rgba(34, 211, 238, 0.15), transparent 70%)`;
                    });
                    card.addEventListener('mouseleave', () => {
                        card.style.transform = '';
                        card.style.backgroundImage = '';
                    });
                });
            }

            function bindElasticNavPill() {
                const navBlocks = doc.querySelectorAll('div[data-testid="stHorizontalBlock"]');
                let navBar = null;
                navBlocks.forEach(block => {
                    const cols = block.querySelectorAll(':scope > div[data-testid="stColumn"]');
                    if (cols.length === 8) navBar = block;
                });
                if (!navBar) return;

                // Remove any legacy overlay pill that could hide button text
                const oldPill = navBar.querySelector('#bp-elastic-nav-pill');
                if (oldPill) oldPill.remove();

                const buttons = Array.from(navBar.querySelectorAll('div.stButton > button'));
                buttons.forEach(btn => {
                    const isSel = btn.getAttribute('kind') === 'primary' || btn.getAttribute('data-testid') === 'stBaseButton-primary';
                    btn.style.position = 'relative';
                    btn.style.zIndex = '5';
                    btn.style.color = isSel ? '#060913' : '#cbd5e1';
                    btn.querySelectorAll('*').forEach(el => {
                        el.style.color = isSel ? '#060913' : '#cbd5e1';
                        el.style.webkitTextFillColor = isSel ? '#060913' : '#cbd5e1';
                        el.style.fontWeight = isSel ? '800' : '600';
                        el.style.opacity = '1';
                        el.style.visibility = 'visible';
                    });
                });
            }

            bindTilt();
            bindElasticNavPill();
            const observer = new MutationObserver(() => {
                bindTilt();
                bindElasticNavPill();
            });
            observer.observe(doc.body, { childList: true, subtree: true });
            window.parent.addEventListener('resize', () => bindElasticNavPill());
        })();
        </script>
        """,
        height=0,
        width=0
    )

inject_kinetic_motion_engine()

# ============================================================
# [VISUAL LAYER] ANIMATED SPARKLINE + RADIAL RING KPI COMPONENT
# ============================================================

def _build_sparkline_svg(series_vals, stroke="#2cd49b", grad_id="spg"):
    """Generates a crisp inline SVG sparkline with area fill for KPI cards."""
    if not series_vals or len(series_vals) < 2:
        return ""
    clean = [float(v) for v in series_vals if pd.notna(v)]
    if len(clean) < 2:
        return ""
    w, h, pad = 110, 34, 4
    mn, mx = min(clean), max(clean)
    span = (mx - mn) if (mx - mn) > 1e-9 else 1.0
    pts = []
    for i, val in enumerate(clean):
        x = pad + (i / (len(clean) - 1)) * (w - 2 * pad)
        y = h - pad - ((val - mn) / span) * (h - 2 * pad)
        pts.append(f"{x:.1f},{y:.1f}")
    poly = " ".join(pts)
    area = f"{pad},{h-pad} {poly} {w-pad},{h-pad}"
    last_x, last_y = pts[-1].split(",")
    return (
        f'<svg class="kpi-spark" viewBox="0 0 {w} {h}" preserveAspectRatio="none">'
        f'<defs><linearGradient id="{grad_id}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{stroke}" stop-opacity="0.38"/>'
        f'<stop offset="100%" stop-color="{stroke}" stop-opacity="0.0"/>'
        f'</linearGradient></defs>'
        f'<polygon points="{area}" fill="url(#{grad_id})"/>'
        f'<polyline points="{poly}" fill="none" stroke="{stroke}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<circle cx="{last_x}" cy="{last_y}" r="3" fill="{stroke}"/>'
        f'</svg>'
    )


def render_animated_kpis(kpi_items, height=160):
    """
    Renders executive Bento KPI cards with count-up animation, interactive hover spotlight, and inline SVG sparklines.
    """
    cards_html = []
    for idx, item in enumerate(kpi_items):
        val = item.get("value")
        suffix = html.escape(str(item.get("suffix", "")))
        decimals = int(item.get("decimals", 2))
        label = html.escape(str(item.get("label", "")))
        sub = html.escape(str(item.get("sub", "")))
        fallback = html.escape(str(item.get("fallback", "N/A")))
        accent_type = item.get("accent", "emerald")
        stroke_col = "#f5c76b" if accent_type == "gold" else ("#a855f7" if accent_type == "violet" else "#22d3ee")
        spark_svg = _build_sparkline_svg(item.get("spark", []), stroke=stroke_col, grad_id=f"spg_{idx}")
        delay_ms = idx * 95

        if val is None or (isinstance(val, float) and np.isnan(val)):
            val_html = f'<div class="kpi-val">{fallback}</div>'
        else:
            val_html = (
                f'<div class="kpi-val bp-counter" '
                f'data-target="{float(val):.6f}" '
                f'data-decimals="{decimals}" '
                f'data-suffix="{suffix}" '
                f'data-delay="{delay_ms}">0</div>'
            )

        sub_html = f'<div class="kpi-sub" style="color:{stroke_col};">{sub}</div>' if sub else ""
        cards_html.append(
            f'<div class="kpi-card kpi-{accent_type}" style="animation-delay:{delay_ms}ms;">'
            f'<div class="kpi-glow"></div>'
            f'<div class="kpi-shimmer"></div>'
            f'<div class="kpi-top">'
            f'<div class="kpi-label">{label}</div>'
            f'{spark_svg}'
            f'</div>'
            f'{val_html}'
            f'{sub_html}'
            f'</div>'
        )

    widget_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
    <meta charset="utf-8"/>
    <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@500;700;800&family=Plus+Jakarta+Sans:wght@700;800&display=swap" rel="stylesheet">
    <style>
      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      body {{ background: transparent; font-family: 'DM Sans', sans-serif; color: #f6faf8; overflow: hidden; }}
      .kpi-grid {{
        display: grid;
        grid-template-columns: repeat({max(1, len(kpi_items))}, minmax(0, 1fr));
        gap: 14px;
        padding: 6px 2px;
      }}
      @media (max-width: 820px) {{ .kpi-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }} }}
      .kpi-card {{
        background: linear-gradient(155deg, #151d33 0%, #0f1526 100%);
        border: 1px solid rgba(56, 189, 248, 0.24);
        border-top: 1px solid rgba(255, 255, 255, 0.12);
        border-radius: 18px;
        padding: 16px 18px;
        min-height: 132px;
        position: relative;
        overflow: hidden;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.06);
        opacity: 0;
        transform: translateY(20px) scale(0.96);
        animation: cardIn 0.65s cubic-bezier(0.16, 1, 0.3, 1) forwards;
        transition: transform 0.25s cubic-bezier(0.16, 1, 0.3, 1), border-color 0.25s ease, box-shadow 0.25s ease;
      }}
      .kpi-card:hover {{
        transform: translateY(-5px) scale(1.015);
        border-color: rgba(44, 212, 155, 0.65);
        box-shadow: 0 20px 38px rgba(0, 0, 0, 0.5), 0 0 24px rgba(44, 212, 155, 0.18);
      }}
      .kpi-gold:hover {{ border-color: rgba(245, 199, 107, 0.72); }}
      .kpi-cyan:hover {{ border-color: rgba(56, 189, 248, 0.72); }}
      .kpi-card:before {{
        content: "";
        position: absolute;
        left: 0; top: 0; width: 4px; height: 100%;
        background: linear-gradient(180deg, #22d3ee, #a855f7);
      }}
      .kpi-gold:before {{ background: linear-gradient(180deg, #f5c76b, #b7791f); }}
      .kpi-cyan:before {{ background: linear-gradient(180deg, #38bdf8, #0284c7); }}
      .kpi-glow {{
        position: absolute;
        right: -35px; top: -35px; width: 120px; height: 120px;
        background: radial-gradient(circle, rgba(44, 212, 155, 0.18), transparent 70%);
        pointer-events: none;
      }}
      .kpi-gold .kpi-glow {{ background: radial-gradient(circle, rgba(245, 199, 107, 0.18), transparent 70%); }}
      .kpi-shimmer {{
        position: absolute;
        top: 0; left: 0; width: 45%; height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.06), transparent);
        transform: translateX(-140%) skewX(-20deg);
        transition: transform 0.65s ease;
        pointer-events: none;
      }}
      .kpi-card:hover .kpi-shimmer {{ transform: translateX(280%) skewX(-20deg); }}
      .kpi-top {{
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 8px;
        margin-bottom: 6px;
      }}
      .kpi-label {{
        color: #9db2a9;
        font-size: 10.5px;
        font-weight: 700;
        letter-spacing: 1.05px;
        text-transform: uppercase;
        line-height: 1.3;
      }}
      .kpi-spark {{ width: 82px; height: 28px; flex-shrink: 0; }}
      .kpi-val {{
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 28px;
        font-weight: 800;
        color: #f6faf8;
        letter-spacing: -0.7px;
        font-variant-numeric: tabular-nums;
        line-height: 1.15;
      }}
      .kpi-sub {{ margin-top: 6px; font-size: 11px; font-weight: 600; }}
      @keyframes cardIn {{ to {{ opacity: 1; transform: translateY(0) scale(1); }} }}
    </style>
    </head>
    <body>
      <div class="kpi-grid">{''.join(cards_html)}</div>
      <script>
        function animateCounter(el) {{
          const target = parseFloat(el.dataset.target);
          const decimals = parseInt(el.dataset.decimals || "2", 10);
          const suffix = el.dataset.suffix || "";
          const delay = parseInt(el.dataset.delay || "0", 10);
          const duration = 950;
          setTimeout(() => {{
            const start = performance.now();
            function tick(now) {{
              const progress = Math.min((now - start) / duration, 1);
              const eased = 1 - Math.pow(1 - progress, 4);
              const current = target * eased;
              el.textContent = (decimals === 0 ? Math.round(current).toLocaleString() : current.toFixed(decimals)) + suffix;
              if (progress < 1) requestAnimationFrame(tick);
              else el.textContent = (decimals === 0 ? Math.round(target).toLocaleString() : target.toFixed(decimals)) + suffix;
            }}
            requestAnimationFrame(tick);
          }}, delay);
        }}
        document.querySelectorAll('.bp-counter').forEach(animateCounter);
      </script>
    </body>
    </html>
    """
    components.html(widget_html, height=height)


# ============================================================
# SECTION 3: DATA LOADING & RATIO ENGINEERING
# ============================================================

@st.cache_data
def read_dataset(path):
    data = pd.read_csv(path)
    data.columns = [str(c).strip() for c in data.columns]

    if "Reporting_Period" not in data.columns:
        for alt in ["Report_Date", "Date", "Period", "Year_End", "As_On_Date", "Reporting Date"]:
            if alt in data.columns:
                data["Reporting_Period"] = data[alt]
                break

    if "Reporting_Period" in data.columns:
        data["Reporting_Period"] = pd.to_datetime(
            data["Reporting_Period"], dayfirst=True, errors="coerce"
        )
        if "Financial_Year" not in data.columns:
            fy = (
                data["Reporting_Period"].dt.year
                + (data["Reporting_Period"].dt.month >= 4).astype(int)
            )
            data["Financial_Year"] = "FY" + fy.astype("Int64").astype(str)
    else:
        if "Financial_Year" not in data.columns:
            for yr_col in ["Year", "FY", "Fiscal_Year", "Financial Year"]:
                if yr_col in data.columns:
                    vals = data[yr_col].astype(str).str.strip()
                    data["Financial_Year"] = np.where(
                        vals.str.upper().str.startswith("FY"), vals, "FY" + vals
                    )
                    break
            else:
                raise KeyError(
                    f"Missing 'Report_Date' / 'Reporting_Period' or 'Financial_Year'. Columns found: {list(data.columns)}"
                )

        fy_num = pd.to_numeric(
            data["Financial_Year"].astype(str).str.extract(r"(\d{4})")[0],
            errors="coerce"
        )
        data["Reporting_Period"] = pd.to_datetime(
            fy_num.astype("Int64").astype(str) + "-03-31", errors="coerce"
        )

    return data


@st.cache_data
def read_optional(path):
    if os.path.exists(path):
        return pd.read_csv(path)
    return pd.DataFrame()


if not os.path.exists(DATA_FILE):
    st.error("D4 dataset not found: " + DATA_FILE)
    st.stop()

try:
    df = read_dataset(DATA_FILE)
except Exception as error:
    st.error(f"Could not load the dataset: {error}")
    st.stop()

top_anomalies = read_optional(TOP_FILE)
all_anomalies = read_optional(ALL_FILE)

if "Borrowings_to_Assets" not in df.columns and "Borrowings_to_Total_Assets" in df.columns:
    df["Borrowings_to_Assets"] = pd.to_numeric(df["Borrowings_to_Total_Assets"], errors="coerce") * 100

required = [
    "Bank", "ROA", "ROE",
    "Equity_Multiplier",
    "Borrowings_to_Assets"
]

missing = [c for c in required if c not in df.columns]
if missing:
    st.error(f"Required columns are missing: {missing}")
    st.stop()

for col in required[1:]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df["ROA_Percent"] = df["ROA"]
df["ROE_Percent"] = df["ROE"]
df["Equity_Multiplier_Value"] = df["Equity_Multiplier"]
df["Borrowings_Assets_Percent"] = df["Borrowings_to_Assets"]

asset_col = "Total_Assets" if "Total_Assets" in df.columns else ("BALANCE SHEET - Total" if "BALANCE SHEET - Total" in df.columns else None)
if asset_col:
    df[asset_col] = pd.to_numeric(df[asset_col], errors="coerce")
    df = df.sort_values(["Bank", "Reporting_Period"])
    df["Asset_Growth_Percent"] = df.groupby("Bank")[asset_col].pct_change() * 100
else:
    df["Asset_Growth_Percent"] = np.nan

if "Net_Profit_Margin" in df.columns:
    df["Net_Profit_Margin_Percent"] = pd.to_numeric(df["Net_Profit_Margin"], errors="coerce")
elif "Net_Profit" in df.columns and "Interest_Earned" in df.columns:
    np_col = pd.to_numeric(df["Net_Profit"], errors="coerce")
    inc_col = pd.to_numeric(df["Interest_Earned"], errors="coerce") + pd.to_numeric(df.get("Other_Income", 0), errors="coerce")
    df["Net_Profit_Margin_Percent"] = np.where(inc_col != 0, (np_col / inc_col) * 100, np.nan)
else:
    df["Net_Profit_Margin_Percent"] = np.nan

if "Cash_to_Assets" in df.columns:
    df["Cash_to_Assets_Percent"] = pd.to_numeric(df["Cash_to_Assets"], errors="coerce")
elif "Cash_and_Bank" in df.columns and asset_col:
    cash_col = pd.to_numeric(df["Cash_and_Bank"], errors="coerce")
    df["Cash_to_Assets_Percent"] = np.where(df[asset_col] != 0, (cash_col / df[asset_col]) * 100, np.nan)
else:
    df["Cash_to_Assets_Percent"] = np.nan

if "Liquid_Assets_to_Assets" in df.columns:
    df["Liquid_Assets_Percent"] = pd.to_numeric(df["Liquid_Assets_to_Assets"], errors="coerce")
elif "Liquid_Assets" in df.columns and asset_col:
    liq_col = pd.to_numeric(df["Liquid_Assets"], errors="coerce")
    df["Liquid_Assets_Percent"] = np.where(df[asset_col] != 0, (liq_col / df[asset_col]) * 100, np.nan)
else:
    df["Liquid_Assets_Percent"] = np.nan

if "Debt_to_Equity" in df.columns:
    df["Debt_to_Equity_Ratio"] = pd.to_numeric(df["Debt_to_Equity"], errors="coerce")
elif "Borrowings" in df.columns and "Shareholders_Equity" in df.columns:
    borr_col = pd.to_numeric(df["Borrowings"], errors="coerce")
    eq_col = pd.to_numeric(df["Shareholders_Equity"], errors="coerce")
    df["Debt_to_Equity_Ratio"] = np.where(eq_col != 0, borr_col / eq_col, np.nan)
else:
    df["Debt_to_Equity_Ratio"] = np.nan

PILLAR3_COLS = ["GNPA", "NNPA", "PCR", "NIM", "CASA_Ratio", "LCR"]
if os.path.exists(PILLAR3_FILE):
    try:
        p3 = pd.read_csv(PILLAR3_FILE)
        for col in PILLAR3_COLS:
            if col in p3.columns:
                p3[col] = pd.to_numeric(p3[col], errors="coerce")
        avail_p3 = [c for c in PILLAR3_COLS if c in p3.columns]
        if avail_p3 and "Bank" in p3.columns and "Financial_Year" in p3.columns:
            df = df.drop(columns=[c for c in avail_p3 if c in df.columns], errors="ignore")
            df = df.merge(p3[["Bank", "Financial_Year"] + avail_p3], on=["Bank", "Financial_Year"], how="left")
    except Exception:
        pass

for col in PILLAR3_COLS:
    if col not in df.columns:
        df[col] = np.nan
    else:
        df[col] = pd.to_numeric(df[col], errors="coerce")

if df["GNPA"].notna().any() and df["NNPA"].notna().any():
    computed_pcr_df = np.where(df["GNPA"] > 0, (1 - (df["NNPA"] / df["GNPA"])) * 100, np.nan)
    df["PCR"] = df["PCR"].fillna(pd.Series(computed_pcr_df, index=df.index))

PILLAR3_LOADED = any(df[c].notna().any() for c in PILLAR3_COLS)

# ============================================================
# SECTION 4: INVESTOR PDF BRIEF PARSER
# ============================================================

def extract_text_from_uploaded_pdf(uploaded_file):
    raw_bytes = uploaded_file.getvalue()
    extracted = ""

    for lib in ("pypdf", "PyPDF2"):
        if not extracted:
            try:
                mod = __import__(lib)
                reader = mod.PdfReader(io.BytesIO(raw_bytes))
                extracted = "\n".join(page.extract_text() or "" for page in reader.pages).strip()
            except Exception:
                pass

    if not extracted:
        try:
            import pdfplumber
            with pdfplumber.open(io.BytesIO(raw_bytes)) as pdf:
                extracted = "\n".join(page.extract_text() or "" for page in pdf.pages).strip()
        except Exception:
            pass

    if not extracted:
        try:
            import fitz
            with fitz.open(stream=raw_bytes, filetype="pdf") as doc:
                extracted = "\n".join(page.get_text("text") or "" for page in doc).strip()
        except Exception:
            pass

    if not extracted:
        chunks = []
        for match in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", raw_bytes, re.DOTALL):
            stream_data = match.group(1)
            try:
                decompressed = zlib.decompress(stream_data)
            except Exception:
                decompressed = stream_data
            text_hits = re.findall(rb"\(([^()\\]{2,})\)\s*Tj", decompressed)
            if not text_hits:
                arr_hits = re.findall(rb"\[(.*?)\]\s*TJ", decompressed, re.DOTALL)
                for arr in arr_hits:
                    text_hits.extend(re.findall(rb"\(([^()\\]+)\)", arr))
            if text_hits:
                line = "".join(t.decode("latin-1", errors="ignore") for t in text_hits)
                if line.strip():
                    chunks.append(line.strip())
        extracted = "\n".join(chunks).strip()

    return re.sub(r"[ \t]+", " ", extracted)


def parse_investor_brief(pdf_text, filename=""):
    investor_name = ""
    question_text = ""

    name_patterns = [
        r"(?:investor\s*name|investor|client\s*name|client|prepared\s*for|submitted\s*by|requested\s*by|name)\s*[:\-]\s*([^\n\r|]{2,60})",
        r"(?:dear|attention|attn)\s*[:\-]?\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3})",
    ]
    for pat in name_patterns:
        m = re.search(pat, pdf_text, re.IGNORECASE)
        if m:
            candidate = re.sub(r"\s+", " ", m.group(1)).strip(" .,-:")
            if 2 <= len(candidate) <= 60 and not re.search(r"\b(bank|question|query|date|fy20)\b", candidate, re.I):
                investor_name = candidate
                break

    if not investor_name and filename:
        base_fn = os.path.splitext(os.path.basename(filename))[0]
        clean_fn = re.sub(r"(?i)\b(investor|question|query|brief|request|bankpulse|advisory|report)\b", "", base_fn)
        clean_fn = re.sub(r"[_\-]+", " ", clean_fn).strip()
        if 2 <= len(clean_fn) <= 45 and any(c.isalpha() for c in clean_fn):
            investor_name = clean_fn.title()

    if not investor_name:
        investor_name = "Valued Investor"

    q_match = re.search(
        r"(?:question|query|request|objective|investment\s*question|analyst\s*query)\s*[:\-]\s*(.+)",
        pdf_text,
        re.IGNORECASE | re.DOTALL,
    )
    if q_match:
        question_text = q_match.group(1).strip()
    else:
        lines = [
            ln.strip() for ln in pdf_text.splitlines()
            if ln.strip() and not re.match(
                r"^(?:investor\s*name|investor|client|date|submitted\s*by|portfolio\s*scope)\s*[:\-]",
                ln.strip(),
                re.I
            )
        ]
        question_text = " ".join(lines).strip()

    question_text = re.sub(r"\s+", " ", question_text)[:2000]
    return investor_name, question_text


# ============================================================
# SECTION 5: HYBRID DATA FETCHING & LIVE RSS ENGINE
# ============================================================

def load_source_config():
    try:
        with open(SOURCE_CONFIG_FILE, "r", encoding="utf-8") as handle:
            payload = json.load(handle)
        return payload if isinstance(payload, list) else []
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []


def save_source_config(sources):
    with open(SOURCE_CONFIG_FILE, "w", encoding="utf-8") as handle:
        json.dump(sources, handle, indent=2)


def fetch_external_source(source):
    url = str(source.get("url", "")).strip()
    if not url.lower().startswith("https://"):
        raise ValueError("Only HTTPS source URLs are accepted.")

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "BankPulseAI/1.0 (financial research; contact project owner)"}
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        content = response.read()
        content_type = response.headers.get("Content-Type", "").lower()
        final_url = response.geturl()

    if not content:
        raise ValueError("The source returned an empty response.")

    fmt = str(source.get("format", "Auto-detect")).lower()
    url_lower = final_url.lower().split("?")[0]
    if fmt == "csv" or (fmt == "auto-detect" and (url_lower.endswith(".csv") or "csv" in content_type)):
        frame = pd.read_csv(pd.io.common.BytesIO(content))
        extension = "csv"
    elif fmt in ("excel", "xlsx") or (
        fmt == "auto-detect" and (url_lower.endswith((".xlsx", ".xls")) or "spreadsheet" in content_type or "excel" in content_type)
    ):
        frame = pd.read_excel(pd.io.common.BytesIO(content))
        extension = "xlsx"
    elif fmt == "json" or "json" in content_type or url_lower.endswith(".json"):
        obj = json.loads(content.decode("utf-8-sig"))
        if isinstance(obj, dict):
            for key in ("data", "results", "records", "items"):
                if key in obj and isinstance(obj[key], list):
                    obj = obj[key]
                    break
        frame = pd.DataFrame(obj)
        extension = "json.csv"
    else:
        raise ValueError("Could not identify the file format. Choose CSV, Excel or JSON explicitly.")

    if frame.empty:
        raise ValueError("The downloaded source contains no tabular records.")

    digest = hashlib.sha256(content).hexdigest()
    safe_name = re.sub(r"[^A-Za-z0-9_-]+", "_", source.get("name", "source")).strip("_") or "source"
    output_path = os.path.join(EXTERNAL_DATA_DIR, f"{safe_name}_latest.{extension}")
    changed = True
    if os.path.exists(output_path):
        with open(output_path, "rb") as old_file:
            changed = hashlib.sha256(old_file.read()).hexdigest() != digest
    if changed:
        with open(output_path, "wb") as handle:
            handle.write(content)

    now = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    return {
        "source": source.get("name", safe_name),
        "url": final_url,
        "retrieved_at": now,
        "records": int(len(frame)),
        "columns": int(len(frame.columns)),
        "sha256": digest,
        "changed": bool(changed),
        "file": os.path.basename(output_path),
        "status": "Updated" if changed else "No change"
    }, frame


def run_source_checks(sources):
    logs = []
    for source in sources:
        if not source.get("enabled", True):
            continue
        try:
            record, _ = fetch_external_source(source)
            logs.append(record)
        except Exception as exc:
            logs.append({
                "source": source.get("name", "Unnamed source"),
                "url": source.get("url", ""),
                "retrieved_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
                "status": "Failed",
                "error": str(exc)
            })
    if logs:
        log_frame = pd.DataFrame(logs)
        if os.path.exists(FETCH_LOG_FILE):
            try:
                previous = pd.read_csv(FETCH_LOG_FILE)
                log_frame = pd.concat([previous, log_frame], ignore_index=True)
            except Exception:
                pass
        log_frame.to_csv(FETCH_LOG_FILE, index=False)
    return logs


def _xml_text(parent, names):
    wanted = set(names)
    for node in parent.iter():
        tag = node.tag.split("}")[-1].lower()
        if tag in wanted and node.text:
            return node.text.strip()
    return ""


def fetch_live_financial_news():
    fetched_at = datetime.now().astimezone()
    rows, logs = [], []

    def _fetch_one(feed):
        req = urllib.request.Request(
            feed["url"],
            headers={
                "User-Agent": "Mozilla/5.0 BankPulseAI/1.0 (RSS reader)",
                "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml, */*",
            },
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            raw = response.read(4 * 1024 * 1024)
            final_url = response.geturl()
        root = ET.fromstring(raw)
        items = []
        for node in root.iter():
            tag = node.tag.split("}")[-1].lower()
            if tag not in ("item", "entry"):
                continue
            title = _xml_text(node, ["title"])
            link = _xml_text(node, ["link"])
            if not link:
                for child in list(node):
                    if child.tag.split("}")[-1].lower() == "link":
                        link = child.attrib.get("href", "")
                        break
            published = _xml_text(node, ["pubdate", "published", "updated", "date"])
            description = _xml_text(node, ["description", "summary", "encoded"])
            if title:
                items.append({
                    "Source": feed["name"],
                    "Headline": re.sub(r"\s+", " ", title),
                    "Published_At": published,
                    "URL": link,
                    "Summary": re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", description))[:500],
                    "Fetched_At": fetched_at.isoformat(timespec="seconds"),
                    "Feed_URL": final_url,
                })
        return items

    with ThreadPoolExecutor(max_workers=len(OFFICIAL_NEWS_FEEDS)) as pool:
        future_map = {pool.submit(_fetch_one, feed): feed for feed in OFFICIAL_NEWS_FEEDS}
        for future in as_completed(future_map):
            feed = future_map[future]
            try:
                result = future.result()
                rows.extend(result)
                logs.append({
                    "Source": feed["name"], "Status": "OK" if result else "OK_EMPTY",
                    "Records": len(result), "Fetched_At": fetched_at.isoformat(timespec="seconds"),
                    "URL": feed["url"], "Error": "" if result else "Feed responded but contained no headlines.",
                })
            except Exception as exc:
                logs.append({
                    "Source": feed["name"], "Status": "FAILED",
                    "Records": 0, "Fetched_At": fetched_at.isoformat(timespec="seconds"),
                    "URL": feed["url"], "Error": f"{type(exc).__name__}: {exc}",
                })

    if rows:
        news = pd.DataFrame(rows).drop_duplicates(subset=["Source", "Headline", "URL"])
        news = news.sort_values(["Source", "Published_At"], ascending=[True, False], na_position="last")
        news.to_csv(NEWS_CACHE_FILE, index=False, encoding="utf-8-sig")
    else:
        news = pd.DataFrame()

    log_frame = pd.DataFrame(logs)
    if not log_frame.empty:
        log_frame.to_csv(NEWS_FETCH_LOG_FILE, index=False, encoding="utf-8-sig")
    return news, log_frame, fetched_at.isoformat(timespec="seconds")


def load_live_financial_news():
    if not os.path.exists(NEWS_CACHE_FILE):
        return pd.DataFrame()
    try:
        return pd.read_csv(NEWS_CACHE_FILE).fillna("")
    except Exception:
        return pd.DataFrame()


def _parse_published(text):
    t = str(text).strip()
    if not t or t.lower() in ("nan", "not provided", "none"):
        return pd.NaT
    t = re.sub(r"(\d{1,2} [A-Za-z]{3}),", r"\1", t)
    offset_only = re.match(r"^(\d{1,2} [A-Za-z]{3} \d{4})\s+([+-])(\d{2}):?(\d{2})$", t)
    if offset_only:
        day = pd.to_datetime(offset_only.group(1), errors="coerce")
        if pd.isna(day):
            return pd.NaT
        delta = timedelta(hours=int(offset_only.group(3)), minutes=int(offset_only.group(4)))
        if offset_only.group(2) == "-":
            delta = -delta
        return day.tz_localize(timezone(delta)).tz_convert("UTC")
    parsed = pd.to_datetime(t, errors="coerce")
    if pd.isna(parsed):
        parsed = pd.to_datetime(t, errors="coerce", dayfirst=True)
    if pd.isna(parsed):
        return pd.NaT
    if parsed.tzinfo is None:
        parsed = parsed.tz_localize("Asia/Kolkata")
    return parsed.tz_convert("UTC")


def _news_freshness(published_text):
    parsed = _parse_published(published_text)
    if pd.isna(parsed):
        return "DATE NOT PROVIDED"
    age = datetime.now(timezone.utc) - parsed.to_pydatetime()
    if age.total_seconds() < 0:
        return "FUTURE / CHECK TIMESTAMP"
    return "RECENT (24h)" if age <= timedelta(hours=24) else "OLDER THAN 24h"


def _format_feed_status(logs):
    if logs is None or logs.empty:
        return ["No feed-status log is available."]
    lines = ["| Feed | Result | Headlines | Details |", "|---|---|---:|---|"]
    for _, row in logs.iterrows():
        status = str(row.get("Status", "")).upper()
        records = int(pd.to_numeric(row.get("Records", 0), errors="coerce") or 0)
        if status == "OK" and records > 0:
            result = "SUCCESS - headlines received"
            detail = "Feed parsed successfully."
        elif status == "OK_EMPTY" or (status == "OK" and records == 0):
            result = "SUCCESS - no headlines"
            detail = str(row.get("Error", "") or "Feed responded but returned no items.")
        else:
            result = "FAILED / UNAVAILABLE"
            detail = str(row.get("Error", "Fetch failed"))
        lines.append(f"| {row.get('Source', 'Unknown')} | {result} | {records} | {detail.replace('|', '/')} |")
    return lines


def answer_live_external_information(force_refresh=True, filter_banks=None):
    if force_refresh:
        news, logs, fetched_at = fetch_live_financial_news()
    else:
        news = load_live_financial_news()
        logs = pd.read_csv(NEWS_FETCH_LOG_FILE) if os.path.exists(NEWS_FETCH_LOG_FILE) else pd.DataFrame()
        fetched_at = datetime.now().astimezone().isoformat(timespec="seconds")

    def clean(value):
        text = html.unescape(str(value or ""))
        text = re.sub(r"<[^>]+>", " ", text)
        return re.sub(r"\s+", " ", text).strip()

    bank_alias_regex = {
        "SBI": r"\b(sbi|state bank of india)\b",
        "HDFC Bank": r"\bhdfc bank\b",
        "ICICI Bank": r"\bicici bank\b",
        "Axis Bank": r"\baxis bank\b",
        "Kotak Mah. Bank": r"\bkotak mahindra bank\b",
        "Yes Bank": r"\byes bank\b",
        "IDBI Bank": r"\bidbi bank\b",
        "IDFC First Bank": r"\bidfc first bank\b",
        "IndusInd Bank": r"\bindusind bank\b",
        "Federal Bank": r"\bfederal bank\b",
        "Bandhan Bank": r"\bbandhan bank\b",
        "AU Small Finance": r"\bau small finance bank\b",
        "Canara Bank": r"\bcanara bank\b",
        "Punjab Natl.Bank": r"\bpunjab national bank\b",
        "Bank of Baroda": r"\bbank of baroda\b",
        "Bank of India": r"\bbank of india\b",
        "Bank of Maha": r"\bbank of maharashtra\b",
        "Union Bank (I)": r"\bunion bank of india\b",
        "Indian Bank": r"\bindian bank\b",
        "I O B": r"\bindian overseas bank\b",
    }

    if filter_banks:
        patterns = [bank_alias_regex[b] for b in filter_banks if b in bank_alias_regex]
        bank_re = re.compile("|".join(patterns), re.I) if patterns else re.compile(r"(?!x)x")
    else:
        bank_re = re.compile("|".join(bank_alias_regex.values()), re.I)

    rbi_relevant = re.compile(
        r"\b(commercial banks?|small finance banks?|payments banks?|cooperative banks?|"
        r"banking regulation|prudential|capital adequacy|basel|risk[- ]weight|"
        r"provisioning|asset classification|non[- ]performing assets?|npa|"
        r"liquidity coverage|lending and deposit rates|deposit rates|lending rates|"
        r"sectoral deployment of bank credit|bank credit|credit[- ]deposit|"
        r"priority sector lending|cash reserve ratio|crr|statutory liquidity ratio|slr|"
        r"exposure norms|know your customer|kyc|anti[- ]money laundering|aml|"
        r"lead bank responsibility|payment systems?|upi|digital payments?|domestic money transfer)\b", re.I
    )
    excluded_product = re.compile(
        r"\b(etf|exchange traded fund|mutual fund|fund house|asset management company|"
        r"amc|bees|nav|net asset value|scheme|folio|slbs|securities lending|"
        r"market[- ]wide position limits|futures and options|derivatives)\b", re.I
    )

    total = 0 if news is None else len(news)
    bank_specific_rows, sector_reg_rows = [], []
    if news is not None and not news.empty:
        for _, row in news.iterrows():
            source = clean(row.get("Source", "Unknown"))
            headline = clean(row.get("Headline", ""))
            summary_text = clean(row.get("Summary", ""))
            blob = headline + " " + summary_text
            source_lower = source.lower()
            is_rbi = "rbi" in source_lower or "reserve bank" in source_lower
            is_exchange_or_sebi = any(x in source_lower for x in ("nse", "bse", "sebi"))
            if is_exchange_or_sebi and bank_re.search(blob) and not excluded_product.search(blob):
                item = row.copy()
                item["_clean_source"] = source
                item["_clean_headline"] = headline
                bank_specific_rows.append(item)
            elif is_rbi and rbi_relevant.search(blob):
                item = row.copy()
                item["_clean_source"] = source
                item["_clean_headline"] = headline
                sector_reg_rows.append(item)

    scope_label = ", ".join(filter_banks) if filter_banks else "All 20 Tracked Banks"
    reachable_count = int((logs["Status"].isin(["OK", "OK_EMPTY"])).sum()) if not logs.empty else 0
    total_feeds = len(logs) if not logs.empty else len(OFFICIAL_NEWS_FEEDS)

    lines = [
        f"### Official News & Regulatory Updates ({scope_label})",
        f"Retrieved at: {fetched_at} | Headlines checked: {total} | Feeds reachable: {reachable_count}/{total_feeds}",
        "",
        f"#### A. Updates Naming {scope_label}",
    ]
    if bank_specific_rows:
        bs_df = pd.DataFrame(bank_specific_rows)
        bs_df["_sort_date"] = bs_df["Published_At"].map(_parse_published)
        bs_df = bs_df.sort_values("_sort_date", ascending=False, na_position="last")
        lines.extend([
            "| Source | Headline | Published | Freshness | Link |",
            "|---|---|---|---|---|",
        ])
        for _, row in bs_df.head(15).iterrows():
            pub = clean(row.get("Published_At", "")) or "Not provided"
            url = clean(row.get("URL", ""))
            link = f"[Open source]({url})" if url else "Not provided"
            lines.append(
                f"| {row['_clean_source']} | {row['_clean_headline'].replace('|', '/')} "
                f"| {pub} | {_news_freshness(pub)} | {link} |"
            )
    else:
        lines.append(
            f"No retrieved headline specifically names {scope_label} in this fetch. "
            "This only means none appeared in this feed pull."
        )

    lines.extend([
        "",
        "#### B. Sector-Wide RBI Banking & Prudential Regulation (Context Only)",
    ])
    if sector_reg_rows:
        sr_df = pd.DataFrame(sector_reg_rows)
        sr_df["_sort_date"] = sr_df["Published_At"].map(_parse_published)
        sr_df = sr_df.sort_values("_sort_date", ascending=False, na_position="last")
        lines.extend([
            "| Source | Headline | Published | Freshness | Link |",
            "|---|---|---|---|---|",
        ])
        for _, row in sr_df.head(5).iterrows():
            pub = clean(row.get("Published_At", "")) or "Not provided"
            url = clean(row.get("URL", ""))
            link = f"[Open source]({url})" if url else "Not provided"
            lines.append(
                f"| {row['_clean_source']} | {row['_clean_headline'].replace('|', '/')} "
                f"| {pub} | {_news_freshness(pub)} | {link} |"
            )
    else:
        lines.append("No sector-wide RBI prudential items retrieved in this fetch.")

    lines.extend([
        "",
        "#### Feed Reachability Status",
        *_format_feed_status(logs),
    ])
    return "\n".join(lines)


# ============================================================
# SECTION 6: CHART & METRIC CATALOG HELPERS
# ============================================================

def style(fig, h=420):
    fig.update_layout(
        height=h,
        paper_bgcolor="rgba(15, 21, 38, 0.0)",
        plot_bgcolor="rgba(15, 21, 38, 0.45)",
        font=dict(color="#e2e8f0", family="Inter, sans-serif"),
        colorway=["#22d3ee", "#a855f7", "#f5c76b", "#38bdf8", "#fb7185", "#34d399"],
        xaxis=dict(gridcolor="rgba(148, 163, 184, 0.12)", zerolinecolor="rgba(148, 163, 184, 0.2)"),
        yaxis=dict(gridcolor="rgba(148, 163, 184, 0.12)", zerolinecolor="rgba(148, 163, 184, 0.2)"),
        margin=dict(l=24, r=24, t=48, b=24),
    )
    return fig


def make_gauge(title, value, ref_val, max_val, suffix="%", bar_color="#22d3ee"):
    """Creates an institutional semi-circular gauge dial comparing a bank against sector benchmark."""
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=float(value) if pd.notna(value) else 0.0,
        number={"suffix": suffix, "font": {"size": 24, "family": "Plus Jakarta Sans", "color": "#f6faf8"}},
        delta={
            "reference": float(ref_val) if pd.notna(ref_val) else 0.0,
            "increasing": {"color": "#2cd49b"},
            "decreasing": {"color": "#ff6b78"},
            "valueformat": ".2f"
        },
        title={"text": f"<b>{title}</b><br><span style='font-size:10px;color:#98aba3'>vs Sector Avg ({ref_val:.2f}{suffix})</span>", "font": {"size": 12, "color": "#e6f2ed"}},
        gauge={
            "axis": {"range": [0, max_val], "tickwidth": 1, "tickcolor": "#4f6b60"},
            "bar": {"color": bar_color, "thickness": 0.72},
            "bgcolor": "rgba(255,255,255,0.03)",
            "borderwidth": 1,
            "bordercolor": "#22352d",
            "threshold": {
                "line": {"color": "#f5c76b", "width": 3},
                "thickness": 0.85,
                "value": float(ref_val) if pd.notna(ref_val) else 0.0
            }
        }
    ))
    return style(fig, 235)


METRIC_MAP = {
    "Profitability | ROA (%)": "ROA_Percent",
    "Profitability | ROE (%)": "ROE_Percent",
    "Profitability | Net Profit Margin (%)": "Net_Profit_Margin_Percent",
    "Profitability | NIM (%)": "NIM",
    "Liquidity & Funding | Cash / Assets (%)": "Cash_to_Assets_Percent",
    "Liquidity & Funding | Liquid Assets / Assets (%)": "Liquid_Assets_Percent",
    "Liquidity & Funding | CASA Ratio (%)": "CASA_Ratio",
    "Liquidity & Funding | LCR (%)": "LCR",
    "Leverage & Solvency | Debt-to-Equity (x)": "Debt_to_Equity_Ratio",
    "Leverage & Solvency | Equity Multiplier (x)": "Equity_Multiplier_Value",
    "Leverage & Solvency | Borrowings / Assets (%)": "Borrowings_Assets_Percent",
    "Asset Quality | GNPA (%)": "GNPA",
    "Asset Quality | NNPA (%)": "NNPA",
    "Asset Quality | PCR (%)": "PCR",
    "Growth | Asset Growth (%)": "Asset_Growth_Percent",
}

METRIC_OPTIONS = list(METRIC_MAP.keys())


def metric_name(value):
    return METRIC_MAP[value]


# ============================================================
# SECTION 7: BANK SUMMARY AGGREGATION
# ============================================================

summary = (
    df.groupby("Bank")
    .agg(
        Average_ROA=("ROA_Percent", "mean"),
        Average_ROE=("ROE_Percent", "mean"),
        Average_NPM=("Net_Profit_Margin_Percent", "mean"),
        Average_Cash_Ratio=("Cash_to_Assets_Percent", "mean"),
        Average_Liquid_Ratio=("Liquid_Assets_Percent", "mean"),
        Average_DE=("Debt_to_Equity_Ratio", "mean"),
        Average_EM=("Equity_Multiplier_Value", "mean"),
        Average_Borrowings=("Borrowings_Assets_Percent", "mean"),
        Average_GNPA=("GNPA", "mean"),
        Average_NNPA=("NNPA", "mean"),
        Average_PCR=("PCR", "mean"),
        Average_NIM=("NIM", "mean"),
        Average_CASA=("CASA_Ratio", "mean"),
        Average_LCR=("LCR", "mean"),
        Average_Asset_Growth=("Asset_Growth_Percent", "mean"),
        Records=("Financial_Year", "count")
    )
    .reset_index()
    .sort_values("Average_ROA", ascending=False)
)

summary["Rank"] = range(1, len(summary) + 1)


# ============================================================
# SECTION 8: NAVIGATION STATE, TOP BAR & LIVE TICKER RIBBON
# ============================================================

PAGES = [
    "About & Overview",
    "Executive Dashboard",
    "Sector Performance",
    "Bank Intelligence",
    "Peer Comparison",
    "Anomaly Investigation",
    "Data Centre",
    "AI Advisory"
]

if "active_page" not in st.session_state:
    st.session_state["active_page"] = "About & Overview"

with st.sidebar:
    st.markdown(
        '<div style="padding:10px 4px 18px">'
        '<div style="font-size:11px;color:#f5c76b;font-weight:800;letter-spacing:2px">KINETIC TERMINAL</div>'
        '<div style="font-size:24px;font-weight:800;color:white">✦ BankPulse <span style="color:#22d3ee">AI</span></div>'
        '<div style="font-size:11px;color:#8ba399">Financial Risk Analytics Platform</div>'
        '</div>',
        unsafe_allow_html=True
    )

    selected_nav = st.radio(
        "NAVIGATION",
        PAGES,
        index=PAGES.index(st.session_state["active_page"])
    )
    if selected_nav != st.session_state["active_page"]:
        st.session_state["active_page"] = selected_nav
        st.rerun()

    st.divider()
    st.markdown("### DATASET STATUS")
    st.caption(f"🏦 Banks Tracked: {df['Bank'].nunique()}")
    st.caption(f"▦ Bank-Year Records: {len(df)}")
    years = sorted(df["Financial_Year"].dropna().unique())
    if years:
        st.caption(f"◷ Coverage: {years[0]} – {years[-1]}")
    st.caption(f"📑 Pillar-3 Metrics: {'Loaded' if PILLAR3_LOADED else 'Optional (Not Loaded)'}")

    st.divider()
    st.markdown("### CAPSTONE TEAM")
    st.caption("• Jigyas Nira Borah")
    st.caption("• Chatleen Kaur")
    st.caption("• George Thomas")

    st.markdown(
        '<div class="bp-card" style="margin-top:14px">'
        '<div style="color:#22d3ee;font-size:12px;font-weight:800">● SYSTEM STATUS</div>'
        '<div class="bp-small">Historical analytics & AI active</div>'
        '</div>',
        unsafe_allow_html=True
    )

st.markdown(
    '<div class="bp-navbar">'
    '<div class="bp-brand"><span class="bp-brand-star">✦</span> BankPulse <span style="color:#22d3ee">AI</span></div>'
    '<div class="bp-nav-meta">INDIAN BANKING EARLY-WARNING & KINETIC TERMINAL • TEAM T01</div>'
    '</div>',
    unsafe_allow_html=True
)

NAV_WEIGHTS = [1.15, 1.25, 1.25, 1.15, 1.10, 1.35, 0.95, 1.00]
nav_cols = st.columns(NAV_WEIGHTS)
for idx, p_name in enumerate(PAGES):
    is_active = st.session_state["active_page"] == p_name
    if nav_cols[idx].button(
        p_name,
        key=f"top_nav_{idx}",
        type="primary" if is_active else "secondary",
        use_container_width=True,
    ):
        st.session_state["active_page"] = p_name
        st.rerun()

# Live Market & Sector Ticker Ribbon
ticker_items = []
for row_tk in summary.head(10).itertuples():
    ticker_items.append(
        f'<div class="bp-ticker-item">'
        f'<span class="bp-tk-tag">#{row_tk.Rank}</span>'
        f'<span class="bp-tk-sym">{html.escape(str(row_tk.Bank))}</span>'
        f'<span class="bp-tk-val">ROA {row_tk.Average_ROA:.2f}%</span>'
        f'<span class="bp-tk-gold">ROE {row_tk.Average_ROE:.2f}%</span>'
        f'</div>'
    )
if os.path.exists(STOCK_PRICE_FILE):
    try:
        tk_px = pd.read_excel(STOCK_PRICE_FILE, sheet_name="Latest_Prices")
        for _, pr in tk_px.head(8).iterrows():
            if pd.notna(pr.get("Latest_Available_Price")):
                chg = pr.get("Change_vs_Previous_Candle_Pct")
                chg_str = f" ({chg:+.2f}%)" if pd.notna(chg) else ""
                ticker_items.append(
                    f'<div class="bp-ticker-item">'
                    f'<span class="bp-tk-tag" style="background:rgba(245,199,107,0.16);color:#f5c76b;">NSE</span>'
                    f'<span class="bp-tk-sym">{html.escape(str(pr.get("Bank", "")))}</span>'
                    f'<span class="bp-tk-gold">₹{pr["Latest_Available_Price"]:,.2f}{chg_str}</span>'
                    f'</div>'
                )
    except Exception:
        pass

if ticker_items:
    ribbon_html = "".join(ticker_items * 2)
    st.markdown(
        f'<div class="bp-ticker-wrap"><div class="bp-ticker-track">{ribbon_html}</div></div>',
        unsafe_allow_html=True
    )

page = st.session_state["active_page"]

# ============================================================
# PAGE 0 - ABOUT & OVERVIEW
# ============================================================

if page == "About & Overview":

    st.markdown(
        '<div class="bp-hero-modern">'
        '<div class="bp-hero-kicker">INSTITUTIONAL BANKING ANALYTICS & EARLY-WARNING INTELLIGENCE</div>'
        '<div class="bp-hero-headline">A Financial Intelligence Partner for Early-Warning & Risk Clarity.</div>'
        '<div class="bp-hero-sub">'
        'BankPulse AI transforms multi-year Indian banking balance sheets, anomaly detection models, '
        'market snapshots, and regulatory feeds into transparent, analyst-ready intelligence.'
        '</div>'
        '<div class="bp-float-pills">'
        '<div class="bp-float-pill"><span>✦</span> 20 Indian Banks Benchmarked</div>'
        '<div class="bp-float-pill"><span>✦</span> FY2017–FY2026 Historical Baseline</div>'
        '<div class="bp-float-pill"><span>✦</span> Profitability • Liquidity • Debt • Pillar-3</div>'
        '<div class="bp-float-pill"><span>✦</span> Investor PDF Brief Ready</div>'
        '<div class="bp-float-pill"><span>✦</span> RBI / NSE / BSE / SEBI Live Feeds</div>'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

    cta1, cta2, cta3, cta4 = st.columns([1.2, 1, 1, 1.2])
    with cta2:
        if st.button("Explore Executive Dashboard →", use_container_width=True):
            st.session_state["active_page"] = "Executive Dashboard"
            st.rerun()
    with cta3:
        if st.button("Launch AI Advisory ✦", use_container_width=True):
            st.session_state["active_page"] = "AI Advisory"
            st.rerun()

    st.markdown(
        '<div class="bp-editorial-box">'
        '<div style="font-size:11px;font-weight:800;letter-spacing:1.8px;color:#f5c76b;margin-bottom:10px;">'
        '✦ ABOUT BANKPULSE AI</div>'
        '<div class="bp-editorial-quote">'
        'Great banking oversight is built on clear decisions. '
        '<span>We combine deterministic financial ratios, statistical anomaly detection, and live regulatory context '
        'to help analysts and investors evaluate trends faster—without black-box guesswork.</span>'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown("### Built for Every Layer of Banking Analysis")
    st.caption("Hover over any card to experience interactive 3D depth & aurora spotlight")

    f1, f2, f3 = st.columns(3)
    with f1:
        st.markdown(
            '<div class="bp-feature-card">'
            '<div class="bp-card-badge">01</div>'
            '<div class="bp-card-title">Multi-Pillar Ratio Intelligence</div>'
            '<div class="bp-card-role">Profitability • Liquidity • Debt</div>'
            '<div class="bp-card-desc">'
            'Tracks 200 bank-year observations across 20 major Indian banks (FY2017–FY2026), evaluating '
            'ROA, ROE, Net Profit Margin, Cash &amp; Liquid Asset Ratios, Debt-to-Equity, Equity Multiplier, '
            'and Pillar-3 disclosures (GNPA, NNPA, PCR, NIM, CASA, LCR).'
            '</div>'
            '</div>',
            unsafe_allow_html=True
        )
    with f2:
        st.markdown(
            '<div class="bp-feature-card-highlight">'
            '<div class="bp-card-badge">02</div>'
            '<div class="bp-card-title">Early-Warning Anomaly Engine</div>'
            '<div class="bp-card-role">Statistical Screening</div>'
            '<div class="bp-card-desc">'
            'Applies transparent Interquartile Range (IQR) fences and robust z-score ranking to surface '
            'statistically unusual bank-years for structured analyst review—never conflating outliers with distress.'
            '</div>'
            '</div>',
            unsafe_allow_html=True
        )
    with f3:
        st.markdown(
            '<div class="bp-feature-card">'
            '<div class="bp-card-badge">03</div>'
            '<div class="bp-card-title">Investor PDF Brief Advisory</div>'
            '<div class="bp-card-role">Personalized Visual Reports</div>'
            '<div class="bp-card-desc">'
            'Investors can upload a PDF question brief; BankPulse AI extracts the investor’s name and '
            'query, renders personalized charts, and exports a branded PDF &amp; HTML advisory report.'
            '</div>'
            '</div>',
            unsafe_allow_html=True
        )

    st.markdown("---")
    st.markdown("### Meet the Creators — Capstone Team T01")
    st.caption("Designed, engineered, and validated by our project team")

    t1, t2, t3 = st.columns(3)
    with t1:
        st.markdown(
            '<div class="bp-feature-card">'
            '<div class="bp-card-badge">JB</div>'
            '<div class="bp-card-title">Jigyas Nira Borah</div>'
            '<div class="bp-card-role">Co-Creator • BankPulse AI</div>'
            '<div class="bp-card-desc">'
            'Financial modeling architecture, anomaly screening design, and end-to-end banking intelligence workflow.'
            '</div>'
            '</div>',
            unsafe_allow_html=True
        )
    with t2:
        st.markdown(
            '<div class="bp-feature-card">'
            '<div class="bp-card-badge">CK</div>'
            '<div class="bp-card-title">Chatleen Kaur</div>'
            '<div class="bp-card-role">Co-Creator • BankPulse AI</div>'
            '<div class="bp-card-desc">'
            'Peer benchmarking analytics, sector performance evaluation, and interactive data storytelling.'
            '</div>'
            '</div>',
            unsafe_allow_html=True
        )
    with t3:
        st.markdown(
            '<div class="bp-feature-card">'
            '<div class="bp-card-badge">GT</div>'
            '<div class="bp-card-title">George Thomas</div>'
            '<div class="bp-card-role">Co-Creator • BankPulse AI</div>'
            '<div class="bp-card-desc">'
            'Hybrid data pipeline integration, regulatory feed ingestion, and AI advisory verification systems.'
            '</div>'
            '</div>',
            unsafe_allow_html=True
        )

    st.markdown("<br>", unsafe_allow_html=True)
    yr_trend = df.groupby("Financial_Year")[["ROA_Percent", "ROE_Percent"]].mean().sort_index()
    roa_avg = pd.to_numeric(df["ROA_Percent"], errors="coerce").mean()
    roe_avg = pd.to_numeric(df["ROE_Percent"], errors="coerce").mean()

    render_animated_kpis([
        {"label": "Banks Covered", "value": df["Bank"].nunique(), "decimals": 0, "sub": "Scheduled Commercial", "accent": "emerald"},
        {"label": "Bank-Year Records", "value": len(df), "decimals": 0, "sub": "FY2017–FY2026 Baseline", "accent": "gold"},
        {"label": "Sector Mean ROA", "value": roa_avg, "suffix": "%", "decimals": 2, "sub": "10-Year Trajectory", "spark": yr_trend["ROA_Percent"].tolist(), "accent": "emerald"},
        {"label": "Sector Mean ROE", "value": roe_avg, "suffix": "%", "decimals": 2, "sub": "10-Year Trajectory", "spark": yr_trend["ROE_Percent"].tolist(), "accent": "cyan"},
    ], height=156)

# ============================================================
# PAGE 1 - DATA CENTRE
# ============================================================

elif page == "Data Centre":

    st.title("Hybrid Data Centre")
    st.caption("Keep the D4 historical baseline intact while fetching and monitoring new published data separately.")

    st.info(
        "The existing CSV/Excel/JSON fetcher is preserved. Live official-source headlines are retrieved "
        "separately from public RBI, NSE, BSE and SEBI RSS feeds. Pillar-3 ratios (GNPA, NNPA, PCR, "
        "NIM, CASA Ratio, LCR) are loaded directly from your D4 dataset."
    )

    st.markdown("### Live Indian financial and regulatory updates")
    st.caption(
        "Fetches headline metadata and original source links. Feed availability and publication "
        "timestamps are checked on each refresh; this is not a guaranteed real-time stock quote service."
    )
    if st.button("Fetch live RBI / NSE / BSE / SEBI updates now", type="primary", use_container_width=True):
        with st.spinner("Connecting to official RSS feeds..."):
            live_news, live_logs, live_fetched_at = fetch_live_financial_news()
        if not live_news.empty:
            st.success(f"Retrieved {len(live_news)} headlines. Fetched at {live_fetched_at}.")
            st.dataframe(live_news[["Source", "Headline", "Published_At", "URL", "Fetched_At"]].head(50),
                         use_container_width=True, hide_index=True)
        else:
            st.warning("No headlines were retrieved. Check the feed status below.")
        if not live_logs.empty:
            st.dataframe(live_logs, use_container_width=True, hide_index=True)

    cached_news = load_live_financial_news()
    if not cached_news.empty:
        st.caption(f"Cached live-news records available: {len(cached_news)}. Stored separately from D4.")

    with st.expander("Add or manage an external data source", expanded=True):
        with st.form("add_external_source_form", clear_on_submit=True):
            source_name = st.text_input("Source name", placeholder="e.g. RBI DBIE - banking statistics")
            source_url = st.text_input("Direct HTTPS download / API URL", placeholder="https://...")
            source_format = st.selectbox("File format", ["Auto-detect", "CSV", "Excel", "JSON"])
            add_source = st.form_submit_button("Save source")
        if add_source:
            if not source_name.strip() or not source_url.strip():
                st.error("Enter both a source name and a direct URL.")
            elif not source_url.strip().lower().startswith("https://"):
                st.error("For safety, source URLs must use HTTPS.")
            else:
                saved_sources = load_source_config()
                if any(x.get("name", "").casefold() == source_name.strip().casefold() for x in saved_sources):
                    st.warning("A source with this name already exists. Edit or remove it before adding another.")
                else:
                    saved_sources.append({
                        "name": source_name.strip(),
                        "url": source_url.strip(),
                        "format": source_format,
                        "enabled": True
                    })
                    save_source_config(saved_sources)
                    st.success("Source saved. Use Fetch now to retrieve its latest available file.")
                    st.rerun()

    sources = load_source_config()
    if sources:
        st.markdown("### Configured sources")
        source_table = pd.DataFrame([
            {
                "Source": x.get("name"),
                "URL": x.get("url"),
                "Format": x.get("format", "Auto-detect"),
                "Enabled": x.get("enabled", True)
            }
            for x in sources
        ])
        st.dataframe(source_table, use_container_width=True, hide_index=True)

        source_names = [x.get("name", "Unnamed") for x in sources]
        selected_source_name = st.selectbox("Manage source", source_names)
        selected_source = next(x for x in sources if x.get("name") == selected_source_name)
        m1, m2 = st.columns(2)
        with m1:
            if st.button("Enable / disable selected source", use_container_width=True):
                selected_source["enabled"] = not selected_source.get("enabled", True)
                save_source_config(sources)
                st.rerun()
        with m2:
            if st.button("Delete selected source", use_container_width=True):
                save_source_config([x for x in sources if x.get("name") != selected_source_name])
                st.rerun()

        if st.button("Fetch now - all enabled sources", type="primary", use_container_width=True):
            with st.spinner("Fetching and validating source files..."):
                results = run_source_checks(sources)
            st.session_state["bp_last_fetch_results"] = results

        latest_results = st.session_state.get("bp_last_fetch_results", [])
        if latest_results:
            st.markdown("### Latest fetch results")
            st.dataframe(pd.DataFrame(latest_results), use_container_width=True, hide_index=True)
    else:
        st.warning("No external sources configured yet. Add a direct downloadable HTTPS URL above.")

    st.markdown("### Automatic checking")
    st.caption(
        "When enabled, Streamlit checks configured sources every 24 hours while this dashboard process "
        "is running. The computer and app must remain on."
    )
    auto_enabled = st.toggle(
        "Enable automatic 24-hour source checks",
        value=st.session_state.get("bp_auto_fetch_enabled", False)
    )
    st.session_state["bp_auto_fetch_enabled"] = auto_enabled

    def scheduled_source_check():
        current_sources = load_source_config()
        if current_sources:
            run_source_checks(current_sources)

    if auto_enabled and sources:
        if hasattr(st, "fragment"):
            @st.fragment(run_every="24h")
            def automatic_fetch_fragment():
                scheduled_source_check()
                st.caption("Automatic source check is active.")
            automatic_fetch_fragment()
        else:
            st.warning("Your installed Streamlit version does not support scheduled fragments.")
    elif auto_enabled and not sources:
        st.warning("Add at least one source before enabling automatic checks.")
    else:
        st.caption("Automatic checking is currently disabled.")

    st.markdown("### Fetch history")
    if os.path.exists(FETCH_LOG_FILE):
        try:
            fetch_history = pd.read_csv(FETCH_LOG_FILE)
            st.dataframe(fetch_history.tail(100), use_container_width=True, hide_index=True)
            st.download_button(
                "Download fetch log",
                fetch_history.to_csv(index=False).encode("utf-8"),
                "BankPulse_Fetch_Log.csv",
                "text/csv"
            )
        except Exception as exc:
            st.warning(f"Could not read fetch history: {exc}")
    else:
        st.caption("No fetch attempts recorded yet.")

    st.markdown("### Historical baseline")
    st.success(f"Your original D4 dataset remains unchanged: {len(df):,} bank-year records across {df['Bank'].nunique()} banks.")
    st.caption("Fetched files are stored separately in BankPulse_AI_External_Data.")


# ============================================================
# PAGE 2 - EXECUTIVE DASHBOARD (BENTO + 3D GALAXY + MOTION RACE)
# ============================================================

elif page == "Executive Dashboard":

    st.title("Executive Overview")
    st.caption("Sector-level performance dashboard | Profitability, Liquidity & Debt Ratios (FY2017–FY2026)")

    left, right = st.columns([3, 1])
    with left:
        st.markdown(
            '<div class="bp-card"><b style="color:#edf5ff">ANALYTICS SCOPE</b>'
            '<div class="bp-small" style="margin-top:5px">'
            'Historical D4 dataset • Annual observations • Profitability, Liquidity, Debt &amp; Pillar-3 ratios • Descriptive screening</div></div>',
            unsafe_allow_html=True
        )
    with right:
        st.markdown(
            '<div class="bp-card"><b style="color:#f5c76b">TERMINAL STATUS</b>'
            '<div class="bp-small" style="margin-top:5px">● Kinetic motion active</div></div>',
            unsafe_allow_html=True
        )

    yr_series = df.groupby("Financial_Year")[["ROA_Percent", "ROE_Percent", "Cash_to_Assets_Percent", "Debt_to_Equity_Ratio", "Equity_Multiplier_Value"]].mean().sort_index()
    roa_avg = pd.to_numeric(df["ROA_Percent"], errors="coerce").mean()
    roe_avg = pd.to_numeric(df["ROE_Percent"], errors="coerce").mean()
    cash_avg = pd.to_numeric(df["Cash_to_Assets_Percent"], errors="coerce").mean()
    de_avg = pd.to_numeric(df["Debt_to_Equity_Ratio"], errors="coerce").mean()
    em_avg = pd.to_numeric(df["Equity_Multiplier_Value"], errors="coerce").mean()

    render_animated_kpis([
        {"label": "Banks in Sample", "value": df["Bank"].nunique(), "decimals": 0, "sub": "Tracked Institutions", "accent": "emerald"},
        {"label": "Average ROA", "value": roa_avg, "suffix": "%", "decimals": 2, "sub": "Return on Assets", "spark": yr_series["ROA_Percent"].tolist(), "accent": "emerald"},
        {"label": "Average ROE", "value": roe_avg, "suffix": "%", "decimals": 2, "sub": "Return on Equity", "spark": yr_series["ROE_Percent"].tolist(), "accent": "cyan"},
        {"label": "Avg Cash / Assets", "value": cash_avg, "suffix": "%", "decimals": 2, "sub": "Liquidity Buffer", "spark": yr_series["Cash_to_Assets_Percent"].tolist(), "accent": "emerald"},
        {
            "label": "Avg Debt-to-Equity" if pd.notna(de_avg) else "Avg Equity Mult.",
            "value": de_avg if pd.notna(de_avg) else em_avg,
            "suffix": "x",
            "decimals": 2,
            "sub": "Leverage Multiple",
            "spark": (yr_series["Debt_to_Equity_Ratio"] if pd.notna(de_avg) else yr_series["Equity_Multiplier_Value"]).tolist(),
            "accent": "gold"
        },
    ], height=156)

    # Bento Asymmetric Row: Interactive 3D Risk-Return Cube + Animated ROA Leaderboard Race
    st.markdown("### 3D Risk–Return–Leverage Cube & Animated ROA Race")
    bento_left, bento_right = st.columns([1.15, 1.0])

    with bento_left:
        quad_df = summary.dropna(subset=["Average_ROA", "Average_ROE", "Average_EM"]).copy()
        quad_df["Bubble_Size"] = quad_df["Average_Cash_Ratio"].clip(lower=2.0).fillna(5.0)
        quad_df["Segment"] = np.where(
            quad_df["Bank"].isin(["SBI", "Bank of Baroda", "Bank of India", "Bank of Maha", "Canara Bank", "I O B", "Indian Bank", "Punjab Natl.Bank", "Union Bank (I)"]),
            "Public Sector",
            "Private / SFB"
        )
        fig_3d = px.scatter_3d(
            quad_df,
            x="Average_EM",
            y="Average_ROE",
            z="Average_ROA",
            size="Bubble_Size",
            color="Segment",
            hover_name="Bank",
            color_discrete_map={"Private / SFB": "#22d3ee", "Public Sector": "#a855f7"},
            title="Interactive 3D Space: Leverage × ROE × ROA (Drag to Rotate)"
        )
        fig_3d.update_traces(marker=dict(opacity=0.92, line=dict(width=1, color="#050908")))
        fig_3d.update_layout(
            scene=dict(
                xaxis=dict(title="Equity Mult (x)", gridcolor="rgba(44,212,155,0.18)", backgroundcolor="rgba(0,0,0,0)"),
                yaxis=dict(title="Avg ROE (%)", gridcolor="rgba(44,212,155,0.18)", backgroundcolor="rgba(0,0,0,0)"),
                zaxis=dict(title="Avg ROA (%)", gridcolor="rgba(44,212,155,0.18)", backgroundcolor="rgba(0,0,0,0)"),
                bgcolor="rgba(0,0,0,0)"
            )
        )
        st.plotly_chart(style(fig_3d, 490), use_container_width=True)

    with bento_right:
        anim_df = df.dropna(subset=["ROA_Percent", "Financial_Year"]).copy()
        anim_df = anim_df.sort_values(["Financial_Year", "ROA_Percent"], ascending=[True, True])
        if not anim_df.empty:
            fig_race = px.bar(
                anim_df,
                x="ROA_Percent",
                y="Bank",
                orientation="h",
                animation_frame="Financial_Year",
                animation_group="Bank",
                color="ROA_Percent",
                color_continuous_scale=["#ff6b78", "#f5c76b", "#2cd49b"],
                range_x=[min(-3.5, float(anim_df["ROA_Percent"].min()) - 0.5), float(anim_df["ROA_Percent"].max()) + 0.6],
                title="Annual ROA Leaderboard Motion (Press ▶ Play)"
            )
            fig_race.update_traces(texttemplate="%{x:.2f}%", textposition="outside", cliponaxis=False)
            fig_race.update_layout(coloraxis_showscale=False, xaxis_title="ROA (%)", yaxis_title="")
            fig_race = style(fig_race, 490)
            fig_race.layout.updatemenus[0].buttons[0].args[1]["frame"]["duration"] = 650
            fig_race.layout.updatemenus[0].buttons[0].args[1]["transition"]["duration"] = 450
            st.plotly_chart(fig_race, use_container_width=True)

    st.markdown("### Profitability leaders")
    a, b = st.columns(2)
    with a:
        x = summary.nlargest(10, "Average_ROA").sort_values("Average_ROA")
        fig = px.bar(x, x="Average_ROA", y="Bank", orientation="h",
                     color="Average_ROA", color_continuous_scale=["#1e1b4b", "#22d3ee"],
                     title="Top 10 banks by average ROA")
        fig.update_traces(texttemplate="%{x:.2f}%", textposition="outside", marker_line_width=0, cliponaxis=False)
        fig.update_layout(coloraxis_showscale=False, xaxis_title="Average ROA (%)", yaxis_title="")
        st.plotly_chart(style(fig, 390), use_container_width=True)
    with b:
        x = summary.nlargest(10, "Average_ROE").sort_values("Average_ROE")
        fig = px.bar(x, x="Average_ROE", y="Bank", orientation="h",
                     color="Average_ROE", color_continuous_scale=["#3b0764", "#a855f7"],
                     title="Top 10 banks by average ROE")
        fig.update_traces(texttemplate="%{x:.2f}%", textposition="outside", marker_line_width=0, cliponaxis=False)
        fig.update_layout(coloraxis_showscale=False, xaxis_title="Average ROE (%)", yaxis_title="")
        st.plotly_chart(style(fig, 390), use_container_width=True)

    st.markdown("### Banking sector trend")
    trend = df.groupby("Financial_Year")[["ROA_Percent", "ROE_Percent"]].mean().reset_index()
    t1, t2 = st.columns(2)
    with t1:
        fig = px.area(trend, x="Financial_Year", y="ROA_Percent", markers=True, title="Average return on assets (ROA)")
        fig.update_traces(line_color="#22d3ee", fillcolor="rgba(34,211,238,0.16)", line_width=3, marker_size=8)
        fig.update_layout(xaxis_title="", yaxis_title="ROA (%)")
        st.plotly_chart(style(fig, 340), use_container_width=True)
    with t2:
        fig = px.area(trend, x="Financial_Year", y="ROE_Percent", markers=True, title="Average return on equity (ROE)")
        fig.update_traces(line_color="#a855f7", fillcolor="rgba(168,85,247,0.16)", line_width=3, marker_size=8)
        fig.update_layout(xaxis_title="", yaxis_title="ROE (%)")
        st.plotly_chart(style(fig, 340), use_container_width=True)

    st.markdown("### Liquidity & debt structure indicators")
    a, b = st.columns(2)
    with a:
        x = summary.nlargest(10, "Average_Cash_Ratio").sort_values("Average_Cash_Ratio")
        fig = px.bar(x, x="Average_Cash_Ratio", y="Bank", orientation="h",
                     title="Highest average Cash / Total Assets (Liquidity)",
                     color_discrete_sequence=["#38bdf8"])
        fig.update_layout(xaxis_title="Cash / Total Assets (%)", yaxis_title="")
        st.plotly_chart(style(fig, 350), use_container_width=True)
    with b:
        x = summary.nlargest(10, "Average_DE").sort_values("Average_DE")
        fig = px.bar(x, x="Average_DE", y="Bank", orientation="h",
                     title="Highest average Debt-to-Equity ratio (Leverage)",
                     color_discrete_sequence=["#f5c76b"])
        fig.update_layout(xaxis_title="Debt-to-Equity (x)", yaxis_title="")
        st.plotly_chart(style(fig, 350), use_container_width=True)

    # ============================================================
    # FINANCIAL STATEMENTS OVERVIEW: P&L WATERFALL & BALANCE SHEET STRUCTURE
    # ============================================================
    st.markdown("### Financial Statements Overview (Income Statement / P&L & Balance Sheet)")
    st.caption("Interactive P&L profitability bridge and balance-sheet funding structure across banks & years.")

    fs_col1, fs_col2 = st.columns([1.3, 1.7])
    with fs_col1:
        fs_bank = st.selectbox(
            "Select Bank for Financial Statement Breakdown",
            sorted(df["Bank"].dropna().unique()),
            index=0,
            key="exec_fs_bank"
        )
    fs_bank_df = df[df["Bank"] == fs_bank].sort_values("Financial_Year")
    with fs_col2:
        fs_year = st.selectbox(
            "Select Financial Year",
            fs_bank_df["Financial_Year"].tolist(),
            index=len(fs_bank_df) - 1,
            key="exec_fs_year"
        )

    fs_row = fs_bank_df[fs_bank_df["Financial_Year"] == fs_year].iloc[0]

    # Compute P&L and Balance Sheet components from available dataset columns (with ratio-derived fallback)
    has_raw_bs = asset_col is not None and pd.notna(fs_row.get(asset_col)) and float(fs_row.get(asset_col, 0)) > 0
    total_assets_val = float(fs_row[asset_col]) if has_raw_bs else 100.0
    unit_lbl = "₹ Cr" if has_raw_bs else "% of Assets"

    em_val = float(fs_row["Equity_Multiplier_Value"]) if pd.notna(fs_row.get("Equity_Multiplier_Value")) and fs_row["Equity_Multiplier_Value"] > 0 else 12.0
    borr_pct = float(fs_row["Borrowings_Assets_Percent"]) if pd.notna(fs_row.get("Borrowings_Assets_Percent")) else 8.0
    eq_val = (
        float(fs_row["Shareholders_Equity"])
        if ("Shareholders_Equity" in df.columns and pd.notna(fs_row.get("Shareholders_Equity")))
        else (total_assets_val / em_val)
    )
    borr_val = (
        float(fs_row["Borrowings"])
        if ("Borrowings" in df.columns and pd.notna(fs_row.get("Borrowings")))
        else (total_assets_val * (borr_pct / 100.0))
    )
    dep_other_val = max(0.0, total_assets_val - eq_val - borr_val)

    roa_v = float(fs_row["ROA_Percent"]) if pd.notna(fs_row.get("ROA_Percent")) else 1.0
    nim_v = float(fs_row["NIM"]) if pd.notna(fs_row.get("NIM")) else 3.2
    npm_v = float(fs_row["Net_Profit_Margin_Percent"]) if pd.notna(fs_row.get("Net_Profit_Margin_Percent")) else 14.0

    net_profit_val = (
        float(fs_row["Net_Profit"])
        if ("Net_Profit" in df.columns and pd.notna(fs_row.get("Net_Profit")))
        else (total_assets_val * (roa_v / 100.0))
    )
    if "Interest_Earned" in df.columns and pd.notna(fs_row.get("Interest_Earned")):
        int_inc_val = float(fs_row["Interest_Earned"])
        oth_inc_val = float(fs_row["Other_Income"]) if ("Other_Income" in df.columns and pd.notna(fs_row.get("Other_Income"))) else int_inc_val * 0.16
        tot_inc_val = int_inc_val + oth_inc_val
    else:
        tot_inc_val = abs(net_profit_val) / (abs(npm_v) / 100.0) if abs(npm_v) > 0.5 else total_assets_val * 0.082
        int_inc_val = tot_inc_val * 0.84
        oth_inc_val = tot_inc_val * 0.16

    opex_prov_val = tot_inc_val - net_profit_val

    pnl_c, bs_c = st.columns(2)
    with pnl_c:
        fig_pnl = go.Figure(go.Waterfall(
            name="P&L Bridge",
            orientation="v",
            measure=["relative", "relative", "total", "relative", "total"],
            x=["Interest Income", "Other Income", "Total Revenue", "OpEx & Provisions", "Net Profit (PAT)"],
            textposition="outside",
            text=[
                f"{int_inc_val:,.1f}",
                f"+{oth_inc_val:,.1f}",
                f"{tot_inc_val:,.1f}",
                f"-{opex_prov_val:,.1f}",
                f"{net_profit_val:,.1f}"
            ],
            y=[int_inc_val, oth_inc_val, 0, -opex_prov_val, 0],
            connector={"line": {"color": "rgba(148, 163, 184, 0.35)", "width": 1.5}},
            increasing={"marker": {"color": "#22d3ee"}},
            decreasing={"marker": {"color": "#fb7185"}},
            totals={"marker": {"color": "#a855f7" if net_profit_val >= 0 else "#ef4444"}},
        ))
        fig_pnl.update_layout(
            title=f"{fs_bank} ({fs_year}) | Income Statement / P&L Bridge ({unit_lbl})",
            yaxis_title=unit_lbl,
            showlegend=False
        )
        st.plotly_chart(style(fig_pnl, 390), use_container_width=True)

    with bs_c:
        fig_bs = go.Figure()
        fig_bs.add_trace(go.Bar(
            name="Total Assets",
            x=["Assets Side", "Liabilities & Equity"],
            y=[total_assets_val, 0],
            marker_color="#22d3ee",
            text=[f"Assets: {total_assets_val:,.1f}", ""],
            textposition="inside"
        ))
        fig_bs.add_trace(go.Bar(
            name="Deposits & Other Liab.",
            x=["Assets Side", "Liabilities & Equity"],
            y=[0, dep_other_val],
            marker_color="#38bdf8",
            text=["", f"Deposits/Liab: {dep_other_val:,.1f}"],
            textposition="inside"
        ))
        fig_bs.add_trace(go.Bar(
            name="Borrowings",
            x=["Assets Side", "Liabilities & Equity"],
            y=[0, borr_val],
            marker_color="#a855f7",
            text=["", f"Borrowings: {borr_val:,.1f}"],
            textposition="inside"
        ))
        fig_bs.add_trace(go.Bar(
            name="Shareholders' Equity",
            x=["Assets Side", "Liabilities & Equity"],
            y=[0, eq_val],
            marker_color="#f5c76b",
            text=["", f"Equity: {eq_val:,.1f}"],
            textposition="inside"
        ))
        fig_bs.update_layout(
            barmode="stack",
            title=f"{fs_bank} ({fs_year}) | Balance Sheet Composition ({unit_lbl})",
            yaxis_title=unit_lbl,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0)
        )
        st.plotly_chart(style(fig_bs, 390), use_container_width=True)

    # Multi-Year P&L Margin & Leverage Trajectory for Selected Bank
    fig_hist_fs = go.Figure()
    fig_hist_fs.add_trace(go.Bar(
        x=fs_bank_df["Financial_Year"],
        y=fs_bank_df["ROA_Percent"],
        name="ROA (%)",
        marker_color="#22d3ee"
    ))
    fig_hist_fs.add_trace(go.Bar(
        x=fs_bank_df["Financial_Year"],
        y=fs_bank_df["ROE_Percent"],
        name="ROE (%)",
        marker_color="#a855f7"
    ))
    fig_hist_fs.add_trace(go.Scatter(
        x=fs_bank_df["Financial_Year"],
        y=fs_bank_df["Equity_Multiplier_Value"],
        name="Equity Multiplier (x)",
        yaxis="y2",
        mode="lines+markers",
        line=dict(color="#f5c76b", width=3),
        marker=dict(size=8)
    ))
    fig_hist_fs.update_layout(
        title=f"{fs_bank} | 10-Year P&L Profitability vs. Balance-Sheet Leverage Trajectory",
        barmode="group",
        yaxis=dict(title="ROA / ROE (%)"),
        yaxis2=dict(title="Equity Multiplier (x)", overlaying="y", side="right", showgrid=False),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0)
    )
    st.plotly_chart(style(fig_hist_fs, 360), use_container_width=True)

    st.markdown("### Bank performance register")
    st.caption("Ranked summary of historical bank-level averages across Profitability, Liquidity, Debt, and Pillar-3 ratios.")
    st.dataframe(summary.round(3), use_container_width=True, hide_index=True)
    st.download_button("Export performance register (CSV)", summary.to_csv(index=False).encode("utf-8"),
                       "BankPulse_Bank_Performance_Summary.csv", "text/csv")
    st.caption("Historical accounting ratios are not live risk indicators, regulatory capital measures or investment recommendations.")

# ============================================================
# PAGE 3 - SECTOR PERFORMANCE
# ============================================================

elif page == "Sector Performance":

    st.title("Sector Performance")
    st.caption("Explore Profitability, Liquidity, Debt, and Asset Quality indicators across financial years.")

    years = sorted(df["Financial_Year"].dropna().unique())
    banks = sorted(df["Bank"].dropna().unique())

    c1, c2 = st.columns(2)
    with c1:
        selected_years = st.multiselect("Financial Years", years, default=years)
    with c2:
        selected_banks = st.multiselect("Banks", banks, default=banks)

    sector = df[
        df["Financial_Year"].isin(selected_years)
        & df["Bank"].isin(selected_banks)
    ].copy()

    if sector.empty:
        st.warning("No observations match these filters.")
    else:
        metric = st.selectbox(
            "Select Financial Indicator (Profitability / Liquidity / Leverage / Asset Quality)",
            METRIC_OPTIONS
        )
        col = metric_name(metric)

        if sector[col].notna().sum() == 0:
            st.info(f"No observations available for **{metric}** under the current filter.")
        else:
            trend = sector.groupby("Financial_Year")[col].mean().reset_index()

            fig = px.line(
                trend,
                x="Financial_Year",
                y=col,
                markers=True,
                title=f"Sector Trend | {metric}",
                color_discrete_sequence=["#22d3ee"]
            )
            st.plotly_chart(style(fig, 420), use_container_width=True)

            if sector["Financial_Year"].nunique() >= 2:
                anim_sec = sector.dropna(subset=[col]).sort_values(["Financial_Year", col])
                y_min = float(anim_sec[col].min())
                y_max = float(anim_sec[col].max())
                pad = max((y_max - y_min) * 0.12, 0.5)
                fig_anim = px.bar(
                    anim_sec,
                    x="Bank",
                    y=col,
                    color="Bank",
                    animation_frame="Financial_Year",
                    animation_group="Bank",
                    range_y=[min(0, y_min - pad), y_max + pad],
                    title=f"Animated Year-by-Year Motion | {metric} (Press ▶ Play)"
                )
                fig_anim.update_layout(showlegend=False, xaxis_title="", yaxis_title=metric)
                fig_anim = style(fig_anim, 450)
                fig_anim.layout.updatemenus[0].buttons[0].args[1]["frame"]["duration"] = 650
                fig_anim.layout.updatemenus[0].buttons[0].args[1]["transition"]["duration"] = 400
                st.plotly_chart(fig_anim, use_container_width=True)

            fig = px.box(
                sector,
                x="Bank",
                y=col,
                color="Bank",
                title=f"{metric} Distribution Across Banks"
            )
            fig.update_layout(showlegend=False)
            st.plotly_chart(style(fig, 450), use_container_width=True)

        st.markdown("### Filtered Dataset")
        st.dataframe(sector, use_container_width=True, hide_index=True)

        st.download_button(
            "Download Filtered Data",
            sector.to_csv(index=False).encode("utf-8"),
            "BankPulse_Filtered_Sector_Data.csv",
            "text/csv"
        )

# ============================================================
# PAGE 4 - BANK INTELLIGENCE (WITH BENCHMARK GAUGE DIALS)
# ============================================================

elif page == "Bank Intelligence":

    st.title("Bank Intelligence")
    st.caption("Individual bank financial profile across Profitability, Liquidity, Debt & Pillar-3 metrics.")

    banks = sorted(df["Bank"].dropna().unique())
    selected_bank = st.selectbox("Select Bank", banks)

    bank = (
        df[df["Bank"] == selected_bank]
        .sort_values("Reporting_Period")
        .copy()
    )

    if not bank.empty:

        latest = bank.iloc[-1]
        latest_period = str(latest.get("Financial_Year", "Latest available year"))

        st.markdown(
            '<div class="bp-pagehead">'
            '<div class="eyebrow">Institution profile / historical intelligence</div>'
            f'<div class="headline">{html.escape(str(selected_bank))}</div>'
            f'<div class="sub">Latest available observation · {html.escape(latest_period)} · Historical D4 baseline</div>'
            '</div>',
            unsafe_allow_html=True
        )

        # Benchmark Speedometer Gauges vs Sector Mean
        sec_roa = float(df["ROA_Percent"].mean())
        sec_roe = float(df["ROE_Percent"].mean())
        sec_cash = float(df["Cash_to_Assets_Percent"].mean())

        g1, g2, g3 = st.columns(3)
        with g1:
            st.plotly_chart(
                make_gauge("Latest ROA (%)", latest["ROA_Percent"], sec_roa, max(3.5, float(df["ROA_Percent"].max()) + 0.5), "%", "#2cd49b"),
                use_container_width=True
            )
        with g2:
            st.plotly_chart(
                make_gauge("Latest ROE (%)", latest["ROE_Percent"], sec_roe, max(25.0, float(df["ROE_Percent"].max()) + 2.0), "%", "#f5c76b"),
                use_container_width=True
            )
        with g3:
            st.plotly_chart(
                make_gauge("Cash / Assets (%)", latest["Cash_to_Assets_Percent"], sec_cash, max(16.0, float(df["Cash_to_Assets_Percent"].max()) + 1.0), "%", "#38bdf8"),
                use_container_width=True
            )

        # 1. Profitability
        st.markdown("#### Profitability")
        prof_c1, prof_c2, prof_c3, prof_c4 = st.columns(4)
        prof_c1.metric("ROA", f"{latest['ROA_Percent']:.2f}%")
        prof_c2.metric("ROE", f"{latest['ROE_Percent']:.2f}%")
        prof_c3.metric(
            "Net Profit Margin",
            f"{latest['Net_Profit_Margin_Percent']:.2f}%" if pd.notna(latest.get("Net_Profit_Margin_Percent")) else "N/A"
        )
        prof_c4.metric(
            "NIM",
            f"{latest['NIM']:.2f}%" if pd.notna(latest.get("NIM")) else "N/A"
        )

        # 2. Liquidity & Funding
        st.markdown("#### Liquidity & Funding")
        liq_c1, liq_c2, liq_c3, liq_c4 = st.columns(4)
        liq_c1.metric(
            "Cash / Assets",
            f"{latest['Cash_to_Assets_Percent']:.2f}%" if pd.notna(latest.get("Cash_to_Assets_Percent")) else "N/A"
        )
        liq_c2.metric(
            "Liquid Assets / Assets",
            f"{latest['Liquid_Assets_Percent']:.2f}%" if pd.notna(latest.get("Liquid_Assets_Percent")) else "N/A"
        )
        liq_c3.metric(
            "CASA Ratio",
            f"{latest['CASA_Ratio']:.2f}%" if pd.notna(latest.get("CASA_Ratio")) else "N/A"
        )
        liq_c4.metric(
            "LCR",
            f"{latest['LCR']:.2f}%" if pd.notna(latest.get("LCR")) else "N/A"
        )

        # 3. Leverage & Solvency
        st.markdown("#### Leverage & Solvency")
        lev_c1, lev_c2, lev_c3 = st.columns(3)
        lev_c1.metric(
            "Debt-to-Equity",
            f"{latest['Debt_to_Equity_Ratio']:.2f}x" if pd.notna(latest.get("Debt_to_Equity_Ratio")) else "N/A"
        )
        lev_c2.metric("Equity Multiplier", f"{latest['Equity_Multiplier_Value']:.2f}x")
        lev_c3.metric("Borrowings / Assets", f"{latest['Borrowings_Assets_Percent']:.2f}%")

        # 4. Asset Quality
        st.markdown("#### Asset Quality")
        aq_c1, aq_c2, aq_c3 = st.columns(3)
        aq_c1.metric("GNPA", f"{latest['GNPA']:.2f}%" if pd.notna(latest.get("GNPA")) else "N/A")
        aq_c2.metric("NNPA", f"{latest['NNPA']:.2f}%" if pd.notna(latest.get("NNPA")) else "N/A")
        aq_c3.metric("PCR", f"{latest['PCR']:.2f}%" if pd.notna(latest.get("PCR")) else "N/A")

        metric = st.selectbox(
            "Choose Trend Indicator",
            METRIC_OPTIONS,
            key="bank_metric"
        )

        col = metric_name(metric)

        if bank[col].notna().sum() == 0:
            st.info(f"No observations available for **{metric}** for {selected_bank}.")
        else:
            fig = px.area(
                bank,
                x="Financial_Year",
                y=col,
                markers=True,
                title=f"{selected_bank} | {metric} Trend",
                color_discrete_sequence=["#22d3ee"]
            )
            fig.update_traces(fillcolor="rgba(44,212,155,0.14)", line_width=3)
            st.plotly_chart(style(fig, 420), use_container_width=True)

            a, b = st.columns(2)
            with a:
                st.markdown("### Historical High")
                high = bank.loc[bank[col].idxmax()]
                st.metric("Highest Value", f"{high[col]:.2f}")
                st.caption(f"Observed in {high['Financial_Year']}")

            with b:
                st.markdown("### Historical Low")
                low = bank.loc[bank[col].idxmin()]
                st.metric("Lowest Value", f"{low[col]:.2f}")
                st.caption(f"Observed in {low['Financial_Year']}")

        st.markdown("### Financial History")
        display_cols = [
            "Financial_Year", "ROA_Percent", "ROE_Percent", "Net_Profit_Margin_Percent",
            "Cash_to_Assets_Percent", "Liquid_Assets_Percent",
            "Debt_to_Equity_Ratio", "Equity_Multiplier_Value", "Borrowings_Assets_Percent",
            "Asset_Growth_Percent"
        ]
        if PILLAR3_LOADED:
            display_cols.extend(PILLAR3_COLS)

        st.dataframe(
            bank[display_cols].round(3),
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Bank Profile",
            bank.to_csv(index=False).encode("utf-8"),
            f"{selected_bank.replace(' ','_')}_Bank_Profile.csv",
            "text/csv"
        )

# ============================================================
# PAGE 5 - PEER COMPARISON (WITH MULTI-PILLAR RADAR CHART)
# ============================================================

elif page == "Peer Comparison":

    st.title("Peer Comparison")

    tab1, tab2, tab3 = st.tabs([
        "Bank vs Bank",
        "Public vs Private",
        "Financial Correlation"
    ])

    with tab1:

        banks = sorted(df["Bank"].dropna().unique())

        chosen = st.multiselect(
            "Select Banks to Compare",
            banks,
            default=banks[:3]
        )

        metric = st.selectbox(
            "Comparison Indicator",
            METRIC_OPTIONS,
            key="peer_metric"
        )

        if len(chosen) >= 2:

            compare = df[df["Bank"].isin(chosen)].copy()
            col = metric_name(metric)

            p_left, p_right = st.columns([1.25, 1.0])
            with p_left:
                if compare[col].notna().sum() == 0:
                    st.info(f"No observations available for **{metric}**.")
                else:
                    fig = px.line(
                        compare,
                        x="Financial_Year",
                        y=col,
                        color="Bank",
                        markers=True,
                        title=f"Trajectory Comparison | {metric}"
                    )
                    st.plotly_chart(style(fig, 430), use_container_width=True)

            with p_right:
                radar_metrics = [
                    ("Average_ROA", "ROA"),
                    ("Average_ROE", "ROE"),
                    ("Average_NPM", "Net Margin"),
                    ("Average_Cash_Ratio", "Liquidity"),
                    ("Average_Liquid_Ratio", "Liquid Assets")
                ]
                radar_sub = summary[summary["Bank"].isin(chosen)].copy()
                fig_radar = go.Figure()
                palette = ["#22d3ee", "#a855f7", "#f5c76b", "#fb7185", "#34d399"]
                for i, r_row in enumerate(radar_sub.itertuples()):
                    r_vals = []
                    theta_labels = []
                    for m_col, m_lbl in radar_metrics:
                        col_max = float(summary[m_col].max()) or 1.0
                        raw_v = getattr(r_row, m_col, 0.0)
                        norm_v = max(0.0, (float(raw_v) / col_max) * 100) if pd.notna(raw_v) else 0.0
                        r_vals.append(norm_v)
                        theta_labels.append(m_lbl)
                    r_vals.append(r_vals[0])
                    theta_labels.append(theta_labels[0])
                    c_hex = palette[i % len(palette)]
                    fig_radar.add_trace(go.Scatterpolar(
                        r=r_vals,
                        theta=theta_labels,
                        fill="toself",
                        name=r_row.Bank,
                        line=dict(color=c_hex, width=2.5),
                        opacity=0.72
                    ))
                fig_radar.update_layout(
                    polar=dict(
                        bgcolor="rgba(0,0,0,0)",
                        radialaxis=dict(visible=True, range=[0, 100], gridcolor="rgba(44,212,155,0.16)", tickfont=dict(size=9, color="#8ba399")),
                        angularaxis=dict(gridcolor="rgba(44,212,155,0.16)", tickfont=dict(size=11, color="#e6f2ed"))
                    ),
                    title="Multi-Pillar Strength Radar (Sector-Normalized %)"
                )
                st.plotly_chart(style(fig_radar, 430), use_container_width=True)

            table = compare.groupby("Bank")[[
                "ROA_Percent", "ROE_Percent", "Net_Profit_Margin_Percent",
                "Cash_to_Assets_Percent", "Liquid_Assets_Percent",
                "Debt_to_Equity_Ratio", "Equity_Multiplier_Value",
                "Borrowings_Assets_Percent", "GNPA", "NNPA", "PCR", "NIM", "CASA_Ratio", "LCR"
            ]].mean().reset_index()

            st.dataframe(table.round(3), use_container_width=True, hide_index=True)

        else:
            st.info("Select at least two banks.")

    with tab2:

        psb_names = [
            "Bank of Baroda", "Bank of India", "Bank of Maha",
            "Canara Bank", "I O B", "Indian Bank",
            "Punjab Natl.Bank", "SBI", "Union Bank (I)"
        ]

        peer = df.copy()
        peer["Peer_Group"] = np.where(
            peer["Bank"].isin(psb_names),
            "Public Sector",
            "Private / Other"
        )

        peer_summary = (
            peer.groupby(["Peer_Group", "Financial_Year"])
            [["ROA_Percent", "ROE_Percent", "Net_Profit_Margin_Percent",
              "Cash_to_Assets_Percent", "Debt_to_Equity_Ratio",
              "Equity_Multiplier_Value", "Borrowings_Assets_Percent",
              "GNPA", "NNPA", "PCR", "NIM", "CASA_Ratio", "LCR"]]
            .median().reset_index()
        )

        indicator = st.selectbox(
            "Peer Group Indicator",
            [
                "ROA_Percent", "ROE_Percent", "Net_Profit_Margin_Percent",
                "Cash_to_Assets_Percent", "Debt_to_Equity_Ratio",
                "Equity_Multiplier_Value", "Borrowings_Assets_Percent",
                "GNPA", "NNPA", "PCR", "NIM", "CASA_Ratio", "LCR"
            ],
            format_func=lambda x: {
                "ROA_Percent": "Median ROA (%)",
                "ROE_Percent": "Median ROE (%)",
                "Net_Profit_Margin_Percent": "Median Net Profit Margin (%)",
                "Cash_to_Assets_Percent": "Median Cash / Assets (%)",
                "Debt_to_Equity_Ratio": "Median Debt-to-Equity (x)",
                "Equity_Multiplier_Value": "Median Equity Multiplier (x)",
                "Borrowings_Assets_Percent": "Median Borrowings / Assets (%)",
                "GNPA": "Median GNPA (%)",
                "NNPA": "Median NNPA (%)",
                "PCR": "Median PCR (%)",
                "NIM": "Median NIM (%)",
                "CASA_Ratio": "Median CASA Ratio (%)",
                "LCR": "Median LCR (%)"
            }[x]
        )

        fig = px.line(
            peer_summary,
            x="Financial_Year",
            y=indicator,
            color="Peer_Group",
            color_discrete_map={"Private / Other": "#22d3ee", "Public Sector": "#a855f7"},
            markers=True,
            title="Public vs Private / Other Banks"
        )

        st.plotly_chart(style(fig, 420), use_container_width=True)
        st.dataframe(peer_summary.round(3), use_container_width=True, hide_index=True)

        st.caption(
            "Simplified peer grouping for this dashboard. "
            "IDBI Bank's classification changes during the study period."
        )

    with tab3:

        corr_cols = [
            "ROA_Percent", "ROE_Percent", "Net_Profit_Margin_Percent",
            "Cash_to_Assets_Percent", "Liquid_Assets_Percent",
            "Debt_to_Equity_Ratio", "Equity_Multiplier_Value",
            "Borrowings_Assets_Percent", "GNPA", "NNPA", "PCR", "NIM", "CASA_Ratio", "LCR"
        ]

        corr = df[corr_cols].corr()

        fig = px.imshow(
            corr,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            title="Profitability, Liquidity, Debt & Pillar-3 Correlation Matrix"
        )

        st.plotly_chart(style(fig, 580), use_container_width=True)

        st.caption(
            "Correlation measures association, not causation. "
            "Missing values are excluded pairwise."
        )

# ============================================================
# PAGE 6 - ANOMALY INVESTIGATION
# ============================================================

elif page == "Anomaly Investigation":

    st.markdown(
        '<div class="bp-pagehead">'
        '<div class="eyebrow">EARLY-WARNING SURVEILLANCE • MULTI-MODEL OUTLIER RADAR</div>'
        '<div class="headline">Anomaly Investigation &amp; Forensic Triage</div>'
        '<div class="sub">Interactive Bank × Year shock heatmap, multi-model consensus radar, '
        'and single-case forensic root-cause breakdown.</div>'
        '</div>',
        unsafe_allow_html=True
    )

    if all_anomalies.empty:
        st.warning("Anomaly results file not found in BankPulse_AI_Outputs.")
    else:
        # 1. Interactive Severity Filter & Real-Time Consensus Threshold
        ctrl1, ctrl2, ctrl3 = st.columns([1.3, 1.3, 1.4])
        with ctrl1:
            min_methods = st.slider(
                "Minimum Model Consensus (Methods Flagged)",
                min_value=1,
                max_value=int(all_anomalies["Methods_Flagged"].max()) if "Methods_Flagged" in all_anomalies.columns else 3,
                value=1,
                help="Slide right to isolate high-confidence anomalies flagged by multiple independent models."
            )
        with ctrl2:
            yr_opts = sorted(all_anomalies["Financial_Year"].dropna().unique()) if "Financial_Year" in all_anomalies.columns else []
            sel_anom_years = st.multiselect("Filter Financial Years", yr_opts, default=yr_opts)
        with ctrl3:
            tier_choice = st.selectbox(
                "Alert Tier Focus",
                ["All Observations", "🔴 Critical Outliers (3+ Methods)", "🟡 Watchlist (2 Methods)", "🟢 Single-Model Monitor (1 Method)"]
            )

        filtered_anom = all_anomalies.copy()
        if "Financial_Year" in filtered_anom.columns and sel_anom_years:
            filtered_anom = filtered_anom[filtered_anom["Financial_Year"].isin(sel_anom_years)]
        if "Methods_Flagged" in filtered_anom.columns:
            filtered_anom = filtered_anom[filtered_anom["Methods_Flagged"] >= min_methods]
            if tier_choice.startswith("🔴"):
                filtered_anom = filtered_anom[filtered_anom["Methods_Flagged"] >= 3]
            elif tier_choice.startswith("🟡"):
                filtered_anom = filtered_anom[filtered_anom["Methods_Flagged"] == 2]
            elif tier_choice.startswith("🟢"):
                filtered_anom = filtered_anom[filtered_anom["Methods_Flagged"] == 1]

        crit_count = int((all_anomalies["Methods_Flagged"] >= 3).sum()) if "Methods_Flagged" in all_anomalies.columns else 0
        watch_count = int((all_anomalies["Methods_Flagged"] == 2).sum()) if "Methods_Flagged" in all_anomalies.columns else 0

        render_animated_kpis([
            {"label": "Total Scored", "value": len(all_anomalies), "decimals": 0, "sub": "Bank-Year Observations", "accent": "emerald"},
            {"label": "Top 10% Queue", "value": len(top_anomalies), "decimals": 0, "sub": "Priority Review List", "accent": "gold"},
            {"label": "Critical Outliers", "value": crit_count, "decimals": 0, "sub": "3+ Models Agreed", "accent": "cyan"},
            {"label": "Watchlist Alerts", "value": watch_count, "decimals": 0, "sub": "2 Models Agreed", "accent": "gold"},
        ], height=150)

        # 2. Forensic Shock Matrix Heatmap (Bank x Financial Year) + Outlier Scatter
        if {"Bank", "Financial_Year", "Methods_Flagged"}.issubset(all_anomalies.columns):
            st.markdown("### Sector Shock Heatmap & Outlier Quadrant")
            h_left, h_right = st.columns([1.25, 1.0])

            with h_left:
                heat_piv = (
                    all_anomalies.pivot_table(
                        index="Bank", columns="Financial_Year", values="Methods_Flagged", aggfunc="max"
                    )
                    .fillna(0)
                )
                # Sort banks by total cumulative flags so hotspots cluster at the top
                heat_piv = heat_piv.loc[heat_piv.sum(axis=1).sort_values(ascending=True).index]
                fig_heat = px.imshow(
                    heat_piv,
                    text_auto=True,
                    aspect="auto",
                    color_continuous_scale=[[0.0, "#0b1411"], [0.33, "#1b4332"], [0.66, "#f5c76b"], [1.0, "#ff6b78"]],
                    title="Bank × Year Anomaly Intensity Matrix (Models Flagged)"
                )
                fig_heat.update_layout(xaxis_title="", yaxis_title="", coloraxis_colorbar_title="Flags")
                st.plotly_chart(style(fig_heat, 510), use_container_width=True)

            with h_right:
                # Merge ratios if not already present in all_anomalies
                scat_df = filtered_anom.copy()
                for c in ["ROA_Percent", "ROE_Percent", "Equity_Multiplier_Value"]:
                    if c not in scat_df.columns and c in df.columns:
                        scat_df = scat_df.merge(df[["Bank", "Financial_Year", c]], on=["Bank", "Financial_Year"], how="left")

                if {"ROA_Percent", "Equity_Multiplier_Value"}.issubset(scat_df.columns):
                    scat_df["Severity"] = np.where(
                        scat_df["Methods_Flagged"] >= 3, "Critical (3+ Flags)",
                        np.where(scat_df["Methods_Flagged"] == 2, "Watchlist (2 Flags)",
                                 np.where(scat_df["Methods_Flagged"] == 1, "Monitor (1 Flag)", "Normal (0 Flags)"))
                    )
                    scat_df["Dot_Size"] = (scat_df["Methods_Flagged"] + 1) * 6
                    fig_scat = px.scatter(
                        scat_df,
                        x="Equity_Multiplier_Value",
                        y="ROA_Percent",
                        color="Severity",
                        size="Dot_Size",
                        hover_data=["Bank", "Financial_Year", "Methods_Flagged"],
                        color_discrete_map={
                            "Critical (3+ Flags)": "#ff6b78",
                            "Watchlist (2 Flags)": "#f5c76b",
                            "Monitor (1 Flag)": "#38bdf8",
                            "Normal (0 Flags)": "#2cd49b"
                        },
                        title="Leverage vs. ROA Outlier Separation Map"
                    )
                    fig_scat.add_hline(y=0, line_dash="dot", line_color="rgba(255,107,120,0.45)")
                    fig_scat.update_layout(xaxis_title="Equity Multiplier (x)", yaxis_title="ROA (%)")
                    st.plotly_chart(style(fig_scat, 510), use_container_width=True)

        # 3. Interactive Single-Case Forensic Drilldown Card
        st.markdown("### Single-Case Forensic Root-Cause Inspector")
        if {"Bank", "Financial_Year"}.issubset(all_anomalies.columns):
            f_col1, f_col2 = st.columns([1.2, 1.8])
            with f_col1:
                bank_choice = st.selectbox(
                    "1. Select Bank to Inspect",
                    sorted(all_anomalies["Bank"].dropna().unique()),
                    key="forensic_bank_sel"
                )
                bank_flags = all_anomalies[all_anomalies["Bank"] == bank_choice].sort_values("Financial_Year")
                yr_choice = st.selectbox(
                    "2. Select Financial Year",
                    bank_flags["Financial_Year"].tolist(),
                    index=len(bank_flags) - 1,
                    key="forensic_yr_sel"
                )

            with f_col2:
                case_row = bank_flags[bank_flags["Financial_Year"] == yr_choice].iloc[0]
                m_cnt = int(case_row.get("Methods_Flagged", 0))
                badge_col = "#ff6b78" if m_cnt >= 3 else ("#f5c76b" if m_cnt == 2 else ("#38bdf8" if m_cnt == 1 else "#2cd49b"))
                badge_lbl = "🔴 CRITICAL OUTLIER" if m_cnt >= 3 else ("🟡 WATCHLIST ALERT" if m_cnt == 2 else ("🟢 SINGLE-MODEL MONITOR" if m_cnt == 1 else "✅ WITHIN NORMAL BOUNDS"))

                # Pull exact financial ratios for that bank-year vs sector median
                raw_match = df[(df["Bank"] == bank_choice) & (df["Financial_Year"] == yr_choice)]
                yr_peers = df[df["Financial_Year"] == yr_choice]
                diag_txt = ""
                if not raw_match.empty:
                    rm = raw_match.iloc[0]
                    diag_txt = (
                        f"ROA: <b>{rm['ROA_Percent']:.2f}%</b> (Sector Med: {yr_peers['ROA_Percent'].median():.2f}%) &nbsp;|&nbsp; "
                        f"ROE: <b>{rm['ROE_Percent']:.2f}%</b> (Sector Med: {yr_peers['ROE_Percent'].median():.2f}%) &nbsp;|&nbsp; "
                        f"Equity Mult: <b>{rm['Equity_Multiplier_Value']:.2f}x</b> (Sector Med: {yr_peers['Equity_Multiplier_Value'].median():.2f}x) &nbsp;|&nbsp; "
                        f"Borrowings/Assets: <b>{rm['Borrowings_Assets_Percent']:.2f}%</b>"
                    )

                st.markdown(
                    f'<div class="bp-card" style="border-left:4px solid {badge_col};padding:18px 22px;">'
                    f'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">'
                    f'<span style="font-size:18px;font-weight:800;color:#ffffff;">{html.escape(bank_choice)} — {html.escape(str(yr_choice))}</span>'
                    f'<span style="font-size:11px;font-weight:800;padding:4px 10px;border-radius:999px;background:rgba(255,255,255,0.06);color:{badge_col};border:1px solid {badge_col};">{badge_lbl} ({m_cnt} Models)</span>'
                    f'</div>'
                    f'<div style="font-size:13px;color:#dbece4;line-height:1.6;">{diag_txt}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )

            # Bank's 10-year flag timeline bar chart
            fig_tl = px.bar(
                bank_flags,
                x="Financial_Year",
                y="Methods_Flagged",
                color="Methods_Flagged",
                color_continuous_scale=["#2cd49b", "#f5c76b", "#ff6b78"],
                range_y=[0, max(4, int(all_anomalies["Methods_Flagged"].max()) + 1)],
                title=f"{bank_choice} | 10-Year Anomaly Flag Trajectory"
            )
            fig_tl.update_layout(coloraxis_showscale=False, xaxis_title="", yaxis_title="Models Flagging")
            st.plotly_chart(style(fig_tl, 310), use_container_width=True)

        # 4. Top 10% Priority Review Queue Table
        st.markdown("### Top 10% Priority Review Queue")
        if not top_anomalies.empty:
            styled_top = top_anomalies.copy()
            if "Methods_Flagged" in styled_top.columns:
                styled_top.insert(
                    0,
                    "Alert_Tier",
                    np.where(
                        styled_top["Methods_Flagged"] >= 3, "🔴 CRITICAL OUTLIER",
                        np.where(styled_top["Methods_Flagged"] == 2, "🟡 WATCHLIST", "🟢 MONITOR")
                    )
                )
            st.dataframe(styled_top, use_container_width=True, hide_index=True)
            st.download_button(
                "Download Top 10% Review List (CSV)",
                top_anomalies.to_csv(index=False).encode("utf-8"),
                "BankPulse_Top_10_Percent_Anomalies.csv",
                "text/csv"
            )

        st.info(
            "Governance Note: An anomaly flag indicates statistical deviation from sector norms. "
            "It is not a confirmed finding of distress, fraud, or bank failure—analyst cross-verification with Pillar-3 disclosures is required."
        )

# ============================================================
# PAGE 7 - AI ADVISORY (SCOPED INTENT ENGINE + INVESTOR PDF)
# ============================================================

elif page == "AI Advisory":

    st.markdown(
        '<div class="bp-hero-modern" style="padding:30px 28px;margin-bottom:18px;">'
        '<div class="bp-hero-kicker">BANKPULSE AI • SCOPED INTENT & INVESTOR PDF ENGINE</div>'
        '<div class="bp-hero-headline" style="font-size:32px;margin-bottom:8px;">'
        'Banking Financial Intelligence Assistant</div>'
        '<div class="bp-hero-sub" style="margin-bottom:0;">'
        'Delivers focused answers for single-metric lookups and comprehensive multi-section advisory reports '
        'across Profitability, Liquidity, Debt, Pillar-3 disclosures, anomalies, and live feeds.</div>'
        '</div>',
        unsafe_allow_html=True
    )

    OLLAMA_URL = "http://localhost:11434/api/chat"
    OLLAMA_MODEL = "llama3.1:8b"
    OLLAMA_MODEL_CHOICES = ["llama3.2:3b", "llama3.1:8b"]

    GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
    GROQ_MODEL_CHOICES = ["llama-3.1-8b-instant", "llama-3.3-70b-versatile"]
    PROVIDERS = ["Ollama (local)", "Groq (cloud)"]

    def warm_up_model(model_name):
        try:
            payload = json.dumps({
                "model": model_name,
                "messages": [{"role": "user", "content": "Reply with OK."}],
                "stream": False,
                "keep_alive": "30m",
                "options": {"temperature": 0, "num_predict": 1, "num_ctx": 512},
            }).encode("utf-8")
            request = urllib.request.Request(
                OLLAMA_URL,
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(request, timeout=45) as response:
                response.read()
        except Exception:
            pass

    def check_ollama():
        try:
            request = urllib.request.Request(
                "http://localhost:11434/api/tags",
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(request, timeout=5) as response:
                tags_data = json.loads(
                    response.read().decode("utf-8")
                )
            model_names = [
                model.get("name", "")
                for model in tags_data.get("models", [])
            ]
            chosen = next(
                (c for c in OLLAMA_MODEL_CHOICES
                 if any(n == c or n.startswith(c + ":") for n in model_names)),
                None
            )
            if chosen:
                st.session_state["ollama_model"] = chosen
            model_available = chosen is not None
            return True, model_available, model_names
        except Exception as error:
            return False, False, str(error)

    def check_ollama_cached(max_age=30):
        saved = st.session_state.get("_ollama_status")
        if saved and time.time() - saved[0] < max_age:
            return saved[1]
        result = check_ollama()
        st.session_state["_ollama_status"] = (time.time(), result)
        return result

    METRICS = {
        "roa": {
            "col": "ROA_Percent", "avg": "Average_ROA", "label": "ROA",
            "unit": "%", "patterns": [r"\broa\b", r"return on assets", r"profitability"],
        },
        "roe": {
            "col": "ROE_Percent", "avg": "Average_ROE", "label": "ROE",
            "unit": "%", "patterns": [r"\broe\b", r"return on equity"],
        },
        "npm": {
            "col": "Net_Profit_Margin_Percent", "avg": "Average_NPM", "label": "Net profit margin",
            "unit": "%", "patterns": [r"net profit margin", r"\bnpm\b", r"profit margin"],
        },
        "cash": {
            "col": "Cash_to_Assets_Percent", "avg": "Average_Cash_Ratio", "label": "Cash / total assets (liquidity)",
            "unit": "%", "patterns": [r"\bliquidity\b", r"cash ratio", r"cash to assets", r"cash / assets"],
        },
        "liquid": {
            "col": "Liquid_Assets_Percent", "avg": "Average_Liquid_Ratio", "label": "Liquid assets / total assets",
            "unit": "%", "patterns": [r"liquid assets"],
        },
        "de": {
            "col": "Debt_to_Equity_Ratio", "avg": "Average_DE", "label": "Debt-to-equity ratio",
            "unit": "x", "patterns": [r"debt[- ]to[- ]equity", r"\bd/e\b", r"\bdebt ratio\b", r"\bdebt\b"],
        },
        "em": {
            "col": "Equity_Multiplier_Value", "avg": "Average_EM", "label": "Equity multiplier",
            "unit": "x", "patterns": [r"equity multiplier", r"\bleverage", r"\bleveraged\b"],
        },
        "borrow": {
            "col": "Borrowings_Assets_Percent", "avg": "Average_Borrowings",
            "label": "Borrowings & liabilities / total assets", "unit": "%",
            "patterns": [r"borrow\w*"],
        },
        "gnpa": {
            "col": "GNPA", "avg": "Average_GNPA",
            "label": "Gross NPA (GNPA)", "unit": "%",
            "patterns": [r"\bgnpa\b", r"gross npa", r"gross non[- ]performing", r"asset quality"],
        },
        "nnpa": {
            "col": "NNPA", "avg": "Average_NNPA",
            "label": "Net NPA (NNPA)", "unit": "%",
            "patterns": [r"\bnnpa\b", r"net npa", r"net non[- ]performing"],
        },
        "pcr": {
            "col": "PCR", "avg": "Average_PCR",
            "label": "Provision Coverage Ratio (PCR)", "unit": "%",
            "patterns": [r"\bpcr\b", r"provision coverage"],
        },
        "nim": {
            "col": "NIM", "avg": "Average_NIM",
            "label": "Net Interest Margin (NIM)", "unit": "%",
            "patterns": [r"\bnim\b", r"net interest margin"],
        },
        "casa": {
            "col": "CASA_Ratio", "avg": "Average_CASA",
            "label": "CASA Ratio", "unit": "%",
            "patterns": [r"\bcasa\b"],
        },
        "lcr": {
            "col": "LCR", "avg": "Average_LCR",
            "label": "Liquidity Coverage Ratio (LCR)", "unit": "%",
            "patterns": [r"\blcr\b", r"liquidity coverage"],
        },
    }

    BANK_ALIASES = {
        "state bank of india": "SBI", "sbi": "SBI",
        "hdfc": "HDFC Bank", "icici": "ICICI Bank", "axis": "Axis Bank",
        "kotak": "Kotak", "yes bank": "Yes Bank", "idbi": "IDBI",
        "idfc": "IDFC", "indusind": "IndusInd", "federal": "Federal",
        "bandhan": "Bandhan", "au small finance": "AU Small",
        "au bank": "AU Small", "canara": "Canara", "pnb": "Punjab",
        "punjab national": "Punjab", "bank of baroda": "Baroda",
        "bob": "Baroda", "bank of india": "Bank of India",
        "boi": "Bank of India", "bank of maharashtra": "Maha",
        "bom": "Maha", "union bank": "Union", "indian bank": "Indian Bank",
        "iob": "I O B", "indian overseas": "I O B",
    }

    PUBLIC_SECTOR = {
        "SBI", "Bank of Baroda", "Bank of India", "Bank of Maha",
        "Canara Bank", "Indian Bank", "Punjab Natl.Bank",
        "Union Bank (I)", "I O B",
    }
    SMALL_FINANCE = {"AU Small Finance"}

    ANOMALY_FEATURES = [
        ("ROA_Percent", "ROA", "%"),
        ("ROE_Percent", "ROE", "%"),
        ("Equity_Multiplier_Value", "Equity multiplier", "x"),
        ("Borrowings_Assets_Percent", "Borrowings & liabilities / assets", "%"),
    ]
    TRAIN_FYS = ["FY" + str(y) for y in range(2017, 2024)]

    NUMBER_WORDS = {
        "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
        "eight": 8, "nine": 9, "ten": 10, "fifteen": 15, "twenty": 20,
    }

    def _push_chart(fig, height=340):
        fig = style(fig, height + 40)
        fig.update_layout(
            title=dict(x=0, xanchor="left", y=0.96, yanchor="top", font=dict(size=15, color="#EAF2FF")),
            legend=dict(orientation="h", x=0, xanchor="left", y=1.03, yanchor="bottom", title_text=""),
            margin=dict(l=20, r=20, t=95, b=30),
        )
        st.session_state.setdefault("_charts", []).append(fig)

    def _fmt(value, unit="%", digits=2):
        if value is None or pd.isna(value):
            return "n/a"
        return f"{value:.{digits}f}{unit}"

    def _group_of(bank):
        if bank in PUBLIC_SECTOR:
            return "Public sector"
        if bank in SMALL_FINANCE:
            return "Small finance"
        return "Private sector"

    def _period_text():
        return f"{df['Financial_Year'].min()}–{df['Financial_Year'].max()}"

    def _footer():
        return (
            "\n\n*Historical analysis of the project's "
            f"{df['Bank'].nunique()}-bank sample ({_period_text()}). "
            "Anomaly flags indicate statistical unusualness and require analyst review. Not investment advice.*"
        )

    def _md_table(headers, rows, right_from=1):
        align = ["---" if i < right_from else "---:" for i in range(len(headers))]
        lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(align) + " |"]
        for row in rows:
            lines.append("| " + " | ".join(str(c) for c in row) + " |")
        return "\n".join(lines)

    def _detect_metrics(q):
        return [key for key, meta in METRICS.items() if any(re.search(p, q) for p in meta["patterns"])]

    def _detect_banks(q):
        names = df["Bank"].dropna().astype(str).unique().tolist()
        text = q.replace("state bank of india", "sbi")
        text = re.sub(r"\b(an|the|any|every|each) indian bank\b|\bindian banks\b|\bindian banking\b", " ", text)
        found = []

        def resolve(key):
            for n in names:
                if n.lower() == key.lower():
                    return n
            for n in names:
                if key.lower() in n.lower():
                    return n
            return None

        for name in names:
            if re.search(r"(?<!\w)" + re.escape(name.lower()) + r"(?!\w)", text):
                found.append(name)
        for alias in sorted(BANK_ALIASES, key=len, reverse=True):
            if re.search(r"(?<!\w)" + re.escape(alias) + r"(?!\w)", text):
                actual = resolve(BANK_ALIASES[alias])
                if actual:
                    found.append(actual)
        return list(dict.fromkeys(found))

    def _detect_count(q, default):
        match = re.search(r"\b(?:top|bottom|first|best|worst)\s+(\d+)\b", q)
        if not match:
            match = re.search(r"\b(\d+)\s+(?:[a-z]+\s+){0,3}?(?:banks?|bank-years?|observations?)", q)
        if match:
            return max(1, min(int(match.group(1)), 200))
        for word, value in NUMBER_WORDS.items():
            if re.search(r"\b(?:top|bottom|best|worst)\s+" + word + r"\b", q):
                return value
            if re.search(r"\b" + word + r"\s+banks?\b", q):
                return value
        return default

    def _detect_standalone_year(q):
        q_no_ranges = re.sub(
            r"\b(?:fy\s*[- ]?)?20\d{2}\s*(?:[-–—]|to|through|until|and)\s*(?:fy\s*[- ]?)?20\d{2}\b",
            " ",
            q,
        )
        matches = re.findall(r"\b(?:fy\s*[- ]?)?(20\d{2})\b", q_no_ranges)
        unique_years = list(dict.fromkeys(matches))
        if len(unique_years) == 1:
            return "FY" + unique_years[0]
        return None

    def _bank_table():
        table = summary.copy()
        table["Group"] = table["Bank"].map(_group_of)
        return table

    def _baseline_scores():
        saved = st.session_state.get("_baseline_cache")
        if saved is not None:
            return saved
        train = df[df["Financial_Year"].isin(TRAIN_FYS)]
        scored = df.copy()
        scored["Flag_Count"] = 0
        scored["Mean_Abs_Z"] = 0.0
        fences = {}
        for col, _, _ in ANOMALY_FEATURES:
            q1, q3 = train[col].quantile([0.25, 0.75])
            spread = q3 - q1
            low, high = q1 - 1.5 * spread, q3 + 1.5 * spread
            median = train[col].median()
            mad = (train[col] - median).abs().median() * 1.4826
            scored[col + "_out"] = np.where(
                scored[col] > high, "above",
                np.where(scored[col] < low, "below", "")
            )
            scored["Flag_Count"] += (scored[col + "_out"] != "").astype(int)
            scored["Mean_Abs_Z"] += (
                (scored[col] - median).abs() / (mad if mad else 1)
            ) / len(ANOMALY_FEATURES)
            fences[col] = (low, high)
        scored["Adverse_Flag"] = (
            (scored["ROA_Percent_out"] == "below")
            | (scored["ROE_Percent_out"] == "below")
            | (scored["Equity_Multiplier_Value_out"] == "above")
            | (scored["Borrowings_Assets_Percent_out"] == "above")
        )
        scored = scored.sort_values(
            ["Flag_Count", "Mean_Abs_Z"], ascending=False
        ).reset_index(drop=True)
        scored["Review_Rank"] = scored.index + 1
        st.session_state["_baseline_cache"] = (scored, fences)
        return scored, fences

    def _range_text(col, low, high, unit):
        if unit == "x" and low <= 0:
            return f"up to {_fmt(high, unit)}"
        if col == "Borrowings_Assets_Percent" and high >= 100:
            return f"{_fmt(low, unit)} and above"
        return f"{_fmt(low, unit)} to {_fmt(high, unit)}"

    def _load_stock_price_data():
        if not os.path.exists(STOCK_PRICE_FILE):
            return pd.DataFrame(), "Stock-price workbook not found: " + STOCK_PRICE_FILE
        try:
            prices = pd.read_excel(STOCK_PRICE_FILE, sheet_name="Latest_Prices")
            for c in ["Latest_Available_Price", "Change_vs_Previous_Candle_Pct", "Volume"]:
                if c in prices.columns:
                    prices[c] = pd.to_numeric(prices[c], errors="coerce")
            return prices, None
        except Exception as exc:
            return pd.DataFrame(), f"Could not read stock-price workbook: {exc}"

    def _match_stock_row(prices, target_bank):
        if prices is None or prices.empty:
            return None
        tb = target_bank.lower().strip()
        exact = prices[prices["Bank"].astype(str).str.lower().str.strip() == tb]
        if not exact.empty:
            return exact.iloc[0]
        partial = prices[prices["Bank"].astype(str).str.lower().str.contains(re.escape(tb.split()[0]), na=False)]
        return partial.iloc[0] if not partial.empty else None

    def _answer_integrated_assessment(
        target_banks,
        include_news=True,
        include_full_year_table=True,
        include_anomaly=True,
        include_market=True,
        investor_name=None
    ):
        all_tab = _bank_table().sort_values("Average_ROA", ascending=False).reset_index(drop=True)
        all_tab["Sector_ROA_Rank"] = range(1, len(all_tab) + 1)

        if not target_banks or len(target_banks) >= len(all_tab):
            focus_tab = all_tab.copy()
            scope_title = f"All {len(focus_tab)} Tracked Indian Banks"
            is_full_sector = True
        else:
            focus_tab = all_tab[all_tab["Bank"].isin(target_banks)].copy()
            scope_title = ", ".join(focus_tab["Bank"].tolist())
            is_full_sector = False

        focus_names = focus_tab["Bank"].tolist()
        scored, _ = _baseline_scores()
        cutoff = max(1, int(round(len(scored) * 0.10)))
        inv_tag = f" | Prepared for: {investor_name}" if investor_name else ""

        if is_full_sector:
            plot_rank = focus_tab.iloc[::-1]
            _push_chart(px.bar(
                plot_rank, x="Average_ROA", y="Bank", orientation="h", color="Group",
                text=plot_rank["Average_ROA"].round(2),
                title=f"Full-Sector Average ROA Ranking ({_period_text()}){inv_tag}",
                labels={"Average_ROA": "Average ROA (%)", "Bank": ""},
            ), 560)
            traj_banks = focus_tab["Bank"].head(5).tolist()
        else:
            traj_banks = focus_names
            if len(focus_tab) >= 2:
                bar_comp = focus_tab.melt(
                    id_vars=["Bank"], value_vars=["Average_ROA", "Average_ROE"],
                    var_name="Indicator", value_name="Percent"
                )
                bar_comp["Indicator"] = bar_comp["Indicator"].map({
                    "Average_ROA": "10-Yr Avg ROA (%)",
                    "Average_ROE": "10-Yr Avg ROE (%)",
                })
                _push_chart(px.bar(
                    bar_comp, x="Bank", y="Percent", color="Indicator", barmode="group",
                    text=bar_comp["Percent"].round(2),
                    title=f"Decade-Average Profitability Comparison ({scope_title}){inv_tag}",
                    labels={"Percent": "Percentage (%)", "Bank": ""},
                ), 340)

        traj_df = df[df["Bank"].isin(traj_banks)].sort_values("Financial_Year")
        _push_chart(px.line(
            traj_df, x="Financial_Year", y="ROA_Percent", color="Bank", markers=True,
            title=f"Historical ROA Trajectory ({', '.join(traj_banks)}){inv_tag}",
            labels={"ROA_Percent": "ROA (%)", "Financial_Year": "Financial Year"},
        ), 340)

        if not is_full_sector:
            _push_chart(px.line(
                traj_df, x="Financial_Year", y="ROE_Percent", color="Bank", markers=True,
                title=f"Historical ROE Trajectory ({', '.join(traj_banks)}){inv_tag}",
                labels={"ROE_Percent": "ROE (%)", "Financial_Year": "Financial Year"},
            ), 340)

        avg_rows = []
        peak_trough_notes = []
        latest_roa_map = {}

        for r in focus_tab.itertuples():
            sub = df[df["Bank"] == r.Bank].sort_values("Financial_Year")
            last_row = sub.iloc[-1]
            pk = sub.loc[sub["ROA_Percent"].idxmax()]
            tr = sub.loc[sub["ROA_Percent"].idxmin()]
            latest_roa_map[r.Bank] = (last_row["Financial_Year"], last_row["ROA_Percent"], last_row["ROE_Percent"])
            avg_rows.append([
                f"#{r.Sector_ROA_Rank}", r.Bank, r.Group,
                _fmt(r.Average_ROA), _fmt(r.Average_ROE), _fmt(r.Average_NIM),
                _fmt(r.Average_GNPA), _fmt(r.Average_NNPA), _fmt(r.Average_PCR),
                _fmt(r.Average_CASA), _fmt(r.Average_LCR),
                _fmt(r.Average_DE, "x")
            ])
            peak_trough_notes.append(
                f"- **{r.Bank}** (Sector ROA Rank #{r.Sector_ROA_Rank}/20): Peak ROA "
                f"**{pk['Financial_Year']} ({_fmt(pk['ROA_Percent'])})**, "
                f"Trough ROA **{tr['Financial_Year']} ({_fmt(tr['ROA_Percent'])})**, "
                f"Latest ({last_row['Financial_Year']}): ROA **{_fmt(last_row['ROA_Percent'])}**, "
                f"NIM **{_fmt(last_row['NIM'])}**, GNPA **{_fmt(last_row['GNPA'])}**, "
                f"NNPA **{_fmt(last_row['NNPA'])}**, PCR **{_fmt(last_row['PCR'])}**, "
                f"CASA **{_fmt(last_row['CASA_Ratio'])}**, LCR **{_fmt(last_row['LCR'])}**."
            )

        header_lines = [
            "## BankPulse AI — Personalized Investor Advisory & Screening Report"
            if investor_name else
            "## BankPulse AI — Integrated Financial Advisory & Screening Report"
        ]
        if investor_name:
            header_lines.append(f"**Prepared For Investor:** {investor_name}")
        header_lines.append(
            f"**Scope:** {scope_title} | **Period:** {_period_text()} "
            f"({len(df[df['Bank'].isin(focus_names)])} bank-year records)"
        )

        sec_num = 1
        lines = header_lines + [
            "",
            f"### {sec_num}. Profitability, Liquidity & Debt Performance Summary (D4 Baseline)",
            _md_table(
                ["Sector Rank", "Bank", "Segment", "Avg ROA", "Avg ROE", "Avg NIM",
                 "Avg GNPA", "Avg NNPA", "Avg PCR", "Avg CASA", "Avg LCR", "Avg Debt/Equity"],
                avg_rows, right_from=3
            ),
            "",
        ]
        sec_num += 1
        if not is_full_sector:
            lines.extend(peak_trough_notes)
            lines.append("")

        if include_full_year_table and len(focus_names) <= 6:
            comp_df = df[df["Bank"].isin(focus_names)].sort_values(["Financial_Year", "Bank"])
            yr_rows = [
                [
                    r.Financial_Year, r.Bank,
                    _fmt(r.ROA_Percent), _fmt(r.ROE_Percent), _fmt(r.NIM),
                    _fmt(r.GNPA), _fmt(r.NNPA), _fmt(r.PCR),
                    _fmt(r.CASA_Ratio), _fmt(r.LCR), _fmt(r.Debt_to_Equity_Ratio, "x")
                ]
                for r in comp_df.itertuples()
            ]
            lines.extend([
                f"### {sec_num}. Year-by-Year Historical Trajectory ({_period_text()})",
                _md_table(
                    ["Financial Year", "Bank", "ROA", "ROE", "NIM",
                     "GNPA", "NNPA", "PCR", "CASA", "LCR", "Debt / Equity"],
                    yr_rows, right_from=2
                ),
                "",
            ])
            sec_num += 1

        anom_sub = scored[scored["Bank"].isin(focus_names)].copy()
        flagged_sub = anom_sub[anom_sub["Flag_Count"] > 0].sort_values(["Review_Rank"])
        if include_anomaly:
            lines.append(f"### {sec_num}. Early-Warning Anomaly Screening (IQR Baseline)")
            sec_num += 1
            if flagged_sub.empty:
                lines.append(
                    f"None of the {len(anom_sub)} bank-year observations for **{scope_title}** falls outside "
                    "the normal IQR range (fences fitted on FY2017–FY2023). Zero early-warning outlier flags triggered."
                )
            else:
                anom_rows = [
                    [
                        int(r.Review_Rank), r.Bank, r.Financial_Year, int(r.Flag_Count),
                        "Yes" if r.Review_Rank <= cutoff else "No",
                        _fmt(r.ROA_Percent), _fmt(r.ROE_Percent), _fmt(r.Equity_Multiplier_Value, "x")
                    ]
                    for r in flagged_sub.head(15).itertuples()
                ]
                lines.extend([
                    f"**{len(flagged_sub)} of {len(anom_sub)}** bank-year observations triggered at least one IQR outlier flag:",
                    "",
                    _md_table(
                        ["Review Rank (of 200)", "Bank", "Year", "Flags (of 4)",
                         "Top 10% Priority", "ROA", "ROE", "Equity Mult."],
                        anom_rows, right_from=3
                    ),
                    "",
                    "*Note: An anomaly flag indicates statistical deviation from the FY2017–FY2023 IQR fence—not confirmed distress.*",
                ])
            lines.append("")

        if include_market:
            prices, err = _load_stock_price_data()
            lines.append(f"### {sec_num}. Latest Available NSE Stock-Market Snapshot (D6 Feed)")
            sec_num += 1
            if err or prices.empty:
                lines.append(f"Stock-price workbook unavailable: {err}")
            else:
                p_rows = []
                fresh_count = 0
                last_candle, last_fetch = "", ""
                for b in focus_names:
                    mr = _match_stock_row(prices, b)
                    if mr is not None:
                        price_val = mr.get("Latest_Available_Price")
                        price_txt = f"INR {price_val:,.2f}" if pd.notna(price_val) else "N/A"
                        chg_val = mr.get("Change_vs_Previous_Candle_Pct")
                        chg_txt = f"{chg_val:+.2f}%" if pd.notna(chg_val) else "N/A"
                        vol_val = mr.get("Volume")
                        vol_txt = f"{int(vol_val):,}" if pd.notna(vol_val) else "N/A"
                        status_txt = str(mr.get("Data_Status", ""))
                        if status_txt.upper() == "FRESH":
                            fresh_count += 1
                        if not last_candle and pd.notna(mr.get("Last_Market_Candle_IST")):
                            last_candle = str(mr.get("Last_Market_Candle_IST"))
                        if not last_fetch and pd.notna(mr.get("Fetched_IST")):
                            last_fetch = str(mr.get("Fetched_IST"))
                        p_rows.append([b, price_txt, chg_txt, vol_txt, status_txt])
                if p_rows:
                    lines.extend([
                        _md_table(["Bank", "Latest Price", "15-min Change", "Volume", "Status"], p_rows, right_from=1),
                        "",
                        f"Fresh records: {fresh_count} of {len(p_rows)}. "
                        + (f"Latest candle: {last_candle} IST | Latest fetch: {last_fetch} IST. " if last_candle else "")
                        + "Source: Yahoo Finance via yfinance (unofficial; 15-minute candle change, not daily return).",
                    ])
            lines.append("")

        lead_roa = focus_tab.sort_values("Average_ROA", ascending=False).iloc[0]
        lead_roe = focus_tab.sort_values("Average_ROE", ascending=False).iloc[0]
        low_em = focus_tab.sort_values("Average_EM").iloc[0]
        low_bor = focus_tab.sort_values("Average_Borrowings").iloc[0]
        latest_leader = max(latest_roa_map.items(), key=lambda x: x[1][1])
        latest_roe_leader = max(latest_roa_map.items(), key=lambda x: x[1][2])

        lines.append(f"### {sec_num}. Combined Interpretation & Investor Due-Diligence Notes")
        if len(focus_names) == 1:
            b = focus_names[0]
            flag_note = (
                "Zero IQR anomaly flags triggered across all observed years."
                if flagged_sub.empty else
                f"{len(flagged_sub)} bank-year(s) flagged for analyst review against Pillar-3 disclosures."
            )
            lines.extend([
                f"- **Historical Standing:** **{b}** ranks **#{lead_roa['Sector_ROA_Rank']} of 20** in average ROA "
                f"({_fmt(lead_roa['Average_ROA'])}) with an average Debt-to-Equity of {_fmt(lead_roa['Average_DE'], 'x')} "
                f"and Cash/Assets of {_fmt(lead_roa['Average_Cash_Ratio'])}.",
                f"- **Early-Warning Status:** {flag_note}",
                "- **Pillar-3 Due-Diligence Checklist:** Cross-verify GNPA, NNPA, PCR, NIM, CASA Ratio, and LCR trends in Section 1 & 2.",
            ])
        else:
            high_lev = focus_tab[focus_tab["Average_EM"] > 15]["Bank"].tolist()
            lev_txt = ", ".join(high_lev) if high_lev else "higher-leverage peers"
            lines.extend([
                f"- **Current FY2026 Profitability Leaders:** **{latest_leader[0]}** leads FY2026 ROA at "
                f"**{_fmt(latest_leader[1][1])}** (lowest liabilities/assets at {_fmt(low_bor['Average_Borrowings'])}), "
                f"while **{latest_roe_leader[0]}** leads FY2026 ROE at **{_fmt(latest_roe_leader[1][2])}**.",
                f"- **10-Year Historical Leaders:** **{lead_roa['Bank']}** delivers the highest decade-average ROA "
                f"(**{_fmt(lead_roa['Average_ROA'])}**) and lowest equity multiplier (**{_fmt(low_em['Average_EM'], 'x')}**), "
                f"whereas **{lead_roe['Bank']}** delivers the highest decade-average ROE (**{_fmt(lead_roe['Average_ROE'])}**).",
                f"- **Capital & Leverage Watchlist:** Institutions above a 15x average equity multiplier ({lev_txt}) "
                "rely more heavily on leverage to generate ROE.",
                "- **Supervisory Governance:** Cross-check Top-10% IQR anomaly observations against GNPA, NNPA, PCR, NIM, CASA, and LCR disclosures.",
            ])

        if include_news:
            lines.extend([
                "",
                "---",
                "",
                answer_live_external_information(
                    force_refresh=True,
                    filter_banks=None if is_full_sector else focus_names
                ),
            ])

        return "\n".join(lines) + _footer()

    def _answer_anomaly_bank_year(bank, fy, investor_name=None):
        scored, fences = _baseline_scores()
        hit = scored[(scored["Bank"] == bank) & (scored["Financial_Year"] == fy)]
        if hit.empty:
            return f"I could not find **{bank} {fy}** in the dataset."
        row = hit.iloc[0]
        peers = df[df["Financial_Year"] == fy]
        cutoff = max(1, int(round(len(scored) * 0.10)))
        rows, reasons = [], []
        for col, label, unit in ANOMALY_FEATURES:
            low, high = fences[col]
            status = row[col + "_out"]
            rows.append([
                label, _fmt(row[col], unit), _fmt(peers[col].median(), unit),
                _range_text(col, low, high, unit),
                f"Outside ({status})" if status else "Within",
            ])
            if status:
                reasons.append((col, label, unit, status))

        prefix = f"**Prepared For Investor:** {investor_name}\n\n" if investor_name else ""
        lines = [
            f"{prefix}**{bank} — {fy}: anomaly review**",
            "",
            _md_table(
                ["Ratio", "Value", f"Sector median {fy}", "Normal range (FY2017–FY2023)", "Status"],
                rows,
            ),
            "",
            f"**Result:** {int(row['Flag_Count'])} of 4 ratios fall outside the normal range. "
            f"Overall review rank **{int(row['Review_Rank'])} of {len(scored)}** "
            f"({'inside' if row['Review_Rank'] <= cutoff else 'outside'} the top 10%).",
            "",
        ]
        if reasons:
            lines.append("**Why it was flagged:**")
            for col, label, unit, status in reasons:
                if col in ("ROA_Percent", "ROE_Percent") and status == "below":
                    note = "weak or negative profitability compared with the normal range"
                elif col in ("ROA_Percent", "ROE_Percent"):
                    note = "unusually high profitability, reflecting a small base or one-off items"
                elif col == "Borrowings_Assets_Percent" and status == "below":
                    note = "unusually low borrowings, often a conservative funding structure"
                elif status == "above":
                    note = "unusually high leverage or funding from borrowings"
                else:
                    note = "unusually low value"
                lines.append(
                    f"- **{label}** is {_fmt(row[col], unit)} against a sector median of "
                    f"{_fmt(peers[col].median(), unit)} — {note}."
                )
        else:
            lines.append("No single ratio is outside its normal range.")
        lines += [
            "",
            "**How to read this:** an anomaly means *unusual*, not *distressed*. Analyst review is required.",
        ]
        return "\n".join(lines) + _footer()

    def _answer_top_anomalies(count, investor_name=None):
        scored, _ = _baseline_scores()
        count = min(count, 50)
        top = scored.head(count)
        inv_tag = f" | Prepared for: {investor_name}" if investor_name else ""
        view = scored.assign(Group=np.where(scored["Review_Rank"] <= count, "Flagged (top)", "Other bank-years"))
        _push_chart(px.scatter(
            view, x="Equity_Multiplier_Value", y="ROA_Percent", color="Group",
            hover_data=["Bank", "Financial_Year"],
            title=f"ROA vs equity multiplier: flagged bank-years{inv_tag}",
            labels={"Equity_Multiplier_Value": "Equity multiplier (x)", "ROA_Percent": "ROA (%)"},
        ), 380)
        rows = [
            [
                int(r.Review_Rank), r.Bank, r.Financial_Year, int(r.Flag_Count),
                _fmt(r.ROA_Percent), _fmt(r.ROE_Percent),
                _fmt(r.Equity_Multiplier_Value, "x"), _fmt(r.Borrowings_Assets_Percent),
            ]
            for r in top.itertuples()
        ]
        prefix = f"**Prepared For Investor:** {investor_name}\n\n" if investor_name else ""
        lines = [
            f"{prefix}**Top {len(top)} most unusual bank-years (IQR baseline)**",
            "",
            _md_table(
                ["Rank", "Bank", "Year", "Flags", "ROA", "ROE", "Equity mult.", "Borrowings/assets"],
                rows, right_from=3,
            ),
        ]
        return "\n".join(lines) + _footer()

    def _answer_ranking(metric_key, ascending, count, group=None, investor_name=None):
        meta = METRICS[metric_key]
        table = _bank_table()
        if group:
            table = table[table["Group"] == group]
        table = table.sort_values(meta["avg"], ascending=ascending).reset_index(drop=True)
        count = min(count, len(table))
        top = table.head(count)
        plot = top.iloc[::-1]
        inv_tag = f" | Prepared for: {investor_name}" if investor_name else ""
        _push_chart(px.bar(
            plot, x=meta["avg"], y="Bank", orientation="h", color="Group",
            text=plot[meta["avg"]].round(2),
            title=f"Average {meta['label']} ({meta['unit']}), {_period_text()}{inv_tag}",
            labels={meta["avg"]: meta["label"]},
        ), 120 + 38 * len(plot))
        rows = [
            [
                i + 1, r.Bank, r.Group, _fmt(r.Average_ROA), _fmt(r.Average_ROE),
                _fmt(r.Average_Cash_Ratio), _fmt(r.Average_DE, "x"), _fmt(r.Average_EM, "x"),
            ]
            for i, r in enumerate(top.itertuples())
        ]
        prefix = f"**Prepared For Investor:** {investor_name}\n\n" if investor_name else ""
        grp_lbl = group.lower() + " " if group else ""
        heading = (
            f"**{count} {grp_lbl}banks with the lowest average {meta['label']} ({_period_text()})**\n\n"
            if ascending else
            f"**Top {count} {grp_lbl}banks by highest average {meta['label']} ({_period_text()})**\n\n"
        )
        return (
            prefix + heading
            + _md_table(
                ["Rank", "Bank", "Group", "Avg ROA", "Avg ROE", "Avg Cash/Assets", "Avg Debt/Equity", "Avg Equity Mult."],
                rows, right_from=3,
            )
            + _footer()
        )

    def _answer_group_comparison(investor_name=None):
        data = df.assign(Group=df["Bank"].map(_group_of))
        rows = []
        for group in ["Public sector", "Private sector", "Small finance"]:
            g = data[data["Group"] == group]
            if g.empty:
                continue
            rows.append([
                group, g["Bank"].nunique(),
                _fmt(g["ROA_Percent"].mean()), _fmt(g["ROE_Percent"].mean()),
                _fmt(g["Cash_to_Assets_Percent"].median()), _fmt(g["Debt_to_Equity_Ratio"].median(), "x"),
                _fmt(g["Equity_Multiplier_Value"].median(), "x"), _fmt(g["Borrowings_Assets_Percent"].median()),
            ])
        grp = data.groupby("Group")[["ROA_Percent", "ROE_Percent"]].mean().reset_index().melt(
            id_vars="Group", var_name="Metric", value_name="Average")
        grp["Metric"] = grp["Metric"].map({"ROA_Percent": "Average ROA (%)", "ROE_Percent": "Average ROE (%)"})
        inv_tag = f" | Prepared for: {investor_name}" if investor_name else ""
        _push_chart(px.bar(grp, x="Group", y="Average", color="Metric", barmode="group", text=grp["Average"].round(2),
                           title=f"Average ROA and ROE by bank group{inv_tag}"))
        prefix = f"**Prepared For Investor:** {investor_name}\n\n" if investor_name else ""
        return (
            f"{prefix}**Public vs private sector profitability, liquidity & leverage ({_period_text()})**\n\n"
            + _md_table(
                ["Group", "Banks", "Avg ROA", "Avg ROE", "Median Cash/Assets",
                 "Median Debt/Equity", "Median Equity Mult.", "Median Borrowings/Assets"],
                rows,
            ) + _footer()
        )

    def _answer_weaknesses(investor_name=None):
        tab = _bank_table()
        neg = tab[tab["Average_ROA"] < 0]
        lev = tab[tab["Average_EM"] > 15].sort_values("Average_EM", ascending=False)
        loss = df[df["ROA_Percent"] < 0]
        prefix = f"**Prepared For Investor:** {investor_name}\n\n" if investor_name else ""
        neg_txt = ", ".join(f"{r.Bank} ({_fmt(r.Average_ROA)})" for r in neg.itertuples()) if len(neg) else "none"
        lev_txt = ", ".join(f"{r.Bank} ({_fmt(r.Average_EM, 'x')})" for r in lev.itertuples()) if len(lev) else "none"
        weak = [
            f"1. **Loss-making years:** {len(loss)} of {len(df)} bank-years had negative ROA across {loss['Bank'].nunique()} banks.",
            f"2. **Negative average ROA:** {neg_txt}.",
            f"3. **High leverage (>15x equity multiplier):** {lev_txt}.",
        ]
        return f"{prefix}**Major financial weaknesses across the banks ({_period_text()})**\n\n" + "\n\n".join(weak) + _footer()

    def _answer_market_data_scope(target_banks=None, investor_name=None):
        prices, error = _load_stock_price_data()
        if error:
            return "## Stock-market snapshot\n\n**Stock-price data unavailable.** " + error

        prefix = f"**Prepared For Investor:** {investor_name}\n\n" if investor_name else ""
        if target_banks:
            rows = []
            fresh_count = 0
            last_candle, last_fetch = "", ""
            for b in target_banks:
                mr = _match_stock_row(prices, b)
                if mr is not None:
                    price_val = mr.get("Latest_Available_Price")
                    price_txt = f"INR {price_val:,.2f}" if pd.notna(price_val) else "N/A"
                    chg_val = mr.get("Change_vs_Previous_Candle_Pct")
                    chg_txt = f"{chg_val:+.2f}%" if pd.notna(chg_val) else "N/A"
                    vol_val = mr.get("Volume")
                    vol_txt = f"{int(vol_val):,}" if pd.notna(vol_val) else "N/A"
                    status_txt = str(mr.get("Data_Status", ""))
                    if status_txt.upper() == "FRESH":
                        fresh_count += 1
                    if not last_candle and pd.notna(mr.get("Last_Market_Candle_IST")):
                        last_candle = str(mr.get("Last_Market_Candle_IST"))
                    if not last_fetch and pd.notna(mr.get("Fetched_IST")):
                        last_fetch = str(mr.get("Fetched_IST"))
                    rows.append([b, price_txt, chg_txt, vol_txt, status_txt])
            if not rows:
                return f"{prefix}No NSE stock snapshot found for {', '.join(target_banks)}."
            scope_lbl = ", ".join(target_banks)
            meta_note = (
                f"Fresh records: {fresh_count} of {len(rows)}. "
                + (f"Latest candle: {last_candle} IST | Latest fetch: {last_fetch} IST. " if last_candle else "")
                + "Source: Yahoo Finance via yfinance (unofficial; 15-minute candle change, not daily return)."
            )
            return (
                f"{prefix}## Latest NSE Stock-Market Snapshot — {scope_lbl}\n\n"
                + _md_table(["Bank", "Latest Price", "15-min Change", "Volume", "Status"], rows, right_from=1)
                + "\n\n" + meta_note + _footer()
            )

        rows = []
        for _, r in prices.iterrows():
            price = f"INR {r['Latest_Available_Price']:,.2f}" if pd.notna(r.get("Latest_Available_Price")) else "N/A"
            change = f"{r['Change_vs_Previous_Candle_Pct']:+.2f}%" if pd.notna(r.get("Change_vs_Previous_Candle_Pct")) else "N/A"
            rows.append([r.get("Bank", ""), price, change, str(r.get("Data_Status", ""))])
        return (
            f"{prefix}## NSE Bank Stock-Market Snapshot\n\n"
            + _md_table(["Bank", "Price", "15-min change", "Status"], rows, right_from=1)
            + _footer()
        )

    def _full_grounded_context():
        tab = _bank_table()
        scored, _ = _baseline_scores()
        prices, _ = _load_stock_price_data()
        latest_fy = df["Financial_Year"].max()
        latest_df = df[df["Financial_Year"] == latest_fy].set_index("Bank")

        lines = [
            f"DATASET: {_period_text()}; {df['Bank'].nunique()} banks; {len(df)} bank-years.",
            f"SECTOR MEANS: ROA {_fmt(df['ROA_Percent'].mean())}, ROE {_fmt(df['ROE_Percent'].mean())}, "
            f"Cash/Assets {_fmt(df['Cash_to_Assets_Percent'].mean())}, Debt/Equity {_fmt(df['Debt_to_Equity_Ratio'].mean(), 'x')}",
            "\n--- 20 BANKS SUMMARY & LATEST YEAR (" + str(latest_fy) + ") ---",
        ]
        for r in tab.itertuples():
            if r.Bank in latest_df.index:
                lr = latest_df.loc[r.Bank]
                lat_str = (
                    f"{latest_fy}: ROA {_fmt(lr['ROA_Percent'])}, ROE {_fmt(lr['ROE_Percent'])}, "
                    f"NPM {_fmt(lr['Net_Profit_Margin_Percent'])}, NIM {_fmt(lr['NIM'])}, "
                    f"Cash/Assets {_fmt(lr['Cash_to_Assets_Percent'])}, Liquid/Assets {_fmt(lr['Liquid_Assets_Percent'])}, "
                    f"CASA {_fmt(lr['CASA_Ratio'])}, LCR {_fmt(lr['LCR'])}, "
                    f"D/E {_fmt(lr['Debt_to_Equity_Ratio'], 'x')}, EM {_fmt(lr['Equity_Multiplier_Value'], 'x')}, "
                    f"Borr/Assets {_fmt(lr['Borrowings_Assets_Percent'])}, "
                    f"GNPA {_fmt(lr['GNPA'])}, NNPA {_fmt(lr['NNPA'])}, PCR {_fmt(lr['PCR'])}"
                )
            else:
                lat_str = f"{latest_fy}: n/a"
            lines.append(
                f"#{r.Rank} {r.Bank} ({r.Group}) | 10-Yr Avg: ROA {_fmt(r.Average_ROA)}, ROE {_fmt(r.Average_ROE)}, "
                f"NIM {_fmt(r.Average_NIM)}, GNPA {_fmt(r.Average_GNPA)}, NNPA {_fmt(r.Average_NNPA)}, "
                f"PCR {_fmt(r.Average_PCR)}, CASA {_fmt(r.Average_CASA)}, LCR {_fmt(r.Average_LCR)}, "
                f"D/E {_fmt(r.Average_DE, 'x')} | {lat_str}"
            )

        lines.append("\n--- TOP 15 IQR ANOMALY OBSERVATIONS ---")
        for r in scored.head(15).itertuples():
            lines.append(
                f"Rank #{int(r.Review_Rank)} {r.Bank} {r.Financial_Year} | Flags: {int(r.Flag_Count)}/4 | "
                f"ROA {_fmt(r.ROA_Percent)}, ROE {_fmt(r.ROE_Percent)}, EM {_fmt(r.Equity_Multiplier_Value, 'x')}"
            )

        if prices is not None and not prices.empty:
            lines.append("\n--- LATEST NSE STOCK SNAPSHOT (D6) ---")
            for _, pr in prices.iterrows():
                p_val = f"INR {pr['Latest_Available_Price']:,.2f}" if pd.notna(pr.get("Latest_Available_Price")) else "N/A"
                lines.append(f"{pr.get('Bank', '')}: {p_val} ({pr.get('Data_Status', '')})")

        return "\n".join(lines)

    DEFINITIONS = [
        (r"\broa\b|return on assets", "**Return on Assets (ROA)** = Net Profit ÷ Total Assets × 100."),
        (r"\broe\b|return on equity", "**Return on Equity (ROE)** = Net Profit ÷ Shareholders' Equity × 100."),
        (r"equity multiplier", "**Equity Multiplier** = Total Assets ÷ Shareholders' Equity."),
        (r"debt[- ]to[- ]equity", "**Debt-to-Equity Ratio** = Total Borrowings ÷ Shareholders' Equity."),
        (r"\bgnpa\b|gross non.?performing", "**Gross NPA (GNPA)** = Gross Non-Performing Assets ÷ Gross Advances × 100."),
        (r"\bnnpa\b|net non.?performing", "**Net NPA (NNPA)** = Net Non-Performing Assets ÷ Net Advances × 100."),
        (r"\bpcr\b|provision coverage", "**Provision Coverage Ratio (PCR)** = Total Provisions Held ÷ Gross NPAs × 100."),
        (r"\bnim\b|net interest margin", "**Net Interest Margin (NIM)** = Net Interest Income ÷ Average Earning Assets × 100."),
        (r"\bcasa\b", "**CASA Ratio** = (Current Account + Savings Account Deposits) ÷ Total Deposits × 100."),
        (r"\blcr\b|liquidity coverage", "**Liquidity Coverage Ratio (LCR)** = High-Quality Liquid Assets (HQLA) ÷ Total Net Cash Outflows over 30 days × 100."),
        (r"isolation forest", "**Isolation Forest**: unsupervised anomaly detection algorithm."),
    ]

    def _parse_query_intent(q):
        banks = _detect_banks(q)
        metrics = _detect_metrics(q)
        standalone_year = _detect_standalone_year(q)
        count = _detect_count(q, 5)

        has_anomaly = bool(re.search(r"\b(anomal\w*|unusual|flagged|outlier\w*|early.?warning|alert\w*)\b", q))
        has_market = bool(re.search(r"\b(share prices?|stock prices?|market data|market snapshot|nse|live price)\b", q))
        has_news = bool(re.search(r"\b(news|headlines|rbi updates|nse announcements|bse notices|sebi updates|regulatory)\b", q))
        has_ranking = bool(re.search(r"\b(top|bottom|rank\w*|highest|lowest|best|worst)\b", q))
        has_group = bool(re.search(r"\bpublic\b", q) and re.search(r"\bprivate\b", q))
        has_all_banks = bool(re.search(
            r"\b(all 20 banks|all banks|entire sector|whole sector|full report|comprehensive|advisory report)\b", q
        ))
        has_why_or_open = bool(re.search(r"\b(how does|why did|correlation|relationship|explain how|draft a|write a|memo|thesis)\b", q))

        return {
            "banks": banks,
            "metrics": metrics,
            "standalone_year": standalone_year,
            "count": count,
            "has_anomaly": has_anomaly,
            "has_market": has_market,
            "has_news": has_news,
            "has_ranking": has_ranking,
            "has_group": has_group,
            "has_all_banks": has_all_banks,
            "has_why_or_open": has_why_or_open,
        }

    def fast_answer(question, investor_name=None):
        q = re.sub(r"\s+", " ", question.lower().strip())
        intent = _parse_query_intent(q)
        banks = intent["banks"]
        if banks:
            st.session_state["_last_banks"] = banks

        if len(banks) == 1 and intent["standalone_year"] and intent["has_anomaly"]:
            return _answer_anomaly_bank_year(banks[0], intent["standalone_year"], investor_name=investor_name)

        wants_comprehensive = bool(re.search(
            r"\b(report|advisory|comprehensive|full|everything|all|assessment|overview|profil\w*|compar\w*|strategic|recommend\w*)\b", q
        ))
        active_dimensions = sum([
            bool(intent["metrics"]),
            intent["has_anomaly"],
            intent["has_market"],
            intent["has_news"],
        ])

        if len(banks) >= 1 and not investor_name and not wants_comprehensive and active_dimensions == 1:
            if intent["has_market"]:
                return _answer_market_data_scope(banks)
            if intent["has_news"]:
                return answer_live_external_information(force_refresh=True, filter_banks=banks) + _footer()
            if intent["metrics"] and not intent["has_why_or_open"]:
                sub_df = df[df["Bank"].isin(banks)].copy()
                if intent["standalone_year"]:
                    sub_df = sub_df[sub_df["Financial_Year"] == intent["standalone_year"]]
                sub_df = sub_df.sort_values(["Bank", "Financial_Year"])
                if not sub_df.empty:
                    chosen_m = intent["metrics"]
                    hdrs = ["Bank", "Financial Year"] + [f"{METRICS[m]['label']} ({METRICS[m]['unit']})" for m in chosen_m]
                    rows = []
                    for row_it in sub_df.itertuples():
                        vals = [getattr(row_it, "Bank"), getattr(row_it, "Financial_Year")]
                        for m in chosen_m:
                            vals.append(_fmt(getattr(row_it, METRICS[m]["col"], np.nan), METRICS[m]["unit"]))
                        rows.append(vals)
                    if len(sub_df) > 1 and len(chosen_m) == 1:
                        m0 = METRICS[chosen_m[0]]
                        _push_chart(px.line(
                            sub_df, x="Financial_Year", y=m0["col"], color="Bank", markers=True,
                            title=f"{', '.join(banks)} | {m0['label']} ({m0['unit']})",
                            labels={m0["col"]: m0["label"], "Financial_Year": "Financial Year"}
                        ), 340)
                    yr_label = f" ({intent['standalone_year']})" if intent["standalone_year"] else f" ({_period_text()})"
                    return (
                        f"**{', '.join(banks)} — {', '.join(METRICS[m]['label'] for m in chosen_m)}{yr_label}**\n\n"
                        + _md_table(hdrs, rows, right_from=2)
                        + _footer()
                    )

        if len(banks) >= 1:
            include_all = wants_comprehensive or bool(investor_name) or len(banks) >= 2 or active_dimensions == 0
            return _answer_integrated_assessment(
                target_banks=banks,
                include_news=True if include_all else intent["has_news"],
                include_full_year_table=True,
                include_anomaly=True if include_all else intent["has_anomaly"],
                include_market=True if include_all else intent["has_market"],
                investor_name=investor_name
            )

        if intent["has_all_banks"] or re.search(r"\b(strategic|solutions?|recommend\w*)\b", q):
            return _answer_integrated_assessment(
                target_banks=None,
                include_news=True,
                include_full_year_table=False,
                investor_name=investor_name
            )

        if intent["has_ranking"] and (intent["has_market"] or intent["has_anomaly"] or intent["has_news"]):
            n_top = _detect_count(q, 4)
            m_key = intent["metrics"][0] if intent["metrics"] else "roa"
            asc = bool(re.search(r"\b(lowest|worst|bottom)\b", q))
            grp = "Public sector" if "public" in q else ("Private sector" if "private" in q else None)
            sub_tab = _bank_table()
            if grp:
                sub_tab = sub_tab[sub_tab["Group"] == grp]
            chosen_banks = sub_tab.sort_values(METRICS[m_key]["avg"], ascending=asc)["Bank"].head(n_top).tolist()
            return _answer_integrated_assessment(
                target_banks=chosen_banks,
                include_news=intent["has_news"],
                include_full_year_table=True,
                investor_name=investor_name
            )

        if intent["has_news"] and not intent["has_why_or_open"]:
            return answer_live_external_information(force_refresh=True)

        if intent["has_market"] and not intent["has_why_or_open"]:
            return _answer_market_data_scope(None)

        if intent["has_anomaly"] and not intent["has_why_or_open"]:
            return _answer_top_anomalies(_detect_count(q, 10), investor_name=investor_name)

        if intent["has_group"]:
            return _answer_group_comparison(investor_name=investor_name)

        if re.search(r"\bweakness\w*\b", q):
            return _answer_weaknesses(investor_name=investor_name)

        if intent["has_ranking"] and not intent["has_why_or_open"]:
            m = intent["metrics"][0] if intent["metrics"] else "roa"
            asc = bool(re.search(r"\b(lowest|worst|bottom)\b", q))
            grp = "Public sector" if "public" in q else ("Private sector" if "private" in q else None)
            return _answer_ranking(m, asc, _detect_count(q, 5), grp, investor_name=investor_name)

        if re.search(r"\b(overall|sector|summar\w*|overview)\b", q) and not intent["has_why_or_open"]:
            return _answer_integrated_assessment(
                target_banks=None, include_news=False, include_full_year_table=False, investor_name=investor_name
            )

        if len(q.split()) <= 12:
            for pattern, text in DEFINITIONS:
                if re.search(pattern, q):
                    return text

        return None

    LLM_SYSTEM_PROMPT = (
        "You are BankPulse AI, a banking financial intelligence assistant built by Jigyas Nira Borah, "
        "Chatleen Kaur, and George Thomas. Answer clearly using ONLY the supplied BankPulse dataset context. "
        "Cite exact numbers. Never invent figures or give buy/sell investment advice."
    )

    def _groq_api_key():
        key = st.session_state.get("groq_api_key", "") or os.environ.get("GROQ_API_KEY", "")
        if not key:
            try:
                key = st.secrets.get("GROQ_API_KEY", "")
            except Exception:
                key = ""
        return str(key).strip()

    def _active_provider():
        return st.session_state.get("llm_provider", PROVIDERS[0])

    def _groq_model():
        return (st.session_state.get("groq_model") or GROQ_MODEL_CHOICES[0]).strip()

    def _llm_messages(question):
        return [
            {"role": "system", "content": LLM_SYSTEM_PROMPT},
            {"role": "user", "content": "BANKPULSE DATA CONTEXT:\n" + _full_grounded_context() + "\n\nQUESTION:\n" + question},
        ]

    def _stream_ollama_raw(messages):
        payload = {
            "model": st.session_state.get("ollama_model", OLLAMA_MODEL),
            "messages": messages,
            "stream": True,
            "keep_alive": "30m",
            "options": {"temperature": 0.1, "num_ctx": 4096, "num_predict": 600},
        }
        request = urllib.request.Request(
            OLLAMA_URL, data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST",
        )
        with urllib.request.urlopen(request, timeout=120) as response:
            for raw in response:
                if not raw.strip():
                    continue
                piece = json.loads(raw.decode("utf-8"))
                token = piece.get("message", {}).get("content", "")
                if token:
                    yield token
                if piece.get("done"):
                    break

    def _stream_groq_raw(messages):
        payload = {
            "model": _groq_model(), "messages": messages,
            "temperature": 0.1, "max_tokens": 700, "stream": True,
        }
        request = urllib.request.Request(
            GROQ_URL, data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer " + _groq_api_key(),
                "Accept": "text/event-stream",
                "User-Agent": "BankPulseAI/11.0",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=60) as response:
            for raw in response:
                line = raw.decode("utf-8", errors="replace").strip()
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                try:
                    piece = json.loads(data)
                except ValueError:
                    continue
                delta = ((piece.get("choices") or [{}])[0].get("delta") or {}).get("content")
                if delta:
                    yield delta

    def _llm_stream(question):
        use_groq = _active_provider() == PROVIDERS[1]
        if use_groq and not _groq_api_key():
            yield "Groq is selected but no API key is configured. All bank and 20-bank queries still work."
            return
        if not use_groq:
            up, model_ok, _ = check_ollama_cached()
            if not (up and model_ok):
                yield (
                    "Local LLM (Ollama) is offline, so here is the deterministic 20-bank dataset summary:\n\n"
                    + _answer_integrated_assessment(target_banks=None, include_news=False, include_full_year_table=False)
                )
                return
        try:
            source = (_stream_groq_raw if use_groq else _stream_ollama_raw)(_llm_messages(question))
            for token in source:
                yield token
        except Exception as exc:
            yield f"\n\nLanguage model unavailable ({exc})."

    def _typing_stream(text, total_seconds=0.8):
        lines = text.split("\n")
        pause = min(0.015, total_seconds / max(len(lines), 1))
        for line in lines:
            yield line + "\n"
            time.sleep(pause)

    def _show_charts(charts, key_prefix):
        for i, fig in enumerate(charts):
            st.plotly_chart(fig, use_container_width=True, theme=None, key=f"{key_prefix}_{i}")

    def _md_to_html_simple(md_text):
        cleaned_md = re.sub(r"\$([^$\n]+)\$", r"\1", md_text)
        lines = cleaned_md.split("\n")
        out = []
        in_table = False
        in_list = False
        for raw in lines:
            line = raw.strip()
            if line.startswith("|") and line.endswith("|"):
                if in_list:
                    out.append("</ul>")
                    in_list = False
                cells = [c.strip() for c in line.strip("|").split("|")]
                if all(set(c) <= set("-: ") for c in cells):
                    continue
                if not in_table:
                    hdr_html = "".join(f"<th>{html.escape(c)}</th>" for c in cells)
                    out.append(f"<table><thead><tr>{hdr_html}</tr></thead><tbody>")
                    in_table = True
                else:
                    row_html = "".join(f"<td>{html.escape(c)}</td>" for c in cells)
                    out.append(f"<tr>{row_html}</tr>")
                continue
            else:
                if in_table:
                    out.append("</tbody></table>")
                    in_table = False
            if line.startswith("- ") or re.match(r"^\d+\.\s+", line):
                if not in_list:
                    out.append("<ul>")
                    in_list = True
                clean_item = re.sub(r"^(?:-\s+|\d+\.\s+)", "", line)
                item = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html.escape(clean_item))
                out.append(f"<li>{item}</li>")
                continue
            else:
                if in_list:
                    out.append("</ul>")
                    in_list = False
            if not line:
                continue
            escaped = html.escape(line)
            escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
            escaped = re.sub(r"\*(.+?)\*", r"<em>\1</em>", escaped)
            if line.startswith("#### "):
                out.append(f"<h4>{escaped[5:]}</h4>")
            elif line.startswith("### "):
                out.append(f"<h3>{escaped[4:]}</h3>")
            elif line.startswith("## "):
                out.append(f"<h2>{escaped[3:]}</h2>")
            else:
                out.append(f"<p>{escaped}</p>")
        if in_table:
            out.append("</tbody></table>")
        if in_list:
            out.append("</ul>")
        return "\n".join(out)

    def _build_advisory_html_report(chat_history, investor_name=None):
        generated_at = datetime.now().astimezone().strftime("%d %b %Y, %I:%M %p %Z")
        inv_line = ""
        if investor_name:
            inv_line = (
                f"<p style='color:#f5c76b;font-weight:700;margin-top:6px;'>"
                f"Prepared Exclusively For Investor: {html.escape(investor_name)}</p>"
            )
        sections = []
        for idx, msg in enumerate(chat_history):
            inv_msg = msg.get("investor_name") or investor_name
            role_label = (
                f"Investor Brief ({html.escape(inv_msg)})" if (msg["role"] == "user" and inv_msg)
                else ("Analyst Query" if msg["role"] == "user" else "BankPulse AI Advisory Response")
            )
            role_class = "user-block" if msg["role"] == "user" else "assistant-block"
            body_html = _md_to_html_simple(msg.get("content", ""))
            charts_html = ""
            for c_i, fig in enumerate(msg.get("charts", [])):
                inc_js = "cdn" if idx == 0 and c_i == 0 else False
                charts_html += pio.to_html(fig, full_html=False, include_plotlyjs=inc_js)
            sections.append(
                f'<div class="section {role_class}">'
                f'<div class="role-tag">{role_label}</div>'
                f'{body_html}{charts_html}</div>'
            )

        return (
            "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\"/>\n"
            "<title>BankPulse AI — Executive Advisory Report</title>\n<style>\n"
            "body { font-family: 'Segoe UI', Arial, sans-serif; background: #050908; color: #eef5f1; "
            "margin: 0; padding: 32px; line-height: 1.6; }\n"
            ".container { max-width: 1080px; margin: 0 auto; }\n"
            ".header { background: linear-gradient(135deg, #13251e, #0d1713); border: 1px solid #2cd49b; "
            "border-radius: 16px; padding: 24px 28px; margin-bottom: 24px; }\n"
            ".header h1 { margin: 0 0 6px; color: #ffffff; font-size: 26px; }\n"
            ".header p { margin: 0; color: #98aba3; font-size: 13px; }\n"
            ".section { background: #101a16; border: 1px solid rgba(56, 189, 248, 0.24); border-radius: 14px; "
            "padding: 20px 24px; margin-bottom: 18px; }\n"
            ".user-block { border-left: 4px solid #f5c76b; }\n"
            ".assistant-block { border-left: 4px solid #2cd49b; }\n"
            ".role-tag { font-size: 11px; font-weight: 700; text-transform: uppercase; "
            "letter-spacing: 1.4px; color: #2cd49b; margin-bottom: 10px; }\n"
            ".user-block .role-tag { color: #f5c76b; }\n"
            "h2 { color: #ffffff; border-bottom: 1px solid #22352d; padding-bottom: 8px; }\n"
            "h3 { color: #5eead4; margin-top: 20px; }\n"
            "h4 { color: #f5c76b; margin-top: 14px; }\n"
            "table { width: 100%; border-collapse: collapse; margin: 14px 0; background: #0c1411; }\n"
            "th { background: #172b23; color: #5eead4; text-align: left; padding: 9px 12px; "
            "border-bottom: 1px solid #2c4a3e; font-size: 13px; }\n"
            "td { padding: 8px 12px; border-bottom: 1px solid #1d3028; font-size: 13px; color: #f3f7f5; }\n"
            "tr:nth-child(even) td { background: rgba(255,255,255,0.02); }\n"
            "ul { padding-left: 20px; }\nli { margin-bottom: 8px; }\n"
            ".footer { text-align: center; color: #7a9187; font-size: 12px; margin-top: 28px; "
            "padding-top: 14px; border-top: 1px solid #22352d; }\n"
            "</style>\n</head>\n<body>\n<div class=\"container\">\n<div class=\"header\">\n"
            "<h1>✦ BankPulse AI — Investor &amp; Analyst Advisory Report</h1>\n"
            f"<p>Generated: {html.escape(generated_at)} • Coverage: {df['Bank'].nunique()} Indian Banks "
            f"({_period_text()}) • Team T01</p>\n{inv_line}\n</div>\n"
            + "".join(sections)
            + "\n<div class=\"footer\">Deterministic Python Analytics &amp; Grounded Advisory • "
            "Not investment advice.</div>\n</div>\n</body>\n</html>"
        )

    def _build_advisory_pdf_report(chat_history, investor_name=None):
        generated_at = datetime.now().astimezone().strftime("%d %b %Y, %I:%M %p %Z")

        def _clean_latin(s):
            s = re.sub(r"\*\*(.+?)\*\*", r"\1", str(s))
            s = re.sub(r"\*(.+?)\*", r"\1", s)
            s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
            for a, b in [
                ("→", "->"), ("–", "-"), ("—", "-"), ("•", "*"),
                ("✦", "*"), ("÷", "/"), ("’", "'"), ("‘", "'"),
                ("“", '"'), ("”", '"'), ("₹", "INR ")
            ]:
                s = s.replace(a, b)
            return s.encode("latin-1", errors="replace").decode("latin-1")

        plain_lines = [
            _clean_latin("BANKPULSE AI - INVESTOR & ANALYST ADVISORY REPORT"),
            _clean_latin(f"Generated: {generated_at} | Coverage: {df['Bank'].nunique()} Indian Banks ({_period_text()})"),
            _clean_latin("Capstone Team T01: Jigyas Nira Borah, Chatleen Kaur, George Thomas"),
        ]
        if investor_name:
            plain_lines.append(_clean_latin(f"Prepared Exclusively For Investor: {investor_name}"))
        plain_lines.extend(["=" * 88, ""])

        for msg in chat_history:
            inv_msg = msg.get("investor_name") or investor_name
            role_hdr = (
                f"INVESTOR BRIEF ({inv_msg})" if (msg["role"] == "user" and inv_msg)
                else ("ANALYST QUERY" if msg["role"] == "user" else "BANKPULSE AI ADVISORY RESPONSE")
            )
            plain_lines.append(_clean_latin(f"[{role_hdr}]"))
            for raw_line in msg.get("content", "").splitlines():
                stripped = raw_line.strip()
                if not stripped:
                    plain_lines.append("")
                    continue
                if stripped.startswith("|") and set(stripped.replace("|", "").strip()) <= set("-: "):
                    continue
                if stripped.startswith("|") and stripped.endswith("|"):
                    cells = [c.strip() for c in stripped.strip("|").split("|")]
                    for wrapped in textwrap.wrap(_clean_latin(" | ".join(cells)), width=92):
                        plain_lines.append(wrapped)
                else:
                    clean_ln = _clean_latin(re.sub(r"^#{1,4}\s+", "", stripped))
                    for wrapped in textwrap.wrap(clean_ln, width=90):
                        plain_lines.append(wrapped)
            plain_lines.extend(["-" * 88, ""])

        try:
            from fpdf import FPDF
            pdf = FPDF(orientation="P", unit="mm", format="A4")
            pdf.set_auto_page_break(auto=True, margin=15)
            pdf.add_page()
            pdf.set_fill_color(15, 38, 30)
            pdf.rect(0, 0, 210, 32, "F")
            pdf.set_text_color(255, 255, 255)
            pdf.set_font("Helvetica", "B", 15)
            pdf.set_xy(12, 8)
            pdf.cell(0, 8, _clean_latin("BankPulse AI - Investor & Analyst Advisory Report"), ln=True)
            pdf.set_font("Helvetica", "", 9)
            pdf.set_text_color(170, 235, 210)
            pdf.set_x(12)
            sub_hdr = f"Generated: {generated_at} | {df['Bank'].nunique()} Indian Banks ({_period_text()})"
            if investor_name:
                sub_hdr += f" | Investor: {investor_name}"
            pdf.cell(0, 6, _clean_latin(sub_hdr), ln=True)
            pdf.set_y(38)
            pdf.set_text_color(20, 30, 26)
            for ln in plain_lines[4:]:
                if ln.startswith("[") and ln.endswith("]"):
                    pdf.ln(2)
                    pdf.set_font("Helvetica", "B", 11)
                    pdf.set_text_color(12, 110, 78)
                    pdf.multi_cell(0, 6, ln)
                    pdf.set_font("Helvetica", "", 9.5)
                    pdf.set_text_color(25, 30, 28)
                elif ln.startswith("=") or ln.startswith("-"):
                    pdf.set_draw_color(190, 210, 200)
                    y_pos = pdf.get_y() + 1
                    pdf.line(12, y_pos, 198, y_pos)
                    pdf.ln(3)
                elif not ln:
                    pdf.ln(2)
                else:
                    pdf.multi_cell(0, 5, ln)
            out = pdf.output()
            return bytes(out) if isinstance(out, (bytes, bytearray)) else out.encode("latin-1", errors="replace")
        except Exception:
            pass

        lines_per_page = 52
        pages = [plain_lines[i:i + lines_per_page] for i in range(0, max(1, len(plain_lines)), lines_per_page)]
        objects = []

        def add_obj(data_bytes):
            objects.append(data_bytes)
            return len(objects)

        font_reg = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
        font_bold = add_obj(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")
        pages_id = add_obj(b"")
        page_ids = []

        def _pdf_escape(txt):
            cleaned = _clean_latin(txt)
            return cleaned.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

        for p_idx, page_lines in enumerate(pages):
            meta_txt = f"Page {p_idx + 1} of {len(pages)} | {generated_at}"
            if investor_name:
                meta_txt += f" | Investor: {investor_name}"
            ops = [
                b"0.06 0.16 0.12 rg 0 792 612 50 re f",
                b"BT /F2 13 Tf 1 1 1 rg 36 816 Td (BankPulse AI - Investor & Analyst Advisory Report) Tj ET",
                f"BT /F1 8.5 Tf 0.65 0.92 0.82 rg 36 802 Td ({_pdf_escape(meta_txt)}) Tj ET".encode("latin-1", errors="replace"),
            ]
            y = 770
            for ln in page_lines:
                safe_ln = _pdf_escape(ln[:102])
                if ln.startswith("[") and ln.endswith("]"):
                    ops.append(f"BT /F2 10 Tf 0.05 0.45 0.32 rg 36 {y} Td ({safe_ln}) Tj ET".encode("latin-1", errors="replace"))
                else:
                    ops.append(f"BT /F1 9 Tf 0.10 0.12 0.11 rg 36 {y} Td ({safe_ln}) Tj ET".encode("latin-1", errors="replace"))
                y -= 13.8
            stream_bytes = b"\n".join(ops)
            hdr = b"<< /Length " + str(len(stream_bytes)).encode() + b" >>\nstream\n"
            content_id = add_obj(hdr + stream_bytes + b"\nendstream")
            page_id = add_obj(
                f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox [0 0 612 842] "
                f"/Resources << /Font << /F1 {font_reg} 0 R /F2 {font_bold} 0 R >> >> "
                f"/Contents {content_id} 0 R >>".encode("latin-1", errors="replace")
            )
            page_ids.append(page_id)

        kids = " ".join(f"{pid} 0 R" for pid in page_ids)
        objects[pages_id - 1] = f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>".encode("latin-1", errors="replace")
        catalog_id = add_obj(f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode("latin-1", errors="replace"))

        buf = io.BytesIO()
        buf.write(b"%PDF-1.4\n")
        offsets = [0]
        for idx, obj in enumerate(objects, start=1):
            offsets.append(buf.tell())
            buf.write(f"{idx} 0 obj\n".encode("latin-1", errors="replace"))
            buf.write(obj)
            buf.write(b"\nendobj\n")
        xref_pos = buf.tell()
        buf.write(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("latin-1", errors="replace"))
        for off in offsets[1:]:
            buf.write(f"{off:010d} 00000 n \n".encode("latin-1", errors="replace"))
        buf.write(f"trailer\n<< /Size {len(objects) + 1} /Root {catalog_id} 0 R >>\nstartxref\n{xref_pos}\n%%EOF".encode("latin-1", errors="replace"))
        return buf.getvalue()

    with st.expander("📄 Upload Investor Question PDF (Auto-Extract Investor Name + Query & Generate Visual Report)", expanded=True):
        st.caption(
            "Upload a PDF prepared by an investor containing their name (e.g., 'Investor Name: Rohan Mehta') "
            "and banking question. BankPulse AI extracts both and generates charts + PDF/HTML reports."
        )
        up_col1, up_col2 = st.columns([2.2, 1.3])
        with up_col1:
            investor_pdf = st.file_uploader(
                "Upload Investor Question Brief (.pdf)",
                type=["pdf"],
                key="investor_pdf_uploader"
            )
        with up_col2:
            manual_investor_name = st.text_input(
                "Investor Name (auto-detected from PDF or edit here)",
                value=st.session_state.get("active_investor_name", ""),
                placeholder="e.g., Rohan Mehta"
            )
            if manual_investor_name.strip():
                st.session_state["active_investor_name"] = manual_investor_name.strip()

        if investor_pdf is not None:
            pdf_raw_text = extract_text_from_uploaded_pdf(investor_pdf)
            if not pdf_raw_text:
                st.warning(
                    "Could not extract selectable text from this PDF (it may be a scanned image PDF). "
                    "Please upload a text-based PDF or paste the question below."
                )
            else:
                detected_name, extracted_q = parse_investor_brief(pdf_raw_text, investor_pdf.name)
                final_investor = manual_investor_name.strip() or detected_name
                st.markdown(
                    f'<div class="bp-investor-banner">'
                    f'<div style="font-size:11px;font-weight:800;letter-spacing:1.5px;color:#f5c76b;">'
                    f'✓ INVESTOR BRIEF PARSED</div>'
                    f'<div style="font-size:15px;font-weight:700;color:#ffffff;margin-top:4px;">'
                    f'Investor: {html.escape(final_investor)}</div>'
                    f'<div style="font-size:13px;color:#dbece4;margin-top:4px;">'
                    f'<b>Extracted Question:</b> {html.escape(extracted_q)}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )
                if st.button(f"✦ Generate Personalized Analysis & Charts for {final_investor}", type="primary", use_container_width=True):
                    st.session_state["active_investor_name"] = final_investor
                    st.session_state["pending_prompt"] = extracted_q
                    st.session_state["pending_investor_name"] = final_investor
                    st.rerun()

    SUGGESTIONS = [
        "Generate the complete advisory report across all 20 banks with historical FY2017–FY2026 ratios, IQR anomalies, live NSE prices, and regulatory updates.",
        "Compare HDFC Bank, ICICI Bank, SBI, and Kotak Mahindra Bank across historical ROA/ROE, liquidity, debt-to-equity, anomaly flags, and live NSE prices.",
        "What are the top 5 banks by highest Cash / Assets liquidity ratio?",
        "What is the current stock price of SBI?",
        "Explain why Yes Bank FY2020 was flagged as unusual.",
        "Compare public sector and private sector banks on profitability, liquidity, and leverage.",
    ]

    connected, model_available, _ = check_ollama_cached()
    if (_active_provider() == PROVIDERS[0] and connected and model_available
            and not st.session_state.get("ollama_warmed")):
        st.session_state["ollama_warmed"] = True
        threading.Thread(
            target=warm_up_model,
            args=(st.session_state.get("ollama_model", OLLAMA_MODEL),),
            daemon=True,
        ).start()

    if "bankpulse_chat_history" not in st.session_state:
        st.session_state.bankpulse_chat_history = []
    history = st.session_state.bankpulse_chat_history
    current_inv = st.session_state.get("active_investor_name", "").strip() or None

    top_left, top_pdf, top_html, top_right = st.columns([3.4, 1.25, 1.25, 0.9])
    with top_left:
        inv_badge = f" · Active Investor: {current_inv}" if current_inv else ""
        st.markdown(
            f'<div class="bp-trust"><span class="bp-dot"></span>'
            f'BankPulse AI Scoped Engine ready · Profitability, Liquidity, Debt &amp; Pillar-3{html.escape(inv_badge)}</div>',
            unsafe_allow_html=True
        )
    if history:
        safe_inv = re.sub(r"[^A-Za-z0-9_-]+", "_", current_inv).strip("_") if current_inv else "Advisory"
        ts_tag = datetime.now().strftime("%Y%m%d_%H%M")
        report_pdf_bytes = _build_advisory_pdf_report(history, investor_name=current_inv)
        report_html = _build_advisory_html_report(history, investor_name=current_inv)
        with top_pdf:
            st.download_button(
                "⬇ Download PDF",
                data=report_pdf_bytes,
                file_name=f"BankPulse_AI_{safe_inv}_Report_{ts_tag}.pdf",
                mime="application/pdf",
                use_container_width=True,
                key="download_advisory_pdf_top"
            )
        with top_html:
            st.download_button(
                "⬇ Download HTML",
                data=report_html.encode("utf-8"),
                file_name=f"BankPulse_AI_{safe_inv}_Report_{ts_tag}.html",
                mime="text/html",
                use_container_width=True,
                key="download_advisory_html_top"
            )
    with top_right:
        if st.button("＋ New chat", use_container_width=True, key="new_chat_top"):
            st.session_state.bankpulse_chat_history = []
            st.session_state.pop("active_investor_name", None)
            st.rerun()

    if not history:
        with st.chat_message("assistant"):
            st.markdown(
                "Welcome to **BankPulse AI** (developed by **Jigyas Nira Borah, Chatleen Kaur, and George Thomas**). "
                "Upload an **Investor Question PDF** above or ask **any question** below across **1 bank**, "
                "**2–4+ peer banks**, or **all 20 banks**."
            )
        columns = st.columns(2)
        for index, suggestion in enumerate(SUGGESTIONS):
            if columns[index % 2].button(suggestion, key=f"suggestion_{index}", use_container_width=True):
                st.session_state["pending_prompt"] = suggestion
                st.rerun()

    for index, message in enumerate(history):
        with st.chat_message(message["role"]):
            if message["role"] == "user" and message.get("investor_name"):
                st.caption(f"📄 Investor Brief — {message['investor_name']}")
            st.markdown(message["content"])
            _show_charts(message.get("charts", []), f"history_{index}")

    prompt = st.chat_input("Ask any question across 1 bank, 2–4+ banks, or all 20 banks...")
    pending_inv = None
    if not prompt and st.session_state.get("pending_prompt"):
        prompt = st.session_state.pop("pending_prompt")
        pending_inv = st.session_state.pop("pending_investor_name", None)

    active_inv_for_turn = pending_inv or current_inv

    if prompt and prompt.strip():
        prompt = prompt.strip()
        history.append({"role": "user", "content": prompt, "investor_name": active_inv_for_turn})
        with st.chat_message("user"):
            if active_inv_for_turn:
                st.caption(f"📄 Investor Brief — {active_inv_for_turn}")
            st.markdown(prompt)

        with st.chat_message("assistant"):
            st.session_state["_charts"] = []
            instant = fast_answer(prompt, investor_name=active_inv_for_turn)
            if instant is not None:
                answer_text = st.write_stream(_typing_stream(instant))
                charts = list(st.session_state.get("_charts", []))
            else:
                answer_text = st.write_stream(_llm_stream(prompt))
                charts = []
            _show_charts(charts, f"new_{len(history)}")
            history.append({
                "role": "assistant",
                "content": answer_text,
                "charts": charts,
                "investor_name": active_inv_for_turn
            })
        st.rerun()

    if history:
        st.markdown("---")
        dl_col1, dl_col2, dl_col3, dl_col4 = st.columns([1.2, 1.5, 1.5, 1.2])
        safe_inv = re.sub(r"[^A-Za-z0-9_-]+", "_", current_inv).strip("_") if current_inv else "Advisory"
        ts_tag = datetime.now().strftime("%Y%m%d_%H%M")
        with dl_col2:
            st.download_button(
                "⬇ Download Official PDF Report (.pdf)",
                data=_build_advisory_pdf_report(history, investor_name=current_inv),
                file_name=f"BankPulse_AI_{safe_inv}_Report_{ts_tag}.pdf",
                mime="application/pdf",
                use_container_width=True,
                key="download_advisory_pdf_bottom"
            )
        with dl_col3:
            st.download_button(
                "⬇ Download Interactive HTML (.html)",
                data=_build_advisory_html_report(history, investor_name=current_inv).encode("utf-8"),
                file_name=f"BankPulse_AI_{safe_inv}_Report_{ts_tag}.html",
                mime="text/html",
                use_container_width=True,
                key="download_advisory_html_bottom"
            )

            


# ============================================================
# SECTION 9: GLOBAL FOOTER
# ============================================================

st.divider()

st.markdown(
    '<div style="text-align:center;color:#7a9187;font-size:11px;padding:12px">'
    '✦ BANKPULSE AI | KINETIC INSTITUTIONAL BANKING INTELLIGENCE PLATFORM | '
    'CREATED BY JIGYAS NIRA BORAH, CHATLEEN KAUR & GEORGE THOMAS | '
    'ANOMALY FLAGS REQUIRE ANALYST REVIEW'
    '</div>',
    unsafe_allow_html=True
)
