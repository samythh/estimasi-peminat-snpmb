# Situs Atlas Peminat PTN (React + FastAPI)

Situs ini menggantikan dasbor Streamlit pada 2026-11-26 dan berbentuk dashboard: sidebar menu, filter global kampus dan jalur di bilah atas (disimpan di peramban, berlaku di semua halaman), kartu KPI, dan grafik di setiap halaman. Sejak fondasi versi 3 model memakai 36 rumpun bidang (K-30).

**Desain** (`web/src/tema.css`): profesional dan sederhana. Latar netral, kartu putih, satu aksen biru (#1E4FD8), huruf IBM Plex Sans, jarak antarkartu lega. Setiap halaman cukup judul, keterangan satu baris, angka, dan grafik; teks penjelas hanya di halaman Metode. Warna kategori K-27 tetap yang sudah divalidasi untuk buta warna. Isinya alat bantu keputusan jurusan bagi pengelola PTN, dibangun di atas angka pembanding (K-27), estimasi prodi baru (K-28), dan analitik deskriptif (K-29). Versi awal dasbor dibuat Duha; situs ini dikerjakan Mikail.

## Pengguna dan pertanyaannya

| Pengguna | Pertanyaan | Halaman |
|---|---|---|
| Pimpinan dan bagian perencanaan | Jurusan apa yang sedang naik, turun, atau ramai dibuka? | Tren nasional, Beranda |
| PMB/BAK, Kaprodi | Jurusan mana di kampus kami yang perlu diperhatikan? | Kampus saya |
| Pimpinan, Kaprodi | Bagaimana posisi kami dibanding kampus pesaing? | Bandingkan |
| Pimpinan, tim usulan prodi | Berapa perkiraan peminat jurusan yang akan dibuka? | Jurusan baru |
| Humas | Provinsi mana yang belum tergarap? | Detail jurusan (Sasaran promosi), Peta pendaftar |
| Semua | Seberapa tepat angka ini? | Metode |

## Halaman

| Rute | Isi |
|---|---|
| `/` | Urgensi (kursi tak terisi, prodi dengan peminat < kursi, prodi turun 3 tahun, prodi yang ramai dibuka), empat tugas, cuplikan tren, cara membaca label |
| `/tren` | Tren 2022–2025 per jalur, jenjang, bidang: naik, turun, paling banyak dibuka. Unduh CSV |
| `/kampus/:slug` | Ringkasan, **Perlu perhatian** (K-29), sebaran jurusan, tabel dengan tren 2021–2025. Unduh CSV |
| `/banding?mode=jurusan&jurusan=id` | Satu jurusan kampus Anda vs jurusan yang sama di sampai 5 kampus pesaing: tabel, tren 2021–2025, per kursi |
| `/jurusan-saya` | Jurusan pilihan pengguna di kampus Anda (disimpan di peramban); menampilkan rincian yang sama dengan `/jurusan/:id` |
| `/banding?kampus=a,b,...` | Kampus Anda vs sampai 5 pesaing (saran awal otomatis): ringkasan per kampus dan matriks jurusan yang sama. Unduh CSV |
| `/jurusan/:id` | Vonis K-27, riwayat vs median kampus lain, peringkat, peta kampus, **Sasaran promosi** (SNBT). Tombol *Unduh laporan (PDF)* memakai tata letak cetak |
| `/rencana` | Formulir jurusan baru: saran nama dari katalog (tahan salah ketik, istilah Inggris umum), **model dipanggil langsung** lewat `POST /api/perkiraan`, variasi jumlah kursi, daftar 386 prodi baru 2026 |
| `/peta` | Arus pendaftar per provinsi, dan asal pendaftar satu jurusan |
| `/cara-kerja` | Alur kerja 8 langkah: ambil data, rapikan, susun ciri, tiga keadaan jurusan, latih dan uji, pilih model, angka pembanding, tampil di situs |
| `/metode` | Galat per keadaan prodi, perbandingan model, faktor terpenting, batasan |

## API

| Rute | Sumber |
|---|---|
| `GET /api/meta` | daftar kampus, ringkasan nasional per jalur, tanggal pengambilan data |
| `GET /api/tren` | `analitik.tren()` |
| `GET /api/kampus/{id_ptn}` | angka pembanding + `analitik.peringatan_kampus()` + saran pesaing |
| `GET /api/banding` | `analitik.banding()` |
| `GET /api/jurusan/{id_prodi}`, `/api/asal/{id_prodi}`, `/api/arus`, `/api/pasar/{id_prodi}` | angka pembanding, panel, data asal SNBT |
| `GET /api/tebak`, `POST /api/perkiraan` | `layanan.saran_nama()`, `layanan.perkirakan()` (model final K-28) |
| `GET /api/akurasi`, `/api/jurusan-baru`, `/api/peta` | `hasil/evaluasi.csv`, `hasil/dasbor/` |

Model final dilatih sekali dari data 2021–2025 saat server pertama kali menyala, lalu disimpan di `api/.cache/` (tidak masuk git). Versi scikit-learn dan xgboost dikunci di `requirements.txt` agar cache terbaca.

## Menjalankan

```bash
# Demo / produksi lokal: satu alamat, http://127.0.0.1:8000
python scripts/jalankan_situs.py          # atau klik dua kali jalankan_situs.bat
# Pengembangan: dua proses
python -m uvicorn api.main:app --port 8000
cd web && npm run dev                      # http://127.0.0.1:5173, /api diteruskan ke 8000
```

`jalankan_situs.py` membangun `web/dist` bila belum ada atau lebih tua dari `web/src` (butuh Node.js), lalu menjalankan FastAPI yang menyajikan API dan tampilan sekaligus.

## Pemeriksaan (2026-11-26)

- Playwright + Edge headless di 1366 px dan 390 px: Beranda, Tren, Kampus (Unand), Bandingkan (Unand + 4 saran), Jurusan (Kedokteran Unand), Rencana (Bisnis Digital, 40 kursi → ±695), Peta (Sumatera Barat; Kedokteran Unand), Metode. Tidak ada galat konsol, baik di server pengembangan maupun build produksi.
- Lebar dokumen = lebar layar di semua halaman pada 390 px; tabel lebar bergulir di dalam kotaknya.
- Tata letak cetak halaman jurusan diperiksa lewat emulasi media cetak (A4).
- `npx eslint src` bersih.

## Keterbatasan dan pekerjaan lanjutan

- Situs belum diterbitkan; rencana VPS: Nginx menyajikan `web/dist` dan meneruskan `/api` ke uvicorn (systemd). Vercel tidak cocok untuk API karena pustaka + model ±500 MB.
- `dashboard/` (Streamlit) masih ada di repo dan akan dihapus setelah disetujui tim.
- Pemisahan bidang ICT dari `teknik` masih usulan (lihat *Hal yang masih terbuka* di `KEPUTUSAN_METODOLOGI.md`).
- Kebutuhan pengguna diturunkan dari pola data, belum dari wawancara pengelola PTN.
