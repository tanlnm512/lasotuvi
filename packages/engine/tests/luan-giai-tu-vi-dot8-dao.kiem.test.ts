import { describe, it, expect } from 'vitest';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';
import type { ChartInput } from '../src/engine/types';
import { buildLaSoTuVi } from '../src/engine';
import { buildLuanDot8Dao } from '../src/engine/luan-giai-tu-vi-dot8-dao';
import { buildLuanGiaiTuVi } from '../src/engine/luan-giai-tu-vi';

// ═══════════ KIỂM ĐỘC LẬP ĐỢT 8B — sách Tử Vi THỨ HAI (《紫微斗數》續道藏本) luận theo GIỜ SINH ═══════════
// Bản tham chiếu Python (phiên chính viết): scripts/tu-vi-luan-dot8-dao-oracle.py; đáp án ở tests/fixtures/luan-giai-dot8-dao/<tên>.oracle.json
// do scripts/tu-vi-luan-dot8-dao-snapshot.py ghi (không sửa tay). Test này do phiên chính viết — không lấy từ tác giả bản TS.

interface Mau {
  ten: string;
  input: ChartInput;
}
interface Snapshot {
  ten: string;
  input: ChartInput;
  sha256Data: string;
  ketQua: unknown;
}

const THU_MUC = fileURLToPath(new URL('./fixtures/luan-giai-dot8-dao/', import.meta.url));
const BO_MAU = (JSON.parse(readFileSync(fileURLToPath(new URL('./fixtures/luan-giai-dot7/bo-mau.json', import.meta.url)), 'utf8')) as { mau: Mau[] }).mau;
const DATA = fileURLToPath(new URL('../data/tu-vi/luan-giai-dot8-dao.json', import.meta.url));

function chuanHoa(x: unknown): string {
  if (Array.isArray(x)) return `[${x.map(chuanHoa).join(',')}]`;
  if (x !== null && typeof x === 'object') {
    const o = x as Record<string, unknown>;
    return `{${Object.keys(o)
      .sort()
      .map((k) => `${JSON.stringify(k)}:${chuanHoa(o[k])}`)
      .join(',')}}`;
  }
  return JSON.stringify(x);
}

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
    const thieu = ka.find((k) => !kb.includes(k));
    if (thieu) return `${duong}: TS có key "${thieu}", oracle không có`;
    const thieu2 = kb.find((k) => !ka.includes(k));
    if (thieu2) return `${duong}: oracle có key "${thieu2}", TS không có`;
    for (const k of ka) {
      const v = viTriLech((a as Record<string, unknown>)[k], (b as Record<string, unknown>)[k], `${duong}.${k}`);
      if (v) return v;
    }
  }
  return `${duong}\n    TS    : ${chuanHoa(a)?.slice(0, 400)}\n    oracle: ${chuanHoa(b)?.slice(0, 400)}`;
}

const snapshot = (ten: string): Snapshot => JSON.parse(readFileSync(join(THU_MUC, `${ten}.oracle.json`), 'utf8')) as Snapshot;

describe('Đợt 8B — bản TS trùng khớp tuyệt đối với bản tham chiếu Python (luận theo giờ sinh)', () => {
  it('snapshot ghi trên đúng data hiện tại (sha256) — đổi data thì chạy lại scripts/tu-vi-luan-dot8-dao-snapshot.py', () => {
    const sha = createHash('sha256').update(readFileSync(DATA)).digest('hex');
    for (const m of BO_MAU) expect(snapshot(m.ten).sha256Data, `snapshot ${m.ten} lỗi thời`).toBe(sha);
  });

  for (const m of BO_MAU) {
    it(`${m.ten}: buildLuanDot8Dao = oracle (giờ ${m.input.hour})`, () => {
      const ts = buildLuanDot8Dao(buildLaSoTuVi(m.input));
      const lech = viTriLech(ts, snapshot(m.ten).ketQua);
      expect(lech, `lệch đầu tiên tại ${lech?.split('\n')[0] ?? ''}`).toBeNull();
    });
  }
});

