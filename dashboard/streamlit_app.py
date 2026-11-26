"""Atlas Peminat PTN: dasbor publik estimasi peminat program studi SNPMB.

Aplikasi hanya membaca data jadi. Panel dibangun oleh skrip resmi kelompok
(src/ambil_data_snpmb.py) dari snapshot mentah; angka pembanding dan estimasi
prodi baru dihitung oleh scripts/siapkan_dasbor.py (K-27, K-28). Tidak ada
model yang dilatih saat aplikasi dibuka. Bahasa tampilan sengaja bahasa awam:
"jurusan" untuk program studi, "lebih ramai/sepi dari biasanya" untuk kategori
angka pembanding, "tebakan" untuk estimasi model.
"""
from __future__ import annotations

import base64
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import pydeck as pdk
import streamlit as st

AKAR = Path(__file__).resolve().parents[1]
PANEL = AKAR / "data/olahan/snpmb_panel.csv"
ASAL = AKAR / "data/olahan/peminat_provinsi_snbt.csv"
DASBOR = AKAR / "hasil/dasbor"

TINTA, TINTA_2, TARUM, INDIGO, KUNYIT = "#17233A", "#4B5868", "#2B3A8C", "#4656B0", "#B57C08"
# Peta dasar berwarna tanpa label: laut biru dan daratan krem agar pulau jelas terlihat.
PETA_DASAR = "https://basemaps.cartocdn.com/gl/voyager-nolabels-gl-style/style.json"
RGB_TARUM, RGB_INDIGO, RGB_KUNYIT = [43, 58, 140], [70, 86, 176], [181, 124, 8]
# Kategori angka pembanding (K-27) dalam bahasa awam.
KATEGORI = {"Di atas wajar": "Lebih ramai dari biasanya", "Wajar": "Sesuai perkiraan",
            "Di bawah wajar": "Lebih sepi dari biasanya"}
WARNA = {"Di atas wajar": "#2F5FA7", "Wajar": "#7A8592", "Di bawah wajar": "#C26A1A"}
KELAS = {"Di atas wajar": "atas", "Wajar": "wajar", "Di bawah wajar": "bawah"}
JALUR = {"SNBT": "SNBT (ujian tulis)", "SNBP": "SNBP (nilai rapor)"}


# --------------------------------------------------------------------------
# Data
# --------------------------------------------------------------------------
@st.cache_resource(show_spinner="Menyiapkan data kampus…")
def siapkan_panel() -> Path:
    if PANEL.exists() and ASAL.exists():
        return PANEL
    # Streamlit Cloud tidak membawa data/olahan (diabaikan Git): bangun dari
    # snapshot mentah dengan skrip resmi, tanpa unduhan ulang.
    for nama in ("mentah_snbp.json", "mentah_snbt.json"):
        if not (AKAR / "data/mentah" / nama).is_file():
            raise FileNotFoundError(f"Snapshot {nama} tidak ada. Pulihkan data/mentah dari repo kelompok.")
    proses = subprocess.run([sys.executable, "-X", "utf8", str(AKAR / "src/ambil_data_snpmb.py")],
                            cwd=AKAR, capture_output=True, text=True, encoding="utf-8", timeout=300, check=False)
    if proses.returncode != 0 or not PANEL.is_file():
        raise RuntimeError(f"Skrip data gagal (kode {proses.returncode}). {proses.stderr[-2000:]}")
    return PANEL


@st.cache_data(show_spinner=False)
def panel() -> pd.DataFrame:
    d = pd.read_csv(siapkan_panel())
    d = d[d.is_fakultas.eq(0)].dropna(subset=["tahun", "peminat"]).copy()
    d["tahun"] = d.tahun.astype(int)
    return d


@st.cache_data(show_spinner=False)
def pembanding() -> pd.DataFrame:
    d = pd.read_csv(DASBOR / "angka_pembanding_2025.csv")
    d["label"] = d.prodi.str.title() + " (" + d.jenjang + "), " + d.ptn_nama.str.title()
    d["per_kursi"] = d.peminat_2025 / d.daya_tampung_2025.where(d.daya_tampung_2025 > 0)
    return d


@st.cache_data(show_spinner=False)
def prodi_baru() -> pd.DataFrame:
    return pd.read_csv(DASBOR / "estimasi_prodi_baru_2026.csv")


@st.cache_data(show_spinner=False)
def asal() -> pd.DataFrame:
    siapkan_panel()
    return pd.read_csv(ASAL)


@st.cache_data(show_spinner=False)
def arus_2025() -> pd.DataFrame:
    """Pendaftaran SNBT 2025 menurut provinsi asal pendaftar dan provinsi kampus."""
    a = asal()
    a = a[a.tahun.eq(2025) & a.nama_prov.ne("Luar Negeri")]
    provinsi = pembanding().drop_duplicates("id_ptn").set_index("id_ptn").provinsi
    a = a.assign(tujuan=a.id_ptn.map(provinsi)).dropna(subset=["tujuan"])
    return a.groupby(["nama_prov", "tujuan"], as_index=False).jml_peminat.sum()


@st.cache_data(show_spinner=False)
def peta() -> tuple[dict, pd.DataFrame]:
    geo = json.loads((DASBOR / "provinsi.geojson").read_text(encoding="utf-8"))
    titik = pd.read_csv(DASBOR / "provinsi_titik.csv").set_index("provinsi")
    return geo, titik


@st.cache_data(show_spinner=False)
def evaluasi() -> pd.DataFrame:
    e = pd.read_csv(AKAR / "hasil/evaluasi.csv")
    return e[e.versi_fondasi.eq(e.versi_fondasi.max()) & e.jalur.eq("gabungan")]


# --------------------------------------------------------------------------
# Bantuan tampilan
# --------------------------------------------------------------------------
def angka(n: float) -> str:
    return f"{n:,.0f}".replace(",", ".")


def ringkas(n: float) -> str:
    """407569 -> '408 rb' untuk label peta."""
    return f"{n / 1000:,.0f} rb".replace(",", ".") if n >= 10000 else angka(n)


RIBUAN = "replace(format(datum.value, ','), regexp(',', 'g'), '.')"


def sumbu(judul: str | None, **lain) -> alt.Axis:
    return alt.Axis(title=judul, labelExpr=RIBUAN, **lain)


@alt.theme.register("atlas", enable=True)
def tema_altair() -> alt.theme.ThemeConfig:
    return {"config": {
        "font": "Plus Jakarta Sans", "background": "transparent", "view": {"stroke": None},
        "axis": {"labelColor": TINTA_2, "titleColor": TINTA_2, "gridColor": "#E3E8ED", "domain": False,
                 "tickColor": "#E3E8ED", "labelFontSize": 13, "titleFontSize": 12, "titleFontWeight": 500},
        "legend": {"labelColor": TINTA, "titleColor": TINTA_2, "orient": "bottom", "labelFontSize": 13},
    }}


