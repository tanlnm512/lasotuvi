import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { buildLaSoTuVi } from '../src/engine';
import { buildLuanGiaiTuVi } from '../src/engine/luan-giai-tu-vi';
import type { ChartInput } from '../src/engine/types';

// ═══════════ KIỂM ĐỘC LẬP ĐỢT 9 — phần còn lại của sách thứ hai (nhóm sach2 trong data đợt 8B) ═══════════
// Bối cảnh: đợt 9 cắt máy TOÀN BỘ phần chưa dùng của 《紫微斗數》續道藏本 (dòng 11–74 và 335–3111: 論次序, 推論生歲掌法,
// 精粹限歌斷, 限數斷歌, ○運限定論, 太乙金井局, 骨肉三局賦) thành 1334 đoạn, dịch theo 10 lô (GLM-5.3-Flash,
// phiên chính đã đọc đối chiếu TỪNG câu với nguyên văn), gộp vào data/tu-vi/luan-giai-dot8-dao.json làm nhóm
// sach2 — engine chỉ HIỂN THỊ tham khảo, không tính. Trích phải là nối các dòng khai báo của đúng bản thảo.
//
// Test do phiên chính viết — không lấy từ tác giả bản TS.

const GOC = fileURLToPath(new URL('../../../', import.meta.url));
const RAW = readFileSync(`${GOC}docs/tham-khao/raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt`, 'utf8').split('\n');
type DongDot9 = { nhom: string; tenMuc?: string; tenMucViet?: string; chiGio?: unknown; dong: number; 'dòng'?: number[]; trich: string; dich: string; ghiChu?: string; raw: string; sha256: string };
const DL = JSON.parse(readFileSync(fileURLToPath(new URL('../data/tu-vi/luan-giai-dot8-dao.json', import.meta.url)), 'utf8')) as {
  source: string;
  note: string;
  mauChuDe: Record<string, string>;
  doan: Record<string, DongDot9>;
};
// file nghiên cứu: nơi ghi chú của lô dịch vào trước khi generator chép sang data
const NC = JSON.parse(readFileSync(`${GOC}docs/tham-khao/tu-vi-dot9-sach2-con-lai.json`, 'utf8')) as {
  doan: Array<{ id: string; trich: string; dich: string; ghiChu?: string }>;
};
const NCU = Object.entries(DL.doan).filter(([id]) => id.startsWith('dz9_'));
const CO_GHI = NCU.filter(([, d]) => d.ghiChu) as Array<[string, DongDot9 & { ghiChu: string }]>;

