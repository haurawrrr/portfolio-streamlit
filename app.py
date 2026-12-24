"""
Portofolio web satu halaman (single-page) Haura Shafiyyah (Streamlit).
Tema gelap atmosferik terinspirasi A-SPACE dengan latar foto udara di area Hero.
"""

import base64
from html import escape
from pathlib import Path

import streamlit as st

from data.projects import (
    PROFILE,
    PROJECTS,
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
TRAIL_ORDER = ["Analisis Spasial", "Lomba", "Research", "Tugas Kuliah"]
FILTER_OPTIONS = ["Semua", "Analisis Spasial", "Lomba", "Research", "Tugas Kuliah"]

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

html, [data-testid="stMain"] {
    scroll-behavior: smooth !important;
}

/* Latar polos gelap #050911; foto udara hanya di area hero atas halaman utama */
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

/* Anchor target offset agar tidak tertutup fixed navbar saat smooth scroll */
.section-anchor {
    scroll-margin-top: 8.5rem;
}

/* Aksesibilitas dasar */
a, button, summary, [role="button"], [role="tab"], [data-baseweb="select"] { cursor: pointer; }
button:disabled { cursor: not-allowed; opacity: 0.5; }
a:focus-visible, button:focus-visible, summary:focus-visible {
    outline: 2px solid var(--accent-bright);
    outline-offset: 2px;
}

/* Gerak masuk halus */
@keyframes rise { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: translateY(0); } }
.rise { animation: rise 420ms var(--ease) backwards; }

/* Floating fixed pill navbar (smooth scroll anchor links, 100% simetris & tetap muncul saat scroll) */
nav.floating-nav {
    position: fixed;
    top: 3.1rem;
    left: 50%;
    transform: translateX(-50%);
    width: min(1164px, calc(100vw - 2.5rem));
    z-index: 9999;
    display: grid;
    grid-template-columns: 1fr auto 1fr;
    align-items: center;
    gap: 1rem;
    background: rgba(9, 17, 29, 0.86);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(123, 176, 242, 0.28);
    border-radius: 999px;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.48);
    padding: 0.6rem 1.65rem;
}
.nav-brand {
    display: inline-flex;
    align-items: center;
    gap: 0.65rem;
    text-decoration: none !important;
    justify-self: start;
}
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
.brand-name {
    font-size: 1.08rem;
    font-weight: 700;
    color: var(--ink) !important;
    letter-spacing: 0.01em;
    white-space: nowrap;
}
.nav-links {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 1.75rem;
}
.nav-links a {
    font-size: 0.94rem;
    font-weight: 500;
    color: var(--muted) !important;
    text-decoration: none !important;
    white-space: nowrap;
    padding: 0.35rem 0.15rem;
    border-bottom: 2px solid transparent;
    transition: color 180ms ease-out, border-color 180ms ease-out;
}
.nav-links a:hover, .nav-links a:focus-visible {
    color: var(--ink) !important;
    border-bottom-color: var(--accent-bright);
}
.nav-cta-wrap {
    display: inline-flex;
    justify-self: end;
}
a.nav-cta {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    height: 38px;
    padding: 0 1.2rem;
    border-radius: 999px;
    background: var(--accent);
    border: 1px solid rgba(123, 176, 242, 0.42);
    color: #FFFFFF !important;
    font-size: 0.875rem;
    font-weight: 600;
    text-decoration: none !important;
    box-shadow: 0 6px 18px rgba(84, 137, 206, 0.28);
    transition: background 180ms ease-out, transform 180ms ease-out, box-shadow 180ms ease-out;
    white-space: nowrap;
}
a.nav-cta:hover {
    background: var(--accent-hover);
    transform: translateY(-1px);
    box-shadow: 0 8px 22px rgba(104, 160, 230, 0.36);
}