def lencana(kategori: str) -> str:
    return f'<span class="lencana {KELAS[kategori]}"><i></i>{KATEGORI[kategori]}</span>'


def gambar(svg: str, kelas: str = "", alt: str = "") -> str:
    """SVG sebagai <img> data URI: st.html membuang tag <svg> langsung, tetapi mengizinkan <img>."""
    if "xmlns" not in svg:
        svg = svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
    data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f'<img class="{kelas}" src="data:image/svg+xml;base64,{data}" alt="{alt}">'


ORANG = gambar('<svg viewBox="0 0 20 28"><circle cx="10" cy="6" r="5" fill="#4656B0"/>'
               '<path d="M2 27v-8a8 8 0 0 1 16 0v8z" fill="#4656B0"/></svg>', "orang-ikon")
KURSI = gambar('<svg viewBox="0 0 28 28" fill="#B57C08"><rect x="5" y="3" width="18" height="12" rx="3"/>'
               '<rect x="3" y="15" width="22" height="4" rx="2"/><rect x="5" y="19" width="3" height="8" rx="1"/>'
               '<rect x="20" y="19" width="3" height="8" rx="1"/></svg>', "kursi-ikon", "kursi")


def piktogram(per_kursi: float, keterangan: str) -> str:
    """Satu kursi dan deretan orang: berapa pendaftar untuk setiap kursi."""
    n = max(1, int(round(per_kursi)))
    tampil = min(n, 24)
    sisa = f'<b class="sisa">+{angka(n - tampil)}</b>' if n > tampil else ""
    return (f'<div class="pikto"><div class="pikto-gambar"><span class="kursi">{KURSI}</span>'
            f'<span class="orang">{ORANG * tampil}{sisa}</span></div>'
            f'<p><b>{angka(n)} pendaftar</b> {keterangan}</p></div>')


def pengukur(nyata: float, tebak: float, bawah: float, atas: float, label_nyata: str) -> str:
    """Bar 'biasanya' (rentang perkiraan) dengan penanda angka sebenarnya."""
    maks = max(atas, nyata) * 1.12
    pos = lambda x: f"{100 * x / maks:.1f}%"  # noqa: E731
    return f"""<div class="pengukur">
      <div class="trek"><div class="pita" style="left:{pos(bawah)};width:{100 * (atas - bawah) / maks:.1f}%"></div>
        <div class="tebak" style="left:{pos(tebak)}"></div>
        <div class="nyata" style="left:{pos(nyata)}"><span>{label_nyata}: {angka(nyata)}</span></div></div>
      <div class="kunci"><span><i class="k-pita"></i>Biasanya {angka(bawah)}–{angka(atas)} orang</span>
        <span><i class="k-tebak"></i>Tebakan: {angka(tebak)}</span></div></div>"""


