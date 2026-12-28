import { describe, it, expect } from 'vitest';
import {
  QUE_64,
  BAT_QUAI,
  queTheoSo,
  queTheoHao,
  queTheoTrigram,
  queTheoTen,
  queTheoKey,
  keyCuaQue,
  queTuCua,
  haoTuCua,
  haoTuTai,
  thoanTruyenCua,
  vanNgonCua,
  truyenDocLap,
  tuLieuQue,
  TEN_TRUYEN_DOC_LAP,
  type IdTruyenDocLap,
  type DoanTruyen,
} from '../src/kinh-dich';

describe('64 quẻ Kinh Dịch — tính toàn vẹn cấu trúc', () => {
  it('đủ 64 quẻ, số 1-64 không trùng', () => {
    expect(QUE_64.length).toBe(64);
    const cacSo = QUE_64.map((q) => q.so).sort((a, b) => a - b);
    expect(cacSo).toEqual(Array.from({ length: 64 }, (_, i) => i + 1));
  });

  it('mỗi cặp trigram dưới/trên xuất hiện đúng 1 lần (song ánh 64 quẻ)', () => {
    const cacCap = QUE_64.map((q) => `${q.trigramDuoi}|${q.trigramTren}`);
    expect(new Set(cacCap).size).toBe(64);
  });

  it('8 quẻ thuần đúng vị trí Văn Vương', () => {
    const thuần: Array<[number, string]> = [
      [1, 'Càn'], [2, 'Khôn'], [29, 'Khảm'], [30, 'Ly'],
      [51, 'Chấn'], [52, 'Cấn'], [57, 'Tốn'], [58, 'Đoài'],
    ];
    for (const [so, ten] of thuần) {
      const q = queTheoSo(so);
      expect(q.thuan).toBe(true);
      expect(q.trigramDuoi).toBe(ten);
      expect(q.trigramTren).toBe(ten);
      expect(q.tenDayDu).toBe(`Thuần ${ten}`);
      expect(q.nguHanh).toBe(BAT_QUAI.find((b) => b.ten === ten)!.nguHanh);
    }
  });

  it('bát quái: hào nhị phân và ngũ hành chuẩn', () => {
    const kyVong: Array<[string, string, number[], string]> = [
      ['Càn', 'Thiên', [1, 1, 1], 'Kim'],
      ['Khôn', 'Địa', [0, 0, 0], 'Thổ'],
      ['Chấn', 'Lôi', [1, 0, 0], 'Mộc'],
      ['Cấn', 'Sơn', [0, 0, 1], 'Thổ'],
      ['Ly', 'Hỏa', [1, 0, 1], 'Hỏa'],
      ['Khảm', 'Thủy', [0, 1, 0], 'Thủy'],
      ['Đoài', 'Trạch', [1, 1, 0], 'Kim'],
      ['Tốn', 'Phong', [0, 1, 1], 'Mộc'],
    ];
    for (const [ten, tuong, hao, hanh] of kyVong) {
      const q = BAT_QUAI.find((b) => b.ten === ten)!;
      expect(q.tuong).toBe(tuong);
      expect(q.hao).toEqual(hao);
      expect(q.nguHanh).toBe(hanh);
    }
  });

  it('hào quẻ thuần: Càn 6 hào dương, Khôn 6 hào âm', () => {
    expect(queTheoSo(1).hao).toEqual([1, 1, 1, 1, 1, 1]);
    expect(queTheoSo(2).hao).toEqual([0, 0, 0, 0, 0, 0]);
  });

  it('quẻ 63 Ký Tế = Ly dưới + Khảm trên → hào [1,0,1,0,1,0]; Vị Tế ngược lại', () => {
    const kyTe = queTheoSo(63);
    expect(kyTe.trigramDuoi).toBe('Ly');
    expect(kyTe.trigramTren).toBe('Khảm');
    expect(kyTe.hao).toEqual([1, 0, 1, 0, 1, 0]);
    expect(queTheoSo(64).hao).toEqual([0, 1, 0, 1, 0, 1]);
  });

  it('tra theo hào khớp tra theo số (khứ hồi)', () => {
    for (const so of [1, 3, 11, 27, 42, 63, 64]) {
      const q = queTheoSo(so);
      expect(queTheoHao(q.hao).so).toBe(so);
      expect(queTheoTrigram(q.trigramDuoi, q.trigramTren).so).toBe(so);
    }
  });

  it('tên đầy đủ: quẻ 3 = "Thủy Lôi Truân", quẻ 13 = "Thiên Hỏa Đồng Nhân"', () => {
    expect(queTheoSo(3).tenDayDu).toBe('Thủy Lôi Truân');
    expect(queTheoSo(13).tenDayDu).toBe('Thiên Hỏa Đồng Nhân');
    expect(queTheoSo(63).tenDayDu).toBe('Thủy Hỏa Ký Tế');
  });

  it('mọi quẻ có đại ý không rỗng; spot check số 1 và số 12', () => {
    for (const q of QUE_64) {
      expect(q.daiY.trim().length).toBeGreaterThan(2);
      expect(q.tenHan.length).toBeGreaterThan(0);
    }
    expect(queTheoSo(1).daiY).toContain('cương kiện');
    expect(queTheoSo(12).daiY).toContain('Bế tắc');
  });

  it('quẻ hỗn hợp không gán ngũ hành (tránh suy đoán)', () => {
    expect(queTheoSo(3).nguHanh).toBeNull();
    expect(queTheoSo(63).nguHanh).toBeNull();
  });

  it('tra theo tên hoạt động', () => {
    expect(queTheoTen('Ký Tế').so).toBe(63);
    expect(queTheoTen('Truân').tenHan).toBe('屯');
    expect(() => queTheoTen('Quẻ Không Tồn Tại')).toThrow();
  });
});

