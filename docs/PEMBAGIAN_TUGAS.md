# Pembagian Tugas dan Status Pengerjaan

Dokumen ini adalah **sumber kebenaran bersama** untuk pembagian tugas, ketergantungan antarpekerjaan, keluaran yang wajib diserahkan, dan status pengerjaan kelompok.

Setiap anggota wajib membaca dokumen ini bersama [STANDAR_PENGERJAAN.md](STANDAR_PENGERJAAN.md) sebelum mulai bekerja. Perubahan tugas, status, tenggat, atau lokasi berkas harus langsung diperbarui di sini dan dicatat di [CHANGELOG.md](CHANGELOG.md).

Tutorial langkah demi langkah tersedia di [PANDUAN_ANGGOTA.md](PANDUAN_ANGGOTA.md) dan wajib diikuti sesuai penanggung jawab.

## Identitas proyek

- **Konteks:** Tugas Besar mata kuliah Machine Learning.
- **Judul:** *Estimasi Jumlah Peminat Program Studi Menggunakan Regresi pada Data SNPMB sebagai Dasar Pembentukan Angka Pembanding Antar Perguruan Tinggi*.
- **Anggota:** Mikail, Shiddiq, Duha, dan Ihsan.
- **Cakupan:** seluruh PTN peserta SNPMB; Universitas Andalas hanya contoh ilustrasi, bukan studi kasus.
- **Folder bersama:** belum dicantumkan—isi setelah tautan final disepakati.

## Arti status

| Status | Arti |
|---|---|
| **Selesai** | Artefak tersedia di repositori, dapat dibuka, dan sudah melewati pemeriksaan yang relevan |
| **Berjalan** | Sedang dikerjakan; artefak boleh belum final |
| **Menunggu** | Belum dapat dimulai karena bergantung pada pekerjaan lain |
| **Belum tersedia di repo** | Tidak ada artefak yang dapat diverifikasi di repositori; status di luar repo harus dikonfirmasi kepada penanggung jawab |

Status tidak boleh diubah menjadi **Selesai** hanya berdasarkan kabar lisan. Cantumkan berkas atau hasil yang dapat diperiksa.

## Tahap 1 — Fondasi, laporan awal, presentasi, dan eksplorasi

**Tenggat:** belum ditentukan.

| Penanggung jawab | Tugas | Keluaran wajib | Status dan bukti |
|---|---|---|---|
| Mikail | Pemetaan kelompok bidang, pemilihan fitur, pembagian data latih/uji, fungsi evaluasi, dan template notebook | `src/fitur_kelompok_bidang.py`, `src/fondasi.py`, `notebooks/template_model.ipynb`, serta dokumentasi metodologi | **Selesai.** Fondasi lolos pemeriksaan sintaks, kebocoran fitur, NaN, pembagian temporal, dan lipatan waktu |
| Ihsan | BAB I: latar belakang, rumusan masalah, batasan, tujuan, manfaat; BAB II: tinjauan pustaka; memeriksa tautan jurnal, nama penulis, dan judul | Dokumen BAB I–II dan daftar pustaka terverifikasi | **Belum tersedia di repo** |
| Shiddiq | Revisi PPT mengikuti judul yang disetujui; hapus “Universitas Andalas” dari rumusan masalah/tujuan 4–5; ubah manfaat menjadi “Manfaat bagi Perguruan Tinggi”; koreksi 216% menjadi 21,6% dan 473% menjadi 47,3%; hapus referensi ganda; ganti “Zub dkk.” menjadi “Raftopoulos dkk. (2024)” | PPT revisi | **Belum tersedia di repo** |
| Duha | Menu Eksplorasi Data di Streamlit: grafik tren peminat per prodi dengan filter PTN, jalur, dan tahun menggunakan CSV yang tersedia | Aplikasi atau modul Streamlit yang dapat dijalankan | **Berjalan.** Dashboard di `dashboard/streamlit_app.py` (digabung ke `main` pada 2026-11-16 dari branch `duha-fondasi-v2`; deployment masih dari fork Duha) sudah membaca tiga skenario dan hanya hasil versi fondasi terbaru; ketiga pilihan Hasil Pengujian lolos AppTest. Cloud terbit di https://snpmb-insight.streamlit.app/ dan Beranda serta Hasil Pengujian sudah diverifikasi (2026-11-14). Akses publik terverifikasi dan tampilan dirapikan pada 2026-11-16 dengan sidebar hijau pinus dan pilihan perbandingan dua/tiga jurusan; enam menu lolos AppTest. Integrasi prediksi baru dan pemindahan deployment ke repo kelompok menunggu Mikail. Lihat `docs/DASHBOARD_STREAMLIT.md`. **2026-11-26:** dasbor Streamlit digantikan situs React + FastAPI (`docs/SITUS_WEB.md`); modul Duha menjadi dasar versi awal |

