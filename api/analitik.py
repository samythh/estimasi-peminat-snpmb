"""
Analitik deskriptif untuk situs: tren nasional, peringatan dini, bandingkan pesaing, pasar promosi.

Semua hitungan di sini membaca panel 2021-2025 dan angka pembanding K-27 yang sudah jadi.
Tidak ada model yang dilatih ulang dan tidak ada nilai yang diisi: tahun yang tidak ada tetap
kosong. Peminat SNBP dan SNBT tidak pernah dijumlahkan; setiap hitungan dibatasi satu jalur.

Catatan istilah: "pendaftar" di sini adalah jumlah pendaftaran ke sebuah jurusan. Satu orang
dapat memilih lebih dari satu jurusan, jadi angka ini bukan jumlah orang.
"""
from __future__ import annotations

import json
from functools import lru_cache

import numpy as np
import pandas as pd

from api import layanan as L

TAHUN = [2021, 2022, 2023, 2024, 2025]
AWAL_TREN, AKHIR_TREN = 2022, 2025          # 2021 dilewati: cakupan prodinya paling sedikit
ASAL = L.AKAR / "data" / "olahan" / "peminat_provinsi_snbt.csv"

PULAU = {
    "Aceh": "Sumatera", "Sumatera Utara": "Sumatera", "Sumatera Barat": "Sumatera", "Riau": "Sumatera",
    "Kepulauan Riau": "Sumatera", "Jambi": "Sumatera", "Sumatera Selatan": "Sumatera", "Bengkulu": "Sumatera",
    "Lampung": "Sumatera", "Kepulauan Bangka Belitung": "Sumatera",
    "DKI Jakarta": "Jawa", "Banten": "Jawa", "Jawa Barat": "Jawa", "Jawa Tengah": "Jawa",
    "DI Yogyakarta": "Jawa", "Jawa Timur": "Jawa",
    "Bali": "Bali & Nusa Tenggara", "Nusa Tenggara Barat": "Bali & Nusa Tenggara",
    "Nusa Tenggara Timur": "Bali & Nusa Tenggara",
    "Kalimantan Barat": "Kalimantan", "Kalimantan Tengah": "Kalimantan", "Kalimantan Selatan": "Kalimantan",
    "Kalimantan Timur": "Kalimantan", "Kalimantan Utara": "Kalimantan",
    "Sulawesi Utara": "Sulawesi", "Gorontalo": "Sulawesi", "Sulawesi Tengah": "Sulawesi",
    "Sulawesi Barat": "Sulawesi", "Sulawesi Selatan": "Sulawesi", "Sulawesi Tenggara": "Sulawesi",
    "Maluku": "Maluku & Papua", "Maluku Utara": "Maluku & Papua", "Papua": "Maluku & Papua",
    "Papua Barat": "Maluku & Papua",
}


def _persen(baru, lama):
    return float((baru / lama - 1) * 100) if lama and np.isfinite(lama) and lama > 0 and np.isfinite(baru) else None


# --------------------------------------------------------------------------
# Tabel lebar: satu baris per (id_prodi, jalur), kolom peminat & kursi per tahun
# --------------------------------------------------------------------------
@lru_cache(maxsize=1)
def lebar() -> pd.DataFrame:
    p = L.panel()
    ident = (p.sort_values("tahun").drop_duplicates(["id_prodi", "jalur"], keep="last")
             [["id_prodi", "jalur", "id_ptn", "ptn_nama", "prodi", "prodi_normal", "jenjang", "kelompok_bidang", "rumpun_bidang", "provinsi"]])
    pm = p.pivot_table(index=["id_prodi", "jalur"], columns="tahun", values="peminat", aggfunc="first")
    dt = p.pivot_table(index=["id_prodi", "jalur"], columns="tahun", values="daya_tampung", aggfunc="first")
    pm.columns = [f"p{t}" for t in pm.columns]
    dt.columns = [f"k{t}" for t in dt.columns]
    d = ident.merge(pm.reset_index(), on=["id_prodi", "jalur"]).merge(dt.reset_index(), on=["id_prodi", "jalur"], how="left")
    d["pulau"] = d.provinsi.map(PULAU)
    return d


