import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { Solar } from 'lunar-typescript';
import { hanKyTuToViet } from '../src/engine/rules';
import {
  buildChart,
  anThanSat,
  tamHoi,
  cauGiaoViTri,
  nguyenThanViTri,
  thapAchDaiBaiDanh,
  thaiTueLuuNien,
  type Chart,
} from '../src/engine';
import THAN_SAT from '../data/rules/than-sat.json';

const CHI = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi'];
const TRU = ['năm', 'tháng', 'ngày', 'giờ'];
const KHOA_TRU = ['nien', 'nguyet', 'nhat', 'thoi'] as const;

const chart = (y: number, m: number, d: number, h: number, gender: 'nam' | 'nu' = 'nam'): Chart =>
  buildChart({ calendar: 'duong', date: { year: y, month: m, day: d }, hour: h, minute: 30, gender, tz: 7 });

const chartGoc = chart(1990, 12, 5, 10);
const tim = (c: Chart, tenCon: string) => anThanSat(c).filter((t) => t.ten.includes(tenCon));

/** Quét từng ngày từ một mốc, trả về lá số ĐẦU TIÊN thỏa điều kiện */
function quetNgay(y: number, m: number, d: number, soNgay: number, dieuKien: (c: Chart) => boolean, gio = 12, gender: 'nam' | 'nu' = 'nam'): Chart {
  const t0 = Date.UTC(y, m - 1, d);
  for (let i = 0; i < soNgay; i++) {
    const t = new Date(t0 + i * 86_400_000);
    const c = chart(t.getUTCFullYear(), t.getUTCMonth() + 1, t.getUTCDate(), gio, gender);
    if (dieuKien(c)) return c;
  }
  throw new Error(`Không tìm thấy ngày thỏa điều kiện trong ${soNgay} ngày từ ${y}-${m}-${d}`);
}

