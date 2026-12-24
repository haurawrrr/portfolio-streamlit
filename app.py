"""
Portofolio web Haura Shafiyyah (Streamlit).

Arah desain: DESIGN.md "Ghibli-Inspired Narrative Map".
Design Read: portofolio akademik pribadi untuk dosen, tim riset, juri lomba,
dan rekruter, dengan bahasa visual peta naratif cat air yang lembut.
Dial: ENERGY 2 / RHYTHM 2 / MOTION 2 (brief: density 5, variance 4, motion 4).

Alasan keputusan utama (R-31):
- Warna: kertas #FAF8F2, teks arang #2B2B2B, aksen navy #212635 untuk semua
  kontrol. Hijau rumput, biru langit, dan merah muda dari brief dipakai sebagai
  sapuan cat air dan penanda kategori, tidak pernah sebagai warna teks, agar
  kontras teks tetap lolos WCAG AA.
- Tipografi: Quicksand (brief) untuk semua teks; JetBrains Mono (brief) hanya
  untuk metadata teknis seperti nomor indeks, tahun, nilai, dan koordinat.
- Motif identitas: jalur setapak titik-titik yang menghubungkan karya, muncul
  di peta hero, penghubung antar karya, pemisah seksi, dan footer.
- Tata letak: hero terbelah (teks kiri, peta kanan) dan baris karya zig-zag
  sesuai brief, tanpa grid tiga kolom yang sama besar.
- Ilustrasi: SVG inline buatan sendiri bergaya garis tangan + sapuan cat air
  (filter turbulensi), berhubungan langsung dengan tiap kategori karya.
- Radius: 15px untuk tombol, kartu, input; 8px untuk tag metadata kecil;
  30px untuk wadah empty state.
- Gerak: fade + naik 16px selama 420ms saat elemen muncul, hover 200ms,
  semuanya dimatikan saat prefers-reduced-motion aktif.
"""

from html import escape
from pathlib import Path
from urllib.parse import quote

import folium
import pandas as pd
import pydeck as pdk
import streamlit as st
from streamlit_folium import st_folium

from data.projects import (
    IS_SAMPLE_DATA,
    PROFILE,
    PROJECTS,
    SAMPLE_SPATIAL_POINTS,
    SKILLS,
)

st.set_page_config(
    page_title=f"{PROFILE['name']} | Portofolio Spasial & Riset",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Konstanta desain
# ---------------------------------------------------------------------------
NAV_PAGES = ["Beranda", "Jejak Karya", "Peta Interaktif", "Kontak & CV"]
TRAIL_ORDER = ["Tugas Kuliah", "Lomba", "Research", "Analisis Spasial"]
FILTER_OPTIONS = ["Semua", "Analisis Spasial", "Lomba", "Research", "Tugas Kuliah"]
RISK_OPTIONS = ["Tinggi", "Sedang", "Rendah"]

CATEGORY_STYLE = {
    "Analisis Spasial": {"slug": "spasial", "dot": "#4FC3F7", "tint": "rgba(79,195,247,0.20)", "wash": "#4FC3F7"},
    "Lomba": {"slug": "lomba", "dot": "#F48FB1", "tint": "rgba(244,143,177,0.22)", "wash": "#F48FB1"},
    "Research": {"slug": "research", "dot": "#7CB342", "tint": "rgba(124,179,66,0.20)", "wash": "#7CB342"},
    "Tugas Kuliah": {"slug": "tugas", "dot": "#212635", "tint": "rgba(33,38,53,0.08)", "wash": "#C9C2AE"},
}

# Warna kelas risiko pada peta (semantik data: rendah -> tinggi).
RISK_COLORS = {"Rendah": "#7CB342", "Sedang": "#E0A84F", "Tinggi": "#D9607E"}

PAPER_GRAIN_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'>"
    "<filter id='g'><feTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' stitchTiles='stitch'/>"
    "<feColorMatrix values='0 0 0 0 0.17  0 0 0 0 0.15  0 0 0 0 0.10  0 0 0 0.10 0'/></filter>"
    "<rect width='100%' height='100%' filter='url(#g)'/></svg>"
)
PAPER_GRAIN_URI = "data:image/svg+xml;utf8," + quote(PAPER_GRAIN_SVG)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&family=Quicksand:wght@400;500;600;700&display=swap');

:root {
    --paper: #FAF8F2;
    --surface: #FFFDF7;
    --line: #E6E0D2;
    --ink: #2B2B2B;
    --muted: #5A5E66;
    --navy: #212635;
    --navy-dark: #1A1E2B;
    --grass: #7CB342;
    --sky: #4FC3F7;
    --pink: #F48FB1;
    --r-sm: 15px;
    --r-md: 30px;
    --r-tag: 8px;
    --mono: 'JetBrains Mono', ui-monospace, monospace;
    --ease: cubic-bezier(0.22, 1, 0.36, 1);
}

/* Latar kertas cat air lembut seperti referensi */
.stApp {
    background:
        radial-gradient(circle at 12% 18%, rgba(255, 255, 255, 0.85) 0%, rgba(255, 255, 255, 0) 32%),
        radial-gradient(circle at 88% 12%, rgba(255, 255, 255, 0.80) 0%, rgba(255, 255, 255, 0) 28%),
        linear-gradient(180deg, #F6F7F1 0%, #FAF8F2 55%, #F7F5EE 100%);
    background-attachment: fixed;
}
header[data-testid="stHeader"] { background: transparent; }
[data-testid="stHeaderActionElements"] { display: none; }

.block-container, [data-testid="stMainBlockContainer"] {
    max-width: 1280px;
    padding: 0 1.75rem 0 1.75rem;
}

/* Aksesibilitas dasar */
a, button, summary, [role="button"], [role="tab"], label[data-baseweb="radio"], [data-baseweb="select"] { cursor: pointer; }
button:disabled { cursor: not-allowed; opacity: 0.5; }
a:focus-visible, button:focus-visible, summary:focus-visible, [role="tab"]:focus-visible {
    outline: 2px solid var(--navy);
    outline-offset: 2px;
}
[data-baseweb="input"]:focus-within, [data-baseweb="select"]:focus-within, [data-baseweb="textarea"]:focus-within {
    outline: 2px solid var(--navy);
    outline-offset: 2px;
    border-radius: var(--r-sm);
}

/* Gerak masuk: fade + naik 16px, 420ms ease-out */
@keyframes rise { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: translateY(0); } }
@keyframes fade { from { opacity: 0; } to { opacity: 1; } }
.rise { animation: rise 420ms var(--ease) backwards; }
.fade { animation: fade 200ms ease-out backwards; }

