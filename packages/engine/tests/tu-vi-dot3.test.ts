/**
 * Tử Vi — bổ sung đợt 3 (27/12/2026): Đấu quân + lưu tháng (流月), 截路空亡 cổ thư (Triệt Lộ/Không Vong — sao tùy chọn),
 * 旬中空亡 cổ thư (= Tuần Không), lưu tinh truyền thống Việt (Chương 39, Phong Nguyên).
 *
 * Oracle: iztro 2.7.1 (chỉ dùng trong test, commit như file tu-vi-full.test.ts) + NGUYÊN VĂN + THÍ DỤ TRONG NGUỒN
 * (cổ thư 《紫微斗數全書》卷二 trên zh.wikisource; hocvienlyso Chương 9, Chương 39; Phong Nguyên). Nguồn từng bảng ở data/tu-vi/.
 */
import { describe, it, expect, beforeAll } from 'vitest';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { astro } from 'iztro';
import type { Config } from 'iztro/lib/data/types';
import { Lunar } from 'lunar-typescript';
import type { ChartInput, Gender } from '../src/engine/types';
import { CAN, CHI } from '../src/engine/rules';
import { chiIndex } from '../src/engine/can-chi';
import {
  anLuuTinhViet,
  anSao,
  buildLaSoTuVi,
  CAC_KIEU_LUU_THANG,
  DAU_QUAN,
  dauQuanCuaNam,
  LUU_TINH_VIET,
  luuNienTuVi,
  tuanKhongCua,
  thangHieuDung,
  CACH_XU_LY_THANG_NHUAN,
  CHE_DO_THANG_NHUAN,
  CHE_DO_THANG_NHUAN_CT,
  type KieuLuuThang,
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

const thuMucData = fileURLToPath(new URL('../data/tu-vi/', import.meta.url));
const thuMucRaw = fileURLToPath(new URL('../../../docs/tham-khao/raw/', import.meta.url));
const docJson = (f: string): any => JSON.parse(readFileSync(join(thuMucData, f), 'utf8'));
const raw = (...p: string[]): string => readFileSync(join(thuMucRaw, ...p), 'utf8');

const iGioIztro = (gio: number): number => Math.floor((gio + 1) / 2) % 12;
const laSo = (c: ChartInput): LaSoTuVi => buildLaSoTuVi(c);
/** Lập astrolabe iztro của một mốc sinh với thuật toán chỉ định rồi trả về cấu hình mặc định (soul/body tính lúc lập lá số) */
function iztroCua(c: ChartInput, algorithm: 'default' | 'zhongzhou' = 'default'): Astrolabe {
  astro.config({ ...CAU_HINH, algorithm });
  try {
    return astro.bySolar(`${c.date.year}-${String(c.date.month).padStart(2, '0')}-${String(c.date.day).padStart(2, '0')}`, iGioIztro(c.hour), c.gender === 'nam' ? 'male' : 'female', false, 'vi-VN');
  } finally {
    astro.config(CAU_HINH);
  }
}
const saoIztro = (iz: Astrolabe): Map<string, string[]> => {
  const m = new Map<string, string[]>();
  for (const p of iz.palaces) {
    for (const s of [...(p.majorStars ?? []), ...(p.minorStars ?? []), ...(p.adjectiveStars ?? [])]) {
      if (!s.name) continue;
      m.set(s.name, [...(m.get(s.name) ?? []), p.earthlyBranch]);
    }
  }
  return m;
};

interface Moc {
  input: ChartInput;
  lsv: LaSoTuVi;
  iz: Astrolabe;
}
/** 19 năm sinh (1940–2030) × 2 tháng × 4 giờ × 2 giới = 304 lá (sinh tháng thường, ngày 12 — không dính quy ước tháng nhuận của iztro) */
const CAC_MOC: Moc[] = [];
beforeAll(() => {
  for (let y = 1940; y <= 2030; y += 5) {
    for (const m of [3, 9]) {
      for (const h of [2, 10, 17, 23]) {
        for (const gender of ['nam', 'nu'] as Gender[]) {
          const input: ChartInput = { calendar: 'duong', date: { year: y, month: m, day: 12 }, hour: h, minute: 30, gender, tz: 7 };
          CAC_MOC.push({ input, lsv: laSo(input), iz: iztroCua(input) });
        }
      }
    }
  }
});

describe('Tử Vi đợt 3 — Đấu quân (斗君) + lưu tháng (流月)', () => {
  it('data: khẩu quyết cổ thư 安斗君诀 là chuỗi con nguyên văn của wikitext; 3 biến thể Chương 9 là chuỗi con nguyên văn của trang đã tải; trích iztro đúng file mã nguồn', () => {
    const f = docJson('dau-quan-luu-thang.json');
    expect(f.source).toContain('http');
    const wiki = raw('tu-vi-co-thu', 'zi-wei-dou-shu-quan-shu-juan-2.wiki.txt');
    const cacDong = DAU_QUAN.khoQuyet.split(' ‖ ');
    expect(cacDong).toEqual(['安斗君诀 即月将星是也', '于流年太岁宫起正月逆至本生月，又从本生月起子顺数至本生时安斗君。', '大岁宫中便起正，逆寻生月即留停，又从生月宫轮子，顺至生时镇斗星。']);
    for (const d of cacDong) expect(wiki, d).toContain(d);
    expect(f.dauQuan.khoQuyetDong).toEqual({ tieuDe: 145, dang: 147, tho: 149 });
    const c9 = raw('tu-vi-giao-trinh', 'hocvienlyso.org', 'chuong-9-luu-nguyet-han.txt');
    expect(f.luuThang.bienThe.map((b: { kieu: string }) => b.kieu)).toEqual(['tieu-han-nguoc', 'tieu-han-thuan', 'tieu-han']);
    for (const b of f.luuThang.bienThe) expect(c9, b.kieu).toContain(b.khoQuyet);
    expect(f.luuThang.loiCuaTacGia).toContain('thường người ta hay dùng cách thứ nhất');
    const iz = raw('iztro', 'src', 'astro', 'FunctionalAstrolabe.ts');
    expect(f.dauQuan.iztro.trichCode.split('\n')).toHaveLength(11);
    expect(iz).toContain(f.dauQuan.iztro.trichCode);
    expect(f.dauQuan.iztro.trichCode).toContain('流年地支逆数到生月所在宫位，再从该宫位顺数到生时，为正月所在宫位，之后每月一宫');
    expect(f.dauQuan.iztro.nguon).toContain('github.com/SylarLong/iztro');
    expect([...CAC_KIEU_LUU_THANG]).toEqual(['dau-quan', 'tieu-han-nguoc', 'tieu-han-thuan', 'tieu-han']);
    expect(DAU_QUAN.macDinh).toBe('dau-quan');
    expect(DAU_QUAN.nguon.every((n) => n.includes('http'))).toBe(true);
  });

  it('Đấu quân của năm XEM = năm sinh trùng sao Đẩu Quân bản mệnh của chính lá số (cùng công thức cổ thư) trên 304 lá', () => {
    for (const { lsv } of CAC_MOC) {
      const chiNamSinh = lsv.namCanChi.split(' ')[1]!;
      const dq = dauQuanCuaNam(lsv, chiNamSinh, null, 'dau-quan');
      expect(dq?.chi, lsv.input.ngayDuong).toBe(lsv.viTriSaoTatCa['Đẩu Quân']?.[0]);
    }
  });

  it('lưu tháng (mặc định: cổ thư) khớp iztro horoscope().monthly trên 304 lá × 3 năm × 12 tháng; 12 tháng đi liên tiếp thuận', () => {
    let soO = 0;
    for (const { input, lsv, iz } of CAC_MOC) {
      const namSinh = lsv.namAmSinh;
      for (const nam of [2024, 2026, Math.min(namSinh + 7, 2099)]) {
        const ln = luuNienTuVi(lsv, nam);
        expect(ln.dauQuan?.kieu, `${lsv.input.ngayDuong} / ${nam}`).toBe('dau-quan');
        expect(ln.luuThang).toHaveLength(12);
        const chiDau = chiIndex(ln.dauQuan!.chi);
        for (let m = 1; m <= 12; m++) {
          const t = ln.luuThang[m - 1]!;
          expect(t, `${lsv.input.ngayDuong} / ${nam} / tháng ${m}`).toEqual({ thang: m, chi: chiTai(chiDau + m - 1), tenCung: lsv.cung12.find((c) => c.chi === chiTai(chiDau + m - 1))!.tenCung });
          // ngày 10 tháng thường của tháng âm m năm âm lịch nam → iztro trả cung giữ lưu tháng
          const ngay = Lunar.fromYmd(nam, m, 10).getSolar().toYmd();
          const h = iz.horoscope(ngay).monthly;
          expect(h.index, `${lsv.input.ngayDuong} / ${ngay}`).toBeGreaterThanOrEqual(0);
          expect(iz.palace(h.index)!.earthlyBranch, `${lsv.input.ngayDuong} / ${ngay}`).toBe(t.chi);
          soO++;
        }
      }
    }
    expect(soO).toBe(304 * 3 * 12);
  });

  it('người sinh THÁNG NHUẬN sau ngày 15 (5 năm × 2 giờ × 2 giới): chế độ "nửa tháng" (tháng sinh +1) khớp iztro 240/240 ô; chế độ mặc định "theo số tháng" lệch đúng 1 cung', () => {
    // iztro: leapAddition = sinh tháng nhuận && ngày âm > 15 → cộng 1 tháng (= quy ước "nửa tháng" của engine)
    const mau: Array<[number, number, string]> = [[1987, 6, '1987-08-14'], [2020, 4, '2020-06-11'], [2023, 2, '2023-04-10'], [2004, 2, '2004-04-09'], [2009, 5, '2009-07-12']];
    let soO = 0;
    for (const [y, m, dương] of mau) {
      for (const h of [2, 17]) {
        for (const gender of ['nam', 'nu'] as Gender[]) {
          const [yy, mm, dd] = dương.split('-').map(Number) as [number, number, number];
          const input: ChartInput = { calendar: 'duong', date: { year: yy, month: mm, day: dd }, hour: h, minute: 30, gender, tz: 7 };
          const iz = iztroCua(input);
          const vaoAm: ChartInput = { calendar: 'am', date: { year: y, month: m, day: 20, leap: true }, hour: h, minute: 30, gender, tz: 7 };
          const lNua = buildLaSoTuVi(vaoAm, { thangNhuan: 'nua-thang' });
          const lSo = buildLaSoTuVi(vaoAm);
          expect(lNua.thangNhuan, dương).toMatchObject({ thangAm: m, laThangNhuan: true, thangHieuDung: m + 1 });
          expect(lSo.thangNhuan.thangHieuDung, dương).toBe(m);
          expect(lNua.input.ngayDuong.slice(0, 10), dương).toBe(dương); // nhập âm lịch nhuận → cùng một ngày dương
          const lnN = luuNienTuVi(lNua, 2026);
          const lnS = luuNienTuVi(lSo, 2026);
          for (let k = 1; k <= 12; k++) {
            const ngay = Lunar.fromYmd(2026, k, 10).getSolar().toYmd();
            const izChi = iz.palace(iz.horoscope(ngay).monthly.index)!.earthlyBranch;
            expect(lnN.luuThang[k - 1]!.chi, `${dương} ${h}h ${gender} nửa tháng ${ngay}`).toBe(izChi);
            // tháng sinh nhỏ hơn 1 → Đấu quân tiến 1 cung so với iztro
            expect(chiIndex(lnS.luuThang[k - 1]!.chi), `${dương} ${h}h ${gender} số tháng`).toBe((chiIndex(izChi) + 1) % 12);
            soO++;
          }
        }
      }
    }
    expect(soO).toBe(5 * 2 * 2 * 12);
  });

  it('3 biến thể Chương 9 (khởi từ cung tiểu hạn): đúng công thức; năm xem trước năm sinh → không tính được, còn cách cổ thư vẫn tính được', () => {
    const { input, lsv } = CAC_MOC[0]!;
    const nam = 2026;
    const thang = lsv.thangNhuan.thangHieuDung;
    const iGio = iGioIztro(input.hour);
    const tieuHan = luuNienTuVi(lsv, nam).tieuHan!.chi;
    const chiNamXem = luuNienTuVi(lsv, nam).chiNam; // 2026 = Bính Ngọ
    const kyVong: Record<KieuLuuThang, string> = {
      'dau-quan': chiTai(chiIndex(chiNamXem) - (thang - 1) + iGio), // cổ thư: từ cung chi năm xem kể tháng Giêng, nghịch đến tháng sinh, thuận đến giờ sinh
      'tieu-han-nguoc': chiTai(chiIndex(tieuHan) - (thang - 1) + iGio),
      'tieu-han-thuan': chiTai(chiIndex(tieuHan) + (thang - 1) + iGio),
      'tieu-han': tieuHan,
    };
    for (const k of CAC_KIEU_LUU_THANG) {
      const ln = luuNienTuVi(lsv, nam, { luuThang: k });
      expect(ln.dauQuan?.kieu).toBe(k);
      expect(ln.dauQuan?.chi, k).toBe(kyVong[k]);
      expect(ln.luuThang[0]).toMatchObject({ thang: 1, chi: kyVong[k] });
      expect(ln.luuThang).toHaveLength(12);
      expect(ln.quyUoc).toContain(DAU_QUAN.kieu[k]);
    }
    expect(chiNamXem).toBe('Ngọ');
    // năm xem TRƯỚC năm sinh: chưa có tiểu hạn → 3 cách tiểu hạn trả null / rỗng, cách cổ thư vẫn tính
    const tre = CAC_MOC[CAC_MOC.length - 1]!;
    const namTruoc = tre.lsv.namAmSinh - 1;
    for (const k of ['tieu-han-nguoc', 'tieu-han-thuan', 'tieu-han'] as KieuLuuThang[]) {
      const ln = luuNienTuVi(tre.lsv, namTruoc, { luuThang: k });
      expect(ln.tieuHan, k).toBeNull();
      expect(ln.dauQuan, k).toBeNull();
      expect(ln.luuThang, k).toEqual([]);
      expect(ln.quyUoc, k).toContain('KHÔNG tính được');
    }
    const lnCoThu = luuNienTuVi(tre.lsv, namTruoc);
    expect(lnCoThu.dauQuan?.kieu).toBe('dau-quan');
    expect(lnCoThu.luuThang).toHaveLength(12);
  });
});

describe('Tử Vi đợt 3 — 截路空亡 cổ thư (Triệt Lộ, Không Vong — sao tùy chọn) + 旬中空亡 (= Tuần Không)', () => {
  const HAN_CAN = '甲乙丙丁戊己庚辛壬癸';
  const HAN_CHI = '子丑寅卯辰巳午未申酉戌亥';
  const KHAU_QUYET = '甲己申酉宫，乙庚午未宫，丙辛辰巳宫，丁壬寅卯宫，戊癸子丑宫。';
  /** bảng từ口诀 (đọc lại trong test, không dùng bảng của data) */
  const bangTuKhauQuyet = (): [Record<string, string>, Record<string, string>] => {
    const jl: Record<string, string> = {};
    const kv: Record<string, string> = {};
    for (const m of KHAU_QUYET.matchAll(/(..)(..)宫/g)) {
      for (const c of m[1]!) {
        jl[CAN[HAN_CAN.indexOf(c)]!] = CHI[HAN_CHI.indexOf(m[2]![0]!)]!;
        kv[CAN[HAN_CAN.indexOf(c)]!] = CHI[HAN_CHI.indexOf(m[2]![1]!)]!;
      }
    }
    return [jl, kv];
  };

  it('bảng 10 can của Triệt Lộ/Không Vong đúng口诀 安截路空亡诀 (chuỗi con nguyên văn của wikitext); khoQuyet ghi đúng dòng 164/166', () => {
    const [jl, kv] = bangTuKhauQuyet();
    const tq = docJson('sao-tap-quy.json');
    for (const [ten, bang] of [['Triệt Lộ', jl], ['Không Vong', kv]] as const) {
      const s = tq.sao.find((x: { ten: string }) => x.ten === ten);
      expect(s, ten).toMatchObject({ tenHan: ten === 'Triệt Lộ' ? '截路' : '空亡', nhom: 'tạp quỹ', anTheo: 'can năm', canTuyChinh: 'trietLoKongVong' });
      expect(s.ma, ten).toEqual(bang);
      expect(s.khoQuyet, ten).toContain(KHAU_QUYET);
      expect(s.congThuc).toContain('CAN NĂM SINH');
      expect(s.nguonGiaoTrinh).toContain('revid 1963110');
      expect(s.nguonIztro).toContain('github.com/SylarLong/iztro');
    }
    const wiki = raw('tu-vi-co-thu', 'zi-wei-dou-shu-quan-shu-juan-2.wiki.txt').split('\n');
    expect(wiki[163]).toContain('安截路空亡诀 论本生年');
    expect(wiki[165]).toContain(KHAU_QUYET);
    expect(wiki[167]).toContain('安旬中空亡诀 论本生年');
  });

  it('mặc định KHÔNG an 2 sao này; bật tùy chọn trietLoKongVong → mỗi sao đúng 1 cung, có dòng quy ước', () => {
    for (const { input, lsv } of CAC_MOC.slice(0, 40)) {
      expect(lsv.viTriSaoTatCa['Triệt Lộ'], lsv.input.ngayDuong).toBeUndefined();
      expect(lsv.viTriSaoTatCa['Không Vong']).toBeUndefined();
      const [jl, kv] = bangTuKhauQuyet();
      const l2 = buildLaSoTuVi(input, { trietLoKongVong: true });
      const canNam = l2.namCanChi.split(' ')[0]!;
      expect(l2.viTriSaoTatCa['Triệt Lộ'], l2.input.ngayDuong).toEqual([jl[canNam]]);
      expect(l2.viTriSaoTatCa['Không Vong']).toEqual([kv[canNam]]);
      // sao Triệt Không mặc định (theo tháng, Bài 15) vẫn được an; nằm ở cung khác nếu tháng kể khác
      expect(l2.viTriSaoTatCa['Triệt Không']!.length).toBe(2);
      expect(l2.quyUoc.some((q) => q.includes('Tùy chọn đang bật: an thêm Triệt Lộ + Không Vong'))).toBe(true);
      expect(l2.cung12.flatMap((c) => c.saoTatCa.map((s) => s.ten))).toEqual(expect.arrayContaining(['Triệt Lộ', 'Không Vong']));
      expect(lsv.quyUoc.some((q) => q.includes('Tùy chọn đang bật'))).toBe(false);
    }
  });

  it('bật tùy chọn → vị trí trùng iztro mặc định (jielu/kongwang) trên 304 lá; thuật toán zhongzhou của iztro không có 2 sao này', () => {
    for (const { input, lsv, iz } of CAC_MOC) {
      const l2 = buildLaSoTuVi(input, { trietLoKongVong: true });
      const s = saoIztro(iz);
      expect(s.get('Triệt Lộ'), lsv.input.ngayDuong).toEqual(l2.viTriSaoTatCa['Triệt Lộ']);
      expect(s.get('Không Vong'), lsv.input.ngayDuong).toEqual(l2.viTriSaoTatCa['Không Vong']);
    }
    for (const { input } of CAC_MOC.filter((_, i) => i % 16 === 0)) {
      const s = saoIztro(iztroCua(input, 'zhongzhou'));
      expect(s.has('Triệt Lộ')).toBe(false);
      expect(s.has('Không Vong')).toBe(false);
    }
  });

  it('Tuần Không của engine = 旬中空亡 cổ thư (甲子旬中空戌亥…) trên cả 60 can chi', () => {
    const bang: Record<string, [string, string]> = { Tý: ['Tuất', 'Hợi'], Dần: ['Tý', 'Sửu'], Thìn: ['Dần', 'Mão'], Ngọ: ['Thìn', 'Tỵ'], Thân: ['Ngọ', 'Mùi'], Tuất: ['Thân', 'Dậu'] };
    let soCap = 0;
    for (const can of CAN) for (const chi of CHI) {
      if (CAN.indexOf(can) % 2 !== chiIndex(chi) % 2) continue; // chỉ 60 cặp can chi có thật
      soCap++;
      // trong một tuần (10 cặp, khởi can Giáp + chi dương): khoảng cách tới chi khởi tuần = khoảng cách tới can Giáp
      const kc = ((CAN.indexOf(can) - CAN.indexOf('Giáp')) % 10 + 10) % 10;
      const chiDauTuan = CHI.filter((cd) => chiIndex(cd) % 2 === 0 && ((chiIndex(chi) - chiIndex(cd)) % 12 + 12) % 12 === kc);
      expect(chiDauTuan, `${can} ${chi}`).toHaveLength(1);
      expect(tuanKhongCua(can, chi), `${can} ${chi}`).toEqual(bang[chiDauTuan[0]!]);
    }
    expect(soCap).toBe(60);
    const tq = docJson('sao-tap-quy.json');
    const tk = tq.sao.find((x: { ten: string }) => x.ten === 'Tuần Không');
    expect(tk.khoQuyet).toContain('安旬中空亡诀');
    expect(tk.khoQuyet).toContain('甲子旬中空戌亥，甲寅旬中空子丑，甲辰旬中空寅卯， 甲午旬中空辰巳，甲申旬中空午未，甲戌旬中空申酉。');
    const wiki = raw('tu-vi-co-thu', 'zi-wei-dou-shu-quan-shu-juan-2.wiki.txt');
    expect(wiki).toContain('安旬中空亡诀 论本生年');
  });

  it('máy an sao bỏ qua sao tùy chọn đang tắt (không ném lỗi, không thiếu sao gốc)', () => {
    const { lsv } = CAC_MOC[0]!;
    const kqBat = anSao({
      iGio: iGioIztro(CAC_MOC[0]!.input.hour),
      thang: lsv.thangNhuan.thangHieuDung,
      ngay: 12,
      canNam: lsv.namCanChi.split(' ')[0]!,
      chiNam: lsv.namCanChi.split(' ')[1]!,
      cuc: lsv.cuc.so,
      menhChi: lsv.menhCung.chi,
      thanChi: lsv.thanCung.chi,
      gioiTinh: 'nam',
      duongNamAmNu: true,
    });
    expect(kqBat.viTri.has('Triệt Lộ')).toBe(false);
    expect(kqBat.viTri.has('Lộc Tồn')).toBe(true);
  });
});

describe('Tử Vi đợt 3 — lưu tinh truyền thống Việt (Chương 39, Phong Nguyên)', () => {
  it('thí dụ Chương 39: năm Mùi → Lưu Thiên Khốc tại Hợi, Lưu Thiên Hư tại Sửu; bảng = sao Thiên Khốc/Thiên Hư bản mệnh theo chi năm xem (12 chi)', () => {
    const mui = Object.fromEntries(anLuuTinhViet('Kỷ', 'Mùi').map((x) => [x.ten, x.cacChi]));
    expect(mui['Lưu Thiên Khốc']).toEqual(['Hợi']);
    expect(mui['Lưu Thiên Hư']).toEqual(['Sửu']);
    for (const chi of CHI) {
      const kq = Object.fromEntries(anLuuTinhViet('Giáp', chi).map((x) => [x.ten, x.cacChi]));
      // cùng cách an với sao bản mệnh: khoi Ngọ, nghịch (Khốc) / thuận (Hư)
      expect(kq['Lưu Thiên Khốc'], chi).toEqual([chiTai(chiIndex('Ngọ') - chiIndex(chi))]);
      expect(kq['Lưu Thiên Hư'], chi).toEqual([chiTai(chiIndex('Ngọ') + chiIndex(chi))]);
    }
    expect(LUU_TINH_VIET.find((d) => d.ten === 'Lưu Thiên Khốc')).toMatchObject({ khoi: 'Ngọ', chieu: 'nghịch' });
    expect(LUU_TINH_VIET).toHaveLength(4);
  });

  it('thí dụ Phong Nguyên: năm Giáp Dần → Lưu Tuần ở Tý Sửu, Lưu Triệt ở Thân Dậu; Lưu Tuần/Lưu Triệt của năm sinh trùng Tuần Không/Triệt Lộ-Không Vong bản mệnh', () => {
    const gd = Object.fromEntries(anLuuTinhViet('Giáp', 'Dần').map((x) => [x.ten, x.cacChi]));
    expect(gd['Lưu Tuần']).toEqual(['Tý', 'Sửu']);
    expect(gd['Lưu Triệt']).toEqual(['Thân', 'Dậu']);
    for (const { input, lsv } of CAC_MOC) {
      const [canNam, chiNam] = lsv.namCanChi.split(' ') as [string, string];
      const lt = Object.fromEntries(anLuuTinhViet(canNam, chiNam).map((x) => [x.ten, x.cacChi]));
      expect(lt['Lưu Tuần'], lsv.input.ngayDuong).toEqual(lsv.viTriSaoTatCa['Tuần Không']);
      const l2 = buildLaSoTuVi(input, { trietLoKongVong: true });
      expect(lt['Lưu Triệt'], lsv.input.ngayDuong).toEqual([...(l2.viTriSaoTatCa['Triệt Lộ'] ?? []), ...(l2.viTriSaoTatCa['Không Vong'] ?? [])]);
    }
  });

  it('kết quả lưu niên có đủ trường mới; nguồn trích là chuỗi con nguyên văn của trang đã tải', () => {
    const { lsv } = CAC_MOC[0]!;
    const ln = luuNienTuVi(lsv, 2026);
    expect(ln.dauQuan).toMatchObject({ kieu: 'dau-quan' });
    expect(ln.luuThang).toHaveLength(12);
    expect(ln.luuTinhViet.map((x) => x.ten)).toEqual(['Lưu Thiên Khốc', 'Lưu Thiên Hư', 'Lưu Tuần', 'Lưu Triệt']);
    expect(ln.luuTinhViet.every((x) => x.nguon.includes('http'))).toBe(true);
    expect(ln.luuTinhViet.every((x) => x.cacChi.length >= 1)).toBe(true);
    const th = docJson('tieu-han-luu-dieu.json');
    expect(th.luuTinhViet.xacNhan.length).toBeGreaterThanOrEqual(4);
    const c39 = raw('tu-vi-giao-trinh', 'hocvienlyso.org', 'chuong-39-nhan-dinh-anh-huong-cua-nhung-sao-luu-dong.txt');
    for (const d of th.luuTinhViet.danhSach.slice(0, 2)) expect(c39).toContain(d.khoQuyet.split(' — (Lưu ')[0]!);
    const pn = raw('tu-vi-giao-trinh', 'hocvienlyso.org', 'cach-xem-dai-han-tieu-han-trong-tu-vi.txt');
    expect(pn).toContain(th.luuTinhViet.danhSach[2].khoQuyet);
    expect(th.luuTinhViet.danhSach[3].khoQuyet).toContain('甲己申酉宫，乙庚午未宫，丙辛辰巳宫，丁壬寅卯宫，戊癸子丑宫。');
  });
});

describe('Tháng nhuận — cách thứ ba (27/12/2026): 《紫微斗数精成》 tính tháng nhuận làm tháng sau cho MỆNH BÀN', () => {
  const JCC = raw('tu-vi-dot3', 'ab.newdu.com', 'ziwei-pai-pan-fang-fa-s199617.txt');
  const LNT = raw('tu-vi-dot3', 'lichngaytot.com', 'cac-buoc-lap-la-so-tu-vi.txt');
  const trichTrong = (nguon: string): string => nguon.slice(nguon.indexOf('「') + 1, nguon.lastIndexOf('」'));

  it('nguồn của cả 3 chế độ trong thang-nhuan.json là chuỗi con nguyên văn của trang đã tải; iztro không có cách thứ ba', () => {
    const tn = docJson('thang-nhuan.json');
    expect(Object.keys(tn.cheDo).sort()).toEqual(['nua-thang', 'thang-sau', 'theo-so-thang']);
    expect([...CHE_DO_THANG_NHUAN].sort()).toEqual(['nua-thang', 'thang-sau', 'theo-so-thang']);
    expect(tn.cheDoMacDinh).toBe('theo-so-thang'); // mặc định không đổi
    expect(trichTrong(tn.cheDo['thang-sau'].nguon)).toContain('在排命盘时，凡遇闰月出生的，作下一个月来推排，例如闰一月出生作二月来推排命盘');
    expect(JCC).toContain(trichTrong(tn.cheDo['thang-sau'].nguon));
    expect(JCC).toContain(trichTrong(tn.cheDo['nua-thang'].nguon));
    expect(LNT).toContain(trichTrong(tn.cheDo['theo-so-thang'].nguon));
    expect(CHE_DO_THANG_NHUAN_CT['thang-sau'].iztro).toBeNull();
    expect(CHE_DO_THANG_NHUAN_CT['theo-so-thang'].iztro?.fixLeap).toBe(false);
    expect(CHE_DO_THANG_NHUAN_CT['nua-thang'].iztro?.fixLeap).toBe(true);
    expect(CACH_XU_LY_THANG_NHUAN.map((c) => c.cheDoEngine)).toContain('thang-sau');
  });

  it('thangHieuDung: tháng nhuận n → n + 1 bất kể ngày; tháng thường không đổi', () => {
    expect(thangHieuDung(2, true, 4, 'thang-sau')).toBe(3);
    expect(thangHieuDung(2, true, 20, 'thang-sau')).toBe(3);
    expect(thangHieuDung(12, true, 1, 'thang-sau')).toBe(1);
    expect(thangHieuDung(4, false, 20, 'thang-sau')).toBe(4);
  });

  it('sinh nhuận tháng 2/2023: "thang-sau" → Mệnh/Thân dời đúng 1 cung so với mặc định; ngày 20 thì trùng "nửa tháng", ngày 4 thì khác', () => {
    // Mệnh = Dần + (tháng − 1) − giờ; Thân = Dần + (tháng − 1) + giờ → cộng 1 tháng thì cả hai cùng dời 1 chi
    for (const [ngayAm, gionua] of [[4, false], [20, true]] as const) {
      const nhan = `ngày âm ${ngayAm}`;
      const vao: ChartInput = { calendar: 'am', date: { year: 2023, month: 2, day: ngayAm, leap: true }, hour: 10, minute: 30, gender: 'nam', tz: 7 };
      const macDinh = buildLaSoTuVi(vao);
      const sau = buildLaSoTuVi(vao, { thangNhuan: 'thang-sau' });
      const nua = buildLaSoTuVi(vao, { thangNhuan: 'nua-thang' });
      expect(macDinh.thangNhuan, nhan).toMatchObject({ thangAm: 2, laThangNhuan: true, thangHieuDung: 2 });
      expect(sau.thangNhuan, nhan).toMatchObject({ thangAm: 2, laThangNhuan: true, thangHieuDung: 3, cheDo: 'thang-sau' });
      expect(sau.quyUocThangNhuan, nhan).toBe(CHE_DO_THANG_NHUAN_CT['thang-sau'].ten);
      expect(sau.thangNhuan.cacCheDo.map((c) => c.kieu), nhan).toEqual([...CHE_DO_THANG_NHUAN]); // giao diện dựng ô chọn từ đây
      expect(sau.thangNhuan.cacCheDo[2]!.ten, nhan).toBe('Tháng nhuận tính làm tháng sau');
      expect(sau.input.ngayDuong, nhan).toBe(macDinh.input.ngayDuong); // cùng một ngày dương
      expect(chiIndex(sau.menhCung.chi), nhan).toBe((chiIndex(macDinh.menhCung.chi) + 1) % 12);
      expect(chiIndex(sau.thanCung.chi), nhan).toBe((chiIndex(macDinh.thanCung.chi) + 1) % 12);
      expect(nua.thangNhuan.thangHieuDung, nhan).toBe(gionua ? 3 : 2);
      if (gionua) expect(sau.viTriSaoTatCa, nhan).toEqual(nua.viTriSaoTatCa);
      else expect(sau.viTriSaoTatCa, nhan).not.toEqual(nua.viTriSaoTatCa);
    }
  });
});
