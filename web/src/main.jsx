import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Route, Routes } from 'react-router-dom'
import './styles.css'
import './tema.css'
import App from './App.jsx'
import Beranda from './halaman/Beranda.jsx'
import Kampus from './halaman/Kampus.jsx'
import Jurusan from './halaman/Jurusan.jsx'
import Rencana from './halaman/Rencana.jsx'
import PetaPendaftar from './halaman/PetaPendaftar.jsx'
import Metode from './halaman/Metode.jsx'
import Tren from './halaman/Tren.jsx'
import Banding from './halaman/Banding.jsx'
import JurusanSaya from './halaman/JurusanSaya.jsx'
import CaraKerja from './halaman/CaraKerja.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <Routes>
        <Route element={<App />}>
          <Route index element={<Beranda />} />
          <Route path="kampus" element={<Kampus />} />
          <Route path="kampus/:slug" element={<Kampus />} />
          <Route path="jurusan/:id" element={<Jurusan />} />
          <Route path="rencana" element={<Rencana />} />
          <Route path="peta" element={<PetaPendaftar />} />
          <Route path="metode" element={<Metode />} />
          <Route path="tren" element={<Tren />} />
          <Route path="banding" element={<Banding />} />
          <Route path="jurusan-saya" element={<JurusanSaya />} />
          <Route path="cara-kerja" element={<CaraKerja />} />
          <Route path="*" element={<div className="bungkus halaman"><h1 className="judul-hal">Halaman tidak ditemukan</h1><p className="pengantar">Alamat ini tidak ada. Kembali ke <a href="/">beranda</a>.</p></div>} />
        </Route>
      </Routes>
    </BrowserRouter>
  </StrictMode>,
)
