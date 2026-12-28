/**
 * Tử Vi — LUẬN LƯU THÁNG (流月): src/tu-vi/luu-thang-luan.ts (luanLuuThangTuVi).
 *
 * Kiểm: cấu trúc 12 tháng khớp luuNienTuVi(...).luuThang (Đấu quân hiện có); canThang theo NGŨ HỔ ĐỘN từ
 * can NĂM XEM (đọc lại data/rules/ngu-ho-don.json trong test); hoaThang theo bảng tứ hóa của engine (tu-hoa.json);
 * cungGoc + saoChinh + doSang khớp cung tương ứng của lá (3 lá mẫu, giá trị kiểm tay đối chiếu do-sang.json);
 * thamKhao nguyên văn từ data/tu-vi/luan-giai-dot7.json (nhóm luận theo cung "Sao ở chi (mọi cung)", tối đa 3 đoạn);
 * determinism; đối chiếu hoaThang với iztro horoscope().monthly.mutagen (cùng cách import của tu-vi-dot3.test.ts).
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { Lunar } from 'lunar-typescript';
import { astro } from 'iztro';
import type { Config } from 'iztro/lib/data/types';
import type { ChartInput, Gender } from '../src/engine/types';
import { CAN } from '../src/engine/rules';
import { canIndex, canThang as canThangNguyetTru, chiIndex } from '../src/engine/can-chi';
import { CHINH_TINH, LOAI_HOA_THEO_TEN, TU_HOA } from '../src/tu-vi/data';
import { buildLaSoTuVi, luuNienTuVi } from '../src/tu-vi';
import { luanLuuThangTuVi, type ThangLuan } from '../src/tu-vi/luu-thang-luan';

// ── cấu hình iztro: y như tu-vi-dot3.test.ts / tu-vi-full.test.ts ──
const CAU_HINH: Config = {
  yearDivide: 'normal',
  horoscopeDivide: 'normal',
  dayDivide: 'current',
  ageDivide: 'normal',
  algorithm: 'default',
  language: 'vi-VN',
  // Hóa Khoa tuổi Nhâm = Thiên Phủ theo giáo trình Bài 10 (mặc định iztro là Tả Phụ) — bảng tứ hóa của engine
  mutagens: { Nhâm: ['Thiên Lương', 'Tử Vi', 'Thiên Phủ', 'Vũ Khúc'] },
};
astro.config(CAU_HINH);

const thuMucData = fileURLToPath(new URL('../data/', import.meta.url));
const docJson = (f: string): any => JSON.parse(readFileSync(join(thuMucData, f), 'utf8'));
const NGU_HO_DON_TEST = docJson('rules/ngu-ho-don.json').nguHoDon as Record<string, string>; // đọc lại trong test, không dùng import của module
const DOT7_TEST = docJson('tu-vi/luan-giai-dot7.json');

const input = (y: number, m: number, d: number, h: number, gender: Gender): ChartInput => ({
  calendar: 'duong', date: { year: y, month: m, day: d }, hour: h, minute: 30, gender, tz: 7,
});
const laSo = (c: ChartInput) => buildLaSoTuVi(c);
const iGioIztro = (gio: number): number => Math.floor((gio + 1) / 2) % 12;
/** Lập astrolabe iztro của một mốc sinh (cấu hình global CAU_HINH — như iztroCua của dot3) */
const iztroCua = (c: ChartInput): ReturnType<typeof astro.bySolar> =>
  astro.bySolar(`${c.date.year}-${String(c.date.month).padStart(2, '0')}-${String(c.date.day).padStart(2, '0')}`, iGioIztro(c.hour), c.gender === 'nam' ? 'male' : 'female', false, 'vi-VN');

const NAM_XEM = 2026; // Bính Ngọ
const MAU_3_LA: Array<[string, ChartInput]> = [
  ['A', input(1963, 9, 5, 10, 'nam')],
  ['B', input(1984, 6, 18, 2, 'nu')],
  ['C', input(1990, 12, 24, 17, 'nam')],
];

