/**
 * LUẬN GIẢI TỬ VI (đợt 7) — các phần CHƯA dùng của 《紫微斗數全書》: 卷一 十二宫诸星得地合格诀/失陷破格诀,
 * 得地富贵论/失陷贫贱论, 定富局/定贵局/定贫贱局/定杂局, 论…格, 论人…/定富贵贫贱十等论, 斗数骨髓赋/女命骨髓赋;
 * 卷三 论立命行限宫歌 (câu ngũ hành), 论太岁小限星辰庙陷遇十二宫中吉凶, 论诸星同垣.
 *
 * Engine KHÔNG tự đọc câu Hán: chỉ tra `phanTich` mà generator (scripts/tu-vi-luan-dot7-phan-tich.py) đã
 * phân tích sẵn trong data/tu-vi/luan-giai-dot7.json (khoá sao / can / chi / phần còn lại của mỗi câu luật),
 * rồi điền tham số vào mẫu chuDe (mauChuDe) và đối chiếu sự có mặt của sao / can năm sinh / độ sáng thực tế
 * của cung — không suy diễn gì thêm.
 *
 * Bản này là port NGUYÊN VĂN của oracle `scripts/tu-vi-luan-dot7-oracle.py` (đặc tả chuẩn, 28/12/2026):
 * trên cùng một lá số + cacNam, buildLuanDot7 phải cho kết quả trùng khớp tuyệt đối với chay() của oracle
 * (id, chuDe, từng dòng dieuKien, trangThai, thứ tự phần tử). Mọi hàm thuần — không dùng Date, không gọi
 * API Node, không đọc file lúc chạy; chạy lại trên cùng đầu vào cho cùng kết quả.
 *
 * Đợt 8 (28/12/2026): thêm bảng luật điều kiện do người lập — `phanTich.luat` của từng câu 论诸星同垣
 * (oracle mục H): đánh giá từng điều kiện tại cung (luật cung), tại mỗi cung coi như đại hạn (luật hạn),
 * hay theo từng năm có ngữ cảnh lưu niên `luuTheoNam` (luật lưu); kết quả thêm toHopLuat / hanLuat /
 * luuLuat / demLuat, và thamKhaoSao in nhãn riêng cho câu có luật. Thêm 8 cách 定杂局 (cachHanRule,
 * oracle mục I) đánh giá tại TỪNG đại hạn → cachHan.
 */
import type { CungTuVi, DaiHan, LaSoTuVi, LoaiHoa, LuuNienTuViKetQua, SaoTatCa } from '../tu-vi/types';
import dot7Json from '../../data/tu-vi/luan-giai-dot7.json';
import { hanhSinhRa } from './can-chi';
import { chiGioCuaGio } from './luan-giai-tu-vi-dot8-dao';
import {
  cacHanhCuaSao,
  chiGiaiDoanTheoHanh,
  chiLucHop,
  ngayHayDem,
  trietLoKhongVongTheoCan,
  tuanKhongCua,
  vongNapAmNamSinh,
} from '../tu-vi/dinh-nghia-dot9';

// ==================== KIỂU DATA (data/tu-vi/luan-giai-dot7.json — engine chỉ đọc) ====================

type NhomDot7 = 'G.menhChiDat' | 'G.menhChiDot' | 'G.menhSaoChi' | 'G.namChi' | 'G.cach' | 'G.thamKhao' | 'G.luanNguoi' | 'G.toHop';

/** Một vế câu luật đã được generator phân tích (khoá sao/can/chi là chữ Hán của 《全書》) */
interface VeDot7 {
  nguyenVan: string;
  sao: string[];
  can: string[];
  canChiNam: string[];
  chi: string[];
  conLai: string;
  toi: string | string[];
  chiKeThua?: boolean;
  saoKeThua?: boolean;
  nhieuChi?: boolean;
  viTri?: string;
  nguHanh?: string | null;
  quai?: string[];
}

interface PhanTichDot7 {
  ve?: VeDot7[];
  cat?: VeDot7;
  hung?: VeDot7;
  khangDinh?: string;
  ketHung?: string;
  sao?: string[];
  loai?: 'cau' | 'doSang' | 'tieuDe';
  cau?: string;
  chu?: string;
  /** chỉ loại 'cau': từng cụm tên sao theo thứ tự câu, mỗi cụm = các khoá "một trong" */
  token?: string[][];
  can?: string[];
  chi?: string[];
  conLai?: string;
  donGian?: boolean;
  /** đợt 8 — bảng luật điều kiện do người lập (oracle mục H); có `nd` → câu không dò */
  luat?: LuatPhanTich;
}

interface DoanDot7 {
  nhom: NhomDot7;
  ten?: string;
  tenMuc: string;
  tenMucViet: string;
  chiNhom?: string[];
  khoi?: number;
  tenKhoi?: string;
  tenKhoiViet?: string;
  tenViet?: string;
  loaiCach?: string;
  dinhNghia?: string;
  nguonTrich: string;
  dong: number;
  sha256: string;
  raw: string;
  trich: string;
  dich: string;
  dichGhiChu?: string;
  ghiChu?: string;
  phanTich: PhanTichDot7;
}

interface CachRule {
  id: string;
  tenViet?: string;
  cung?: string[];
  /** đợt 9: điều kiện dùng đúng các loại của bảng luật (dg) — đủ mọi predicate: khongVong, lucHop, laCung, vongNapAm… */
  dk?: DkLuat[];
  them?: string;
  khongKiem?: string[];
  /** đợt 9 — biến thể của cách (mức độ theo can năm, thêm sao…): kiểm tại cung KHỚP đầu tiên và in kèm, không làm đổi trạng thái khớp */
  bt?: Array<{ moTa: string; dk?: DkLuat[] }>;
  /** đợt 9 — ghi chú cách đọc / biến thể các nguồn */
  ghiChu?: string;
  /** đợt 9 — bằng chứng cấu trúc sao của cách đọc lại / của cách không dò (chỉ để test kiểm chứng) */
  chungMinh?: ChungMinh[];
  /** có trường này → cách KHÔNG dò được, ghi lý do */
  khongDo?: string;
}

/** Đợt 8 — rule của 8 cách 定杂局 (cachHanRule): `dk` dùng đúng các loại điều kiện của bảng luật (mục H) + loại riêng hanSauTuoi */
interface CachHanRuleData {
  id: string;
  tenViet?: string;
  dk?: DkLuat[];
  them?: string;
  /** có trường này → cách KHÔNG dò được, ghi lý do */
  khongDo?: string;
}

// ── đợt 8: bảng luật điều kiện của 论诸星同垣 (phanTich.luat) ──

/** Các loại điều kiện `k` của bảng luật (đủ mọi loại oracle mục H nhận diện) */
type KieuDkLuat =
  | 'trong'
  | 'tup'
  | 'doi'
  | 'ke'
  | 'donThu'
  | 'giap'
  | 'chi'
  | 'doSang'
  | 'laThan'
  | 'motNhom'
  | 'loaiSao'
  | 'khong'
  | 'tatCa'
  | 'batKy'
  | 'can'
  | 'chiNamSinh'
  | 'chiGioSinh'
  | 'khongVong'
  | 'ngayDem'
  | 'vongNapAm'
  | 'lucHop'
  | 'laCung'
  | 'saoSinhNapAm'
  | 'saoGiaiDoan'
  | 'saoChiVi'
  | 'gioiTinh'
  | 'chiVi'
  | 'vong'
  | 'taiCung'
  | 'taiLoai'
  | 'luuVong'
  | 'luuDieu'
  | 'luuHoa'
  | 'laLuuCung'
  | 'hanTaiGoc'
  | 'tieuHanTaiGoc'
  // đợt 8 — loại riêng của cách đại hạn (cachHanRule, oracle mục I)
  | 'hanSauTuoi';

/** Một điều kiện của bảng luật: `k` chọn nhánh, các trường kèm theo tuỳ nhánh (oracle `dg` tra thẳng) */
interface DkLuat {
  k: KieuDkLuat;
  /** danh phẳng tên engine; chỉ k = 'giap' có dạng nhóm các tên "một trong" */
  sao?: string[] | string[][];
  tatCa?: boolean;
  toiThieu?: number;
  /** điều kiện con của khong/tatCa/batKy */
  ds?: DkLuat[];
  /** nhãn từng nhánh của tatCa/batKy */
  nhan?: string[];
  chi?: string[];
  muc?: string[];
  /** can nêu bằng tên Việt ('Giáp'…), so với can sinh của lá số */
  can?: string[];
  g?: 'nam' | 'nu';
  /** khóa của loaiSao (cat, sat4, sat6, hoaCat, hoaKy, hung, chinhTinh, catPhu); với khongVong: triet | tuan | caHai; với ngayDem: ngay | dem */
  loai?: string;
  vi?: 'trong' | 'tup' | 'doi' | 'ke';
  /** khóa của vongViet (vòng 12 cung trên cung đang xét) */
  vong?: string;
  /** tên trong vòng (k = 'vong': danh sách) hay tên lưu diệu/thái tuế/lưu cung (luật lưu: một chuỗi) */
  ten?: string | string[];
  hoa?: LoaiHoa;
  /** cung đích danh của taiCung/taiLoai (một chuỗi); laCung: các cung mà cung đang xét phải thuộc (mảng) */
  cung?: string | string[];
  /** chỉ k = 'saoGiaiDoan': tên giai đoạn (Trường Sinh · Mộc Dục · … · Mộ · Tuyệt · …) của NGŨ HÀNH CỦA SAO */
  giaiDoan?: string;
  /** chỉ k = 'saoChiVi': nếu có, cung của sao phải là cung 空亡 (triet | tuan | caHai — cùng nghĩa khoá loai của khongVong) */
  khongVong?: string;
  /** chỉ k = 'hanSauTuoi': tuổi n — đại hạn có năm SAU tuổi n (tuoiKetThuc > n) */
  tuoi?: number;
  /** chú của sách gắn với điều kiện — oracle bỏ qua, không kiểm */
  chu?: boolean;
}

/** Bảng luật của một câu: `nd` có → câu không dò; `vong` có → câu nhiều vế (dk mức luật chỉ để kiểm phủ) */
interface LuatPhanTich {
  cung?: string[]; // cung áp dụng; ['MỌI'] = mọi cung
  nguCanh?: string | null; // null/thiếu → luật cung; 'han' → luật hạn; 'luu' → luật lưu
  dk?: DkLuat[];
  bt?: Array<{ moTa: string; dk?: DkLuat[] }>; // biến thể: kiểm và in kèm, không làm đổi trạng thái khớp
  kl: string; // các kết luận cách nhau '|'
  ghiChu?: string;
  nd?: string; // có → câu không dò, kèm lý do
  /** đợt 9 — bằng chứng CẤU TRÚC SAO của câu không dò / của cách đọc lại; test dựng 12 bộ sắp xếp chính tinh kiểm lại từng mục */
  chungMinh?: ChungMinh[];
  vong?: Array<{ kl: string[]; dk?: DkLuat[]; nhan?: string; klChu?: boolean }>; // klChu: kết luận lấy từ CHÚ của sách (không nằm trong câu)
}