describe('Thần sát — dữ liệu khai báo (data/rules/than-sat.json sinh bởi scripts/sinh-than-sat.py)', () => {
  const ds = Object.values(THAN_SAT.thanSat as Record<string, any>);

  it('88 thần sát + 12 Thái Tuế, mỗi sát có đủ tên Hán/loại/quy tắc/nguồn + 1 trong 6 mức kiểm chứng', () => {
    expect(ds).toHaveLength(88);
    const CAP = ['cổ thư + nguồn Việt (khớp)', 'cổ thư + nguồn Việt (có chỗ lệch)', 'chỉ cổ thư', 'chỉ nguồn Việt (≥2 nguồn)', 'chỉ nguồn Việt (1 nguồn)', 'nguồn hiện đại ≥2 (chưa có cổ thư)'];
    for (const s of ds) {
      expect(s.tenHan?.length, s.ten).toBeGreaterThan(0);
      expect(['cat', 'trung', 'hung']).toContain(s.loai);
      expect(typeof s.quyTac?.kieu, s.ten).toBe('string');
      expect(CAP, s.ten).toContain(s.nguon.capDo);
      const coThu = s.nguon.capDo.startsWith('cổ thư') || s.nguon.capDo === 'chỉ cổ thư';
      expect(Boolean(s.nguon.coThu), `${s.ten}: có cổ thư ⇔ capDo cổ thư`).toBe(coThu);
      if (coThu) {
        // có cổ thư → phải dẫn trang Wikisource, revid và một câu nguyên văn
        expect(s.nguon.coThu, s.ten).toContain('zh.wikisource');
        expect(s.nguon.coThu, s.ten).toContain('revid');
        expect(s.nguon.coThu, s.ten).toContain('Trích:');
      } else {
        // chỉ nguồn Việt → phải liệt kê nguồn Việt; mức "≥2 nguồn" phải có ≥2 nguồn
        expect(s.nguon.viet.length, s.ten).toBeGreaterThanOrEqual(s.nguon.capDo === 'chỉ nguồn Việt (≥2 nguồn)' ? 2 : 1);
      }
    }
    expect((THAN_SAT as { thaiTue: { thuTu: unknown[] } }).thaiTue.thuTu).toHaveLength(12);
  });

  it('phân mức kiểm chứng: 36 khớp / 18 có chỗ lệch / 31 chỉ cổ thư / 0 chỉ nguồn Việt / 3 hiện đại ≥2 (sau đợt 4 + 4b)', () => {
    const theoCap = (cap: string) => ds.filter((s) => s.nguon.capDo === cap).map((s) => s.ten);
    expect(theoCap('cổ thư + nguồn Việt (khớp)')).toHaveLength(36);
    for (const t of ['Quốc Ấn Quý Nhân', 'Lưu Hà', 'Phi Đao', 'Tân Đức Sát']) expect(theoCap('cổ thư + nguồn Việt (khớp)'), t).toContain(t);
    expect([...theoCap('cổ thư + nguồn Việt (có chỗ lệch)')].sort()).toEqual(['Dương Nhận', 'Thái Cực Quý Nhân', 'Thiên Ất Quý Nhân', 'Thiên Hỷ (Thiên Hỷ Thần)', 'Âm Dương Xô Lệch', 'Nguyệt Sát', 'Kích Phong Sát', 'Đại Hao', 'Tiểu Hao', 'Phù Trầm Sát (vị trí bước 1)', 'Kiếm Phong Sát (theo tuần của năm)', 'Quỷ Môn Quan', 'Thiên Quan (天官 quý nhân — theo can năm)', 'Văn Xương', 'Thiên Y', 'Phúc Tinh Quý Nhân', 'Tứ Phế', 'Tân Việt Sát (loại 1 — chi năm → chi giờ)'].sort());
    expect(theoCap('chỉ cổ thư')).toHaveLength(31);
    expect(theoCap('chỉ nguồn Việt (≥2 nguồn)')).toEqual([]);
    expect(theoCap('chỉ nguồn Việt (1 nguồn)')).toEqual([]);
    expect(theoCap('nguồn hiện đại ≥2 (chưa có cổ thư)').sort()).toEqual(['Học Sĩ (Học Đường theo can ngày)', 'Thập Linh Nhật', 'Thiên Quan Quý Nhân (天官貴人 — 《淵海子平》; KHÁC bảng 天官貴 《五行精紀》)'].sort());
    // sat "có chỗ lệch" phải ghi rõ chỗ lệch trong bienThe
    for (const s of ds.filter((x) => x.nguon.capDo === 'cổ thư + nguồn Việt (có chỗ lệch)')) expect(s.bienThe, s.ten).toBeTruthy();
  });

  it('đợt 4 + 4b: cổ thư dẫn cho các sát từng "chỉ nguồn Việt" đều là trích dẫn có revid + ghi rõ chỗ lệch', () => {
    const ct = (id: string) => THAN_SAT.thanSat[id as keyof typeof THAN_SAT.thanSat].nguon.coThu as string;
    expect(ct('vanXuong')).toContain('選擇紀要');
    expect(ct('vanXuong')).toContain('庚豬辛犬');
    expect(THAN_SAT.thanSat.vanXuong.nguon.capDo).toBe('cổ thư + nguồn Việt (có chỗ lệch)');
    expect(THAN_SAT.thanSat.vanXuong.bienThe).toContain('Tân → 戌');
    expect(ct('quocAn')).toContain('戌亥丑寅丑寅辰巳未申');
    expect(ct('thienY')).toContain('正月起戌順行十二辰');
    expect(THAN_SAT.thanSat.thienY.bienThe).toContain('chi tháng − 1');
    expect(ct('phucTinhQuyNhan')).toContain('甲丙相邀入虎乡');
    expect(ct('tuPhe')).toContain('春庚申辛酉夏壬子癸亥秋甲寅乙卯冬丙午丁巳');
    expect(ct('tuPhe')).toContain('丁未');
    expect(ct('luuHa')).toContain('丁是猴乡');
    expect(ct('phiDao')).toContain('酉戌子丑子丑卯辰午未');
    expect(THAN_SAT.thanSat.phiDao.nguon.kiemChung).toContain('không kết luận về tên');
    // Thiên Quan Quý Nhân (《淵海子平》) — bảng khác bảng 天官貴 《五行精紀》, tra theo can NGÀY
    const q = THAN_SAT.thanSat.thienQuanQuyNhan;
    expect(q.quyTac).toEqual({ kieu: 'canTraBang', tru: ['nhat'], chiKhiCo: true, bang: { Giáp: 'Mùi', Ất: 'Thìn', Bính: 'Tỵ', Đinh: 'Dậu', Mậu: 'Tuất', Kỷ: 'Mão', Canh: 'Sửu', Tân: 'Thân', Nhâm: 'Dần', Quý: 'Ngọ' } });
    expect(q.nguon.capDo).toBe('nguồn hiện đại ≥2 (chưa có cổ thư)');
    expect(q.bienThe).toContain('KHÁC NHAU');
  });

  it('12 Thái Tuế: đủ 12 vị trí 0..11 từ chi tuổi; 6 vị trí được cổ thư xác nhận; tên hiển thị + tên khác', () => {
    const tt = (THAN_SAT as { thaiTue: { thuTu: Array<{ khoangCach: number; ten: string; tenHan: string; tenKhac: string[]; nguon: string | null }> } }).thaiTue.thuTu;
    expect(tt.map((x) => x.khoangCach)).toEqual([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]);
    expect(tt.map((x) => x.ten)).toEqual(['Thái Tuế', 'Thái Dương', 'Tang Môn', 'Thái Âm', 'Quan Phù', 'Tử Phù', 'Tuế Phá', 'Long Đức', 'Bạch Hổ', 'Phúc Đức', 'Điếu Khách', 'Bệnh Phù']);
    // 《三命通會》卷三: 「五官六死十二病，三丧十一吊来临」 (đếm Thái Tuế = 1) + chính vị Thái Tuế
    expect(tt.filter((x) => x.nguon).map((x) => x.ten)).toEqual(['Thái Tuế', 'Tang Môn', 'Quan Phù', 'Tử Phù', 'Điếu Khách', 'Bệnh Phù']);
    for (const x of tt.filter((x) => x.nguon)) expect(x.nguon).toContain('三命通會/卷三');
    expect(tt.find((x) => x.ten === 'Bệnh Phù')!.tenKhac).toEqual(['Trực Phù']);
    expect(tt.find((x) => x.ten === 'Tuế Phá')!.tenKhac).toEqual(['Đại Hao']);
  });

  it('Thái Tuế lưu niên: tuổi Ngọ năm Thân gặp Tang Môn (+2), năm Dần gặp Bạch Hổ (+8); tuổi Tý: Tý = Thái Tuế, Sửu = Thái Dương, Hợi = Bệnh Phù', () => {
    expect(thaiTueLuuNien('Ngọ', 'Thân').saoNam).toMatchObject({ ten: 'Tang Môn', khoangCach: 2, tenHan: '喪門', coThuXacNhan: true });
    expect(thaiTueLuuNien('Ngọ', 'Dần').saoNam).toMatchObject({ ten: 'Bạch Hổ', khoangCach: 8, coThuXacNhan: false });
    expect(thaiTueLuuNien('Tý', 'Tý').saoNam?.ten).toBe('Thái Tuế');
    expect(thaiTueLuuNien('Tý', 'Sửu').saoNam).toMatchObject({ ten: 'Thái Dương', tenKhac: ['Thiếu Dương'], coThuXacNhan: false });
    expect(thaiTueLuuNien('Tý', 'Hợi').saoNam).toMatchObject({ ten: 'Bệnh Phù', khoangCach: 11 });
    expect(thaiTueLuuNien('Dần', 'Mão').viTri.map((v) => v.chi)).toEqual(['Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi', 'Tý', 'Sửu']);
  });

  it('Đức / Tú quý nhân — 「寅午戌月，丙丁为德，戊癸为秀」: tháng Dần, kết quả chỉ liệt kê can THẤY được, gắn đúng trụ', () => {
    const truCoCan = (x: Chart, nhom: string[]) => KHOA_TRU.filter((k) => nhom.includes(x.tuTru[k].can)).map((k) => TRU[KHOA_TRU.indexOf(k)]);
    // tháng Dần 1991, ngày Bính, giờ Tỵ (09:30) → Giờ Quý Tỵ: lá có Bính (Đức) ở trụ ngày và Quý (Tú) ở trụ giờ
    const c = quetNgay(1991, 2, 6, 60, (x) => x.tuTru.nguyet.chi === 'Dần' && x.tuTru.nhat.can === 'Bính', 9);
    expect(c.tuTru.thoi.can).toBe('Quý');
    const duc = anThanSat(c).find((x) => x.id === 'ducQuyNhan')!;
    const tu = anThanSat(c).find((x) => x.id === 'tuQuyNhan')!;
    expect(duc.ketQua).toBe('Bính'); // chỉ can THẤY được (Đinh không có trong lá)
    expect(duc.truChua).toEqual(['ngày']);
    expect(tu.ketQua).toBe('Quý');
    expect(tu.truChua).toEqual(['giờ']);
    void truCoCan;
    expect(THAN_SAT.thanSat.ducQuyNhan.nguon.capDo).toBe('cổ thư + nguồn Việt (khớp)');
    // lá gốc: tháng Hợi → 德 = Giáp/Ất; lá có Giáp (trụ ngày) → lập; 秀 = Đinh/Nhâm; lá có Đinh (trụ tháng)
    expect(anThanSat(chartGoc).find((d) => d.id === 'ducQuyNhan')).toMatchObject({ ketQua: 'Giáp', truChua: ['ngày'] });
    expect(anThanSat(chartGoc).find((d) => d.id === 'tuQuyNhan')).toMatchObject({ ketQua: 'Đinh', truChua: ['tháng'] });
  });

  it('Thiên Hỷ (cổ thư 春戊，夏丑，秋辰、冬未): tháng Hợi (đông) gặp chi Mùi mới lập', () => {
    expect(anThanSat(chartGoc).some((d) => d.id === 'thienHy')).toBe(false);
    const c = chart(1990, 11, 20, 14); // giờ Mùi
    expect(c.tuTru.thoi.chi).toBe('Mùi');
    expect(anThanSat(c).find((x) => x.id === 'thienHy')).toMatchObject({ ketQua: 'Mùi', truChua: ['giờ'] });
  });

  it('Học Đường / Từ Quán / Chính Ấn — theo ngũ hành nạp âm trụ năm (lá gốc: Canh Ngọ = Lộ Bàng Thổ → Thân / Hợi / Nhâm Thìn, Bính Thìn)', () => {
    expect(chartGoc.tuTru.nien.naAmNguHanh).toBe('Thổ');
    expect(THAN_SAT.thanSat.hocDuong.quyTac.bang.Thổ).toBe('Thân');
    expect(THAN_SAT.thanSat.tuQuan.quyTac.bang.Thổ).toBe('Hợi');
    expect(THAN_SAT.thanSat.chinhAnSao.quyTac.bang.Thổ).toEqual(['Nhâm Thìn', 'Bính Thìn']);
    // lá gốc (Ngọ Hợi Thìn Tỵ): chỉ có Hợi → chỉ Từ Quán lập, ở trụ tháng
    expect(anThanSat(chartGoc).filter((d) => ['hocDuong', 'tuQuan', 'chinhAnSao'].includes(d.id)).map((d) => [d.id, d.ketQua, d.truChua])).toEqual([['tuQuan', 'Hợi', ['tháng']]]);
  });

  it('Thiên Hình Sát — chi năm → CAN của trụ GIỜ (tuổi Ngọ → giờ Quý); trụ khác có can Quý cũng không tính', () => {
    const sat = (c: Chart) => anThanSat(c).find((x) => x.id === 'thienHinhSat');
    expect(sat(chartGoc)).toBeUndefined(); // giờ Bính Tỵ
    // ngày Giáp/Kỷ: giờ Dậu = Quý Dậu (Ngũ Thử Độn: Giáp Kỷ còn Giáp)
    const c = quetNgay(1990, 3, 1, 40, (x) => x.tuTru.nien.chi === 'Ngọ' && ['Giáp', 'Kỷ'].includes(x.tuTru.nhat.can), 18);
    expect(c.tuTru.thoi.can).toBe('Quý');
    expect(sat(c)).toMatchObject({ ketQua: 'Quý', truChua: ['giờ'] });
    expect(THAN_SAT.thanSat.thienHinhSat.bienThe).toContain('申'); // ghi rõ chỗ suy ra từ OCR 甲→申
  });

  it('Âm Dương Sát (nam ngày Bính Tý / nữ ngày Mậu Ngọ) và Quá Kiếm Sát (đúng 4 chi Tỵ Dậu Sửu Thân)', () => {
    const ad = (c: Chart) => anThanSat(c).find((x) => x.id === 'amDuongSat');
    const ngayLa = (canChi: string, gender: 'nam' | 'nu') => quetNgay(1991, 5, 1, 70, (x) => `${x.tuTru.nhat.can} ${x.tuTru.nhat.chi}` === canChi, 12, gender);
    expect(ad(ngayLa('Bính Tý', 'nam'))).toMatchObject({ ketQua: 'Bính Tý', truChua: ['ngày'] });
    expect(ad(ngayLa('Bính Tý', 'nu'))).toBeUndefined();
    expect(ad(ngayLa('Mậu Ngọ', 'nu'))).toMatchObject({ ketQua: 'Mậu Ngọ' });
    expect(ad(ngayLa('Mậu Ngọ', 'nam'))).toBeUndefined();
    // năm Nhâm Thân (trước Lập Xuân 1993), tháng Sửu, ngày Dậu, giờ Tỵ
    const qk = quetNgay(1993, 1, 6, 28, (x) => x.tuTru.nien.chi === 'Thân' && x.tuTru.nguyet.chi === 'Sửu' && x.tuTru.nhat.chi === 'Dậu', 10);
    expect(anThanSat(qk).find((x) => x.id === 'quaKiemSat')).toMatchObject({ ketQua: 'Tỵ, Dậu, Sửu, Thân', truChua: ['năm', 'tháng', 'ngày', 'giờ'] });
    expect(anThanSat(chartGoc).some((x) => x.id === 'quaKiemSat')).toBe(false);
  });

  it('Quốc Ấn, Phúc Tinh, Tứ Phế… an được, ghi đúng mức nguồn (sau đợt 4b đã có cổ thư) và có nguyên văn bảng', () => {
    const dong = anThanSat(chartGoc); // năm Canh Ngọ, tháng Đinh Hợi, ngày Giáp Thìn, giờ Bính Tỵ
    expect(dong.find((d) => d.id === 'quocAn')).toMatchObject({ ketQua: 'Thìn', truChua: ['ngày'] }); // Giáp→Tuất, Canh→Thìn
    expect(THAN_SAT.thanSat.quocAn.quyTac.bang).toEqual({ Giáp: 'Tuất', Ất: 'Hợi', Bính: 'Sửu', Đinh: 'Dần', Mậu: 'Sửu', Kỷ: 'Dần', Canh: 'Thìn', Tân: 'Tỵ', Nhâm: 'Mùi', Quý: 'Thân' });
    expect(THAN_SAT.thanSat.quocAn.nguon.capDo).toBe('cổ thư + nguồn Việt (khớp)');
    expect(THAN_SAT.thanSat.quocAn.nguon.viet.length).toBeGreaterThanOrEqual(4);
    expect(THAN_SAT.thanSat.luuHa.nguon.capDo).toBe('cổ thư + nguồn Việt (khớp)');
    expect(dong.find((d) => d.id === 'phucTinhQuyNhan')).toMatchObject({ ketQua: 'Ngọ', truChua: ['năm'] }); // can năm Canh → Ngọ
    expect(dong.some((d) => d.id === 'tuPhe')).toBe(false); // ngày Giáp Thìn không thuộc bảng Tứ Phế
    const tp = quetNgay(1991, 2, 5, 120, (x) => ['Dần', 'Mão', 'Thìn'].includes(x.tuTru.nguyet.chi) && `${x.tuTru.nhat.can} ${x.tuTru.nhat.chi}` === 'Canh Thân');
    expect(anThanSat(tp).find((x) => x.id === 'tuPhe')).toMatchObject({ ketQua: 'Canh Thân', truChua: ['ngày'] });
  });
  it('Tam Kỳ: đủ 3 bộ × (3 can + tên), đúng thứ tự 乙丙丁 / 甲戊庚 / 辛壬癸', () => {
    expect(THAN_SAT.thanSat.tamKi.quyTac.bo).toEqual([
      ['Ất', 'Bính', 'Đinh', '天上三奇 (Thiên Kỳ)'],
      ['Giáp', 'Mậu', 'Canh', '地下三奇 (Địa Kỳ)'],
      ['Tân', 'Nhâm', 'Quý', '人中三奇 (Nhân Kỳ, tức Tam Đài)'],
    ]);
  });

  it('mọi bảng chiTheoBo có đủ khóa của bộ tương ứng', () => {
    for (const s of ds.filter((x) => x.quyTac.kieu === 'chiTheoBo')) {
      const bo = (THAN_SAT.bo as Record<string, string[][]>)[s.quyTac.bo];
      for (const nhom of bo) expect(Object.keys(s.quyTac.bang), `${s.ten} / ${nhom.join(' ')}`).toContain(nhom.join(' '));
    }
  });

  it('mọi dòng thần sát đều có trụChua hợp lệ — trụ được liệt kê phải thật sự chứa chi/can của kết quả', () => {
    const dong = anThanSat(chartGoc);
    expect(dong.length).toBeGreaterThan(15);
    for (const d of dong) {
      expect(d.id).toBeTruthy();
      for (const t of d.truChua) {
        expect(TRU).toContain(t);
        const p = chartGoc.tuTru[KHOA_TRU[TRU.indexOf(t)]];
        const chua = d.ketQua.split(', ').some((x) => x === p.chi || x === p.can || x === `${p.can} ${p.chi}`);
        expect(chua, `${d.ten} → ${d.ketQua} không nằm ở trụ ${t}`).toBe(true);
      }
    }
  });
});

