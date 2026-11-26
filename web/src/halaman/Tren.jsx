import { useSearchParams } from 'react-router-dom'
import { GarisKecil, Galat, Memuat, Saklar } from '../komponen.jsx'
import { useData, useFilter } from '../bantu.jsx'
import { BIDANG, JALUR, angka, unduhCSV } from '../lib.js'

const JENJANG = { S1: 'S1', D4: 'D4', D3: 'D3' }
const MINIMAL = { 300: '300', 1000: '1.000', 3000: '3.000' }

function Ubah({ nilai }) {
  if (nilai == null) return <span className="kecil">–</span>
  return <b className={`ubah ${nilai >= 0 ? 'naik' : 'turun'}`}>{nilai >= 0 ? '+' : '−'}{angka(Math.abs(nilai))}%</b>
}

let RUMPUN = {}

function TabelTren({ judul, sub, baris, mode }) {
  return (
    <section className="panel" style={{ padding: 0 }}>
      <div style={{ padding: '18px 20px 6px' }}><h3 style={{ margin: 0 }}>{judul}</h3><p className="kecil" style={{ margin: '4px 0 0' }}>{sub}</p></div>
      {baris.length === 0 ? <p className="kecil" style={{ padding: '0 20px 16px' }}>Tidak ada jurusan yang memenuhi saringan ini.</p> : (
        <div className="tabel-bungkus" style={{ border: 0, boxShadow: 'none' }}>
          <table className="tabel">
            <thead><tr>
              <th>Jurusan</th><th>2021–2025</th>
              {mode === 'dibuka'
                ? <><th className="kanan">Kampus</th><th className="kanan">Rata-rata per kampus</th></>
                : <><th className="kanan">Pendaftar 2022 → 2025</th><th className="kanan">Perubahan</th></>}
            </tr></thead>
            <tbody>{baris.map((t) => (
              <tr key={t.nama + t.jenjang} style={{ cursor: 'default' }}>
                <td>{t.nama} <span className="kecil">({t.jenjang}, {RUMPUN[t.rumpun] || BIDANG[t.bidang] || t.bidang})</span></td>
                <td><GarisKecil nilai={t.seri} warna={mode === 'turun' ? '#C26A1A' : '#1E4FD8'} /></td>
                {mode === 'dibuka'
                  ? <><td className="kanan angka">{t.kampus_awal} → <b>{t.kampus_akhir}</b></td><td className="kanan angka">{angka(t.rata_awal)} → {angka(t.rata_akhir)}</td></>
                  : <><td className="kanan angka">{angka(t.tetap_awal)} → {angka(t.tetap_akhir)}</td><td className="kanan"><Ubah nilai={t.ubah_persen} /></td></>}
              </tr>))}</tbody>
          </table>
        </div>
      )}
    </section>
  )
}

