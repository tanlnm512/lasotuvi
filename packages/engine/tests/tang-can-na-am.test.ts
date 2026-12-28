import { describe, it, expect } from 'vitest';
import { tangCanCuaChi, naAm } from '../src/engine/can-chi';
import { CAN, CHI, NA_AM_RULES, hanKyTuToViet } from '../src/engine/rules';
import { chartOf, eightCharOf, vectors } from './helpers';
import type { Fixture } from './helpers';

const NA_AM_HAN_VIET = NA_AM_RULES.hanViet as Record<string, string>;

describe('Tàng Can — đối chéo với thư viện', () => {
  it('tàng can của cả 12 chi khớp LunarUtil.ZHI_HIDE_GAN (qua hide gan của trụ từng fixture)', () => {
    // mỗi fixture cho 4 chi; 15 fixture × 4 trụ phủ đủ 12 chi nhiều lần
    const khacBiet: string[] = [];
    for (const fx of vectors.fixtures as Fixture[]) {
      const c = chartOf(fx);
      const ec = eightCharOf(c);
      const library = [
        ec.getYearHideGan().map(hanKyTuToViet),
        ec.getMonthHideGan().map(hanKyTuToViet),
        ec.getDayHideGan().map(hanKyTuToViet),
        ec.getTimeHideGan().map(hanKyTuToViet),
      ];
      const engine = [
        c.tuTru.nien.tangCan,
        c.tuTru.nguyet.tangCan,
        c.tuTru.nhat.tangCan,
        c.tuTru.thoi.tangCan,
      ];
      for (let i = 0; i < 4; i++) {
        if (JSON.stringify(engine[i]) !== JSON.stringify(library[i])) {
          khacBiet.push(`${fx.id} trụ ${i}: engine=${JSON.stringify(engine[i])} library=${JSON.stringify(library[i])}`);
        }
      }
    }
    expect(khacBiet).toEqual([]);
  });

  it('12 chi đều có tàng can và chính khí đứng đầu', () => {
    for (const chi of CHI) {
      expect(tangCanCuaChi(chi).length).toBeGreaterThan(0);
    }
    // chính khí = ngũ hành chính của chi
    expect(tangCanCuaChi('Tý')[0]).toBe('Quý');
    expect(tangCanCuaChi('Dần')[0]).toBe('Giáp');
    expect(tangCanCuaChi('Dậu')[0]).toBe('Tân');
    expect(tangCanCuaChi('Hợi')[0]).toBe('Nhâm');
  });
});

describe('Na Âm — bảng 60 tổ hợp và đối chéo thư viện', () => {
  it('60 tổ hợp can chi đều có na âm', () => {
    let dem = 0;
    for (let iCan = 0; iCan < 10; iCan++) {
      for (let iChi = 0; iChi < 12; iChi++) {
        if ((iCan + iChi) % 2 !== 0) continue; // 60 hoa giáp: can và chi cùng tính âm dương
        const g = CAN[iCan];
        const z = CHI[iChi];
        expect(() => naAm(g, z)).not.toThrow();
        dem++;
      }
    }
    expect(dem).toBe(60);
  });

  it('tổ hợp can chi khác tính âm dương không tồn tại', () => {
    expect(() => naAm('Giáp', 'Sửu')).toThrow();
  });

  for (const fx of vectors.fixtures as Fixture[]) {
    it(`fixture ${fx.id}: na âm 4 trụ khớp lunar-typescript`, () => {
      const c = chartOf(fx);
      const ec = eightCharOf(c);
      const library = [ec.getYearNaYin(), ec.getMonthNaYin(), ec.getDayNaYin(), ec.getTimeNaYin()];
      const engine = [c.tuTru.nien.naAm, c.tuTru.nguyet.naAm, c.tuTru.nhat.naAm, c.tuTru.thoi.naAm];
      expect(engine).toEqual(library.map((s) => NA_AM_HAN_VIET[s]));
    });
  }
});