describe('Thần sát — ví dụ & quy tắc trong cổ thư', () => {
  it('lá gốc (năm Ngọ): Đào Hoa năm = Mão; Kiếp Sát năm = Hợi; Tướng Tinh năm = Ngọ; Vong Thần năm = Tỵ', () => {
    expect(tim(chartGoc, 'Đào Hoa').find((t) => t.tra === 'chi năm')!.ketQua).toBe('Mão');
    expect(tim(chartGoc, 'Kiếp Sát').find((t) => t.tra === 'chi năm')!.ketQua).toBe('Hợi');
    expect(tim(chartGoc, 'Tướng Tinh')[0].ketQua).toBe('Ngọ');
    // 《三命通會》論劫煞亡神: "寅午戌以巳为亡神" — sat mới nạp từ cổ thư
    expect(tim(chartGoc, 'Vong Thần')[0].ketQua).toBe('Tỵ');
  });

  it('Trạch Mã năm Ngọ → Thân; Hoa Cái năm Ngọ → Tuất', () => {
    expect(tim(chartGoc, 'Trạch Mã').find((t) => t.tra === 'chi năm')!.ketQua).toBe('Thân');
    expect(tim(chartGoc, 'Hoa Cái').find((t) => t.tra === 'chi năm')!.ketQua).toBe('Tuất');
  });

  it('Thiên Ất Quý Nhân: năm Canh → Sửu Mùi (《三命通會》"庚…退藏于丑而为贵"); ngày Giáp → Sửu Mùi', () => {
    // Bản kaigold.vn trước đó ghi Canh → Dần Ngọ (sai); đã sửa theo cổ thư ngày 27/12/2026
    const at = anThanSat(chartGoc).filter((d) => d.id === 'thienAtQuyNhan');
    expect(at.map((d) => d.ketQua)).toEqual(['Sửu, Mùi', 'Sửu, Mùi']);
    expect(at.every((d) => d.loai === 'cat')).toBe(true);
  });

  it('Không vong: ngày Giáp Thìn ∈ 甲辰旬 → thiếu Dần, Mão', () => {
    const kv = anThanSat(chartGoc).find((d) => d.id === 'khongVong')!;
    expect(kv.ketQua).toBe('Dần, Mão');
    expect(kv.moTa).toContain('tuần Giáp Thìn');
  });

  it('Không vong — đối chiếu bảng engine với lunar-typescript trên 60 ngày liên tiếp từ mốc Giáp Tý (01/10/1949)', () => {
    // lunar-typescript: LunarUtil.XUN_KONG = ["戌亥","申酉","午未","辰巳","寅卯","子丑"] theo tuần 甲子, 甲戌, 甲申…
    for (let i = 0; i < 60; i++) {
      const t = new Date(Date.UTC(1949, 9, 1) + i * 86_400_000);
      const c = chart(t.getUTCFullYear(), t.getUTCMonth() + 1, t.getUTCDate(), 12);
      const kv = c.thanSat.find((x) => x.id === 'khongVong')!;
      const lib = Solar.fromYmdHms(t.getUTCFullYear(), t.getUTCMonth() + 1, t.getUTCDate(), 12, 0, 0).getLunar().getEightChar().getDayXunKong();
      expect(kv.ketQua, `ngày ${c.tuTru.nhat.can} ${c.tuTru.nhat.chi}`).toBe(`${hanKyTuToViet(lib[0])}, ${hanKyTuToViet(lib[1])}`);
    }
  });

  it('Cô Thần / Quả Tú năm Ngọ (bộ Tỵ Ngọ Mùi) → Cô Thân / Quả Thìn', () => {
    expect(anThanSat(chartGoc).find((d) => d.id === 'coThan')!.ketQua).toBe('Thân');
    expect(anThanSat(chartGoc).find((d) => d.id === 'quaTu')!.ketQua).toBe('Thìn');
  });

  it('Câu Giáo — "假令甲子阳命人，卯为勾，酉为绞；乙丑阴命人，辰为绞，戌为勾"', () => {
    // năm Giáp Tý 1984, nam → dương nam
    const c1 = chart(1984, 6, 1, 12);
    expect(`${c1.tuTru.nien.can} ${c1.tuTru.nien.chi}`).toBe('Giáp Tý');
    expect(cauGiaoViTri(c1)).toMatchObject({ cau: 'Mão', giao: 'Dậu' });
    // năm Ất Sửu 1985, nam → âm nam: Câu = Tuất, Giáo = Thìn
    const c2 = chart(1985, 6, 1, 12);
    expect(`${c2.tuTru.nien.can} ${c2.tuTru.nien.chi}`).toBe('Ất Sửu');
    expect(cauGiaoViTri(c2)).toMatchObject({ cau: 'Tuất', giao: 'Thìn' });
    // cùng năm Ất Sửu nhưng là NỮ (dương nữ) → tính như dương nam
    expect(cauGiaoViTri(chart(1985, 6, 1, 12, 'nu'))).toMatchObject({ cau: 'Thìn', giao: 'Tuất' });
  });

  it('Câu Giáo chỉ lập dòng khi lá số thật có chi Câu/Giáo, gắn đúng nhãn và đúng trụ', () => {
    // giờ Dậu (17h) của người năm Giáp Tý → Dậu là "Giáo"
    const dong = anThanSat(chart(1984, 6, 1, 17)).filter((d) => d.id === 'cauGiao');
    expect(dong).toHaveLength(1);
    expect(dong[0].ketQua).toBe('Dậu');
    expect(dong[0].moTa).toContain('Giáo');
    expect(dong[0].truChua).toContain('giờ');
  });

  it('Nguyên Thần — "甲子 dương nam → 乙未; 乙丑 âm nam → 甲午" (khối năm đối xung rồi ±1)', () => {
    expect(nguyenThanViTri(chart(1984, 6, 1, 12))).toBe('Ất Mùi');
    expect(nguyenThanViTri(chart(1985, 6, 1, 12))).toBe('Giáp Ngọ');
    // cùng năm Giáp Tý nhưng là NỮ (dương nữ) → tính như âm nam: 30 − 1 = Quý Tỵ
    expect(nguyenThanViTri(chart(1984, 6, 1, 12, 'nu'))).toBe('Quý Tỵ');
  });

  it('Thập Ác Đại Bại = đúng 10 ngày mà Lộc của can ngày rơi vào Không Vong của tuần chứa ngày', () => {
    expect([...thapAchDaiBaiDanh()].sort()).toEqual(
      ['Giáp Thìn', 'Ất Tỵ', 'Bính Thân', 'Đinh Hợi', 'Mậu Tuất', 'Kỷ Sửu', 'Canh Thìn', 'Tân Tỵ', 'Nhâm Thân', 'Quý Hợi'].sort()
    );
    // cổ thư chép 乙丑 (không thỏa quy tắc — nghi lỗi chép của 己丑): engine theo quy tắc
    expect(thapAchDaiBaiDanh()).not.toContain('Ất Sửu');
    // một ngày đại bại thì lá số có dòng; lá gốc (Giáp Thìn) chính là ngày đại bại
    const d = anThanSat(chartGoc).find((x) => x.id === 'thapAchDaiBai')!;
    expect(d.ketQua).toBe('Giáp Thìn');
  });

  it('Âm Dương Xô Lệch theo cổ thư: có Tân Mão, Tân Dậu — KHÔNG có Kỷ Mão, Kỷ Dậu (bảng cũ ghi sai)', () => {
    const danh: string[] = THAN_SAT.thanSat.amDuongXoLec.quyTac.danh;
    expect(danh).toHaveLength(12);
    expect(danh).toEqual([
      'Bính Tý', 'Đinh Sửu', 'Mậu Dần', 'Tân Mão', 'Nhâm Thìn', 'Quý Tỵ',
      'Bính Ngọ', 'Đinh Mùi', 'Mậu Thân', 'Tân Dậu', 'Nhâm Tuất', 'Quý Hợi',
    ]);
  });

  it('Dương Nhận "禄前一位": Giáp→Mão, Ất→Thìn, Đinh→Mùi, Tân→Tuất, Quý→Sửu (bảng cũ ghi Ất Dần, Đinh Tỵ… là sai)', () => {
    expect(THAN_SAT.thanSat.duongNhan.quyTac.bang).toEqual({
      Giáp: 'Mão', Ất: 'Thìn', Bính: 'Ngọ', Đinh: 'Mùi', Mậu: 'Ngọ', Kỷ: 'Mùi', Canh: 'Dậu', Tân: 'Tuất', Nhâm: 'Tý', Quý: 'Sửu',
    });
    // lá gốc: ngày Giáp Thìn → Dương Nhận tại Mão
    expect(chartGoc.tuTru.nhat.can).toBe('Giáp');
    expect(anThanSat(chartGoc).find((d) => d.id === 'duongNhan')?.ketQua).toBe('Mão');
  });

  it('Kim Dư "禄前二辰": Giáp→Thìn; năm Canh→Tuất (ví dụ cổ thư "甲子人禄在寅，辰为金舆")', () => {
    expect(THAN_SAT.thanSat.kimDu.quyTac.bang.Giáp).toBe('Thìn');
    expect(anThanSat(chartGoc).filter((d) => d.id === 'kimDu').map((d) => d.ketQua)).toEqual(['Tuất', 'Thìn']);
  });

  it('Lộc Thần "甲禄寅，乙禄卯，庚禄申…" — chỉ lập khi lá số THẤY chi Lộc (chiKhiCo)', () => {
    // lá gốc (Ngọ/Hợi/Thìn/Tỵ): Lộc của can năm Canh = Thân và của can ngày Giáp = Dần đều không có trong tứ trụ → không lập
    // can tháng Đinh → Ngọ và can giờ Bính → Ngọ (đều thấy ở trụ năm)
    const loc = anThanSat(chartGoc).filter((d) => d.id === 'locThan');
    expect(loc.map((d) => [d.tra, d.ketQua, d.truChua])).toEqual([['can tháng', 'Ngọ', ['năm']], ['can giờ', 'Ngọ', ['năm']]]);
    // cùng ngày, giờ Thân (15h30) → Lộc của can năm Canh thấy ở trụ giờ
    const locThan = anThanSat(chart(1990, 12, 5, 15)).find((d) => d.id === 'locThan' && d.tra === 'can năm')!;
    expect(locThan.ketQua).toBe('Thân');
    expect(locThan.truChua).toEqual(['giờ']);
    // giờ Dần (3h30) → Lộc của can ngày Giáp thấy ở trụ giờ
    const locD = anThanSat(chart(1990, 12, 5, 3)).find((d) => d.id === 'locThan' && d.tra === 'can ngày')!;
    expect(locD.ketQua).toBe('Dần');
    expect(locD.truChua).toEqual(['giờ']);
  });

  it('Thiên La Địa Võng — "戌亥为天罗，辰巳为地网": cặp Thìn–Tỵ cùng xuất hiện → Địa Võng, gắn 2 trụ', () => {
    const dong = anThanSat(chartGoc).filter((d) => d.id === 'thienLaDiaVong'); // Ngọ / Hợi / Thìn / Tỵ
    expect(dong).toHaveLength(1);
    expect(dong[0].ketQua).toBe('Thìn, Tỵ');
    expect(dong[0].moTa).toContain('Địa Võng');
    expect(dong[0].truChua).toEqual(['ngày', 'giờ']);
  });

  it('Thiên Đức chỉ lập khi lá số thật có can/chi Thiên Đức của tháng', () => {
    // tháng Hợi → Thiên Đức = Ất. Lá gốc (can: Canh Đinh Giáp Bính) không có Ất → không lập
    expect(chartGoc.tuTru.nguyet.chi).toBe('Hợi');
    expect(anThanSat(chartGoc).some((d) => d.id === 'thienDuc')).toBe(false);
    // tháng Dần → Thiên Đức = Đinh; tìm ngày tháng 3/1991 có can Đinh
    const c = quetNgay(1991, 2, 6, 27, (x) => x.tuTru.nguyet.chi === 'Dần' && KHOA_TRU.some((k) => x.tuTru[k].can === 'Đinh'));
    const d = anThanSat(c).find((x) => x.id === 'thienDuc')!;
    expect(d.ketQua).toBe('Đinh');
    expect(d.truChua.length).toBeGreaterThan(0);
  });

  it('Thiên Xạ — "春戊寅，夏甲午，秋戊申，冬甲子": ngày Mậu Dần sinh vào tháng Xuân', () => {
    const c = quetNgay(1991, 2, 5, 80, (x) => ['Dần', 'Mão', 'Thìn'].includes(x.tuTru.nguyet.chi) && `${x.tuTru.nhat.can} ${x.tuTru.nhat.chi}` === 'Mậu Dần');
    expect(anThanSat(c).some((d) => d.id === 'thienXa')).toBe(true);
    expect(anThanSat(chartGoc).some((d) => d.id === 'thienXa')).toBe(false);
  });

  it('Tam Kỳ — ba can 乙丙丁 / 甲戊庚 / 辛壬癸 cùng có trong 4 thiên can, ghi thuận bố hay đảo loạn', () => {
    expect(anThanSat(chartGoc).some((d) => d.id === 'tamKi')).toBe(false); // Canh Đinh Giáp Bính
    const cans = (x: Chart) => KHOA_TRU.map((k) => x.tuTru[k].can);
    const c = quetNgay(1990, 1, 1, 400, (x) => ['Giáp', 'Mậu', 'Canh'].every((can) => cans(x).includes(can)));
    const d = anThanSat(c).find((x) => x.id === 'tamKi' && x.ketQua === 'Giáp, Mậu, Canh')!;
    expect(d.moTa).toMatch(/地下三奇 \(Địa Kỳ\) \(đảo loạn\)/);
  });

  it('Kim Thần — 《淵海子平》"止有三时：癸酉、己巳、乙丑": giờ Quý Dậu', () => {
    // ngày Giáp/Kỷ → giờ Dậu là Quý Dậu (Ngũ Thử Độn: Giáp Kỷ còn Giáp)
    const c = quetNgay(1991, 4, 1, 30, (x) => ['Giáp', 'Kỷ'].includes(x.tuTru.nhat.can), 17);
    expect(`${c.tuTru.thoi.can} ${c.tuTru.thoi.chi}`).toBe('Quý Dậu');
    const d = anThanSat(c).find((x) => x.id === 'kimThan')!;
    expect(d.ketQua).toBe('Quý Dậu');
    expect(d.truChua).toEqual(['giờ']);
  });
});

