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

  it('fixture-chinh (Canh sinh mùa Hạ, trạng thái tử): 4/4 chi có Thổ ấn + tỷ can → CÂN BẰNG, dụng thần bổ Mộc', () => {
    // Đợt 13 sửa lỗi than-cuong-nhuoc đắc địa (đếm nhầm Thủy tiết tả làm trợ) + dung-than nhược
    // (dùng tiết tả thay Ấn): Canh Kim tử (đắc lệnh 0) NHƯNG Ngọ/Tỵ/Mùi tàng Kỷ + Thìn tàng Mậu
    // = Thổ ấn sinh Kim ở cả 4 chi (đắc địa 0.8) + Canh/Tân tỷ can (0.67) → điểm 0.44 = cân bằng.
    const fx = (vectors.fixtures as Fixture[]).find((f) => f.id === 'fixture-chinh')!;
    const c = chartOf(fx);
    expect(c.vuongTuong.trangThai).toBe('tử');
    expect(c.thanCuongNhuoc.verdict).toBe('can_bang');
    expect(c.dungThan.verdict).toBe('can_bang');
    // dụng thần cân bằng = bổ hành khiếm (mật độ thấp nhất) — Mộc
    expect(c.dungThan.dungThan).toBe('Mộc');
  });

  it('quy tắc dụng thần khai báo METHOD-HEURISTIC để không bị hiểu nhầm là bảng kinh điển', () => {
    expect(CUONG_NHUOC_RULES.methodFlag).toBe('METHOD-HEURISTIC');
    expect(DUNG_THAN_RULES.methodFlag).toBe('METHOD-HEURISTIC');
  });
});