/**
 * Một khẳng định về cách 14 chính tinh sắp xếp (đợt 9) — engine KHÔNG dùng để đánh giá, chỉ để test kiểm chứng:
 *  · khongDongCung: các sao `a` (đủ tất cả; aTatCa=false → bất kỳ sao nào) không bao giờ cùng cung với sao nào của `b`
 *  · khongTuChinh: như trên nhưng tính cả tam hợp và đối cung
 *  · khongCoChi: các sao `a` (đủ tất cả, cùng cung) không bao giờ ở các chi `chi`
 *  · luonQuanHe: mỗi khi các sao `a` (đủ tất cả) cùng ở một cung có chi thuộc `chi` (rỗng = mọi chi), MỖI sao của `b` luôn ở quan hệ `quanHe`
 *  · khongDongCungCan: hai nhóm sao an theo can năm sinh không bao giờ cùng cung (kiểm trên 10 can)
 *  · gioLuon: mỗi khi giờ sinh thuộc `gio`, các sao `a` luôn cùng một cung
 *  · luonCoLoaiTheoCan: với mọi can năm sinh (10 can), cung có chi thuộc `chi` chứa đủ các sao `a` luôn có sao loại `loaiSao` ở tam phương tứ chính
 *  · khongKhe: không bao giờ có sao nào của `a` ở cung kề (ngay trước / ngay sau) cung có sao nào của `b`
 *  · khongCungTup: không cung nào có đồng thời (một sao của) `a` và `b` trong tam phương tứ chính của chính nó
 *  · khongGiap: không cung nào [có sao `b`, nếu nêu] được hai sao của `a` (mỗi bên một) giáp ở hai cung kề
 *  · vongThaiTueKhoangCach: trong vòng Thái Tuế của mọi năm lưu, sao `b` luôn cách sao `a` đúng `khoangCach` cung (theo chiều thuận)
 * (luonQuanHe.quanHe = 'sauMotCung': b luôn ở cung NGAY SAU cung của a, theo chiều thuận)
 */
export interface ChungMinh {
  loai: 'khongDongCung' | 'khongTuChinh' | 'khongCoChi' | 'luonQuanHe' | 'khongDongCungCan' | 'gioLuon' | 'luonCoLoaiTheoCan' | 'khongKhe' | 'khongCungTup' | 'khongGiap' | 'vongThaiTueKhoangCach';
  a: string[];
  /** luonCoLoaiTheoCan: khóa loaiSao (cat, catPhu…) luôn có ở tứ chính của cung có chi thuộc `chi` VÀ chứa đủ các sao `a`, với mọi can năm sinh */
  loaiSao?: string;
  b?: string[];
  aTatCa?: boolean;
  chi?: string[];
  quanHe?: 'cungCung' | 'tamHop' | 'doi' | 'tuChinh' | 'sauMotCung';
  gio?: string[];
  khoangCach?: number;
}

interface DataDot7 {
  mauChuDe: Record<string, string>;
  khoiViet: Record<string, string>;
  khoiNeo: Record<string, string[]>;
  /** đợt 8 — nhóm sao của bảng luật ('cat', 'sat4', 'sat6', 'hoaKy', 'hung', 'hoaCat', 'chinhTinh'=[]) */
  loaiSao: Record<string, string[]>;
  /** nhãn tiếng Việt của nhóm sao ('cat' → 'cát tinh' …) */
  loaiSaoViet: Record<string, string>;
  /** nhãn tiếng Việt của các vòng 12 cung dùng trong bảng luật ('truongSinh' → 'Trường Sinh' …) */
  vongViet: Record<string, string>;
  anhXaSao: Record<string, string[]>; // khoá Hán → [tên engine] ('魁钺' → ['Thiên Khôi','Thiên Việt']; '斗君','岁君' → [])
  anhXaHoa: Record<string, string>; // 'Lộc' → '化禄' …
  anhXaChi: Record<string, string>; // 'Tý' → '子' …
  anhXaCan: Record<string, string>; // 'Giáp' → '甲' …
  cachRule: Record<string, CachRule>; // thứ tự chèn = thứ tự file
  /** đợt 8 — 8 cách 定杂局 đánh giá tại từng đại hạn (mục I), thứ tự chèn = thứ tự file */
  cachHanRule: Record<string, CachHanRuleData>;
  doan: Record<string, DoanDot7>; // 539 đoạn, thứ tự chèn = thứ tự file
}

// ==================== API CÔNG KHAI ====================

export type TrangThaiDot7 = 'khớp' | 'không khớp' | 'không dò';

/** Đoạn đợt 7 ở dạng "gốc": chỉ id + chủ đề + diễn giải điều kiện. Id này tra vanBan/trich/nguon trong data. */
export interface DoanGocDot7 {
  id: string;
  nhom: string;
  chuDe: string;
  dieuKien?: string[];
  trangThai?: TrangThaiDot7;
  /** đợt 8 — chỉ ở đoạn khớp của bảng luật: kết luận '|' và các biến thể kèm theo (dung null = biến thể không có điều kiện) */
  ketLuan?: string;
  bienThe?: Array<{ moTa: string; dung: boolean | null; ketQua: string[] }>;
  ghiChu?: string;
}

export interface MucSaoDot7 {
  tenKhoi: string;
  tenKhoiViet: string;
  mucViet: string;
  neoPresent: string[];
  doan: DoanGocDot7[];
}

/** Đếm của bảng luật đợt 8: số lần kiểm / số lần khớp của từng loại luật */
export interface DemLuatDot8 {
  kiem: number;
  khop: number;
  hanKiem: number;
  hanKhop: number;
  luuKiem: number;
  luuKhop: number;
}

/** 8 cách 定杂局 của MỘT đại hạn — đúng các trường đại hạn của lá số + đoạn của từng cách (đợt 8, mục I) */
export interface CachHanDot7 {
  chiSo: number;
  tenCung: string;
  chiCung: string;
  tuoiBatDau: number;
  tuoiKetThuc: number;
  namBatDau: number;
  namKetThuc: number;
  doan: DoanGocDot7[];
}

export interface KetQuaLuanDot7 {
  /** Mệnh theo chi: 1 đoạn "được đất" + các đoạn "mất đất" của chi Mệnh */
  menhChi: DoanGocDot7[];
  /** theo tenCung — chỉ cung có vế áp được (được đất / mất đất) */
  saoOChi: Record<string, DoanGocDot7[]>;
  /** theo tenCung — chỉ cung ghép được câu "đơn giản" của 论诸星同垣 */
  toHop: Record<string, DoanGocDot7[]>;
  /** 55 đoạn: 31 cách dò được (+ 7 bài thơ minh họa) + 17 cách không dò */
  cachCuc: DoanGocDot7[];
  /** 1 câu ngũ hành + phú theo giới (84 nam / 17 nữ) + 23 đoạn 论人… + 10 đoạn thập đẳng luận */
  thamKhao: DoanGocDot7[];
  /** theo năm (key = String(năm)) — 3 khối của chi Thái Tuế */
  nam: Record<string, DoanGocDot7[]>;
  /** toàn mục 论诸星同垣 của mọi mục sao có neo trong lá số */
  thamKhaoSao: MucSaoDot7[];
  // ── đợt 8 — bảng luật 论诸星同垣 (chỉ đoạn khớp) ──
  /** luật cung: theo tenCung */
  toHopLuat: Record<string, DoanGocDot7[]>;
  /** luật hạn: theo tenCung của đại hạn (mỗi cung coi như một đại hạn) */
  hanLuat: Record<string, DoanGocDot7[]>;
  /** luật lưu: theo năm (String(năm)) rồi theo tenCung */
  luuLuat: Record<string, Record<string, DoanGocDot7[]>>;
  /** số lần kiểm / số lần khớp của ba loại luật */
  demLuat: DemLuatDot8;
  /** đợt 8 — 8 cách 定杂局 đánh giá tại TỪNG đại hạn, đúng thứ tự lsv.daiHan */
  cachHan: CachHanDot7[];
}

// ==================== DỮ LIỆU (import tĩnh, cast qua unknown đúng MỘT lần) ====================

const D = dot7Json as unknown as DataDot7;
const DOAN = D.doan;
const CHI = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi'];
const CAN_VI = Object.keys(D.anhXaCan); // Giáp…Quý (thứ tự giữ nguyên của JSON)
const CAN_VIET = daoRecord(D.anhXaCan); // 甲 → Giáp
const CHI_HAN = D.anhXaChi; // Tý → 子
const CHI_VIET = daoRecord(D.anhXaChi); // 子 → Tý
const HOA_THEO_KHOA = { ...D.anhXaHoa }; // Lộc → 化禄
const KHOA_THEO_HOA = daoRecord(D.anhXaHoa); // 化禄 → Lộc
const LUC_SAT = ['擎羊', '陀罗', '火星', '铃星', '地劫', '天空'];
const NGU_HANH_HAN: Record<string, string> = { Kim: '金', Mộc: '木', Thủy: '水', Hỏa: '火', Thổ: '土' };
const NGU_HANH_VIET = daoRecord(NGU_HANH_HAN); // 金 → Kim

/** Đảo Record<k, v> → Record<v, k> (giống `{v: k for k, v …}` của Python — khoá sau đè khoá trước) */
function daoRecord(rc: Record<string, string>): Record<string, string> {
  const kq: Record<string, string> = {};
  for (const [k, v] of Object.entries(rc)) kq[v] = k;
  return kq;
}

/** `list(dict.fromkeys(xs))` của Python: bỏ phần tử trùng, giữ lần xuất hiện đầu */
function duyNhat(xs: string[]): string[] {
  return [...new Set(xs)];
}

/** Số dư dương kiểu Python (JS % ra số âm với số bị chia âm) */
function duDuong(n: number, m: number): number {
  return ((n % m) + m) % m;
}

/**
 * `sao` của điều kiện (cách cục lẫn DkLuat của bảng luật) có hai dạng: k ≠ 'giap' → danh phẳng tên engine;
 * k = 'giap' → các nhóm tên "một trong" (Python truy thẳng d['sao'], TS tách đúng dạng để không cần cast).
 */
function saoDkPhang(d: { sao?: string[] | string[][] }): string[] {
  const kq: string[] = [];
  const sao = d.sao;
  if (sao === undefined) return kq;
  for (const x of sao) if (typeof x === 'string') kq.push(x);
  return kq;
}

/** Dạng nhóm của `sao` điều kiện (chỉ k = 'giap' có nhóm) */
function saoDkNhom(d: { sao?: string[] | string[][] }): string[][] {
  const kq: string[][] = [];
  const sao = d.sao;
  if (sao === undefined) return kq;
  for (const x of sao) if (Array.isArray(x)) kq.push(x);
  return kq;
}

// ==================== BO ĐẾM — mọi phép tra của đợt 7, hàm thuần theo lá số ====================

/** Các dạng một khoá chỉ tới: loai 'ten' = tên sao, 'hoa' = sao mang hóa */
interface DangKhoa {
  nhan: string;
  loai: 'ten' | 'hoa';
  giaTri: string;
}

class BoDem {
  lsv: LaSoTuVi;
  cung: CungTuVi[];
  theoChi: Record<string, CungTuVi>;
  canSinh: string;
  canHan: string;
  chiHanSinh: string;
  menh: CungTuVi;
  /** Thân cung (next(…, None) của oracle — có thể không có) */
  than: CungTuVi | null;
  laNu: boolean;
  /** Ngũ hành của cục (NGU_HANH_HAN.get(…) — không nhận diện được → null) */
  nguHanhCuc: string | null;

  constructor(lsv: LaSoTuVi) {
    this.lsv = lsv;
    this.cung = lsv.cung12;
    this.theoChi = {};
    for (const c of lsv.cung12) this.theoChi[c.chi] = c;
    const [canSinh, chiSinh] = lsv.namCanChi.split(' ');
    this.canSinh = canSinh;
    this.canHan = D.anhXaCan[canSinh];
    this.chiHanSinh = CHI_HAN[chiSinh];
    const menh = this.cung.find(c => c.tenCung === 'Mệnh');
    if (menh === undefined) throw new Error('lá số không có cung Mệnh');
    this.menh = menh;
    this.than = this.cung.find(c => c.cuThan) ?? null;
    this.laNu = lsv.input.gender === 'nu';
    this.nguHanhCuc = NGU_HANH_HAN[lsv.cuc.ten.split(' ')[0]] ?? null;
  }

