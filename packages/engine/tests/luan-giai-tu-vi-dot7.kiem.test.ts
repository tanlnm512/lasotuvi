import { describe, it, expect } from 'vitest';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';
import type { ChartInput } from '../src/engine/types';
import { buildLaSoTuVi, luuNienTuVi } from '../src/engine';
import { buildLuanDot7 } from '../src/engine/luan-giai-tu-vi-dot7';
import { buildLuanGiaiTuVi } from '../src/engine/luan-giai-tu-vi';
import type { DoanTuVi, LuanGiaiTuVi } from '../src/engine/types';

// ═══════════ KIỂM ĐỘC LẬP ĐỢT 7 — bản TS (src/engine/luan-giai-tu-vi-dot7.ts) phải TRÙNG KHỚP TUYỆT ĐỐI với bản tham chiếu ═══════════
// Bản tham chiếu Python (phiên chính viết): scripts/tu-vi-luan-dot7-oracle.py. "Đáp án" cho từng lá mẫu được ghi ở
// tests/fixtures/luan-giai-dot7/<tên>.oracle.json bởi scripts/tu-vi-luan-dot7-snapshot.py (không sửa tay).
// Test này do phiên chính viết — không lấy từ tác giả bản TS.

interface Mau {
  ten: string;
  input: ChartInput;
  cacNam: number[];
}
interface Snapshot {
  ten: string;
  input: ChartInput;
  cacNam: number[];
  sha256Data: string;
  ketQua: unknown;
}

const THU_MUC = fileURLToPath(new URL('./fixtures/luan-giai-dot7/', import.meta.url));
const BO_MAU = (JSON.parse(readFileSync(join(THU_MUC, 'bo-mau.json'), 'utf8')) as { mau: Mau[] }).mau;
const DATA = fileURLToPath(new URL('../data/tu-vi/luan-giai-dot7.json', import.meta.url));
const DATA_JSON = JSON.parse(readFileSync(DATA, 'utf8')) as { doan: Record<string, { dich: string; trich: string; nguonTrich: string; dong: number; nhom: string }>; quyUoc: string[] };

/** JSON chuẩn hoá (key sắp xếp) — để so bất kể thứ tự key object */
function chuanHoa(x: unknown): string {
  if (Array.isArray(x)) return `[${x.map(chuanHoa).join(',')}]`;
  if (x !== null && typeof x === 'object') {
    const o = x as Record<string, unknown>;
    return `{${Object.keys(o)
      .sort()
      .map((k) => `${JSON.stringify(k)}:${chuanHoa(o[k])}`)
      .join(',')}}`;
  }
  return JSON.stringify(x);
}

/** Tìm chỗ lệch đầu tiên giữa hai kết quả (để báo lỗi dễ đọc) */
function viTriLech(a: unknown, b: unknown, duong = '$', depth = 0): string | null {
  if (chuanHoa(a) === chuanHoa(b)) return null;
  if (Array.isArray(a) && Array.isArray(b)) {
    for (let i = 0; i < Math.max(a.length, b.length); i++) {
      const v = viTriLech(a[i], b[i], `${duong}[${i}]`, depth + 1);
      if (v) return v;
    }
  }
  if (a !== null && b !== null && typeof a === 'object' && typeof b === 'object' && !Array.isArray(a) && !Array.isArray(b)) {
    const ka = Object.keys(a as object);
    const kb = Object.keys(b as object);
    const thieu = ka.find((k) => !kb.includes(k));
    if (thieu) return `${duong}: TS có key "${thieu}", oracle không có`;
    const thieu2 = kb.find((k) => !ka.includes(k));
    if (thieu2) return `${duong}: oracle có key "${thieu2}", TS không có`;
    for (const k of ka) {
      const v = viTriLech((a as Record<string, unknown>)[k], (b as Record<string, unknown>)[k], `${duong}.${k}`, depth + 1);
      if (v) return v;
    }
  }
  return `${duong}\n    TS    : ${chuanHoa(a)?.slice(0, 400)}\n    oracle: ${chuanHoa(b)?.slice(0, 400)}`;
}

const snapshot = (ten: string): Snapshot => JSON.parse(readFileSync(join(THU_MUC, `${ten}.oracle.json`), 'utf8')) as Snapshot;

describe('Đợt 7 — bản TS trùng khớp tuyệt đối với bản tham chiếu Python', () => {
  it('snapshot ghi trên đúng data hiện tại (sha256) — đổi data thì chạy lại scripts/tu-vi-luan-dot7-snapshot.py', () => {
    const sha = createHash('sha256').update(readFileSync(DATA)).digest('hex');
    for (const m of BO_MAU) expect(snapshot(m.ten).sha256Data, `snapshot ${m.ten} lỗi thời`).toBe(sha);
  });

  for (const m of BO_MAU) {
    it(`${m.ten}: buildLuanDot7 = oracle (${m.cacNam.join(', ')})`, () => {
      const lsv = buildLaSoTuVi(m.input);
      // đợt 8 — ngữ cảnh năm lưu cho luật lưu, dựng theo đúng thứ tự cacNam như oracle (CLI --luu-nien N)
      const luu = Object.fromEntries(m.cacNam.map((n) => [String(n), luuNienTuVi(lsv, n)] as const));
      const ts = buildLuanDot7(lsv, m.cacNam, luu);
      const sn = snapshot(m.ten);
      const lech = viTriLech(ts, sn.ketQua);
      expect(lech, `lệch đầu tiên tại ${lech?.split('\n')[0] ?? ''}`).toBeNull();
    });

    it(`${m.ten}: thứ tự key của saoOChi / toHop / nam / toHopLuat / hanLuat / luuLuat đúng như oracle`, () => {
      const lsv = buildLaSoTuVi(m.input);
      const luu = Object.fromEntries(m.cacNam.map((n) => [String(n), luuNienTuVi(lsv, n)] as const));
      const ts = buildLuanDot7(lsv, m.cacNam, luu);
      const kq = snapshot(m.ten).ketQua as Record<string, Record<string, unknown>>;
      for (const k of ['saoOChi', 'toHop', 'nam', 'toHopLuat', 'hanLuat', 'luuLuat'] as const) {
        expect(Object.keys(ts[k]), k).toEqual(Object.keys(kq[k]));
      }
    });
  }

  it('thuần: gọi hai lần ra như nhau; không có năm → nam rỗng', () => {
    const lsv = buildLaSoTuVi(BO_MAU[0].input);
    const luu = Object.fromEntries([2027, 2028].map((n) => [String(n), luuNienTuVi(lsv, n)] as const));
    expect(JSON.stringify(buildLuanDot7(lsv, [2027, 2028], luu))).toBe(JSON.stringify(buildLuanDot7(lsv, [2027, 2028], luu)));
    expect(buildLuanDot7(lsv, []).nam).toEqual({});
  });
});

