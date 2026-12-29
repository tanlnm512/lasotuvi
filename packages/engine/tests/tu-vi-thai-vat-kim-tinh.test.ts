/**
 * 太乙金井局陰陽玄妙論 — đợt 12 (29/12/2026): 12 đồ bảng hình 18 飛星 theo 12 chi GIỜ sinh của 《紫微斗數》續道藏本,
 * cắt máy từ bản wikisource (mục dòng 1483–1623, bảng đã bị làm phẳng thành dòng chữ) và đối chiếu từng bảng
 * với bản 涵芬樓 Kanripo KR5h0055 (dòng 1168–1274). Data do scripts/tu-vi-dot12-kim-tinh.py sinh (có assert
 * chuHan ⊆ nối đúng dòng raw, đối chiếu hai bản trừ chỗ lệch đã biết: 未 綠/祿 · 子 猩/□).
 * Module src/tu-vi/thai-vat-kim-tinh.ts CHỈ HIỂN THỊ THAM KHẢO — không nối API/web, không tính.
 *
 * Test kiểm: đủ 12 đồ · trích đúng dòng cả HAI bản thảo · determinism · nguồn có URL + sha256.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';
import { CHI } from '../src/engine/rules';
import { THAI_VAT_KIM_TINH, kimTinhTheoChi, GHI_CHU_KIM_TINH } from '../src/tu-vi/thai-vat-kim-tinh';
import ktDisk from '../data/tu-vi/thai-vat-kim-tinh.json';

const GOC = join(fileURLToPath(new URL('../../../', import.meta.url))); // gốc repo (packages/engine/tests → ../../..)
const DT = readFileSync(join(GOC, 'docs/tham-khao/raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt'), 'utf8').split('\n');
const KR = readFileSync(join(GOC, 'docs/tham-khao/raw/nguon-dot9/raw.githubusercontent.com/KR5h0055_000.txt'), 'utf8').split('\n');
const dong = (ds: string[], so: number) => ds[so - 1].trim();
const gon = (s: string) => s.replace(/\s/g, '');
const D = ktDisk as unknown as {
  source: string;
  methodFlag: string;
  nguon: Record<string, { raw: string; url: string; sha256: string; 'dòng': number[] }>;
  quyUoc: string[];
  do: Array<{ id: string; chi: string; dong: number[]; chuHan: string; ghiChu: string }>;
  bangNguyenVan: string;
};

describe('đợt 12 — 12 đồ 太乙金井局 (bảng hình tham khảo): cấu trúc + đối chiếu hai bản thảo', () => {
  it('đủ 12 đồ — id kt_<chi Hán> duy nhất, đủ 12 chi giờ theo thứ tự sách 卯辰巳午未申酉戌亥子丑寅', () => {
    expect(THAI_VAT_KIM_TINH).toHaveLength(12);
    expect(THAI_VAT_KIM_TINH.map((d) => d.id)).toEqual(['kt_卯', 'kt_辰', 'kt_巳', 'kt_午', 'kt_未', 'kt_申', 'kt_酉', 'kt_戌', 'kt_亥', 'kt_子', 'kt_丑', 'kt_寅']);
    expect(new Set(THAI_VAT_KIM_TINH.map((d) => d.chi))).toEqual(new Set(CHI));
    for (const d of THAI_VAT_KIM_TINH) {
      expect(d.ghiChu, d.id).toBe(GHI_CHU_KIM_TINH); // bảng hình — tham khảo, không tính
      expect(d.chuHan, d.id).toContain(d.id.slice(3)); // nguyên văn phải chứa chữ chi của đồ
      expect(d.dong.length, d.id).toBeGreaterThanOrEqual(2);
      expect(d.dong.every((so, i) => Number.isInteger(so) && so >= 1 && (i === 0 || so > d.dong[i - 1])), d.id).toBe(true);
    }
  });

  it('trích đúng dòng raw (wikisource): chuHan nằm gọn trong nối các dòng đã dẫn, mỗi dòng dẫn không rỗng', () => {
    for (const d of THAI_VAT_KIM_TINH) {
      const noi = d.dong.map((so) => gon(dong(DT, so))).join('');
      expect(noi.length, d.id).toBeGreaterThan(0);
      expect(noi, `${d.id}: chuHan không nằm trong nối các dòng ${d.dong}`).toContain(gon(d.chuHan));
      // nhãn đồ phải có mặt: 卯 nằm cuối dòng văn 1501, các đồ còn lại nhãn là cả dòng đầu của chuHan
      if (d.id !== 'kt_卯') expect(dong(DT, d.dong[0]), d.id).toBe(d.chuHan.split('\n')[0]);
      else expect(dong(DT, 1501).endsWith('卯傳屬陽'), 'kt_卯').toBe(true);
    }
    // đồ 卯 bị dồn 1 dòng kèm chú ngũ hành; 11 đồ còn lại xếp 7+7+4 ô = 18 飛星
    const mao = THAI_VAT_KIM_TINH.find((d) => d.id === 'kt_卯')!;
    expect(gon(mao.chuHan.split('\n')[1])).toHaveLength(36);
    for (const d of THAI_VAT_KIM_TINH) {
      if (d.id === 'kt_卯') continue;
      const so = d.chuHan.split('\n').slice(1).map((hang) => hang.split('　').filter((c) => c).length);
      expect(so, d.id).toEqual([7, 7, 4]);
    }
  });

  it('đối chiếu hai bản thảo: 94 dòng nguyên văn đều trúng đúng dòng DT hoặc KR đã ghi', () => {
    const cacDong = D.bangNguyenVan.split('\n');
    expect(cacDong.length).toBeGreaterThanOrEqual(90);
    for (const dong_bv of cacDong) {
      const m = /^(DT|KR) (\d+): (.*)$/.exec(dong_bv);
      expect(m, `dòng không đọc được: ${dong_bv.slice(0, 60)}`).not.toBeNull();
      const ban = m![1] === 'DT' ? DT : KR;
      expect(dong(ban, Number(m![2])), `${m![1]} ${m![2]}`).toBe(m![3]);
    }
    // hai bản cùng 12 bảng — kể từ dòng 金井 của mỗi bản (DT 1483 / KR 1168) đều có trong danh sách dòng đã dẫn
    expect(D.nguon.daoTang['dòng']).toContain(1483);
    expect(D.nguon.kanripo['dòng']).toContain(1168);
    // lệch chữ hai bản đã biết được ghi trong quyUoc (giữ nguyên từng bản, không hiệu đính)
    const quy = D.quyUoc.join('\n');
    expect(quy).toContain('綠');
    expect(quy).toContain('猩');
    expect(quy).toContain('CHƯA cắt');
  });

  it('determinism: cùng chi trả cùng đối tượng, data module khớp data đĩa, gọi nhiều lần không làm lệch data', () => {
    const banGoc = JSON.parse(JSON.stringify(THAI_VAT_KIM_TINH));
    for (const chi of CHI) expect(kimTinhTheoChi(chi).id).toMatch(/^kt_/);
    for (const d of THAI_VAT_KIM_TINH) {
      expect(kimTinhTheoChi(d.chi)).toBe(kimTinhTheoChi(d.chi)); // cùng tham chiếu — không dựng lại mỗi lần
      expect(kimTinhTheoChi(d.chi).id, `${d.chi} → ${d.id}`).toBe(d.id);
    }
    expect(THAI_VAT_KIM_TINH).toEqual(banGoc); // gọi xong data nguyên vẹn
    expect(THAI_VAT_KIM_TINH).toEqual(D.do);   // khớp data đĩa (sinh bởi cutter, không sửa tay)
  });

  it('chi lạ thì ném lỗi (kể cả sai hoa/thường và rỗng)', () => {
    for (const chiLa of ['Sài Gòn', 'tý', 'Tý ', '', 'Mao']) expect(() => kimTinhTheoChi(chiLa), `"${chiLa}"`).toThrow();
  });

  it('nguồn: source có http, hai bản (wikisource + kanripo) đều có URL + sha256 + số dòng trong phạm vi bản thảo', () => {
    expect(D.methodFlag).toBe('CUT-MAY-FROM-RAW');
    expect(D.source).toContain('http');
    expect(Object.keys(D.nguon).sort()).toEqual(['daoTang', 'kanripo']);
    for (const n of Object.values(D.nguon)) {
      expect(n.url).toContain('http');
      expect(n.sha256).toHaveLength(64);
      expect(n['dòng'].length).toBeGreaterThan(0);
    }
    expect(D.nguon.daoTang.url).toContain('wikisource');
    expect(D.nguon.kanripo.url).toContain('KR5h0055');
    for (const so of D.nguon.daoTang['dòng']) expect(so, `DT ${so}`).toBeGreaterThanOrEqual(1), expect(so).toBeLessThanOrEqual(DT.length);
    for (const so of D.nguon.kanripo['dòng']) expect(so, `KR ${so}`).toBeGreaterThanOrEqual(1), expect(so).toBeLessThanOrEqual(KR.length);
  });
});
