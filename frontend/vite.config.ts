import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vite'

const backend = 'http://127.0.0.1:3001'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 3000,
    strictPort: true,
    proxy: { '/api': backend, '/docs': backend, '/openapi.json': backend },
  },
  preview: { port: 3002, strictPort: true },
})
