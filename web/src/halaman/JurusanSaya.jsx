import { useMemo } from 'react'
import { Galat, Memuat } from '../komponen.jsx'
import { useData, useFilter } from '../bantu.jsx'
import Jurusan from './Jurusan.jsx'

// Jurusan pilihan pengguna di kampusnya; rinciannya memakai halaman detail jurusan yang sama.
export default function JurusanSaya() {
  const { idKampus, idJurusan, jalur, setJurusan } = useFilter()
  const { data, galat, memuat } = useData(idKampus ? `/api/kampus/${idKampus}?jalur=${jalur}` : null)
  const daftar = useMemo(() => (data ? [...data.jurusan].sort((a, b) => a.prodi.localeCompare(b.prodi)) : []), [data])
  const ada = daftar.some((j) => j.id_prodi === idJurusan)

  return (
    <>
      <div className="bungkus halaman" style={{ paddingBottom: 0 }}>
        <header className="kepala-hal kepala-pilih">
          <div>
            <h1 className="judul-hal">Jurusan saya</h1>
            <p className="meta-hal">{data ? `${data.kampus.nama}, ${jalur} 2025` : 'Pilih kampus Anda di bilah atas.'}</p>
          </div>
          {data && (
            <div className="pilih-jurusan">
              <label className="label" htmlFor="jurusan-saya">Jurusan</label>
              <select id="jurusan-saya" className="pilihan" value={ada ? idJurusan : ''} onChange={(e) => setJurusan(Number(e.target.value) || null)}>
                <option value="">Pilih jurusan</option>
                {daftar.map((j) => <option key={j.id_prodi} value={j.id_prodi}>{j.prodi} ({j.jenjang})</option>)}
              </select>
            </div>
          )}
        </header>
        {galat && <Galat pesan={galat} />}
        {memuat && <Memuat />}
        {data && !ada && (
          <div className="panel kosong">
            <p>{idJurusan ? `Jurusan pilihan Anda tidak dibuka lewat ${jalur} pada 2025. Pilih jurusan lain atau ganti jalur.` : 'Pilih jurusan untuk melihat rinciannya.'}</p>
          </div>
        )}
      </div>
      {data && ada && <Jurusan idTetap={idJurusan} tertanam />}
    </>
  )
}
