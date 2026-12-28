import { describe, it, expect } from 'vitest';
import { mapTruongSinh, truongSinhTai } from '../src/engine/truong-sinh';
import { CHI, TRUONG_SINH_RULES } from '../src/engine/rules';
import { chartOf, eightCharOf, vectors } from './helpers';
import type { Fixture } from './helpers';

const BANG_HAN = TRUONG_SINH_RULES.hanViet as Record<string, string>;

describe('Trường Sinh thập nhị cung — unit test vị trí kinh điển', () => {
  it('10 can có Trường Sinh đúng vị trí cổ điển', () => {
    const kyVong: Array<[string, string]> = [
      ['Giáp', 'Hợi'], ['Ất', 'Ngọ'], ['Bính', 'Dần'], ['Đinh', 'Dậu'], ['Mậu', 'Dần'],
      ['Kỷ', 'Dậu'], ['Canh', 'Tỵ'], ['Tân', 'Tý'], ['Nhâm', 'Thân'], ['Quý', 'Mão'],
    ];
    for (const [can, chi] of kyVong) {
      expect(truongSinhTai(can, chi)).toBe('Trường Sinh');
    }
  });

  it('chiều thuận của can dương (Giáp từ Hợi đi xuôi): Đế Vượng tại Mão, Tử tại Ngọ', () => {
    // Giáp: TS Hợi(11) → MD Tý → QĐ Sửu → LQ Dần → ĐV Mão → Suy Thìn → Bệnh Tỵ → Tử Ngọ → ...
    expect(truongSinhTai('Giáp', 'Mão')).toBe('Đế Vượng');
    expect(truongSinhTai('Giáp', 'Ngọ')).toBe('Tử');
    expect(truongSinhTai('Giáp', 'Hợi')).toBe('Trường Sinh');
  });

  it('chiều nghịch của can âm (Ất từ Ngọ đi ngược): Trường Sinh Ngọ, Đế Vượng Dần, Tử Hợi', () => {
    expect(truongSinhTai('Ất', 'Ngọ')).toBe('Trường Sinh');
    expect(truongSinhTai('Ất', 'Dần')).toBe('Đế Vượng');
    expect(truongSinhTai('Ất', 'Hợi')).toBe('Tử');
  });

  it('máp 12 giai đoạn không trùng lặp cho mọi can', () => {
    for (const can of ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý']) {
      const map = mapTruongSinh(can);
      const set = new Set(CHI.map((z) => map[z]));
      expect(set.size).toBe(12);
    }
  });
});

describe('Trường Sinh — đối chéo nhật can trên 12 chi với thư viện', () => {
  for (const fx of (vectors.fixtures as Fixture[]).slice(0, 5)) {
    it(`fixture ${fx.id}: nhật can 12 giai đoạn khớp EightChar.getDiShi`, () => {
      const c = chartOf(fx);
      const ec = eightCharOf(c);
      const map = mapTruongSinh(c.tuTru.nhat.can);
      for (let i = 0; i < 12; i++) {
        const library = BANG_HAN[ec.getDiShi(i)];
        expect(map[CHI[i]]).toBe(library);
      }
    });
  }
});
