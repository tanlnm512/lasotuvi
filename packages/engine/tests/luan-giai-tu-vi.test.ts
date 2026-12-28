import { describe, it, expect } from 'vitest';
import { buildLaSoTuVi } from '../src/engine';
import { buildLuanGiaiTuVi, TU_VI_LUAN } from '../src/engine/luan-giai-tu-vi';
import type { DoanTuVi, LuanGiaiTuVi } from '../src/engine/types';

// Lá mẫu (hợp đồng §6): Mệnh@Ngọ (Vũ Khúc, Thiên Phủ, Hỏa Tinh) … Huynh Đệ@Tỵ; đại hạn 1 = Mệnh 3–12 tuổi 1992–2001
const lsv = buildLaSoTuVi({
  calendar: 'duong',
  date: { year: 1990, month: 12, day: 5 },
  hour: 10,
  minute: 30,
  gender: 'nam',
  tz: 7,
});

const kq = buildLuanGiaiTuVi(lsv);
const kq2027 = buildLuanGiaiTuVi(lsv, [2027]);

/** Gom mọi đoạn của một kết quả thành một danh sách để kiểm cấu trúc chung */
function tatCaDoan(x: LuanGiaiTuVi): Array<{ moTa: string; d: DoanTuVi }> {
  const ds: Array<{ moTa: string; d: DoanTuVi }> = [];
  for (const c of x.cacCung) for (const d of c.doan) ds.push({ moTa: `cung ${c.tenCung} (${c.chi})`, d });
  for (const h of x.daiHan) for (const d of h.doan) ds.push({ moTa: `đại hạn ${h.chiSo} (${h.tenCung})`, d });
  for (const d of x.luanHanChung) ds.push({ moTa: 'luận hạn chung', d });
  for (const n of x.luuNien) for (const d of n.doan) ds.push({ moTa: `lưu niên ${n.nam} (${n.canChi})`, d });
  for (const d of x.luanNienChung) ds.push({ moTa: 'luận lưu niên chung', d });
  for (const d of x.doiChieuTenSao) ds.push({ moTa: 'đối chiếu tên sao', d });
  return ds;
}

describe('Cấu trúc 12 cung × 12 đại hạn', () => {
  it('(a) 12 cung, 12 hạn, đúng thứ tự lsv.cung12 / lsv.daiHan', () => {
    expect(kq.cacCung.length).toBe(12);
    expect(kq.daiHan.length).toBe(12);
    // lá mẫu: Mệnh@Ngọ (Vũ Khúc, Thiên Phủ, Hỏa Tinh) … Huynh Đệ@Tỵ
    expect(kq.cacCung.map((c) => `${c.tenCung}@${c.chi}`)).toEqual([
      'Mệnh@Ngọ',
      'Phụ Mẫu@Mùi',
      'Phúc Đức@Thân',
      'Điền Trạch@Dậu',
      'Quan Lộc@Tuất',
      'Nô Bộc@Hợi',
      'Thiên Di@Tý',
      'Tật Ách@Sửu',
      'Tài Bạch@Dần',
      'Tử Tức@Mão',
      'Phu Thê@Thìn',
      'Huynh Đệ@Tỵ',
    ]);
    expect(kq.cacCung.map((c) => `${c.tenCung}@${c.chi}`)).toEqual(
      lsv.cung12.map((c) => `${c.tenCung}@${c.chi}`)
    );
    expect(kq.daiHan.map((h) => h.chiSo)).toEqual(lsv.daiHan.map((h) => h.chiSo));
    expect(kq.daiHan.map((h) => `${h.tenCung}@${h.chiCung}`)).toEqual(
      lsv.daiHan.map((h) => `${h.tenCung}@${h.chiCung}`)
    );
  });

  it('hạn 1 tại cung Mệnh 3–12 tuổi (1992–2001)', () => {
    const h1 = kq.daiHan[0];
    expect(h1.chiSo).toBe(1);
    expect(h1.tenCung).toBe('Mệnh');
    expect(h1.chiCung).toBe('Ngọ');
    expect(h1.tuoiBatDau).toBe(3);
    expect(h1.tuoiKetThuc).toBe(12);
    expect(h1.namBatDau).toBe(1992);
    expect(h1.namKetThuc).toBe(2001);
  });

  it('quyUoc copy nguyên văn từ TU_VI_LUAN.quyUoc', () => {
    expect(kq.quyUoc).toEqual(TU_VI_LUAN.quyUoc);
  });

  it('đối chiếu tên sao đúng mục l_an_khong (chuDe dùng tiêu đề tiếng Việt tenViet)', () => {
    expect(kq.doiChieuTenSao.length).toBe(1);
    expect(kq.doiChieuTenSao[0].id).toBe('l_an_khong');
    expect(kq.doiChieuTenSao[0].chuDe).toContain(TU_VI_LUAN.doan['l_an_khong'].tenViet ?? TU_VI_LUAN.doan['l_an_khong'].ten);
  });

  it('luận hạn chung + luận lưu niên chung đúng các id quy ước, chuDe = tiêu đề tiếng Việt của mục', () => {
    expect(kq.luanHanChung.map((d) => d.id)).toEqual(['l_dai_han', 'l_nhi_han', 'l_nam_bac_dau']);
    expect(kq.luanNienChung.map((d) => d.id)).toEqual([
      'l_luu_nien',
      'l_duong_da_diep_binh',
      'l_that_sat_trung_phung',
      'l_ky_cat_ke_2',
      'm_van_岁君',
      'm_van_斗君',
    ]);
    for (const d of [...kq.luanHanChung, ...kq.luanNienChung]) {
      expect(d.chuDe).toBe(TU_VI_LUAN.doan[d.id].tenViet ?? TU_VI_LUAN.doan[d.id].ten);
    }
  });
});

