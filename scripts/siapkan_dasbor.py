"""
Data jadi untuk situs Atlas Peminat PTN: angka pembanding 2025, estimasi prodi
baru 2026, dan peta provinsi. Model yang dipakai dibaca dari hasil/perbandingan_model.csv
(K-26), jadi jalankan scripts/bandingkan_model.py lebih dulu setelah fondasi berubah.

    python scripts/siapkan_dasbor.py                 # semua (±10 menit)
    python scripts/siapkan_dasbor.py --peta GEOJSON  # sekaligus perbarui peta dari berkas sumber

Keluaran (hasil/dasbor/):
    angka_pembanding_2025.csv   setiap prodi 2025: realisasi, estimasi wajar, rentang wajar, kategori
    estimasi_prodi_baru_2026.csv  prodi baru di katalog 2026: estimasi dan rentang
    rentang_wajar.csv           kuantil galat validasi yang membentuk rentang (K-27)
    provinsi.geojson, provinsi_titik.csv   batas dan titik tengah 34 provinsi

Keputusan: K-27 (angka pembanding dan rentang wajar), K-28 (estimasi prodi baru 2026).
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AKAR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AKAR / "src"))
sys.path.insert(0, str(AKAR / "scripts"))
import fondasi as f  # noqa: E402
from bandingkan_model import FILE_PERBANDINGAN, MODEL  # noqa: E402
from fitur_kelompok_bidang import petakan_rumpun  # noqa: E402

KELUAR = AKAR / "hasil" / "dasbor"
# Model terpilih untuk prodi tanpa riwayat sendiri (K-26). Angka pembanding
# sengaja TIDAK memakai riwayat prodi itu sendiri: pertanyaannya "berapa
# peminat yang wajar bagi prodi dengan karakteristik ini", bukan "berapa
# peminatnya tahun lalu".
def baca_pilihan():
    """Model terpilih (K-26) untuk dua skenario prodi baru, dari hasil bandingkan_model.py versi fondasi ini."""
    d = pd.read_csv(FILE_PERBANDINGAN)
    if "versi_fondasi" not in d or not (d["versi_fondasi"] == f.VERSI_FONDASI).all():
        raise RuntimeError(f"{FILE_PERBANDINGAN.name} bukan hasil fondasi versi {f.VERSI_FONDASI}. "
                           "Jalankan dulu: python scripts/bandingkan_model.py")
    d = d.set_index("skenario")
    pilihan = {}
    for sk in ("tanpa_riwayat_sendiri", "tanpa_lag"):     # urutan penting: yang punya pembanding sejenis dulu
        nama, target = d.loc[sk, "nama_model"], d.loc[sk, "target"]
        if nama not in MODEL:
            raise RuntimeError(f"Skenario {sk} memilih {nama}; angka pembanding membutuhkan model, bukan baseline.")
        pilihan[sk] = (nama, target)
    return pilihan


PILIHAN = baca_pilihan()
KUANTIL = (0.10, 0.90)   # rentang wajar 80%

# Nama provinsi di GeoJSON -> nama provinsi asal pendaftar (data SNPMB).
NAMA_PETA = {
    "DI. ACEH": "Aceh", "BANGKA BELITUNG": "Kepulauan Bangka Belitung",
    "DAERAH ISTIMEWA YOGYAKARTA": "DI Yogyakarta", "NUSATENGGARA BARAT": "Nusa Tenggara Barat",
}
# Nama provinsi PTN (daftar PTN) -> nama peta. Papua Selatan dimekarkan 2022;
# petanya masih 34 provinsi, jadi digambar di wilayah Papua (K-10).
NAMA_PTN = {"Jakarta Raya": "DKI Jakarta", "Yogyakarta": "DI Yogyakarta", "Papua Selatan": "Papua"}


def nama_peta(n):
    return NAMA_PETA.get(n, n.title().replace("Dki", "DKI"))


# --------------------------------------------------------------------------
def kuantil_validasi(skenario, nama, target):
    """Kuantil galat log1p (aktual - prediksi) pada lipatan validasi lipatan_waktu()."""
    X, _, y, _ = f.muat_data(skenario, verbose=False)
    galat = []
    for latih, val in f.lipatan_waktu(X):
        m = MODEL[nama](target)
        m.fit(X.iloc[latih], f.ke_log(y.iloc[latih]))
        galat.append(f.ke_log(y.iloc[val]).values - m.predict(X.iloc[val]))
    g = np.concatenate(galat)
    return np.quantile(g, KUANTIL[0]), np.quantile(g, KUANTIL[1]), len(g)


def rentang(prediksi_log, q):
    return f.dari_log(prediksi_log + q[0]), f.dari_log(prediksi_log + q[1])


def angka_pembanding(q):
    """Estimasi wajar 2025 untuk setiap prodi, dari model yang tidak melihat prodi itu (K-24)."""
    bagian = []
    for skenario, (nama, target) in PILIHAN.items():
        X_tr, X_te, y_tr, y_te = f.muat_data(skenario, verbose=False)
        p_log = f.latih_dan_prediksi(lambda: MODEL[nama](target), X_tr, f.ke_log(y_tr), X_te, skenario)
        bawah, atas = rentang(p_log, q[skenario])
        d = X_te.index.to_frame(index=False)
        d["estimasi"], d["batas_bawah"], d["batas_atas"] = f.dari_log(p_log), bawah, atas
        d["model"], d["dasar"] = f"{nama} ({target})", skenario
        bagian.append(d)
    # Prodi yang punya pembanding sejenis memakai model tanpa_riwayat_sendiri.
    est = pd.concat(bagian).drop_duplicates(["id_prodi", "jalur", "tahun"], keep="first")

    panel = f._panel_pemodelan()
    panel = panel[panel["tahun"] == f.TAHUN_UJI]
    kunci = ["prodi_normal", "jenjang", "jalur"]
    panel["peringkat_sejenis"] = panel.groupby(kunci)["peminat"].rank(ascending=False, method="min")
    panel["n_sejenis_2025"] = panel.groupby(kunci)["peminat"].transform("size")
    d = panel.merge(est, on=["id_prodi", "jalur", "tahun"], how="inner", validate="one_to_one")
    assert len(d) == len(panel), "Ada prodi 2025 tanpa estimasi"
    d["selisih_persen"] = (d["peminat"] / d["estimasi"] - 1) * 100
    d["kategori"] = np.select([d["peminat"] > d["batas_atas"], d["peminat"] < d["batas_bawah"]],
                              ["Di atas wajar", "Di bawah wajar"], "Wajar")
    d["provinsi_peta"] = d["provinsi"].map(lambda p: NAMA_PTN.get(p, p))
    kolom = ["id_ptn", "ptn_nama", "provinsi_peta", "id_prodi", "prodi", "prodi_normal", "jenjang",
             "kelompok_bidang", "rumpun_bidang", "jalur", "daya_tampung", "peminat", "estimasi", "batas_bawah",
             "batas_atas", "selisih_persen", "kategori", "rata_peminat_prodi_sejenis_lag1",
             "jumlah_ptn_punya_prodi_sejenis_lag1", "peringkat_sejenis", "n_sejenis_2025",
             "model", "dasar"]
    return d[kolom].rename(columns={"provinsi_peta": "provinsi", "peminat": "peminat_2025",
                                    "daya_tampung": "daya_tampung_2025",
                                    "rata_peminat_prodi_sejenis_lag1": "rata_sejenis_2024",
                                    "jumlah_ptn_punya_prodi_sejenis_lag1": "jumlah_ptn_sejenis_2024"})


# --------------------------------------------------------------------------
def baris_prodi_baru():
    """Prodi baru di katalog 2026 sebagai baris tahun 2026 dengan kolom panel pemodelan."""
    mentah = pd.read_csv(f.FILE_PANEL)
    katalog = mentah[mentah["is_fakultas"] == 0]
    baru = katalog[katalog["is_new"] == 1].copy()
    baru["tahun"] = 2026
    baru["daya_tampung"] = pd.to_numeric(baru["daya_tampung_kini"], errors="raise")
    # Jumlah prodi PTN pada jalur itu di katalog 2026 (prodi lama + baru).
    n = katalog.drop_duplicates(["id_prodi", "jalur"]).groupby(["id_ptn", "jalur"]).size()
    baru["jumlah_prodi_ptn"] = baru.set_index(["id_ptn", "jalur"]).index.map(n).values
    baru = baru.merge(f._atribut_ptn(), on="id_ptn", how="left", validate="many_to_one")
    baru["is_psdku"] = baru["prodi"].str.upper().str.contains(f.POLA_PSDKU).astype(int)
    vokasi_snbt = (baru["jalur"] == "SNBT") & baru["jenjang"].isin(f.JENJANG_VOKASI)
    baru["is_rezim_vokasi_snbt"] = vokasi_snbt.astype(int)          # 2026 >= 2024
    baru["is_lintas_rezim_vokasi_snbt"] = 0                          # t-1 = 2025, sudah rezim baru
    baru["peminat"] = np.nan
    baru["peminat_lag1"] = np.nan
    return baru


def matriks(df, skenario, kolom_latih):
    """Matriks fitur dengan kolom persis sama dengan data latih skenario itu."""
    tambahan = [k for k in f.FITUR_SKENARIO[skenario]]
    kat = f.FITUR_KATEGORIK
    dummies = pd.get_dummies(df[kat], prefix=kat, dtype=int)
    dummies.columns = [f._nama_kolom_aman(c) for c in dummies.columns]
    X = pd.concat([df[f.FITUR_NUMERIK + f.FITUR_BINER + tambahan].astype(float),
                   dummies.astype(float)], axis=1)
    asing = [c for c in X.columns if c not in kolom_latih]
    assert not asing, f"Kategori yang tidak pernah ada di data latih: {asing}"
    # Kategori one-hot yang tidak dimiliki baris ini memang bernilai 0 (bukan isian).
    return X.reindex(columns=kolom_latih, fill_value=0.0)


def estimasi_prodi_baru(q):
    panel = f._panel_pemodelan()
    baru = baris_prodi_baru()
    kolom_inti = ["id_prodi", "id_ptn", "prodi", "jenjang", "jalur", "tahun", "peminat", "peminat_lag1"]
    gabung = f.tambah_fitur_sejenis(pd.concat([panel[kolom_inti], baru[kolom_inti]], ignore_index=True))
    sejenis = gabung[gabung["tahun"] == 2026].drop(columns=["peminat", "peminat_lag1"])
    baru = baru.merge(sejenis, on=["id_prodi", "id_ptn", "prodi", "jenjang", "jalur", "tahun"],
                      how="left", validate="one_to_one")
    baru["rumpun_bidang"] = [petakan_rumpun(n, k) for n, k in zip(baru["prodi_normal"], baru["kelompok_bidang"])]

    hasil = []
    for skenario, (nama, target) in PILIHAN.items():
        X_tr, X_te, y_tr, y_te = f.muat_data(skenario, verbose=False)
        X_semua, y_semua = pd.concat([X_tr, X_te]), pd.concat([y_tr, y_te])  # model final 2021-2025
        bisa = baru[baru[f.FITUR_SKENARIO[skenario]].notna().all(axis=1)]
        bisa = bisa[~bisa["id_prodi"].astype(str).add(bisa["jalur"]).isin(
            [h for d in hasil for h in d["id_prodi"].astype(str) + d["jalur"]])]
        if bisa.empty:
            continue
        m = MODEL[nama](target).fit(X_semua, f.ke_log(y_semua))
        p_log = m.predict(matriks(bisa, skenario, list(X_semua.columns)))
        bawah, atas = rentang(p_log, q[skenario])
        d = bisa.copy()
        d["estimasi"], d["batas_bawah"], d["batas_atas"] = f.dari_log(p_log), bawah, atas
        d["model"], d["dasar"] = f"{nama} ({target})", skenario
        hasil.append(d)
    d = pd.concat(hasil, ignore_index=True)
    assert len(d) == len(baru), f"{len(baru) - len(d)} prodi baru tanpa estimasi"
    d["provinsi"] = d["provinsi"].map(lambda p: NAMA_PTN.get(p, p))
    d["ada_sejenis"] = d["rata_peminat_prodi_sejenis_lag1"].notna()
    return d[["id_ptn", "ptn_nama", "provinsi", "id_prodi", "prodi", "prodi_normal", "jenjang",
              "kelompok_bidang", "rumpun_bidang", "jalur", "daya_tampung", "estimasi", "batas_bawah", "batas_atas",
              "ada_sejenis", "rata_peminat_prodi_sejenis_lag1", "jumlah_ptn_punya_prodi_sejenis_lag1",
              "model", "dasar"]].rename(columns={
        "daya_tampung": "daya_tampung_2026", "rata_peminat_prodi_sejenis_lag1": "rata_sejenis_2025",
        "jumlah_ptn_punya_prodi_sejenis_lag1": "jumlah_ptn_sejenis_2025"})


# --------------------------------------------------------------------------
def _bulatkan(koordinat, n=3):
    if isinstance(koordinat[0], (int, float)):
        return [round(koordinat[0], n), round(koordinat[1], n)]
    return [_bulatkan(k, n) for k in koordinat]


def _titik_tengah(geom):
    """Titik tengah luas dari poligon terbesar (cukup untuk menaruh label/garis)."""
    poligon = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    terbaik, luas_maks = None, -1
    for pol in poligon:
        x, y = np.array(pol[0]).T
        a = 0.5 * np.sum(x[:-1] * y[1:] - x[1:] * y[:-1])
        if abs(a) > luas_maks:
            cx = np.sum((x[:-1] + x[1:]) * (x[:-1] * y[1:] - x[1:] * y[:-1])) / (6 * a)
            cy = np.sum((y[:-1] + y[1:]) * (x[:-1] * y[1:] - x[1:] * y[:-1])) / (6 * a)
            terbaik, luas_maks = (cx, cy), abs(a)
    return terbaik


def siapkan_peta(sumber):
    g = json.loads(Path(sumber).read_text(encoding="utf-8"))
    titik, fitur = [], []
    for ft in g["features"]:
        nama = nama_peta(ft["properties"]["Propinsi"])
        geom = {"type": ft["geometry"]["type"], "coordinates": _bulatkan(ft["geometry"]["coordinates"])}
        fitur.append({"type": "Feature", "properties": {"provinsi": nama}, "geometry": geom})
        lon, lat = _titik_tengah(ft["geometry"])
        titik.append({"provinsi": nama, "lon": round(lon, 3), "lat": round(lat, 3)})
    (KELUAR / "provinsi.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": fitur},
                                                         separators=(",", ":")), encoding="utf-8")
    pd.DataFrame(titik).to_csv(KELUAR / "provinsi_titik.csv", index=False, encoding="utf-8-sig")
    return {t["provinsi"] for t in titik}


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass
    KELUAR.mkdir(parents=True, exist_ok=True)
    if "--peta" in sys.argv:
        nama = siapkan_peta(sys.argv[sys.argv.index("--peta") + 1])
        asal = set(pd.read_csv(AKAR / "data" / "olahan" / "peminat_provinsi_snbt.csv",
                               usecols=["nama_prov"])["nama_prov"]) - {"Luar Negeri"}
        ptn = {NAMA_PTN.get(p, p) for p in f._atribut_ptn()["provinsi"].dropna()}
        assert asal <= nama and ptn <= nama, f"Provinsi tanpa peta: {(asal | ptn) - nama}"
        print(f"Peta: {len(nama)} provinsi; semua provinsi asal dan PTN cocok.")

    q = {}
    baris = []
    for skenario, (nama, target) in PILIHAN.items():
        q[skenario] = kuantil_validasi(skenario, nama, target)[:2]
        baris.append({"dasar": skenario, "model": f"{nama} ({target})", "kuantil_bawah": q[skenario][0],
                      "kuantil_atas": q[skenario][1]})
        print(f"Rentang wajar {skenario}: galat log validasi q10 {q[skenario][0]:.3f}, q90 {q[skenario][1]:.3f}", flush=True)
    pd.DataFrame(baris).round(4).to_csv(KELUAR / "rentang_wajar.csv", index=False, encoding="utf-8-sig")

    ap = angka_pembanding(q)
    ap.round(2).to_csv(KELUAR / "angka_pembanding_2025.csv", index=False, encoding="utf-8-sig")
    cakupan = ((ap["peminat_2025"] >= ap["batas_bawah"]) & (ap["peminat_2025"] <= ap["batas_atas"])).mean()
    print(f"Angka pembanding 2025: {len(ap)} baris; {ap['kategori'].value_counts().to_dict()}; "
          f"cakupan rentang pada data uji {cakupan:.1%} (target 80%)", flush=True)

    pb = estimasi_prodi_baru(q)
    pb.round(2).to_csv(KELUAR / "estimasi_prodi_baru_2026.csv", index=False, encoding="utf-8-sig")
    print(f"Prodi baru 2026: {len(pb)} baris; {pb['dasar'].value_counts().to_dict()}", flush=True)


if __name__ == "__main__":
    main()
