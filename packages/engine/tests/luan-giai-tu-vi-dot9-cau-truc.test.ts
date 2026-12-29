import { describe, it, expect } from 'vitest';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';
import { buildLaSoTuVi, luuNienTuVi } from '../src/engine';
import { buildLuanDot7 } from '../src/engine/luan-giai-tu-vi-dot7';
import type { ChartInput } from '../src/engine/types';

// ═══════════ KIỂM ĐỘC LẬP ĐỢT 9 — bằng chứng CẤU TRÚC SAO của bảng luật điều kiện 论诸星同垣 + lá mẫu phủ từng câu ═══════════
// Bối cảnh: quét 60.000 lá (đợt 9) cho thấy 33/225 câu luật KHÔNG BAO GIỜ khớp — hoặc bảng luật đợt 8 viết sai điều kiện, hoặc câu sách nêu
// một cấu hình sao không thể tồn tại theo phép an sao. Mỗi cách đọc lại / mỗi câu "không dò" vì cấu trúc đều ghi kèm `chungMinh` trong
// phanTich.luat của data. Test này dựng LẠI 12 bộ sắp xếp của 14 chính tinh từ engine (mọi vị trí chính tinh đều do vị trí Tử Vi quyết định)
// rồi kiểm từng khẳng định đó. Nếu sau này phép an sao của engine đổi mà khẳng định không còn đúng → test đỏ.
//
// Test do phiên chính viết — không lấy từ tác giả bản TS / bảng luật.

interface ChungMinh {
  loai: 'khongDongCung' | 'khongTuChinh' | 'khongCoChi' | 'luonQuanHe' | 'khongDongCungCan' | 'gioLuon' | 'luonCoLoaiTheoCan' | 'khongKhe' | 'khongCungTup' | 'khongGiap' | 'vongThaiTueKhoangCach';
  a: string[];
  loaiSao?: string;
  b?: string[];
  aTatCa?: boolean;
  chi?: string[];
  quanHe?: 'cungCung' | 'tamHop' | 'doi' | 'tuChinh' | 'sauMotCung';
  gio?: string[];
  khoangCach?: number;
}
interface LuatCoChungMinh {
  nd?: string;
  chungMinh?: ChungMinh[];
  dk?: unknown[];
  nguCanh?: string | null;
}

const CHI = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi'] as const;
interface CachRuleCoChungMinh { dk?: unknown[]; khongDo?: string; chungMinh?: ChungMinh[]; bt?: unknown[]; cachHan?: boolean }
const DATA = JSON.parse(readFileSync(fileURLToPath(new URL('../data/tu-vi/luan-giai-dot7.json', import.meta.url)), 'utf8')) as {
  doan: Record<string, { nhom: string; phanTich?: { luat?: LuatCoChungMinh } }>;
  cachRule: Record<string, CachRuleCoChungMinh>;
  cachHanRule: Record<string, CachRuleCoChungMinh>;
};
// bằng chứng cấu trúc của CÂU LUẬT (phanTich.luat.chungMinh) và của CÁCH CỤC (cachRule.chungMinh)
const CAC_CHUNG_MINH: Array<{ id: string; cm: ChungMinh }> = [];
for (const [id, d] of Object.entries(DATA.doan))
  for (const cm of d.phanTich?.luat?.chungMinh ?? []) CAC_CHUNG_MINH.push({ id, cm });
for (const [id, r] of Object.entries(DATA.cachRule)) for (const cm of r.chungMinh ?? []) CAC_CHUNG_MINH.push({ id: `cách ${id}`, cm });

type BoTri = Record<string, Record<string, string[]>>; // chiTửVi → chi → danh sách chính tinh

function chinhTinh(lsv: { cung12: Array<{ chi: string; saoTatCa: Array<{ ten: string; nhom: string }> }> }): Record<string, string[]> {
  return Object.fromEntries(lsv.cung12.map(c => [c.chi, c.saoTatCa.filter(s => s.nhom === 'chính tinh').map(s => s.ten)]));
}

