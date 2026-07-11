import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    host: true,
    port: 5173,
    proxy: {
      '/api': {
        target: process.env.VITE_API_PROXY_TARGET || 'http://localhost:8000',
        changeOrigin: true,
      },
      '/labs/sql-injection': {
        target: process.env.VITE_SQLI_PROXY_TARGET || 'http://localhost:5001',
        changeOrigin: true,
      },
      '/labs/blind-sql-injection': {
        target: process.env.VITE_BLIND_SQLI_PROXY_TARGET || 'http://localhost:5002',
        changeOrigin: true,
      },
      '/labs/command-injection': {
        target: process.env.VITE_CMDI_PROXY_TARGET || 'http://localhost:5003',
        changeOrigin: true,
      },
      '/labs/ssrf': {
        target: process.env.VITE_SSRF_PROXY_TARGET || 'http://localhost:5004',
        changeOrigin: true,
      },
      '/labs-safe/sql-injection': {
        target: process.env.VITE_SQLI_PROXY_TARGET || 'http://localhost:5001',
        changeOrigin: true,
      },
      '/labs-safe/blind-sql-injection': {
        target: process.env.VITE_BLIND_SQLI_PROXY_TARGET || 'http://localhost:5002',
        changeOrigin: true,
      },
      '/labs-safe/command-injection': {
        target: process.env.VITE_CMDI_PROXY_TARGET || 'http://localhost:5003',
        changeOrigin: true,
      },
      '/labs-safe/ssrf': {
        target: process.env.VITE_SSRF_PROXY_TARGET || 'http://localhost:5004',
        changeOrigin: true,
      },
    },
  },
})