// ═══════════ KIỂM TỰ NGHIỆM (không lấy từ oracle): tính chất phải đúng theo cách đọc quy ước đợt 7 ═══════════
const mau = BO_MAU[0]; // nam 1990-12-05 10:30: Mệnh@Ngọ (Vũ Khúc{Quyền}, Thiên Phủ, Hỏa Tinh, Địa Không), Phụ Mẫu@Mùi (Thái Dương{Lộc}, Thái Âm{Khoa}, Đà La), Phúc Đức@Thân (Tham Lang, Lộc Tồn, Thiên Mã)
const mauNu = BO_MAU[1]; // nữ 1985-07-20 04:15: Mệnh@Tỵ (Liêm Trinh, Tham Lang, Hỏa Tinh), Thân@Dậu (Vũ Khúc, Thất Sát, Tả Phụ)

describe('Đợt 7 — tính chất độc lập với oracle', () => {
  it('Mệnh theo chi: lá mẫu Mệnh Ngọ → dd_午 + sp_午; nữ 1985 Mệnh Tỵ → dd_巳 + sp_巳', () => {
    const kq = buildLuanDot7(buildLaSoTuVi(mau.input), [2027]);
    expect(kq.menhChi.map((d) => d.id)).toEqual(['dd_午', 'sp_午']);
    const kn = buildLuanDot7(buildLaSoTuVi(mauNu.input), []);
    expect(kn.menhChi.map((d) => d.id)).toEqual(['dd_巳', 'sp_巳']);
    expect(kq.menhChi[0].chuDe).toContain('cung Ngọ — được đất');
    expect(kq.menhChi[1].chuDe).toContain('mất đất');
  });

  it('lưu niên 2027 (Đinh Mùi → Phụ Mẫu): khối 1 khớp nhờ Thái Âm + can Canh ∈ 庚壬; 2028 (Mậu Thân → Phúc Đức) khối 1 khớp nhờ vế "Canh sinh nhân"; khối 3 không gắn trạng thái', () => {
    const kq = buildLuanDot7(buildLaSoTuVi(mau.input), [2027, 2028]);
    const n27 = kq.nam['2027'];
    expect(n27.map((d) => d.id)).toEqual(['tn_未_1', 'tn_未_2', 'tn_未_3']);
    expect(n27.map((d) => d.trangThai)).toEqual(['khớp', 'không khớp', undefined]);
    expect(n27[0].dieuKien?.[1]).toContain('cung năm có Thái Âm');
    expect(n27[0].dieuKien?.[1]).toContain('→ khớp');
    expect(n27[0].chuDe).toBe('Lưu niên 2027 (Đinh Mùi, 38 tuổi) — Thái Tuế và tiểu hạn đến cung Mùi (Phụ Mẫu): nhập miếu hóa cát');
    const n28 = kq.nam['2028'];
    expect(n28[0].trangThai).toBe('khớp');
    expect(n28[0].dieuKien?.some((x) => x.includes('庚生人亦发财发福') && x.endsWith('→ khớp'))).toBe(true);
    expect(n28[1].trangThai).toBe('không khớp');
    expect(n28[2].trangThai).toBeUndefined();
  });

  it('can chi năm đúng từ mốc 1984 Giáp Tý, kể cả năm trước 1984 (số dư âm)', () => {
    const kq = buildLuanDot7(buildLaSoTuVi(mauNu.input), [1983, 1984, 2029]);
    expect(kq.nam['1983'][0].chuDe).toContain('(Quý Hợi, ');
    expect(kq.nam['1984'][0].chuDe).toContain('(Giáp Tý, ');
    expect(kq.nam['2029'][0].chuDe).toContain('(Kỷ Dậu, ');
    expect(Object.keys(kq.nam)).toEqual(['1983', '1984', '2029']);
  });

  it('cách cục: 55 đoạn = 46 cách dò + 7 bài thơ + 2 cách không dò (8 cách 定杂局 chuyển sang cachHan — xem ở từng đại hạn; đợt 12 kc_quy_10 sang dò được); nam 1990 Ngọ khớp Phủ Tướng triều viên; nữ 1985 khớp Tả Hữu triều viên + Tham Lang ngộ Hỏa + Tài dữ Tù cừu + Văn tinh ám củng', () => {
    const kq = buildLuanDot7(buildLaSoTuVi(mau.input), []);
    expect(kq.cachCuc.length).toBe(55);
    const dem = { 'khớp': 0, 'không khớp': 0, 'không dò': 0 };
    for (const d of kq.cachCuc) if (d.trangThai) dem[d.trangThai]++;
    expect(dem).toEqual({ 'khớp': 1, 'không khớp': 52, 'không dò': 2 });
    const kn = buildLuanDot7(buildLaSoTuVi(mauNu.input), []);
    expect(kn.cachCuc.filter((d) => d.trangThai === 'khớp').map((d) => d.id).sort()).toEqual(['cg_03', 'cg_03_t', 'cg_07', 'cg_07_t', 'kc_ban_05', 'kc_quy_21']);
    // mỗi cách không dò đều ghi lý do
    for (const d of kq.cachCuc.filter((x) => x.trangThai === 'không dò')) expect(d.dieuKien?.[0]).toMatch(/^không dò: .+/);
  });

  it('kc_quy_10 Mã đầu đới kiếm (đợt 12 — dị bản CÁT 马头带箭): Mệnh Ngọ có (Thiên Đồng+Thái Âm hoặc Tham Lang) + Kình/Đà + can năm Bính|Mậu thì khớp; lá can Canh không khớp; dị bản HUNG in kèm bt chưa máy hóa', () => {
    // lá mẫu thật (âm lịch 1986-01-01 16:00 nam — Bính Dần): Mệnh Ngọ có Thiên Đồng, Thái Âm + Kình Dương
    const kq = buildLuanDot7(buildLaSoTuVi({ calendar: 'am', date: { year: 1986, month: 1, day: 1 }, hour: 16, minute: 0, gender: 'nam', tz: 7 }), []);
    const d = kq.cachCuc.find((x) => x.id === 'kc_quy_10');
    expect(d?.trangThai).toBe('khớp');
    expect(d?.dieuKien?.join(' ')).toContain('trong Thiên Đồng + Tham Lang tại Mệnh: có Thiên Đồng');
    expect(d?.dieuKien?.join(' ')).toContain('trong Kình Dương + Đà La tại Mệnh: có Kình Dương');
    expect(d?.dieuKien?.join(' ')).toContain('chi Mệnh ở Ngọ');
    expect(d?.dieuKien?.join(' ')).toContain('can năm sinh nhắc: Bính, Mậu — lá số Bính (khớp)');
    expect(d?.bienThe?.[0]?.dung).toBeNull(); // dị bản HUNG chỉ in nguyên văn, không kiểm
    // lá mẫu nhánh Tham Lang (âm 1998-10-09 09:58 nữ — Mậu Dần, lá mẫu phủ trong phu-cach.json)
    const k2 = buildLuanDot7(buildLaSoTuVi({ calendar: 'am', date: { year: 1998, month: 10, day: 9 }, hour: 9, minute: 58, gender: 'nu', tz: 7 }), []);
    expect(k2.cachCuc.find((x) => x.id === 'kc_quy_10')?.trangThai).toBe('khớp');
    // lá mẫu nam 1990 (Canh Ngọ) — can không thuộc 丙戊 → không khớp
    const k3 = buildLuanDot7(buildLaSoTuVi(mau.input), []);
    const d3 = k3.cachCuc.find((x) => x.id === 'kc_quy_10');
    expect(d3?.trangThai).toBe('không khớp');
    expect(d3?.dieuKien?.join(' ')).toContain('can năm sinh nhắc: Bính, Mậu — lá số Canh (không khớp)');
  });

  it('tham khảo: 1 câu ngũ hành + 84 câu phú nam (17 câu phú nữ) + 23 đoạn luận người + 10 đoạn thập đẳng luận', () => {
    const kq = buildLuanDot7(buildLaSoTuVi(mau.input), []);
    const ids = kq.thamKhao.map((d) => d.id);
    expect(ids[0]).toBe('gc_ngu_hanh');
    expect(ids.filter((i) => i.startsWith('tk_cot_')).length).toBe(84);
    expect(ids.filter((i) => i.startsWith('tk_nu_')).length).toBe(0);
    expect(ids.filter((i) => i.startsWith('ln_')).length).toBe(23);
    expect(ids.filter((i) => i.startsWith('td_')).length).toBe(10);
    const kn = buildLuanDot7(buildLaSoTuVi(mauNu.input), []).thamKhao.map((d) => d.id);
    expect(kn.filter((i) => i.startsWith('tk_nu_')).length).toBe(17);
    expect(kn.filter((i) => i.startsWith('tk_cot_')).length).toBe(0);
  });

  it('sao ở chi & tổ hợp: chỉ xuất đoạn khớp, gắn đúng cung có sao; từng đoạn có 1+ dòng đối chiếu', () => {
    const kq = buildLuanDot7(buildLaSoTuVi(mau.input), []);
    expect(kq.saoOChi['Điền Trạch'].map((d) => d.id)).toEqual(['dp_01', 'dp_02']); // Dậu: Kình Dương; Thiên Cơ + Cự Môn
    expect(kq.saoOChi['Mệnh']).toEqual([expect.objectContaining({ id: 'dc_03', trangThai: 'khớp' })]); // Ngọ: Thiên Phủ
    expect(kq.saoOChi['Tử Tức']).toBeUndefined();
    expect(kq.toHop['Mệnh'].map((d) => d.id)).toEqual(['ty_武曲庙辰戌丑未旺子午平巳亥无失陷_05']); // 武曲廉贞贪杀便作经商: Vũ Khúc ở Mệnh, Liêm Trinh (Tài Bạch), Thất Sát (Thiên Di) trong tam phương tứ chính
    expect(kq.toHop['Điền Trạch']).toBeUndefined(); // 机月同梁作吏人/巨宿天机为破荡: chú sách nêu điều kiện (Mệnh ở Dần-Thân; nữ mệnh ở Mão-Dậu) → không tự ghép
    expect(kq.toHop['Nô Bộc'].map((d) => d.id)).toEqual(['ty_天梁庙子午寅卯辰戌旺丑未地酉陷申巳亥_07']); // 天梁太阳昌禄会: Thiên Lương ở Nô Bộc (Hợi), Thái Dương + Hóa Lộc ở Phụ Mẫu (Mùi), Văn Xương ở Huynh Đệ (Mão) — tam hợp
    expect(kq.toHop['Phụ Mẫu'].map((d) => d.id)).toEqual(['ty_太阳太阴拱照_09', 'ty_太阳太阴拱照_11']); // 阴阳左右合为佳 + 日月羊陀多克亲: Thái Dương, Thái Âm, Đà La ở Phụ Mẫu; Tả Phụ, Hữu Bật ở Tật Ách (Sửu)
    expect(kq.toHop['Phúc Đức']).toBeUndefined(); // 禄马最喜交驰 chỉ một cụm sao viết tắt, không kèm chi/can → không tự ghép (xem ở mục tham khảo theo sao)
    for (const ds of [...Object.values(kq.saoOChi), ...Object.values(kq.toHop)]) {
      for (const d of ds) {
        expect(d.trangThai).toBe('khớp');
        expect(d.dieuKien?.length ?? 0).toBeGreaterThan(0);
      }
    }
  });

  it('tham khảo theo sao: 31 mục (25 mục sao + 6 mục cung/nạp âm), mục không có neo vẫn in, neoPresent đúng sao có trong lá', () => {
    const kq = buildLuanDot7(buildLaSoTuVi(mau.input), []);
    expect(kq.thamKhaoSao.length).toBe(31);
    const hoa = kq.thamKhaoSao.find((m) => m.tenKhoiViet === 'Hóa Khoa, Hóa Quyền, Hóa Lộc')!;
    expect(hoa.neoPresent).toEqual(['Hóa Khoa (Thái Âm)', 'Hóa Quyền (Vũ Khúc)', 'Hóa Lộc (Thái Dương)']);
    expect(kq.thamKhaoSao.find((m) => m.tenKhoiViet === 'Cung Mệnh')!.neoPresent).toEqual([]);
    expect(kq.thamKhaoSao.find((m) => m.tenKhoiViet === 'Thiên Mã')!.doan.length).toBe(3);
  });
});