  /** Tam phương tứ chính: cung đó, hai cung tam hợp, cung đối — đúng thứ tự ấy. */
  tph(cung: CungTuVi): CungTuVi[] {
    const i = CHI.indexOf(cung.chi);
    return [0, 4, 8, 6].map(k => this.theoChi[CHI[(i + k) % 12]]);
  }

  /** Hai cung kề trái/phải */
  ke(cung: CungTuVi): CungTuVi[] {
    const i = CHI.indexOf(cung.chi);
    return [this.theoChi[CHI[duDuong(i - 1, 12)]], this.theoChi[CHI[duDuong(i + 1, 12)]]];
  }

  /** Cung đối xung */
  doi(cung: CungTuVi): CungTuVi {
    return this.theoChi[CHI[(CHI.indexOf(cung.chi) + 6) % 12]];
  }

  /** Các dạng một khoá chỉ tới: (nhãn, loai, gia_tri) — loai 'ten' = tên sao, 'hoa' = sao mang hóa. */
  dangKhoa(khoa: string): DangKhoa[] {
    if (Object.prototype.hasOwnProperty.call(KHOA_THEO_HOA, khoa)) {
      return [{ nhan: `Hóa ${KHOA_THEO_HOA[khoa]}`, loai: 'hoa', giaTri: KHOA_THEO_HOA[khoa] }];
    }
    if (khoa === '禄') {
      return [
        { nhan: 'Lộc Tồn', loai: 'ten', giaTri: 'Lộc Tồn' },
        { nhan: 'Hóa Lộc', loai: 'hoa', giaTri: 'Lộc' },
      ];
    }
    if (khoa === '魁钺') {
      return [
        { nhan: 'Thiên Khôi', loai: 'ten', giaTri: 'Thiên Khôi' },
        { nhan: 'Thiên Việt', loai: 'ten', giaTri: 'Thiên Việt' },
      ];
    }
    if (khoa === '诸杀') {
      return LUC_SAT.map(k => ({ nhan: D.anhXaSao[k][0], loai: 'ten' as const, giaTri: D.anhXaSao[k][0] }));
    }
    return (D.anhXaSao[khoa] ?? [khoa]).map(t => ({ nhan: t, loai: 'ten' as const, giaTri: t }));
  }

  /** Nhãn hiển thị của khoá, các dạng nối bằng ', ' */
  tenKhoa(khoa: string): string {
    return this.dangKhoa(khoa)
      .map(x => x.nhan)
      .join(', ');
  }

  /** Tên hiển thị của các sao ở `cung` khớp khoá (Hóa X kèm tên sao mang hóa), theo thứ tự dangKhoa. */
  saoKhop(khoa: string, cung: { saoTatCa: SaoTatCa[] }): string[] {
    const kq: string[] = [];
    for (const { loai, giaTri } of this.dangKhoa(khoa)) {
      for (const s of cung.saoTatCa) {
        if (loai === 'hoa' && s.hoa === giaTri) kq.push(`Hóa ${giaTri} (${s.ten})`);
        else if (loai === 'ten' && s.ten === giaTri) kq.push(s.ten);
      }
    }
    return kq;
  }

  /**
   * Tên hiển thị của sao ở `cung` khớp TÊN ENGINE của luật cách cục ('Vũ Khúc', 'Hóa Quyền') —
   * so thẳng tên, không qua khoá Hán (khoá '魁钺' gộp Khôi+Việt nên tra qua khoá sẽ khớp sai).
   */
  khopTen(ten: string, cung: { saoTatCa: SaoTatCa[] }): string[] {
    if (ten.startsWith('Hóa ')) {
      const gt = ten.slice(ten.indexOf(' ') + 1);
      return cung.saoTatCa.filter(s => s.hoa === gt).map(s => `Hóa ${gt} (${s.ten})`);
    }
    return cung.saoTatCa.filter(s => s.ten === ten).map(s => s.ten);
  }

  /** Mỗi dạng của khoá: 'Nhãn: ở Mệnh' / 'tam phương tứ chính (X)' / 'ngoài tam phương tứ chính (X)' / 'không có trong lá số'. */
  viTriKhoa(khoa: string, goc: CungTuVi): string[] {
    const khung = new Set(this.tph(goc).slice(1).map(c => c.chi));
    const kq: string[] = [];
    for (const { nhan, loai, giaTri } of this.dangKhoa(khoa)) {
      let tim: { ten: string; cung: CungTuVi } | null = null;
      for (const c of this.cung) {
        for (const s of c.saoTatCa) {
          if ((loai === 'hoa' && s.hoa === giaTri) || (loai === 'ten' && s.ten === giaTri)) {
            tim = { ten: loai === 'hoa' ? `Hóa ${giaTri} (${s.ten})` : s.ten, cung: c };
            break;
          }
        }
        if (tim !== null) break;
      }
      if (tim === null) kq.push(`${nhan}: không có trong lá số`);
      else if (tim.cung.chi === goc.chi) kq.push(`${tim.ten}: ở ${goc.tenCung}`);
      else if (khung.has(tim.cung.chi)) kq.push(`${tim.ten}: tam phương tứ chính (${tim.cung.tenCung})`);
      else kq.push(`${tim.ten}: ngoài tam phương tứ chính (${tim.cung.tenCung})`);
    }
    return kq;
  }

  /** (chuỗi mô tả, khớp hay không) cho vế nêu can / can-chi năm sinh; vế không nêu can → (null, true). */
  canText(v: VeDot7): [string | null, boolean] {
    if (v.canChiNam.length > 0) {
      const dung = v.canChiNam[0] === this.canHan + this.chiHanSinh;
      return [
        `can chi năm sinh nhắc: ${v.canChiNam[0]} — lá số ${this.lsv.namCanChi} (${dung ? 'khớp' : 'không khớp'})`,
        dung,
      ];
    }
    if (v.can.length > 0) {
      const dung = v.can.includes(this.canHan);
      return [
        `can năm sinh nhắc: ${v.can.map(c => CAN_VIET[c]).join(', ')} — lá số ${this.canSinh} (${dung ? 'khớp' : 'không khớp'})`,
        dung,
      ];
    }
    return [null, true];
  }

  /** (danh sách tên có mặt, chuỗi thiếu) của một vế "sao + chi" tại `cung`. */
  veSao(v: VeDot7, cung: { saoTatCa: SaoTatCa[] }): [string[], string[]] {
    const co: string[] = [];
    for (const kk of v.sao) for (const t of this.saoKhop(kk, cung)) co.push(t);
    const thieu = v.sao.filter(kk => this.saoKhop(kk, cung).length === 0).map(kk => this.tenKhoa(kk));
    return [duyNhat(co), thieu];
  }

  /** Điền tham số vào mẫu chuDe; thiếu tham số hoặc còn sót {…} → throw, không bỏ lặng lẽ. */
  dien(mau: string, tham: Record<string, string | number>): string {
    const s = D.mauChuDe[mau];
    const conThieu = (s.match(/\{([a-zA-Z0-9]+)\}/g) ?? [])
      .map(k => k.slice(1, -1))
      .filter(p => !Object.prototype.hasOwnProperty.call(tham, p));
    if (conThieu.length > 0) throw new Error(`mauChuDe ${mau} thiếu tham số: ${conThieu.join(', ')}`);
    const kq = s.replace(/\{([a-zA-Z0-9]+)\}/g, (toanBo: string, p: string) => String(tham[p]));
    if (/\{[a-zA-Z0-9]+\}/.test(kq)) throw new Error(`mauChuDe ${mau} còn sót {…} sau khi điền: ${kq}`);
    return kq;
  }

  /** Đoạn dạng "gốc": id + nhom + chuDe (+ dieuKien / trangThai khi khác None — không có key thì bỏ trống). */
  doan(id: string, chuDe: string, dieuKien?: string[], trangThai?: TrangThaiDot7): DoanGocDot7 {
    const d = DOAN[id];
    const kq: DoanGocDot7 = { id, nhom: d.nhom, chuDe };
    if (dieuKien !== undefined) kq.dieuKien = dieuKien;
    if (trangThai !== undefined) kq.trangThai = trangThai;
    return kq;
  }
}

// ═══════════ A. Mệnh theo chi ═══════════

function menhChi(b: BoDem): DoanGocDot7[] {
  const kq: DoanGocDot7[] = [];
  const idDd = `dd_${CHI_HAN[b.menh.chi]}`;
  const cacIdMau: Array<[string, string]> = [[idDd, 'menhChiDat']];
  for (const i of Object.keys(DOAN).sort()) {
    if (i.startsWith('sp_') && (DOAN[i].chiNhom ?? []).includes(CHI_HAN[b.menh.chi])) cacIdMau.push([i, 'menhChiDot']);
  }
  for (const [id, mau] of cacIdMau) {
    const dk: string[] = [];
    for (const v of DOAN[id].phanTich.ve ?? []) {
      const phan = v.sao.flatMap(k => b.viTriKhoa(k, b.menh));
      const [can] = b.canText(v);
      if (can) phan.push(can);
      if (phan.length > 0) dk.push(`「${v.nguyenVan}」 ${phan.join(' · ')}`);
    }
    kq.push(b.doan(id, b.dien(mau, { chi: b.menh.chi }), dk));
  }
  return kq;
}

// ═══════════ B. Sao ở chi (mọi cung) ═══════════

function saoOChi(b: BoDem): Record<string, DoanGocDot7[]> {
  const kq: Record<string, DoanGocDot7[]> = {};
  for (const c of b.cung) {
    const ds: DoanGocDot7[] = [];
    for (const id of Object.keys(DOAN)
      .filter(i => DOAN[i].nhom === 'G.menhSaoChi')
      .sort()) {
      const dong: string[] = [];
      const tenAp: string[] = [];
      for (const v of DOAN[id].phanTich.ve ?? []) {
        if (v.sao.length === 0 || v.chi.length === 0 || !v.chi.includes(CHI_HAN[c.chi])) continue;
        const [co, thieu] = b.veSao(v, c);
        if (co.length === 0) continue;
        tenAp.push(...co);
        let text = `「${v.nguyenVan}」 chi ${v.chi.map(x => CHI_VIET[x]).join(', ')}: cung có ${co.join(', ')}`;
        if (thieu.length > 0) text += ` [cung thiếu: ${thieu.join(', ')}]`;
        if (v.nhieuChi) text += ' [câu nêu nhiều chi trong một vế]';
        if (v.chiKeThua || v.saoKeThua) text += ' [vế kế thừa chi/sao của vế trước]';
        dong.push(text);
      }
      if (dong.length > 0) {
        ds.push(
          b.doan(
            id,
            b.dien('saoOChi', {
              sao: duyNhat(tenAp).join(', '),
              chi: c.chi,
              cung: c.tenCung,
              muc: DOAN[id].tenMucViet,
            }),
            dong,
            'khớp'
          )
        );
      }
    }
    if (ds.length > 0) kq[c.tenCung] = ds;
  }
  return kq;
}

// ═══════════ C. Lưu niên theo chi năm ═══════════

function canChiNam(nam: number): string {
  const lech = nam - 1984;
  return `${CAN_VI[duDuong(lech, 10)]} ${CHI[duDuong(lech, 12)]}`;
}