describe('Luận lưu tháng Tử Vi (luanLuuThangTuVi) — cấu trúc + khớp luuNienTuVi', () => {
  it('đúng 12 tháng; thang/chi/cungGoc khớp luuNienTuVi(...).luuThang; đủ trường theo đặc tả', () => {
    const [, ip] = MAU_3_LA[0]!;
    const lsv = laSo(ip);
    const kq = luanLuuThangTuVi(lsv, NAM_XEM);
    const ln = luuNienTuVi(lsv, NAM_XEM);
    expect(ln.dauQuan?.kieu).toBe('dau-quan'); // mặc định Đấu quân cổ thư
    expect(kq).toHaveLength(12);
    kq.forEach((t, i) => {
      expect(t.thang, `tháng ${i + 1}`).toBe(i + 1);
      expect(t.thang, `tháng ${i + 1}`).toBe(ln.luuThang[i]!.thang);
      expect(t.chi, `tháng ${i + 1}`).toBe(ln.luuThang[i]!.chi);
      expect(t.cungGoc, `tháng ${i + 1}`).toBe(ln.luuThang[i]!.tenCung);
      // saoChinh: đúng các chính tinh của cung lá tại chi ấy (đúng số và đúng danh mục CHINH_TINH)
      const cung = lsv.cung12.find((c) => c.chi === t.chi)!;
      expect(t.saoChinh.map((s) => s.ten)).toEqual(cung.sao);
      expect(t.saoChinh.every((s) => CHINH_TINH.some((c) => c.ten === s.ten))).toBe(true);
      for (const s of t.saoChinh) {
        const doSangCung = cung.saoTatCa.find((x) => x.ten === s.ten)?.doSang;
        if (doSangCung === undefined) expect(s.doSang).toBeUndefined();
        else expect(s.doSang).toBe(doSangCung);
      }
      // hoaThang: đủ 4 hóa, mỗi hóa một loại
      expect(t.hoaThang).toHaveLength(4);
      expect(new Set(t.hoaThang.map((h) => h.loai))).toEqual(new Set(['Lộc', 'Quyền', 'Khoa', 'Kỵ']));
      // thamKhao: luôn có (rỗng khi không khớp), tối đa 3
      expect(Array.isArray(t.thamKhao)).toBe(true);
      expect(t.thamKhao!.length).toBeLessThanOrEqual(3);
    });
  });

  it('tùy chọn tuyChinh.luuThang: chi khớp luuNienTuVi cùng tùy chọn; cách cần tiểu hạn mà năm xem trước năm sinh → ném lỗi', () => {
    const [, ip] = MAU_3_LA[2]!;
    const lsv = laSo(ip);
    for (const k of ['dau-quan', 'tieu-han-nguoc', 'tieu-han-thuan', 'tieu-han'] as const) {
      const kq = luanLuuThangTuVi(lsv, NAM_XEM, { luuThang: k });
      const ln = luuNienTuVi(lsv, NAM_XEM, { luuThang: k });
      expect(kq).toHaveLength(12);
      expect(kq.map((t) => `${t.thang}${t.chi}`)).toEqual(ln.luuThang.map((t) => `${t.thang}${t.chi}`));
    }
    // năm xem trước năm sinh: chưa có tiểu hạn → 3 cách tiểu hạn không tính được (luuThang rỗng), cổ thư vẫn tính được
    const namTruoc = lsv.namAmSinh - 1;
    expect(luuNienTuVi(lsv, namTruoc, { luuThang: 'tieu-han-nguoc' }).luuThang).toEqual([]);
    for (const k of ['tieu-han-nguoc', 'tieu-han-thuan', 'tieu-han'] as const) {
      expect(() => luanLuuThangTuVi(lsv, namTruoc, { luuThang: k })).toThrow(/tiểu hạn/);
    }
    expect(luanLuuThangTuVi(lsv, namTruoc)).toHaveLength(12);
  });
});

