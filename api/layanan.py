"""
Lapisan data dan model untuk API Atlas Peminat PTN.

Semua angka berasal dari fondasi penelitian (src/fondasi.py) dan berkas jadi
scripts/siapkan_dasbor.py; tidak ada logika pemodelan yang disalin. Model final
untuk formulir jurusan baru dilatih sekali pada data 2021-2025 dengan
konfigurasi K-26, lalu disimpan di api/.cache (diabaikan Git).
"""
from __future__ import annotations

import difflib
import hashlib
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

AKAR = Path(__file__).resolve().parents[1]
for p in (AKAR / "src", AKAR / "scripts"):
    sys.path.insert(0, str(p))

import fondasi as f  # noqa: E402
from bandingkan_model import MODEL  # noqa: E402
from fitur_kelompok_bidang import LABEL_RUMPUN, kelompok_dari_rumpun, petakan, petakan_rumpun  # noqa: E402
from fitur_prodi_sejenis import normalkan_prodi  # noqa: E402
from siapkan_dasbor import NAMA_PTN, PILIHAN, matriks  # noqa: E402

DASBOR = AKAR / "hasil" / "dasbor"
CACHE = AKAR / "api" / ".cache"
TAHUN_RENCANA = 2026


# --------------------------------------------------------------------------
# Data dasar
# --------------------------------------------------------------------------
def slug(teks: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", teks.lower()).strip("-")


@lru_cache(maxsize=1)
def pembanding() -> pd.DataFrame:
    return pd.read_csv(DASBOR / "angka_pembanding_2025.csv")


@lru_cache(maxsize=1)
def panel() -> pd.DataFrame:
    return f._panel_pemodelan()


@lru_cache(maxsize=1)
def katalog() -> pd.DataFrame:
    """Katalog 2026 (prodi lama dan baru), tanpa entri fakultas."""
    d = pd.read_csv(f.FILE_PANEL)
    return d[d.is_fakultas.eq(0)].drop_duplicates(["id_prodi", "jalur"])


@lru_cache(maxsize=1)
def peta() -> tuple[dict, pd.DataFrame]:
    geo = json.loads((DASBOR / "provinsi.geojson").read_text(encoding="utf-8"))
    titik = pd.read_csv(DASBOR / "provinsi_titik.csv").set_index("provinsi")
    return geo, titik


@lru_cache(maxsize=1)
def kampus() -> pd.DataFrame:
    atr = f._atribut_ptn().copy()
    nama = katalog().drop_duplicates("id_ptn").set_index("id_ptn").ptn_nama
    atr["nama"] = atr.id_ptn.map(nama).str.title()
    atr = atr.dropna(subset=["nama"])
    atr["provinsi"] = atr.provinsi.map(lambda p: NAMA_PTN.get(p, p))
    atr["slug"] = atr.nama.map(slug)
    atr["jenis"] = np.select([atr.is_ptkin.eq(1), atr.is_vokasi.eq(1)], ["Keagamaan Islam", "Politeknik"], "Universitas/Institut")
    return atr.sort_values("nama").reset_index(drop=True)


def koordinat_kampus(id_ptn: int, provinsi: str, jari: float = 0.45) -> tuple[float, float]:
    """Titik kampus di sekitar titik tengah provinsinya (lokasi kampus tidak ada di data SNPMB)."""
    _, titik = peta()
    h = int(hashlib.md5(str(id_ptn).encode()).hexdigest()[:8], 16)
    sudut, r = (h % 360) * np.pi / 180, jari * (0.35 + (h // 360 % 65) / 100)
    return float(titik.lon[provinsi] + r * np.cos(sudut)), float(titik.lat[provinsi] + r * np.sin(sudut))


@lru_cache(maxsize=1)
def rentang_wajar() -> dict:
    r = pd.read_csv(DASBOR / "rentang_wajar.csv").set_index("dasar")
    return {sk: (float(r.kuantil_bawah[sk]), float(r.kuantil_atas[sk])) for sk in r.index}


# --------------------------------------------------------------------------
# Model final (K-26), dilatih sekali lalu disimpan
# --------------------------------------------------------------------------
@lru_cache(maxsize=None)
def model_final(skenario: str):
    """(model, kolom) untuk skenario prodi baru, dilatih pada seluruh data 2021-2025."""
    CACHE.mkdir(parents=True, exist_ok=True)
    berkas = CACHE / f"model_{skenario}_v{f.VERSI_FONDASI}.joblib"
    if berkas.exists():
        simpan = joblib.load(berkas)
        return simpan["model"], simpan["kolom"]
    nama, target = PILIHAN[skenario]
    X_tr, X_te, y_tr, y_te = f.muat_data(skenario, verbose=False)
    X, y = pd.concat([X_tr, X_te]), pd.concat([y_tr, y_te])
    model = MODEL[nama](target).fit(X, f.ke_log(y))
    joblib.dump({"model": model, "kolom": list(X.columns)}, berkas, compress=3)
    return model, list(X.columns)


def siapkan_model() -> None:
    for sk in PILIHAN:
        model_final(sk)


# --------------------------------------------------------------------------
# Perkiraan jurusan baru
# --------------------------------------------------------------------------
# Istilah Inggris dan singkatan umum -> padanan yang dipakai katalog SNPMB. Hanya untuk saran nama;
# tidak mengubah fitur prodi sejenis (K-03), yang tetap memakai nama baku yang dipilih pengguna.
PADANAN = {
    "ARTIFICIAL": ["ARTIFISIAL", "BUATAN"], "INTELLIGENCE": ["KECERDASAN"], "AI": ["KECERDASAN", "ARTIFISIAL"],
    "DATA": ["DATA"], "SCIENCE": ["SAINS", "ILMU"], "SCIENCES": ["SAINS", "ILMU"], "COMPUTER": ["KOMPUTER"],
    "COMPUTING": ["KOMPUTASI", "KOMPUTER"], "INFORMATICS": ["INFORMATIKA"], "INFORMATION": ["INFORMASI"],
    "SYSTEM": ["SISTEM"], "SYSTEMS": ["SISTEM"], "TECHNOLOGY": ["TEKNOLOGI"], "SOFTWARE": ["PERANGKAT", "LUNAK"],
    "ENGINEERING": ["TEKNIK", "REKAYASA"], "CYBER": ["SIBER"], "SECURITY": ["KEAMANAN"], "ROBOTICS": ["ROBOTIKA"],
    "BUSINESS": ["BISNIS"], "DIGITAL": ["DIGITAL"], "MANAGEMENT": ["MANAJEMEN"], "ACCOUNTING": ["AKUNTANSI"],
    "ECONOMICS": ["EKONOMI"], "MEDICINE": ["KEDOKTERAN"], "MEDICAL": ["KEDOKTERAN"], "NURSING": ["KEPERAWATAN"],
    "PHARMACY": ["FARMASI"], "LAW": ["HUKUM"], "PSYCHOLOGY": ["PSIKOLOGI"], "COMMUNICATION": ["KOMUNIKASI"],
    "STATISTICS": ["STATISTIKA"], "MATHEMATICS": ["MATEMATIKA"], "PHYSICS": ["FISIKA"], "CHEMISTRY": ["KIMIA"],
    "BIOLOGY": ["BIOLOGI"], "ARCHITECTURE": ["ARSITEKTUR"], "DESIGN": ["DESAIN"], "TOURISM": ["PARIWISATA"],
    "AGRICULTURE": ["PERTANIAN", "AGROTEKNOLOGI"], "MARINE": ["KELAUTAN"], "ENVIRONMENTAL": ["LINGKUNGAN"],
    "ELECTRICAL": ["ELEKTRO"], "MECHANICAL": ["MESIN"], "CIVIL": ["SIPIL"], "INDUSTRIAL": ["INDUSTRI"],
    "EDUCATION": ["PENDIDIKAN"], "ENGLISH": ["INGGRIS"], "INTERNATIONAL": ["INTERNASIONAL"], "RELATIONS": ["HUBUNGAN"],
}
KATA_SAMBUNG = {"DAN", "&", "-", "OF", "AND", "THE", "DI", "S1", "D3", "D4", "PRODI", "JURUSAN", "PROGRAM", "STUDI"}
# Singkatan umum: dibentangkan sebelum dicocokkan, sehingga cukup diketik 2 huruf ("AI", "TI").
SINGKATAN = {
    "AI": "KECERDASAN ARTIFISIAL", "ML": "KECERDASAN ARTIFISIAL", "TI": "TEKNOLOGI INFORMASI", "IT": "TEKNOLOGI INFORMASI",
    "TIK": "TEKNOLOGI INFORMASI", "SI": "SISTEM INFORMASI", "RPL": "REKAYASA PERANGKAT LUNAK", "DS": "SAINS DATA",
    "DKV": "DESAIN KOMUNIKASI VISUAL", "HI": "HUBUNGAN INTERNASIONAL", "PWK": "PERENCANAAN WILAYAH KOTA",
    "K3": "KESELAMATAN KESEHATAN KERJA", "PGSD": "PENDIDIKAN GURU SEKOLAH DASAR", "PAUD": "PENDIDIKAN ANAK USIA DINI",
    "PPKN": "PENDIDIKAN PANCASILA KEWARGANEGARAAN", "KESMAS": "KESEHATAN MASYARAKAT", "FK": "KEDOKTERAN",
}
# Kata umum yang muncul di banyak nama; kecocokan hanya pada kata ini tidak cukup untuk menjadi saran.
UMUM = {"TEKNIK", "TEKNIKA", "TEKNOLOGI", "REKAYASA", "ILMU", "SAINS", "TERAPAN", "MANAJEMEN", "PENDIDIKAN", "SISTEM", "BISNIS",
        "ADMINISTRASI", "PENGELOLAAN", "INDUSTRI", "DIGITAL"}


def _kata(teks: str) -> list[str]:
    kata = []
    for k in re.findall(r"[A-Z0-9&]+", teks.upper()):
        kata += SINGKATAN[k].split() if k in SINGKATAN else [k]
    return [k for k in kata if k not in KATA_SAMBUNG]


def _pilihan_kata(kata: str) -> list[str]:
    """Kata asli, ditambah padanannya bila kata itu, awalannya, atau salah ketiknya ada di PADANAN."""
    kunci = [k for k in PADANAN if len(kata) >= 3 and k.startswith(kata)]
    kunci = kunci or difflib.get_close_matches(kata, PADANAN.keys(), n=1, cutoff=0.82)
    return [kata] + [p for k in kunci[:2] for p in PADANAN[k]]


@lru_cache(maxsize=200_000)
def _mirip(a: str, b: str, awalan: bool = True) -> float:
    """Kemiripan kata isian a dengan kata katalog b. Awalan (kata yang sedang diketik) dihitung 0,9;
    di bawah 0,8 dianggap tidak cocok agar KECERDASAN tidak tertukar dengan KEPERAWATAN."""
    if a == b:
        return 1.0
    if awalan and len(a) >= 3 and b.startswith(a):
        return 0.9
    r = difflib.SequenceMatcher(None, a, b).ratio()
    return r if r >= 0.8 else 0.0


def _bobot(kata: str) -> float:
    return 0.4 if kata in UMUM else 1.0


@lru_cache(maxsize=4)
def _daftar_nama(jalur: str) -> pd.DataFrame:
    """Nama baku yang punya pendaftar 2025 di jalur ini, dengan jumlah kampus dan rata-rata pendaftar."""
    p = pembanding()
    p = p[p.jalur.eq(jalur)]
    g = p.groupby(["prodi_normal", "jenjang"]).agg(jumlah_kampus=("id_ptn", "nunique"), rata=("peminat_2025", "mean")).reset_index()
    g["kata"] = g.prodi_normal.map(_kata)
    return g


def saran_nama(nama: str, jenjang: str, jalur: str, kecuali: str | None = None, n: int = 5) -> list[dict]:
    """Nama jurusan di katalog yang paling mirip dengan isian: tahan salah ketik, kata yang belum selesai diketik,
    singkatan, dan istilah Inggris umum. Kecocokan wajib pada minimal satu kata inti (bukan kata UMUM)."""
    kelompok = [_pilihan_kata(k) for k in _kata(nama)]
    if not kelompok:
        return []
    bobot_isian = [max(_bobot(p) for p in pil) for pil in kelompok]
    g = _daftar_nama(jalur)
    skor = []
    for r in g.itertuples():
        if r.prodi_normal == kecuali or not r.kata:
            continue
        cocok, inti, semua = 0.0, False, True
        for pil, w in zip(kelompok, bobot_isian):
            # awalan hanya untuk kata yang diketik pengguna, bukan untuk padanannya
            m, kata_c = max(((_mirip(p, c, i == 0), c) for i, p in enumerate(pil) for c in r.kata), key=lambda x: x[0])
            cocok += w * m
            inti = inti or (m >= 0.8 and kata_c not in UMUM)
            semua = semua and m >= 0.8
        if not (inti or semua):
            continue
        s = cocok / ((sum(bobot_isian) + sum(_bobot(c) for c in r.kata)) / 2) + (0.05 if r.jenjang == jenjang else 0)
        skor.append((s, r))
    skor.sort(key=lambda x: (-x[0], -x[1].jumlah_kampus))
    return [{"nama": r.prodi_normal.title(), "jenjang": r.jenjang, "jumlah_kampus": int(r.jumlah_kampus),
             "rata_pendaftar": float(r.rata)} for s, r in skor[:n] if s > 0.5]


def tebak(nama: str, jenjang: str, jalur: str, id_ptn: int | None = None) -> dict:
    """Nama baku, kelompok bidang, dan jurusan yang sama di PTN lain pada 2025."""
    baku = normalkan_prodi(nama)
    kelompok = petakan(nama)
    rumpun = None if kelompok == "belum_terpetakan" else petakan_rumpun(baku, kelompok)
    p = pembanding()
    sama = p[p.prodi_normal.eq(baku) & p.jenjang.eq(jenjang) & p.jalur.eq(jalur)]
    milik_sendiri = sama[sama.id_ptn.eq(id_ptn)] if id_ptn is not None else sama.iloc[0:0]
    lain = sama[sama.id_ptn.ne(id_ptn)] if id_ptn is not None else sama
    return {
        "nama_baku": baku.title(),
        "kelompok": None if kelompok == "belum_terpetakan" else kelompok,
        "rumpun": rumpun,
        "jumlah_kampus_lain": int(lain.id_ptn.nunique()),
        "rata_kampus_lain": float(lain.peminat_2025.mean()) if len(lain) else None,
        "saran": saran_nama(nama, jenjang, jalur, kecuali=baku if len(lain) else None),
        "sudah_ada_di_kampus": None if milik_sendiri.empty else {
            "id_prodi": int(milik_sendiri.id_prodi.iloc[0]), "prodi": milik_sendiri.prodi.iloc[0].title(),
            "peminat_2025": float(milik_sendiri.peminat_2025.iloc[0])},
    }


def _baris_rencana(id_ptn: int, nama: str, jenjang: str, jalur: str, kursi: int, portofolio: str,
                   rumpun: str) -> pd.DataFrame:
    """Satu baris tahun 2026 dengan kolom panel pemodelan, seperti baris prodi baru di K-28."""
    atr = f._atribut_ptn().set_index("id_ptn").loc[id_ptn]
    jumlah = katalog()[katalog().id_ptn.eq(id_ptn) & katalog().jalur.eq(jalur)].id_prodi.nunique() + 1
    baris = {
        "id_prodi": -1, "id_ptn": id_ptn, "prodi": nama.upper(), "jenjang": jenjang, "jalur": jalur,
        "tahun": TAHUN_RENCANA, "peminat": np.nan, "peminat_lag1": np.nan,
        "daya_tampung": float(kursi), "jumlah_prodi_ptn": jumlah, "portofolio": portofolio,
        "kelompok_bidang": kelompok_dari_rumpun(rumpun), "rumpun_bidang": rumpun, "provinsi": atr.provinsi,
        "is_ptnbh": atr.is_ptnbh, "is_akademik": atr.is_akademik, "is_vokasi": atr.is_vokasi,
        "is_ptkin": atr.is_ptkin, "is_pendidikan": atr.is_pendidikan,
        "is_psdku": int(bool(f.POLA_PSDKU.search(nama.upper()))),
        "is_rezim_vokasi_snbt": int(jalur == "SNBT" and jenjang in f.JENJANG_VOKASI),
        "is_lintas_rezim_vokasi_snbt": 0,
    }
    d = pd.DataFrame([baris])
    inti = ["id_prodi", "id_ptn", "prodi", "jenjang", "jalur", "tahun", "peminat", "peminat_lag1"]
    gabung = f.tambah_fitur_sejenis(pd.concat([panel()[inti], d[inti]], ignore_index=True))
    sejenis = gabung[gabung.id_prodi.eq(-1)].iloc[[0]].drop(columns=["peminat", "peminat_lag1"])
    return d.merge(sejenis, on=["id_prodi", "id_ptn", "prodi", "jenjang", "jalur", "tahun"], how="left")


NAMA_MODEL = {"xgboost": "XGBoost", "random_forest": "Random Forest", "linear_regression": "Regresi linear"}


def pembanding_rumpun(rumpun: str, jenjang: str, jalur: str) -> dict | None:
    """Deskriptif: sebaran pendaftar 2025 jurusan se-rumpun dan sejenjang di jalur ini."""
    p = pembanding()
    s = p[p.rumpun_bidang.eq(rumpun) & p.jenjang.eq(jenjang) & p.jalur.eq(jalur)].peminat_2025
    if s.empty:
        return None
    return {"n": int(len(s)), "median": float(s.median()), "q25": float(s.quantile(0.25)), "q75": float(s.quantile(0.75))}


def perkirakan(id_ptn: int, nama: str, jenjang: str, jalur: str, kursi: int, portofolio: str = "Tidak Ada",
               rumpun: str | None = None, variasi: bool = True) -> dict:
    if rumpun is None:
        kelompok = petakan(nama)
        if kelompok == "belum_terpetakan":
            raise ValueError("Bidang ilmu jurusan ini tidak dapat ditebak dari namanya. Pilih rumpun bidangnya.")
        rumpun = petakan_rumpun(normalkan_prodi(nama), kelompok)
    if rumpun not in LABEL_RUMPUN:
        raise ValueError("Rumpun bidang tidak dikenal.")
    baris = _baris_rencana(id_ptn, nama, jenjang, jalur, kursi, portofolio, rumpun)
    ada_sejenis = bool(baris[f.FITUR_SEJENIS].notna().all(axis=1).iloc[0])
    skenario = "tanpa_riwayat_sendiri" if ada_sejenis else "tanpa_lag"
    model, kolom = model_final(skenario)
    q_bawah, q_atas = rentang_wajar()[skenario]

    def hitung(n_kursi: int) -> dict:
        b = baris.assign(daya_tampung=float(n_kursi))
        p = float(model.predict(matriks(b, skenario, kolom))[0])
        return {"kursi": int(n_kursi), "estimasi": float(f.dari_log(p)),
                "bawah": float(f.dari_log(p + q_bawah)), "atas": float(f.dari_log(p + q_atas))}

    hasil = hitung(kursi)
    info = tebak(nama, jenjang, jalur, id_ptn)
    hasil.update({
        "dasar": skenario, "model": NAMA_MODEL.get(PILIHAN[skenario][0], PILIHAN[skenario][0]),
        "kelompok": kelompok_dari_rumpun(rumpun), "rumpun": rumpun, "rumpun_label": LABEL_RUMPUN[rumpun],
        "pembanding_rumpun": pembanding_rumpun(rumpun, jenjang, jalur), "nama_baku": info["nama_baku"],
        "jumlah_kampus_lain": int(baris.jumlah_ptn_punya_prodi_sejenis_lag1.iloc[0]) if ada_sejenis else 0,
        "rata_kampus_lain": float(baris.rata_peminat_prodi_sejenis_lag1.iloc[0]) if ada_sejenis else None,
        "sudah_ada_di_kampus": info["sudah_ada_di_kampus"],
    })
    if variasi:
        pilihan = sorted({max(5, int(round(kursi * k / 5) * 5)) for k in (0.5, 0.75, 1, 1.5, 2)} | {kursi})
        hasil["variasi_kursi"] = [hitung(n) for n in pilihan]
    if ada_sejenis:
        p = pembanding()
        s = p[p.prodi_normal.eq(normalkan_prodi(nama)) & p.jenjang.eq(jenjang) & p.jalur.eq(jalur)
              & p.id_ptn.ne(id_ptn)]
        hasil["kampus_lain"] = [{"kampus": r.ptn_nama.title(), "peminat_2025": float(r.peminat_2025),
                                 "kursi": float(r.daya_tampung_2025)} for r in s.itertuples()]
    return hasil
