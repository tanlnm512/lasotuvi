// Đợt 11 (28/12/2026) — lớp GIÁO KHOA Tử Vi: ý nghĩa 12 cung + Thân (`theoCung`) và cách xếp hạng sao (`xepHangSao`).
// BỔ NGỮ CẢNH khi hiển thị (đặt trước phần luận) — KHÔNG tham gia tính toán của engine.
// Data: data/tu-vi/giao-khoa.json (generator scripts/bo-sung-giao-khoa-dot11.py — cắt máy: giáo trình tuvisaigon.vn +
// 《紫微斗數全書》卷一/卷二 trên zh.wikisource); test tests/tu-vi-giao-khoa.test.ts chặn ngược generator bằng cách
// assert từng trích nằm trong đúng dòng của bản thảo raw và sha256 khớp.
import giaoKhoaJson from '../../data/tu-vi/giao-khoa.json';

/** Ý nghĩa + nguyên tắc của một cung trong lớp giáo khoa */
export interface GiaoKhoaCung {
  /** Ý nghĩa của cung — câu tiếng Việt cắt nguyên văn từ giáo trình tuvisaigon.vn (mỗi cung ≥ 2 câu) */
  yNghia: string[];
  /** Nguyên văn Hán của nguyên tắc cung trong 《紫微斗數全書》卷二 (dòng 斗君 kết mỗi chương cung; Thân lấy từ 安身命例) */
  nguyenTacHai?: string[];
  /** Dịch tiếng Việt của `nguyenTacHai` (cùng độ dài, do người dịch) */
  dich?: string[];
}

/** Đoạn giải thích cách xếp hạng sao: mức sáng + vai trò chính tinh/cát tinh/sát tinh (trích 《全書》 + dịch) */
export interface GiaoKhoaXepHangSao {
  /** Nguyên văn Hán cắt từ 《紫微斗數全書》 (bảng 庙旺得地…落陷 + 諸星問答論) */
  moTa: string[];
  /** Dịch tiếng Việt của `moTa` (cùng độ dài) */
  dich: string[];
  /** Nguồn từng trích: khóa trong `nguon` của data + số dòng của bản thảo raw */
  tríchTu: Array<{ nguon: string; dòng: number }>;
  /** Ghi chú cách quy về 4 mức Miếu/Vượng/Đắc/Hãm và lý do chọn nguồn */
  ghiChu: string;
}

interface GiaoKhoaData {
  source: string;
  methodFlag: string;
  quyUoc: string[];
  theoCung: Record<string, GiaoKhoaCung>;
  xepHangSao: GiaoKhoaXepHangSao | null;
}

function doiTuong(v: unknown, truong: string): Record<string, unknown> {
  if (typeof v !== 'object' || v === null || Array.isArray(v)) throw new Error(`Giáo khoa: "${truong}" phải là đối tượng`);
  return v as Record<string, unknown>;
}

function mangChuoi(v: unknown, truong: string): string[] {
  if (!Array.isArray(v) || v.length === 0 || v.some((x) => typeof x !== 'string' || x.trim() === '')) {
    throw new Error(`Giáo khoa: "${truong}" phải là mảng chuỗi không rỗng`);
  }
  return v as string[];
}

function docCung(v: unknown, tenCung: string): GiaoKhoaCung {
  const o = doiTuong(v, `theoCung.${tenCung}`);
  const cung: GiaoKhoaCung = { yNghia: mangChuoi(o.yNghia, `theoCung.${tenCung}.yNghia`) };
  if (o.nguyenTacHai !== undefined) cung.nguyenTacHai = mangChuoi(o.nguyenTacHai, `theoCung.${tenCung}.nguyenTacHai`);
  if (o.dich !== undefined) cung.dich = mangChuoi(o.dich, `theoCung.${tenCung}.dich`);
  if (cung.nguyenTacHai && cung.dich && cung.nguyenTacHai.length !== cung.dich.length) {
    throw new Error(`Giáo khoa: theoCung.${tenCung} — dich phải cùng độ dài nguyenTacHai`);
  }
  return cung;
}

function docXepHangSao(v: unknown): GiaoKhoaXepHangSao | null {
  if (v === null) return null;
  const o = doiTuong(v, 'xepHangSao');
  if (!Array.isArray(o.tríchTu)) throw new Error('Giáo khoa: "xepHangSao.tríchTu" phải là mảng');
  return {
    moTa: mangChuoi(o.moTa, 'xepHangSao.moTa'),
    dich: mangChuoi(o.dich, 'xepHangSao.dich'),
    tríchTu: o.tríchTu.map((x) => {
      const t = doiTuong(x, 'xepHangSao.tríchTu[]');
      if (typeof t.nguon !== 'string' || typeof t.dòng !== 'number') throw new Error('Giáo khoa: xepHangSao.tríchTu[] phải là {nguon, dòng}');
      return { nguon: t.nguon, dòng: t.dòng };
    }),
    ghiChu: typeof o.ghiChu === 'string' ? o.ghiChu : '',
  };
}

const DATA = giaoKhoaJson as unknown as GiaoKhoaData;
if (typeof DATA.source !== 'string' || DATA.methodFlag !== 'CUT-MAY-FROM-RAW') {
  throw new Error('Giáo khoa: data phải có source và methodFlag = CUT-MAY-FROM-RAW');
}
const THEO_CUNG = doiTuong(DATA.theoCung, 'theoCung');
if (Object.keys(THEO_CUNG).length !== 13) throw new Error('Giáo khoa: theoCung phải đủ 13 khóa (12 cung + Thân)');

/** Giáo khoa theo từng cung — 13 khóa: 12 cung đúng thứ tự `THU_TU_12_CUNG` của engine + 'Thân' */
export const GIAO_KHOA: Readonly<Record<string, GiaoKhoaCung>> = Object.fromEntries(
  Object.entries(THEO_CUNG).map(([ten, v]) => [ten, docCung(v, ten)]),
);

/** Cách xếp hạng sao (mức sáng Miếu/Vượng/Đắc/Hãm + vai trò chính tinh/cát tinh/sát tinh) — bổ ngữ, có thể thiếu */
export const XEP_HANG_SAO: GiaoKhoaXepHangSao | null = docXepHangSao(DATA.xepHangSao);

/** Quy ước của lớp giáo khoa (bổ ngữ cảnh, không tham gia tính toán) */
export const QUY_UOC_GIAO_KHOA: readonly string[] = DATA.quyUoc;

/** Giáo khoa của một cung theo tên (tên như `THU_TU_12_CUNG` hoặc 'Thân'); cung lạ thì ném lỗi kèm danh sách khóa hợp lệ */
export function giaoKhoaCung(tenCung: string): GiaoKhoaCung {
  const cung = GIAO_KHOA[tenCung];
  if (!cung) throw new Error(`Giáo khoa: không có cung "${tenCung}"; các khóa hợp lệ: ${Object.keys(GIAO_KHOA).join(', ')}`);
  return cung;
}
