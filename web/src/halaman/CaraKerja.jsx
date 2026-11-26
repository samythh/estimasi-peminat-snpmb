import { Link } from 'react-router-dom'
import { Memuat } from '../komponen.jsx'
import { useData } from '../bantu.jsx'
import { angka } from '../lib.js'

const NAMA = { baseline_lag1: 'Sama dengan tahun lalu', xgboost: 'XGBoost', random_forest: 'Random Forest', linear_regression: 'Regresi linear' }

export default function CaraKerja() {
  const { data: meta } = useData('/api/meta')
  const { data: akurasi } = useData('/api/akurasi')
  if (!meta || !akurasi) return <div className="bungkus halaman"><Memuat /></div>
  const pil = Object.fromEntries(akurasi.pilihan.map((p) => [p.skenario, p]))
  const mae = (sk) => angka(pil[sk]?.MAE_uji_2025)
  const model = (sk) => NAMA[pil[sk]?.nama_model] || pil[sk]?.nama_model

  const LANGKAH = [
    { judul: 'Ambil data', isi: 'Data daya tampung dan pendaftar dari API publik SNPMB. Data mentah disimpan apa adanya.',
      angka: [`${meta.ringkas.kampus} PTN`, 'SNBP dan SNBT', '2021–2025', 'kursi 2026'] },
    { judul: 'Rapikan', isi: 'Nama jurusan dibakukan, lalu dikelompokkan ke rumpun bidang. Nilai kosong dibiarkan kosong.',
      angka: ['Teknik Informatika = Informatika', `${meta.rumpun.length} rumpun bidang`, 'tanpa isian buatan'] },
    { judul: 'Susun ciri', isi: 'Ciri yang sudah diketahui sebelum pendaftaran dibuka. Data yang baru ada setelah seleksi tidak dipakai.',
      angka: ['jumlah kursi', 'jenis dan lokasi kampus', 'rumpun dan jenjang', 'pendaftar tahun lalu', 'jurusan sama di kampus lain'] },
    { judul: 'Tiga keadaan jurusan', isi: 'Setiap jurusan ditebak dengan bahan yang memang tersedia untuknya.',
      angka: ['jurusan lama', 'sudah ada di kampus lain', 'belum ada di mana pun'] },
    { judul: 'Latih dan uji', isi: 'Model belajar dari 2021–2024 lalu menebak 2025. Jurusan yang ditebak disembunyikan saat belajar.',
      angka: ['Regresi linear', 'Random Forest', 'XGBoost', 'dibanding cara sederhana'] },
    { judul: 'Pilih model', isi: 'Dipilih dengan data validasi, bukan data uji. Angka di bawah: rata-rata meleset pada 2025.',
      angka: [`jurusan lama: ${model('dengan_lag')}, ±${mae('dengan_lag')}`, `sudah ada di kampus lain: ${model('tanpa_riwayat_sendiri')}, ±${mae('tanpa_riwayat_sendiri')}`,
        `belum ada di mana pun: ${model('tanpa_lag')}, ±${mae('tanpa_lag')}`], tautan: ['/metode', 'Lihat akurasi'] },
    { judul: 'Angka pembanding', isi: 'Perkiraan untuk tiap jurusan tanpa memakai riwayatnya sendiri, ditambah kisaran dari galat validasi.',
      angka: ['kisaran memuat 8 dari 10 jurusan', 'lebih ramai', 'sesuai perkiraan', 'lebih sepi'], tautan: ['/kampus', 'Lihat kampus saya'] },
    { judul: 'Tampil di situs', isi: 'Server memuat model. Setiap kali Anda menekan Hitung perkiraan, model dipanggil langsung.',
      angka: ['FastAPI', 'React', 'tren dan peringatan', 'pesaing dan promosi'], tautan: ['/rencana', 'Coba jurusan baru'] },
  ]

  return (
    <div className="bungkus halaman">
      <header className="kepala-hal">
        <h1 className="judul-hal">Cara kerja</h1>
        <p className="meta-hal">Dari data SNPMB sampai angka di layar</p>
      </header>

      <ol className="alur" aria-label="Ringkasan alur">
        {LANGKAH.map((l, i) => <li key={l.judul}><span>{i + 1}</span>{l.judul}</li>)}
      </ol>

      <ol className="langkah-kerja">
        {LANGKAH.map((l, i) => (
          <li key={l.judul}>
            <span className="nomor" aria-hidden="true">{i + 1}</span>
            <div className="kartu">
              <h3>{l.judul}</h3>
              <p>{l.isi}</p>
              <div className="chip">{l.angka.map((a) => <span key={a}>{a}</span>)}</div>
              {l.tautan && <Link className="tautan-langkah" to={l.tautan[0]}>{l.tautan[1]}</Link>}
            </div>
          </li>
        ))}
      </ol>
    </div>
  )
}