/** 12 bộ sắp xếp: tìm lá có Tử Vi ở từng chi (thứ tự duyệt tất định nên kết quả không đổi giữa các lần chạy). */
function dung12BoTri(): BoTri {
  const bo: BoTri = {};
  for (let day = 1; day <= 28 && Object.keys(bo).length < 12; day++)
    for (let month = 1; month <= 12 && Object.keys(bo).length < 12; month++)
      for (let hour = 0; hour < 24 && Object.keys(bo).length < 12; hour++) {
        const lsv = buildLaSoTuVi({ calendar: 'am', date: { year: 1984, month, day }, hour, minute: 0, gender: 'nam', tz: 7 });
        const chiTv = lsv.cung12.find(c => c.saoTatCa.some(s => s.ten === 'Tử Vi'))?.chi;
        if (chiTv === undefined || bo[chiTv] !== undefined) continue;
        bo[chiTv] = chinhTinh(lsv);
      }
  return bo;
}
const BO_TRI = dung12BoTri();
const KHONG_LECH = { cungCung: [0], tamHop: [4, 8], doi: [6], tuChinh: [0, 4, 8, 6] } as const;

/** Các cung của bộ sắp xếp `bo` ở quan hệ `quanHe` với cung chi `chi`. */
function cungQuanHe(bo: Record<string, string[]>, chi: string, quanHe: keyof typeof KHONG_LECH): string[][] {
  const i = CHI.indexOf(chi as (typeof CHI)[number]);
  return KHONG_LECH[quanHe].map(k => bo[CHI[(i + k) % 12]] ?? []);
}

function tatCa(ds: string[], nhom: string[]): boolean {
  return nhom.every(t => ds.includes(t));
}
function batKy(ds: string[], nhom: string[]): boolean {
  return nhom.some(t => ds.includes(t));
}
function thay(ds: string[], nhom: string[]): boolean {
  return nhom.some(t => ds.includes(t));
}

