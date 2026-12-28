import batQuaiData from '../data/kinh-dich/bat-quai.json';
import que64Data from '../data/kinh-dich/que-64.json';
import maiHoaMap from '../data/kinh-dich/mai-hoa-map.json';
import queTuData from '../data/kinh-dich/que-tu.json';
import haoTuData from '../data/kinh-dich/hao-tu.json';
import thapDucData from '../data/kinh-dich/thap-duc.json';

export interface BatQuai {
  ten: string;
  han: string;
  tuong: string;
  nguHanh: string;
  /** 3 hào từ DƯỚI LÊN: 1 = dương, 0 = âm */
  hao: number[];
  thanhVien: string;
}

export interface Que {
  /** Số quẻ theo thứ tự Văn Vương (1-64) */
  so: number;
  ten: string;
  tenHan: string;
  trigramDuoi: string;
  trigramTren: string;
  daiY: string;
  /** 6 hào từ DƯỚI LÊN (hào 1 trước) — tính từ cấu trúc trigram */
  hao: number[];
  /** Tên đầy đủ kiểu "Thủy Lôi Truân" */
  tenDayDu: string;
  /** Ngũ hành: chỉ gán cho 8 quẻ thuần (theo bát quái); quẻ hỗn hợp = null */
  nguHanh: string | null;
  /** true nếu là 1 trong 8 quẻ thuần */
  thuan: boolean;
}

export const BAT_QUAI = batQuaiData.batQuai as BatQuai[];

const QUAI_THEO_TEN = new Map(BAT_QUAI.map((q) => [q.ten, q]));

function trigram(ten: string): BatQuai {
  const q = QUAI_THEO_TEN.get(ten);
  if (!q) throw new Error(`Không có trigram tên: ${ten}`);
  return q;
}

function lapQue(row: (typeof que64Data.que)[number]): Que {
  const duoi = trigram(row.trigramDuoi);
  const tren = trigram(row.trigramTren);
  const hao = [...duoi.hao, ...tren.hao]; // 6 hào từ dưới lên
  const thuan = row.trigramDuoi === row.trigramTren;
  const tenDayDu = thuan ? `Thuần ${row.ten}` : `${tren.tuong} ${duoi.tuong} ${row.ten}`;
  return {
    so: row.so,
    ten: row.ten,
    tenHan: row.tenHan,
    trigramDuoi: row.trigramDuoi,
    trigramTren: row.trigramTren,
    daiY: row.daiY,
    hao,
    tenDayDu,
    nguHanh: thuan ? duoi.nguHanh : null,
    thuan,
  };
}

/** Danh sách 64 quẻ theo thứ tự Văn Vương */
export const QUE_64: Que[] = (que64Data.que as Array<(typeof que64Data.que)[number]>)
  .map(lapQue)
  .sort((a, b) => a.so - b.so);

const QUE_THEO_SO = new Map(QUE_64.map((q) => [q.so, q]));
const QUE_THEO_HAO = new Map(QUE_64.map((q) => [q.hao.join(''), q]));
const QUE_THEO_CAP_TRIGRAM = new Map(QUE_64.map((q) => [`${q.trigramDuoi}|${q.trigramTren}`, q]));
const QUE_THEO_TEN = new Map(QUE_64.map((q) => [q.ten, q]));

/** Tra quẻ theo số Văn Vương */
export function queTheoSo(so: number): Que {
  const q = QUE_THEO_SO.get(so);
  if (!q) throw new Error(`Không có quẻ số ${so} (chỉ 1-64)`);
  return q;
}

/** Tra quẻ theo 6 hào từ dưới lên (vd [1,1,1,1,1,1] → quẻ 1 Càn) */
export function queTheoHao(hao: number[]): Que {
  const q = QUE_THEO_HAO.get(hao.join(''));
  if (!q) throw new Error(`Không tìm thấy quẻ với hào: ${hao.join(',')}`);
  return q;
}

/** Tra quẻ theo cặp trigram dưới/trên */
export function queTheoTrigram(trigramDuoi: string, trigramTren: string): Que {
  const q = QUE_THEO_CAP_TRIGRAM.get(`${trigramDuoi}|${trigramTren}`);
  if (!q) throw new Error(`Không tìm thấy quẻ: dưới ${trigramDuoi} + trên ${trigramTren}`);
  return q;
}

/** Tra quẻ theo tên Việt (vd "Ký Tế") */
export function queTheoTen(ten: string): Que {
  const q = QUE_THEO_TEN.get(ten);
  if (!q) throw new Error(`Không tìm thấy quẻ tên: ${ten}`);
  return q;
}

