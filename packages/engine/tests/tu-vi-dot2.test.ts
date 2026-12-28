/**
 * Tử Vi — bổ sung đợt 2 (27/12/2026): Mệnh chủ/Thân chủ, độ sáng sao, tiểu hạn, lưu diệu, lưu tứ hóa, sao Lưu Hà.
 *
 * Oracle: iztro 2.7.1 (chỉ dùng trong test, commit như file tu-vi-full.test.ts) + THÍ DỤ TRONG CHÍNH NGUỒN VĂN BẢN
 * (cổ thư 《紫微斗數全書》卷二, Toàn Tập QNB, Minh Tuệ, hocvienlyso Chương 4/8/38/39). Nguồn của từng bảng ở data/tu-vi/.
 */
import { describe, it, expect, beforeAll } from 'vitest';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { astro } from 'iztro';
import type { Config } from 'iztro/lib/data/types';
import type { ChartInput, Gender } from '../src/engine/types';
import { CHI } from '../src/engine/rules';
import { chiIndex } from '../src/engine/can-chi';
import {
  anLuuDieu,
  buildLaSoTuVi,
  DANH_MUC_SAO,
  DO_SANG_THEO_SAO,
  LUU_DIEU,
  luuNienTuVi,
  luuTuHoaCuaCan,
  MENH_THAN_CHU,
  MUC_DO_SANG,
  TIEU_HAN,
  maDoSang,
  type LaSoTuVi,
} from '../src/tu-vi';
import { chiTai } from '../src/tu-vi/dung-chung';

// ── cấu hình iztro: y như tu-vi-full.test.ts ──
const CAU_HINH: Config = {
  yearDivide: 'normal',
  horoscopeDivide: 'normal',
  dayDivide: 'current',
  ageDivide: 'normal',
  algorithm: 'default',
  language: 'vi-VN',
  mutagens: { Nhâm: ['Thiên Lương', 'Tử Vi', 'Thiên Phủ', 'Vũ Khúc'] },
};
astro.config(CAU_HINH);
type Astrolabe = ReturnType<typeof astro.bySolar>;
const IZTRO_COMMIT = '1a7f2a9e37b0eef91d4928e37aa3c768102a6f39';

const thuMucData = fileURLToPath(new URL('../data/tu-vi/', import.meta.url));
const docJson = (f: string): any => JSON.parse(readFileSync(join(thuMucData, f), 'utf8'));

const iGioIztro = (gio: number): number => Math.floor((gio + 1) / 2) % 12;
const laSo = (y: number, m: number, d: number, h: number, gender: Gender): LaSoTuVi =>
  buildLaSoTuVi({ calendar: 'duong', date: { year: y, month: m, day: d }, hour: h, minute: 30, gender, tz: 7 });
const iztroCua = (c: ChartInput): Astrolabe => iztroIztro(c, 'default');
/** Lập astrolabe iztro của một mốc sinh với thuật toán chỉ định (zhongzhou = Mệnh chủ theo chi năm) rồi trả về cấu hình mặc định */
function iztroIztro(c: ChartInput, algorithm: 'default' | 'zhongzhou'): Astrolabe {
  astro.config({ ...CAU_HINH, algorithm });
  try {
    return astro.bySolar(`${c.date.year}-${String(c.date.month).padStart(2, '0')}-${String(c.date.day).padStart(2, '0')}`, iGioIztro(c.hour), c.gender === 'nam' ? 'male' : 'female', false, 'vi-VN');
  } finally {
    astro.config(CAU_HINH);
  }
}

interface Moc {
  input: ChartInput;
  lsv: LaSoTuVi;
  iz: Astrolabe;
}
/** 19 năm sinh (1940–2030) × 2 tháng × 4 giờ (có Tý muộn 23h) × 2 giới = 304 lá */
const CAC_MOC: Moc[] = [];
beforeAll(() => {
  for (let y = 1940; y <= 2030; y += 5) {
    for (const m of [3, 9]) {
      for (const h of [2, 10, 17, 23]) {
        for (const gender of ['nam', 'nu'] as Gender[]) {
          const input: ChartInput = { calendar: 'duong', date: { year: y, month: m, day: 12 }, hour: h, minute: 30, gender, tz: 7 };
          CAC_MOC.push({ input, lsv: laSo(y, m, 12, h, gender), iz: iztroCua(input) });
        }
      }
    }
  }
});

