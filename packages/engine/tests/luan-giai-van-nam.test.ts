import { describe, it, expect } from 'vitest';
import { buildChart } from '../src/engine';
import type { DoanVanNam } from '../src/engine';
import { buildLuanGiaiVanNam, VAN_NAM_LUAN, phatDoanVanNam } from '../src/engine/luan-giai-van-nam';
import { thapThanCuaCan } from '../src/engine/thap-than';

const chart = buildChart({
  calendar: 'duong',
  date: { year: 1990, month: 12, day: 5 },
  hour: 10,
  minute: 30,
  gender: 'nam',
  tz: 7,
});

const kq = buildLuanGiaiVanNam(chart);

/** Mọi đoạn luận giải của vận + của năm gom thành một danh sách để kiểm cấu trúc chung */
function tatCaDoan(): Array<{ moTa: string; d: DoanVanNam }> {
  const doan: Array<{ moTa: string; d: DoanVanNam }> = [];
  for (const v of kq.van) {
    for (const d of v.luanGiai) doan.push({ moTa: `vận ${v.canChi}`, d });
    for (const n of v.cacNam) {
      for (const d of n.luanGiai) doan.push({ moTa: `năm ${n.nam} (${n.canChi})`, d });
    }
  }
  return doan;
}

describe('Cấu trúc 8 đại vận × 10 năm', () => {
  it('có 8 vận, mỗi vận 10 năm liên tiếp, đúng startYear..endYear, tổng 80 năm', () => {
    expect(kq.van.length).toBe(8);
    let tongNam = 0;
    for (const v of kq.van) {
      tongNam += v.cacNam.length;
      expect(v.cacNam.length).toBe(10);
      expect(v.cacNam[0].nam).toBe(v.startYear);
      expect(v.cacNam[v.cacNam.length - 1].nam).toBe(v.endYear);
      for (let i = 0; i + 1 < v.cacNam.length; i++) {
        expect(v.cacNam[i + 1].nam).toBe(v.cacNam[i].nam + 1);
      }
    }
    expect(tongNam).toBe(80);
  });

  it('quyUoc copy nguyên văn từ VAN_NAM_LUAN.quyUoc', () => {
    expect(kq.quyUoc).toEqual(VAN_NAM_LUAN.quyUoc);
  });
});