/* Hero CTA anchor buttons */
.hero-actions {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.85rem;
    margin-bottom: 0.25rem;
}
a.btn-primary-link {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-height: 44px;
    padding: 0.55rem 1.5rem;
    border-radius: 10px;
    background: var(--accent);
    border: 1px solid rgba(123, 176, 242, 0.4);
    color: #FFFFFF !important;
    font-size: 0.94rem;
    font-weight: 600;
    text-decoration: none !important;
    box-shadow: 0 6px 20px rgba(84, 137, 206, 0.28);
    transition: background 180ms ease-out, transform 180ms ease-out, box-shadow 180ms ease-out;
}
a.btn-primary-link:hover {
    background: var(--accent-hover);
    transform: translateY(-2px);
    box-shadow: 0 10px 26px rgba(104, 160, 230, 0.36);
}
a.btn-secondary-link {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-height: 44px;
    padding: 0.55rem 1.5rem;
    border-radius: 10px;
    background: rgba(13, 25, 41, 0.72);
    border: 1px solid rgba(123, 176, 242, 0.38);
    color: var(--ink) !important;
    font-size: 0.94rem;
    font-weight: 600;
    text-decoration: none !important;
    transition: background 180ms ease-out, border-color 180ms ease-out, transform 180ms ease-out;
}
a.btn-secondary-link:hover {
    background: rgba(84, 137, 206, 0.18);
    border-color: var(--accent-bright);
    transform: translateY(-1px);
}

/* Tombol Streamlit (untuk filter kartu kategori & CV) */
.stButton > button, .stDownloadButton > button, .stLinkButton > a {
    min-height: 42px;
    border-radius: 10px;
    padding: 0.45rem 1.3rem;
    font-weight: 600;
    transition: background 200ms ease-out, box-shadow 200ms ease-out, transform 200ms ease-out, border-color 200ms ease-out;
}
.stButton > button p, .stDownloadButton > button p, .stLinkButton > a p { font-weight: 600; font-size: 0.92rem; }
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
    transform: translateY(-1px);
}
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
    margin: 2.5rem 0 2.5rem 0;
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

/* 4 Kartu Kategori di bawah Hero (gaya A-SPACE) */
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
.cat-card-icon { display: flex; justify-content: center; align-items: center; margin-bottom: 0.9rem; }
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
.cat-card-sub { font-size: 0.85rem; color: var(--muted); margin: 0 0 1rem 0; }
[class*="st-key-cat_card_"] .stButton { display: flex; justify-content: center; }
[class*="st-key-cat_card_"] .stButton > button { min-height: 36px; padding: 0.3rem 1.1rem; }
[class*="st-key-cat_card_"] .stButton > button p { font-size: 0.84rem; }

/* Pemisah gelombang halus A-SPACE yang mengalir mulus */
.wave-divider {
    margin: clamp(2.75rem, 5.5vw, 4.5rem) 0;
    overflow: hidden;
    -webkit-mask-image: linear-gradient(90deg, transparent 0%, #000 10%, #000 90%, transparent 100%);
    mask-image: linear-gradient(90deg, transparent 0%, #000 10%, #000 90%, transparent 100%);
}
.wave-divider svg { display: block; width: 100%; height: 54px; overflow: visible; }
@keyframes waveLeft { from { transform: translateX(0); } to { transform: translateX(-1200px); } }
@keyframes waveRight { from { transform: translateX(-1200px); } to { transform: translateX(0); } }
.wave-track-1 { animation: waveLeft 11s linear infinite; will-change: transform; }
.wave-track-2 { animation: waveRight 16s linear infinite; will-change: transform; }
.wave-track-3 { animation: waveLeft 21s linear infinite; will-change: transform; }
.trail-connector { width: 0; height: 32px; margin: 0.35rem auto; border-left: 2px dotted rgba(123, 176, 242, 0.35); }

/* Judul seksi */
.section-kicker {
    font-family: var(--mono);
    font-size: 0.78rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--accent-bright);
    margin: 0 0 0.35rem 0;
}
h2.section-title {
    font-size: 2rem !important;
    font-weight: 700 !important;
    line-height: 1.2 !important;
    color: var(--ink);
    margin: 0 0 0.45rem 0 !important;
    padding: 0 !important;
}
.section-intro { color: var(--muted); max-width: 62ch; font-size: 1.02rem; line-height: 1.65; margin: 0 0 1.4rem 0; }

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
    font-size: 1.4rem !important;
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

/* Kartu Off the clock */
[class*="st-key-off_card_"] {
    background: var(--surface);
    backdrop-filter: blur(10px);
    -webkit-backdrop-filter: blur(10px);
    border: 1px solid var(--line);
    border-radius: var(--r-sm);
    padding: 1.45rem 1.5rem;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.28);
}
.off-card-kicker {
    font-family: var(--mono);
    font-size: 0.74rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--accent-bright);
    margin: 0 0 0.4rem 0;
}
.off-card-title { font-size: 1.2rem; font-weight: 700; color: var(--ink); margin: 0 0 0.5rem 0; }
.off-card-body { font-size: 0.95rem; line-height: 1.65; color: var(--muted); margin: 0; }

