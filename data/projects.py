"""
File ini berisi seluruh data profil dan proyek portofolio.
Kamu cukup mengedit isi dictionary/list di file ini untuk mengubah konten web!
"""

PROFILE = {
    "name": "Nama Lengkap Kamu",
    "role": "Mahasiswa / Fresh Graduate • Spatial Analysis & Research Enthusiast",
    "university": "Nama Universitas • Program Studi (2022 – Sekarang)",
    "location": "Indonesia",
    "bio": (
        "Mahasiswa yang memiliki ketertarikan mendalam pada analisis spasial (GIS), "
        "riset berbasis data, dan pemecahan masalah kewilayahan/lingkungan. "
        "Terbiasa mengolah data geospasial, menyusun publikasi ilmiah, serta "
        "berkolaborasi dalam berbagai kompetisi akademik."
    ),
    "email": "emailkamu@example.com",
    "linkedin": "https://linkedin.com/in/username",
    "github": "https://github.com/username",
    "instagram": "https://instagram.com/username",
}

SKILLS = {
    "GIS & Spatial": ["QGIS", "ArcGIS Pro", "Google Earth Engine", "Remote Sensing", "WebGIS"],
    "Data & Programming": ["Python", "Streamlit", "GeoPandas", "Pandas", "R / Statistik"],
    "Research & Design": ["Academic Writing", "Spatial Modeling", "Cartography", "Canva / Figma"],
}

PROJECTS = [
    {
        "id": "spatial-1",
        "title": "Analisis Kerentanan Banjir Perkotaan Berbasis Multi-Criteria Decision Analysis",
        "category": "Analisis Spasial",
        "year": "2025",
        "role": "Spatial Analyst",
        "highlight": "Pemetaan 5 kelas risiko banjir & rekomendasi prioritas drainase",
        "summary": (
            "Mengintegrasikan data kemiringan lereng (DEM), curah hujan, tutupan lahan, "
            "dan jarak dari sungai menggunakan metode Analytical Hierarchy Process (AHP) "
            "untuk memetakan zona rawan banjir."
        ),
        "problem": "Belum adanya peta mikro kerentanan banjir terbaru untuk penentuan prioritas intervensi.",
        "method": "Overlay terbobot (Weighted Overlay) & AHP menggunakan citra Sentinel-2 dan DEMNAS.",
        "result": "Mengidentifikasi 18% wilayah studi berada pada kelas kerentanan tinggi dengan akurasi validasi titik genangan 84%.",
        "tools": ["QGIS", "Google Earth Engine", "Python", "AHP"],
        "link_label": "Lihat Peta / Repo",
        "link_url": "",
    },
    {
        "id": "lomba-1",
        "title": "Perencanaan Kawasan Berorientasi Transit (TOD) Rendah Emisi",
        "category": "Lomba",
        "year": "2025",
        "role": "Ketua Tim & GIS Specialist",
        "highlight": "🏆 Finalis / Juara Nasional Kompetisi Inovasi Wilayah",
        "summary": (
            "Menyusun konsep penataan koridor transit terpadu untuk meningkatkan aksesibilitas "
            "pejalan kaki dan menurunkan emisi transportasi harian mahasiswa & pekerja."
        ),
        "problem": "Tingginya ketergantungan kendaraan pribadi pada radius 1 km dari simpul transportasi publik.",
        "method": "Network Analysis (isochrone jalan kaki 5–15 menit), survei preferensi komuter, dan simulasi skenario ruang terbuka hijau.",
        "result": "Desain koridor meningkatkan cakupan akses jalan kaki aman sebesar 42% dan lolos sebagai karya terbaik tingkat nasional.",
        "tools": ["QGIS Network Analysis", "Spatial Design", "Pitch Deck"],
        "link_label": "Lihat Poster / Slide",
        "link_url": "",
    },
    {
        "id": "research-1",
        "title": "Dinamika Perubahan Tutupan Lahan dan Urban Heat Island (UHI) 2015–2025",
        "category": "Research",
        "year": "2024",
        "role": "Co-Author / Research Assistant",
        "highlight": "📄 Studi deret waktu 10 tahun menggunakan citra satelit",
        "summary": (
            "Penelitian mengenai hubungan alih fungsi lahan vegetasi menjadi lahan terbangun "
            "terhadap peningkatan suhu permukaan daratan (Land Surface Temperature)."
        ),
        "problem": "Kenaikan suhu rata-rata kawasan pinggiran kota akibat ekspansi permukiman cepat.",
        "method": "Ekstraksi NDVI, NDBI, dan Land Surface Temperature (LST) dari Landsat 8/9 di Google Earth Engine serta uji regresi spasial.",
        "result": "Korelasi negatif kuat antara kerapatan vegetasi dan suhu permukaan (R² = 0.76), menemukan kenaikan rata-rata +2.4°C pada area ekspansi baru.",
        "tools": ["Google Earth Engine", "Landsat 8/9", "R / Python", "Scientific Writing"],
        "link_label": "Baca Abstrak / Paper",
        "link_url": "",
    },
    {
        "id": "tugas-1",
        "title": "Analisis Kesesuaian Lokasi Fasilitas Kesehatan Baru dengan Buffer & Voronoi",
        "category": "Tugas Kuliah",
        "year": "2024",
        "role": "Individu — Mata Kuliah Sistem Informasi Geografis",
        "highlight": "📊 Evaluasi ketimpangan jangkauan layanan publik per kecamatan",
        "summary": (
            "Studi kasus evaluasi distribusi fasilitas kesehatan eksisting terhadap kepadatan "
            "penduduk untuk menentukan titik optimal pembangunan fasilitas baru."
        ),
        "problem": "Beberapa kelurahan padat penduduk berada di luar jangkauan layanan darurat < 15 menit.",
        "method": "Poligon Thiessen/Voronoi, analisis rasio kapasitas per 10.000 penduduk, dan Location-Allocation.",
        "result": "Merekomendasikan 3 titik lokasi prioritas yang mampu menaikkan persentase penduduk terlayani dari 68% menjadi 91%.",
        "tools": ["ArcGIS / QGIS", "Pandas", "Kartografi Tematik"],
        "link_label": "Lihat Laporan",
        "link_url": "",
    },
]