// ═══════════ TÍCH HỢP vào buildLuanGiaiTuVi: đoạn đợt 7 phải mang đúng nguyên văn / dịch / nguồn của data ═══════════
function gomDot7(x: LuanGiaiTuVi): Array<{ moTa: string; d: DoanTuVi }> {
  const ds: Array<{ moTa: string; d: DoanTuVi }> = [];
  for (const c of x.cacCung) for (const d of c.doanDot7 ?? []) ds.push({ moTa: `cung ${c.tenCung}`, d });
  for (const n of x.luuNien) for (const d of n.doanDot7 ?? []) ds.push({ moTa: `năm ${n.nam}`, d });
  if (x.dot7) {
    for (const d of x.dot7.menhChi) ds.push({ moTa: 'Mệnh theo chi', d });
    for (const d of x.dot7.cachCuc) ds.push({ moTa: 'cách cục', d });
    for (const d of x.dot7.thamKhao) ds.push({ moTa: 'tham khảo', d });
    for (const m of x.dot7.thamKhaoSao) for (const d of m.doan) ds.push({ moTa: `luận về ${m.tenKhoiViet}`, d });
  }
  return ds;
}

describe('Đợt 7 — tích hợp buildLuanGiaiTuVi', () => {
  const lg = buildLuanGiaiTuVi(buildLaSoTuVi(mau.input), [2028, 2027]);
  const goc = buildLuanDot7(buildLaSoTuVi(mau.input), [2027, 2028]);

  it('mọi id đợt 7 đều có trong data, vanBan/trich/nguon/dong đúng data, chủ đề & đối chiếu đúng bản gốc', () => {
    const ds = gomDot7(lg);
    expect(ds.length).toBeGreaterThan(150);
    for (const { moTa, d } of ds) {
      const g = DATA_JSON.doan[d.id];
      expect(g, `${moTa}: id ${d.id}`).toBeDefined();
      expect(d.nhom).toBe(g.nhom);
      expect(d.vanBan).toBe(g.dich);
      expect(d.trich).toBe(g.trich);
      expect(d.nguon).toBe(g.nguonTrich);
      expect(d.dong).toBe(g.dong);
      expect(d.vanBan.length, `${moTa}: ${d.id} dịch rỗng`).toBeGreaterThan(0);
      expect(d.chuDe, `${moTa}: ${d.id} chủ đề phải là tiếng Việt`).toMatch(/^(Mệnh|Sao|Lưu niên|Cách cục|Thơ|Luận|Đấu số|Nữ mệnh|Định|Tổ hợp) /);
    }
    const theoId = new Map(gomDot7(lg).map((x) => [x.d.id, x.d]));
    for (const d of [...goc.menhChi, ...goc.cachCuc, ...goc.thamKhao]) {
      const t = theoId.get(d.id)!;
      expect(t.chuDe).toBe(d.chuDe);
      expect(t.dieuKien).toEqual(d.dieuKien);
      expect(t.trangThai).toEqual(d.trangThai);
    }
  });

  it('cung: doanDot7 = saoOChi rồi toHop rồi toHopLuat (bảng luật đợt 8) của cung đó, đúng thứ tự lsv.cung12; năm: doanDot7 = 3 khối của chi năm rồi luật lưu (các năm tăng dần)', () => {
    expect(lg.cacCung.map((c) => c.tenCung)).toEqual(buildLaSoTuVi(mau.input).cung12.map((c) => c.tenCung));
    for (const c of lg.cacCung) {
      expect((c.doanDot7 ?? []).map((d) => d.id)).toEqual(
        [...(goc.saoOChi[c.tenCung] ?? []), ...(goc.toHop[c.tenCung] ?? []), ...(goc.toHopLuat[c.tenCung] ?? [])].map((d) => d.id)
      );
    }
    expect(lg.luuNien.map((n) => n.nam)).toEqual([2027, 2028]);
    for (const n of lg.luuNien) {
      // đợt 8: doanDot7 gồm 3 khối cũ + mọi đoạn khớp của bảng luật lưu năm ấy (thứ tự key của object luuLuat)
      const ketCachNam = [...(goc.nam[String(n.nam)] ?? []), ...Object.values(goc.luuLuat[String(n.nam)] ?? {}).flat()];
      expect((n.doanDot7 ?? []).map((d) => d.id)).toEqual(ketCachNam.map((d) => d.id));
      expect((n.doanDot7 ?? []).map((d) => d.trangThai)).toEqual(ketCachNam.map((d) => d.trangThai));
    }
  });

  it('phần gắn cả lá số: menhChi, cachCuc 55, thamKhao, thamKhaoSao + quy ước đợt 7', () => {
    expect(lg.dot7?.menhChi.map((d) => d.id)).toEqual(goc.menhChi.map((d) => d.id));
    expect(lg.dot7?.cachCuc.length).toBe(55);
    expect(lg.dot7?.thamKhao.length).toBe(goc.thamKhao.length);
    expect(lg.dot7?.thamKhaoSao.map((m) => [m.tenKhoi, m.tenKhoiViet, m.mucViet, m.neoPresent])).toEqual(
      goc.thamKhaoSao.map((m) => [m.tenKhoi, m.tenKhoiViet, m.mucViet, m.neoPresent])
    );
    expect(lg.quyUocDot7).toEqual(DATA_JSON.quyUoc);
    expect(lg.quyUocDot7?.length).toBeGreaterThanOrEqual(9);
  });

  it('không đụng kết quả đợt 6: số đoạn cũ không đổi', () => {
    // lá mẫu đợt 6: đối chiếu 1 đoạn; Mệnh có đoạn; mỗi cung khác có đoạn C hoặc C.chung
    expect(lg.doiChieuTenSao.length).toBe(1);
    expect(lg.cacCung.find((c) => c.laMenh)!.doan.length).toBeGreaterThan(0);
    expect(lg.luanHanChung.length).toBe(3);
    expect(lg.luanNienChung.length).toBe(6);
  });
});

