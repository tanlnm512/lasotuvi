import { describe, it, expect } from 'vitest';
import { CUONG_NHUOC_RULES, DUNG_THAN_RULES } from '../src/engine/rules';
import { chartOf, vectors } from './helpers';
import type { Fixture } from './helpers';

describe('Thân Cường/Nhược — phương pháp heuristic có cấu hình đầy đủ', () => {
  it('tổng trọng số ba tiêu chuẩn bằng 1', () => {
    const w = CUONG_NHUOC_RULES.trongSo as Record<string, number>;
    expect(w.dacLenh + w.dacDia + w.dacThe).toBeCloseTo(1.0);
  });

  it('điểm trong khoảng [0,1] và verdict hợp lệ trên mọi fixture', () => {
    for (const fx of vectors.fixtures as Fixture[]) {
      const c = chartOf(fx);
      const cn = c.thanCuongNhuoc;
      expect(['cuong', 'nhuoc', 'can_bang']).toContain(cn.verdict);
      expect(cn.diem).toBeGreaterThanOrEqual(0);
      expect(cn.diem).toBeLessThanOrEqual(1);
      expect(['vượng', 'tương', 'hưu', 'tù', 'tử']).toContain(cn.chiTiet.dacLenh.trangThai);
    }
  });

  it('fixture-chinh (Canh sinh mùa Hạ, trạng thái tử) phải thân nhược', () => {
    const fx = (vectors.fixtures as Fixture[]).find((f) => f.id === 'fixture-chinh')!;
    const c = chartOf(fx);
    // Nhật can Canh (Kim) mùa Hạ: Kim tử → đắc lệnh 0; đắc thế có Canh/Tân trợ nhưng không đủ
    expect(c.vuongTuong.trangThai).toBe('tử');
    expect(c.thanCuongNhuoc.verdict).toBe('nhuoc');
    expect(c.dungThan.verdict).toBe('nhuoc');
    // dụng thần nhược phải thuộc nhóm sinh phù/tỷ kiếp (Kim hoặc Thủy sinh Kim)
    expect(['Kim', 'Thủy']).toContain(c.dungThan.dungThan);
  });

  it('quy tắc dụng thần khai báo METHOD-HEURISTIC để không bị hiểu nhầm là bảng kinh điển', () => {
    expect(CUONG_NHUOC_RULES.methodFlag).toBe('METHOD-HEURISTIC');
    expect(DUNG_THAN_RULES.methodFlag).toBe('METHOD-HEURISTIC');
  });
});