/* Empty state */
[class*="st-key-empty_"] {
    align-items: center;
    text-align: center;
    background: var(--surface);
    border: 1px dashed var(--line-strong);
    border-radius: var(--r-md);
    padding: 2rem 1.5rem;
}
[class*="st-key-empty_"] .stButton, [class*="st-key-empty_"] .stLinkButton { display: flex; justify-content: center; }
.empty-icon svg { width: 72px; height: 72px; margin: 0 auto; display: block; }
h3.empty-title { font-size: 1.2rem !important; font-weight: 700 !important; color: var(--ink); margin: 0.6rem 0 0.3rem 0 !important; padding: 0 !important; }
.empty-body { color: var(--muted); max-width: 48ch; margin: 0 auto 0.65rem auto; line-height: 1.6; }

/* Kontak */
.contact-list { list-style: none; padding: 0; margin: 0 0 1rem 0; }
.contact-list li { padding: 0.85rem 0; border-bottom: 1px solid rgba(104, 160, 230, 0.18); display: flex; flex-wrap: wrap; gap: 0.25rem 1rem; align-items: baseline; }
.contact-label { font-family: var(--mono); font-size: 0.8rem; color: var(--muted); min-width: 6rem; }
.contact-list a { color: var(--accent-bright); font-weight: 600; text-underline-offset: 3px; word-break: break-all; }
.contact-missing { color: var(--muted); font-size: 0.9rem; }

/* Footer */
.site-footer { margin-top: clamp(3.5rem, 7vw, 5.5rem); border-top: 1px solid rgba(104, 160, 230, 0.18); padding: 1.75rem 0 2.25rem 0; }
.site-footer p { text-align: center; font-size: 0.875rem; color: var(--muted); margin: 0; }
.site-footer a { color: var(--accent-bright); font-weight: 600; text-underline-offset: 3px; }

/* Mobile */
@media (max-width: 820px) {
    .block-container, [data-testid="stMainBlockContainer"] { padding: 1rem 1rem 0 1rem; }
    nav.floating-nav {
        position: sticky;
        top: 3rem;
        left: auto;
        transform: none;
        width: 100%;
        grid-template-columns: 1fr auto;
        border-radius: 20px;
        padding: 0.65rem 1rem;
        margin-bottom: 1.25rem;
    }
    .nav-links {
        grid-column: 1 / -1;
        order: 3;
        justify-content: flex-start;
        flex-wrap: wrap;
        gap: 0.9rem;
        padding-top: 0.35rem;
        border-top: 1px solid rgba(123, 176, 242, 0.15);
    }
    [data-testid="stHorizontalBlock"] { flex-wrap: wrap; gap: 1rem; }
    [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        width: 100% !important;
        flex: 1 1 100% !important;
        min-width: 100% !important;
    }
    .hero-wrap { padding: 0.75rem 0 0.5rem 0; }
    .hero-stats { gap: 1.75rem; }
    [class*="st-key-proj_"] { padding: 1.1rem; }
}

