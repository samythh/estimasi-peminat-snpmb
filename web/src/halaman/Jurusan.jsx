import { useEffect, useMemo } from 'react'
import { Link, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { BatangMendatar, Galat, GarisRiwayat, Lencana, Memuat, Pengukur, Peta, Piktogram } from '../komponen.jsx'
import { batasPandang, koordinatProvinsi, useData, useFilter } from '../bantu.jsx'
import { JALUR, KATEGORI, angka, persen } from '../lib.js'

function kalimat(j) {
  const arah = j.peminat_2025 >= j.estimasi ? 'lebih banyak' : 'lebih sedikit'
  const dasar = j.dasar === 'tanpa_riwayat_sendiri'
    ? `jurusan yang sama di ${angka(j.jumlah_ptn_sejenis_2024)} kampus negeri lain`
    : 'jurusan dengan ciri serupa (belum ada jurusan yang sama di kampus lain pada tahun sebelumnya)'
  const akhir = {
    'Di atas wajar': 'Angka ini melewati batas atas, jadi jurusan ini lebih ramai dari biasanya.',
    'Wajar': 'Angka ini masih di dalam kisaran biasa, jadi tergolong wajar.',
    'Di bawah wajar': 'Angka ini di bawah batas bawah, jadi jurusan ini lebih sepi dari biasanya.',
  }[j.kategori]
  return <>Berdasarkan {dasar}, jurusan seperti ini biasanya diminati sekitar <b>{angka(j.estimasi)} orang</b>. Kenyataannya {angka(j.peminat_2025)} orang,
    {' '}{angka(Math.abs(j.selisih_persen))}% {arah} dari perkiraan. {akhir}</>
}

function Pasar({ id }) {
  const { data, galat } = useData(`/api/pasar/${id}`)
  const { data: peta } = useData('/api/peta')
  const titik = useMemo(() => (peta ? koordinatProvinsi(peta.titik) : {}), [peta])
  const tampil = useMemo(() => {
    if (!data || !peta) return null
    const maks = Math.max(...data.per_provinsi.map((p) => p.ke_kampus_lain), 1)
    const sasaran = data.per_provinsi.filter((p) => data.sasaran.includes(p.provinsi))
      .sort((a, b) => data.sasaran.indexOf(a.provinsi) - data.sasaran.indexOf(b.provinsi))
    return {
      warna: Object.fromEntries(data.per_provinsi.map((p) => [p.provinsi, Math.sqrt(p.ke_kampus_lain / maks)])),
      teks: Object.fromEntries(data.per_provinsi.map((p) => [p.provinsi,
        `${p.provinsi}: ${angka(p.semua)} pendaftar jurusan serupa, ${angka(p.ke_kampus_ini)} ke kampus ini (${persen(p.porsi || 0, 1)})`])),
      nomor: sasaran.map((p, i) => ({ posisi: titik[p.provinsi], teks: String(i + 1), judul: p.provinsi })).filter((n) => n.posisi),
      asal: titik[data.provinsi_kampus], sasaran,
      teratas: data.per_provinsi.slice(0, 8),
    }
  }, [data, peta, titik])
  if (galat) return null
  if (!tampil) return <Memuat />
  return (
    <>
      <h2 className="bagian">Sasaran promosi</h2>
      <p className="bagian-sub">
        Dari {angka(data.pendaftar_semua)} pendaftar SNBT {data.tahun} ke {data.prodi} di {data.jumlah_kampus_serupa} kampus, {angka(data.pendaftar_kampus_ini)} ({persen(data.porsi_total, 1)}) memilih kampus ini.
        Peta menunjukkan provinsi asal pendaftar jurusan serupa yang memilih kampus lain. Nomor adalah provinsi besar yang porsinya ke kampus ini kurang dari separuh porsi rata-ratanya.
      </p>
      <div className="grid-peta">
        <Peta warnaProvinsi={tampil.warna} teksProvinsi={tampil.teks} warna="#4656B0" nomor={tampil.nomor} asal={tampil.asal}
          bingkai={[[94.5, -11.2], [141.2, 6.2]]} />
        <div>
          {tampil.sasaran.length > 0 ? (
            <>
              <p className="kecil" style={{ marginTop: 0 }}>Provinsi yang belum tergarap, dimulai dari pulau yang sama ({data.pulau}):</p>
              <ol className="daftar-nomor">{tampil.sasaran.map((p, i) => (
                <li key={p.provinsi}><span className="n">{i + 1}</span><span>{p.provinsi}<small className="kecil" style={{ display: 'block' }}>{angka(p.ke_kampus_lain)} ke kampus lain, {angka(p.ke_kampus_ini)} ke sini</small></span><b>{persen(p.porsi || 0, 1)}</b></li>))}
              </ol>
            </>
          ) : <p className="kecil" style={{ marginTop: 0 }}>Tidak ada provinsi besar yang porsinya jauh di bawah rata-rata. Jangkauan jurusan ini sudah merata.</p>}
          <p className="kecil" style={{ marginTop: 12 }}>Titik kuning: provinsi kampus. Angka di kanan: porsi pendaftar provinsi itu yang memilih kampus ini. Ini pola pendaftaran, bukan jaminan bahwa promosi akan menambah pendaftar.</p>
        </div>
      </div>
    </>
  )
}

export default function Jurusan({ idTetap, tertanam = false }) {
  const params = useParams()
  const id = String(idTetap ?? params.id)
  const navigasi = useNavigate()
  const [cari, setCari] = useSearchParams()
  const filter = useFilter()
  const jalur = filter.jalur
  useEffect(() => {
    const dariTautan = cari.get('jalur')
    if (dariTautan && dariTautan !== filter.jalur) filter.setJalur(dariTautan)
    if (dariTautan) setCari({}, { replace: true })
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [cari])
  const { data, galat, memuat } = useData(`/api/jurusan/${id}?jalur=${jalur}`)

  const peta = useMemo(() => {
    if (!data) return null
    const maks = Math.max(...data.kampus_lain.map((k) => k.peminat_2025))
    return {
      titik: data.kampus_lain.map((k) => ({
        posisi: [k.lon, k.lat], warna: KATEGORI[k.kategori].warna, r: 5 + 13 * Math.sqrt(k.peminat_2025 / maks),
        judul: k.kampus, keterangan: `${angka(k.peminat_2025)} pendaftar 2025 · ${KATEGORI[k.kategori].label.toLowerCase()}${k.id_prodi === Number(id) ? ' · kampus ini' : ''}`, tebal: k.id_prodi === Number(id),
      })),
    }
  }, [data, id])

  if (galat) return <div className="bungkus halaman"><Galat pesan={galat} /><p><Link to="/kampus">Kembali ke daftar kampus</Link></p></div>
  if (memuat || !data) return <div className="bungkus halaman"><Memuat /></div>
  const j = data.jurusan
  const urut = data.kampus_lain
  const posisi = urut.findIndex((k) => k.id_prodi === Number(id))
  const batang = urut.slice(0, 10).map((k, i) => ({ kunci: k.id_prodi, label: `${i + 1}. ${k.kampus}`, nilai: k.peminat_2025 }))
  if (posisi >= 10) batang.push({ kunci: urut[posisi].id_prodi, label: `${posisi + 1}. ${urut[posisi].kampus}`, nilai: urut[posisi].peminat_2025 })

  return (
    <div className="bungkus halaman">
      <div className="hanya-cetak kepala-cetak">Atlas Peminat PTN, laporan jurusan. Data SNPMB {JALUR[jalur]} 2021–2025, dicetak {new Date().toLocaleDateString('id-ID', { day: 'numeric', month: 'long', year: 'numeric' })}</div>
      <div className="remah-baris">
        <div className="remah"><Link to={`/kampus/${j.kampus_slug}`}>{j.kampus}</Link> / {j.prodi}</div>
        <div className="aksi-jurusan tanpa-cetak">
          {j.id_ptn === filter.idKampus && <Link className="tombol kedua" to={`/banding?mode=jurusan&jurusan=${id}`}>Bandingkan dengan pesaing</Link>}
          {!tertanam && filter.idJurusan !== Number(id) && j.id_ptn === filter.idKampus && (
            <button type="button" className="tombol kedua" onClick={() => { filter.setJurusan(Number(id)); navigasi('/jurusan-saya') }}>Jadikan jurusan saya</button>)}
          <button type="button" className="tombol kedua" onClick={() => window.print()}>Unduh laporan (PDF)</button>
        </div>
      </div>
      <h1 className="judul-hal">{j.prodi} <span style={{ color: 'var(--tinta-3)', fontWeight: 600 }}>({j.jenjang})</span></h1>

      <section className="vonis">
        <div className="kecil">{j.kampus}, {JALUR[jalur]} 2025</div>
        <div className="vonis-atas"><span className="angka-besar angka">{angka(j.peminat_2025)}<small>pendaftar</small></span><Lencana kategori={j.kategori} /></div>
        <p className="kalimat">{kalimat(j)}</p>
        <Pengukur nyata={j.peminat_2025} tebak={j.estimasi} bawah={j.batas_bawah} atas={j.batas_atas} />
      </section>

      {data.perkiraan_ke_depan && (() => {
        const p = data.perkiraan_ke_depan
        const [t1, t2] = p.tahun
        const ubahKursi = p.kursi_2026 != null && p.kursi_2025 != null ? p.kursi_2026 - p.kursi_2025 : null
        const ket = { 1: 'seleksi sudah berjalan, angkanya belum dibuka SNPMB', 2: 'untuk perencanaan' }
        return (
          <section className="kartu kartu-2026">
            <h3>Perkiraan ke depan</h3>
            <p className="sub">Dari pendaftar {p.dasar} ({angka(t1.estimasi)}), data terbaru yang sudah dibuka SNPMB.</p>
            <div className="baris-2026 empat">
              {p.tahun.map((t) => (
                <div key={t.tahun}>
                  <span className="lbl">Pendaftar {t.tahun}</span>
                  <b className="angka">±{angka(t.estimasi)}</b>
                  <small>kisaran {angka(t.bawah)}–{angka(t.atas)}</small>
                  <small className="ket-tahun">{ket[t.jarak]}</small>
                </div>))}
              <div><span className="lbl">Kursi 2026</span><b className="angka">{p.kursi_2026 == null ? '–' : angka(p.kursi_2026)}</b>
                <small>{ubahKursi == null ? 'belum tercatat' : ubahKursi === 0 ? 'sama dengan 2025' : `${ubahKursi > 0 ? '+' : '−'}${angka(Math.abs(ubahKursi))} dari 2025`}</small>
                <small className="ket-tahun">kursi 2027 belum diumumkan</small></div>
              <div><span className="lbl">Pendaftar per kursi</span><b className="angka">{p.per_kursi_2026 == null ? '–' : `±${angka(p.per_kursi_2026)}`}</b><small>pendaftar {p.dasar} dibagi kursi 2026</small></div>
            </div>
            <p className="catatan">Perkiraan sama dengan pendaftar {p.dasar}: cara paling tepat untuk jurusan lama. Kisaran makin lebar untuk tahun yang makin jauh; dalam uji bergiliran 2021–2025, kisaran memuat sekitar {persen(t1.cakupan)} jurusan untuk satu tahun ke depan dan {persen(t2.cakupan)} untuk dua tahun ke depan (rata-rata meleset ±{angka(t1.mae)} dan ±{angka(t2.mae)} pendaftar).</p>
          </section>
        )
      })()}

      <div className="grid-2" style={{ marginTop: 20 }}>
        <div className="panel">
          {j.daya_tampung_2025 > 0
            ? <Piktogram perKursi={j.peminat_2025 / j.daya_tampung_2025} keterangan={`berebut satu kursi. Ada ${angka(j.daya_tampung_2025)} kursi pada 2025.`} />
            : <p className="kecil">Jumlah kursi 2025 tidak tercatat.</p>}
        </div>
        <div className="panel peringkat">
          <span className="medali">#{j.peringkat_sejenis}</span>
          <p>Peringkat ke-{j.peringkat_sejenis} dari <b>{j.n_sejenis_2025} kampus negeri</b> yang membuka {j.nama_baku} ({j.jenjang}) di {jalur}, diurutkan dari pendaftar terbanyak.</p>
        </div>
      </div>

      <h2 className="bagian">Pendaftar dan kursi 2021–2025</h2>
      <p className="bagian-sub">Garis putus-putus menunjukkan jurusan yang sama di kampus lain pada umumnya (nilai tengah).</p>
      <div className="grid-peta">
        <div className="panel">
          <GarisRiwayat seri={[
            { nama: `${j.prodi}, ${j.kampus}`, warna: '#1E4FD8', titik: data.riwayat.map((r) => ({ tahun: r.tahun, nilai: r.peminat })) },
            { nama: 'Kampus lain pada umumnya', warna: '#9AA6B2', putus: true, titik: data.median_kampus_lain.map((r) => ({ tahun: r.tahun, nilai: r.peminat })) },
          ]} />
        </div>
        <div className="tabel-bungkus">
          <table className="tabel">
            <thead><tr><th>Tahun</th><th className="kanan">Pendaftar</th><th className="kanan">Kursi</th><th className="kanan">Per kursi</th></tr></thead>
            <tbody>{data.riwayat.map((r) => (
              <tr key={r.tahun} style={{ cursor: 'default' }}>
                <td>{r.tahun}</td><td className="kanan angka">{angka(r.peminat)}</td><td className="kanan angka">{angka(r.daya_tampung)}</td>
                <td className="kanan angka">{r.daya_tampung ? angka(r.peminat / r.daya_tampung) : '–'}</td>
              </tr>))}</tbody>
          </table>
        </div>
      </div>

      <h2 className="bagian">Dibanding kampus lain</h2>
      <p className="bagian-sub">Sepuluh kampus dengan pendaftar terbanyak untuk {j.nama_baku} ({j.jenjang}) di {jalur} 2025{posisi >= 10 ? ', ditambah kampus ini' : ''}.</p>
      <div className="panel"><BatangMendatar data={batang} sorot={Number(id)} satuan="pendaftar" /></div>

      <h2 className="bagian">Peta kampus yang membuka jurusan ini</h2>
      <p className="bagian-sub">Warna menunjukkan keterangan tiap kampus; lingkaran bertepi gelap adalah kampus ini. Kampus digambar di sekitar provinsinya, bukan di alamat persisnya.</p>
      <Peta titik={peta.titik} bingkai={batasPandang(data.kampus_lain.map((k) => [k.lon, k.lat]))} />
      <div className="legenda">{Object.values(KATEGORI).map((k) => <span key={k.kelas}><i style={{ background: k.warna }} />{k.label}</span>)}</div>

      {data.ada_asal && <Pasar id={id} />}

      {data.ada_asal && (
        <p style={{ marginTop: 24 }} className="tanpa-cetak">
          <Link className="tombol kedua" to={`/peta?jurusan=${id}`}>Lihat dari provinsi mana pendaftarnya datang</Link>
        </p>
      )}
    </div>
  )
}