## Tahap 2 — Pelatihan model

Tahap ini dimulai setelah fondasi dan template Mikail selesai. Semua model wajib memuat data melalui `src/fondasi.py`; bagian data dan evaluasi pada template tidak boleh diubah.

**Tenggat:** belum ditentukan.

| Penanggung jawab | Model/tugas | Keluaran wajib | Status dan bukti |
|---|---|---|---|
| Mikail | Baseline rata-rata per kelompok bidang; baseline lag-1 sebagai pembanding tambahan | `notebooks/00_baseline.ipynb` dan hasil baseline di `hasil/evaluasi.csv` | **Selesai.** Terdapat 9 baris hasil baseline tanpa hasil model anggota lain |
| Mikail | Fitur prodi sejenis: normalisasi `prodi_normal`, tiga fitur berbasis t−1, skenario `tanpa_riwayat_sendiri`, dan baseline prodi sejenis | `src/fitur_prodi_sejenis.py`, pembaruan `src/fondasi.py` dan `notebooks/00_baseline.ipynb`, hasil di `hasil/evaluasi.csv` | **Selesai (fondasi versi 2, 2026-11-12).** Pemetaan 755 `prodi_normal` disetujui dengan perubahan GEOLOGI dan PEMBENIHAN IKAN (K-20). `python src/fitur_prodi_sejenis.py --uji`: 2.000/2.000 baris sampel cocok dengan hitungan manual. Ketiga skenario × tiga jalur lolos validasi `muat_data()`. Penanda vokasi SNBT (K-19) dan perbaikan `is_psdku` 182 → 188 prodi (K-16) ikut diterapkan. `notebooks/00_baseline.ipynb` dijalankan ulang: 15 baris baseline `versi_fondasi = 2` di `hasil/evaluasi.csv`, pengukuran penanda di `hasil/analisis_penanda_rezim.csv`. Skenario prodi baru dinilai dengan lipatan kelompok prodi (K-24); `log_fitur()` untuk model linear bertarget log (K-23). Template diuji dengan berkas evaluasi terpisah memakai contoh Linear Regression: 6 konfigurasi berjalan. **Dampak:** ketiga model wajib dijalankan ulang (K-22) |
| Ihsan | Linear Regression | `notebooks/01_linear_regression.ipynb` dan baris evaluasi model | **Selesai (fondasi versi 2, 2026-11-16), digabung ke `main` pada 2026-11-16 (dari branch `linear-regression-01-ihsan`).** Notebook disalin ulang dari template terbaru; hanya sel *ISI BAGIAN INI* yang diubah (contoh Linear Regression template: `log_fitur()` untuk target log, tanpa penyetelan). Dijalankan dari atas dengan `nbconvert --execute`: 0 error. Enam baris `linear_regression` `versi_fondasi = 2` (gabungan) di `hasil/evaluasi.csv`. `dengan_lag` belum mengalahkan `baseline_lag1` (MAE 84,02 vs 66,11); `tanpa_lag` (204,78 vs 299,57) dan `tanpa_riwayat_sendiri` (163,33 vs 254,52) mengalahkan baseline terkuatnya pada target log. Target asli menghasilkan 1.065/1.160/1.563 prediksi negatif sehingga RMSLE kosong. Target log stabil: R² `dengan_lag` 0,7546. Rincian di CHANGELOG [0.8.1] **2026-11-26: fondasi naik ke versi 3 (K-30); jalankan ulang notebook tanpa mengubah konfigurasi agar baris evaluasi menjadi versi 3.** |
| Shiddiq | Random Forest, feature importance, dan rentang prediksi untuk prodi baru | `notebooks/02_random_forest.ipynb`, hasil evaluasi, feature importance, dan metode rentang prediksi yang terdokumentasi | **Berjalan, siap ditinjau (fondasi versi 2, 2026-11-16).** Digabung ke `main` pada 2026-11-16 (dari branch `random-forest-02-shiddiq`): `notebooks/02_random_forest.ipynb` dibangun ulang dari template versi 2 dan berjalan tanpa error dari atas; tiga sel *JANGAN DIUBAH* identik dengan template (dibandingkan otomatis). Enam baris `random_forest` (gabungan; 3 skenario × target asli/log, `versi_fondasi = 2`) tercatat di `hasil/evaluasi.csv`, tanpa prediksi negatif. Konfigurasi final `max_depth=None, min_samples_leaf=2, max_features=0.33, n_estimators=300, random_state=42`, dipilih dengan `lipatan_waktu()` dari 24 kandidat (`hasil/tuning_random_forest.csv`; data uji 2025 tidak dipakai). Hasil uji 2025 (gabungan): `dengan_lag` MAE 68,06 (asli) / 72,74 (log) vs `baseline_lag1` 66,11, belum mengalahkan baseline pada MAE, MAPE, dan R², tetapi RMSLE 0,3385 lebih rendah daripada 0,3633; `tanpa_riwayat_sendiri` MAE 146,61 / 143,41 vs `baseline_rata_sejenis` 254,52; `tanpa_lag` MAE 185,16 / 178,92 vs `baseline_rata_kelompok` 299,57. Feature importance (impurity dan permutasi grup, 3 skenario × 2 target) di `hasil/grafik/importance_random_forest_2021_2024.csv` dan `.png`. Rentang prediksi prodi baru: persentil ke-10 dan ke-90 antarpohon ("rentang empiris antarpohon", K-25); cakupan pada validasi 2024 hanya 72,6% (`tanpa_riwayat_sendiri`) dan 57,0% (`tanpa_lag`) dari 80% nominal, tanpa kalibrasi (`hasil/rentang_prediksi_random_forest_cakupan_2024.csv`). **Belum:** contoh prodi baru dengan masukan kustom, menunggu fungsi masukan prodi baru dari Mikail; status belum ditandai **Selesai** sampai ditinjau **2026-11-26: fondasi naik ke versi 3 (K-30); jalankan ulang notebook tanpa mengubah konfigurasi agar baris evaluasi menjadi versi 3.** |
| Duha | XGBoost | `notebooks/03_xgboost.ipynb` dan baris evaluasi model | **Selesai (fondasi versi 2, 2026-11-14).** Enam kombinasi (tiga skenario × target asli/log) tercatat melalui `evaluasi()` di `hasil/evaluasi.csv`; `scripts/validasi_xgboost.py` lolos. Lihat `docs/HASIL_XGBOOST.md`. Skenario dengan lag belum mengalahkan baseline lag-1. **2026-11-26: fondasi naik ke versi 3 (K-30); jalankan ulang notebook tanpa mengubah konfigurasi agar baris evaluasi menjadi versi 3.** |