describe('Luận lưu tháng — canThang ngũ hổ độn từ can NĂM XEM', () => {
  it('khớp bảng ngũ hổ với 10 can năm xem (10 lá khác nhau); tiến một can mỗi tháng', () => {
    const cacNamXem = [1984, 1985, 1986, 1987, 1988, 1989, 1990, 1991, 1992, 1993]; // đủ 10 can: Giáp..Quý
    const cacInput = [
      input(1954, 2, 8, 0, 'nam'), input(1963, 9, 5, 10, 'nam'), input(1965, 3, 11, 6, 'nu'), input(1976, 7, 20, 23, 'nu'),
      input(1984, 6, 18, 2, 'nu'), input(1987, 8, 14, 17, 'nam'), input(1988, 11, 2, 10, 'nu'), input(1990, 12, 24, 17, 'nam'),
      input(1992, 5, 6, 4, 'nu'), input(2004, 4, 9, 14, 'nam'),
    ];
    expect(cacInput).toHaveLength(10);
    for (const [i, ip] of cacInput.entries()) {
      const nam = cacNamXem[i]!;
      const lsv = laSo(ip);
      const kq = luanLuuThangTuVi(lsv, nam);
      const canNamXem = luuNienTuVi(lsv, nam).namCanChi.split(' ')[0]!;
      const canDau = NGU_HO_DON_TEST[canNamXem]; // bảng đọc lại trong test: can năm xem → can tháng Dần
      expect(canDau, `can năm xem ${canNamXem}`).toBeDefined();
      kq.forEach((t, k) => {
        // ngũ hổ độn: tháng Giêng = can mở đầu, tháng sau tiến một can
        expect(t.canThang, `${canNamXem} / tháng ${t.thang}`).toBe(CAN[(canIndex(canDau!) + k) % 10]);
      });
      // đối chiếu nguyệt trụ: can tháng thường (chi Dần + k) theo helper ngũ hổ của engine (BANG_NGU_HO_DON trong rules.ts)
      kq.forEach((t, k) => {
        const chi = ['Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi', 'Tý', 'Sửu'][k]!;
        expect(t.canThang, `${canNamXem} / chi ${chi}`).toBe(canThangNguyetTru(canNamXem, chi));
      });
    }
  });

  it('năm xem 2026 (Bính Ngọ) → tháng 1 mang can Canh (Bính/Tân → Canh Dần)', () => {
    const [, ip] = MAU_3_LA[0]!;
    const kq = luanLuuThangTuVi(laSo(ip), NAM_XEM);
    expect(luuNienTuVi(laSo(ip), NAM_XEM).namCanChi).toBe('Bính Ngọ');
    expect(kq[0]!.canThang).toBe('Canh');
  });
});

describe('Luận lưu tháng — hoaThang theo bảng tứ hóa của engine', () => {
  it('mỗi hóa khớp bảng tứ hóa (tu-hoa.json) cho đúng can tháng; đủ 4 hóa trên 10 can năm xem', () => {
    const cacNamXem = [1984, 1985, 1986, 1987, 1988, 1989, 1990, 1991, 1992, 1993];
    const cacInput = [
      input(1954, 2, 8, 0, 'nam'), input(1963, 9, 5, 10, 'nam'), input(1965, 3, 11, 6, 'nu'), input(1976, 7, 20, 23, 'nu'),
      input(1984, 6, 18, 2, 'nu'), input(1987, 8, 14, 17, 'nam'), input(1988, 11, 2, 10, 'nu'), input(1990, 12, 24, 17, 'nam'),
      input(1992, 5, 6, 4, 'nu'), input(2004, 4, 9, 14, 'nam'),
    ];
    const daKiem = new Set<string>();
    for (const [i, ip] of cacInput.entries()) {
      const kq = luanLuuThangTuVi(laSo(ip), cacNamXem[i]!);
      for (const t of kq) {
        daKiem.add(t.canThang);
        expect(t.hoaThang).toHaveLength(4);
        for (const h of t.hoaThang) {
          // đúng sao bị hóa của loại hóa ấy theo can tháng, đọc lại từ TU_HOA của data
          const sao = TU_HOA.find((s) => LOAI_HOA_THEO_TEN[s.ten] === h.loai)!;
          expect(sao.ma?.[t.canThang], `${h.loai} can ${t.canThang}`).toBe(h.tenSao);
        }
      }
    }
    expect(daKiem.size, '10 can tháng').toBe(10);
  });
});