describe('Đối chiếu chéo HEXNAME/HEXKEY từ tài liệu user cung cấp (64/64)', () => {
  // Nguyên văn mảng trong docs/tham-khao/tu-binh-dinh-mui-2027.html (script, dòng HEXNAME/HEXKEY)
  const HEXNAME_VI = ['Càn vi Thiên','Khôn vi Địa','Thủy Lôi Truân','Sơn Thủy Mông','Thủy Thiên Cần','Thiên Thủy Tụng','Địa Thủy Sư','Thủy Địa Tỷ','Phong Thiên Tiểu Súc','Thiên Trạch Lý','Địa Thiên Thái','Thiên Địa Bĩ','Thiên Hỏa Đồng Nhân','Hỏa Thiên Đại Hữu','Địa Sơn Khiêm','Lôi Địa Dự','Trạch Lôi Tùy','Sơn Phong Cổ','Địa Trạch Lâm','Phong Địa Quan','Hỏa Lôi Phệ Hạp','Sơn Hỏa Bí','Sơn Địa Bác','Địa Lôi Phục','Thiên Lôi Vô Vọng','Sơn Thiên Đại Súc','Sơn Lôi Di','Trạch Phong Đại Quá','Khảm vi Thủy','Ly vi Hỏa','Trạch Sơn Hàm','Lôi Phong Hằng','Thiên Sơn Độn','Lôi Thiên Đại Tráng','Hỏa Địa Tấn','Địa Hỏa Minh Di','Phong Hỏa Gia Nhân','Hỏa Trạch Khuê','Thủy Sơn Kiển','Lôi Thủy Giải','Sơn Trạch Tổn','Phong Lôi Ích','Trạch Thiên Quải','Thiên Phong Cấu','Trạch Địa Tụ','Địa Phong Thăng','Trạch Thủy Khốn','Thủy Phong Tỉnh','Trạch Hỏa Cách','Hỏa Phong Đỉnh','Chấn vi Lôi','Cấn vi Sơn','Phong Sơn Tiệm','Lôi Trạch Quy Muội','Lôi Hỏa Phong','Hỏa Sơn Lữ','Tốn vi Phong','Đoài vi Trạch','Phong Thủy Hoán','Thủy Trạch Tiết','Phong Trạch Trung Phu','Lôi Sơn Tiểu Quá','Thủy Hỏa Ký Tế','Hỏa Thủy Vị Tế'];
  const HEXKEY = ['11','88','64','76','61','16','86','68','51','12','81','18','13','31','87','48','24','75','82','58','34','73','78','84','14','71','74','25','66','33','27','45','17','41','38','83','53','32','67','46','72','54','21','15','28','85','26','65','23','35','44','77','57','42','43','37','55','22','56','62','52','47','63','36'];

  it('mã Mai Hoa ↔ quẻ số ↔ tên quẻ khớp 64/64 với HEXNAME/HEXKEY của mẫu', () => {
    expect(HEXKEY.length).toBe(64);
    expect(HEXNAME_VI.length).toBe(64);
    // chuẩn hóa biến thể phiên âm đã biết: Quán/Quan (觀), Cần/Nhu (需), Tụy/Tụ (萃)
    const chuan = (ten: string) => ten.replaceAll('Quán', 'Quan').replaceAll('Cần', 'Nhu').replaceAll('Tụy', 'Tụ');
    HEXKEY.forEach((key, i) => {
      const q = queTheoKey(key);
      expect(q.so, `mã ${key}`).toBe(i + 1);
      // 8 quẻ thuần có biến thể tên (mẫu ghi "Càn vi Thiên", engine ghi "Thuần Càn" — cùng quẻ);
      // 56 quẻ hỗn hợp phải khớp tên đầy đủ (sau chuẩn hóa phiên âm)
      if (q.thuan) {
        expect(HEXNAME_VI[i], `mã ${key}`).toContain(q.ten);
      } else {
        expect(chuan(q.tenDayDu), `mã ${key}`).toBe(chuan(HEXNAME_VI[i]));
      }
      // khớp ngược: key tính từ hào của QUE_64 cũng phải ra đúng mã
      expect(keyCuaQue(q), `keyCuaQue quẻ ${q.so}`).toBe(key);
    });
  });

  it('ví dụ tài liệu: mã "31" → Hỏa Thiên Đại Hữu (quẻ 14)', () => {
    const q = queTheoKey('31');
    expect(q.so).toBe(14);
    expect(q.tenDayDu).toBe('Hỏa Thiên Đại Hữu');
  });
});