function namTheoChi(b: BoDem, nam: number): DoanGocDot7[] {
  const canChi = canChiNam(nam);
  const cung = b.theoChi[canChi.split(' ')[1]];
  const tuoi = nam - b.lsv.namAmSinh + 1;
  const kq: DoanGocDot7[] = [];
  for (const k of [1, 2, 3]) {
    const id = `tn_${CHI_HAN[cung.chi]}_${k}`;
    const p = DOAN[id].phanTich;
    const dk: string[] = [];
    if (p.ve !== undefined) {
      for (const v of p.ve) {
        const [can, canOk] = b.canText(v);
        if (v.sao.length === 0 && can === null) {
          dk.push(`「${v.nguyenVan}」 vế kết luận, không nêu sao/can`);
          continue;
        }
        let khop: boolean;
        let text: string;
        if (v.sao.length > 0) {
          const [co, thieu] = b.veSao(v, cung);
          khop = co.length > 0 && canOk;
          text = `「${v.nguyenVan}」 ${
            co.length > 0 ? `cung năm có ${co.join(', ')}` : `cung năm không có ${v.sao.map(kk => b.tenKhoa(kk)).join(', ')}`
          }`;
          if (co.length > 0 && thieu.length > 0) text += ` [cung năm thiếu: ${thieu.join(', ')}]`;
        } else {
          khop = canOk;
          text = `「${v.nguyenVan}」 vế không nêu sao`;
        }
        dk.push(`${text}${can ? ` · ${can}` : ''} → ${khop ? 'khớp' : 'không khớp'}`);
      }
    } else {
      const cacDanhSach: Array<[string, VeDot7]> = [];
      if (p.cat !== undefined) cacDanhSach.push(['danh sách cát', p.cat]);
      if (p.hung !== undefined) cacDanhSach.push(['danh sách hung', p.hung]);
      for (const [nhan, nhom] of cacDanhSach) {
        const co: string[] = [];
        for (const kk of nhom.sao) for (const t of b.saoKhop(kk, cung)) co.push(t);
        dk.push(`${nhan}: ${co.length > 0 ? `cung năm có ${duyNhat(co).join(', ')}` : 'cung năm không có sao nào trong danh sách'}`);
      }
    }
    kq.push(
      b.doan(
        id,
        b.dien('namChi', {
          nam,
          canChi,
          tuoi,
          chi: cung.chi,
          cung: cung.tenCung,
          khoi: D.khoiViet[String(k)],
        }),
        dk,
        p.ve !== undefined ? (dk.some(x => x.endsWith('→ khớp')) ? 'khớp' : 'không khớp') : undefined
      )
    );
  }
  return kq;
}

// ═══════════ D. Cách cục ═══════════

function cachCuc(b: BoDem): DoanGocDot7[] {
  const kq: DoanGocDot7[] = [];
  for (const [id, rule] of Object.entries(D.cachRule)) {
    const d = DOAN[id];
    const tenViet = d.tenViet ?? '';
    if (rule.khongDo) {
      kq.push(b.doan(id, `Cách cục ${tenViet} (${d.ten}) — ${d.tenMucViet}: không dò`, [`không dò: ${rule.khongDo}`], 'không dò'));
      continue;
    }
    const moTa: string[] = [];
    const theoCung: boolean[] = [];
    for (const ten of rule.cung ?? []) {
      const goc = ten === 'Thân' ? b.than : (b.cung.find(c => c.tenCung === ten) ?? null);
      if (goc === null) {
        theoCung.push(false);
        moTa.push(`[${ten}] lá số không có cung này → sai`);
        continue;
      }
      const ket = (rule.dk ?? []).map(dk => dg(b, dk, goc, null));
      theoCung.push(ket.every(x => x[0]));
      moTa.push(...ket.map(x => `[${ten}] ${x[1]}`));
    }
    // cách ghi ở Mệnh/Thân (身命): MỘT trong các cung thoả là đủ (any(theo_cung) của oracle)
    const khop = theoCung.some(x => x);
    if (rule.them) moTa.push(`thêm (engine không kiểm): ${rule.them}`);
    moTa.push(...(rule.khongKiem ?? []).map(x => `không kiểm được: ${x}`));
    const chuDe = b.dien('cachCuc', { tenViet, ten: d.ten ?? '', muc: d.tenMucViet, dinhNghiaViet: d.dich.split('\n')[0] });
    const tt: TrangThaiDot7 = khop ? 'khớp' : 'không khớp';
    const doanKq = b.doan(id, chuDe, moTa, tt);
    if (khop && rule.bt !== undefined && rule.bt.length > 0) {
      // đợt 9 — biến thể của cách: kiểm tại cung KHỚP ĐẦU (thứ tự rule.cung của oracle), in kèm, không làm đổi trạng thái khớp
      const iGoc = theoCung.findIndex(x => x);
      const goc = (rule.cung ?? [])[iGoc] === 'Thân' ? b.than : (b.cung.find(c => c.tenCung === (rule.cung ?? [])[iGoc]) ?? null);
      doanKq.bienThe = rule.bt.map(y => {
        const kq = goc === null ? [] : (y.dk ?? []).map(dk => dg(b, dk, goc, null));
        return { moTa: y.moTa, dung: kq.length > 0 ? kq.every(x => x[0]) : null, ketQua: kq.map(x => x[1]) };
      });
    }
    if (khop && rule.ghiChu) doanKq.ghiChu = rule.ghiChu;
    kq.push(doanKq);
    const idTh = `${id}_t`;
    if (Object.prototype.hasOwnProperty.call(DOAN, idTh)) {
      kq.push(b.doan(idTh, `Thơ minh họa cách ${tenViet} — ${DOAN[idTh].tenMucViet}`, [`cách ${tt}`], tt));
    }
  }
  return kq;
}

// ═══════════ E. Tham khảo: ngũ hành, phú theo giới, luận người, thập đẳng ═══════════

/** (k, n) = vị trí đoạn trong các đoạn cùng tenMuc (để đặt tiêu đề khi không có tenViet). */
function stt(id: string): [number, number] {
  const nhom = Object.keys(DOAN).filter(
    i => DOAN[i].tenMuc === DOAN[id].tenMuc && DOAN[i].nhom === DOAN[id].nhom && i.split('_')[1] === id.split('_')[1]
  );
  return [nhom.indexOf(id) + 1, nhom.length];
}

function thamKhao(b: BoDem): DoanGocDot7[] {
  const kq: DoanGocDot7[] = [];
  const ids = ['gc_ngu_hanh']
    .concat(
      Object.keys(DOAN)
        .filter(i => i.startsWith(`tk_${b.laNu ? 'nu' : 'cot'}_`))
        .sort()
    )
    .concat(
      Object.keys(DOAN)
        .filter(i => i.startsWith('ln_') || i.startsWith('td_'))
        .sort()
    );
  for (const id of ids) {
    const d = DOAN[id];
    const p = d.phanTich;
    const gioi = id.startsWith('tk_') ? (b.laNu ? 'nữ mệnh' : 'nam mệnh') : 'cả hai giới';
    const [k, n] = stt(id);
    const tenViet = d.tenViet || `câu ${k}/${n}`;
    let dk: string[];
    if (id === 'gc_ngu_hanh') {
      dk = [];
      for (const v of p.ve ?? []) {
        if (!v.nguHanh) continue;
        const khop = v.nguHanh === b.nguHanhCuc && v.chi.includes(CHI_HAN[b.menh.chi]);
        dk.push(
          `「${v.nguyenVan}」 mệnh ${NGU_HANH_VIET[v.nguHanh]} gặp ${v.chi.map(x => CHI_VIET[x]).join(', ')}: ` +
            `cục lá số ${b.lsv.cuc.ten} (${b.lsv.cuc.ten.split(' ')[0]}) — Mệnh ở ${b.menh.chi} (${khop ? 'khớp' : 'không khớp'})`
        );
      }
      dk.push('ba vế sau là lời tổng kết, engine không đối chiếu');
    } else if (p.sao !== undefined && p.sao.length > 0) {
      const dong: string[] = [];
      for (const kk of duyNhat(p.sao)) {
        const vi = b.viTriKhoa(kk, b.menh);
        dong.push(b.dangKhoa(kk).length > 1 ? `${b.tenKhoa(kk)} = ${vi.join(' · ')}` : vi[0]);
      }
      dk = [`sao được nhắc — ${dong.join(' · ')}`];
    } else {
      dk = ['câu không nêu tên sao nào được nhận diện'];
    }
    kq.push(b.doan(id, b.dien('thamKhao', { muc: d.tenMucViet, gioi, tenViet }), dk));
  }
  return kq;
}

// ═══════════ G. 论诸星同垣 — câu "đơn giản" tự ghép ═══════════

/** Câu đơn giản có ≥ 2 cụm sao (hoặc 1 cụm kèm chi/can): cụm đầu neo ở cung, mỗi cụm còn lại phải có một sao trong cung/tam phương tứ chính. */
function toHopDonGian(b: BoDem): Record<string, DoanGocDot7[]> {
  const kq: Record<string, DoanGocDot7[]> = {};
  for (const c of b.cung) {
    const ds: DoanGocDot7[] = [];
    for (const [id, d] of Object.entries(DOAN)) {
      const p = d.phanTich;
      // một cụm sao lẻ mà không kèm chi/can thì không phải tổ hợp (câu luận về riêng sao) → không tự ghép
      if (d.nhom !== 'G.toHop' || p.loai !== 'cau' || !p.donGian || !(((p.token ?? []).length >= 2) || (p.chi ?? []).length > 0 || (p.can ?? []).length > 0)) continue;
      const token = p.token ?? [];
      const neo = token[0];
      const coNeo: string[] = [];
      for (const k of neo) for (const t of b.saoKhop(k, c)) coNeo.push(t);
      if (coNeo.length === 0) continue;
      const khung = b.tph(c);
      let dung = true;
      const moTa = [`cụm neo ${neo.map(k => b.tenKhoa(k)).join(' hoặc ')}: ${duyNhat(coNeo).join(', ')} ở ${c.tenCung}`];
      const nhan = [`${duyNhat(coNeo).join(', ')} (${c.tenCung})`];
      for (const nhom of token.slice(1)) {
        const tim: Array<[string, string]> = [];
        for (const cc of khung) for (const k of nhom) for (const t of b.saoKhop(k, cc)) tim.push([t, cc.tenCung]);
        const ten = duyNhat(nhom.map(k => b.tenKhoa(k))).join(' hoặc ');
        if (tim.length === 0) {
          dung = false;
          moTa.push(`${ten} — không có trong cung và tam phương tứ chính`);
        } else {
          moTa.push(
            `${ten} — ${duyNhat(tim.map(x => x[0])).join(', ')} ở ${duyNhat(tim.map(x => x[1])).join(', ')}`
          );
          nhan.push('+ ' + duyNhat(tim.map(x => x[0])).join(', '));
        }
      }
      const chi = p.chi ?? [];
      if (chi.length > 0) {
        const ok = chi.includes(CHI_HAN[c.chi]);
        dung = dung && ok;
        moTa.push(`chi: câu nêu ${chi.map(x => CHI_VIET[x]).join(', ')} — cung ở ${c.chi} (${ok ? 'khớp' : 'không khớp'})`);
      }
      const can = p.can ?? [];
      if (can.length > 0) {
        const ok = can.includes(b.canHan);
        dung = dung && ok;
        moTa.push(`can năm sinh: câu nêu ${can.map(x => CAN_VIET[x]).join(', ')} — lá số ${b.canSinh} (${ok ? 'khớp' : 'không khớp'})`);
      }
      if (dung) ds.push(b.doan(id, b.dien('toHop', { sao: nhan.join(' ') }), moTa, 'khớp'));
    }
    if (ds.length > 0) kq[c.tenCung] = ds;
  }
  return kq;
}

// ═══════════ H. Đợt 8 — 论诸星同垣 theo BẢNG LUẬT (phanTich.luat của từng câu) ═══════════

