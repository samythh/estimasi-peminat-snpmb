import { useState } from 'react'
import { BatangMendatar, Memuat, Saklar } from '../komponen.jsx'
import { useData } from '../bantu.jsx'
import { angka } from '../lib.js'

const NAMA = {
  baseline_lag1: 'Cara sederhana: sama dengan tahun lalu', baseline_rata_kelompok: 'Cara sederhana: rata-rata bidang ilmu',
  baseline_rata_sejenis: 'Cara sederhana: rata-rata jurusan yang sama', linear_regression: 'Regresi linear',
  random_forest: 'Random Forest', xgboost: 'XGBoost',
}
const FAKTOR = {
  peminat_lag1: 'Pendaftar tahun lalu', rata_peminat_prodi_sejenis_lag1: 'Ramainya jurusan yang sama di kampus lain',
  rasio_peminat_vs_sejenis_lag1: 'Seberapa ramai dibanding jurusan yang sama', daya_tampung: 'Jumlah kursi', is_ptnbh: 'Kampus berstatus PTN-BH',
  provinsi: 'Provinsi kampus', kelompok_bidang: 'Bidang ilmu', rumpun_bidang: 'Rumpun bidang ilmu', jumlah_prodi_ptn: 'Jumlah jurusan di kampus',
  jumlah_ptn_punya_prodi_sejenis_lag1: 'Banyaknya kampus dengan jurusan yang sama', jenjang: 'Jenjang (S1/D3/D4)', portofolio: 'Syarat portofolio',
  jalur: 'Jalur masuk', is_psdku: 'Kampus cabang', daya_tampung_lag1: 'Jumlah kursi tahun lalu', is_akademik: 'Universitas atau institut',
  is_pendidikan: 'Kampus pendidikan (eks-IKIP)', is_ptkin: 'Kampus Islam negeri', is_vokasi: 'Politeknik',
  is_rezim_vokasi_snbt: 'Penanda lonjakan vokasi SNBT', is_lintas_rezim_vokasi_snbt: 'Penanda lonjakan vokasi SNBT',
}
const KEADAAN = {
  dengan_lag: { judul: 'Jurusan lama', isi: () => 'Untuk jurusan yang sudah punya catatan, menebak "sama dengan tahun lalu" ternyata paling tepat. Model belum mengalahkannya, jadi untuk jurusan lama angka tahun lalu tetap menjadi patokan.' },
  tanpa_riwayat_sendiri: { judul: 'Jurusan baru, sudah ada di kampus lain', isi: (m) => `${m} dipakai. Galatnya jauh di bawah cara sederhana (menyamakan dengan rata-rata jurusan yang sama). Inilah dasar angka pembanding di situs ini.` },
  tanpa_lag: { judul: 'Jurusan baru, belum ada di mana pun', isi: (m) => `${m} dipakai. Paling sulit karena tidak ada pembanding; model memakai rumpun bidang ilmu (36 rumpun) dan ciri kampus.` },
}

export default function Metode() {
  const { data } = useData('/api/akurasi')
  const [keadaan, setKeadaan] = useState('tanpa_riwayat_sendiri')
  if (!data) return <div className="bungkus halaman"><Memuat /></div>
  const per = (sk) => data.hasil.filter((h) => h.skenario === sk).sort((a, b) => a.MAE - b.MAE)
  const dipakai = (sk) => per(sk).find((h) => h.nama_model === data.dipakai[sk])
  return (
    <div className="bungkus halaman halaman-metode">
      <h1 className="judul-hal">Metode dan akurasi</h1>
      <p className="pengantar">
        Model regresi belajar dari pendaftar SNBP dan SNBT 2021–2024 di seluruh kampus negeri, lalu diuji menebak pendaftar 2025 yang belum pernah dilihatnya.
        Jurusan yang ditebak disembunyikan dari model saat belajar, sehingga ujinya sama dengan menebak jurusan yang benar-benar baru.
      </p>
      <div className="grid-3">
        {Object.entries(KEADAAN).map(([sk, k]) => (
          <div key={sk} className="panel">
            <h3 style={{ margin: '0 0 6px' }}>{k.judul}</h3>
            <div className="fakta" style={{ margin: '10px 0' }}><b>±{angka(dipakai(sk).MAE)} orang</b><span>rata-rata meleset per jurusan</span></div>
            <p className="kecil" style={{ margin: 0 }}>{k.isi(NAMA[data.dipakai[sk]])}</p>
          </div>
        ))}
      </div>

      <h2 className="bagian">Perbandingan semua cara</h2>
      <p className="bagian-sub">Batang biru adalah cara yang dipakai. Cara itu dipilih dengan data validasi 2022–2024, bukan dengan angka uji 2025 di bawah, supaya ujinya jujur.</p>
      <div className="kontrol"><Saklar nilai={keadaan} pilihan={Object.fromEntries(Object.entries(KEADAAN).map(([k, v]) => [k, v.judul]))} onUbah={setKeadaan} /></div>
      <div className="panel">
        <BatangMendatar satuan="orang rata-rata meleset" sorot={data.dipakai[keadaan]}
          data={per(keadaan).map((h) => ({ kunci: h.nama_model, label: NAMA[h.nama_model], nilai: h.MAE }))} />
      </div>

      {data.faktor[keadaan] && (
        <>
          <h2 className="bagian">Yang paling memengaruhi perkiraan</h2>
          <p className="bagian-sub">Seberapa jauh tebakan model yang dipakai ({NAMA[data.dipakai[keadaan]]}) makin meleset (orang) bila satu faktor diacak, diukur pada data validasi 2024. Ini menunjukkan apa yang diandalkan model, bukan sebab-akibat.</p>
          <div className="panel"><BatangMendatar satuan="orang" data={data.faktor[keadaan].map((f) => ({ kunci: f.fitur, label: FAKTOR[f.fitur] || f.fitur, nilai: f.nilai, warna: '#1E4FD8' }))} /></div>
        </>
      )}

      <h2 className="bagian">Hal yang perlu diingat</h2>
      <ul className="bagian-sub" style={{ paddingLeft: 20 }}>
        <li>Pendaftar SNBP dan SNBT tidak dijumlahkan, karena satu orang bisa mengikuti keduanya.</li>
        <li>Situs ini memperkirakan jumlah pendaftar, bukan peluang seseorang diterima.</li>
        <li>"Lebih ramai" atau "lebih sepi dari biasanya" bukan penilaian mutu jurusan. Kisaran biasanya dibuat sehingga delapan dari sepuluh jurusan berada di dalamnya; pada data 2025 kisaran ini memuat 81% jurusan.</li>
        <li>Peminat jurusan vokasi lewat SNBT melonjak mulai 2024 dan penyebabnya belum diketahui. Model memberi penanda pada lonjakan ini tanpa mengubah datanya.</li>
        <li>Pengelompokan bidang ilmu (10 bidang, dirinci menjadi 36 rumpun) dibuat tim berdasarkan aturan, diadaptasi dari standar UNESCO (ISCED-F 2013). Lokasi kampus di peta digambar di sekitar provinsinya.</li>
        <li>Perkiraan jurusan baru 2026 belum dapat diperiksa sampai data 2026 tersedia.</li>
      </ul>
    </div>
  )
}
