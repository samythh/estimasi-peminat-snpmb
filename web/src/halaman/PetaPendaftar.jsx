import { useMemo, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { Galat, Memuat, Peta, PilihKampus, Saklar } from '../komponen.jsx'
import { batasPandang, koordinatProvinsi, useData, useFilter } from '../bantu.jsx'
import { angka, persen } from '../lib.js'

const MODE = { provinsi: 'Dari provinsi', jurusan: 'Ke satu jurusan' }

function Daftar({ baris }) {
  return (
    <ol className="daftar-nomor">
      {baris.map((b, i) => <li key={b.provinsi}><span className="n">{i + 1}</span><span>{b.provinsi}</span><b>{angka(b.n)}</b></li>)}
    </ol>
  )
}

export default function PetaPendaftar() {
  const [cari, setCari] = useSearchParams()
  const idJurusan = cari.get('jurusan')
  const [mode, setMode] = useState(idJurusan ? 'jurusan' : 'provinsi')
  return (
    <div className="bungkus halaman">
      <h1 className="judul-hal">Peta pendaftar</h1>
      <p className="meta-hal">Asal pendaftar SNBT per provinsi</p>
      <div className="kontrol"><Saklar nilai={mode} pilihan={MODE} onUbah={(m) => { setMode(m); if (m === 'provinsi') setCari({}) }} label="Tampilkan" /></div>
      {mode === 'provinsi' ? <PerProvinsi /> : <PerJurusan idAwal={idJurusan} onPilih={(id) => setCari({ jurusan: id })} />}
    </div>
  )
}

function PerProvinsi() {
  const { data: peta } = useData('/api/peta')
  const { data: nasional } = useData('/api/arus')
  const [asal, setAsal] = useState('')
  const { data: dari, memuat } = useData(asal ? `/api/arus?asal=${encodeURIComponent(asal)}` : null)
  const titik = useMemo(() => (peta ? koordinatProvinsi(peta.titik) : {}), [peta])

  const tampil = useMemo(() => {
    if (!nasional || !peta) return null
    if (!asal || !dari) {
      const maks = Math.max(...nasional.per_provinsi.map((p) => p.n))
      const top = nasional.per_provinsi.slice(0, 5)
      return {
        warna: Object.fromEntries(nasional.per_provinsi.map((p) => [p.provinsi, Math.sqrt(p.n / maks)])),
        teks: Object.fromEntries(nasional.per_provinsi.map((p) => [p.provinsi, `${p.provinsi}: ${angka(p.n)} pendaftaran`])),
        nomor: top.map((p, i) => ({ posisi: titik[p.provinsi], teks: String(i + 1), judul: p.provinsi })), arus: [], asal: null, daftar: top, bingkai: null,
      }
    }
    const tujuan = dari.tujuan.filter((t) => t.provinsi !== asal)
    const top = tujuan.slice(0, 5)
    const maks = Math.max(...dari.tujuan.map((t) => t.n))
    const maksTop = Math.max(...top.map((t) => t.n), 1)
    return {
      warna: Object.fromEntries(dari.tujuan.map((t) => [t.provinsi, Math.sqrt(t.n / maks)])),
      teks: Object.fromEntries(dari.tujuan.map((t) => [t.provinsi, `${asal} ke ${t.provinsi}: ${angka(t.n)} pendaftaran`])),
      nomor: top.map((t, i) => ({ posisi: titik[t.provinsi], teks: String(i + 1), judul: t.provinsi })),
      arus: top.map((t) => ({ dari: titik[asal], ke: titik[t.provinsi], lebar: 1.5 + 4.5 * Math.sqrt(t.n / maksTop) })),
      asal: titik[asal], daftar: top, bingkai: batasPandang([titik[asal], ...top.map((t) => titik[t.provinsi])]),
    }
  }, [nasional, peta, asal, dari, titik])

  if (!nasional || !peta) return <Memuat />
  const provinsi = nasional.per_provinsi.map((p) => p.provinsi).sort()
  return (
    <>
      <div className="kontrol">
        <div style={{ minWidth: 280 }}>
          <label className="label" htmlFor="asal">Provinsi asal pendaftar</label>
          <select id="asal" className="pilihan" value={asal} onChange={(e) => setAsal(e.target.value)}>
            <option value="">Seluruh Indonesia</option>
            {provinsi.map((p) => <option key={p} value={p}>{p}</option>)}
          </select>
        </div>
      </div>
      <div className="grid-peta">
        <div>
          <Peta warnaProvinsi={tampil.warna} teksProvinsi={tampil.teks} nomor={tampil.nomor} arus={tampil.arus} asal={tampil.asal}
            bingkai={tampil.bingkai || [[94.5, -11.2], [141.2, 6.2]]} />
          {asal && dari && <p className="arah-peta"><i className="titik-asal" />{asal} (asal pendaftar)<span className="panah-arah">→</span><i className="nomor-tujuan" />provinsi kampus tujuan</p>}
        </div>
        <div>
          {asal && dari ? (
            <>
              <div className="fakta"><b>{persen(dari.tetap)}</b><span>pendaftaran dari {asal} tetap memilih kampus di {asal} sendiri.</span></div>
              <p className="kecil">Lima provinsi tujuan terbanyak di luar {asal}. Nomor sama dengan nomor di peta; garis berawal dari titik kuning.</p>
            </>
          ) : (
            <>
              <div className="fakta"><b>{persen(nasional.porsi_luar_provinsi)}</b><span>pendaftaran SNBT 2025 menuju kampus di luar provinsi asal pendaftarnya.</span></div>
              <p className="kecil">Lima provinsi asal pendaftaran terbanyak. Pilih provinsi untuk melihat ke mana lulusannya mendaftar.</p>
            </>
          )}
          {memuat ? <Memuat /> : <Daftar baris={tampil.daftar} />}
          <p className="kecil" style={{ marginTop: 12 }}>Satu orang dapat mendaftar ke lebih dari satu jurusan, jadi angka ini menghitung pendaftaran.</p>
        </div>
      </div>
    </>
  )
}

function PerJurusan({ idAwal, onPilih }) {
  const { data: meta } = useData('/api/meta')
  const { data: peta } = useData('/api/peta')
  const [pilihanKampus, setIdKampus] = useState(null)
  const { data: asal, galat, memuat } = useData(idAwal ? `/api/asal/${idAwal}` : null)
  const { idKampus: kampusFilter } = useFilter()
  const idKampus = pilihanKampus ?? asal?.id_ptn ?? kampusFilter ?? null
  const { data: kampus } = useData(idKampus ? `/api/kampus/${idKampus}?jalur=SNBT` : null)
  const [tahun, setTahun] = useState(null)
  const titik = useMemo(() => (peta ? koordinatProvinsi(peta.titik) : {}), [peta])

  const tahunAda = asal ? Object.keys(asal.tahun).map(Number).sort() : []
  const th = tahun && tahunAda.includes(tahun) ? tahun : tahunAda[tahunAda.length - 1]
  const tampil = useMemo(() => {
    if (!asal || !th || !peta) return null
    const semua = asal.tahun[th].filter((r) => r.provinsi !== 'Luar Negeri' && r.n > 0)
    const luarNegeri = asal.tahun[th].find((r) => r.provinsi === 'Luar Negeri')?.n || 0
    const total = semua.reduce((s, r) => s + r.n, 0) + luarNegeri
    const lokal = semua.find((r) => r.provinsi === asal.provinsi_kampus)?.n || 0
    const top = semua.filter((r) => r.provinsi !== asal.provinsi_kampus).slice(0, 5)
    const maks = Math.max(...semua.map((r) => r.n)), maksTop = Math.max(...top.map((r) => r.n), 1)
    const tujuan = titik[asal.provinsi_kampus]
    return {
      total, lokal, n: semua.length, luarNegeri, top,
      warna: Object.fromEntries(semua.map((r) => [r.provinsi, Math.sqrt(r.n / maks)])),
      teks: Object.fromEntries(semua.map((r) => [r.provinsi, `${r.provinsi}: ${angka(r.n)} pendaftar`])),
      nomor: top.map((r, i) => ({ posisi: titik[r.provinsi], teks: String(i + 1), judul: r.provinsi })),
      arus: top.map((r) => ({ dari: titik[r.provinsi], ke: tujuan, lebar: 1.5 + 4.5 * Math.sqrt(r.n / maksTop) })),
      asal: tujuan, bingkai: batasPandang([tujuan, ...top.map((r) => titik[r.provinsi])]),
    }
  }, [asal, th, peta, titik])

  if (!meta) return <Memuat />
  return (
    <>
      <div className="kontrol">
        <div style={{ flex: '1 1 280px', maxWidth: 380 }}><PilihKampus kampus={meta.kampus} nilai={idKampus} onPilih={(k) => { setIdKampus(k.id_ptn); if (k.id_ptn !== asal?.id_ptn) onPilih('') }} /></div>
        <div style={{ flex: '1 1 280px', maxWidth: 380 }}>
          <label className="label" htmlFor="jurusan-asal">Jurusan (SNBT)</label>
          <select id="jurusan-asal" className="pilihan" value={idAwal || ''} disabled={!kampus} onChange={(e) => onPilih(e.target.value)}>
            <option value="">{kampus ? 'Pilih jurusan' : 'Pilih kampus dulu'}</option>
            {kampus?.jurusan.slice().sort((a, b) => a.prodi.localeCompare(b.prodi)).map((j) => <option key={j.id_prodi} value={j.id_prodi}>{j.prodi} ({j.jenjang})</option>)}
          </select>
        </div>
        {tahunAda.length > 1 && <Saklar label="Tahun" nilai={String(th)} pilihan={Object.fromEntries(tahunAda.map((t) => [String(t), String(t)]))} onUbah={(t) => setTahun(Number(t))} />}
      </div>
      {galat && <Galat pesan={galat} />}
      {memuat && <Memuat />}
      {(!idAwal || (asal && asal.id_ptn !== idKampus)) && <div className="panel kosong"><p>Pilih kampus dan jurusan untuk menggambar petanya.</p></div>}
      {asal && tampil && asal.id_ptn === idKampus && (
        <div className="grid-peta">
          <div>
            <Peta warnaProvinsi={tampil.warna} teksProvinsi={tampil.teks} warna="#4656B0" nomor={tampil.nomor} arus={tampil.arus} asal={tampil.asal} bingkai={tampil.bingkai} />
            <p className="arah-peta"><i className="nomor-tujuan" />provinsi asal pendaftar<span className="panah-arah">→</span><i className="titik-asal" />{asal.provinsi_kampus} (kampus {asal.kampus})</p>
          </div>
          <div>
            <p className="kecil" style={{ marginTop: 0 }}><Link to={`/jurusan/${idAwal}?jalur=SNBT`}>{asal.prodi}, {asal.kampus}</Link>, SNBT {th}</p>
            <div className="fakta"><b>{angka(tampil.total)}</b><span>pendaftar</span></div>
            <div className="fakta"><b>{persen(tampil.lokal / tampil.total)}</b><span>dari {asal.provinsi_kampus}, provinsi kampusnya sendiri (titik kuning)</span></div>
            <div className="fakta"><b>{tampil.n} provinsi</b><span>asal pendaftar{tampil.luarNegeri ? `, ditambah ${angka(tampil.luarNegeri)} dari luar negeri` : ''}</span></div>
            <p className="kecil">Lima provinsi asal terbanyak di luar provinsi kampus:</p>
            <Daftar baris={tampil.top} />
          </div>
        </div>
      )}
    </>
  )
}
