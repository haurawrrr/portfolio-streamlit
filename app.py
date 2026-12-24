"""
Portofolio web Haura Shafiyyah (Streamlit).
Tema gelap atmosferik terinspirasi A-SPACE dengan latar foto udara pesisir.
"""

import base64
from html import escape
from pathlib import Path

import folium
import pandas as pd
import pydeck as pdk
import streamlit as st
from streamlit_folium import st_folium

from data.projects import (
    PROFILE,
    PROJECTS,
    SAMPLE_SPATIAL_POINTS,
    SKILLS,
)

st.set_page_config(
    page_title=f"{PROFILE['name']} | Cities & Mobility Portfolio",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Konstanta desain & kategori
# ---------------------------------------------------------------------------
NAV_PAGES = ["Who I am", "Work I've done", "Off the clock", "Say hello!"]
TRAIL_ORDER = ["Analisis Spasial", "Lomba", "Research", "Tugas Kuliah"]
FILTER_OPTIONS = ["Semua", "Analisis Spasial", "Lomba", "Research", "Tugas Kuliah"]
RISK_OPTIONS = ["Tinggi", "Sedang", "Rendah"]

CATEGORY_STYLE = {
    "Analisis Spasial": {
        "slug": "spasial",
        "subtitle": "GIS & Spatial Modeling",
        "dot": "#68A0E6",
        "tint": "rgba(104, 160, 230, 0.16)",
    },
    "Lomba": {
        "slug": "lomba",
        "subtitle": "Mobility Competitions",
        "dot": "#7CC6D4",
        "tint": "rgba(124, 198, 212, 0.16)",
    },
    "Research": {
        "slug": "research",
        "subtitle": "Urban & Policy Studies",
        "dot": "#8DA9F0",
        "tint": "rgba(141, 169, 240, 0.16)",
    },
    "Tugas Kuliah": {
        "slug": "tugas",
        "subtitle": "ITB Coursework",
        "dot": "#94B3D1",
        "tint": "rgba(148, 179, 209, 0.16)",
    },
}

RISK_COLORS = {"Rendah": "#5BB98B", "Sedang": "#E5A94C", "Tinggi": "#E0636D"}


@st.cache_data(show_spinner=False)
def load_bg_data_uri(mtime: float) -> str:
    bg_path = Path(__file__).parent / "assets" / "hero-bg.jpg"
    if not bg_path.exists():
        return ""
    encoded = base64.b64encode(bg_path.read_bytes()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"


_BG_PATH = Path(__file__).parent / "assets" / "hero-bg.jpg"
BG_URI = load_bg_data_uri(_BG_PATH.stat().st_mtime) if _BG_PATH.exists() else ""
BG_LAYER = (
    f"linear-gradient(180deg, #050911 0%, rgba(5, 9, 17, 0.55) 11%, rgba(5, 9, 17, 0.06) 30%, "
    f"rgba(5, 9, 17, 0.10) 68%, rgba(5, 9, 17, 0.80) 89%, #050911 100%), "
    f"linear-gradient(90deg, rgba(5, 9, 17, 0.64) 0%, rgba(5, 9, 17, 0.26) 44%, rgba(5, 9, 17, 0.0) 100%), "
    f"url('{BG_URI}')"
    if BG_URI
    else "linear-gradient(180deg, #07101E 0%, #050911 100%)"
)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Quicksand:wght@400;500;600;700&display=swap');

:root {
    --bg: #050911;
    --surface: rgba(13, 25, 41, 0.88);
    --surface-solid: #0D1929;
    --surface-hover: rgba(19, 36, 58, 0.94);
    --line: rgba(104, 160, 230, 0.22);
    --line-strong: rgba(123, 176, 242, 0.45);
    --ink: #F3F7FC;
    --muted: #A4B6CC;
    --accent: #5489CE;
    --accent-bright: #7BB0F2;
    --accent-hover: #679BE0;
    --r-sm: 12px;
    --r-md: 18px;
    --r-tag: 8px;
    --mono: 'JetBrains Mono', ui-monospace, monospace;
    --ease: cubic-bezier(0.22, 1, 0.36, 1);
}

/* Latar utama polos gelap #050911; foto udara hanya di area Hero atas halaman Who I am */
.stApp {
    background-color: var(--bg);
    color: var(--ink);
}
header[data-testid="stHeader"] { background: transparent; }
[data-testid="stHeaderActionElements"] { display: none; }

.block-container, [data-testid="stMainBlockContainer"] {
    position: relative;
    z-index: 1;
    max-width: 1220px;
    padding: 7.25rem 1.75rem 0 1.75rem;
}

/* Aksesibilitas dasar */
a, button, summary, [role="button"], [role="tab"], [data-baseweb="select"] { cursor: pointer; }
button:disabled { cursor: not-allowed; opacity: 0.5; }
a:focus-visible, button:focus-visible, summary:focus-visible, [role="tab"]:focus-visible {
    outline: 2px solid var(--accent-bright);
    outline-offset: 2px;
}

/* Gerak masuk halus */
@keyframes rise { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: translateY(0); } }
@keyframes fade { from { opacity: 0; } to { opacity: 1; } }
.rise { animation: rise 420ms var(--ease) backwards; }
.fade { animation: fade 220ms ease-out backwards; }

/* Bar atas mengambang, FIXED di viewport agar 100% tetap muncul saat di-scroll */
.st-key-topbar {
    position: fixed !important;
    top: 3.1rem !important;
    left: 50% !important;
    transform: translateX(-50%) !important;
    width: min(1164px, calc(100vw - 2.5rem)) !important;
    z-index: 9999 !important;
    background: rgba(9, 17, 29, 0.86);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(123, 176, 242, 0.28);
    border-radius: 999px;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.48);
    padding: 0.55rem 1.6rem !important;
    margin: 0 !important;
}
.st-key-topbar [data-testid="stHorizontalBlock"] {
    align-items: center !important;
    gap: 0.5rem !important;
}
.st-key-topbar [data-testid="stColumn"] > div,
.st-key-topbar [data-testid="stVerticalBlock"],
.st-key-topbar [data-testid="stElementContainer"],
.st-key-topbar [data-testid="stMarkdown"],
.st-key-topbar [data-testid="stMarkdownContainer"] {
    margin: 0 !important;
    padding-top: 0 !important;
    padding-bottom: 0 !important;
    gap: 0 !important;
}
.st-key-topbar [data-testid="stColumn"],
.st-key-topbar [data-testid="stMarkdown"],
.st-key-topbar [data-testid="stMarkdownContainer"] {
    display: flex !important;
    align-items: center !important;
}
.st-key-topbar [data-testid="stColumn"]:last-child {
    justify-content: flex-end !important;
}
.brand { display: inline-flex; align-items: center; gap: 0.65rem; margin: 0; padding: 0; line-height: 1; }
.brand-badge {
    width: 34px;
    height: 34px;
    border-radius: 50%;
    background: rgba(104, 160, 230, 0.18);
    border: 1px solid rgba(123, 176, 242, 0.35);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}
