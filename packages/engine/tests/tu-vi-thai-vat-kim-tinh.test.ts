/**
 * 太乙金井局陰陽玄妙論 — đợt 12 (29/12/2026): 12 đồ bảng hình 18 飛星 theo 12 chi GIỜ sinh của 《紫微斗數》續道藏本,
 * cắt máy từ bản wikisource (mục dòng 1483–1623, bảng đã bị làm phẳng thành dòng chữ) và đối chiếu từng bảng
 * với bản 涵芬樓 Kanripo KR5h0055 (dòng 1168–1274). Data do scripts/tu-vi-dot12-kim-tinh.py sinh (có assert
 * chuHan ⊆ nối đúng dòng raw, đối chiếu hai bản trừ chỗ lệch đã biết: 未 綠/祿 · 子 猩/□).
 * Đợt 12b: thêm bộ 2 — 12 đồ theo 12 chi TRẦN không chữ 時, 酉屬陰…申陽 (DT 1627–1743 / KR 1291–1342) → khóa
 * "theoChiTran"; lệch hai bản mới: 卯 ô 15–18 DT 毛虛貫刑 / KR 異毛虛貫; 6/12 trùng nội dung bộ 1 sau chuẩn hoá.
 * Module src/tu-vi/thai-vat-kim-tinh.ts CHỈ HIỂN THỊ THAM KHẢO — không nối API/web, không tính.
 *
 * Test kiểm: đủ 12 đồ mỗi bộ · trích đúng dòng cả HAI bản thảo · phủ kín biên bộ 2 · determinism · nguồn có URL + sha256.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';
import { CHI } from '../src/engine/rules';
import { THAI_VAT_KIM_TINH, kimTinhTheoChi, GHI_CHU_KIM_TINH, THEO_CHI_TRAN, kimTinhTheoChiTran, GHI_CHU_THEO_CHI_TRAN, TRUNG_BO_1 } from '../src/tu-vi/thai-vat-kim-tinh';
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
  theoChiTran: Array<{ id: string; chiTran: string; dong: number[]; chuHan: string; ghiChu: string }>;
  boQua: Array<{ ban: 'DT' | 'KR'; dong: number[]; lyDo: string }>;
  bangNguyenVan: string;
};
// chuẩn hoá hai bản để so nội dung (như cutter): quy 禄→祿, 阴隂→陰, 峕→時, bỏ khoảng trắng/ngoặc/¶
const chuanHoaKt = (s: string) => [...s.replace(/[\s　()¶]/g, '')].map((c) => ({ '禄': '祿', '阴': '陰', '隂': '陰', '峕': '時' } as Record<string, string>)[c] ?? c).join('');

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

  it('đối chiếu hai bản thảo: 189 dòng nguyên văn đều trúng đúng dòng DT hoặc KR đã ghi', () => {
    const cacDong = D.bangNguyenVan.split('\n');
    expect(cacDong.length).toBeGreaterThanOrEqual(180);
    for (const dong_bv of cacDong) {
      const m = /^(DT|KR) (\d+): (.*)$/.exec(dong_bv);
      expect(m, `dòng không đọc được: ${dong_bv.slice(0, 60)}`).not.toBeNull();
      const ban = m![1] === 'DT' ? DT : KR;
      expect(dong(ban, Number(m![2])), `${m![1]} ${m![2]}`).toBe(m![3]);
    }
    // hai bản cùng 24 bảng — kể từ dòng 金井 của mỗi bản (DT 1483 / KR 1168) đều có trong danh sách dòng đã dẫn
    expect(D.nguon.daoTang['dòng']).toContain(1483);
    expect(D.nguon.kanripo['dòng']).toContain(1168);
    // lệch chữ hai bản đã biết được ghi trong quyUoc (giữ nguyên từng bản, không hiệu đính)
    const quy = D.quyUoc.join('\n');
    expect(quy).toContain('綠');
    expect(quy).toContain('猩');
    // đợt 12b: bộ 2 đã cắt — lệch mới + tên khóa phải có trong quyUoc (bản ghi "CHƯA cắt" cũ đã thay)
    expect(quy).toContain('毛虛貫刑');
    expect(quy).toContain('異毛虛貫');
    expect(quy).toContain('theoChiTran');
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

describe('đợt 12b — bộ 2: 12 đồ 太乙金井局 theo chi trần (bảng hình tham khảo): cấu trúc + phủ biên + đối chiếu', () => {
  const BIEN_DT: [number, number] = [1627, 1743];
  const BIEN_KR: [number, number] = [1291, 1342];
  const TRUNG_BO1_MAP: Record<string, string> = { 戌: '丑', 子: '午', 寅: '申', 辰: '戌', 巳: '亥', 未: '丑' }; // bộ 2 = bộ 1

  it('đủ 12 mục đúng thứ tự chi trần 子→亥 — id kt2_<chi Hán>, chiTran là 12 chi Việt chuẩn đúng thứ tự', () => {
    expect(THEO_CHI_TRAN.map((d) => d.id)).toEqual(['kt2_子', 'kt2_丑', 'kt2_寅', 'kt2_卯', 'kt2_辰', 'kt2_巳', 'kt2_午', 'kt2_未', 'kt2_申', 'kt2_酉', 'kt2_戌', 'kt2_亥']);
    expect(THEO_CHI_TRAN.map((d) => d.chiTran)).toEqual([...CHI]);
    for (const d of THEO_CHI_TRAN) {
      expect(d.dong.length, d.id).toBe(4); // nhãn + 3 hàng ô
      expect(d.dong.every((so, i) => Number.isInteger(so) && so >= 1 && (i === 0 || so > d.dong[i - 1])), d.id).toBe(true);
      expect(d.chuHan, d.id).toContain(d.id.slice(4));
      expect(d.ghiChu.startsWith(GHI_CHU_THEO_CHI_TRAN), d.id).toBe(true);
      expect(d.ghiChu.includes(TRUNG_BO_1), d.id).toBe(d.id.slice(4) in TRUNG_BO1_MAP);
    }
  });

  it('trích đúng dòng raw (wikisource): chuHan ⊆ nối các dòng đã dẫn, nhãn nguyên văn là dòng đầu, ô 7+7+4 (riêng 丑 7+7+1)', () => {
    for (const d of THEO_CHI_TRAN) {
      const noi = d.dong.map((so) => gon(dong(DT, so))).join('');
      expect(noi.length, d.id).toBeGreaterThan(0);
      expect(noi, `${d.id}: chuHan không nằm trong nối các dòng ${d.dong}`).toContain(gon(d.chuHan));
      expect(dong(DT, d.dong[0]), d.id).toBe(d.chuHan.split('\n')[0]); // nhãn: 酉屬陰 / 戌陰 / …申陽
      const so = d.chuHan.split('\n').slice(1).map((hang) => hang.replace(/　/g, '').length);
      expect(so, d.id).toEqual(d.id === 'kt2_丑' ? [7, 7, 1] : [7, 7, 4]);
    }
  });

  it('đối chiếu hai bản thảo bộ 2: tính lại từ raw — lệch duy nhất 卯 ô 15–18 DT 毛虛貫刑 / KR 異毛虛貫', () => {
    // nhóm dòng nguyên văn theo đồ: mở nhóm tại dòng nhãn DT dạng <chi>屬?<陰陽> (nhãn bộ 1 có 時/傳 — không khớp)
    const theoDo = new Map<string, { dt: number[]; kr: number[] }>();
    let hienTai = '';
    for (const row of D.bangNguyenVan.split('\n')) {
      const m = /^(DT|KR) (\d+): /.exec(row)!;
      const so = Number(m[2]);
      const laNhan = m[1] === 'DT' ? /^([子丑寅卯辰巳午未申酉戌亥])屬?[陰陽]$/.exec(dong(DT, so)) : null;
      if (laNhan) hienTai = laNhan[1];
      const b = theoDo.get(hienTai) ?? { dt: [], kr: [] };
      (m[1] === 'DT' ? b.dt : b.kr).push(so);
      theoDo.set(hienTai, b);
    }
    for (const d of THEO_CHI_TRAN) {
      const chi = d.id.slice(4);
      const nhom = theoDo.get(chi)!;
      expect(nhom.dt, d.id).toEqual(d.dong); // dòng DT trong nguyên văn khớp data
      const a = chuanHoaKt(d.chuHan.split('\n').slice(1).join('\n'));
      const b = chuanHoaKt(nhom.kr.slice(1).map((so) => dong(KR, so)).join('\n')); // bỏ dòng nhãn KR
      expect(a.length, d.id).toBe(b.length);
      const lech = [...a].map((c, i) => [i, c, b[i]]).filter(([, x, y]) => x !== y);
      if (chi === '卯') expect(lech, d.id).toEqual([[14, '毛', '異'], [15, '虛', '毛'], [16, '貫', '虛'], [17, '刑', '貫']]);
      else expect(lech, d.id).toEqual([]);
    }
  });

  it('mức trùng bộ 1 sau chuẩn hoá (bỏ chú ngũ hành): đúng 6 đồ — 戌=丑 子=午 寅=申 辰=戌 巳=亥 未=丑, còn lại không trùng bảng nào', () => {
    const nd1 = new Map(THAI_VAT_KIM_TINH.map((d) => [d.id.slice(3), chuanHoaKt(d.chuHan.split('\n').slice(1).join('\n')).replace(/[木土水金火]/g, '')] as const));
    const timThay: Record<string, string> = {};
    for (const d of THEO_CHI_TRAN) {
      const nd2 = chuanHoaKt(d.chuHan.split('\n').slice(1).join('\n'));
      const trung = [...nd1].filter(([, s]) => s === nd2).map(([chi]) => chi);
      expect(trung.length, d.id).toBeLessThanOrEqual(1);
      if (trung.length) timThay[d.id.slice(4)] = trung[0];
    }
    expect(timThay).toEqual(TRUNG_BO1_MAP);
    for (const [chi2, chi1] of Object.entries(TRUNG_BO1_MAP))
      expect(nd1.get(chi1)!, `bộ 2 kt2_${chi2} trùng bộ 1 kt_${chi1}`).toBe(chuanHoaKt(THEO_CHI_TRAN.find((d) => d.id === `kt2_${chi2}`)!.chuHan.split('\n').slice(1).join('\n')));
  });

  it('phủ kín biên bộ 2 (DT 1627–1743 / KR 1291–1342): mọi dòng được cắt (bangNguyenVan) hoặc vào boQua kèm lý do', () => {
    const daCut: Record<'DT' | 'KR', Set<number>> = { DT: new Set(), KR: new Set() };
    const trongBien = (ban: 'DT' | 'KR', so: number) => (ban === 'DT' ? so >= BIEN_DT[0] && so <= BIEN_DT[1] : so >= BIEN_KR[0] && so <= BIEN_KR[1]);
    for (const row of D.bangNguyenVan.split('\n')) {
      const m = /^(DT|KR) (\d+): /.exec(row)!;
      const ban = m[1] as 'DT' | 'KR';
      const so = Number(m[2]);
      if (trongBien(ban, so)) daCut[ban].add(so);
    }
    for (const q of D.boQua) {
      expect(q.lyDo.length, `${q.ban} ${q.dong}`).toBeGreaterThan(0);
      for (const so of q.dong) {
        expect(trongBien(q.ban, so), `${q.ban} ${so} ngoài biên bộ 2`).toBe(true);
        expect(daCut[q.ban].has(so), `${q.ban} ${so} vừa cắt vừa boQua`).toBe(false);
        daCut[q.ban].add(so);
        if (q.ban === 'DT') expect(gon(dong(DT, so)), `DT ${so}`).toBe(''); // boQua DT chỉ chứa dòng trống
        else expect(dong(KR, so) === '' || dong(KR, so) === '¶' || dong(KR, so).startsWith('<pb:'), `KR ${so}`).toBe(true);
      }
    }
    for (const [ban, [d1, d2]] of [['DT', BIEN_DT], ['KR', BIEN_KR]] as const)
      for (let so = d1; so <= d2; so++) expect(daCut[ban].has(so), `${ban} ${so} thiếu trong biên`).toBe(true);
  });

  it('determinism bộ 2: cùng chiTran trả cùng đối tượng, khớp data đĩa, gọi nhiều lần không làm lệch data', () => {
    const banGoc = JSON.parse(JSON.stringify(THEO_CHI_TRAN));
    for (const chi of CHI) expect(kimTinhTheoChiTran(chi).id).toMatch(/^kt2_/);
    for (const d of THEO_CHI_TRAN) {
      expect(kimTinhTheoChiTran(d.chiTran)).toBe(kimTinhTheoChiTran(d.chiTran)); // cùng tham chiếu — không dựng lại mỗi lần
      expect(kimTinhTheoChiTran(d.chiTran).id, `${d.chiTran} → ${d.id}`).toBe(d.id);
    }
    expect(THEO_CHI_TRAN).toEqual(banGoc);   // gọi xong data nguyên vẹn
    expect(THEO_CHI_TRAN).toEqual(D.theoChiTran); // khớp data đĩa (sinh bởi cutter, không sửa tay)
  });

  it('chi trần lạ thì ném lỗi (kể cả sai hoa/thường, rỗng và chữ chi Hán)', () => {
    for (const chiLa of ['Sài Gòn', 'tý', 'Tý ', '', 'Mao', '子']) expect(() => kimTinhTheoChiTran(chiLa), `"${chiLa}"`).toThrow();
  });
});
