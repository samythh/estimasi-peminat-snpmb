# CLAUDE.md

Panduan untuk Claude Code. Detail lengkap ada di `docs/`; berkas ini memuat hal yang wajib diketahui sebelum menyentuh kode atau data.

## Penelitian

**Judul (disetujui dosen):** *Estimasi Jumlah Peminat Program Studi Menggunakan Regresi pada Data SNPMB sebagai Dasar Pembentukan Angka Pembanding Antar Perguruan Tinggi*

- **Tugas:** regresi. Target `peminat` = jumlah pendaftar per prodi × jalur × tahun.
- **Cakupan:** seluruh PTN peserta SNPMB. Universitas Andalas hanya contoh ilustrasi, **bukan** studi kasus.
- **Model:** Linear Regression, Random Forest, XGBoost, masing-masing dilatih satu anggota tim di atas fondasi bersama. Claude membangun fondasi dan baseline, bukan ketiga model itu.

## Dokumen rujukan

| Berkas | Baca ketika |
|---|---|
| `docs/STANDAR_PENGERJAAN.md` | Sebelum mengubah apa pun |
| `docs/PEMBAGIAN_TUGAS.md` | Sebelum mengambil tugas; cek pemilik, status, dependensi, dan keluaran wajib |
| `docs/PANDUAN_ANGGOTA.md` | Sebelum mengerjakan tugas anggota; ikuti panduan pribadi dan daftar pemeriksaannya |
| `docs/KAMUS_DATA.md` | Memilih fitur; kolom *Status fitur* menentukan yang boleh dan dilarang |
| `docs/KEPUTUSAN_METODOLOGI.md` | Sebelum mengubah keputusan metodologis K-01–K-30 |
| `docs/CHANGELOG.md` | Setiap perubahan penting pada data, kode, model, hasil, dokumen, presentasi, tugas, atau jalur **wajib** dicatat di sini |

## Aturan dokumentasi dan batas tugas

1. `docs/PEMBAGIAN_TUGAS.md` adalah sumber kebenaran untuk pemilik tugas, status, dependensi, dan keluaran wajib. Jangan mengerjakan bagian anggota lain tanpa permintaan eksplisit pengguna.
2. Setiap perubahan material harus memperbarui dokumentasi terkait pada giliran yang sama: metodologi → `KEPUTUSAN_METODOLOGI.md`, data/fitur → `KAMUS_DATA.md`, aturan kerja → `STANDAR_PENGERJAAN.md`, tugas/status → `PEMBAGIAN_TUGAS.md`, dan seluruh perubahan penting → `CHANGELOG.md`.
3. Jangan menandai tugas **Selesai** tanpa artefak yang dapat diperiksa dan bukti pemeriksaan. Untuk berkas di luar repo, catat tautan atau lokasi finalnya.
4. Saat menyerahkan pekerjaan, dokumentasikan nama berkas, cara menjalankan, asumsi, hasil pemeriksaan, keterbatasan, dan pekerjaan lanjutan yang masih menunggu.
5. Jika dokumentasi saling bertentangan, jangan memilih diam-diam. Selaraskan keputusan dan catat perubahannya sebelum melanjutkan bagian yang terdampak.

## Struktur

```
src/             ambil_data_snpmb.py, fitur_kelompok_bidang.py, fitur_prodi_sejenis.py, fondasi.py
analisis/        analisis & grafik contoh Unand
notebooks/       00_baseline.ipynb, template_model.ipynb, 01_linear_regression, 02_random_forest, 03_xgboost
scripts/         bandingkan_model.py, contoh_prediksi.py, siapkan_dasbor.py, jalankan_xgboost.py, validasi_xgboost.py
api/             main.py (FastAPI), layanan.py (data & model final), analitik.py (tren, peringatan, pesaing, promosi)
web/             situs React + Vite "Atlas Peminat PTN" (src/, build ke web/dist)
dashboard/       streamlit_app.py: versi lama, digantikan web/ (lihat docs/SITUS_WEB.md)
data/mentah/     mentah_snbp.json, mentah_snbt.json   — JANGAN DIUBAH
data/olahan/     snpmb_panel.csv (43.449 baris, 24 kolom), peminat_provinsi_snbt.csv
data/contoh_unand/
hasil/           evaluasi.csv, perbandingan_model.csv, dasbor/ (data jadi dasbor), dan grafik/
```