def geser(id_ptn: int, lon: float, lat: float, jari: float = 0.45) -> tuple[float, float]:
    """Titik kampus di sekitar titik tengah provinsinya (lokasi kampus tidak ada di data)."""
    h = int(hashlib.md5(str(id_ptn).encode()).hexdigest()[:8], 16)
    sudut, r = (h % 360) * np.pi / 180, jari * (0.35 + (h // 360 % 65) / 100)
    return lon + r * np.cos(sudut), lat + r * np.sin(sudut)


def label_peta(d: pd.DataFrame, ukuran: int = 13) -> pdk.Layer:
    """Tulisan berlatar putih langsung di peta (kolom lon, lat, label)."""
    return pdk.Layer("TextLayer", d, get_position=["lon", "lat"], get_text="label", get_size=ukuran,
                     get_color=[23, 35, 58, 255], background=True, get_background_color=[255, 255, 255, 240], background_padding=[6, 3, 6, 3])


def pandangan(bujur: list[float], lintang: list[float], lebar_px: int = 480) -> dict:
    """Titik tengah dan zoom yang memuat semua titik, dengan ruang di tepi."""
    rentang = max(max(bujur) - min(bujur), (max(lintang) - min(lintang)) * 1.6, 6.0) * 1.35
    zoom = float(np.clip(np.log2(360 * lebar_px / (512 * rentang)), 3.0, 6.0))  # deck.gl: dunia 512 px pada zoom 0
    return {"bujur": (max(bujur) + min(bujur)) / 2, "lintang": (max(lintang) + min(lintang)) / 2, "zoom": zoom}


def penanda(lon: float, lat: float) -> pdk.Layer:
    """Lingkaran kuning untuk provinsi asal atau provinsi kampus (tanpa teks agar tidak menimpa nomor)."""
    return pdk.Layer("ScatterplotLayer", pd.DataFrame({"lon": [lon], "lat": [lat]}), get_position=["lon", "lat"],
                     get_radius=1, radius_min_pixels=9, radius_max_pixels=9, get_fill_color=RGB_KUNYIT + [255],
                     get_line_color=[255, 255, 255, 255], stroked=True, line_width_min_pixels=3)


def deck(lapisan: list, tinggi: int = 520, tooltip: dict | None = None, zoom: float = 3.85,
         bujur: float = 118.0, lintang: float = -2.4) -> None:
    geo, _ = peta()
    batas = pdk.Layer("GeoJsonLayer", geo, stroked=True, filled=False, get_line_color=[255, 255, 255, 200],
                      line_width_min_pixels=0.8, pickable=False)
    st.pydeck_chart(pdk.Deck(layers=lapisan + [batas] if lapisan and lapisan[0].type == "GeoJsonLayer" else [batas] + lapisan,
                             map_provider="carto", map_style=PETA_DASAR, tooltip=tooltip,
                             initial_view_state=pdk.ViewState(longitude=bujur, latitude=lintang, zoom=zoom)),
                    height=tinggi, width="stretch")


def peta_warna(nilai: pd.Series, rgb: list[int]) -> dict:
    """GeoJSON provinsi berwarna menurut nilai (semakin banyak, semakin pekat)."""
    geo, _ = peta()
    maks = max(float(nilai.max()), 1.0)
    fitur = []
    for ft in geo["features"]:
        n = float(nilai.get(ft["properties"]["provinsi"], 0))
        warna = rgb + [int(30 + 200 * np.sqrt(n / maks))] if n > 0 else [0, 0, 0, 0]
        fitur.append({**ft, "properties": {**ft["properties"], "warna": warna,
                                           "teks": f'{ft["properties"]["provinsi"]}: {angka(n)} pendaftaran'}})
    return {"type": "FeatureCollection", "features": fitur}


def lapisan_warna(geo_warna: dict) -> pdk.Layer:
    return pdk.Layer("GeoJsonLayer", geo_warna, stroked=False, filled=True, get_fill_color="properties.warna",
                     pickable=True, auto_highlight=True)


# --------------------------------------------------------------------------
# Halaman: Beranda
# --------------------------------------------------------------------------
ILUSTRASI = """<svg class="ilustrasi" viewBox="0 0 420 300" role="img" aria-label="Calon mahasiswa dari berbagai daerah menuju kampus">
  <ellipse cx="225" cy="262" rx="185" ry="22" fill="#DCE6F0"/>
  <circle cx="300" cy="70" r="44" fill="#F3E3B6"/>
  <path d="M40 230 C 110 200, 150 245, 205 215" stroke="#B57C08" stroke-width="3" stroke-dasharray="2 9" stroke-linecap="round" fill="none"/>
  <path d="M60 120 C 120 120, 150 170, 205 190" stroke="#B57C08" stroke-width="3" stroke-dasharray="2 9" stroke-linecap="round" fill="none"/>
  <path d="M395 140 C 360 150, 350 190, 330 205" stroke="#B57C08" stroke-width="3" stroke-dasharray="2 9" stroke-linecap="round" fill="none"/>
  <g transform="translate(200 105)">
    <rect x="0" y="62" width="150" height="88" rx="3" fill="#FFFFFF" stroke="#2B3A8C" stroke-width="3"/>
    <path d="M-10 64 L75 18 L160 64 Z" fill="#2B3A8C"/>
    <rect x="18" y="78" width="12" height="62" rx="2" fill="#4656B0"/><rect x="46" y="78" width="12" height="62" rx="2" fill="#4656B0"/>
    <rect x="92" y="78" width="12" height="62" rx="2" fill="#4656B0"/><rect x="120" y="78" width="12" height="62" rx="2" fill="#4656B0"/>
    <rect x="64" y="104" width="22" height="46" rx="11" fill="#2B3A8C"/>
    <rect x="-12" y="150" width="174" height="10" rx="3" fill="#2B3A8C"/>
    <line x1="75" y1="18" x2="75" y2="-14" stroke="#17233A" stroke-width="3"/>
    <path d="M75 -14 L102 -6 L75 2 Z" fill="#B57C08"/>
    <circle cx="75" cy="44" r="9" fill="#F3E3B6"/>
  </g>
  <g fill="#2B3A8C"><circle cx="40" cy="214" r="9"/><path d="M28 252v-16a12 12 0 0 1 24 0v16z"/></g>
  <g fill="#B57C08"><circle cx="64" cy="104" r="9"/><path d="M52 142v-16a12 12 0 0 1 24 0v16z"/></g>
  <g fill="#4656B0"><circle cx="392" cy="124" r="9"/><path d="M380 162v-16a12 12 0 0 1 24 0v16z"/></g>
  <g transform="translate(128 52) rotate(-12)"><path d="M0 14 L30 0 L60 14 L30 28 Z" fill="#17233A"/>
    <path d="M14 20 v12 c10 8 22 8 32 0 v-12 l-16 8 z" fill="#17233A"/><line x1="56" y1="16" x2="56" y2="34" stroke="#B57C08" stroke-width="3"/></g>
</svg>"""


def kartu(ikon: str, judul: str, isi: str) -> str:
    return f'<div class="kartu"><div class="kartu-ikon">{gambar(ikon)}</div><h3>{judul}</h3><p>{isi}</p></div>'


IKON_CARI = '<svg viewBox="0 0 48 48"><circle cx="21" cy="21" r="12" fill="none" stroke="#2B3A8C" stroke-width="5"/><path d="M30 30 L41 41" stroke="#2B3A8C" stroke-width="6" stroke-linecap="round"/></svg>'
IKON_PETA = '<svg viewBox="0 0 48 48"><path d="M24 44 C 24 44 9 28 9 18 a15 15 0 0 1 30 0 c0 10-15 26-15 26z" fill="#2B3A8C"/><circle cx="24" cy="18" r="6" fill="#fff"/></svg>'
IKON_BARU = '<svg viewBox="0 0 48 48"><path d="M24 4 l5 13 h14 l-11 8 4 14 -12-8 -12 8 4-14 -11-8 h14z" fill="#B57C08"/></svg>'


def beranda():
    data = pembanding()
    kiri, kanan = st.columns([1.15, 1], vertical_alignment="center", gap="large")
    with kiri:
        st.html('<h1 class="judul-atlas">Seberapa ramai jurusan incaranmu?</h1>')
        st.html(f'<p class="pengantar">Lihat berapa orang yang mendaftar ke {angka(data.id_prodi.nunique())} jurusan '
                f'di {data.id_ptn.nunique()} kampus negeri pada SNBP dan SNBT 2025, lalu bandingkan dengan jurusan '
                'yang sama di kampus lain.</p>')
        a, b = st.columns(2)
        a.page_link(HAL["cek"], label="Cek jurusan sekarang", icon=":material/search:")
        b.page_link(HAL["baru"], label="Lihat jurusan baru 2026", icon=":material/auto_awesome:")
    with kanan:
        st.html(gambar(ILUSTRASI, "ilustrasi", "Calon mahasiswa dari berbagai daerah menuju kampus"))

    st.html('<h2 class="judul-bagian">Yang bisa kamu lakukan di sini</h2>')
    for kolom, ikon, judul, isi, hal, tautan in zip(
        st.columns(3, gap="medium"), (IKON_CARI, IKON_PETA, IKON_BARU),
        ("Cek satu jurusan", "Lihat asal pendaftar", "Intip jurusan baru"),
        ("Berapa pendaftarnya, berapa orang berebut satu kursi, dan apakah lebih ramai dari jurusan yang sama di kampus lain.",
         "Dari provinsi mana saja pendaftar sebuah jurusan datang, lengkap di peta.",
         "Perkiraan jumlah pendaftar untuk 386 jurusan yang baru dibuka tahun 2026."),
        (HAL["cek"], HAL["asal"], HAL["baru"]), ("Mulai cek", "Buka peta", "Lihat daftarnya")):
        with kolom:
            st.html(kartu(ikon, judul, isi))
            st.page_link(hal, label=tautan, icon=":material/arrow_forward:")

    snbt = data[data.jalur.eq("SNBT")]
    padat = snbt.nlargest(1, "per_kursi").iloc[0]
    ramai = snbt.nlargest(1, "peminat_2025").iloc[0]
    arus = arus_2025()
    luar = arus[arus.nama_prov.ne(arus.tujuan)].jml_peminat.sum() / arus.jml_peminat.sum()
    st.html(f"""<h2 class="judul-bagian">Tahukah kamu?</h2><div class="fakta-baris">
      <div class="fakta-kotak"><b>{angka(padat.per_kursi)} orang</b><span>berebut <u>satu</u> kursi
        {padat.prodi.title()} di {padat.ptn_nama.title()} (SNBT 2025).</span></div>
      <div class="fakta-kotak"><b>{angka(ramai.peminat_2025)} pendaftar</b><span>memilih {ramai.prodi.title()}
        di {ramai.ptn_nama.title()}, jurusan paling ramai di SNBT 2025.</span></div>
      <div class="fakta-kotak"><b>1 dari {round(1 / luar)}</b><span>pendaftaran SNBT 2025 menuju kampus di luar
        provinsi asal pendaftarnya.</span></div></div>""")

    st.html('<h2 class="judul-bagian">Ke mana pendaftar dari provinsimu?</h2>')
    _, titik = peta()
    pilihan = ["Seluruh Indonesia"] + sorted(arus.nama_prov.unique())
    asal_pilih = st.selectbox("Pilih provinsi asal", pilihan, index=0, key="provinsi_beranda",
                              help="Data SNBT 2025. Satu orang bisa mendaftar ke lebih dari satu jurusan, jadi angka ini menghitung pendaftaran.")
    if asal_pilih == "Seluruh Indonesia":
        per_prov = arus.groupby("nama_prov").jml_peminat.sum().sort_values(ascending=False)
        teratas = per_prov.head(5).reset_index()
        teratas["lon"], teratas["lat"] = teratas.nama_prov.map(titik.lon), teratas.nama_prov.map(titik.lat)
        teratas["label"] = (teratas.index + 1).astype(str)
        kiri, kanan = st.columns([2.3, 1], gap="large")
        with kiri:
            deck([lapisan_warna(peta_warna(per_prov, RGB_TARUM)), label_peta(teratas, 15)], tinggi=480,
                 tooltip={"text": "{teks}"}, **pandangan(titik.lon.tolist(), titik.lat.tolist()))
        with kanan:
            st.html('<p class="kecil">Warna makin gelap berarti makin banyak pendaftaran SNBT 2025 yang berasal dari '
                    'provinsi itu. Nomor di peta sama dengan nomor di daftar. Pilih provinsi di atas untuk melihat '
                    'ke mana saja mereka mendaftar.</p>')
            st.altair_chart(batang_provinsi(per_prov.head(5), "Pendaftaran", bernomor=True), width="stretch")
        return

    dari = arus[arus.nama_prov.eq(asal_pilih)]
    total = dari.jml_peminat.sum()
    tetap = dari[dari.tujuan.eq(asal_pilih)].jml_peminat.sum()
    keluar = dari[dari.tujuan.ne(asal_pilih)].nlargest(5, "jml_peminat").copy()
    keluar["lon"], keluar["lat"] = keluar.tujuan.map(titik.lon), keluar.tujuan.map(titik.lat)
    keluar["lon0"], keluar["lat0"] = titik.lon[asal_pilih], titik.lat[asal_pilih]
    keluar["lebar"] = 1.2 + 3.5 * np.sqrt(keluar.jml_peminat / keluar.jml_peminat.max())
    keluar["teks"] = asal_pilih + " ke " + keluar.tujuan + ": " + keluar.jml_peminat.map(angka) + " pendaftaran"
    keluar = keluar.reset_index(drop=True)
    keluar["label"] = (keluar.index + 1).astype(str)
    kiri, kanan = st.columns([2.3, 1], gap="large")
    with kiri:
        deck([lapisan_warna(peta_warna(dari.set_index("tujuan").jml_peminat, RGB_INDIGO)),
              pdk.Layer("ArcLayer", keluar, get_source_position=["lon0", "lat0"], get_target_position=["lon", "lat"],
                        get_source_color=RGB_KUNYIT + [230], get_target_color=RGB_TARUM + [240], get_width="lebar",
                        get_height=0.5, pickable=True),
              penanda(titik.lon[asal_pilih], titik.lat[asal_pilih]), label_peta(keluar, 15)],
             tinggi=480, tooltip={"text": "{teks}"},
             **pandangan(keluar.lon.tolist() + [titik.lon[asal_pilih]], keluar.lat.tolist() + [titik.lat[asal_pilih]]))
    with kanan:
        st.html(f'<div class="fakta"><b>{tetap / total:.0%}</b><small>pendaftaran dari {asal_pilih} tetap memilih kampus '
                f'di {asal_pilih} sendiri.</small></div>')
        st.html('<p class="kecil">Lima tujuan terbanyak di luar provinsi asal. Nomor sama dengan nomor di peta; '
                'garis berawal dari titik kuning, yaitu provinsi asal.</p>')
        st.altair_chart(batang_provinsi(keluar.set_index("tujuan").jml_peminat, "Pendaftaran", bernomor=True),
                        width="stretch")


def batang_provinsi(nilai: pd.Series, judul: str, bernomor: bool = False) -> alt.Chart:
    d = nilai.rename("n").rename_axis("Provinsi").reset_index()
    if bernomor:
        d["Provinsi"] = (d.index + 1).astype(str) + ". " + d.Provinsi
    d["teks"] = d.n.map(angka)
    dasar = alt.Chart(d).encode(y=alt.Y("Provinsi:N", sort="-x", title=None, axis=alt.Axis(labelLimit=150)))
    return (dasar.mark_bar(color=TARUM, cornerRadiusEnd=3).encode(
                x=alt.X("n:Q", axis=None), tooltip=[alt.Tooltip("Provinsi:N"), alt.Tooltip("teks:N", title=judul)])
            + dasar.mark_text(align="left", dx=4, color=TINTA, fontSize=12).encode(x="n:Q", text="teks:N")
            ).properties(height=alt.Step(26))


# --------------------------------------------------------------------------
# Halaman: Cek jurusan
# --------------------------------------------------------------------------
CONTOH = [("KEDOKTERAN", "UNIVERSITAS INDONESIA", "Kedokteran UI"),
          ("INFORMATIKA", "INSTITUT TEKNOLOGI SEPULUH NOPEMBER", "Informatika ITS"),
          ("HUKUM", "UNIVERSITAS ANDALAS", "Hukum Unand")]


def pilih_jalur(kunci: str) -> str:
    return st.segmented_control("Jalur masuk", list(JALUR), format_func=JALUR.get, default="SNBT",
                                required=True, key=kunci)


def kalimat_vonis(b) -> str:
    persen = abs(b.selisih_persen)
    arah = "lebih banyak" if b.peminat_2025 >= b.estimasi else "lebih sedikit"
    akhir = {"Di atas wajar": "Angka ini melewati batas atas, jadi jurusan ini <b>lebih ramai dari biasanya</b>.",
             "Wajar": "Angka ini masih di dalam kisaran biasanya, jadi tergolong <b>wajar</b>.",
             "Di bawah wajar": "Angka ini di bawah batas bawah, jadi jurusan ini <b>lebih sepi dari biasanya</b>."}[b.kategori]
    dasar = (f"jurusan yang sama di {int(b.jumlah_ptn_sejenis_2024)} kampus negeri lain"
             if b.dasar == "tanpa_riwayat_sendiri" else "jurusan dengan ciri serupa (belum ada jurusan yang sama di kampus lain)")
    return (f"Berdasarkan {dasar}, jurusan seperti ini biasanya diminati sekitar <b>{angka(b.estimasi)} orang</b>. "
            f"Kenyataannya {angka(b.peminat_2025)} orang, {persen:.0f}% {arah} dari tebakan. {akhir}")


def cek_prodi():
    st.html('<h1 class="judul-halaman">Cek jurusan</h1>')
    st.write("Ketik nama jurusan atau kampus. Kami tunjukkan berapa orang yang mendaftar tahun 2025, "
             "dan apakah angka itu ramai atau sepi dibanding jurusan yang sama di kampus negeri lain.")
    data = pembanding()
    kiri, kanan = st.columns([1.7, 3], vertical_alignment="bottom")
    with kiri:
        jalur = pilih_jalur("jalur_cek")
    d = data[data.jalur.eq(jalur)].sort_values("label")
    kunci = f"prodi_cek_{jalur}"
    with kanan:
        label = st.selectbox("Jurusan dan kampus", d.label.tolist(), index=None, key=kunci,
                             placeholder="Contoh: Informatika, atau Universitas Andalas")
    if label is None:
        st.write("Belum tahu mau cek apa? Coba salah satu ini:")
        for k, (prodi, ptn, nama) in zip(st.columns(len(CONTOH)), CONTOH):
            cocok = d[d.prodi_normal.eq(prodi) & d.ptn_nama.eq(ptn) & d.jenjang.eq("S1")]
            if not cocok.empty:
                k.button(nama, width="stretch", key=f"contoh_{prodi}_{jalur}", icon=":material/school:",
                         on_click=st.session_state.__setitem__, args=(kunci, cocok.label.iloc[0]))
        return

    b = d[d.label.eq(label)].iloc[0]
    sejenis = d[d.prodi_normal.eq(b.prodi_normal) & d.jenjang.eq(b.jenjang)]
    st.html(f"""<div class="vonis">
      <p class="prodi">{b.prodi.title()} ({b.jenjang}), {b.ptn_nama.title()}, {JALUR[jalur]} 2025</p>
      <div class="vonis-atas"><p class="besar">{angka(b.peminat_2025)} <small>pendaftar</small></p>{lencana(b.kategori)}</div>
      <p class="kalimat">{kalimat_vonis(b)}</p>
      {pengukur(b.peminat_2025, b.estimasi, b.batas_bawah, b.batas_atas, "Pendaftar 2025")}</div>""")

    c1, c2 = st.columns(2, gap="large")
    with c1:
        if pd.notna(b.per_kursi):
            st.html(piktogram(b.per_kursi, f"berebut satu kursi. Ada {angka(b.daya_tampung_2025)} kursi untuk jurusan ini."))
    with c2:
        st.html(f'<div class="peringkat"><span class="medali">#{int(b.peringkat_sejenis)}</span><p>Peringkat ke-'
                f'{int(b.peringkat_sejenis)} dari <b>{int(b.n_sejenis_2025)} kampus negeri</b> yang membuka jurusan '
                f'{b.prodi_normal.title()} ({b.jenjang}) di {jalur}, diurutkan dari pendaftar terbanyak.</p></div>')

    st.html('<h2 class="judul-bagian">Dibanding kampus lain</h2>')
    st.altair_chart(grafik_peringkat(b, sejenis), width="stretch")
    st.html('<h2 class="judul-bagian">Naik turun pendaftar 2021–2025</h2>')
    st.altair_chart(grafik_riwayat(b, panel(), set(sejenis.id_prodi)), width="stretch")

    st.html('<h2 class="judul-bagian">Kampus lain yang membuka jurusan ini</h2>')
    st.html('<div class="legenda">' + "".join(f'<span class="lencana {KELAS[k]}"><i></i>{v}</span>' for k, v in KATEGORI.items())
            + '<span class="lencana pilih"><i></i>Kampus yang kamu pilih</span></div>')
    _, titik = peta()
    s = sejenis.copy()
    s[["lon", "lat"]] = [geser(r.id_ptn, titik.lon[r.provinsi], titik.lat[r.provinsi]) for r in s.itertuples()]
    s["warna"] = s.kategori.map(lambda k: [int(WARNA[k][i:i + 2], 16) for i in (1, 3, 5)] + [225])
    s["r"] = np.sqrt(s.peminat_2025) * 1900
    s["teks"] = s.ptn_nama.str.title() + ": " + s.peminat_2025.map(angka) + " pendaftar, " + s.kategori.map(KATEGORI).str.lower()
    dipilih = s[s.id_prodi.eq(b.id_prodi)].assign(label=b.ptn_nama.title())
    dipilih["lat"] = dipilih.lat + 0.9
    deck([pdk.Layer("ScatterplotLayer", s, get_position=["lon", "lat"], get_radius="r", radius_min_pixels=4,
                    radius_max_pixels=20, get_fill_color="warna", get_line_color=[255, 255, 255, 255],
                    stroked=True, line_width_min_pixels=1, pickable=True),
          pdk.Layer("ScatterplotLayer", s[s.id_prodi.eq(b.id_prodi)], get_position=["lon", "lat"], get_radius="r",
                    radius_min_pixels=8, radius_max_pixels=24, filled=False, stroked=True,
                    get_line_color=[23, 35, 58, 255], line_width_min_pixels=3),
          label_peta(dipilih)], tinggi=440, tooltip={"text": "{teks}"})
    st.caption("Ukuran lingkaran mengikuti jumlah pendaftar. Kampus digambar di sekitar provinsinya, bukan di alamat persisnya.")
    with st.expander("Lihat tabel semua kampus"):
        t = sejenis.sort_values("peminat_2025", ascending=False).assign(
            Kampus=lambda x: x.ptn_nama.str.title(), Keterangan=lambda x: x.kategori.map(KATEGORI))
        st.dataframe(t[["Kampus", "provinsi", "peminat_2025", "daya_tampung_2025", "estimasi", "Keterangan"]],
                     hide_index=True, width="stretch", column_config={
                         "provinsi": "Provinsi", "peminat_2025": st.column_config.NumberColumn("Pendaftar 2025", format="%d"),
                         "daya_tampung_2025": st.column_config.NumberColumn("Kursi", format="%d"),
                         "estimasi": st.column_config.NumberColumn("Biasanya sekitar", format="%d")})
    with st.expander("Dari mana angka \"biasanya\" ini?"):
        st.markdown("Komputer mempelajari pola pendaftar di seluruh kampus negeri 2021–2025: jenjang, bidang ilmu, jumlah "
                    "kursi, letak kampus, dan ramainya jurusan yang sama di kampus lain tahun sebelumnya. Riwayat jurusan "
                    "yang sedang dicek sengaja **tidak** dipakai, supaya perbandingannya adil. Kisaran \"biasanya\" dibuat "
                    "cukup lebar sehingga 8 dari 10 jurusan memang jatuh di dalamnya. Lebih ramai atau lebih sepi dari "
                    "biasanya **bukan** penilaian mutu jurusan.")


def grafik_peringkat(b, sejenis: pd.DataFrame) -> alt.Chart:
    """10 kampus teratas (ditambah kampus terpilih bila di luar 10 besar), dengan nama kampus."""
    urut = sejenis.sort_values("peminat_2025", ascending=False).reset_index(drop=True)
    urut["no"] = np.arange(1, len(urut) + 1)
    tampil = urut.head(10)
    if b.id_prodi not in set(tampil.id_prodi):
        tampil = pd.concat([tampil, urut[urut.id_prodi.eq(b.id_prodi)]])
    tampil = tampil.assign(Kampus=lambda x: x.no.astype(str) + ". " + x.ptn_nama.str.title(),
                           dipilih=lambda x: x.id_prodi.eq(b.id_prodi), teks=lambda x: x.peminat_2025.map(angka))
    dasar = alt.Chart(tampil).encode(y=alt.Y("Kampus:N", sort=tampil.Kampus.tolist(), title=None,
                                             axis=alt.Axis(labelLimit=320)))
    return (dasar.mark_bar(cornerRadiusEnd=3).encode(
                x=alt.X("peminat_2025:Q", axis=None),
                color=alt.condition("datum.dipilih", alt.value(TARUM), alt.value("#C3CCD6")),
                tooltip=[alt.Tooltip("Kampus:N"), alt.Tooltip("teks:N", title="Pendaftar 2025")])
            + dasar.mark_text(align="left", dx=5, color=TINTA, fontSize=12).encode(x="peminat_2025:Q", text="teks:N")
            ).properties(height=alt.Step(28))


def grafik_riwayat(b, p: pd.DataFrame, kunci_sejenis: set) -> alt.Chart:
    sendiri = p[p.id_prodi.eq(b.id_prodi) & p.jalur.eq(b.jalur)][["tahun", "peminat"]]
    sendiri = sendiri.assign(Seri=f"{b.prodi.title()} {b.ptn_nama.title()}")
    sej = p[p.id_prodi.isin(kunci_sejenis) & p.jalur.eq(b.jalur) & p.id_prodi.ne(b.id_prodi)]
    tengah = sej.groupby("tahun", as_index=False).peminat.median().assign(Seri="Kampus lain pada umumnya")
    d = pd.concat([sendiri, tengah]).assign(teks=lambda x: x.peminat.map(angka))
    seri = d.Seri.unique().tolist()
    return alt.Chart(d).mark_line(point=alt.OverlayMarkDef(size=70, filled=True), strokeWidth=3).encode(
        x=alt.X("tahun:O", title=None, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("peminat:Q", axis=sumbu("Pendaftar (orang)"), scale=alt.Scale(zero=True)),
        color=alt.Color("Seri:N", title=None, scale=alt.Scale(domain=seri, range=[TARUM, "#9AA6B2"])),
        strokeDash=alt.StrokeDash("Seri:N", scale=alt.Scale(domain=seri, range=[[1, 0], [6, 4]]), legend=None),
        tooltip=[alt.Tooltip("Seri:N", title=""), alt.Tooltip("tahun:O", title="Tahun"),
                 alt.Tooltip("teks:N", title="Pendaftar")],
    ).properties(height=280)


# --------------------------------------------------------------------------
# Halaman: Asal pendaftar
# --------------------------------------------------------------------------
def asal_pendaftar():
    st.html('<h1 class="judul-halaman">Dari mana pendaftarnya?</h1>')
    st.write("Pilih jurusan untuk melihat dari provinsi mana saja pendaftarnya datang. "
             "Data asal daerah hanya tersedia untuk jalur SNBT (ujian tulis).")
    a = asal()
    snbt = pembanding()[lambda x: x.jalur.eq("SNBT")].sort_values("label")
    kiri, kanan = st.columns([3, 1.2], vertical_alignment="bottom")
    with kiri:
        label = st.selectbox("Jurusan dan kampus", snbt.label.tolist(), index=None, key="prodi_asal",
                             placeholder="Contoh: Kedokteran, atau Universitas Hasanuddin")
    if label is None:
        st.write("Pilih satu jurusan untuk menggambar petanya.")
        return
    b = snbt[snbt.label.eq(label)].iloc[0]
    riwayat = a[a.id_prodi.eq(b.id_prodi)]
    tahun_ada = sorted(riwayat.tahun.unique())
    with kanan:
        tahun = st.select_slider("Tahun", tahun_ada, value=tahun_ada[-1], key="tahun_asal") if len(tahun_ada) > 1 else tahun_ada[0]
    r = riwayat[riwayat.tahun.eq(tahun)]
    luar_negeri = int(r[r.nama_prov.eq("Luar Negeri")].jml_peminat.sum())
    r = r[r.nama_prov.ne("Luar Negeri") & r.jml_peminat.gt(0)]
    total = r.jml_peminat.sum() + luar_negeri
    lokal = r[r.nama_prov.eq(b.provinsi)].jml_peminat.sum()

    _, titik = peta()
    r = r.assign(lon=r.nama_prov.map(titik.lon), lat=r.nama_prov.map(titik.lat),
                 lon_t=titik.lon[b.provinsi], lat_t=titik.lat[b.provinsi])
    luar = r[r.nama_prov.ne(b.provinsi)]
    garis = luar.nlargest(5, "jml_peminat").reset_index(drop=True)
    garis["lebar"] = 1.2 + 3.5 * np.sqrt(garis.jml_peminat / max(garis.jml_peminat.max(), 1))
    garis["teks"] = garis.nama_prov + ": " + garis.jml_peminat.map(angka) + " pendaftar"
    garis["label"] = (garis.index + 1).astype(str)
    c1, c2 = st.columns([2.3, 1], gap="large")
    with c1:
        deck([lapisan_warna(peta_warna(r.set_index("nama_prov").jml_peminat, RGB_INDIGO)),
              pdk.Layer("ArcLayer", garis, get_source_position=["lon", "lat"], get_target_position=["lon_t", "lat_t"],
                        get_source_color=RGB_KUNYIT + [230], get_target_color=RGB_TARUM + [240], get_width="lebar",
                        get_height=0.5, pickable=True),
              penanda(titik.lon[b.provinsi], titik.lat[b.provinsi]), label_peta(garis, 15)], tinggi=500,
             tooltip={"text": "{teks}"},
             **pandangan(garis.lon.tolist() + [titik.lon[b.provinsi]], garis.lat.tolist() + [titik.lat[b.provinsi]]))
        st.caption("Titik kuning: provinsi kampus. Warna biru makin gelap berarti makin banyak pendaftar dari provinsi itu. "
                   "Garis dan nomor menunjukkan 5 provinsi asal terbanyak di luar provinsi kampus, sesuai daftar di samping.")
    with c2:
        st.html(f'<div class="fakta"><b>{angka(total)}</b><small>pendaftar {b.prodi.title()} {b.ptn_nama.title()} '
                f'lewat SNBT {tahun}</small></div>')
        st.html(f'<div class="fakta"><b>{lokal / total:.0%}</b><small>berasal dari {b.provinsi}, provinsi kampusnya '
                f'sendiri</small></div>')
        st.html(f'<div class="fakta"><b>{len(r)} provinsi</b><small>asal pendaftar'
                + (f', ditambah {angka(luar_negeri)} orang dari luar negeri' if luar_negeri else '') + '</small></div>')
        st.altair_chart(batang_provinsi(garis.set_index("nama_prov").jml_peminat, "Pendaftar", bernomor=True),
                        width="stretch")
    st.html('<h2 class="judul-bagian">Provinsi asal terbanyak</h2>')
    st.altair_chart(batang_provinsi(r.set_index("nama_prov").jml_peminat.sort_values(ascending=False).head(10),
                                    "Pendaftar"), width="stretch")


# --------------------------------------------------------------------------
# Halaman: Jurusan baru 2026
# --------------------------------------------------------------------------
def prodi_baru_2026():
    st.html('<h1 class="judul-halaman">Jurusan baru 2026</h1>')
    st.write("Jurusan yang baru dibuka belum punya catatan pendaftar. Kami memperkirakannya dari jurusan yang sama "
             "di kampus lain dan dari ciri jurusan itu sendiri: jenjang, bidang, jumlah kursi, dan kampusnya.")
    d = prodi_baru().copy()
    kiri, kanan = st.columns([1.7, 3], vertical_alignment="bottom")
    with kiri:
        jalur = pilih_jalur("jalur_baru")
    d = d[d.jalur.eq(jalur)]
    with kanan:
        kampus = st.selectbox("Kampus", ["Semua kampus"] + sorted(d.ptn_nama.str.title().unique()), key="kampus_baru")
    if kampus != "Semua kampus":
        d = d[d.ptn_nama.str.title().eq(kampus)]
    d = d.sort_values("estimasi", ascending=False).reset_index(drop=True)
    d["Jurusan"] = d.prodi.str.title() + " (" + d.jenjang + ")"
    d["Kampus"] = d.ptn_nama.str.title()
    d["Kisaran"] = d.batas_bawah.map(angka) + "–" + d.batas_atas.map(angka)
    st.caption(f"{len(d)} jurusan baru di {JALUR[jalur]} 2026, dari perkiraan pendaftar terbanyak. "
               "Klik kotak di kiri sebuah baris untuk melihat penjelasannya.")
    pilih = st.dataframe(d[["Jurusan", "Kampus", "daya_tampung_2026", "estimasi", "Kisaran"]], hide_index=True,
                         width="stretch", on_select="rerun", selection_mode="single-row", height=330,
                         key="tabel_baru", column_config={
                             "Jurusan": st.column_config.TextColumn("Jurusan", width="large"),
                             "daya_tampung_2026": st.column_config.NumberColumn("Kursi", format="%d", width="small"),
                             "estimasi": st.column_config.NumberColumn("Perkiraan pendaftar", format="%d", width="small"),
                             "Kisaran": st.column_config.TextColumn("Bisa antara", width="small")})
    baris = pilih.selection.rows
    if not baris:
        return
    b = d.iloc[baris[0]]
    if b.ada_sejenis:
        dasar = (f"Jurusan {b.prodi_normal.title()} ({b.jenjang}) sudah ada di {int(b.jumlah_ptn_sejenis_2025)} kampus "
                 f"negeri lain, dengan rata-rata {angka(b.rata_sejenis_2025)} pendaftar pada 2025.")
    else:
        dasar = ("Belum ada kampus lain yang membuka jurusan ini, jadi perkiraannya hanya dari ciri jurusan dan "
                 "kampusnya. Karena itu kisarannya lebih lebar.")
    st.html(f"""<div class="vonis"><p class="prodi">{b.Jurusan}, {b.Kampus}, {JALUR[jalur]} 2026</p>
      <div class="vonis-atas"><p class="besar">sekitar {angka(b.estimasi)} <small>pendaftar</small></p></div>
      <p class="kalimat">Perkiraannya bisa antara <b>{angka(b.batas_bawah)}</b> dan <b>{angka(b.batas_atas)}</b> orang. {dasar}</p>
      {piktogram(b.estimasi / b.daya_tampung_2026, f"diperkirakan berebut satu kursi ({angka(b.daya_tampung_2026)} kursi tersedia).") if b.daya_tampung_2026 > 0 else ""}
      </div>""")
    if b.ada_sejenis:
        s = pembanding()
        s = s[s.prodi_normal.eq(b.prodi_normal) & s.jenjang.eq(b.jenjang) & s.jalur.eq(jalur)]
        if not s.empty:
            st.html('<h2 class="judul-bagian">Dibanding jurusan yang sama di kampus lain (2025)</h2>')
            s = s.assign(Kampus=s.ptn_nama.str.title(), teks=s.peminat_2025.map(angka))
            pita = alt.Chart(pd.DataFrame({"a": [b.batas_bawah], "b": [b.batas_atas]})).mark_rect(
                color=TARUM, opacity=0.13).encode(x="a:Q", x2="b:Q")
            garis = alt.Chart(pd.DataFrame({"x": [b.estimasi]})).mark_rule(color=TARUM, strokeWidth=3).encode(x="x:Q")
            titik = alt.Chart(s).mark_circle(size=90, color="#8E99A6", opacity=0.9).encode(
                x=alt.X("peminat_2025:Q", axis=sumbu("Pendaftar 2025 (orang)")),
                tooltip=[alt.Tooltip("Kampus:N"), alt.Tooltip("teks:N", title="Pendaftar 2025")])
            st.altair_chart((pita + garis + titik).properties(height=110), width="stretch")
            st.caption("Titik abu-abu: kampus lain. Pita biru: kisaran perkiraan jurusan baru ini; garis biru: perkiraannya.")


# --------------------------------------------------------------------------
# Halaman: Seberapa tepat?
# --------------------------------------------------------------------------
NAMA = {"baseline_lag1": "Cara sederhana: sama dengan tahun lalu",
        "baseline_rata_kelompok": "Cara sederhana: rata-rata bidang ilmu",
        "baseline_rata_sejenis": "Cara sederhana: rata-rata jurusan yang sama",
        "linear_regression": "Regresi linear", "random_forest": "Random Forest", "xgboost": "XGBoost"}
KEADAAN = [
    ("dengan_lag", "Jurusan lama (sudah punya catatan)", "baseline_lag1",
     "Untuk jurusan lama, menebak \"sama dengan tahun lalu\" ternyata paling tepat. Komputer belum bisa "
     "mengalahkannya, jadi untuk jurusan lama kami tetap memakai angka tahun lalu."),
    ("tanpa_riwayat_sendiri", "Jurusan baru yang sudah ada di kampus lain", "xgboost",
     "Tebakan komputer meleset sekitar separuh dari cara sederhana (menyamakan dengan rata-rata jurusan yang sama)."),
    ("tanpa_lag", "Jurusan baru yang belum ada di kampus lain", "random_forest",
     "Paling sulit ditebak karena tidak ada pembanding, tetapi tetap jauh lebih tepat daripada cara sederhana."),
]


def akurasi():
    st.html('<h1 class="judul-halaman">Seberapa tepat tebakannya?</h1>')
    st.write("Komputer belajar dari data 2021–2024, lalu kami uji untuk menebak jumlah pendaftar 2025 yang belum "
             "pernah dilihatnya. Angka di bawah adalah rata-rata selisih tebakan dari kenyataan.")
    e = evaluasi().assign(Metode=lambda x: x.nama_model.map(NAMA))
    for kolom, (skenario, judul, dipakai, kalimat) in zip(st.columns(3, gap="medium"), KEADAAN):
        h = e[e.skenario.eq(skenario)].sort_values("MAE").drop_duplicates("nama_model")
        pilih = h[h.nama_model.eq(dipakai)].iloc[0]
        with kolom:
            st.html(f'<div class="kartu tepat"><h3>{judul}</h3><p class="meleset">± {angka(pilih.MAE)}<small> orang</small></p>'
                    f'<p class="kecil">rata-rata meleset per jurusan, memakai {NAMA[dipakai].lower()}.</p><p>{kalimat}</p></div>')

    st.html('<h2 class="judul-bagian">Perbandingan semua cara</h2>')
    nama_keadaan = {k[1]: k for k in KEADAAN}
    pilih = st.segmented_control("Jenis jurusan", list(nama_keadaan), default=KEADAAN[1][1], required=True)
    skenario, _, dipakai, _ = nama_keadaan[pilih]
    h = e[e.skenario.eq(skenario)].sort_values("MAE").drop_duplicates("nama_model").copy()
    h["dipakai"] = h.nama_model.eq(dipakai)
    h["teks"] = "± " + h.MAE.map(angka) + " orang"
    dasar = alt.Chart(h).encode(y=alt.Y("Metode:N", sort="x", title=None, axis=alt.Axis(labelLimit=300)))
    st.altair_chart((dasar.mark_bar(cornerRadiusEnd=3).encode(
        x=alt.X("MAE:Q", axis=None), color=alt.condition("datum.dipakai", alt.value(TARUM), alt.value("#C3CCD6")),
        tooltip=[alt.Tooltip("Metode:N"), alt.Tooltip("teks:N", title="Rata-rata meleset")])
        + dasar.mark_text(align="left", dx=5, color=TINTA, fontSize=12).encode(x="MAE:Q", text="teks:N")
    ).properties(height=alt.Step(32)), width="stretch")
    st.caption("Batang biru: cara yang dipakai di situs ini. Cara itu dipilih dengan data 2022–2024, bukan dengan angka "
               "2025 di atas, supaya ujinya jujur; karena itu batang biru tidak selalu yang paling pendek.")

    with st.expander("Apa yang paling memengaruhi tebakan?"):
        imp = pd.read_csv(AKAR / "hasil/grafik/importance_random_forest_2021_2024.csv")
        nama_fitur = {"peminat_lag1": "Pendaftar tahun lalu", "rata_peminat_prodi_sejenis_lag1": "Ramainya jurusan yang sama di kampus lain",
                      "rasio_peminat_vs_sejenis_lag1": "Seberapa ramai dibanding jurusan yang sama", "daya_tampung": "Jumlah kursi",
                      "is_ptnbh": "Kampus berstatus PTN-BH", "provinsi": "Provinsi kampus", "kelompok_bidang": "Bidang ilmu",
                      "jumlah_prodi_ptn": "Jumlah jurusan di kampus", "jumlah_ptn_punya_prodi_sejenis_lag1": "Banyaknya kampus dengan jurusan yang sama",
                      "jenjang": "Jenjang (S1/D3/D4)", "portofolio": "Syarat portofolio", "jalur": "Jalur masuk",
                      "is_psdku": "Kampus cabang", "daya_tampung_lag1": "Jumlah kursi tahun lalu", "is_akademik": "Universitas/institut",
                      "is_pendidikan": "Kampus pendidikan (eks-IKIP)", "is_ptkin": "Kampus Islam negeri", "is_vokasi": "Politeknik"}
        i = imp[imp.skenario.eq(skenario) & imp.target.eq("log") & imp.jenis.str.contains("permut")].nsmallest(6, "peringkat")
        i = i.assign(Faktor=i.fitur.map(nama_fitur).fillna(i.fitur))
        st.altair_chart(alt.Chart(i).mark_bar(color=TARUM, cornerRadiusEnd=3).encode(
            x=alt.X("nilai:Q", axis=sumbu("Tebakan makin meleset (orang) bila faktor ini diabaikan")),
            y=alt.Y("Faktor:N", sort="-x", title=None, axis=alt.Axis(labelLimit=320))
        ).properties(height=alt.Step(30)), width="stretch")
        st.caption("Ini menunjukkan apa yang paling diandalkan komputer, bukan sebab-akibat.")
    with st.expander("Hal yang perlu diingat"):
        st.markdown(
            "- **Pendaftar SNBP dan SNBT tidak dijumlahkan**, karena satu orang bisa ikut keduanya.\n"
            "- **Bukan peluang lolos.** Situs ini menebak jumlah pendaftar, bukan peluang seseorang diterima.\n"
            "- **Lebih ramai atau lebih sepi dari biasanya bukan penilaian mutu jurusan.**\n"
            "- Pengelompokan bidang ilmu dibuat tim, diadaptasi dari standar UNESCO (ISCED-F 2013).\n"
            "- Ini proyek tugas kuliah, bukan situs resmi SNPMB.")
        st.dataframe(e[["Metode", "skenario", "target", "MAE", "MAPE", "R2", "RMSLE"]], hide_index=True, width="stretch")


# --------------------------------------------------------------------------
HAL = {
    "beranda": st.Page(beranda, title="Beranda", url_path="beranda", default=True, icon=":material/home:"),
    "cek": st.Page(cek_prodi, title="Cek jurusan", url_path="cek-prodi", icon=":material/search:"),
    "asal": st.Page(asal_pendaftar, title="Asal pendaftar", url_path="asal-pendaftar", icon=":material/map:"),
    "baru": st.Page(prodi_baru_2026, title="Jurusan baru 2026", url_path="prodi-baru", icon=":material/auto_awesome:"),
    "akurasi": st.Page(akurasi, title="Seberapa tepat?", url_path="akurasi", icon=":material/verified:"),
}


def utama():
    st.set_page_config(page_title="Atlas Peminat PTN", page_icon=":material/travel_explore:", layout="wide")
    st.html((Path(__file__).with_name("style.css")).read_text(encoding="utf-8"))
    navigasi = st.navigation(list(HAL.values()), position="top")
    try:
        siapkan_panel()
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as galat:
        st.error("Data belum bisa dibuka. Muat ulang halaman; bila masih gagal, kirim detail di bawah ke pengelola.")
        st.code(str(galat))
        st.stop()
    navigasi.run()
    st.divider()
    st.caption("Atlas Peminat PTN. Data: API publik SNPMB (snpmb.id), diakses September 2026. "
               "Tugas besar Machine Learning Kelompok 2, Sistem Informasi Universitas Andalas. Bukan situs resmi SNPMB.")


utama()