def turun_beruntun(baris) -> int:
    """Berapa tahun berturut-turut pendaftar turun, dihitung mundur dari 2025. Tahun kosong memutus hitungan."""
    n = 0
    for t in range(2025, 2021, -1):
        a, b = getattr(baris, f"p{t}"), getattr(baris, f"p{t - 1}")
        if np.isfinite(a) and np.isfinite(b) and a < b:
            n += 1
        else:
            break
    return n


# --------------------------------------------------------------------------
# Tren nasional per jurusan (nama baku + jenjang) dalam satu jalur
# --------------------------------------------------------------------------
@lru_cache(maxsize=8)
def tren_per_jurusan(jalur: str) -> pd.DataFrame:
    d = lebar()
    d = d[d.jalur.eq(jalur)]
    a, z = f"p{AWAL_TREN}", f"p{AKHIR_TREN}"
    tetap = d[d[a].notna() & d[z].notna()]          # prodi yang ada di kedua tahun: tren tidak tercampur pembukaan baru
    g_tetap = tetap.groupby(["prodi_normal", "jenjang"]).agg(tetap_awal=(a, "sum"), tetap_akhir=(z, "sum"),
                                                             n_tetap=("id_prodi", "size"))
    g = d.groupby(["prodi_normal", "jenjang"]).agg(
        bidang=("kelompok_bidang", "first"),
        rumpun=("rumpun_bidang", "first"),
        **{f"kampus_{t}": (f"p{t}", "count") for t in TAHUN},
        **{f"total_{t}": (f"p{t}", "sum") for t in TAHUN},
    )
    g = g.join(g_tetap, how="left").reset_index()
    g["ubah_persen"] = [(_persen(b, a_) if n and n >= 2 else None)
                        for a_, b, n in zip(g.tetap_awal, g.tetap_akhir, g.n_tetap)]
    g["rata_awal"] = g[f"total_{AWAL_TREN}"] / g[f"kampus_{AWAL_TREN}"].replace(0, np.nan)
    g["rata_akhir"] = g[f"total_{AKHIR_TREN}"] / g[f"kampus_{AKHIR_TREN}"].replace(0, np.nan)
    g["tambah_kampus"] = g[f"kampus_{AKHIR_TREN}"] - g[f"kampus_{AWAL_TREN}"]
    g["nama"] = g.prodi_normal.str.title()
    return g


def tren(jalur: str, jenjang: str | None, bidang: str | None, minimal: int, rumpun: str | None = None) -> dict:
    g = tren_per_jurusan(jalur)
    if jenjang:
        g = g[g.jenjang.eq(jenjang)]
    if bidang:
        g = g[g.bidang.eq(bidang)]
    if rumpun:
        g = g[g.rumpun.eq(rumpun)]

    def baris(x: pd.DataFrame) -> list[dict]:
        kolom = ["nama", "jenjang", "bidang", "rumpun", "ubah_persen", "tetap_awal", "tetap_akhir", "n_tetap",
                 f"kampus_{AWAL_TREN}", f"kampus_{AKHIR_TREN}", "tambah_kampus", "rata_awal", "rata_akhir"]
        out = x[kolom].rename(columns={f"kampus_{AWAL_TREN}": "kampus_awal", f"kampus_{AKHIR_TREN}": "kampus_akhir"})
        out = out.assign(seri=[[None if not np.isfinite(v) or k == 0 else float(v) for v, k in
                                zip([r[f"total_{t}"] for t in TAHUN], [r[f"kampus_{t}"] for t in TAHUN])]
                               for _, r in x.iterrows()])
        return [{k: (None if isinstance(v, float) and not np.isfinite(v) else v) for k, v in r.items()}
                for r in out.to_dict("records")]

    cukup = g[g.tetap_awal.ge(minimal) & g.n_tetap.ge(3)]
    dibuka = g[g.tambah_kampus.gt(0)].sort_values(["tambah_kampus", f"total_{AKHIR_TREN}"], ascending=False)
    return {
        "jalur": jalur, "awal": AWAL_TREN, "akhir": AKHIR_TREN, "minimal": minimal,
        "naik": baris(cukup.sort_values("ubah_persen", ascending=False).head(10)),
        "turun": baris(cukup.sort_values("ubah_persen").head(10)),
        "dibuka": baris(dibuka.head(10)),
        "jumlah_jurusan": int(len(g)),
    }