describe('đợt 9 — 12 bộ sắp xếp của 14 chính tinh (dựng lại từ engine)', () => {
  it('đủ 12 bộ, mỗi bộ có Tử Vi ở một chi khác nhau, mỗi bộ đủ 14 chính tinh', () => {
    expect(Object.keys(BO_TRI).sort()).toEqual([...CHI].sort());
    for (const m of Object.values(BO_TRI)) {
      const tatCaSao = Object.values(m).flat();
      expect(new Set(tatCaSao).size).toBe(14);
      expect(tatCaSao).toHaveLength(14); // mỗi chính tinh đúng một cung
    }
  });

  it('các sự thật cố định dùng để đọc lại luật (viết tường minh, không qua chungMinh)', () => {
    // 紫府 đồng cung chỉ ở Dần/Thân; 紫破 ở Sửu/Mùi; 紫贪 ở Mão/Dậu; 日月 đồng cung ở Sửu/Mùi; 机阴 ở Dần/Thân; 同梁 ở Dần/Thân; 机梁 ở Thìn/Tuất
    const chiDongCung = (x: string, y: string): string[] => {
      const kq: string[] = [];
      for (const m of Object.values(BO_TRI)) for (const [c, ds] of Object.entries(m)) if (ds.includes(x) && ds.includes(y)) kq.push(c);
      return [...new Set(kq)].sort();
    };
    expect(chiDongCung('Tử Vi', 'Thiên Phủ')).toEqual(['Dần', 'Thân']);
    expect(chiDongCung('Tử Vi', 'Phá Quân')).toEqual(['Mùi', 'Sửu']);
    expect(chiDongCung('Tử Vi', 'Tham Lang')).toEqual(['Dậu', 'Mão']);
    expect(chiDongCung('Thái Dương', 'Thái Âm')).toEqual(['Mùi', 'Sửu']);
    expect(chiDongCung('Thiên Cơ', 'Thái Âm')).toEqual(['Dần', 'Thân']);
    expect(chiDongCung('Thiên Đồng', 'Thiên Lương')).toEqual(['Dần', 'Thân']);
    expect(chiDongCung('Thiên Cơ', 'Thiên Lương')).toEqual(['Thìn', 'Tuất']);
    expect(chiDongCung('Liêm Trinh', 'Thất Sát')).toEqual(['Mùi', 'Sửu']);
    expect(chiDongCung('Tham Lang', 'Vũ Khúc')).toEqual(['Mùi', 'Sửu']);
    // 太阳 / 太阴 không bao giờ ở tam hợp / đối cung của 紫微; 七杀 và 破军, 贪狼 và 七杀 luôn ở tam hợp của nhau
    const trongTuChinh = (x: string, y: string): boolean =>
      Object.values(BO_TRI).some(m =>
        Object.entries(m).some(([c, ds]) => ds.includes(x) && cungQuanHe(m, c, 'tuChinh').some(q => q.includes(y))),
      );
    const luonTamHop = (x: string, y: string): boolean =>
      Object.values(BO_TRI).every(m =>
        Object.entries(m)
          .filter(([, ds]) => ds.includes(x))
          .every(([c]) => cungQuanHe(m, c, 'tamHop').some(q => q.includes(y))),
      );
    expect(trongTuChinh('Tử Vi', 'Thái Dương')).toBe(false);
    expect(trongTuChinh('Tử Vi', 'Thái Âm')).toBe(false);
    expect(trongTuChinh('Thiên Cơ', 'Tham Lang')).toBe(false);
    expect(trongTuChinh('Thiên Cơ', 'Thất Sát')).toBe(false);
    expect(trongTuChinh('Thiên Lương', 'Phá Quân')).toBe(false);
    expect(trongTuChinh('Thái Dương', 'Tham Lang')).toBe(false);
    expect(trongTuChinh('Thái Âm', 'Thất Sát')).toBe(false);
    expect(luonTamHop('Thất Sát', 'Phá Quân')).toBe(true);
    expect(luonTamHop('Tham Lang', 'Thất Sát')).toBe(true);
    expect(luonTamHop('Thiên Lương', 'Thái Âm')).toBe(true);
    // 太阳 ở Mùi thì luôn đi với 太阴 (日月 đồng cung); 贪武 không bao giờ ở Thân; 巨机 đồng cung chỉ ở Mão/Dậu
    const boCoNguyetMui = Object.values(BO_TRI).filter(m => m['Mùi']?.includes('Thái Dương'));
    expect(boCoNguyetMui.length).toBeGreaterThan(0);
    for (const m of boCoNguyetMui) expect(m['Mùi']).toContain('Thái Âm');
    expect(Object.values(BO_TRI).some(m => m['Thân']?.includes('Tham Lang') && m['Thân']?.includes('Vũ Khúc'))).toBe(false);
    expect(chiDongCung('Cự Môn', 'Thiên Cơ')).toEqual(['Dậu', 'Mão']);
  });
});

