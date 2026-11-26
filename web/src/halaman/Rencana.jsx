import { useEffect, useMemo, useRef, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { BatangMendatar, Galat, Memuat, Pengukur, Piktogram, PilihKampus, Saklar } from '../komponen.jsx'
import { useData, useFilter } from '../bantu.jsx'
import { BIDANG, JALUR, angka, api, kirim } from '../lib.js'

const JENJANG = { S1: 'S1 (sarjana)', D4: 'D4 (sarjana terapan)', D3: 'D3 (diploma)' }

function useTunda(nilai, ms = 400) {
  const [v, setV] = useState(nilai)
  useEffect(() => { const t = setTimeout(() => setV(nilai), ms); return () => clearTimeout(t) }, [nilai, ms])
  return v
}

// Layar pemuatan: tahapan proses yang benar-benar dikerjakan server, satu fakta data yang berganti, dan bilah kemajuan.
const DURASI_MIN = 2600
function Memproses({ tebakan, rumpunLabel, selesai, fakta }) {
  const pembanding = tebakan?.jumlah_kampus_lain > 0
  const langkah = [
    'Mengenali nama jurusan di katalog SNPMB',
    pembanding ? `Ditemukan ${tebakan.jumlah_kampus_lain} kampus lain dengan jurusan yang sama` : 'Mencari jurusan yang sama di 144 PTN',
    `Menyusun ciri kampus dan rumpun ${rumpunLabel || 'bidang'}`,
    'Menjalankan model XGBoost',
    'Menghitung kisaran dari galat validasi',
  ]
  const [ke, setKe] = useState(0)
  const [f, setF] = useState(0)
  useEffect(() => {
    const t = setInterval(() => setKe((k) => Math.min(k + 1, langkah.length - 1)), DURASI_MIN / langkah.length)
    const u = setInterval(() => setF((x) => (x + 1) % fakta.length), 1600)
    return () => { clearInterval(t); clearInterval(u) }
  }, [langkah.length, fakta.length])
  const aktif = selesai ? langkah.length : ke
  const persen = selesai ? 100 : Math.round(((ke + 0.6) / langkah.length) * 100)
  return (
    <div className="panel memproses" role="status" aria-live="polite">
      <div className="gelombang" aria-hidden="true">{[0, 1, 2, 3, 4, 5, 6].map((i) => <span key={i} style={{ animationDelay: `${i * 0.11}s` }} />)}</div>
      <ol className="langkah">
        {langkah.map((l, i) => (
          <li key={l} className={i < aktif ? 'beres' : i === aktif ? 'jalan' : undefined}>
            <i aria-hidden="true">{i < aktif ? '✓' : ''}</i>{l}
          </li>
        ))}
      </ol>
      <div className="progres" aria-hidden="true"><span style={{ width: `${persen}%` }} /></div>
      <p className="fakta-berganti" key={f}>{fakta[f]}</p>
    </div>
  )
}

export default function Rencana() {
  const { hash } = useLocation()
  const { data: meta } = useData('/api/meta')
  const filter = useFilter()
  const [isian, setIsian] = useState({ id_ptn: filter.idKampus, nama: '', jenjang: 'S1', jalur: filter.jalur, kursi: 40, portofolio: 'Tidak Ada', rumpun: '' })
  const [tebakan, setTebakan] = useState(null)
  const [hasil, setHasil] = useState(null)
  const [galat, setGalat] = useState(null)
  const [menghitung, setMenghitung] = useState(false)
  const [selesai, setSelesai] = useState(false)
  const hidup = useRef(true)
  useEffect(() => () => { hidup.current = false }, [])
  const ubah = (k, v) => { setIsian((s) => ({ ...s, [k]: v })); setHasil(null) }
  const nama = useTunda(isian.nama)

  useEffect(() => {
    if (nama.trim().length < 2) { setTebakan(null); return }
    const q = new URLSearchParams({ nama, jenjang: isian.jenjang, jalur: isian.jalur, ...(isian.id_ptn ? { id_ptn: isian.id_ptn } : {}) })
    let hidup = true
    api(`/api/tebak?${q}`).then((t) => { if (!hidup) return; setTebakan(t); setIsian((s) => ({ ...s, rumpun: t.rumpun || s.rumpun })) }).catch(() => {})
    return () => { hidup = false }
  }, [nama, isian.jenjang, isian.jalur, isian.id_ptn])

  useEffect(() => { if (hash === '#diumumkan') document.getElementById('diumumkan')?.scrollIntoView() }, [hash, meta])

  const hitung = async (e) => {
    e.preventDefault()
    setGalat(null); setHasil(null); setSelesai(false); setMenghitung(true)
    const mulai = Date.now()
    const tunggu = (ms) => new Promise((r) => setTimeout(r, ms))
    try {
      const h = await kirim('/api/perkiraan', { ...isian, kursi: Number(isian.kursi), rumpun: isian.rumpun || null })
      await tunggu(Math.max(0, DURASI_MIN - (Date.now() - mulai)))
      if (!hidup.current) return
      setSelesai(true)
      await tunggu(450)
      if (hidup.current) setHasil(h)
    } catch (er) { if (hidup.current) { setGalat(er.message); setHasil(null) } }
    finally { if (hidup.current) setMenghitung(false) }
  }
  const siap = isian.id_ptn && isian.nama.trim().length >= 3 && isian.kursi >= 5 && isian.rumpun
  const kampusNama = meta?.kampus.find((k) => k.id_ptn === isian.id_ptn)?.nama

  if (!meta) return <div className="bungkus halaman"><Memuat /></div>
  return (
    <div className="bungkus halaman">
      <h1 className="judul-hal">Rencanakan jurusan baru</h1>
      <p className="meta-hal">Perkiraan pendaftar untuk jurusan yang akan dibuka</p>

      <div className="grid-peta">
        <form className="panel form-rencana" onSubmit={hitung}>
          <PilihKampus kampus={meta.kampus} nilai={isian.id_ptn} onPilih={(k) => ubah('id_ptn', k.id_ptn)} />
          <div>
            <label className="label" htmlFor="nama-jurusan">Nama jurusan</label>
            <input id="nama-jurusan" className="isian" placeholder="Contoh: Bisnis Digital" value={isian.nama} maxLength={120} onChange={(e) => ubah('nama', e.target.value)} />
            <div className="tebakan" aria-live="polite">
              {tebakan && (tebakan.jumlah_kampus_lain > 0
                ? <>Dikenali sebagai <b>{tebakan.nama_baku}</b>; sudah dibuka di <b>{tebakan.jumlah_kampus_lain} kampus lain</b> ({isian.jenjang}, {isian.jalur}).</>
                : <>Belum ada kampus lain yang membuka <b>{tebakan.nama_baku}</b> ({isian.jenjang}, {isian.jalur}) dengan nama persis ini.{tebakan.saran?.length ? ' Mungkin maksud Anda salah satu nama di bawah, sesuai penulisan di katalog SNPMB:' : ' Perkiraan akan lebih kasar karena tidak ada pembanding.'}</>)}
            </div>
            {tebakan && tebakan.jumlah_kampus_lain === 0 && tebakan.saran?.length > 0 && (
              <div className="saran-nama">
                {tebakan.saran.map((s) => (
                  <button key={s.nama + s.jenjang} type="button" onClick={() => { setIsian((v) => ({ ...v, nama: s.nama, jenjang: s.jenjang })); setHasil(null) }}>
                    <b>{s.nama}</b> <span>{s.jenjang}, {s.jumlah_kampus} kampus, rata-rata {angka(s.rata_pendaftar)} pendaftar</span>
                  </button>
                ))}
              </div>
            )}
          </div>
          <div className="baris">
            <div><label className="label" htmlFor="jenjang">Jenjang</label>
              <select id="jenjang" className="pilihan" value={isian.jenjang} onChange={(e) => ubah('jenjang', e.target.value)}>
                {Object.entries(JENJANG).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select></div>
            <div><label className="label" htmlFor="kursi">Jumlah kursi</label>
              <input id="kursi" className="isian" type="number" min="5" max="1000" value={isian.kursi} onChange={(e) => ubah('kursi', e.target.value)} /></div>
          </div>
          <Saklar label="Jalur masuk" nilai={isian.jalur} pilihan={JALUR} onUbah={(v) => ubah('jalur', v)} />
          <div className="baris">
            <div><label className="label" htmlFor="bidang">Rumpun bidang {tebakan?.rumpun && <span className="kecil">(ditebak dari nama)</span>}</label>
              <select id="bidang" className="pilihan" value={isian.rumpun} onChange={(e) => ubah('rumpun', e.target.value)}>
                <option value="">Pilih bidang</option>
                {meta.kelompok.map((k) => (
                  <optgroup key={k} label={BIDANG[k]}>
                    {meta.rumpun.filter((r) => r.kelompok === k).map((r) => <option key={r.kode} value={r.kode}>{r.label}</option>)}
                  </optgroup>))}</select></div>
            <div><label className="label" htmlFor="portofolio">Syarat portofolio</label>
              <select id="portofolio" className="pilihan" value={isian.portofolio} onChange={(e) => ubah('portofolio', e.target.value)}>
                {meta.portofolio.map((p) => <option key={p} value={p}>{p}</option>)}</select></div>
          </div>
          <button className="tombol" type="submit" disabled={!siap || menghitung}>{menghitung ? 'Menghitung…' : 'Hitung perkiraan'}</button>
          {!siap && <p className="kecil" style={{ margin: 0 }}>Lengkapi kampus, nama jurusan, jumlah kursi, dan bidang ilmu.</p>}
        </form>

        <div>
          {galat && <Galat pesan={galat} />}
          {menghitung && (
            <Memproses tebakan={tebakan} selesai={selesai} rumpunLabel={meta.rumpun.find((r) => r.kode === isian.rumpun)?.label}
              fakta={[
                `Model belajar dari pendaftar ${meta.ringkas.kampus} PTN, 2021–2025.`,
                `${meta.rumpun.length} rumpun bidang, dari Informatika sampai Kehutanan.`,
                `${new Intl.NumberFormat('id-ID').format(meta.nasional[isian.jalur].kurang_dari_kursi)} jurusan ${isian.jalur} 2025 punya pendaftar lebih sedikit dari kursinya.`,
                'Kisaran dibuat agar memuat delapan dari sepuluh jurusan.',
              ]} />
          )}
          {!hasil && !galat && !menghitung && (
            <div className="panel kosong">
              <svg viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="26" fill="#E6E9F5" /><path d="M20 40 L30 28 L37 34 L46 22" stroke="#2B3A8C" strokeWidth="4" fill="none" strokeLinecap="round" /></svg>
              <p>Hasil perkiraan muncul di sini setelah rencana diisi.</p>
            </div>
          )}
          {hasil && (
            <section className="vonis">
              <div className="kecil">{hasil.nama_baku} ({isian.jenjang}), {kampusNama}, {JALUR[isian.jalur]}</div>
              <div className="vonis-atas"><span className="angka-besar angka">±{angka(hasil.estimasi)}<small>pendaftar per tahun</small></span></div>
              <dl className="ringkas-hasil">
                <div><dt>Kisaran</dt><dd>{angka(hasil.bawah)}–{angka(hasil.atas)}</dd></div>
                {hasil.jumlah_kampus_lain > 0
                  ? <div><dt>Jurusan sama di kampus lain</dt><dd>{hasil.jumlah_kampus_lain} kampus, rata-rata {angka(hasil.rata_kampus_lain)}</dd></div>
                  : <div><dt>Dasar</dt><dd>Rumpun {hasil.rumpun_label}</dd></div>}
                {hasil.pembanding_rumpun && <div><dt>Nilai tengah rumpun</dt><dd>{angka(hasil.pembanding_rumpun.median)} ({hasil.pembanding_rumpun.n} jurusan)</dd></div>}
              </dl>
              <Pengukur tebak={hasil.estimasi} bawah={hasil.bawah} atas={hasil.atas} />
              <div style={{ marginTop: 18 }}><Piktogram perKursi={hasil.estimasi / isian.kursi} keterangan={`diperkirakan berebut satu kursi (${angka(isian.kursi)} kursi).`} /></div>
              {hasil.sudah_ada_di_kampus && (
                <p className="peringatan">Kampus ini sudah membuka {hasil.sudah_ada_di_kampus.prodi} ({isian.jenjang}) dengan {angka(hasil.sudah_ada_di_kampus.peminat_2025)} pendaftar pada 2025.{' '}
                  <Link to={`/jurusan/${hasil.sudah_ada_di_kampus.id_prodi}?jalur=${isian.jalur}`}>Lihat datanya</Link>.</p>)}
              {hasil.jumlah_kampus_lain === 0 && (
                <p className="peringatan">Model membaca rumpun dan ciri kampus, bukan nama jurusan. Anggap angka ini titik awal.</p>)}
            </section>
          )}
          {hasil?.sinyal?.length > 0 && (
            <section className="kartu sinyal" style={{ marginTop: 16 }}>
              <h3>Sinyal keputusan</h3>
              <p className="ringkas-sinyal">
                <b>{hasil.sinyal.filter((s) => s.jenis === 'baik').length}</b> mendukung,{' '}
                <b>{hasil.sinyal.filter((s) => s.jenis === 'waspada').length}</b> perlu diwaspadai
              </p>
              <ul>{hasil.sinyal.map((s) => (
                <li key={s.judul} className={s.jenis}>
                  <i aria-hidden="true">{s.jenis === 'baik' ? '✓' : s.jenis === 'waspada' ? '!' : '•'}</i>
                  <div><b>{s.judul}</b><span>{s.isi}</span></div>
                </li>))}</ul>
              <p className="catatan">Pola dari data SNPMB 2021–2025, bukan rekomendasi pasti.</p>
            </section>
          )}
        </div>
      </div>

      {hasil?.variasi_kursi && (
        <>
          <h2 className="bagian">Bagaimana jika jumlah kursinya berbeda?</h2>
          <p className="bagian-sub">Perkiraan pendaftar untuk beberapa pilihan jumlah kursi, dengan ciri lain tetap. Ini menunjukkan kepekaan model, bukan jaminan bahwa menambah kursi menambah peminat.</p>
          <div className="tabel-bungkus">
            <table className="tabel">
              <thead><tr><th>Jumlah kursi</th><th className="kanan">Perkiraan pendaftar</th><th className="kanan">Kisaran</th><th className="kanan">Pendaftar per kursi</th></tr></thead>
              <tbody>{hasil.variasi_kursi.map((v) => (
                <tr key={v.kursi} className={v.kursi === Number(isian.kursi) ? 'dipilih' : undefined} style={{ cursor: 'default' }}>
                  <td>{angka(v.kursi)}{v.kursi === Number(isian.kursi) ? ' (rencana Anda)' : ''}</td>
                  <td className="kanan angka">±{angka(v.estimasi)}</td><td className="kanan angka">{angka(v.bawah)}–{angka(v.atas)}</td>
                  <td className="kanan angka">{angka(v.estimasi / v.kursi)}</td>
                </tr>))}</tbody>
            </table>
          </div>
        </>
      )}

      {hasil?.kampus_lain?.length > 0 && (
        <>
          <h2 className="bagian">Jurusan yang sama di kampus lain (2025)</h2>
          <p className="bagian-sub">Sepuluh kampus dengan pendaftar terbanyak. Gunakan sebagai pembanding saat menentukan target.</p>
          <div className="panel"><BatangMendatar satuan="pendaftar" data={[...hasil.kampus_lain].sort((a, b) => b.peminat_2025 - a.peminat_2025).slice(0, 10)
            .map((k, i) => ({ kunci: k.kampus, label: `${i + 1}. ${k.kampus}`, nilai: k.peminat_2025 }))} /></div>
        </>
      )}

      <DaftarDiumumkan />
    </div>
  )
}

function DaftarDiumumkan() {
  const [jalur, setJalur] = useState('SNBT')
  const [teks, setTeks] = useState('')
  const { data, memuat } = useData(`/api/jurusan-baru?jalur=${jalur}`)
  const baris = useMemo(() => {
    const q = teks.trim().toLowerCase()
    return (data || []).filter((d) => !q || d.prodi.toLowerCase().includes(q) || d.kampus.toLowerCase().includes(q))
  }, [data, teks])
  return (
    <section id="diumumkan">
      <h2 className="bagian">Jurusan baru 2026 yang sudah diumumkan</h2>
      <p className="bagian-sub">Jurusan yang tercatat baru di katalog SNPMB 2026 dan belum punya riwayat pendaftar, beserta perkiraannya.</p>
      <div className="saring">
        <Saklar nilai={jalur} pilihan={JALUR} onUbah={setJalur} />
        <input className="isian" style={{ maxWidth: 300, height: 38 }} placeholder="Cari jurusan atau kampus" value={teks} onChange={(e) => setTeks(e.target.value)} aria-label="Cari jurusan baru" />
        {data && <span className="kecil">{baris.length} jurusan</span>}
      </div>
      {memuat ? <Memuat /> : (
        <div className="tabel-bungkus" style={{ maxHeight: 460, overflowY: 'auto' }}>
          <table className="tabel">
            <thead><tr><th>Jurusan</th><th>Kampus</th><th className="kanan">Kursi</th><th className="kanan">Perkiraan pendaftar</th><th className="kanan">Kisaran</th><th>Dasar</th></tr></thead>
            <tbody>{baris.map((d) => (
              <tr key={d.id_prodi} style={{ cursor: 'default' }}>
                <td><b>{d.prodi}</b> <span className="kecil">({d.jenjang})</span></td><td>{d.kampus}</td>
                <td className="kanan angka">{angka(d.daya_tampung_2026)}</td><td className="kanan angka">±{angka(d.estimasi)}</td>
                <td className="kanan angka">{angka(d.batas_bawah)}–{angka(d.batas_atas)}</td>
                <td className="kecil">{d.ada_sejenis ? `sudah ada di ${angka(d.jumlah_ptn_sejenis_2025)} kampus lain` : 'belum ada di kampus lain'}</td>
              </tr>))}</tbody>
          </table>
        </div>
      )}
    </section>
  )
}