.brand-text { display: flex; align-items: center; line-height: 1; }
.brand-name { font-size: 1.08rem; font-weight: 700; color: var(--ink); letter-spacing: 0.01em; white-space: nowrap; line-height: 1; }

/* Tombol CTA kanan di navbar ramping */
.st-key-top_btn_karya button {
    min-height: 38px !important;
    height: 38px !important;
    padding: 0.35rem 1.2rem !important;
    border-radius: 999px !important;
}
.st-key-top_btn_karya button p {
    font-size: 0.875rem !important;
    line-height: 1 !important;
}

/* Jangan ubah overflow stMain agar scroll halaman tetap normal */
[data-testid="stMainBlockContainer"], [data-testid="stVerticalBlock"] {
    overflow: visible !important;
}

/* Menu navigasi tengah: 1 baris rapat, satu grup tepat di tengah */
.st-key-topnav {
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    justify-content: center !important;
    align-items: center !important;
    gap: 0.25rem !important;
    width: 100% !important;
}
.st-key-topnav > [data-testid="stElementContainer"],
.st-key-topnav [class*="st-key-nav_"] {
    width: auto !important;
    flex: 0 0 auto !important;
    margin: 0 !important;
}
.st-key-topnav .stButton > button {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    border-radius: 0 !important;
    min-height: 38px !important;
    height: 38px !important;
    padding: 0.25rem 0.75rem !important;
    margin: 0 !important;
    transform: none !important;
    width: auto !important;
}
.st-key-topnav .stButton > button p {
    font-size: 0.94rem !important;
    font-weight: 500 !important;
    color: var(--muted) !important;
    white-space: nowrap !important;
    transition: color 180ms ease-out;
}
.st-key-topnav .stButton > button:hover {
    background: transparent !important;
    box-shadow: none !important;
    transform: none !important;
}
.st-key-topnav .stButton > button:hover p { color: var(--ink) !important; }
.st-key-topnav [class*="st-key-nav_active_"] button p {
    color: var(--ink) !important;
    font-weight: 700 !important;
    text-decoration: underline !important;
    text-decoration-color: var(--accent-bright) !important;
    text-decoration-thickness: 2.5px !important;
    text-underline-offset: 7px !important;
}

/* Tombol gaya A-SPACE (biru langit tegas + outline tipis gelap) */
.stButton > button, .stDownloadButton > button, .stLinkButton > a {
    min-height: 44px;
    border-radius: 10px;
    padding: 0.55rem 1.45rem;
    font-weight: 600;
    transition: background 200ms ease-out, box-shadow 200ms ease-out, transform 200ms ease-out, border-color 200ms ease-out;
}
.stButton > button p, .stDownloadButton > button p, .stLinkButton > a p { font-weight: 600; font-size: 0.94rem; }
[data-testid="stBaseButton-primary"] {
    background: var(--accent);
    border: 1px solid rgba(123, 176, 242, 0.4);
    color: #FFFFFF;
    box-shadow: 0 6px 20px rgba(84, 137, 206, 0.28);
}
[data-testid="stBaseButton-primary"] p { color: #FFFFFF !important; }
[data-testid="stBaseButton-primary"]:hover {
    background: var(--accent-hover);
    border-color: var(--accent-bright);
    box-shadow: 0 10px 26px rgba(104, 160, 230, 0.36);
    transform: translateY(-2px);
}
[data-testid="stBaseButton-primary"]:active { transform: translateY(0); box-shadow: none; }
[data-testid="stBaseButton-secondary"], [data-testid="stBaseLinkButton-secondary"] {
    background: rgba(13, 25, 41, 0.72);
    border: 1px solid rgba(123, 176, 242, 0.38);
    color: var(--ink);
}
[data-testid="stBaseButton-secondary"] p, [data-testid="stBaseLinkButton-secondary"] p { color: var(--ink) !important; }
[data-testid="stBaseButton-secondary"]:hover, [data-testid="stBaseLinkButton-secondary"]:hover {
    background: rgba(84, 137, 206, 0.18);
    border-color: var(--accent-bright);
    transform: translateY(-1px);
}
[data-testid="stBaseButton-secondary"]:active, [data-testid="stBaseLinkButton-secondary"]:active { transform: translateY(1px); }

/* Hero */
.hero-wrap {
    padding: 2.25rem 0 1.25rem 0;
    max-width: 660px;
}
h1.hero-name {
    font-size: clamp(2.7rem, 5vw, 4.2rem) !important;
    font-weight: 700 !important;
    letter-spacing: -0.02em;
    line-height: 1.08 !important;
    color: #FFFFFF;
    text-shadow: 0 4px 24px rgba(0, 0, 0, 0.45);
    margin: 0 0 1.25rem 0 !important;
    padding: 0 !important;
}
.hero-accent { color: var(--accent-bright); }
.hero-bio {
    font-size: 1.06rem;
    line-height: 1.72;
    max-width: 56ch;
    margin: 0 0 1.75rem 0;
    color: #D2DFEE;
    text-shadow: 0 2px 12px rgba(0, 0, 0, 0.4);
}
.hero-stats {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    align-items: center;
    gap: 3.5rem;
    border-top: 1px solid rgba(123, 176, 242, 0.22);
    margin: 2.25rem 0 2.5rem 0;
    padding-top: 1.75rem;
    width: 100%;
}
.hero-stat { display: flex; flex-direction: column; align-items: center; text-align: center; gap: 0.25rem; }
.hero-stat-num {
    font-size: 2.6rem;
    font-weight: 700;
    line-height: 1.1;
    color: var(--accent-bright);
}
.hero-stat-label { font-size: 1rem; color: var(--muted); font-weight: 500; }

/* 4 Kartu Kategori di bawah Hero (gaya LEO / HI-SPEED A-SPACE) */
[class*="st-key-cat_card_"] {
    background: var(--surface);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border: 1px solid var(--line);
    border-radius: var(--r-sm);
    padding: 1.5rem 1.15rem 1.2rem 1.15rem;
    text-align: center;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.32);
    transition: transform 220ms var(--ease), border-color 220ms ease-out, background 220ms ease-out;
    animation: rise 420ms var(--ease) backwards;
}
[class*="st-key-cat_card_"]:hover {
    transform: translateY(-4px);
    border-color: var(--line-strong);
    background: var(--surface-hover);
}
.cat-card-icon {
    display: flex;
    justify-content: center;
    align-items: center;
    margin-bottom: 0.9rem;
}
.cat-card-title {
    font-size: 1.02rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    color: var(--ink);
    margin: 0 0 0.35rem 0;
}
.cat-card-count {
    font-family: var(--mono);
    font-size: 0.95rem;
    font-weight: 500;
    color: var(--accent-bright);
    margin: 0 0 0.25rem 0;
}
.cat-card-sub {
    font-size: 0.85rem;
    color: var(--muted);
    margin: 0 0 1rem 0;
}
[class*="st-key-cat_card_"] .stButton {
    display: flex;
    justify-content: center;
}
[class*="st-key-cat_card_"] .stButton > button {
    min-height: 36px;
    padding: 0.3rem 1.1rem;
    font-size: 0.84rem;
}
[class*="st-key-cat_card_"] .stButton > button p { font-size: 0.84rem; }