describe('đợt 9 — mỗi khẳng định chungMinh trong bảng luật đều đúng trên 12 bộ sắp xếp (và không rỗng)', () => {
  it('data có đúng các khẳng định đã khai (số lượng cố định để biết khi ai thêm/bớt)', () => {
    expect(CAC_CHUNG_MINH.length).toBeGreaterThanOrEqual(40);
    expect(new Set(CAC_CHUNG_MINH.map(x => x.cm.loai))).toEqual(
      new Set(['khongDongCung', 'khongTuChinh', 'khongCoChi', 'luonQuanHe', 'khongDongCungCan', 'gioLuon', 'luonCoLoaiTheoCan', 'khongKhe', 'khongCungTup', 'khongGiap', 'vongThaiTueKhoangCach']),
    );
    // cách cục không dò vì cấu trúc / đọc lại vì cấu trúc phải kèm bằng chứng
    for (const id of ['kc_phu_01', 'kc_phu_04', 'kc_ban_05', 'kc_quy_07', 'kc_quy_27'])
      expect((DATA.cachRule[id]?.chungMinh ?? []).length, `cách ${id} thiếu chungMinh`).toBeGreaterThan(0);
    expect(Object.keys(DATA.cachRule).filter(id => DATA.cachRule[id]?.khongDo).sort()).toEqual(['kc_phu_01', 'kc_phu_04']); // kc_quy_10: đợt 12 máy hóa dị bản CÁT → có dk
  });

  for (const { id, cm } of CAC_CHUNG_MINH) {
    // các loại theo CAN / theo GIỜ / theo VÒNG THÁI TUẾ được kiểm riêng ở dưới (cần dựng 10 lá / lá theo giờ / năm lưu)
    if (cm.loai === 'khongDongCungCan' || cm.loai === 'gioLuon' || cm.loai === 'luonCoLoaiTheoCan' || cm.loai === 'vongThaiTueKhoangCach') continue;
    it(`${id} · ${cm.loai} ${(cm.a ?? []).join('+')}${cm.b ? ' ↔ ' + cm.b.join('/') : ''}${cm.chi ? ' @' + cm.chi.join('') : ''}`, () => {
      let soTruongHop = 0; // số trường hợp đã xét — phải > 0 để khẳng định không rỗng
      for (const m of Object.values(BO_TRI)) {
        for (const [chi, ds] of Object.entries(m)) {
          const ap = cm.chi && cm.chi.length > 0 ? cm.chi.includes(chi) : true;
          if (cm.loai === 'khongDongCung') {
            const chon = (cm.aTatCa === false ? batKy(ds, cm.a) : tatCa(ds, cm.a)) && ap;
            if (!chon) continue;
            soTruongHop++;
            expect(thay(ds, cm.b ?? [])).toBe(false);
          } else if (cm.loai === 'khongTuChinh') {
            const chon = (cm.aTatCa === false ? batKy(ds, cm.a) : tatCa(ds, cm.a)) && ap;
            if (!chon) continue;
            soTruongHop++;
            for (const q of cungQuanHe(m, chi, 'tuChinh')) expect(thay(q, cm.b ?? [])).toBe(false);
          } else if (cm.loai === 'khongCoChi') {
            if (!ap) continue;
            soTruongHop++;
            expect(tatCa(ds, cm.a)).toBe(false);
          } else if (cm.loai === 'luonQuanHe' && cm.quanHe === 'sauMotCung') {
            if (!tatCa(ds, cm.a) || !ap) continue;
            soTruongHop++;
            const sau = m[CHI[(CHI.indexOf(chi as (typeof CHI)[number]) + 1) % 12]] ?? [];
            for (const t of cm.b ?? []) expect(sau.includes(t), `${t} không ở cung ngay sau ${chi} (${ds.join('+')})`).toBe(true);
          } else if (cm.loai === 'luonQuanHe') {
            if (!tatCa(ds, cm.a) || !ap) continue;
            soTruongHop++;
            for (const t of cm.b ?? [])
              expect(cungQuanHe(m, chi, (cm.quanHe ?? 'tuChinh') as 'cungCung' | 'tamHop' | 'doi' | 'tuChinh').some(q => q.includes(t)), `${t} không ở ${cm.quanHe} của ${chi} (${ds.join('+')})`).toBe(true);
          } else if (cm.loai === 'khongKhe') {
            if (!thay(ds, cm.a)) continue;
            soTruongHop++;
            const i = CHI.indexOf(chi as (typeof CHI)[number]);
            for (const k of [-1, 1]) expect(thay(m[CHI[(i + k + 12) % 12]] ?? [], cm.b ?? []), `${cm.b?.join('/')} ở cung kề ${chi}`).toBe(false);
          } else if (cm.loai === 'khongCungTup') {
            soTruongHop++;
            // tam phương tứ chính của cung `chi` (offset 0, 4, 8, 6 — gồm chính cung): không chứa đồng thời một sao của a và một sao của b
            const flat = cungQuanHe(m, chi, 'tuChinh').flat();
            expect(thay(flat, cm.a) && thay(flat, cm.b ?? []), `${chi}: tứ chính có cả ${cm.a.join('+')} và ${cm.b?.join('/')}`).toBe(false);
          } else if (cm.loai === 'khongGiap') {
            if (cm.b && !tatCa(ds, cm.b ?? [])) continue;
            soTruongHop++;
            const i = CHI.indexOf(chi as (typeof CHI)[number]);
            const truoc = m[CHI[(i + 11) % 12]] ?? [];
            const sau = m[CHI[(i + 1) % 12]] ?? [];
            for (const x of cm.a)
              for (const y of cm.a)
                if (x !== y)
                  expect((thay(truoc, [x]) && thay(sau, [y])) || (thay(sau, [x]) && thay(truoc, [y])), `${chi} được ${x} và ${y} giáp hai bên`).toBe(false);
          }
        }
      }
      if (!['khongDongCungCan', 'gioLuon', 'luonCoLoaiTheoCan', 'vongThaiTueKhoangCach'].includes(cm.loai)) expect(soTruongHop).toBeGreaterThan(0);
    });
  }

  it('khongDongCungCan: kiểm trên đủ 10 can năm sinh', () => {
    const ds = CAC_CHUNG_MINH.filter(x => x.cm.loai === 'khongDongCungCan');
    expect(ds.length).toBeGreaterThan(0);
    for (let nam = 1984; nam <= 1993; nam++) {
      // 1984 甲子 … 1993 癸酉 — mười can; các sao này chỉ phụ thuộc can năm nên mỗi can một lá là đủ
      const lsv = buildLaSoTuVi({ calendar: 'am', date: { year: nam, month: 1, day: 1 }, hour: 10, minute: 0, gender: 'nam', tz: 7 });
      const theoten = Object.fromEntries(lsv.cung12.map(c => [c.chi, c.saoTatCa.map(s => s.ten)]));
      for (const { cm } of ds)
        for (const chi of CHI) expect(tatCa(theoten[chi] ?? [], cm.a) && thay(theoten[chi] ?? [], cm.b ?? []), `${nam} ${chi}`).toBe(false);
      for (const { cm } of ds) {
        expect(Object.values(theoten).some(x => thay(x, cm.a))).toBe(true);
        expect(Object.values(theoten).some(x => thay(x, cm.b ?? []))).toBe(true);
      }
    }
  });

  it('luonCoLoaiTheoCan: với cả 10 can năm sinh, cung 日月 đồng cung ở Sửu/Mùi luôn có cát tinh phò tá ở tứ chính', () => {
    const ds = CAC_CHUNG_MINH.filter(x => x.cm.loai === 'luonCoLoaiTheoCan');
    expect(ds.length).toBeGreaterThan(0);
    const LOAI = (JSON.parse(readFileSync(fileURLToPath(new URL('../data/tu-vi/luan-giai-dot7.json', import.meta.url)), 'utf8')) as { loaiSao: Record<string, string[]> })
      .loaiSao;
    for (let nam = 1984; nam <= 1993; nam++) {
      // 1984 甲子 … 1993 癸酉. Khôi/Việt và hóa cát chỉ phụ thuộc can năm; cần một lá cho MỖI chi (vị trí 日月 do ngày sinh quyết định)
      for (const chi of ds[0]!.cm.chi ?? []) {
        let lsv: ReturnType<typeof buildLaSoTuVi> | null = null;
        timLá: for (let day = 1; day <= 28; day++)
          for (let hour = 0; hour < 24; hour++) {
            const x = buildLaSoTuVi({ calendar: 'am', date: { year: nam, month: 5, day }, hour, minute: 0, gender: 'nam', tz: 7 });
            if (tatCa(chinhTinh(x)[chi] ?? [], ds[0]!.cm.a ?? [])) {
              lsv = x;
              break timLá;
            }
          }
        expect(lsv, `${nam}: phải dựng được lá có ${(ds[0]!.cm.a ?? []).join('+')} ở ${chi}`).not.toBeNull();
        const theoChi = new Map(lsv!.cung12.map(c => [c.chi, c]));
        const i = CHI.indexOf(chi as (typeof CHI)[number]);
        const nhan = new Set<string>();
        for (const k of [0, 4, 8, 6]) {
          const c = theoChi.get(CHI[(i + k) % 12]);
          for (const sao of c?.saoTatCa ?? []) {
            nhan.add(sao.ten);
            if (sao.hoa !== undefined && sao.hoa !== 'Kỵ') nhan.add(`Hóa ${sao.hoa}`);
          }
        }
        const co = (LOAI[ds[0]!.cm.loaiSao ?? ''] ?? []).some(t => nhan.has(t));
        expect(co, `${nam} ${chi}: tứ chính phải có ${ds[0]!.cm.loaiSao}`).toBe(true);
      }
    }
  });

  it('vongThaiTueKhoangCach: trong vòng Thái Tuế của 12 năm lưu (đủ 12 chi Thái Tuế), Bạch Hổ luôn cách Thái Tuế đúng 8 cung', () => {
    const ds = CAC_CHUNG_MINH.filter(x => x.cm.loai === 'vongThaiTueKhoangCach');
    expect(ds.length).toBeGreaterThan(0);
    const lsv = buildLaSoTuVi({ calendar: 'am', date: { year: 1990, month: 5, day: 15 }, hour: 10, minute: 0, gender: 'nam', tz: 7 });
    const daThay = new Set<string>();
    for (let nam = 2000; nam <= 2011; nam++) {
      const vong = luuNienTuVi(lsv, nam).thaiTue;
      const chi = (ten: string) => vong.find(x => x.ten === ten)?.chi;
      const a = chi(ds[0]!.cm.a[0]!);
      const b = chi(ds[0]!.cm.b?.[0] ?? '');
      expect(a, `${nam}: thiếu ${ds[0]!.cm.a[0]} trong vòng Thái Tuế`).toBeDefined();
      expect(b).toBeDefined();
      daThay.add(a!);
      for (const { cm } of ds) {
        const lech = (((CHI.indexOf(b as (typeof CHI)[number]) - CHI.indexOf(chi(cm.a[0]!) as (typeof CHI)[number])) % 12) + 12) % 12;
        expect(lech, `${nam}: ${cm.b?.[0]} phải cách ${cm.a[0]} đúng ${cm.khoangCach} cung`).toBe(cm.khoangCach);
      }
    }
    expect(daThay.size).toBe(12);
  });

  it('gioLuon: sinh giờ Mão thì 昌曲 cùng ở Mùi, giờ Dậu cùng ở Sửu (cùng cách an Văn Xương/Văn Khúc của engine)', () => {
    const ds = CAC_CHUNG_MINH.filter(x => x.cm.loai === 'gioLuon');
    expect(ds.length).toBeGreaterThan(0);
    for (const { cm } of ds) for (const chi of cm.gio ?? []) {
      const k = CHI.indexOf(chi as (typeof CHI)[number]);
      const gio = k === 0 ? 23 : 2 * k - 1; // chiGioCuaGio: floor((gio+1)/2) % 12 = k
      const lsv = buildLaSoTuVi({ calendar: 'am', date: { year: 1990, month: 5, day: 15 }, hour: gio, minute: 0, gender: 'nu', tz: 7 });
      const noi = lsv.cung12.filter(c => cm.a.every(t => c.saoTatCa.some(s => s.ten === t))).map(c => c.chi);
      expect(noi, `${cm.a.join('+')} phải cùng một cung khi sinh giờ ${chi}`).toHaveLength(1);
      if (cm.a.includes('Văn Xương') && cm.a.includes('Văn Khúc')) expect(noi[0]).toBe(chi === 'Mão' ? 'Mùi' : chi === 'Dậu' ? 'Sửu' : noi[0]);
    }
  });
});