export default function Tren() {
  const [cari, setCari] = useSearchParams()
  const { jalur } = useFilter()
  const { data: meta } = useData('/api/meta')
  const jenjang = JENJANG[cari.get('jenjang')] ? cari.get('jenjang') : 'S1'
  const bidang = BIDANG[cari.get('bidang')] ? cari.get('bidang') : ''
  const rumpunAda = (meta?.rumpun || []).filter((r) => !bidang || r.kelompok === bidang)
  const rumpun = rumpunAda.some((r) => r.kode === cari.get('rumpun')) ? cari.get('rumpun') : ''
  const minimal = MINIMAL[cari.get('minimal')] ? cari.get('minimal') : '1000'
  const atur = (k, v) => setCari({ jenjang, bidang, rumpun: k === 'bidang' ? '' : rumpun, minimal, [k]: v })
  const { data, galat, memuat } = useData(`/api/tren?jalur=${jalur}&jenjang=${jenjang}&minimal=${minimal}${bidang ? `&bidang=${bidang}` : ''}${rumpun ? `&rumpun=${rumpun}` : ''}`)

  RUMPUN = Object.fromEntries((meta?.rumpun || []).map((r) => [r.kode, r.label]))
  const unduh = () => unduhCSV(`tren_${jalur}_${jenjang}_${bidang || 'semua'}.csv`,
    [...data.naik.map((t) => ({ ...t, daftar: 'Naik' })), ...data.turun.map((t) => ({ ...t, daftar: 'Turun' })), ...data.dibuka.map((t) => ({ ...t, daftar: 'Banyak dibuka' }))], [
      { judul: 'Daftar', nilai: (t) => t.daftar }, { judul: 'Jurusan', nilai: (t) => t.nama }, { judul: 'Jenjang', nilai: (t) => t.jenjang },
      { judul: 'Bidang', nilai: (t) => BIDANG[t.bidang] || t.bidang }, { judul: 'Pendaftar 2022 (kampus tetap)', nilai: (t) => Math.round(t.tetap_awal ?? 0) },
      { judul: 'Pendaftar 2025 (kampus tetap)', nilai: (t) => Math.round(t.tetap_akhir ?? 0) }, { judul: 'Perubahan (%)', nilai: (t) => (t.ubah_persen == null ? '' : Math.round(t.ubah_persen)) },
      { judul: 'Kampus 2022', nilai: (t) => t.kampus_awal }, { judul: 'Kampus 2025', nilai: (t) => t.kampus_akhir },
    ])

  return (
    <div className="bungkus halaman">
      <h1 className="judul-hal">Tren nasional</h1>
      <p className="meta-hal">Perubahan minat jurusan 2022–2025, {jalur}</p>
      <div className="kontrol">
        <Saklar label="Jenjang" nilai={jenjang} pilihan={JENJANG} onUbah={(v) => atur('jenjang', v)} />
        <div><label className="label" htmlFor="bidang-tren">Bidang ilmu</label>
          <select id="bidang-tren" className="pilihan" value={bidang} onChange={(e) => atur('bidang', e.target.value)}>
            <option value="">Semua bidang</option>{Object.entries(BIDANG).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></div>
        <div><label className="label" htmlFor="rumpun-tren">Rumpun</label>
          <select id="rumpun-tren" className="pilihan" value={rumpun} onChange={(e) => atur('rumpun', e.target.value)}>
            <option value="">Semua rumpun</option>{rumpunAda.map((r) => <option key={r.kode} value={r.kode}>{r.label}</option>)}</select></div>
        <div><label className="label" htmlFor="minimal-tren">Pendaftar 2022 minimal</label>
          <select id="minimal-tren" className="pilihan" value={minimal} onChange={(e) => atur('minimal', e.target.value)}>
            {Object.entries(MINIMAL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></div>
        {data && <button type="button" className="tombol kedua" onClick={unduh}>Unduh (CSV)</button>}
      </div>
      {galat && <Galat pesan={galat} />}
      {memuat && <Memuat />}
      {data && (
        <div className="tumpuk">
          <TabelTren mode="naik" judul="Minatnya naik paling cepat" baris={data.naik}
            sub="Kampus yang sama, 2022 → 2025" />
          <TabelTren mode="turun" judul="Minatnya turun paling dalam" baris={data.turun}
            sub="Kampus yang sama, 2022 → 2025" />
          <TabelTren mode="dibuka" judul="Paling banyak dibuka kampus baru" baris={data.dibuka}
            sub="Jumlah kampus dan rata-rata pendaftar per kampus" />
        </div>
      )}
      <p className="kecil" style={{ marginTop: 16 }}>
        Angka adalah jumlah pendaftaran; satu orang dapat memilih lebih dari satu jurusan. Pendaftar SNBP dan SNBT tidak dijumlahkan.
        Pendaftar D3 dan D4 lewat SNBT melonjak mulai 2024 dan penyebabnya belum diketahui, jadi tren vokasi SNBT perlu dibaca hati-hati.
      </p>
    </div>
  )
}
