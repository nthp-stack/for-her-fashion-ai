import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import { fileURLToPath } from 'node:url'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  build: {
    lib: {
      entry: { index: fileURLToPath(new URL('./src/index.ts', import.meta.url)),
        mock: fileURLToPath(new URL('./src/mock/index.ts', import.meta.url)) },
      formats: ['es'], fileName: (_format, name) => `${name}.js`, cssFileName: 'style',
    },
    rolldownOptions: { external: [/^react(?:\/|$)/, /^react-dom(?:\/|$)/] },
  },
})
