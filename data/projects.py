"""
Data profil dan proyek portofolio.
Catatan: Isi saat ini adalah CONTOH DATA awal (draft).
Silakan ganti dengan biodata, tautan asli, dan karya nyata kamu.
"""

IS_SAMPLE_DATA = False

PROFILE = {
    "name": "Haura Shafiyyah",
    "role": "Urban & Regional Planning · Transport & Spatial Analysis",
    "university": "Institut Teknologi Bandung · Urban and Regional Planning",
    "period": "ITB",
    "location": "Bandung, Indonesia",
    "bio": (
        "Urban and Regional Planning student at ITB with an interest in transport "
        "and urban mobility. Focused on spatial analysis and data visualization, "
        "with internship experience in air transport policy. Open to collaboration "
        "on transport and urban mobility projects."
    ),
    "email": "",
    "linkedin": "",
    "github": "https://github.com/haurawrrr",
    "instagram": "",
}

SKILLS = {
    "GIS & Penginderaan Jauh": [
        "QGIS",
        "ArcGIS Pro",
        "Google Earth Engine",
        "WebGIS",
    ],
    "Pengolahan Data": [
        "Python",
        "Streamlit",
        "GeoPandas",
        "Pandas",
        "R",
    ],
    "Riset & Kartografi": [
        "Penulisan Ilmiah",
        "Pemodelan Spasial",
        "Tata Letak Peta",
    ],
}

PROJECTS = [
    {
        "id": "spatial-1",
        "index": "01",
        "title": "[Contoh] Pemetaan Kerentanan Banjir Berbasis Multi-Criteria Decision Analysis",
        "category": "Analisis Spasial",
        "year": "2025",
        "role": "Analis Spasial",
        "featured": True,
        "summary": (
            "Template entri untuk proyek GIS atau overlay tematik. Ganti dengan "
            "cakupan wilayah, sumber data, dan pertanyaan utama analisis kamu."
        ),
        "problem": "[Isi dengan masalah lapangan atau kesenjangan data yang ingin dijawab.]",
        "method": "[Contoh metode: AHP dan Weighted Overlay memakai data DEM, curah hujan, dan tutupan lahan.]",
        "result": "[Isi dengan temuan terukur dari hasil asli kamu. Hindari angka contoh di versi publik.]",
        "tools": ["QGIS", "Google Earth Engine", "Python"],
        "link_label": "Buka Repositori / Peta",
        "link_url": "",
    },
    {
        "id": "lomba-1",
        "index": "02",
        "title": "[Contoh] Konsep Penataan Koridor Transit Rendah Emisi",
        "category": "Lomba",
        "year": "2025",
        "role": "Ketua Tim",
        "featured": False,
        "summary": (
            "Template entri kompetisi atau sayembara. Cantumkan nama lomba, peran "
            "kamu di tim, serta inti gagasan yang diajukan."
        ),
        "problem": "[Isi dengan tantangan kasus yang diberikan penyelenggara lomba.]",
        "method": "[Contoh metode: Network Analysis isochrone jalan kaki dan survei responden.]",
        "result": "[Isi dengan capaian nyata, misalnya finalis, juara, atau rekomendasi yang diterima.]",
        "tools": ["QGIS Network Analysis", "Kartografi", "Presentasi"],
        "link_label": "Lihat Poster / Slide",
        "link_url": "",
    },
    {
        "id": "research-1",
        "index": "03",
        "title": "[Contoh] Perubahan Tutupan Lahan dan Suhu Permukaan Daratan",
        "category": "Research",
        "year": "2024",
        "role": "Asisten Peneliti",
        "featured": False,
        "summary": (
            "Template entri riset, paper, atau poster ilmiah. Ringkas rentang waktu "
            "pengamatan, citra/dataset, dan kesimpulan utama."
        ),
        "problem": "[Isi dengan rumusan masalah penelitian kamu.]",
        "method": "[Contoh metode: ekstraksi NDVI, NDBI, dan LST dari citra Landsat 8/9.]",
        "result": "[Isi dengan ringkasan hasil uji statistik atau publikasi yang terbit.]",
        "tools": ["Google Earth Engine", "Landsat 8/9", "R / Python"],
        "link_label": "Baca Paper / Abstrak",
        "link_url": "",
    },
    {
        "id": "tugas-1",
        "index": "04",
        "title": "[Contoh] Evaluasi Jangkauan Fasilitas Kesehatan per Kecamatan",
        "category": "Tugas Kuliah",
        "year": "2024",
        "role": "Tugas Individu (Sistem Informasi Geografis)",
        "featured": False,
        "summary": (
            "Template entri tugas kuliah pilihan yang paling kuat untuk ditampilkan "
            "ke dosen, tim riset, atau rekruter."
        ),
        "problem": "[Isi dengan pertanyaan studi kasus pada mata kuliah terkait.]",
        "method": "[Contoh metode: Buffer, poligon Thiessen/Voronoi, dan rasio layanan penduduk.]",
        "result": "[Isi dengan kesimpulan utama atau peta rekomendasi lokasi.]",
        "tools": ["ArcGIS Pro", "Pandas", "Tata Letak Peta"],
        "link_label": "Lihat Laporan",
        "link_url": "",
    },
]

# CONTOH DATA titik spasial fiktif untuk demonstrasi halaman peta interaktif.
# Ganti dengan file GeoJSON/CSV dari proyek nyata kamu.
SAMPLE_SPATIAL_POINTS = [
    {"nama": "Zona Contoh A", "lat": -6.2000, "lon": 106.8166, "indeks_risiko": 82, "ndvi": 0.21, "kategori": "Tinggi"},
    {"nama": "Zona Contoh B", "lat": -6.2150, "lon": 106.8300, "indeks_risiko": 91, "ndvi": 0.18, "kategori": "Tinggi"},
    {"nama": "Zona Contoh C", "lat": -6.1850, "lon": 106.8280, "indeks_risiko": 48, "ndvi": 0.46, "kategori": "Sedang"},
    {"nama": "Zona Contoh D", "lat": -6.2080, "lon": 106.8520, "indeks_risiko": 64, "ndvi": 0.31, "kategori": "Sedang"},
    {"nama": "Zona Contoh E", "lat": -6.1780, "lon": 106.8020, "indeks_risiko": 24, "ndvi": 0.68, "kategori": "Rendah"},
    {"nama": "Zona Contoh F", "lat": -6.2320, "lon": 106.8100, "indeks_risiko": 35, "ndvi": 0.57, "kategori": "Rendah"},
    {"nama": "Zona Contoh G", "lat": -6.1900, "lon": 106.8600, "indeks_risiko": 77, "ndvi": 0.22, "kategori": "Tinggi"},
    {"nama": "Zona Contoh H", "lat": -6.1960, "lon": 106.7920, "indeks_risiko": 29, "ndvi": 0.62, "kategori": "Rendah"},
]
