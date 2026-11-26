import { useEffect, useMemo, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { BatangMendatar, Galat, Memuat, PilihKampus, Saklar } from '../komponen.jsx'
import BandingJurusan from './BandingJurusan.jsx'
import { useData, useFilter } from '../bantu.jsx'
import { JALUR, KATEGORI, angka, api, unduhCSV } from '../lib.js'

const MODE = { kampus: 'Per kampus', jurusan: 'Per jurusan' }
const URUT = { posisi: 'Posisi Anda terendah dulu', nama: 'Nama jurusan', dari: 'Paling banyak pesaing' }

function Ubah({ nilai }) {
  if (nilai == null) return null
  return <span className={`ubah kecil-ubah ${nilai >= 0 ? 'naik' : 'turun'}`}>{nilai >= 0 ? '+' : '−'}{angka(Math.abs(nilai))}%</span>
}

export default function Banding() {
  const [cari, setCari] = useSearchParams()
  const mode = cari.get('mode') === 'jurusan' ? 'jurusan' : 'kampus'
  const { idKampus: utama, jalur } = useFilter()
  const pesaing = (cari.get('pesaing') || '').split(',').map(Number).filter((x) => x && x !== utama).slice(0, 5)
  const ids = utama ? [utama, ...pesaing] : []
  const { data: meta } = useData('/api/meta')
  const [urut, setUrut] = useState('posisi')
  const [teks, setTeks] = useState('')
  const atur = (daftar) => setCari(daftar.length ? { pesaing: daftar.join(',') } : {}, { replace: true })

  // Bila baru memilih kampus sendiri, isi pesaing dengan saran: kampus sepulau dengan jurusan sama terbanyak.
  useEffect(() => {
    if (!utama || pesaing.length || mode !== 'kampus') return
    let hidup = true
    api(`/api/kampus/${utama}?jalur=${jalur}`).then((k) => { if (hidup && k.saran_pesaing?.length) atur(k.saran_pesaing) }).catch(() => {})
    return () => { hidup = false }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [utama, pesaing.length, jalur, mode])

  const { data, galat, memuat } = useData(mode === 'kampus' && utama && pesaing.length ? `/api/banding?kampus=${ids.join(',')}&jalur=${jalur}` : null)
  const nama = useMemo(() => Object.fromEntries((meta?.kampus || []).map((k) => [k.id_ptn, k.nama])), [meta])

  const baris = useMemo(() => {
    if (!data) return []
    const q = teks.trim().toLowerCase()
    const r = data.jurusan.filter((j) => !q || j.nama.toLowerCase().includes(q))
    const posisiRelatif = (j) => (j.posisi - 1) / Math.max(j.dari - 1, 1)
    return r.sort((a, b) => (urut === 'nama' ? a.nama.localeCompare(b.nama) : urut === 'dari' ? b.dari - a.dari : posisiRelatif(b) - posisiRelatif(a)))
  }, [data, teks, urut])

  const urutanKampus = data ? data.kampus.map((k) => k.id_ptn) : ids
  const unduh = () => unduhCSV(`banding_${utama}_${jalur}_2025.csv`, baris, [
    { judul: 'Jurusan', nilai: (j) => j.nama }, { judul: 'Jenjang', nilai: (j) => j.jenjang },
    { judul: 'Posisi kampus Anda', nilai: (j) => `${j.posisi} dari ${j.dari}` },
    ...urutanKampus.flatMap((id) => [
      { judul: `${nama[id]}: pendaftar 2025`, nilai: (j) => (j.kampus[id] ? Math.round(j.kampus[id].pendaftar) : '') },
      { judul: `${nama[id]}: kursi 2025`, nilai: (j) => (j.kampus[id] ? Math.round(j.kampus[id].kursi) : '') },
      { judul: `${nama[id]}: perubahan 2022-2025 (%)`, nilai: (j) => (j.kampus[id]?.ubah_3th == null ? '' : Math.round(j.kampus[id].ubah_3th)) },
    ]),
  ])

  if (!meta) return <div className="bungkus halaman"><Memuat /></div>
  return (
    <div className="bungkus halaman">
      <h1 className="judul-hal">Bandingkan dengan pesaing</h1>
      <p className="meta-hal">{utama ? `${nama[utama]}, ${jalur} 2025` : 'Pilih kampus Anda di bilah atas.'}</p>
      <div className="kontrol"><Saklar nilai={mode} pilihan={MODE} onUbah={(m) => setCari(m === 'jurusan' ? { mode: 'jurusan' } : {}, { replace: true })} /></div>
      {mode === 'jurusan' ? <BandingJurusan meta={meta} cari={cari} setCari={setCari} /> : (<>


      {utama && (
        <div className="pesaing">
          <span className="label">Pesaing ({pesaing.length}/5)</span>
          <div className="pesaing-daftar">
            {pesaing.map((id) => (
              <span key={id} className="keping">{nama[id]}
                <button type="button" aria-label={`Hapus ${nama[id]}`} onClick={() => atur(pesaing.filter((x) => x !== id))}>×</button></span>
            ))}
            {pesaing.length < 5 && (
              <div style={{ minWidth: 280, flex: '1 1 280px', maxWidth: 380 }}>
                <PilihKampus id="tambah-pesaing" kampus={meta.kampus.filter((k) => !ids.includes(k.id_ptn))} label="" placeholder="Tambah pesaing: ketik nama kampus"
                  onPilih={(k) => atur([...pesaing, k.id_ptn])} />
              </div>
            )}
          </div>
        </div>
      )}

      {!utama && <div className="panel kosong"><p>Pilih kampus Anda di bilah atas untuk mulai membandingkan.</p></div>}
      {galat && <Galat pesan={galat} />}
      {memuat && <Memuat />}

      {data && (
        <>
          <div className="baris-kartu" style={{ marginTop: 18 }}>
            <div className="kartu lebar-6">
              <h3>Pendaftar per kursi 2025</h3><p className="sub">Semua jurusan {jalur} di tiap kampus. Kampus Anda disorot.</p>
              <BatangMendatar sorot={utama} satuan="pendaftar per kursi" data={data.kampus.map((k) => ({ kunci: k.id_ptn, label: k.nama, nilai: k.kursi ? k.pendaftar / k.kursi : 0 }))} />
            </div>
            <div className="kartu lebar-6">
              <h3>Posisi Anda di jurusan yang sama</h3><p className="sub">Berapa jurusan Anda yang paling ramai, di tengah, atau paling sepi di antara kampus yang dibandingkan.</p>
              <BatangMendatar satuan="jurusan" data={[
                { kunci: 'teratas', label: 'Paling ramai', nilai: data.jurusan.filter((j) => j.posisi === 1).length, warna: '#2F5FA7' },
                { kunci: 'tengah', label: 'Di tengah', nilai: data.jurusan.filter((j) => j.posisi > 1 && j.posisi < j.dari).length, warna: '#7A8592' },
                { kunci: 'terbawah', label: 'Paling sepi', nilai: data.jurusan.filter((j) => j.posisi === j.dari).length, warna: '#C26A1A' },
              ]} />
            </div>
          </div>
          <div className="tabel-bungkus">
            <table className="tabel">
              <thead><tr><th>Kampus</th><th className="kanan">Jurusan</th><th className="kanan">Pendaftar 2025</th><th className="kanan">Kursi</th>
                <th className="kanan">Pendaftar per kursi</th><th className="kanan">Lebih ramai</th><th className="kanan">Lebih sepi</th></tr></thead>
              <tbody>{data.kampus.map((k) => (
                <tr key={k.id_ptn} className={k.id_ptn === utama ? 'baris-utama' : undefined} style={{ cursor: 'default' }}>
                  <td>{k.nama} <span className="kecil">({k.provinsi})</span></td>
                  <td className="kanan angka">{k.jurusan}</td><td className="kanan angka">{angka(k.pendaftar)}</td>
                  <td className="kanan angka">{angka(k.kursi)}</td><td className="kanan angka">{k.kursi ? angka(k.pendaftar / k.kursi) : '–'}</td>
                  <td className="kanan angka">{k.atas}</td><td className="kanan angka">{k.bawah}</td>
                </tr>))}</tbody>
            </table>
          </div>

          <h2 className="bagian">Pendaftar 2025 di jurusan yang sama ({data.jurusan.length} jurusan)</h2>
          <p className="keterangan-tabel">Di bawah angka: pendaftar per kursi dan perubahan sejak 2022. Tepi biru: terbanyak.</p>
          <p className="bagian-sub">Hanya jurusan kampus Anda yang juga dibuka minimal satu pesaing. Angka besar: pendaftar 2025. Di bawahnya: pendaftar per kursi dan perubahan sejak 2022. Sel bertepi tebal adalah yang terbanyak di barisnya.</p>
          <div className="saring">
            <input className="isian" style={{ maxWidth: 240, height: 38 }} placeholder="Cari jurusan" value={teks} onChange={(e) => setTeks(e.target.value)} aria-label="Cari jurusan" />
            <label className="kecil" htmlFor="urut-banding">Urutkan</label>
            <select id="urut-banding" className="pilihan" style={{ width: 'auto', height: 38 }} value={urut} onChange={(e) => setUrut(e.target.value)}>
              {Object.entries(URUT).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select>
            <button type="button" onClick={unduh} style={{ marginLeft: 'auto' }}>Unduh tabel (CSV)</button>
          </div>
          <div className="tabel-bungkus">
            <table className="tabel tabel-banding">
              <thead><tr><th>Jurusan</th><th className="kanan">Posisi Anda</th>
                {urutanKampus.map((id) => <th key={id} className={`kanan${id === utama ? ' kolom-utama' : ''}`}>{nama[id]}{id === utama && <span className="anda"> (Anda)</span>}</th>)}</tr></thead>
              <tbody>{baris.map((j) => {
                const maks = Math.max(...Object.values(j.kampus).map((c) => c.pendaftar))
                return (
                  <tr key={j.nama + j.jenjang} style={{ cursor: 'default' }}>
                    <td>{j.nama} <span className="kecil">({j.jenjang})</span></td>
                    <td className={`kanan angka ${j.posisi === j.dari ? 'teks-bawah' : j.posisi === 1 ? 'teks-atas' : ''}`}>{j.posisi} dari {j.dari}</td>
                    {urutanKampus.map((id) => {
                      const c = j.kampus[id]
                      if (!c) return <td key={id} className={`kanan kecil${id === utama ? ' kolom-utama' : ''}`}>tidak ada</td>
                      return (
                        <td key={id} className={`kanan sel-ringkas${id === utama ? ' kolom-utama' : ''}${c.pendaftar === maks ? ' sel-teratas' : ''}`}>
                          {id === utama
                            ? <Link to={`/jurusan/${c.id_prodi}?jalur=${jalur}`} className="angka"><b>{angka(c.pendaftar)}</b></Link>
                            : <b className="angka">{angka(c.pendaftar)}</b>}
                          <i style={{ background: KATEGORI[c.kategori].warna }} title={KATEGORI[c.kategori].label} />
                          <small>{c.per_kursi == null ? '–' : `${angka(c.per_kursi)} per kursi`}{c.ubah_3th != null && <>, <Ubah nilai={c.ubah_3th} /></>}</small>
                        </td>
                      )
                    })}
                  </tr>
                )
              })}</tbody>
            </table>
          </div>
          <div className="legenda">{Object.values(KATEGORI).map((k) => <span key={k.kelas}><i style={{ background: k.warna }} />{k.label}</span>)}</div>
        </>
      )}
      </>)}
    </div>
  )
}
