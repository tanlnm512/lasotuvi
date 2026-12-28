import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // dev: proxy /api sang BE (apps/be, port 8787) — khỏi lo CORS
    proxy: {
      '/api': 'http://localhost:8787',
    },
  },
});