describe('Quẻ từ + đại tượng (nguyên văn Wikisource 周易 + bản dịch tham khảo)', () => {
  it('đủ 64 quẻ, cả quẻ từ lẫn đại tượng không rỗng', () => {
    for (const q of QUE_64) {
      const qt = queTuCua(q);
      expect(qt.queTuHan.length).toBeGreaterThan(3);
      expect(qt.queTu.length).toBeGreaterThan(5);
      expect(qt.daiTuongHan).toMatch(/^[\u4e00-\u9fff]/); // bắt đầu bằng chữ Hán
      expect(qt.daiTuong.length).toBeGreaterThan(8);
    }
  });

  it('spot check: quẻ 1 Càn và quẻ 14 Đại Hữu khớp nguyên văn Wikisource', () => {
    const q1 = queTuCua(queTheoSo(1));
    expect(q1.queTuHan).toContain('元亨');
    expect(q1.queTuHan).toContain('利貞');
    expect(q1.daiTuongHan).toContain('自強不息');
    const q14 = queTuCua(queTheoSo(14));
    expect(q14.queTuHan).toBe('大有：元亨。');
    expect(q14.daiTuongHan).toContain('遏惡揚善');
  });

  it('quẻ 63 Ký Tế giữ nguyên cảnh báo cổ "初吉終亂"', () => {
    const q63 = queTuCua(queTheoSo(63));
    expect(q63.queTuHan).toContain('初吉終亂');
    // bản dịch tham khảo đã hiệu đính (27/12/2026): thuật ngữ 吉 = cát
    expect(q63.queTu).toMatch(/[Đđ]ầu cát, cuối cùng loạn/);
  });
});

describe('Hào từ — 64 quẻ / 386 câu (nguyên văn Wikisource + bản dịch tham khảo)', () => {
  it('đủ 386 câu = 384 hào + 用九 + 用六', () => {
    const tong = QUE_64.reduce((s, q) => s + haoTuCua(q).length, 0);
    expect(tong).toBe(386);
    expect(haoTuCua(queTheoSo(1)).length).toBe(7); // 6 hào + 用九
    expect(haoTuCua(queTheoSo(2)).length).toBe(7); // 6 hào + 用六
  });

  it('mỗi câu có label/hán/việt không rỗng; label đúng luật 初- số - 上', () => {
    for (const q of QUE_64) {
      for (const h of haoTuCua(q)) {
        expect(h.label.length).toBeGreaterThan(1);
        expect(h.han.length).toBeGreaterThan(1);
        expect(h.viet.length).toBeGreaterThan(3);
      }
    }
    // quẻ 1: hào 5 = 九五, quẻ 2: hào 1 = 初六, quẻ 63: hào 6 = 上六
    expect(haoTuCua(queTheoSo(1))[4].label).toBe('九五');
    expect(haoTuCua(queTheoSo(2))[0].label).toBe('初六');
    expect(haoTuCua(queTheoSo(63))[5].label).toBe('上六');
  });

  it('haoTuTai trả đúng câu theo vị trí hào', () => {
    const q1 = queTheoSo(1);
    expect(haoTuTai(q1, 1).han).toContain('潛龍勿用');
    expect(haoTuTai(q1, 5).han).toContain('飛龍在天');
    const trungPhu = queTheoSo(61);
    expect(haoTuTai(trungPhu, 2).han).toContain('鳴鶴在陰');
  });
});

