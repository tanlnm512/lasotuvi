import { describe, it, expect } from 'vitest';
import THAI_TUC from '../data/rules/thai-tuc.json';
import { anMenhCung, anThanCung, anThaiTuc, buildChart } from '../src/engine';
import { CAN, CHI } from '../src/engine/rules';
import { canThang, chiIndex } from '../src/engine/can-chi';
import type { Pillar } from '../src/engine/types';

const tru = (can: string, chi: string): Pillar =>
  ({ tenTru: 'nhật', can, chi, tangCan: [], naAm: '', naAmNguHanh: '', thapThan: '', thapThanTangCan: [], truongSinh: '' }) as Pillar;
const rong = (): Pillar => tru('Giáp', 'Tý');
const HOP_CAN = THAI_TUC.hop.can as Record<string, string>;
const HOP_CHI = THAI_TUC.hop.chi as Record<string, string>;

describe('Thai tức / Thai khí / Thân cung — nguồn ghép bởi scripts/bo-sung-thai-tuc.py từ docs/tham-khao/tu-binh-nguon-dot3.json', () => {
  it('dữ liệu: bảng hợp cắt từ 《神峰通考》 có đủ 10 can + 12 chi; mỗi phép có trích nguyên văn kèm revid/dòng', () => {
    expect(Object.keys(HOP_CAN)).toHaveLength(10);
    expect(Object.keys(HOP_CHI)).toHaveLength(12);
    for (const p of [THAI_TUC.thaiTuc, THAI_TUC.thaiKhi]) {
      expect(p.khoQuyet.join(' '), p.ten).toContain('zh.wikisource.org/wiki/五行精紀');
      expect(p.khoQuyet.join(' '), p.ten).toContain('revid 10494296');
      expect(p.viDu.length, p.ten).toBeGreaterThanOrEqual(3);
      for (const v of p.viDu) expect(v.trich, p.ten).toContain('bản thảo: docs/tham-khao/raw/');
    }
    expect(THAI_TUC.thanCung.khoQuyet.join(' ')).toContain('sohu.com');
    expect(THAI_TUC.thanCung.mucKiemChung).toContain('cổ thư tứ trụ KHÔNG có');
    expect(THAI_TUC.thanCung.coThuKhacHe.join(' ')).toContain('太陰坐宮處，即身宮也');
  });

  it('mọi ví dụ trong nguồn đều được engine tái tạo: 4 ví dụ Thai tức (hợp của TRỤ NGÀY) + 3 ví dụ Thai khí (hợp của TRỤ GIỜ)', () => {
    for (const v of THAI_TUC.thaiTuc.viDu) {
      const [can, chi] = v.truNgay.split(' ');
      expect(`${anThaiTuc({ nien: rong(), nguyet: rong(), nhat: tru(can, chi), thoi: rong() }).thaiTuc.can} ${anThaiTuc({ nien: rong(), nguyet: rong(), nhat: tru(can, chi), thoi: rong() }).thaiTuc.chi}`).toBe(v.thaiTuc);
    }
    for (const v of THAI_TUC.thaiKhi.viDu) {
      const [can, chi] = v.truGio.split(' ');
      const k = anThaiTuc({ nien: rong(), nguyet: rong(), nhat: rong(), thoi: tru(can, chi) }).thaiKhi;
      expect(`${k.can} ${k.chi}`).toBe(v.thaiKhi);
    }
  });

  it('《五行精紀》: 「丁亥日、己酉时…入胎日壬寅，受气甲辰」 — ngày Đinh Hợi giờ Kỷ Dậu → Thai tức Nhâm Dần, Thai khí Giáp Thìn', () => {
    const k = anThaiTuc({ nien: rong(), nguyet: rong(), nhat: tru('Đinh', 'Hợi'), thoi: tru('Kỷ', 'Dậu') });
    expect(k.thaiTuc).toMatchObject({ can: 'Nhâm', chi: 'Dần', muc: 'thaiTuc' });
    expect(k.thaiKhi).toMatchObject({ can: 'Giáp', chi: 'Thìn', muc: 'thaiKhi' });
    // 「纳音水为胎气」 — nạp âm của cặp hợp theo giờ (己亥时 → 甲寅) là Thủy
    expect(anThaiTuc({ nien: rong(), nguyet: rong(), nhat: rong(), thoi: tru('Kỷ', 'Hợi') }).thaiKhi).toMatchObject({ can: 'Giáp', chi: 'Dần', nguHanh: 'Thủy' });
    // hợp là phép đối xứng: hợp(hợp(x)) = x trên 60 cặp can chi
    for (let i = 0; i < 60; i++) {
      const can = CAN[i % 10];
      const chi = CHI[i % 12];
      const kq = anThaiTuc({ nien: rong(), nguyet: rong(), nhat: tru(can, chi), thoi: rong() }).thaiTuc;
      expect([HOP_CAN[kq.can], HOP_CHI[kq.chi]]).toEqual([can, chi]);
      // cặp hợp luôn là cặp can chi hợp lệ (cùng âm dương) → có nạp âm
      expect(kq.naAm.length).toBeGreaterThan(0);
    }
  });

  it('lá số thật 1/6/1987 10:30: Thai tức = hợp của trụ ngày, Thai khí = hợp của trụ giờ; cờ coTrongTuTru theo tứ trụ', () => {
    const c = buildChart({ calendar: 'duong', date: { year: 1987, month: 6, day: 1 }, hour: 10, minute: 30, gender: 'nam', tz: 7 });
    expect(`${c.tuTru.nhat.can} ${c.tuTru.nhat.chi}`).toBe('Tân Tỵ');
    expect(`${c.tuTru.thoi.can} ${c.tuTru.thoi.chi}`).toBe('Quý Tỵ');
    // hợp của Tân = Bính, hợp của Tỵ = Thân → Thai tức Bính Thân; hợp của Quý = Mậu → Thai khí Mậu Thân
    expect(c.thaiTuc).toMatchObject({ can: 'Bính', chi: 'Thân', muc: 'thaiTuc' });
    expect(c.thaiTuc.naAm.length).toBeGreaterThan(0);
    // Mậu Thân — nạp âm của cặp hợp theo giờ (大驿土)
    expect(c.thaiKhi).toMatchObject({ can: 'Mậu', chi: 'Thân', muc: 'thaiKhi', nguHanh: 'Thổ' });
    const chi4 = Object.values(c.tuTru).map((p) => p.chi);
    expect(c.thaiTuc.coTrongTuTru.chi).toBe(chi4.includes('Thân'));
    expect(c.thaiTuc.mucKiemChung).toContain('9/9');
    expect(c.thaiKhi.mucKiemChung).toContain('3/3');
  });

  it('Thân cung: ví dụ sohu.com 「甲辰月（三月）丑时…丙午」 → Bính Ngọ; đối xứng với Mệnh cung (tháng nghịch/giờ thuận tới Mão)', () => {
    expect(anThanCung('Giáp', 'Thìn', 'Sửu')).toMatchObject({ chi: 'Ngọ', can: 'Bính' });
    // giờ Dậu: thân cung = cung của tháng (đếm 0 bước)
    expect(anThanCung('Giáp', 'Thìn', 'Dậu').chi).toBe('Dần'); // tháng 3 đặt ở Dần
    // cùng tháng, giờ Tý: Dần + (Tý − Dậu) = Tỵ → sau chi tháng Thìn 1 cung → can tháng + 1 = Ất
    expect(anThanCung('Giáp', 'Thìn', 'Tý')).toMatchObject({ chi: 'Tỵ', can: 'Ất' });
    const c = buildChart({ calendar: 'duong', date: { year: 1990, month: 12, day: 5 }, hour: 10, minute: 30, gender: 'nam', tz: 7 });
    expect(`${c.tuTru.nguyet.can} ${c.tuTru.nguyet.chi}`).toBe('Đinh Hợi');
    expect(c.thanCung).toMatchObject(anThanCung(c.tuTru.nguyet.can, c.tuTru.nguyet.chi, c.tuTru.thoi.chi));
    expect(c.thanCung.mucKiemChung).toContain('NGUỒN WEB HIỆN ĐẠI (4 trang Trung');
    expect(c.thanCung.ghiChu).toContain('METHOD-HEURISTIC');
    // Thân cung và Mệnh cung luôn đối xứng nhau qua cung tháng (thân = tháng + giờ − Dậu; mệnh = −tháng + Mão − giờ)
    for (const mc of CHI) for (const gc of CHI) {
      const than = anThanCung('Giáp', mc, gc).chi;
      expect((chiIndex(than) - (chiIndex(mc) - 2) - chiIndex(gc) + 9) % 12).toBe(0);
    }
  });

  it('đợt 4: 3 thí dụ Thân cung của 3 nguồn (sohu, 163, 新浪) khớp công thức — can cộng/trừ ĐÚNG khoảng cách tháng, không gập về bên ngắn', () => {
    expect(anThanCung('Giáp', 'Thìn', 'Sửu')).toMatchObject({ chi: 'Ngọ', can: 'Bính' }); // sohu: 甲辰月丑时 → 丙午 (+2)
    expect(anThanCung('Giáp', 'Tý', 'Thân')).toMatchObject({ chi: 'Dậu', can: 'Tân' }); // 163: 戊戌岁甲子月申时 → 辛酉 (cung ĐỨNG TRƯỚC tháng sinh: −3)
    expect(anThanCung('Quý', 'Mão', 'Ngọ')).toMatchObject({ chi: 'Tuất', can: 'Canh' }); // 新浪: 壬子 癸卯 壬寅 丙午 → 庚戌 (tháng 2 → cung 9: +7, cũ ra Mậu)
    expect(anMenhCung('Mão', 'Ngọ', 'Nhâm')).toMatchObject({ chi: 'Thân', can: 'Mậu' }); // cùng lá 新浪: 命宫 戊申
    // can của Thân cung = can tháng Ngũ Hổ Độn của cung đó (kiểm trên 60 tháng can-chi × 12 giờ)
    for (const yc of CAN) for (let m = 0; m < 12; m++) {
      const mc = CHI[(m + 2) % 12];
      for (const gc of CHI) {
        const t = anThanCung(canThang(yc, mc), mc, gc);
        expect(t.can, `${yc} ${mc} ${gc}`).toBe(canThang(yc, t.chi));
      }
    }
    expect(THAI_TUC.thanCung.viDu).toHaveLength(3);
    expect(THAI_TUC.thanCung.viDu.map((v) => v.thanCung)).toEqual(['Bính Ngọ', 'Tân Dậu', 'Canh Tuất']);
    for (const v of THAI_TUC.thanCung.viDu) expect(v.trich).toContain('Trích: 「');
  });

  it('đợt 4: Thai tức có thêm nguồn Việt (Lịch ngày TỐT, Phong Thủy Tường Minh) + 3 nguồn Trung; 9 ví dụ khớp công thức', () => {
    expect(THAI_TUC.thaiTuc.viDu).toHaveLength(9);
    expect(THAI_TUC.thaiTuc.mucKiemChung).toContain('9/9');
    expect(THAI_TUC.thaiTuc.mucKiemChung).toContain('57/60');
    expect(THAI_TUC.thaiTuc.khoQuyet.join(' ')).toContain('phongthuytuongminh.com');
    expect(THAI_TUC.thaiTuc.viDu.map((v) => v.trich).join(' ')).toContain('lichngaytot.com');
    expect(THAI_TUC.thaiTuc.viDu.map((v) => v.trich).join(' ')).toContain('huidinglaoshi.com');
    // 3 ví dụ 惠定观象: 甲子→己丑, 丙寅→辛亥, 戊辰→癸酉
    expect(THAI_TUC.thaiTuc.viDu.slice(-3).map((v) => `${v.truNgay}→${v.thaiTuc}`)).toEqual(['Giáp Tý→Kỷ Sửu', 'Bính Dần→Tân Hợi', 'Mậu Thìn→Quý Dậu']);
    expect(buildChart({ calendar: 'duong', date: { year: 1990, month: 12, day: 5 }, hour: 10, minute: 30, gender: 'nam', tz: 7 }).thaiTuc.mucKiemChung).toContain('9/9');
  });
});