describe('Tử Vi đợt 2 — Mệnh chủ / Thân chủ (命主/身主)', () => {
  it('bảng 12 chi của Mệnh chủ và Thân chủ là cổ thư 安命主/安身主; nguồn đủ', () => {
    expect(MENH_THAN_CHU.menhChu).toEqual({ Tý: 'Tham Lang', Sửu: 'Cự Môn', Dần: 'Lộc Tồn', Mão: 'Văn Khúc', Thìn: 'Liêm Trinh', Tỵ: 'Vũ Khúc', Ngọ: 'Phá Quân', Mùi: 'Vũ Khúc', Thân: 'Liêm Trinh', Dậu: 'Văn Khúc', Tuất: 'Lộc Tồn', Hợi: 'Cự Môn' });
    expect(MENH_THAN_CHU.thanChu).toEqual({ Tý: 'Hỏa Linh', Sửu: 'Thiên Tướng', Dần: 'Thiên Lương', Mão: 'Thiên Đồng', Thìn: 'Văn Xương', Tỵ: 'Thiên Cơ', Ngọ: 'Hỏa Linh', Mùi: 'Thiên Tướng', Thân: 'Thiên Lương', Dậu: 'Thiên Đồng', Tuất: 'Văn Xương', Hợi: 'Thiên Cơ' });
    expect(MENH_THAN_CHU.menhChuMacDinh).toBe('chi năm sinh');
    expect(MENH_THAN_CHU.khoQuyet).toContain('贪狼子宫，巨门丑亥宫');
    expect(MENH_THAN_CHU.khoQuyet).toContain('子午人火玲星');
    expect(MENH_THAN_CHU.khoQuyet).toContain('Phàm mệnh đều lấy Chi năm sinh làm chủ');
    expect(MENH_THAN_CHU.nguon.every((n) => n.includes('http'))).toBe(true);
    const f = docJson('menh-than-chu.json');
    expect(f.source).toContain('http');
    expect(f.source).toContain(IZTRO_COMMIT);
  });

  it('mặc định: Mệnh chủ theo chi NĂM SINH (= iztro algorithm zhongzhou), Thân chủ theo chi năm sinh (= iztro body)', () => {
    // iztro tính soul lúc LẬP lá số → phải lập lại astrolabe sau khi đổi cấu hình
    const zhongzhou = new Map(CAC_MOC.map(({ input, lsv }) => [lsv, iztroIztro(input, 'zhongzhou')]));
    for (const { lsv, iz } of CAC_MOC) {
        expect(lsv.menhChu.theo, lsv.input.ngayDuong).toBe('chi năm sinh');
        expect(lsv.menhChu.chiTra).toBe(lsv.namCanChi.split(' ')[1]);
        expect([lsv.menhChu.ten, lsv.thanChu.ten === 'Hỏa Linh' ? 'Hỏa Tinh' : lsv.thanChu.ten]).toEqual([zhongzhou.get(lsv)!.soul, iz.body]);
        expect(lsv.thanChu).toMatchObject({ theo: 'chi năm sinh', chiTra: lsv.namCanChi.split(' ')[1] });
        // phuongAnKhac = cách lấy theo chi cung Mệnh (cổ thư Toàn Thư / iztro mặc định)
        expect(lsv.menhChu.phuongAnKhac).toEqual({ theo: 'chi cung Mệnh', ten: MENH_THAN_CHU.menhChu[lsv.menhCung.chi]!, chiTra: lsv.menhCung.chi });
    }
  });

  it('tùy chọn menhChuTheo = "chi cung Mệnh" (= iztro mặc định): khớp iz.soul trên 304 lá; viTri là đúng chi của sao trong lá số', () => {
    for (const { input, lsv, iz } of CAC_MOC) {
      const l2 = buildLaSoTuVi(input, { menhChuTheo: 'chi cung Mệnh' });
      expect(l2.menhChu, lsv.input.ngayDuong).toMatchObject({ theo: 'chi cung Mệnh', chiTra: l2.menhCung.chi, ten: iz.soul });
      expect(l2.menhChu.phuongAnKhac).toEqual({ theo: 'chi năm sinh', ten: MENH_THAN_CHU.menhChu[lsv.namCanChi.split(' ')[1]!], chiTra: lsv.namCanChi.split(' ')[1] });
      // viTri: chi của sao tên đó trong lá số (Hỏa Linh = cả Hỏa Tinh lẫn Linh Tinh)
      for (const chu of [l2.menhChu, l2.thanChu]) {
        const cacSao = chu.ten === 'Hỏa Linh' ? ['Hỏa Tinh', 'Linh Tinh'] : [chu.ten];
        expect([...chu.viTri].sort()).toEqual(cacSao.flatMap((t) => l2.viTriSaoTatCa[t] ?? []).sort());
      }
    }
  });

  it('Thân chủ tuổi Tý/Ngọ: cổ thư ghi 火玲星 → engine "Hỏa Linh"; iztro lấy Hỏa Tinh cho cả hai (khác biệt đã ghi nhận)', () => {
    expect(MENH_THAN_CHU.thanChuIztro).toEqual({ ...MENH_THAN_CHU.thanChu, Tý: 'Hỏa Tinh', Ngọ: 'Hỏa Tinh' });
    const ty = CAC_MOC.find((m) => m.lsv.namCanChi.endsWith(' Tý'))!;
    expect(ty.lsv.thanChu.ten).toBe('Hỏa Linh');
    expect(ty.iz.body).toBe('Hỏa Tinh');
    expect(ty.lsv.thanChu.viTri.length).toBe(2);
  });

  it('thí dụ cổ thư: 「假如午宫安命寻破军星在何宫即命主也」 — lá có Mệnh an Ngọ → Mệnh chủ (theo cung Mệnh) = Phá Quân; thí dụ Minh Tuệ: tuổi Dậu → Văn Khúc', () => {
    const m = CAC_MOC.find((x) => x.lsv.menhCung.chi === 'Ngọ')!;
    expect(buildLaSoTuVi(m.input, { menhChuTheo: 'chi cung Mệnh' }).menhChu.ten).toBe('Phá Quân');
    const dau = CAC_MOC.find((x) => x.lsv.namCanChi.endsWith(' Dậu'))!;
    expect(dau.lsv.menhChu.ten).toBe('Văn Khúc');
    expect(dau.lsv.menhChu.viTri).toEqual(dau.lsv.viTriSaoTatCa['Văn Khúc']);
  });
});

