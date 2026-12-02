import { fileURLToPath, pathToFileURL } from 'node:url'
import path from 'node:path'
import { runtimeRequire as runtime, chatbotRequire as chatbot, chatbotRoot } from './runtime.mjs'

// Reuse the installed project toolchain in either supported workspace layout.
const { defineConfig } = await import(pathToFileURL(runtime.resolve('vite')).href)
const { default: react } = await import(pathToFileURL(runtime.resolve('@vitejs/plugin-react')).href)
const { default: tailwindcss } = await import(pathToFileURL(runtime.resolve('@tailwindcss/vite')).href)
const root = path.dirname(fileURLToPath(import.meta.url))

export default defineConfig({
  root,
  base: './',
  plugins: [react(), tailwindcss()],
  resolve: {
    alias: [
      { find: '@chatbot', replacement: path.join(chatbotRoot, 'src') },
      { find: 'tailwindcss', replacement: path.join(path.dirname(runtime.resolve('tailwindcss/package.json')), 'index.css') },
      { find: 'react/jsx-runtime', replacement: runtime.resolve('react/jsx-runtime') },
      { find: 'react/jsx-dev-runtime', replacement: runtime.resolve('react/jsx-dev-runtime') },
      { find: 'react-dom/client', replacement: runtime.resolve('react-dom/client') },
      { find: 'react-dom', replacement: runtime.resolve('react-dom') },
      { find: 'react', replacement: runtime.resolve('react') },
      { find: 'lucide-react', replacement: path.resolve(path.dirname(chatbot.resolve('lucide-react')), '../esm/lucide-react.mjs') },
    ],
    dedupe: ['react', 'react-dom'],
  },
  server: { host: '127.0.0.1', port: 5183, strictPort: true, fs: { allow: [path.resolve(root, '../..')] } },
  preview: { host: '127.0.0.1', port: 5183, strictPort: true },
  build: { outDir: 'dist', emptyOutDir: true },
})