# Contoh titik data spasial untuk demo peta interaktif di halaman web
SAMPLE_SPATIAL_POINTS = [
    {"nama": "Zona A - Pusat Kota", "lat": -6.2000, "lon": 106.8166, "indeks_risiko": 82, "ndvi": 0.21, "kategori": "Tinggi"},
    {"nama": "Zona B - Koridor Sungai", "lat": -6.2150, "lon": 106.8300, "indeks_risiko": 91, "ndvi": 0.18, "kategori": "Tinggi"},
    {"nama": "Zona C - Kawasan Kampus", "lat": -6.1850, "lon": 106.8280, "indeks_risiko": 48, "ndvi": 0.46, "kategori": "Sedang"},
    {"nama": "Zona D - Permukiman Timur", "lat": -6.2080, "lon": 106.8520, "indeks_risiko": 64, "ndvi": 0.31, "kategori": "Sedang"},
    {"nama": "Zona E - Ruang Terbuka Hijau", "lat": -6.1780, "lon": 106.8020, "indeks_risiko": 24, "ndvi": 0.68, "kategori": "Rendah"},
    {"nama": "Zona F - Sub-Urban Selatan", "lat": -6.2320, "lon": 106.8100, "indeks_risiko": 35, "ndvi": 0.57, "kategori": "Rendah"},
    {"nama": "Zona G - Kawasan Industri", "lat": -6.1900, "lon": 106.8600, "indeks_risiko": 77, "ndvi": 0.22, "kategori": "Tinggi"},
    {"nama": "Zona H - Taman Kota Barat", "lat": -6.1960, "lon": 106.7920, "indeks_risiko": 29, "ndvi": 0.62, "kategori": "Rendah"},
]