/* Pemisah gelombang halus A-SPACE yang mengalir mulus */
.wave-divider {
    margin: clamp(2.5rem, 5vw, 4.25rem) 0;
    overflow: hidden;
    -webkit-mask-image: linear-gradient(90deg, transparent 0%, #000 10%, #000 90%, transparent 100%);
    mask-image: linear-gradient(90deg, transparent 0%, #000 10%, #000 90%, transparent 100%);
}
.wave-divider svg { display: block; width: 100%; height: 54px; overflow: visible; }
@keyframes waveLeft {
    from { transform: translateX(0); }
    to { transform: translateX(-1200px); }
}
@keyframes waveRight {
    from { transform: translateX(-1200px); }
    to { transform: translateX(0); }
}
.wave-track-1 { animation: waveLeft 11s linear infinite; will-change: transform; }
.wave-track-2 { animation: waveRight 16s linear infinite; will-change: transform; }
.wave-track-3 { animation: waveLeft 21s linear infinite; will-change: transform; }
.trail-connector { width: 0; height: 32px; margin: 0.35rem auto; border-left: 2px dotted rgba(123, 176, 242, 0.35); }

/* Judul halaman & seksi */
h1.page-title {
    font-size: 2.3rem !important;
    font-weight: 700 !important;
    line-height: 1.15 !important;
    letter-spacing: -0.015em;
    color: var(--ink);
    margin: 1.25rem 0 0.5rem 0 !important;
    padding: 0 !important;
}
.page-lead { font-size: 1.05rem; line-height: 1.65; max-width: 64ch; color: var(--muted); margin: 0 0 1.25rem 0; }
.section-kicker {
    font-family: var(--mono);
    font-size: 0.78rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--accent-bright);
    margin: 0 0 0.35rem 0;
}
h2.section-title {
    font-size: 1.65rem !important;
    font-weight: 700 !important;
    line-height: 1.25 !important;
    color: var(--ink);
    margin: 0 0 0.45rem 0 !important;
    padding: 0 !important;
}
.section-intro { color: var(--muted); max-width: 58ch; line-height: 1.6; margin: 0 0 1.35rem 0; }
.sample-note {
    font-size: 0.875rem;
    color: var(--ink);
    background: rgba(84, 137, 206, 0.14);
    border: 1px solid rgba(123, 176, 242, 0.25);
    border-radius: var(--r-sm);
    padding: 0.65rem 0.95rem;
    margin: 0 0 1.25rem 0;
    max-width: 72ch;
}

/* Kartu karya zig-zag gelap */
[class*="st-key-proj_"] {
    background: var(--surface);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border: 1px solid var(--line);
    border-radius: var(--r-sm);
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
    padding: 1.4rem 1.6rem;
    transition: border-color 200ms ease-out, transform 200ms ease-out;
    animation: rise 420ms var(--ease) backwards;
}
[class*="st-key-proj_"]:hover { border-color: var(--line-strong); transform: translateY(-2px); }
.work-meta { display: flex; flex-wrap: wrap; align-items: center; gap: 0.45rem 0.75rem; margin-bottom: 0.65rem; }
.work-index { font-family: var(--mono); font-size: 0.8rem; color: var(--muted); }
.cat-chip {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    font-size: 0.84rem;
    font-weight: 600;
    color: var(--ink);
    border-radius: 999px;
    padding: 0.2rem 0.75rem;
}
.cat-chip::before { content: ""; width: 7px; height: 7px; border-radius: 50%; background: var(--chip-dot); flex-shrink: 0; }
.work-title {
    font-size: 1.45rem !important;
    font-weight: 700 !important;
    line-height: 1.28 !important;
    margin: 0 0 0.55rem 0 !important;
    padding: 0 !important;
    color: var(--ink);
}
.work-summary { line-height: 1.65; max-width: 62ch; margin: 0 0 0.85rem 0; color: #C5D3E4; }
.tool-row { display: flex; flex-wrap: wrap; gap: 0.4rem; }
.tool-tag {
    font-family: var(--mono);
    font-size: 0.75rem;
    color: #C7D9EE;
    background: rgba(84, 137, 206, 0.14);
    border: 1px solid rgba(123, 176, 242, 0.26);
    border-radius: var(--r-tag);
    padding: 0.18rem 0.55rem;
}
.vignette {
    background: rgba(5, 9, 17, 0.55);
    border: 1px solid rgba(104, 160, 230, 0.16);
    border-radius: var(--r-sm);
    padding: 0.5rem;
}
.vignette svg { display: block; width: 100%; height: auto; }
[data-testid="stExpander"] details { border-radius: var(--r-sm); border-color: var(--line); background: rgba(7, 14, 24, 0.7); }
[data-testid="stExpander"] summary p { font-weight: 600; color: var(--ink); }

/* Keahlian */
.skill-group { padding: 0.95rem 0; border-bottom: 1px solid rgba(104, 160, 230, 0.18); }
.skill-group:last-child { border-bottom: none; }
.skill-group-title { font-weight: 700; color: var(--ink); margin-bottom: 0.5rem; }

/* Metrik halaman peta */
[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: var(--r-sm);
    padding: 0.95rem 1.15rem;
}
[data-testid="stMetricLabel"] p { font-size: 0.875rem; font-weight: 500; color: var(--muted); }
[data-testid="stMetricValue"] { font-family: var(--mono); font-size: 1.65rem; color: var(--accent-bright); }

/* Legenda peta */
.map-legend { display: flex; flex-wrap: wrap; gap: 1rem; font-size: 0.875rem; font-weight: 500; color: var(--muted); margin: 0.65rem 0 0 0; }
.legend-item { display: inline-flex; align-items: center; gap: 0.45rem; }
.legend-dot { width: 11px; height: 11px; border-radius: 50%; border: 1.5px solid rgba(255, 255, 255, 0.7); }

/* Skeleton loading */
.skeleton-stack { display: grid; gap: 0.75rem; margin-bottom: 1rem; }
.skeleton { position: relative; overflow: hidden; background: rgba(13, 25, 41, 0.85); border-radius: var(--r-sm); }
.skeleton::after {
    content: "";
    position: absolute;
    inset: 0;
    transform: translateX(-100%);
    background: linear-gradient(90deg, transparent, rgba(123, 176, 242, 0.15), transparent);
    animation: shimmer 1.2s ease-in-out infinite;
}
@keyframes shimmer { to { transform: translateX(100%); } }

/* Empty state */
[class*="st-key-empty_"] {
    align-items: center;
    text-align: center;
    background: var(--surface);
    border: 1px dashed var(--line-strong);
    border-radius: var(--r-md);
    padding: 2rem 1.5rem;
    animation: rise 420ms var(--ease) backwards;
}
[class*="st-key-empty_"] .stButton, [class*="st-key-empty_"] .stLinkButton { display: flex; justify-content: center; }
.empty-icon svg { width: 76px; height: 76px; margin: 0 auto; display: block; }
h3.empty-title { font-size: 1.25rem !important; font-weight: 700 !important; color: var(--ink); margin: 0.6rem 0 0.3rem 0 !important; padding: 0 !important; }
.empty-body { color: var(--muted); max-width: 48ch; margin: 0 auto 0.65rem auto; line-height: 1.6; }

/* Kartu Off the clock */
[class*="st-key-off_card_"] {
    background: var(--surface);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border: 1px solid var(--line);
    border-radius: var(--r-sm);
    padding: 1.45rem 1.5rem;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.28);
    animation: rise 420ms var(--ease) backwards;
}
.off-card-kicker {
    font-family: var(--mono);
    font-size: 0.74rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--accent-bright);
    margin: 0 0 0.4rem 0;
}
.off-card-title {
    font-size: 1.2rem;
    font-weight: 700;
    color: var(--ink);
    margin: 0 0 0.5rem 0;
}
.off-card-body {
    font-size: 0.95rem;
    line-height: 1.65;
    color: var(--muted);
    margin: 0;
}