describe('đợt 9 — lá mẫu phủ TỪNG câu luật điều kiện (tests/fixtures/luan-giai-dot7/phu-luat.json)', () => {
  interface ViKhop {
    loai: 'cung' | 'han' | 'luu';
    vi: string;
    nam?: number;
  }
  const PHU = JSON.parse(readFileSync(join(fileURLToPath(new URL('./fixtures/luan-giai-dot7/', import.meta.url)), 'phu-luat.json'), 'utf8')) as {
    mau: Record<string, { input: ChartInput; vi: ViKhop[] }>;
  };
  // mọi câu có bảng luật điều kiện (có dk hoặc có vong), không phải "không dò"
  const TAT_CA_CAU_CO_LUAT = Object.entries(DATA.doan).filter(([, d]) => {
    const L = d.nhom === 'G.toHop' ? d.phanTich?.luat : undefined;
    return !!L && !L.nd && ((L.dk?.length ?? 0) > 0 || ((L as { vong?: unknown[] }).vong ?? []).length > 0);
  });
  interface Khop {
    id: string;
  }

  it('mọi câu có luật điều kiện đều có đúng một lá mẫu, và không có lá mẫu thừa (228 câu sau đợt 9)', () => {
    expect(TAT_CA_CAU_CO_LUAT).toHaveLength(228);
    expect(Object.keys(PHU.mau).sort()).toEqual(TAT_CA_CAU_CO_LUAT.map(([id]) => id).sort());
  });

  for (const [id, m] of Object.entries(PHU.mau)) {
    it(`${id} khớp đúng nơi đã ghi`, () => {
      expect(m.vi.length).toBeGreaterThan(0);
      const lsv = buildLaSoTuVi(m.input);
      const cacNam = [...new Set(m.vi.flatMap(v => (v.loai === 'luu' ? [v.nam as number] : [])))].sort((a, b) => a - b);
      const luuTheoNam = Object.fromEntries(cacNam.map(n => [String(n), luuNienTuVi(lsv, n)]));
      const kq = buildLuanDot7(lsv, cacNam, luuTheoNam);
      for (const v of m.vi) {
        const ds: Khop[] = v.loai === 'cung' ? (kq.toHopLuat[v.vi] ?? []) : v.loai === 'han' ? (kq.hanLuat[v.vi] ?? []) : (kq.luuLuat[String(v.nam)]?.[v.vi] ?? []);
        expect(ds.some(x => x.id === id), `${id} phải khớp ở ${v.loai} ${v.vi} ${v.nam ?? ''}`).toBe(true);
      }
    });
  }
});

