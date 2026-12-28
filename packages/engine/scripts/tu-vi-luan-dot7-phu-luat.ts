#!/usr/bin/env ts
/**
 * Đợt 9 — tìm LÁ MẪU phủ hết các câu luật điều kiện của bảng luật 论诸星同垣 (đợt 8) VÀ các cách cục có điều kiện (đợt 9).
 *
 * Đợt 9 (phần cách cục): đợt 7 đóng bảng cách cục mà không quét phủ → 6 cách viết ra cấu hình KHÔNG THỂ xảy ra theo phép an sao (vd. 武曲 giáp 天相)
 * hay điều kiện buộc nhầm (kc_quy_08) mà không ai biết. Script nay ghi lại thêm lá ĐẦU TIÊN làm mỗi cách (cách của lá số + cách của đại hạn) khớp
 * → tests/fixtures/luan-giai-dot7/phu-cach.json; test luan-giai-tu-vi-dot9-cau-truc đòi mọi cách có điều kiện phải có lá mẫu và khớp đúng nơi ghi.
 *
 * Vì sao có script này: đợt 8 đóng cửa với 103/225 câu luật chưa khớp lá mẫu nào (chưa được kiểm trên lá có cấu hình ấy).
 * Script quét một lượng lá số sinh ra tất định (PRNG có seed) và ghi lại, cho mỗi câu luật / cách chưa được phủ, lá ĐẦU TIÊN
 * làm câu ấy khớp (ở cung / ở đại hạn / ở lưu niên) → ghi ra `tests/fixtures/luan-giai-dot7/phu-luat.json`.
 * File ấy được test dùng (mỗi câu luật phải khớp đúng ở nơi đã ghi) và được audit K3 đối chiếu lại bằng bản tham chiếu Python.
 *
 * Chạy (tại gốc repo, Python/Node luôn từ packages/engine):
 *   npx tsx packages/engine/scripts/tu-vi-luan-dot7-phu-luat.ts                 # chỉ in số liệu (KHÔNG ghi gì)
 *   npx tsx packages/engine/scripts/tu-vi-luan-dot7-phu-luat.ts --so-lan 4000   # đổi số lá quét
 *   npx tsx packages/engine/scripts/tu-vi-luan-dot7-phu-luat.ts --ghi           # ghi file phu-luat.json (chỉ khi định ghi thật)
 *   npx tsx packages/engine/scripts/tu-vi-luan-dot7-phu-luat.ts --out /tmp/f.json  # ghi KẾT QUẢ QUÉT ra file tạm (để phân tích, không đụng repo)
 *
 * Chỉ dùng engine (bản TS đã trùng khớp tuyệt đối với oracle trên 12 lá mẫu) để TÌM; kết quả tìm được vẫn phải được
 * người lập đọc lại từng dòng điều kiện đối chiếu nguyên văn rồi mới tin.
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { buildLaSoTuVi, luuNienTuVi } from '../src/engine';
import type { ChartInput } from '../src/engine/types';
import { buildLuanDot7 } from '../src/engine/luan-giai-tu-vi-dot7';

interface LuatData { phanTich?: { loai?: string; luat?: { nd?: string; nguCanh?: string | null; dk?: unknown[]; vong?: unknown[] } } }
const DU_LIEU = fileURLToPath(new URL('../data/tu-vi/luan-giai-dot7.json', import.meta.url));
const D = JSON.parse(readFileSync(DU_LIEU, 'utf8')) as {
  doan: Record<string, { nhom: string } & LuatData>;
  cachRule: Record<string, { dk?: unknown[]; khongDo?: string }>;
  cachHanRule: Record<string, { dk?: unknown[]; khongDo?: string }>;
};
const FILE_RA = fileURLToPath(new URL('../tests/fixtures/luan-giai-dot7/phu-luat.json', import.meta.url));
const FILE_RA_CACH = fileURLToPath(new URL('../tests/fixtures/luan-giai-dot7/phu-cach.json', import.meta.url));

const args = process.argv.slice(2);
const SO_LAN = Number(args[args.indexOf('--so-lan') + 1] ?? 3000);
const GHI = args.includes('--ghi');
const OUT = args.includes('--out') ? args[args.indexOf('--out') + 1] : '';
const DOC = args.includes('--doc') ? args[args.indexOf('--doc') + 1] : '';   // file kết quả quét (--out): in dòng đánh giá từng câu để NGƯỜI ĐỌC soát
if (DOC) {
  // ── chế độ SOÁT: với từng câu luật trong file kết quả, dựng lại lá mẫu và in nguyên văn câu + mọi dòng đánh giá nơi câu khớp ──
  const kq = JSON.parse(readFileSync(DOC, 'utf8')) as { soLan: number; bi: Record<string, { input: ChartInput; vi: ViKhop[] }>; thieu: string[] };
  const loc = args.includes('--tu') ? args[args.indexOf('--tu') + 1] : '';
  console.log(`soát ${Object.keys(kq.bi).length} câu (file quét ${kq.soLan} lá)${loc ? ` — lọc chuỗi "${loc}"` : ''}`);
  for (const [id, m] of Object.entries(kq.bi)) {
    if (loc && !id.includes(loc)) continue;
    const lsv = buildLaSoTuVi(m.input);
    const cacNam = [...new Set(m.vi.flatMap(v => (v.loai === 'luu' ? [v.nam as number] : [])))].sort((a, b) => a - b);
    const luuTheoNam = Object.fromEntries(cacNam.map(n => [String(n), luuNienTuVi(lsv, n)]));
    const r = buildLuanDot7(lsv, cacNam, luuTheoNam);
    const d = (D.doan[id] as { phanTich?: { cau?: string; luat?: { kl?: string; ghiChu?: string; nd?: string } } }).phanTich;
    const i = m.input;
    console.log(`\n# ${id}`);
    console.log(`  câu: ${d?.cau ?? ''}   [lá: ${i.calendar} ${i.date.year}-${i.date.month}-${i.date.day} ${i.hour}:${i.minute} ${i.gender}; ${lsv.namCanChi}]`);
    for (const v of m.vi) {
      const ds = v.loai === 'cung' ? r.toHopLuat[v.vi] : v.loai === 'han' ? r.hanLuat[v.vi] : r.luuLuat[String(v.nam)]?.[v.vi];
      const x = ds?.find(y => y.id === id);
      if (!x) {
        console.log(`  !! KHÔNG còn khớp ở ${v.loai} ${v.vi} ${v.nam ?? ''}`);
        continue;
      }
      console.log(`  · ${v.loai === 'cung' ? `cung ${v.vi} (${lsv.cung12.find(c => c.tenCung === v.vi)?.chi})` : v.loai === 'han' ? `đại hạn ${v.vi}` : `lưu ${v.nam} · ${v.vi}`} → ${x.ketLuan ?? ''}`);
      for (const z of x.dieuKien ?? []) console.log(`       ${z}`);
      for (const bt of x.bienThe ?? []) if (bt.dung === true || bt.dung === false) console.log(`       ${bt.dung ? '✓' : '✗'} ${bt.moTa}`);
    }
  }
  process.exit(0);
}

/** PRNG tất định (LCG) — cùng seed → cùng bộ lá */
function taoNgauNhien(seed: number): () => number {
  let s = seed >>> 0;
  return () => {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

/** Mọi câu có luật điều kiện (có dk hoặc vong, không phải "không dò") */
const CAU_LUAT = Object.entries(D.doan)
  .filter(([, d]) => {
    const L = d.nhom === 'G.toHop' ? d.phanTich?.luat : undefined;
    return !!L && !L.nd && ((L.dk?.length ?? 0) > 0 || (L.vong?.length ?? 0) > 0);
  })
  .map(([id]) => id);

/** Mọi cách cục của lá số / của đại hạn có điều kiện (có dk, không phải "không dò") */
const CACH_CO_DK = [...Object.entries(D.cachRule), ...Object.entries(D.cachHanRule)].filter(([, r]) => (r.dk?.length ?? 0) > 0).map(([id]) => id);
interface ViKhop { loai: 'cung' | 'han' | 'luu'; vi: string; nam?: number }
interface MauPhu { [id: string]: { input: ChartInput; vi: ViKhop[] } }
interface MauCach { [id: string]: { input: ChartInput; vi: string } }
const phu: MauPhu = {};
const phuCach: MauCach = {};
const NAM_LUU_MAX = 2099; // nhỏ hơn NAM_MAX của engine (xem src/tu-vi/luu-nien.ts) — năm sinh ≤ 2011 nên luôn ≥ năm sinh
const rand = taoNgauNhien(20261228);

function laMoi(): ChartInput {
  const nam = 1948 + Math.floor(rand() * 64); // 1948–2011: đủ 60 hoa giáp
  return {
    calendar: 'am',
    date: { year: nam, month: 1 + Math.floor(rand() * 12), day: 1 + Math.floor(rand() * 28) },
    hour: Math.floor(rand() * 24),
    minute: Math.floor(rand() * 60),
    gender: rand() < 0.5 ? 'nam' : 'nu',
    tz: 7,
  };
}

const t0 = Date.now();
for (let i = 0; i < SO_LAN; i++) {
  const input = laMoi();
  const lsv = buildLaSoTuVi(input);
  // ba năm lưu ngẫu nhiên trong 100 năm sau sinh (luật lưu cần Lưu Kình / lưu hóa / Bạch Hổ của năm đến đúng cung)
  // năm lưu phải nằm trong khoảng engine nhận (luuNienTuVi ném lỗi ngoài NAM_MIN…NAM_MAX) → sinh 1949…2100
  const cacNam = Array.from({ length: 3 }, () => Math.min(NAM_LUU_MAX, input.date.year + 1 + Math.floor(rand() * 100))).sort((a, b) => a - b);
  const luuTheoNam = Object.fromEntries(cacNam.map((n) => [String(n), luuNienTuVi(lsv, n)]));
  const kq = buildLuanDot7(lsv, cacNam, luuTheoNam);
  for (const [cung, ds] of Object.entries(kq.toHopLuat)) for (const d of ds) ghi(d.id, { loai: 'cung', vi: cung }, input);
  for (const [cung, ds] of Object.entries(kq.hanLuat)) for (const d of ds) ghi(d.id, { loai: 'han', vi: cung }, input);
  for (const [nam, cm] of Object.entries(kq.luuLuat)) for (const [cung, ds] of Object.entries(cm)) for (const d of ds) ghi(d.id, { loai: 'luu', vi: cung, nam: Number(nam) }, input);
  for (const d of kq.cachCuc ?? []) if (d.trangThai === 'khớp' && CACH_CO_DK.includes(d.id) && !phuCach[d.id]) phuCach[d.id] = { input, vi: '(cách của lá số)' };
  for (const blk of kq.cachHan ?? [])
    for (const d of blk.doan) if (d.trangThai === 'khớp' && !phuCach[d.id]) phuCach[d.id] = { input, vi: `đại hạn ${blk.tenCung} (${blk.chiCung}) ${blk.tuoiBatDau}–${blk.tuoiKetThuc} tuổi` };
}
function ghi(id: string, vi: ViKhop, input: ChartInput): void {
  if (phu[id]) return;
  phu[id] = { input, vi: [vi] };
}

const thieu = CAU_LUAT.filter((id) => !phu[id]);
const thieuCach = CACH_CO_DK.filter((id) => !phuCach[id]);
console.log(`quét ${SO_LAN} lá trong ${((Date.now() - t0) / 1000).toFixed(0)} giây · ${phu && Object.keys(phu).length}/${CAU_LUAT.length} câu luật đã có lá mẫu`);
console.log(`còn thiếu: ${thieu.length}`);
for (const id of thieu) console.log(`  ${id}`);
console.log(`cách cục có điều kiện đã có lá mẫu: ${Object.keys(phuCach).length}/${CACH_CO_DK.length}${thieuCach.length ? ' · còn thiếu: ' + thieuCach.join(', ') : ''}`);
if (OUT) {
  writeFileSync(OUT, JSON.stringify({ soLan: SO_LAN, bi: phu, thieu }, null, 1) + '\n');
  console.log(`đã ghi kết quả quét ra ${OUT}`);
}
if (GHI) {
  writeFileSync(FILE_RA, JSON.stringify({ _ghiChu: 'Đợt 9 — lá mẫu phủ câu luật. Mỗi câu luật: một lá số (input) làm câu ấy khớp ở nơi ghi (cung / đại hạn / lưu niên). Sinh bởi scripts/tu-vi-luan-dot7-phu-luat.ts --ghi (tất định, seed 20261228); KHÔNG sửa tay.', mau: phu }, null, 1) + '\n');
  console.log(`đã ghi ${FILE_RA}`);
  writeFileSync(FILE_RA_CACH, JSON.stringify({ _ghiChu: 'Đợt 9 — lá mẫu phủ CÁCH CỤC có điều kiện (cách của lá số + cách của đại hạn). Mỗi cách: một lá số (input) làm cách ấy khớp. Sinh bởi scripts/tu-vi-luan-dot7-phu-luat.ts --ghi; test luan-giai-tu-vi-dot9-cau-truc.test.ts đòi khớp đúng và không thiếu/Thừa.', mau: phuCach }, null, 1) + '\n');
  console.log(`đã ghi ${FILE_RA_CACH}`);
}
console.log(`phủ nhờ luật lưu: ${Object.values(phu).filter((m) => m.vi[0].loai === 'luu').length} câu · luật hạn: ${Object.values(phu).filter((m) => m.vi[0].loai === 'han').length} câu`);
