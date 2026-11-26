"""
Perbandingan model dan pemilihan model sementara per skenario (K-26).

Pemilihan memakai skor VALIDASI dari lipatan_waktu() (data latih 2021-2024),
bukan data uji 2025 (K-06). Skor uji 2025 dihitung di sini untuk setiap konfigurasi
dengan latih_dan_prediksi() (lipatan kelompok prodi untuk skenario prodi baru, K-24),
hanya untuk dilaporkan; tidak ikut menentukan pilihan. Konfigurasi setiap model
disalin dari sel ISI BAGIAN INI notebook pemiliknya dan harus diperbarui bila
notebook berubah. Skrip ini tidak menulis hasil/evaluasi.csv; baris model di sana
tetap ditulis notebook pemiliknya.

    python scripts/bandingkan_model.py

Keluaran:
    hasil/validasi_perbandingan_model.csv   skor validasi per skenario x model x target
    hasil/uji_perbandingan_model.csv        skor uji 2025 per skenario x model x target
    hasil/perbandingan_model.csv            konfigurasi terpilih + skor uji 2025
    hasil/faktor_model.csv                  faktor terpenting model terpilih (permutasi per kelompok fitur)
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBRegressor

AKAR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AKAR / "src"))
from fondasi import (FITUR_KATEGORIK, RANDOM_STATE, SKENARIO, VERSI_FONDASI,  # noqa: E402
                     dari_log, evaluasi, info_baris, ke_log, latih_dan_prediksi, lipatan_uji,
                     lipatan_waktu, log_fitur, muat_data)

FILE_VALIDASI = AKAR / "hasil" / "validasi_perbandingan_model.csv"
FILE_PERBANDINGAN = AKAR / "hasil" / "perbandingan_model.csv"
FILE_UJI = AKAR / "hasil" / "uji_perbandingan_model.csv"
FILE_FAKTOR = AKAR / "hasil" / "faktor_model.csv"


# Konfigurasi final dari notebook anggota (ditetapkan di fondasi versi 2, dipakai apa adanya di versi 3).
def lr(target):        # notebooks/01_linear_regression.ipynb (Ihsan)
    if target == "log":
        return make_pipeline(log_fitur(), StandardScaler(), LinearRegression())
    return make_pipeline(StandardScaler(), LinearRegression())


def rf(target):        # notebooks/02_random_forest.ipynb (Shiddiq), hasil penyetelan
    return RandomForestRegressor(n_estimators=300, max_depth=None, min_samples_leaf=2,
                                 max_features=0.33, random_state=RANDOM_STATE, n_jobs=-1)


def xgb(target):       # notebooks/03_xgboost.ipynb (Duha)
    return XGBRegressor(n_estimators=500, learning_rate=0.05, max_depth=6,
                        random_state=RANDOM_STATE, n_jobs=-1)


MODEL = {"linear_regression": lr, "random_forest": rf, "xgboost": xgb}
# Baseline terkuat per skenario (sama dengan notebooks/00_baseline.ipynb).
BASELINE = {"dengan_lag": "baseline_lag1", "tanpa_lag": "baseline_rata_kelompok",
            "tanpa_riwayat_sendiri": "baseline_rata_sejenis"}


def nilai(y, p):
    g = y - p
    neg = int((p < 0).sum())
    return {"MAE": float(np.mean(np.abs(g))),
            "R2": float(1 - np.sum(g ** 2) / np.sum((y - y.mean()) ** 2)),
            "RMSLE": float(np.sqrt(np.mean((np.log1p(p) - np.log1p(y)) ** 2))) if neg == 0 else np.nan,
            "n_prediksi_negatif": neg}


def prediksi_baseline(skenario, X, y, i_latih, i_val):
    if skenario == "dengan_lag":
        return X["peminat_lag1"].values[i_val]
    if skenario == "tanpa_riwayat_sendiri":
        return X["rata_peminat_prodi_sejenis_lag1"].values[i_val]
    kelompok = info_baris(X)["rumpun_bidang"].values      # bidang yang sama dengan fitur model (K-30)
    rata = y.iloc[i_latih].groupby(kelompok[i_latih]).mean()
    return pd.Series(kelompok[i_val]).map(rata).values


def baseline_uji(skenario, X_tr, y_tr, X_te):
    """Prediksi baseline untuk data uji 2025 dengan lipatan_uji() yang sama dengan model."""
    if skenario == "dengan_lag":
        return X_te["peminat_lag1"].values
    if skenario == "tanpa_riwayat_sendiri":
        return X_te["rata_peminat_prodi_sejenis_lag1"].values
    k_tr = info_baris(X_tr)["rumpun_bidang"].values
    k_te = info_baris(X_te)["rumpun_bidang"].values
    p = np.full(len(X_te), np.nan)
    for i_l, i_u in lipatan_uji(X_tr, X_te, skenario):
        rata = y_tr.iloc[i_l].groupby(k_tr[i_l]).mean()
        p[i_u] = pd.Series(k_te[i_u]).map(rata).values
    return p


def _skor(y, p, nama, skenario, target):
    e = evaluasi(y, p, nama, skenario, None, target=target, simpan=False)
    return {k: e[k] for k in ("MAE", "MAPE", "R2", "RMSLE")}


def uji():
    """Skor uji 2025 setiap konfigurasi (hanya dilaporkan, tidak dipakai memilih)."""
    baris = []
    for skenario in SKENARIO:
        X_tr, X_te, y_tr, y_te = muat_data(skenario, verbose=False)
        p = baseline_uji(skenario, X_tr, y_tr, X_te)
        ok = ~np.isnan(p)
        baris.append({"skenario": skenario, "nama_model": BASELINE[skenario], "target": "asli",
                      "n_uji": int(ok.sum()), **_skor(y_te.values[ok], p[ok], BASELINE[skenario], skenario, "asli")})
        for nama, buat in MODEL.items():
            for target in ("asli", "log"):
                def baru(b=buat, t=target):
                    return b(t)
                if target == "asli":
                    p = latih_dan_prediksi(baru, X_tr, y_tr, X_te, skenario)
                else:
                    p = dari_log(latih_dan_prediksi(baru, X_tr, ke_log(y_tr), X_te, skenario))
                baris.append({"skenario": skenario, "nama_model": nama, "target": target, "n_uji": len(p),
                              **_skor(y_te.values, p, nama, skenario, target)})
    return pd.DataFrame(baris)


def faktor(pil, n_ulang=3):
    """Kenaikan MAE validasi bila satu kelompok fitur diacak (one-hot dihitung sebagai satu faktor).

    Dihitung pada lipatan validasi terakhir lipatan_waktu() untuk model terpilih per skenario.
    """
    hasil = []
    rng = np.random.RandomState(RANDOM_STATE)
    for r in pil.itertuples():
        if r.nama_model not in MODEL:
            continue
        X, _, y, _ = muat_data(r.skenario, verbose=False)
        i_l, i_v = lipatan_waktu(X)[-1]
        m = MODEL[r.nama_model](r.target)
        m.fit(X.iloc[i_l], ke_log(y.iloc[i_l]) if r.target == "log" else y.iloc[i_l])
        Xv, yv = X.iloc[i_v].copy(), y.iloc[i_v].values

        def tebak(d, model=m, target=r.target):
            return dari_log(model.predict(d)) if target == "log" else model.predict(d)

        dasar = np.mean(np.abs(yv - tebak(Xv)))
        grup = {}
        for c in X.columns:
            induk = next((k for k in FITUR_KATEGORIK if c.startswith(k + "_")), c)
            grup.setdefault(induk, []).append(c)
        for nama, kolom in grup.items():
            naik = []
            for _ in range(n_ulang):
                Xp = Xv.copy()
                Xp[kolom] = Xv[kolom].values[rng.permutation(len(Xv))]
                naik.append(np.mean(np.abs(yv - tebak(Xp))) - dasar)
            hasil.append({"skenario": r.skenario, "model": f"{r.nama_model} ({r.target})", "faktor": nama,
                          "kenaikan_MAE": float(np.mean(naik))})
    d = pd.DataFrame(hasil)
    d["peringkat"] = d.groupby("skenario")["kenaikan_MAE"].rank(ascending=False, method="first").astype(int)
    return d.sort_values(["skenario", "peringkat"])


def validasi():
    """Prediksi gabungan seluruh lipatan validasi; setiap baris validasi tepat sekali."""
    baris = []
    for skenario in SKENARIO:
        X, _, y, _ = muat_data(skenario, verbose=False)
        lipatan = lipatan_waktu(X)
        y_val = np.concatenate([y.values[v] for _, v in lipatan])
        p = np.concatenate([prediksi_baseline(skenario, X, y, l, v) for l, v in lipatan])
        baris.append({"skenario": skenario, "nama_model": BASELINE[skenario], "target": "asli",
                      "n_validasi": len(y_val), **nilai(y_val, p)})
        for nama, buat in MODEL.items():
            for target in ("asli", "log"):
                p = []
                for l, v in lipatan:
                    m = buat(target)
                    if target == "asli":
                        p.append(m.fit(X.iloc[l], y.iloc[l]).predict(X.iloc[v]))
                    else:
                        p.append(dari_log(m.fit(X.iloc[l], ke_log(y.iloc[l])).predict(X.iloc[v])))
                baris.append({"skenario": skenario, "nama_model": nama, "target": target,
                              "n_validasi": len(y_val), **nilai(y_val, np.concatenate(p))})
                print(f"  {skenario:22} {nama:18} {target:4} MAE validasi {baris[-1]['MAE']:.2f}",
                      flush=True)
    return pd.DataFrame(baris)


def pilih(val):
    """Aturan K-26, ditetapkan sebelum melihat hasil:
    1. Hanya konfigurasi tanpa prediksi negatif di validasi (peminat tidak mungkin negatif).
    2. MAE validasi terkecil.
    3. Bila tidak lebih baik dari baseline terkuat skenario itu, baseline yang dipakai.
    """
    pilihan = []
    for skenario, g in val.groupby("skenario", sort=False):
        base = g[g["nama_model"].str.startswith("baseline")].iloc[0]
        calon = g[~g["nama_model"].str.startswith("baseline") & (g["n_prediksi_negatif"] == 0)]
        terbaik = calon.sort_values("MAE").iloc[0]
        menang = terbaik["MAE"] < base["MAE"]
        dipilih = terbaik if menang else base
        pilihan.append({"skenario": skenario, "nama_model": dipilih["nama_model"],
                        "target": dipilih["target"], "MAE_validasi": dipilih["MAE"],
                        "model_terbaik": f"{terbaik['nama_model']} ({terbaik['target']})",
                        "MAE_validasi_model_terbaik": terbaik["MAE"],
                        "MAE_validasi_baseline": base["MAE"],
                        "alasan": ("MAE validasi terkecil dan lebih baik dari baseline"
                                   if menang else "tidak ada model yang lebih baik dari baseline")})
    return pd.DataFrame(pilihan)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass
    print(f"Validasi dengan lipatan_waktu() (fondasi versi {VERSI_FONDASI}); data uji tidak dipakai.")
    val = validasi()
    val.insert(0, "versi_fondasi", VERSI_FONDASI)
    val.round(4).to_csv(FILE_VALIDASI, index=False, encoding="utf-8-sig")

    pil = pilih(val)
    print("\nSkor uji 2025 (hanya dilaporkan):", flush=True)
    tes = uji()
    tes.insert(0, "versi_fondasi", VERSI_FONDASI)
    tes.round(4).to_csv(FILE_UJI, index=False, encoding="utf-8-sig")
    pil = pil.merge(tes[["nama_model", "skenario", "target", "MAE", "MAPE", "R2", "RMSLE"]]
                    .rename(columns=lambda c: c if c in ("nama_model", "skenario", "target")
                            else f"{c}_uji_2025"),
                    on=["nama_model", "skenario", "target"], how="left", validate="one_to_one")
    pil.insert(0, "versi_fondasi", VERSI_FONDASI)
    pil.round(4).to_csv(FILE_PERBANDINGAN, index=False, encoding="utf-8-sig")
    fk = faktor(pil)
    fk.insert(0, "versi_fondasi", VERSI_FONDASI)
    fk.round(4).to_csv(FILE_FAKTOR, index=False, encoding="utf-8-sig")
    print()
    print(pil.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