describe('Tử Vi đợt 2 — độ sáng sao (庙/旺/得地/利益/平和/不得地/落陷)', () => {
  const CHINH_TINH_14 = ['Tử Vi', 'Thiên Cơ', 'Thái Dương', 'Vũ Khúc', 'Thiên Đồng', 'Liêm Trinh', 'Thiên Phủ', 'Thái Âm', 'Tham Lang', 'Cự Môn', 'Thiên Tướng', 'Thiên Lương', 'Thất Sát', 'Phá Quân'];

  it('7 mức có tên Việt + chữ Hán cổ thư; 21 sao trong bảng (20 sao iztro + Lộc Tồn)', () => {
    expect(Object.fromEntries(Object.entries(MUC_DO_SANG).map(([k, v]) => [k, [v.ten, v.tenHan]]))).toEqual({
      miao: ['Miếu', '庙'], wang: ['Vượng', '旺'], de: ['Đắc', '得地'], li: ['Lợi', '利益'], ping: ['Bình', '平和'], bu: ['Bất', '不得地'], xian: ['Hãm', '落陷'],
    });
    expect(Object.keys(DO_SANG_THEO_SAO).sort()).toEqual([...CHINH_TINH_14, 'Văn Xương', 'Văn Khúc', 'Hỏa Tinh', 'Linh Tinh', 'Kình Dương', 'Đà La', 'Lộc Tồn'].sort());
    for (const t of CHINH_TINH_14) expect(DANH_MUC_SAO.find((s) => s.ten === t)!.nhom, t).toBe('chính tinh');
    expect(Object.values(DO_SANG_THEO_SAO).flatMap((b) => Object.values(b))).toHaveLength(240);
    expect(maDoSang('Thiên Mã', 'Dần')).toBeUndefined();
  });

  it('mọi (sao, chi) có brightness mà iztro đặt được trên 304 lá đều đúng bằng bảng cổ thư (Văn Xương/Văn Khúc/Hỏa/Linh/Kình/Đà chỉ đặt được ở một phần chi); trường doSang của engine tra đúng bảng', () => {
    const gom = new Map<string, string>();
    for (const { lsv, iz } of CAC_MOC) {
      for (const p of iz.palaces) {
        for (const st of [...p.majorStars, ...p.minorStars]) {
          if (!st.brightness) continue;
          const k = `${st.name}@${p.earthlyBranch}`;
          if (gom.has(k)) expect(gom.get(k), k).toBe(st.brightness);
          gom.set(k, st.brightness);
        }
      }
      for (const c of lsv.cung12) {
        for (const x of c.saoTatCa) {
          const muc = maDoSang(x.ten, c.chi);
          expect(x.doSang, `${x.ten}@${c.chi}`).toBe(muc ? MUC_DO_SANG[muc].ten : undefined);
        }
      }
    }
    const bang = Object.entries(DO_SANG_THEO_SAO).flatMap(([ten, b]) => Object.entries(b).map(([chi, muc]) => [`${ten}@${chi}`, MUC_DO_SANG[muc].ten] as const));
    const bangIz = new Map<string, string>(bang.filter(([k]) => !k.startsWith('Lộc Tồn@')));
    // 14 chính tinh phủ đủ 12 chi; sao an theo giờ/năm chỉ đến được một phần chi (Văn Xương/Văn Khúc: Tỵ Thân Dần Hợi…)
    expect(CHINH_TINH_14.every((t) => CHI.every((c) => gom.has(`${t}@${c}`)))).toBe(true);
    expect(gom.size).toBeGreaterThanOrEqual(198);
    expect([...gom.keys()].filter((k) => !bangIz.has(k))).toEqual([]);
    expect([...gom].sort()).toEqual([...gom].map(([k]) => [k, bangIz.get(k)!] as const).sort());
  });

  it('Lộc Tồn luôn Miếu (8 chi cổ thư liệt kê — iztro không có bảng); sao ngoài bảng không có trường doSang', () => {
    expect(DO_SANG_THEO_SAO['Lộc Tồn']).toEqual(Object.fromEntries(['Tý', 'Dần', 'Mão', 'Tỵ', 'Ngọ', 'Thân', 'Dậu', 'Hợi'].map((c) => [c, 'miao'])));
    for (const { lsv } of CAC_MOC) {
      const loc = lsv.cung12.find((c) => c.saoTatCa.some((s) => s.ten === 'Lộc Tồn'))!;
      expect(loc.saoTatCa.find((s) => s.ten === 'Lộc Tồn')!.doSang).toBe('Miếu');
      for (const c of lsv.cung12) for (const s of c.saoTatCa) if (!(s.ten in DO_SANG_THEO_SAO)) expect(s.doSang, s.ten).toBeUndefined();
    }
  });

  it('bảng theo sao tái tạo đúng từng ô của bảng cổ thư (bangCoThu) qua chữ tắt một chữ của sao', () => {
    const f = docJson('do-sang.json');
    expect(f.source).toContain('revid 1963110');
    expect(f.source).toContain(IZTRO_COMMIT);
    // chữ tắt của cổ thư (机府月相梁破禄…): sao → một chữ
    const TAT = { 'Tử Vi': '紫', 'Thiên Cơ': '机', 'Thái Dương': '日', 'Vũ Khúc': '武', 'Thiên Đồng': '同', 'Liêm Trinh': '廉', 'Thiên Phủ': '府', 'Thái Âm': '月', 'Tham Lang': '贪', 'Cự Môn': '巨', 'Thiên Tướng': '相', 'Thiên Lương': '梁', 'Thất Sát': '杀', 'Phá Quân': '破', 'Văn Xương': '昌', 'Văn Khúc': '曲', 'Hỏa Tinh': '火', 'Linh Tinh': '铃', 'Kình Dương': '羊', 'Đà La': '陀', 'Lộc Tồn': '禄' };
    expect(Object.keys(TAT).sort()).toEqual(Object.keys(DO_SANG_THEO_SAO).sort());
    for (const chi of CHI) {
      const lapLai = Object.fromEntries(Object.keys(MUC_DO_SANG).map((muc) => [muc, Object.entries(DO_SANG_THEO_SAO).filter(([, b]) => b[chi] === muc).map(([ten]) => TAT[ten as keyof typeof TAT]).join('')]));
      const goc: Record<string, string | null> = f.bangCoThu[chi];
      for (const muc of Object.keys(MUC_DO_SANG)) expect([...(lapLai[muc] ?? '')].sort(), `${chi}.${muc}`).toEqual([...(goc[muc] ?? '')].sort());
    }
  });
});

