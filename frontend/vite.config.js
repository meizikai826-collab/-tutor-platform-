// frontend/vite.config.js
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src')
    }
  },
  server: {
    port: 5173,
    proxy: {
      '/api/v1/auth': {
        target: 'http://localhost:3001',
        changeOrigin: true
      },
 '/api/v1/teachers': {
        target: 'http://localhost:3002',
        changeOrigin: true
      },
      '/api/v1/teacher': {
        target: 'http://localhost:3002',
        changeOrigin: true
      },
      '/api/v1/parent': {
        target: 'http://localhost:3002',
        changeOrigin: true
      },
      '/api/v1/resumes': {
        target: 'http://localhost:3002',
        changeOrigin: true
      },
      '/api/v1/payments': {
        target: 'http://localhost:3003',
        changeOrigin: true
      },
      '/api/v1/upload': {
        target: 'http://localhost:3002',
        changeOrigin: true
      },
      '/api/v1/export-resume': {
        target: 'http://localhost:3005',
        changeOrigin: true
      },
      '/export-resume': {
        target: 'http://localhost:3002',
        changeOrigin: true
      },
      '/uploads': {
        target: 'http://localhost:3002',
        changeOrigin: true
      }
    }
  }
})