describe('Luận lưu tháng — cungGoc + saoChinh khớp cung của lá (3 lá mẫu, giá trị kiểm tay)', () => {
  it('3 lá mẫu: mọi tháng trùng cung của chi ấy; giá trị kiểm tay khớp do-sang.json', () => {
    for (const [ten, ip] of MAU_3_LA) {
      const lsv = laSo(ip);
      const kq = luanLuuThangTuVi(lsv, NAM_XEM);
      for (const t of kq) {
        const cung = lsv.cung12.find((c) => c.chi === t.chi)!;
        expect(t.cungGoc, `lá ${ten} tháng ${t.thang}`).toBe(cung.tenCung);
        expect(t.saoChinh.map((s) => s.ten), `lá ${ten} tháng ${t.thang}`).toEqual(cung.sao);
        for (const s of t.saoChinh) expect(s.doSang).toBe(cung.saoTatCa.find((x) => x.ten === s.ten)?.doSang);
      }
    }
  });

  it('kiểm tay lá C (1990-12-24 17h nam, xem 2026): vị trí sao, độ sáng, can tháng, thamKhao theo data', () => {
    const [, ip] = MAU_3_LA[2]!;
    const lsv = laSo(ip);
    // vị trí sao của lá (mốc neo cho các giá trị kiểm tay dưới)
    expect(lsv.viTriSao['Tử Vi']).toBe('Tỵ');
    expect(lsv.viTriSao['Thất Sát']).toBe('Tỵ');
    expect(lsv.viTriSao['Thái Dương']).toBe('Dần');
    expect(lsv.viTriSao['Cự Môn']).toBe('Dần');
    const kq = luanLuuThangTuVi(lsv, NAM_XEM);
    const t10 = kq[9]!;
    expect(t10).toMatchObject({ thang: 10, chi: 'Dần', cungGoc: 'Huynh Đệ', canThang: 'Kỷ' });
    // độ sáng đối chiếu bảng cổ thư (do-sang.json): Thái Dương@Dần = Vượng, Cự Môn@Dần = Miếu
    expect(t10.saoChinh).toEqual([{ ten: 'Thái Dương', doSang: 'Vượng' }, { ten: 'Cự Môn', doSang: 'Miếu' }]);
    // thamKhao khớp data đợt 7: dc_02 (寅宫最喜逢阳巨) và dc_09 (巨坐寅申位)
    expect(t10.thamKhao!.map((x) => x.id)).toEqual(['dc_02', 'dc_09']);
    expect(t10.thamKhao![0]!.chuDe).toBe('Sao Thái Dương, Cự Môn ở cung Dần (Huynh Đệ) — Thập nhị cung chư tinh đắc địa phú quý luận (卷一)');
    expect(t10.thamKhao![0]!.vanBan).toBe(DOT7_TEST.doan['dc_02'].dich);
    expect(t10.thamKhao![1]!.chuDe).toBe('Sao Cự Môn ở cung Dần (Huynh Đệ) — Thập nhị cung chư tinh đắc địa phú quý luận (卷一)');
    expect(t10.thamKhao![1]!.vanBan).toBe(DOT7_TEST.doan['dc_09'].dich);
    // tháng 1 (Tỵ): Tử Vi Vượng, Thất Sát Bình; can tháng Canh; tứ hóa canh; 2 đoạn tham khảo dc_04 + dp_03
    expect(kq[0]).toMatchObject({
      thang: 1, chi: 'Tỵ', cungGoc: 'Phúc Đức', canThang: 'Canh',
      saoChinh: [{ ten: 'Tử Vi', doSang: 'Vượng' }, { ten: 'Thất Sát', doSang: 'Bình' }],
    });
    expect(kq[0]!.hoaThang).toEqual([
      { tenSao: 'Thái Dương', loai: 'Lộc' }, { tenSao: 'Vũ Khúc', loai: 'Quyền' },
      { tenSao: 'Thái Âm', loai: 'Khoa' }, { tenSao: 'Thiên Đồng', loai: 'Kỵ' },
    ]);
    expect(kq[0]!.thamKhao!.map((x) => x.id)).toEqual(['dc_04', 'dp_03']);
    // tháng 5 (Dậu): Liêm Trinh Bình, Phá Quân Hãm — dp_03 (破军卯酉不为清)
    expect(kq[4]).toMatchObject({
      chi: 'Dậu', canThang: 'Giáp',
      saoChinh: [{ ten: 'Liêm Trinh', doSang: 'Bình' }, { ten: 'Phá Quân', doSang: 'Hãm' }],
    });
    expect(kq[4]!.thamKhao!.map((x) => x.id)).toEqual(['dp_03']);
    // tháng 9 (Sửu): Vũ Khúc Miếu + Tham Lang Miếu nhưng sao ấy không được đắc địa luận nhắc ở Sửu → thamKhao rỗng
    expect(kq[8]).toMatchObject({ chi: 'Sửu', saoChinh: [{ ten: 'Vũ Khúc', doSang: 'Miếu' }, { ten: 'Tham Lang', doSang: 'Miếu' }] });
    expect(kq[8]!.thamKhao).toEqual([]);
  });

  it('kiểm tay lá A (1963-9-5 10h nam, xem 2026): tháng 9 Sửu vô chính tinh; tháng 8 Tý khớp 2 đoạn dc_01 + dc_05', () => {
    const [, ip] = MAU_3_LA[0]!;
    const lsv = laSo(ip);
    expect(lsv.viTriSao['Thất Sát']).toBe('Tý');
    expect(lsv.viTriSao['Thiên Đồng']).toBe('Tỵ');
    const kq = luanLuuThangTuVi(lsv, NAM_XEM);
    // tháng 9 (Sửu): cung vô chính tinh → saoChinh rỗng, thamKhao rỗng
    expect(kq[8]).toMatchObject({ chi: 'Sửu', cungGoc: 'Phu Thê', canThang: 'Mậu', saoChinh: [] });
    expect(kq[8]!.thamKhao).toEqual([]);
    // tháng 1 (Tỵ): Thiên Đồng Miếu (do-sang.json: 天同@巳 = miao), thamKhao rỗng
    expect(kq[0]).toMatchObject({ chi: 'Tỵ', cungGoc: 'Phúc Đức', canThang: 'Canh', saoChinh: [{ ten: 'Thiên Đồng', doSang: 'Miếu' }] });
    expect(kq[0]!.thamKhao).toEqual([]);
    // tháng 8 (Tý): Thất Sát Vượng — dc_01 vế 杀破昌贪文曲明 (chi 子) và dc_05 vế 七杀子午逢左右 đều nhắc Thất Sát ở Tý
    expect(kq[7]).toMatchObject({ chi: 'Tý', cungGoc: 'Tử Tức', canThang: 'Đinh', saoChinh: [{ ten: 'Thất Sát', doSang: 'Vượng' }] });
    expect(kq[7]!.thamKhao!.map((x) => x.id)).toEqual(['dc_01', 'dc_05']);
    expect(kq[7]!.thamKhao![0]!.chuDe).toBe('Sao Thất Sát ở cung Tý (Tử Tức) — Thập nhị cung chư tinh đắc địa phú quý luận (卷一)');
    expect(kq[7]!.thamKhao![0]!.vanBan).toBe(DOT7_TEST.doan['dc_01'].dich);
    expect(kq[7]!.thamKhao![1]!.vanBan).toBe(DOT7_TEST.doan['dc_05'].dich);
  });
});

