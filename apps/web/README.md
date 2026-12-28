# @tu-binh/web

Web app Tử Bình — **Phase 2** (Vite + React + TypeScript).

## Chạy

```bash
# từ root của monorepo:
npm run be        # terminal 1: BE tại :8787 (bắt buộc)
npm run web       # terminal 2: web tại http://localhost:5173
```

Vite dev proxy `/api` → `http://localhost:8787` nên không cần lo CORS khi dev.
Build production: `npm run build --workspace @tu-binh/web`.

## Chức năng

- Form nhập ngày sinh **dương lịch hoặc âm lịch** (có tháng nhuận), giờ sinh (bắt buộc),
  giới tính, múi giờ.
- Hiển thị: ngày dương ↔ âm, Tứ Trụ (can/chi/thập thần/tàng can/trường sinh/na âm),
  Thai nguyên, trạng thái mùa, thân cường/nhược + dụng thần, Đại Vận (hướng + bảng),
  Lưu niên vận đầu, cảnh báo gần tiết khí, luận giải tiếng Việt (mỗi đoạn có tag nguồn).
- Toàn bộ tính toán nằm ở BE (`apps/be` → `@tu-binh/engine`); web chỉ render.