const QUE_THEO_KEY = new Map(
  Object.entries(maiHoaMap.hexKey as Record<string, number>).map(([key, so]) => [key, queTheoSo(so)])
);

/**
 * Tra quẻ theo MÃ MAI HOA "thượng + hạ" (vd "31" = Ly trên + Càn dưới = Đại Hữu).
 * Mã từ data/kinh-dich/mai-hoa-map.json (HEXKEY của tài liệu tham chiếu user cung cấp).
 */
export function queTheoKey(key: string): Que {
  const q = QUE_THEO_KEY.get(key);
  if (!q) throw new Error(`Không tìm thấy quẻ với mã: ${key}`);
  return q;
}

/** Mã Mai Hoa của một quẻ (thượng + hạ, từ 6 hào dưới lên) */
export function keyCuaQue(que: Que): string {
  const upper = bitsToNum(que.hao.slice(3));
  const lower = bitsToNum(que.hao.slice(0, 3));
  return `${upper}${lower}`;
}

const bitsToNum = (b: number[]): number => 8 - (b[0] * 4 + b[1] * 2 + b[2]);

export interface QueTu {
  so: number;
  /** Nguyên văn cổ 卦辞 */
  queTuHan: string;
  /** Bản dịch Việt THAM KHẢO (DICH-THAM-KHAO — chưa hiệu đính theo bản in) */
  queTu: string;
  /** Nguyên văn cổ 大象 */
  daiTuongHan: string;
  /** Bản dịch Việt THAM KHẢO */
  daiTuong: string;
  /** Chú dị bản của Wikisource (mẫu {{另|A|B}}: bản chính A, bản khác chép B) */
  ghiChu?: string[];
}

const QUE_TU_BY_SO = new Map(
  (queTuData.quẻ as QueTu[]).map((r) => [r.so, r])
);

/** Quẻ từ + đại tượng nguyên văn và bản dịch tham khảo của một quẻ */
export function queTuCua(que: Que): QueTu {
  const r = QUE_TU_BY_SO.get(que.so);
  if (!r) throw new Error(`Chưa có quẻ từ cho quẻ số ${que.so}`);
  return r;
}

export interface HaoTuLine {
  label: string;
  han: string;
  viet: string;
  /** Tiểu tượng 小象 nguyên văn cổ (Tượng truyện) */
  tieuTuong?: string;
  /** Dịch Việt THAM KHẢO (DICH-THAM-KHAO) của tiểu tượng */
  tieuTuongViet?: string;
  /** Chú dị bản của Wikisource cho hào từ / tiểu tượng */
  ghiChu?: string[];
}

const HAO_TU_BY_SO = new Map(
  (haoTuData.quẻ as Array<{ so: number; hao: HaoTuLine[] }>).map((r) => [r.so, r.hao])
);

/** Toàn bộ hào từ của một quẻ (theo thứ tự hào 1→6, quẻ 1/2 có thêm 用) */
export function haoTuCua(que: Que): HaoTuLine[] {
  const r = HAO_TU_BY_SO.get(que.so);
  if (!r) throw new Error(`Chưa có hào từ cho quẻ số ${que.so}`);
  return r;
}

/**
 * Hào từ tại một vị trí hào (1..6) — vị trí suy từ label:
 * 初 = 1, 上 = 6; chữ số Hán trong label (九五 → 5, 六二 → 2).
 */
export function haoTuTai(que: Que, viTri1to6: number): HaoTuLine {
  const SO_HAN: Record<string, number> = { 一: 1, 二: 2, 三: 3, 四: 4, 五: 5 };
  const tatCa = haoTuCua(que);
  const viTri = tatCa.find((h) => {
    if (/^初/.test(h.label)) return viTri1to6 === 1;
    if (/^上/.test(h.label)) return viTri1to6 === 6;
    // label giữa: [九|六] + [vị trí 二..五] — ký tự thứ 2 là vị trí hào
    return SO_HAN[h.label[1]] === viTri1to6;
  });
  if (!viTri) throw new Error(`Quẻ ${que.so} không có hào từ vị trí ${viTri1to6}`);
  return viTri;
}

/** Ký hiệu hào hiển thị: 1 = ⚊ (dương), 0 = ⚋ (âm), in từ DƯỚI LÊN */
export function kyHieuHao(hao: number[]): string {
  return hao.map((h) => (h === 1 ? '━━━' : '━ ━')).join('\n');
}

