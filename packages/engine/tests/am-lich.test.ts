import { describe, it, expect } from 'vitest';
import { Solar, Lunar } from 'lunar-typescript';
import { buildChart } from '../src/engine';
import { duongSangAm } from '../scripts/am-lich-vn';
import type { AmLich } from '../scripts/am-lich-vn';

function thuVienSangAm(y: number, m: number, d: number): AmLich {
  const lunar = Solar.fromYmd(y, m, d).getLunar();
  const amThang = lunar.getMonth();
  return { day: lunar.getDay(), month: Math.abs(amThang), year: lunar.getYear(), leap: amThang < 0 };
}

describe('Đổi dương ↔ âm lịch', () => {
  it('05/12/1990 → 19/10/1990 Canh Ngọ (khớp báo công bố + thuật toán Hồ Ngọc Đức)', () => {
    const chart = buildChart({
      calendar: 'duong',
      date: { year: 1990, month: 12, day: 5 },
      hour: 10,
      minute: 30,
      gender: 'nam',
      tz: 7,
    });
    expect(chart.input.ngayAm).toBe('19/10/1990');
    const hnd = duongSangAm(5, 12, 1990);
    expect(hnd).toEqual({ day: 19, month: 10, year: 1990, leap: false });
  });

  it('mốc neo công bố: Tết Canh Ngọ 27/01/1990 = mùng 1 tháng 1', () => {
    expect(duongSangAm(27, 1, 1990)).toEqual({ day: 1, month: 1, year: 1990, leap: false });
    expect(thuVienSangAm(1990, 1, 27)).toEqual({ day: 1, month: 1, year: 1990, leap: false });
  });

  it('tháng nhuận 1990: 30/06/1990 → 8/5 nhuận (VN lẫn CN đều nhuận 5)', () => {
    const hnd = duongSangAm(30, 6, 1990);
    const cn = thuVienSangAm(1990, 6, 30);
    expect(hnd).toEqual({ day: 8, month: 5, year: 1990, leap: true });
    expect(cn).toEqual({ day: 8, month: 5, year: 1990, leap: true });
  });

  it('khứ hồi: nhập âm 19/10/1990 ra đúng dương 05/12/1990', () => {
    const chart = buildChart({
      calendar: 'am',
      date: { year: 1990, month: 10, day: 19 },
      hour: 10,
      minute: 30,
      gender: 'nam',
      tz: 7,
    });
    expect(chart.input.ngayDuong.slice(0, 10)).toBe('1990-12-05');
    expect(chart.input.ngayAm).toBe('19/10/1990');
  });

  it('CẢ NĂM 1990: engine (âm lịch CN +8) khớp âm lịch VN (Hồ Ngọc Đức +7) từng ngày', () => {
    // 1990 là năm hai lịch trùng hoàn toàn — test này khoá hành vi đó làm regression net.
    // Nếu sau này nâng/hạ phụ thuộc mà hai lịch lệch nhau trong 1990, test sẽ bám lỗi.
    for (let d = 1; d <= 31; d++) {
      for (let m = 1; m <= 12; m++) {
        const soNgay = new Date(Date.UTC(1990, m, 0)).getUTCDate();
        if (d > soNgay) continue;
        const vn = duongSangAm(d, m, 1990);
        const engineLib = thuVienSangAm(1990, m, d);
        expect(engineLib).toEqual(vn);
      }
    }
  });

  it('năm hai lịch lệch nhau (1985: Tết VN 21/01 vs Tết CN 20/02) phải được phát hiện', () => {
    // 1985 là năm kinh điển VN/CN lệch cả tháng trong 109 ngày — chứng minh bộ đối chiếu
    // KHÔNG phải luôn "khớp vô não": có khác biệt thì bắt được (VD 01/01/1985:
    // VN = 11/12 còn CN = 11/11).
    const vn = duongSangAm(1, 1, 1985);
    const cn = thuVienSangAm(1985, 1, 1);
    expect(vn).toEqual({ day: 11, month: 12, year: 1984, leap: false });
    expect(cn).toEqual({ day: 11, month: 11, year: 1984, leap: false });

    // mốc Tết khớp sử: VN mùng 1 Tết Ất Sửu là 21/01/1985; CN là 20/02/1985
    expect(duongSangAm(21, 1, 1985)).toEqual({ day: 1, month: 1, year: 1985, leap: false });
    expect(thuVienSangAm(1985, 2, 20)).toEqual({ day: 1, month: 1, year: 1985, leap: false });
  });
});