// ═══════════ KIỂM ĐỘC LẬP ĐỢT 8 — bảng luật điều kiện 论诸星同垣 + 8 cách 定杂局 của đại hạn ═══════════
// Phiên chính viết (không lấy từ tác giả bản TS). Kỳ vọng suy từ NGUYÊN VĂN câu luật (trích trong tên test) và tự tính
// từ lá số bằng các helper ngay dưới đây — tam phương tứ chính = cung + hai cung tam hợp (chi ±4) + cung đối (chi +6);
// kề = hai cung cạnh theo địa chi — không chép từ một lần chạy của oracle.
interface LuatDot8 {
  cung: string[];
  nguCanh?: 'han' | 'luu' | null;
  dk?: unknown[];
  bt?: Array<{ dk?: unknown[] }>;
  vong?: Array<{ dk?: unknown[] }>;
  nd?: string;
  ghiChu?: string;
}
interface DoanDataDot8 {
  nhom: string;
  phanTich?: { loai?: string; donGian?: boolean; luat?: LuatDot8 };
}
const D8 = DATA_JSON as unknown as { doan: Record<string, DoanDataDot8>; loaiSao: Record<string, string[]> };
type CungDot8 = { tenCung: string; chi: string; cuThan: boolean; saoTatCa: Array<{ ten: string; hoa?: string }>; vong: { truongSinh: string } };
const CHI_DOT8 = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi'];
const c12Dot8 = (lsv: ReturnType<typeof buildLaSoTuVi>): CungDot8[] => lsv.cung12 as unknown as CungDot8[];
const cungChiDot8 = (c12: CungDot8[], chi: string): CungDot8 => c12.find((c) => c.chi === chi)!;
const tftcDot8 = (c12: CungDot8[], c: CungDot8): CungDot8[] => [0, 4, 8, 6].map((k) => cungChiDot8(c12, CHI_DOT8[(CHI_DOT8.indexOf(c.chi) + k) % 12]));
const keDot8 = (c12: CungDot8[], c: CungDot8): CungDot8[] => [11, 1].map((k) => cungChiDot8(c12, CHI_DOT8[(CHI_DOT8.indexOf(c.chi) + k) % 12]));
const coSaoDot8 = (c: CungDot8, ten: string): boolean => c.saoTatCa.some((s) => s.ten === ten);
const coHoaDot8 = (c: CungDot8, hoa: string): boolean => c.saoTatCa.some((s) => s.hoa === hoa);
const nguCanhDot8 = (m: Mau, lsv: ReturnType<typeof buildLaSoTuVi>) => Object.fromEntries(m.cacNam.map((n) => [String(n), luuNienTuVi(lsv, n)]));
const nguCanhNam = (lsv: ReturnType<typeof buildLaSoTuVi>, cacNam: number[]) => Object.fromEntries(cacNam.map((n) => [String(n), luuNienTuVi(lsv, n)]));
const coId = (ds: Array<{ id: string }> | undefined, id: string): boolean => (ds ?? []).some((d) => d.id === id);
const CAU_DOT8 = Object.entries(D8.doan).filter(([, d]) => d.nhom === 'G.toHop' && d.phanTich?.loai === 'cau');