describe('Mọi đoạn luận giải (vận + năm) hợp lệ', () => {
  it('ruleId, loai, tone, coThu, văn bản đều đúng hợp đồng', () => {
    const doan = tatCaDoan();
    expect(doan.length).toBeGreaterThan(0);
    const idCoThu = Object.keys(VAN_NAM_LUAN.coThu);
    for (const { moTa, d } of doan) {
      expect(d.ruleId.startsWith('van-nam-luan/'), moTa).toBe(true);
      expect(['data', 'heuristic']).toContain(d.loai);
      expect(['cat', 'hung', 'trung']).toContain(d.tone);
      expect(d.coThu.length).toBeGreaterThan(0);
      for (const id of d.coThu) {
        expect(idCoThu, `${moTa}: coThu ${id} của ${d.ruleId}`).toContain(id);
      }
      expect(d.vanBan, `${moTa}: ${d.ruleId}`).not.toContain('{');
      expect(d.vanBan).not.toContain('}');
      expect(d.chuDe).not.toContain('{');
      expect(d.chuDe).not.toContain('}');
      expect(d.vanBan.length).toBeGreaterThanOrEqual(20);
    }
  });

  it('mỗi vận có van.cauTruc/van.truongSinh/van.nguHanh/van.dungThan; mỗi năm có nam.cauTruc/nam.thapThan', () => {
    for (const v of kq.van) {
      const ids = v.luanGiai.map((d) => d.ruleId);
      for (const kieu of ['van.cauTruc', 'van.truongSinh', 'van.nguHanh', 'van.dungThan']) {
        expect(ids.some((r) => r.startsWith(`van-nam-luan/${kieu}/`)), `vận ${v.canChi} thiếu ${kieu}`).toBe(true);
      }
      for (const n of v.cacNam) {
        const idsN = n.luanGiai.map((d) => d.ruleId);
        expect(idsN.some((r) => r.startsWith('van-nam-luan/nam.cauTruc/')), `năm ${n.nam} thiếu nam.cauTruc`).toBe(true);
        expect(idsN.some((r) => r.startsWith('van-nam-luan/nam.thapThan/')), `năm ${n.nam} thiếu nam.thapThan`).toBe(true);
      }
    }
  });

  it('trụ khách của vận 1 khớp tính toán trực tiếp (thập thần + trường sinh)', () => {
    const v1 = kq.van[0];
    const [canVan, chiVan] = v1.canChi.split(' ');
    expect(v1.truong.thapThanCan).toBe(thapThanCuaCan(chart.tuTru.nhat.can, canVan));
    expect(v1.truong.truongSinh).toBe(chart.nhatCanTruongSinh[chiVan]);
  });

  it('mọi sao Thái Tuế khác null đứng đúng chi của năm đó', () => {
    for (const v of kq.van) {
      for (const n of v.cacNam) {
        if (n.thaiTue) {
          expect(n.thaiTue.chi).toBe(n.canChi.split(' ')[1]);
        }
      }
    }
  });

  it('năm trùng cả can chi với vận chứa nó luôn có đoạn nam.binhLam', () => {
    let tim = false;
    for (const v of kq.van) {
      for (const n of v.cacNam) {
        if (n.canChi === v.canChi) {
          tim = true;
          expect(n.luanGiai.some((d) => d.ruleId.startsWith('van-nam-luan/nam.binhLam/'))).toBe(true);
        }
      }
    }
    expect(tim, 'phải có ít nhất một năm trùng can chi vận').toBe(true);
  });

  it('kết quả tất định: cùng lá số → cùng kết quả, không phụ thuộc thời điểm chạy', () => {
    expect(JSON.stringify(buildLuanGiaiVanNam(chart))).toBe(JSON.stringify(buildLuanGiaiVanNam(chart)));
  });
});

describe('phat (phatDoanVanNam) — máy thực thi quy tắc', () => {
  it('throw khi kieu không tồn tại', () => {
    expect(() => phatDoanVanNam('khong-ton-tai', 'macDinh', {})).toThrow();
  });

  it('throw khi khoá không tồn tại', () => {
    expect(() =>
      phatDoanVanNam('van.cauTruc', 'khoa-lac', { canVan: 'Giáp', chiVan: 'Ngọ', canChiVan: 'Giáp Ngọ' })
    ).toThrow();
  });

  it('throw khi thiếu tham số của mẫu', () => {
    // chuDe của nam.chanh dùng {doiTuong} — thiếu thì phải throw, không lặng lẽ điền rỗng
    expect(() => phatDoanVanNam('nam.chanh', 'nhat', { nam: 2000, tuoi: 11, canChi: 'Giáp Tý' })).toThrow();
  });

  it('điền đủ tham số thì trả đoạn đúng ruleId/loai/tone', () => {
    const d = phatDoanVanNam('nam.chanh', 'nhat', { nam: 2000, tuoi: 11, canChi: 'Giáp Tý', doiTuong: 'trụ ngày' });
    expect(d.ruleId).toBe('van-nam-luan/nam.chanh/nhat');
    expect(['data', 'heuristic']).toContain(d.loai);
    expect(['cat', 'hung', 'trung']).toContain(d.tone);
    expect(d.chuDe).toContain('trụ ngày'); // chuDe nam.chanh chỉ có {doiTuong}; can chi nằm ở vanBan
    expect(d.vanBan).toContain('Giáp Tý');
    expect(d.vanBan.length).toBeGreaterThan(0);
  });
});
