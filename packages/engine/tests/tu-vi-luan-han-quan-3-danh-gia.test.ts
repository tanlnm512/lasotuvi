import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { buildLaSoTuVi } from '../src/tu-vi';
import { buildLuanGiaiTuVi } from '../src/engine/luan-giai-tu-vi';
import {
  luanHanDaiHan,
  LUAN_HAN_DANH_GIA,
  LUAN_HAN_BO_QUA,
  LUAN_HAN_GHI_CHU_BO_QUO,
} from '../src/tu-vi/luan-han-quan-3-danh-gia';
import { LUAN_HAN_QUAN_3 } from '../src/tu-vi/luan-han-quan-3';
import type { ChartInput } from '../src/engine/types';

// ═══════════ KIỂM ĐỘC LẬP ĐỢT 12 W1 — MÁY HÓA LUẬN HẠN 卷三 (行限宫歌 + 所忌诀) THEO ĐẠI HẠN ═══════════
// Bảng ánh xạ data/tu-vi/luan-han-quan-3-danh-gia.json (generator scripts/bo-sung-luan-han-danh-gia.py):
// đọc NGUYÊN VĂN dòng 130–295 bản thảo, ánh xạ 36 đoạn tường minh (32 行限宫歌 + 4 所忌诀), 47 đoạn mơ hồ →
// boQua kèm lý do — KHÔNG gán mù. HAI ngữ nghĩa ghép (sửa sau soát chéo): 行限宫歌 theo CUNG HÀNH HẠN (8 đoạn
// có 生人 kèm ghiChu điều kiện can/chi năm sinh); 所忌诀 theo CHI NĂM SINH của lá (chiNeu có → chỉ khi đại hạn
// đi vào chi ấy; thiếu → mọi đại hạn) — lá sinh Ngọ không được dính 诀 nào.

const GOC = fileURLToPath(new URL('../../../', import.meta.url));
const DONG_RAW = readFileSync(`${GOC}docs/tham-khao/raw/nguon-dot9/zh.wikisource.org/zi-wei-dou-shu-quan-shu-juan-3.wiki.txt`, 'utf8').split('\n');
interface DoanJson {
  id: string;
  chuong: string;
  dong: number[];
  chuHan: string;
  dich: string;
  tone: string;
}
const DOAN_JSON = JSON.parse(
  readFileSync(fileURLToPath(new URL('../data/tu-vi/luan-han-quan-3.json', import.meta.url)), 'utf8')
) as { doan: DoanJson[] };
const DG_JSON = JSON.parse(
  readFileSync(fileURLToPath(new URL('../data/tu-vi/luan-han-quan-3-danh-gia.json', import.meta.url)), 'utf8')
) as {
  methodFlag: string;
  danhGia: Array<{ idDoan: string; cungHien: string; chiNeu?: string; vaiTro: string; chung: string; ghiChu?: string }>;
  ghiChuBoQuo: Array<{ idDoan: string; lyDo: string }>;
  boQua: Array<{ idDoan: string; lyDo: string }>;
};

const nen = (s: string) => s.replace(/[\s\u3000\u00a0]+/g, '');
const CHI = '子丑寅卯辰巳午未申酉戌亥';
const TEN_KY = '论大小限星辰过十二宫遇十二支所忌诀';
const GHI_CHU_SINH_NHAN =
  'câu nêu điều kiện can/chi năm sinh (đọc thân câu trước khi kết luận) — không phải kết luận áp cho mọi người';
const DOAN = new Map(DOAN_JSON.doan.map((d) => [d.id, d]));
const ID_2_CHUONG = DOAN_JSON.doan.filter((d) => [TEN_KY, '论立命行限宫歌'].includes(d.chuong)).map((d) => d.id);
const CHI_VIET_HAN: Record<string, string> = {
  Tý: '子', Sửu: '丑', Dần: '寅', Mão: '卯', Thìn: '辰', Tỵ: '巳',
  Ngọ: '午', Mùi: '未', Thân: '申', Dậu: '酉', Tuất: '戌', Hợi: '亥',
};

