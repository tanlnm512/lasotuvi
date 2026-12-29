/**
 * Luận giải Tử Vi — BỘ KIỂM ĐỘC LẬP của phiên chính (GLM-5.4), viết tay từ dữ liệu cổ thư + hợp đồng,
 * KHÔNG nhìn code engine. Lá mẫu: 1990-12-05 10:30 nam →
 *   Mệnh@Ngọ: Vũ Khúc (hóa Quyền), Thiên Phủ, Hỏa Tinh, Địa Không, Thiên Hình (+ sao không có câu trong 《全書》);
 *   Phụ Mẫu@Mùi: Thái Dương (hóa Lộc), Thái Âm (hóa Khoa), Thiên Việt, Đà La;  Quan Lộc@Tuất: Tử Vi, Thiên Tướng, Linh Tinh, Thiên Diêu;
 *   Điền Trạch@Dậu: Thiên Cơ, Cự Môn, Văn Khúc, Kình Dương;  Tật Ách@Sửu: Tả Phụ, Hữu Bật, Thiên Khôi, Thiên Sứ;  hạn 1 = Mệnh 3–12 tuổi.
 */
import { describe, it, expect } from 'vitest';
import { buildLaSoTuVi, buildLuanGiaiTuVi, TU_VI_LUAN, type DoanTuVi } from '../src/engine';
import { cumSauDongTu } from '../src/engine/luan-giai-tu-vi';

const lsv = buildLaSoTuVi({ calendar: 'duong', date: { year: 1990, month: 12, day: 5 }, hour: 10, minute: 30, gender: 'nam', tz: 7 });
const kq = buildLuanGiaiTuVi(lsv, [2027]);
const ids = (ds: DoanTuVi[]): string[] => ds.map((d) => d.id);
const cung = (ten: string) => kq.cacCung.find((c) => c.tenCung === ten)!;
const HAN = /[\u4e00-\u9fff]/;

