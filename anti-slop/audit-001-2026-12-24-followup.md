# Antislop Audit 001 — Follow-up Report

- **Tanggal:** 2026-12-24
- **Temuan Disetujui:** Semua (`1–18`)
- **File Diubah:**
  - `.streamlit/config.toml`
  - `data/projects.py`
  - `app.py`

## Ringkasan Perbaikan

| No | Rule | Status | Perubahan |
|----|------|--------|-----------|
| 1 | R-02 | PASS | Seluruh em dash (`—`) dihapus dari `app.py` dan `data/projects.py`. |
| 2 | R-17 / R-38 | PASS | Angka/klaim contoh diganti placeholder jujur (`[Contoh]`, `[Isi dengan...]`) dan flag `IS_SAMPLE_DATA = True`. |
| 3 | R-26 | PASS | Form kontak *placebo* dihapus; diganti kanal tautan langsung yang hanya aktif bila URL diisi. |
| 4 | R-26 | PASS | Tautan fiktif `username`/`example.com` dihapus; sidebar dan kontak menampilkan keterangan jujur sampai diisi. |
| 5 | R-25 | PASS | Badge kategori diganti `--accent-ink` `#163B35` di atas `#E8F0ED` (kontras tinggi, lolos WCAG AA). |
| 6 | R-27 | PASS | Showcase Spasial kini memiliki state loading (`st.spinner`), empty (`st.info`), dan error (`try/except` + `st.error`). |
| 7 | R-37 / R-23 | PASS | Dilabeli sebagai *draft tanpa arah desain khusus* dengan dial `ENERGY 1 / RHYTHM 2 / MOTION 1`. |
| 8 | R-39 | PASS | Menggunakan `<header>`, `<article>`, `<h1>`, `<h2>`, `cursor: pointer`, `:focus-visible`, dan `prefers-reduced-motion`. |
| 9 | R-04 | PASS | Emoji generik (termasuk `✨`) dihapus dari menu, judul, dan tab. |
| 10 | R-01 | PASS | Gradient teal 3 titik diganti latar kertas datar `#FFFFFF` dengan garis aksen tipis `#1E4D45`. |
| 11 | R-09 | PASS | Badge pil `999px` bertumpuk diganti penomoran indeks (`01–04`) + label teks/tag radius `6px`. |
| 12 | R-12 | PASS | `box-shadow` dihapus; hierarki dibentuk dengan whitespace dan garis `1px solid #D8D6CE`. |
| 13 | R-14 | PASS | Beranda membedakan 1 blok **Karya Pilihan** dari **Indeks Karya Lainnya** berbentuk daftar editorial. |
| 14 | R-05 | PASS | Strip vertikal kiri `.highlight-strip` dan pola 4-metric template AI dihapus. |
| 15 | R-29 | PASS | Palet disederhanakan: kertas `#F6F5F1`, tinta `#1C2421`, netral muted `#4A5551`, 1 aksen pinus `#1E4D45` (warna semantik merah/kuning/hijau hanya di peta). |
| 16 | R-11 | PASS | Sistem radius baku 2 tingkat: `6px` (`--radius-sm`) dan `10px` (`--radius-md`). |
| 17 | R-16 | PASS | Bio template AI diganti panduan singkat yang bisa langsung diisi dengan kata-kata sendiri. |
| 18 | R-20 / R-31 | PASS | Motif kartografi/indeks publikasi (`Newsreader` + `IBM Plex Sans`, nomor indeks `01–04`, garis tipis) beserta alasan tertulis dicatat di docstring `app.py`. |

## Bukti Verifikasi (R-35)

- `py_compile app.py data/projects.py` → exit code 0.
- Cek teks → tidak ada em dash (`—`) dan tidak ada `✨` di `app.py` maupun `data/projects.py`.
- `streamlit.testing.v1.AppTest`:
  - `Beranda` → render tanpa exception, nama `Haura Shafiyyah` tampil.
  - `Portofolio Karya` → filter pencarian `"QGIS"` & empty state `"tidakada12345"` menampilkan pesan empty state tanpa exception.
  - `Showcase Spasial` → slider `0.8` memicu empty state tanpa exception.
  - `Kontak & CV` → menampilkan notice jujur karena tautan & `assets/CV.pdf` belum diisi, tanpa exception.
