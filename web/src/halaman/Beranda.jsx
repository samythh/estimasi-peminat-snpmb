import { Link } from 'react-router-dom'
import { BatangSegmen, GarisKecil, KolomTahun, Memuat } from '../komponen.jsx'
import { useData, useFilter } from '../bantu.jsx'
import { KATEGORI, angka } from '../lib.js'

function Ubah({ nilai }) {
  if (nilai == null) return <span className="kecil">–</span>
  return <b className={`ubah ${nilai >= 0 ? 'naik' : 'turun'}`}>{nilai >= 0 ? '+' : '−'}{angka(Math.abs(nilai))}%</b>
}

function DaftarTren({ judul, baris, turun = false }) {
  return (
    <div className="kartu lebar-4">
      <h3>{judul}</h3>
      <ol className="daftar-tren">{baris.slice(0, 5).map((t) => (
        <li key={t.nama}><span>{t.nama}</span><GarisKecil nilai={t.seri} warna={turun ? '#C26A1A' : '#1E4FD8'} /><Ubah nilai={t.ubah_persen} /></li>))}</ol>
    </div>
  )
}

export default function Beranda() {
  const { jalur, idKampus } = useFilter()
  const { data: meta } = useData('/api/meta')
  const { data: tren } = useData(`/api/tren?jalur=${jalur}&jenjang=S1&minimal=1000`)
  if (!meta) return <div className="bungkus halaman"><Memuat /></div>
  const n = meta.nasional[jalur]
  const th = Object.fromEntries(n.per_tahun.map((t) => [t.tahun, t]))
  const kampus = meta.kampus.find((k) => k.id_ptn === idKampus)

  return (
    <div className="bungkus halaman">
      <header className="kepala-hal">
        <h1 className="judul-hal">Ringkasan nasional</h1>
        <p className="meta-hal">{jalur} 2025, {meta.ringkas.kampus} PTN</p>
      </header>

      <div className="kpi">
        <div><span className="lbl">Jurusan dibuka</span><span className="nilai">{angka(n.jurusan_2025)} <small>jurusan</small></span><span className="ket">lewat {jalur} 2025</span></div>
        <div><span className="lbl">Pendaftar</span><span className="nilai">{angka(th[2025].pendaftar)} <small>pendaftar</small></span><span className="ket">satu orang bisa memilih beberapa jurusan</span></div>
        <div><span className="lbl">Daya tampung</span><span className="nilai">{angka(th[2025].kursi)} <small>kursi</small></span><span className="ket">di semua jurusan</span></div>
        <div className="peringatan-kpi"><span className="lbl">Kursi pasti kosong</span><span className="nilai">{angka(n.kursi_tak_terisi_minimal)} <small>kursi</small></span><span className="ket">di {angka(n.kurang_dari_kursi)} jurusan yang pendaftarnya kurang dari kursi</span></div>
        <div className="peringatan-kpi"><span className="lbl">Turun 3 tahun berturut</span><span className="nilai">{angka(n.turun_3_tahun)} <small>jurusan</small></span><span className="ket">2022 → 2023 → 2024 → 2025</span></div>
      </div>

      <div className="baris-kartu">
        <div className="kartu lebar-6">
          <h3>Pendaftaran per tahun</h3>
          <KolomTahun data={n.per_tahun.map((t) => ({ label: String(t.tahun), nilai: t.pendaftar }))} satuan="pendaftaran" />
        </div>
        <div className="kartu lebar-6">
          <h3>Kursi per tahun</h3>
          <KolomTahun data={n.per_tahun.map((t) => ({ label: String(t.tahun), nilai: t.kursi }))} satuan="kursi" warna="#94A3B8" />
        </div>
      </div>

      <div className="baris-kartu">
        <div className="kartu lebar-8">
          <h3>Posisi jurusan dibanding jurusan serupa</h3>
          <BatangSegmen satuan="jurusan" bagian={Object.entries(n.kategori).map(([k, v]) => ({ label: KATEGORI[k].label, nilai: v, warna: KATEGORI[k].warna }))} />
        </div>
        <div className="kartu lebar-4 kartu-aksi">
          <h3>{kampus ? kampus.nama : 'Kampus Anda'}</h3>
          {kampus
            ? <div className="aksi"><Link className="tombol" to="/kampus">Buka kampus</Link><Link className="tombol kedua" to="/banding">Bandingkan</Link></div>
            : <p className="kecil">Pilih kampus di bilah atas.</p>}
        </div>
      </div>

      {tren ? (
        <div className="baris-kartu">
          <DaftarTren judul="Naik paling cepat" baris={tren.naik} />
          <DaftarTren judul="Turun paling dalam" baris={tren.turun} turun />
          <div className="kartu lebar-4">
            <h3>Paling banyak dibuka</h3>
            <ol className="daftar-tren">{tren.dibuka.slice(0, 5).map((t) => (
              <li key={t.nama}><span>{t.nama}</span><span /><b className="angka">{t.kampus_awal} → {t.kampus_akhir}</b></li>))}</ol>
          </div>
        </div>
      ) : <Memuat />}
      <p className="catatan">Tren jurusan S1, 2022–2025. <Link to="/tren">Semua tren</Link></p>
    </div>
  )
}