Setiap model wajib menjalankan:

1. Skenario `dengan_lag`, `tanpa_lag`, dan `tanpa_riwayat_sendiri` pada `versi_fondasi` terbaru (saat ini 2).
2. Target skala asli dan target `log1p` sesuai K-15.
3. Evaluasi MAE, MAPE, R², serta RMSLE sebagai metrik pelengkap.
4. Penyetelan hyperparameter hanya dengan `lipatan_waktu()` bila penyetelan dilakukan.
5. Penyimpanan hasil melalui `evaluasi()` ke `hasil/evaluasi.csv`.

## Tahap 3 — Integrasi dan pelaporan akhir

Tahap ini dimulai setelah hasil ketiga model tersedia dan dapat dibandingkan.

**Tenggat:** belum ditentukan.

| Penanggung jawab | Tugas | Keluaran wajib | Status dan ketergantungan |
|---|---|---|---|
| Mikail | Menggabungkan hasil, membuat tabel perbandingan, memilih model terbaik, dan menghubungkannya ke Streamlit untuk menu estimasi prodi baru, pemetaan prodi, dan perbandingan model | Tabel perbandingan final, dasar pemilihan model, dan integrasi Streamlit | **Berjalan.** Ketiga model digabung ke `main` (2026-11-16). Perbandingan validasi dan pemilihan model sementara selesai: `scripts/bandingkan_model.py`, `hasil/perbandingan_model.csv`, K-26. Contoh keluaran di `hasil/contoh_prediksi_2025.csv`. Angka pembanding 2025 (K-27) dan estimasi 386 prodi baru 2026 (K-28) dihitung oleh `scripts/siapkan_dasbor.py`. Dasbor Streamlit diganti situs React + FastAPI (`api/`, `web/`, 2026-11-26) dengan halaman Tren nasional, Kampus saya + peringatan dini, Bandingkan pesaing, Jurusan baru (model dipanggil langsung), Peta, dan Metode; diperiksa di laptop dan ponsel tanpa galat konsol (`docs/SITUS_WEB.md`). Belum: penerbitan di VPS dan penghapusan `dashboard/` setelah disetujui tim |
| Ihsan | BAB V: kesimpulan dan saran | Dokumen BAB V yang konsisten dengan hasil final | **Menunggu** hasil dan pembahasan final |
| Shiddiq | BAB IV: hasil dan pembahasan | Dokumen BAB IV beserta tabel/grafik hasil | **Menunggu** seluruh hasil model |
| Duha | BAB III: metodologi pengumpulan data, fitur, algoritma, dan evaluasi | Dokumen BAB III yang mengikuti keputusan K-01–K-28 | **Menunggu** rincian implementasi final |