describe('Luận giải Tử Vi — cấu trúc chung', () => {
  it('12 cung đúng thứ tự lá số, 12 hạn, các khối chung đủ id', () => {
    expect(kq.cacCung.map((c) => c.tenCung)).toEqual(lsv.cung12.map((c) => c.tenCung));
    expect(kq.cacCung.map((c) => c.chi)).toEqual(lsv.cung12.map((c) => c.chi));
    expect(kq.daiHan.map((h) => h.chiSo)).toEqual(lsv.daiHan.map((h) => h.chiSo));
    expect(ids(kq.doiChieuTenSao)).toEqual(['l_an_khong']);
    expect(ids(kq.luanHanChung)).toEqual(['l_dai_han', 'l_nhi_han', 'l_nam_bac_dau']);
    expect(ids(kq.luanNienChung)).toEqual([
      'l_luu_nien', 'l_duong_da_diep_binh', 'l_that_sat_trung_phung', 'l_ky_cat_ke_2', 'm_van_岁君', 'm_van_斗君',
    ]);
    expect(kq.quyUoc).toEqual(TU_VI_LUAN.quyUoc);
  });

  it('data chính thức: mọi đoạn có bản dịch, bản dịch không còn chữ Hán ngoài ngoặc vuông chú thích', () => {
    expect(TU_VI_LUAN.provisional).toBe(false);
    expect(Object.keys(TU_VI_LUAN.doan)).toHaveLength(550);
    for (const [id, d] of Object.entries(TU_VI_LUAN.doan)) {
      expect(d.dich.trim(), id).not.toBe('');
      expect(d.trich, id).not.toBe('');
      expect(HAN.test(d.dich.replace(/\[[^\]]*\]/g, '')), id).toBe(false);
      expect(d.sha256, id).toMatch(/^[0-9a-f]{64}$/);
    }
  });

  it('mọi đoạn trả về: id có trong data, vanBan = dich, trich = nguyên văn, chuDe đã điền đủ, nguồn có revid', () => {
    const tatCa = [
      ...kq.doiChieuTenSao, ...kq.luanHanChung, ...kq.luanNienChung,
      ...kq.cacCung.flatMap((c) => c.doan), ...kq.daiHan.flatMap((h) => h.doan), ...kq.luuNien.flatMap((n) => n.doan),
    ];
    expect(tatCa.length).toBeGreaterThan(90);
    for (const d of tatCa) {
      const goc = TU_VI_LUAN.doan[d.id];
      expect(goc, d.id).toBeDefined();
      expect(d.vanBan, d.id).toBe(goc.dich);
      expect(d.trich, d.id).toBe(goc.trich);
      expect(d.chuDe, d.id).not.toMatch(/[{}]/);
      expect(d.chuDe.length, d.id).toBeGreaterThan(5);
      expect(d.nguon, d.id).toContain('revid');
      expect(d.dong, d.id).toBe(goc.dong);
      expect(d.nhom, d.id).toBe(goc.nhom);
    }
    // không đoạn nào bị lặp trong cùng một danh sách
    for (const ds of [kq.cacCung.flatMap((c) => ids(c.doan)), ...kq.daiHan.map((h) => ids(h.doan)), ...kq.luuNien.map((n) => ids(n.doan))]) {
      expect(new Set(ds).size).toBe(ds.length);
    }
  });

  it('tiêu đề các mục luận hạn / luận lưu niên / đối chiếu tên sao là tiếng Việt (đã điền tenViet)', () => {
    for (const d of [...kq.luanHanChung, ...kq.luanNienChung]) {
      expect(HAN.test(d.chuDe), d.id).toBe(false);
      expect(d.chuDe.length).toBeGreaterThan(5);
    }
    expect(kq.luanHanChung[0].chuDe).toBe('Luận đại hạn mười năm họa phúc thế nào');
    expect(kq.luanNienChung[0].chuDe).toBe('Luận lưu niên Thái Tuế cát hung tinh sát');
    expect(kq.luanNienChung[4].chuDe).toContain('Thái Tuế lưu niên');
    expect(kq.doiChieuTenSao[0].chuDe).toContain('Địa Không, Địa Kiếp');
  });

  it('dieuKien chỉ xuất hiện ở đoạn nhóm C (đoạn "sao ở cung")', () => {
    for (const c of kq.cacCung) {
      for (const d of c.doan) {
        if (d.nhom === 'C') expect(Array.isArray(d.dieuKien), d.id).toBe(true);
        else expect(d.dieuKien, d.id).toBeUndefined();
      }
    }
    for (const ds of [kq.daiHan.flatMap((h) => h.doan), kq.luuNien.flatMap((n) => n.doan), ...kq.cacCung.filter((c) => c.laMenh).map((c) => c.doan)]) {
      for (const d of ds) expect(d.dieuKien, d.id).toBeUndefined();
    }
  });

  it('thuần: gọi 2 lần cho cùng lá số → kết quả giống hệt; không truyền năm → luuNien rỗng', () => {
    expect(JSON.stringify(buildLuanGiaiTuVi(lsv, [2027]))).toBe(JSON.stringify(kq));
    expect(buildLuanGiaiTuVi(lsv).luuNien).toEqual([]);
  });
});