@media (prefers-reduced-motion: reduce) {
    html, [data-testid="stMain"] { scroll-behavior: auto !important; }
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
# Helper & Ikon Line-Art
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
# State & callback navigasi / filter
# ---------------------------------------------------------------------------
st.session_state.setdefault("view", "main")
st.session_state.setdefault("cat", "Semua")
st.session_state.setdefault("q", "")


def open_work_log(category: str = "Semua") -> None:
    st.session_state.view = "work_log"
    st.session_state.cat = category
    st.session_state.q = ""


def back_to_main() -> None:
    st.session_state.view = "main"


def reset_project_filters() -> None:
    st.session_state.cat = "Semua"
    st.session_state.q = ""


def empty_state(key: str, title: str, body: str, button: tuple[str, object] | None = None, link: tuple[str, str] | None = None) -> None:
    with st.container(key=f"empty_{key}"):
        html(f'{EMPTY_ICON}<h3 class="empty-title">{escape(title)}</h3><p class="empty-body">{escape(body)}</p>')
        if button:
            label, callback = button
            st.button(label, key=f"empty_btn_{key}", on_click=callback, type="primary")
        elif link:
            label, url = link
            st.link_button(label, url)


def project_card(proj: dict, position: int) -> None:
    uid = proj["id"].replace("-", "_")
    vignette_first = position % 2 == 0
    with st.container(key=f"proj_{uid}"):
        spec = [1, 1.5] if vignette_first else [1.5, 1]
        cols = st.columns(spec, gap="large", vertical_alignment="center")
        vis_col, text_col = (cols[0], cols[1]) if vignette_first else (cols[1], cols[0])
        with vis_col:
            html(vignette_svg(proj["category"], uid))
        with text_col:
            html(
                f"""
                <div class="work-meta">
                <span class="work-index">{escape(proj['index'])} · {escape(proj['year'])}</span>
                {category_chip(proj['category'])}
                <span class="work-index">{escape(proj['role'])}</span>
                </div>
                <h3 class="work-title">{escape(proj['title'])}</h3>
                <p class="work-summary">{escape(proj['summary'])}</p>
                {tool_tags(proj['tools'])}
                """
            )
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
# Routing: Halaman Utama (Single-Page) vs Halaman Dedicated Work Log
# ---------------------------------------------------------------------------
if st.session_state.get("view", "main") == "work_log":
    st.markdown(
        "<style>.block-container, [data-testid='stMainBlockContainer'] { padding-top: 2.5rem !important; }</style>",
        unsafe_allow_html=True,
    )
    # Topbar halaman Work Log dengan tombol kembali yang jelas
    col_back, col_wl_title = st.columns([1, 3], vertical_alignment="center")
    with col_back:
        st.button("Back to portfolio", key="btn_back_main", on_click=back_to_main)
    with col_wl_title:
        html(
            f"""
            <div style="display:flex; justify-content:flex-end; align-items:center; gap:0.6rem;">
                {brand_badge_svg()}
                <span class="brand-name">{escape(PROFILE['name'])}</span>
            </div>
            """
        )

    html(
        """
        <section class="rise" style="margin-top: 1.25rem;">
            <p class="section-kicker">Full Archive</p>
            <h1 class="hero-name" style="font-size: clamp(2.1rem, 4vw, 3rem) !important; margin-bottom: 0.5rem !important;">Work Log</h1>
            <p class="section-intro">Coursework, competitions, and research, grouped by category.</p>
        </section>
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
    else:
        for i, proj in enumerate(filtered):
            if i > 0:
                html('<div class="trail-connector" aria-hidden="true"></div>')
            project_card(proj, i)

else:
    # Foto latar hanya muncul di area Hero atas halaman utama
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

    # Fixed Floating Pill Navbar (smooth-scroll anchor links)
    html(
        f"""
        <nav class="floating-nav" aria-label="Main navigation">
            <a class="nav-brand" href="#who-i-am">
                {brand_badge_svg()}
                <span class="brand-name">{escape(PROFILE['name'])}</span>
            </a>
            <div class="nav-links">
                <a href="#who-i-am">Who I am</a>
                <a href="#work">Work I've done</a>
                <a href="#off-the-clock">Off the clock</a>
                <a href="#say-hello">Say hello!</a>
            </div>
            <div class="nav-cta-wrap">
                <a class="nav-cta" href="#work">View Work</a>
            </div>
        </nav>
        """
    )

    # -----------------------------------------------------------------------
    # SEKSI 1: WHO I AM (Hero + Stats + 4 Kartu Kategori + Skills)
    # -----------------------------------------------------------------------
    counts = category_counts()
    total_projects = len(PROJECTS)
    total_categories = len(CATEGORY_STYLE)
    total_tools = sum(len(items) for items in SKILLS.values())

    html(
        f"""
        <section id="who-i-am" class="section-anchor">
            <div class="hero-wrap rise">
                <h1 class="hero-name">Cities and mobility,<br><span class="hero-accent">mapped</span><br>with data</h1>
                <p class="hero-bio">{escape(PROFILE['bio'])}</p>
                <div class="hero-actions">
                    <a class="btn-primary-link" href="#work">Explore my work</a>
                    <a class="btn-secondary-link" href="#say-hello">Say hello!</a>
                </div>
            </div>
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
        </section>
        """
    )

    # 4 Kartu Kategori di bawah Hero (klik langsung membuka halaman Work Log terfilter)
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
                    on_click=open_work_log,
                    args=(cat,),
                )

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

    # -----------------------------------------------------------------------
    # SEKSI 2: WORK I'VE DONE (Selected Work saja + tombol See all work)
    # -----------------------------------------------------------------------
    wave_divider()

    html(
        """
        <section id="work" class="section-anchor">
            <p class="section-kicker">Selected Work</p>
            <h2 class="section-title">Work I've done</h2>
            <p class="section-intro">Selected highlights from spatial analysis, competitions, and research.</p>
        </section>
        """
    )

    selected_works = [p for p in PROJECTS if p.get("featured")] or PROJECTS[:2]
    for i, proj in enumerate(selected_works):
        if i > 0:
            html('<div class="trail-connector" aria-hidden="true"></div>')
        project_card(proj, i)

    st.write("")
    with st.container(horizontal=True, horizontal_alignment="center"):
        st.button(
            "See all work",
            key="btn_see_all_work",
            type="primary",
            on_click=open_work_log,
            args=("Semua",),
        )

    # -----------------------------------------------------------------------
    # SEKSI 3: OFF THE CLOCK
    # -----------------------------------------------------------------------
    wave_divider()

    html(
        """
        <section id="off-the-clock" class="section-anchor">
            <p class="section-kicker">Personal</p>
            <h2 class="section-title">Off the clock</h2>
            <p class="section-intro">Things I enjoy, notice, and spend time on outside maps, transport data, and studio deadlines.</p>
        </section>
        """
    )

    oc1, oc2, oc3 = st.columns(3, gap="medium")
    with oc1:
        with st.container(key="off_card_1"):
            html(
                """
                <p class="off-card-kicker">01 · Interests</p>
                <h3 class="off-card-title">Beyond the Desk</h3>
                <p class="off-card-body">Space for your personal hobbies, creative outlets, sports, music, or books you are currently into.</p>
                """
            )
    with oc2:
        with st.container(key="off_card_2"):
            html(
                """
                <p class="off-card-kicker">02 · Places</p>
                <h3 class="off-card-title">Favorite Spots & Walks</h3>
                <p class="off-card-body">Space for favorite cities, transit rides, coffee spots, or places you love observing on foot.</p>
                """
            )
    with oc3:
        with st.container(key="off_card_3"):
            html(
                """
                <p class="off-card-kicker">03 · Moments</p>
                <h3 class="off-card-title">Photo Journal / Notes</h3>
                <p class="off-card-body">Ready for a photo gallery, short reflections, or volunteering stories you want to share here.</p>
                """
            )

    # -----------------------------------------------------------------------
    # SEKSI 4: SAY HELLO!
    # -----------------------------------------------------------------------
    wave_divider()

    html(
        """
        <section id="say-hello" class="section-anchor">
            <p class="section-kicker">Get in Touch</p>
            <h2 class="section-title">Say hello!</h2>
            <p class="section-intro">Have a project or collaboration in mind? Get in touch through this page or download the CV.</p>
        </section>
        """
    )

    col_contact, col_cv = st.columns([1, 1], gap="large")
    with col_contact:
        html('<h3 class="work-title" style="font-size:1.25rem !important;">Contact Channels</h3>')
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
        html('<h3 class="work-title" style="font-size:1.25rem !important;">Curriculum Vitae</h3>')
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
