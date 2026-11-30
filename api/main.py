"""
API Atlas Peminat PTN (FastAPI).

    .venv/Scripts/python -m uvicorn api.main:app --port 8000       # dari akar repo

Rute data membaca berkas jadi (hasil/dasbor, hasil/evaluasi.csv, panel). Rute
/api/perkiraan menjalankan model final K-26 untuk jurusan yang direncanakan.
Bila web/dist ada (hasil `npm run build`), berkas tampilan juga disajikan di sini.
"""
from __future__ import annotations

from contextlib import asynccontextmanager
from functools import lru_cache

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from api import analitik as A
from api import layanan as L

DIST = L.AKAR / "web" / "dist"
ASAL = L.AKAR / "data" / "olahan" / "peminat_provinsi_snbt.csv"
JALUR = ("SNBP", "SNBT")


@asynccontextmanager
async def mulai(_app):
    L.siapkan_model()            # latih sekali atau muat dari cache sebelum melayani permintaan
    for j in JALUR:              # hangatkan analitik agar permintaan pertama tidak lambat
        A.ringkasan_nasional(j)
        A.tren_per_jurusan(j)
        A._ubah_nasional(j)
    yield


app = FastAPI(title="Atlas Peminat PTN", lifespan=mulai)


def rapi(v):
    """NaN/inf menjadi None agar JSON sah."""
    if isinstance(v, float) and not np.isfinite(v):
        return None
    return v