// ---------- Thập Dực (十翼) — data/kinh-dich/thap-duc.json ----------

/** Một đoạn Thập Dực: chữ Hán nguyên văn theo từng dòng Wikisource + dịch Việt tham khảo song song */
export interface DoanTruyen {
  tenTrang: string;
  revid: number;
  /** Mỗi phần tử = một dòng của bản Wikisource ('' = dấu ngăn tiểu mục) */
  han: string[];
  /** Chú dị bản của Wikisource đã tách khỏi nguyên văn */
  ghiChu: string[];
  /** Dịch Việt THAM KHẢO (DICH-THAM-KHAO) song song với `han`; rỗng = chưa dịch */
  viet: string[];
}

export interface ChuongTruyen extends DoanTruyen {
  /** Tên chương theo Wikisource (vd "第一章", "上篇") */
  ten: string;
}

export type IdTruyenDocLap = 'heTuThuong' | 'heTuHa' | 'tuQuai' | 'thuyetQuai' | 'tapQuai';

export const TEN_TRUYEN_DOC_LAP: Record<IdTruyenDocLap, string> = {
  heTuThuong: 'Hệ Từ thượng',
  heTuHa: 'Hệ Từ hạ',
  tuQuai: 'Tự Quái truyện',
  thuyetQuai: 'Thuyết Quái truyện',
  tapQuai: 'Tạp Quái truyện',
};

const THOAN_TRUYEN = thapDucData.thoanTruyen as Record<string, DoanTruyen>;
const VAN_NGON = thapDucData.vanNgon as Record<string, DoanTruyen>;
const TRUYEN_DOC_LAP = thapDucData.truyenDocLap as Record<IdTruyenDocLap, ChuongTruyen[]>;

/** Thoán truyện (彖曰) của một quẻ — nguyên văn + dịch tham khảo */
export function thoanTruyenCua(que: Que): DoanTruyen {
  const d = THOAN_TRUYEN[String(que.so)];
  if (!d) throw new Error(`Chưa có Thoán truyện cho quẻ số ${que.so}`);
  return d;
}

/** Văn ngôn (文言) — chỉ có ở quẻ 1 Càn và quẻ 2 Khôn */
export function vanNgonCua(que: Que): DoanTruyen | null {
  return VAN_NGON[String(que.so)] ?? null;
}

/** Toàn bộ chương của một truyện độc lập (Hệ Từ thượng/hạ, Tự Quái, Thuyết Quái, Tạp Quái) */
export function truyenDocLap(id: IdTruyenDocLap): ChuongTruyen[] {
  return TRUYEN_DOC_LAP[id] ?? [];
}

/** Nguồn của từng trang Wikisource đã trích (tên trang → revid + URL) */
export const NGUON_KINH_DICH = thapDucData.nguonTrang as Record<string, { revid: number; url: string }>;

/** Dị bản chữ giữa trang 周易/<quẻ> và trang tổng hợp 周易/彖 · 周易/文言 (hai bản hiệu đính trên Wikisource) */
export const DIBAN_THOAN_VAN_NGON = thapDucData.dibanThoanVanNgon as Array<{
  viTri: string;
  tuTrangQue: string;
  tuTrangTongHop: string;
}>;

export interface TuLieuQue {
  que: Que;
  queTu: QueTu;
  hao: HaoTuLine[];
  thoan: DoanTruyen;
  /** Văn ngôn — chỉ có ở quẻ 1 và 2 */
  vanNgon: DoanTruyen | null;
  /** Trang Wikisource 周易/<quẻ> đã trích (revid + url) */
  nguon: { trang: string; revid: number; url: string };
}

/** Tư liệu đầy đủ của một quẻ theo số Văn Vương: quẻ từ, đại tượng, hào từ + tiểu tượng, thoán, văn ngôn */
export function tuLieuQue(so: number): TuLieuQue {
  const que = queTheoSo(so);
  const thoan = thoanTruyenCua(que);
  // tên trang lấy từ chính thoán truyện: 2 trang Wikisource dùng chữ giản thể (周易/无妄, 周易/恒)
  const n = NGUON_KINH_DICH[thoan.tenTrang];
  if (!n) throw new Error(`Chưa có nguồn Wikisource cho quẻ số ${so} (${thoan.tenTrang})`);
  return {
    que,
    queTu: queTuCua(que),
    hao: haoTuCua(que),
    thoan,
    vanNgon: vanNgonCua(que),
    nguon: { trang: thoan.tenTrang, revid: n.revid, url: n.url },
  };
}