describe('Đợt 8 — bảng luật điều kiện 论诸星同垣: tính chất độc lập', () => {
  it('263 câu của 论诸星同垣 = 21 câu đơn giản (đợt 7) + 228 câu có luật điều kiện + 14 câu không dò (mỗi câu có lý do) — không câu nào bỏ trống; 6 luật hạn, 8 luật lưu', () => {
    expect(CAU_DOT8).toHaveLength(263);
    const dem = { donGian: 0, luat: 0, khongDo: 0 };
    for (const [id, d] of CAU_DOT8) {
      const L = d.phanTich?.luat;
      if (d.phanTich?.donGian) {
        dem.donGian += 1;
        expect(L?.nd, id).toBeUndefined();
      } else if (L?.nd) {
        dem.khongDo += 1;
        expect(L.nd.trim().length, id).toBeGreaterThan(10);
        expect(L.dk ?? [], id).toHaveLength(0);
      } else {
        dem.luat += 1;
        expect((L?.dk?.length ?? 0) + (L?.vong?.length ?? 0), id).toBeGreaterThan(0);
        expect(L?.cung.length, id).toBeGreaterThan(0);
      }
    }
    // đợt 9: 33 câu không bao giờ khớp lá nào được soát — 25 câu có luật lại, 8 câu chuyển sang không dò kèm bằng chứng cấu trúc (xem luan-giai-tu-vi-dot9-cau-truc.test.ts);
    // sau đó 12 câu không dò nữa có định nghĩa CÓ NGUỒN (昼生/夜生 · 空亡 · 纳音墓库/败地/绝地 · 明禄暗禄 · 禄逢冲破 · 二官符) → 228 câu có luật, 14 câu không dò
    expect(dem).toEqual({ donGian: 21, luat: 228, khongDo: 14 });
    // 6 luật hạn + 8 luật lưu có điều kiện; thêm 1 câu lưu không dò (có lý do) mang nhãn lưu
    expect(CAU_DOT8.filter(([, d]) => d.phanTich?.luat?.nguCanh === 'han' && !d.phanTich?.luat?.nd)).toHaveLength(6);
    expect(CAU_DOT8.filter(([, d]) => d.phanTich?.luat?.nguCanh === 'luu' && !d.phanTich?.luat?.nd)).toHaveLength(8);
    expect(CAU_DOT8.filter(([, d]) => d.phanTich?.luat?.nguCanh === 'luu' && d.phanTich?.luat?.nd)).toHaveLength(1);
  });

  it('danh mục loại sao (theo chú 卷三): 15 cát tinh; tứ sát = Kình, Đà, Hỏa, Linh; sát tinh = tứ sát + Kiếp, Không; hung tinh = sát tinh + Hóa Kỵ; hóa cát = Lộc, Quyền, Khoa; hoa kỳ = Hóa Kỵ', () => {
    expect([...D8.loaiSao.cat].sort()).toEqual(
      ['Tử Vi', 'Thiên Phủ', 'Thiên Tướng', 'Thái Dương', 'Thái Âm', 'Tả Phụ', 'Hữu Bật', 'Văn Xương', 'Văn Khúc', 'Thiên Khôi', 'Thiên Việt', 'Lộc Tồn', 'Hóa Lộc', 'Hóa Quyền', 'Hóa Khoa'].sort()
    );
    const tuSat = ['Kình Dương', 'Đà La', 'Hỏa Tinh', 'Linh Tinh'];
    expect([...D8.loaiSao.sat4].sort()).toEqual([...tuSat].sort());
    expect([...D8.loaiSao.sat6].sort()).toEqual([...tuSat, 'Địa Kiếp', 'Địa Không'].sort());
    expect([...D8.loaiSao.hung].sort()).toEqual([...tuSat, 'Địa Kiếp', 'Địa Không', 'Hóa Kỵ'].sort());
    expect([...D8.loaiSao.hoaCat].sort()).toEqual(['Hóa Lộc', 'Hóa Quyền', 'Hóa Khoa'].sort());
    expect(D8.loaiSao.hoaKy).toEqual(['Hóa Kỵ']);
  });

  it('demLuat suy từ bảng luật: 6 luật hạn × 12 đại hạn = 72 lần kiểm; luật cung / luật lưu kiểm đúng số cung áp dụng ("MỌI" = 12, cung đích danh = cung mang tên ấy, "Thân" = cung có cờ cuThan); khớp ≤ kiểm và = số đoạn trả ra', () => {
    const LUAT = Object.values(D8.doan)
      .map((d) => d.phanTich?.luat)
      .filter((L): L is LuatDot8 => !!L && !L.nd);
    for (const m of BO_MAU) {
      const lsv = buildLaSoTuVi(m.input);
      const kq = buildLuanDot7(lsv, m.cacNam, nguCanhDot8(m, lsv));
      const soCungAp = (L: LuatDot8) =>
        lsv.cung12.filter((c) => L.cung.includes('MỌI') || L.cung.includes(c.tenCung) || (L.cung.includes('Thân') && c.cuThan)).length;
      const dem = kq.demLuat;
      expect(dem.hanKiem, m.ten).toBe(72);
      expect(dem.kiem, m.ten).toBe(LUAT.filter((L) => !L.nguCanh).reduce((s, L) => s + soCungAp(L), 0));
      expect(dem.luuKiem, m.ten).toBe(LUAT.filter((L) => L.nguCanh === 'luu').reduce((s, L) => s + soCungAp(L), 0) * m.cacNam.length);
      expect(dem.khop, m.ten).toBe(Object.values(kq.toHopLuat).reduce((s, x) => s + x.length, 0));
      expect(dem.hanKhop, m.ten).toBe(Object.values(kq.hanLuat).reduce((s, x) => s + x.length, 0));
      expect(dem.luuKhop, m.ten).toBe(Object.values(kq.luuLuat).reduce((s, cm) => s + Object.values(cm).reduce((t, x) => t + x.length, 0), 0));
      expect(dem.khop, m.ten).toBeLessThanOrEqual(dem.kiem);
      expect(dem.hanKhop, m.ten).toBeLessThanOrEqual(dem.hanKiem);
      expect(dem.luuKhop, m.ten).toBeLessThanOrEqual(dem.luuKiem);
      for (const d of [...Object.values(kq.toHopLuat), ...Object.values(kq.hanLuat)].flat()) {
        expect(d.trangThai, d.id).toBe('khớp');
        expect(d.dieuKien?.length ?? 0, d.id).toBeGreaterThan(0);
        expect(d.ketLuan, d.id).toBeTruthy();
      }
    }
  });

  it('cách Phong Vân tế hội (风云际会 — thơ "二限逢禄马"): tam phương tứ chính của cung hạn có Lộc Tồn hoặc Hóa Lộc VÀ có Thiên Mã; lá 1990-12-05 10:30 (Lộc Tồn + Thiên Mã cùng ở Phúc Đức) khớp ở 4 đại hạn Phúc Đức, Thiên Di, Tài Bạch, Phu Thê', () => {
    let tong = 0;
    for (const m of BO_MAU) {
      const lsv = buildLaSoTuVi(m.input);
      const kq = buildLuanDot7(lsv, m.cacNam, {});
      const c12 = c12Dot8(lsv);
      expect(kq.cachHan.map((h) => h.chiSo)).toEqual(lsv.daiHan.map((h) => h.chiSo));
      const khop: string[] = [];
      lsv.daiHan.forEach((dh, i) => {
        const tftc = tftcDot8(c12, c12.find((c) => c.tenCung === dh.tenCung)!);
        const dung = tftc.some((c) => coSaoDot8(c, 'Lộc Tồn') || coHoaDot8(c, 'Lộc')) && tftc.some((c) => coSaoDot8(c, 'Thiên Mã'));
        expect(kq.cachHan[i].doan.map((d) => d.id)).toEqual(['kc_tap_01', 'kc_tap_02', 'kc_tap_03', 'kc_tap_04', 'kc_tap_05', 'kc_tap_06', 'kc_tap_07', 'kc_tap_08']);
        expect(kq.cachHan[i].doan[0].trangThai === 'khớp', `${m.ten} ${dh.tenCung}`).toBe(dung);
        if (dung) khop.push(dh.tenCung);
      });
      if (m.ten === mau.ten) expect(khop).toEqual(['Phúc Đức', 'Thiên Di', 'Tài Bạch', 'Phu Thê']);
      tong += khop.length;
    }
    expect(tong).toBeGreaterThan(0);
  });

  it('cách Y cẩm hoàn hương (衣锦还乡 — "四十后行墓运"): đại hạn kết thúc sau 40 tuổi VÀ vòng Trường Sinh của cung hạn là Mộ; 5 cách còn lại luôn "không dò" kèm lý do (sách không cho tiêu chuẩn kiểm được)', () => {
    let tong = 0;
    for (const m of BO_MAU) {
      const lsv = buildLaSoTuVi(m.input);
      const kq = buildLuanDot7(lsv, m.cacNam, {});
      lsv.daiHan.forEach((dh, i) => {
        const ds = kq.cachHan[i].doan;
        const cung = c12Dot8(lsv).find((c) => c.tenCung === dh.tenCung)!;
        const dung = dh.tuoiKetThuc > 40 && cung.vong.truongSinh === 'Mộ';
        expect(ds[3].id).toBe('kc_tap_04');
        expect(ds[3].trangThai === 'khớp', `${m.ten} ${dh.tenCung}`).toBe(dung);
        expect(['khớp', 'không khớp']).toContain(ds[3].trangThai);
        if (dung) tong += 1;
        // đợt 9: kc_tap_03 禄衰马困 (ds[2]) nay dò được (Thất Sát + Lộc / Thiên Mã ở tam phương tứ chính của hạn nằm ở cung 空亡)
        expect(['khớp', 'không khớp']).toContain(ds[2].trangThai);
        for (const d of [ds[1], ds[4], ds[5], ds[6], ds[7]]) {
          expect(d.trangThai, d.id).toBe('không dò');
          expect(d.dieuKien?.[0] ?? '', d.id).toMatch(/^không dò: .{20,}/);
        }
      });
    }
    expect(tong).toBeGreaterThan(0);
  });

  it('luật hạn "劫空临限楚王丧国绿珠亡" (địa sát đến hạn): đánh giá tại MỖI đại hạn, khớp đúng ở cung có Địa Kiếp hoặc Địa Không — lá 1990-12-05 10:30 (giờ Tỵ: Địa Không ở Ngọ = Mệnh, Địa Kiếp ở Thìn = Phu Thê)', () => {
    const ID = 'ty_劫空_02';
    expect(D8.doan[ID]?.phanTich?.luat?.nguCanh).toBe('han');
    const lsv = buildLaSoTuVi(mau.input);
    const kq = buildLuanDot7(lsv, mau.cacNam, {});
    const duDoan = lsv.cung12.filter((c) => coSaoDot8(c as unknown as CungDot8, 'Địa Kiếp') || coSaoDot8(c as unknown as CungDot8, 'Địa Không')).map((c) => c.tenCung);
    expect(duDoan).toEqual(['Mệnh', 'Phu Thê']);
    expect(lsv.cung12.filter((c) => coId(kq.hanLuat[c.tenCung], ID)).map((c) => c.tenCung)).toEqual(duDoan);
    for (const ds of Object.values(kq.hanLuat)) for (const d of ds) expect(D8.doan[d.id]?.phanTich?.luat?.nguCanh, d.id).toBe('han');
  });

  it('luật lưu "擎羊重逢流羊西施倾殒身" (Kình Dương sẵn ở cung + Lưu Kình của năm lưu đến đúng cung ấy): lá 1990-11-05 00:30 (Canh Ngọ → Kình ở Dậu) khớp năm 2030 (Canh Tuất → Lưu Kình ở Dậu) tại Huynh Đệ', () => {
    const ID = 'ty_擎羊庙辰戌丑未陷子午卯酉_12';
    expect(D8.doan[ID]?.phanTich?.luat?.nguCanh).toBe('luu');
    for (const m of BO_MAU) {
      const lsv = buildLaSoTuVi(m.input);
      const luu = nguCanhDot8(m, lsv);
      const kq = buildLuanDot7(lsv, m.cacNam, luu);
      for (const n of m.cacNam) {
        const duDoan = lsv.cung12
          .filter((c) => coSaoDot8(c as unknown as CungDot8, 'Kình Dương') && luu[String(n)].luuDieu.some((d) => d.ten === 'Lưu Kình' && d.chi === c.chi))
          .map((c) => c.tenCung)
          .sort();
        const thucTe = Object.entries(kq.luuLuat[String(n)] ?? {})
          .filter(([, ds]) => coId(ds, ID))
          .map(([c]) => c)
          .sort();
        expect(thucTe, `${m.ten} ${n}`).toEqual(duDoan);
      }
      if (m.ten === 'nam-1990-11-ty') {
        expect(Object.keys(kq.luuLuat['2030'] ?? {}).filter((c) => coId(kq.luuLuat['2030']![c], ID))).toEqual(['Huynh Đệ']);
      }
    }
  });

  // 夹: nhóm A ở MỘT cung kề VÀ nhóm B ở cung kề bên kia (thử cả hai chiều); "Hóa X" = sao mang hóa X;
  // nhóm đối xứng (魁钺 | 魁钺, 科权禄 | 科权禄) = hai sao KHÁC NHAU của cùng nhóm ở hai bên
  const GIAP_HUNG = [[['Địa Kiếp'], ['Địa Không']], [['Hỏa Tinh'], ['Linh Tinh']], [['Kình Dương'], ['Đà La']]] as string[][][];
  const GIAP_CAT = [
    [['Tử Vi'], ['Thiên Phủ']], [['Tả Phụ'], ['Hữu Bật']], [['Văn Xương'], ['Văn Khúc']],
    [['Thiên Khôi', 'Thiên Việt'], ['Thiên Khôi', 'Thiên Việt']], [['Hóa Khoa', 'Hóa Quyền', 'Hóa Lộc'], ['Hóa Khoa', 'Hóa Quyền', 'Hóa Lộc']], [['Thái Dương'], ['Thái Âm']],
  ] as string[][][];
  const giapDot8 = (c12: CungDot8[], c: CungDot8, [a, b]: string[][]): boolean => {
    const [x, y] = keDot8(c12, c);
    const co = (p: CungDot8, g: string[]) => g.some((s) => (s.startsWith('Hóa ') ? coHoaDot8(p, s.slice(4)) : coSaoDot8(p, s)));
    return (co(x, a) && co(y, b)) || (co(y, a) && co(x, b));
  };

  it('luật ghi cung "Thân" được đánh giá ở cung THÂN (giữ tên cung gốc, nhận qua cờ cuThan): "身宫…" (三夹凶兮六夹吉) — lá 1990-12-05 10:30 (giờ Tỵ → Thân ở Phu Thê); vế nào khớp thì kết luận vế ấy', () => {
    const ID = 'ty_身宫_01';
    expect(D8.doan[ID]?.phanTich?.luat?.cung).toEqual(['Thân']);
    for (const m of BO_MAU) {
      const lsv = buildLaSoTuVi(m.input);
      const kq = buildLuanDot7(lsv, m.cacNam, {});
      const c12 = c12Dot8(lsv);
      const ve1 = (c: CungDot8) => GIAP_HUNG.some((g) => giapDot8(c12, c, g)) || keDot8(c12, c).some((p) => coHoaDot8(p, 'Kỵ'));
      const ve2 = (c: CungDot8) => GIAP_CAT.some((g) => giapDot8(c12, c, g));
      const duDoan = c12.filter((c) => c.cuThan && (ve1(c) || ve2(c))).map((c) => c.tenCung);
      expect(Object.entries(kq.toHopLuat).filter(([, ds]) => coId(ds, ID)).map(([c]) => c), m.ten).toEqual(duDoan);
      for (const [tenCung, ds] of Object.entries(kq.toHopLuat)) {
        for (const d of ds) {
          if (d.id !== ID) continue;
          const c = c12.find((x) => x.tenCung === tenCung)!;
          expect(d.ketLuan, `${m.ten} ${tenCung}`).toBe([ve1(c) ? '三|凶' : '', ve2(c) ? '六' : ''].filter(Boolean).join('|'));
        }
      }
      // luật chỉ ghi "Thân" thì không bao giờ khớp ở cung khác (kể cả Mệnh)
      for (const [tenCung, ds] of Object.entries(kq.toHopLuat)) if (!c12.find((c) => c.tenCung === tenCung)!.cuThan) expect(coId(ds, ID), `${m.ten} ${tenCung}`).toBe(false);
    }
    const lsv = buildLaSoTuVi(mau.input);
    const kq = buildLuanDot7(lsv, mau.cacNam, {});
    expect(c12Dot8(lsv).find((c) => c.cuThan)!.tenCung).toBe('Phu Thê');
    expect(Object.keys(kq.toHopLuat).filter((c) => coId(kq.toHopLuat[c], ID))).toEqual(['Phu Thê']);
  });

  it('"魁钺夹命为奇格" (chú sách: Mệnh ở Thìn, Khôi ở Mão, Việt ở Tỵ): lá Quý Dậu 10/3 âm giờ Tý — Khôi ở Huynh Đệ (Mão), Việt ở Phụ Mẫu (Tỵ) giáp Mệnh → khớp tại Mệnh; lá 1990-12-05 10:30 (Canh: Khôi Mùi, Việt Dậu) không thể khớp', () => {
    const ID = 'ty_魁钺_01';
    const M = BO_MAU.find((m) => m.ten === 'nu-1993-menh-thin')!;
    const lsv = buildLaSoTuVi(M.input);
    const c12 = c12Dot8(lsv);
    const menh = c12.find((c) => c.tenCung === 'Mệnh')!;
    const [a, b] = keDot8(c12, menh);
    expect([menh.chi, a.tenCung, coSaoDot8(a, 'Thiên Khôi'), b.tenCung, coSaoDot8(b, 'Thiên Việt')]).toEqual(['Thìn', 'Huynh Đệ', true, 'Phụ Mẫu', true]);
    expect(c12.filter((c) => c.cuThan).map((c) => c.tenCung)).toEqual(['Mệnh']); // giờ Tý → Thân trùng Mệnh
    const kq = buildLuanDot7(lsv, M.cacNam, nguCanhDot8(M, lsv));
    expect(kq.toHopLuat['Mệnh'].filter((d) => d.id === ID).map((d) => d.ketLuan)).toEqual(['为奇格']);
    expect(D8.doan[ID]?.phanTich?.luat?.cung).toEqual(['Mệnh']);
    const lsv2 = buildLaSoTuVi(mau.input);
    const kq2 = buildLuanDot7(lsv2, mau.cacNam, nguCanhDot8(mau, lsv2));
    for (const ds of Object.values(kq2.toHopLuat)) expect(ds.map((d) => d.id)).not.toContain(ID);
  });
});