describe('Thần sát bổ sung đợt 3 (27/12/2026) — nguồn trong docs/tham-khao/tu-binh-nguon-dot3.json, bảng lập lại từ nguyên văn', () => {
  const dong = (c: Chart, id: string) => anThanSat(c).filter((t) => t.id === id);
  const chi4 = (c: Chart) => (['nien', 'nguyet', 'nhat', 'thoi'] as const).map((k) => c.tuTru[k].chi);
  const sat = (id: string) => (THAN_SAT.thanSat as Record<string, any>)[id];

  it('Tân Đức Sát — 《五行精紀》「寅午戌月丙日时，巳酉丑月庚日时，申子辰月壬日时，亥卯未月甲日时」: tháng Ngọ + can Bính ở NGÀY hoặc GIỜ (1 lần đủ)', () => {
    expect(sat('tanDucSat').quyTac.bang).toEqual({ Dần: 'Bính', Ngọ: 'Bính', Tuất: 'Bính', Tỵ: 'Canh', Dậu: 'Canh', Sửu: 'Canh', Thân: 'Nhâm', Tý: 'Nhâm', Thìn: 'Nhâm', Hợi: 'Giáp', Mão: 'Giáp', Mùi: 'Giáp' });
    const co = quetNgay(1990, 6, 10, 60, (c) => c.tuTru.nguyet.chi === 'Ngọ' && (c.tuTru.nhat.can === 'Bính' || c.tuTru.thoi.can === 'Bính'), 12);
    const d = dong(co, 'tanDucSat');
    expect(d).toHaveLength(1);
    expect(d[0].ketQua).toBe('Bính');
    expect(d[0].tra).toContain('nhóm chi tháng Ngọ');
    expect(d[0].truChua.length).toBeGreaterThan(0);
    expect(d[0].loai).toBe('cat');
    const ko = quetNgay(1990, 6, 10, 60, (c) => c.tuTru.nguyet.chi === 'Ngọ' && c.tuTru.nhat.can !== 'Bính' && c.tuTru.thoi.can !== 'Bính', 12);
    expect(dong(ko, 'tanDucSat')).toEqual([]);
    expect(sat('tanDucSat').nguon.capDo).toBe('cổ thư + nguồn Việt (khớp)'); // đợt 4: thêm 圖書集成 q557 月德貴人 + kaigold
    expect(sat('tanDucSat').nguon.coThu).toContain('寅午戌月丙日时');
  });

  it('Tân Việt Sát loại 1 — 《五行精紀》「寅午戌人寅时，巳酉丑人巳时，申子辰人申时，亥卯未人亥时」: tuổi Ngọ gặp giờ Dần', () => {
    const co = chart(1990, 12, 5, 4); // năm Canh Ngọ, giờ 4 = giờ Dần
    expect([co.tuTru.nien.chi, co.tuTru.thoi.chi]).toEqual(['Ngọ', 'Dần']);
    expect(dong(co, 'cuongVietSatLoai1').map((t) => [t.ketQua, t.truChua])).toEqual([['Dần', ['giờ']]]);
    // cùng tuổi, giờ không phải Dần → không lập
    expect(dong(chart(1990, 12, 5, 10), 'cuongVietSatLoai1')).toEqual([]);
    // tuổi Tý (thân tý thì) → giờ Thân
    const co2 = chart(1984, 3, 1, 16); // Giáp Tý, giờ 16 = giờ Thân
    expect([co2.tuTru.nien.chi, co2.tuTru.thoi.chi]).toEqual(['Tý', 'Thân']);
    expect(dong(co2, 'cuongVietSatLoai1').map((t) => t.ketQua)).toEqual(['Thân']);
    expect(sat('cuongVietSatLoai1').nguon.coThu).toContain('寅午戌人寅时');
    expect(sat('cuongVietSatLoai1').bienThe).toContain('cuongVietSatLoai2');
  });

  it('Kiếm Phong Sát — 「甲子旬剑辰锋戌，甲午旬剑戌锋辰，甲寅旬剑午锋申，甲申旬剑子锋寅，甲辰旬剑申锋午，甲戌旬剑寅锋子」: tra TUẦN của năm', () => {
    expect(sat('kiemPhongSat').quyTac.bang).toEqual({
      'Giáp Tý': { kiếm: 'Thìn', phong: 'Tuất' }, 'Giáp Ngọ': { kiếm: 'Tuất', phong: 'Thìn' }, 'Giáp Dần': { kiếm: 'Ngọ', phong: 'Thân' },
      'Giáp Thân': { kiếm: 'Tý', phong: 'Dần' }, 'Giáp Thìn': { kiếm: 'Thân', phong: 'Ngọ' }, 'Giáp Tuất': { kiếm: 'Dần', phong: 'Tý' },
    });
    // năm Canh Ngọ là ngày thứ 7 của tuần Giáp Tý → 劍 ở Thìn, 鋒 ở Tuất; lá chartGoc (ngày Giáp Thìn) thấy Thìn → 1 dòng nhãn "kiếm"
    const d = dong(chartGoc, 'kiemPhongSat');
    expect(d.map((t) => [t.ketQua, t.truChua])).toEqual([['Thìn', ['ngày']]]);
    expect(d[0].moTa).toContain('kiếm');
    expect(d[0].tra).toContain('Giáp Tý');
    // tuổi Giáp Tý (1984): 劍 Thìn, 鋒 Tuất — lá không có hai chi này thì không lập
    const ko = quetNgay(1984, 6, 1, 200, (c) => !chi4(c).some((x) => x === 'Thìn' || x === 'Tuất'), 2);
    expect(ko.tuTru.nien.chi).toBe('Tý');
    expect(dong(ko, 'kiemPhongSat')).toEqual([]);
    // hai bảng ptm (A: chi tuổi = chi Kiếm Phong; B: theo can ngày) lệch cổ thư → mức "có chỗ lệch", ghi trong bienThe
    expect(d[0].capDo).toBe('cổ thư + nguồn Việt (có chỗ lệch)');
    expect(sat('kiemPhongSat').bienThe).toContain('ptm');
    expect(sat('kiemPhongSat').nguon.coThu).toContain('甲子旬人劍辰鋒戌');
  });

  it('Quỷ Môn Quan — bảng 12 chi năm → chi giờ (nguồn Việt phatgiao.org.vn; 《五行精紀》口诀 khớp 8/12 cặp): tuổi Tý gặp giờ Dậu', () => {
    expect(sat('quyMonQuan').quyTac.bang).toEqual({ Tý: 'Dậu', Sửu: 'Ngọ', Dần: 'Mùi', Mão: 'Thân', Thìn: 'Hợi', Tỵ: 'Tuất', Ngọ: 'Sửu', Mùi: 'Dần', Thân: 'Mão', Dậu: 'Tý', Tuất: 'Tỵ', Hợi: 'Thìn' });
    const co = chart(1984, 3, 1, 18); // Giáp Tý, giờ 18 = giờ Dậu
    expect(dong(co, 'quyMonQuan').map((t) => [t.ketQua, t.truChua])).toEqual([['Tý–Dậu', ['năm', 'giờ']]]);
    expect(dong(chart(1984, 3, 1, 12), 'quyMonQuan')).toEqual([]); // giờ Ngọ
    const s = sat('quyMonQuan');
    expect(s.loai).toBe('hung');
    expect(s.nguon.capDo).toBe('cổ thư + nguồn Việt (có chỗ lệch)');
    expect(s.nguon.viet.join(' ')).toContain('phatgiao.org.vn');
    expect(s.nguon.coThu).toContain('子人逢酉丑居午');
    expect(s.bienThe).toContain('8/8');
  });

  it('Thiên Quan (天官貴) — 《五行精紀》「甲戀金雞乙愛猴，丁豬丙鼠己寅頭，戊尋玉兔庚壬馬，辛癸逢蛇官未休」 theo CAN NĂM', () => {
    expect(sat('thienQuan').quyTac.bang).toEqual({ Giáp: 'Dậu', Ất: 'Thân', Đinh: 'Hợi', Bính: 'Tý', Kỷ: 'Dần', Mậu: 'Mão', Canh: 'Ngọ', Nhâm: 'Ngọ', Tân: 'Tỵ', Quý: 'Tỵ' });
    const co = quetNgay(1984, 2, 20, 400, (c) => chi4(c).includes('Dậu'), 18); // sau Lập xuân → năm Giáp Tý, giờ Dậu
    expect(co.tuTru.nien.can).toBe('Giáp');
    expect(dong(co, 'thienQuan').map((t) => t.ketQua)).toEqual(['Dậu']);
    const ko = quetNgay(1984, 2, 20, 400, (c) => !chi4(c).includes('Dậu'), 12);
    expect(dong(ko, 'thienQuan')).toEqual([]);
    // bảng trạch nhật của nguồn Việt tra theo CAN NGÀY và lệch Nhâm/Quý → "có chỗ lệch"
    const s = sat('thienQuan');
    expect(s.loai).toBe('cat');
    expect(s.nguon.capDo).toBe('cổ thư + nguồn Việt (có chỗ lệch)');
    expect(s.bienThe).toContain('CAN NGÀY');
    expect(s.nguon.coThu).toContain('甲戀金雞乙愛猴');
  });

  it('Lưu Tinh Hỏa Sát (流星火煞) — 《星命溯源》chú nhỏ 「正戌二巳三午四未五寅六夘七辰八亥九子十丑十一申十二酉」: tháng 1 → Tuất', () => {
    expect(sat('luuTinhHoaSat').quyTac.bang).toEqual({ Dần: 'Tuất', Mão: 'Tỵ', Thìn: 'Ngọ', Tỵ: 'Mùi', Ngọ: 'Dần', Mùi: 'Mão', Thân: 'Thìn', Dậu: 'Hợi', Tuất: 'Tý', Hợi: 'Sửu', Tý: 'Thân', Sửu: 'Dậu' });
    const co = quetNgay(1990, 2, 10, 20, (c) => c.tuTru.nguyet.chi === 'Dần' && chi4(c).includes('Tuất'), 20); // giờ 20 = giờ Tuất
    expect(dong(co, 'luuTinhHoaSat').map((t) => [t.ketQua, t.truChua])).toEqual([['Tuất', ['giờ']]]);
    const ko = quetNgay(1990, 2, 10, 20, (c) => c.tuTru.nguyet.chi === 'Dần' && !chi4(c).includes('Tuất'), 12);
    expect(dong(ko, 'luuTinhHoaSat')).toEqual([]);
    const s = sat('luuTinhHoaSat');
    expect(s.loai).toBe('hung');
    expect(s.nguon.capDo).toBe('chỉ cổ thư');
    expect(s.bienThe).toContain('METHOD-HEURISTIC');
    expect(s.nguon.coThu).toContain('流星火煞');
  });

  it('Thiên Phúc có thêm bản 圖書集成 q.604; biến thể 「又旌德」 của 旌德 = bảng Nguyệt Đức Hợp (ghi trong bienThe)', () => {
    expect(sat('thienPhucQuy').nguon.coThu).toContain('甲人見酉');
    expect(sat('nguyetDucHop').bienThe).toContain('又旌德');
  });
});