@lru_cache(maxsize=4)
def ringkasan_nasional(jalur: str) -> dict:
    d = lebar()
    d = d[d.jalur.eq(jalur)]
    ada = d[d.p2025.notna() & d.k2025.notna() & d.k2025.gt(0)]
    kurang = ada[ada.p2025 < ada.k2025]
    beruntun = sum(turun_beruntun(r) >= 3 for r in d.itertuples())
    per_tahun = [{"tahun": t, "pendaftar": float(d[f"p{t}"].sum()), "kursi": float(d.loc[d[f"p{t}"].notna(), f"k{t}"].sum()),
                  "jurusan": int(d[f"p{t}"].notna().sum())} for t in TAHUN]
    kat = L.pembanding()
    kat = kat[kat.jalur.eq(jalur)].kategori.value_counts()
    return {
        "kategori": {k: int(kat.get(k, 0)) for k in ("Di atas wajar", "Wajar", "Di bawah wajar")},
        "jalur": jalur, "jurusan_2025": int(len(ada)), "kurang_dari_kursi": int(len(kurang)),
        "kursi_tak_terisi_minimal": float((kurang.k2025 - kurang.p2025).sum()),
        "turun_3_tahun": int(beruntun), "per_tahun": per_tahun,
    }


# --------------------------------------------------------------------------
# Peringatan dini untuk satu kampus
# --------------------------------------------------------------------------
@lru_cache(maxsize=4)
def _ubah_nasional(jalur: str) -> pd.DataFrame:
    """Perubahan 2022->2025 jurusan yang sama di kampus lain, per id_prodi (tanpa jurusan itu sendiri)."""
    d = lebar()
    d = d[d.jalur.eq(jalur) & d.p2022.notna() & d.p2025.notna()]
    g = d.groupby(["prodi_normal", "jenjang"]).agg(s22=("p2022", "sum"), s25=("p2025", "sum"), n=("id_prodi", "size"))
    d = d.join(g, on=["prodi_normal", "jenjang"])
    lain22, lain25, n_lain = d.s22 - d.p2022, d.s25 - d.p2025, d.n - 1
    d["ubah_lain"] = np.where((n_lain >= 2) & (lain22 > 0), (lain25 / lain22 - 1) * 100, np.nan)
    d["n_lain"] = n_lain
    return d.set_index("id_prodi")[["ubah_lain", "n_lain"]]


def peringatan_kampus(id_ptn: int, jalur: str) -> dict[int, dict]:
    """Per id_prodi: riwayat, turun beruntun, kurang dari kursi, perubahan sendiri vs nasional, dan status."""
    d = lebar()
    d = d[d.id_ptn.eq(id_ptn) & d.jalur.eq(jalur)]
    nas = _ubah_nasional(jalur)
    hasil = {}
    for r in d.itertuples():
        ubah = _persen(r.p2025, r.p2022)
        lain = nas.ubah_lain.get(r.id_prodi, np.nan)
        lain = None if not np.isfinite(lain) else float(lain)
        beruntun = turun_beruntun(r)
        kurang = bool(np.isfinite(r.p2025) and np.isfinite(r.k2025) and r.p2025 < r.k2025)
        if ubah is not None and lain is not None and ubah <= -15 and ubah - lain <= -20:
            tren_status = "turun_sendiri"        # turun, padahal jurusan yang sama di kampus lain jauh lebih baik
        elif ubah is not None and lain is not None and ubah <= -15 and lain <= -10:
            tren_status = "ikut_lesu"            # turun bersama jurusan yang sama di kampus lain
        elif ubah is not None and lain is not None and ubah >= 15 and ubah - lain >= 20:
            tren_status = "naik_unggul"
        else:
            tren_status = None
        hasil[int(r.id_prodi)] = {
            "riwayat": [None if not np.isfinite(getattr(r, f"p{t}")) else float(getattr(r, f"p{t}")) for t in TAHUN],
            "turun_beruntun": beruntun, "kurang_dari_kursi": kurang,
            "ubah_3th": ubah, "ubah_kampus_lain_3th": lain, "tren_status": tren_status,
            "perhatian": kurang or tren_status == "turun_sendiri" or beruntun >= 3,
        }
    return hasil


