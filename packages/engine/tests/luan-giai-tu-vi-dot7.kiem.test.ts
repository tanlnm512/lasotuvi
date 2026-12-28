import { describe, it, expect } from 'vitest';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';
import type { ChartInput } from '../src/engine/types';
import { buildLaSoTuVi } from '../src/engine';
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
      const ts = buildLuanDot7(lsv, m.cacNam);
      const sn = snapshot(m.ten);
      const lech = viTriLech(ts, sn.ketQua);
      expect(lech, `lệch đầu tiên tại ${lech?.split('\n')[0] ?? ''}`).toBeNull();
    });

    it(`${m.ten}: thứ tự key của saoOChi / toHop / nam đúng như oracle`, () => {
      const lsv = buildLaSoTuVi(m.input);
      const ts = buildLuanDot7(lsv, m.cacNam);
      const kq = snapshot(m.ten).ketQua as Record<string, Record<string, unknown>>;
      for (const k of ['saoOChi', 'toHop', 'nam'] as const) {
        expect(Object.keys(ts[k]), k).toEqual(Object.keys(kq[k]));
      }
    });
  }

  it('thuần: gọi hai lần ra như nhau; không có năm → nam rỗng', () => {
    const lsv = buildLaSoTuVi(BO_MAU[0].input);
    expect(JSON.stringify(buildLuanDot7(lsv, [2027, 2028]))).toBe(JSON.stringify(buildLuanDot7(lsv, [2027, 2028])));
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

  it('cách cục: 63 đoạn = 31 cách dò + 7 bài thơ + 25 cách không dò; lá mẫu không khớp cách nào; nữ 1985 khớp Tả Hữu triều viên + Tham Lang ngộ Hỏa', () => {
    const kq = buildLuanDot7(buildLaSoTuVi(mau.input), []);
    expect(kq.cachCuc.length).toBe(63);
    const dem = { 'khớp': 0, 'không khớp': 0, 'không dò': 0 };
    for (const d of kq.cachCuc) if (d.trangThai) dem[d.trangThai]++;
    expect(dem).toEqual({ 'khớp': 0, 'không khớp': 38, 'không dò': 25 });
    const kn = buildLuanDot7(buildLaSoTuVi(mauNu.input), []);
    expect(kn.cachCuc.filter((d) => d.trangThai === 'khớp').map((d) => d.id).sort()).toEqual(['cg_03', 'cg_03_t', 'cg_07', 'cg_07_t']);
    // mỗi cách không dò đều ghi lý do
    for (const d of kq.cachCuc.filter((x) => x.trangThai === 'không dò')) expect(d.dieuKien?.[0]).toMatch(/^không dò: .+/);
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

  it('cung: doanDot7 = saoOChi rồi toHop của cung đó, đúng thứ tự lsv.cung12; năm: doanDot7 = 3 khối của chi năm (các năm tăng dần)', () => {
    expect(lg.cacCung.map((c) => c.tenCung)).toEqual(buildLaSoTuVi(mau.input).cung12.map((c) => c.tenCung));
    for (const c of lg.cacCung) {
      expect((c.doanDot7 ?? []).map((d) => d.id)).toEqual([...(goc.saoOChi[c.tenCung] ?? []), ...(goc.toHop[c.tenCung] ?? [])].map((d) => d.id));
    }
    expect(lg.luuNien.map((n) => n.nam)).toEqual([2027, 2028]);
    for (const n of lg.luuNien) {
      expect((n.doanDot7 ?? []).map((d) => d.id)).toEqual((goc.nam[String(n.nam)] ?? []).map((d) => d.id));
      expect((n.doanDot7 ?? []).map((d) => d.trangThai)).toEqual((goc.nam[String(n.nam)] ?? []).map((d) => d.trangThai));
    }
  });

  it('phần gắn cả lá số: menhChi, cachCuc 63, thamKhao, thamKhaoSao + quy ước đợt 7', () => {
    expect(lg.dot7?.menhChi.map((d) => d.id)).toEqual(goc.menhChi.map((d) => d.id));
    expect(lg.dot7?.cachCuc.length).toBe(63);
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