describe('Cung Mệnh — kỳ vọng suy tay từ bảng cổ thư', () => {
  const m = cung('Mệnh');

  it('sao tại Mệnh giữ đủ dữ kiện của lá số', () => {
    expect(m.laMenh).toBe(true);
    expect(m.chi).toBe('Ngọ');
    expect(m.sao.map((s) => s.ten)).toEqual(lsv.cung12.find((c) => c.tenCung === 'Mệnh')!.saoTatCa.map((s) => s.ten));
    const vk = m.sao.find((s) => s.ten === 'Vũ Khúc')!;
    expect(vk.hoa).toBe('Quyền');
    expect(vk.doSang).toBe('Vượng');
  });

  it('từng sao có khóa: văn Mệnh → câu nhóm chi containing Ngọ → quyết nam mệnh → hỏi đáp; sao mang hóa lấy thêm bài của hóa', () => {
    expect(ids(m.doan)).toEqual([
      // Vũ Khúc
      'm_van_武曲', 'm_chi_武曲_1', 'm_nam_武曲', 'h_04_武曲',
      // Vũ Khúc mang Hóa Quyền → các bài 化权
      'm_van_化权', 'm_nam_化权', 'h_24_化权',
      // Thiên Phủ
      'm_van_天府', 'm_chi_天府_1', 'm_nam_天府', 'h_07_天府',
      // Hỏa Tinh (h_32 là bài tổng luận bốn sao Kình, Đà, Hỏa, Linh)
      'm_van_火星', 'h_30_火星_1', 'h_30_火星_2', 'h_32_擎羊_陀罗',
      // Địa Không (天空) — h_33 là bài hỏi 天空地劫
      'm_van_天空', 'm_menh_天空', 'h_33_地劫',
      // Thiên Hình (天刑) chỉ có bài hỏi–đáp
      'h_35_天刑_1', 'h_35_天刑_2',
    ]);
    const theoId = Object.fromEntries(m.doan.map((d) => [d.id, d]));
    expect(TU_VI_LUAN.doan['m_chi_武曲_1'].chiNhom).toEqual(['子', '午']);
    expect(theoId['m_chi_武曲_1'].chuDe).toContain('Sao Vũ Khúc (武曲) ở Mệnh Ngọ');
    expect(theoId['m_van_武曲'].chuDe).toContain('cung Mệnh (Ngọ)');
    expect(theoId['m_nam_武曲'].chuDe).toContain('Nam mệnh có Vũ Khúc ở Mệnh');
    expect(theoId['h_04_武曲'].chuDe).toContain('Hỏi Vũ Khúc chủ điều gì?');
    expect(theoId['m_van_化权'].chuDe).toContain('Sao Vũ Khúc (hóa Quyền) (化权) ở cung Mệnh (Ngọ)');
    expect(theoId['h_24_化权'].chuDe).toContain('Hỏi Hóa Quyền chủ điều gì?');
    expect(theoId['m_van_天空'].chuDe).toContain('Sao Địa Không (天空)');
    expect(theoId['h_33_地劫'].chuDe).toContain('Hỏi Địa Không, Địa Kiếp chủ điều gì?');
  });

  it('nữ mệnh → lấy bài quyết nữ mệnh thay bài quyết nam mệnh', () => {
    const nu = buildLaSoTuVi({ calendar: 'duong', date: { year: 1990, month: 12, day: 5 }, hour: 10, minute: 30, gender: 'nu', tz: 7 });
    const menhNu = buildLuanGiaiTuVi(nu).cacCung.find((c) => c.laMenh)!;
    const ds = ids(menhNu.doan);
    expect(ds).toContain('m_nu_武曲');
    expect(ds).toContain('m_nu_化权');
    expect(ds.some((x) => x.startsWith('m_nam_'))).toBe(false);
    expect(menhNu.doan.find((d) => d.id === 'm_nu_武曲')!.chuDe).toContain('Nữ mệnh có Vũ Khúc');
  });
});

