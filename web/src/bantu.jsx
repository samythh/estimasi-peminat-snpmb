// Kait dan fungsi bantu bersama (dipisah dari komponen agar fast refresh Vite bekerja).
import { createContext, useContext, useEffect, useRef, useState } from 'react'
import { api } from './lib.js'

export function useData(url) {
  const [keadaan, setKeadaan] = useState({ data: null, galat: null, memuat: !!url })
  useEffect(() => {
    if (!url) { setKeadaan({ data: null, galat: null, memuat: false }); return }
    let hidup = true
    setKeadaan((k) => ({ ...k, memuat: true, galat: null }))
    api(url).then((data) => hidup && setKeadaan({ data, galat: null, memuat: false }))
      .catch((e) => hidup && setKeadaan({ data: null, galat: e.message, memuat: false }))
    return () => { hidup = false }
  }, [url])
  return keadaan
}

// Tooltip bersama untuk grafik SVG.
export function useTip() {
  const [tip, setTip] = useState(null)
  const el = tip && <div className="tip" style={{ left: tip.x + 14, top: tip.y + 14 }}>{tip.isi}</div>
  return [el, (e, isi) => setTip({ x: e.clientX, y: e.clientY, isi }), () => setTip(null)]
}

export function batasPandang(titik) {
  const lon = titik.map((t) => t[0]), lat = titik.map((t) => t[1])
  return [[Math.min(...lon), Math.min(...lat)], [Math.max(...lon), Math.max(...lat)]]
}

export function koordinatProvinsi(titikProvinsi) {
  return Object.fromEntries(titikProvinsi.map((t) => [t.provinsi, [t.lon, t.lat]]))
}

// Lebar nyata sebuah wadah (px), agar grafik SVG digambar seukuran layar dan teksnya tidak mengecil.
export function useLebar(awal = 800) {
  const ref = useRef(null)
  const [lebar, setLebar] = useState(awal)
  useEffect(() => {
    if (!ref.current) return
    const amati = new ResizeObserver(([e]) => setLebar(Math.max(260, Math.round(e.contentRect.width))))
    amati.observe(ref.current)
    return () => amati.disconnect()
  }, [])
  return [ref, lebar]
}

// Filter global dashboard (kampus Anda dan jalur), dipakai semua halaman.
export const KonteksFilter = createContext({ idKampus: null, idJurusan: null, jalur: 'SNBT', setKampus: () => {}, setJurusan: () => {}, setJalur: () => {} })
export const useFilter = () => useContext(KonteksFilter)

export function simpanLokal(kunci, nilai) {
  try { if (nilai == null) localStorage.removeItem(kunci); else localStorage.setItem(kunci, String(nilai)) } catch { /* penyimpanan tidak tersedia */ }
}
export function bacaLokal(kunci) {
  try { return localStorage.getItem(kunci) } catch { return null }
}