/* Bar atas mengambang, sticky saat di-scroll, padding atas-bawah & kiri-kanan simetris */
.st-key-topbar {
    position: sticky;
    top: 3.2rem;
    z-index: 999;
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border: 1px solid rgba(230, 224, 210, 0.9);
    border-radius: 999px;
    box-shadow: 0 8px 26px rgba(33, 38, 53, 0.08);
    padding: 0.55rem 1.6rem !important;
    margin: 0.75rem 0 2.25rem 0;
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
    background: #DCECC8;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}
.brand-text { display: flex; align-items: center; line-height: 1; }
.brand-name { font-size: 1.08rem; font-weight: 700; color: var(--navy); letter-spacing: -0.015em; white-space: nowrap; line-height: 1; }
.brand-sub { font-family: var(--mono); font-size: 0.68rem; color: var(--muted); }

/* Tombol CTA kanan di navbar dibuat lebih ramping */
.st-key-top_btn_karya button {
    min-height: 38px !important;
    height: 38px !important;
    padding: 0.35rem 1.15rem !important;
}
.st-key-top_btn_karya button p {
    font-size: 0.875rem !important;
    line-height: 1 !important;
}

/* Jangan ubah overflow stMain agar scroll halaman tetap normal! */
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
    color: #5A5E66 !important;
    white-space: nowrap !important;
    transition: color 180ms ease-out;
}
.st-key-topnav .stButton > button:hover {
    background: transparent !important;
    box-shadow: none !important;
    transform: none !important;
}
.st-key-topnav .stButton > button:hover p {
    color: var(--navy) !important;
}
.st-key-topnav [class*="st-key-nav_active_"] button p {
    color: var(--navy) !important;
    font-weight: 700 !important;
    text-decoration: underline !important;
    text-decoration-color: #7CB342 !important;
    text-decoration-thickness: 2.5px !important;
    text-underline-offset: 7px !important;
}