describe('Luận lưu tháng — thamKhao từ data đợt 7 (nguyên văn)', () => {
  it('mọi đoạn: đúng nhóm luận theo cung, chuDe điền mẫu saoOChi với sao chính của cung, vanBan nguyên văn dich của data', () => {
    for (const [ten, ip] of MAU_3_LA) {
      const kq = luanLuuThangTuVi(laSo(ip), NAM_XEM);
      for (const t of kq) for (const x of t.thamKhao!) {
        const d = DOT7_TEST.doan[x.id];
        expect(d, `${x.id} — lá ${ten} tháng ${t.thang}`).toBeDefined();
        expect(d.nhom, x.id).toBe('G.menhSaoChi'); // nhóm "Sao ở chi (mọi cung)" — luận theo cung
        expect(x.vanBan, x.id).toBe(d.dich); // KHÔNG sửa nội dung
        // chuDe = mẫu mauChuDe.saoOChi điền tham số: sao (chính tinh của cung) / chi / cung / muc
        const goc = 'Sao ', cuoi = ` ở cung ${t.chi} (${t.cungGoc}) — ${d.tenMucViet} (卷一)`;
        expect(x.chuDe.startsWith(goc), x.chuDe).toBe(true);
        expect(x.chuDe.endsWith(cuoi), x.chuDe).toBe(true);
        const saoLietKe = x.chuDe.slice(goc.length, x.chuDe.length - cuoi.length).split(', ');
        expect(saoLietKe.length).toBeGreaterThan(0);
        for (const s of saoLietKe) expect(t.saoChinh.map((y) => y.ten), `${x.id}: ${s}`).toContain(s);
      }
    }
  });

  it('trên 3 lá mẫu có tháng khớp và tháng không khớp — không khớp thì mảng rỗng', () => {
    const soKhong = { co: 0, khong: 0 };
    for (const [ten, ip] of MAU_3_LA) {
      const kq = luanLuuThangTuVi(laSo(ip), NAM_XEM);
      for (const t of kq) {
        expect(t.thamKhao!.length, `lá ${ten} tháng ${t.thang}`).toBeLessThanOrEqual(3);
        if (t.thamKhao!.length > 0) soKhong.co++;
        else soKhong.khong++;
      }
    }
    expect(soKhong.co).toBeGreaterThan(0);
    expect(soKhong.khong).toBeGreaterThan(0);
  });
});