## Aturan serah terima

Sebuah tugas baru dapat dinyatakan selesai bila:

- berkas keluaran disimpan pada folder yang disepakati dan memakai jalur relatif;
- berkas dapat dibuka atau dijalankan tanpa error yang belum dijelaskan;
- angka, metode, dan istilah konsisten dengan dokumentasi proyek;
- perubahan penting dicatat di `docs/CHANGELOG.md`;
- status dan bukti pada dokumen ini diperbarui;
- penanggung jawab berikutnya diberi tahu mengenai nama berkas, cara menjalankan, asumsi, dan keterbatasannya.

Jika pekerjaan dilakukan di luar repositori, misalnya PPT atau dokumen laporan di folder bersama, tautan atau salinan finalnya tetap harus dicantumkan di bagian tugas terkait.

## Peta dokumentasi

| Informasi | Sumber kebenaran |
|---|---|
| Orientasi proyek, anggota, dan cara mulai | `README.md` |
| Pembagian tugas, status, tenggat, dependensi, dan serah terima | `docs/PEMBAGIAN_TUGAS.md` |
| Aturan teknis kerja bersama | `docs/STANDAR_PENGERJAAN.md` |
| Keputusan metodologi dan alasannya | `docs/KEPUTUSAN_METODOLOGI.md` |
| Arti kolom dan status fitur | `docs/KAMUS_DATA.md` |
| Riwayat perubahan | `docs/CHANGELOG.md` |

Jika dua dokumen bertentangan, hentikan pekerjaan yang terdampak, selaraskan dokumennya melalui diskusi tim, lalu catat keputusan di changelog sebelum melanjutkan.
