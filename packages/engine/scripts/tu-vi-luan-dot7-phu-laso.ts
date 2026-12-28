#!/usr/bin/env ts
/**
 * Đợt 9 — dựng LÁ SỐ + LƯU NIÊN cho toàn bộ lá mẫu phủ (tests/fixtures/luan-giai-dot7/phu-luat.json và phu-cach.json) trong MỘT lần chạy,
 * ghi ra một file JSON để bản tham chiếu Python (scripts/tu-vi-luan-dot7-phu-snapshot.py) tính "đáp án" mà không phải gọi CLI từng lá.
 *
 * Với `--ts` kèm `--id <chuỗi>`: chỉ dựng các lá mẫu có id chứa chuỗi ấy VÀ kèm cả kết quả của bản TS (buildLuanDot7) để script Python so từng chỗ lệch.
 *
 * Chạy (script Python gọi; có thể chạy tay):
 *   npx tsx packages/engine/scripts/tu-vi-luan-dot7-phu-laso.ts /tmp/phu-laso.json
 *   npx tsx packages/engine/scripts/tu-vi-luan-dot7-phu-laso.ts /tmp/phu-laso.json --ts --id ty_纳音
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { buildLaSoTuVi, luuNienTuVi } from '../src/engine';
import type { ChartInput } from '../src/engine/types';
import { buildLuanDot7 } from '../src/engine/luan-giai-tu-vi-dot7';

interface ViKhop { loai: 'cung' | 'han' | 'luu'; vi: string; nam?: number }
const THU_MUC = fileURLToPath(new URL('../tests/fixtures/luan-giai-dot7/', import.meta.url));
const PHU_LUAT = (JSON.parse(readFileSync(`${THU_MUC}phu-luat.json`, 'utf8')) as { mau: Record<string, { input: ChartInput; vi: ViKhop[] }> }).mau;
const PHU_CACH = (JSON.parse(readFileSync(`${THU_MUC}phu-cach.json`, 'utf8')) as { mau: Record<string, { input: ChartInput; vi: string }> }).mau;

const args = process.argv.slice(2);
const OUT = args[0];
const CO_TS = args.includes('--ts');
const LOC = args.includes('--id') ? args[args.indexOf('--id') + 1] : '';
if (!OUT) throw new Error('thiếu đường dẫn file ra');

const kq: Record<string, { loai: 'cau' | 'cach'; input: ChartInput; cacNam: number[]; lsv: unknown; luuTheoNam: unknown; kq?: unknown }> = {};
for (const [id, m] of Object.entries(PHU_LUAT)) {
  if (LOC && !id.includes(LOC)) continue;
  const lsv = buildLaSoTuVi(m.input);
  const cacNam = [...new Set(m.vi.flatMap(v => (v.loai === 'luu' ? [v.nam as number] : [])))].sort((a, b) => a - b);
  const luuTheoNam = Object.fromEntries(cacNam.map(n => [String(n), luuNienTuVi(lsv, n)]));
  kq[id] = { loai: 'cau', input: m.input, cacNam, lsv, luuTheoNam, ...(CO_TS ? { kq: buildLuanDot7(lsv, cacNam, luuTheoNam as never) } : {}) };
}
for (const [id, m] of Object.entries(PHU_CACH)) {
  if (LOC && !id.includes(LOC)) continue;
  const lsv = buildLaSoTuVi(m.input);
  kq[id] = { loai: 'cach', input: m.input, cacNam: [], lsv, luuTheoNam: {}, ...(CO_TS ? { kq: buildLuanDot7(lsv, [], {}) } : {}) };
}
writeFileSync(OUT, JSON.stringify(kq));
console.log(`đã dựng ${Object.keys(kq).length} lá mẫu phủ → ${OUT}${CO_TS ? ' (kèm kết quả bản TS)' : ''}`);
