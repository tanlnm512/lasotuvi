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
 */
import type { CungTuVi, LaSoTuVi, SaoTatCa } from '../tu-vi/types';
import dot7Json from '../../data/tu-vi/luan-giai-dot7.json';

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

type LoaiDk = 'trong' | 'donThu' | 'giap' | 'tup' | 'doi' | 'chi' | 'doSang' | 'laThan';
interface DkCach {
  k: LoaiDk;
  /** với k = 'giap': các nhóm, mỗi nhóm = các tên "một trong"; các k khác: danh sách tên engine */
  sao?: string[] | string[][];
  tatCa?: boolean;
  chi?: string[];
  muc?: string[];
}
interface CachRule {
  id: string;
  tenViet?: string;
  cung?: string[];
  dk?: DkCach[];
  them?: string;
  khongKiem?: string[];
  /** có trường này → cách KHÔNG dò được, ghi lý do */
  khongDo?: string;
}

interface DataDot7 {
  mauChuDe: Record<string, string>;
  khoiViet: Record<string, string>;
  khoiNeo: Record<string, string[]>;
  anhXaSao: Record<string, string[]>; // khoá Hán → [tên engine] ('魁钺' → ['Thiên Khôi','Thiên Việt']; '斗君','岁君' → [])
  anhXaHoa: Record<string, string>; // 'Lộc' → '化禄' …
  anhXaChi: Record<string, string>; // 'Tý' → '子' …
  anhXaCan: Record<string, string>; // 'Giáp' → '甲' …
  cachRule: Record<string, CachRule>; // thứ tự chèn = thứ tự file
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
}

export interface MucSaoDot7 {
  tenKhoi: string;
  tenKhoiViet: string;
  mucViet: string;
  neoPresent: string[];
  doan: DoanGocDot7[];
}

