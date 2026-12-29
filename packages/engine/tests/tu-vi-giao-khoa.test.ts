/**
 * Đợt 11 (28/12/2026) — lớp GIÁO KHOA Tử Vi: data/tu-vi/giao-khoa.json + src/tu-vi/giao-khoa.ts.
 * Chặn ngược generator: test tự đọc lại bản thảo raw (giáo trình tuvisaigon.vn + 《紫微斗數全書》卷一/卷二 trên zh.wikisource),
 * assert từng trích của data nằm ĐÚNG DÒNG — ĐÚNG VÙNG chương của bản thảo, sha256 từng file khớp, và module chỉ đọc đúng data.
 */
import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';
import { GIAO_KHOA, giaoKhoaCung, XEP_HANG_SAO, QUY_UOC_GIAO_KHOA, type GiaoKhoaCung } from '../src/tu-vi/giao-khoa';
import { THU_TU_12_CUNG } from '../src/tu-vi/data';

interface TrichTu {
  nguon: string;
  dòng: number;
}
interface DuLieu {
  methodFlag: string;
  quyUoc: string[];
  nguon: Record<string, { file: string; sha256: string; dòng: unknown; chương?: Record<string, string> }>;
  theoCung: Record<string, { yNghia: string[]; nguyenTacHai?: string[]; dich?: string[]; chương?: string }>;
  xepHangSao: { moTa: string[]; dich: string[]; tríchTu: TrichTu[]; ghiChu: string } | null;
}

const thuMucData = fileURLToPath(new URL('../data/tu-vi/', import.meta.url));
const goc = fileURLToPath(new URL('../../../', import.meta.url)); // gốc repo (data ghi đường dẫn 'docs/…' tính từ gốc)
const data = JSON.parse(readFileSync(join(thuMucData, 'giao-khoa.json'), 'utf8')) as DuLieu;
const docRaw = (...p: string[]): string[] => readFileSync(join(goc, ...p), 'utf8').split('\n');
const dong = (f: string[], so: number): string => (f[so - 1] ?? '').trim().replace(/^\u3000/, '').trim();
const fileCua = (tenNguon: string): string[] => docRaw(data.nguon[tenNguon]!.file);
const sha256 = (p: string): string => createHash('sha256').update(readFileSync(p)).digest('hex');

const GT = fileCua('giaoTrinh');
const QS2 = fileCua('toanThuJuan2');
const QS1 = fileCua('toanThuJuan1');

// ── vùng chương trong bản thảo: [dòng đầu sau tiêu đề, dòng trước tiêu đề kế] — tự quét raw, không tin data
// (juan-1 có mục con '====' bên trong 諸星問答論 → chỉ tính tiêu đề đúng 3 dấu '=')
const cacMuc = (f: string[]): Array<readonly [number, string]> => f.map((l, i) => [i, l] as const).filter(([, l]) => /^===/.test(l) && !l.startsWith('===='));
const vungChuong = (f: string[], ten: string): [number, number] => {
  const ds = cacMuc(f);
  const i = ds.findIndex(([, l]) => l === `===${ten}===`);
  expect(i, `không tìm thấy chương ${ten}`).toBeGreaterThanOrEqual(0);
  const dau = ds[i]![0] + 1;
  const cuoi = i + 1 < ds.length ? ds[i + 1]![0]! : f.length;
  return [dau, cuoi];
};

// chương cung tương ứng trong 卷二 (Thân không có chương riêng → vùng 安身命例)
const CHUONG_CUNG: Record<string, string> = {
  'Mệnh': '一 命宫', 'Huynh Đệ': '二兄弟', 'Phu Thê': '三妻妾', 'Tử Tức': '四子女', 'Tài Bạch': '五财帛', 'Tật Ách': '六疾厄',
  'Thiên Di': '七迁移', 'Nô Bộc': '八奴仆', 'Quan Lộc': '九官禄', 'Điền Trạch': '十田宅', 'Phúc Đức': '十一福德', 'Phụ Mẫu': '十二父母', 'Thân': '安身命例',
};