# --------------------------------------------------------------------------
# Bandingkan dengan pesaing pilihan
# --------------------------------------------------------------------------
def saran_pesaing(id_ptn: int, jalur: str, n: int = 4) -> list[int]:
    """Kampus di pulau yang sama dengan jurusan sama terbanyak (nama baku + jenjang)."""
    p = L.pembanding()
    p = p[p.jalur.eq(jalur)]
    milik = set(map(tuple, p[p.id_ptn.eq(id_ptn)][["prodi_normal", "jenjang"]].values))
    pulau = PULAU.get(p[p.id_ptn.eq(id_ptn)].provinsi.iloc[0]) if (p.id_ptn == id_ptn).any() else None
    lain = p[p.id_ptn.ne(id_ptn)].copy()
    lain["sama"] = [(a, b) in milik for a, b in zip(lain.prodi_normal, lain.jenjang)]
    g = lain.groupby(["id_ptn", "provinsi"], as_index=False).sama.sum()
    g["pulau_sama"] = g.provinsi.map(PULAU).eq(pulau)
    return [int(i) for i in g.sort_values(["pulau_sama", "sama"], ascending=False).id_ptn.head(n)]


def banding(ids: list[int], jalur: str) -> dict:
    p = L.pembanding()
    p = p[p.jalur.eq(jalur) & p.id_ptn.isin(ids)].copy()
    nas = _ubah_nasional(jalur)
    lb = lebar().set_index(["id_prodi", "jalur"])
    p["ubah_3th"] = [_persen(lb.loc[(i, jalur), "p2025"], lb.loc[(i, jalur), "p2022"]) for i in p.id_prodi]
    p["per_kursi"] = p.peminat_2025 / p.daya_tampung_2025.replace(0, np.nan)
    kampus = L.kampus().set_index("id_ptn")
    ringkas = []
    for i in ids:
        x = p[p.id_ptn.eq(i)]
        if i not in kampus.index:
            continue
        ringkas.append({"id_ptn": i, "nama": kampus.loc[i, "nama"], "provinsi": kampus.loc[i, "provinsi"],
                        "jurusan": int(len(x)), "pendaftar": float(x.peminat_2025.sum()), "kursi": float(x.daya_tampung_2025.sum()),
                        "atas": int(x.kategori.eq("Di atas wajar").sum()), "bawah": int(x.kategori.eq("Di bawah wajar").sum())})
    utama = ids[0]
    kunci = p[p.id_ptn.eq(utama)][["prodi_normal", "jenjang"]].drop_duplicates()
    baris = []
    for k in kunci.itertuples():
        x = p[p.prodi_normal.eq(k.prodi_normal) & p.jenjang.eq(k.jenjang)]
        sel = {}
        for r in x.itertuples():
            sel[str(r.id_ptn)] = {"id_prodi": int(r.id_prodi), "pendaftar": float(r.peminat_2025),
                                  "kursi": float(r.daya_tampung_2025), "per_kursi": None if not np.isfinite(r.per_kursi) else float(r.per_kursi),
                                  "ubah_3th": r.ubah_3th, "kategori": r.kategori, "estimasi": float(r.estimasi)}
        if len(sel) < 2:
            continue
        own = sel[str(utama)]
        lain = [v["pendaftar"] for kk, v in sel.items() if kk != str(utama)]
        baris.append({"nama": k.prodi_normal.title(), "jenjang": k.jenjang, "kampus": sel,
                      "posisi": 1 + sum(v > own["pendaftar"] for v in lain), "dari": len(sel)})
    baris.sort(key=lambda b: (-b["dari"], b["nama"]))
    return {"jalur": jalur, "kampus": ringkas, "jurusan": baris}


# --------------------------------------------------------------------------
# Pasar promosi: provinsi asal pendaftar jurusan serupa
# --------------------------------------------------------------------------
@lru_cache(maxsize=1)
def asal() -> pd.DataFrame:
    return pd.read_csv(ASAL)


