import { useEffect, useMemo, useState } from 'react'
import { Link, NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { KonteksFilter, bacaLokal, simpanLokal, useData } from './bantu.jsx'
import { PilihKampus, Saklar } from './komponen.jsx'

const LOGO = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%231E4FD8'/%3E%3Crect x='8' y='15' width='4' height='9' rx='1' fill='%23fff'/%3E%3Crect x='14' y='10' width='4' height='14' rx='1' fill='%23fff'/%3E%3Crect x='20' y='6' width='4' height='18' rx='1' fill='%23fff' opacity='.75'/%3E%3C/svg%3E"
const ik = (d) => <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{d}</svg>
const IKON = {
  ringkasan: ik(<><rect x="3" y="3" width="7" height="9" rx="1.5" /><rect x="14" y="3" width="7" height="5" rx="1.5" /><rect x="14" y="12" width="7" height="9" rx="1.5" /><rect x="3" y="16" width="7" height="5" rx="1.5" /></>),
  tren: ik(<><path d="M3 17l6-6 4 4 8-8" /><path d="M15 7h6v6" /></>),
  kampus: ik(<><path d="M3 10 L12 4 L21 10" /><path d="M5 10v8M9.5 10v8M14.5 10v8M19 10v8M3 20h18" /></>),
  banding: ik(<><path d="M4 20V10M10 20V4M16 20v-7M22 20H2" /></>),
  jurusan: ik(<><path d="M4 6.5 12 3l8 3.5-8 3.5z" /><path d="M7 8v5c0 1.7 2.2 3 5 3s5-1.3 5-3V8" /><path d="M20 6.5V12" /></>),
  rencana: ik(<><circle cx="12" cy="12" r="8" /><path d="M12 8v8M8 12h8" /></>),
  peta: ik(<><path d="M12 21s-6-6.5-6-11a6 6 0 0 1 12 0c0 4.5-6 11-6 11z" /><circle cx="12" cy="10" r="2.2" /></>),
  alur: ik(<><circle cx="5" cy="6" r="2" /><circle cx="19" cy="6" r="2" /><circle cx="12" cy="18" r="2" /><path d="M7 6h10M6 8l5 8M18 8l-5 8" /></>),
  metode: ik(<><circle cx="12" cy="12" r="9" /><path d="M12 8v5M12 16v.5" /></>),
  menu: ik(<path d="M4 7h16M4 12h16M4 17h16" />),
}
const MENU = [
  { judul: null, isi: [['/', 'Ringkasan nasional', 'ringkasan'], ['/tren', 'Tren jurusan', 'tren']] },
  { judul: 'Kampus Anda', isi: [['/kampus', 'Kampus saya', 'kampus'], ['/jurusan-saya', 'Jurusan saya', 'jurusan'], ['/banding', 'Bandingkan pesaing', 'banding']] },
  { judul: 'Perencanaan', isi: [['/rencana', 'Jurusan baru', 'rencana'], ['/peta', 'Peta pendaftar', 'peta']] },
  { judul: 'Tentang data', isi: [['/cara-kerja', 'Cara kerja', 'alur'], ['/metode', 'Metode & akurasi', 'metode']] },
]
const JALUR_PENDEK = { SNBT: 'SNBT', SNBP: 'SNBP' }
// Filter global hanya tampil di halaman yang benar-benar memakainya.
// Jurusan baru dan Peta punya pilihan kampus/jalur sendiri di formulirnya; Cara kerja dan Metode tidak memakai filter.
function filterHalaman(pathname) {
  if (pathname === '/' || pathname.startsWith('/kampus') || pathname.startsWith('/jurusan-saya') || pathname.startsWith('/banding')) return { kampus: true, jalur: true }
  if (pathname.startsWith('/tren') || pathname.startsWith('/jurusan/')) return { kampus: false, jalur: true }
  return { kampus: false, jalur: false }
}
const tanggal = (iso) => new Date(iso).toLocaleDateString('id-ID', { day: 'numeric', month: 'long', year: 'numeric' })

export default function App() {
  const { pathname } = useLocation()
  const saring = filterHalaman(pathname)
  const navigasi = useNavigate()
  const { data: meta } = useData('/api/meta')
  const [idKampus, setIdKampus] = useState(() => Number(bacaLokal('atlas.kampus')) || null)
  const [jalur, setJalurState] = useState(() => (bacaLokal('atlas.jalur') === 'SNBP' ? 'SNBP' : 'SNBT'))
  const [idJurusan, setIdJurusan] = useState(() => Number(bacaLokal('atlas.jurusan')) || null)
  const [buka, setBuka] = useState(false)
  useEffect(() => { window.scrollTo(0, 0); setBuka(false) }, [pathname])

  const filter = useMemo(() => ({
    idKampus, idJurusan, jalur,
    setKampus: (id) => {
      if (id !== idKampus) { setIdJurusan(null); simpanLokal('atlas.jurusan', null) }
      setIdKampus(id); simpanLokal('atlas.kampus', id)
    },
    setJurusan: (id) => { setIdJurusan(id); simpanLokal('atlas.jurusan', id) },
    setJalur: (j) => { if (j === 'SNBT' || j === 'SNBP') { setJalurState(j); simpanLokal('atlas.jalur', j) } },
  }), [idKampus, idJurusan, jalur])

  const pilihKampus = (k) => {
    filter.setKampus(k.id_ptn)
    if (pathname.startsWith('/kampus/')) navigasi('/kampus')
  }

  return (
    <KonteksFilter.Provider value={filter}>
      <div className={`aplikasi${buka ? ' menu-terbuka' : ''}`}>
        <aside className="sisi" aria-label="Menu utama">
          <Link to="/" className="merek"><img src={LOGO} alt="" />Atlas Peminat PTN</Link>
          <nav>
            {MENU.map((g, i) => (
              <div key={i} className="kelompok-menu">
                {g.judul && <span className="judul-menu">{g.judul}</span>}
                {g.isi.map(([to, label, ikon]) => (
                  <NavLink key={to} to={to} end={to === '/'} className={({ isActive }) => (isActive ? 'aktif' : undefined)}>
                    {IKON[ikon]}<span>{label}</span>
                  </NavLink>
                ))}
              </div>
            ))}
          </nav>
          <div className="sisi-kaki">
            <p>Data SNPMB 2021–2025{meta?.tanggal_data && <>, diambil {tanggal(meta.tanggal_data)}</>}</p>
          </div>
        </aside>
        <button type="button" className="tirai" aria-label="Tutup menu" onClick={() => setBuka(false)} tabIndex={buka ? 0 : -1} />

        <div className="utama">
          <header className={`bilah-atas${!saring.kampus && !saring.jalur ? ' tanpa-filter' : ''}`}>
            <button type="button" className="tombol-menu" aria-label="Buka menu" aria-expanded={buka} onClick={() => setBuka(true)}>{IKON.menu}</button>
            <Link to="/" className="merek merek-ponsel"><img src={LOGO} alt="" />Atlas</Link>
            <div className="filter-global" role="group" aria-label="Filter yang berlaku di semua halaman">
              {meta && saring.kampus && (
                <div className="filter-kampus">
                  <PilihKampus id="kampus-global" kampus={meta.kampus} nilai={idKampus} label="Kampus Anda"
                    placeholder="Pilih kampus Anda" onPilih={pilihKampus} />
                </div>
              )}
              {saring.jalur && <Saklar label="Jalur" nilai={jalur} pilihan={JALUR_PENDEK} onUbah={filter.setJalur} />}
            </div>
          </header>
          <main className="isi"><Outlet /></main>
          <footer className="kaki">
            <p>Tugas besar Machine Learning Kelompok 2, Program Studi Sistem Informasi, Universitas Andalas. Data: API publik SNPMB (snpmb.id).</p>
          </footer>
        </div>
      </div>
    </KonteksFilter.Provider>
  )
}