// ═══════════ KIỂM ĐỘC LẬP ĐỢT 9 (phần cách cục + so bản TS với oracle trên 276 lá phủ) ═══════════
// Bối cảnh: bảng cách cục của đợt 7 chưa từng được quét phủ. Đợt 9 quét 6.000 lá: 6 cách KHÔNG BAO GIỜ khớp — 1 cách viết sai điều kiện
// (kc_quy_08), 5 cách đòi cấu hình KHÔNG THỂ xảy ra theo phép an sao (天梁 luôn kế sau 天相; 武曲 không bao giờ kề 天相; 日月 không bao giờ giáp 紫微).
// Từ đợt 9: mọi cách có điều kiện phải có một lá mẫu làm nó khớp (phu-cach.json), và kết quả của bản TS trên từng lá mẫu phủ (câu lẫn cách)
// phải trùng khớp TUYỆT ĐỐI với sha256 của bản tham chiếu Python (phu-luat.oracle.json) — 12 lá mẫu của snapshot chính không chạm hết các predicate hiếm.

const THU_MUC_PHU = fileURLToPath(new URL('./fixtures/luan-giai-dot7/', import.meta.url));
function chuanHoa(x: unknown): string {
  if (Array.isArray(x)) return `[${x.map(chuanHoa).join(',')}]`;
  if (x !== null && typeof x === 'object') {
    const o = x as Record<string, unknown>;
    return `{${Object.keys(o)
      .sort()
      .map(k => `${JSON.stringify(k)}:${chuanHoa(o[k])}`)
      .join(',')}}`;
  }
  return JSON.stringify(x);
}

