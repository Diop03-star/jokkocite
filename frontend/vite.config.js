import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// En local, /api et /media sont redirigés vers Django (port 8000) : pas de souci de CORS.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': 'http://127.0.0.1:8000',
      '/media': 'http://127.0.0.1:8000',
    },
  },
})
