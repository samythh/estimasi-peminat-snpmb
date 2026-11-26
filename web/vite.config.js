import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Saat pengembangan, permintaan /api diteruskan ke FastAPI (uvicorn di port 8000).
export default defineConfig({
  plugins: [react()],
  server: { port: 5173, proxy: { '/api': 'http://127.0.0.1:8000' } },
  // Pustaka peta dipisah agar tersimpan di cache peramban walau kode situs berubah.
  build: { rollupOptions: { output: { manualChunks: { peta: ['maplibre-gl'] } } }, chunkSizeWarningLimit: 1100 },
})
