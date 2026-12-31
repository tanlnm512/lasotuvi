import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // host LAN/tunnel (đợt 11b): cho phép mọi Host header — Vite 5.4 chặn host lạ chống DNS-rebinding;
    // URL trycloudflare đổi mỗi lần chạy nên liệt kê cứng không thực tế. LƯU Ý: dev server phục vụ cả mã nguồn —
    // muốn public nghiêm túc thì dùng `vite build` + `vite preview` (hoặc BE phục vụ static).
    allowedHosts: true,
    // dev: proxy /api sang BE (apps/be, port 8787) — khỏi lo CORS
    proxy: {
      '/api': 'http://localhost:8787',
    },
  },
  // preview (vite build + preview): cùng proxy để bản production kiểm được qua BE thật.
  // Phải để ở cấp gốc: Vite chỉ đọc `preview` cạnh `server`, không đọc `server.preview`.
  preview: {
    port: 4173,
    proxy: {
      '/api': 'http://localhost:8787',
    },
  },
});