/** `list(dict.fromkeys([(t, cung), …]))` của Python: khử trùng theo CẶP (tên, tenCung), giữ lần xuất hiện đầu */
function duyNhatCap(caps: Array<[string, string]>): Array<[string, string]> {
  const kq: Array<[string, string]> = [];
  const da = new Set<string>();
  for (const [t, cung] of caps) {
    const khoa = `${t} — ${cung}`;
    if (!da.has(khoa)) {
      da.add(khoa);
      kq.push([t, cung]);
    }
  }
  return kq;
}

/** Tên hiển thị của sao thuộc nhóm LOAI (loaiSao của data) có ở `cung`; 'chinhTinh' → chính tinh thật của cung */
function coLoai(b: BoDem, loai: string, cung: { saoTatCa: SaoTatCa[] }): string[] {
  if (loai === 'chinhTinh') return cung.saoTatCa.filter(s => s.nhom === 'chính tinh').map(s => s.ten);
  return duyNhat((D.loaiSao[loai] ?? []).flatMap(ten => b.khopTen(ten, cung)));
}

/** Cung đích danh theo tenCung; 'Thân' → Thân cung (next(…, None) của oracle — có thể không có) */
function cungTen(b: BoDem, ten: string): CungTuVi | null {
  if (ten === 'Thân') return b.than;
  return b.cung.find(c => c.tenCung === ten) ?? null;
}

/** Hậu tố " → đúng/sai" của mỗi dòng mô tả */
function cuoi(dung: boolean): string {
  return dung ? ' → đúng' : ' → sai';
}

/** Kết quả của bảng luật đã đánh giá: luật cung (toHop) / luật hạn (han) / luật lưu (luu theo năm) */
interface LuatKq {
  toHop: Record<string, DoanGocDot7[]>;
  han: Record<string, DoanGocDot7[]>;
  luu: Record<string, Record<string, DoanGocDot7[]>>;
}

/**
 * (đúng, dòng mô tả, tên sao khớp) của MỘT điều kiện của bảng luật tại `goc`.
 * ctx = ngữ cảnh năm lưu khi đánh giá luật lưu, null nếu không — port NGUYÊN VĂN từng nhánh của oracle:
 * mỗi dòng mô tả phải đúng từng ký tự chuỗi f-string của Python (phân cách ' · ', '; ', ' → đúng/sai'…).
 */