describe('Tam hội phương vị', () => {
  it('đủ 3 chi mới lập; thiếu 1 chi thì không', () => {
    expect(tamHoi(['Dần', 'Mão', 'Thìn', 'Tý'])?.ten).toBeTruthy();
    expect(tamHoi(['Dần', 'Mão', 'Tỵ', 'Tý'])).toBeNull();
  });

  it('theo bộ đã nạp trong tuong-tac-chi.json', () => {
    for (const bo of [['Hợi', 'Tý', 'Sửu'], ['Dần', 'Mão', 'Thìn'], ['Tỵ', 'Ngọ', 'Mùi'], ['Thân', 'Dậu', 'Tuất']]) {
      expect(tamHoi([...bo, 'Tý'])).not.toBeNull();
    }
    void CHI;
  });
});

describe('Thần sát trích thêm từ 《三命通會》 ngày 27/12/2026 (16 sát có mỏ neo rõ)', () => {
  const dong = (c: Chart, id: string) => anThanSat(c).filter((t) => t.id === id);
  const chi4 = (c: Chart) => (['nien', 'nguyet', 'nhat', 'thoi'] as const).map((k) => c.tuTru[k].chi);

  it('Nguyệt Sát — 「寅午戌月丑，亥卯未月戌，申子辰月未，巳酉丑月辰」: tháng Tý → Mùi, chỉ lập khi lá có Mùi', () => {
    const c = chart(1990, 1, 1, 14); // Kỷ Tỵ | Bính Tý | Bính Dần | Ất Mùi
    expect(c.tuTru.nguyet.chi).toBe('Tý');
    expect(dong(c, 'nguyetSat').map((t) => [t.ketQua, t.truChua])).toEqual([['Mùi', ['giờ']]]);
    expect(dong(chart(1990, 1, 1, 2), 'nguyetSat')).toEqual([]); // lá không có Mùi
  });

  it('Lôi Đình Sát — 「正月起，子顺行六阳位」: tháng 12 (Sửu) → Tuất; tháng 1 → Tý', () => {
    const c = chart(1990, 1, 9, 2); // Kỷ Tỵ | Đinh Sửu | Giáp Tuất | Ất Sửu
    expect(dong(c, 'loiTinhSat').map((t) => t.ketQua)).toEqual(['Tuất']);
    const bang = (THAN_SAT.thanSat as Record<string, any>).loiTinhSat.quyTac.bang;
    // 正七→子, 二八→寅, 三九→辰, 四十→午, 五十一→申, 六十二→戌
    expect(bang).toEqual({ Dần: 'Tý', Mão: 'Dần', Thìn: 'Thìn', Tỵ: 'Ngọ', Ngọ: 'Thân', Mùi: 'Tuất', Thân: 'Tý', Dậu: 'Dần', Tuất: 'Thìn', Hợi: 'Ngọ', Tý: 'Thân', Sửu: 'Tuất' });
    expect(dong(chart(1990, 1, 1, 2), 'loiTinhSat')).toEqual([]); // tháng Tý → Thân; lá này không có Thân
  });

  it('Thiên Đồ Sát — 「卯日酉时」: ngày Mão giờ Dậu thì phạm, gắn 2 trụ; cặp Tý–Ngọ bị cổ thư loại', () => {
    const c = chart(1990, 1, 2, 18); // Kỷ Tỵ | Bính Tý | Đinh Mão | Kỷ Dậu
    expect(dong(c, 'thienDoSat').map((t) => [t.ketQua, t.truChua])).toEqual([['Mão–Dậu', ['ngày', 'giờ']]]);
    // ngày Tý giờ Ngọ: 「除子日午时」 → không lập
    const t0 = Date.UTC(1990, 1, 1);
    let ngayTy: Chart | undefined;
    for (let i = 0; i < 40 && !ngayTy; i++) {
      const t = new Date(t0 + i * 86_400_000);
      const x = chart(t.getUTCFullYear(), t.getUTCMonth() + 1, t.getUTCDate(), 12);
      if (x.tuTru.nhat.chi === 'Tý') ngayTy = x;
    }
    expect(ngayTy?.tuTru.thoi.chi).toBe('Ngọ');
    expect(dong(ngayTy!, 'thienDoSat')).toEqual([]);
  });

  it('Kích Phong Sát — 「日时带两重者，凶」: tháng Sửu → Kỷ; ngày Kỷ Mão giờ Kỷ Tỵ (2 lần) thì phạm, giờ Canh Ngọ (1 lần) thì không', () => {
    const c = chart(1990, 1, 14, 10); // Kỷ Tỵ | Đinh Sửu | Kỷ Mão | Kỷ Tỵ
    const ds = dong(c, 'cachPhongSat');
    expect(ds.map((t) => [t.ketQua, t.truChua, t.moTa])).toEqual([['Kỷ', ['ngày', 'giờ'], 'Kích Phong Sát — 2/2 lần (ngày + giờ): tra can tháng sinh Sửu → Kỷ — nằm ở trụ ngày, giờ']]);
    expect(dong(chart(1990, 1, 14, 12), 'cachPhongSat')).toEqual([]);
  });

  it('Trạch Mộ Sát — 「命前五辰…命后五辰」: tuổi Tỵ → Trạch = Tuất, Mộ = Tý; lá có Tý thì lập đúng nhãn Mộ', () => {
    const c = chart(1990, 1, 1, 2); // Kỷ Tỵ | Bính Tý | Bính Dần | Kỷ Sửu
    expect(chi4(c)).not.toContain('Tuất');
    expect(dong(c, 'achMoSat').map((t) => [t.ketQua, t.moTa.includes('Mộ (墓'), t.truChua])).toEqual([['Tý', true, ['tháng']]]);
  });

  it('Phá Sát — 「子与酉…皆相破」: cặp Tý–Dậu cùng có mặt; 「惟寅申巳亥…故不取」', () => {
    const c = chart(1990, 1, 1, 18); // Kỷ Tỵ | Bính Tý | Bính Dần | Đinh Dậu
    expect(dong(c, 'phaSat').map((t) => [t.ketQua, t.truChua])).toEqual([['Tý, Dậu', ['tháng', 'giờ']]]);
    // lá có cả Dần lẫn Tỵ (cặp bị loại) → không lập
    expect(dong(chart(1990, 1, 1, 2), 'phaSat')).toEqual([]);
  });

  it('Loại Tài Sát — 「巳酉丑人见丁壬」: tuổi Tỵ thấy can Đinh; nhóm 亥卯未 chỉ nạp Giáp (nguyên văn hỏng chữ)', () => {
    const c = chart(1990, 1, 1, 18); // giờ Đinh Dậu
    expect(dong(c, 'loaiTaiSat').map((t) => t.ketQua)).toEqual(['Đinh']);
    const bang = (THAN_SAT.thanSat as Record<string, any>).loaiTaiSat.quyTac.bang;
    expect(bang['Hợi Mão Mùi']).toEqual(['Giáp']);
    expect((THAN_SAT.thanSat as Record<string, any>).loaiTaiSat.bienThe).toContain('甲号');
  });

  it('Tài Hội Sát / Tân Việt Sát loại 2 / Tam Công Sát — nhóm chi năm → cặp can-chi («X人见YZ»)', () => {
    expect(dong(chart(1990, 1, 1, 14), 'taiHoiSat').map((t) => [t.ketQua, t.truChua])).toEqual([['Ất Mùi', ['giờ']]]); // tuổi Tỵ (巳酉丑人见乙未)
    expect(dong(chart(1990, 2, 7, 2), 'cuongVietSatLoai2').map((t) => t.ketQua)).toEqual(['Quý Mão']); // tuổi Ngọ (巳午未人见癸卯)
    expect(dong(chart(1990, 2, 16, 2), 'tamCongSat').map((t) => t.ketQua)).toEqual(['Nhâm Tý']); // tuổi Ngọ (寅午戌人壬子)
  });

  it('Kho Đầu Quỷ / Kho Đầu Tài — 「戊己人见甲辰，忌庚寅」「戊己人壬辰」 theo CAN NĂM: tuổi Kỷ thấy Canh Dần = phạm kỵ', () => {
    const quy = dong(chart(1990, 1, 25, 2), 'khoDauQuy'); // Kỷ Tỵ | Đinh Sửu | Canh Dần | Đinh Sửu
    expect(quy.map((t) => [t.ketQua, t.moTa.includes('phạm kỵ'), t.truChua])).toEqual([['Canh Dần', true, ['ngày']]]);
    expect(dong(chart(1990, 1, 27, 2), 'khoDauTai').map((t) => [t.ketQua, t.truChua])).toEqual([['Nhâm Thìn', ['ngày']]]);
  });

  it('Mộ Sát — 「己日见乙丑、乙未」: ngày Kỷ Tỵ, giờ Ất Sửu', () => {
    expect(dong(chart(1990, 1, 4, 2), 'moSat').map((t) => [t.ketQua, t.truChua])).toEqual([['Ất Sửu', ['giờ']]]);
  });

  it('Phan An — 「馬前一辰為攀鞍」: tuổi Tỵ (驛馬 ở Hợi) → Phan An = Tý', () => {
    expect(dong(chart(1990, 1, 1, 2), 'phanAn').map((t) => [t.ketQua, t.truChua])).toEqual([['Tý', ['tháng']]]);
  });

  it('Thiên Hỏa Sát — 「寅午戌全而天干有丙丁五位中全不见水」: đủ Dần Ngọ Tuất + can Đinh + không Thủy', () => {
    const c = chart(1990, 2, 14, 2); // Canh Ngọ | Mậu Dần | Canh Tuất | Đinh Sửu
    expect(dong(c, 'thienHoaSat').map((t) => [t.ketQua, t.truChua])).toEqual([['Dần, Ngọ, Tuất', ['năm', 'tháng', 'ngày']]]);
    // thêm Nhâm (Thủy) vào trụ giờ thì không còn phạm: cùng ngày, giờ Tý (canh ngày Canh → giờ Bính Tý? dùng quét để lấy giờ có can Nhâm/Quý hoặc chi Tý/Hợi)
    const kKo = chart(1990, 2, 14, 0); // 0h = giờ Tý (chi Thủy)
    expect(chi4(kKo)).toContain('Tý');
    expect(dong(kKo, 'thienHoaSat')).toEqual([]);
  });

  it('Dự Sát — 「若日禄在时上遇见…名曰誉煞」: Lộc của CAN NGÀY phải là chi GIỜ (hai ví dụ trong nguyên văn)', () => {
    // 六丙日得癸巳时: 丙禄在巳
    const c1 = quetNgay(1990, 1, 1, 70, (c) => c.tuTru.nhat.can === 'Bính' && c.tuTru.thoi.can === 'Quý' && c.tuTru.thoi.chi === 'Tỵ', 10);
    expect(`${c1.tuTru.nhat.can} ${c1.tuTru.nhat.chi} | ${c1.tuTru.thoi.can} ${c1.tuTru.thoi.chi}`).toMatch(/^Bính \S+ \| Quý Tỵ$/);
    expect(dong(c1, 'duSat').map((t) => [t.ketQua, t.truChua])).toEqual([['Tỵ', ['giờ']]]);
    // 六壬日得辛亥时: 壬禄在亥
    const c2 = quetNgay(1990, 1, 1, 70, (c) => c.tuTru.nhat.can === 'Nhâm' && c.tuTru.thoi.can === 'Tân' && c.tuTru.thoi.chi === 'Hợi', 22);
    expect(`${c2.tuTru.nhat.can} ${c2.tuTru.nhat.chi} | ${c2.tuTru.thoi.can} ${c2.tuTru.thoi.chi}`).toMatch(/^Nhâm \S+ \| Tân Hợi$/);
    expect(dong(c2, 'duSat').map((t) => [t.ketQua, t.truChua])).toEqual([['Hợi', ['giờ']]]);
    // âm: cùng ngày Bính nhưng giờ không phải Tỵ → không lập (Lộc 丙 = Tỵ vẫn hiện ở các sat khác, chỉ Dự Sát không)
    expect(dong(chart(1990, c1.input.date.month, c1.input.date.day, 12), 'duSat')).toEqual([]);
    // âm: Lộc của can ngày chỉ đứng ở trụ năm/tháng, không ở giờ → không lập
    const c3 = quetNgay(1990, 1, 1, 400, (c) => c.tuTru.nhat.can === 'Bính' && (c.tuTru.nien.chi === 'Tỵ' || c.tuTru.nguyet.chi === 'Tỵ') && c.tuTru.thoi.chi !== 'Tỵ', 12);
    expect(dong(c3, 'duSat')).toEqual([]);
  });

  it('sát có nguồn Việt đợt 2: Phá Sát + Tân Việt loại 2 lên mức "khớp"; Nguyệt Sát + Kích Phong Sát "có chỗ lệch" (bảng thứ hai trên trang / dị bản 五行精紀) — ghi trong bienThe', () => {
    const muc = (id: string) => (THAN_SAT.thanSat as Record<string, any>)[id];
    const cap = (id: string) => muc(id).nguon.capDo as string;
    const bt = (id: string) => muc(id).bienThe as string;
    expect(cap('phaSat')).toBe('cổ thư + nguồn Việt (khớp)');
    expect(cap('cuongVietSatLoai2')).toBe('cổ thư + nguồn Việt (khớp)');
    expect(cap('nguyetSat')).toBe('cổ thư + nguồn Việt (có chỗ lệch)');
    expect(cap('cachPhongSat')).toBe('cổ thư + nguồn Việt (có chỗ lệch)');
    expect(bt('cachPhongSat')).toContain('三月戊甲');
    expect(bt('nguyetSat')).toContain('五月又丑');
    expect(bt('thienHy')).toContain('春戌');
    expect(bt('thienHoaSat')).toContain('不见丙丁犹自可');
    expect(bt('achMoSat')).toContain('陽命前五辰為宅');
    expect(bt('cuongVietSatLoai2')).toContain('NGUYỆT ĐỨC HỢP');
  });

  it('Đại Hao / Tiểu Hao — định nghĩa đông đồng thuận nhất: chi năm +6 / +5 (= vị trí Tuế Phá / Tử Phù của vòng 12 Thái Tuế); Phù Trầm Sát — khởi Tý tại Tuất đi nghịch', () => {
    // tuổi Tỵ (chart 1990-01-01): Đại Hao = Hợi, Tiểu Hao = Tuất, Phù Trầm = Tỵ
    const tuoiTy = chart(1990, 1, 1, 2);
    expect(tuoiTy.tuTru.nien.chi).toBe('Tỵ');
    const coHoi = quetNgay(1990, 1, 1, 400, (c) => c.tuTru.nhat.chi === 'Hợi', 20); // giờ 20 = giờ Tuất
    expect(coHoi.tuTru.thoi.chi).toBe('Tuất');
    expect(dong(coHoi, 'daiHao').map((t) => t.ketQua)).toContain('Hợi');
    expect(dong(coHoi, 'tieuHao').map((t) => t.ketQua)).toContain('Tuất');
    const coTy = quetNgay(1990, 1, 1, 400, (c) => c.tuTru.nhat.chi === 'Tỵ', 12);
    // tuổi Tỵ → Phù Trầm ở đúng Tỵ: thấy ở trụ năm lẫn trụ ngày (cổ thư: Tỵ người «逆行到 Tỵ» dừng ngay chi tuổi)
    expect(dong(coTy, 'phuTramSat').map((t) => [t.ketQua, t.truChua])).toContainEqual(['Tỵ', ['năm', 'ngày']]);
    expect(dong(coTy, 'daiHao').map((t) => t.ketQua)).not.toContain('Tỵ');
    // không lập khi lá số không thấy chi đó: tuổi Tý → Đại Hao Ngọ, Tiểu Hao Tỵ, Phù Trầm Tuất — lá không có chi nào trong ba chi này
    const koThay = quetNgay(1984, 3, 1, 300, (c) => c.tuTru.nien.chi === 'Tý' && !chi4(c).some((x) => x === 'Ngọ' || x === 'Tỵ' || x === 'Tuất'), 2); // giờ Sửu (giờ 12 luôn là giờ Ngọ)
    expect(koThay.tuTru.nien.chi).toBe('Tý');
    expect(dong(koThay, 'daiHao')).toEqual([]);
    expect(dong(koThay, 'tieuHao')).toEqual([]);
    expect(dong(koThay, 'phuTramSat')).toEqual([]);
    for (const t of dong(coHoi, 'daiHao').concat(dong(coHoi, 'tieuHao'), dong(coTy, 'phuTramSat'))) {
      expect(t.capDo).toBe('cổ thư + nguồn Việt (có chỗ lệch)');
      expect(t.bienThe?.length).toBeGreaterThan(100);
    }
    // đúng vị trí +6 / +5 của vòng 12 Thái Tuế Tử Bình (tính từ chi tuổi)
    expect(thaiTueLuuNien('Tỵ', 'Hợi').saoNam?.khoangCach).toBe(6);
    expect(thaiTueLuuNien('Tỵ', 'Tuất').saoNam?.khoangCach).toBe(5);
  });

  it('mọi dòng thần sát mới đều có trụChua hợp lệ và moTa có đủ thông tin', () => {
    const moi = ['loiTinhSat', 'thienDoSat', 'achMoSat', 'loaiTaiSat', 'taiHoiSat', 'tamCongSat', 'khoDauQuy', 'khoDauTai', 'moSat', 'phanAn', 'thienHoaSat', 'duSat'];
    for (const id of moi) {
      for (const t of dong(chart(1990, 1, 1, 18), id).concat(dong(chart(1990, 1, 1, 14), id))) {
        expect(t.moTa.length, id).toBeGreaterThan(20);
        expect(t.capDo, id).toBe('chỉ cổ thư');
        expect(t.bienThe?.length, id).toBeGreaterThan(20);
      }
    }
  });
});