describe('Tử Vi đợt 2 — tiểu hạn (小限)', () => {
  it('bảng: 4 nhóm chi năm → cung khởi 1 tuổi; nam thuận nữ nghịch; cổ thư 安小限诀', () => {
    expect(TIEU_HAN.cungKhoiTheoChiNam).toEqual({
      Tý: 'Tuất', Thìn: 'Tuất', Thân: 'Tuất', Dần: 'Thìn', Ngọ: 'Thìn', Tuất: 'Thìn', Tỵ: 'Mùi', Dậu: 'Mùi', Sửu: 'Mùi', Hợi: 'Sửu', Mão: 'Sửu', Mùi: 'Sửu',
    });
    expect(TIEU_HAN.chieu).toEqual({ nam: 'thuận', nu: 'nghịch' });
    expect(TIEU_HAN.tuoiKhoi).toBe(1);
    expect(TIEU_HAN.khoQuyet).toContain('寅午戌人起辰宫，申子辰人自戌宫，巳酉丑人起未宫，亥卯未人起丑宫');
    expect(TIEU_HAN.khoQuyet).toContain('男俱顺数不论阴阳女俱逆数');
    expect(TIEU_HAN.khoQuyet).toContain('mỗi năm một cung, nam thì đi thuận nữ đi nghịch');
    expect(TIEU_HAN.nguon.every((n) => n.includes('http'))).toBe(true);
    expect(TIEU_HAN.dongHanTuoiNho).toEqual({ '1': 'Mệnh', '2': 'Tài Bạch', '3': 'Tật Ách', '4': 'Phu Thê', '5': 'Phúc Đức', '6': 'Quan Lộc' });
  });

  it('khớp iztro horoscope().age (tuổi mụ + chi cung) trên 304 lá × 3 năm; năm trước năm sinh → null', () => {
    let soNam = 0;
    for (const { lsv, iz } of CAC_MOC) {
      for (const nam of [lsv.namAmSinh + 1, lsv.namAmSinh + 12, lsv.namAmSinh + 37]) {
        const age = iz.horoscope(`${nam}-6-1`).age;
        const th = luuNienTuVi(lsv, nam).tieuHan!;
        expect([th.tuoiMu, th.chi], `${lsv.input.ngayDuong} / ${nam}`).toEqual([age.nominalAge, age.earthlyBranch]);
        expect(th.tenCung).toBe(lsv.cung12.find((c) => c.chi === th.chi)!.tenCung);
        soNam++;
      }
      if (lsv.namAmSinh > 1900) expect(luuNienTuVi(lsv, lsv.namAmSinh - 1).tieuHan).toBeNull();
    }
    expect(soNam).toBe(CAC_MOC.length * 3);
  });

  it('thí dụ Minh Tuệ (năm Mão): nam tuổi Dần 2 tuổi, nam tuổi Hợi 5 tuổi, nữ tuổi Sửu 3 tuổi — tiểu hạn đều ở Tỵ', () => {
    expect(luuNienTuVi(laSo(2022, 6, 1, 10, 'nam'), 2023).tieuHan).toMatchObject({ tuoiMu: 2, chi: 'Tỵ' }); // Nhâm Dần
    expect(luuNienTuVi(laSo(2019, 6, 1, 10, 'nam'), 2023).tieuHan).toMatchObject({ tuoiMu: 5, chi: 'Tỵ' }); // Kỷ Hợi
    expect(luuNienTuVi(laSo(2021, 6, 1, 10, 'nu'), 2023).tieuHan).toMatchObject({ tuoiMu: 3, chi: 'Tỵ' }); // Tân Sửu
  });
});