describe('Các cung khác — kỳ vọng suy tay', () => {
  it('Tật Ách (Tả Phụ, Hữu Bật; không có sát): dòng của hai sao rồi câu chung của cung; vế thêm sát đều không áp', () => {
    const c = cung('Tật Ách');
    expect(c.laMenh).toBe(false);
    expect(ids(c.doan)).toEqual(['c_Tật Ách_左辅', 'c_Tật Ách_右弼', 'c_Tật Ách_chung_1']);
    const dk = c.doan[0].dieuKien!;
    // đợt 13: regex độ sáng thêm 平和 → câu 左辅独守平和 có thêm vế độ sáng (trước đây bị sót)
    expect(dk).toHaveLength(4);
    expect(dk.slice(0, 3).every((x) => x.endsWith('→ không áp'))).toBe(true);
    expect(dk.slice(0, 3).map((x) => x.match(/「([^…]*)…」/)![1])).toEqual(['见羊陀', '见火铃', '见空劫']);
    expect(dk[2]).toContain('Địa Không + Địa Kiếp');
    expect(dk[3]).toContain('vế độ sáng 「平和」');
    expect(c.doan[0].chuDe).toContain('cung Tật Ách (Sửu)');
  });

  it('Quan Lộc (Tử Vi, Thiên Tướng, Linh Tinh): 3 dòng sao + 5 bài định cách; vế "cùng cung" và "thêm sát" đối chiếu đúng sao có mặt; có ghi độ sáng', () => {
    const c = cung('Quan Lộc');
    expect(ids(c.doan)).toEqual([
      'c_Quan Lộc_紫微', 'c_Quan Lộc_天相', 'c_Quan Lộc_铃星',
      'c_Quan Lộc_chung_1', 'c_Quan Lộc_chung_2', 'c_Quan Lộc_chung_3', 'c_Quan Lộc_chung_4', 'c_Quan Lộc_chung_5',
    ]);
    const tuVi = c.doan[0].dieuKien!;
    expect(tuVi.some((x) => x.startsWith('vế 「天府同…」') && x.includes('không có Thiên Phủ') && x.endsWith('không áp'))).toBe(true);
    expect(tuVi.some((x) => x.startsWith('vế 「加火铃…」') && x.includes('cung có Linh Tinh') && x.endsWith('áp được'))).toBe(true);
    expect(tuVi.some((x) => x.startsWith('vế 「加羊陀…」') && x.endsWith('không áp'))).toBe(true);
    expect(tuVi.some((x) => x.startsWith('vế 「遇左右…」') && x.includes('Tả Phụ + Hữu Bật'))).toBe(true);
    expect(tuVi.some((x) => x.startsWith('vế độ sáng') && x.includes('độ sáng Tử Vi tại cung: Đắc'))).toBe(true);
    const tuong = c.doan[1].dieuKien!;
    expect(tuong.some((x) => x.startsWith('vế 「紫微同…」') && x.endsWith('áp được'))).toBe(true);
    expect(tuong.some((x) => x.startsWith('vế 「廉贞同…」') && x.includes('không có Liêm Trinh'))).toBe(true);
  });

  it('Điền Trạch (Cự Môn cùng Kình Dương): vế 加羊陀 áp được, vế 加火铃 / 加空劫 không áp', () => {
    const cuMon = cung('Điền Trạch').doan.find((d) => d.id === 'c_Điền Trạch_巨门')!;
    const dk = cuMon.dieuKien!;
    expect(dk.some((x) => x.startsWith('vế 「加羊陀…」') && x.includes('cung có Kình Dương') && x.endsWith('áp được'))).toBe(true);
    expect(dk.some((x) => x.startsWith('vế 「加火铃…」') && x.endsWith('không áp'))).toBe(true);
    expect(dk.some((x) => x.startsWith('vế 「加空劫…」') && x.endsWith('không áp'))).toBe(true);
  });

  it('vế PHỦ ĐỊNH: "太阳同无四杀父母双全" — cung Phụ Mẫu có Đà La nên vế "không có tứ sát" KHÔNG áp', () => {
    const thaiAm = cung('Phụ Mẫu').doan.find((d) => d.id === 'c_Phụ Mẫu_太阴')!;
    const am = thaiAm.dieuKien!.find((x) => x.startsWith('vế 「同无四杀…」'))!;
    expect(am).toContain('cung có Đà La');
    expect(am.endsWith('không áp')).toBe(true);
    expect(thaiAm.dieuKien!.some((x) => x.startsWith('vế 「天同同…」') && x.includes('không có Thiên Đồng'))).toBe(true);
  });

  it('Tử Tức chỉ có Thiên Hỷ, Hàm Trì… (không có câu riêng trong cổ thư) → chỉ còn câu chung của cung', () => {
    const c = cung('Tử Tức');
    expect(c.sao.map((s) => s.ten)).toContain('Thiên Hỷ');
    expect(ids(c.doan)).toEqual(['c_Tử Tức_chung_1']);
  });

  it('Huynh Đệ (Thiên Đồng, Văn Xương): có dòng của Thiên Đồng và dòng gộp "文昌文曲"', () => {
    const ds = ids(cung('Huynh Đệ').doan);
    expect(ds).toContain('c_Huynh Đệ_天同');
    expect(ds).toContain('c_Huynh Đệ_文昌_文曲');
  });

  it('Thân cung được đánh dấu (Phu Thê @ Thìn)', () => {
    expect(kq.cacCung.filter((c) => c.laThan).map((c) => c.tenCung)).toEqual(['Phu Thê']);
  });

  it('Đẩu Quân ở Tài Bạch nhưng KHÔNG được ghép câu 斗君 (câu ấy nói về Đẩu Quân ngày mùng một tháng Giêng của năm)', () => {
    expect(cung('Tài Bạch').sao.map((s) => s.ten)).toContain('Đẩu Quân');
    expect(kq.cacCung.flatMap((c) => ids(c.doan)).some((x) => x.includes('斗君'))).toBe(false);
    expect(kq.quyUoc.some((q) => q.includes('斗君') && q.includes('MỒNG MỘT THÁNG GIÊNG'))).toBe(true);
  });
});