describe('tu-vi giao khoa — cấu trúc 13 khóa', () => {
  it('đủ 13 khóa, đúng thứ tự THU_TU_12_CUNG + Thân', () => {
    expect(Object.keys(GIAO_KHOA)).toEqual([...THU_TU_12_CUNG, 'Thân']);
    expect(Object.keys(data.theoCung)).toEqual([...THU_TU_12_CUNG, 'Thân']);
  });

  it('mỗi cung ≥ 2 câu yNghia, nguyenTacHai luôn có dich cùng độ dài', () => {
    for (const [ten, cung] of Object.entries(GIAO_KHOA)) {
      expect(cung.yNghia.length, ten).toBeGreaterThanOrEqual(2);
      expect(cung.yNghia.every((c) => c.trim().length > 0), ten).toBe(true);
      expect(cung.nguyenTacHai?.length ?? 0, ten).toBeGreaterThanOrEqual(1);
      expect(cung.dich?.length, ten).toBe(cung.nguyenTacHai?.length);
    }
  });

  it('quy ước: giáo khoa chỉ bổ ngữ cảnh, không tham gia tính toán', () => {
    expect(data.methodFlag).toBe('CUT-MAY-FROM-RAW');
    expect(QUY_UOC_GIAO_KHOA.join(' ')).toContain('BỔ NGỮ CẢNH');
    expect(QUY_UOC_GIAO_KHOA.join(' ')).toContain('không tham gia tính toán');
  });
});

describe('tu-vi giao khoa — mọi trích khớp bản thảo raw (chặn ngược generator)', () => {
  it('sha256 ba bản thảo khớp ghi trong data', () => {
    for (const [ten, n] of Object.entries(data.nguon)) {
      expect(sha256(join(goc, n.file)), ten).toBe(n.sha256);
    }
  });

  it('yNghia là chuỗi con của đúng dòng giáo trình', () => {
    const dongGT = data.nguon.giaoTrinh!.dòng as Record<string, number>;
    for (const [ten, cung] of Object.entries(GIAO_KHOA) as Array<[string, GiaoKhoaCung]>) {
      const so = dongGT[ten]!;
      for (const cau of cung.yNghia) {
        expect(dong(GT, so).includes(cau), `${ten} dòng ${so}: ${cau.slice(0, 50)}…`).toBe(true);
      }
      // nguyên văn đúng chỗ: đoạn của cung nằm ngay sau tiêu đề "Cung …" + dòng trống của giáo trình
      const tieuDe = GT.findIndex((l, i) => i + 1 < so && l.toLowerCase() === `cung ${ten === 'Mệnh' ? 'mệnh' : ten.toLowerCase()}:`);
      expect(tieuDe, ten).toBeGreaterThan(-1);
      expect(so, ten).toBe(tieuDe + 3); // tiêu đề (1-based tieuDe+1), dòng trống, đoạn văn
    }
  });

  it('nguyenTacHai là chuỗi con của đúng dòng trong vùng chương cung của 卷二', () => {
    const dong2 = data.nguon.toanThuJuan2!.dòng as Record<string, number[]>;
    expect(data.nguon.toanThuJuan2!.chương).toEqual(Object.fromEntries(Object.entries(CHUONG_CUNG).filter(([ten]) => ten !== 'Thân')));
    for (const [ten, cung] of Object.entries(GIAO_KHOA) as Array<[string, GiaoKhoaCung]>) {
      const [dau, cuoi] = vungChuong(QS2, CHUONG_CUNG[ten]!);
      const so = dong2[ten]!;
      expect(so.length, ten).toBe(cung.nguyenTacHai!.length);
      for (let i = 0; i < so.length; i++) {
        expect(so[i]!, `${ten} trích ${i}`).toBeGreaterThanOrEqual(dau);
        expect(so[i]!, `${ten} trích ${i}`).toBeLessThan(cuoi);
        expect(dong(QS2, so[i]!).includes(cung.nguyenTacHai![i]!), `${ten} dòng ${so[i]}`).toBe(true);
      }
    }
  });

  it('xepHangSao có 7 mức/vai trò, trích khớp đúng dòng 卷二 (bảng độ sáng) và 卷一 (諸星問答論)', () => {
    expect(XEP_HANG_SAO).not.toBeNull();
    const xhs = XEP_HANG_SAO!;
    expect(xhs.moTa.length).toBeGreaterThanOrEqual(4);
    expect(xhs.dich.length).toBe(xhs.moTa.length);
    expect(xhs.tríchTu.length).toBe(xhs.moTa.length);
    const [dauBang, cuoiBang] = vungChuong(QS2, '安身命例');
    for (let i = 0; i < xhs.moTa.length; i++) {
      const { nguon, dòng } = xhs.tríchTu[i]!;
      const f = fileCua(nguon);
      expect(dong(f, dòng).includes(xhs.moTa[i]!), `${nguon} dòng ${dòng}`).toBe(true);
      if (nguon === 'toanThuJuan2') {
        // bảng 庙/旺/得地/利益/平和/不得地/落陷 nằm trong vùng 安身命例 của 卷二
        expect(dòng).toBeGreaterThanOrEqual(dauBang);
        expect(dòng).toBeLessThan(cuoiBang);
      } else {
        // trích còn lại từ 諸星問答論 của 卷一
        const [dauQt, cuoiQt] = vungChuong(QS1, '諸星問答論');
        expect(dòng).toBeGreaterThanOrEqual(dauQt);
        expect(dòng).toBeLessThan(cuoiQt);
      }
    }
    expect(xhs.ghiChu).toContain('Miếu/Vượng/Đắc/Hãm');
  });
});