describe('Mọi đoạn hợp lệ theo data', () => {
  it('(b) id có trong TU_VI_LUAN.doan, vanBan === dich, trich không rỗng, chuDe không còn {, nguon có revid', () => {
    const ds = [...tatCaDoan(kq), ...tatCaDoan(kq2027)];
    expect(ds.length).toBeGreaterThan(0);
    for (const { moTa, d } of ds) {
      const goc = TU_VI_LUAN.doan[d.id];
      expect(goc, `${moTa}: id ${d.id} không có trong TU_VI_LUAN.doan`).toBeDefined();
      expect(d.vanBan, `${moTa}: ${d.id}`).toBe(goc!.dich);
      expect(d.trich.length, `${moTa}: ${d.id} — trich rỗng`).toBeGreaterThan(0);
      expect(d.chuDe, `${moTa}: ${d.id} — chuDe còn placeholder {`).not.toContain('{');
      expect(d.chuDe).not.toContain('}');
      expect(d.nguon.includes('revid'), `${moTa}: ${d.id} — nguon thiếu revid`).toBe(true);
      expect(d.nhom).toBe(goc!.nhom);
      expect(d.dong).toBe(goc!.dong);
    }
  });

  it('(f) dieuKien chỉ xuất hiện ở nhóm C — và nhóm C nào cũng có đối chiếu', () => {
    for (const { moTa, d } of [...tatCaDoan(kq), ...tatCaDoan(kq2027)]) {
      if (d.nhom === 'C') {
        expect(Array.isArray(d.dieuKien), `${moTa}: ${d.id} nhóm C thiếu dieuKien`).toBe(true);
      } else {
        expect(d.dieuKien, `${moTa}: ${d.id} nhóm ${d.nhom} có dieuKien`).toBeUndefined();
      }
    }
  });
});

describe('Cung Mệnh', () => {
  const menh = kq.cacCung.find((c) => c.laMenh)!;

  it('(c) có m_van_武曲, m_van_天府 và một đoạn M.chi của 武曲 có chiNhom chứa 午; không có m_nu_*', () => {
    const ids = menh.doan.map((d) => d.id);
    expect(menh.chi).toBe('Ngọ');
    expect(ids).toContain('m_van_武曲');
    expect(ids).toContain('m_van_天府');
    const doanChi = menh.doan.filter(
      (d) => TU_VI_LUAN.doan[d.id]?.nhom === 'M.chi' && TU_VI_LUAN.doan[d.id]?.sao.includes('武曲')
    );
    expect(doanChi.length).toBeGreaterThan(0);
    expect(doanChi.some((d) => (TU_VI_LUAN.doan[d.id]?.chiNhom ?? []).includes('午'))).toBe(true);
    // giới tính nam → không lấy đoạn nữ mệnh
    const idsMoi = [...tatCaDoan(kq).map((x) => x.d.id)];
    expect(idsMoi.some((id) => id.startsWith('m_nu_'))).toBe(false);
  });

  it('laMenh/laThan đúng Mệnh và Thân của lá số', () => {
    expect(menh.chi).toBe(lsv.menhCung.chi);
    const cungThan = kq.cacCung.find((c) => c.laThan);
    expect(cungThan !== undefined && cungThan.chi === lsv.thanCung.chi).toBe(true);
  });

  it('sao của cung Mệnh đúng shape SaoOLuanGiai (Vũ Khúc, Thiên Phủ, Hỏa Tinh)', () => {
    const ten = menh.sao.map((s) => s.ten);
    expect(ten).toContain('Vũ Khúc');
    expect(ten).toContain('Thiên Phủ');
    expect(ten).toContain('Hỏa Tinh');
    for (const s of menh.sao) {
      expect(typeof s.ten).toBe('string');
      expect(typeof s.nhom).toBe('string');
      expect(s.tenHan === null || typeof s.tenHan === 'string').toBe(true);
      expect(s.doSang === null || typeof s.doSang === 'string').toBe(true);
      expect(s.hoa === null || typeof s.hoa === 'string').toBe(true);
    }
  });
});

