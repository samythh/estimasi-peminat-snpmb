# Dasbor Streamlit — Atlas Peminat PTN

> **Digantikan** (2026-11-26) oleh situs React + FastAPI di `web/` dan `api/`. Lihat [SITUS_WEB.md](SITUS_WEB.md). Dokumen ini disimpan sebagai riwayat; `dashboard/` tidak lagi dikembangkan dan akan dihapus setelah disetujui tim.

Versi kedua (2026-11-26) menyusun ulang dasbor di sekitar tiga pertanyaan pengguna, menggantikan versi awal yang disusun menurut fitur. Versi awal dibuat Duha; desain ulang dikerjakan Mikail berdasarkan audit tampilan di bawah.

## Halaman

| Halaman | Pertanyaan yang dijawab | Isi |
|---|---|---|
| Beranda | Situs ini untuk apa? | Peta arus pilihan prodi SNBT 2025 antarprovinsi, satu fakta utama, dan tautan ke tiga halaman utama |
| Cek jurusan | Apakah pendaftar jurusan ini ramai atau sepi dibanding jurusan yang sama di kampus lain? | Vonis angka pembanding (K-27), peringkat di antara PTN dengan prodi sejenis, riwayat dibanding median prodi sejenis, peta prodi sejenis menurut kategori |
| Asal pendaftar | Dari provinsi mana pendaftar SNBT sebuah prodi datang? | Peta asal pendaftar per tahun, porsi pendaftar lokal, provinsi asal terbanyak |
| Jurusan baru 2026 | Berapa perkiraan pendaftar jurusan yang baru dibuka? | Tabel 386 prodi baru, perkiraan dan rentangnya, dasar perkiraan, posisi di antara prodi sejenis (K-28) |
| Seberapa tepat? | Bisakah angka ini dipercaya? | Galat tiap model per keadaan prodi, model yang dipakai (K-26), fitur yang paling memengaruhi, istilah dan batasan |

## Bahasa dan visual untuk pembaca awam

Masukan pengguna (2026-11-26): versi pertama desain ulang masih memakai istilah peneliti dan peta arus nasional berisi ratusan garis yang sulit dibaca. Perubahannya:

| Istilah teknis | Di layar |
|---|---|
| program studi, prodi sejenis | jurusan, jurusan yang sama di kampus lain |
| di atas wajar / wajar / di bawah wajar (K-27) | lebih ramai dari biasanya / sesuai perkiraan / lebih sepi dari biasanya |
| estimasi, rentang wajar | tebakan, biasanya sekitar ..., kisaran |
| MAE | rata-rata meleset ... orang |
| peminat per kursi | ... orang berebut satu kursi (piktogram) |

- Beranda: ilustrasi, tiga kartu pintu masuk, tiga fakta "Tahukah kamu?", dan peta "Ke mana pendaftar dari provinsimu?": provinsi diwarnai, hanya lima tujuan terbanyak yang digambar, nomor di peta sama dengan nomor di daftar, provinsi asal ditandai titik kuning.
- Cek jurusan: bar pengukur "biasanya vs kenyataan", piktogram orang per kursi, peringkat di antara kampus, 10 kampus teratas dengan namanya.
- Peta dasar CARTO Voyager tanpa label (laut biru, daratan krem) dan pandangan peta yang menyesuaikan titik yang digambar.
- Catatan teknis: `st.html` membuang tag `<svg>`, sehingga ilustrasi dan ikon disisipkan sebagai `<img>` data URI. Label `TextLayer` pydeck hanya tergambar tanpa parameter `font_family`/`font_weight` dan tanpa `get_text_anchor` berkutip.

## Data

Aplikasi hanya membaca data jadi dan tidak melatih model saat dibuka.