describe('tu-vi giao khoa — module đọc đúng data, determinism', () => {
  it('GIAO_KHOA khớp chính xác data JSON (chỉ giữ yNghia/nguyenTacHai/dich)', () => {
    const tuJson: Record<string, GiaoKhoaCung> = {};
    for (const [ten, cung] of Object.entries(data.theoCung)) {
      tuJson[ten] = { yNghia: cung.yNghia };
      if (cung.nguyenTacHai !== undefined) tuJson[ten]!.nguyenTacHai = cung.nguyenTacHai;
      if (cung.dich !== undefined) tuJson[ten]!.dich = cung.dich;
    }
    expect(JSON.parse(JSON.stringify(GIAO_KHOA))).toEqual(tuJson);
    expect(JSON.parse(JSON.stringify(XEP_HANG_SAO))).toEqual(data.xepHangSao);
  });

  it('giaoKhoaCung trả cùng kết quả qua mọi lần gọi (determinism)', () => {
    for (const ten of [...THU_TU_12_CUNG, 'Thân']) {
      expect(giaoKhoaCung(ten)).toBe(GIAO_KHOA[ten]);
      expect(JSON.parse(JSON.stringify(giaoKhoaCung(ten)))).toEqual(JSON.parse(JSON.stringify(GIAO_KHOA[ten])));
    }
    // chạy lại phân tích data JSON độc lập cho ra cùng chuỗi
    const docLai = JSON.parse(readFileSync(join(thuMucData, 'giao-khoa.json'), 'utf8'));
    expect(JSON.stringify(docLai)).toBe(JSON.stringify(data));
  });

  it('giaoKhoaCung ném lỗi khi cung lạ, liệt kê đủ 13 khóa hợp lệ', () => {
    try {
      giaoKhoaCung('Công Danh');
      expect.unreachable('phải ném lỗi');
    } catch (e) {
      const thongBao = (e as Error).message;
      expect(thongBao).toContain('Công Danh');
      for (const ten of [...THU_TU_12_CUNG, 'Thân']) expect(thongBao).toContain(ten);
    }
  });
});