describe('Tử Vi đợt 2 — lưu diệu + lưu tứ hóa của năm', () => {
  /** iztro gọi Kình Dương là "Lưu Dương" và lưu Niên Giải là "Niên Giải" */
  const TEN_IZTRO: Record<string, string> = { 'Lưu Kình': 'Lưu Dương', 'Lưu Niên Giải': 'Niên Giải' };
  const luuDieuIztro = (iz: Astrolabe, nam: number) =>
    ((iz.horoscope(`${nam}-6-1`).yearly as unknown as { stars: Array<Array<{ name: string; scope: string }>> }).stars ?? [])
      .flatMap((ds, i) => ds.filter((s) => s.scope === 'yearly').map((s) => `${s.name}@${chiTai(i + 2)}`)).sort();

  it('11 lưu diệu khai báo đủ nguồn; bảng lưu diệu = bảng sao bản mệnh (an giống nguyên cục)', () => {
    expect(LUU_DIEU.map((d) => d.ten)).toEqual(['Lưu Khôi', 'Lưu Việt', 'Lưu Lộc', 'Lưu Kình', 'Lưu Đà', 'Lưu Xương', 'Lưu Khúc', 'Lưu Mã', 'Lưu Loan', 'Lưu Hỷ', 'Lưu Niên Giải']);
    for (const d of LUU_DIEU) expect(d.nguon.includes('http'), d.ten).toBe(true);
    for (const { lsv } of CAC_MOC) {
      const [canNam, chiNam] = lsv.namCanChi.split(' ') as [string, string];
      const ds = anLuuDieu(canNam, chiNam);
      for (const d of LUU_DIEU) {
        if (!d.giongSaoBanMenh) continue;
        // năm lưu niên = chính năm sinh → lưu diệu phải đứng đúng chỗ sao bản mệnh
        expect(ds.find((x) => x.ten === d.ten)!.chi, d.ten).toBe(lsv.viTriSaoTatCa[d.giongSaoBanMenh]![0]);
      }
      const vi = Object.fromEntries(ds.map((x) => [x.ten, x.chi]));
      expect(vi['Lưu Kình']).toBe(chiTai(chiIndex(vi['Lưu Lộc']!) + 1));
      expect(vi['Lưu Đà']).toBe(chiTai(chiIndex(vi['Lưu Lộc']!) - 1));
    }
  });

  it('khớp iztro horoscope().yearly.stars (11 sao × chi) và yearly.mutagen (lưu tứ hóa) trên 304 lá × 3 năm', () => {
    for (const { lsv, iz } of CAC_MOC) {
      for (const nam of [lsv.namAmSinh + 1, lsv.namAmSinh + 12, lsv.namAmSinh + 37]) {
        const ln = luuNienTuVi(lsv, nam);
        const engine = ln.luuDieu.map((x) => `${TEN_IZTRO[x.ten] ?? x.ten}@${x.chi}`).sort();
        expect(engine, `${lsv.input.ngayDuong} / ${nam}`).toEqual(luuDieuIztro(iz, nam));
        expect(engine.length).toBe(11);
        const mutagen = (iz.horoscope(`${nam}-6-1`).yearly as unknown as { mutagen: string[] }).mutagen;
        expect(Object.keys(ln.luuTuHoa), `${lsv.input.ngayDuong} / ${nam}`).toEqual(mutagen);
        expect(Object.values(ln.luuTuHoa)).toEqual(['Lộc', 'Quyền', 'Khoa', 'Kỵ']);
      }
    }
  });

  it('thí dụ cổ thư 「假如己丑流年流禄在午、流羊在未、流陀在巳」', () => {
    const vi = Object.fromEntries(anLuuDieu('Kỷ', 'Sửu').map((x) => [x.ten, x.chi]));
    expect([vi['Lưu Lộc'], vi['Lưu Kình'], vi['Lưu Đà']]).toEqual(['Ngọ', 'Mùi', 'Tỵ']);
    expect(Object.entries(luuTuHoaCuaCan('Kỷ')).map(([s, l]) => `${s} ${l}`)).toEqual(['Vũ Khúc Lộc', 'Tham Lang Quyền', 'Thiên Lương Khoa', 'Văn Khúc Kỵ']);
  });

  it('thí dụ Toàn Tập §53: năm Giáp Tý lưu Văn Xương ở Tỵ, năm Ất Sửu ở Ngọ; §57 Dịch Mã: năm Tý → Dần, năm Hợi → Tỵ', () => {
    const vi = (can: string, chi: string) => Object.fromEntries(anLuuDieu(can, chi).map((x) => [x.ten, x.chi]));
    expect([vi('Giáp', 'Tý')['Lưu Xương'], vi('Ất', 'Sửu')['Lưu Xương']]).toEqual(['Tỵ', 'Ngọ']);
    expect([vi('Giáp', 'Tý')['Lưu Mã'], vi('Quý', 'Hợi')['Lưu Mã']]).toEqual(['Dần', 'Tỵ']);
  });
});