describe('Đợt 8 — tích hợp buildLuanGiaiTuVi: luật hạn + cách của hạn ở đại hạn, luật lưu ở lưu niên, luật cung ở cung', () => {
  const lsv = buildLaSoTuVi(mau.input);
  const goc = buildLuanDot7(lsv, [2027, 2028], nguCanhNam(lsv, [2027, 2028]));
  const lg = buildLuanGiaiTuVi(lsv, [2028, 2027]);
  const CACH_HAN = ['kc_tap_01', 'kc_tap_02', 'kc_tap_03', 'kc_tap_04', 'kc_tap_05', 'kc_tap_06', 'kc_tap_07', 'kc_tap_08'];

  it('đại hạn: doanDot7 = đúng các câu luật hạn khớp tại cung của đại hạn ấy; cachDot7 = đủ 8 cách定杂局 theo thứ tự, Phong Vân tế hội khớp ở 4 hạn Phúc Đức / Thiên Di / Tài Bạch / Phu Thê', () => {
    expect(lg.daiHan.map((h) => [h.chiSo, h.tenCung])).toEqual(lsv.daiHan.map((h) => [h.chiSo, h.tenCung]));
    for (const h of lg.daiHan) {
      expect((h.doanDot7 ?? []).map((d) => d.id)).toEqual((goc.hanLuat[h.tenCung] ?? []).map((d) => d.id));
      for (const d of h.doanDot7 ?? []) {
        expect(D8.doan[d.id]?.phanTich?.luat?.nguCanh, d.id).toBe('han');
        expect(d.trangThai, d.id).toBe('khớp');
        expect(d.ketLuan, d.id).toBeTruthy();
      }
      expect((h.cachDot7 ?? []).map((d) => d.id)).toEqual(CACH_HAN);
      expect((h.cachDot7 ?? []).filter((d) => d.id === 'kc_tap_01' && d.trangThai === 'khớp').length, h.tenCung).toBe(
        ['Phúc Đức', 'Thiên Di', 'Tài Bạch', 'Phu Thê'].includes(h.tenCung) ? 1 : 0
      );
      for (const d of h.cachDot7 ?? []) expect(d.chuDe, d.id).toMatch(new RegExp(`^Đại hạn ${h.tuoiBatDau}–${h.tuoiKetThuc} tuổi \\(${h.tenCung}, ${h.chiCung}\\) — cách `));
    }
  });

  it('cung: câu khớp của bảng luật (có ketLuan) đứng sau đoạn đợt 7 đúng theo toHopLuat; lưu niên: câu khớp của luật lưu đúng theo luuLuat của năm; đoạn không khớp không xuất hiện ở đâu', () => {
    for (const c of lg.cacCung) {
      const ds = (c.doanDot7 ?? []).filter((d) => d.ketLuan !== undefined);
      expect(ds.map((d) => d.id), c.tenCung).toEqual((goc.toHopLuat[c.tenCung] ?? []).map((d) => d.id));
      expect((c.doanDot7 ?? []).slice((c.doanDot7 ?? []).length - ds.length)).toEqual(ds); // câu luật luôn đứng CUỐI danh sách
    }
    expect(lg.luuNien.map((n) => n.nam)).toEqual([2027, 2028]);
    for (const n of lg.luuNien) {
      const ds = (n.doanDot7 ?? []).filter((d) => d.ketLuan !== undefined);
      expect(ds.map((d) => d.id), String(n.nam)).toEqual(Object.values(goc.luuLuat[String(n.nam)] ?? {}).flat().map((d) => d.id));
      expect((n.doanDot7 ?? []).length).toBeGreaterThanOrEqual(3);
    }
  });

  it('dot7.demLuat = số đếm của bản gốc; đoạn luật khớp mang đủ kết luận / biến thể / ghi chú của bảng luật; hàm thuần', () => {
    expect(lg.dot7?.demLuat).toEqual(goc.demLuat);
    expect(lg.dot7?.demLuat.hanKhop).toBe(lg.daiHan.reduce((s, h) => s + (h.doanDot7 ?? []).length, 0));
    const tatCa = [...lg.cacCung.flatMap((c) => c.doanDot7 ?? []), ...lg.luuNien.flatMap((n) => n.doanDot7 ?? [])].filter((d) => d.ketLuan !== undefined);
    for (const d of tatCa) {
      const L = D8.doan[d.id]?.phanTich?.luat;
      expect(L?.nd, d.id).toBeUndefined();
      expect(d.bienThe?.length ?? 0, d.id).toBe(L?.bt?.length ?? 0);
      if (L?.ghiChu) expect(d.ghiChu).toBe(L.ghiChu);
    }
    expect(JSON.stringify(buildLuanGiaiTuVi(lsv, [2028, 2027]))).toBe(JSON.stringify(lg));
  });
});
