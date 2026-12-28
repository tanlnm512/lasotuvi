import { describe, it, expect } from 'vitest';
import { buildLaSoTuVi, luuNienTuVi, luuNhatLuuThoi, thangLuuCuaNgay, viTriLuuDaiHan, LUU_DAI_HAN, LUU_NHAT_LUU_THOI, CACH_XU_LY_THANG_NHUAN } from '../src/engine';
import { CHI } from '../src/engine/rules';
import { chiIndex } from '../src/engine/can-chi';

/** Thứ tự 12 cung trên địa bàn cố định (Mệnh → Huynh Đệ → Phu Thê … đi ngược chiều chi): khoảng cách theo chiều TÍN CHI từ Huynh Đệ */
const LECH_HUYNH_DE: Record<string, number> = { 'Huynh Đệ': 0, Mệnh: 1, 'Phụ Mẫu': 2, Phúc: 3, Điền: 4, Quan: 5, Nô: 6, 'Thiên Di': 7, 'Tật Ách': 8, 'Tài Bạch': 9 };
const mod = (n: number, m: number): number => ((n % m) + m) % m;

describe('Tử Vi đợt 3 — lưu đại hạn (流年大限, truyền thống Việt) + lưu nhật / lưu thời + tháng nhuận', () => {
  it('dữ liệu: 7 khối nguyên văn kèm dẫn nguồn, 7 thí dụ (6 khớp + 1 nguồn mâu thuẫn), 2 ảnh sách gốc ghi là "đọc bằng mắt"', async () => {
    expect(LUU_DAI_HAN.khoQuyet.length).toBeGreaterThanOrEqual(5);
    for (const k of LUU_DAI_HAN.khoQuyet) expect(k.length).toBeGreaterThan(40);
    expect(LUU_DAI_HAN.nguon.length).toBeGreaterThanOrEqual(10);
    expect(LUU_DAI_HAN.trangThai).toContain('thí dụ kiểm được');
    expect(LUU_DAI_HAN.cachTinh).toContain('xung chiếu');
    const file = (await import('../data/tu-vi/dai-han-luu-nien.json')).default as { luuDaiHan: { thiDu: Array<{ id: string; trangThai: string; khop: string }>; anh: Array<{ nguonTrich: string }> } };
    expect(file.luuDaiHan.thiDu.map((t) => t.id)).toEqual(['E1', 'E2', 'E3', 'E4', 'E5', 'E6', 'E7']);
    expect(file.luuDaiHan.thiDu.filter((t) => t.trangThai === 'khớp').map((t) => t.khop)).toEqual(['10/10', '10/10', '9/9', '6/6', '10/10', '10/10']);
    expect(file.luuDaiHan.thiDu.find((t) => t.id === 'E7')).toMatchObject({ trangThai: 'nguồn mâu thuẫn (ví dụ lệch quy tắc)', khop: '3/5' });
    expect(file.luuDaiHan.anh.length).toBe(2);
    for (const a of file.luuDaiHan.anh) expect(a.nguonTrich).toContain('ảnh — đọc bằng mắt');
  });

  it('mọi giá trị thí dụ trong nguồn đều được công thức tái tạo: dương nam Mộc tam cục 23–32 tại Thìn → 27 tuổi ở Hợi; âm nam Kim tứ cục 34–43 tại Dậu → 38 tuổi ở Dần', () => {
    // E1 (sách Tân Biên / Chương 7): dương nam, gốc Thìn
    const e1 = ['Thìn', 'Tuất', 'Dậu', 'Tuất', 'Hợi', 'Tý', 'Sửu', 'Dần', 'Mão', 'Thìn'];
    expect(e1.map((_, k) => viTriLuuDaiHan('Thìn', k + 1, true))).toEqual(e1);
    expect(viTriLuuDaiHan('Thìn', 27 - 23 + 1, true)).toBe('Hợi');
    // E2: âm nam, gốc Dậu
    const e2 = ['Dậu', 'Mão', 'Thìn', 'Mão', 'Dần', 'Sửu', 'Tý', 'Hợi', 'Tuất', 'Dậu'];
    expect(e2.map((_, k) => viTriLuuDaiHan('Dậu', k + 1, false))).toEqual(e2);
    expect(viTriLuuDaiHan('Dậu', 38 - 34 + 1, false)).toBe('Dần');
    // E5 / E6 (Anh Việt): Kỷ Mùi thuỷ nhị cục 52–61 tại Thân (âm nam); Canh Dần dương nam 22–31 tại Tuất
    expect([52, 53, 54, 55, 56, 57].map((t) => viTriLuuDaiHan('Thân', t - 52 + 1, false))).toEqual(['Thân', 'Dần', 'Mão', 'Dần', 'Sửu', 'Tý']);
    expect([22, 23, 24, 25, 26, 27].map((t) => viTriLuuDaiHan('Tuất', t - 22 + 1, true))).toEqual(['Tuất', 'Thìn', 'Mão', 'Thìn', 'Tỵ', 'Ngọ']);
    // E3 / E4 (lyso t38768): đại hạn 13–22 tại Huynh Đệ — giá trị là TÊN CUNG, đổi ra chi tương đối theo thứ tự cố định của 12 cung
    const e3: Array<[number, string]> = [[14, 'Nô'], [15, 'Thiên Di'], [16, 'Nô'], [17, 'Quan'], [18, 'Điền'], [19, 'Phúc'], [20, 'Phụ Mẫu'], [21, 'Mệnh'], [22, 'Huynh Đệ']];
    for (const [t, ten] of e3) expect(CHI[mod(chiIndex(viTriLuuDaiHan('Tý', t - 13 + 1, false)), 12)]).toBe(CHI[mod(LECH_HUYNH_DE[ten]!, 12)]);
    const e4: Array<[number, string]> = [[14, 'Nô'], [15, 'Quan'], [16, 'Nô'], [17, 'Thiên Di'], [18, 'Tật Ách'], [19, 'Tài Bạch']];
    for (const [t, ten] of e4) expect(viTriLuuDaiHan('Tý', t - 13 + 1, true)).toBe(CHI[LECH_HUYNH_DE[ten]!]);
    // E7 (sonchu Chương 17, Ất Hợi — nguồn MÂU THUẪN): 23 Thân, 24 Dần, 25 Sửu, 26 Dần, 27 Mão → theo âm nam chỉ khớp 3/5; theo chiều dương nam khớp 5/5
    const e7: Array<[number, string]> = [[23, 'Thân'], [24, 'Dần'], [25, 'Sửu'], [26, 'Dần'], [27, 'Mão']];
    expect(e7.filter(([t, c]) => viTriLuuDaiHan('Thân', t - 23 + 1, false) === c).length).toBe(3);
    expect(e7.every(([t, c]) => viTriLuuDaiHan('Thân', t - 23 + 1, true) === c)).toBe(true);
  });

  it('tính chất: năm 1 và năm 10 = cung gốc; năm 2 và 4 = cung xung chiếu; năm 3 và 5–9 của hai nhóm đối xứng nhau qua cung xung chiếu', () => {
    for (const g of CHI) {
      const x = CHI[mod(chiIndex(g) + 6, 12)];
      expect(viTriLuuDaiHan(g, 1, true)).toBe(g);
      expect(viTriLuuDaiHan(g, 10, true)).toBe(g);
      expect(viTriLuuDaiHan(g, 2, false)).toBe(x);
      expect(viTriLuuDaiHan(g, 4, false)).toBe(x);
      for (const k of [3, 5, 6, 7, 8, 9]) {
        const d = mod(chiIndex(viTriLuuDaiHan(g, k, true)) - chiIndex(x), 12);
        const a = mod(chiIndex(viTriLuuDaiHan(g, k, false)) - chiIndex(x), 12);
        expect(mod(d + a, 12), `${g} năm ${k}`).toBe(0);
      }
    }
    expect(() => viTriLuuDaiHan('Tý', 0, true)).toThrow();
    expect(() => viTriLuuDaiHan('Tý', 11, true)).toThrow();
  });

  it('lá số thật 1/6/1987 10:30 nam (âm nam): năm 2026 = 40 tuổi mụ, năm thứ 8 của đại hạn [Điền Trạch] Tuất (33–42) → lưu đại hạn ở Tý [Huynh Đệ]; năm trước khởi hạn → null', () => {
    const lsv = buildLaSoTuVi({ calendar: 'duong', date: { year: 1987, month: 6, day: 1 }, hour: 10, minute: 30, gender: 'nam', tz: 7 });
    expect(lsv.amDuong).toBe('âm nam');
    const ln = luuNienTuVi(lsv, 2026);
    expect(ln.tuoiMu).toBe(40);
    expect(ln.luuDaiHan).toMatchObject({ namThu: 8, chi: 'Tý', goc: { chi: 'Tuất', tenCung: 'Điền Trạch', tuoiBatDau: 33, tuoiKetThuc: 42 } });
    expect(ln.luuDaiHan!.tenCung).toBe('Huynh Đệ');
    expect(ln.luuDaiHan!.cachTinh).toContain('Truyền thống Việt');
    expect(viTriLuuDaiHan('Tuất', 8, false)).toBe('Tý');
    // 2027 = năm thứ 9: âm nam đi NGHỊCH từ cung xung chiếu → Hợi; 2029 = năm thứ 11 của hạn này không tồn tại → sang hạn sau (năm thứ 1)
    expect(luuNienTuVi(lsv, 2027).luuDaiHan).toMatchObject({ namThu: 9, chi: 'Hợi' });
    expect(luuNienTuVi(lsv, 2029).luuDaiHan).toMatchObject({ namThu: 1, goc: { tuoiBatDau: 43 } });
    const tuoiKhoi = lsv.daiHan[0]!.tuoiBatDau;
    expect(luuNienTuVi(lsv, 1987 + tuoiKhoi - 2).luuDaiHan).toBeNull();
    expect(luuNienTuVi(lsv, 1987 + tuoiKhoi - 1).luuDaiHan).toMatchObject({ namThu: 1, chi: lsv.daiHan[0]!.chiCung, goc: { tuoiBatDau: tuoiKhoi } });
  });

  it('lưu nhật / lưu thời: cung lưu tháng kể mùng 1 thuận mỗi cung 1 ngày; cung lưu ngày kể giờ Tý thuận mỗi cung 1 giờ', () => {
    expect(LUU_NHAT_LUU_THOI.luuNhat.cachTinh).toContain('mùng 1');
    // 3 cách xử lý tháng nhuận (cách thứ ba do bo-sung-thang-nhuan-dot3.py nối vào — được giữ lại khi chạy lại bo-sung-tu-vi-dot3.py)
    expect(CACH_XU_LY_THANG_NHUAN.map((c) => c.cheDoEngine)).toEqual(['nửa tháng (thangNhuan.cheDo "nửa tháng": sinh sau ngày 15 → tháng sinh +1)', 'theo số tháng (mặc định)', 'thang-sau']);
    // ví dụ CLI: 1/6/1987 10:30 nam, năm 2026: lưu tháng 8 tại Dần → mùng 1 Dần, mùng 15 = Dần + 14 = Thìn; 14h = giờ Mùi → Thìn + 7 = Hợi
    expect(luuNhatLuuThoi('Dần', 1, 0)).toMatchObject({ luuNhat: 'Dần', luuThoi: 'Dần' });
    expect(luuNhatLuuThoi('Dần', 15, 7)).toMatchObject({ luuNhat: 'Thìn', luuThoi: 'Hợi' });
    expect(luuNhatLuuThoi('Dần', 13, 0).luuNhat).toBe('Dần'); // qua 12 ngày lặp lại
    expect(luuNhatLuuThoi('Dần', 30, 11).luuThoi).toBe('Ngọ'); // Dần + 29 + 11 = 40 cung → Ngọ
    expect(() => luuNhatLuuThoi('Dần', 0, 0)).toThrow();
    expect(() => luuNhatLuuThoi('Dần', 1, 12)).toThrow();
    const lsv = buildLaSoTuVi({ calendar: 'duong', date: { year: 1987, month: 6, day: 1 }, hour: 10, minute: 30, gender: 'nam', tz: 7 });
    const ln = luuNienTuVi(lsv, 2026);
    expect(ln.luuThang[7]).toMatchObject({ thang: 8, chi: 'Dần' });
    expect(luuNhatLuuThoi(ln.luuThang[7]!.chi, 15, 7).luuNhat).toBe('Thìn');
  });
});

