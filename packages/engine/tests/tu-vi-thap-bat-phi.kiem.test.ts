import { describe, it, expect } from 'vitest';
import { readFileSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';
import { buildLaSoTuVi } from '../src/engine';
import type { ChartInput } from '../src/engine/types';
import { buildLaSoPhiTinh } from '../src/tu-vi/phi-tinh';

// ═══════════ KIỂM ĐỘC LẬP ĐỢT 9b — bản TS của lá số 十八飛星 TRÙNG KHỚP TUYỆT ĐỐI với bản tham chiếu Python ═══════════
// Bản tham chiếu: scripts/tu-vi-thap-bat-phi-oracle.py (phiên chính viết, tự kiểm các thí dụ trong sách bằng --kiem).
// Đáp án ghi ở tests/fixtures/tu-vi/thap-bat-phi/<ten>.json bởi scripts/tu-vi-thap-bat-phi-snapshot.py — không sửa tay.
// Bộ mẫu: 12 mẫu dùng chung của đợt 7 + mẫu riêng phủ các nhánh của phép an 十八飛星 (tháng nhuận, Tý muộn,
// 6 ngày qua cung 3/8/13/18/23/28 với giờ 午 chưa qua / 未 đã qua, ngày 30, dương lịch, nam/nữ).
//
// Test do phiên chính viết — không lấy từ tác giả bản TS.

interface Mau {
  ten: string;
  input: ChartInput;
  namCanChi: string;
  ngayAm: string;
  ketQua: unknown;
}

const THU_MUC = fileURLToPath(new URL('./fixtures/tu-vi/thap-bat-phi/', import.meta.url));

/** JSON chuẩn hoá (key sắp xếp) — so bất kể thứ tự key object */
function chuanHoa(x: unknown): string {
  if (Array.isArray(x)) return `[${x.map(chuanHoa).join(',')}]`;
  if (x !== null && typeof x === 'object') {
    const o = x as Record<string, unknown>;
    return `{${Object.keys(o)
      .sort()
      .map(k => `${JSON.stringify(k)}:${chuanHoa(o[k])}`)
      .join(',')}}`;
  }
  return JSON.stringify(x);
}

/** Tìm chỗ lệch đầu tiên giữa hai kết quả (để báo lỗi dễ đọc) */
function viTriLech(a: unknown, b: unknown, duong = '$'): string | null {
  if (chuanHoa(a) === chuanHoa(b)) return null;
  if (Array.isArray(a) && Array.isArray(b)) {
    for (let i = 0; i < Math.max(a.length, b.length); i++) {
      const v = viTriLech(a[i], b[i], `${duong}[${i}]`);
      if (v) return v;
    }
  }
  if (a !== null && b !== null && typeof a === 'object' && typeof b === 'object' && !Array.isArray(a) && !Array.isArray(b)) {
    const ka = Object.keys(a as object);
    const kb = Object.keys(b as object);
    const thieu = ka.find(k => !kb.includes(k));
    if (thieu) return `${duong}: TS có key "${thieu}", oracle không có`;
    const thieu2 = kb.find(k => !ka.includes(k));
    if (thieu2) return `${duong}: oracle có key "${thieu2}", TS không có`;
    for (const k of ka) {
      const v = viTriLech((a as Record<string, unknown>)[k], (b as Record<string, unknown>)[k], `${duong}.${k}`);
      if (v) return v;
    }
  }
  return `${duong}\n    TS    : ${chuanHoa(a)?.slice(0, 300)}\n    oracle: ${chuanHoa(b)?.slice(0, 300)}`;
}

const BO_MAU = readdirSync(THU_MUC)
  .filter(f => f.endsWith('.json'))
  .sort()
  .map(f => JSON.parse(readFileSync(join(THU_MUC, f), 'utf8')) as Mau);

describe('đợt 9b — lá số 十八飛星: bản TS trùng khớp tuyệt đối với bản tham chiếu Python', () => {
  it('đủ bộ mẫu phủ các nhánh (≥ 20 mẫu: 12 mẫu dùng chung + tháng nhuận + Tý muộn + 6 ngày qua cung + ngày 30 + dương lịch)', () => {
    expect(BO_MAU.length).toBeGreaterThanOrEqual(20);
    expect(BO_MAU.some(m => m.ngayAm.includes('tháng nhuận'))).toBe(true);
    expect(BO_MAU.some(m => m.input.hour === 23)).toBe(true);
    expect(BO_MAU.some(m => m.input.calendar === 'duong')).toBe(true);
    // sáu ngày qua cung 3/8/13/18/23/28 phải có cả hai nhánh giờ 午 (chưa qua) và 未 (đã qua)
    const quaCung = BO_MAU.filter(m => m.ketQua !== null && typeof m.ketQua === 'object' && 'ngay' in (m.ketQua as object) && [3, 8, 13, 18, 23, 28].includes((m.ketQua as { ngay: number }).ngay));
    expect(quaCung.map(m => m.ten).join(', ')).toContain('pt-ngay');
  });

  for (const m of BO_MAU) {
    it(`${m.ten} (${m.namCanChi} ${m.ngayAm} giờ ${m.input.hour}) — ${m.ketQua && typeof m.ketQua === 'object' && 'menh' in (m.ketQua as object) ? `Mệnh ${(m.ketQua as { menh: string }).menh}` : ''}`, () => {
      const lsv = buildLaSoTuVi(m.input);
      const ts = buildLaSoPhiTinh(lsv);
      const lech = viTriLech(ts, m.ketQua);
      expect(lech, m.ten).toBeNull();
    });
  }
});
