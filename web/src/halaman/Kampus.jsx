import { useEffect, useMemo, useState } from 'react'
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { BatangMendatar, BatangSegmen, GarisKecil, Galat, KolomTahun, Lencana, Memuat, SebaranJurusan } from '../komponen.jsx'
import { useData, useFilter } from '../bantu.jsx'
import { BIDANG, JALUR, KATEGORI, angka, unduhCSV } from '../lib.js'

const KOLOM = [
  { kunci: 'prodi', judul: 'Jurusan' },
  { kunci: 'peminat_2025', judul: 'Pendaftar 2025', kanan: true },
  { kunci: 'daya_tampung_2025', judul: 'Kursi', kanan: true },
  { kunci: 'estimasi', judul: 'Perkiraan', kanan: true, info: 'Jumlah pendaftar yang biasanya didapat jurusan dengan ciri yang sama (bidang, jenjang, kursi, lokasi, jenis kampus), menurut model.' },
  { kunci: 'selisih_persen', judul: 'Pendaftar vs perkiraan', kanan: true, info: 'Seberapa jauh pendaftar 2025 di atas atau di bawah perkiraan. Contoh: 50% di atas = pendaftar 1,5 kali perkiraan.' },
  { kunci: 'ubah_3th', judul: 'Perubahan sejak 2022', kanan: true, info: 'Garis: pendaftar 2021–2025. Angka: perubahan pendaftar 2025 dibanding 2022.' },
  { kunci: 'kategori', judul: 'Keterangan' },
  { kunci: 'peringkat_sejenis', judul: 'Peringkat nasional', kanan: true },
]

function alasan(j) {
  const r = []
  const tanda = (x) => `${x >= 0 ? '+' : '−'}${angka(Math.abs(x))}%`
  if (j.kurang_dari_kursi) r.push(`Pendaftar ${angka(j.peminat_2025)} < ${angka(j.daya_tampung_2025)} kursi`)
  if (j.tren_status === 'turun_sendiri') r.push(`${tanda(j.ubah_3th)} sejak 2022 (kampus lain ${tanda(j.ubah_kampus_lain_3th)})`)
  if (j.turun_beruntun >= 3) r.push(`Turun ${j.turun_beruntun} tahun berturut`)
  return r
}

function Perhatian({ jurusan, jalur }) {
  const daftar = jurusan.filter((j) => j.perhatian)
    .sort((a, b) => (b.kurang_dari_kursi - a.kurang_dari_kursi) || ((b.tren_status === 'turun_sendiri') - (a.tren_status === 'turun_sendiri')) || (a.ubah_3th ?? 0) - (b.ubah_3th ?? 0))
  const lesu = jurusan.filter((j) => j.tren_status === 'ikut_lesu').length
  if (daftar.length === 0) return <div className="panel"><p style={{ margin: 0 }}>Tidak ada jurusan yang memenuhi tanda perhatian di {jalur} 2025. Tetap cek tabel di bawah untuk posisi setiap jurusan.</p></div>
  return (
    <>
      <div className="perhatian">
        {daftar.map((j) => (
          <Link key={j.id_prodi} to={`/jurusan/${j.id_prodi}?jalur=${jalur}`} className="kartu-perhatian">
            <div className="atas-kartu"><b>{j.prodi}</b> <span className="kecil">({j.jenjang})</span><GarisKecil nilai={j.riwayat} warna="#C26A1A" /></div>
            <div className="tanda">{alasan(j).map((a) => <span key={a}>{a}</span>)}</div>
          </Link>
        ))}
      </div>
      {lesu > 0 && <p className="catatan" style={{ marginTop: 12 }}>{lesu} jurusan lain turun bersama tren nasionalnya.</p>}
    </>
  )
}