/* Tombol pill & gradient sesuai referensi */
.stButton > button, .stDownloadButton > button, .stLinkButton > a {
    min-height: 46px;
    border-radius: 999px;
    padding: 0.6rem 1.45rem;
    font-weight: 600;
    transition: background 200ms ease-out, box-shadow 200ms ease-out, transform 200ms ease-out, border-color 200ms ease-out;
}
.stButton > button p, .stDownloadButton > button p, .stLinkButton > a p { font-weight: 600; font-size: 0.95rem; }
[data-testid="stBaseButton-primary"] {
    background: linear-gradient(100deg, #7CB342 0%, #58B8A2 52%, #4FC3F7 100%);
    border: none;
    color: #FFFFFF;
    box-shadow: 0 6px 18px rgba(79, 195, 247, 0.25);
}
[data-testid="stBaseButton-primary"] p { color: #FFFFFF !important; }
[data-testid="stBaseButton-primary"]:hover {
    background: linear-gradient(100deg, #6EA336 0%, #48A791 52%, #3BB2E6 100%);
    box-shadow: 0 10px 24px rgba(79, 195, 247, 0.34);
    transform: translateY(-2px);
}
[data-testid="stBaseButton-primary"]:active { transform: translateY(0); box-shadow: none; }
[data-testid="stBaseButton-secondary"], [data-testid="stBaseLinkButton-secondary"] {
    background: rgba(255, 255, 255, 0.88);
    border: 1.5px solid #4FC3F7;
    color: #2185B5;
}
[data-testid="stBaseButton-secondary"] p, [data-testid="stBaseLinkButton-secondary"] p { color: #2185B5 !important; }
[data-testid="stBaseButton-secondary"]:hover, [data-testid="stBaseLinkButton-secondary"]:hover {
    background: rgba(79, 195, 247, 0.10);
    border-color: #2DA7DE;
    transform: translateY(-1px);
}
[data-testid="stBaseButton-secondary"]:active, [data-testid="stBaseLinkButton-secondary"]:active { transform: translateY(1px); }

/* Tombol sekunder di navbar kanan: outline hijau rumput seperti referensi */
.st-key-top_contact button[data-testid="stBaseButton-secondary"] {
    border-color: #7CB342;
    color: #4E7A20;
    background: #FFFFFF;
}
.st-key-top_contact button[data-testid="stBaseButton-secondary"] p { color: #4E7A20 !important; }
.st-key-top_contact button[data-testid="stBaseButton-secondary"]:hover {
    background: rgba(124, 179, 66, 0.10);
    border-color: #62962A;
}

/* Hero bergaya StoryMap Quest */
.draft-note {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    font-size: 0.82rem;
    font-weight: 600;
    color: #4E7A20;
    background: rgba(124, 179, 66, 0.14);
    border-radius: 999px;
    padding: 0.3rem 0.85rem;
    margin-bottom: 1.15rem;
}
.draft-note::before { content: ""; width: 7px; height: 7px; border-radius: 50%; background: var(--grass); flex-shrink: 0; }
h1.hero-name {
    font-size: clamp(2.6rem, 4.9vw, 4.05rem) !important;
    font-weight: 700 !important;
    letter-spacing: -0.025em;
    line-height: 1.1 !important;
    color: var(--navy);
    margin: 0 0 1.25rem 0 !important;
    padding: 0 !important;
}
.hero-gradient {
    background: linear-gradient(95deg, #7CB342 0%, #58B8A2 48%, #4FC3F7 100%);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
}
.hero-bio {
    font-size: 1.08rem;
    line-height: 1.7;
    max-width: 48ch;
    margin: 0 0 1.75rem 0;
    color: #4A4E57;
}
.hero-stats {
    display: flex;
    flex-wrap: wrap;
    gap: 2.5rem;
    border-top: 1px solid #E8E5DB;
    margin-top: 2rem;
    padding-top: 1.5rem;
}
.hero-stat { display: flex; flex-direction: column; gap: 0.15rem; }
.hero-stat-num {
    font-size: 1.95rem;
    font-weight: 700;
    line-height: 1.1;
    color: #6B9E35;
}
.hero-stat-label { font-size: 0.875rem; color: #646872; font-weight: 500; }

/* Kolase 3 kartu pastel melayang di kanan hero (sesuai referensi) */
.pastel-stage {
    position: relative;
    width: 100%;
    max-width: 560px;
    aspect-ratio: 560 / 430;
    margin-left: auto;
    animation: rise 420ms var(--ease) 100ms backwards;
}
.cloud-puff {
    position: absolute;
    background: rgba(255, 255, 255, 0.78);
    border-radius: 999px;
    pointer-events: none;
}
.cloud-puff::before, .cloud-puff::after {
    content: "";
    position: absolute;
    background: rgba(255, 255, 255, 0.78);
    border-radius: 50%;
}
.cloud-1 { top: -6%; right: 6%; width: 92px; height: 28px; }
.cloud-1::before { width: 42px; height: 42px; left: 16px; top: -20px; }
.cloud-1::after { width: 32px; height: 32px; right: 16px; top: -12px; }
.cloud-2 { bottom: 18%; left: -12%; width: 76px; height: 22px; opacity: 0.7; }
.cloud-2::before { width: 32px; height: 32px; left: 12px; top: -14px; }
.cloud-2::after { width: 24px; height: 24px; right: 12px; top: -8px; }

.pastel-tile {
    position: absolute;
    border-radius: 24px;
    padding: 1.25rem 1.35rem;
    display: flex;
    flex-direction: column;
    justify-content: flex-end;
    color: #FFFFFF;
    box-shadow: 0 18px 36px rgba(33, 38, 53, 0.09);
    transition: transform 240ms var(--ease), box-shadow 240ms var(--ease);
}
.pastel-tile:hover {
    transform: translateY(-5px);
    box-shadow: 0 24px 44px rgba(33, 38, 53, 0.14);
}
.tile-top {
    top: 4%;
    left: 16%;
    width: 39%;
    height: 41%;
    background: linear-gradient(135deg, #7CB342 0%, #58B8A2 55%, #4FC3F7 100%);
}
.tile-right {
    top: 41%;
    right: 2%;
    width: 37%;
    height: 41%;
    background: linear-gradient(135deg, #F48FB1 0%, #F9B29B 55%, #FBE28E 100%);
}
.tile-left {
    bottom: 6%;
    left: 28%;
    width: 35%;
    height: 33%;
    background: linear-gradient(135deg, #4FC3F7 0%, #6FA5E8 55%, #7F7CD6 100%);
}
.tile-title {
    font-size: 1rem;
    font-weight: 700;
    line-height: 1.2;
    color: rgba(255, 255, 255, 0.96);
    text-shadow: 0 1px 6px rgba(33, 38, 53, 0.16);
}
.tile-sub {
    font-family: var(--mono);
    font-size: 0.72rem;
    color: rgba(255, 255, 255, 0.90);
    margin-top: 0.2rem;
    text-shadow: 0 1px 6px rgba(33, 38, 53, 0.16);
}

.hero-visual svg, .vignette svg { display: block; width: 100%; height: auto; }
.map-hint { font-size: 0.875rem; font-weight: 500; color: var(--muted); margin: 0.5rem 0 0.45rem 0; }

/* Judul halaman dan seksi */
h1.page-title {
    font-size: 2.25rem !important;
    font-weight: 700 !important;
    line-height: 1.15 !important;
    letter-spacing: -0.015em;
    margin: 1.5rem 0 0.5rem 0 !important;
    padding: 0 !important;
}
.page-lead { font-size: 1.05rem; line-height: 1.6; max-width: 64ch; color: var(--ink); margin: 0 0 1rem 0; }
h2.section-title {
    font-size: 1.5rem !important;
    font-weight: 700 !important;
    line-height: 1.25 !important;
    margin: 0 0 0.4rem 0 !important;
    padding: 0 !important;
}
.section-intro { color: var(--muted); max-width: 58ch; line-height: 1.6; margin: 0 0 1.25rem 0; }
.sample-note {
    font-size: 0.875rem;
    color: var(--ink);
    background: rgba(79, 195, 247, 0.14);
    border-radius: var(--r-sm);
    padding: 0.6rem 0.9rem;
    margin: 0 0 1.25rem 0;
    max-width: 72ch;
}

/* Pemisah seksi: jalur setapak (motif identitas) */
.trail-divider { margin: clamp(2rem, 4vw, 4rem) 0; }
.trail-divider svg { display: block; width: 100%; height: 40px; }
.trail-connector { width: 0; height: 36px; margin: 0.35rem auto; border-left: 3px dotted rgba(33, 38, 53, 0.4); }

/* Kartu karya zig-zag */
[class*="st-key-proj_"] {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: var(--r-sm);
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
    padding: 1.25rem 1.5rem;
    transition: box-shadow 200ms ease-out, transform 200ms ease-out;
    animation: rise 420ms var(--ease) backwards;
}
[class*="st-key-proj_"]:hover { box-shadow: 0 8px 24px rgba(33, 38, 53, 0.10); transform: translateY(-2px); }
.work-meta { display: flex; flex-wrap: wrap; align-items: center; gap: 0.45rem 0.75rem; margin-bottom: 0.6rem; }
.work-index { font-family: var(--mono); font-size: 0.8rem; color: var(--muted); }
.cat-chip {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    font-size: 0.875rem;
    font-weight: 600;
    color: var(--ink);
    border-radius: var(--r-sm);
    padding: 0.2rem 0.7rem;
}
.cat-chip::before { content: ""; width: 8px; height: 8px; border-radius: 50%; background: var(--chip-dot); flex-shrink: 0; }
.work-title {
    font-size: 1.5rem !important;
    font-weight: 700 !important;
    line-height: 1.25 !important;
    margin: 0 0 0.5rem 0 !important;
    padding: 0 !important;
    color: var(--ink);
}
.work-summary { line-height: 1.6; max-width: 62ch; margin: 0 0 0.75rem 0; color: var(--ink); }
.tool-row { display: flex; flex-wrap: wrap; gap: 0.35rem; }
.tool-tag {
    font-family: var(--mono);
    font-size: 0.75rem;
    color: #3E424A;
    background: rgba(33, 38, 53, 0.05);
    border: 1px solid var(--line);
    border-radius: var(--r-tag);
    padding: 0.15rem 0.5rem;
}
.vignette { border-radius: var(--r-sm); }
[data-testid="stExpander"] details { border-radius: var(--r-sm); border-color: var(--line); background: var(--paper); }
[data-testid="stExpander"] summary p { font-weight: 600; }

/* Keahlian */
.skill-group { padding: 0.9rem 0; border-bottom: 1px dotted rgba(33, 38, 53, 0.3); }
.skill-group:last-child { border-bottom: none; }
.skill-group-title { font-weight: 700; margin-bottom: 0.45rem; }

/* Metrik */
[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: var(--r-sm);
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
    padding: 0.9rem 1.1rem;
}
[data-testid="stMetricLabel"] p { font-size: 0.875rem; font-weight: 500; color: var(--muted); }
[data-testid="stMetricValue"] { font-family: var(--mono); font-size: 1.6rem; color: var(--navy); }

/* Legenda peta */
.map-legend { display: flex; flex-wrap: wrap; gap: 1rem; font-size: 0.875rem; font-weight: 500; margin: 0.5rem 0 0 0; }
.legend-item { display: inline-flex; align-items: center; gap: 0.4rem; }
.legend-dot { width: 12px; height: 12px; border-radius: 50%; border: 1.5px solid var(--navy); }

/* Skeleton (tanpa spinner bulat) */
.skeleton-stack { display: grid; gap: 0.75rem; margin-bottom: 1rem; }
.skeleton { position: relative; overflow: hidden; background: #EFEADD; border-radius: var(--r-sm); }
.skeleton::after {
    content: "";
    position: absolute;
    inset: 0;
    transform: translateX(-100%);
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.65), transparent);
    animation: shimmer 1.2s ease-in-out infinite;
}
@keyframes shimmer { to { transform: translateX(100%); } }

/* Empty state */
[class*="st-key-empty_"] {
    align-items: center;
    text-align: center;
    background: var(--surface);
    border: 1.5px dashed #CFC8B6;
    border-radius: var(--r-md);
    padding: 2rem 1.5rem;
    animation: rise 420ms var(--ease) backwards;
}
[class*="st-key-empty_"] .stButton, [class*="st-key-empty_"] .stLinkButton { display: flex; justify-content: center; }
.empty-icon svg { width: 84px; height: 84px; margin: 0 auto; display: block; }
h3.empty-title { font-size: 1.25rem !important; font-weight: 700 !important; margin: 0.6rem 0 0.3rem 0 !important; padding: 0 !important; }
.empty-body { color: var(--muted); max-width: 48ch; margin: 0 auto 0.5rem auto; line-height: 1.6; }

/* Kontak */
.contact-list { list-style: none; padding: 0; margin: 0 0 1rem 0; }
.contact-list li { padding: 0.8rem 0; border-bottom: 1px dotted rgba(33, 38, 53, 0.3); display: flex; flex-wrap: wrap; gap: 0.25rem 1rem; align-items: baseline; }
.contact-label { font-family: var(--mono); font-size: 0.8rem; color: var(--muted); min-width: 6rem; }
.contact-list a { color: var(--navy); font-weight: 600; text-underline-offset: 3px; word-break: break-all; }
.contact-missing { color: var(--muted); font-size: 0.9rem; }

/* Footer */
.site-footer { margin-top: clamp(4rem, 8vw, 8rem); }
.site-footer svg { display: block; width: 100%; height: 90px; }
.site-footer p { text-align: center; font-size: 0.875rem; color: var(--muted); margin: 0; padding: 0.75rem 0 1.75rem 0; }
.site-footer a { color: var(--navy); font-weight: 600; text-underline-offset: 3px; }

/* Mobile: semua kolom turun di bawah 768px */
@media (max-width: 768px) {
    .block-container, [data-testid="stMainBlockContainer"] { padding: 0.75rem 1rem 0 1rem; }
    [data-testid="stHorizontalBlock"] { flex-wrap: wrap; gap: 1rem; }
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        width: 100% !important;
        flex: 1 1 100% !important;
        min-width: 100% !important;
    }
    .st-key-topbar { position: static; border-radius: 24px; margin: 0.75rem 0 1.25rem 0; padding: 0.75rem 1.15rem; }
    .st-key-topnav { flex-wrap: wrap !important; justify-content: flex-start !important; }
    .pastel-stage { max-width: 100%; margin: 1rem auto 0 auto; }
    .hero-stats { gap: 1.5rem; }
    [class*="st-key-proj_"] { padding: 1rem; }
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
""".replace("__GRAIN__", PAPER_GRAIN_URI)

st.markdown(CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------
def html(block: str) -> None:
    """Render HTML tanpa baris kosong agar tidak dibaca sebagai Markdown."""
    cleaned = "\n".join(line.strip() for line in block.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def wc_filter(fid: str, scale: int = 14, freq: float = 0.04, seed: int = 3) -> str:
    """Filter SVG yang membuat tepi bentuk terlihat seperti sapuan cat air."""
    return (
        f'<filter id="{fid}" x="-20%" y="-20%" width="140%" height="140%">'
        f'<feTurbulence type="fractalNoise" baseFrequency="{freq}" numOctaves="3" seed="{seed}" result="n"/>'
        f'<feDisplacementMap in="SourceGraphic" in2="n" scale="{scale}" xChannelSelector="R" yChannelSelector="G" result="d"/>'
        f'<feGaussianBlur in="d" stdDeviation="0.8"/>'
        "</filter>"
    )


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


def trail_divider() -> None:
    html(
        """
        <div class="trail-divider" aria-hidden="true">
        <svg viewBox="0 0 1200 40" preserveAspectRatio="none" focusable="false">
        <path d="M0 26 C 200 6, 380 38, 600 20 S 1000 6, 1200 24" fill="none" stroke="#212635" stroke-opacity="0.55" stroke-width="2.4" stroke-linecap="round" stroke-dasharray="1 10" vector-effect="non-scaling-stroke"/>
        </svg>
        </div>
        """
    )


# ---------------------------------------------------------------------------
# Ilustrasi SVG (garis tangan + cat air)
# ---------------------------------------------------------------------------
def narrative_map_svg(counts: dict[str, int]) -> str:
    def count_label(cat: str) -> str:
        return f"{counts.get(cat, 0)} entri"

    return f"""
    <div class="hero-visual">
    <svg viewBox="0 0 560 440" role="img" aria-labelledby="map-title map-desc" xmlns="http://www.w3.org/2000/svg">
    <title id="map-title">Peta perjalanan karya</title>
    <desc id="map-desc">Ilustrasi peta cat air. Jalur setapak menghubungkan empat tempat: Tugas Kuliah, Lomba, Research, dan Analisis Spasial.</desc>
    <defs>{wc_filter("wc-hero", 16, 0.035, 7)}{wc_filter("wc-hero-soft", 26, 0.018, 11)}</defs>
    <ellipse cx="290" cy="80" rx="272" ry="76" fill="#4FC3F7" opacity="0.16" filter="url(#wc-hero-soft)"/>
    <path d="M18 428 C 30 330, 120 318, 170 330 C 230 272, 300 300, 340 268 C 400 200, 470 172, 546 160 L 546 430 Z" fill="#7CB342" opacity="0.18" filter="url(#wc-hero-soft)"/>
    <path d="M8 250 C 90 232, 150 262, 220 252 S 330 318, 410 312 S 520 352, 556 344" fill="none" stroke="#4FC3F7" stroke-width="16" stroke-linecap="round" opacity="0.42" filter="url(#wc-hero)"/>
    <g fill="#FAF8F2" stroke="#212635" stroke-width="1.6" stroke-linejoin="round">
    <path d="M64 92 Q62 74 82 76 Q88 58 108 64 Q124 56 130 74 Q148 74 144 92 Z"/>
    <path d="M232 70 Q232 56 248 58 Q254 44 270 50 Q284 44 288 60 Q302 60 298 72 Z"/>
    </g>
    <path d="M70 392 C 120 380, 140 312, 200 300 C 260 288, 300 270, 340 232 C 380 194, 420 124, 470 112" fill="none" stroke="#212635" stroke-width="2.6" stroke-linecap="round" stroke-dasharray="1 9"/>
    <ellipse cx="70" cy="396" rx="38" ry="10" fill="#7CB342" opacity="0.42" filter="url(#wc-hero)"/>
    <path d="M50 394 L50 370 L70 353 L90 370 L90 394 Z" fill="#FFFDF7" stroke="#212635" stroke-width="1.8" stroke-linejoin="round"/>
    <path d="M45 374 L70 350 L95 374" fill="none" stroke="#212635" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M64 394 L64 380 L76 380 L76 394" fill="#F48FB1" fill-opacity="0.6" stroke="#212635" stroke-width="1.6" stroke-linejoin="round"/>
    <text x="102" y="386" class="map-label">Tugas Kuliah</text>
    <text x="102" y="402" class="map-count">{count_label("Tugas Kuliah")}</text>
    <path d="M158 306 Q200 264 242 306 Z" fill="#7CB342" opacity="0.55" filter="url(#wc-hero)"/>
    <path d="M158 306 Q200 264 242 306" fill="none" stroke="#212635" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M200 286 L200 244" stroke="#212635" stroke-width="1.8" stroke-linecap="round"/>
    <path d="M200 245 Q213 241 227 248 Q214 254 200 260 Z" fill="#F48FB1" fill-opacity="0.85" stroke="#212635" stroke-width="1.4" stroke-linejoin="round"/>
    <text x="236" y="326" class="map-label">Lomba</text>
    <text x="236" y="342" class="map-count">{count_label("Lomba")}</text>
    <circle cx="338" cy="194" r="22" fill="#7CB342" opacity="0.6" filter="url(#wc-hero)"/>
    <path d="M320 198 Q316 178 334 173 Q352 168 357 187 Q363 205 346 211 Q328 216 320 198 Z" fill="none" stroke="#212635" stroke-width="1.6" stroke-linejoin="round"/>
    <path d="M338 236 L338 209" stroke="#212635" stroke-width="1.8" stroke-linecap="round"/>
    <circle cx="363" cy="224" r="9" fill="#4FC3F7" fill-opacity="0.3" stroke="#212635" stroke-width="1.8"/>
    <path d="M369 231 L377 240" stroke="#212635" stroke-width="2.2" stroke-linecap="round"/>
    <circle cx="317" cy="186" r="3" fill="#F48FB1"/>
    <circle cx="353" cy="180" r="2.5" fill="#F48FB1"/>
    <text x="318" y="242" text-anchor="end" class="map-label">Research</text>
    <text x="318" y="258" text-anchor="end" class="map-count">{count_label("Research")}</text>
    <ellipse cx="470" cy="114" rx="52" ry="18" fill="#4FC3F7" opacity="0.28" filter="url(#wc-hero)"/>
    <g fill="none" stroke="#212635" stroke-width="1.2" stroke-opacity="0.55">
    <ellipse cx="470" cy="114" rx="44" ry="14"/>
    <ellipse cx="470" cy="114" rx="27" ry="8.5"/>
    </g>
    <path d="M470 114 C 462 102, 455 94, 455 84 A 15 15 0 1 1 485 84 C 485 94, 478 102, 470 114 Z" fill="#4FC3F7" fill-opacity="0.85" stroke="#212635" stroke-width="1.8" stroke-linejoin="round"/>
    <circle cx="470" cy="84" r="5" fill="#FFFDF7" stroke="#212635" stroke-width="1.4"/>
    <text x="470" y="40" text-anchor="middle" class="map-label">Analisis Spasial</text>
    <text x="470" y="56" text-anchor="middle" class="map-count">{count_label("Analisis Spasial")}</text>
    <g stroke="#5E8F2E" stroke-width="1.6" stroke-linecap="round" fill="none">
    <path d="M128 418 q3 -9 6 0 q3 -11 6 0"/>
    <path d="M262 368 q3 -8 6 0 q3 -10 6 0"/>
    <path d="M420 262 q3 -8 6 0 q3 -10 6 0"/>
    </g>
    <g transform="translate(516 396)">
    <path d="M0 -18 L6 4 L0 0 L-6 4 Z" fill="#212635"/>
    <path d="M0 18 L6 -4 L0 0 L-6 -4 Z" fill="none" stroke="#212635" stroke-width="1.2"/>
    <text x="0" y="-24" text-anchor="middle" class="map-count">U</text>
    </g>
    </svg>
    </div>
    """


VIGNETTE_ICONS = {
    "Analisis Spasial": """
        <path d="M70 60 L100 50 L140 62 L170 52 L170 112 L140 122 L100 110 L70 120 Z" fill="#FFFDF7" stroke="#212635" stroke-width="2" stroke-linejoin="round"/>
        <path d="M100 50 L100 110 M140 62 L140 122" stroke="#212635" stroke-width="1.6" stroke-linecap="round"/>
        <path d="M80 104 Q100 80 120 92 T 156 72" fill="none" stroke="#212635" stroke-width="1.8" stroke-linecap="round" stroke-dasharray="1 6"/>
        <path d="M156 76 C 151 69, 147 65, 147 60 A 9 9 0 1 1 165 60 C 165 65, 161 69, 156 76 Z" fill="#F48FB1" stroke="#212635" stroke-width="1.6" stroke-linejoin="round"/>
    """,
    "Lomba": """
        <path d="M60 128 Q120 64 180 128 Z" fill="#7CB342" fill-opacity="0.45"/>
        <path d="M60 128 Q120 64 180 128" fill="none" stroke="#212635" stroke-width="2" stroke-linecap="round"/>
        <path d="M120 97 L120 40" stroke="#212635" stroke-width="2" stroke-linecap="round"/>
        <path d="M120 41 Q138 36 156 45 Q139 53 120 58 Z" fill="#F48FB1" stroke="#212635" stroke-width="1.6" stroke-linejoin="round"/>
        <path d="M84 128 Q100 112 112 104" fill="none" stroke="#212635" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="1 6"/>
    """,
    "Research": """
        <path d="M66 72 Q93 60 120 74 Q147 60 174 72 L174 120 Q147 110 120 122 Q93 110 66 120 Z" fill="#FFFDF7" stroke="#212635" stroke-width="2" stroke-linejoin="round"/>
        <path d="M120 74 L120 122" stroke="#212635" stroke-width="1.6"/>
        <path d="M78 84 Q94 79 108 85 M78 96 Q94 91 108 97 M132 85 Q146 79 162 84" fill="none" stroke="#212635" stroke-width="1.3" stroke-linecap="round" stroke-opacity="0.6"/>
        <circle cx="160" cy="62" r="15" fill="#4FC3F7" fill-opacity="0.3" stroke="#212635" stroke-width="2"/>
        <path d="M171 73 L184 86" stroke="#212635" stroke-width="2.6" stroke-linecap="round"/>
        <path d="M148 104 Q150 92 162 90 Q162 102 148 104 Z" fill="#7CB342" stroke="#212635" stroke-width="1.3"/>
    """,
    "Tugas Kuliah": """
        <path d="M82 44 L152 44 Q158 44 158 50 L158 118 Q158 124 152 124 L82 124 Z" fill="#FFFDF7" stroke="#212635" stroke-width="2" stroke-linejoin="round"/>
        <g fill="#FAF8F2" stroke="#212635" stroke-width="1.4">
        <circle cx="82" cy="56" r="3.5"/><circle cx="82" cy="72" r="3.5"/><circle cx="82" cy="88" r="3.5"/><circle cx="82" cy="104" r="3.5"/>
        </g>
        <path d="M96 64 L144 64 M96 78 L144 78 M96 92 L130 92" stroke="#212635" stroke-width="1.3" stroke-linecap="round" stroke-opacity="0.55"/>
        <path d="M146 122 L180 88 L188 96 L154 130 Z" fill="#F48FB1" fill-opacity="0.8" stroke="#212635" stroke-width="1.6" stroke-linejoin="round"/>
        <path d="M146 122 L142 134 L154 130" fill="#FFFDF7" stroke="#212635" stroke-width="1.6" stroke-linejoin="round"/>
    """,
}


def vignette_svg(category: str, uid: str) -> str:
    style = CATEGORY_STYLE.get(category, CATEGORY_STYLE["Tugas Kuliah"])
    fid = f"wc-{uid}"
    icon = VIGNETTE_ICONS.get(category, VIGNETTE_ICONS["Tugas Kuliah"])
    return f"""
    <div class="vignette" aria-hidden="true">
    <svg viewBox="0 0 240 160" focusable="false" xmlns="http://www.w3.org/2000/svg">
    <defs>{wc_filter(fid, 18, 0.03, len(uid) + 3)}</defs>
    <path d="M28 118 C 16 70, 78 26, 130 34 C 192 42, 228 80, 214 118 C 200 152, 58 156, 28 118 Z" fill="{style['wash']}" opacity="0.34" filter="url(#{fid})"/>
    <path d="M22 140 Q120 126 218 140" fill="none" stroke="#212635" stroke-opacity="0.5" stroke-width="1.8" stroke-linecap="round" stroke-dasharray="1 8"/>
    {icon}
    </svg>
    </div>
    """


EMPTY_ICON = """
<div class="empty-icon" aria-hidden="true">
<svg viewBox="0 0 96 96" focusable="false" xmlns="http://www.w3.org/2000/svg">
<circle cx="48" cy="48" r="36" fill="#4FC3F7" fill-opacity="0.18"/>
<circle cx="48" cy="48" r="30" fill="none" stroke="#212635" stroke-width="2" stroke-dasharray="1 7" stroke-linecap="round"/>
<path d="M48 22 L55 48 L48 44 L41 48 Z" fill="#212635"/>
<path d="M48 74 L55 48 L48 52 L41 48 Z" fill="#FFFDF7" stroke="#212635" stroke-width="1.6" stroke-linejoin="round"/>
<circle cx="48" cy="48" r="3" fill="#F48FB1" stroke="#212635" stroke-width="1.2"/>
</svg>
</div>
"""

FOOTER_HILLS = """
<svg viewBox="0 0 1200 90" preserveAspectRatio="none" aria-hidden="true" focusable="false" xmlns="http://www.w3.org/2000/svg">
<defs>{filter}</defs>
<path d="M0 70 C 160 30, 300 40, 460 58 C 620 76, 760 26, 920 34 C 1040 40, 1120 56, 1200 50 L1200 90 L0 90 Z" fill="#4FC3F7" opacity="0.2" filter="url(#wc-foot)"/>
<path d="M0 80 C 200 50, 360 70, 560 62 C 760 54, 900 74, 1200 64 L1200 90 L0 90 Z" fill="#7CB342" opacity="0.3" filter="url(#wc-foot)"/>
<path d="M40 74 C 300 50, 520 76, 760 60 S 1100 58, 1160 56" fill="none" stroke="#212635" stroke-opacity="0.55" stroke-width="2.4" stroke-linecap="round" stroke-dasharray="1 10" vector-effect="non-scaling-stroke"/>
</svg>
""".replace("{filter}", wc_filter("wc-foot", 20, 0.02, 5))


# ---------------------------------------------------------------------------
# State dan callback navigasi
# ---------------------------------------------------------------------------
st.session_state.setdefault("nav", "Beranda")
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
                with st.expander("Rincian: latar belakang, metode, dan hasil"):
                    st.markdown("**Latar belakang**")
                    st.write(proj["problem"])
                    st.markdown("**Metode & data**")
                    st.write(proj["method"])
                    st.markdown("**Hasil & dampak**")
                    st.write(proj["result"])
                    if proj["link_url"]:
                        st.link_button(proj["link_label"], proj["link_url"])
                    else:
                        st.caption("Lampiran belum ditautkan.")


def brand_badge_svg() -> str:
    return (
        '<span class="brand-badge" aria-hidden="true">'
        '<svg width="24" height="24" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg">'
        '<path d="M14 25 C14 25 22 17.5 22 11.5 A8 8 0 1 0 6 11.5 C6 17.5 14 25 14 25 Z" fill="#7CB342"/>'
        '<circle cx="11.2" cy="10.8" r="1.35" fill="#FFFFFF"/>'
        '<circle cx="16.8" cy="10.8" r="1.35" fill="#FFFFFF"/>'
        '<path d="M11.6 14 Q14 16.2 16.4 14" stroke="#FFFFFF" stroke-width="1.4" stroke-linecap="round"/>'
        '</svg></span>'
    )


def pastel_collage_html(counts: dict[str, int]) -> str:
    return f"""
    <div class="pastel-stage" role="img" aria-label="Kolase kartu kategori portofolio: Analisis Spasial, Lomba, dan Research">
        <div class="cloud-puff cloud-1" aria-hidden="true"></div>
        <div class="cloud-puff cloud-2" aria-hidden="true"></div>
        <div class="pastel-tile tile-top">
            <div class="tile-title">Analisis Spasial</div>
            <div class="tile-sub">{counts.get("Analisis Spasial", 0)} entri</div>
        </div>
        <div class="pastel-tile tile-right">
            <div class="tile-title">Lomba</div>
            <div class="tile-sub">{counts.get("Lomba", 0)} entri</div>
        </div>
        <div class="pastel-tile tile-left">
            <div class="tile-title">Research</div>
            <div class="tile-sub">{counts.get("Research", 0)} entri</div>
        </div>
    </div>
    """


# ---------------------------------------------------------------------------
# Bar atas (Floating sticky pill navbar: Logo kiri | Menu tengah | 1 CTA kanan)
# ---------------------------------------------------------------------------
current_page = st.session_state.get("nav", "Beranda")
with st.container(key="topbar"):
    col_brand, col_nav, col_actions = st.columns([1.0, 2.5, 1.0], vertical_alignment="center")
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
            st.button("Lihat Karya", key="top_btn_karya", type="primary", on_click=go_to, args=("Jejak Karya", "Semua"))


# ---------------------------------------------------------------------------
# Halaman
# ---------------------------------------------------------------------------
def page_home() -> None:
    counts = category_counts()
    total_projects = len(PROJECTS)
    total_categories = len(CATEGORY_STYLE)
    total_tools = sum(len(items) for items in SKILLS.values())

    col_text, col_visual = st.columns([1.05, 1.0], gap="large", vertical_alignment="center")

    with col_text:
        draft = (
            '<div class="draft-note">Draft: karya masih contoh</div>'
            if IS_SAMPLE_DATA
            else ""
        )
        html(
            f"""
            <div class="rise">
            {draft}
            <h1 class="hero-name">Peta karya yang<br><span class="hero-gradient">bercerita dan</span><br>bermakna</h1>
            <p class="hero-bio">{escape(PROFILE['bio'])}</p>
            </div>
            """
        )
        with st.container(horizontal=True, gap="small"):
            st.button("Telusuri jejak karya", key="cta_karya", type="primary", on_click=go_to, args=("Jejak Karya",))
            st.button("Buka peta interaktif", key="cta_peta", on_click=go_to, args=("Peta Interaktif",))

        html(
            f"""
            <div class="hero-stats rise">
                <div class="hero-stat">
                    <span class="hero-stat-num">{total_projects}</span>
                    <span class="hero-stat-label">Entri Karya</span>
                </div>
                <div class="hero-stat">
                    <span class="hero-stat-num">{total_categories}</span>
                    <span class="hero-stat-label">Kategori</span>
                </div>
                <div class="hero-stat">
                    <span class="hero-stat-num">{total_tools}</span>
                    <span class="hero-stat-label">Tools & Skill</span>
                </div>
            </div>
            """
        )

    with col_visual:
        html(pastel_collage_html(counts))
        html('<p class="map-hint" style="text-align:center;">Pintasan kategori karya:</p>')
        with st.container(horizontal=True, horizontal_alignment="center", gap="small", key="map_stops"):
            for cat in TRAIL_ORDER:
                st.button(
                    f"{cat} ({counts.get(cat, 0)})",
                    key=f"stop_{CATEGORY_STYLE[cat]['slug']}",
                    on_click=go_to,
                    args=("Jejak Karya", cat),
                )

    trail_divider()

    html(
        """
        <div class="rise">
        <h2 class="section-title">Karya pilihan</h2>
        <p class="section-intro">Titik yang paling layak dikunjungi lebih dulu.</p>
        </div>
        """
    )
    featured = next((p for p in PROJECTS if p.get("featured")), PROJECTS[0] if PROJECTS else None)
    if featured:
        project_card(featured, 0, heading="h3", show_details=False)
        with st.container(horizontal=True, horizontal_alignment="right"):
            st.button("Lihat semua karya", key="see_all", on_click=go_to, args=("Jejak Karya", "Semua"))
    else:
        empty_state("featured", "Belum ada karya", "Tambahkan proyek pertama di data/projects.py.")

    trail_divider()

    col_intro, col_skills = st.columns([1, 1.6], gap="large")
    with col_intro:
        html(
            """
            <h2 class="section-title">Keahlian & tools</h2>
            <p class="section-intro">Bekal yang dipakai di sepanjang proyek pada peta ini.</p>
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
        <h1 class="page-title">Jejak karya</h1>
        <p class="page-lead">Setiap karya adalah satu titik di jalur. Saring menurut kategori, atau cari metode dan tools tertentu.</p>
        </div>
        """
    )
    col_cat, col_q = st.columns([1.6, 1], vertical_alignment="bottom")
    with col_cat:
        st.segmented_control("Kategori", FILTER_OPTIONS, key="cat", required=True)
    with col_q:
        st.text_input("Cari judul, metode, atau tools", key="q", placeholder="Contoh: QGIS, NDVI, Voronoi")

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

    html(f'<p class="work-index">{len(filtered)} dari {len(PROJECTS)} karya ditampilkan</p>')

    if not filtered:
        empty_state(
            "projects",
            "Belum ada karya yang cocok",
            "Coba kata kunci lain, atau tampilkan lagi semua kategori.",
            button=("Tampilkan semua karya", reset_project_filters),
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
        <h1 class="page-title">Peta interaktif</h1>
        <p class="page-lead">Demo analisis kerentanan: saring kelas risiko dan nilai NDVI, lalu bandingkan hasilnya di peta 2D, kolom 3D, dan tabel atribut.</p>
        <p class="sample-note">Contoh data: delapan titik fiktif di sekitar Jakarta, dipakai sebagai demo sebelum diganti dataset dari proyek asli.</p>
        </div>
        """
    )

    loading = st.empty()
    loading.markdown(
        '<div class="skeleton-stack" aria-label="Memuat data peta" role="status">'
        '<div class="skeleton" style="height:56px"></div>'
        '<div class="skeleton" style="height:320px"></div>'
        "</div>",
        unsafe_allow_html=True,
    )
    try:
        df_map = load_spatial_data()
        if df_map.empty:
            raise ValueError("dataset spasial kosong")
    except Exception as exc:  # noqa: BLE001
        loading.empty()
        st.error(f"Data peta gagal dimuat ({exc}). Periksa file dataset lalu muat ulang halaman.")
        return
    loading.empty()

    col_risk, col_ndvi = st.columns([1.3, 1.2], vertical_alignment="bottom")
    with col_risk:
        st.multiselect("Kelas risiko", RISK_OPTIONS, key="risk")
    with col_ndvi:
        st.slider("Nilai NDVI minimum", 0.0, 0.8, step=0.05, key="ndvi")

    risk = st.session_state.get("risk") or []
    ndvi = st.session_state.get("ndvi", 0.0)
    df = df_map[(df_map["kategori"].isin(risk)) & (df_map["ndvi"] >= ndvi)].copy()

    m1, m2, m3 = st.columns(3)
    m1.metric("Titik terpilih", len(df))
    m2.metric("Rata-rata indeks risiko", f"{df['indeks_risiko'].mean():.1f}" if not df.empty else "-")
    m3.metric("Rata-rata NDVI", f"{df['ndvi'].mean():.2f}" if not df.empty else "-")

    if df.empty:
        empty_state(
            "map",
            "Tidak ada titik yang lolos filter",
            "Pilih minimal satu kelas risiko atau turunkan nilai NDVI minimum.",
            button=("Atur ulang filter", reset_map_filters),
        )
        return

    legend = "".join(
        f'<span class="legend-item"><span class="legend-dot" style="background:{RISK_COLORS[k]}"></span>{k}</span>'
        for k in ["Rendah", "Sedang", "Tinggi"]
    )

    tab_2d, tab_3d, tab_table = st.tabs(["Peta 2D", "Kolom 3D", "Tabel atribut"])

    with tab_2d:
        try:
            fmap = folium.Map(location=[df["lat"].mean(), df["lon"].mean()], zoom_start=12, tiles="CartoDB Voyager")
            folium.TileLayer("OpenStreetMap", name="OpenStreetMap").add_to(fmap)
            for _, row in df.iterrows():
                color = RISK_COLORS.get(row["kategori"], "#212635")
                popup = (
                    f"<b>{escape(str(row['nama']))}</b><br>"
                    f"Kelas risiko: {escape(str(row['kategori']))}<br>"
                    f"Indeks risiko: {row['indeks_risiko']}<br>"
                    f"NDVI: {row['ndvi']}"
                )
                folium.CircleMarker(
                    location=[row["lat"], row["lon"]],
                    radius=8 + row["indeks_risiko"] / 12,
                    color="#212635",
                    weight=1.5,
                    fill=True,
                    fill_color=color,
                    fill_opacity=0.8,
                    popup=folium.Popup(popup, max_width=240),
                    tooltip=f"{row['nama']} ({row['kategori']})",
                ).add_to(fmap)
            folium.LayerControl().add_to(fmap)
            st_folium(fmap, height=460, returned_objects=[], use_container_width=True)
            html(f'<div class="map-legend" aria-label="Legenda kelas risiko">{legend}</div>')
        except Exception as exc:  # noqa: BLE001
            st.error(f"Peta 2D gagal ditampilkan ({exc}).")

    with tab_3d:
        try:
            def hex_rgba(hex_color: str) -> list[int]:
                h = hex_color.lstrip("#")
                return [int(h[i : i + 2], 16) for i in (0, 2, 4)] + [215]

            df["color"] = df["kategori"].map(lambda k: hex_rgba(RISK_COLORS.get(k, "#212635")))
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
                    map_style="light",
                    tooltip={
                        "html": "<b>{nama}</b><br/>Kelas risiko: {kategori}<br/>Indeks risiko: {indeks_risiko}<br/>NDVI: {ndvi}",
                        "style": {"backgroundColor": "#212635", "color": "#FAF8F2"},
                    },
                )
            )
            html(f'<div class="map-legend" aria-label="Legenda kelas risiko">{legend}</div>')
        except Exception as exc:  # noqa: BLE001
            st.error(f"Peta 3D gagal ditampilkan ({exc}).")

    with tab_table:
        st.dataframe(
            df[["nama", "kategori", "indeks_risiko", "ndvi", "lat", "lon"]].rename(
                columns={"nama": "Nama", "kategori": "Kelas risiko", "indeks_risiko": "Indeks risiko", "ndvi": "NDVI", "lat": "Lintang", "lon": "Bujur"}
            ),
            hide_index=True,
            column_config={
                "Lintang": st.column_config.NumberColumn(format="%.4f"),
                "Bujur": st.column_config.NumberColumn(format="%.4f"),
            },
        )


def page_contact() -> None:
    html(
        """
        <div class="fade">
        <h1 class="page-title">Kontak & CV</h1>
        <p class="page-lead">Untuk diskusi riset geospasial, ajakan tim lomba, atau peluang magang.</p>
        </div>
        """
    )
    col_contact, col_cv = st.columns([1, 1], gap="large")

    with col_contact:
        html('<h2 class="section-title">Kanal kontak</h2>')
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
        items += f'<li><span class="contact-label">Domisili</span><span>{escape(PROFILE["location"])}</span></li>'
        html(f'<ul class="contact-list">{items}</ul>')
        if missing:
            html(f'<p class="contact-missing">Belum ditambahkan: {escape(", ".join(missing))}.</p>')

    with col_cv:
        html('<h2 class="section-title">Curriculum vitae</h2>')
        cv_path = Path(__file__).parent / "assets" / "CV.pdf"
        if cv_path.exists():
            st.download_button("Unduh CV (PDF)", data=cv_path.read_bytes(), file_name=cv_path.name, mime="application/pdf", type="primary")
        else:
            empty_state(
                "cv",
                "CV belum diunggah",
                "Taruh file PDF di assets/CV.pdf agar tombol unduh muncul di sini. Sementara itu, kode proyek bisa dilihat di GitHub.",
                link=("Lihat profil GitHub", PROFILE["github"]) if PROFILE["github"] else None,
            )


PAGES = {
    "Beranda": page_home,
    "Jejak Karya": page_projects,
    "Peta Interaktif": page_map,
    "Kontak & CV": page_contact,
}
PAGES.get(st.session_state.get("nav", "Beranda"), page_home)()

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
    {FOOTER_HILLS}
    <p>{escape(PROFILE['name'])} · Dibuat dengan Streamlit{github_link}</p>
    </footer>
    """
)
