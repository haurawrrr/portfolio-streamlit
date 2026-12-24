import folium
import pandas as pd
import pydeck as pdk
import streamlit as st
from streamlit_folium import st_folium

from data.projects import PROFILE, PROJECTS, SAMPLE_SPATIAL_POINTS, SKILLS

st.set_page_config(
    page_title=f"Portofolio | {PROFILE['name']}",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS untuk tampilan modern & rapi
st.markdown(
    """
    <style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1180px;
    }
    .hero-box {
        background: linear-gradient(135deg, #0F766E 0%, #115E59 60%, #134E4A 100%);
        color: #FFFFFF;
        padding: 2.2rem 2.4rem;
        border-radius: 18px;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px rgba(15, 118, 110, 0.15);
    }
    .hero-title {
        font-size: 2.2rem;
        font-weight: 800;
        margin-bottom: 0.3rem;
        line-height: 1.2;
    }
    .hero-subtitle {
        font-size: 1.05rem;
        color: #CCFBF1;
        font-weight: 500;
        margin-bottom: 0.9rem;
    }
    .hero-bio {
        font-size: 0.97rem;
        color: #F0FDFA;
        line-height: 1.65;
        margin-bottom: 1rem;
    }
    .project-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 1.35rem 1.5rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
    .badge {
        display: inline-block;
        padding: 0.22rem 0.65rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        margin-right: 0.4rem;
        margin-bottom: 0.4rem;
    }
    .badge-cat-spasial { background: #CCFBF1; color: #0F766E; }
    .badge-cat-lomba { background: #FEF3C7; color: #B45309; }
    .badge-cat-research { background: #E0E7FF; color: #3730A3; }
    .badge-cat-tugas { background: #F1F5F9; color: #334155; }
    .tool-chip {
        display: inline-block;
        background: #F8FAFC;
        border: 1px solid #CBD5E1;
        color: #334155;
        padding: 0.18rem 0.55rem;
        border-radius: 6px;
        font-size: 0.76rem;
        margin-right: 0.35rem;
        margin-top: 0.35rem;
    }
    .highlight-strip {
        background: #F0FDFA;
        border-left: 4px solid #0F766E;
        padding: 0.55rem 0.85rem;
        border-radius: 0 8px 8px 0;
        font-size: 0.88rem;
        color: #134E4A;
        font-weight: 600;
        margin: 0.65rem 0 0.85rem 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def category_badge_class(category: str) -> str:
    mapping = {
        "Analisis Spasial": "badge-cat-spasial",
        "Lomba": "badge-cat-lomba",
        "Research": "badge-cat-research",
        "Tugas Kuliah": "badge-cat-tugas",
    }
    return mapping.get(category, "badge-cat-tugas")


# ================= SIDEBAR =================
with st.sidebar:
    st.markdown(f"### 🧭 {PROFILE['name']}")
    st.caption(PROFILE["university"])
    st.caption(f"📍 {PROFILE['location']}")
    st.divider()

    page = st.radio(
        "Navigasi Halaman",
        [
            "🏠 Beranda & Profil",
            "📂 Portofolio Karya",
            "🗺️ Showcase Spasial Interaktif",
            "📬 Kontak & CV",
        ],
    )

    st.divider()
    st.markdown("**🔗 Tautan Cepat**")
    st.markdown(
        f"- [LinkedIn]({PROFILE['linkedin']})\n"
        f"- [GitHub]({PROFILE['github']})\n"
        f"- [Email](mailto:{PROFILE['email']})"
    )


# ================= HALAMAN 1: BERANDA =================
if page == "🏠 Beranda & Profil":
    st.markdown(
        f"""
        <div class="hero-box">
            <div class="hero-title">{PROFILE['name']}</div>
            <div class="hero-subtitle">{PROFILE['role']} — {PROFILE['university']}</div>
            <div class="hero-bio">{PROFILE['bio']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Ringkasan angka karya
    total_all = len(PROJECTS)
    total_spasial = sum(1 for p in PROJECTS if p["category"] == "Analisis Spasial")
    total_lomba = sum(1 for p in PROJECTS if p["category"] == "Lomba")
    total_research = sum(1 for p in PROJECTS if p["category"] == "Research")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Karya Pilihan", total_all)
    c2.metric("Analisis Spasial", total_spasial)
    c3.metric("Lomba & Kompetisi", total_lomba)
    c4.metric("Research & Studi", total_research)

    st.write("")
    col_left, col_right = st.columns([1.25, 1])

    with col_left:
        st.subheader("✨ Karya Unggulan Terbaru")
        for proj in PROJECTS[:2]:
            badge_cls = category_badge_class(proj["category"])
            tools_html = "".join(f'<span class="tool-chip">{t}</span>' for t in proj["tools"])
            st.markdown(
                f"""
                <div class="project-card">
                    <span class="badge {badge_cls}">{proj['category']}</span>
                    <span class="badge badge-cat-tugas">{proj['year']} • {proj['role']}</span>
                    <h4 style="margin: 0.4rem 0 0.2rem 0;">{proj['title']}</h4>
                    <div class="highlight-strip">{proj['highlight']}</div>
                    <p style="font-size: 0.92rem; color: #334155; margin-bottom: 0.6rem;">{proj['summary']}</p>
                    <div>{tools_html}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with col_right:
        st.subheader("🛠️ Keahlian & Tools")
        for group_name, items in SKILLS.items():
            with st.container(border=True):
                st.markdown(f"**{group_name}**")
                chips = "".join(f'<span class="tool-chip">{item}</span>' for item in items)
                st.markdown(chips, unsafe_allow_html=True)

        st.info(
            "💡 **Tips:** Buka menu **📂 Portofolio Karya** di sidebar kiri untuk memfilter semua proyek, "
            "atau coba **🗺️ Showcase Spasial Interaktif** untuk melihat demo peta."
        )


# ================= HALAMAN 2: PORTOFOLIO KARYA =================
elif page == "📂 Portofolio Karya":
    st.title("📂 Portofolio Karya & Pengalaman Kuliah")
    st.caption(
        "Kumpulan proyek analisis spasial, kompetisi, publikasi/riset, dan tugas kuliah pilihan."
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
        search_q = st.text_input("🔍 Cari judul / metode / tools", placeholder="Contoh: GEE, banjir, TOD...")

    filtered = PROJECTS
    if selected_cat and selected_cat != "Semua":
        filtered = [p for p in filtered if p["category"] == selected_cat]
    if search_q:
        q = search_q.lower()
        filtered = [
            p
            for p in filtered
            if q in p["title"].lower()
            or q in p["summary"].lower()
            or q in p["method"].lower()
            or any(q in t.lower() for t in p["tools"])
        ]

    st.write(f"Menampilkan **{len(filtered)}** karya:")

    if not filtered:
        st.warning("Belum ada proyek yang cocok dengan filter pencarian tersebut.")

    for proj in filtered:
        badge_cls = category_badge_class(proj["category"])
        tools_html = "".join(f'<span class="tool-chip">{t}</span>' for t in proj["tools"])

        st.markdown(
            f"""
            <div class="project-card">
                <span class="badge {badge_cls}">{proj['category']}</span>
                <span class="badge badge-cat-tugas">{proj['year']} • {proj['role']}</span>
                <h4 style="margin: 0.4rem 0 0.25rem 0;">{proj['title']}</h4>
                <div class="highlight-strip">{proj['highlight']}</div>
                <p style="font-size: 0.94rem; color: #334155; margin-bottom: 0.6rem;">{proj['summary']}</p>
                <div>{tools_html}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.expander(f"🔎 Lihat Detail Studi Kasus: {proj['title']}"):
            d1, d2, d3 = st.columns(3)
            with d1:
                st.markdown("**1. Latar Belakang / Masalah**")
                st.write(proj["problem"])
            with d2:
                st.markdown("**2. Metode & Data**")
                st.write(proj["method"])
            with d3:
                st.markdown("**3. Hasil & Dampak**")
                st.write(proj["result"])

            if proj["link_url"]:
                st.link_button(proj["link_label"], proj["link_url"])


# ================= HALAMAN 3: SHOWCASE SPASIAL INTERAKTIF =================
elif page == "🗺️ Showcase Spasial Interaktif":
    st.title("🗺️ Interactive Spatial Analysis Showcase")
    st.caption(
        "Halaman ini menampilkan contoh visualisasi data geospasial interaktif langsung di browser. "
        "Nantinya bisa diganti dengan file GeoJSON / CSV / hasil riset asli kamu!"
    )

    df_map = pd.DataFrame(SAMPLE_SPATIAL_POINTS)

    ctrl1, ctrl2 = st.columns([1.3, 1.2])
    with ctrl1:
        selected_risk = st.multiselect(
            "Filter Kelas Risiko",
            options=["Tinggi", "Sedang", "Rendah"],
            default=["Tinggi", "Sedang", "Rendah"],
        )
    with ctrl2:
        min_ndvi = st.slider("Minimum Kerapatan Vegetasi (NDVI)", 0.0, 0.8, 0.0, 0.05)

    df_filtered = df_map[
        (df_map["kategori"].isin(selected_risk)) & (df_map["ndvi"] >= min_ndvi)
    ].copy()

    def risk_color(cat: str) -> list[int]:
        if cat == "Tinggi":
            return [220, 38, 38, 200]
        if cat == "Sedang":
            return [245, 158, 11, 200]
        return [16, 185, 129, 200]

    df_filtered["color"] = df_filtered["kategori"].apply(risk_color)

    m1, m2, m3 = st.columns(3)
    m1.metric("Titik Zona Terpilih", len(df_filtered))
    m2.metric(
        "Rata-rata Indeks Risiko",
        f"{df_filtered['indeks_risiko'].mean():.1f}" if not df_filtered.empty else "-",
    )
    m3.metric(
        "Rata-rata NDVI",
        f"{df_filtered['ndvi'].mean():.2f}" if not df_filtered.empty else "-",
    )

    if df_filtered.empty:
        st.warning("Tidak ada zona yang memenuhi filter. Coba longgarkan filter di atas.")
    else:
        tab_folium, tab_3d, tab_table = st.tabs(
            ["🗺️ WebGIS Interaktif (Folium)", "🏙️ Peta 3D (PyDeck)", "📋 Tabel Atribut"]
        )

        with tab_folium:
            center_lat = df_filtered["lat"].mean()
            center_lon = df_filtered["lon"].mean()
            fmap = folium.Map(location=[center_lat, center_lon], zoom_start=12, tiles="CartoDB positron")
            folium.TileLayer("OpenStreetMap", name="OpenStreetMap").add_to(fmap)

            color_hex = {"Tinggi": "#DC2626", "Sedang": "#F59E0B", "Rendah": "#10B981"}
            for _, row in df_filtered.iterrows():
                c_hex = color_hex.get(row["kategori"], "#0F766E")
                popup_html = (
                    f"<b>{row['nama']}</b><br>"
                    f"Kategori Risiko: <b>{row['kategori']}</b><br>"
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

        with tab_3d:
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
                        "html": "<b>{nama}</b><br/>Kategori: {kategori}<br/>Indeks Risiko: {indeks_risiko}<br/>NDVI: {ndvi}",
                        "style": {"backgroundColor": "#0F172A", "color": "white"},
                    },
                )
            )

        with tab_table:
            st.dataframe(
                df_filtered[["nama", "kategori", "indeks_risiko", "ndvi", "lat", "lon"]],
                hide_index=True,
            )


# ================= HALAMAN 4: KONTAK & CV =================
elif page == "📬 Kontak & CV":
    st.title("📬 Kontak & Unduh CV")
    st.write(
        "Tertarik berdiskusi soal riset geospasial, kolaborasi lomba, magang, atau peluang kerja? "
        "Silakan hubungi saya melalui kanal berikut:"
    )

    col_c1, col_c2 = st.columns([1, 1.2])
    with col_c1:
        with st.container(border=True):
            st.subheader("📇 Informasi Kontak")
            st.markdown(f"- **Email:** [{PROFILE['email']}](mailto:{PROFILE['email']})")
            st.markdown(f"- **LinkedIn:** [{PROFILE['linkedin']}]({PROFILE['linkedin']})")
            st.markdown(f"- **GitHub:** [{PROFILE['github']}]({PROFILE['github']})")
            st.markdown(f"- **Domisili:** {PROFILE['location']}")

            st.divider()
            st.caption("Taruh file `CV.pdf` di dalam folder `assets/` nanti untuk mengaktifkan tombol unduh asli.")
            sample_cv_text = (
                f"CURRICULUM VITAE - {PROFILE['name']}\n"
                f"{PROFILE['role']}\n"
                f"{PROFILE['university']}\n\n"
                f"Ringkasan:\n{PROFILE['bio']}\n"
            )
            st.download_button(
                label="📄 Download Ringkasan Profil (Contoh)",
                data=sample_cv_text,
                file_name="CV_Ringkasan.txt",
                mime="text/plain",
            )

    with col_c2:
        with st.container(border=True):
            st.subheader("✉️ Kirim Pesan Cepat")
            with st.form("contact_form"):
                sender_name = st.text_input("Nama Kamu")
                sender_email = st.text_input("Email")
                message = st.text_area("Pesan / Keperluan Diskusi")
                submitted = st.form_submit_button("Kirim Pesan")
                if submitted:
                    if sender_name and message:
                        st.success(
                            f"Terima kasih, {sender_name}! (Catatan: Form ini bisa dihubungkan ke Email/Google Form/Formspree saat deploy)."
                        )
                    else:
                        st.warning("Mohon isi nama dan pesan terlebih dahulu.")