describe('Tử Vi đợt 2 — sao Lưu Hà (流霞) và các sao được điền nguồn', () => {
  it('Lưu Hà: an theo can năm sinh; thí dụ Bài 10 (Đinh Mão → Thìn) và Chương 38 (Giáp → Dậu); không có trong iztro', () => {
    const lh = DANH_MUC_SAO.find((s) => s.ten === 'Lưu Hà')!;
    expect(lh.tenHan).toBe('流霞');
    expect(lh.anTheo).toBe('can năm');
    expect(lh.nguonIztro).toBeNull();
    expect(lh.ma).toEqual({ Giáp: 'Dậu', Ất: 'Tuất', Bính: 'Mùi', Đinh: 'Thìn', Mậu: 'Tỵ', Kỷ: 'Ngọ', Canh: 'Thân', Tân: 'Mão', Nhâm: 'Hợi', Quý: 'Dần' });
    expect(laSo(1987, 6, 1, 10, 'nam').viTriSaoTatCa['Lưu Hà']).toEqual(['Thìn']); // Đinh Mão
    expect(laSo(1984, 6, 1, 10, 'nam').viTriSaoTatCa['Lưu Hà']).toEqual(['Dậu']); // Giáp Tý
    const f = docJson('sao-tap-quy.json');
    const goc = f.sao.find((s: any) => s.ten === 'Lưu Hà');
    expect(goc.bienThe['Toàn Tập (QNB) §58 / Mệnh Lý Sách Ẩn (engine không theo)']).toEqual({ ...lh.ma, Đinh: 'Thân', Canh: 'Thìn' });
  });

  it('7 sao + vòng Tướng Tinh (13 mục) trước đây chỉ có iztro nay đều có khẩu quyết văn bản', () => {
    for (const ten of ['Phi Liêm', 'Thiên Đức', 'Nguyệt Đức', 'Niên Giải', 'Thiên Vu', 'Thiên Nguyệt', 'Âm Sát']) {
      const s = DANH_MUC_SAO.find((x) => x.ten === ten)!;
      expect(s.khoQuyet, ten).toContain('hocvienlyso Chương 4');
      expect(s.nguonGiaoTrinh, ten).toContain('http');
    }
    expect(DANH_MUC_SAO.find((s) => s.ten === 'Nguyệt Đức')!.ghiChu).toContain('月德星从子上起子');
    const tuongTinh = DANH_MUC_SAO.filter((s) => s.nhom === 'vòng-12-cung' && s.ten === 'Tướng Tinh');
    expect(tuongTinh).toHaveLength(1);
    expect(tuongTinh[0]!.khoQuyet).toContain('寅午戍年將星午');
  });
});
