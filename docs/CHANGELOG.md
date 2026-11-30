# Riwayat Perubahan

Semua perubahan penting pada data, fitur, dan kode dicatat di sini, terbaru di atas. Setiap entri menyebut **apa** yang berubah dan **dampaknya** bagi anggota tim.

Format: `[versi] — tanggal`, lalu kelompok *Ditambahkan*, *Diubah*, *Diperbaiki*, *Dihapus*.

---

## [1.3.0] — 2026-11-30

### Ditambahkan
- **Perkiraan 2027 untuk jurusan lama** ([K-32](KEPUTUSAN_METODOLOGI.md#k-32)): kartu *Perkiraan 2026* di detail jurusan dan Jurusan saya menjadi *Perkiraan ke depan* dengan pendaftar 2026 (seleksi sudah berjalan, angka belum dibuka SNPMB) dan 2027 (untuk perencanaan). Keduanya sama dengan pendaftar 2025; kisaran 2026 ×0,72–×1,55 dan 2027 ×0,63–×1,67, cakupan uji bergiliran 77,9% dan 76,9%.

### Diubah
- Kisaran perkiraan 2026 dihitung ulang dengan aturan K-32 (semua periode setahun 2021–2025, tanpa pasangan vokasi SNBT yang melewati lonjakan 2024). Sebelumnya ×0,67–×1,71 dengan cakupan uji 2025 86,5% (K-31). Contoh Sistem Informasi Unand SNBT: 2026 kisaran 659–1.690 menjadi 714–1.530.
- API `/api/jurusan/{id_prodi}`: kolom `perkiraan_2026` diganti `perkiraan_ke_depan` (berisi daftar tahun 2026 dan 2027).

**Dampak bagi anggota:** angka perkiraan 2026 di naskah presentasi atau slide perlu disesuaikan. Model dan `evaluasi.csv` tidak berubah.

---

## [1.2.1] — 2026-11-29

### Diubah
- **Arah arus di Peta pendaftar**: setiap garis kini memiliki jejak tipis, garis putus-putus yang bergerak dari asal ke tujuan, dan mata panah di sepanjang garis. Di bawah setiap peta ada keterangan arah (mode provinsi: provinsi asal → provinsi kampus tujuan; mode jurusan: provinsi asal pendaftar → provinsi kampus). Animasi dimatikan bila peramban mengaktifkan pengaturan kurangi gerakan. Data dan angka tidak berubah.

- **Bilah filter atas hanya di halaman yang memakainya**: kampus + jalur di Ringkasan nasional, Kampus saya, Jurusan saya, dan Bandingkan pesaing; jalur saja di Tren dan detail jurusan; tidak tampil di Jurusan baru, Peta pendaftar, Cara kerja, dan Metode (halaman itu punya pilihan sendiri atau tidak memakai filter). Di ponsel bilah tetap ada untuk tombol menu.
- **Satuan pada kartu angka (KPI)** di Ringkasan nasional dan Kampus saya: setiap angka diberi satuan (jurusan, pendaftar, kursi, pendaftar per kursi) dan keterangan singkat; "Per kursi" menjadi "Persaingan: N pendaftar per kursi", "Perlu perhatian" diberi satuan jurusan.
- **Tabel Kampus saya**: kolom "Biasanya sekitar" menjadi "Perkiraan", "Selisih" menjadi "Pendaftar vs perkiraan" dengan isi seperti "50% di atas" / "25% di bawah", dan "Tren 2021–25" menjadi "Perubahan sejak 2022" (angkanya memang dihitung dari 2022). Di bawah tabel ada keterangan setiap kolom beserta contoh hitungan; judul kolom punya keterangan saat disorot.

### Diperbaiki
- **Nama kampus saat titik di peta disorot** (detail jurusan, *Peta kampus yang membuka jurusan ini*): sebelumnya teks popup titik tertimpa nama provinsi di bawahnya. Kini popup menampilkan nama kampus (tebal), pendaftar 2025, keterangan, dan tanda *kampus ini*; titik yang bertumpuk didaftar semua (maksimal enam, sisanya disebut jumlahnya).
- **Unduh laporan (PDF)**: peta tidak lagi kosong. Saat peramban beralih ke ukuran cetak, kanvas peta dikosongkan sebelum sempat digambar ulang; kini peta beserta penanda nomor dan titik asal dipotret ke gambar tepat sebelum mencetak (`beforeprint`), dan gambar itu yang dicetak. Warna latar (batang *Dibanding kampus lain*, bilah kisaran, titik legenda) ikut tercetak; latar halaman tetap putih.

---

## [1.2.0] — 2026-11-26

Fondasi versi 3 (rumpun bidang) dan tampilan dashboard.

### Diubah
- **Fondasi versi 3** ([K-30](KEPUTUSAN_METODOLOGI.md#k-30)): fitur bidang kini `rumpun_bidang` (36 rumpun), menggantikan `kelompok_bidang` (10 kelompok). Untuk prodi tanpa prodi sejenis, MAE validasi turun 180,6 → 157,0 dan MAE uji 2025 turun 178,9 → 157,8 (R² 0,56 → 0,67). Model terpilih `tanpa_lag` berganti dari Random Forest ke XGBoost log. Untuk prodi dengan prodi sejenis, hasil praktis sama (validasi 130,0 → 131,0; uji 129,4 → 133,9).
- `scripts/bandingkan_model.py` menghitung sendiri skor uji 2025 setiap konfigurasi (`hasil/uji_perbandingan_model.csv`) dan faktor terpenting model terpilih per kelompok fitur (`hasil/faktor_model.csv`). Skrip ini tidak menulis `evaluasi.csv`.
- `scripts/siapkan_dasbor.py` membaca model terpilih dari `hasil/perbandingan_model.csv`, bukan daftar tetap. Angka pembanding dan estimasi 2026 dihitung ulang: cakupan rentang 80,9%; 1.291 / 7.930 / 578 prodi di atas / wajar / di bawah wajar.
- `notebooks/00_baseline.ipynb` memakai `rumpun_bidang` untuk baseline rata-rata bidang dan dijalankan ulang; 15 baris baseline versi 3 tercatat di `evaluasi.csv`.
- Tampilan profesional sederhana (`web/src/tema.css`): latar netral, kartu putih, satu aksen biru, huruf IBM Plex Sans, jarak lega. Teks penjelas dipangkas; penjelasan metode dikumpulkan di halaman Metode. Warna kategori angka pembanding tidak berubah.
- **Perkiraan 2026 untuk jurusan lama** di halaman detail jurusan dan Jurusan saya ([K-31](KEPUTUSAN_METODOLOGI.md#k-31)): sama dengan pendaftar 2025, kisaran ×0,67–×1,71 dari galat validasi 2023–2024 (cakupan uji 2025: 86,5%), ditambah kursi 2026 dan pendaftar per kursi.
- Halaman **Cara kerja** (`/cara-kerja`): alur 8 langkah dari pengambilan data SNPMB sampai tampil di situs; angka model dibaca dari `/api/akurasi`, jadi selalu sesuai versi fondasi.
- Matriks *Bandingkan per kampus*: judul tabel menjelaskan isinya (pendaftar 2025; di bawahnya pendaftar per kursi dan perubahan sejak 2022; tepi biru = terbanyak), sel tetap ringkas.
- **Bandingkan per jurusan**: di halaman Bandingkan pesaing, mode *Per jurusan* membandingkan satu jurusan kampus Anda dengan jurusan yang sama di sampai lima kampus (saran awal: sepulau, pendaftar terbanyak): tabel pendaftar, kursi, per kursi, perubahan sejak 2022, keterangan, peringkat, grafik tren 2021–2025, dan per kursi. Tombol *Bandingkan dengan pesaing* ada di detail jurusan kampus Anda. API `/api/banding-jurusan/{id_prodi}`.
- **Sinyal keputusan** pada hasil jurusan baru: peminat per kursi dibanding rumpun, pesaing di provinsi/pulau, tren minat 2022–2025, kejenuhan, dan pendaftar dari provinsi kampus yang lari ke luar provinsi (aturan di K-29).
- Saran nama jurusan diperbaiki: singkatan 2 huruf (AI, TI, SI, DKV, HI, dll.), kata yang belum selesai diketik, dan saran wajib cocok pada kata inti (bukan hanya Teknik/Teknologi/Rekayasa). Memperbaiki pola "AI" yang rusak sehingga sempat menyarankan jurusan berkata "Air".
- Layar pemuatan saat menghitung perkiraan jurusan baru: animasi gelombang batang, tahapan proses yang dikerjakan server, bilah kemajuan, dan satu fakta data yang berganti; tampil minimal ±2,5 detik dan menghormati pengaturan kurangi gerakan.
- Menu **Jurusan saya**: pengguna memilih satu jurusan di kampusnya (diingat peramban bersama kampus dan jalur) dan langsung melihat rincian jurusan itu; tombol *Jadikan jurusan saya* ada di halaman detail jurusan kampus Anda.
- Situs menjadi **dashboard**: sidebar menu, filter global kampus dan jalur di bilah atas (berlaku di semua halaman dan diingat peramban), kartu KPI, grafik kolom per tahun, batang tersegmen kategori, dan grafik pesaing. Formulir jurusan baru memakai rumpun bidang dan menampilkan sebaran pendaftar jurusan se-rumpun. Tren dapat disaring per rumpun.

**Dampak bagi anggota:** jalankan ulang notebook model masing-masing (`01_linear_regression`, `02_random_forest`, `03_xgboost`) di `main` terbaru tanpa mengubah konfigurasi, agar barisnya di `evaluasi.csv` menjadi versi 3. Baris versi 2 yang tersisa tidak boleh dibandingkan dengan versi 3 (K-22). Angka untuk presentasi: lihat tabel K-26 versi 3.

---

## [1.1.0] — 2026-11-26

Dasbor Streamlit diganti situs React + FastAPI yang berfokus pada keputusan jurusan. Model dan angka evaluasi **tidak berubah**.

### Ditambahkan
- `api/` (FastAPI) dan `web/` (React 19 + Vite): situs Atlas Peminat PTN. Halaman baru Tren nasional dan Bandingkan; Kampus saya mendapat bagian *Perlu perhatian* dan kolom tren 2021–2025; detail jurusan mendapat *Sasaran promosi* dan *Unduh laporan (PDF)*. Rincian di `docs/SITUS_WEB.md`.
- `api/analitik.py` dengan aturan deskriptif yang dicatat di [K-29](KEPUTUSAN_METODOLOGI.md#k-29): tren 2022→2025 dari kampus tetap, tanda peringatan dini, kursi tak terisi minimal, saran pesaing, dan provinsi belum tergarap.
- Saran nama jurusan di formulir jurusan baru: tahan salah ketik dan istilah Inggris umum (contoh: "Artificial Inteligence" → Kecerdasan Artifisial). Fitur prodi sejenis (K-03) tidak berubah; saran hanya membantu pengguna memilih nama baku.
- `scripts/jalankan_situs.py` dan `jalankan_situs.bat`: satu perintah untuk membangun tampilan dan menyalakan situs di http://127.0.0.1:8000.
- Tanggal pengambilan data (7 September 2026) tampil di kaki situs.

### Diubah
- `requirements.txt`: versi scikit-learn (1.9.1), xgboost (3.4.1), dan joblib (1.6.0) dikunci; fastapi dan uvicorn ditambahkan. Cache model situs hanya terbaca dengan versi yang sama.
- Label "386 jurusan baru 2026" di beranda dipecah per jalur (192 SNBT, 194 SNBP), karena 386 adalah gabungan jurusan × jalur.

### Dihapus
- Tidak ada. `dashboard/` (Streamlit) masih disimpan sampai tim setuju menghapusnya.

**Dampak bagi anggota:** tidak ada perubahan pada fondasi, notebook, atau `hasil/evaluasi.csv`. Angka yang dipakai untuk menjawab pertanyaan tentang model masing-masing tetap berlaku. Pemisahan bidang ICT dari `teknik` masih usulan dan ditunda setelah presentasi.

---

## [1.0.0] — 2026-11-26

Angka pembanding, estimasi prodi baru 2026, dan desain ulang dasbor.

### Ditambahkan
- `scripts/siapkan_dasbor.py` dan `hasil/dasbor/`: angka pembanding 2025 untuk 9.799 prodi dengan rentang wajar dari galat validasi ([K-27](KEPUTUSAN_METODOLOGI.md#k-27)); rentang memuat 81,9% prodi pada data uji 2025 (target 80%). Estimasi 386 prodi baru di katalog 2026 dari model final 2021–2025 ([K-28](KEPUTUSAN_METODOLOGI.md#k-28)). Peta 34 provinsi (GeoJSON berlisensi MIT, sumber BAKOSURTANAL/Dukcapil).
- Dasbor "Atlas Peminat PTN" dengan lima halaman: Beranda (peta arus pendaftar SNBT 2025), Cek prodi, Asal pendaftar, Prodi baru 2026, dan Seberapa akurat?. Rincian, audit versi awal, dan token desain di `docs/DASHBOARD_STREAMLIT.md`.

### Diubah
- `dashboard/streamlit_app.py`, `dashboard/style.css`, `.streamlit/config.toml`: navigasi di atas, huruf Plus Jakarta Sans, palet divergen tervalidasi untuk kategori angka pembanding, pemisah ribuan titik. Menu lama Cari Jurusan dan Bandingkan Jurusan digantikan Cek prodi; Perkiraan Peminat yang kosong digantikan Prodi baru 2026.
- `daya_tampung_kini` boleh dipakai sebagai daya tampung hanya untuk baris estimasi 2026 (K-28).
- Bahasa dasbor diganti bahasa awam ("jurusan", "lebih ramai/sepi dari biasanya", "rata-rata meleset"), ditambah ilustrasi, piktogram orang per kursi, bar pengukur, dan peta provinsi bernomor yang menggantikan peta arus nasional yang sulit dibaca. Rincian di `docs/DASHBOARD_STREAMLIT.md`.

---

## [0.9.0] — 2026-11-16

Penggabungan hasil ketiga model dan pemilihan model sementara.

### Ditambahkan
- Cabang `linear-regression-01-ihsan`, `random-forest-02-shiddiq`, dan `duha-fondasi-v2` digabung ke `main`. `hasil/evaluasi.csv` berisi 33 baris `versi_fondasi = 2`: 15 baseline dan 6 baris untuk setiap model.
- `scripts/bandingkan_model.py`: skor validasi `lipatan_waktu()` ketiga model dan baseline dengan konfigurasi final masing-masing, lalu pemilihan model per skenario ([K-26](KEPUTUSAN_METODOLOGI.md#k-26)). Keluaran: `hasil/validasi_perbandingan_model.csv` dan `hasil/perbandingan_model.csv`.
- `scripts/contoh_prediksi.py`: contoh prediksi vs aktual 2025 untuk prodi Unand (ilustrasi) dan sampel acak nasional, di `hasil/contoh_prediksi_2025.csv`.
- K-26: model sementara adalah `baseline_lag1` untuk `dengan_lag` (belum ada model yang lebih baik di validasi), Random Forest log untuk `tanpa_lag`, dan XGBoost log untuk `tanpa_riwayat_sendiri`.

### Diperbaiki
- Sel pertama template dan `00_baseline.ipynb` tidak lagi berputar tanpa akhir bila notebook dibuka dari luar folder repo; kini berhenti dengan pesan yang jelas (dilaporkan Shiddiq di [0.7.2]). Notebook anggota yang sudah berjalan di dalam repo tidak perlu diubah.
- Entri CHANGELOG dari ketiga cabang diberi nomor versi dan diurutkan menurut tanggal.

---

## [0.8.6] — 2026-11-16

Random Forest dijalankan ulang pada fondasi versi 2 (tiga skenario × target asli/log), disetel ulang, dilengkapi feature importance dan rentang prediksi prodi baru (branch `random-forest-02-shiddiq`). Hasil versi 1 (entri 2026-10-29 di bawah) tidak setara dan tidak lagi ada di `hasil/evaluasi.csv`.

### Ditambahkan
- `notebooks/02_random_forest.ipynb` dibangun ulang dari template versi 2: `buat_model(target)` untuk Random Forest; sel *JANGAN DIUBAH* tidak disentuh (identik dengan template). Sel penyetelan, feature importance, dan rentang prediksi berada di luar sel terkunci.
- `hasil/tuning_random_forest.csv`: skor validasi 24 kandidat × 6 kombinasi dengan `lipatan_waktu()` (lipatan kelompok pada skenario prodi baru, K-24), 100 pohon saat pencarian. Satu konfigurasi bersama dipilih lewat rata-rata peringkat MAE (aturan ditetapkan sebelum melihat hasil): `max_depth=None`, `min_samples_leaf=2`, `max_features=0.33`, model akhir `n_estimators=300`. Peringkat rata-rata 3,5 vs bawaan 15,7; MAE validasi rata-rata 140,4 vs 144,2. Hasil sementara disimpan per kandidat agar penyetelan dapat dilanjutkan.
- `hasil/grafik/importance_random_forest_2021_2024.csv` dan `.png`: impurity dan permutasi grup pada lipatan validasi waktu untuk tiga skenario × dua target. Grafik utama memakai target log, dipilih dari skor validasi penyetelan.
- `hasil/rentang_prediksi_random_forest_cakupan_2024.csv` dan `..._contoh_2024.csv`: rentang empiris antarpohon (persentil ke-10 dan ke-90, dikembalikan ke skala orang sebelum persentil), cakupan pada validasi 2024, dan contoh baris validasi ([K-25](KEPUTUSAN_METODOLOGI.md#k-25)).
- Enam baris `random_forest` di `hasil/evaluasi.csv` (`versi_fondasi = 2`, jalur gabungan, uji 2025, tanpa prediksi negatif):

  | skenario | target | MAE | MAPE | R² | RMSLE |
  |---|---|---|---|---|---|
  | dengan_lag | asli | 68,06 | 27,26 | 0,9294 | 0,3385 |
  | dengan_lag | log | 72,74 | 24,25 | 0,9050 | 0,3505 |
  | tanpa_riwayat_sendiri | asli | 146,61 | 135,75 | 0,6778 | 0,7663 |
  | tanpa_riwayat_sendiri | log | 143,41 | 59,26 | 0,6293 | 0,6208 |
  | tanpa_lag | asli | 185,16 | 149,75 | 0,6067 | 0,8482 |
  | tanpa_lag | log | 178,92 | 79,50 | 0,5550 | 0,7469 |

### Diubah
- `hasil/evaluasi.csv`: konflik penggabungan dengan `main` diselesaikan dengan versi `main`; empat baris Random Forest versi 1 dihapus dari berkas (tetap ada di commit `14d44cc`).
- Entri Random Forest 2026-10-29 diberi label "fondasi versi 1".

### Catatan untuk tim
- `dengan_lag`: Random Forest belum mengalahkan `baseline_lag1` (MAE 66,11; MAPE 23,65; R² 0,9480). Selisih MAE 2,95 (sekitar 3%), tetapi RMSLE Random Forest lebih rendah (0,3385 vs 0,3633). Pada versi 2 target asli lebih baik daripada log, kebalikan versi 1. Satu tahun uji, tanpa uji signifikansi.
- Skenario prodi baru: Random Forest jauh di bawah baseline pembandingnya (`tanpa_riwayat_sendiri` 143,41 vs 254,52; `tanpa_lag` 178,92 vs 299,57). Skor `tanpa_lag` lebih tinggi dari versi 1 (151,29) karena penilaian kini menyembunyikan prodi uji (K-24), bukan karena model memburuk.
- Rentang prediksi terlalu sempit: cakupan validasi 2024 hanya 72,6% (`tanpa_riwayat_sendiri`) dan 57,0% (`tanpa_lag`) dari 80% nominal. Tidak dikalibrasi ulang; harus disebut "rentang empiris antarpohon" dan tidak boleh disebut interval kepercayaan.
- Feature importance (target log, permutasi): `dengan_lag` didominasi `peminat_lag1` (kenaikan MAE ±196 orang), lalu fitur prodi sejenis (±59 dan ±43); `tanpa_riwayat_sendiri` didominasi `rata_peminat_prodi_sejenis_lag1` (±135); `tanpa_lag` paling bergantung pada `daya_tampung` (±71) dan `kelompok_bidang` (±55). Importance bukan bukti sebab-akibat; keterbatasannya tertulis di notebook.
- Cara menjalankan: bangun panel dengan `python src/ambil_data_snpmb.py`, lalu *Restart & Run All* dari dalam folder repo (±35 menit di mesin dua core). Penyetelan, importance, dan rentang memakai berkas CSV tersimpan bila ada; atur `ULANG_TUNING` / `ULANG_IMPORTANCE` ke `True` untuk menghitung ulang. CSV versi lain ditolak lewat pemeriksaan `versi_fondasi`.
- Belum ada: contoh prodi baru dengan masukan kustom, menunggu fungsi masukan prodi baru dari Mikail agar melewati transformasi yang sama dengan data latih.

---

## [0.8.5] — 2026-11-16

Linear Regression dijalankan ulang pada fondasi versi 2 (Ihsan).

### Diubah
- `notebooks/01_linear_regression.ipynb` disalin ulang dari template terbaru, sehingga ketiga sel *JANGAN DIUBAH* identik dengan template. Hanya sel *ISI BAGIAN INI* yang diubah: `NAMA_MODEL = "linear_regression"` dan ketiga baris contoh Linear Regression (`log_fitur()` + `StandardScaler` + `LinearRegression` untuk target log; `StandardScaler` + `LinearRegression` untuk target asli). Tanpa penyetelan.
- Enam baris `linear_regression` dengan `versi_fondasi = 2` di `hasil/evaluasi.csv` (gabungan). Baris versi 1 hilang karena konflik `evaluasi.csv` diselesaikan dengan versi `main`; angka versi 1 tetap tercatat di [0.7.1].

  | skenario | target | MAE | MAPE | R² | RMSLE | prediksi negatif | baseline terkuat (MAE) |
  |---|---|---|---|---|---|---|---|
  | dengan_lag | asli | 84,02 | 125,80 | 0,9347 | – | 1.065 | `baseline_lag1` 66,11 |
  | dengan_lag | log | 90,01 | 26,99 | 0,7546 | 0,3774 | 0 | `baseline_lag1` 66,11 |
  | tanpa_lag | asli | 245,46 | 434,89 | 0,4377 | – | 1.160 | `baseline_rata_kelompok` 299,57 |
  | tanpa_lag | log | 204,78 | 94,66 | 0,4239 | 0,8073 | 0 | `baseline_rata_kelompok` 299,57 |
  | tanpa_riwayat_sendiri | asli | 209,32 | 436,58 | 0,5561 | – | 1.563 | `baseline_rata_sejenis` 254,52 |
  | tanpa_riwayat_sendiri | log | 163,33 | 64,19 | 0,5995 | 0,6726 | 0 | `baseline_rata_sejenis` 254,52 |

### Catatan untuk tim
- `dengan_lag`: Linear Regression belum mengalahkan `baseline_lag1` (MAE terbaik 84,02 vs 66,11).
- `tanpa_lag` dan `tanpa_riwayat_sendiri`: kedua target mengalahkan baseline terkuat di skenarionya. Terbaik adalah target log pada `tanpa_riwayat_sendiri`, MAE 163,33, atau 35,8% di bawah `baseline_rata_sejenis`.
- Target log tidak lagi meledak berkat `log_fitur()` (K-23): R² `dengan_lag` 0,7546, sama dengan uji template pada [0.8.0] (versi 1: −527,06).
- Target asli tetap menghasilkan prediksi negatif (1.065 / 1.160 / 1.563). Prediksi itu dilaporkan apa adanya tanpa dipotong, sehingga RMSLE kosong.
- Cara menjalankan: `python src/ambil_data_snpmb.py` bila `data/olahan/` belum ada, lalu *Restart & Run All*. Notebook ini dijalankan dengan `jupyter nbconvert --execute` pada Python 3.12.10, dengan 0 error.

---

## [0.8.4] — 2026-11-16

- Memperbaiki identitas sidebar menjadi simbol buku terbuka, wordmark SNPMB Insight, dan kepanjangan Seleksi Nasional Penerimaan Mahasiswa Baru.
- Mengganti tiga kartu berwarna menjadi satu baris statistik tanpa kotak, dengan pemisah tipis. Sidebar tetap hijau pinus.
- Tampilan Beranda diperiksa di browser lokal; perubahan hanya pada presentasi, tanpa perubahan data atau model.

---

## [0.8.3] — 2026-11-16

- Mengganti sidebar menjadi hijau pinus dengan aksen sage, menghapus ikon kotak S, dan memperbesar huruf S pada wordmark SNPMB.
- Menyederhanakan Beranda menjadi filter jalur/tahun, ringkasan angka, tren, dan lima prodi dengan peminat terbanyak.
- Mengganti radio SNBP/SNBT dengan tombol pilihan menyatu. Perbandingan memakai dua pasangan kampus–jurusan dan opsi jurusan ketiga; pilihan ganda yang sama ditolak dengan pesan.
- Pemeriksaan: enam menu, tiga pasang pilihan, dan pilihan kosong lolos AppTest; Beranda serta perbandingan diperiksa di browser lokal. Model dan data evaluasi tidak diubah.

---

## [0.8.2] — 2026-11-16

- Memeriksa Sharing: `Make this app public` sudah aktif. Permintaan dengan sesi cookie baru tanpa login berhasil HTTP 200 pada https://snpmb-insight.streamlit.app/ .
- Merapikan sidebar navy, aksen biru/teal/amber, tombol utama, label kartu angka, panel grafik dan panduan. Warna grafik evaluasi membedakan model dan baseline.
- Keenam menu lolos AppTest; Beranda diperiksa secara visual. Data dan hasil evaluasi model tetap menggunakan fondasi versi 2.
- Deployment masih memakai fork Duha; pemindahan ke repo kelompok menunggu koordinasi Mikail.

---

## [0.8.1] — 2026-11-14

- Menyiapkan fork `duhaalul/estimasi-peminat-snpmb` beserta branch `duha-fondasi-v2` untuk deployment mandiri; Cloud berhasil terbit dan diverifikasi di https://snpmb-insight.streamlit.app/ pada Python 3.13.
- Menggabungkan fondasi versi 2 dari `main` ke branch Duha. Konflik `hasil/evaluasi.csv` diselesaikan dengan versi `main`; catatan changelog kedua branch digabung.
- Mengganti nama notebook menjadi `notebooks/03_xgboost.ipynb`, menyalin ulang tiga sel `JANGAN DIUBAH` dari template versi 2, dan mengubah antarmuka menjadi `buat_model(target)`.
- Menjalankan ulang XGBoost pada tiga skenario × dua target lewat `latih_dan_prediksi()` dan menyimpan enam baris `versi_fondasi = 2` melalui `evaluasi()`.
- Menyesuaikan skrip validasi dan halaman Hasil Pengujian Streamlit untuk tiga skenario. Dashboard hanya menampilkan hasil dari versi fondasi terbaru.
- Memperbarui `docs/HASIL_XGBOOST.md`, `docs/DASHBOARD_STREAMLIT.md`, dan status tugas. Deployment Streamlit Cloud masih memerlukan izin admin repo atau fork yang dimiliki akun Duha.

---

## [0.8.0] — 2026-11-12

Fondasi versi 2: fitur prodi sejenis, skenario ketiga, dan penanda vokasi SNBT. **Semua model wajib dijalankan ulang**; hasil versi 1 tidak setara dengan versi 2.

### Ditambahkan
- `src/fitur_prodi_sejenis.py`: normalisasi nama prodi menjadi `prodi_normal` (1.420 nama mentah → 755 nama baku, 148 entri sinonim) dan `tambah_fitur_sejenis()` untuk tiga fitur t−1 dari prodi sejenis (`prodi_normal` + `jenjang`, per jalur, PTN lain saja): `rata_peminat_prodi_sejenis_lag1`, `jumlah_ptn_punya_prodi_sejenis_lag1`, `rasio_peminat_vs_sejenis_lag1` ([K-20](KEPUTUSAN_METODOLOGI.md#k-20)). Uji `--uji`: 2.000/2.000 baris cocok dengan hitungan manual.
- Skenario `tanpa_riwayat_sendiri` untuk prodi baru yang punya padanan di PTN lain: latih 22.453, uji 8.834 baris (gabungan).
- Penanda `is_rezim_vokasi_snbt` (tahun ≥ 2024, skenario `tanpa_lag`) dan `is_lintas_rezim_vokasi_snbt` (tahun = 2024, skenario berbasis t−1) untuk lonjakan peminat vokasi SNBT; penyebab lonjakan belum diketahui ([K-19](KEPUTUSAN_METODOLOGI.md#k-19)).
- Baseline `baseline_rata_sejenis` dan pengukuran pengaruh penanda di `hasil/analisis_penanda_rezim.csv`.
- Kolom `versi_fondasi` di `hasil/evaluasi.csv` ([K-22](KEPUTUSAN_METODOLOGI.md#k-22)).
- `kelompok_prodi()`, `lipatan_uji()`, dan `latih_dan_prediksi()`: `tanpa_lag` dan `tanpa_riwayat_sendiri` dinilai dengan 5 lipatan kelompok prodi (PTN + nama baku + jenjang), sehingga prodi uji tidak pernah ikut dilatih. `lipatan_waktu()` ikut berkelompok untuk kedua skenario itu ([K-24](KEPUTUSAN_METODOLOGI.md#k-24)). Tanpa ini, skor kedua skenario 20–29% terlalu optimistis.
- K-21: keterbatasan `dengan_lag` yang bias ke prodi umum.
- `log_fitur()` di `fondasi.py`: `log1p` pada lima fitur yang sangat menceng, dipasang di pipeline model linear bertarget log ([K-23](KEPUTUSAN_METODOLOGI.md#k-23)). Pada Linear Regression `dengan_lag` target log, R² naik dari −1.640,99 menjadi 0,7546. `X` dari `muat_data()` tidak berubah; model pohon tidak memerlukannya.

### Diubah
- Skenario `dengan_lag` memakai ketiga fitur prodi sejenis dan kehilangan 8,7% baris yang tidak punya pembanding: latih 23.445 → 21.507, uji 9.416 → 8.508 (gabungan). Baris yang keluar didominasi prodi vokasi ([K-21](KEPUTUSAN_METODOLOGI.md#k-21)).
- `notebooks/00_baseline.ipynb` dijalankan ulang: 15 baris baseline untuk tiga skenario × tiga jalur. Baseline lag-1 gabungan kini MAE 66,11 (sebelumnya 67,54 pada baris uji versi 1).
- Template menilai 6 konfigurasi (3 skenario × 2 target) lewat `latih_dan_prediksi()`, menampilkan `baseline_rata_sejenis`, dan memanggil `buat_model(target)` sehingga praproses dapat berbeda per target. **Notebook salinan template lama harus menyalin ulang ketiga sel `JANGAN DIUBAH`.**
- Tafsiran K-11: Administrasi Perkantoran D3 Unand adalah contoh ekstrem lonjakan vokasi SNBT, bukan artefak satu prodi.
- Panduan anggota, standar pengerjaan, pembagian tugas, kamus data, dan CLAUDE.md diselaraskan dengan tiga skenario.

### Diperbaiki
- `is_psdku` kini menangkap `PDSKU`, `KAMP`, dan `FIKKIA BANYUWANGI`: 182 → 188 prodi (170 → 176 bertarget) ([K-16](KEPUTUSAN_METODOLOGI.md#k-16)).
- `GEOLOGI` tidak lagi digabung ke `TEKNIK GEOLOGI`; `TEKNOLOGI DAN MANAJEMEN PEMBENIHAN IKAN` digabung ke `TEKNOLOGI PEMBENIHAN IKAN`.

---

## [0.7.2] — 2026-10-29

Hasil model Random Forest, penyetelan hyperparameter, dan feature importance pada **fondasi versi 1** (branch `random-forest-02-shiddiq`; rentang prediksi prodi baru belum dikerjakan). Hasil ini **tidak setara** dengan fondasi versi 2 (K-22) dan dijalankan ulang di versi 2; empat baris `random_forest` versi 1 tidak lagi ada di `hasil/evaluasi.csv` dan dapat dilihat di commit `14d44cc`.

### Ditambahkan
- `notebooks/02_random_forest.ipynb`, salinan template dengan `NAMA_MODEL = "random_forest"`; sel *JANGAN DIUBAH* tidak disentuh. Sel *ISI BAGIAN INI* diubah, dan ditambah sel penyetelan serta feature importance di luar sel terkunci.
- `hasil/tuning_random_forest.csv`: skor validasi seluruh kandidat. Penyetelan memakai `lipatan_waktu()` saja (data uji 2025 tidak disentuh), 24 kandidat (bawaan + acak, `random_state=42`), 100 pohon saat pencarian. Satu konfigurasi bersama dipilih lewat rata-rata peringkat MAE di keempat kombinasi: `max_depth=30`, `min_samples_leaf=1`, `max_features=0.5`, model akhir `n_estimators=300`.
- `hasil/grafik/importance_random_forest_2021_2024.csv` dan `.png`: impurity dan permutasi grup (pada lipatan validasi waktu), kolom one-hot digabung ke fitur asal. Grafik utama memakai target log, dipilih dari skor validasi.
- Empat baris `random_forest` di `hasil/evaluasi.csv` (jalur gabungan):

  | skenario | target | MAE | MAPE | R² | RMSLE | prediksi negatif |
  |---|---|---|---|---|---|---|
  | dengan_lag | asli | 104,13 | 38,07 | 0,7716 | 0,4213 | 0 |
  | dengan_lag | log | 82,03 | 29,06 | 0,8902 | 0,3894 | 0 |
  | tanpa_lag | asli | 149,08 | 104,04 | 0,7247 | 0,7207 | 0 |
  | tanpa_lag | log | 151,29 | 59,07 | 0,6553 | 0,6573 | 0 |

### Catatan untuk tim
- Random Forest belum mengalahkan `baseline_lag1` (MAE 67,54; R² 0,9465) pada `dengan_lag`; pada `tanpa_lag` kedua target lebih baik daripada `baseline_rata_kelompok` (MAE 299,17).
- Pengaturan bawaan (sebelum penyetelan) menghasilkan MAE 115,28 / 93,69 (`dengan_lag`, asli / log) dan 155,91 / 154,03 (`tanpa_lag`, asli / log). Perbaikan di validasi 2023–2024 hanya sekitar 2% (MAE rata-rata 128,16 menjadi 125,77) dengan 2–3 lipatan, sehingga skornya berisik.
- Pada `dengan_lag`, model hampir seluruhnya bersandar pada `peminat_lag1` (permutasi: MAE naik ±299 orang; fitur lain paling besar ±5). Feature importance bukan bukti sebab-akibat; keterbatasannya tertulis di notebook.
- Cara menjalankan: bangun panel dengan `python src/ambil_data_snpmb.py` (folder `data/olahan/` tidak di-commit), lalu *Restart & Run All* dari dalam folder repo. Penyetelan dan importance memakai berkas CSV tersimpan; atur `ULANG_TUNING` / `ULANG_IMPORTANCE` ke `True` untuk menghitung ulang (±20 dan ±10 menit).
- Untuk Mikail: sel pertama template mencari folder `src/` dengan loop tanpa kondisi berhenti, sehingga berputar tanpa akhir bila notebook dijalankan dari luar folder repo. Tidak diubah; dilaporkan saja.
- Belum ada: rentang prediksi prodi baru (persentil antarpohon) dan cakupannya pada 2024. Contoh prodi baru menunggu fungsi masukan prodi baru dari Mikail agar melewati transformasi yang sama dengan data latih.

---

## [Dashboard awal] — 2026-10-27

- Menambahkan dashboard berbahasa sederhana dengan sidebar tombol berikon.
- Menambahkan pencarian dan perbandingan jurusan, hasil evaluasi, serta panduan istilah.
- Menyiapkan entry point `dashboard/streamlit_app.py`, dependensi khusus cloud, dan tema.
- Startup memakai skrip resmi untuk membangun panel dari snapshot repo.
- Enam menu lolos AppTest. Perkiraan baru belum diintegrasikan; deployment menunggu verifikasi layanan.
- Petunjuk dan bukti tampilan tersedia di `docs/DASHBOARD_STREAMLIT.md`.

---

## [0.7.1] — 2026-10-17

Hasil model Linear Regression (Ihsan).

### Ditambahkan
- `notebooks/01_linear_regression.ipynb`, salinan template dengan `NAMA_MODEL = "linear_regression"` dan `make_pipeline(StandardScaler(), LinearRegression())`; sel *JANGAN DIUBAH* tidak disentuh.
- Empat baris `linear_regression` di `hasil/evaluasi.csv` (jalur gabungan):

  | skenario | target | MAE | MAPE | R² | RMSLE | prediksi negatif |
  |---|---|---|---|---|---|---|
  | dengan_lag | asli | 100,60 | 192,72 | 0,9032 | – | 769 |
  | dengan_lag | log | 630,51 | 91,28 | −527,06 | 0,7422 | 0 |
  | tanpa_lag | asli | 244,04 | 384,42 | 0,3792 | – | 1.163 |
  | tanpa_lag | log | 235,73 | 97,15 | −0,9178 | 0,9062 | 0 |

### Catatan untuk tim
- Linear Regression belum mengalahkan `baseline_lag1` (MAE 67,54) pada skenario `dengan_lag`; pada `tanpa_lag` kedua target (MAE 244,04 dan 235,73) lebih baik daripada `baseline_rata_kelompok` (MAE 299,17).
- Prediksi negatif dilaporkan apa adanya, tidak dipotong; RMSLE kosong untuk target asli karena itu.
- Target log `dengan_lag` tidak stabil: `log1p(peminat)` dimodelkan linear terhadap `peminat_lag1` yang berskala asli, sehingga prodi dengan lag besar (lag-1 uji hingga 6.371, maksimum latih 4.570) mendapat prediksi eksponensial setelah `dari_log()` (maks 994.387; 54 prediksi > 3× maksimum target latih). Perbaikan, misalnya log pada fitur lag, mengubah fitur/algoritma sehingga **menunggu keputusan tim** dan belum diterapkan.
- Cara menjalankan: bangun panel dengan `python src/ambil_data_snpmb.py` (folder `data/olahan/` tidak di-commit), lalu *Restart & Run All* pada notebook.

---

## [Duha — penomoran XGBoost] — 2026-10-15

- Menggunakan `notebooks/04_xgboost.ipynb` sesuai permintaan Duha sebagai anggota keempat.
- Menyesuaikan rujukan nama notebook pada skrip, dokumentasi hasil, panduan Duha, standar penamaan, dan pembagian tugas.
- Memperbarui contoh nama pada markdown notebook salinan; kode fondasi, template bersama, dan sel kode terkunci tetap utuh.
- Validasi dijalankan ulang tanpa melatih ulang atau mengubah hasil evaluasi.

---

## [Duha — XGBoost] — 2026-10-11

- Menambahkan notebook XGBoost dengan empat eksperimen sesuai panduan, tanpa tuning pada data uji.
- Menambahkan empat baris evaluasi melalui fondasi; hasil baseline dipertahankan.
- Menambahkan cara menjalankan, dependensi XGBoost, pemeriksaan, dan catatan serah terima.
- Memperbarui status XGBoost Duha; pekerjaan anggota lain dan tahap lain tidak diubah.
- Model belum mengalahkan baseline lag-1. RMSLE target asli tidak tersedia karena prediksi negatif, sesuai fondasi.
- Tidak mengubah data mentah, fondasi, atau template bersama.

---

## [0.7.0] — 2026-09-25

Panduan kerja terpisah untuk setiap anggota kelompok.

### Ditambahkan
- `docs/PANDUAN_ANGGOTA.md` sebagai indeks, urutan baca wajib, aturan penggunaan, dan format laporan progres.
- `docs/panduan/mikail.md`: fondasi, baseline, perbandingan model, dan integrasi.
- `docs/panduan/ihsan.md`: BAB I–II, verifikasi pustaka, Linear Regression, dan BAB V.
- `docs/panduan/shiddiq.md`: revisi PPT, Random Forest, feature importance, rentang prediksi, dan BAB IV.
- `docs/panduan/duha.md`: eksplorasi Streamlit, XGBoost, dan BAB III.

### Diubah
- README, panduan Claude, standar pengerjaan, dan pembagian tugas kini menautkan indeks tutorial anggota.

---

## [0.6.1] — 2026-09-25

Penyelarasan pembagian tugas dan tata kelola dokumentasi kelompok.

### Ditambahkan
- `docs/PEMBAGIAN_TUGAS.md` sebagai sumber kebenaran untuk penanggung jawab, status, keluaran wajib, dependensi, tenggat, bukti, dan aturan serah terima.
- Peta sumber dokumentasi dan catatan minimum yang harus menyertai setiap penyerahan pekerjaan.

### Diubah
- `README.md` kini menautkan pembagian tugas dan menjelaskan kewajiban memperbarui dokumentasi.
- `CLAUDE.md` kini mewajibkan pemeriksaan pembagian tugas, membatasi pengerjaan pada bagian yang diminta, dan merutekan setiap jenis perubahan ke dokumen yang sesuai.
- `STANDAR_PENGERJAAN.md` kini mensyaratkan artefak yang dapat diverifikasi, pelacakan berkas di luar repositori, serta pembaruan status dan bukti pekerjaan.

---

## [0.6.0] — 2026-09-25

Fondasi pemodelan bersama dan baseline.

### Ditambahkan
- `src/fondasi.py`: pemuatan fitur bersama, pembagian temporal 2021–2024/2025, validasi kebocoran, `lipatan_waktu()`, transformasi target log, dan evaluasi MAE/MAPE/R²/RMSLE.
- `notebooks/00_baseline.ipynb` dan `notebooks/template_model.ipynb`.
- `hasil/evaluasi.csv` berisi hasil baseline rata-rata kelompok bidang dan baseline lag-1.
- Informasi bahwa proyek merupakan Tugas Besar mata kuliah Machine Learning dengan anggota Mikail, Shiddiq, Duha, dan Ihsan.

### Diubah
- T-01–T-05 diputuskan menjadi K-13–K-17; K-18 menambahkan validasi silang berbasis waktu.
- Setiap model wajib diuji pada target asli dan log; RMSLE ditambahkan sebagai metrik pelengkap.
- Kamus data dan standar pengerjaan diselaraskan dengan fondasi yang sudah tersedia.

### Diperbaiki
- Mode `--tinjau-psdku` kini memeriksa seluruh katalog non-fakultas, termasuk prodi baru, sehingga melaporkan 182 prodi sesuai K-16 (170 bertarget dan 12 prodi baru).

---

## [0.5.0] — 2026-09-21

Reorganisasi proyek dan finalisasi fitur `kelompok_bidang`.

### Ditambahkan
- Kolom `kelompok_bidang` dan `is_fakultas` di `snpmb_panel.csv` (panel kini 24 kolom, jumlah baris tetap 43.449).
- Pemetaan kelompok bidang diadaptasi dari **ISCED-F 2013** (UNESCO); padanan dan penyesuaiannya dicatat di [KEPUTUSAN_METODOLOGI.md](KEPUTUSAN_METODOLOGI.md#k-08).
- Kelompok `pariwisata` (63 prodi) dan `olahraga` (25 prodi), pecahan dari kelompok `lainnya` yang dihapus.
- `PETA_KHUSUS` untuk tiga nama ambigu yang diputuskan manual.
- Folder `docs/` beserta `STANDAR_PENGERJAAN.md`, `KAMUS_DATA.md`, `KEPUTUSAN_METODOLOGI.md`, dan berkas ini; `README.md`, `requirements.txt`, `CLAUDE.md`.

### Diubah
- **Struktur folder** (lihat README). Jalur berkas yang berpindah:

  | Lama | Baru |
  |---|---|
  | `ambil_data_snpmb.py`, `fitur_kelompok_bidang.py` | `src/` |
  | `analisa_*.py`, `grafik_*.py` | `analisis/` |
  | `data/snpmb_mentah.json` | `data/mentah/mentah_snbp.json` *(diganti nama)* |
  | `data/mentah_snbt.json` | `data/mentah/mentah_snbt.json` |
  | `data/snpmb_panel.csv`, `data/peminat_provinsi_snbt.csv` | `data/olahan/` |
  | `data/unand_*.csv` | `data/contoh_unand/` |
  | `grafik/` | `hasil/grafik/` |

- `ambil_data_snpmb.py` memanggil pemetaan kelompok bidang secara otomatis, sehingga panel yang dibangun ulang tidak kehilangan kolom tersebut.
- Nama kelompok `sosial-humaniora` → `sosial_humaniora`.
- Pencocokan kata kunci hanya di **awal kata**.

### Diperbaiki
- 31 prodi salah masuk `kesehatan` karena `PERAWAT` cocok di *PERAWATAN* (mesin) dan `PROFESI` cocok di *PROFESIONAL*.
- 16 prodi (11 nama) salah kelompok karena kata kunci cocok di tengah kata: `IKAN` di *PERBAIKAN*/*KELISTRIKAN*, `LAHAN` di *PENGOLAHAN*, `TARI` di *SEKRETARI*. Dua belas masuk pertanian dan empat masuk seni; semuanya kini di kelompok yang benar.
- `belum_terpetakan` turun dari 170 prodi (3,3%) menjadi 0.

### Dihapus
- Aturan singkatan `TI → TEKNIK INDUSTRI` (tidak terpakai; "TI" lebih sering berarti Teknologi Informasi).

---

## [0.4.0] — 2026-09-07

### Ditambahkan
- `analisis/analisa_rumpun_unand.py`: uji klaim pola rumpun pada seluruh 48 prodi Unand berriwayat penuh.
- `analisis/grafik_banding_jalur.py`: grafik SNBP vs SNBT berdampingan dengan skala sumbu Y dikunci sama.

### Diubah
- Grafik tren: subjudul diganti deskriptif ("Lima program studi dengan perubahan paling kontras"), label ujung garis dipisah dengan garis penunjuk, catatan pembanding lintas-PTN ditambahkan.

---

## [0.3.0] — 2026-09-07

Penambahan jalur SNBT.

### Ditambahkan
- Pengambilan data SNBT (`proxy-*-sb.php`), 145 PTN, 0 gagal.
- Kolom `jalur`, `jumlah_prodi_ptn`, `total_peminat_ptn`, `proporsi_peminat_lokal`, `jumlah_provinsi_asal`.
- `data/olahan/peminat_provinsi_snbt.csv` (261.558 baris).
- Alias provinsi: `Jakarta Raya` → `DKI Jakarta`, `Yogyakarta` → `DI Yogyakarta`.
- Pemakaian ulang file mentah; argumen `--paksa-unduh`.

### Diubah
- **Kolom `daya_tampung_snbp` → `daya_tampung_kini`**, berlaku untuk kedua jalur.
- Fitur lag dihitung per `(id_prodi, jalur, tahun)`.
- Panel menjadi 43.449 baris (SNBP 21.668 + SNBT 21.781).

---

## [0.2.0] — 2026-09-07

### Ditambahkan
- Analisis tren peminat Unand dan grafik lima prodi (PNG 300 dpi).

---

## [0.1.0] — 2026-09-07

### Ditambahkan
- `ambil_data_snpmb.py`: pengambilan data SNBP dari API SNPMB, 146 PTN, 0 gagal.
- Panel format panjang, 21.668 baris; fitur lag berbasis nilai tahun.
- Penyimpanan respons mentah sebelum pengolahan.