function dg(b: BoDem, d: DkLuat, goc: CungTuVi, ctx: LuuNienTuViKetQua | null): [boolean, string, string[]] {
  const k = d.k;
  if (
    ctx === null &&
    (k === 'luuVong' || k === 'luuDieu' || k === 'luuHoa' || k === 'laLuuCung' || k === 'hanTaiGoc' || k === 'tieuHanTaiGoc')
  ) {
    return [false, 'điều kiện lưu niên nhưng không có ngữ cảnh năm → không kiểm', []];
  }
  if (k === 'trong') {
    const cacSao = saoDkPhang(d);
    const co = duyNhat(cacSao.flatMap(s => b.khopTen(s, goc)));
    const thieu = cacSao.filter(s => b.khopTen(s, goc).length === 0);
    let dung: boolean;
    let nhan: string;
    if (d.tatCa) {
      dung = thieu.length === 0;
      nhan = ' (đủ tất cả)';
    } else if (d.toiThieu) {
      dung = co.length >= d.toiThieu;
      nhan = ` (ít nhất ${d.toiThieu})`;
    } else {
      dung = co.length > 0;
      nhan = '';
    }
    return [
      dung,
      `trong ${cacSao.join(' + ')}${nhan} tại ${goc.tenCung}: ${co.length > 0 ? `có ${co.join(', ')}` : 'không có'}` +
        (thieu.length > 0 && co.length > 0 ? ` (thiếu: ${thieu.join(', ')})` : '') +
        cuoi(dung),
      co,
    ];
  }
  if (k === 'ke') {
    const cacSao = saoDkPhang(d);
    const tim = duyNhatCap(
      b.ke(goc).flatMap(c => cacSao.flatMap(s => b.khopTen(s, c).map(t => [t, c.tenCung] as [string, string])))
    );
    const dung = tim.length > 0;
    return [
      dung,
      `kề ${cacSao.join(' + ')} — hai cung kề ${goc.tenCung}: ${
        tim.length > 0 ? tim.map(([t, c]) => `${t} ở ${c} (kề)`).join('; ') : 'không có'
      }${cuoi(dung)}`,
      duyNhat(tim.map(([t]) => t)),
    ];
  }
  if (k === 'tup') {
    const cacSao = saoDkPhang(d);
    const dong: string[] = [];
    const co: string[] = [];
    let dung = true;
    for (const s of cacSao) {
      const tim = duyNhatCap(
        b.tph(goc).flatMap(c => b.khopTen(s, c).map(t => [t, c.tenCung] as [string, string]))
      );
      if (tim.length > 0) {
        dong.push(`${s} — ${duyNhat(tim.map(([t]) => t)).join(', ')} ở ${duyNhat(tim.map(([, c]) => c)).join(', ')}`);
        for (const [t] of tim) co.push(t);
      } else {
        dong.push(`${s} — không có trong tam phương tứ chính`);
        dung = false;
      }
    }
    if (!d.tatCa) dung = dong.some(x => !x.endsWith('không có trong tam phương tứ chính'));
    const nhan = `${cacSao.join(' + ')}${d.tatCa ? ' (đủ)' : ' (ít nhất một)'}`;
    return [dung, `tup ${nhan} — tam phương tứ chính của ${goc.tenCung}: ${dong.join('; ')}${cuoi(dung)}`, duyNhat(co)];
  }
  if (k === 'doi') {
    const cacSao = saoDkPhang(d);
    const co = duyNhat(cacSao.flatMap(s => b.khopTen(s, b.doi(goc))));
    const dung = co.length > 0;
    return [
      dung,
      `đối ${cacSao.join(' + ')} — cung đối ${b.doi(goc).tenCung}: ${co.length > 0 ? `có ${co.join(', ')}` : 'không có'}${cuoi(dung)}`,
      co,
    ];
  }
  if (k === 'donThu') {
    const cacSao = saoDkPhang(d);
    const chinh = goc.saoTatCa.filter(s => s.nhom === 'chính tinh').map(s => s.ten);
    const dung = chinh.length === cacSao.length && chinh.every((t, i) => t === cacSao[i]);
    return [
      dung,
      `donThu ${cacSao[0]} là chính tinh duy nhất tại ${goc.tenCung}: chính tinh ở cung: ${chinh.join(', ') || 'không có'}${cuoi(dung)}`,
      dung ? [...cacSao] : [],
    ];
  }
  if (k === 'giap') {
    // 夹 = nhóm thứ nhất ở MỘT cung kề, nhóm thứ hai ở cung kề BÊN KIA (thử cả hai chiều). Nhóm đối xứng (魁钺 | 魁钺,
    // 科权禄 | 科权禄) = hai sao KHÁC NHAU của cùng nhóm ở hai bên (sách: "命安在辰宫，魁在卯，钺在巳宫是也").
    const cacNhom = saoDkNhom(d);
    const ke = b.ke(goc);
    const dau = `giáp ${cacNhom.map(x => x.join(' / ')).join(' | ')} quanh ${goc.tenCung}: `;
    let cap: Array<[string, CungTuVi]> | null = null;
    for (const [benA, benB] of [[ke[0], ke[1]], [ke[1], ke[0]]] as Array<[CungTuVi, CungTuVi]>) {
      const t1 = cacNhom[0].find(s => b.khopTen(s, benA).length > 0);
      const t2 = cacNhom[1].find(s => b.khopTen(s, benB).length > 0);
      if (t1 !== undefined && t2 !== undefined) {
        cap = [[t1, benA], [t2, benB]];
        break;
      }
    }
    if (cap !== null) {
      return [true, `${dau}${cap[0][0]} ở ${cap[0][1].tenCung} (kề); ${cap[1][0]} ở ${cap[1][1].tenCung} (kề)${cuoi(true)}`, [cap[0][0], cap[1][0]]];
    }
    const dong: string[] = [];
    for (const nhom of cacNhom) {
      const tim: Array<[string, string]> = [];
      for (const s of nhom) for (const c of ke) if (b.khopTen(s, c).length > 0) tim.push([s, c.tenCung]);
      // nhóm một sao: không nhắc lại tên hai lần
      if (nhom.length === 1) dong.push(`${nhom[0]} ${tim.length === 0 ? 'không ở cung kề' : `ở ${tim[0][1]} (kề)`}`);
      else dong.push(`${nhom.join(' / ')} ${tim.length === 0 ? 'không ở cung kề' : tim.map(([s, c]) => `${s} ở ${c} (kề)`).join('; ')}`);
    }
    return [false, `${dau}${dong.join('; ')}${cuoi(false)}`, []];
  }
  if (k === 'chi') {
    const chi = d.chi ?? [];
    const dung = chi.includes(goc.chi);
    return [
      dung,
      `chi ${goc.tenCung} ở ${goc.chi}: ${dung ? `thuộc ${chi.join(', ')}` : `không thuộc ${chi.join(', ')}`}${cuoi(dung)}`,
      [],
    ];
  }
  if (k === 'doSang') {
    // chỉ xét các sao trong danh sách CÓ MẶT ở cung; không sao nào có mặt → sai
    const cacSao = saoDkPhang(d);
    const muc = d.muc ?? [];
    const dong: string[] = [];
    const co: string[] = [];
    let dung = true;
    for (const s of cacSao) {
      const tim: Array<[SaoTatCa, string]> = [];
      for (const x of goc.saoTatCa) {
        const khop = b.khopTen(s, { saoTatCa: [x] });
        if (khop.length > 0) tim.push([x, khop[0]]);
      }
      for (const [x, nhanX] of tim) {
        const ok = muc.some(m => m === x.doSang);
        dung = dung && ok;
        dong.push(`${nhanX} độ sáng ${x.doSang || 'không ghi'} ∈ ${muc.join(', ')} (${ok ? 'đúng' : 'sai'})`);
        co.push(nhanX);
      }
    }
    if (dong.length === 0) {
      dung = false;
      dong.push('không sao nào trong danh sách ở ' + goc.tenCung);
    }
    return [
      dung,
      `độ sáng ${cacSao.join(' + ')} tại ${goc.tenCung}: ${dong.join('; ')}${cuoi(dung)}`,
      dung ? co : [],
    ];
  }
  if (k === 'laThan') {
    const dung = b.than !== null && b.than.chi === goc.chi;
    return [
      dung,
      `Thân cung tại ${goc.tenCung}: ${b.than ? `Thân cung là ${b.than.tenCung}` : 'lá số không có Thân cung'}${cuoi(dung)}`,
      [],
    ];
  }
  if (k === 'motNhom') {
    const cacSao = saoDkPhang(d);
    const trongTph = d.vi === 'tup';
    const tim = duyNhatCap(
      (trongTph ? b.tph(goc) : [goc]).flatMap(c => cacSao.flatMap(s => b.khopTen(s, c).map(t => [t, c.tenCung] as [string, string])))
    );
    const dung = tim.length === 1;
    return [
      dung,
      `đúng một trong ${cacSao.join(' / ')} ở ${trongTph ? 'tam phương tứ chính của ' : ''}${goc.tenCung}: ${
        tim.length > 0 ? tim.map(([t, c]) => `${t} ở ${c}`).join('; ') : 'không có'
      }${cuoi(dung)}`,
      dung ? [tim[0][0]] : [],
    ];
  }
  if (k === 'loaiSao') {
    const trongTph = d.vi === 'tup';
    const loai = d.loai as string;
    const tim = duyNhatCap(
      (trongTph ? b.tph(goc) : [goc]).flatMap(c => coLoai(b, loai, c).map(t => [t, c.tenCung] as [string, string]))
    );
    const dung = tim.length > 0;
    return [
      dung,
      `${D.loaiSaoViet[loai]} ở ${trongTph ? 'tam phương tứ chính của ' : ''}${goc.tenCung}: ${
        tim.length > 0 ? tim.map(([t, c]) => `${t} ở ${c}`).join('; ') : 'không có'
      }${cuoi(dung)}`,
      tim.map(([t]) => t),
    ];
  }
  if (k === 'khong' || k === 'tatCa' || k === 'batKy') {
    const ket = (d.ds ?? []).map(x => dg(b, x, goc, ctx));
    if (k === 'khong') {
      // đợt 9: in cả kết quả CỦA CẢ DÒNG ở cuối (trước đó dòng đúng vẫn kết thúc bằng "→ sai" của vế con — gây hiểu nhầm khi soát)
      const dung = ket.every(x => !x[0]);
      return [dung, `KHÔNG (mọi điều kiện con phải sai): ${ket.map(x => x[1]).join(' · ')} ⇒ ${dung ? 'phủ định đúng' : 'phủ định sai'}`, []];
    }
    const dung = k === 'tatCa' ? ket.every(x => x[0]) : ket.some(x => x[0]);
    const nhan: Array<string | null> = d.nhan && d.nhan.length > 0 ? d.nhan : ket.map(() => null);
    const ghep = ket.slice(0, Math.min(nhan.length, ket.length)); // zip(nhan, ket) của Python cắt theo danh sách ngắn hơn
    return [
      dung,
      `${k === 'tatCa' ? 'đủ tất cả: ' : 'một trong: '}` +
        ghep.map((x, i) => `${nhan[i] ? `[${nhan[i]}] ` : ''}${x[1]}`).join(' · ') +
        cuoi(dung),
      duyNhat(ket.filter(x => x[0]).flatMap(x => x[2])),
    ];
  }
  if (k === 'can') {
    // bảng luật lưu sẵn tên Việt (khác các phần khác tra khoá Hán)
    const cacCan = d.can ?? [];
    const dung = cacCan.includes(b.canSinh);
    return [dung, `can năm sinh nhắc: ${cacCan.join(', ')} — lá số ${b.canSinh} (${dung ? 'khớp' : 'không khớp'})`, []];
  }
  if (k === 'chiNamSinh') {
    const chiSinh = b.lsv.namCanChi.split(' ')[1] ?? '';
    const chi = d.chi ?? [];
    const dung = chi.includes(chiSinh);
    return [dung, `chi năm sinh nhắc: ${chi.join(', ')} — lá số ${chiSinh} (${dung ? 'khớp' : 'không khớp'})`, []];
  }
  if (k === 'chiGioSinh') {
    const chiGio = chiGioCuaGio(b.lsv.gioChuanHoa ?? b.lsv.input.hour); // cùng cách an Văn Xương/Văn Khúc: 23:00–00:59 = Tý …
    const chi = d.chi ?? [];
    const dung = chi.includes(chiGio);
    return [dung, `chi giờ sinh nhắc: ${chi.join(', ')} — lá số ${chiGio} (${dung ? 'khớp' : 'không khớp'})`, []];
  }
  // ── đợt 9 — predicate theo định nghĩa có nguồn (xem src/tu-vi/dinh-nghia-dot9.ts mục 4–5) ──
  if (k === 'lucHop') {
    // nhóm sao ở cung LỤC HỢP với cung đang xét (明禄暗禄: "寅与亥合")
    const hop = chiLucHop(goc.chi);
    const cHop = b.cung.find(c => c.chi === hop) as CungTuVi;
    const cacSao = saoDkPhang(d);
    const co = duyNhat(cacSao.flatMap(s => b.khopTen(s, cHop)));
    const dung = co.length > 0;
    return [
      dung,
      `lục hợp với ${goc.tenCung} (${goc.chi}–${hop}): ${co.length > 0 ? `có ${co.join(', ')} ở ${cHop.tenCung}` : 'không có'}${cuoi(dung)}`,
      co,
    ];
  }
  if (k === 'laCung') {
    // cung đang xét LÀ một trong các cung đích danh của lá số (Thân: so qua chi Thân cung)
    const ds = (Array.isArray(d.cung) ? d.cung : d.cung === undefined ? [] : [d.cung]) as string[];
    const dung = ds.some(t => t === goc.tenCung || (t === 'Thân' && b.than !== null && b.than.chi === goc.chi));
    return [dung, `cung đang xét ${goc.tenCung} (${goc.chi}): ${dung ? 'thuộc' : 'không thuộc'} ${ds.join(', ')}${cuoi(dung)}`, []];
  }
  if (k === 'saoSinhNapAm') {
    // sao ở cung có ngũ hành SINH RA ngũ hành nạp âm của năm (绝处逢生: "得金星在巳生水不绝"; 余仿此)
    const [canNam, chiNam] = b.lsv.namCanChi.split(' ');
    const nguHanh = vongNapAmNamSinh(canNam, chiNam).nguHanh;
    const hanhSinh = hanhSinhRa(nguHanh);
    const co = duyNhat(goc.saoTatCa.map(s => s.ten).filter(t => (cacHanhCuaSao(t) ?? []).includes(hanhSinh)));
    const dung = co.length > 0;
    return [
      dung,
      `sao hành ${hanhSinh} (sinh hành ${nguHanh} của nạp âm năm ${b.lsv.namCanChi}) tại ${goc.tenCung}: ${
        co.length > 0 ? `có ${co.join(', ')}` : 'không có'
      }${cuoi(dung)}`,
      co,
    ];
  }
  if (k === 'saoGiaiDoan') {
    // sao (một trong danh sách) ở cung đang xét, tại đúng cung là đất <giai đoạn> của NGŨ HÀNH CỦA SAO ấy (杀临绝地)
    const gdo = d.giaiDoan as string;
    const dsSao = saoDkPhang(d);
    const tim: Array<[string, string]> = [];
    for (const s of goc.saoTatCa) {
      if (!dsSao.includes(s.ten)) continue;
      for (const h of cacHanhCuaSao(s.ten) ?? []) tim.push([s.ten, h]);
    }
    const dung = tim.filter(([, h]) => chiGiaiDoanTheoHanh(h, gdo) === goc.chi);
    const dong =
      tim.length === 0
        ? [`không có sao nào trong danh sách (có ngũ hành trong bảng sách) ở ${goc.tenCung}`]
        : tim.map(([t, h]) => `${t} (hành ${h}) → ${gdo} ở ${chiGiaiDoanTheoHanh(h, gdo)}${dung.some(x => x[0] === t && x[1] === h) ? ' (trúng)' : ''}`);
    return [dung.length > 0, `đất ${gdo} của ngũ hành sao tại ${goc.tenCung} (${goc.chi}): ${dong.join('; ')}${cuoi(dung.length > 0)}`, duyNhat(dung.map(x => x[0]))];
  }
  // ── đợt 9 — ba định nghĩa có nguồn (xem src/tu-vi/dinh-nghia-dot9.ts) ──
  if (k === 'khongVong' || k === 'saoChiVi') {
    // 空亡 của một cung: 截路空亡 (theo can năm) + 旬空 (theo tuần năm sinh)
    const [canNam, chiNam] = b.lsv.namCanChi.split(' ');
    const [trietLo, khongVong] = trietLoKhongVongTheoCan(canNam);
    const tuan = tuanKhongCua(canNam, chiNam);
    const xetKV = (chi: string, loai: string) => {
      const laTriet = chi === trietLo || chi === khongVong;
      const laTuan = tuan.includes(chi);
      return loai === 'triet' ? laTriet : loai === 'tuan' ? laTuan : laTriet || laTuan;
    };
    if (k === 'saoChiVi') {
      // đợt 9 — sao ở vị trí vi (trong = cùng cung · tup = tam phương tứ chính · doi = cung đối · ke = kề) của cung đang xét,
      // đứng tại chi ∈ chi (bỏ trống = mọi chi) và [nếu đòi] ở cung 空亡
      const cacSao = saoDkPhang(d);
      const vi = d.vi ?? 'trong';
      const cac = vi === 'doi' ? [b.doi(goc)] : vi === 'ke' ? b.ke(goc) : vi === 'tup' ? b.tph(goc) : [goc];
      const chi = d.chi ?? [];
      const kv = d.khongVong;
      const tim: Array<[string, CungTuVi]> = [];
      for (const c of cac) {
        if ((chi.length > 0 && !chi.includes(c.chi)) || (kv !== undefined && !xetKV(c.chi, kv))) continue;
        for (const st of cacSao) {
          const t = b.khopTen(st, c)[0];
          if (t !== undefined) tim.push([t, c]);
        }
      }
      const dung = tim.length > 0;
      const tenVi = vi === 'doi' ? 'cung đối' : vi === 'ke' ? 'một trong hai cung kề' : vi === 'tup' ? 'tam phương tứ chính' : 'cùng cung';
      return [
        dung,
        `${cacSao.join(' + ')} ở ${tenVi === 'cùng cung' ? '' : tenVi + ' của '}${goc.tenCung}` +
          (chi.length > 0 ? ` tại chi ∈ ${chi.join(', ')}` : '') +
          (kv !== undefined ? ` và ở cung 空亡 (${kv === 'triet' ? '截空' : kv === 'tuan' ? '旬空' : '截空 hoặc 旬空'} năm ${canNam}: 截路 ${trietLo}/${khongVong}, 旬空 ${tuan.join(', ')})` : '') +
          `: ${tim.length > 0 ? tim.map(([t, c]) => `${t} ở ${c.tenCung} (${c.chi})`).join('; ') : 'không có'}${cuoi(dung)}`,
        duyNhat(tim.map(x => x[0])),
      ];
    }
    const laTriet = xetKV(goc.chi, 'triet');
    const laTuan = xetKV(goc.chi, 'tuan');
    const loai = d.loai as string;
    const dung = xetKV(goc.chi, loai);
    return [
      dung,
      `空亡 tại ${goc.tenCung} (${goc.chi}): 截路空亡 năm ${canNam} — Triệt Lộ ở ${trietLo}, Không Vong ở ${khongVong} (${laTriet ? 'trúng' : 'không trúng'}); ` +
        `旬空 tuần năm ${b.lsv.namCanChi} — ${tuan.join(', ')} (${laTuan ? 'trúng' : 'không trúng'}); câu đòi ${loai === 'triet' ? '截空' : loai === 'tuan' ? '旬空' : '截空 hoặc 旬空'}${cuoi(dung)}`,
      [],
    ];
  }
  if (k === 'ngayDem') {
    const laNgay = ngayHayDem(b.lsv.gioChuanHoa ?? b.lsv.input.hour) === 'ngay';
    const loai = d.loai as string;
    const dung = loai === 'ngay' === laNgay;
    return [
      dung,
      `sinh ban ${laNgay ? 'ngày' : 'đêm'}: giờ ${chiGioCuaGio(b.lsv.gioChuanHoa ?? b.lsv.input.hour)} (${laNgay ? 'Mão–Thân' : 'Dậu–Dần'}); câu đòi ${loai === 'ngay' ? '昼生 (sinh ban ngày)' : '夜生 (sinh ban đêm)'} (${dung ? 'khớp' : 'không khớp'})`,
      [],
    ];
  }
  if (k === 'vongNapAm') {
    const [canNam, chiNam] = b.lsv.namCanChi.split(' ');
    const vong = vongNapAmNamSinh(canNam, chiNam);
    // giai đoạn NẰM TẠI chi của cung = vị trí của chi ấy trong dãy 12 chi theo thứ tự 12 giai đoạn (đợt 9 sửa: trước đó tra ngược chiều)
    const idx = vong.chiTheoGiaiDoan.indexOf(goc.chi);
    const x = idx >= 0 ? vong.giaiDoan[idx] : undefined;
    const tenDk = d.ten as string[];
    const dung = x !== undefined && tenDk.includes(x);
    return [
      dung,
      `vòng nạp âm năm ${b.lsv.namCanChi} (${vong.ten} — hành ${vong.nguHanh}) tại ${goc.tenCung}: ${x || 'không ghi'}` +
        (dung ? ` ∈ ${tenDk.join(', ')}` : ` (câu nêu ${tenDk.join(', ')})`) +
        cuoi(dung),
      dung && x !== undefined ? [x] : [],
    ];
  }
  if (k === 'gioiTinh') {
    const dung = b.laNu === (d.g === 'nu');
    return [
      dung,
      `giới tính: câu nói ${d.g === 'nu' ? 'nữ mệnh' : 'nam mệnh'} — lá số ${b.laNu ? 'nữ' : 'nam'} (${dung ? 'khớp' : 'không khớp'})`,
      [],
    ];
  }
  if (k === 'chiVi') {
    const cac = d.vi === 'doi' ? [b.doi(goc)] : d.vi === 'ke' ? b.ke(goc) : b.tph(goc);
    const chi = d.chi ?? [];
    const dung = cac.some(c => chi.includes(c.chi));
    const tenVi = d.vi === 'doi' ? 'cung đối' : d.vi === 'ke' ? 'một trong hai cung kề' : 'tam phương tứ chính';
    return [
      dung,
      `chi của ${tenVi} (${cac.map(c => c.chi).join(', ')}) phải thuộc ${chi.join(', ')} (${dung ? 'khớp' : 'không khớp'})`,
      [],
    ];
  }
  if (k === 'vong') {
    const tenVong = d.vong as string;
    const tenDk = d.ten as string[];
    const x = (goc.vong as unknown as Record<string, string | undefined>)[tenVong];
    const dung = x !== undefined && tenDk.includes(x);
    return [
      dung,
      `vòng ${D.vongViet[tenVong]} tại ${goc.tenCung}: ${x || 'không ghi'}` +
        (dung ? ` ∈ ${tenDk.join(', ')}` : ` (câu nêu ${tenDk.join(', ')})`) +
        cuoi(dung),
      dung && x !== undefined ? [x] : [],
    ];
  }
  if (k === 'taiCung' || k === 'taiLoai') {
    const dich = cungTen(b, d.cung as string);
    if (dich === null) return [false, `cung ${d.cung}: lá số không có cung này → sai`, []];
    const phan: string[] = [];
    let co: string[];
    if (k === 'taiCung') {
      const cacSao = saoDkPhang(d);
      co = duyNhat(cacSao.flatMap(s => b.khopTen(s, dich)));
      phan.push(`${cacSao.join(' + ')} ở cung ${d.cung}: ${co.length > 0 ? `có ${co.join(', ')}` : 'không có'}`);
    } else {
      const loai = d.loai as string;
      co = coLoai(b, loai, dich);
      phan.push(`${D.loaiSaoViet[loai]} ở cung ${d.cung}: ${co.length > 0 ? `có ${co.join(', ')}` : 'không có'}`);
    }
    let dung = co.length > 0;
    if (d.chi && d.chi.length > 0) {
      const ok = d.chi.includes(dich.chi);
      dung = dung && ok;
      phan.push(`chi ${d.cung} là ${dich.chi} (${ok ? 'thuộc' : 'không thuộc'} ${d.chi.join(', ')})`);
    }
    if (d.vi) {
      const cac = d.vi === 'tup' ? b.tph(goc) : [b.doi(goc)];
      const ok = cac.some(c => c.chi === dich.chi);
      dung = dung && ok;
      phan.push(`${d.cung} ${d.vi === 'tup' ? 'trong tam phương tứ chính của' : 'là cung đối của'} ${goc.tenCung} (${ok ? 'đúng' : 'sai'})`);
    }
    return [dung, phan.join('; ') + cuoi(dung), dung ? co : []];
  }
  // ── điều kiện cần ngữ cảnh năm lưu ──
  if (k === 'luuVong') {
    const nctx = ctx as LuuNienTuViKetQua; // đã qua kiểm ngữ cảnh ở đầu hàm
    const ten = d.ten as string;
    const tim = nctx.thaiTue.filter(x => x.ten === ten).map(x => x.chi);
    const dung = tim.length > 0 && tim[0] === goc.chi;
    return [
      dung,
      `vòng Thái Tuế năm ${nctx.nam}: ${ten}` +
        (tim.length > 0 ? ` ở cung chi ${tim[0]}` : ' không có trong vòng') +
        ` — ${goc.tenCung} ở ${goc.chi}` +
        cuoi(dung),
      dung ? [ten] : [],
    ];
  }
  if (k === 'luuDieu') {
    const nctx = ctx as LuuNienTuViKetQua; // đã qua kiểm ngữ cảnh ở đầu hàm
    const ten = d.ten as string;
    const tim = nctx.luuDieu.filter(x => x.ten === ten).map(x => x.chi);
    const dung = tim.length > 0 && tim[0] === goc.chi;
    return [
      dung,
      `lưu diệu năm ${nctx.nam}: ${ten}` + (tim.length > 0 ? ` ở ${tim[0]}` : ' không có') + ` — ${goc.tenCung} ở ${goc.chi}` + cuoi(dung),
      dung ? [ten] : [],
    ];
  }
  if (k === 'luuHoa') {
    const nctx = ctx as LuuNienTuViKetQua; // đã qua kiểm ngữ cảnh ở đầu hàm
    const hoa = d.hoa as LoaiHoa;
    const tim = goc.saoTatCa.filter(s => nctx.luuTuHoa[s.ten] === hoa).map(s => `Hóa ${hoa} lưu (${s.ten})`);
    const dung = tim.length > 0;
    return [
      dung,
      `lưu hóa năm ${nctx.nam}: sao ở ${goc.tenCung} mang Hóa ${hoa} lưu: ${tim.length > 0 ? `có ${tim.join(', ')}` : 'không có'}${cuoi(dung)}`,
      tim,
    ];
  }
  if (k === 'laLuuCung') {
    const nctx = ctx as LuuNienTuViKetQua; // đã qua kiểm ngữ cảnh ở đầu hàm
    const ten = d.ten as string;
    const tim = nctx.cacCung.filter(x => x.tenCungLuuNien === ten).map(x => x.chi);
    const dung = tim.length > 0 && tim[0] === goc.chi;
    return [
      dung,
      `lưu cung năm ${nctx.nam}: ${ten}` + (tim.length > 0 ? ` ở ${tim[0]}` : ' không có') + ` — ${goc.tenCung} ở ${goc.chi}` + cuoi(dung),
      [],
    ];
  }
  if (k === 'hanTaiGoc') {
    const nctx = ctx as LuuNienTuViKetQua; // đã qua kiểm ngữ cảnh ở đầu hàm
    const h = nctx.daiHan;
    if (!h) return [false, `năm ${nctx.nam} không có đại hạn (trước năm sinh) → sai`, []];
    const dung = h.chiCung === goc.chi;
    return [dung, `đại hạn năm ${nctx.nam}: ${h.tenCung} (${h.chiCung}) — ${goc.tenCung} ở ${goc.chi}` + cuoi(dung), []];
  }
  if (k === 'tieuHanTaiGoc') {
    const nctx = ctx as LuuNienTuViKetQua; // đã qua kiểm ngữ cảnh ở đầu hàm
    const t = nctx.tieuHan;
    if (!t) return [false, `năm ${nctx.nam} không có tiểu hạn (trước năm sinh) → sai`, []];
    const dung = t.chi === goc.chi;
    return [dung, `tiểu hạn năm ${nctx.nam}: ${t.tenCung} (${t.chi}) — ${goc.tenCung} ở ${goc.chi}` + cuoi(dung), []];
  }
  throw new Error(`điều kiện bảng luật không biết: ${k}`);
}