Jalur di kode selalu relatif terhadap akar proyek: `AKAR = Path(__file__).resolve().parents[1]`.

## Menjalankan

```bash
python src/ambil_data_snpmb.py                       # bangun panel dari mentah (tanpa jaringan)
python src/ambil_data_snpmb.py --paksa-unduh semua   # unduh ulang ±10 menit
python src/fitur_kelompok_bidang.py                  # mode tinjau pemetaan bidang
python src/fitur_prodi_sejenis.py --uji              # uji fitur prodi sejenis
python scripts/bandingkan_model.py                   # validasi & pemilihan model (±10 menit)
python scripts/siapkan_dasbor.py                     # data dasbor: angka pembanding & prodi baru 2026 (±10 menit)
python scripts/jalankan_situs.py                     # situs Atlas Peminat PTN di http://127.0.0.1:8000 (atau klik jalankan_situs.bat)
python analisis/analisa_tren_unand.py SNBT
```

`ambil_data_snpmb.py` memanggil `fitur_kelompok_bidang.bangun()`, jadi `kelompok_bidang` dan `is_fakultas` selalu ikut terbangun.

## Lingkungan

Windows 11, Python 3.13. Dependensi proyek tercantum di `requirements.txt`, termasuk `scikit-learn`, `xgboost`, dan `notebook`. Konsol memerlukan `sys.stdout.reconfigure(encoding="utf-8")`; CSV ditulis `utf-8-sig`.

## Aturan yang tidak boleh dilanggar

1. **Tanpa kebocoran data:** `terima`, keketatan tahun berjalan, `total_peminat_ptn` tahun berjalan, `proporsi_peminat_lokal`, `jumlah_provinsi_asal`, dan `terima_lag1` tidak boleh jadi fitur.
2. **Peminat SNBP dan SNBT tidak pernah dijumlahkan.** Agregat dan lag dihitung per `(id_prodi, jalur)`.
3. **Lag lewat self-merge pada nilai tahun**, bukan `shift()`. Tahun yang tidak ada → NaN.
4. **Tanpa imputasi, isian nol, rata-rata, atau data sintetis.**
5. **Data mentah disimpan sebelum diolah dan tidak diubah.**
6. **Pembagian temporal:** latih 2021–2024, uji 2025.
7. **`random_state=42`.**
8. **Tahap yang mengubah data tetap harus lewat mode tinjau dan menunggu konfirmasi pengguna** bila diminta demikian.
9. **Jangan klaim melebihi data.** `kelompok_bidang` adalah pengelompokan buatan tim, diadaptasi dari ISCED-F 2013. Sebut "pengelompokan berbasis aturan", bukan "klasifikasi".

## Jebakan yang sudah diketahui

- `daya_tampung_kini` berisi nilai **2026** di semua baris 2021–2025; fitur historis memakai `daya_tampung` sesuai K-13.
- `is_new` selalu 0 pada baris bertarget; tidak berguna sebagai fitur.
- `terima` kosong 100% di SNBT.
- API mengembalikan `200 OK` berisi `[]` untuk `id_ptn` yang salah; kegagalannya senyap.
- 21 entri fakultas ITB (`is_fakultas = 1`) dikeluarkan dari pemodelan.
- Peminat vokasi SNBT melonjak mulai 2024 (penyebab belum diketahui). Skenario berbasis t−1 memakai penanda lintas rezim (tahun = 2024), bukan tahun ≥ 2024 (K-19).
- Hasil `evaluasi.csv` hanya setara dalam `versi_fondasi` yang sama (K-22).
- Fondasi versi 3: fitur bidang adalah `rumpun_bidang` (36 rumpun, dihitung saat dimuat, tidak ada di panel CSV), bukan `kelompok_bidang` (K-30). Model terpilih dibaca dari `hasil/perbandingan_model.csv`; jalankan `bandingkan_model.py` sebelum `siapkan_dasbor.py`.
- Skenario prodi baru (`tanpa_lag`, `tanpa_riwayat_sendiri`) dinilai dengan lipatan kelompok prodi lewat `latih_dan_prediksi()`; pembagian waktu saja membuat skornya 20–29% terlalu optimistis (K-24).
- Pencocokan kata kunci harus di **awal kata**; substring polos terbukti salah (`IKAN` di *PENDIDIKAN*/*PERBAIKAN*).