describe('Đại hạn & lưu niên — kỳ vọng suy tay', () => {
  it('hạn 1 đi qua cung Mệnh → bài quyết vào hạn của Vũ Khúc, Thiên Phủ, Hỏa Tinh, Địa Không (2 bài) và Hóa Quyền', () => {
    const h = kq.daiHan[0];
    expect(h.tenCung).toBe('Mệnh');
    expect(h.tuoiBatDau).toBe(3);
    expect(ids(h.doan)).toEqual(['m_han_武曲', 'm_han_天府', 'm_han_火星', 'm_han_天空', 'm_han_天空_2', 'm_han_化权']);
    expect(h.doan[0].chuDe).toContain('Đại hạn 1 (3–12 tuổi)');
    expect(h.doan[0].chuDe).toContain('sao Vũ Khúc vào hạn');
    expect(h.doan[5].chuDe).toContain('sao Vũ Khúc (hóa Quyền) vào hạn');
    expect(h.sao.map((s) => s.ten)).toEqual(cung('Mệnh').sao.map((s) => s.ten));
  });

  it('hạn 2 (Phụ Mẫu) → bài vào hạn của Thái Dương, Thái Âm, Khôi Việt (chỉ Thiên Việt có mặt), Đà La, Hóa Khoa', () => {
    const h = kq.daiHan[1];
    expect(h.tenCung).toBe('Phụ Mẫu');
    expect(ids(h.doan)).toEqual(['m_han_太阳', 'm_han_太阴', 'm_menh_han_魁钺', 'm_han_陀罗', 'm_han_化科']);
    expect(h.doan[2].chuDe).toContain('sao Thiên Việt vào hạn');
    expect(h.doan[4].chuDe).toContain('sao Thái Âm (hóa Khoa) vào hạn');
  });

  it('lưu niên 2027 Đinh Mùi (38 tuổi) tới cung Phụ Mẫu: bài vào hạn của sao ở cung + bài Thái Tuế + câu kỵ chi tuổi Ngọ', () => {
    expect(kq.luuNien).toHaveLength(1);
    const n = kq.luuNien[0];
    expect(n.canChi).toBe('Đinh Mùi');
    expect(n.tuoi).toBe(38);
    expect(n.tenCung).toBe('Phụ Mẫu');
    expect(ids(n.doan)).toEqual(['m_han_太阳', 'm_han_太阴', 'm_menh_han_魁钺', 'm_han_陀罗', 'm_han_化科', 'm_han_岁君', 'l_ky_cat_2']);
    expect(n.doan[5].chuDe).toContain('Lưu niên 2027 (Đinh Mùi, 38 tuổi)');
    expect(n.doan[6].chuDe).toContain('Lưu niên 2027 (Đinh Mùi, 38 tuổi)');
    expect(TU_VI_LUAN.doan['l_ky_cat_2'].chiTuoi).toEqual(['丑', '午']);
  });

  it('lưu niên tới cung Phúc Đức thì có thêm câu "Thái Tuế đi qua" của cung ấy (năm 2026 Bính Ngọ → Ngọ là Mệnh; chọn năm tới Phúc Đức)', () => {
    // Phúc Đức@Thân: năm Thân gần nhất sau 2027 là 2028 (Mậu Thân)
    const nam = kq.cacCung.find((c) => c.tenCung === 'Phúc Đức')!.chi;
    const cacNam = Array.from({ length: 12 }, (_, i) => 2028 + i);
    const lk = buildLuanGiaiTuVi(lsv, cacNam).luuNien.find((x) => x.chiCung === nam)!;
    expect(lk.tenCung).toBe('Phúc Đức');
    expect(ids(lk.doan)).toContain('c_Phúc Đức_岁君');
    expect(ids(lk.doan)).toContain('m_han_岁君');
  });
});

