// Format angka Indonesia, label kategori, dan pemanggil API.

const fmt = new Intl.NumberFormat('id-ID', { maximumFractionDigits: 0 })
export const angka = (n) => (n == null || Number.isNaN(n) ? '–' : fmt.format(Math.round(n)))
export const persen = (x, d = 0) => `${new Intl.NumberFormat('id-ID', { maximumFractionDigits: d }).format(x * 100)}%`
export const ringkas = (n) => (n >= 10000 ? `${fmt.format(Math.round(n / 1000))} rb` : angka(n))
export const slug = (s) => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')

// Kategori angka pembanding (K-27) dalam bahasa sehari-hari.
export const KATEGORI = {
  'Di atas wajar': { label: 'Lebih ramai dari biasanya', kelas: 'atas', warna: '#2F5FA7' },
  'Wajar': { label: 'Sesuai perkiraan', kelas: 'wajar', warna: '#7A8592' },
  'Di bawah wajar': { label: 'Lebih sepi dari biasanya', kelas: 'bawah', warna: '#C26A1A' },
}
export const BIDANG = {
  kesehatan: 'Kesehatan', teknik: 'Teknik', sains: 'Sains', pertanian: 'Pertanian', ekonomi: 'Ekonomi & bisnis',
  sosial_humaniora: 'Sosial & humaniora', pendidikan: 'Pendidikan', seni: 'Seni', pariwisata: 'Pariwisata', olahraga: 'Olahraga',
}
export const JALUR = { SNBT: 'SNBT (ujian tulis)', SNBP: 'SNBP (nilai rapor)' }

async function ambil(url, opsi) {
  const r = await fetch(url, opsi)
  if (!r.ok) {
    let pesan = `Permintaan gagal (${r.status}).`
    try { const j = await r.json(); if (j.detail) pesan = typeof j.detail === 'string' ? j.detail : 'Isian belum lengkap atau tidak sah.' } catch { /* bukan JSON */ }
    throw new Error(pesan)
  }
  return r.json()
}

const tembolok = new Map()
export function api(url) {
  if (!tembolok.has(url)) tembolok.set(url, ambil(url).catch((e) => { tembolok.delete(url); throw e }))
  return tembolok.get(url)
}
export const kirim = (url, isi) => ambil(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(isi) })

export function unduhCSV(namaBerkas, baris, kolom) {
  const kutip = (v) => `"${String(v ?? '').replace(/"/g, '""')}"`
  const isi = [kolom.map((k) => kutip(k.judul)).join(';'), ...baris.map((b) => kolom.map((k) => kutip(k.nilai(b))).join(';'))].join('\n')
  const blob = new Blob(['﻿' + isi], { type: 'text/csv;charset=utf-8' })
  const a = Object.assign(document.createElement('a'), { href: URL.createObjectURL(blob), download: namaBerkas })
  a.click()
  URL.revokeObjectURL(a.href)
}