describe('Đợt 8B — tính chất độc lập với oracle', () => {
  const coBan: ChartInput = { calendar: 'duong', date: { year: 1990, month: 12, day: 5 }, hour: 10, minute: 30, gender: 'nam', tz: 7 };
  const CHI_THEO_GIO = ['Tý', 'Sửu', 'Sửu', 'Dần', 'Dần', 'Mão', 'Mão', 'Thìn', 'Thìn', 'Tỵ', 'Tỵ', 'Ngọ', 'Ngọ', 'Mùi', 'Mùi', 'Thân', 'Thân', 'Dậu', 'Dậu', 'Tuất', 'Tuất', 'Hợi', 'Hợi', 'Tý'];

  it('24 giờ đồng hồ → đúng địa chi giờ (23:00–00:59 = Tý, 01:00–02:59 = Sửu, …)', () => {
    for (let h = 0; h < 24; h++) {
      const kq = buildLuanDot8Dao(buildLaSoTuVi({ ...coBan, hour: h }));
      expect(kq.gioSinh, `giờ ${h}`).toBe(h);
      expect(kq.chiGio, `giờ ${h}`).toBe(CHI_THEO_GIO[h]);
    }
  });

  it('mỗi giờ: đúng MỘT câu luận giờ sinh của trẻ (khớp, nêu đúng nhóm chi của giờ); 3 đoạn mệnh tinh theo giờ (giờ Hợi 4 — sách có hai bài 上四刻); 3 câu tên giờ tham khảo', () => {
    const nhom = [['Tý', 'Ngọ', 'Mão', 'Dậu'], ['Dần', 'Thân', 'Tỵ', 'Hợi'], ['Thìn', 'Tuất', 'Sửu', 'Mùi']];
    for (let h = 0; h < 24; h++) {
      const kq = buildLuanDot8Dao(buildLaSoTuVi({ ...coBan, hour: h }));
      expect(kq.thoiKe.length, `giờ ${h}`).toBe(1);
      expect(kq.thoiKe[0].trangThai).toBe('khớp');
      expect(kq.thoiKe[0].chuDe).toContain(`câu nêu nhóm ${nhom.find((n) => n.includes(kq.chiGio))!.join('/')}`);
      expect(kq.thoiKe[0].dieuKien?.[0]).toContain(`thuộc giờ ${kq.chiGio}`);
      expect(kq.menhTinhGio.length, `giờ ${h}`).toBe(kq.chiGio === 'Hợi' ? 4 : 3);
      for (const d of kq.menhTinhGio) {
        expect(d.trangThai).toBeUndefined(); // sách không định nghĩa ranh giới khắc → chỉ tham khảo
        expect(d.chuDe).toContain(`Sinh giờ ${kq.chiGio}`);
        expect(d.dieuKien?.[1]).toContain('không chọn theo phút');
      }
      expect(kq.thamKhao.map((d) => d.id)).toEqual(['dz_t_01', 'dz_t_02', 'dz_t_03']);
    }
  });

  it('thuần: gọi hai lần ra như nhau; mọi id đều có trong data', () => {
    const lsv = buildLaSoTuVi(coBan);
    expect(JSON.stringify(buildLuanDot8Dao(lsv))).toBe(JSON.stringify(buildLuanDot8Dao(lsv)));
    const data = JSON.parse(readFileSync(DATA, 'utf8')) as { doan: Record<string, { nguonTrich: string }> };
    const kq = buildLuanDot8Dao(lsv);
    for (const d of [...kq.thoiKe, ...kq.menhTinhGio, ...kq.thamKhao]) {
      expect(data.doan[d.id], d.id).toBeDefined();
      expect(data.doan[d.id].nguonTrich).toContain('revid 11135824');
    }
  });

  it('tích hợp vào buildLuanGiaiTuVi: dot8Dao mang đúng nguyên văn / dịch / nguồn / ghi chú của data + quy ước đợt 8B', () => {
    const lsv = buildLaSoTuVi(coBan);
    const x = buildLuanGiaiTuVi(lsv, [2027]);
    const data = JSON.parse(readFileSync(DATA, 'utf8')) as { doan: Record<string, { trich: string; dich: string; nguonTrich: string; dong: number; ghiChu?: string }>; quyUoc: string[] };
    expect(x.dot8Dao.chiGio).toBe('Tỵ');
    expect(x.dot8Dao.quyUoc).toEqual(data.quyUoc);
    expect(x.dot8Dao.quyUoc.length).toBeGreaterThanOrEqual(5);
    expect(x.dot8Dao.thoiKe.length).toBe(1);
    for (const d of [...x.dot8Dao.thoiKe, ...x.dot8Dao.menhTinhGio, ...x.dot8Dao.thamKhao]) {
      expect(d.vanBan, d.id).toBe(data.doan[d.id].dich);
      expect(d.trich, d.id).toBe(data.doan[d.id].trich);
      expect(d.nguon, d.id).toBe(data.doan[d.id].nguonTrich);
      expect(d.dong, d.id).toBe(data.doan[d.id].dong);
      if (data.doan[d.id].ghiChu) expect(d.ghiChu, d.id).toBe(data.doan[d.id].ghiChu);
    }
    // giờ Tỵ có 3 đoạn mệnh tinh, đoạn giữa giờ (中刻) mang ghi chú về 兄弟森杖
    expect(x.dot8Dao.menhTinhGio.map((d) => d.id)).toEqual(['dz_m_巳_1', 'dz_m_巳_2', 'dz_m_巳_3']);
    expect(x.dot8Dao.menhTinhGio[1].ghiChu).toContain('兄弟森杖');
  });
});
