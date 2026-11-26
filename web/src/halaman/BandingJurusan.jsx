import { useMemo } from 'react'
import { Link } from 'react-router-dom'
import { BatangMendatar, Galat, GarisRiwayat, Lencana, Memuat, PilihKampus } from '../komponen.jsx'
import { useData, useFilter } from '../bantu.jsx'
import { angka } from '../lib.js'

function Ubah({ nilai }) {
  if (nilai == null) return <span className="kecil">–</span>
  return <span className={`ubah ${nilai >= 0 ? 'naik' : 'turun'}`}>{nilai >= 0 ? '+' : '−'}{angka(Math.abs(nilai))}%</span>
}

const ABU = ['#94A3B8', '#A8B3C2', '#7C8899', '#B8C1CD', '#6B7787']

// Satu jurusan kampus Anda dibandingkan dengan jurusan yang sama di kampus pesaing.
export default function BandingJurusan({ meta, cari, setCari }) {
  const { idKampus: utama, idJurusan, jalur } = useFilter()
  const { data: kampus } = useData(utama ? `/api/kampus/${utama}?jalur=${jalur}` : null)
  const daftar = useMemo(() => (kampus ? [...kampus.jurusan].sort((a, b) => a.prodi.localeCompare(b.prodi)) : []), [kampus])
  const dariUrl = Number(cari.get('jurusan')) || null
  const idJ = [dariUrl, idJurusan].find((x) => x && daftar.some((j) => j.id_prodi === x)) || null
  const pj = cari.get('pj')
  const { data, galat, memuat } = useData(idJ ? `/api/banding-jurusan/${idJ}?jalur=${jalur}${pj != null ? `&pesaing=${pj}` : ''}` : null)
  const atur = (jurusan, pesaing) => setCari({ mode: 'jurusan', ...(jurusan ? { jurusan } : {}), ...(pesaing != null ? { pj: pesaing.join(',') } : {}) }, { replace: true })

  const pesaing = data ? data.baris.slice(1) : []
  const tersedia = useMemo(() => {
    if (!data || !meta) return []
    const ada = new Set(data.tersedia.map((k) => k.id_ptn))
    return meta.kampus.filter((k) => ada.has(k.id_ptn) && !data.baris.some((b) => b.id_ptn === k.id_ptn))
  }, [data, meta])

  if (!utama) return <div className="panel kosong"><p>Pilih kampus Anda di bilah atas untuk mulai membandingkan.</p></div>
  return (
    <>
      <div className="kontrol">
        <div style={{ flex: '0 1 380px' }}>
          <label className="label" htmlFor="banding-jurusan">Jurusan</label>
          <select id="banding-jurusan" className="pilihan" value={idJ || ''} onChange={(e) => atur(Number(e.target.value) || null, null)}>
            <option value="">Pilih jurusan</option>
            {daftar.map((j) => <option key={j.id_prodi} value={j.id_prodi}>{j.prodi} ({j.jenjang})</option>)}
          </select>
        </div>
      </div>

      {!idJ && kampus && <div className="panel kosong"><p>Pilih jurusan untuk dibandingkan.</p></div>}
      {galat && <Galat pesan={galat} />}
      {memuat && <Memuat />}

      {data && (
        <>
          <div className="pesaing">
            <span className="label">Kampus pesaing dengan jurusan {data.jurusan.nama} ({pesaing.length}/5)</span>
            <div className="pesaing-daftar">
              {pesaing.map((b) => (
                <span key={b.id_ptn} className="keping">{b.kampus}
                  <button type="button" aria-label={`Hapus ${b.kampus}`} onClick={() => atur(idJ, pesaing.filter((x) => x.id_ptn !== b.id_ptn).map((x) => x.id_ptn))}>×</button></span>
              ))}
              {pesaing.length < 5 && tersedia.length > 0 && (
                <div style={{ minWidth: 280, flex: '1 1 280px', maxWidth: 380 }}>
                  <PilihKampus id="tambah-pesaing-jurusan" kampus={tersedia} label="" placeholder="Tambah kampus yang membuka jurusan ini"
                    onPilih={(k) => atur(idJ, [...pesaing.map((x) => x.id_ptn), k.id_ptn])} />
                </div>
              )}
            </div>
          </div>

          <div className="tabel-bungkus" style={{ marginTop: 20 }}>
            <table className="tabel">
              <thead><tr><th>Kampus</th><th className="kanan">Pendaftar 2025</th><th className="kanan">Kursi</th><th className="kanan">Pendaftar per kursi</th>
                <th className="kanan">Sejak 2022</th><th>Keterangan</th><th className="kanan">Peringkat nasional</th></tr></thead>
              <tbody>{data.baris.map((b, i) => (
                <tr key={b.id_ptn} className={i === 0 ? 'baris-utama' : undefined} style={{ cursor: 'default' }}>
                  <td><Link to={`/jurusan/${b.id_prodi}?jalur=${jalur}`}>{b.kampus}</Link> <span className="kecil">({b.provinsi})</span></td>
                  <td className="kanan angka">{angka(b.pendaftar)}</td><td className="kanan angka">{angka(b.kursi)}</td>
                  <td className="kanan angka">{b.per_kursi == null ? '–' : angka(b.per_kursi)}</td>
                  <td className="kanan angka"><Ubah nilai={b.ubah_3th} /></td>
                  <td><Lencana kategori={b.kategori} /></td>
                  <td className="kanan angka">{b.peringkat} dari {b.dari}</td>
                </tr>))}</tbody>
            </table>
          </div>

          <div className="baris-kartu" style={{ marginTop: 20 }}>
            <div className="kartu lebar-7">
              <h3>Pendaftar 2021–2025</h3>
              <GarisRiwayat seri={data.baris.map((b, i) => ({
                nama: b.kampus, warna: i === 0 ? '#1E4FD8' : ABU[(i - 1) % ABU.length],
                titik: b.riwayat.map((v, k) => ({ tahun: 2021 + k, nilai: v })).filter((t) => t.nilai != null),
              }))} />
            </div>
            <div className="kartu lebar-5">
              <h3>Pendaftar per kursi 2025</h3>
              <BatangMendatar sorot={data.baris[0].id_ptn} satuan="pendaftar per kursi"
                data={data.baris.map((b) => ({ kunci: b.id_ptn, label: b.kampus, nilai: b.per_kursi || 0 }))} />
            </div>
          </div>
        </>
      )}
    </>
  )
}
