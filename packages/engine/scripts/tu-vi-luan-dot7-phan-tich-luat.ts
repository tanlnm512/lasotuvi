#!/usr/bin/env ts
/**
 * Đợt 9 — SOÁT một câu luật KHÔNG BAO GIỜ KHỚP: điều kiện nào chưa từng đúng ở bất kỳ cung nào?
 *
 * Vì sao có script này: quét 60.000 lá (tu-vi-luan-dot7-phu-luat.ts) vẫn còn câu luật không khớp lá nào. Một câu không khớp bao giờ
 * chỉ có hai khả năng: (a) nào đó trong các điều kiện của nó KHÔNG THỂ đúng (viết sai điều kiện, hoặc cấu hình sao không thể xảy ra
 * theo phép an sao), hoặc (b) mỗi điều kiện đều đúng được riêng lẻ nhưng không thể cùng lúc. Script phân biệt hai trường hợp bằng cách
 * đếm, trên N lá số tất định, số (lá, cung) mà TỪNG điều kiện đúng riêng lẻ và số điều kiện cùng đúng nhiều nhất.
 * Kết quả là dấu hiệu để NGƯỜI LẬP đọc lại câu Hán — không tự sửa bảng luật.
 *
 * Chạy (tại gốc repo):
 *   npx tsx packages/engine/scripts/tu-vi-luan-dot7-phan-tich-luat.ts --ids <chuỗi chứa id>[,<chuỗi>…] [--so-lan 4000] [--vi-du]
 * (--vi-du: in các dòng đánh giá của một (lá, cung) chỉ thiếu đúng MỘT điều kiện — nếu có). Chỉ đọc engine + data; KHÔNG ghi file nào của repo.
 */
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { buildLaSoTuVi } from '../src/engine';
import { buildLuanDot7, danhGiaDieuKienDot7 } from '../src/engine/luan-giai-tu-vi-dot7';

interface LuatData {
  phanTich?: { luat?: { nd?: string; nguCanh?: string | null; dk?: unknown[]; vong?: unknown[] } };
}
const DU_LIEU = fileURLToPath(new URL('../data/tu-vi/luan-giai-dot7.json', import.meta.url));
const D = JSON.parse(readFileSync(DU_LIEU, 'utf8')) as { doan: Record<string, { nhom: string } & LuatData> };

const args = process.argv.slice(2);
const SO_LAN = Number(args[args.indexOf('--so-lan') + 1] ?? 4000);
const CHUOI = args.flatMap((a, i) => (i > 0 && args[i - 1] === '--ids' ? a.split(',') : []));
const VI_DU = args.includes('--vi-du');
const CAU_LUAT = Object.entries(D.doan)
  .filter(([, d]) => {
    const L = d.nhom === 'G.toHop' ? d.phanTich?.luat : undefined;
    return !!L && !L.nd && L.nguCanh === null && ((L.dk?.length ?? 0) > 0 || (L.vong?.length ?? 0) > 0);
  })
  .map(([id]) => id)
  .filter(id => CHUOI.length === 0 || CHUOI.some(c => id.includes(c)));
if (CHUOI.length > 0 && CAU_LUAT.length === 0) throw new Error('không có câu luật nào khớp chuỗi --ids');

/** PRNG tất định (LCG) — cùng seed với tu-vi-luan-dot7-phu-luat.ts → cùng bộ lá */
function taoNgauNhien(seed: number): () => number {
  let s = seed >>> 0;
  return () => {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    return s / 4294967296;
  };
}
const rand = taoNgauNhien(20261228);

interface ThongKe {
  soDK: number;
  /** số (lá, cung) điều kiện thứ j đúng riêng lẻ */
  dungRieng: number[];
  viDu?: { input: string; chi: string; dong: string[] };
}
const thongKe: Record<string, ThongKe> = {};
for (const id of CAU_LUAT) thongKe[id] = { soDK: 0, dungRieng: [] };

const t0 = Date.now();
for (let i = 0; i < SO_LAN; i++) {
  const input = {
    calendar: 'am' as const,
    date: { year: 1948 + Math.floor(rand() * 64), month: 1 + Math.floor(rand() * 12), day: 1 + Math.floor(rand() * 28) },
    hour: Math.floor(rand() * 24),
    minute: Math.floor(rand() * 60),
    gender: rand() < 0.5 ? ('nam' as const) : ('nu' as const),
    tz: 7,
  };
  const lsv = buildLaSoTuVi(input);
  // giữ cùng số lần gọi bộ sinh với script tìm lá mẫu → cùng bộ lá (ba năm lưu ở đó; ở đây không dùng)
  Array.from({ length: 3 }, () => Math.min(2099, input.date.year + 1 + Math.floor(rand() * 100)));
  const kq = buildLuanDot7(lsv, []);
  const daKhop = new Set<string>();
  for (const ds of Object.values(kq.toHopLuat)) for (const d of ds) daKhop.add(d.id);
  for (const id of CAU_LUAT) {
    if (daKhop.has(id)) continue; // câu đã khớp lá này → mọi điều kiện cùng đúng được, không cần phân tích
    const t = thongKe[id];
    for (const c of lsv.cung12) {
      const kqDk = danhGiaDieuKienDot7(lsv, id, c.chi);
      if (kqDk === null) continue;
      if (t.soDK === 0 && kqDk.length > 0) {
        t.soDK = kqDk.length;
        t.dungRieng = kqDk.map(() => 0);
      }
      const soDung = kqDk.filter(x => x.dung).length;
      kqDk.forEach((x, j) => {
        if (x.dung) t.dungRieng[j]++;
      });
      if (VI_DU && t.viDu === undefined && soDung === t.soDK - 1) {
        t.viDu = { input: JSON.stringify(input), chi: c.chi, dong: kqDk.map(x => (x.dung ? '✓ ' : '✗ ') + x.dong) };
      }
    }
  }
}

console.log(`soát ${CAU_LUAT.length} câu luật trên ${SO_LAN} lá (${((Date.now() - t0) / 1000).toFixed(0)} giây) — "riêng lẻ" = số (lá, cung) điều kiện ấy đúng`);
for (const [id, t] of Object.entries(thongKe)) {
  console.log(`\n${id}  — ${t.soDK} điều kiện`);
  t.dungRieng.forEach((n, j) => console.log(`    điều kiện ${j + 1}: đúng riêng lẻ ${n} lần${n === 0 ? '   ← KHÔNG BAO GIỜ đúng' : ''}`));
  if (t.viDu) {
    console.log(`    ví dụ chỉ thiếu đúng 1 điều kiện — ${t.viDu.input} · cung ${t.viDu.chi}`);
    for (const d of t.viDu.dong) console.log('       ' + d);
  }
}