def pasar(id_prodi: int, tahun: int = 2025) -> dict | None:
    p = L.pembanding()
    b = p[p.id_prodi.eq(id_prodi) & p.jalur.eq("SNBT")]
    if b.empty:
        return None
    b = b.iloc[0]
    sejenis = p[p.prodi_normal.eq(b.prodi_normal) & p.jenjang.eq(b.jenjang) & p.jalur.eq("SNBT")]
    a = asal()
    a = a[a.tahun.eq(tahun) & a.id_prodi.isin(sejenis.id_prodi) & a.nama_prov.ne("Luar Negeri")]
    if a.empty:
        return None
    semua = a.groupby("nama_prov").jml_peminat.sum()
    sendiri = a[a.id_prodi.eq(id_prodi)].groupby("nama_prov").jml_peminat.sum().reindex(semua.index, fill_value=0)
    lain = semua - sendiri
    porsi_total = float(sendiri.sum() / semua.sum()) if semua.sum() else 0.0
    pulau = PULAU.get(b.provinsi)
    t = pd.DataFrame({"provinsi": semua.index, "semua": semua.values, "ke_kampus_ini": sendiri.values,
                      "ke_kampus_lain": lain.values})
    t["porsi"] = t.ke_kampus_ini / t.semua.replace(0, np.nan)
    t["pulau_sama"] = t.provinsi.map(PULAU).eq(pulau)
    t["provinsi_sendiri"] = t.provinsi.eq(b.provinsi)
    # "Belum tergarap": banyak pendaftar jurusan serupa, tetapi porsi ke kampus ini jauh di bawah porsi rata-ratanya.
    ambang = max(30.0, float(t.semua.quantile(0.5)))
    t["belum_tergarap"] = t.semua.ge(ambang) & t.porsi.lt(porsi_total * 0.5) & ~t.provinsi_sendiri
    t = t.sort_values("semua", ascending=False)
    sasaran = t[t.belum_tergarap].sort_values(["pulau_sama", "ke_kampus_lain"], ascending=False).head(5)
    return {"prodi": b.prodi.title(), "kampus": b.ptn_nama.title(), "provinsi_kampus": b.provinsi, "pulau": pulau,
            "tahun": tahun, "jumlah_kampus_serupa": int(sejenis.id_ptn.nunique()),
            "porsi_total": porsi_total, "pendaftar_kampus_ini": float(sendiri.sum()), "pendaftar_semua": float(semua.sum()),
            "per_provinsi": t.to_dict("records"), "sasaran": sasaran.provinsi.tolist()}


# --------------------------------------------------------------------------
# Tanggal pengambilan data
# --------------------------------------------------------------------------
@lru_cache(maxsize=1)
def tanggal_data() -> str | None:
    try:
        with open(L.AKAR / "data" / "mentah" / "mentah_snbp.json", encoding="utf-8") as berkas:
            return json.load(berkas).get("diambil_pada")
    except (OSError, ValueError):
        return None


# --------------------------------------------------------------------------
# Sinyal keputusan untuk rencana jurusan baru (K-29): pola data, bukan rekomendasi pasti
# --------------------------------------------------------------------------
def _rb(x: float) -> str:
    return f"{x:,.0f}".replace(",", ".")


