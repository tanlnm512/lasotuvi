import { describe, it, expect } from 'vitest';
import { thapThanCuaCan } from '../src/engine/thap-than';
import { THAP_THAN_RULES } from '../src/engine/rules';
import { chartOf, eightCharOf, vectors } from './helpers';
import type { Fixture } from './helpers';

describe('Thập Thần — unit test suy diễn định nghĩa', () => {
  // Nhật can Giáp (Mộc dương): 10 tổ hợp trùm toàn bộ quan hệ × âm dương
  const cases: Array<[string, string]> = [
    ['Giáp', 'Tỷ Kiên'], // đồng hành đồng AD
    ['Ất', 'Kiếp Tài'], // đồng hành dị AD
    ['Bính', 'Thực Thần'], // ta sinh, đồng AD
    ['Đinh', 'Thương Quan'], // ta sinh, dị AD
    ['Nhâm', 'Thiên Ấn'], // sinh ta, đồng AD
    ['Quý', 'Chính Ấn'], // sinh ta, dị AD
    ['Mậu', 'Thiên Tài'], // ta khắc, đồng AD
    ['Kỷ', 'Chính Tài'], // ta khắc, dị AD
    ['Canh', 'Thất Sát'], // khắc ta, đồng AD
    ['Tân', 'Chính Quan'], // khắc ta, dị AD
  ];
  for (const [x, tt] of cases) {
    it(`Nhật can Giáp + can ${x} = ${tt}`, () => {
      expect(thapThanCuaCan('Giáp', x)).toBe(tt);
    });
  }
});

describe('Thập Thần — đối chéo với thư viện (SHI_SHEN) trên mọi fixture', () => {
  const bangHan = THAP_THAN_RULES.hanViet as Record<string, string>;

  for (const fx of vectors.fixtures as Fixture[]) {
    it(`fixture ${fx.id}: thập thần can + tàng can khớp lunar-typescript`, () => {
      const c = chartOf(fx);
      const ec = eightCharOf(c);

      const libraryCan = [
        bangHan[ec.getYearShiShenGan()],
        bangHan[ec.getMonthShiShenGan()],
        // bỏ trụ ngày: thư viện không định nghĩa thập thần của nhật can với chính nó,
        // engine trả "Tỷ Kiên" theo bảng tra Việt Nam (can trụ ngày = nhật can)
        null,
        bangHan[ec.getTimeShiShenGan()],
      ];
      const engineCan = [
        c.tuTru.nien.thapThan,
        c.tuTru.nguyet.thapThan,
        c.tuTru.nhat.thapThan,
        c.tuTru.thoi.thapThan,
      ];
      expect(engineCan[0]).toBe(libraryCan[0]);
      expect(engineCan[1]).toBe(libraryCan[1]);
      expect(engineCan[2]).toBe('Tỷ Kiên');
      expect(engineCan[3]).toBe(libraryCan[3]);

      const libraryTangCan = [
        ec.getYearShiShenZhi().map((s) => bangHan[s]),
        ec.getMonthShiShenZhi().map((s) => bangHan[s]),
        ec.getDayShiShenZhi().map((s) => bangHan[s]),
        ec.getTimeShiShenZhi().map((s) => bangHan[s]),
      ];
      const engineTangCan = [
        c.tuTru.nien.thapThanTangCan,
        c.tuTru.nguyet.thapThanTangCan,
        c.tuTru.nhat.thapThanTangCan,
        c.tuTru.thoi.thapThanTangCan,
      ];
      expect(engineTangCan).toEqual(libraryTangCan);
    });
  }

  it('bảng dịch thập thần trùm đủ 10 tên', () => {
    const ten = Object.values(bangHan);
    for (const t of ['Tỷ Kiên', 'Kiếp Tài', 'Thực Thần', 'Thương Quan', 'Chính Tài', 'Thiên Tài', 'Chính Quan', 'Thất Sát', 'Chính Ấn', 'Thiên Ấn']) {
      expect(ten).toContain(t);
    }
  });
});