/** Đoạn KHỚP (hoặc null) của câu `id` theo bảng luật `luat` tại `goc`; ctx = ngữ cảnh năm lưu (luật lưu) hoặc null. */
function danhGiaLuat(b: BoDem, id: string, luat: LuatPhanTich, goc: CungTuVi, ctx: LuuNienTuViKetQua | null): DoanGocDot7 | null {
  const tenCo: string[] = [];
  const ket = (ds: DkLuat[], layTen: boolean): Array<[boolean, string, string[]]> => {
    const kq = ds.map(x => dg(b, x, goc, ctx));
    if (layTen) for (const x of kq) tenCo.push(...x[2]);
    return kq;
  };
  let dieuKien: string[];
  let klKhop: string[];
  let khop: boolean;
  if (luat.vong) {
    // câu nhiều vế: vế nào khớp thì áp kết luận vế ấy (kl các vế nối liền)
    dieuKien = [];
    klKhop = [];
    khop = false;
    for (const [idx, v] of luat.vong.entries()) {
      const i = idx + 1;
      const kq = ket(v.dk ?? [], false);
      const ok = kq.every(x => x[0]);
      khop = khop || ok;
      if (ok) {
        // chỉ lấy tên sao của vế KHỚP (oracle mục H)
        klKhop.push(...v.kl);
        tenCo.push(...kq.flatMap(x => x[2]));
      }
      const nhan = v.nhan ? ` — ${v.nhan}` : '';
      dieuKien.push(...kq.map(x => `[vế ${i}${nhan}: ${v.kl.join('|')}] ${x[1]}`));
    }
  } else {
    const kq = ket(luat.dk ?? [], true);
    khop = kq.every(x => x[0]);
    dieuKien = kq.map(x => x[1]);
    klKhop = luat.kl.split('|');
  }
  if (!khop) return null;
  const bienThe = (luat.bt ?? []).map(y => {
    const kq = ket(y.dk ?? [], false);
    return { moTa: y.moTa, dung: kq.length > 0 ? kq.every(x => x[0]) : null, ketQua: kq.map(x => x[1]) };
  });
  const kq = b.doan(id, b.dien('toHop', { sao: duyNhat(tenCo).join(', ') || klKhop.join('|') }), dieuKien, 'khớp');
  kq.ketLuan = klKhop.join('|');
  kq.bienThe = bienThe;
  if (luat.ghiChu) kq.ghiChu = luat.ghiChu;
  return kq;
}

/**
 * Luật áp tại cung c: mọi cung, hoặc đúng tenCung nằm trong danh sách cung của luật, HOẶC luật nêu 'Thân'
 * và c là Thân cung (Thân cung giữ tên gốc, chỉ nhận qua cuThan — cùng chi).
 */
function cungAp(b: BoDem, luat: LuatPhanTich, c: CungTuVi): boolean {
  const cacCung = luat.cung ?? [];
  return cacCung.includes('MỌI') || cacCung.includes(c.tenCung) || (cacCung.includes('Thân') && b.than !== null && c.chi === b.than.chi);
}

/**
 * Đánh giá 225 câu có luật: luật cung theo từng cung; luật hạn tại mỗi cung coi như một đại hạn;
 * luật lưu theo từng năm của `luuTheoNam` (thiếu năm nào thì luật lưu không khớp năm ấy).
 */