describe('Luận lưu tháng — determinism', () => {
  it('cùng đầu vào chạy 2 lần → JSON bằng nhau (3 lá mẫu, có và không có tuyChinh)', () => {
    for (const [, ip] of MAU_3_LA) {
      const lsv = laSo(ip);
      const a = JSON.stringify(luanLuuThangTuVi(lsv, NAM_XEM));
      const b = JSON.stringify(luanLuuThangTuVi(lsv, NAM_XEM));
      expect(a).toBe(b);
      const c = JSON.stringify(luanLuuThangTuVi(lsv, NAM_XEM, { luuThang: 'tieu-han-thuan' }));
      const d = JSON.stringify(luanLuuThangTuVi(lsv, NAM_XEM, { luuThang: 'tieu-han-thuan' }));
      expect(c).toBe(d);
    }
  });
});

describe('Luận lưu tháng — đối chiếu iztro (dot3): hoaThang khớp monthly.mutagen', () => {
  it('12 lá × 12 tháng lưu của năm xem 2026: tập sao hóa khớp iztro horoscope().monthly.mutagen', () => {
    const cacInput: ChartInput[] = [];
    for (let i = 0; i < 12; i++) {
      const y = 1940 + i * 8;
      cacInput.push(input(y, i % 2 === 0 ? 3 : 9, 12, i % 2 === 0 ? 2 : 17, i % 2 === 0 ? 'nam' : 'nu'));
    }
    expect(cacInput).toHaveLength(12);
    let soO = 0;
    for (const ip of cacInput) {
      const lsv = laSo(ip);
      const kq = luanLuuThangTuVi(lsv, NAM_XEM);
      const iz = iztroCua(ip);
      for (let k = 1; k <= 12; k++) {
        const t = kq[k - 1]!;
        // ngày 10 tháng âm k (tháng thường) → iztro trả mutagen của can lưu tháng (ngũ hổ từ can năm xem)
        const ngay = Lunar.fromYmd(NAM_XEM, k, 10).getSolar().toYmd();
        const mut = iz.horoscope(ngay).monthly.mutagen;
        expect(mut, `${ip.date.year}-${ip.date.month}-${ip.date.day} / tháng ${k}`).toHaveLength(4);
        expect(new Set(mut), `${ip.date.year}-${ip.date.month}-${ip.date.day} / tháng ${k} (can ${t.canThang})`)
          .toEqual(new Set(t.hoaThang.map((h) => h.tenSao)));
        soO++;
      }
    }
    expect(soO).toBe(12 * 12);
  });
});

// type-level: đảm bảo hình dạng kết quả đúng đặc tả hợp đồng
const _kiemKieu: ThangLuan = {
  thang: 1, chi: 'Tỵ', cungGoc: 'Phúc Đức', saoChinh: [{ ten: 'Thiên Đồng', doSang: 'Miếu' }, { ten: 'X' }],
  hoaThang: [{ tenSao: 'Thái Dương', loai: 'Lộc' }, { tenSao: 'A', loai: 'Quyền' }, { tenSao: 'B', loai: 'Khoa' }, { tenSao: 'C', loai: 'Kỵ' }],
  canThang: 'Canh',
};
void _kiemKieu;
