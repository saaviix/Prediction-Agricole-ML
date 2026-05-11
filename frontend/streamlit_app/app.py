import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime
import time
import random
import base64
from pathlib import Path

# ─────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="OrangeClim AI | Souss-Massa",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────────────────────────────────────
if "page" not in st.session_state:
    st.session_state.page = "dashboard"
if "global_messages" not in st.session_state:
    st.session_state.global_messages = [
        {"user": "Hassan M.", "role": "Agriculteur", "msg": "Bonjour ! La saison 2025 s'annonce difficile côté irrigation.", "time": "08:14", "initials": "HM"},
        {"user": "Fatima K.", "role": "Coopérative", "msg": "Des conseils sur le calendrier de récolte cette semaine ?", "time": "09:02", "initials": "FK"},
        {"user": "Youssef B.", "role": "Technicien", "msg": "⚠ Attention : hausse thermique prévue jeudi-vendredi.", "time": "09:45", "initials": "YB"},
    ]
if "ai_messages" not in st.session_state:
    st.session_state.ai_messages = []
if "notifications" not in st.session_state:
    st.session_state.notifications = [
        {"type": "warning", "icon": "⚠", "msg": "Pic 36–38°C prévu ce weekend — risque stress floraison. Vérifiez l'irrigation.", "time": "10:30", "read": False},
        {"type": "info",    "icon": "💧", "msg": "Stress hydrique modéré détecté — zone Est Souss-Massa.", "time": "09:15", "read": False},
        {"type": "success", "icon": "✓", "msg": "Rapport de prédiction semaine 19 disponible.", "time": "08:00", "read": True},
    ]
if "user_profile" not in st.session_state:
    st.session_state.user_profile = {"name": "A Sabraoui.", "role": "Agriculteur", "region": "Agadir · Navel", "parcelles": 3, "surface": "12 ha", "avatar": "AM"}
if "catalogue" not in st.session_state:
    st.session_state.catalogue = [
        {"url": "https://dynamic-media-cdn.tripadvisor.com/media/photo-o/16/aa/27/6c/agadir-ville-situee-sur.jpg?w=900&h=-1&s=1", "title": "Agadir — Vue aérienne", "desc": "Région Souss-Massa", "date": "2025-05-01"},
        {"url": "https://upload.wikimedia.org/wikipedia/commons/thumb/1/18/OrangeBloss_wb.jpg/1200px-OrangeBloss_wb.jpg", "title": "Floraison Navel", "desc": "Parcelle Nord · Saison 2025", "date": "2025-04-12"},
        {"url": "https://upload.wikimedia.org/wikipedia/commons/thumb/4/43/Oranges_and_orange_juice.jpg/1200px-Oranges_and_orange_juice.jpg", "title": "Récolte 2024", "desc": "Qualité export · calibre 3", "date": "2024-11-20"},
    ]

# ─────────────────────────────────────────────────────────────────────────────
# GLOBAL CSS — Beige / Dark Green / Professional
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@300;400;500&display=swap');

/* ── Base ── */
*, *::before, *::after { box-sizing: border-box; }