describe('Tiểu tượng — 386/386 câu nguyên văn Wikisource', () => {
  it('mọi hào có tiểu tượng không rỗng', () => {
    for (const q of QUE_64) {
      for (const h of haoTuCua(q)) {
        expect(h.tieuTuong?.length ?? 0, `quẻ ${q.so} ${h.label}`).toBeGreaterThan(4);
      }
    }
  });

  it('spot check quẻ 1 Càn: 初九 tiểu tượng "潛龍勿用，陽在下也"', () => {
    const l1 = haoTuCua(queTheoSo(1))[0];
    expect(l1.tieuTuong).toContain('潛龍勿用');
    expect(l1.tieuTuong).toContain('陽在下');
  });

  it('spot check quẻ 14 Đại Hữu: 六五 tiểu tượng có "信以發志"', () => {
    const l5 = haoTuCua(queTheoSo(14))[4];
    expect(l5.tieuTuong).toContain('信以發志');
  });
});

describe('Tra cứu trọn quẻ (tuLieuQue) — BE GET /api/kinh-dich/que và trang Kinh Dịch của Web', () => {
  it('64 quẻ đều có đủ quẻ từ, đại tượng, hào từ, thoán và nguồn Wikisource kèm revid', () => {
    for (let so = 1; so <= 64; so++) {
      const t = tuLieuQue(so);
      expect(t.que.so, `quẻ ${so}`).toBe(so);
      expect(t.queTu.queTuHan.length, `quẻ ${so}`).toBeGreaterThan(0);
      expect(t.queTu.daiTuongHan.length, `quẻ ${so}`).toBeGreaterThan(5);
      expect(t.hao.length, `quẻ ${so}`).toBe(so <= 2 ? 7 : 6);
      expect(t.hao.every((h) => h.viet && h.tieuTuong && h.tieuTuongViet), `quẻ ${so}`).toBe(true);
      expect(t.thoan.han.length, `quẻ ${so}`).toBeGreaterThan(0);
      expect(t.thoan.viet.filter(Boolean).length, `quẻ ${so}`).toBe(t.thoan.han.filter(Boolean).length);
      // tên trang Wikisource: 2 trang dùng chữ giản thể (无妄, 恒) — tra theo tenTrang của thoán, không ghép từ tenHan
      expect(t.nguon.trang, `quẻ ${so}`).toBe(t.thoan.tenTrang);
      expect(t.nguon.revid).toBeGreaterThan(0);
      expect(t.nguon.url).toContain('zh.wikisource.org');
    }
  });

  it('văn ngôn chỉ có ở quẻ 1 Càn và quẻ 2 Khôn', () => {
    expect(tuLieuQue(1).vanNgon?.han.length ?? 0).toBeGreaterThan(0);
    expect(tuLieuQue(2).vanNgon?.han.length ?? 0).toBeGreaterThan(0);
    for (let so = 3; so <= 64; so++) expect(tuLieuQue(so).vanNgon, `quẻ ${so}`).toBeNull();
  });

  it('quẻ ngoài 1-64 thì ném lỗi', () => {
    expect(() => tuLieuQue(0)).toThrow();
    expect(() => tuLieuQue(65)).toThrow();
    expect(() => tuLieuQue(1.5)).toThrow();
  });

  it('hai trang Wikisource dùng chữ giản thể (无妄, 恒) vẫn tra được nguồn', () => {
    expect(tuLieuQue(25).nguon.trang).toBe('周易/无妄');
    expect(tuLieuQue(32).nguon.trang).toBe('周易/恒');
    expect(tuLieuQue(25).nguon.revid).toBeGreaterThan(0);
  });
});