// lá cố định — đúng bo-mau đợt 7: nam solar 1990-12-05 10:30 (Canh NGỌ, Mệnh Ngọ, đại hạn NGHỊCH từ Ngọ)
const INPUT_NGO: ChartInput = {
  calendar: 'duong',
  date: { year: 1990, month: 12, day: 5 },
  hour: 10,
  minute: 30,
  gender: 'nam',
  tz: 7,
};
// lá sinh năm THÂN (Nhâm Thân 1992) — 诀005 (cungHien 申宫, chiNeu 寅) chỉ ghép ở đại hạn Dần
const INPUT_THAN: ChartInput = {
  calendar: 'duong',
  date: { year: 1992, month: 6, day: 15 },
  hour: 10,
  minute: 0,
  gender: 'nam',
  tz: 7,
};
// lá sinh năm MÙI (Tân Mùi 1991) — 诀006 (cungHien 未宫, bỏ chiNeu) ghép MỌI đại hạn
const INPUT_MUI: ChartInput = {
  calendar: 'duong',
  date: { year: 1991, month: 6, day: 15 },
  hour: 10,
  minute: 0,
  gender: 'nam',
  tz: 7,
};

describe('đợt 12 — data luan-han-quan-3-danh-gia.json (bảng ánh xạ đại hạn)', () => {
  it('biên 2 chương đúng dòng hợp đồng của bản thảo (130–142 = 诀; 143–295 = 行限宫歌)', () => {
    expect(DONG_RAW[129]!).toBe(`===${TEN_KY}===`);
    expect(DONG_RAW[142]!).toBe('===论立命行限宫歌===');
    expect(DONG_RAW[294]!).toBe('===论诸星同垣各司所宜分别富贵贫贱夭寿===');
    expect(DG_JSON.methodFlag).toBe('MAP-TU-BAN-THAO');
  });

  it('đủ 36 dòng ánh xạ (32 cung-ca + 4 诀) + 47 boQua = phủ kín đúng 83 đoạn của 2 chương, không trùng', () => {
    expect(DG_JSON.danhGia).toHaveLength(36);
    expect(DG_JSON.boQua).toHaveLength(47);
    const mapId = new Set(DG_JSON.danhGia.map((r) => r.idDoan));
    const boId = new Set(DG_JSON.boQua.map((r) => r.idDoan));
    expect(mapId.size).toBe(36);
    expect([...mapId].filter((i) => i.startsWith('lh_cung-ca')).length).toBe(32);
    expect([...mapId].filter((i) => i.startsWith('lh_nhi-cung-ky')).length).toBe(4);
    expect([...mapId].filter((i) => boId.has(i))).toEqual([]);
    expect(new Set([...mapId, ...boId])).toEqual(new Set(ID_2_CHUONG));
    for (const r of DG_JSON.danhGia) {
      expect(r.vaiTro, r.idDoan).toBe('daiHan');
      expect(r.cungHien, r.idDoan).toMatch(new RegExp(`^[${CHI}]宫$`));
    }
  });

  it('mỗi dòng ánh xạ: bằng chứng `chung` nằm trong chuHan của đoạn; chuHan là chuỗi con nối ĐÚNG dòng raw; chi của cungHien trùng chi trong bằng chứng', () => {
    for (const r of DG_JSON.danhGia) {
      const d = DOAN.get(r.idDoan)!;
      expect(d, r.idDoan).toBeDefined();
      expect(nen(d.chuHan), `${r.idDoan}: chung`).toContain(nen(r.chung));
      const noiRaw = nen(d.dong.map((k) => DONG_RAW[k - 1] ?? '').join(''));
      expect(noiRaw.length, `${r.idDoan}: dòng raw trống`).toBeGreaterThan(0);
      expect(noiRaw.includes(nen(d.chuHan)), `${r.idDoan} (dòng ${d.dong.join(',')})`).toBe(true);
      const chiTrongChung = new RegExp(`[${CHI}]`).exec(r.chung)!;
      expect(chiTrongChung[0], `${r.idDoan}: chi bằng chứng ≠ cungHien`).toBe(r.cungHien[0]);
    }
  });

  it('ghiChu 生人: đúng 8 đoạn 行限宫歌 có chữ 生人, CHÍNH những đoạn ấy mới có ghiChu cố định; 诀 có chiNeu → ghiChu nguồn chú', () => {
    const coSinhNhan = DG_JSON.danhGia.filter(
      (r) => r.idDoan.startsWith('lh_cung-ca') && nen(DOAN.get(r.idDoan)!.chuHan).includes('生人')
    );
    expect(coSinhNhan.map((r) => r.idDoan)).toEqual([
      'lh_cung-ca_004', 'lh_cung-ca_006', 'lh_cung-ca_010', 'lh_cung-ca_012',
      'lh_cung-ca_018', 'lh_cung-ca_028', 'lh_cung-ca_030', 'lh_cung-ca_058',
    ]);
    for (const r of DG_JSON.danhGia) {
      const cungCa = r.idDoan.startsWith('lh_cung-ca');
      if (cungCa) {
        const co = nen(DOAN.get(r.idDoan)!.chuHan).includes('生人');
        expect(r.ghiChu === GHI_CHU_SINH_NHAN, r.idDoan).toBe(co);
      } else if (r.chiNeu !== undefined) {
        expect(r.ghiChu, r.idDoan).toBeDefined(); // 005/008: ghiChu nguồn chú
      } else {
        expect(r.ghiChu, r.idDoan).toBeUndefined(); // 001/006: lý do ở ghiChuBoQuo
      }
    }
  });

  it('chiNeu chỉ ở 诀: 005=寅 (chú 及忌寅年冲), 008=卯 (chú 忌行卯宫限); 001 và 006 bỏ chiNeu và có lý do trong ghiChuBoQuo', () => {
    const byId = new Map(DG_JSON.danhGia.map((r) => [r.idDoan, r]));
    expect(byId.get('lh_nhi-cung-ky_005')!.chiNeu).toBe('寅');
    expect(byId.get('lh_nhi-cung-ky_008')!.chiNeu).toBe('卯');
    expect(nen(DOAN.get('lh_nhi-cung-ky_005')!.chuHan)).toContain('及忌寅年冲');
    expect(nen(DOAN.get('lh_nhi-cung-ky_008')!.chuHan)).toContain('忌行卯宫限');
    for (const id of ['lh_nhi-cung-ky_001', 'lh_nhi-cung-ky_006']) {
      expect(byId.get(id)!.chiNeu, id).toBeUndefined();
    }
    // chỉ dòng 诀 thiếu chiNeu mới có ghiChuBoQuo — và ngược lại
    expect(DG_JSON.ghiChuBoQuo.map((g) => g.idDoan).sort()).toEqual(['lh_nhi-cung-ky_001', 'lh_nhi-cung-ky_006']);
    const thieu = DG_JSON.danhGia
      .filter((r) => r.chiNeu === undefined && DOAN.get(r.idDoan)!.chuong === TEN_KY)
      .map((r) => r.idDoan)
      .sort();
    expect(thieu).toEqual(['lh_nhi-cung-ky_001', 'lh_nhi-cung-ky_006']);
    for (const g of DG_JSON.ghiChuBoQuo) expect(g.lyDo.trim().length).toBeGreaterThan(20);
  });

  it('KHÔNG gán mù: mọi đoạn cung-ca KHÔNG ánh xạ đều không chứa mẫu cung tường minh 到X宫 / 在X宫 / 在X守命', () => {
    const mapId = new Set(DG_JSON.danhGia.map((r) => r.idDoan));
    for (const d of DOAN_JSON.doan) {
      if (d.chuong !== '论立命行限宫歌' || mapId.has(d.id)) continue;
      const nc = nen(d.chuHan);
      expect(nc, `${d.id} chứa 到X宫/在X宫 mà không ánh xạ`).not.toMatch(new RegExp(`[到在][${CHI}]宫`));
      expect(nc, `${d.id} chứa 在X守命 mà không ánh xạ`).not.toMatch(new RegExp(`在[${CHI}]守命`));
    }
    // 32 dòng ánh xạ cung-ca đều là đoạn thật sự nêu cung theo chi: mỗi `chung` khớp một trong các mẫu tường minh
    for (const r of DG_JSON.danhGia) {
      if (!r.idDoan.startsWith('lh_cung-ca')) continue;
      const khop = new RegExp(`[到在][${CHI}]宫|在[${CHI}]守命|[${CHI}]宫守命|在[${CHI}]`).test(nen(r.chung));
      expect(khop, `${r.idDoan}: chung "${r.chung}" không phải mẫu cung tường minh`).toBe(true);
    }
  });

  it('mỗi dòng boQua có lý do cụ thể, nêu đúng chỗ mơ hồ của nguyên văn', () => {
    const byId = new Map(DG_JSON.boQua.map((r) => [r.idDoan, r]));
    for (const r of DG_JSON.boQua) {
      expect(r.lyDo.trim().length, r.idDoan).toBeGreaterThan(20);
    }
    expect(byId.get('lh_cung-ca_001')!.lyDo).toContain('坎'); // thơ ngũ hành–bát quái
    expect(byId.get('lh_cung-ca_007')!.lyDo).toContain('子年太岁所值吉凶星'); // nhan đề chỉ nêu năm chi
    expect(byId.get('lh_cung-ca_022')!.lyDo).toContain('在命'); // 在命 không ghi chi
    expect(byId.get('lh_cung-ca_042')!.lyDo).toContain('丙午'); // ghi can-chi, không phải cung
    expect(byId.get('lh_nhi-cung-ky_009')!.lyDo).toContain('猪犬'); // nhiều chi sinh bằng tên con giáp
    expect(byId.get('lh_nhi-cung-ky_006')).toBeUndefined(); // 006 vẫn ánh xạ (bỏ chiNeu + ghiChuBoQuo)
  });
});