/* Kontak */
.contact-list { list-style: none; padding: 0; margin: 0 0 1rem 0; }
.contact-list li { padding: 0.85rem 0; border-bottom: 1px solid rgba(104, 160, 230, 0.18); display: flex; flex-wrap: wrap; gap: 0.25rem 1rem; align-items: baseline; }
.contact-label { font-family: var(--mono); font-size: 0.8rem; color: var(--muted); min-width: 6rem; }
.contact-list a { color: var(--accent-bright); font-weight: 600; text-underline-offset: 3px; word-break: break-all; }
.contact-missing { color: var(--muted); font-size: 0.9rem; }

/* Footer */
.site-footer { margin-top: clamp(3.5rem, 7vw, 6rem); border-top: 1px solid rgba(104, 160, 230, 0.18); padding: 1.75rem 0 2.25rem 0; }
.site-footer p { text-align: center; font-size: 0.875rem; color: var(--muted); margin: 0; }
.site-footer a { color: var(--accent-bright); font-weight: 600; text-underline-offset: 3px; }

/* Mobile */
@media (max-width: 768px) {
    .block-container, [data-testid="stMainBlockContainer"] { padding: 0.5rem 1rem 0 1rem; }
    [data-testid="stHorizontalBlock"] { flex-wrap: wrap; gap: 1rem; }
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        width: 100% !important;
        flex: 1 1 100% !important;
        min-width: 100% !important;
    }
    .st-key-topbar {
        position: static !important;
        left: auto !important;
        top: auto !important;
        transform: none !important;
        width: 100% !important;
        border-radius: 22px;
        margin: 0.75rem 0 1.25rem 0 !important;
        padding: 0.75rem 1.15rem !important;
    }
    .st-key-topnav { flex-wrap: wrap !important; justify-content: flex-start !important; }
    .hero-wrap { padding: 1rem 0 0.5rem 0; }
    .hero-stats { gap: 1.75rem; }
    [class*="st-key-proj_"] { padding: 1.1rem; }
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        animation-delay: 0ms !important;
        transition-duration: 0.01ms !important;
    }
}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Helper & Ikon Line-Art A-SPACE
# ---------------------------------------------------------------------------
def html(block: str) -> None:
    cleaned = "\n".join(line.strip() for line in block.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def category_counts() -> dict[str, int]:
    return {cat: sum(1 for p in PROJECTS if p["category"] == cat) for cat in CATEGORY_STYLE}


def tool_tags(tools: list[str]) -> str:
    return '<div class="tool-row">' + "".join(f'<span class="tool-tag">{escape(t)}</span>' for t in tools) + "</div>"


def category_chip(category: str) -> str:
    style = CATEGORY_STYLE.get(category, CATEGORY_STYLE["Tugas Kuliah"])
    return (
        f'<span class="cat-chip" style="background:{style["tint"]}; --chip-dot:{style["dot"]};">'
        f"{escape(category)}</span>"
    )


def wave_divider() -> None:
    html(
        """
        <div class="wave-divider" aria-hidden="true">
        <svg viewBox="0 0 1200 54" preserveAspectRatio="none" focusable="false">
            <g class="wave-track-1">
                <path d="M0 27 Q 300 4, 600 27 T 1200 27 T 1800 27 T 2400 27" fill="none" stroke="#7BB0F2" stroke-opacity="0.48" stroke-width="1.8"/>
            </g>
            <g class="wave-track-2">
                <path d="M0 28 Q 300 50, 600 28 T 1200 28 T 1800 28 T 2400 28" fill="none" stroke="#5489CE" stroke-opacity="0.34" stroke-width="1.4"/>
            </g>
            <g class="wave-track-3">
                <path d="M0 26 Q 150 12, 300 26 T 600 26 T 900 26 T 1200 26 T 1500 26 T 1800 26 T 2100 26 T 2400 26" fill="none" stroke="#A8CCF7" stroke-opacity="0.22" stroke-width="1.1"/>
            </g>
        </svg>
        </div>
        """
    )


def brand_badge_svg() -> str:
    return (
        '<span class="brand-badge" aria-hidden="true">'
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">'
        '<circle cx="12" cy="12" r="8.5" stroke="#7BB0F2" stroke-width="1.6"/>'
        '<path d="M12 6.5 L14.5 12 L12 10.6 L9.5 12 Z" fill="#7BB0F2"/>'
        '<path d="M12 17.5 L14.5 12 L12 13.4 L9.5 12 Z" stroke="#F3F7FC" stroke-width="1.1"/>'
        '</svg></span>'
    )


CATEGORY_LINE_ICONS = {
    "Analisis Spasial": """
        <svg width="46" height="46" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
        <ellipse cx="24" cy="24" rx="18" ry="8" stroke="#7BB0F2" stroke-width="1.4" transform="rotate(-30 24 24)"/>
        <ellipse cx="24" cy="24" rx="18" ry="8" stroke="#7BB0F2" stroke-width="1.4" transform="rotate(30 24 24)"/>
        <circle cx="24" cy="24" r="5" stroke="#F3F7FC" stroke-width="1.5"/>
        <circle cx="24" cy="24" r="1.8" fill="#7BB0F2"/>
        </svg>
    """,
    "Lomba": """
        <svg width="46" height="46" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
        <path d="M12 36 L12 10" stroke="#7BB0F2" stroke-width="1.6" stroke-linecap="round"/>
        <path d="M12 12 L34 12 L29 19 L34 26 L12 26" stroke="#7BB0F2" stroke-width="1.5" stroke-linejoin="round"/>
        <path d="M8 36 L22 36" stroke="#F3F7FC" stroke-width="1.5" stroke-linecap="round"/>
        </svg>
    """,
    "Research": """
        <svg width="46" height="46" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
        <circle cx="22" cy="22" r="11" stroke="#7BB0F2" stroke-width="1.5"/>
        <path d="M30 30 L39 39" stroke="#7BB0F2" stroke-width="1.8" stroke-linecap="round"/>
        <path d="M17 24 L20 20 L23 23 L27 17" stroke="#F3F7FC" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
    """,
    "Tugas Kuliah": """
        <svg width="46" height="46" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
        <rect x="11" y="9" width="26" height="30" rx="3" stroke="#7BB0F2" stroke-width="1.5"/>
        <path d="M17 17 L31 17 M17 23 L31 23 M17 29 L25 29" stroke="#F3F7FC" stroke-width="1.4" stroke-linecap="round"/>
        </svg>
    """,
}


def vignette_svg(category: str, uid: str) -> str:
    icon = CATEGORY_LINE_ICONS.get(category, CATEGORY_LINE_ICONS["Tugas Kuliah"])
    return f"""
    <div class="vignette" aria-hidden="true">
    <svg viewBox="0 0 240 140" focusable="false" xmlns="http://www.w3.org/2000/svg">
    <defs>
        <radialGradient id="g_{uid}" cx="50%" cy="50%" r="55%">
            <stop offset="0%" stop-color="#5489CE" stop-opacity="0.28"/>
            <stop offset="100%" stop-color="#050911" stop-opacity="0"/>
        </radialGradient>
    </defs>
    <rect width="240" height="140" fill="url(#g_{uid})"/>
    <path d="M16 112 C 65 82, 115 124, 165 92 S 212 72, 228 84" fill="none" stroke="#7BB0F2" stroke-opacity="0.35" stroke-width="1.4" stroke-dasharray="2 6"/>
    <g transform="translate(97 44)">{icon}</g>
    </svg>
    </div>
    """


EMPTY_ICON = """
<div class="empty-icon" aria-hidden="true">
<svg viewBox="0 0 96 96" focusable="false" xmlns="http://www.w3.org/2000/svg">
<circle cx="48" cy="48" r="32" fill="rgba(84,137,206,0.14)" stroke="#7BB0F2" stroke-width="1.5" stroke-dasharray="2 6"/>
<path d="M48 24 L54 48 L48 44 L42 48 Z" fill="#7BB0F2"/>
<path d="M48 72 L54 48 L48 52 L42 48 Z" fill="none" stroke="#F3F7FC" stroke-width="1.4"/>
</svg>
</div>
"""


# ---------------------------------------------------------------------------
# State & callback navigasi
# ---------------------------------------------------------------------------
st.session_state.setdefault("nav", "Who I am")
st.session_state.setdefault("cat", "Semua")
st.session_state.setdefault("q", "")
st.session_state.setdefault("risk", list(RISK_OPTIONS))
st.session_state.setdefault("ndvi", 0.0)


def go_to(page: str, category: str | None = None) -> None:
    st.session_state.nav = page
    if category is not None:
        st.session_state.cat = category
        st.session_state.q = ""


def reset_project_filters() -> None:
    st.session_state.cat = "Semua"
    st.session_state.q = ""


def reset_map_filters() -> None:
    st.session_state.risk = list(RISK_OPTIONS)
    st.session_state.ndvi = 0.0


@st.cache_data(show_spinner=False)
def load_spatial_data() -> pd.DataFrame:
    return pd.DataFrame(SAMPLE_SPATIAL_POINTS)


# ---------------------------------------------------------------------------
# Komponen
# ---------------------------------------------------------------------------
def empty_state(key: str, title: str, body: str, button: tuple[str, object] | None = None, link: tuple[str, str] | None = None) -> None:
    with st.container(key=f"empty_{key}"):
        html(f'{EMPTY_ICON}<h3 class="empty-title">{escape(title)}</h3><p class="empty-body">{escape(body)}</p>')
        if button:
            label, callback = button
            st.button(label, key=f"empty_btn_{key}", on_click=callback, type="primary")
        elif link:
            label, url = link
            st.link_button(label, url)


def project_card(proj: dict, position: int, heading: str = "h2", show_details: bool = True) -> None:
    uid = proj["id"].replace("-", "_")
    vignette_first = position % 2 == 0
    with st.container(key=f"proj_{uid}_{heading}"):
        spec = [1, 1.5] if vignette_first else [1.5, 1]
        cols = st.columns(spec, gap="large", vertical_alignment="center")
        vis_col, text_col = (cols[0], cols[1]) if vignette_first else (cols[1], cols[0])
        with vis_col:
            html(vignette_svg(proj["category"], f"{uid}_{heading}"))
        with text_col:
            html(
                f"""
                <div class="work-meta">
                <span class="work-index">{escape(proj['index'])} · {escape(proj['year'])}</span>
                {category_chip(proj['category'])}
                <span class="work-index">{escape(proj['role'])}</span>
                </div>
                <{heading} class="work-title">{escape(proj['title'])}</{heading}>
                <p class="work-summary">{escape(proj['summary'])}</p>
                {tool_tags(proj['tools'])}
                """
            )
            if show_details:
                with st.expander("Details: problem, method, and results"):
                    st.markdown("**Background**")
                    st.write(proj["problem"])
                    st.markdown("**Method & Data**")
                    st.write(proj["method"])
                    st.markdown("**Results & Impact**")
                    st.write(proj["result"])
                    if proj["link_url"]:
                        st.link_button(proj["link_label"], proj["link_url"])
                    else:
                        st.caption("Attachment link not added yet.")


# ---------------------------------------------------------------------------
# Bar atas (Floating sticky pill navbar)
# ---------------------------------------------------------------------------
current_page = st.session_state.get("nav", "Who I am")
with st.container(key="topbar"):
    col_brand, col_nav, col_actions = st.columns([1.0, 2.6, 0.9], vertical_alignment="center")
    with col_brand:
        html(
            f"""
            <div class="brand">
            {brand_badge_svg()}
            <div class="brand-text">
            <span class="brand-name">{escape(PROFILE['name'])}</span>
            </div>
            </div>
            """
        )
    with col_nav:
        with st.container(key="topnav", horizontal=True, horizontal_alignment="center", vertical_alignment="center", gap="small", wrap=False):
            for i, page_name in enumerate(NAV_PAGES):
                is_active = current_page == page_name
                btn_key = f"nav_active_{i}" if is_active else f"nav_item_{i}"
                st.button(page_name, key=btn_key, type="tertiary", width="content", on_click=go_to, args=(page_name,))
    with col_actions:
        with st.container(horizontal=True, horizontal_alignment="right", vertical_alignment="center"):
            st.button("View Work", key="top_btn_karya", type="primary", on_click=go_to, args=("Work I've done", "Semua"))


# ---------------------------------------------------------------------------
# Halaman
# ---------------------------------------------------------------------------
def page_home() -> None:
    st.markdown(
        f"""
        <style>
        [data-testid="stMain"] {{
            position: relative;
        }}
        [data-testid="stMain"]::before {{
            content: "";
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 690px;
            background-image: {BG_LAYER};
            background-size: cover;
            background-position: center center;
            background-repeat: no-repeat;
            pointer-events: none;
            z-index: 0;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )
    counts = category_counts()
    total_projects = len(PROJECTS)
    total_categories = len(CATEGORY_STYLE)
    total_tools = sum(len(items) for items in SKILLS.values())

    # Hero kiri di atas background foto udara (kanan dibiarkan lega agar foto terlihat)
    html(
        f"""
        <div class="hero-wrap rise">
            <h1 class="hero-name">Cities and mobility,<br><span class="hero-accent">mapped</span><br>with data</h1>
            <p class="hero-bio">{escape(PROFILE['bio'])}</p>
        </div>
        """
    )
    with st.container(horizontal=True, gap="small"):
        st.button("Explore my work", key="cta_karya", type="primary", on_click=go_to, args=("Work I've done",))
        st.button("Say hello!", key="cta_hello", on_click=go_to, args=("Say hello!",))

    html(
        f"""
        <div class="hero-stats rise">
            <div class="hero-stat">
                <span class="hero-stat-num">{total_projects}</span>
                <span class="hero-stat-label">Projects</span>
            </div>
            <div class="hero-stat">
                <span class="hero-stat-num">{total_categories}</span>
                <span class="hero-stat-label">Categories</span>
            </div>
            <div class="hero-stat">
                <span class="hero-stat-num">{total_tools}</span>
                <span class="hero-stat-label">Tools & Skills</span>
            </div>
        </div>
        """
    )

    # Baris kartu kategori di bawah Hero (gaya A-SPACE LEO / HI-SPEED)
    card_cols = st.columns(len(TRAIL_ORDER), gap="medium")
    for col, cat in zip(card_cols, TRAIL_ORDER):
        meta = CATEGORY_STYLE[cat]
        count = counts.get(cat, 0)
        unit = "Entry" if count == 1 else "Entries"
        with col:
            with st.container(key=f"cat_card_{meta['slug']}"):
                html(
                    f"""
                    <div class="cat-card-icon">{CATEGORY_LINE_ICONS[cat]}</div>
                    <div class="cat-card-title">{escape(cat)}</div>
                    <div class="cat-card-count">{count} {unit}</div>
                    <div class="cat-card-sub">{escape(meta['subtitle'])}</div>
                    """
                )
                st.button(
                    "Explore",
                    key=f"stop_{meta['slug']}",
                    on_click=go_to,
                    args=("Work I've done", cat),
                )

    wave_divider()

    html(
        """
        <div class="rise">
        <p class="section-kicker">Featured Work</p>
        <h2 class="section-title">Selected Highlight</h2>
        <p class="section-intro">A starting point from the spatial analysis and mobility work log.</p>
        </div>
        """
    )
    featured = next((p for p in PROJECTS if p.get("featured")), PROJECTS[0] if PROJECTS else None)
    if featured:
        project_card(featured, 0, heading="h3", show_details=False)
        with st.container(horizontal=True, horizontal_alignment="right"):
            st.button("View All Work", key="see_all", type="primary", on_click=go_to, args=("Work I've done", "Semua"))
    else:
        empty_state("featured", "No projects yet", "Add your first project in data/projects.py.")

    wave_divider()

    col_intro, col_skills = st.columns([1, 1.6], gap="large")
    with col_intro:
        html(
            """
            <p class="section-kicker">Toolkit</p>
            <h2 class="section-title">Skills & Tools</h2>
            <p class="section-intro">Core spatial analysis, data visualization, and research tools used across projects.</p>
            """
        )
    with col_skills:
        groups = "".join(
            f'<div class="skill-group"><div class="skill-group-title">{escape(name)}</div>{tool_tags(items)}</div>'
            for name, items in SKILLS.items()
        )
        html(f'<div class="rise">{groups}</div>')


def page_projects() -> None:
    html(
        """
        <div class="fade">
        <h1 class="page-title">Work I've done</h1>
        <p class="page-lead">Coursework, competitions, and research, grouped by category.</p>
        </div>
        """
    )
    col_cat, col_q = st.columns([1.6, 1], vertical_alignment="bottom")
    with col_cat:
        st.segmented_control("Category", FILTER_OPTIONS, key="cat", required=True)
    with col_q:
        st.text_input("Search title, method, or tools", key="q", placeholder="e.g. QGIS, NDVI, Voronoi")

    selected = st.session_state.get("cat") or "Semua"
    query = (st.session_state.get("q") or "").strip().lower()

    filtered = PROJECTS
    if selected != "Semua":
        filtered = [p for p in filtered if p["category"] == selected]
    if query:
        filtered = [
            p
            for p in filtered
            if query in p["title"].lower()
            or query in p["summary"].lower()
            or query in p["method"].lower()
            or any(query in t.lower() for t in p["tools"])
        ]

    html(f'<p class="work-index">{len(filtered)} of {len(PROJECTS)} projects shown</p>')

    if not filtered:
        empty_state(
            "projects",
            "No matching projects found",
            "Try another keyword, or reset the category filter.",
            button=("Show all projects", reset_project_filters),
        )
        return

    for i, proj in enumerate(filtered):
        if i > 0:
            html('<div class="trail-connector" aria-hidden="true"></div>')
        project_card(proj, i, heading="h2")


def page_map() -> None:
    html(
        """
        <div class="fade">
        <h1 class="page-title">Interactive Map</h1>
        <p class="page-lead">Each project is pinned to its study location.</p>
        <p class="sample-note">Sample coordinates: placeholder points shown as a demo before replacing with your study area locations.</p>
        </div>
        """
    )

    loading = st.empty()
    loading.markdown(
        '<div class="skeleton-stack" aria-label="Loading map data" role="status">'
        '<div class="skeleton" style="height:56px"></div>'
        '<div class="skeleton" style="height:320px"></div>'
        "</div>",
        unsafe_allow_html=True,
    )
    try:
        df_map = load_spatial_data()
        if df_map.empty:
            raise ValueError("spatial dataset is empty")
    except Exception as exc:  # noqa: BLE001
        loading.empty()
        st.error(f"Failed to load map data ({exc}).")
        return
    loading.empty()

    col_risk, col_ndvi = st.columns([1.3, 1.2], vertical_alignment="bottom")
    with col_risk:
        st.multiselect("Risk class", RISK_OPTIONS, key="risk")
    with col_ndvi:
        st.slider("Minimum NDVI", 0.0, 0.8, step=0.05, key="ndvi")

    risk = st.session_state.get("risk") or []
    ndvi = st.session_state.get("ndvi", 0.0)
    df = df_map[(df_map["kategori"].isin(risk)) & (df_map["ndvi"] >= ndvi)].copy()

    m1, m2, m3 = st.columns(3)
    m1.metric("Selected Points", len(df))
    m2.metric("Mean Risk Index", f"{df['indeks_risiko'].mean():.1f}" if not df.empty else "-")
    m3.metric("Mean NDVI", f"{df['ndvi'].mean():.2f}" if not df.empty else "-")

    if df.empty:
        empty_state(
            "map",
            "No locations match the current filter",
            "Select at least one risk class or lower the minimum NDVI threshold.",
            button=("Reset map filters", reset_map_filters),
        )
        return

    legend = "".join(
        f'<span class="legend-item"><span class="legend-dot" style="background:{RISK_COLORS[k]}"></span>{k}</span>'
        for k in ["Rendah", "Sedang", "Tinggi"]
    )

    tab_2d, tab_3d, tab_table = st.tabs(["2D Map", "3D Columns", "Attribute Table"])

    with tab_2d:
        try:
            fmap = folium.Map(location=[df["lat"].mean(), df["lon"].mean()], zoom_start=12, tiles="CartoDB dark_matter")
            folium.TileLayer("CartoDB Voyager", name="Voyager Light").add_to(fmap)
            folium.TileLayer("OpenStreetMap", name="OpenStreetMap").add_to(fmap)
            for _, row in df.iterrows():
                color = RISK_COLORS.get(row["kategori"], "#7BB0F2")
                popup = (
                    f"<b>{escape(str(row['nama']))}</b><br>"
                    f"Risk class: {escape(str(row['kategori']))}<br>"
                    f"Risk index: {row['indeks_risiko']}<br>"
                    f"NDVI: {row['ndvi']}"
                )
                folium.CircleMarker(
                    location=[row["lat"], row["lon"]],
                    radius=8 + row["indeks_risiko"] / 12,
                    color="#F3F7FC",
                    weight=1.2,
                    fill=True,
                    fill_color=color,
                    fill_opacity=0.85,
                    popup=folium.Popup(popup, max_width=240),
                    tooltip=f"{row['nama']} ({row['kategori']})",
                ).add_to(fmap)
            folium.LayerControl().add_to(fmap)
            st_folium(fmap, height=460, returned_objects=[], use_container_width=True)
            html(f'<div class="map-legend" aria-label="Risk legend">{legend}</div>')
        except Exception as exc:  # noqa: BLE001
            st.error(f"Failed to render 2D map ({exc}).")

    with tab_3d:
        try:
            def hex_rgba(hex_color: str) -> list[int]:
                h = hex_color.lstrip("#")
                return [int(h[i : i + 2], 16) for i in (0, 2, 4)] + [225]

            df["color"] = df["kategori"].map(lambda k: hex_rgba(RISK_COLORS.get(k, "#7BB0F2")))
            layer = pdk.Layer(
                "ColumnLayer",
                data=df,
                get_position="[lon, lat]",
                get_elevation="indeks_risiko * 25",
                radius=450,
                get_fill_color="color",
                pickable=True,
                auto_highlight=True,
            )
            st.pydeck_chart(
                pdk.Deck(
                    layers=[layer],
                    initial_view_state=pdk.ViewState(latitude=df["lat"].mean(), longitude=df["lon"].mean(), zoom=11.7, pitch=45),
                    map_style="dark",
                    tooltip={
                        "html": "<b>{nama}</b><br/>Risk class: {kategori}<br/>Risk index: {indeks_risiko}<br/>NDVI: {ndvi}",
                        "style": {"backgroundColor": "#0D1929", "color": "#F3F7FC"},
                    },
                )
            )
            html(f'<div class="map-legend" aria-label="Risk legend">{legend}</div>')
        except Exception as exc:  # noqa: BLE001
            st.error(f"Failed to render 3D map ({exc}).")

    with tab_table:
        st.dataframe(
            df[["nama", "kategori", "indeks_risiko", "ndvi", "lat", "lon"]].rename(
                columns={"nama": "Name", "kategori": "Risk Class", "indeks_risiko": "Risk Index", "ndvi": "NDVI", "lat": "Latitude", "lon": "Longitude"}
            ),
            hide_index=True,
            column_config={
                "Latitude": st.column_config.NumberColumn(format="%.4f"),
                "Longitude": st.column_config.NumberColumn(format="%.4f"),
            },
        )


def page_off_the_clock() -> None:
    html(
        """
        <div class="fade">
        <h1 class="page-title">Off the clock</h1>
        <p class="page-lead">Things I enjoy, notice, and spend time on outside maps, transport data, and studio deadlines.</p>
        </div>
        """
    )

    c1, c2 = st.columns(2, gap="large")
    with c1:
        with st.container(key="off_card_1"):
            html(
                """
                <p class="off-card-kicker">01 · Interests</p>
                <h2 class="off-card-title">Beyond the Desk</h2>
                <p class="off-card-body">Space for your personal hobbies, creative outlets, sports, music, or books you are currently into.</p>
                """
            )
    with c2:
        with st.container(key="off_card_2"):
            html(
                """
                <p class="off-card-kicker">02 · Places</p>
                <h2 class="off-card-title">Favorite Spots & Walks</h2>
                <p class="off-card-body">Space for favorite cities, transit rides, coffee spots, or places you love observing on foot.</p>
                """
            )

    wave_divider()

    with st.container(key="off_card_3"):
        html(
            """
            <p class="off-card-kicker">03 · Moments</p>
            <h2 class="off-card-title">Photo Journal / Notes</h2>
            <p class="off-card-body">Ready for a photo gallery, short reflections, or organizations & volunteering stories you want to share here.</p>
            """
        )


def page_contact() -> None:
    html(
        """
        <div class="fade">
        <h1 class="page-title">Say hello!</h1>
        <p class="page-lead">Have a project or collaboration in mind? Get in touch through this page or download the CV.</p>
        </div>
        """
    )
    col_contact, col_cv = st.columns([1, 1], gap="large")

    with col_contact:
        html('<h2 class="section-title">Contact Channels</h2>')
        channels = [
            ("Email", f"mailto:{PROFILE['email']}" if PROFILE["email"] else "", PROFILE["email"]),
            ("LinkedIn", PROFILE["linkedin"], PROFILE["linkedin"]),
            ("GitHub", PROFILE["github"], PROFILE["github"].replace("https://", "")),
            ("Instagram", PROFILE["instagram"], PROFILE["instagram"].replace("https://", "")),
        ]
        available = [c for c in channels if c[1]]
        missing = [c[0] for c in channels if not c[1]]
        items = "".join(
            f'<li><span class="contact-label">{escape(label)}</span>'
            f'<a href="{escape(url)}" target="_blank" rel="noopener noreferrer">{escape(text)}</a></li>'
            for label, url, text in available
        )
        items += f'<li><span class="contact-label">Location</span><span>{escape(PROFILE["location"])}</span></li>'
        html(f'<ul class="contact-list">{items}</ul>')
        if missing:
            html(f'<p class="contact-missing">Not added yet: {escape(", ".join(missing))}.</p>')

    with col_cv:
        html('<h2 class="section-title">Curriculum Vitae</h2>')
        cv_path = Path(__file__).parent / "assets" / "CV.pdf"
        if cv_path.exists():
            st.download_button("Download CV (PDF)", data=cv_path.read_bytes(), file_name=cv_path.name, mime="application/pdf", type="primary")
        else:
            empty_state(
                "cv",
                "CV not uploaded yet",
                "Place your PDF at assets/CV.pdf to enable the download button here. Meanwhile, explore project repositories on GitHub.",
                link=("View GitHub Profile", PROFILE["github"]) if PROFILE["github"] else None,
            )


PAGES = {
    "Who I am": page_home,
    "Work I've done": page_projects,
    "Off the clock": page_off_the_clock,
    "Say hello!": page_contact,
}
PAGES.get(st.session_state.get("nav", "Who I am"), page_home)()

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
github_link = (
    f' · <a href="{escape(PROFILE["github"])}" target="_blank" rel="noopener noreferrer">GitHub</a>'
    if PROFILE["github"]
    else ""
)
html(
    f"""
    <footer class="site-footer">
    <p>{escape(PROFILE['name'])} · Built with Streamlit{github_link}</p>
    </footer>
    """
)
