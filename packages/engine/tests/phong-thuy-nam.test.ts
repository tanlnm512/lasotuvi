import { describe, it, expect } from 'vitest';
import PT_DATA from '../data/phong-thuy/phong-thuy-nam.json';
import { phongThuyNam, phongThuyNamCaNhan } from '../src/engine/phong-thuy-nam';

const DATA = PT_DATA as unknown as {
  huongTheoNam: {
    tamSat: { bang: Record<string, { vi: { kietSat: string; taiSat: string; tueSat: string; huong: string } }> };
    phuBinhDaiHoa: { bang: Record<string, { phuBinh: string; daiHoa: string }> };
    tucDuc: { bang: Record<string, string> };
    tucDucHop: { bang: Record<string, string> };
  };
  thanTheoCan: {
    taiThan: { bang: Record<string, string> };
    hyThan: { bang: Record<string, string> };
    phucThan: { bang: Record<string, string> };
  };
  cuuTinhNam: { sao: Record<string, { ten: string; tenSao: string; nguHanh: string }>; loBay: number[] };
  menhQue: {
    bang1924_2013: Record<string, { nam: string; nu: string }>;
    canhBao: { congThucTra: Record<string, { nam: string; nu: string }> };
  };
};

const CHI_VIET = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi'];
const HAN_CHI = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥'];
const CAN_VIET = ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý'];
const HAN_CAN = ['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸'];

const HAN_SANG_VIET: Record<string, string> = {};
for (let i = 0; i < 12; i++) HAN_SANG_VIET[HAN_CHI[i]!] = CHI_VIET[i]!;
const HAN_CAN_SANG_VIET: Record<string, string> = {};
for (let i = 0; i < 10; i++) HAN_CAN_SANG_VIET[HAN_CAN[i]!] = CAN_VIET[i]!;

/** dữ liệu hướng data ghi 'HÁN(Tiếng Việt)' → hiển thị Việt trước: 'Đông Bắc (東北)' */
const vietHoa = (s: string): string => s.replace(/^(.+)\((.+)\)$/, '$2 ($1)');