describe('đợt 9 — data phần còn lại của sách thứ hai (1334 đoạn dz9_*)', () => {
  it('đủ 1334 đoạn mới (43 đoạn cũ của đợt 8 giữ nguyên), mẫu sach2 có trong mauChuDe', () => {
    expect(NCU).toHaveLength(1334);
    expect(Object.keys(DL.doan)).toHaveLength(43 + 1334);
    expect(DL.mauChuDe.sach2).toContain('{muc}');
  });

  it('thứ tự: 43 đoạn cũ đứng đầu (đúng thứ tự sách của đợt 8B: khung giờ, tên giờ, rồi 12 giờ Tý…Hợi), dz9_ theo thứ tự file nghiên cứu', () => {
    const ks = Object.keys(DL.doan);
    expect(ks.slice(0, 43).every((k) => !k.startsWith('dz9_'))).toBe(true);
    expect(ks.slice(0, 6)).toEqual(['dz_k_01', 'dz_k_02', 'dz_k_03', 'dz_t_01', 'dz_t_02', 'dz_t_03']);
    expect(ks[42]).toBe('dz_m_亥_4');
    expect(ks.slice(43)).toEqual(NC.doan.map((x) => x.id));
  });

  it('source / note của data chỉ nối phần đợt 9 MỘT lần (generator chạy lại không nhân đôi)', () => {
    expect(DL.source.split(' · ĐỢT 9 (').length - 1).toBe(1);
    expect(DL.note.split(' Đợt 9:').length - 1).toBe(1);
    expect(DL.note).toMatch(/Đợt 9: 1334 đoạn tham khảo/);
  });

  it('trich của mỗi đoạn là NỐI ĐÚNG các dòng khai báo của bản thảo (so 60 đoạn chẵn lẻ + 10 đoạn đầu/cuối)', () => {
    const nen = (s: string) => s.replace(/[\s\u3000\u00a0]+/g, '');
    const cacId = NCU.map(([id]) => id);
    const mau = [...cacId.slice(0, 10), ...cacId.slice(600, 640), ...cacId.slice(-10)];
    for (const id of mau) {
      const d = DL.doan[id];
      expect(d['dòng']?.length, id).toBeGreaterThan(0);
      const gh = nen(d['dòng']!.map((k) => RAW[k - 1] ?? '').join(''));
      expect(nen(d.trich), `${id} (dòng ${d['dòng']!.join(',')})`).toBe(gh);
    }
  });

  it('mỗi đoạn mới có dich KHÔNG chữ Hán ngoài ngoặc vuông + tenMucViet không chữ Hán; đủ 7 mục theo đúng thứ tự sách', () => {
    const THU_TU_MUC = ['論次序', '推論生歲掌法', '精粹限歌斷', '限數斷歌', '○運限定論', '太乙金井局陰陽玄妙論', '骨肉三局賦'];
    const DAU_MUC = { '論次序': 24, '推論生歲掌法': 6, '精粹限歌斷': 8, '限數斷歌': 532, '○運限定論': 6, '太乙金井局陰陽玄妙論': 7, '骨肉三局賦': 751 };
    const theoMuc = new Map<string, number>();
    for (const [id, d] of NCU) {
      expect(typeof d.dich === 'string' && d.dich.trim().length > 0, id).toBe(true);
      expect(d.dich.replace(/\[[^\]]*\]/g, ''), id).not.toMatch(/[\u3400-\u9fff]/);
      // quy tắc tên: chi 子 viết Tý (không Tí); động từ sinh không viết sanh — đợt 9 đã lỡ sót 3 chỗ sau vòng sửa chính tả.
      // Biên từ phải theo chữ Unicode: `\b` của JS chỉ tính ASCII nên `\bTí\b` khớp nhầm "Tính".
      expect(d.dich, `${id} lỗi chính tả Tí/sanh`).not.toMatch(/(?<![\p{L}])(Tí|sanh)(?![\p{L}])/u);
      expect(d.tenMucViet, id).toBeDefined();
      expect(d.tenMucViet!, id).not.toMatch(/[\u3400-\u9fff]/);
      expect(d.trich.startsWith('{{'), `${id} không phải bản mẫu wiki`).toBe(false);
      theoMuc.set(d.tenMuc ?? '', (theoMuc.get(d.tenMuc ?? '') ?? 0) + 1);
    }
    expect([...theoMuc.keys()]).toEqual(THU_TU_MUC);
    for (const [m, n] of Object.entries(DAU_MUC)) expect(theoMuc.get(m), m).toBe(n);
  });

  it('sha256 bản thảo trong data khớp file raw thật (bản thảo không đổi)', () => {
    const { createHash } = require('node:crypto') as typeof import('node:crypto');
    const sha = createHash('sha256').update(readFileSync(`${GOC}docs/tham-khao/raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt`)).digest('hex');
    for (const [, d] of NCU) expect(d.sha256).toBe(sha);
  });
});