def sinyal_rencana(id_ptn: int, baku: str, jenjang: str, jalur: str, rumpun: str, label_rumpun: str,
                   estimasi: float, kursi: int) -> list[dict]:
    p = L.pembanding()
    km = L.kampus().set_index("id_ptn")
    prov = km.loc[id_ptn, "provinsi"] if id_ptn in km.index else None
    pulau = PULAU.get(prov)
    hasil = []

    # 1. Peminat per kursi dibanding jurusan se-rumpun
    r = p[p.rumpun_bidang.eq(rumpun) & p.jenjang.eq(jenjang) & p.jalur.eq(jalur) & p.daya_tampung_2025.gt(0)]
    per = estimasi / kursi
    acuan = float((r.peminat_2025 / r.daya_tampung_2025).median()) if len(r) else None
    if per < 1:
        hasil.append({"jenis": "waspada", "judul": "Perkiraan pendaftar di bawah jumlah kursi",
                      "isi": f"Sekitar {per:.1f} pendaftar per kursi. Pertimbangkan kursi lebih sedikit."})
    elif acuan is not None and per >= acuan:
        hasil.append({"jenis": "baik", "judul": "Peminat per kursi di atas rumpunnya",
                      "isi": f"{per:.0f} per kursi; jurusan {label_rumpun} umumnya {acuan:.0f}."})
    elif acuan is not None:
        hasil.append({"jenis": "netral", "judul": "Peminat per kursi di bawah rumpunnya",
                      "isi": f"{per:.0f} per kursi; jurusan {label_rumpun} umumnya {acuan:.0f}."})

    # 2. Pesaing terdekat dengan jurusan yang sama
    sama = p[p.prodi_normal.eq(baku) & p.jenjang.eq(jenjang) & p.jalur.eq(jalur) & p.id_ptn.ne(id_ptn)]
    nama = lambda d: ", ".join(d.sort_values("peminat_2025", ascending=False).ptn_nama.str.title().head(3))  # noqa: E731
    if sama.empty:
        hasil.append({"jenis": "netral", "judul": "Belum ada kampus negeri lain yang membukanya",
                      "isi": "Perkiraan hanya dari rumpun dan ciri kampus, jadi kisarannya lebar."})
    else:
        di_prov = sama[sama.provinsi.eq(prov)]
        di_pulau = sama[sama.provinsi.map(PULAU).eq(pulau)]
        if len(di_prov):
            hasil.append({"jenis": "waspada", "judul": f"Sudah ada di {prov}", "isi": f"{len(di_prov)} kampus: {nama(di_prov)}."})
        elif len(di_pulau):
            hasil.append({"jenis": "netral", "judul": f"Belum ada di {prov}, sudah ada di {pulau}",
                          "isi": f"{len(di_pulau)} kampus: {nama(di_pulau)}."})
        else:
            hasil.append({"jenis": "baik", "judul": f"Belum ada di {pulau}",
                          "isi": f"Dibuka {sama.id_ptn.nunique()} kampus di pulau lain."})

    # 3 dan 4. Tren nasional dan kejenuhan
    t = tren_per_jurusan(jalur)
    t = t[t.prodi_normal.eq(baku) & t.jenjang.eq(jenjang)]
    ubah, dasar = None, None
    if len(t) and t.ubah_persen.notna().iloc[0]:
        ubah, dasar = float(t.ubah_persen.iloc[0]), "jurusan ini"
    else:
        d = lebar()
        d = d[d.rumpun_bidang.eq(rumpun) & d.jenjang.eq(jenjang) & d.jalur.eq(jalur) & d.p2022.notna() & d.p2025.notna()]
        if len(d) >= 3 and d.p2022.sum() > 0:
            ubah, dasar = float((d.p2025.sum() / d.p2022.sum() - 1) * 100), f"rumpun {label_rumpun}"
    if ubah is not None:
        jenis = "baik" if ubah >= 5 else "waspada" if ubah <= -5 else "netral"
        arah = "naik" if ubah >= 0 else "turun"
        hasil.append({"jenis": jenis, "judul": f"Minat {dasar} {arah} {abs(ubah):.0f}% sejak 2022",
                      "isi": f"Pendaftar {jalur} {jenjang} di kampus yang sama, 2022 ke 2025."})
    if len(t):
        x = t.iloc[0]
        if x.tambah_kampus >= 3 and np.isfinite(x.rata_awal) and np.isfinite(x.rata_akhir):
            turun = x.rata_akhir < x.rata_awal * 0.9
            hasil.append({"jenis": "waspada" if turun else "baik",
                          "judul": "Ramai dibuka, peminat per kampus turun" if turun else "Ramai dibuka, peminat per kampus tetap kuat",
                          "isi": f"{int(x[f'kampus_{AWAL_TREN}'])} ke {int(x[f'kampus_{AKHIR_TREN}'])} kampus; rata-rata {_rb(x.rata_awal)} ke {_rb(x.rata_akhir)} pendaftar."})

    # 5. Permintaan dari provinsi kampus (data asal pendaftar hanya SNBT)
    if prov:
        ids = p[p.rumpun_bidang.eq(rumpun) & p.jenjang.eq(jenjang) & p.jalur.eq("SNBT")][["id_prodi", "provinsi"]]
        a = asal()
        a = a[a.tahun.eq(2025) & a.nama_prov.eq(prov)].merge(ids, on="id_prodi")
        total = float(a.jml_peminat.sum())
        if total >= 100:
            luar = float(a[a.provinsi.ne(prov)].jml_peminat.sum()) / total
            hasil.append({"jenis": "baik" if luar >= 0.5 else "netral",
                          "judul": f"{_rb(total)} pendaftar dari {prov} memilih rumpun ini",
                          "isi": f"{luar * 100:.0f}% mendaftar ke kampus di luar {prov} (SNBT 2025)."})
    return hasil


