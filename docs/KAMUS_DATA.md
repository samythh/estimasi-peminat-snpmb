# Kamus Data

## Sumber

API publik SNPMB, format JSON, tanpa login. Diakses September 2026.

| | SNBP | SNBT |
|---|---|---|
| Daftar PTN | `https://snpmb.id/proxy-ptn-sn.php` | `https://snpmb.id/proxy-ptn-sb.php` |
| Prodi per PTN | `https://snpmb.id/proxy-prodi-sn.php?ptn={id_ptn}` | `https://snpmb.id/proxy-prodi-sb.php?ptn={id_ptn}` |
| Referer | `https://snpmb.id/snbp/daya-tampung-snbp` | `https://snpmb.id/utbk-snbt/daya-tampung-snbt` |
| Jumlah PTN | 146 | 145 (tanpa Universitas Terbuka) |

**Perhatian:** `{id_ptn}` yang salah atau tidak diganti tetap mengembalikan `200 OK` berisi `[]`. Kegagalannya senyap, jadi periksa panjang respons.

---

## `data/olahan/snpmb_panel.csv`

Satu baris = **satu prodi × satu tahun × satu jalur**. 43.449 baris, 24 kolom.

Prodi tanpa riwayat (`is_new == 1`) mendapat satu baris dengan `tahun` dan metrik historis kosong. Baris ini tidak punya target, sehingga otomatis tidak ikut pemodelan.

### Status fitur