export default function Kampus() {
  const { slug } = useParams()
  const [cari] = useSearchParams()
  const { idKampus, jalur, setKampus, setJalur } = useFilter()
  const navigasi = useNavigate()
  const { data: meta } = useData('/api/meta')
  // Tautan /kampus/:slug?jalur=... mengisi filter global, lalu halaman memakai filter itu.
  useEffect(() => {
    if (!meta) return
    const k = slug && meta.kampus.find((x) => x.slug === slug)
    if (k) setKampus(k.id_ptn)
    if (cari.get('jalur')) setJalur(cari.get('jalur'))
    if (k || cari.get('jalur')) navigasi('/kampus', { replace: true })
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [meta, slug])
  const kampus = meta?.kampus.find((k) => k.id_ptn === idKampus)
  const { data, galat, memuat } = useData(kampus ? `/api/kampus/${kampus.id_ptn}?jalur=${jalur}` : null)
  const [urut, setUrut] = useState({ kunci: 'selisih_persen', naik: false })
  const [saring, setSaring] = useState(null)
  const [teks, setTeks] = useState('')

  const baris = useMemo(() => {
    if (!data) return []
    const q = teks.trim().toLowerCase()
    return data.jurusan
      .filter((j) => (!saring || j.kategori === saring) && (!q || j.prodi.toLowerCase().includes(q)))
      .sort((a, b) => {
        const x = a[urut.kunci] ?? -Infinity, y = b[urut.kunci] ?? -Infinity
        const s = typeof x === 'string' ? x.localeCompare(y) : (x === y ? 0 : x > y ? 1 : -1)
        return urut.naik ? s : -s
      })
  }, [data, urut, saring, teks])

  const keJurusan = (j) => navigasi(`/jurusan/${j.id_prodi}?jalur=${jalur}`)
  const unduh = () => unduhCSV(`jurusan_${kampus.slug}_${jalur}_2025.csv`, baris, [
    { judul: 'Jurusan', nilai: (j) => j.prodi }, { judul: 'Jenjang', nilai: (j) => j.jenjang },
    { judul: 'Bidang', nilai: (j) => BIDANG[j.kelompok_bidang] }, { judul: 'Pendaftar 2025', nilai: (j) => j.peminat_2025 },
    { judul: 'Kursi 2025', nilai: (j) => j.daya_tampung_2025 }, { judul: 'Perkiraan', nilai: (j) => Math.round(j.estimasi) },
    { judul: 'Batas bawah', nilai: (j) => Math.round(j.batas_bawah) }, { judul: 'Batas atas', nilai: (j) => Math.round(j.batas_atas) },
    { judul: 'Pendaftar vs perkiraan (%)', nilai: (j) => Math.round(j.selisih_persen) }, { judul: 'Keterangan', nilai: (j) => KATEGORI[j.kategori].label },
    { judul: 'Peringkat nasional', nilai: (j) => `${j.peringkat_sejenis} dari ${j.n_sejenis_2025}` },
    { judul: 'Perubahan 2022-2025 (%)', nilai: (j) => (j.ubah_3th == null ? '' : Math.round(j.ubah_3th)) },
    { judul: 'Jurusan sama di kampus lain 2022-2025 (%)', nilai: (j) => (j.ubah_kampus_lain_3th == null ? '' : Math.round(j.ubah_kampus_lain_3th)) },
    { judul: 'Perlu perhatian', nilai: (j) => alasan(j).join('; ') },
  ])

  const perTahun = useMemo(() => {
    if (!data) return []
    return [2021, 2022, 2023, 2024, 2025].map((th, i) => ({ label: String(th), nilai: data.jurusan.reduce((s, j) => s + (j.riwayat?.[i] || 0), 0) }))
  }, [data])
  const teratas = useMemo(() => (data ? [...data.jurusan].sort((a, b) => b.peminat_2025 - a.peminat_2025).slice(0, 8)
    .map((j) => ({ kunci: j.id_prodi, label: `${j.prodi} (${j.jenjang})`, nilai: j.peminat_2025 })) : []), [data])

  if (!meta) return <div className="bungkus halaman"><Memuat /></div>
  return (
    <div className="bungkus halaman">
      <h1 className="judul-hal">{kampus ? kampus.nama : 'Kampus saya'}</h1>
      <p className="meta-hal">{kampus ? `${kampus.provinsi}, ${jalur} 2025` : 'Pilih kampus Anda di bilah atas.'}</p>

      {!kampus && <div className="panel kosong"><p>Pilih kampus Anda di bilah atas untuk melihat semua jurusannya.</p></div>}
      {galat && <Galat pesan={galat} />}
      {memuat && <Memuat />}
      {data && data.jurusan.length === 0 && <div className="panel kosong"><p>Kampus ini tidak membuka jurusan lewat {JALUR[jalur]} pada 2025.</p></div>}
      {data && data.jurusan.length > 0 && (
        <>
          <div className="kpi">
            <div><span className="lbl">Jurusan dibuka</span><span className="nilai">{data.ringkasan.total} <small>jurusan</small></span><span className="ket">lewat {jalur} 2025</span></div>
            <div><span className="lbl">Pendaftar 2025</span><span className="nilai">{angka(data.ringkasan.pendaftar)} <small>pendaftar</small></span><span className="ket">untuk {angka(data.ringkasan.kursi)} kursi</span></div>
            <div><span className="lbl">Persaingan</span><span className="nilai">{angka(data.ringkasan.pendaftar / data.ringkasan.kursi)} <small>pendaftar per kursi</small></span><span className="ket">rata-rata semua jurusan</span></div>
            <div className="peringatan-kpi"><span className="lbl">Perlu perhatian</span><span className="nilai">{data.ringkasan.perhatian} <small>jurusan</small></span><span className="ket">rinciannya di bawah</span></div>
          </div>

          <div className="baris-kartu">
            <div className="kartu lebar-6">
              <h3>Posisi dibanding jurusan serupa</h3>
              <p className="sub">Jumlah jurusan menurut angka pembanding 2025.</p>
              <BatangSegmen satuan="jurusan" bagian={[
                { label: KATEGORI['Di atas wajar'].label, nilai: data.ringkasan.atas, warna: KATEGORI['Di atas wajar'].warna },
                { label: KATEGORI.Wajar.label, nilai: data.ringkasan.wajar, warna: KATEGORI.Wajar.warna },
                { label: KATEGORI['Di bawah wajar'].label, nilai: data.ringkasan.bawah, warna: KATEGORI['Di bawah wajar'].warna },
              ]} />
              <p style={{ margin: '14px 0 0' }}><Link className="tombol kedua" to="/banding">Bandingkan dengan kampus pesaing</Link></p>
            </div>
            <div className="kartu lebar-6">
              <h3>Pendaftaran per tahun</h3>
              <p className="sub">Jumlah pendaftar jurusan yang dibuka pada 2025, per tahun.</p>
              <KolomTahun data={perTahun} satuan="pendaftaran" tinggi={170} />
            </div>
          </div>

          <h2 className="bagian" style={{ marginTop: 20 }}>Perlu perhatian</h2>
          <p className="bagian-sub">Jurusan yang pendaftarnya kalah dari jumlah kursi, turun tiga tahun berturut-turut, atau turun lebih dari 15% sejak 2022 dan setidaknya 20 poin lebih buruk daripada jurusan yang sama di kampus lain. Klik untuk melihat rinciannya.</p>
          <Perhatian jurusan={data.jurusan} jalur={jalur} />

          <div className="baris-kartu" style={{ marginTop: 20 }}>
            <div className="kartu lebar-7">
              <h3>Posisi setiap jurusan</h3>
              <p className="sub">Tiap titik satu jurusan. Makin ke kanan, makin ramai dibanding perkiraan untuk jurusan serupa.</p>
              <SebaranJurusan jurusan={data.jurusan} onPilih={keJurusan} />
            </div>
            <div className="kartu lebar-5">
              <h3>Pendaftar terbanyak 2025</h3>
              <p className="sub">Delapan jurusan teratas di kampus ini.</p>
              <BatangMendatar data={teratas} satuan="pendaftar" />
            </div>
          </div>

          <h2 className="bagian">Daftar jurusan</h2>
          <div className="saring">
            <input className="isian" style={{ maxWidth: 260, height: 38 }} placeholder="Cari jurusan" value={teks} onChange={(e) => setTeks(e.target.value)} aria-label="Cari jurusan" />
            <button type="button" aria-pressed={!saring} onClick={() => setSaring(null)}>Semua</button>
            {Object.entries(KATEGORI).map(([k, v]) => (
              <button key={k} type="button" aria-pressed={saring === k} onClick={() => setSaring(saring === k ? null : k)}><i style={{ background: v.warna }} />{v.label}</button>
            ))}
            <button type="button" onClick={unduh} style={{ marginLeft: 'auto' }}>Unduh tabel (CSV)</button>
          </div>
          <div className="tabel-bungkus">
            <table className="tabel">
              <thead><tr>{KOLOM.map((k) => (
                <th key={k.kunci} className={k.kanan ? 'kanan' : undefined} aria-sort={urut.kunci === k.kunci ? (urut.naik ? 'ascending' : 'descending') : 'none'}>
                  <button type="button" title={k.info} onClick={() => setUrut({ kunci: k.kunci, naik: urut.kunci === k.kunci ? !urut.naik : k.kunci === 'prodi' })}>
                    {k.judul}{urut.kunci === k.kunci ? (urut.naik ? ' ▲' : ' ▼') : ''}
                  </button>
                </th>))}</tr></thead>
              <tbody>
                {baris.map((j) => (
                  <tr key={j.id_prodi} onClick={() => keJurusan(j)}>
                    <td><Link to={`/jurusan/${j.id_prodi}?jalur=${jalur}`} onClick={(e) => e.stopPropagation()}>{j.prodi}</Link> <span className="kecil">({j.jenjang})</span></td>
                    <td className="kanan angka">{angka(j.peminat_2025)}</td>
                    <td className="kanan angka">{angka(j.daya_tampung_2025)}</td>
                    <td className="kanan angka">{angka(j.estimasi)}</td>
                    <td className="kanan angka">{Math.round(j.selisih_persen) === 0 ? 'sama' : <>{angka(Math.abs(j.selisih_persen))}% <span className="kecil">{j.selisih_persen > 0 ? 'di atas' : 'di bawah'}</span></>}</td>
                    <td className="kanan"><span className="tren-sel"><GarisKecil nilai={j.riwayat || []} lebar={60} warna={j.perhatian ? '#C26A1A' : '#475569'} />
                      <span className="angka kecil">{j.ubah_3th == null ? '' : `${j.ubah_3th >= 0 ? '+' : '−'}${angka(Math.abs(j.ubah_3th))}%`}</span></span></td>
                    <td><Lencana kategori={j.kategori} /></td>
                    <td className="kanan angka">{j.peringkat_sejenis} dari {j.n_sejenis_2025}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {baris.length === 0 && <p className="kecil">Tidak ada jurusan yang cocok dengan pencarian ini.</p>}
          <dl className="keterangan-kolom">
            <div><dt>Perkiraan</dt><dd>Jumlah pendaftar yang biasanya didapat jurusan dengan ciri yang sama (bidang, jenjang, kursi, lokasi, jenis kampus), menurut model.</dd></div>
            <div><dt>Pendaftar vs perkiraan</dt><dd>Pendaftar 2025 dibanding perkiraan. Contoh: perkiraan 400 dan pendaftar 600 berarti <b>50% di atas</b>; pendaftar 300 berarti <b>25% di bawah</b>.</dd></div>
            <div><dt>Perubahan sejak 2022</dt><dd>Garis kecil menunjukkan pendaftar 2021–2025; angkanya perubahan pendaftar 2025 dibanding 2022.</dd></div>
            <div><dt>Peringkat nasional</dt><dd>Urutan pendaftar di antara semua kampus yang membuka jurusan yang sama.</dd></div>
          </dl>
        </>
      )}
    </div>
  )
}
