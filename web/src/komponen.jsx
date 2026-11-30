import { useEffect, useMemo, useRef, useState } from 'react'
import maplibregl from 'maplibre-gl'
import 'maplibre-gl/dist/maplibre-gl.css'
import { KATEGORI, angka } from './lib.js'
import { useData, useLebar, useTip } from './bantu.jsx'

// ---------------------------------------------------------------- umum
export function Lencana({ kategori }) {
  const k = KATEGORI[kategori]
  return <span className={`lencana ${k.kelas}`}><i />{k.label}</span>
}

export function Memuat({ teks = 'Memuat data…' }) { return <p className="memuat" role="status">{teks}</p> }
export function Galat({ pesan }) { return <p className="galat" role="alert">{pesan}</p> }

export function Saklar({ nilai, pilihan, onUbah, label }) {
  return (
    <div>
      {label && <span className="label">{label}</span>}
      <div className="saklar" role="group" aria-label={label}>
        {Object.entries(pilihan).map(([k, v]) => (
          <button key={k} type="button" aria-pressed={nilai === k} onClick={() => onUbah(k)}>{v}</button>
        ))}
      </div>
    </div>
  )
}


// ---------------------------------------------------------------- pemilih kampus
export function PilihKampus({ kampus, nilai, onPilih, label = 'Kampus', placeholder = 'Ketik nama kampus, misalnya Universitas Andalas', id = 'pilih-kampus' }) {
  const [teks, setTeks] = useState('')
  const [buka, setBuka] = useState(false)
  const [sorot, setSorot] = useState(0)
  const [fokus, setFokus] = useState(false)
  const terpilih = kampus.find((k) => k.id_ptn === nilai)
  const hasil = useMemo(() => {
    const q = teks.trim().toLowerCase()
    const cocok = q ? kampus.filter((k) => k.nama.toLowerCase().includes(q) || k.provinsi.toLowerCase().includes(q)) : kampus
    return cocok.slice(0, 40)
  }, [teks, kampus])
  const pilih = (k) => { onPilih(k); setTeks(''); setBuka(false) }
  return (
    <div className="cari">
      {label && <label className="label" htmlFor={id}>{label}</label>}
      <input id={id} className="isian" autoComplete="off" role="combobox" aria-expanded={buka} aria-controls={`${id}-daftar`} aria-label={label || placeholder}
        placeholder={terpilih ? terpilih.nama : placeholder} value={fokus || teks ? teks : terpilih?.nama || ''}
        onFocus={() => { setFokus(true); setBuka(true) }} onBlur={() => { setFokus(false); setTimeout(() => setBuka(false), 150) }}
        onChange={(e) => { setTeks(e.target.value); setBuka(true); setSorot(0) }}
        onKeyDown={(e) => {
          if (e.key === 'ArrowDown') { e.preventDefault(); setSorot((s) => Math.min(s + 1, hasil.length - 1)) }
          if (e.key === 'ArrowUp') { e.preventDefault(); setSorot((s) => Math.max(s - 1, 0)) }
          if (e.key === 'Enter' && hasil[sorot]) { e.preventDefault(); pilih(hasil[sorot]) }
          if (e.key === 'Escape') setBuka(false)
        }} />
      {buka && hasil.length > 0 && (
        <ul id={`${id}-daftar`} role="listbox">
          {hasil.map((k, i) => (
            <li key={k.id_ptn} role="option" aria-selected={i === sorot} onMouseDown={() => pilih(k)}>
              <span>{k.nama}</span><small>{k.provinsi}</small>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

// ---------------------------------------------------------------- pengukur dan piktogram
export function Pengukur({ nyata, tebak, bawah, atas, labelNyata = 'Pendaftar 2025' }) {
  const maks = Math.max(atas, nyata ?? 0) * 1.12
  const pos = (x) => `${(100 * x) / maks}%`
  return (
    <div className="pengukur">
      <div className="trek" role="img" aria-label={`Kisaran biasanya ${angka(bawah)} sampai ${angka(atas)}${nyata != null ? `, kenyataan ${angka(nyata)}` : ''}`}>
        <div className="pita" style={{ left: pos(bawah), width: `${(100 * (atas - bawah)) / maks}%` }} />
        <div className="tebak" style={{ left: pos(tebak) }} />
        {nyata != null && <div className="nyata" style={{ left: pos(nyata) }}><span>{labelNyata}: {angka(nyata)}</span></div>}
      </div>
      <div className="kunci">
        <span><i className="k-pita" />Biasanya {angka(bawah)}–{angka(atas)} orang</span>
        <span><i className="k-tebak" />Perkiraan: {angka(tebak)}</span>
        {nyata != null && <span><i className="k-nyata" />Kenyataan</span>}
      </div>
    </div>
  )
}

const ORANG = <svg viewBox="0 0 20 28" aria-hidden="true"><circle cx="10" cy="6" r="5" fill="#4656B0" /><path d="M2 27v-8a8 8 0 0 1 16 0v8z" fill="#4656B0" /></svg>
const KURSI = (
  <svg viewBox="0 0 28 28" width="40" height="40" aria-hidden="true" fill="#B57C08">
    <rect x="5" y="3" width="18" height="12" rx="3" /><rect x="3" y="15" width="22" height="4" rx="2" />
    <rect x="5" y="19" width="3" height="8" rx="1" /><rect x="20" y="19" width="3" height="8" rx="1" />
  </svg>
)
export function Piktogram({ perKursi, keterangan }) {
  const n = Math.max(1, Math.round(perKursi))
  const tampil = Math.min(n, 30)
  return (
    <div className="pikto">
      <div className="gambar" role="img" aria-label={`${n} orang untuk satu kursi`}>
        {KURSI}
        <span className="orang">{Array.from({ length: tampil }, (_, i) => <span key={i}>{ORANG}</span>)}
          {n > tampil && <b className="sisa">+{angka(n - tampil)}</b>}</span>
      </div>
      <p><b>{angka(n)} orang</b> {keterangan}</p>
    </div>
  )
}


// ---------------------------------------------------------------- grafik batang mendatar
export function BatangMendatar({ data, sorot, satuan = '' }) {
  const [el, tunjuk, sembunyi] = useTip()
  const maks = Math.max(...data.map((d) => d.nilai), 1)
  return (
    <div className="batang" role="list">
      {data.map((d) => {
        const aktif = sorot != null && d.kunci === sorot
        return (
          <div key={d.kunci} role="listitem" className={`baris${aktif ? ' aktif' : ''}`} onMouseMove={(e) => tunjuk(e, `${d.label}: ${angka(d.nilai)} ${satuan}`)} onMouseLeave={sembunyi}>
            <span className="nama" title={d.label}>{d.label}</span>
            <span className="jalur">
              <span className="isi" style={{ width: `calc((100% - 56px) * ${Math.max(d.nilai / maks, 0.004)})`, background: aktif ? '#1E4FD8' : (d.warna || '#CBD5E1') }} />
              <span className="nilai">{angka(d.nilai)}</span>
            </span>
          </div>
        )
      })}
      {el}
    </div>
  )
}

// ---------------------------------------------------------------- grafik garis riwayat
export function GarisRiwayat({ seri }) {
  const [el, tunjuk, sembunyi] = useTip()
  const [wadah, L] = useLebar(640)
  const tahun = [2021, 2022, 2023, 2024, 2025]
  const maks = Math.max(...seri.flatMap((s) => s.titik.map((t) => t.nilai)), 1) * 1.1
  const T = L < 480 ? 210 : 240, kiri = 52, bawah = 30
  const x = (th) => kiri + ((th - 2021) / 4) * (L - kiri - 20)
  const y = (v) => T - bawah - (v / maks) * (T - bawah - 14)
  const garisY = [0, 0.25, 0.5, 0.75, 1].map((f) => f * maks)
  return (
    <div>
      <svg ref={wadah} className="grafik" viewBox={`0 0 ${L} ${T}`} width="100%" role="img" aria-label="Grafik riwayat pendaftar">
        <g className="grid">{garisY.map((v) => <line key={v} x1={kiri} x2={L - 10} y1={y(v)} y2={y(v)} />)}</g>
        {garisY.map((v) => <text key={v} x={kiri - 8} y={y(v) + 4} textAnchor="end">{angka(v)}</text>)}
        {tahun.map((t) => <text key={t} x={x(t)} y={T - 8} textAnchor="middle">{t}</text>)}
        {seri.map((s) => {
          const d = s.titik.filter((t) => t.nilai != null).map((t, i) => `${i ? 'L' : 'M'}${x(t.tahun)},${y(t.nilai)}`).join(' ')
          return (
            <g key={s.nama}>
              <path d={d} fill="none" stroke={s.warna} strokeWidth={s.putus ? 2.5 : 3} strokeDasharray={s.putus ? '6 5' : undefined} />
              {s.titik.map((t) => (
                <circle key={t.tahun} cx={x(t.tahun)} cy={y(t.nilai)} r="5.5" fill={s.warna} stroke="#fff" strokeWidth="2"
                  onMouseMove={(e) => tunjuk(e, `${s.nama}, ${t.tahun}: ${angka(t.nilai)} pendaftar`)} onMouseLeave={sembunyi} />
              ))}
            </g>
          )
        })}
      </svg>
      <div className="legenda">{seri.map((s) => <span key={s.nama}><i className={s.putus ? 'garis-putus' : 'garis-penuh'} style={{ borderTopColor: s.warna }} />{s.nama}</span>)}</div>
      {el}
    </div>
  )
}

// ---------------------------------------------------------------- sebaran jurusan satu kampus
// Sumbu: rasio kenyataan / perkiraan pada skala log (0,25× sampai 4×), pita = kisaran biasanya.
export function SebaranJurusan({ jurusan, onPilih }) {
  const [el, tunjuk, sembunyi] = useTip()
  const [wadah, L] = useLebar(1000)
  const T = 150, kiri = 20, kanan = 20
  const lg = (r) => Math.log2(Math.min(Math.max(r, 0.25), 4))
  const x = (r) => kiri + ((lg(r) + 2) / 4) * (L - kiri - kanan)
  const titik = jurusan.map((j, i) => ({ ...j, r: j.peminat_2025 / j.estimasi, jitter: ((i * 37) % 11) - 5 }))
  return (
    <div>
      <svg ref={wadah} className="grafik" viewBox={`0 0 ${L} ${T}`} width="100%" role="img" aria-label="Sebaran jurusan menurut selisih dengan perkiraan">
        <line x1={x(1)} x2={x(1)} y1={14} y2={T - 34} stroke="#1E4FD8" strokeWidth="1.5" />
        {[0.25, 0.5, 1, 2, 4].map((r) => <text key={r} x={x(r)} y={T - 12} textAnchor="middle">{r === 1 ? (L < 480 ? 'sesuai' : 'sesuai perkiraan') : `${String(r).replace('.', ',')}×`}</text>)}
        <text x={kiri} y={12} className="judul-sumbu">lebih sepi</text>
        <text x={L - kanan} y={12} textAnchor="end" className="judul-sumbu">lebih ramai</text>
        {titik.map((t) => (
          <circle key={t.id_prodi} cx={x(t.r)} cy={(T - 34) / 2 + 8 + t.jitter * 6} r="7" fill={KATEGORI[t.kategori].warna} fillOpacity=".85" stroke="#fff" strokeWidth="1.5"
            style={{ cursor: 'pointer' }} onClick={() => onPilih?.(t)}
            onMouseMove={(e) => tunjuk(e, <><b>{t.prodi} ({t.jenjang})</b><br />{angka(t.peminat_2025)} pendaftar, biasanya ±{angka(t.estimasi)}</>)} onMouseLeave={sembunyi} />
        ))}
      </svg>
      <div className="legenda">{Object.values(KATEGORI).map((k) => <span key={k.kelas}><i style={{ background: k.warna }} />{k.label}</span>)}<span>Klik titik untuk melihat jurusannya</span></div>
      {el}
    </div>
  )
}

// ---------------------------------------------------------------- peta
const LAUT = '#D7E6EF', DARAT = '#F4F1E8'

function lengkung(a, b, n = 32) {
  // Garis melengkung antara dua titik (kurva Bézier kuadrat), agar arus tidak bertumpuk lurus.
  const [x1, y1] = a, [x2, y2] = b
  const mx = (x1 + x2) / 2, my = (y1 + y2) / 2
  const dx = x2 - x1, dy = y2 - y1
  const cx = mx - dy * 0.25, cy = my + dx * 0.25
  return Array.from({ length: n + 1 }, (_, i) => {
    const t = i / n
    return [(1 - t) ** 2 * x1 + 2 * (1 - t) * t * cx + t ** 2 * x2, (1 - t) ** 2 * y1 + 2 * (1 - t) * t * cy + t ** 2 * y2]
  })
}


/* props:
   warnaProvinsi: {provinsi: 0..1}  (intensitas warna isi), warna: '#2B3A8C'
   arus: [{dari:[lon,lat], ke:[lon,lat], lebar}]
   nomor: [{posisi:[lon,lat], teks, judul}]
   asal: [lon,lat] | null
   titik: [{posisi, warna, r, judul, keterangan, tebal}]
   bingkai: [[lon,lat],[lon,lat]] */
export function Peta({ warnaProvinsi = {}, teksProvinsi = {}, warna = '#2B3A8C', arus = [], nomor = [], asal = null, titik = [], bingkai, interaktif = true, kelas = '' }) {
  const wadah = useRef(null)
  const peta = useRef(null)
  const penanda = useRef([])
  const bingkaiAkhir = useRef(null)
  const { data } = useData('/api/peta')

  useEffect(() => {
    if (!data || peta.current) return
    const m = new maplibregl.Map({
      container: wadah.current, attributionControl: false, interactive: interaktif, canvasContextAttributes: { preserveDrawingBuffer: true }, dragRotate: false, pitchWithRotate: false,
      style: { version: 8, sources: {}, layers: [{ id: 'laut', type: 'background', paint: { 'background-color': LAUT } }] },
      bounds: [[94.5, -11.2], [141.2, 6.2]], fitBoundsOptions: { padding: 16 },
    })
    if (interaktif) m.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-right')
    m.on('load', () => {
      m.addSource('prov', { type: 'geojson', data: data.geojson })
      m.addLayer({ id: 'darat', type: 'fill', source: 'prov', paint: { 'fill-color': DARAT } })
      m.addLayer({ id: 'isi', type: 'fill', source: 'prov', paint: { 'fill-color': warna, 'fill-opacity': ['coalesce', ['feature-state', 'nilai'], 0] } })
      m.addLayer({ id: 'batas', type: 'line', source: 'prov', paint: { 'line-color': '#FFFFFF', 'line-width': 0.8 } })
      m.addSource('arus', { type: 'geojson', data: { type: 'FeatureCollection', features: [] } })
      // Arah arus: jejak tipis, garis putus-putus yang bergerak dari asal ke tujuan, dan panah di sepanjang garis.
      m.addLayer({ id: 'arus-jejak', type: 'line', source: 'arus', layout: { 'line-cap': 'round' }, paint: { 'line-color': '#B57C08', 'line-width': ['get', 'lebar'], 'line-opacity': 0.22 } })
      m.addLayer({ id: 'arus', type: 'line', source: 'arus', layout: { 'line-cap': 'butt' }, paint: { 'line-color': '#B57C08', 'line-width': ['get', 'lebar'], 'line-opacity': 0.95, 'line-dasharray': [0, 4, 3] } })
      const kanvas = Object.assign(document.createElement('canvas'), { width: 32, height: 32 })
      const g = kanvas.getContext('2d')
      g.beginPath(); g.moveTo(6, 6); g.lineTo(27, 16); g.lineTo(6, 26); g.closePath()
      g.fillStyle = '#B57C08'; g.strokeStyle = '#FFFFFF'; g.lineWidth = 3; g.lineJoin = 'round'; g.stroke(); g.fill()
      m.addImage('panah', g.getImageData(0, 0, 32, 32), { pixelRatio: 2 })
      m.addLayer({ id: 'arus-panah', type: 'symbol', source: 'arus', layout: {
        'symbol-placement': 'line', 'symbol-spacing': 70, 'icon-image': 'panah', 'icon-size': 1,
        'icon-allow-overlap': true, 'icon-ignore-placement': true, 'icon-rotation-alignment': 'map' } })
      // Garis putus-putus bergerak ke arah tujuan (pola dari contoh MapLibre "animate a line"); diam bila pengguna memilih kurangi gerakan.
      const URUTAN = [[0, 4, 3], [0.5, 4, 2.5], [1, 4, 2], [1.5, 4, 1.5], [2, 4, 1], [2.5, 4, 0.5], [3, 4, 0],
        [0, 0.5, 3, 3.5], [0, 1, 3, 3], [0, 1.5, 3, 2.5], [0, 2, 3, 2], [0, 2.5, 3, 1.5], [0, 3, 3, 1], [0, 3.5, 3, 0.5]]
      if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
        let langkah = -1
        const putar = (waktu) => {
          const ke = Math.floor(waktu / 60) % URUTAN.length
          if (ke !== langkah && m.getLayer('arus')) { m.setPaintProperty('arus', 'line-dasharray', URUTAN[ke]); langkah = ke }
          m.animasi = requestAnimationFrame(putar)
        }
        m.animasi = requestAnimationFrame(putar)
      }
      m.addSource('titik', { type: 'geojson', data: { type: 'FeatureCollection', features: [] } })
      m.addLayer({ id: 'titik', type: 'circle', source: 'titik', paint: {
        'circle-color': ['get', 'warna'], 'circle-radius': ['get', 'r'], 'circle-opacity': 0.88,
        'circle-stroke-color': ['case', ['get', 'tebal'], '#17233A', '#FFFFFF'], 'circle-stroke-width': ['case', ['get', 'tebal'], 3, 1] } })
      // Satu penangan hover: titik kampus didahulukan atas provinsi; titik yang bertumpuk didaftar semua.
      const popup = new maplibregl.Popup({ closeButton: false, closeOnClick: false, offset: 12, maxWidth: '300px' })
      const isiPopup = (daftar) => {
        const akar = Object.assign(document.createElement('div'), { className: 'popup-titik' })
        daftar.slice(0, 6).forEach((f) => {
          const baris = akar.appendChild(document.createElement('div'))
          const nama = baris.appendChild(document.createElement('strong'))
          nama.textContent = f.properties.judul
          if (f.properties.keterangan) baris.appendChild(Object.assign(document.createElement('span'), { textContent: f.properties.keterangan }))
        })
        if (daftar.length > 6) akar.appendChild(Object.assign(document.createElement('em'), { textContent: `dan ${daftar.length - 6} kampus lain; perbesar peta` }))
        return akar
      }
      m.on('mousemove', (e) => {
        const titikDi = m.queryRenderedFeatures(e.point, { layers: ['titik'] })
        const provDi = titikDi.length ? [] : m.queryRenderedFeatures(e.point, { layers: ['isi'] })
        if (titikDi.length) {
          const unik = [...new Map(titikDi.map((f) => [f.properties.judul, f])).values()]
          popup.setLngLat(e.lngLat).setDOMContent(isiPopup(unik)).addTo(m)
        } else if (provDi.length) {
          const f = provDi[0]
          popup.setLngLat(e.lngLat).setText(f.state?.judul || f.properties.provinsi).addTo(m)
        } else popup.remove()
        m.getCanvas().style.cursor = titikDi.length || provDi.length ? 'pointer' : ''
      })
      m.getCanvas().addEventListener('mouseleave', () => { m.getCanvas().style.cursor = ''; popup.remove() })
      m.siap = true
      m.fire('siap-data')
    })
    peta.current = m
    // Cetak/PDF: saat peramban beralih ke ukuran cetak, kanvas WebGL dikosongkan sebelum sempat digambar ulang.
    // Karena itu peta (ditambah penanda HTML) dipotret ke gambar tepat sebelum mencetak; CSS cetak menampilkan gambar itu.
    const gambar = Object.assign(document.createElement('img'), { className: 'peta-cetak', alt: '' })
    wadah.current.appendChild(gambar)
    const potret = () => {
      if (!m.siap) return
      const sumber = m.getCanvas()
      const skala = sumber.width / sumber.clientWidth
      const k = Object.assign(document.createElement('canvas'), { width: sumber.width, height: sumber.height })
      const g = k.getContext('2d')
      g.drawImage(sumber, 0, 0)
      penanda.current.forEach((pn) => {
        const el = pn.getElement(), gaya = getComputedStyle(el)
        const { x, y } = m.project(pn.getLngLat())
        const r = (el.offsetWidth / 2) * skala, tepi = parseFloat(gaya.borderTopWidth) * skala
        g.beginPath(); g.arc(x * skala, y * skala, r - tepi / 2, 0, Math.PI * 2)
        g.fillStyle = gaya.backgroundColor; g.fill()
        g.lineWidth = tepi; g.strokeStyle = gaya.borderTopColor; g.stroke()
        if (el.textContent) {
          g.fillStyle = gaya.color; g.textAlign = 'center'; g.textBaseline = 'middle'
          g.font = `${gaya.fontWeight} ${parseFloat(gaya.fontSize) * skala}px ${gaya.fontFamily}`
          g.fillText(el.textContent, x * skala, y * skala + skala * 0.5)
        }
      })
      gambar.src = k.toDataURL('image/png')
    }
    window.addEventListener('beforeprint', potret)
    const amati = new ResizeObserver(() => {
      if (!wadah.current?.clientWidth) return
      m.resize()
      if (bingkaiAkhir.current) m.fitBounds(bingkaiAkhir.current, { padding: { top: 50, bottom: 40, left: 40, right: 50 }, maxZoom: 6, duration: 0 })
    })
    amati.observe(wadah.current)
    return () => { amati.disconnect(); window.removeEventListener('beforeprint', potret); cancelAnimationFrame(m.animasi); gambar.remove(); m.remove(); peta.current = null }
  }, [data, interaktif, warna])

  useEffect(() => {
    const m = peta.current
    if (!m || !data) return
    const terapkan = () => {
      data.geojson.features.forEach((f, i) => {
        const p = f.properties.provinsi
        const v = warnaProvinsi[p]
        m.setFeatureState({ source: 'prov', id: i }, { nilai: v ? 0.12 + 0.78 * v : 0, judul: teksProvinsi[p] || p })
      })
      m.getSource('arus').setData({ type: 'FeatureCollection', features: arus.map((a) => ({
        type: 'Feature', properties: { lebar: a.lebar }, geometry: { type: 'LineString', coordinates: lengkung(a.dari, a.ke) } })) })
      m.getSource('titik').setData({ type: 'FeatureCollection', features: titik.map((t) => ({
        type: 'Feature', properties: { warna: t.warna, r: t.r, judul: t.judul, keterangan: t.keterangan || '', tebal: !!t.tebal }, geometry: { type: 'Point', coordinates: t.posisi } })) })
      penanda.current.forEach((p) => p.remove())
      penanda.current = []
      if (asal) {
        const el = Object.assign(document.createElement('div'), { className: 'penanda-asal', title: 'Asal' })
        penanda.current.push(new maplibregl.Marker({ element: el }).setLngLat(asal).addTo(m))
      }
      nomor.forEach((n) => {
        const el = Object.assign(document.createElement('div'), { className: 'penanda-nomor', textContent: n.teks, title: n.judul })
        penanda.current.push(new maplibregl.Marker({ element: el }).setLngLat(n.posisi).addTo(m))
      })
      bingkaiAkhir.current = bingkai || null
      m.resize()
      if (bingkai) m.fitBounds(bingkai, { padding: { top: 50, bottom: 40, left: 40, right: 50 }, maxZoom: 6, duration: 600 })
    }
    if (m.siap) terapkan(); else m.once('siap-data', terapkan)
  }, [data, warnaProvinsi, teksProvinsi, arus, nomor, asal, titik, bingkai])

  // GeoJSON tanpa id: beri id berurutan agar feature-state bisa dipakai.
  if (data && data.geojson.features[0] && data.geojson.features[0].id == null) data.geojson.features.forEach((f, i) => { f.id = i })
  return <div ref={wadah} className={`peta ${kelas}`} role="img" aria-label="Peta Indonesia per provinsi" />
}


// ---------------------------------------------------------------- garis kecil (tren 2021–2025)
export function GarisKecil({ nilai, warna = '#475569', lebar = 72, tinggi = 22 }) {
  const ada = nilai.map((v, i) => [i, v]).filter(([, v]) => v != null)
  if (ada.length < 2) return <span className="garis-kecil" />
  const min = Math.min(...ada.map(([, v]) => v)), maks = Math.max(...ada.map(([, v]) => v))
  const x = (i) => 2 + (i / (nilai.length - 1)) * (lebar - 4)
  const y = (v) => (maks === min ? tinggi / 2 : tinggi - 3 - ((v - min) / (maks - min)) * (tinggi - 6))
  const [ia, va] = ada[ada.length - 1]
  return (
    <svg className="garis-kecil" width={lebar} height={tinggi} viewBox={`0 0 ${lebar} ${tinggi}`} aria-hidden="true">
      <polyline points={ada.map(([i, v]) => `${x(i)},${y(v)}`).join(' ')} fill="none" stroke={warna} strokeWidth="1.8" strokeLinejoin="round" />
      <circle cx={x(ia)} cy={y(va)} r="2.6" fill={warna} />
    </svg>
  )
}

// ---------------------------------------------------------------- kolom per tahun (satu seri)
// Kolom <= 24px, ujung data membulat 4px dan pangkal persegi, garis bantu tipis, nilai di atas kolom.
export function KolomTahun({ data, satuan = '', warna = '#1E4FD8', tinggi = 190 }) {
  const [el, tunjuk, sembunyi] = useTip()
  const [wadah, L] = useLebar(520)
  const kiri = 8, bawah = 26, atas = 22
  const maks = Math.max(...data.map((d) => d.nilai || 0), 1)
  const slot = (L - kiri * 2) / data.length
  const lebarK = Math.min(24, slot * 0.5)
  const y = (v) => tinggi - bawah - (v / maks) * (tinggi - bawah - atas)
  const jalurKolom = (x, v) => {
    const t = Math.max(y(v), atas), h = tinggi - bawah - t, r = Math.min(4, h)
    return `M${x},${tinggi - bawah} V${t + r} Q${x},${t} ${x + r},${t} H${x + lebarK - r} Q${x + lebarK},${t} ${x + lebarK},${t + r} V${tinggi - bawah} Z`
  }
  return (
    <div>
      <svg ref={wadah} className="grafik" viewBox={`0 0 ${L} ${tinggi}`} width="100%" role="img" aria-label={`Grafik kolom ${satuan}`}>
        <line x1={kiri} x2={L - kiri} y1={tinggi - bawah} y2={tinggi - bawah} stroke="#D5DCE3" />
        {data.map((d, i) => {
          const x = kiri + slot * i + (slot - lebarK) / 2
          return (
            <g key={d.label} onMouseMove={(e) => tunjuk(e, <><b>{angka(d.nilai)}</b> {satuan}<br />{d.label}</>)} onMouseLeave={sembunyi}>
              <rect x={kiri + slot * i} y={0} width={slot} height={tinggi} fill="transparent" />
              {d.nilai > 0 && <path d={jalurKolom(x, d.nilai)} fill={d.sorot ? '#0F2E8A' : warna} />}
              <text x={x + lebarK / 2} y={y(d.nilai) - 6} textAnchor="middle" style={{ fill: '#17233A', fontWeight: 600 }}>{ringkasAngka(d.nilai)}</text>
              <text x={x + lebarK / 2} y={tinggi - 8} textAnchor="middle">{d.label}</text>
            </g>
          )
        })}
      </svg>
      {el}
    </div>
  )
}
const ringkasAngka = (n) => (n >= 1e6 ? `${(n / 1e6).toLocaleString('id-ID', { maximumFractionDigits: 2 })} jt` : n >= 1e4 ? `${Math.round(n / 1e3).toLocaleString('id-ID')} rb` : angka(n))

// ---------------------------------------------------------------- batang tersegmen (satu keseluruhan)
// Tinggi 28px, tiap bagian bloknya sendiri dengan celah 2px; bagian yang terlalu sempit tidak diberi teks.
export function BatangSegmen({ bagian, satuan = '' }) {
  const [el, tunjuk, sembunyi] = useTip()
  const total = bagian.reduce((s, b) => s + b.nilai, 0) || 1
  return (
    <div>
      <div className="segmen" role="img" aria-label={bagian.map((b) => `${b.label}: ${angka(b.nilai)} (${Math.round((100 * b.nilai) / total)}%)`).join(', ')}>
        {bagian.filter((b) => b.nilai > 0).map((b) => {
          const p = (100 * b.nilai) / total
          return (
            <div key={b.label} style={{ flexGrow: b.nilai, background: b.warna, color: b.teksGelap ? '#17233A' : '#fff' }}
              onMouseMove={(e) => tunjuk(e, <><b>{angka(b.nilai)}</b> {satuan} ({Math.round(p)}%)<br />{b.label}</>)} onMouseLeave={sembunyi}>
              {p >= 9 && <span>{Math.round(p)}%</span>}
            </div>
          )
        })}
      </div>
      <div className="legenda">{bagian.map((b) => <span key={b.label}><i style={{ background: b.warna }} />{b.label}: {angka(b.nilai)}</span>)}</div>
      {el}
    </div>
  )
}