| Status | Arti |
|---|---|
| **Target** | Yang diprediksi |
| **Fitur** | Boleh dipakai sebagai prediktor |
| **Dilarang** | Kebocoran data atau tidak setara antar jalur. Tidak boleh jadi fitur |
| **Identitas** | Pengenal baris. Bukan fitur |
| **Penyaring** | Dipakai untuk memilih baris, bukan fitur |
| **Tinjau** | Keputusannya belum final (lihat [KEPUTUSAN_METODOLOGI.md](KEPUTUSAN_METODOLOGI.md#hal-yang-masih-terbuka)) |

### Kolom

| Kolom | Tipe | Arti | Status |
|---|---|---|---|
| `id_ptn` | int | Kode PTN dari API | Identitas |
| `ptn_nama` | teks | Nama PTN | Identitas |
| `jalur` | teks | `SNBP` atau `SNBT` | Fitur |
| `id_prodi` | int | Kode prodi dari API; sama di kedua jalur | Identitas |
| `kode_prodi` | int | Kode prodi 8 digit | Identitas |
| `prodi` | teks | Nama prodi seperti tertulis di sumber | Identitas |
| `jenjang` | teks | S1, D3, D4, dst. | Fitur |
| `portofolio` | teks | Jenis portofolio yang disyaratkan (`Tidak Ada` bila tidak ada) | Fitur |
| `kelompok_bidang` | teks | Pengelompokan bidang buatan tim, diadaptasi dari ISCED-F 2013. 10 nilai: kesehatan, teknik, sains, pertanian, ekonomi, sosial_humaniora, pendidikan, seni, pariwisata, olahraga | Induk `rumpun_bidang` dan pelaporan. Fitur hanya sampai fondasi versi 2 |
| `rumpun_bidang` | teks | Rincian `kelompok_bidang` menjadi 36 rumpun, diadaptasi dari bidang sempit ISCED-F 2013 (K-30). Tidak disimpan di panel CSV; dihitung `fondasi._panel_pemodelan()` dari `prodi_normal` dan `kelompok_bidang` | Fitur (fondasi versi 3) |
| `is_fakultas` | 0/1 | 1 bila entri adalah fakultas/sekolah ITB, bukan prodi (21 entri) | Penyaring: dikeluarkan dari pemodelan |
| `is_new` | 0/1 | 1 bila prodi baru tanpa riwayat | Penyaring; tidak menjadi fitur karena selalu 0 pada baris bertarget |
| `daya_tampung_kini` | int | Daya tampung **tahun pendaftaran berjalan (2026)**. Sama untuk semua tahun dalam satu prodi-jalur | **Dilarang** untuk baris historis: berisi nilai masa depan. Dipakai sebagai `daya_tampung` hanya untuk estimasi tahun 2026 (K-28) |
| `tahun` | int | Tahun seleksi (2021–2025) | Identitas, dan dasar pembagian latih/uji |
| `daya_tampung` | int | Daya tampung **tahun baris itu**, diasumsikan diumumkan sebelum pendaftaran | Fitur |
| `peminat` | int | Jumlah pendaftar prodi pada jalur dan tahun itu | **Target** |
| `terima` | int | Jumlah diterima. **Kosong 100% di SNBT** | **Dilarang**: baru diketahui setelah seleksi |
| `peminat_lag1` | int | `peminat` tahun−1, prodi & jalur yang sama | Fitur |
| `peminat_lag2` | int | `peminat` tahun−2 | Fitur opsional; tidak dipakai secara bawaan karena banyak kosong |
| `daya_tampung_lag1` | int | `daya_tampung` tahun−1 | Fitur |
| `terima_lag1` | int | `terima` tahun−1 | **Dilarang**: kosong 100% di SNBT sehingga tidak setara antar jalur |
| `jumlah_prodi_ptn` | int | Jumlah prodi PTN itu pada jalur & tahun yang sama | Fitur |
| `total_peminat_ptn` | int | Jumlah peminat seluruh prodi PTN pada jalur & tahun yang sama | **Dilarang**: memuat target baris itu sendiri. Versi lag boleh dibuat |
| `proporsi_peminat_lokal` | float | Porsi peminat dari provinsi kedudukan PTN. Hanya SNBT | **Dilarang**: hasil pendaftaran tahun berjalan, dan tidak ada di SNBP |
| `jumlah_provinsi_asal` | int | Jumlah provinsi asal peminat. Hanya SNBT | **Dilarang**: alasan sama |

### Fitur turunan di `fondasi.py`

Fitur berikut tidak ditulis kembali ke panel. Semuanya dibentuk saat `muat_data()` dipanggil:

| Fitur | Sumber dan arti |
|---|---|
| `is_ptnbh`, `is_akademik`, `is_vokasi`, `is_ptkin` | Atribut PTN dari daftar PTN mentah |
| `provinsi` | Provinsi kedudukan PTN dari daftar PTN mentah |
| `is_pendidikan` | 1 untuk 12 PTN kependidikan (eks-IKIP), diturunkan dari nama PTN |
| `is_psdku` | 1 bila nama prodi memuat `PSDKU`, `KAMPUS`, `K. KAB`/`K, KAB`/`KAMP`, salah ketik `PDSKU`, atau `FIKKIA BANYUWANGI` |
| `is_rezim_vokasi_snbt` | 1 untuk baris SNBT jenjang D3/D4 tahun ≥ 2024. Fitur skenario `tanpa_lag` (K-19) |
| `is_lintas_rezim_vokasi_snbt` | 1 untuk baris SNBT jenjang D3/D4 tahun 2024, yang pembanding t−1-nya berasal dari sebelum lonjakan. Fitur skenario `dengan_lag` dan `tanpa_riwayat_sendiri` (K-19) |
| `prodi_normal` | Nama prodi yang diseragamkan oleh `src/fitur_prodi_sejenis.py`. **Identitas**, bukan fitur; dipakai sebagai kunci prodi sejenis bersama `jenjang` dan `jalur` (K-20) |
| `rata_peminat_prodi_sejenis_lag1` | Rata-rata peminat prodi sejenis di PTN lain pada t−1. Kosong bila tidak ada pembanding. Fitur `dengan_lag` dan `tanpa_riwayat_sendiri` |
| `jumlah_ptn_punya_prodi_sejenis_lag1` | Jumlah PTN lain yang punya prodi sejenis pada t−1; juga menunjukkan kekuatan dasar estimasi. Fitur `dengan_lag` dan `tanpa_riwayat_sendiri` |
| `rasio_peminat_vs_sejenis_lag1` | `peminat_lag1` / `rata_peminat_prodi_sejenis_lag1`. Fitur `dengan_lag` saja |

Pola `is_psdku` mencakup 188 prodi non-fakultas dalam katalog: 176 memiliki target historis dan 12 merupakan prodi baru tanpa target.

### Fitur per skenario

| Skenario | Fitur di atas fitur struktural | Baris yang dipakai |
|---|---|---|
| `dengan_lag` | `is_lintas_rezim_vokasi_snbt`, `peminat_lag1`, `daya_tampung_lag1`, ketiga fitur prodi sejenis | Lag-1 dan ketiga fitur prodi sejenis terisi (2022–2025) |
| `tanpa_lag` | `is_rezim_vokasi_snbt` | Semua baris bertarget (2021–2025) |
| `tanpa_riwayat_sendiri` | `is_lintas_rezim_vokasi_snbt`, rata-rata dan jumlah PTN prodi sejenis | Fitur prodi sejenis terisi (2022–2025) |

Fitur struktural: `daya_tampung`, `jumlah_prodi_ptn`, enam fitur biner PTN/prodi di atas, serta one-hot `jenjang`, `portofolio`, `rumpun_bidang` (versi 3; versi 2 memakai `kelompok_bidang`), `provinsi`, dan `jalur`. Pada data SNBP saja, kedua penanda SNBT tidak dipakai karena selalu 0.

---

## `hasil/`

| Berkas | Isi |
|---|---|
| `evaluasi.csv` | Satu baris per model × skenario × jalur × target. Kolom `versi_fondasi` membedakan versi fondasi; baris tanpa versi berasal dari versi 1 dan tidak setara dengan versi 2 (K-22) |
| `analisis_penanda_rezim.csv` | Pengaruh penanda vokasi SNBT pada baseline, data uji SNBT 2025 (K-19) |
| `validasi_perbandingan_model.csv` | MAE, R², RMSLE, dan jumlah prediksi negatif setiap model × target dan baseline pada lipatan validasi `lipatan_waktu()` (K-26) |
| `perbandingan_model.csv` | Konfigurasi terpilih per skenario, alasannya, dan skor uji 2025-nya (K-26) |
| `contoh_prediksi_2025.csv` | Contoh prediksi vs aktual 2025 per skenario: prodi Unand (ilustrasi) dan sampel acak nasional |
| `dasbor/angka_pembanding_2025.csv` | Setiap prodi 2025: peminat, estimasi wajar dari model tanpa riwayat sendiri, rentang wajar, kategori (di atas wajar / wajar / di bawah wajar), peringkat di antara prodi sejenis (K-27) |
| `dasbor/estimasi_prodi_baru_2026.csv` | 386 prodi baru di katalog 2026: perkiraan peminat dan rentangnya, ada tidaknya prodi sejenis, model yang dipakai (K-28) |
| `dasbor/rentang_wajar.csv` | Kuantil galat validasi pembentuk rentang wajar per model (K-27) |
| `dasbor/provinsi.geojson`, `dasbor/provinsi_titik.csv` | Batas dan titik tengah 34 provinsi untuk peta dasbor |
| `tuning_random_forest.csv`, `grafik/importance_random_forest_2021_2024.*`, `rentang_prediksi_random_forest_*.csv` | Penyetelan, feature importance, dan rentang prediksi Random Forest (Shiddiq, K-25) |
| `hasil_validasi_xgboost.json` | Hasil `scripts/validasi_xgboost.py` (Duha) |

---

## `data/olahan/peminat_provinsi_snbt.csv`

Satu baris = **prodi × tahun × provinsi asal pendaftar**, khusus SNBT. 261.558 baris.

| Kolom | Arti |
|---|---|
| `id_ptn`, `ptn_nama`, `id_prodi`, `prodi`, `jenjang` | Identitas |
| `tahun` | Tahun seleksi |
| `kode_prov`, `nama_prov` | Provinsi asal pendaftar. Skema kodenya berbeda dari kode provinsi di daftar PTN |
| `jml_peminat` | Jumlah pendaftar dari provinsi tersebut |

---

## `data/mentah/`

| Berkas | Isi |
|---|---|
| `mentah_snbp.json` | `{jalur, diambil_pada, sumber, id_ptn_unand, ptn: [...], prodi_per_ptn: {id_ptn: [...]}, ptn_gagal: [...]}` |
| `mentah_snbt.json` | Struktur sama, ditambah field `history_peminat_provinsi` pada setiap prodi |

Field penting di setiap prodi: `daya_tampung_snbp` / `daya_tampung_snbt` (bertipe **string**), `is_new`, dan `history_daya_tampung` (array berisi `tahun`, `daya_tampung`, `peminat`, `terima`). Panjang riwayatnya bervariasi: 0–5 tahun.
