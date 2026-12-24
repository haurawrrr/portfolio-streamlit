"""
Portofolio Web - Streamlit.
Draft tanpa arah desain khusus (DESIGN.md belum tersedia).
Dial: ENERGY 1 / RHYTHM 2 / MOTION 1 (calm cartographic-editorial).

Alasan keputusan visual utama (R-31):
- Warna: latar kertas hangat (#F6F5F1) dengan teks arang-hutan (#1C2421) dan
  satu aksen hijau pinus atlas (#1E4D45) agar selaras dengan tema pemetaan
  dan riset tanpa palet pelangi.
- Tipografi: serif editorial (Newsreader, fallback Georgia) untuk judul proyek
  dan display utama agar terasa seperti indeks publikasi/atlas, dipasangkan
  dengan sans bersih (IBM Plex Sans / system-ui) untuk keterbacaan UI.
- Tata letak: halaman Beranda membedakan 1 karya unggulan dari daftar indeks
  karya lainnya (bukan grid kartu seragam).
- Radius: konsisten dua tingkat (6px untuk tag/kontrol, 10px untuk bidang utama).
- Tanpa gradient hero default, tanpa shadow berlapis, tanpa emoji dekoratif,
  dan tanpa form kontak placebo.
"""

from html import escape
from pathlib import Path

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
    initial_sidebar_state="expanded",
)