describe('đợt 9 — lá mẫu phủ TỪNG cách cục có điều kiện (tests/fixtures/luan-giai-dot7/phu-cach.json)', () => {
  const PHU_CACH = JSON.parse(readFileSync(join(THU_MUC_PHU, 'phu-cach.json'), 'utf8')) as { mau: Record<string, { input: ChartInput; vi: string }> };
  const CACH_CO_DK = [
    ...Object.entries(DATA.cachRule).map(([id, r]) => ({ id, r, loai: 'cachCuc' as const })),
    ...Object.entries(DATA.cachHanRule).map(([id, r]) => ({ id, r, loai: 'cachHan' as const })),
  ].filter(x => (x.r.dk?.length ?? 0) > 0);

  it('mọi cách có điều kiện đều có đúng một lá mẫu, không thiếu / thừa; 46 cách của lá số + 3 cách của đại hạn', () => {
    expect(CACH_CO_DK.filter(x => x.loai === 'cachCuc')).toHaveLength(46);
    expect(CACH_CO_DK.filter(x => x.loai === 'cachHan')).toHaveLength(3);
    expect(Object.keys(PHU_CACH.mau).sort()).toEqual(CACH_CO_DK.map(x => x.id).sort());
  });

  for (const x of CACH_CO_DK) {
    it(`cách ${x.id} khớp trên lá mẫu đã ghi (${x.loai === 'cachCuc' ? 'cách của lá số' : 'cách của đại hạn'})`, () => {
      const m = PHU_CACH.mau[x.id];
      expect(m, 'thiếu lá mẫu').toBeDefined();
      const kq = buildLuanDot7(buildLaSoTuVi(m.input), [], {});
      if (x.loai === 'cachCuc') expect(kq.cachCuc.find(d => d.id === x.id)?.trangThai, m.vi).toBe('khớp');
      else expect(kq.cachHan.some(blk => blk.doan.some(d => d.id === x.id && d.trangThai === 'khớp')), m.vi).toBe(true);
    });
  }
});

