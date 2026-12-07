import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import { rmSync } from 'node:fs'

// La biblioteca DATASHEET AP vive en public/datasheets y se publica aparte
// (GitHub Pages). La app del reloj no debe llevarse esos PDF a su build.
const sinDatasheets = () => ({
  name: 'sin-datasheets',
  apply: 'build',
  closeBundle() {
    rmSync('dist/datasheets', { recursive: true, force: true })
  }
})

export default defineConfig({
  plugins: [react(), sinDatasheets()],
  server: {
    port: 3000
  }
})