# --------------------------------------------------------------------------
# Bandingkan satu jurusan dengan jurusan yang sama di kampus pesaing
# --------------------------------------------------------------------------
def banding_jurusan(id_prodi: int, jalur: str, ids: list[int] | None) -> dict | None:
    p = L.pembanding()
    b = p[p.id_prodi.eq(id_prodi) & p.jalur.eq(jalur)]
    if b.empty:
        return None
    b = b.iloc[0]
    sama = p[p.prodi_normal.eq(b.prodi_normal) & p.jenjang.eq(b.jenjang) & p.jalur.eq(jalur)].copy()
    sama["pulau_sama"] = sama.provinsi.map(PULAU).eq(PULAU.get(b.provinsi))
    lain = sama[sama.id_ptn.ne(b.id_ptn)]
    saran = [int(i) for i in lain.sort_values(["pulau_sama", "peminat_2025"], ascending=False).id_ptn.head(4)]
    pilih = [int(b.id_ptn)] + [i for i in (ids if ids is not None else saran) if i in set(lain.id_ptn)][:5]
    lb = lebar().set_index(["id_prodi", "jalur"])
    nama = L.kampus().set_index("id_ptn").nama
    baris = []
    for i in pilih:
        r = sama[sama.id_ptn.eq(i)].sort_values("peminat_2025", ascending=False).iloc[0]
        w = lb.loc[(int(r.id_prodi), jalur)]
        baris.append({
            "id_ptn": i, "id_prodi": int(r.id_prodi), "kampus": nama.get(i, r.ptn_nama.title()), "provinsi": r.provinsi,
            "riwayat": [None if not np.isfinite(w[f"p{t}"]) else float(w[f"p{t}"]) for t in TAHUN],
            "pendaftar": float(r.peminat_2025), "kursi": float(r.daya_tampung_2025),
            "per_kursi": float(r.peminat_2025 / r.daya_tampung_2025) if r.daya_tampung_2025 > 0 else None,
            "ubah_3th": _persen(w.p2025, w.p2022), "kategori": r.kategori, "estimasi": float(r.estimasi),
            "peringkat": int(r.peringkat_sejenis), "dari": int(r.n_sejenis_2025),
        })
    return {"jurusan": {"id_prodi": int(b.id_prodi), "nama": b.prodi_normal.title(), "jenjang": b.jenjang,
                        "id_ptn": int(b.id_ptn)},
            "saran_pesaing": saran,
            "tersedia": [{"id_ptn": int(i), "nama": nama.get(int(i), n.title())}
                         for i, n in lain.drop_duplicates("id_ptn")[["id_ptn", "ptn_nama"]].values],
            "baris": baris}


# --------------------------------------------------------------------------
# Perkiraan ke depan untuk jurusan lama (K-31, K-32): "sama dengan pendaftar terakhir" (2025)
# dengan kisaran per jarak tahun. 2026 = 1 tahun ke depan, 2027 = 2 tahun ke depan.
# --------------------------------------------------------------------------
TAHUN_TERAKHIR = 2025
TAHUN_REZIM_VOKASI_SNBT = 2024