describe('11 cung còn lại', () => {
  it('(d) cung Tật Ách có c_Tật Ách_左辅 và c_Tật Ách_右弼', () => {
    const ta = kq.cacCung.find((c) => c.tenCung === 'Tật Ách')!;
    const ids = ta.doan.map((d) => d.id);
    expect(ids).toContain('c_Tật Ách_左辅');
    expect(ids).toContain('c_Tật Ách_右弼');
  });

  it('(e) cung Tài Bạch có c_Tài Bạch_廉贞', () => {
    const tb = kq.cacCung.find((c) => c.tenCung === 'Tài Bạch')!;
    expect(tb.doan.map((d) => d.id)).toContain('c_Tài Bạch_廉贞');
  });

  it('đoạn C.chung đứng sau các đoạn C trong cùng cung', () => {
    for (const c of kq.cacCung) {
      const nhom = c.doan.map((d) => TU_VI_LUAN.doan[d.id].nhom);
      const iChungCuoi = nhom.lastIndexOf('C.chung');
      const iC = nhom.indexOf('C');
      if (iChungCuoi >= 0 && iC >= 0) expect(iC, `cung ${c.tenCung}`).toBeLessThan(iChungCuoi);
    }
  });
});

describe('Đại hạn', () => {
  it('(g) hạn 1 (cung Mệnh) có m_han_武曲 và m_han_天府', () => {
    const ids = kq.daiHan[0].doan.map((d) => d.id);
    expect(ids).toContain('m_han_武曲');
    expect(ids).toContain('m_han_天府');
  });

  it('mỗi hạn có sao của đúng cung hạn', () => {
    for (const h of kq.daiHan) {
      const cung = lsv.cung12.find((c) => c.tenCung === h.tenCung)!;
      expect(h.sao.map((s) => s.ten)).toEqual(cung.saoTatCa.map((s) => s.ten));
    }
  });
});

describe('Lưu niên 2027', () => {
  it('(h) 2027 = Đinh Mùi tới cung Phụ Mẫu, có m_han_太阳/m_han_太阴 và một đoạn L.kyCat có chiTuoi chứa 午', () => {
    expect(kq2027.luuNien.length).toBe(1);
    const n = kq2027.luuNien[0];
    expect(n.nam).toBe(2027);
    expect(n.canChi).toBe('Đinh Mùi');
    expect(n.tenCung).toBe('Phụ Mẫu');
    expect(n.chiCung).toBe('Mùi');
    expect(n.tuoi).toBe(n.nam - lsv.namAmSinh + 1);
    const ids = n.doan.map((d) => d.id);
    expect(ids).toContain('m_han_太阳');
    expect(ids).toContain('m_han_太阴');
    const kyCat = n.doan.filter((d) => TU_VI_LUAN.doan[d.id]?.nhom === 'L.kyCat');
    expect(kyCat.length).toBeGreaterThan(0);
    expect(kyCat.some((d) => (TU_VI_LUAN.doan[d.id]?.chiTuoi ?? []).includes('午'))).toBe(true);
  });

  it('không truyền cacNam thì luuNien rỗng', () => {
    expect(kq.luuNien.length).toBe(0);
  });

  it('cacNam trùng và không theo thứ tự vẫn cho 1 năm, tăng dần, bỏ trùng', () => {
    const x = buildLuanGiaiTuVi(lsv, [2030, 2027, 2030]);
    expect(x.luuNien.map((n) => n.nam)).toEqual([2027, 2030]);
  });
});

it('(i) hàm thuần — gọi 2 lần cho kết quả JSON bằng nhau', () => {
  expect(JSON.stringify(buildLuanGiaiTuVi(lsv, [2027]))).toBe(
    JSON.stringify(buildLuanGiaiTuVi(lsv, [2027]))
  );
});