// Đợt 9 từng làm rơi 239/258 ghi chú của lô dịch (khối ghi bị thụt lề ra ngoài vòng lặp của script gộp) rồi đặt nhầm tên khóa
// (`dichGhiChu`) — trong khi bản TS chỉ gắn khóa `ghiChu` như đợt 8B. Data và file nghiên cứu cùng thiếu nên audit im lặng.
describe('đợt 9 — ghi chú của lô dịch (ghiChu: nguyên văn khó đọc / cách hiểu tạm) đi đủ vào data', () => {
  it('đủ 258 ghi chú (10 lô, phiên chính đọc hết) — cùng đoạn và cùng nội dung với file nghiên cứu', () => {
    expect(CO_GHI).toHaveLength(258);
    const ncGhi = NC.doan.filter((x) => x.ghiChu);
    expect(ncGhi).toHaveLength(CO_GHI.length);
    expect(ncGhi.map((x) => x.id)).toEqual(CO_GHI.map(([id]) => id));
    for (const [id, d] of CO_GHI) {
      expect(ncGhi.find((x) => x.id === id)?.ghiChu, id).toBe(d.ghiChu);
      expect(d.ghiChu.trim().length, id).toBeGreaterThan(0);
    }
  });

  it('mỗi ghi chú trích chữ Hán của CHÍNH đoạn đó (không kể dấu câu, khoảng trắng) — không bịa nguyên văn', () => {
    const han = (s: string) => (s.match(/[\u3400-\u9fff]+/g) ?? []).join('');
    for (const [id, d] of CO_GHI) {
      const cum = d.ghiChu.match(/[\u3400-\u9fff]{2,}/g) ?? [];
      if (cum.length === 0) continue; // ghi chú chỉ nêu chữ đơn (vd. khắc 日 nghi là 曰) hoặc không trích chữ Hán
      expect(cum.some((c) => han(d.trich).includes(c)), `${id}: ${d.ghiChu}`).toBe(true);
    }
  });

  it('không còn khóa ghi chú đặt nhầm tên (dichGhiChu) trong data', () => {
    for (const [id, d] of Object.entries(DL.doan)) expect(Object.keys(d), id).not.toContain('dichGhiChu');
  });
});

describe('đợt 9 — bản TS: nhóm sach2 trong kết quả dot8Dao (so với mẫu mauChuDe)', () => {
  const input: ChartInput = { calendar: 'am', date: { year: 1990, month: 9, day: 19, leap: false }, hour: 23, minute: 0, gender: 'nam', tz: 7 };
  const lsv = buildLaSoTuVi(input);
  const kq = buildLuanGiaiTuVi(lsv, []);
  const sach2 = (kq as unknown as { dot8Dao: { sach2: Array<{ id: string; chuDe: string; vanBan: string; trich: string; ghiChu?: string }> } }).dot8Dao.sach2;

  it('sach2 đủ 1334 đoạn, đúng thứ tự data, đoạn cũ (dz_k…) không lẫn vào', () => {
    expect(sach2).toHaveLength(1334);
    expect(sach2[0]!.id).toBe('dz9_a_001');
    expect(sach2[sach2.length - 1]!.id).toBe('dz9_g_1334');
    expect(sach2.every((x) => x.id.startsWith('dz9_'))).toBe(true);
  });

  it('chuDe theo mẫu mauChuDe.sach2 điền tenMucViet; vanBan/trich trùng data (lấy mẫu 20 đoạn đều đặn)', () => {
    for (let i = 0; i < 1334; i += 66) {
      const x = sach2[i]!;
      const d = DL.doan[x.id]!;
      expect(x.chuDe, x.id).toBe(`${d.tenMucViet} — phần còn lại của sách (tham khảo)`);
      expect(x.trich, x.id).toBe(d.trich);
      expect(x.vanBan, x.id).toBe(d.dich);
    }
  });

  it('ghi chú đi tới người dùng: đúng 258 đoạn sach2 có ghiChu, nội dung = data; đoạn không có thì không có key', () => {
    const coGhi = sach2.filter((x) => x.ghiChu !== undefined);
    expect(coGhi).toHaveLength(258);
    expect(coGhi.map((x) => x.id)).toEqual(CO_GHI.map(([id]) => id));
    for (const x of sach2) expect(x.ghiChu, x.id).toBe(DL.doan[x.id]!.ghiChu);
    // hai ghi chú thuộc lô 04 và lô 10 — từng bị mất khi gộp
    expect(sach2.find((x) => x.id === 'dz9_d_302')!.ghiChu).toContain('天壽');
    expect(sach2.find((x) => x.id === 'dz9_g_1226')!.ghiChu).toContain('羅睺');
  });

  it('determinism: chạy lại hai lần cho cùng kết quả (chuỗi JSON bằng nhau)', () => {
    const kq2 = buildLuanGiaiTuVi(buildLaSoTuVi(input), []);
    const a = (kq as unknown as { dot8Dao: { sach2: unknown } }).dot8Dao.sach2;
    const b = (kq2 as unknown as { dot8Dao: { sach2: unknown } }).dot8Dao.sach2;
    expect(JSON.stringify(a)).toBe(JSON.stringify(b));
  });
});