describe('đợt 9 — trên 276 lá mẫu phủ, bản TS trùng khớp TUYỆT ĐỐI với bản tham chiếu Python (phu-oracle.json)', () => {
  interface ViKhop { loai: 'cung' | 'han' | 'luu'; vi: string; nam?: number }
  const DAP_AN = JSON.parse(readFileSync(join(THU_MUC_PHU, 'phu-oracle.json'), 'utf8')) as {
    sha256Data: string;
    cacMuc: string[];
    mau: Record<string, { loai: 'cau' | 'cach'; input: ChartInput; cacNam: number[]; sha256: string; khớp: Array<{ id: string }> }>;
  };
  const sha = (x: unknown) => createHash('sha256').update(chuanHoa(x)).digest('hex');

  it('đáp án ghi trên đúng data hiện tại (sha256) — đổi data thì chạy lại scripts/tu-vi-luan-dot7-phu-snapshot.py; đủ 228 câu + 49 cách', () => {
    expect(DAP_AN.sha256Data).toBe(createHash('sha256').update(readFileSync(fileURLToPath(new URL('../data/tu-vi/luan-giai-dot7.json', import.meta.url)))).digest('hex'));
    expect(Object.values(DAP_AN.mau).filter(m => m.loai === 'cau')).toHaveLength(228);
    expect(Object.values(DAP_AN.mau).filter(m => m.loai === 'cach')).toHaveLength(49);
  });

  for (const [id, m] of Object.entries(DAP_AN.mau)) {
    it(`${id}`, () => {
      const lsv = buildLaSoTuVi(m.input);
      const luuTheoNam = Object.fromEntries(m.cacNam.map(n => [String(n), luuNienTuVi(lsv, n)]));
      const kq = buildLuanDot7(lsv, m.cacNam, luuTheoNam) as unknown as Record<string, unknown>;
      const muc: Record<string, unknown> = {};
      for (const k of DAP_AN.cacMuc) if (k in kq) muc[k] = kq[k];
      expect(sha(muc), `bản TS lệch oracle trên lá ${JSON.stringify(m.input)} — chạy: python3 -I packages/engine/scripts/tu-vi-luan-dot7-phu-snapshot.py --in ${id}`).toBe(m.sha256);
      // và đúng câu / cách được phủ phải khớp ở nơi oracle ghi
      expect(m.khớp.length).toBeGreaterThan(0);
      const ids = (xs: unknown) => JSON.stringify(xs);
      if (m.loai === 'cach') expect(ids(muc.cachCuc) + ids(muc.cachHan)).toContain(`"id":"${id}"`);
      else expect(ids(muc.toHopLuat) + ids(muc.hanLuat) + ids(muc.luuLuat)).toContain(`"id":"${id}"`);
    });
  }
});