def bersih(v):
    """Bersihkan NaN/inf dan tipe numpy di struktur bersarang."""
    if isinstance(v, dict):
        return {k: bersih(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [bersih(x) for x in v]
    if isinstance(v, np.generic):
        v = v.item()
    return rapi(v)


def rekaman(df: pd.DataFrame) -> list[dict]:
    return [{k: rapi(v) for k, v in r.items()} for r in df.to_dict("records")]


def cek_jalur(jalur: str) -> str:
    if jalur not in JALUR:
        raise HTTPException(400, "Jalur harus SNBP atau SNBT.")
    return jalur


# --------------------------------------------------------------------------
@app.get("/api/meta")
def meta():
    p = L.pembanding()
    k = L.kampus()
    return {
        "kampus": rekaman(k[["id_ptn", "nama", "slug", "provinsi", "jenis", "is_ptnbh"]]),
        "kelompok": sorted(p.kelompok_bidang.unique()),
        "rumpun": [{"kode": r, "label": lbl, "kelompok": L.kelompok_dari_rumpun(r)} for r, lbl in L.LABEL_RUMPUN.items()],
        "versi_fondasi": int(L.f.VERSI_FONDASI),
        "portofolio": sorted(L.katalog().portofolio.dropna().unique()),
        "jenjang": ["S1", "D4", "D3"],
        "ringkas": {"jurusan": int(p.id_prodi.nunique()), "kampus": int(p.id_ptn.nunique()),
                    "jurusan_baru": {j: int(g.id_prodi.nunique()) for j, g in
                                     pd.read_csv(L.DASBOR / "estimasi_prodi_baru_2026.csv").groupby("jalur")}},
        "tanggal_data": A.tanggal_data(),
        "nasional": {j: A.ringkasan_nasional(j) for j in JALUR},
    }


@app.get("/api/kampus/{id_ptn}")
def kampus(id_ptn: int, jalur: str = Query("SNBT")):
    cek_jalur(jalur)
    k = L.kampus()
    if id_ptn not in set(k.id_ptn):
        raise HTTPException(404, "Kampus tidak ditemukan.")
    info = k[k.id_ptn.eq(id_ptn)].iloc[0]
    d = L.pembanding()
    d = d[d.id_ptn.eq(id_ptn) & d.jalur.eq(jalur)].copy()
    d["prodi"] = d.prodi.str.title()
    d["nama_baku"] = d.prodi_normal.str.title()
    kolom = ["id_prodi", "prodi", "nama_baku", "jenjang", "kelompok_bidang", "rumpun_bidang", "peminat_2025", "daya_tampung_2025",
             "estimasi", "batas_bawah", "batas_atas", "selisih_persen", "kategori", "peringkat_sejenis",
             "n_sejenis_2025"]
    hitung = d.kategori.value_counts()
    tanda = A.peringatan_kampus(id_ptn, jalur)
    baris = rekaman(d[kolom].sort_values("selisih_persen", ascending=False))
    for b in baris:
        b.update(tanda.get(b["id_prodi"], {}))
    return {
        "kampus": {"id_ptn": int(info.id_ptn), "nama": info.nama, "slug": info.slug, "provinsi": info.provinsi,
                   "jenis": info.jenis, "is_ptnbh": int(info.is_ptnbh)},
        "jalur": jalur,
        "ringkasan": {"total": int(len(d)), "atas": int(hitung.get("Di atas wajar", 0)),
                      "wajar": int(hitung.get("Wajar", 0)), "bawah": int(hitung.get("Di bawah wajar", 0)),
                      "pendaftar": float(d.peminat_2025.sum()), "kursi": float(d.daya_tampung_2025.sum()),
                      "perhatian": int(sum(b.get("perhatian", False) for b in baris))},
        "jurusan": baris,
        "saran_pesaing": A.saran_pesaing(id_ptn, jalur) if len(d) else [],
    }


@app.get("/api/jurusan/{id_prodi}")
def jurusan(id_prodi: int, jalur: str = Query("SNBT")):
    cek_jalur(jalur)
    p = L.pembanding()
    b = p[p.id_prodi.eq(id_prodi) & p.jalur.eq(jalur)]
    if b.empty:
        raise HTTPException(404, "Jurusan tidak ditemukan pada jalur ini.")
    b = b.iloc[0]
    sejenis = p[p.prodi_normal.eq(b.prodi_normal) & p.jenjang.eq(b.jenjang) & p.jalur.eq(jalur)].copy()
    pnl = L.panel()
    riwayat = pnl[pnl.id_prodi.eq(id_prodi) & pnl.jalur.eq(jalur)][["tahun", "peminat", "daya_tampung"]]
    lain = pnl[pnl.id_prodi.isin(set(sejenis.id_prodi) - {id_prodi}) & pnl.jalur.eq(jalur)]
    median = lain.groupby("tahun", as_index=False).peminat.median()
    sejenis[["lon", "lat"]] = [L.koordinat_kampus(r.id_ptn, r.provinsi) for r in sejenis.itertuples()]
    sejenis["kampus"] = sejenis.ptn_nama.str.title()
    data = {k: rapi(v.item() if hasattr(v, "item") else v) for k, v in b.items()}
    data.update({"prodi": b.prodi.title(), "kampus": b.ptn_nama.title(), "nama_baku": b.prodi_normal.title(),
                 "kampus_slug": L.slug(b.ptn_nama.title())})
    return {
        "jurusan": data,
        "riwayat": rekaman(riwayat.sort_values("tahun")),
        "median_kampus_lain": rekaman(median),
        "kampus_lain": rekaman(sejenis[["id_prodi", "id_ptn", "kampus", "provinsi", "peminat_2025",
                                        "daya_tampung_2025", "estimasi", "kategori", "lon", "lat"]]
                               .sort_values("peminat_2025", ascending=False)),
        "ada_asal": jalur == "SNBT",
        "perkiraan_ke_depan": bersih(A.perkiraan_tahun_depan(id_prodi, jalur)),
    }


@lru_cache(maxsize=1)
def _asal() -> pd.DataFrame:
    return pd.read_csv(ASAL)


@app.get("/api/asal/{id_prodi}")
def asal(id_prodi: int):
    a = _asal()
    a = a[a.id_prodi.eq(id_prodi)]
    if a.empty:
        raise HTTPException(404, "Data asal pendaftar hanya tersedia untuk jalur SNBT.")
    b = L.pembanding()
    b = b[b.id_prodi.eq(id_prodi)].iloc[0]
    per_tahun = {}
    for tahun, g in a.groupby("tahun"):
        per_tahun[int(tahun)] = rekaman(g[["nama_prov", "jml_peminat"]].rename(
            columns={"nama_prov": "provinsi", "jml_peminat": "n"}).sort_values("n", ascending=False))
    return {"prodi": b.prodi.title(), "kampus": b.ptn_nama.title(), "provinsi_kampus": b.provinsi, "id_ptn": int(b.id_ptn),
            "tahun": per_tahun}


@app.get("/api/arus")
def arus(asal: str | None = None):
    """Pendaftaran SNBT 2025 menurut provinsi asal pendaftar dan provinsi kampus."""
    a = _asal()
    a = a[a.tahun.eq(2025) & a.nama_prov.ne("Luar Negeri")]
    prov = L.pembanding().drop_duplicates("id_ptn").set_index("id_ptn").provinsi
    a = a.assign(tujuan=a.id_ptn.map(prov)).dropna(subset=["tujuan"])
    if asal is None:
        g = a.groupby("nama_prov", as_index=False).jml_peminat.sum().sort_values("jml_peminat", ascending=False)
        luar = a[a.nama_prov.ne(a.tujuan)].jml_peminat.sum() / a.jml_peminat.sum()
        return {"per_provinsi": rekaman(g.rename(columns={"nama_prov": "provinsi", "jml_peminat": "n"})),
                "porsi_luar_provinsi": float(luar)}
    d = a[a.nama_prov.eq(asal)]
    if d.empty:
        raise HTTPException(404, "Provinsi tidak ditemukan.")
    g = d.groupby("tujuan", as_index=False).jml_peminat.sum().sort_values("jml_peminat", ascending=False)
    return {"asal": asal, "tujuan": rekaman(g.rename(columns={"tujuan": "provinsi", "jml_peminat": "n"})),
            "tetap": float(g[g.tujuan.eq(asal)].jml_peminat.sum() / g.jml_peminat.sum())}


@app.get("/api/jurusan-baru")
def jurusan_baru(jalur: str = Query("SNBT")):
    cek_jalur(jalur)
    d = pd.read_csv(L.DASBOR / "estimasi_prodi_baru_2026.csv")
    d = d[d.jalur.eq(jalur)].sort_values("estimasi", ascending=False).copy()
    d["prodi"], d["kampus"], d["nama_baku"] = d.prodi.str.title(), d.ptn_nama.str.title(), d.prodi_normal.str.title()
    return rekaman(d[["id_prodi", "id_ptn", "kampus", "prodi", "nama_baku", "jenjang", "kelompok_bidang", "rumpun_bidang",
                      "daya_tampung_2026", "estimasi", "batas_bawah", "batas_atas", "ada_sejenis",
                      "rata_sejenis_2025", "jumlah_ptn_sejenis_2025"]])


@app.get("/api/tebak")
def tebak(nama: str, jenjang: str = "S1", jalur: str = "SNBT", id_ptn: int | None = None):
    cek_jalur(jalur)
    if len(nama.strip()) < 2:
        raise HTTPException(400, "Tulis nama jurusan minimal 2 huruf.")
    return L.tebak(nama, jenjang, jalur, id_ptn)


class Rencana(BaseModel):
    id_ptn: int
    nama: str = Field(min_length=3, max_length=120)
    jenjang: str = Field(pattern="^(S1|D3|D4)$")
    jalur: str = Field(pattern="^(SNBP|SNBT)$")
    kursi: int = Field(ge=5, le=1000)
    portofolio: str = "Tidak Ada"
    rumpun: str | None = None


@app.post("/api/perkiraan")
def perkiraan(r: Rencana):
    if r.id_ptn not in set(L.kampus().id_ptn):
        raise HTTPException(404, "Kampus tidak ditemukan.")
    try:
        h = L.perkirakan(r.id_ptn, r.nama, r.jenjang, r.jalur, r.kursi, r.portofolio, r.rumpun)
        h["sinyal"] = A.sinyal_rencana(r.id_ptn, L.normalkan_prodi(r.nama), r.jenjang, r.jalur, h["rumpun"], h["rumpun_label"],
                                       h["estimasi"], r.kursi)
        return bersih(h)
    except ValueError as galat:
        raise HTTPException(422, str(galat)) from galat


@app.get("/api/akurasi")
def akurasi():
    """Hasil bandingkan_model.py (fondasi versi berjalan): uji 2025 semua cara, pilihan K-26, faktor terpenting."""
    h = L.AKAR / "hasil"
    uji = pd.read_csv(h / "uji_perbandingan_model.csv")
    uji = uji.sort_values("MAE").drop_duplicates(["skenario", "nama_model"])
    val = pd.read_csv(h / "validasi_perbandingan_model.csv")
    val = val.sort_values("MAE").drop_duplicates(["skenario", "nama_model"])
    pil = pd.read_csv(h / "perbandingan_model.csv")
    fk = pd.read_csv(h / "faktor_model.csv")
    return {"versi_fondasi": int(pil.versi_fondasi.iloc[0]),
            "hasil": rekaman(uji[["skenario", "nama_model", "target", "MAE", "R2"]]),
            "validasi": rekaman(val[["skenario", "nama_model", "target", "MAE", "R2"]]),
            "dipakai": dict(zip(pil.skenario, pil.nama_model)),
            "pilihan": rekaman(pil[["skenario", "nama_model", "target", "MAE_validasi", "MAE_validasi_baseline", "MAE_uji_2025", "R2_uji_2025"]]),
            "faktor": {sk: rekaman(g.sort_values("peringkat").head(7)[["faktor", "kenaikan_MAE"]]
                                   .rename(columns={"faktor": "fitur", "kenaikan_MAE": "nilai"}))
                       for sk, g in fk.groupby("skenario")}}


@app.get("/api/tren")
def tren(jalur: str = Query("SNBT"), jenjang: str | None = Query("S1"), bidang: str | None = None,
         minimal: int = Query(1000, ge=0, le=100000), rumpun: str | None = None):
    cek_jalur(jalur)
    return bersih(A.tren(jalur, jenjang or None, bidang or None, minimal, rumpun or None))


@app.get("/api/banding")
def banding(kampus: str = Query(..., description="id_ptn dipisah koma; yang pertama adalah kampus Anda"),
            jalur: str = Query("SNBT")):
    cek_jalur(jalur)
    try:
        ids = list(dict.fromkeys(int(x) for x in kampus.split(",") if x.strip()))
    except ValueError as galat:
        raise HTTPException(400, "Daftar kampus tidak sah.") from galat
    if not 2 <= len(ids) <= 6:
        raise HTTPException(400, "Pilih kampus Anda dan 1 sampai 5 pesaing.")
    return bersih(A.banding(ids, jalur))


@app.get("/api/banding-jurusan/{id_prodi}")
def banding_jurusan(id_prodi: int, jalur: str = Query("SNBT"), pesaing: str | None = None):
    cek_jalur(jalur)
    try:
        ids = None if pesaing is None else [int(x) for x in pesaing.split(",") if x.strip()]
    except ValueError as galat:
        raise HTTPException(400, "Daftar pesaing tidak sah.") from galat
    hasil = A.banding_jurusan(id_prodi, jalur, ids)
    if hasil is None:
        raise HTTPException(404, "Jurusan ini tidak dibuka pada jalur tersebut.")
    return bersih(hasil)


@app.get("/api/pasar/{id_prodi}")
def pasar(id_prodi: int):
    hasil = A.pasar(id_prodi)
    if hasil is None:
        raise HTTPException(404, "Data asal pendaftar hanya tersedia untuk jurusan SNBT 2025.")
    return {**hasil, "per_provinsi": rekaman(pd.DataFrame(hasil["per_provinsi"]))}


@app.get("/api/peta")
def peta():
    geo, titik = L.peta()
    return {"geojson": geo, "titik": rekaman(titik.reset_index())}


# --------------------------------------------------------------------------
# Tampilan hasil build (produksi). Saat pengembangan, Vite menyajikan tampilan sendiri.
if DIST.exists():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.get("/{jalur_url:path}")
    def tampilan(jalur_url: str):
        berkas = DIST / jalur_url
        if jalur_url and berkas.is_file():
            return FileResponse(berkas)
        return FileResponse(DIST / "index.html")