describe('đợt 12 — module src/tu-vi/luan-han-quan-3-danh-gia.ts: 行限宫歌 ghép theo cung hành hạn (lá Ngọ)', () => {
  const lsv = buildLaSoTuVi(INPUT_NGO);
  const kq = luanHanDaiHan(lsv);

  it('chiCungDaiHan = chi cung đại hạn NHƯ lsv.daiHan.chiCung (tiếng Việt — hạn đầu là "Ngọ", không phải "午")', () => {
    expect(kq).toHaveLength(lsv.daiHan.length);
    for (const [i, h] of kq.entries()) {
      expect(h.chiCungDaiHan, `đại hạn ${i + 1}`).toBe(lsv.daiHan[i]!.chiCung);
      expect(h.tuoiBatDau).toBe(lsv.daiHan[i]!.tuoiBatDau);
      expect(h.tuoiKetThuc).toBe(lsv.daiHan[i]!.tuoiKetThuc);
    }
    expect(lsv.daiHan.map((h) => h.chiCung)).toEqual(['Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi', 'Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ']);
    expect(kq.find((h) => h.chiCungDaiHan === 'Ngọ')).toBeDefined(); // hồi đáp câu hỏi soát chéo
    expect(kq[0]!.chiCungDaiHan).toBe('Ngọ');
    expect([kq[0]!.tuoiBatDau, kq[0]!.tuoiKetThuc]).toEqual([3, 12]);
  });

  it('mỗi đại hạn đúng đoạn cung-ca của chi tương ứng (32 đoạn, KHÔNG dính 诀 nào vì lá sinh Ngọ)', () => {
    const nhom = new Map<string, string[]>();
    for (const r of DG_JSON.danhGia) {
      if (!r.idDoan.startsWith('lh_cung-ca')) continue;
      nhom.set(r.cungHien, [...(nhom.get(r.cungHien) ?? []), r.idDoan]);
    }
    const tatCa: string[] = [];
    for (const h of kq) {
      const cungHan = `${CHI_VIET_HAN[h.chiCungDaiHan]!}宫`;
      expect(h.doan.map((d) => d.id), `chi ${h.chiCungDaiHan}`).toEqual(nhom.get(cungHan) ?? []);
      for (const d of h.doan) {
        expect(d.cung).toBe(cungHan);
        tatCa.push(d.id);
      }
    }
    expect(tatCa).toHaveLength(32);
    expect(new Set(tatCa).size).toBe(32);
    expect(tatCa.filter((i) => i.startsWith('lh_nhi-cung-ky'))).toEqual([]); // lá sinh Ngọ — không 诀
    const boId = new Set(DG_JSON.boQua.map((r) => r.idDoan));
    expect(tatCa.some((i) => boId.has(i))).toBe(false);
  });

  it('ghiChu 生人: hạn Sửu ghép đủ 4 đoạn 丑宫, riêng 010/012 (có 生人) mang ghiChu điều kiện, 009/011 không', () => {
    const suu = kq.find((h) => h.chiCungDaiHan === 'Sửu')!;
    expect(suu.doan.map((d) => d.id)).toEqual(['lh_cung-ca_009', 'lh_cung-ca_010', 'lh_cung-ca_011', 'lh_cung-ca_012']);
    expect(suu.doan[0]!.ghiChu).toBeUndefined();
    expect(suu.doan[1]!.ghiChu).toBe(GHI_CHU_SINH_NHAN); // 天机在丑守命丙辛生人发旺…
    expect(suu.doan[2]!.ghiChu).toBeUndefined();
    expect(suu.doan[3]!.ghiChu).toBe(GHI_CHU_SINH_NHAN); // 太阴在丑宫守命戊生人悔吝…
    expect(kq.flatMap((h) => h.doan).filter((d) => d.ghiChu !== undefined)).toHaveLength(8);
  });

  it('đoạn khớp có chuHan/dich/tone trùng ĐÚNG data luan-han-quan-3.json (module không sao chép tay)', () => {
    const banGoc = new Map(LUAN_HAN_QUAN_3.map((d) => [d.id, d]));
    for (const h of kq) {
      for (const d of h.doan) {
        const goc = banGoc.get(d.id)!;
        expect(goc, d.id).toBeDefined();
        expect(d.chuHan, `${d.id} chuHan`).toBe(goc.chuHan);
        expect(d.dich, `${d.id} dich`).toBe(goc.dich);
        expect(d.tone, `${d.id} tone`).toBe(goc.tone);
        expect(['cat', 'hung', 'trung']).toContain(d.tone);
      }
    }
  });

  it('boQua có lý do và LUAN_HAN_DANH_GIA / LUAN_HAN_BO_QUA / LUAN_HAN_GHI_CHU_BO_QUO trùng data', () => {
    expect(LUAN_HAN_DANH_GIA).toHaveLength(36);
    expect(LUAN_HAN_BO_QUA).toHaveLength(47);
    expect(LUAN_HAN_DANH_GIA.map((r) => r.idDoan)).toEqual(DG_JSON.danhGia.map((r) => r.idDoan));
    expect(LUAN_HAN_BO_QUA).toEqual(DG_JSON.boQua);
    expect(LUAN_HAN_GHI_CHU_BO_QUO.map((g) => g.idDoan)).toEqual(['lh_nhi-cung-ky_001', 'lh_nhi-cung-ky_006']);
    for (const r of LUAN_HAN_BO_QUA) expect(r.lyDo.trim().length).toBeGreaterThan(20);
  });

  it('determinism: gọi nhiều lần cho kết quả deep-equal nhau', () => {
    expect(luanHanDaiHan(lsv)).toEqual(kq);
    expect(JSON.stringify(luanHanDaiHan(lsv))).toBe(JSON.stringify(kq));
    expect(JSON.stringify(luanHanDaiHan(buildLaSoTuVi(INPUT_NGO)))).toBe(JSON.stringify(kq));
  });

  it('tích hợp buildLuanGiaiTuVi: khóa luanHanDaiHan đứng NGAY SAU giaoKhoa và deep-equal luanHanDaiHan(lsv)', () => {
    const lg = buildLuanGiaiTuVi(lsv, []);
    const khoa = Object.keys(lg);
    expect(khoa).toContain('luanHanDaiHan');
    expect(khoa.indexOf('luanHanDaiHan')).toBe(khoa.indexOf('giaoKhoa') + 1);
    expect(lg.luanHanDaiHan).toEqual(kq);
  });
});