describe('Thần sát — cổ thư bổ sung sau rà soát nguồn (27/12/2026)', () => {
  const ds = Object.values((THAN_SAT as { thanSat: Record<string, any> }).thanSat);
  it('Thiên Khôi / Thiên Việt: bảng trùng口诀 安天魁天钺诀 《紫微斗數全書》卷二 (10/10 can); so với Thiên Ất Quý Nhân khớp 8/10 can (lệch Bính, Đinh)', () => {
    const kv = ds.find((x) => x.id === 'thienKhoiThienViet')!;
    expect(kv.nguon.capDo).toBe('cổ thư + nguồn Việt (khớp)');
    const ct = kv.nguon.coThu!;
    const trich = ct.slice(ct.indexOf('「') + 1, ct.indexOf('」'));
    const q2 = readFileSync(new URL('../../../docs/tham-khao/raw/tu-vi-co-thu/zi-wei-dou-shu-quan-shu-juan-2.wiki.txt', import.meta.url), 'utf8');
    expect(trich.length).toBeGreaterThan(30);
    const gon = (x: string) => x.replace(/'''/g, '').replace(/\s+/g, ''); // bỏ markup đậm của wiki + khoảng trắng (như script rà soát)
    expect(gon(q2)).toContain(gon(trich)); // nguyên văn bản thảo đã tải
    expect(trich).toContain('甲戊庚牛羊，乙己鼠猴乡，六辛逢虎马，壬癸免蛇藏，丙丁猪狗位，此是贵人方。');
    const bang = kv.quyTac.bang as Record<string, string[]>;
    const mong = { Giáp: 'Sửu Mùi', Mậu: 'Sửu Mùi', Canh: 'Sửu Mùi', Ất: 'Tý Thân', Kỷ: 'Tý Thân', Tân: 'Dần Ngọ', Nhâm: 'Mão Tỵ', Quý: 'Mão Tỵ', Bính: 'Tuất Hợi', Đinh: 'Tuất Hợi' } as Record<string, string>;
    const gore = (ds_: string[]) => [...ds_].sort().join(' ');
    for (const [can, chi] of Object.entries(mong)) expect(gore(bang[can]!), can).toBe(gore(chi.split(' ')));
    const at = ds.find((x) => x.id === 'thienAtQuyNhan')!.quyTac.bang as Record<string, string[]>;
    const lech = Object.keys(bang).filter((c) => [...bang[c]!].sort().join(' ') !== [...at[c]!].sort().join(' '));
    expect(lech.sort()).toEqual(['Bính', 'Đinh']);
    expect(kv.bienThe).toContain('khớp 8/10 can');
    expect(kv.bienThe).not.toContain('khớp hoàn toàn với cặp chi Thiên Ất Quý Nhân'); // ghi chú cũ sai đã được sửa
  });
});