describe('Bộ nhận diện vế "thêm / gặp / không có sao" — đối chiếu máy với nguyên văn', () => {
  const nhan = (t: string): string[] => cumSauDongTu(t).map((v) => (v.phuDinh ? '!' : '') + v.nhan);

  it('danh sách sát đầy đủ, viết tắt, chữ lẻ', () => {
    expect(nhan('紫微有倚靠年长之兄，天府同三人，天相同三四人，破军同亦有三人，或各胞生，加羊陀火铃空劫克害有则欠和。'))
      .toEqual(['加羊陀', '加火铃', '加空劫']);
    expect(nhan('天机入庙太监，太阴同疮灾，加羊火陷宫有目疾，四肢无')).toEqual(['加羊', '加火']);
    expect(nhan('吉星有奴婢，加擎陀火铃空劫全难。')).toEqual(['加擎', '加陀', '加火铃', '加空劫']);
    expect(nhan('火星入庙逢有吉星有一二人，加廉杀破铃孤克。')).toEqual(['加铃']);
    expect(nhan('太阴同看无，羊陀凑父母全迟刑，巨门同加四杀空劫早克，天梁同无刑。')).toEqual(['羊陀凑', '加四杀', '加空劫']);
    expect(nhan('陷地加忌及羊陀火铃空劫田全无，天机同自创置。')).toEqual(['加忌', '加羊陀', '加火铃', '加空劫']);
    expect(nhan('助主卫家，加空劫耗忌全欠力。')).toEqual(['加空劫', '加忌']);
  });

  it('tên sao trợ tinh / chính tinh / hóa sau động từ', () => {
    expect(nhan('紫微庙旺遇左右昌曲魁钺，轩胜位至两全，天相加内外权贵清正。')).toEqual(['遇左右', '遇昌曲', '遇魁钺']);
    expect(nhan('文昌入庙太阳同加吉科权禄，文武之材。')).toEqual(['加科权禄']);
    expect(nhan('文曲相生会太阴诸吉星谐老，同昌曲妻妾多。')).toEqual(['会太阴', '同昌曲']);
    expect(nhan('禄存会日月重重退祖，加吉星众免刑。')).toEqual(['会日月']);
    expect(nhan('廉贞同加劫杀空亡，半途伤残。')).toEqual([]);
  });

  it('vế phủ định (不见…, 无…, 同无…) và các chỗ KHÔNG được coi là vế', () => {
    expect(nhan('太阳入庙文武为良，不见羊陀火铃吉，太阴同富贵')).toEqual(['!不见羊陀', '!不见火铃']);
    expect(nhan('天相无羊陀火铃同有二子成器，有杀先招祀子居长。')).toEqual(['!无羊陀', '!无火铃']);
    expect(nhan('太阴入庙无克，加羊陀火铃克母，不然过房弃祖，太阳同无四杀父母双全，天机同无刑天同同极美。'))
      .toEqual(['加羊陀', '加火铃', '!同无四杀']);
    expect(nhan('天相和平有二三人，见杀全无紫微同有三四人，武曲同二人。')).toEqual([]);
    expect(nhan('贪狼同招怨天相同二人，加羊陀。')).toEqual(['加羊陀']);
    expect(nhan('廉贞同欠和太阴同父母双全，天机同刑伤。')).toEqual([]);
  });

  it('忌 chỉ tính là Hóa Kỵ khi dính vào danh sách ("空劫深忌", "家忌" không tính)', () => {
    expect(nhan('文昌妻少内助聪明，加羊陀火铃空劫深忌。')).toEqual(['加羊陀', '加火铃', '加空劫']);
    expect(nhan('文曲入庙富足，加羊陀火铃空劫家忌，东来西去。')).toEqual(['加羊陀', '加火铃', '加空劫']);
    expect(nhan('天同入庙四五人，见羊陀火铃空劫忌，少宜分居不和。')).toEqual(['见羊陀', '见火铃', '见空劫', '见忌']);
  });

  it('toàn bộ 255 câu "sao ở cung": mọi cụm nhận diện được đều hợp lệ, nhãn lấy đúng chữ trong câu, cờ phủ định đúng chỗ', () => {
    const CUM_HOP_LE = new Set([
      ...Object.keys(TU_VI_LUAN.anhXaSao),
      ...['左右', '昌曲', '羊陀', '火铃', '空劫', '四杀', '诸杀', '紫府', '日月', '科权禄', '权禄', '擎', '羊', '陀', '火', '铃', '空', '劫', '忌'],
    ]);
    let soVe = 0;
    for (const [id, d] of Object.entries(TU_VI_LUAN.doan)) {
      if (d.nhom !== 'C') continue;
      for (const v of cumSauDongTu(d.trich)) {
        soVe += 1;
        expect(CUM_HOP_LE.has(v.cum), `${id}: cụm ${v.cum}`).toBe(true);
        expect(d.trich.includes(v.cum), `${id}: ${v.nhan}`).toBe(true);
        // nhãn = động từ + cụm (có thể chèn 无) hoặc chính cụm (danh sách đứng trước động từ)
        const dau = v.nhan.slice(0, v.nhan.length - v.cum.length).replace('无', '');
        expect(dau === '' || '加见見逢遇值会會同不无無'.includes(dau[0]) || '冲沖夹夾合聚凑缠纏'.includes(dau), `${id}: ${v.nhan}`).toBe(true);
        expect(d.trich.includes(dau) || (dau.includes('无') && d.trich.includes(dau.replace('无', ''))), `${id}: ${v.nhan}`).toBe(true);
        expect(v.phuDinh, `${id}: ${v.nhan}`).toBe(/^[^无無不]*[无無不]/.test(v.nhan));
      }
    }
    expect(soVe).toBeGreaterThan(500);
  });
});