describe('đợt 12 — 所忌诀 ghép theo CHI NĂM SINH (lá Nhâm Thân 1992 + Tân Mùi 1991)', () => {
  const lsvThan = buildLaSoTuVi(INPUT_THAN);
  const kqThan = luanHanDaiHan(lsvThan);
  const lsvMui = buildLaSoTuVi(INPUT_MUI);
  const kqMui = luanHanDaiHan(lsvMui);

  it('lá sinh Thân: 诀005 (cungHien 申宫, chiNeu 寅) chỉ ghép ở đại hạn Dần; các 诀 khác vắng mặt — tổng 33 đoạn', () => {
    expect(lsvThan.namCanChi.split(' ')[1]).toBe('Thân');
    const dan = kqThan.find((h) => h.chiCungDaiHan === 'Dần')!;
    expect(dan.doan.map((d) => d.id)).toEqual([
      'lh_nhi-cung-ky_005', 'lh_cung-ca_015', 'lh_cung-ca_017', 'lh_cung-ca_018',
    ]);
    const ky5 = dan.doan[0]!;
    expect(ky5.chi).toBe('寅');
    expect(ky5.ghiChu).toContain('người sinh năm Thân');
    expect(ky5.ghiChu).toContain('đại hạn đi vào Dần');
    // ngoài Dần không còn 诀 nào; 001 (Tý) / 006 (Mùi) / 008 (Dậu) là quy tắc của người sinh chi khác → vắng mặt
    const khac = kqThan.filter((h) => h.chiCungDaiHan !== 'Dần').flatMap((h) => h.doan);
    expect(khac.filter((d) => d.id.startsWith('lh_nhi-cung-ky'))).toEqual([]);
    expect(kqThan.flatMap((h) => h.doan)).toHaveLength(33);
  });

  it('lá sinh Mùi: 诀006 (cungHien 未宫, bỏ chiNeu — bản thảo kiêng nhiều chi) ghép MỌI đại hạn với ghiChu điều kiện — tổng 44 đoạn', () => {
    expect(lsvMui.namCanChi.split(' ')[1]).toBe('Mùi');
    expect(kqMui).toHaveLength(12);
    for (const h of kqMui) {
      const ky6 = h.doan.find((d) => d.id === 'lh_nhi-cung-ky_006')!;
      expect(ky6, `đại hạn ${h.chiCungDaiHan}`).toBeDefined();
      expect('chi' in ky6).toBe(false); // bỏ chiNeu
      expect(ky6.ghiChu).toContain('người sinh năm Mùi');
      expect(ky6.ghiChu).toContain('mọi đại hạn');
      expect(h.doan.some((d) => d.id === 'lh_nhi-cung-ky_005')).toBe(false);
    }
    expect(kqMui.flatMap((h) => h.doan)).toHaveLength(44);
  });

  it('determinism cả hai lá: gọi lại ra như nhau', () => {
    expect(JSON.stringify(luanHanDaiHan(buildLaSoTuVi(INPUT_THAN)))).toBe(JSON.stringify(kqThan));
    expect(JSON.stringify(luanHanDaiHan(buildLaSoTuVi(INPUT_MUI)))).toBe(JSON.stringify(kqMui));
  });
});