export interface KetQuaLuanDot7 {
  /** Mệnh theo chi: 1 đoạn "được đất" + các đoạn "mất đất" của chi Mệnh */
  menhChi: DoanGocDot7[];
  /** theo tenCung — chỉ cung có vế áp được (được đất / mất đất) */
  saoOChi: Record<string, DoanGocDot7[]>;
  /** theo tenCung — chỉ cung ghép được câu "đơn giản" của 论诸星同垣 */
  toHop: Record<string, DoanGocDot7[]>;
  /** 63 đoạn: 31 cách dò được (+ 7 bài thơ minh họa) + 25 cách không dò */
  cachCuc: DoanGocDot7[];
  /** 1 câu ngũ hành + phú theo giới (84 nam / 17 nữ) + 23 đoạn 论人… + 10 đoạn thập đẳng luận */
  thamKhao: DoanGocDot7[];
  /** theo năm (key = String(năm)) — 3 khối của chi Thái Tuế */
  nam: Record<string, DoanGocDot7[]>;
  /** toàn mục 论诸星同垣 của mọi mục sao có neo trong lá số */
  thamKhaoSao: MucSaoDot7[];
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
 * `sao` của DkCach có hai dạng: k ≠ 'giap' → danh phẳng tên engine; k = 'giap' → các nhóm tên
 * "một trong" (Python truy thẳng d['sao'], TS tách đúng dạng để không cần cast).
 */
function saoDkPhang(d: DkCach): string[] {
  const kq: string[] = [];
  const sao = d.sao;
  if (sao === undefined) return kq;
  for (const x of sao) if (typeof x === 'string') kq.push(x);
  return kq;
}

/** Dạng nhóm của `sao` DkCach (chỉ k = 'giap' có nhóm) */
function saoDkNhom(d: DkCach): string[][] {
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

/** (đúng, dòng mô tả) của MỘT điều kiện cách cục tại cung gốc `goc`. */
function danhGiaDk(b: BoDem, d: DkCach, goc: CungTuVi): [boolean, string] {
  const k = d.k;
  if (k === 'trong') {
    const cacSao = saoDkPhang(d);
    const co: string[] = [];
    for (const s of cacSao) for (const t of b.khopTen(s, goc)) co.push(t);
    const dung = d.tatCa ? cacSao.every(s => b.khopTen(s, goc).length > 0) : co.length > 0;
    const nhan = `${cacSao.join(' + ')}${d.tatCa ? ' (đủ)' : ''}`;
    return [
      dung,
      `trong ${nhan} tại ${goc.tenCung}: ${co.length > 0 ? `có ${duyNhat(co).join(', ')}` : 'không có'} → ${dung ? 'đúng' : 'sai'}`,
    ];
  }
  if (k === 'donThu') {
    const cacSao = saoDkPhang(d);
    const chinh = goc.saoTatCa.filter(s => s.nhom === 'chính tinh').map(s => s.ten);
    const dung = chinh.length === cacSao.length && chinh.every((t, i2) => t === cacSao[i2]);
    return [
      dung,
      `donThu ${cacSao[0]} là chính tinh duy nhất tại ${goc.tenCung}: chính tinh ở cung: ${
        chinh.join(', ') || 'không có'
      } → ${dung ? 'đúng' : 'sai'}`,
    ];
  }
  if (k === 'giap') {
    const cacNhom = saoDkNhom(d);
    const ketQua: string[] = [];
    const vi: string[] = [];
    let dung = true;
    for (const nhom of cacNhom) {
      let tim: [string, CungTuVi] | null = null;
      for (const s of nhom) {
        for (const c of b.ke(goc)) {
          if (b.khopTen(s, c).length > 0) {
            tim = [s, c];
            break;
          }
        }
        if (tim !== null) break;
      }
      if (tim === null) {
        ketQua.push(`${nhom.join(' / ')} không ở cung kề`);
        dung = false;
      } else {
        ketQua.push(`${tim[0]} ở ${tim[1].tenCung} (kề)`);
        vi.push(tim[1].chi);
      }
    }
    if (dung && new Set(vi).size !== 2) {
      dung = false;
      ketQua.push('hai nhóm phải ở hai cung kề khác nhau');
    }
    return [
      dung,
      `giáp ${cacNhom.map(x => x.join(' / ')).join(' | ')} quanh ${goc.tenCung}: ${ketQua.join('; ')} → ${dung ? 'đúng' : 'sai'}`,
    ];
  }
  if (k === 'tup') {
    const cacSao = saoDkPhang(d);
    const dong: string[] = [];
    let dung = true;
    for (const s of cacSao) {
      const tim: Array<[string, string]> = [];
      for (const c of b.tph(goc)) for (const t of b.khopTen(s, c)) tim.push([t, c.tenCung]);
      if (tim.length > 0) {
        dong.push(`${s} — ${duyNhat(tim.map(x => x[0])).join(', ')} ở ${duyNhat(tim.map(x => x[1])).join(', ')}`);
      } else {
        dong.push(`${s} — không có trong tam phương tứ chính`);
        dung = false;
      }
    }
    if (!d.tatCa) dung = dong.some(x => !x.endsWith('không có trong tam phương tứ chính'));
    const nhan = `${cacSao.join(' + ')}${d.tatCa ? ' (đủ)' : ' (ít nhất một)'}`;
    return [
      dung,
      `tup ${nhan} — tam phương tứ chính của ${goc.tenCung}: ${dong.join('; ')} → ${dung ? 'đúng' : 'sai'}`,
    ];
  }
  if (k === 'doi') {
    const cacSao = saoDkPhang(d);
    const co: string[] = [];
    for (const s of cacSao) for (const t of b.khopTen(s, b.doi(goc))) co.push(t);
    const dung = co.length > 0;
    return [
      dung,
      `đối ${cacSao.join(' + ')} — cung đối ${b.doi(goc).tenCung}: ${co.length > 0 ? `có ${co.join(', ')}` : 'không có'} → ${
        dung ? 'đúng' : 'sai'
      }`,
    ];
  }
  if (k === 'chi') {
    const chi = d.chi ?? [];
    const dung = chi.includes(goc.chi);
    return [
      dung,
      `chi ${goc.tenCung} ở ${goc.chi}: ${dung ? 'thuộc' : 'không thuộc'} ${chi.join(', ')} → ${dung ? 'đúng' : 'sai'}`,
    ];
  }
  if (k === 'doSang') {
    // chỉ xét các sao trong danh sách CÓ MẶT ở cung; không sao nào có mặt → sai
    const cacSao = saoDkPhang(d);
    const muc = d.muc ?? [];
    const dong: string[] = [];
    let dung = true;
    for (const s of cacSao) {
      const tim: Array<[SaoTatCa, string]> = [];
      for (const x of goc.saoTatCa) {
        const khop = b.khopTen(s, { saoTatCa: [x] });
        if (khop.length > 0) tim.push([x, khop[0]]);
      }
      if (tim.length === 0) continue;
      for (const [x, nhanX] of tim) {
        const ok = muc.some(m => m === x.doSang);
        dung = dung && ok;
        dong.push(`${nhanX} độ sáng ${x.doSang || 'không ghi'} ∈ ${muc.join(', ')} (${ok ? 'đúng' : 'sai'})`);
      }
    }
    if (dong.length === 0) {
      dung = false;
      dong.push('không sao nào trong danh sách ở ' + goc.tenCung);
    }
    return [
      dung,
      `độ sáng ${cacSao.join(' + ')} tại ${goc.tenCung}: ${dong.join('; ')} → ${dung ? 'đúng' : 'sai'}`,
    ];
  }
  if (k === 'laThan') {
    const than = b.than;
    const dung = than !== null && than.chi === goc.chi;
    return [
      dung,
      `Thân cung tại ${goc.tenCung}: ${than ? `Thân cung là ${than.tenCung}` : 'lá số không có Thân cung'} → ${
        dung ? 'đúng' : 'sai'
      }`,
    ];
  }
  throw new Error(`điều kiện cách cục không biết: ${k}`);
}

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
      const ket = (rule.dk ?? []).map(dk => danhGiaDk(b, dk, goc));
      theoCung.push(ket.every(x => x[0]));
      moTa.push(...ket.map(x => `[${ten}] ${x[1]}`));
    }
    // cách ghi ở Mệnh/Thân (身命): MỘT trong các cung thoả là đủ (any(theo_cung) của oracle)
    const khop = theoCung.some(x => x);
    if (rule.them) moTa.push(`thêm (engine không kiểm): ${rule.them}`);
    moTa.push(...(rule.khongKiem ?? []).map(x => `không kiểm được: ${x}`));
    const chuDe = b.dien('cachCuc', { tenViet, ten: d.ten ?? '', muc: d.tenMucViet, dinhNghiaViet: d.dich.split('\n')[0] });
    const tt: TrangThaiDot7 = khop ? 'khớp' : 'không khớp';
    kq.push(b.doan(id, chuDe, moTa, tt));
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

// ═══════════ F. Tham khảo theo sao (toàn mục 论诸星同垣 của sao có trong lá số) ═══════════

function thamKhaoSao(b: BoDem, toHop: Record<string, DoanGocDot7[]>): MucSaoDot7[] {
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
      if (p.loai === 'cau') {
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

export function buildLuanDot7(lsv: LaSoTuVi, cacNam: number[]): KetQuaLuanDot7 {
  const b = new BoDem(lsv);
  const toHop = toHopDonGian(b);
  const nam: Record<string, DoanGocDot7[]> = {};
  for (const n of cacNam) nam[String(n)] = namTheoChi(b, n);
  return {
    menhChi: menhChi(b),
    saoOChi: saoOChi(b),
    toHop,
    cachCuc: cachCuc(b),
    thamKhao: thamKhao(b),
    nam,
    thamKhaoSao: thamKhaoSao(b, toHop),
  };
}