def _galat_jarak(d: pd.DataFrame, awal: int, akhir: int) -> pd.Series:
    """log1p(pendaftar akhir) - log1p(pendaftar awal) untuk prodi yang ada di kedua tahun.

    Pasangan vokasi SNBT (D3/D4) yang melewati lonjakan 2024 dikeluarkan (K-19): lonjakan itu
    terjadi sekali, dan perkiraan dari 2025 tidak lagi melewatinya.
    """
    m = _pasangan(d, awal, akhir)
    return np.log1p(d.loc[m, f"p{akhir}"]) - np.log1p(d.loc[m, f"p{awal}"])


def _pasangan(d: pd.DataFrame, awal: int, akhir: int) -> pd.Series:
    m = d[f"p{akhir}"].notna() & d[f"p{awal}"].notna()
    if awal < TAHUN_REZIM_VOKASI_SNBT <= akhir:
        m &= ~(d.jalur.eq("SNBT") & d.jenjang.isin(["D3", "D4"]))
    return m


@lru_cache(maxsize=4)
def kisaran_jarak(jarak: int) -> dict:
    """Kuantil ke-10 dan ke-90 perubahan pendaftar sejauh `jarak` tahun, dari semua periode 2021-2025.

    Cakupan diuji bergiliran: kisaran disusun dari periode lain, lalu diperiksa pada satu periode
    yang disisihkan; hasilnya dirata-rata. Kisaran akhir memakai semua periode.
    """
    d = lebar()
    periode = [(t - jarak, t) for t in TAHUN if t - jarak >= TAHUN[0]]
    galat = [_galat_jarak(d, a, t) for a, t in periode]
    per_periode = []
    for i, x in enumerate(galat):
        lain = pd.concat([g for j, g in enumerate(galat) if j != i])
        b, a = np.quantile(lain, [0.10, 0.90])
        per_periode.append({"periode": f"{periode[i][0]}-{periode[i][1]}",
                            "cakupan": float(((x >= b) & (x <= a)).mean()), "n": int(len(x))})
    q10, q90 = (float(v) for v in np.quantile(pd.concat(galat), [0.10, 0.90]))
    a, t = periode[-1]
    m = _pasangan(d, a, t)
    return {"jarak": jarak, "q10": q10, "q90": q90,
            "faktor_bawah": float(np.exp(q10)), "faktor_atas": float(np.exp(q90)),
            "cakupan": float(np.mean([x["cakupan"] for x in per_periode])), "per_periode": per_periode,
            "mae_terakhir": float(np.mean(np.abs(d.loc[m, f"p{t}"] - d.loc[m, f"p{a}"]))),
            "periode_terakhir": f"{a}-{t}"}


def perkiraan_tahun_depan(id_prodi: int, jalur: str) -> dict | None:
    lb = lebar().set_index(["id_prodi", "jalur"])
    if (id_prodi, jalur) not in lb.index:
        return None
    w = lb.loc[(id_prodi, jalur)]
    if not np.isfinite(w[f"p{TAHUN_TERAKHIR}"]):
        return None
    kat = L.katalog()
    kursi = kat[kat.id_prodi.eq(id_prodi) & kat.jalur.eq(jalur)].daya_tampung_kini
    kursi_2026 = float(kursi.iloc[0]) if len(kursi) and pd.notna(kursi.iloc[0]) else None
    est = float(w[f"p{TAHUN_TERAKHIR}"])
    tahun = []
    for jarak in (1, 2):
        k = kisaran_jarak(jarak)
        tahun.append({"tahun": TAHUN_TERAKHIR + jarak, "jarak": jarak, "estimasi": est,
                      "bawah": float((1 + est) * np.exp(k["q10"]) - 1), "atas": float((1 + est) * np.exp(k["q90"]) - 1),
                      "faktor_bawah": k["faktor_bawah"], "faktor_atas": k["faktor_atas"],
                      "cakupan": k["cakupan"], "mae": k["mae_terakhir"], "periode_mae": k["periode_terakhir"]})
    return {
        "dasar": TAHUN_TERAKHIR, "tahun": tahun,
        "kursi_2026": kursi_2026, "kursi_2025": None if not np.isfinite(w[f"k{TAHUN_TERAKHIR}"]) else float(w[f"k{TAHUN_TERAKHIR}"]),
        "per_kursi_2026": est / kursi_2026 if kursi_2026 else None,
    }