describe('Lưu ngày rơi vào THÁNG NHUẬN của năm xem — chia đôi theo 《紫微斗数精成》 (27/12/2026)', () => {
  it('mùng 1–15 về tháng đó, từ 16 về tháng sau; năm không có tháng nhuận đó → báo lỗi; nguồn là câu ② đã cắt nguyên văn trong data', async () => {
    expect(thangLuuCuaNgay(2023, 2, 4)).toBe(2); // không đánh dấu nhuận → giữ nguyên tháng
    expect(thangLuuCuaNgay(2023, 2, 4, true)).toBe(2);
    expect(thangLuuCuaNgay(2023, 2, 15, true)).toBe(2);
    expect(thangLuuCuaNgay(2023, 2, 16, true)).toBe(3);
    expect(thangLuuCuaNgay(2025, 6, 20, true)).toBe(7); // 2025 nhuận 6
    expect(thangLuuCuaNgay(2025, 6, 15, true)).toBe(6);
    expect(() => thangLuuCuaNgay(2024, 5, 20, true)).toThrow('không có tháng nhuận 5'); // 2024 không có tháng nhuận
    expect(() => thangLuuCuaNgay(2023, 3, 5, true)).toThrow('tháng nhuận năm đó là 2');
    expect(() => thangLuuCuaNgay(2023, 2, 31)).toThrow();
    const dq = (await import('../data/tu-vi/dau-quan-luu-thang.json')).default as { thangNhuan: { cacCach: Array<{ trich: string; cheDoEngine: string }> } };
    const t = dq.thangNhuan.cacCach[0]!.trich;
    expect(t).toContain('②在推算斗君流月时，逢闰月则将闰月一分为二，上半月自初一子时起至十五日亥时止，归上月来推查吉凶；自十六日子时起，至三十日亥时止，则归下个月来推查吉凶。');
  });

  it('ví dụ trọn vẹn: lá 1/6/1987 10:30 nam, năm 2023 (nhuận 2): lưu tháng 2 tại Dần → ngày 20 tháng nhuận 2 tính như tháng 3 (Mão) → lưu ngày Mão + 19 = Dần', () => {
    const lsv = buildLaSoTuVi({ calendar: 'duong', date: { year: 1987, month: 6, day: 1 }, hour: 10, minute: 30, gender: 'nam', tz: 7 });
    const ln = luuNienTuVi(lsv, 2023);
    const thang = ln.luuThang[thangLuuCuaNgay(2023, 2, 20, true) - 1]!;
    expect(thang).toMatchObject({ thang: 3 });
    expect(luuNhatLuuThoi(thang.chi, 20, 0).luuNhat).toBe(CHI[mod(chiIndex(thang.chi) + 19, 12)]);
  });
});