function toHopLuat(b: BoDem, luuTheoNam: Record<string, LuuNienTuViKetQua>): LuatKq & { dem: DemLuatDot8 } {
  const kq: LuatKq = { toHop: {}, han: {}, luu: {} };
  const dem: DemLuatDot8 = { kiem: 0, khop: 0, hanKiem: 0, hanKhop: 0, luuKiem: 0, luuKhop: 0 };
  for (const [id, d] of Object.entries(DOAN)) {
    const luat = d.phanTich?.luat;
    if (d.nhom !== 'G.toHop' || luat === undefined || luat.nd) continue;
    if (luat.nguCanh === 'luu') {
      for (const [nam, ctx] of Object.entries(luuTheoNam)) {
        for (const c of b.cung) {
          if (!cungAp(b, luat, c)) continue;
          dem.luuKiem++;
          const x = danhGiaLuat(b, id, luat, c, ctx);
          if (x) {
            dem.luuKhop++;
            if (kq.luu[nam] === undefined) kq.luu[nam] = {};
            if (kq.luu[nam][c.tenCung] === undefined) kq.luu[nam][c.tenCung] = [];
            kq.luu[nam][c.tenCung].push(x);
          }
        }
      }
    } else if (luat.nguCanh === 'han') {
      for (const c of b.cung) {
        if (!cungAp(b, luat, c)) continue;
        dem.hanKiem++;
        const x = danhGiaLuat(b, id, luat, c, null);
        if (x) {
          dem.hanKhop++;
          if (kq.han[c.tenCung] === undefined) kq.han[c.tenCung] = [];
          kq.han[c.tenCung].push(x);
        }
      }
    } else {
      for (const c of b.cung) {
        if (!cungAp(b, luat, c)) continue;
        dem.kiem++;
        const x = danhGiaLuat(b, id, luat, c, null);
        if (x) {
          dem.khop++;
          if (kq.toHop[c.tenCung] === undefined) kq.toHop[c.tenCung] = [];
          kq.toHop[c.tenCung].push(x);
        }
      }
    }
  }
  return { ...kq, dem };
}

// ═══════════ I. Đợt 8 — 定杂局: 8 cách của ĐẠI HẠN (cachHanRule), đánh giá tại từng đại hạn ═══════════

/**
 * (đúng, dòng mô tả, tên sao khớp) của MỘT điều kiện cách của đại hạn: loại riêng của hạn `hanSauTuoi`
 * = hạn có năm SAU tuổi n (tuoiKetThuc > n); các loại khác đánh giá y như dg() mà không có ngữ cảnh năm.
 */
function dgHan(b: BoDem, d: DkLuat, goc: CungTuVi, han: DaiHan): [boolean, string, string[]] {
  if (d.k === 'hanSauTuoi') {
    const tuoi = d.tuoi ?? 0;
    const dung = han.tuoiKetThuc > tuoi;
    return [
      dung,
      `hạn ${han.tuoiBatDau}–${han.tuoiKetThuc} tuổi có năm sau ${tuoi} tuổi: ` +
        (dung ? `có (${han.tuoiKetThuc} > ${tuoi})` : `không (kết thúc ${han.tuoiKetThuc} ≤ ${tuoi})`) +
        cuoi(dung),
      [],
    ];
  }
  return dg(b, d, goc, null);
}

/** 8 cách 定杂局 của từng đại hạn — đúng thứ tự lsv.daiHan; mỗi hạn 8 cách với trạng thái khớp / không khớp / không dò. */
function cachHan(b: BoDem): CachHanDot7[] {
  const kq: CachHanDot7[] = [];
  for (const han of b.lsv.daiHan) {
    const goc = b.cung.find(c => c.tenCung === han.tenCung) ?? null;
    const doan: DoanGocDot7[] = [];
    for (const [id, rule] of Object.entries(D.cachHanRule)) {
      const d = DOAN[id];
      // thiếu cả dk lẫn khongDo thì every([]) là đúng oan — không được im lặng coi là khớp
      if (!rule.khongDo && (rule.dk ?? []).length === 0) throw new Error(`cachHanRule ${id}: phải có dk hoặc khongDo`);
      const tham = {
        tuoiBatDau: han.tuoiBatDau,
        tuoiKetThuc: han.tuoiKetThuc,
        cung: han.tenCung,
        chi: han.chiCung,
        tenViet: d.tenViet ?? '',
        ten: d.ten ?? '',
        dinhNghiaViet: d.dich.split('\n')[0],
      };
      if (rule.khongDo) {
        doan.push(b.doan(id, b.dien('cachHan', tham), [`không dò: ${rule.khongDo}`], 'không dò'));
        continue;
      }
      let moTa: string[];
      let khop: boolean;
      if (goc === null) {
        moTa = ['lá số không có cung này → sai'];
        khop = false;
      } else {
        const ket = (rule.dk ?? []).map(dk => dgHan(b, dk, goc, han));
        khop = ket.every(x => x[0]);
        moTa = ket.map(x => x[1]);
      }
      if (rule.them) moTa.push(`thêm (engine không kiểm): ${rule.them}`);
      doan.push(b.doan(id, b.dien('cachHan', tham), moTa, khop ? 'khớp' : 'không khớp'));
    }
    kq.push({
      chiSo: han.chiSo,
      tenCung: han.tenCung,
      chiCung: han.chiCung,
      tuoiBatDau: han.tuoiBatDau,
      tuoiKetThuc: han.tuoiKetThuc,
      namBatDau: han.namBatDau,
      namKetThuc: han.namKetThuc,
      doan,
    });
  }
  return kq;
}

// ═══════════ F. Tham khảo theo sao (toàn mục 论诸星同垣 của sao có trong lá số) ═══════════

function thamKhaoSao(b: BoDem, toHop: Record<string, DoanGocDot7[]>, luatKq?: LuatKq): MucSaoDot7[] {
  const lk: LuatKq = luatKq ?? { toHop: {}, han: {}, luu: {} };
  const kq: MucSaoDot7[] = [];
  for (const [khoi, neo] of Object.entries(D.khoiNeo)) {
    const ds = Object.keys(DOAN).filter(i => DOAN[i].tenKhoi === khoi);
    const co: string[] = [];
    if (neo.length > 0) {
      for (const k of neo) for (const c of b.cung) for (const t of b.saoKhop(k, c)) co.push(t);
    }
    if (neo.length > 0 && co.length === 0) continue;
    const doanMuc: DoanGocDot7[] = [];
    for (const [idx, i] of ds.entries()) {
      const k = idx + 1;
      const p = DOAN[i].phanTich;
      let text: string;
      if (p.loai === 'cau' && p.luat) {
        // đợt 8 — câu có bảng luật: nhãn theo chỗ khớp (luật cung → luật hạn → luật lưu)
        const L = p.luat;
        const cho = Object.keys(lk.toHop).filter(c => lk.toHop[c].some(x => x.id === i));
        const han = Object.keys(lk.han).filter(c => lk.han[c].some(x => x.id === i));
        const luu = Object.entries(lk.luu).flatMap(([nam, m]) =>
          Object.keys(m)
            .filter(c => m[c].some(x => x.id === i))
            .map(c => `${nam} · ${c}`)
        );
        if (L.nd) {
          text = `không dò — ${L.nd}`;
        } else if (cho.length > 0) {
          text = `câu có luật điều kiện — khớp ở: ${cho.join(', ')}`;
        } else if (han.length > 0) {
          text = `câu có luật điều kiện (luật hạn) — khớp ở đại hạn: ${han.join(', ')}`;
        } else if (luu.length > 0) {
          text = `câu có luật điều kiện (luật lưu) — khớp năm/cung: ${luu.join(', ')}`;
        } else {
          text =
            'câu có luật điều kiện — không khớp cung nào' +
            (L.nguCanh === 'han' ? ' (luật hạn)' : L.nguCanh === 'luu' ? ' (luật lưu)' : '');
        }
      } else if (p.loai === 'cau') {
        const cungKhop = Object.keys(toHop).filter(c => toHop[c].some(x => x.id === i));
        if (cungKhop.length > 0) {
          text = `câu đơn giản — engine tự ghép ở: ${cungKhop.join(', ')}`;
        } else if (p.donGian && ((p.token ?? []).length >= 2 || (p.chi ?? []).length > 0 || (p.can ?? []).length > 0)) {
          text = 'câu đơn giản — không ghép được cung nào';
        } else if (p.donGian) {
          text = 'câu chỉ nêu một cụm sao, không kèm chi/can — không phải tổ hợp, engine không tự ghép';
        } else {
          text = 'câu có điều kiện engine không kiểm (tham khảo)';
        }
      } else if (p.loai === 'doSang') {
        text = 'dòng độ sáng sách ghi (tham khảo)';
      } else {
        text = 'dòng tiêu đề mục';
      }
      doanMuc.push(b.doan(i, `Luận về ${DOAN[i].tenKhoiViet} — câu ${k}/${ds.length}`, [text]));
    }
    kq.push({
      tenKhoi: khoi,
      tenKhoiViet: DOAN[ds[0]].tenKhoiViet ?? '',
      mucViet: DOAN[ds[0]].tenMucViet,
      neoPresent: duyNhat(co),
      doan: doanMuc,
    });
  }
  return kq;
}

// ═══════════ chay() của oracle ═══════════

/**
 * luuTheoNam = {năm (chuỗi): kết quả lưu niên (luuNienTuVi)} — ngữ cảnh cho 7 câu luật lưu;
 * thiếu thì luật lưu không khớp năm nào (điều kiện lưu báo "không có ngữ cảnh năm").
 */
export function buildLuanDot7(
  lsv: LaSoTuVi,
  cacNam: number[],
  luuTheoNam: Record<string, LuuNienTuViKetQua> = {}
): KetQuaLuanDot7 {
  const b = new BoDem(lsv);
  const toHop = toHopDonGian(b);
  const nam: Record<string, DoanGocDot7[]> = {};
  for (const n of cacNam) nam[String(n)] = namTheoChi(b, n);
  const luat = toHopLuat(b, luuTheoNam);
  return {
    menhChi: menhChi(b),
    saoOChi: saoOChi(b),
    toHop,
    cachCuc: cachCuc(b),
    thamKhao: thamKhao(b),
    nam,
    thamKhaoSao: thamKhaoSao(b, toHop, luat),
    // đợt 8 — bảng luật 论诸星同垣 + 8 cách 定杂局 của từng đại hạn
    toHopLuat: luat.toHop,
    hanLuat: luat.han,
    luuLuat: luat.luu,
    demLuat: luat.dem,
    cachHan: cachHan(b),
  };
}

// ═══════════ đợt 9 — soát bảng luật (port của `--danh-gia` trong oracle) ═══════════

/**
 * TỪNG dòng đánh giá điều kiện của một câu luật tại cung có địa chi `chi`, KỂ CẢ khi câu không khớp (kết quả luận giải
 * chỉ liệt kê câu khớp). Dùng bởi scripts/tu-vi-luan-dot7-phu-luat.ts để tìm xem điều kiện nào của một câu không bao giờ đúng.
 * Chỉ nhận luật cung (luật hạn/lưu cần ngữ cảnh riêng). Trả về null nếu id không có bảng luật điều kiện.
 */
export function danhGiaDieuKienDot7(
  lsv: LaSoTuVi,
  id: string,
  chi: string
): Array<{ k: DkLuat['k']; dung: boolean; dong: string }> | null {
  const d = DOAN[id];
  const luat = d?.phanTich?.luat;
  if (d === undefined || d.nhom !== 'G.toHop' || !luat || luat.nd || luat.nguCanh !== null) return null;
  const b = new BoDem(lsv);
  const goc = b.theoChi[chi];
  const ds = (luat.vong?.length ?? 0) > 0 ? luat.vong!.flatMap(v => v.dk ?? []) : luat.dk ?? [];
  return ds.map(x => {
    const [dung, dong] = dg(b, x, goc, null);
    return { k: x.k, dung, dong };
  });
}