| Berkas | Asal |
|---|---|
| `data/olahan/snpmb_panel.csv`, `peminat_provinsi_snbt.csv` | Dibangun dari `data/mentah/` oleh `src/ambil_data_snpmb.py` saat startup bila belum ada (tidak di-commit) |
| `hasil/dasbor/angka_pembanding_2025.csv`, `estimasi_prodi_baru_2026.csv`, `rentang_wajar.csv` | `python scripts/siapkan_dasbor.py` (±10 menit); jalankan ulang bila fondasi atau model berubah |
| `hasil/dasbor/provinsi.geojson`, `provinsi_titik.csv` | `python scripts/siapkan_dasbor.py --peta <berkas GeoJSON>` dari [ans-4175/peta-indonesia-geojson](https://github.com/ans-4175/peta-indonesia-geojson) (lisensi MIT; sumber BAKOSURTANAL 1:250.000 dan Dukcapil 2019), 34 provinsi, koordinat dibulatkan 3 desimal |
| `hasil/evaluasi.csv`, `hasil/grafik/importance_random_forest_2021_2024.csv` | Hasil pemodelan bersama |

Lokasi kampus tidak tersedia di data SNPMB, sehingga titik kampus diletakkan di sekitar titik tengah provinsinya dan keterangan peta menyebut hal ini. Papua Selatan digambar di wilayah Papua karena peta masih 34 provinsi (K-10).

## Desain

- Huruf: Plus Jakarta Sans (Tokotype), satu keluarga, angka tabular.
- Warna: latar laut `#EEF2F4`, tinta `#17233A`, merek indigo tarum `#2B3A8C`, arus peta kunyit `#B57C08` ke indigo `#4656B0`. Kategori angka pembanding memakai skema divergen: di atas wajar `#2F5FA7`, wajar `#7A8592`, di bawah wajar `#C26A1A`. Semua warna data lolos validator palet (pemisahan untuk buta warna ΔE ≥ 14, kontras ≥ 3:1); kategori selalu disertai teks, tidak mengandalkan warna saja.
- Navigasi di atas (`st.navigation`), sehingga di ponsel tidak ada panel samping yang menutupi isi.
- Angka memakai pemisah ribuan titik, termasuk di sumbu grafik.

## Audit versi awal (2026-11-26)

1. Beranda membuka dengan angka ringkasan tanpa menjelaskan tujuan situs; inti penelitian (angka pembanding) tidak tampil di mana pun.
2. Pengguna harus memilih kampus sebelum bisa melihat prodi; pilihan bawaan acak menurut abjad.
3. "Cari Jurusan" dan "Bandingkan Jurusan" hampir sama; grafik peminat tampil tanpa pembanding.
4. "Perkiraan Peminat" berisi "Fitur ini sedang disiapkan".
5. "Hasil Pengujian" memakai istilah teknis dan label grafik terpotong; peringatannya hanya untuk XGBoost.
6. Di ponsel, panel menu tetap menutupi isi setelah menu dipilih.

## Menjalankan

```powershell
python -m pip install -r dashboard/requirements.txt
python -m streamlit run dashboard/streamlit_app.py
```

## Deployment

Streamlit Community Cloud: repositori `samythh/estimasi-peminat-snpmb`, branch `main`, berkas `dashboard/streamlit_app.py`, Python 3.13, tanpa secrets. Deployment lama dari fork Duha (`duhaalul/estimasi-peminat-snpmb`, branch `duha-fondasi-v2`) perlu dialihkan ke repo kelompok agar versi ini dan hasil ketiga model tampil.

## Pemeriksaan

Setiap halaman diperiksa lewat tangkapan layar otomatis (Playwright dengan Microsoft Edge) pada lebar 1366 px dan 390 px, termasuk interaksi: memilih contoh prodi, mengetik nama prodi, memilih baris tabel. Tidak ada exception pada kelima halaman.

## Batasan

- Data asal provinsi hanya tersedia untuk SNBT.
- Estimasi prodi baru 2026 belum dapat divalidasi sampai data 2026 tersedia (K-28).
- Situs bukan situs resmi SNPMB dan tidak menghitung peluang lolos perorangan.