describe('Phong thủy năm (年神方位) — engine TS đợt 10 W5', () => {
  it('Cửu tinh năm: sao trung cung 1864→1, 1924→4, 1984→7, 2024→3, 2027→9 + ten/tenSao/nguHanh đúng data', () => {
    // 2027: (2027−1864)=163, 163%9=1 → (10−1−1)%9=8 → +1 = 9 (Cửu Tử)
    const duKien: Array<[number, number]> = [
      [1864, 1],
      [1924, 4],
      [1984, 7],
      [2024, 3],
      [2027, 9],
    ];
    for (const [nam, sao] of duKien) {
      const kq = phongThuyNam(nam);
      expect(kq.cuuTinh.saoTrungCung, `năm ${nam}`).toBe(sao);
      const info = DATA.cuuTinhNam.sao[String(sao)];
      expect(kq.cuuTinh.ten, `năm ${nam}`).toBe(info.ten);
      expect(kq.cuuTinh.tenSao, `năm ${nam}`).toBe(info.tenSao);
      expect(kq.cuuTinh.nguHanh, `năm ${nam}`).toBe(info.nguHanh);
    }
  });

  it('bang9: đủ 9 cung theo đường bay loBay, mỗi sao 1..9 đúng 1 lần; Trung == saoTrungCung; Càn == sao + 1 (vòng)', () => {
    expect(DATA.cuuTinhNam.loBay).toEqual([5, 6, 7, 8, 9, 1, 2, 3, 4]); // trật tự số Lạc thư của data
    for (const nam of [1864, 1924, 1984, 2024, 2027]) {
      const kq = phongThuyNam(nam);
      const bang9 = kq.cuuTinh.bang9;
      expect(bang9, `năm ${nam}`).toHaveLength(9);
      expect(bang9.map((c) => c.sao).sort((a, b) => a - b), `năm ${nam}`).toEqual([1, 2, 3, 4, 5, 6, 7, 8, 9]);
      expect(bang9.map((c) => c.cung), `năm ${nam}`).toEqual([
        'Trung',
        'Càn',
        'Đoài',
        'Cấn',
        'Ly',
        'Khảm',
        'Khôn',
        'Chấn',
        'Tốn',
      ]);
      expect(bang9[0]!.cung).toBe('Trung');
      expect(bang9[0]!.sao).toBe(kq.cuuTinh.saoTrungCung);
      expect(bang9[1]!.cung).toBe('Càn');
      expect(bang9[1]!.sao, `sao tại Càn năm ${nam}`).toBe((kq.cuuTinh.saoTrungCung % 9) + 1);
      for (const c of bang9) {
        const info = DATA.cuuTinhNam.sao[String(c.sao)];
        expect(c.ten).toBe(info.ten);
        expect(c.tenSao).toBe(info.tenSao);
        expect(c.nguHanh).toBe(info.nguHanh);
      }
    }
  });

  it('Thái Tuế / Tuế Phá / Tam Sát / 伏兵大禍 / 歲德 theo bảng data — 1924 Giáp Tý: Tuế phá 午, tam sát nhóm 申子辰', () => {
    const kq1924 = phongThuyNam(1924);
    expect(kq1924.canChiNam).toBe('Giáp Tý');
    expect(kq1924.thaiTue).toEqual({ chi: 'Tý', huong: '子(正北)' });
    expect(kq1924.tuoiPha).toEqual({ chi: 'Ngọ', huong: '午(正南)' });
    expect(kq1924.tamSat).toEqual({
      nhomChi: ['Thân', 'Tý', 'Thìn'],
      kietSat: 'Tỵ (巳)',
      taiSat: 'Ngọ (午)',
      tueSat: 'Mùi (未)',
      huong: 'Nam(巳午未)',
    });
    expect(kq1924.phuBinhDaiHoa).toEqual({ phuBinh: 'Bính (丙)', daiHoa: 'Đinh (丁)' });
    expect(kq1924.tucDuc).toBe('Giáp (甲)'); // 廣聖厯: 甲德在甲
    expect(kq1924.tucDucHop).toBe('Kỷ (己)'); // 甲年在己

    // đối chiếu ngược bảng data cho cả 4 nhóm chi — quét 12 năm 1984..1995 (Thìn→Dần đủ 4 nhóm)
    const BANG_TS = DATA.huongTheoNam.tamSat.bang;
    for (let nam = 1984; nam <= 1995; nam++) {
      const kq = phongThuyNam(nam);
      const hanChi = HAN_CHI[CHI_VIET.indexOf(kq.thaiTue.chi)]!;
      const key = Object.keys(BANG_TS).find((k) => k.includes(hanChi))!;
      const vi = BANG_TS[key]!.vi;
      expect(kq.tamSat.nhomChi, `năm ${nam}`).toEqual([...key].map((h) => HAN_SANG_VIET[h]));
      expect(kq.tamSat.kietSat, `năm ${nam}`).toBe(`${HAN_SANG_VIET[vi.kietSat]} (${vi.kietSat})`);
      expect(kq.tamSat.taiSat, `năm ${nam}`).toBe(`${HAN_SANG_VIET[vi.taiSat]} (${vi.taiSat})`);
      expect(kq.tamSat.tueSat, `năm ${nam}`).toBe(`${HAN_SANG_VIET[vi.tueSat]} (${vi.tueSat})`);
      expect(kq.tamSat.huong, `năm ${nam}`).toBe(vi.huong);
      const pb = DATA.huongTheoNam.phuBinhDaiHoa.bang[key]!;
      expect(kq.phuBinhDaiHoa.phuBinh, `năm ${nam}`).toBe(`${HAN_CAN_SANG_VIET[pb.phuBinh]} (${pb.phuBinh})`);
      expect(kq.phuBinhDaiHoa.daiHoa, `năm ${nam}`).toBe(`${HAN_CAN_SANG_VIET[pb.daiHoa]} (${pb.daiHoa})`);
    }

    // 歲德/歲德 hợp đối chiếu đủ 10 can năm 1984 (Giáp) … 1993 (Quý)
    for (let i = 0; i < 10; i++) {
      const kq = phongThuyNam(1984 + i);
      const han = HAN_CAN[i]!;
      expect(kq.tucDuc, `can ${CAN_VIET[i]}`).toBe(
        `${HAN_CAN_SANG_VIET[DATA.huongTheoNam.tucDuc.bang[han]!]} (${DATA.huongTheoNam.tucDuc.bang[han]!})`
      );
      expect(kq.tucDucHop, `can ${CAN_VIET[i]}`).toBe(
        `${HAN_CAN_SANG_VIET[DATA.huongTheoNam.tucDucHop.bang[han]!]} (${DATA.huongTheoNam.tucDucHop.bang[han]!})`
      );
    }

    // Tuế Phá luôn đối diện trên vòng 12 chi
    for (let nam = 1984; nam <= 1995; nam++) {
      const kq = phongThuyNam(nam);
      const i = CHI_VIET.indexOf(kq.thaiTue.chi);
      expect(CHI_VIET[(i + 6) % 12], `năm ${nam}`).toBe(kq.tuoiPha.chi);
    }

    // biến thể 'Tị' (U+1ECB) trong huong12Chi được chuẩn hoá khi tra chi Tỵ
    const kq2025 = phongThuyNam(2025); // Ất Tỵ — nhóm 巳酉丑
    expect(kq2025.canChiNam).toBe('Ất Tỵ');
    expect(kq2025.thaiTue).toEqual({ chi: 'Tỵ', huong: '巳(南偏東)' });
  });

  it('thanHuong (財神/喜神/福神) đủ 10 can năm, giá trị đúng bảng data', () => {
    for (let i = 0; i < 10; i++) {
      const kq = phongThuyNam(1984 + i); // 1984 Giáp … 1993 Quý
      expect(kq.canChiNam.split(' ')[0], `năm ${1984 + i}`).toBe(CAN_VIET[i]);
      const tai = DATA.thanTheoCan.taiThan.bang[HAN_CAN[i]!];
      const hy = DATA.thanTheoCan.hyThan.bang[HAN_CAN[i]!];
      const phuc = DATA.thanTheoCan.phucThan.bang[HAN_CAN[i]!];
      expect(tai, `tài thần can ${CAN_VIET[i]}`).toBeDefined();
      expect(hy, `hỷ thần can ${CAN_VIET[i]}`).toBeDefined();
      expect(phuc, `phúc thần can ${CAN_VIET[i]}`).toBeDefined();
      expect(kq.thanHuong.taiThan, `tài thần can ${CAN_VIET[i]}`).toBe(vietHoa(tai!));
      expect(kq.thanHuong.hyThan, `hỷ thần can ${CAN_VIET[i]}`).toBe(vietHoa(hy!));
      expect(kq.thanHuong.phucThan, `phúc thần can ${CAN_VIET[i]}`).toBe(vietHoa(phuc!));
    }
    // mẫu cụ thể — Giáp 1984
    expect(phongThuyNam(1984).thanHuong).toEqual({
      taiThan: 'Đông Bắc (東北)',
      hyThan: 'Đông Bắc (艮)',
      phucThan: 'Đông Nam (東南)',
    });
  });

  it('Mệnh quẻ 1924–1999: công thức khớp bảng nguồn cho cả hai giới (76×2)', () => {
    const BANG = DATA.menhQue.bang1924_2013;
    let soMenh = 0;
    for (let namAm = 1924; namAm <= 1999; namAm++) {
      const hang = BANG[String(namAm)];
      expect(hang, `bảng thiếu năm ${namAm}`).toBeDefined();
      const kqN = phongThuyNamCaNhan(namAm, namAm, true);
      const kqNu = phongThuyNamCaNhan(namAm, namAm, false);
      expect(kqN.caNhan!.menhQue!.tenQueHan, `mệnh quẻ nam ${namAm}`).toBe(hang!.nam);
      expect(kqNu.caNhan!.menhQue!.tenQueHan, `mệnh quẻ nữ ${namAm}`).toBe(hang!.nu);
      soMenh += 2;
    }
    expect(soMenh).toBe(152); // 76 năm × 2 giới
  });

  it('Mệnh quẻ 2000 nữ: mod dương của công thức (yy−4) → dư 5 → 寄艮 Cấn (tính theo công thức, KHÔNG theo bảng)', () => {
    // nữ 2000: yy = 0 → (0 − 4) % 9 — JS % ra âm, duDuong = 5; dư 5 nữ 寄艮 (khớp congThucTra 2000.nu = 艮)
    const kq = phongThuyNamCaNhan(2000, 2000, false);
    expect(kq.caNhan!.menhQue!.que).toBe('Cấn');
    expect(kq.caNhan!.menhQue!.tenQueHan).toBe(DATA.menhQue.canhBao.congThucTra['2000']!.nu); // 艮
    expect(kq.caNhan!.menhQue!.dongTuMenh).toBe(false); // 艮 thuộc Tây tứ
    expect(kq.caNhan!.menhQue!.huongTot).toEqual(['Tây Bắc', 'Đông Bắc', 'Tây Nam', 'Tây']);
    expect(kq.caNhan!.menhQue!.huongXau).toEqual(['Bắc', 'Đông', 'Đông Nam', 'Nam']);
    expect(kq.caNhan!.menhQue!.canhBao).toBe(
      'bảng tra nguồn sai số 2000–2013 (canhBao trong data) — giá trị theo công thức của nguồn'
    );
    // nam 2000: yy = 0 → (100 − 0) % 9 = 1 → 坎 (congThucTra 2000.nam — bảng nguồn sai: 離)
    expect(phongThuyNamCaNhan(2000, 2000, true).caNhan!.menhQue!.tenQueHan).toBe(
      DATA.menhQue.canhBao.congThucTra['2000']!.nam
    );
    // ≥2014: dùng công thức, không canhBao (2014 nam: (100−14)%9=86%9=5 → 寄坤)
    const kq2014 = phongThuyNamCaNhan(2014, 2014, true);
    expect(kq2014.caNhan!.menhQue!.que).toBe('Khôn');
    expect(kq2014.caNhan!.menhQue!.canhBao).toBeUndefined();
    // 1999: năm trong bảng khớp công thức → không canhBao
    expect(phongThuyNamCaNhan(1999, 1999, true).caNhan!.menhQue!.canhBao).toBeUndefined();
  });

  it('quanHeThaiTue: chỉ nêu quan hệ máy tính được từ tuong-tac-chi.json; chiNamSinh suy từ namAmSinh', () => {
    // 值太歲: 2024 Giáp Thìn — sinh 1988 Mậu Thìn
    expect(phongThuyNamCaNhan(2024, 1988, true).caNhan!.quanHeThaiTue).toContain('NẰM ĐÚNG cung Thái Tuế');
    // xung (thì Tuế Phá): 2026 Bính Ngọ — sinh 1996 Bính Tý
    const xung = phongThuyNamCaNhan(2026, 1996, true).caNhan!;
    expect(xung.chiNamSinh).toBe('Tý');
    expect(xung.quanHeThaiTue).toContain('XUNG Thái Tuế');
    // hình: 2025 Ất Tỵ — sinh 1968 Mậu Thân (bộ Dần Tỵ Thân hình vô ân; ưu tiên hình trước hợp Tỵ–Thân)
    expect(phongThuyNamCaNhan(2025, 1968, true).caNhan!.quanHeThaiTue).toContain('HÌNH chi Thái Tuế');
    // hại: 2026 Ngọ — sinh 1997 Đinh Sửu (Ngọ–Sửu lục hại)
    expect(phongThuyNamCaNhan(2026, 1997, true).caNhan!.quanHeThaiTue).toContain('HẠI Thái Tuế');
    // hợp: 2026 Ngọ — sinh 1991 Tân Mùi (Ngọ–Mùi lục hợp)
    expect(phongThuyNamCaNhan(2026, 1991, true).caNhan!.quanHeThaiTue).toContain('HỢP Thái Tuế');
    // tam hợp: 2026 Ngọ — sinh 1998 Mậu Dần (bộ 寅午戌)
    expect(phongThuyNamCaNhan(2026, 1998, true).caNhan!.quanHeThaiTue).toContain('TAM HỢP cùng bộ');
    // không quan hệ: 2026 Ngọ — sinh 1993 Quý Dậu
    expect(phongThuyNamCaNhan(2026, 1993, true).caNhan!.quanHeThaiTue).toContain('không trùng/xung/hình/hại/hợp');
    // cùng namAmSinh, năm xem khác → chiNamSinh không đổi
    expect(phongThuyNamCaNhan(2032, 2020, false).caNhan!.chiNamSinh).toBe('Tý');
  });

  it('định danh (cùng đầu vào → cùng kết quả) và không còn placeholder {…} trong chuỗi', () => {
    expect(JSON.stringify(phongThuyNam(1984))).toBe(JSON.stringify(phongThuyNam(1984)));
    expect(JSON.stringify(phongThuyNamCaNhan(2026, 1991, false))).toBe(
      JSON.stringify(phongThuyNamCaNhan(2026, 1991, false))
    );
    // phongThuyNam không gắn phần cá nhân
    expect(phongThuyNam(1984).caNhan).toBeUndefined();
    // cấu trúc kết quả đủ khóa theo đặc tả
    expect(Object.keys(phongThuyNam(2024)).sort()).toEqual(
      ['canChiNam', 'cuuTinh', 'nam', 'phuBinhDaiHoa', 'tamSat', 'thanHuong', 'thaiTue', 'tucDuc', 'tucDucHop', 'tuoiPha'].sort()
    );
    expect(Object.keys(phongThuyNamCaNhan(2024, 1988, true).caNhan!).sort()).toEqual(
      ['chiNamSinh', 'menhQue', 'quanHeThaiTue'].sort()
    );

    const chuoi: string[] = [];
    const gom = (x: unknown): void => {
      if (typeof x === 'string') chuoi.push(x);
      else if (Array.isArray(x)) x.forEach(gom);
      else if (x && typeof x === 'object') Object.values(x).forEach(gom);
    };
    for (const nam of [1864, 1924, 1984, 2024, 2027]) gom(phongThuyNam(nam));
    for (const nam of [2024, 2025, 2026, 2027]) {
      for (const namSinh of [1960, 1975, 1990, 2004, 2015]) {
        gom(phongThuyNamCaNhan(nam, namSinh, true));
        gom(phongThuyNamCaNhan(nam, namSinh, false));
      }
    }
    expect(chuoi.length).toBeGreaterThan(100);
    for (const s of chuoi) expect(s).not.toMatch(/\{[^{}]*\}/);
  });
});