html, .stApp {
    background: #F5F0E8 !important;
    font-family: 'DM Sans', sans-serif !important;
    color: #1C2B1E !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: #1A2E22 !important;
    border-right: 1px solid #243D2C !important;
    min-width: 210px !important;
    max-width: 210px !important;
}
[data-testid="stSidebar"] * { color: #A8C5B0 !important; font-family: 'DM Sans', sans-serif !important; }
[data-testid="stSidebar"] .stButton > button {
    background: transparent !important;
    border: none !important;
    border-radius: 8px !important;
    color: #A8C5B0 !important;
    text-align: left !important;
    padding: 10px 14px !important;
    font-size: 14px !important;
    font-weight: 400 !important;
    width: 100% !important;
    transition: all 0.15s !important;
    margin-bottom: 2px !important;
    letter-spacing: 0 !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(255,255,255,0.07) !important;
    color: #E8F0E4 !important;
}

/* ── Main ── */
.main .block-container {
    padding: 0 !important;
    max-width: 100% !important;
    background: #F5F0E8 !important;
}

/* ── Topbar ── */
.topbar {
    background: #FFFFFF;
    border-bottom: 1px solid #DDD8CE;
    padding: 0 32px;
    height: 56px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    position: sticky;
    top: 0;
    z-index: 200;
}
.topbar-logo {
    display: flex;
    align-items: center;
    gap: 10px;
}
.topbar-logo .logo-icon {
    width: 32px; height: 32px;
    background: #1A2E22;
    border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    font-size: 16px;
}
.topbar-logo .logo-text {
    font-size: 15px; font-weight: 600; color: #1C2B1E; letter-spacing: 0.3px;
}
.topbar-logo .logo-sub {
    font-size: 11px; color: #8A9E8D; letter-spacing: 0.5px; margin-top: 1px;
}
.topbar-right {
    display: flex; align-items: center; gap: 16px;
}
.topbar-pill {
    background: #F5F0E8; border: 1px solid #DDD8CE;
    border-radius: 20px; padding: 5px 12px;
    font-size: 12px; color: #5A7A62;
    display: flex; align-items: center; gap: 6px;
}
.topbar-pill .dot { width: 6px; height: 6px; background: #4CAF7A; border-radius: 50%; }
.topbar-avatar {
    width: 34px; height: 34px;
    background: #1A2E22; color: #A8D4B4;
    border-radius: 50%; font-size: 12px; font-weight: 600;
    display: flex; align-items: center; justify-content: center;
}
.topbar-notif {
    position: relative; cursor: pointer;
    width: 34px; height: 34px;
    background: #F5F0E8; border: 1px solid #DDD8CE;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 15px;
}
.topbar-notif .badge {
    position: absolute; top: -2px; right: -2px;
    width: 16px; height: 16px;
    background: #E06B2A; color: white;
    border-radius: 50%; font-size: 9px; font-weight: 700;
    display: flex; align-items: center; justify-content: center;
    border: 1.5px solid white;
}

/* ── Alert banner ── */
.alert-banner {
    background: #FFF4EC; border: 1px solid #F0C498;
    border-radius: 10px; padding: 12px 18px;
    display: flex; align-items: center; justify-content: space-between;
    margin: 20px 32px 0 32px;
}
.alert-banner .alert-left { display: flex; align-items: center; gap: 10px; }
.alert-banner .alert-icon { font-size: 15px; color: #C46920; }
.alert-banner .alert-label {
    font-size: 12px; font-weight: 600; color: #C46920; text-transform: uppercase; letter-spacing: 0.5px;
}
.alert-banner .alert-text { font-size: 13px; color: #6B4520; margin-top: 1px; }
.alert-btn {
    background: #1A2E22; color: #A8D4B4;
    border: none; border-radius: 7px;
    padding: 7px 16px; font-size: 12px; font-weight: 500;
    cursor: pointer; white-space: nowrap;
}

/* ── Page header ── */
.page-header {
    padding: 28px 32px 0 32px;
    display: flex; align-items: flex-end; justify-content: space-between;
}
.page-header h1 {
    font-size: 20px; font-weight: 600; color: #1C2B1E;
    margin: 0 0 2px 0; letter-spacing: -0.2px;
}
.page-header .sub { font-size: 12px; color: #8A9E8D; letter-spacing: 0.3px; }
.page-hr { border: none; border-top: 1px solid #DDD8CE; margin: 16px 32px; }

/* ── Metric cards ── */
.metrics-row { display: flex; gap: 16px; padding: 0 32px; flex-wrap: wrap; }
.metric-card {
    flex: 1; min-width: 150px;
    background: #FFFFFF;
    border: 1px solid #DDD8CE;
    border-radius: 12px; padding: 18px 20px;
    position: relative; overflow: hidden;
}
.metric-card .mc-icon {
    width: 36px; height: 36px;
    background: #F0EBE0; border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    font-size: 18px; margin-bottom: 12px;
}
.metric-card .mc-val {
    font-size: 26px; font-weight: 600; color: #1C2B1E;
    line-height: 1; margin-bottom: 4px;
}
.metric-card .mc-label { font-size: 11px; color: #8A9E8D; text-transform: uppercase; letter-spacing: 0.8px; }
.metric-card .mc-sub { font-size: 12px; color: #5A7A62; margin-top: 4px; }
.metric-card .mc-badge-neg {
    display: inline-flex; align-items: center; gap: 3px;
    background: #FDECEA; color: #C0392B;
    border-radius: 4px; padding: 2px 6px; font-size: 11px; font-weight: 500; margin-top: 6px;
}
.metric-card .mc-badge-pos {
    display: inline-flex; align-items: center; gap: 3px;
    background: #E8F5E9; color: #2D7A40;
    border-radius: 4px; padding: 2px 6px; font-size: 11px; font-weight: 500; margin-top: 6px;
}
.metric-card .mc-badge-warn {
    display: inline-flex; align-items: center; gap: 3px;
    background: #FFF4EC; color: #C46920;
    border-radius: 4px; padding: 2px 6px; font-size: 11px; font-weight: 500; margin-top: 6px;
}

/* ── Section panels ── */
.panel {
    background: #FFFFFF;
    border: 1px solid #DDD8CE;
    border-radius: 12px; padding: 20px 22px;
    margin: 0 0 16px 0;
}
.panel-title {
    font-size: 14px; font-weight: 600; color: #1C2B1E;
    margin-bottom: 4px;
}
.panel-sub { font-size: 11px; color: #8A9E8D; margin-bottom: 16px; }

/* ── Activity cards ── */
.activity-grid { display: flex; gap: 14px; flex-wrap: wrap; }
.activity-card {
    flex: 1; min-width: 180px;
    background: #F9F6F0; border: 1px solid #E8E2D8;
    border-radius: 10px; padding: 14px 16px;
}
.activity-card .ac-meta { font-size: 11px; color: #8A9E8D; margin-bottom: 6px; }
.activity-card .ac-title { font-size: 13px; font-weight: 500; color: #1C2B1E; margin-bottom: 4px; }
.activity-card .ac-sub { font-size: 12px; color: #5A7A62; }
.activity-card .ac-icon {
    width: 28px; height: 28px; border-radius: 7px;
    display: flex; align-items: center; justify-content: center;
    font-size: 14px; margin-bottom: 8px;
}

/* ── Sidebar footer ── */
.sb-footer {
    position: fixed; bottom: 0; left: 0; width: 210px;
    background: #0F1E16;
    padding: 14px 16px;
    border-top: 1px solid #243D2C;
}
.sb-footer .sf-label { font-size: 9px; color: #5A8A6A; letter-spacing: 1.5px; text-transform: uppercase; }
.sb-footer .sf-model { font-size: 12px; color: #7AB88A; font-weight: 500; margin-top: 3px; }
.sb-footer .sf-score { font-size: 11px; color: #5A8A6A; margin-top: 1px; }

/* ── Bottom statusbar ── */
.statusbar {
    background: #1A2E22; color: #7AB88A;
    padding: 6px 32px;
    display: flex; align-items: center; justify-content: space-between;
    font-size: 11px; font-family: 'DM Mono', monospace;
    margin-top: 40px;
}
.statusbar .sb-dot { width: 6px; height: 6px; background: #4CAF7A; border-radius: 50%; display: inline-block; margin-right: 6px; }

/* ── Chat ── */
.chat-container {
    background: #F9F6F0; border: 1px solid #DDD8CE;
    border-radius: 12px; padding: 18px;
    height: 380px; overflow-y: auto;
    display: flex; flex-direction: column; gap: 14px;
    margin-bottom: 12px;
}
.chat-msg { display: flex; gap: 10px; }
.chat-avatar-sm {
    width: 30px; height: 30px; border-radius: 50%;
    background: #E8F0E4; color: #2D5A3A;
    font-size: 10px; font-weight: 600;
    display: flex; align-items: center; justify-content: center;
    flex-shrink: 0; border: 1px solid #C8DEC8;
}
.chat-meta { font-size: 11px; color: #8A9E8D; margin-bottom: 3px; }
.chat-meta .uname { color: #3A5A42; font-weight: 500; }
.chat-bubble {
    background: #FFFFFF; border: 1px solid #DDD8CE;
    border-radius: 4px 12px 12px 12px;
    padding: 9px 13px; font-size: 13px; color: #1C2B1E;
    line-height: 1.5; max-width: calc(100% - 40px);
}
.chat-msg.me { flex-direction: row-reverse; }
.chat-msg.me .chat-bubble {
    background: #1A2E22; color: #C8E4C8;
    border-color: #243D2C;
    border-radius: 12px 4px 12px 12px;
}
.chat-msg.me .chat-meta { text-align: right; }

/* ── AI chat ── */
.ai-user-bubble {
    background: #1A2E22; color: #C8E4C8;
    border-radius: 4px 14px 14px 14px;
    padding: 10px 14px; font-size: 13px;
    max-width: 72%; margin-left: auto;
    line-height: 1.5;
}
.ai-bot-bubble {
    background: #FFFFFF; border: 1px solid #DDD8CE;
    border-radius: 14px 4px 14px 14px;
    padding: 10px 14px; font-size: 13px; color: #1C2B1E;
    max-width: 80%; line-height: 1.6;
}

/* ── Catalogue ── */
.catalogue-grid { display: flex; gap: 16px; flex-wrap: wrap; }
.catalogue-card {
    width: calc(33.333% - 11px); min-width: 200px;
    background: #FFFFFF; border: 1px solid #DDD8CE;
    border-radius: 12px; overflow: hidden;
    transition: box-shadow 0.15s;
}
.catalogue-card:hover { box-shadow: 0 4px 16px rgba(0,0,0,0.08); }
.catalogue-img { width: 100%; height: 180px; object-fit: cover; display: block; }
.catalogue-info { padding: 12px 14px; }
.catalogue-info .ci-title { font-size: 13px; font-weight: 600; color: #1C2B1E; }
.catalogue-info .ci-desc { font-size: 11px; color: #8A9E8D; margin-top: 2px; }
.catalogue-info .ci-date {
    font-size: 10px; color: #A8B8A8;
    font-family: 'DM Mono', monospace; margin-top: 6px;
}
.catalogue-placeholder {
    width: 100%; height: 180px;
    background: #F0EBE0; border: 2px dashed #C8C0B4;
    display: flex; align-items: center; justify-content: center;
    flex-direction: column; gap: 8px;
    color: #8A9E8D; font-size: 13px; cursor: pointer;
}

/* ── Technician ── */
.tech-list { display: flex; flex-direction: column; gap: 10px; }
.tech-card {
    background: #FFFFFF; border: 1px solid #DDD8CE;
    border-radius: 10px; padding: 14px 16px;
    display: flex; align-items: center; gap: 14px;
}
.tech-av {
    width: 42px; height: 42px; border-radius: 50%;
    background: #E8F0E4; color: #2D5A3A;
    font-size: 13px; font-weight: 600;
    display: flex; align-items: center; justify-content: center;
    flex-shrink: 0; border: 1px solid #C8DEC8;
}
.tech-name { font-size: 14px; font-weight: 500; color: #1C2B1E; }
.tech-spec { font-size: 12px; color: #8A9E8D; margin-top: 2px; }
.tech-phone { font-size: 13px; color: #2D7A40; font-family: 'DM Mono', monospace; margin-top: 5px; }
.urgent-tag {
    background: #FDECEA; color: #C0392B;
    border-radius: 4px; padding: 2px 7px;
    font-size: 10px; font-weight: 600; margin-left: 6px;
    vertical-align: middle;
}

/* ── Profile ── */
.profile-header {
    background: linear-gradient(135deg, #1A2E22 0%, #2D5A3A 100%);
    border-radius: 14px; padding: 28px;
    text-align: center; margin-bottom: 20px;
}
.profile-av-big {
    width: 68px; height: 68px; border-radius: 50%;
    background: rgba(255,255,255,0.15);
    color: #C8E4C8; font-size: 22px; font-weight: 600;
    display: flex; align-items: center; justify-content: center;
    margin: 0 auto 14px auto;
    border: 2px solid rgba(200,228,200,0.4);
}
.profile-name { font-size: 18px; font-weight: 600; color: #E8F5E4; }
.profile-role { font-size: 12px; color: #7AB88A; letter-spacing: 0.5px; margin-top: 3px; }
.profile-stat {
    background: #FFFFFF; border: 1px solid #DDD8CE;
    border-radius: 10px; padding: 14px; text-align: center;
}
.profile-stat .ps-val { font-size: 20px; font-weight: 600; color: #1C2B1E; }
.profile-stat .ps-label { font-size: 11px; color: #8A9E8D; text-transform: uppercase; letter-spacing: 0.8px; margin-top: 3px; }

/* ── Notification items ── */
.notif-item {
    background: #FFFFFF; border: 1px solid #DDD8CE;
    border-left: 3px solid #DDD8CE;
    border-radius: 8px; padding: 12px 16px; margin-bottom: 8px;
}
.notif-item.warning { border-left-color: #E06B2A; }
.notif-item.success { border-left-color: #2D7A40; }
.notif-item.info    { border-left-color: #2D6A9A; }
.notif-item .ni-msg { font-size: 13px; color: #1C2B1E; line-height: 1.4; }
.notif-item .ni-time { font-size: 10px; color: #8A9E8D; margin-top: 4px; font-family: 'DM Mono', monospace; }
.new-badge {
    display: inline-block; background: #FFF4EC; color: #C46920;
    border-radius: 3px; padding: 1px 5px; font-size: 9px; font-weight: 700;
    margin-left: 6px; vertical-align: middle;
}

/* ── Two hero images on dashboard ── */
.hero-images {
    display: flex; gap: 16px;
    padding: 0 32px;
    margin-bottom: 0;
}
.hero-img-wrap {
    flex: 1; border-radius: 12px; overflow: hidden;
    border: 1px solid #DDD8CE; position: relative;
}
.hero-img-wrap img { width: 100%; height: 400px; object-fit: cover; display: block; }
.hero-img-wrap .hero-overlay {
    position: absolute; bottom: 0; left: 0; right: 0;
    background: linear-gradient(transparent, rgba(26,46,34,0.85));
    padding: 12px 14px;
}
.hero-overlay .ho-title { font-size: 13px; font-weight: 600; color: #E8F5E4; }
.hero-overlay .ho-sub { font-size: 11px; color: #7AB88A; margin-top: 2px; }

/* ── Streamlit overrides ── */
[data-testid="stTextInput"] input {
    background: #FFFFFF !important; border: 1px solid #DDD8CE !important;
    color: #1C2B1E !important; border-radius: 8px !important;
    font-family: 'DM Sans', sans-serif !important; font-size: 13px !important;
}
[data-testid="stTextInput"] input:focus { border-color: #2D7A40 !important; outline: none !important; }
[data-testid="stTextArea"] textarea {
    background: #FFFFFF !important; border: 1px solid #DDD8CE !important;
    color: #1C2B1E !important; border-radius: 8px !important;
    font-family: 'DM Sans', sans-serif !important;
}
[data-testid="stSelectbox"] > div {
    background: #FFFFFF !important; border: 1px solid #DDD8CE !important; color: #1C2B1E !important;
}
label { color: #5A7A62 !important; font-size: 12px !important; font-weight: 500 !important; letter-spacing: 0.3px !important; }
.stSlider label { color: #5A7A62 !important; }
.stButton > button {
    background: #1A2E22 !important; color: #C8E4C8 !important;
    border: none !important; border-radius: 8px !important;
    padding: 10px 20px !important; font-size: 13px !important;
    font-weight: 500 !important; font-family: 'DM Sans', sans-serif !important;
    transition: background 0.15s !important;
}
.stButton > button:hover { background: #243D2C !important; }
h1, h2, h3 { color: #1C2B1E !important; font-family: 'DM Sans', sans-serif !important; }
p, li { color: #3A5A42 !important; }
hr { border-color: #DDD8CE !important; }
[data-testid="stExpander"] { background: #FFFFFF !important; border: 1px solid #DDD8CE !important; border-radius: 10px !important; }
#MainMenu, footer, header { visibility: hidden !important; }
.stSpinner > div { border-top-color: #2D7A40 !important; }
[data-testid="stFileUploader"] {
    background: #FFFFFF !important; border: 1px dashed #C8C0B4 !important;
    border-radius: 10px !important; padding: 16px !important;
}
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding: 20px 16px 12px 16px;'>
        <div style='display:flex; align-items:center; gap:10px;'>
            <div style='width:32px;height:32px;background:#2D5A3A;border-radius:8px;
                        display:flex;align-items:center;justify-content:center;font-size:16px;'></div>
            <div>
                <div style='font-size:14px;font-weight:600;color:#E8F5E4;letter-spacing:0.2px;'>OrangeClim AI</div>
                <div style='font-size:10px;color:#5A8A6A;letter-spacing:0.5px;'>Intelligence Agricole</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("<div style='height:4px; border-top:1px solid #243D2C; margin:0 16px 12px 16px;'></div>", unsafe_allow_html=True)

    nav = [
        ("dashboard",     "", "Tableau de Bord"),
        ("predict",       "", "Prédiction"),
        ("ai_chat",       "", "Assistant IA"),
        ("global_chat",   "", "Agri-Chat"),
        ("technicians",   "", "Techniciens"),
        ("catalogue",     "", "Catalogue"),
        ("notifications", "", "Notifications"),
        ("profile",       "", "Mon Profil"),
    ]

    for key, icon, label in nav:
        active = st.session_state.page == key
        bg = "background: rgba(255,255,255,0.1) !important; color: #E8F5E4 !important;" if active else ""
        if st.button(f"{icon}  {label}", key=f"nav_{key}"):
            st.session_state.page = key
            st.rerun()

    st.markdown("<div style='height:80px;'></div>", unsafe_allow_html=True)

    # Sidebar footer
    st.markdown("""
    <div style='padding:14px 16px; background:#0F1E16; border-top:1px solid #243D2C; margin:0 -1px;'>
        <div style='font-size:9px;color:#5A8A6A;letter-spacing:1.5px;text-transform:uppercase;'>Modèle Actif</div>
        <div style='font-size:12px;color:#7AB88A;font-weight:500;margin-top:3px;'>XGBoost + Bi-LSTM</div>
        <div style='font-size:10px;color:#5A8A6A;margin-top:1px;'>R² = 0.892 · Souss-Massa</div>
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# TOPBAR
# ─────────────────────────────────────────────────────────────────────────────
unread = sum(1 for n in st.session_state.notifications if not n["read"])
p = st.session_state.user_profile

st.markdown(f"""
<div class='topbar'>
    <div class='topbar-logo'>
        <div class='logo-icon'></div>
        <div>
            <div class='logo-text'>OrangeClim AI</div>
            <div class='logo-sub'>INTELLIGENCE AGRICOLE</div>
        </div>
    </div>
    <div class='topbar-right'>
        <div class='topbar-pill'><div class='dot'></div> Modèle actif</div>
        <div class='topbar-pill'>🌡 24.3°C · Agadir</div>
        <div class='topbar-pill'>📶 Connecté</div>
        <div class='topbar-notif'>🔔<div class='badge'>{unread}</div></div>
        <div style='display:flex;align-items:center;gap:8px;'>
            <div class='topbar-avatar'>{p['avatar']}</div>
            <div>
                <div style='font-size:13px;font-weight:500;color:#1C2B1E;line-height:1.2;'>{p['name']}</div>
                <div style='font-size:11px;color:#8A9E8D;'>{p['region']}</div>
            </div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# PAGE: DASHBOARD
# ─────────────────────────────────────────────────────────────────────────────
if st.session_state.page == "dashboard":

    # Alert banner
    if any(not n["read"] for n in st.session_state.notifications):
        first_alert = next(n for n in st.session_state.notifications if not n["read"])
        st.markdown(f"""
        <div class='alert-banner'>
            <div class='alert-left'>
                <span class='alert-icon'>⚠</span>
                <div>
                    <div class='alert-label'>Alerte en cours</div>
                    <div class='alert-text'>{first_alert['msg']}</div>
                </div>
            </div>
            <button class='alert-btn' onclick="">Lancer prédiction →</button>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class='page-header'>
        <div>
            <h1>Tableau de Bord</h1>
            <div class='sub'>Souss-Massa · Campagne 2024–2025</div>
        </div>
        <div style='font-size:12px;color:#8A9E8D;'>
            {date}
        </div>
    </div>
    <hr class='page-hr'>
    """.format(date=datetime.now().strftime("%A %d %B %Y · %H:%M")), unsafe_allow_html=True)

    # Hero images
    st.markdown("""
    <div class='hero-images'>
        <div class='hero-img-wrap'>
            <img src='https://media.istockphoto.com/id/620995902/photo/orange-tree.jpg?s=612x612&w=0&k=20&c=5_3Bh7wmBYm5VUfx-7pwMXi7j_ONrLfVrrFCFwajUFw='
                 alt='Agadir Souss-Massa'
                 onerror="this.style.display='none'; this.parentNode.style.background='#E8F0E4'; this.parentNode.innerHTML='<div style=\'height:400px;display:flex;align-items:center;justify-content:center;color:#5A7A62;font-size:13px;\'>🍊 Agadir · Souss-Massa</div>'" />
            <div class='hero-overlay'>
                <div class='ho-title'>Agadir · Vue aérienne</div>
                <div class='ho-sub'>Région Souss-Massa</div>
            </div>
        </div>
       
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:20px;'></div>", unsafe_allow_html=True)

    # Metric cards
    st.markdown("""
    <div class='metrics-row'>
        <div class='metric-card'>
            <div class='mc-icon'></div>
            <div class='mc-val'>34.2</div>
            <div class='mc-label'>Rendement moy. hist.</div>
            <div class='mc-sub'>2000–2024 · Souss-Massa</div>
            <div class='mc-badge-pos'>+2.1%</div>
        </div>
        <div class='metric-card'>
            <div class='mc-icon'></div>
            <div class='mc-val'>31.8</div>
            <div class='mc-label'>Prédiction 2025</div>
            <div class='mc-sub'>Scénario Baseline · IC 90%</div>
            <div class='mc-badge-neg'>−7.0%</div>
        </div>
        <div class='metric-card'>
            <div class='mc-icon'></div>
            <div class='mc-val'>72%</div>
            <div class='mc-label'>Stress Hydrique</div>
            <div class='mc-sub'>Niveau extrême (BM 2022)</div>
            <div class='mc-badge-warn'>⚠ Critique</div>
        </div>
        <div class='metric-card'>
            <div class='mc-icon'>🌧</div>
            <div class='mc-val'>148</div>
            <div class='mc-label'>Précipitations YTD</div>
            <div class='mc-sub'>vs 238 mm normale (DMN)</div>
            <div class='mc-badge-neg'>−38%</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:20px;'></div>", unsafe_allow_html=True)

    # Charts + indicators
    col_chart, col_right = st.columns([2, 1])

    with col_chart:
        st.markdown("<div class='panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>Rendement Historique</div><div class='panel-sub'>Citrus sinensis · Souss-Massa (t/ha) · 2018–2024</div>", unsafe_allow_html=True)
        years = list(range(2018, 2025))
        prod = [31.2, 33.1, 35.3, 30.8, 29.2, 33.8, 31.7]
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=years, y=prod, mode='lines+markers',
            line=dict(color='#2D7A40', width=2),
            marker=dict(size=6, color='#2D7A40', line=dict(color='#FFFFFF', width=1.5)),
            fill='tozeroy', fillcolor='rgba(45,122,64,0.08)'
        ))
        fig.add_hline(y=38, line=dict(color='#C46920', width=1, dash='dot'))
        fig.update_layout(
            height=240, paper_bgcolor='#FFFFFF', plot_bgcolor='#FFFFFF',
            margin=dict(l=0, r=0, t=10, b=0), showlegend=False,
            xaxis=dict(tickfont=dict(color='#8A9E8D', size=10), gridcolor='#F0EBE0', tickvals=years),
            yaxis=dict(tickfont=dict(color='#8A9E8D', size=10), gridcolor='#F0EBE0', range=[24, 42]),
            annotations=[dict(x=2024.1, y=38.3, text="Objectif 2030", showarrow=False, font=dict(color='#C46920', size=10))]
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col_right:
        # Climate indicators panel
        st.markdown("<div class='panel'>", unsafe_allow_html=True)
        st.markdown("<div class='panel-title'>Indicateurs Mai 2025</div><div class='panel-sub'>Données temps réel · DMN</div>", unsafe_allow_html=True)

        def indicator_bar(label, val, unit, pct, color):
            return f"""
            <div style='margin-bottom:14px;'>
                <div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;'>
                    <span style='font-size:12px;color:#3A5A42;'>{label}</span>
                    <span style='font-size:13px;font-weight:600;color:#1C2B1E;'>{val} {unit}</span>
                </div>
                <div style='height:6px;background:#F0EBE0;border-radius:3px;overflow:hidden;'>
                    <div style='height:100%;width:{pct}%;background:{color};border-radius:3px;'></div>
                </div>
            </div>
            """
        st.markdown(
            indicator_bar("Température", "24.3", "°C", 60, "#E06B2A") +
            indicator_bar("Précipitations", "148", "mm", 38, "#2D6A9A") +
            indicator_bar("Humidité rel.", "62", "%", 62, "#2D7A40") +
            indicator_bar("ETo mensuel", "142", "mm", 75, "#C0392B"),
            unsafe_allow_html=True
        )

        if st.button("Lancer une prédiction", key="dash_pred_btn"):
            st.session_state.page = "predict"
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    # Recent activity
    st.markdown("<div style='padding:0 32px;'>", unsafe_allow_html=True)
    st.markdown("<div class='panel'>", unsafe_allow_html=True)
    st.markdown("<div class='panel-title'>Activité Récente</div><div class='panel-sub'>Dernières actions et alertes</div>", unsafe_allow_html=True)
    st.markdown("""
    <div class='activity-grid'>
        <div class='activity-card'>
            <div class='ac-icon' style='background:#E8F5E9;'>📊</div>
            <div class='ac-meta'>Aujourd'hui 10:52</div>
            <div class='ac-title'>Prédiction lancée</div>
            <div class='ac-sub'>Rendement 2025 : 31.8 t/ha</div>
        </div>
        <div class='activity-card'>
            <div class='ac-icon' style='background:#EEF4FF;'>🔍</div>
            <div class='ac-meta'>Hier 15:30</div>
            <div class='ac-title'>Rapport SHAP généré</div>
            <div class='ac-sub'>Top feature : Précipitations mars (−22%)</div>
        </div>
        <div class='activity-card'>
            <div class='ac-icon' style='background:#FFF4EC;'>🌡</div>
            <div class='ac-meta'>Lundi</div>
            <div class='ac-title'>Alerte température</div>
            <div class='ac-sub'>Pic 38°C — notification envoyée</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("</div></div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# PAGE: PRÉDICTION
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.page == "predict":
    st.markdown("""
    <div class='page-header'>
        <div><h1>Prédiction de Production</h1>
        <div class='sub'>Modèle XGBoost · Données climatiques · Souss-Massa</div></div>
    </div><hr class='page-hr'>
    """, unsafe_allow_html=True)

    left, right = st.columns([1, 2])
    with left:
        st.markdown("<div style='padding:0 0 0 32px;'>", unsafe_allow_html=True)
        year = st.selectbox("Année de prédiction", [2025, 2026, 2027, 2028, 2029, 2030])
        temperature = st.slider("🌡️ Température juillet (°C)", 20.0, 40.0, 27.5, 0.5)
        summer_temp = st.slider("🌡️ Température été max (°C)", 30.0, 45.0, 36.0, 0.5)
        precipitation = st.slider("🌧️ Précipitations avril (mm)", 50, 400, 180, 10)
        humidity = st.slider("💧 Humidité relative (%)", 30, 90, 55, 5)

        if precipitation < 120: s_c, s_l = "#C0392B", "Critique ⚠"
        elif precipitation < 180: s_c, s_l = "#C46920", "Modéré"
        else: s_c, s_l = "#2D7A40", "Normal ✓"
        st.markdown(f"<div style='font-size:12px;color:{s_c};font-weight:500;padding:4px 0;'>Stress hydrique : {s_l}</div>", unsafe_allow_html=True)
        predict_clicked = st.button("Lancer la prédiction", use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        if predict_clicked:
            with st.spinner("Analyse en cours..."):
                time.sleep(1.0)
                base = 34.2
                t_e = -0.4*max(0,temperature-28) if temperature>28 else 0.2*(temperature-24) if temperature>24 else -0.3*(24-temperature)
                r_e = -0.05*(150-precipitation) if precipitation<150 else 0.03*(precipitation-150) if precipitation<250 else -0.02*(precipitation-250)
                h_e = 0.02*(humidity-55)
                prod = round(base+t_e+r_e+h_e+random.uniform(-0.3,0.3),1)
                ci_lo = round(prod-1.8,1); ci_hi = round(prod+1.8,1)

            status = "Production excellente" if prod >= 38 else ("Production bonne" if prod >= 32 else "Production faible")
            status_color = "#2D7A40" if prod >= 38 else ("#C46920" if prod >= 32 else "#C0392B")

            st.markdown(f"""
            <div style='margin:0 32px 20px 0; background:#FFFFFF; border:1px solid #DDD8CE;
                        border-radius:14px; padding:28px; text-align:center;'>
                <div style='font-size:52px;font-weight:300;color:#1C2B1E;line-height:1;'>
                    {prod}<span style='font-size:20px;color:#8A9E8D;'> t/ha</span>
                </div>
                <div style='font-size:13px;font-weight:600;color:{status_color};margin-top:10px;letter-spacing:0.3px;'>{status}</div>
                <div style='font-size:11px;color:#8A9E8D;margin-top:6px;font-family:"DM Mono",monospace;'>
                    IC 90% : {ci_lo} – {ci_hi} t/ha
                </div>
            </div>
            """, unsafe_allow_html=True)

            fig_g = go.Figure(go.Indicator(
                mode="gauge+number",
                value=prod,
                number={"font":{"color":"#1C2B1E","family":"DM Sans"},"suffix":" t/ha","valueformat":".1f"},
                title={"text":"Rendement estimé","font":{"size":11,"color":"#8A9E8D"}},
                gauge={
                    "axis":{"range":[20,50],"tickcolor":"#8A9E8D","tickfont":{"color":"#8A9E8D","size":9}},
                    "bar":{"color":"#2D7A40","thickness":0.5},
                    "bgcolor":"#FFFFFF","bordercolor":"#DDD8CE",
                    "steps":[{"range":[20,30],"color":"#FDECEA"},{"range":[30,38],"color":"#FFF9F0"},{"range":[38,50],"color":"#E8F5E9"}],
                    "threshold":{"value":38,"line":{"color":"#1A2E22","width":2},"thickness":0.5}
                }
            ))
            fig_g.update_layout(height=210,paper_bgcolor='#FFFFFF',plot_bgcolor='#FFFFFF',margin=dict(l=20,r=20,t=40,b=10))
            st.plotly_chart(fig_g, use_container_width=True)
        else:
            st.markdown("""
            <div style='margin:0 32px 0 0; background:#F9F6F0; border:1px dashed #C8C0B4;
                        border-radius:12px; padding:60px; text-align:center;'>
                <div style='font-size:32px;'>🍊</div>
                <div style='font-size:13px;color:#8A9E8D;margin-top:12px;'>
                    Configurez les paramètres et lancez la prédiction
                </div>
            </div>
            """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# PAGE: AI CHAT
# ─────────────────────────────────────────────────────────────────────────────
# ─────────────────────────────────────────────────────────────────────────────
# PAGE: AI CHAT (avec GROQ - gratuit)
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.page == "ai_chat":
    st.markdown("""
    <div class='page-header'><div>
        <h1>Assistant IA</h1>
        <div class='sub'>Conseils agronomiques · Powered by Groq</div>
    </div></div><hr class='page-hr'>
    """, unsafe_allow_html=True)

    # Chat display
    chat_html = """<div style='padding:0 32px;'>
    <div style='background:#F9F6F0;border:1px solid #DDD8CE;border-radius:12px;
                height:360px;overflow-y:auto;padding:18px;
                display:flex;flex-direction:column;gap:12px;'>"""
    if not st.session_state.ai_messages:
        chat_html += """<div style='text-align:center;margin:auto;'>
            <div style='font-size:32px;'>🍊</div>
            <div style='font-size:13px;color:#8A9E8D;margin-top:10px;'>
            Posez vos questions sur l'agronomie, l'irrigation, les maladies des cultures...
            </div></div>"""
    else:
        for m in st.session_state.ai_messages:
            if m["role"]=="user":
                chat_html += f"<div style='display:flex;justify-content:flex-end;'><div class='ai-user-bubble'>{m['content']}</div></div>"
            else:
                chat_html += f"""<div style='display:flex;gap:10px;'>
                    <div style='width:28px;height:28px;background:#E8F0E4;border-radius:50%;
                                display:flex;align-items:center;justify-content:center;font-size:14px;flex-shrink:0;'>🍊</div>
                    <div class='ai-bot-bubble'>{m['content']}</div></div>"""
    chat_html += "</div></div>"
    st.markdown(chat_html, unsafe_allow_html=True)

    # Quick questions
    st.markdown("<div style='padding:10px 32px;'>", unsafe_allow_html=True)
    q_cols = st.columns(4)
    quick_qs = ["💧 Irrigation", "🌡️ Gestion chaleur", "🍊 Maladies", "📅 Calendrier"]
    quick_ans = {
        "💧 Irrigation": "Pour les orangers de Souss-Massa, appliquez 6–8 litres/arbre/jour en été via goutte-à-goutte. Réduisez de 30% en automne. Déclenchez l'irrigation quand la tension du sol dépasse 40 cbar.",
        "🌡️ Gestion chaleur": "Lors de canicules >38°C : activez l'irrigation nocturne, appliquez du kaolin (5%) comme écran solaire sur les fruits, et évitez la taille. Un stress thermique de 9h à 17h peut réduire le calibre de 15–20%.",
        "🍊 Maladies": "Surveillez principalement la gommose (Phytophthora), la tristeza (CTV) et l'alternariose. Appliquez du cuivre préventif en saison humide. Inspectez les jeunes rameaux chaque semaine.",
        "📅 Calendrier": "Récolte Navel : novembre à février. Vérifiez le ratio Brix/acidité (>8:1). La coloration seule ne suffit pas — mesurez la fermeté et le % jus. Récoltez tôt le matin pour préserver la chaîne du froid."
    }
    for i, q in enumerate(quick_qs):
        with q_cols[i]:
            if st.button(q, key=f"qq_{i}"):
                st.session_state.ai_messages.append({"role":"user","content":q})
                st.session_state.ai_messages.append({"role":"assistant","content":quick_ans.get(q,"...")})
                st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='padding:0 32px;'>", unsafe_allow_html=True)
    c1, c2 = st.columns([5, 1])
    with c1:
        q_input = st.text_input("", placeholder="Posez votre question agronomique...", label_visibility="collapsed", key="ai_inp")
    with c2:
        if st.button("Envoyer", key="ai_send"):
            if q_input.strip():
                try:
                    from groq import Groq
                    client = Groq(api_key=st.secrets["GROQ_API_KEY"])
                    st.session_state.ai_messages.append({"role":"user","content":q_input.strip()})
                    with st.spinner("L'IA analyse..."):
                        chat_completion = client.chat.completions.create(
                            messages=[
                                {"role": "system", "content": "Tu es un expert agronome spécialisé dans la culture des orangers dans la région Souss-Massa au Maroc. Réponds en français, de façon concise et pratique."},
                                *[{"role": m["role"], "content": m["content"]} for m in st.session_state.ai_messages]
                            ],
                            model="llama-3.3-70b-versatile",
                            temperature=0.5,
                            max_tokens=512,
                        )
                        reply = chat_completion.choices[0].message.content
                    st.session_state.ai_messages.append({"role":"assistant","content":reply})
                except Exception as e:
                    st.session_state.ai_messages.append({"role":"user","content":q_input.strip()})
                    st.session_state.ai_messages.append({"role":"assistant","content":f"⚠️ Erreur : {e}\n\nVérifiez que la clé API Groq est correcte dans `.streamlit/secrets.toml`."})
                st.rerun()
    if st.button("🗑 Effacer conversation", key="ai_clr"):
        st.session_state.ai_messages = []
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# PAGE: GLOBAL CHAT
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.page == "global_chat":
    st.markdown("""
    <div class='page-header'><div>
        <h1>Agri-Chat</h1>
        <div class='sub'>Espace d'échange · Communauté Souss-Massa</div>
    </div></div><hr class='page-hr'>
    """, unsafe_allow_html=True)

    st.markdown("<div style='padding:0 32px 10px 32px;font-size:11px;color:#8A9E8D;'>● 14 agriculteurs en ligne · Zone Souss-Massa</div>", unsafe_allow_html=True)

    msgs_html = "<div style='padding:0 32px;'><div class='chat-container'>"
    for msg in st.session_state.global_messages:
        is_me = msg["user"] == st.session_state.user_profile["name"]
        cls = "chat-msg me" if is_me else "chat-msg"
        msgs_html += f"""<div class='{cls}'>
            <div class='chat-avatar-sm'>{msg['initials']}</div>
            <div>
                <div class='chat-meta'><span class='uname'>{msg['user']}</span>  {msg['role']} · {msg['time']}</div>
                <div class='chat-bubble'>{msg['msg']}</div>
            </div>
        </div>"""
    msgs_html += "</div></div>"
    st.markdown(msgs_html, unsafe_allow_html=True)

    st.markdown("<div style='padding:0 32px;'>", unsafe_allow_html=True)
    c1, c2 = st.columns([5, 1])
    with c1:
        new_msg = st.text_input("", placeholder="Écrire un message à la communauté...", label_visibility="collapsed", key="gc_inp")
    with c2:
        if st.button("Envoyer", key="gc_send"):
            if new_msg.strip():
                n = st.session_state.user_profile["name"]
                initials = "".join([w[0].upper() for w in n.split()[:2]])
                st.session_state.global_messages.append({"user":n,"role":st.session_state.user_profile["role"],"msg":new_msg.strip(),"time":datetime.now().strftime("%H:%M"),"initials":initials})
                st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# PAGE: TECHNICIANS
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.page == "technicians":
    st.markdown("""
    <div class='page-header'><div>
        <h1>Techniciens</h1>
        <div class='sub'>Contacts professionnels · Numéros urgents</div>
    </div></div><hr class='page-hr'>
    """, unsafe_allow_html=True)

    st.markdown("<div style='padding:0 32px;'>", unsafe_allow_html=True)
    st.markdown("""
    <div style='background:#FDECEA;border:1px solid #F0B8B8;border-radius:10px;padding:14px 18px;margin-bottom:20px;'>
        <div style='font-size:11px;font-weight:600;color:#C0392B;text-transform:uppercase;letter-spacing:0.5px;margin-bottom:8px;'>⚠ Numéros d'urgence</div>
        <div style='display:flex;gap:32px;flex-wrap:wrap;'>
            <div><div style='font-size:11px;color:#C0392B;'>🚨 Urgence Agricole</div><div style='font-size:16px;font-weight:600;color:#A93226;font-family:"DM Mono",monospace;margin-top:2px;'>+212 528 XX XX XX</div></div>
            <div><div style='font-size:11px;color:#C0392B;'>🔥 Incendie</div><div style='font-size:16px;font-weight:600;color:#A93226;font-family:"DM Mono",monospace;margin-top:2px;'>15</div></div>
            <div><div style='font-size:11px;color:#C0392B;'>🐛 Alerte Parasites</div><div style='font-size:16px;font-weight:600;color:#A93226;font-family:"DM Mono",monospace;margin-top:2px;'>+212 528 YY YY YY</div></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    techs = [
        {"name":"  Dr saad belfaida ","initials":"KA","spec":"Agronomie · Citrus","phone":"+212 600 00","region":"Agadir","urgent":True},
        {"name":"Mme. sara azouggagh","initials":"LB","spec":"Irrigation · Ressources en eau","phone":"+212 6XX XXX XXX","region":"Tiznit","urgent":False},
        {"name":"M. mohammed annouch ","initials":"OT","spec":"Phytopathologie","phone":"+212 6XX 777 XXX","region":"Taroudant","urgent":True},
        {"name":"M. adnane sabraoui ","initials":"SN","spec":"Fertilisation · Analyse de sol","phone":"+212 6XX XXX XXX","region":"Agadir","urgent":False},
        {"name":"Mme meriem A","initials":"KI","spec":"Export · Certification GlobalG.A.P.","phone":"+212 6XX XXX XXX","region":"Inzegane","urgent":False},
        {"name":"M. Youssefi","initials":"YE","spec":"Machinisme agricole","phone":"+212 6XX XXX XXX","region":"Biougra","urgent":False},
    ]
    st.markdown("<div class='tech-list'>", unsafe_allow_html=True)
    for t in techs:
        urgent = f"<span class='urgent-tag'>URGENT</span>" if t["urgent"] else ""
        st.markdown(f"""
        <div class='tech-card'>
            <div class='tech-av'>{t['initials']}</div>
            <div style='flex:1;'>
                <div class='tech-name'>{t['name']} {urgent}</div>
                <div class='tech-spec'>{t['spec']} · {t['region']}</div>
                <div class='tech-phone'>{t['phone']}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("</div></div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# PAGE: CATALOGUE PHOTOS
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.page == "catalogue":
    st.markdown("""
    <div class='page-header'><div>
        <h1>Catalogue Photos</h1>
        <div class='sub'>Bibliothèque d'images · Parcelles · Cultures · Territoire</div>
    </div></div><hr class='page-hr'>
    """, unsafe_allow_html=True)

    st.markdown("<div style='padding:0 32px;'>", unsafe_allow_html=True)

    # Add photo form
    with st.expander("➕ Ajouter une photo au catalogue"):
        c1, c2 = st.columns(2)
        with c1:
            new_url = st.text_input("URL de l'image", placeholder="https://...")
            new_title = st.text_input("Titre", placeholder="Ex : Parcelle Nord — Floraison")
        with c2:
            new_desc = st.text_input("Description", placeholder="Ex : Saison 2025 · Calibre 3")
            uploaded = st.file_uploader("Ou importer depuis votre appareil", type=["jpg","jpeg","png","webp"])

        if st.button("Ajouter au catalogue", key="cat_add"):
            if uploaded:
                b64 = base64.b64encode(uploaded.read()).decode()
                mime = "image/jpeg" if uploaded.name.endswith(("jpg","jpeg")) else "image/png"
                url = f"data:{mime};base64,{b64}"
                st.session_state.catalogue.append({"url":url,"title":new_title or uploaded.name,"desc":new_desc or "Photo importée","date":datetime.now().strftime("%Y-%m-%d")})
                st.success("Photo ajoutée !")
                st.rerun()
            elif new_url.strip():
                st.session_state.catalogue.append({"url":new_url.strip(),"title":new_title or "Sans titre","desc":new_desc or "","date":datetime.now().strftime("%Y-%m-%d")})
                st.success("Photo ajoutée !")
                st.rerun()

    # Gallery grid
    st.markdown(f"<div style='font-size:12px;color:#8A9E8D;margin:16px 0 12px 0;'>{len(st.session_state.catalogue)} photo(s) dans le catalogue</div>", unsafe_allow_html=True)

    n = len(st.session_state.catalogue)
    cols = st.columns(3)
    for i, photo in enumerate(st.session_state.catalogue):
        with cols[i % 3]:
            st.markdown(f"""
            <div class='catalogue-card'>
                <img class='catalogue-img' src='{photo["url"]}'
                     alt='{photo["title"]}'
                     onerror="this.style.display='none';this.parentNode.querySelector('.cat-placeholder').style.display='flex';" />
                <div class='cat-placeholder' style='display:none;height:180px;background:#F0EBE0;
                     align-items:center;justify-content:center;color:#8A9E8D;font-size:13px;'>
                     Image non disponible
                </div>
                <div class='catalogue-info'>
                    <div class='ci-title'>{photo["title"]}</div>
                    <div class='ci-desc'>{photo["desc"]}</div>
                    <div class='ci-date'>{photo["date"]}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("🗑", key=f"del_photo_{i}", help="Supprimer"):
                st.session_state.catalogue.pop(i)
                st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# PAGE: NOTIFICATIONS
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.page == "notifications":
    st.markdown("""
    <div class='page-header'><div>
        <h1>Notifications</h1>
        <div class='sub'>Alertes climatiques · Système · Communauté</div>
    </div></div><hr class='page-hr'>
    """, unsafe_allow_html=True)

    st.markdown("<div style='padding:0 32px;'>", unsafe_allow_html=True)
    c1, c2 = st.columns([4, 1])
    with c2:
        if st.button("✓ Tout marquer lu", key="mark_read"):
            for n in st.session_state.notifications: n["read"] = True
            st.rerun()

    for notif in st.session_state.notifications:
        badge = f"<span class='new-badge'>NOUVEAU</span>" if not notif["read"] else ""
        st.markdown(f"""
        <div class='notif-item {notif["type"]}'>
            <div class='ni-msg'>{notif['icon']} {notif['msg']} {badge}</div>
            <div class='ni-time'>{notif['time']}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---", unsafe_allow_html=True)
    st.markdown("<div style='font-size:13px;font-weight:500;color:#1C2B1E;margin-bottom:10px;'>Ajouter une alerte manuelle</div>", unsafe_allow_html=True)
    ca, cb, cc = st.columns([3,1,1])
    with ca: nm = st.text_input("Message", placeholder="Ex: Gel prévu demain matin...", label_visibility="collapsed")
    with cb: nt = st.selectbox("Type", ["warning","info","success"], label_visibility="collapsed")
    with cc:
        if st.button("+ Ajouter", key="add_notif"):
            if nm.strip():
                icons = {"warning":"⚠","info":"ℹ","success":"✓"}
                st.session_state.notifications.insert(0,{"type":nt,"icon":icons.get(nt,"•"),"msg":nm.strip(),"time":datetime.now().strftime("%H:%M"),"read":False})
                st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# PAGE: PROFILE
# ─────────────────────────────────────────────────────────────────────────────
elif st.session_state.page == "profile":
    st.markdown("""
    <div class='page-header'><div>
        <h1>Mon Profil</h1>
        <div class='sub'>Informations personnelles · Paramètres</div>
    </div></div><hr class='page-hr'>
    """, unsafe_allow_html=True)

    st.markdown("<div style='padding:0 32px;'>", unsafe_allow_html=True)
    lp, rp = st.columns([1, 2])
    with lp:
        p = st.session_state.user_profile
        st.markdown(f"""
        <div class='profile-header'>
            <div class='profile-av-big'>{p['avatar']}</div>
            <div class='profile-name'>{p['name']}</div>
            <div class='profile-role'>{p['role']}</div>
            <div style='font-size:11px;color:#7AB88A;margin-top:4px;'>{p['region']}</div>
        </div>
        <div style='display:grid;grid-template-columns:1fr 1fr;gap:12px;'>
            <div class='profile-stat'><div class='ps-val'>{p['parcelles']}</div><div class='ps-label'>Parcelles</div></div>
            <div class='profile-stat'><div class='ps-val'>{p['surface']}</div><div class='ps-label'>Surface</div></div>
        </div>
        """, unsafe_allow_html=True)

    with rp:
        nn = st.text_input("Nom complet", value=p["name"])
        nr = st.selectbox("Rôle", ["Agriculteur","Technicien","Coopérative","Exportateur","Chercheur"],
                          index=["Agriculteur","Technicien","Coopérative","Exportateur","Chercheur"].index(p["role"]) if p["role"] in ["Agriculteur","Technicien","Coopérative","Exportateur","Chercheur"] else 0)
        nreg = st.text_input("Région", value=p["region"])
        npar = st.number_input("Parcelles", 1, 50, p["parcelles"])
        nsur = st.text_input("Surface totale", value=p["surface"])

        if st.button(" Sauvegarder", key="save_prof"):
            st.session_state.user_profile.update({"name":nn,"role":nr,"region":nreg,"parcelles":npar,"surface":nsur,"avatar":"".join([w[0].upper() for w in nn.split()[:2]])})
            st.success("Profil mis à jour.")
            st.rerun()

        st.markdown("---")
        st.markdown("<div style='font-size:13px;font-weight:500;color:#1C2B1E;margin-bottom:8px;'>Préférences notifications</div>", unsafe_allow_html=True)
        st.checkbox("🌡️ Alertes thermiques (>35°C)", value=True)
        st.checkbox("💧 Alertes stress hydrique", value=True)
        st.checkbox("🐛 Alertes parasites et maladies", value=True)
        st.checkbox("📊 Rapports hebdomadaires", value=False)
    st.markdown("</div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# STATUS BAR (footer)
# ─────────────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class='statusbar'>
    <span><span class='sb-dot'></span>OrangeClim AI v2.0</span>
    <span>Souss-Massa · Campagne 2024–2025</span>
    <span>▲ Système opérationnel</span>
    <span>{datetime.now().strftime('%H:%M')}</span>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# COPYRIGHT FOOTER
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<div style='text-align:center;padding:18px 32px 24px 32px;
            font-size:11px;color:#A8B8A0;font-family:"DM Mono",monospace;
            border-top:1px solid #DDD8CE;margin-top:8px;'>
    © 2025 OrangeClim AI · Souss-Massa · Maroc<br>
    <span style='color:#C8D8C0;'>Tous droits réservés — Sara · Saad · Abdane</span>
</div>
""", unsafe_allow_html=True)