describe('Quy ước thuật ngữ phán đoán của bản dịch tham khảo: 吉 → "cát", 凶 → "hung" (user chốt 27/12/2026)', () => {
  /** Ngoại lệ: 吉 không phải lời phán đoán — 吉人 = "người lành" (Hệ Từ hạ) */
  const NGOAI_LE = ['將叛者其辭慚'];
  /** "cát"/"hung" đứng độc lập (không dính vào chữ khác), phân biệt cả chữ có dấu tiếng Việt */
  const coTu = (s: string, tu: string) => new RegExp(`(?<![\\p{L}\\p{N}])${tu}(?![\\p{L}\\p{N}])`, 'u').test(s);
  const cacCap: Array<[string, string, string]> = [];
  for (const q of QUE_64) {
    const qt = queTuCua(q);
    cacCap.push([`quẻ từ ${q.so}`, qt.queTuHan, qt.queTu], [`đại tượng ${q.so}`, qt.daiTuongHan, qt.daiTuong]);
    for (const h of haoTuCua(q)) {
      cacCap.push([`hào từ ${q.so} ${h.label}`, h.han, h.viet]);
      if (h.tieuTuong) cacCap.push([`tiểu tượng ${q.so} ${h.label}`, h.tieuTuong, h.tieuTuongViet ?? '']);
    }
  }
  const cacTruyen: Array<[string, DoanTruyen]> = [];
  for (const q of QUE_64) {
    cacTruyen.push([`thoán quẻ ${q.so}`, thoanTruyenCua(q)]);
    const vn = vanNgonCua(q);
    if (vn) cacTruyen.push([`văn ngôn quẻ ${q.so}`, vn]);
  }
  for (const id of Object.keys(TEN_TRUYEN_DOC_LAP) as IdTruyenDocLap[]) {
    truyenDocLap(id).forEach((c, i) => cacTruyen.push([`${id} chương ${i + 1}`, c]));
  }
  for (const [nhan, d] of cacTruyen) d.han.forEach((h, i) => cacCap.push([`${nhan} dòng ${i}`, h, d.viet[i] ?? '']));
  const duocKiem = cacCap.filter(([, han]) => han && !NGOAI_LE.some((x) => han.startsWith(x)));

  it('phép kiểm phủ toàn bộ bản dịch: ≥ 280 chữ 吉 và ≥ 110 chữ 凶', () => {
    const dem = (chu: string) => duocKiem.reduce((s, [, han]) => s + han.split(chu).length - 1, 0);
    expect(dem('吉')).toBeGreaterThanOrEqual(280);
    expect(dem('凶')).toBeGreaterThanOrEqual(110);
  });

  it('mọi dòng có 吉 đều được dịch chứa "cát" (không dùng "tốt")', () => {
    const lech = duocKiem.filter(([nhan, han, viet]) => han.includes('吉') && !coTu(viet, 'cát')).map(([nhan]) => nhan);
    expect(lech, `dòng có 吉 nhưng thiếu "cát": ${lech.join(', ')}`).toEqual([]);
  });

  it('mọi dòng có 凶 đều được dịch chứa "hung" (không dùng "xấu", "mang họa")', () => {
    const lech = duocKiem.filter(([nhan, han, viet]) => han.includes('凶') && !coTu(viet, 'hung')).map(([nhan]) => nhan);
    expect(lech, `dòng có 凶 nhưng thiếu "hung": ${lech.join(', ')}`).toEqual([]);
  });

  it('12 dòng đã sửa ngày 27/12/2026 giữ đúng quy ước', () => {
    const tt = (so: number, label: string) => haoTuCua(queTheoSo(so)).find((h) => h.label === label)!;
    expect(tt(2, '六五').tieuTuongViet).toContain('đại cát'); // 黃裳元吉
    expect(tt(14, '上九').tieuTuongViet).toContain('được cát'); // 大有上吉
    expect(tt(42, '六三').viet).toContain('việc hung'); // 益之用凶事
    expect(tt(62, '初六').tieuTuongViet).toMatch(/mà hung/); // 飛鳥以凶
    expect(tt(63, '九五').tieuTuongViet).toContain('cát lớn đến'); // 吉大來也
  });
});
