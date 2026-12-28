/**
 * Luận giải đại vận + lưu niên — BỘ KIỂM ĐỘC LẬP của phiên chính (GLM-5.4), viết tay từ hợp đồng
 * (docs/tham-khao/tu-binh-van-nam-quy-tac-dot5.json + brief thuật toán), KHÔNG nhìn code engine.
 * Lá mẫu: 1990-12-05 10:30 nam → Canh Ngọ · Đinh Hợi · Giáp Thìn · Kỷ Tỵ, thân cân bằng, dụng thần Kim,
 * vận 4 = Tân Mão (2021–2030). Kỳ vọng suy tay từng quy tắc rồi mới so với kết quả engine.
 */
import { describe, it, expect } from 'vitest';
import { buildChart, buildLuanGiaiVanNam, VAN_NAM_LUAN, type LuanGiaiVan, type LuanGiaiNam } from '../src/engine';

const chart = buildChart({ calendar: 'duong', date: { year: 1990, month: 12, day: 5 }, hour: 10, minute: 30, gender: 'nam', tz: 7 });
const kq = buildLuanGiaiVanNam(chart);

/** "kieu/khoa" của mọi đoạn luận giải (bỏ tiền tố 'van-nam-luan/') */
const ids = (ds: Array<{ ruleId: string }>): string[] => ds.map((d) => d.ruleId.replace(/^van-nam-luan\//, ''));
const namTrong = (van: LuanGiaiVan, nam: number): LuanGiaiNam => van.cacNam.find((n) => n.nam === nam)!;

describe('Luận vận/năm — cấu trúc chung', () => {
  it('8 vận, mỗi vận 10 năm liên tiếp từ startYear đến endYear, tổng 80 năm', () => {
    expect(kq.van).toHaveLength(8);
    expect(kq.van.reduce((s, v) => s + v.cacNam.length, 0)).toBe(80);
    for (const v of kq.van) {
      expect(v.cacNam[0].nam).toBe(v.startYear);
      expect(v.cacNam[v.cacNam.length - 1].nam).toBe(v.endYear);
      v.cacNam.forEach((n, i) => {
        if (i) expect(n.nam).toBe(v.cacNam[i - 1].nam + 1);
        expect(n.tuoi).toBe(n.nam - 1990 + 1);
      });
    }
  });

  it('mọi đoạn: ruleId có kieu/khoa tồn tại trong data, không còn {…}, coThu hợp lệ, đúng loai với data', () => {
    const boTac = new Map(VAN_NAM_LUAN.quyTac.map((q) => [q.id, q]));
    for (const v of kq.van) {
      for (const d of [...v.luanGiai, ...v.cacNam.flatMap((n) => n.luanGiai)]) {
        const [kieu, khoa] = d.ruleId.replace(/^van-nam-luan\//, '').split('/');
        const qt = boTac.get(kieu);
        expect(qt, d.ruleId).toBeDefined();
        expect(Object.keys(qt!.khoa), d.ruleId).toContain(khoa);
        expect(d.loai).toBe(qt!.loai);
        expect(d.vanBan).not.toMatch(/[{}]/);
        expect(d.chuDe).not.toMatch(/[{}]/);
        expect(d.vanBan.length).toBeGreaterThan(20);
        expect(d.coThu.length).toBeGreaterThan(0);
        for (const c of d.coThu) expect(VAN_NAM_LUAN.coThu[c], c).toBeDefined();
        expect(d.tone).toBe(qt!.khoa[khoa].tone);
      }
    }
  });

  it('thuần: gọi 2 lần cho cùng lá số → kết quả giống hệt', () => {
    expect(JSON.stringify(buildLuanGiaiVanNam(chart))).toBe(JSON.stringify(kq));
  });
});

describe('Vận 4 Tân Mão (2021–2030) — kỳ vọng suy tay', () => {
  const van = kq.van[3];

  it('trụ vận: Tân là Chính Quan của Giáp; Mão (Ất) là Kiếp Tài; Giáp tại Mão = Đế Vượng', () => {
    expect(van.canChi).toBe('Tân Mão');
    expect(van.truong.thapThanCan).toBe('Chính Quan');
    expect(van.truong.tangCan).toEqual(['Ất']);
    expect(van.truong.thapThanTangCan).toEqual(['Kiếp Tài']);
    expect(van.truong.truongSinh).toBe('Đế Vượng');
  });

  it('đúng tập kieu/khoa theo hợp đồng (thân cân bằng → không có van.cuongNhuc; mật độ Kim 1,5 = Thủy 1,5 hoà thấp nhất → không có van.thieuThai)', () => {
    expect(new Set(ids(van.luanGiai))).toEqual(
      new Set([
        'van.cauTruc/macDinh',
        'van.thapThan/quanSat', // can Kim khắc Giáp
        'van.thapThan/tyKiep', // chi Mộc cùng hành Giáp
        'van.truongSinh/lamQuanDeVuong',
        'van.tuoi/hop', // 37 tuổi thuộc 30–40, vận ở Đế Vượng
        'van.cacThan/sat_tro', // Kim trợ Thất Sát (Canh) có trong gốc
        'van.cacThan/an_vuong', // Kim sinh Ấn (Thủy)
        'van.cacThan/tai_kiep', // chi Mộc khắc Tài (Thổ)
        'van.cacThan/thuc_sinh', // chi Mộc sinh Thực (Hỏa)
        'van.chiGoc/banHop', // Mão–Hợi bán hợp Mộc (trụ tháng)
        'van.chiGoc/lucHai', // Mão–Thìn lục hại (trụ ngày)
        'van.thanSatGap/hung', // Đào Hoa, Dương Nhận, Không Vong ở Mão
        'van.thanSatGap/khongVong',
        'van.nguHanh/khacNhat', // can Kim khắc Giáp
        'van.nguHanh/cungNhat', // chi Mộc cùng hành
        'van.dungThan/tro', // can Kim = dụng thần Kim
        'van.dungThan/biDungKhac', // dụng thần Kim khắc chi Mộc
      ])
    );
  });

  it('nội dung đoạn: đúng trụ, đúng tên sat', () => {
    const tim = (id: string) => van.luanGiai.find((d) => d.ruleId === `van-nam-luan/${id}`)!;
    expect(tim('van.chiGoc/lucHai').chuDe).toContain('trụ ngày');
    expect(tim('van.chiGoc/lucHai').vanBan).toContain('Thìn');
    expect(tim('van.chiGoc/banHop').vanBan).toContain('trụ tháng');
    expect(tim('van.thanSatGap/hung').vanBan).toContain('Đào Hoa (Mão)');
    expect(tim('van.thanSatGap/hung').vanBan).toContain('Dương Nhận (Mão)');
    expect(tim('van.thanSatGap/hung').vanBan).toContain('Không Vong (Mão)');
    expect(tim('van.thapThan/quanSat').vanBan).toContain('Can vận');
    expect(tim('van.thapThan/tyKiep').vanBan).toContain('Chi vận');
    expect(tim('van.cacThan/sat_tro').vanBan).toContain('Thất Sát');
    expect(tim('van.tuoi/hop').vanBan).toContain('30–40');
  });

  it('nhãn: phản ngâm không có với vận này; có bán hợp tháng + lục hại ngày + sat Mão', () => {
    const ma = van.nhan.map((n) => `${n.ma}:${n.doiTuong}`);
    expect(ma).toContain('banHop:chi trụ tháng (Hợi)');
    expect(ma).toContain('lucHai:chi trụ ngày (Thìn)');
    expect(ma.some((x) => x.startsWith('phanNgam'))).toBe(false);
    expect(van.nhan.filter((n) => n.ma === 'thanSat').map((n) => n.nhan).sort()).toEqual(['Dương Nhận', 'Lục Giáp Không Vong', 'Đào Hoa']);
    expect(van.thanSatGap.every((g) => g.gocCo === false)).toBe(true);
  });
});

describe('Vận 1 Mậu Tý (1991–2000) — kỳ vọng suy tay', () => {
  const van = kq.van[0];

  it('Mậu là Thiên Tài; Tý (Quý) là Chính Ấn; Giáp tại Tý = Mộc Dục; tuổi giữa 7 → không có van.tuoi', () => {
    expect(van.truong.thapThanCan).toBe('Thiên Tài');
    expect(van.truong.thapThanTangCan).toEqual(['Chính Ấn']);
    expect(van.truong.truongSinh).toBe('Mộc Dục');
    expect(new Set(ids(van.luanGiai))).toEqual(
      new Set([
        'van.cauTruc/macDinh',
        'van.thapThan/tai', // can Thổ bị Giáp khắc
        'van.thapThan/an', // chi Thủy sinh Giáp
        'van.truongSinh/bai',
        'van.cacThan/sat_tro', // cả can (Thổ sinh Kim) lẫn chi (Thủy sinh Kim) trợ Sát
        'van.cacThan/an_suy', // can Thổ khắc Ấn (Thủy)
        'van.cacThan/tai_phu', // can Thổ = hành Tài
        'van.cacThan/coTai_lenTai', // gốc có Tài, can vận là Thiên Tài
        'van.cacThan/an_vuong', // chi Thủy = hành Ấn
        'van.cacThan/thuc_tieu', // chi Thủy khắc Thực (Hỏa)
        'van.chiGoc/phanNgam', // Tý xung Ngọ (trụ năm)
        'van.chiGoc/banHop', // Tý–Thìn bán hợp Thủy (trụ ngày)
        'van.thanSatGap/hung', // Tai Sát ở Tý
        'van.nguHanh/biNhatKhac', // can Thổ bị Giáp khắc
        'van.nguHanh/sinhNhat', // chi Thủy sinh Giáp
        'van.dungThan/tro', // can Thổ sinh Kim (dụng thần)
        'van.dungThan/trungTinh', // chi Tý Thủy được dụng thần Kim sinh: không trợ cũng không khắc dụng thần
      ])
    );
  });
});

describe('Các năm trong vận 4 — kỳ vọng suy tay', () => {
  const van = kq.van[3];

  it('2027 Đinh Mùi (38 tuổi): năm khắc vận (Đinh khắc Tân), chi hợp vận (Mùi–Mão); Thái Dương; không phạm/hợi u/phản phục ngâm', () => {
    const n = namTrong(van, 2027);
    expect(n.canChi).toBe('Đinh Mùi');
    expect(n.tuoi).toBe(38);
    expect(n.truong.thapThanCan).toBe('Thương Quan'); // Giáp (dương Mộc) sinh Đinh (âm Hỏa)
    expect(n.truong.truongSinh).toBe('Mộ'); // Giáp tại Mùi
    expect(n.thaiTue?.ten).toBe('Thái Dương');
    const id = new Set(ids(n.luanGiai));
    for (const x of ['nam.cauTruc/macDinh', 'nam.thapThan/macDinh', 'nam.tuVan/canNamKhacVan', 'nam.tuVan/chiHop', 'nam.thanSatGap/cat', 'nam.nguHanh/nhatSinh', 'nam.nguHanh/biNhatKhac', 'nam.dungThan/khacDung', 'nam.dungThan/tro']) {
      expect(id.has(x), x).toBe(true);
    }
    expect([...id].filter((x) => x.startsWith('nam.tuVan/')).sort()).toEqual(['nam.tuVan/canNamKhacVan', 'nam.tuVan/chiHop']);
    for (const x of ['nam.nhatPhamTueQuan', 'nam.tueThuongNhat', 'nam.huyKhi', 'nam.phanNgamGoc', 'nam.phucNgamGoc', 'nam.hopNgayGio', 'nam.theoTru', 'nam.chanThaiTue', 'nam.chanh', 'nam.binhLam', 'nam.truongSinh', 'nam.thienLaDiaVong']) {
      expect([...id].some((y) => y.startsWith(x + '/')), x).toBe(false);
    }
    const cat = n.luanGiai.find((d) => d.ruleId === 'van-nam-luan/nam.thanSatGap/cat')!;
    expect(cat.vanBan).toContain('Thiên Ất Quý Nhân (Mùi)');
    // chỉ xét CHI: Tú Quý Nhân (Tú) an ở can Đinh của trụ tháng là tính chất của trụ gốc, năm không "tới" được
    expect(cat.vanBan).not.toContain('Tú Quý Nhân');
    const nhan = [...n.namVan, ...n.namGoc];
    expect(nhan.some((x) => x.ma === 'lucHop' && x.doiTuong.includes('trụ năm'))).toBe(true); // Mùi hợp Ngọ
    expect(nhan.some((x) => x.ma === 'banHop' && x.doiTuong.includes('trụ tháng'))).toBe(true); // Mùi–Hợi
  });

  it('2023 Quý Mão (34 tuổi): chi năm trùng chi vận (Thái Tuế áp vận); Phúc Đức; Chính Ấn', () => {
    const n = namTrong(van, 2023);
    expect(n.canChi).toBe('Quý Mão');
    expect(n.truong.thapThanCan).toBe('Chính Ấn');
    expect(n.thaiTue?.ten).toBe('Phúc Đức');
    expect(ids(n.luanGiai)).toContain('nam.tuVan/chiTrung');
    expect(ids(n.luanGiai).some((x) => x.startsWith('nam.binhLam/'))).toBe(false);
  });

  it('2050 Canh Ngọ (vận 6 Quý Tỵ, 61 tuổi): trùng cả can chi trụ năm → chân Thái Tuế; can năm khắc can ngày → tuế thương nhật can + chanh; Thái Tuế', () => {
    const n = namTrong(kq.van[5], 2050);
    expect(kq.van[5].canChi).toBe('Quý Tỵ');
    expect(n.canChi).toBe('Canh Ngọ');
    expect(n.tuoi).toBe(61);
    expect(n.truong.thapThanCan).toBe('Thất Sát');
    expect(n.thaiTue?.ten).toBe('Thái Tuế');
    const id = ids(n.luanGiai);
    // vừa "hòa" (hành năm Kim sinh hành vận Thủy) vừa "xung" (can năm Canh khắc can ngày Giáp) → a08 nói "nếu... chiến khắc thì hung" → luận xung
    expect(id).toContain('nam.chanThaiTue/xung');
    expect(n.luanGiai.find((d) => d.ruleId === 'van-nam-luan/nam.chanThaiTue/xung')!.vanBan).toContain('can năm khắc can ngày');
    expect(id).toContain('nam.tueThuongNhat/macDinh');
    expect(id.some((x) => x.startsWith('nam.chanh/'))).toBe(false); // chanh cần can khắc VÀ chi xung (a08: Quý Tỵ–Đinh Hợi); Ngọ–Thìn không xung
    expect(id.some((x) => x.startsWith('nam.nhatPhamTueQuan/'))).toBe(false);
    expect(id.some((x) => x.startsWith('nam.thanSatGap/hung'))).toBe(false); // Ngọ/Canh chỉ có cát sao
    expect(id).toContain('nam.thanSatGap/cat');
    // trùng cả can chi trụ năm → đã có chanh Thái Tuế, không phát phục ngâm trụ năm (hợp đồng mục 11)
    expect(id).not.toContain('nam.phucNgamGoc/nien');
  });

  it('nam.tuVan/khac chỉ phát khi cấp can CHƯA có khoá khắc riêng: 2027 (can Đinh khắc Tân) không phát; năm chỉ xung khắc ở cấp chi thì phát', () => {
    const tatCa = kq.van.flatMap((v) => v.cacNam.map((n) => ({ van: v.canChi, n })));
    // không năm nào vừa có canVanKhacNam/canNamKhacVan vừa có khac
    for (const { n } of tatCa) {
      const t = ids(n.luanGiai).filter((x) => x.startsWith('nam.tuVan/'));
      const khacCan = t.includes('nam.tuVan/canVanKhacNam') || t.includes('nam.tuVan/canNamKhacVan');
      if (khacCan) expect(t, `${n.canChi}`).not.toContain('nam.tuVan/khac');
    }
    const chiKhac = tatCa.find(({ van, n }) => {
      const t = ids(n.luanGiai);
      return t.includes('nam.tuVan/khac') && !t.includes('nam.tuVan/canVanKhacNam') && !t.includes('nam.tuVan/canNamKhacVan');
    });
    expect(chiKhac, 'phải có ít nhất một năm chỉ tương khắc ở cấp chi').toBeDefined();
  });

  it('đoạn gộp can + chi khác hành ghi cả hai hành: 2030 Canh Tuất (vận 4) — can Kim, chi Thổ đều trợ dụng thần Kim → "Kim / Thổ"', () => {
    const n = namTrong(kq.van[3], 2030);
    expect(n.canChi).toBe('Canh Tuất');
    const d = n.luanGiai.find((x) => x.ruleId === 'van-nam-luan/nam.dungThan/tro')!;
    expect(d.chuDe).toBe('Can và chi năm Kim / Thổ với dụng thần Kim');
    // mọi đoạn gộp: phần hành chỉ gồm 1 hành, hoặc 2 hành cách nhau bởi " / "
    const HANH = ['Kim', 'Mộc', 'Thủy', 'Hỏa', 'Thổ'];
    for (const v of kq.van) {
      for (const x of [...v.luanGiai, ...v.cacNam.flatMap((m) => m.luanGiai)]) {
        if (!x.chuDe.startsWith('Can và chi')) continue;
        const seg = x.chuDe.replace(/^Can và chi (vận|năm) /, '').split(/ — | với | × /)[0];
        expect(seg.split(' / ').length, x.chuDe).toBeLessThanOrEqual(2);
        for (const h of seg.split(' / ')) expect(HANH, x.chuDe).toContain(h);
      }
    }
  });

  it('1996 Bính Tý trong vận 1: Tý xung Ngọ trụ năm → phản ngâm trụ năm; cặp Tý–Ngọ gốc chưa có Tý → KHÔNG phải "xung gốc đã có"', () => {
    const n = namTrong(kq.van[0], 1996);
    expect(n.canChi).toBe('Bính Tý');
    expect(ids(n.luanGiai)).toContain('nam.phanNgamGoc/nien');
    expect(ids(n.luanGiai)).not.toContain('nam.xungGocDaCo/macDinh');
  });

  it('2002 Nhâm Ngọ trong vận 2: chi năm = chi trụ năm (can khác) → phục ngâm trụ năm; Ngọ hại Sửu vận; can Nhâm chỉ hợp Đinh của trụ THÁNG → không là hợi khí (cổ thư chỉ nói can ngày/giờ)', () => {
    const n = namTrong(kq.van[1], 2002);
    expect(n.canChi).toBe('Nhâm Ngọ');
    expect(ids(n.luanGiai)).toContain('nam.phucNgamGoc/nien');
    expect(ids(n.luanGiai)).toContain('nam.tuVan/hai'); // Ngọ–Sửu lục hại với chi vận
    expect(ids(n.luanGiai).some((x) => x.startsWith('nam.huyKhi/'))).toBe(false); // Giáp/Kỷ không hợp Nhâm
  });

  it('thần sát gặp chỉ theo CHI: vận 2 Kỷ Sửu có Thiên Ất Quý Nhân (Sửu), không kêu Nguyệt Đức Hợp (Kỷ) chỉ vì can vận trùng', () => {
    const van2 = kq.van[1];
    expect(van2.canChi).toBe('Kỷ Sửu');
    expect(van2.thanSatGap.map((g) => g.ten)).toContain('Thiên Ất Quý Nhân');
    expect(van2.thanSatGap.map((g) => `${g.ten} (${g.viTri})`)).toEqual(['Thiên Ất Quý Nhân (Sửu)']);
    // mọi vị trí "gặp" của mọi vận/năm đều là chi
    for (const v of kq.van) {
      expect(v.thanSatGap.every((g) => g.viTri === v.canChi.split(' ')[1])).toBe(true);
      for (const m of v.cacNam) expect(m.thanSatGap.every((g) => g.viTri === m.canChi.split(' ')[1])).toBe(true);
    }
  });
});