# Palette tokens:
# Paper #F6F5F1 | Surface #FFFFFF | Border #D8D6CE
# Ink #1C2421 | Muted #4A5551 | Accent #1E4D45 | Accent Tint #E8F0ED
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=Newsreader:ital,opsz,wght@0,6..72,500;0,6..72,600;1,6..72,400&display=swap');

    :root {
        --bg-paper: #F6F5F1;
        --surface: #FFFFFF;
        --border: #D8D6CE;
        --ink: #1C2421;
        --ink-muted: #4A5551;
        --accent: #1E4D45;
        --accent-tint: #E8F0ED;
        --accent-ink: #163B35;
        --radius-sm: 6px;
        --radius-md: 10px;
    }

    html, body, [class*="css"] {
        font-family: 'IBM Plex Sans', system-ui, -apple-system, sans-serif;
        color: var(--ink);
    }

    .block-container {
        padding-top: 2.25rem;
        padding-bottom: 3.5rem;
        max-width: 1080px;
    }

    /* Aksesibilitas dasar (R-32, R-39) */
    a, button, [role="button"], input, select, textarea, summary {
        cursor: pointer;
    }
    input[type="text"], textarea {
        cursor: text;
    }
    button:focus-visible, a:focus-visible, input:focus-visible, textarea:focus-visible, summary:focus-visible {
        outline: 2px solid var(--accent);
        outline-offset: 2px;
    }
    @media (prefers-reduced-motion: reduce) {
        * {
            animation-duration: 0.01ms !important;
            transition-duration: 0.01ms !important;
            scroll-behavior: auto !important;
        }
    }

    /* Sidebar rapi */
    section[data-testid="stSidebar"] {
        border-right: 1px solid var(--border);
    }
    .sidebar-brand {
        font-family: 'Newsreader', Georgia, serif;
        font-size: 1.35rem;
        font-weight: 600;
        color: var(--ink);
        margin-bottom: 0.15rem;
    }
    .sidebar-meta {
        font-size: 0.85rem;
        color: var(--ink-muted);
        line-height: 1.5;
        margin-bottom: 0.75rem;
    }

    /* Hero editorial datar tanpa gradient default */
    header.portfolio-hero {
        background: var(--surface);
        border: 1px solid var(--border);
        border-top: 3px solid var(--accent);
        border-radius: var(--radius-md);
        padding: 2rem 2.2rem;
        margin-bottom: 1.5rem;
    }
    .draft-note {
        display: inline-block;
        font-size: 0.75rem;
        font-weight: 600;
        color: var(--accent-ink);
        background: var(--accent-tint);
        padding: 0.2rem 0.55rem;
        border-radius: var(--radius-sm);
        margin-bottom: 0.85rem;
    }
    .hero-name {
        font-family: 'Newsreader', Georgia, serif;
        font-size: clamp(1.9rem, 3.2vw, 2.6rem);
        font-weight: 600;
        line-height: 1.15;
        color: var(--ink);
        margin: 0 0 0.35rem 0;
    }
    .hero-meta {
        font-size: 0.96rem;
        color: var(--ink-muted);
        margin: 0 0 1rem 0;
    }
    .hero-bio {
        font-size: 0.98rem;
        line-height: 1.68;
        color: var(--ink);
        max-width: 68ch;
        margin: 0;
    }

    /* Judul seksi */
    .section-heading {
        font-family: 'Newsreader', Georgia, serif;
        font-size: 1.45rem;
        font-weight: 600;
        color: var(--ink);
        padding-bottom: 0.45rem;
        border-bottom: 1px solid var(--border);
        margin: 1.4rem 0 1rem 0;
    }

    /* Karya unggulan (lead block berbeda dari indeks daftar) */
    article.featured-work {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: var(--radius-md);
        padding: 1.5rem 1.7rem;
        margin-bottom: 1rem;
    }
    .work-index {
        font-size: 0.8rem;
        font-weight: 600;
        color: var(--accent-ink);
        font-variant-numeric: tabular-nums;
        margin-right: 0.6rem;
    }
    .work-meta-text {
        font-size: 0.83rem;
        color: var(--ink-muted);
    }
    .work-title {
        font-family: 'Newsreader', Georgia, serif;
        font-size: 1.32rem;
        font-weight: 600;
        color: var(--ink);
        line-height: 1.3;
        margin: 0.5rem 0 0.55rem 0;
    }
    .work-summary {
        font-size: 0.94rem;
        line-height: 1.62;
        color: var(--ink);
        margin: 0 0 0.85rem 0;
    }

    /* Daftar indeks karya (tanpa box-shadow dan tanpa kartu seragam) */
    article.index-row {
        padding: 1rem 0;
        border-bottom: 1px solid var(--border);
    }
    .index-row-title {
        font-family: 'Newsreader', Georgia, serif;
        font-size: 1.12rem;
        font-weight: 600;
        color: var(--ink);
        margin: 0.25rem 0 0.35rem 0;
    }

    /* Tag tool sederhana */
    .tool-tag {
        display: inline-block;
        font-size: 0.78rem;
        color: var(--ink-muted);
        background: var(--bg-paper);
        border: 1px solid var(--border);
        border-radius: var(--radius-sm);
        padding: 0.16rem 0.5rem;
        margin: 0.25rem 0.35rem 0 0;
    }

    .cat-label {
        display: inline-block;
        font-size: 0.76rem;
        font-weight: 600;
        color: var(--accent-ink);
        background: var(--accent-tint);
        border-radius: var(--radius-sm);
        padding: 0.14rem 0.5rem;
        margin-right: 0.45rem;
    }

    .skill-group {
        padding: 0.85rem 0;
        border-bottom: 1px solid var(--border);
    }
    .skill-group:last-child {
        border-bottom: none;
    }
    .skill-group-title {
        font-size: 0.88rem;
        font-weight: 600;
        color: var(--ink);
        margin-bottom: 0.35rem;
    }

    /* Responsif mobile (R-03) */
    @media (max-width: 768px) {
        .block-container {
            padding-top: 1.25rem;
            padding-left: 1rem;
            padding-right: 1rem;
        }
        header.portfolio-hero {
            padding: 1.35rem 1.2rem;
        }
        article.featured-work {
            padding: 1.15rem 1.1rem;
        }
        .stButton > button, .stDownloadButton > button, .stLinkButton > a {
            min-height: 44px;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def render_tool_tags(tools: list[str]) -> str:
    return "".join(f'<span class="tool-tag">{escape(t)}</span>' for t in tools)


@st.cache_data(show_spinner=False)
def load_spatial_data() -> pd.DataFrame:
    return pd.DataFrame(SAMPLE_SPATIAL_POINTS)


# ================= SIDEBAR =================
with st.sidebar:
    st.markdown(f'<div class="sidebar-brand">{escape(PROFILE["name"])}</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="sidebar-meta">{escape(PROFILE["university"])}<br>{escape(PROFILE["location"])}</div>',
        unsafe_allow_html=True,
    )
    st.divider()

    page = st.radio(
        "Menu Navigasi",
        [
            "Beranda",
            "Portofolio Karya",
            "Showcase Spasial",
            "Kontak & CV",
        ],
    )

    st.divider()
    st.markdown("**Tautan**")
    active_links = []
    if PROFILE["linkedin"]:
        active_links.append(f"- [LinkedIn]({PROFILE['linkedin']})")
    if PROFILE["github"]:
        active_links.append(f"- [GitHub]({PROFILE['github']})")
    if PROFILE["email"]:
        active_links.append(f"- [Email](mailto:{PROFILE['email']})")

    if active_links:
        st.markdown("\n".join(active_links))
    else:
        st.caption("Tautan kontak belum diisi di `data/projects.py`.")


# ================= HALAMAN 1: BERANDA =================
if page == "Beranda":
    draft_badge = (
        '<div class="draft-note">Draft awal: berisi contoh data sementara</div>'
        if IS_SAMPLE_DATA
        else ""
    )
    st.markdown(
        f"""
        <header class="portfolio-hero">
            {draft_badge}
            <h1 class="hero-name">{escape(PROFILE['name'])}</h1>
            <p class="hero-meta">{escape(PROFILE['role'])} ({escape(PROFILE['period'])}) · {escape(PROFILE['university'])}</p>
            <p class="hero-bio">{escape(PROFILE['bio'])}</p>
        </header>
        """,
        unsafe_allow_html=True,
    )

    col_main, col_side = st.columns([1.45, 0.9], gap="large")

    with col_main:
        st.markdown('<h2 class="section-heading">Karya Pilihan</h2>', unsafe_allow_html=True)

        featured = next((p for p in PROJECTS if p.get("featured")), PROJECTS[0])
        others = [p for p in PROJECTS if p["id"] != featured["id"]]

        st.markdown(
            f"""
            <article class="featured-work">
                <div>
                    <span class="work-index">{escape(featured['index'])}</span>
                    <span class="cat-label">{escape(featured['category'])}</span>
                    <span class="work-meta-text">{escape(featured['year'])} · {escape(featured['role'])}</span>
                </div>
                <h3 class="work-title">{escape(featured['title'])}</h3>
                <p class="work-summary">{escape(featured['summary'])}</p>
                <div>{render_tool_tags(featured['tools'])}</div>
            </article>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<h2 class="section-heading">Indeks Karya Lainnya</h2>', unsafe_allow_html=True)
        for proj in others:
            st.markdown(
                f"""
                <article class="index-row">
                    <div>
                        <span class="work-index">{escape(proj['index'])}</span>
                        <span class="work-meta-text">{escape(proj['category'])} · {escape(proj['year'])} · {escape(proj['role'])}</span>
                    </div>
                    <div class="index-row-title">{escape(proj['title'])}</div>
                    <p class="work-summary" style="margin-bottom:0.35rem;">{escape(proj['summary'])}</p>
                    <div>{render_tool_tags(proj['tools'])}</div>
                </article>
                """,
                unsafe_allow_html=True,
            )

    with col_side:
        st.markdown('<h2 class="section-heading">Keahlian & Tools</h2>', unsafe_allow_html=True)
        skills_html = []
        for group_name, items in SKILLS.items():
            skills_html.append(
                f'<div class="skill-group">'
                f'<div class="skill-group-title">{escape(group_name)}</div>'
                f'<div>{render_tool_tags(items)}</div>'
                f'</div>'
            )
        st.markdown("".join(skills_html), unsafe_allow_html=True)

        st.markdown('<h2 class="section-heading">Ringkasan Kategori</h2>', unsafe_allow_html=True)
        for cat in ["Analisis Spasial", "Lomba", "Research", "Tugas Kuliah"]:
            count = sum(1 for p in PROJECTS if p["category"] == cat)
            st.markdown(f"- **{cat}:** {count} entri contoh")


# ================= HALAMAN 2: PORTOFOLIO KARYA =================
elif page == "Portofolio Karya":
    st.markdown('<h1 class="hero-name" style="font-size:2rem;">Portofolio Karya</h1>', unsafe_allow_html=True)
    st.caption(
        "Daftar entri analisis spasial, lomba, riset, dan tugas kuliah. "
        "Ganti teks di data/projects.py dengan proyek asli kamu."
    )

    col_f1, col_f2 = st.columns([2, 1.2])
    with col_f1:
        categories = ["Semua", "Analisis Spasial", "Lomba", "Research", "Tugas Kuliah"]
        selected_cat = st.segmented_control(
            "Filter Kategori",
            options=categories,
            default="Semua",
        )
    with col_f2:
        search_q = st.text_input(
            "Cari judul, metode, atau tools",
            placeholder="Contoh: QGIS, GEE, Voronoi",
        )

    filtered = PROJECTS
    if selected_cat and selected_cat != "Semua":
        filtered = [p for p in filtered if p["category"] == selected_cat]
    if search_q:
        q = search_q.strip().lower()
        filtered = [
            p
            for p in filtered
            if q in p["title"].lower()
            or q in p["summary"].lower()
            or q in p["method"].lower()
            or any(q in t.lower() for t in p["tools"])
        ]

    st.caption(f"Menampilkan {len(filtered)} dari {len(PROJECTS)} entri.")

    if not filtered:
        st.info("Tidak ada entri yang cocok dengan filter atau kata kunci saat ini.")
    else:
        for proj in filtered:
            st.markdown(
                f"""
                <article class="index-row">
                    <div>
                        <span class="work-index">{escape(proj['index'])}</span>
                        <span class="cat-label">{escape(proj['category'])}</span>
                        <span class="work-meta-text">{escape(proj['year'])} · {escape(proj['role'])}</span>
                    </div>
                    <h2 class="work-title" style="font-size:1.25rem; margin-top:0.4rem;">{escape(proj['title'])}</h2>
                    <p class="work-summary">{escape(proj['summary'])}</p>
                    <div>{render_tool_tags(proj['tools'])}</div>
                </article>
                """,
                unsafe_allow_html=True,
            )

            with st.expander(f"Lihat rincian: {proj['index']} {proj['title']}"):
                d1, d2, d3 = st.columns(3)
                with d1:
                    st.markdown("**Latar Belakang**")
                    st.write(proj["problem"])
                with d2:
                    st.markdown("**Metode & Data**")
                    st.write(proj["method"])
                with d3:
                    st.markdown("**Hasil & Dampak**")
                    st.write(proj["result"])

                if proj["link_url"]:
                    st.link_button(proj["link_label"], proj["link_url"])
                else:
                    st.caption("Tautan lampiran belum diisi (field link_url di data/projects.py).")


# ================= HALAMAN 3: SHOWCASE SPASIAL =================
elif page == "Showcase Spasial":
    st.markdown('<h1 class="hero-name" style="font-size:2rem;">Showcase Spasial Interaktif</h1>', unsafe_allow_html=True)
    st.caption(
        "CONTOH DATA: titik berikut bersifat fiktif untuk demonstrasi filter dan peta. "
        "Ganti fungsi load_spatial_data() dengan dataset GeoJSON atau CSV asli kamu."
    )

    try:
        with st.spinner("Memuat dataset spasial..."):
            df_map = load_spatial_data()
            if df_map.empty:
                raise ValueError("Dataset spasial kosong.")
    except Exception as exc:
        st.error(f"Gagal memuat data spasial: {exc}")
        st.stop()

    ctrl1, ctrl2 = st.columns([1.3, 1.2])
    with ctrl1:
        selected_risk = st.multiselect(
            "Filter Kelas Risiko (Contoh)",
            options=["Tinggi", "Sedang", "Rendah"],
            default=["Tinggi", "Sedang", "Rendah"],
        )
    with ctrl2:
        min_ndvi = st.slider("Minimum Nilai NDVI (Contoh)", 0.0, 0.8, 0.0, 0.05)

    df_filtered = df_map[
        (df_map["kategori"].isin(selected_risk)) & (df_map["ndvi"] >= min_ndvi)
    ].copy()

    def risk_color(cat: str) -> list[int]:
        if cat == "Tinggi":
            return [185, 28, 28, 210]
        if cat == "Sedang":
            return [180, 83, 9, 210]
        return [21, 128, 61, 210]

    df_filtered["color"] = df_filtered["kategori"].apply(risk_color)

    m1, m2, m3 = st.columns(3)
    m1.metric("Titik Contoh Terpilih", len(df_filtered))
    m2.metric(
        "Rata-rata Indeks Risiko",
        f"{df_filtered['indeks_risiko'].mean():.1f}" if not df_filtered.empty else "-",
    )
    m3.metric(
        "Rata-rata NDVI",
        f"{df_filtered['ndvi'].mean():.2f}" if not df_filtered.empty else "-",
    )

    if df_filtered.empty:
        st.info("Tidak ada titik yang memenuhi filter. Turunkan batas minimum NDVI atau pilih minimal satu kelas risiko.")
    else:
        tab_folium, tab_3d, tab_table = st.tabs(
            ["Peta WebGIS (Folium)", "Peta Kolom 3D (PyDeck)", "Tabel Atribut"]
        )

        with tab_folium:
            try:
                center_lat = df_filtered["lat"].mean()
                center_lon = df_filtered["lon"].mean()
                fmap = folium.Map(location=[center_lat, center_lon], zoom_start=12, tiles="CartoDB positron")
                folium.TileLayer("OpenStreetMap", name="OpenStreetMap").add_to(fmap)

                color_hex = {"Tinggi": "#B91C1C", "Sedang": "#B45309", "Rendah": "#15803D"}
                for _, row in df_filtered.iterrows():
                    c_hex = color_hex.get(row["kategori"], "#1E4D45")
                    popup_html = (
                        f"<b>{escape(str(row['nama']))}</b><br>"
                        f"Kelas (Contoh): {escape(str(row['kategori']))}<br>"
                        f"Indeks Risiko: {row['indeks_risiko']}<br>"
                        f"NDVI: {row['ndvi']}"
                    )
                    folium.CircleMarker(
                        location=[row["lat"], row["lon"]],
                        radius=8 + (row["indeks_risiko"] / 12),
                        color=c_hex,
                        fill=True,
                        fill_color=c_hex,
                        fill_opacity=0.75,
                        popup=folium.Popup(popup_html, max_width=240),
                        tooltip=f"{row['nama']} ({row['kategori']})",
                    ).add_to(fmap)

                folium.LayerControl().add_to(fmap)
                st_folium(fmap, height=460, returned_objects=[])
            except Exception as exc:
                st.error(f"Gagal merender peta Folium: {exc}")

        with tab_3d:
            try:
                layer = pdk.Layer(
                    "ColumnLayer",
                    data=df_filtered,
                    get_position="[lon, lat]",
                    get_elevation="indeks_risiko * 25",
                    elevation_scale=1,
                    radius=450,
                    get_fill_color="color",
                    pickable=True,
                    auto_highlight=True,
                )
                view_state = pdk.ViewState(
                    latitude=df_filtered["lat"].mean(),
                    longitude=df_filtered["lon"].mean(),
                    zoom=11.7,
                    pitch=45,
                )
                st.pydeck_chart(
                    pdk.Deck(
                        layers=[layer],
                        initial_view_state=view_state,
                        map_style="light",
                        tooltip={
                            "html": "<b>{nama}</b><br/>Kelas (Contoh): {kategori}<br/>Indeks Risiko: {indeks_risiko}<br/>NDVI: {ndvi}",
                            "style": {"backgroundColor": "#1C2421", "color": "#FFFFFF"},
                        },
                    )
                )
            except Exception as exc:
                st.error(f"Gagal merender peta 3D: {exc}")

        with tab_table:
            st.dataframe(
                df_filtered[["nama", "kategori", "indeks_risiko", "ndvi", "lat", "lon"]],
                hide_index=True,
            )


# ================= HALAMAN 4: KONTAK & CV =================
elif page == "Kontak & CV":
    st.markdown('<h1 class="hero-name" style="font-size:2rem;">Kontak & CV</h1>', unsafe_allow_html=True)
    st.write(
        "Untuk diskusi riset geospasial, kolaborasi lomba, atau peluang magang, "
        "silakan hubungi melalui kanal berikut."
    )

    col_c1, col_c2 = st.columns([1, 1], gap="large")

    with col_c1:
        st.markdown('<h2 class="section-heading">Kanal Kontak</h2>', unsafe_allow_html=True)
        has_contact = False
        if PROFILE["email"]:
            st.markdown(f"- **Email:** [{PROFILE['email']}](mailto:{PROFILE['email']})")
            has_contact = True
        if PROFILE["linkedin"]:
            st.markdown(f"- **LinkedIn:** [{PROFILE['linkedin']}]({PROFILE['linkedin']})")
            has_contact = True
        if PROFILE["github"]:
            st.markdown(f"- **GitHub:** [{PROFILE['github']}]({PROFILE['github']})")
            has_contact = True
        if PROFILE["instagram"]:
            st.markdown(f"- **Instagram:** [{PROFILE['instagram']}]({PROFILE['instagram']})")
            has_contact = True

        if not has_contact:
            st.info(
                "Email, LinkedIn, dan GitHub belum diisi. "
                "Tambahkan URL asli kamu di `data/projects.py` agar tautan aktif muncul di sini."
            )

        st.markdown(f"**Domisili:** {PROFILE['location']}")

    with col_c2:
        st.markdown('<h2 class="section-heading">Curriculum Vitae</h2>', unsafe_allow_html=True)
        cv_path = Path(__file__).parent / "assets" / "CV.pdf"
        if cv_path.exists():
            st.download_button(
                label="Unduh CV (PDF)",
                data=cv_path.read_bytes(),
                file_name=cv_path.name,
                mime="application/pdf",
            )
        else:
            st.info(
                "File CV belum tersedia. Letakkan file PDF kamu di `assets/CV.pdf`, "
                "lalu tombol unduh asli akan aktif secara otomatis."
            )
