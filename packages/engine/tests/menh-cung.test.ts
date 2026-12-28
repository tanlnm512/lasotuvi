import { describe, it, expect } from 'vitest';
import { Lunar, Solar } from 'lunar-typescript';
import MENH_CUNG from '../data/rules/menh-cung.json';
import { anMenhCung } from '../src/engine/menh-cung';
import { CHI } from '../src/engine/rules';

const HAN_CHI = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥'];
const HAN_CAN = ['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸'];
const CAN_VIET = ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý'];

describe('Mệnh cung (命宫) — 《三命通會》卷二 論坐命宮', () => {
  it('dữ liệu có nguyên văn cổ thư + revid', () => {
    expect(MENH_CUNG.source).toContain('三命通會');
    expect(MENH_CUNG.source).toContain('revid 2292392');
    expect(MENH_CUNG.vanBan).toContain('从子上起正月');
    expect(MENH_CUNG.vanBan).toContain('顺行十二位，逢卯即安命宫');
  });

  it('ví dụ trong cổ thư: năm Giáp Tý, tháng 3 (月建 Thìn), giờ Tuất → Mệnh cung Đinh Mão', () => {
    // "假令甲子年三月生人得戌时…即命坐卯宫是也…乃丁卯宫也"
    expect(anMenhCung('Thìn', 'Tuất', 'Giáp')).toMatchObject({ chi: 'Mão', can: 'Đinh' });
  });

  it('thư viện cũng trả Đinh Mão cho cùng mốc (Giáp Tý năm, tháng 3, giờ Tuất)', () => {
    const ec = Lunar.fromYmdHms(4, 3, 15, 19, 30, 0).getEightChar(); // 15/3 âm lịch năm Giáp Tý, giờ Tuất
    expect(ec.getYear()).toBe('甲子');
    expect(ec.getMonthZhi()).toBe('辰');
    expect(ec.getTimeZhi()).toBe('戌');
    expect(ec.getMingGong()).toBe('丁卯');
  });

  it('KIỂM-CHÉO-ĐỘC-LẬP: công thức tự triển khai khớp lunar-typescript.getMingGong trên mốc sinh tất định', () => {
    let seed = 20261227;
    const rnd = () => {
      seed = (seed * 1103515245 + 12345) & 0x7fffffff;
      return seed / 0x7fffffff;
    };
    let soSanh = 0;
    for (let i = 0; i < 600; i++) {
      const y = 1920 + Math.floor(rnd() * 160);
      const mo = 1 + Math.floor(rnd() * 12);
      const d = 1 + Math.floor(rnd() * 28);
      const h = Math.floor(rnd() * 24);
      const ec = Solar.fromYmdHms(y, mo, d, h, 0, 0).getLunar().getEightChar();
      const nguyetChi = CHI[HAN_CHI.indexOf(ec.getMonthZhi())];
      const gioChi = CHI[Math.floor((h + 1) / 2) % 12];
      const namCan = CAN_VIET[HAN_CAN.indexOf(ec.getYearGan())];
      const mine = anMenhCung(nguyetChi, gioChi, namCan);
      const lib = ec.getMingGong(); // "丁卯"
      const mui = `${y}-${mo}-${d} ${h}h`;
      expect(mine.chi, mui).toBe(CHI[HAN_CHI.indexOf(lib.slice(1))]);
      expect(CAN_VIET[HAN_CAN.indexOf(lib[0])], mui).toBe(mine.can);
      soSanh++;
    }
    expect(soSanh).toBe(600);
  });

  it('hai trường hợp suy tay được: tháng Dần giờ Tý → Mão; tháng Dần giờ Ngọ → Dậu', () => {
    // 正月 đặt ở Tý; giờ Tý đặt lên Tý, đếm thuận 3 bước tới Mão → Mệnh ở Mão
    expect(anMenhCung('Dần', 'Tý', 'Giáp').chi).toBe('Mão');
    // giờ Ngọ (chỉ số 6) đặt lên Tý: đếm thuận 3 − 6 ≡ 9 bước mới tới Mão → Tý + 9 = Dậu
    expect(anMenhCung('Dần', 'Ngọ', 'Giáp').chi).toBe('Dậu');
  });
});
