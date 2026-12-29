/**
 * LUẬN ĐẠI VẬN + LƯU NIÊN (đợt 5) — máy thực thi quy tắc trong data/rules/van-nam-luan.json.
 *
 * Engine KHÔNG chứa câu luận giải: mỗi `kieu` = id quy tắc, `khoa` = trường hợp, `{tham}` trong
 * chuDe/vanBan do engine điền (hàm `phat`). Quan hệ tất định lấy từ bảng có nguồn (tuong-tac-chi,
 * tuong-tac-can, can-chi, truong-sinh, than-sat.json). Mọi hàm đều thuần — không phụ thuộc thời điểm chạy.
 */
import type {
  Chart,
  DoanVanNam,
  LuanGiaiNam,
  LuanGiaiVan,
  LuanGiaiVanNam,
  NhanQuanHe,
  ThaiTueNam,
  ThanSatGap,
  ToneVanNam,
  TruongKhach,
} from './types';
import {
  CAN,
  CHI,
  BANG_LUC_HAI,
  BANG_LUC_HOP,
  BANG_LUC_XUNG,
  BANG_NGU_HOP_CAN,
  BANG_TAM_HOP,
  TUONG_TAC_CHI_RULES,
  Y_NGHIA_THAP_THAN,
} from './rules';
import { canAmDuong, canNguHanh, chiNguHanh, hanhKhac, hanhSinhRa, tangCanCuaChi } from './can-chi';
import { thapThanCuaCan, thapThanCuaTangCan } from './thap-than';
import { truongSinhTai } from './truong-sinh';
import { trangThaiVuongTuong } from './vuong-tuong';
import { matDoNguHanh } from './dung-than';
import { thaiTueLuuNien } from '../than-sat';
import vanNamLuanJson from '../../data/rules/van-nam-luan.json';

// ==================== DỮ LIỆU (data/rules/van-nam-luan.json — engine chỉ đọc) ====================

interface KhoaQuyTac {
  tone: ToneVanNam;
  vanBan: string;
}

interface QuyTacVanNam {
  id: string;
  nhom: string;
  ten: string;
  loai: 'data' | 'heuristic';
  tone: ToneVanNam;
  coThu: string[];
  chuDe: string;
  params: string[];
  khoa: Record<string, KhoaQuyTac>;
}

interface NhomTuoiData {
  tuoiTu: number;
  tuoiDen: number;
  ten: string;
  giaiDoan: string[];
  tenNhomGiaiDoan: string;
}

export interface VanNamLuanData {
  source: string;
  methodFlag?: string;
  note: string;
  quyUoc: string[];
  theoTuoi: { source?: string; nhom: NhomTuoiData[] };
  coThu: Record<string, { ten: string; nguon: string; trich: string; dich: string }>;
  quyTac: QuyTacVanNam[];
}

/** Object data nguyên bản (coThu + quyTac) — để UI hiện nguyên văn/dịch */
export const VAN_NAM_LUAN = vanNamLuanJson as unknown as VanNamLuanData;

// ==================== HÀM PHÁT ĐOẠN ====================

/** Thay MỌI `{tham}` trong chuDe/vanBan của quy tắc `kieu`/`khoa`; thiếu → throw (không bỏ lặng lẽ) */
function phat(kieu: string, khoa: string, tham: Record<string, string | number>): DoanVanNam {
  const quyTac = VAN_NAM_LUAN.quyTac.find((q) => q.id === kieu);
  if (!quyTac) {
    throw new Error(`Không tìm thấy quy tắc "${kieu}" trong van-nam-luan.json (đã có: ${VAN_NAM_LUAN.quyTac.map((q) => q.id).join(', ')})`);
  }
  const o = quyTac.khoa[khoa];
  if (!o) {
    throw new Error(`Quy tắc "${kieu}" không có khoá "${khoa}" (các khoá có sẵn: ${Object.keys(quyTac.khoa).join(', ')})`);
  }
  // engine chỉ dùng tham số trong danh sách `params` của quy tắc — phần dư bị bỏ qua, không điền vào mẫu
  const thamDung: Record<string, string | number> = {};
  for (const [p, giaTri] of Object.entries(tham)) {
    if (quyTac.params.includes(p)) thamDung[p] = giaTri;
  }
  const dien = (mau: string, tenMau: string): string => {
    const conThieu = [
      ...new Set([...mau.matchAll(/\{([a-zA-Z0-9]+)\}/g)].map((m) => m[1])),
    ].filter((p) => !(p in thamDung));
    if (conThieu.length) {
      throw new Error(`Quy tắc "${kieu}" (${quyTac.ten}) khoá "${khoa}" — ${tenMau} thiếu tham số: ${conThieu.join(', ')}`);
    }
    const kq = mau.replace(/\{([a-zA-Z0-9]+)\}/g, (_, p) => String(thamDung[p]));
    if (kq.includes('{') || kq.includes('}')) {
      throw new Error(`Quy tắc "${kieu}" khoá "${khoa}" — ${tenMau} còn sót placeholder {…} sau khi điền: ${kq}`);
    }
    return kq;
  };
  return {
    chuDe: dien(quyTac.chuDe, 'chuDe'),
    vanBan: dien(o.vanBan, 'vanBan'),
    ruleId: `van-nam-luan/${kieu}/${khoa}`,
    loai: quyTac.loai,
    tone: o.tone,
    coThu: quyTac.coThu,
  };
}

/** Xuất cho test — cùng bản chất với hàm nội bộ `phat` */
export { phat as phatDoanVanNam };

// ==================== HÀM CƠ SỞ ====================

type KhoaTru = 'nien' | 'nguyet' | 'nhat' | 'thoi';
const CAC_TRU: KhoaTru[] = ['nien', 'nguyet', 'nhat', 'thoi'];

const TEN_TRU: Record<KhoaTru, string> = { nien: 'trụ năm', nguyet: 'trụ tháng', nhat: 'trụ ngày', thoi: 'trụ giờ' };
const tenTru = (k: KhoaTru): string => TEN_TRU[k];

/** Vai trò của trụ — cùng giá trị với VAI_TRO_TRU trong luan-giai.ts */
const CUNG_TRU: Record<KhoaTru, string> = {
  nien: 'trụ gốc rễ — phản ánh gia cảnh, tổ tiên và giai đoạn đầu đời',
  nguyet: 'trụ mái nhà — quan trọng nhất vì giữ nguyệt lệnh; nói về cha mẹ, sự nghiệp và trung vận',
  nhat: 'trụ chính mình — cặp nhật can/nhật chi nói về bản thân và mối duyên vợ chồng',
  thoi: 'trụ hậu vận — nói về con cháu, thành quả cuối đời và tương lai xa',
};
const cungTru = (k: KhoaTru): string => CUNG_TRU[k];

const cap = (x: string, y: string): string => `${x}|${y}`;

/** 5 ngũ hành — suy từ 10 thiên can (mỗi hành 2 can) */
const CAC_HANH = [...new Set(CAN.map((c) => canNguHanh(c)))];

/** Hành khắc H (ngược chiều bảng tương khắc) */
function hanhKhacNguoc(hanh: string): string {
  const tim = CAC_HANH.find((h) => hanhKhac(h) === hanh);
  if (!tim) throw new Error(`Không tìm thấy hành khắc ${hanh}`);
  return tim;
}

/** Hành sinh ra H (ngược chiều tương sinh) */
function hanhSinhNguoc(hanh: string): string {
  const tim = CAC_HANH.find((h) => hanhSinhRa(h) === hanh);
  if (!tim) throw new Error(`Không tìm thấy hành sinh ${hanh}`);
  return tim;
}

type QuanHeCanKetQua = 'nguHop' | 'khac' | 'biKhac' | 'sinh' | 'biSinh' | 'dongHanh' | null;
type QuanHeChiKetQua = 'trung' | 'tuHinh' | 'lucHop' | 'banHop' | 'lucXung' | 'hinh' | 'lucHai' | null;

/** Ngũ hợp can a–b → hóa hành (hoặc null) */
function nguHopHoa(a: string, b: string): string | null {
  const hop = BANG_NGU_HOP_CAN.find(
    ({ cap: cp }) => (cp[0] === a && cp[1] === b) || (cp[1] === a && cp[0] === b)
  );
  return hop ? hop.hoa : null;
}

function lucHopHoa(a: string, b: string): string | null {
  const hop = BANG_LUC_HOP.find(
    ({ cap: cp }) => (cp[0] === a && cp[1] === b) || (cp[1] === a && cp[0] === b)
  );
  return hop ? hop.hoa : null;
}

function banHopHoa(a: string, b: string): string | null {
  const bo = BANG_TAM_HOP.find((b0) => b0.bo.includes(a) && b0.bo.includes(b));
  return bo ? bo.hoa : null;
}

/** a là trụ khách, b là trụ gốc: ngũ hợp → a khắc b → b khắc a → a sinh b → b sinh a → cùng hành */
function quanHeCan(a: string, b: string): QuanHeCanKetQua {
  if (nguHopHoa(a, b)) return 'nguHop';
  const hA = canNguHanh(a);
  const hB = canNguHanh(b);
  if (hanhKhac(hA) === hB) return 'khac';
  if (hanhKhac(hB) === hA) return 'biKhac';
  if (hanhSinhRa(hA) === hB) return 'sinh';
  if (hanhSinhRa(hB) === hA) return 'biSinh';
  if (hA === hB) return 'dongHanh';
  return null;
}

/** Trùng/tự hình → lục hợp → lục xung → hình → lục hại → bán hợp (thứ tự như chiQuanHe trong bao-cao-nam.ts) */
export function quanHeChi(a: string, b: string): QuanHeChiKetQua {
  if (a === b) {
    return (TUONG_TAC_CHI_RULES.lucHinh.tuHinh as string[]).includes(a) ? 'tuHinh' : 'trung';
  }
  if (lucHopHoa(a, b)) return 'lucHop';
  if (BANG_LUC_XUNG.includes(cap(a, b)) || BANG_LUC_XUNG.includes(cap(b, a))) return 'lucXung';
  const bo3 = (TUONG_TAC_CHI_RULES.lucHinh.boBaHinh as Array<{ bo: string[]; ten: string }>)
    .filter((h) => h.bo.length === 3)
    .find((h) => h.bo.includes(a) && h.bo.includes(b));
  const voLe = (TUONG_TAC_CHI_RULES.lucHinh.capVoLe as [string, string][]).some(
    ([x, y]) => (x === a && y === b) || (y === a && x === b)
  );
  if (bo3 || voLe) return 'hinh';
  if (BANG_LUC_HAI.includes(cap(a, b)) || BANG_LUC_HAI.includes(cap(b, a))) return 'lucHai';
  if (banHopHoa(a, b)) return 'banHop';
  return null;
}

interface TamHopDuKetQua {
  bo: string[];
  hoa: string;
  /** Hai chi gốc tham gia đủ bộ */
  chiTu: [string, string];
}

/** chiKhách + đúng 2 chi trong chiGoc4 đủ 3 chi của một bộ BANG_TAM_HOP */
function tamHopDu(chiKhach: string, chiGoc4: string[]): TamHopDuKetQua | null {
  for (const bo of BANG_TAM_HOP) {
    if (!bo.bo.includes(chiKhach)) continue;
    const chiTu = bo.bo.filter((c) => c !== chiKhach && chiGoc4.includes(c));
    if (chiTu.length === 2) return { bo: bo.bo, hoa: bo.hoa, chiTu: chiTu as [string, string] };
  }
  return null;
}

/** Can x khắc can y VÀ chi x xung chi y (chanh Thái Tuế — 征) */
function xungKhacCanChi(x: { can: string; chi: string }, y: { can: string; chi: string }): boolean {
  return quanHeCan(x.can, y.can) === 'khac' && quanHeChi(x.chi, y.chi) === 'lucXung';
}

type QuanHeNgu = 'sinhNhat' | 'cungNhat' | 'nhatSinh' | 'khacNhat' | 'biNhatKhac';

const TEN_QUAN_HE_NGU: Record<QuanHeNgu, string> = {
  sinhNhat: 'sinh',
  cungNhat: 'cùng hành với',
  nhatSinh: 'được sinh ra bởi',
  khacNhat: 'khắc',
  biNhatKhac: 'bị khắc bởi',
};

/** Hành so với nhật can: sinh nhật can → sinhNhat; cùng hành → cungNhat; được nhật can sinh → nhatSinh; khắc nhật can → khacNhat; còn lại → biNhatKhac */
function nguHanhVsNhatCan(hanh: string, hanhNhatCan: string): QuanHeNgu {
  if (hanhSinhRa(hanh) === hanhNhatCan) return 'sinhNhat';
  if (hanh === hanhNhatCan) return 'cungNhat';
  if (hanhSinhRa(hanhNhatCan) === hanh) return 'nhatSinh';
  if (hanhKhac(hanh) === hanhNhatCan) return 'khacNhat';
  return 'biNhatKhac';
}

type NhomThapThan = 'tyKiep' | 'xuat' | 'quanSat' | 'an' | 'tai';

const NHOM_THAP_THAN_LABEL: Record<NhomThapThan, string> = {
  tyKiep: 'Tỷ Kiên / Kiếp Tài',
  xuat: 'Thực Thần / Thương Quan',
  quanSat: 'Chính Quan / Thất Sát',
  an: 'Chính Ấn / Thiên Ấn',
  tai: 'Chính Tài / Thiên Tài',
};

/** Tỷ Kiên/Kiếp Tài → tyKiep; Thực Thần/Thương Quan → xuat; Chính Quan/Thất Sát → quanSat; Chính Ấn/Thiên Ấn → an; Chính Tài/Thiên Tài → tai */
function thapThanNhom(thapThan: string): NhomThapThan {
  const bang: Record<string, NhomThapThan> = {
    'Tỷ Kiên': 'tyKiep',
    'Kiếp Tài': 'tyKiep',
    'Thực Thần': 'xuat',
    'Thương Quan': 'xuat',
    'Chính Quan': 'quanSat',
    'Thất Sát': 'quanSat',
    'Chính Ấn': 'an',
    'Thiên Ấn': 'an',
    'Chính Tài': 'tai',
    'Thiên Tài': 'tai',
  };
  const nhom = bang[thapThan];
  if (!nhom) throw new Error(`Thập thần không thuộc nhóm nào: ${thapThan}`);
  return nhom;
}

/** Nhóm thập thần của một HÀNH so với nhật can (dùng cho chi vận — xét theo hành thay vì theo can) */
function thapThanNhomHanh(hanh: string, hanhNhatCan: string): NhomThapThan {
  if (hanh === hanhNhatCan) return 'tyKiep';
  if (hanhSinhRa(hanhNhatCan) === hanh) return 'xuat';
  if (hanhKhac(hanh) === hanhNhatCan) return 'quanSat';
  if (hanhSinhRa(hanh) === hanhNhatCan) return 'an';
  return 'tai';
}

type QuanHeDungThan = 'tro' | 'khacDung' | 'biDungKhac' | 'trungTinh';

export function dungThanQuanHe(hanh: string, hanhDungThan: string): QuanHeDungThan {
  if (hanh === hanhDungThan || hanhSinhRa(hanh) === hanhDungThan) return 'tro';
  if (hanhKhac(hanh) === hanhDungThan) return 'khacDung';
  if (hanhKhac(hanhDungThan) === hanh) return 'biDungKhac';
  return 'trungTinh';
}

/** Tên nhóm giai đoạn trong data ở dạng "nhóm Lâm Quan, Đế Vượng (…)"; câu luật tự viết chữ "nhóm" → bỏ tiền tố */
function boNhom(ten: string): string {
  return ten.replace(/^nhóm /, '');
}

/** Hành ghi vào đoạn đã gộp can + chi: cùng hành thì ghi một, khác hành thì ghi cả hai "Kim / Thổ" */
function hanhGop(hanhCan: string, hanhChi: string): string {
  return hanhCan === hanhChi ? hanhCan : `${hanhCan} / ${hanhChi}`;
}

type NhomGiaiDoan = 'truongSinh' | 'lamQuanDeVuong' | 'suyBenh' | 'tuTuyet' | 'bai' | 'thaiMocDuongQuanDai';

function nhomGiaiDoan(truongSinh: string): NhomGiaiDoan {
  const bang: Record<string, NhomGiaiDoan> = {
    'Trường Sinh': 'truongSinh',
    'Lâm Quan': 'lamQuanDeVuong',
    'Đế Vượng': 'lamQuanDeVuong',
    Suy: 'suyBenh',
    Bệnh: 'suyBenh',
    Tử: 'tuTuyet',
    Tuyệt: 'tuTuyet',
    'Mộc Dục': 'bai',
    Thai: 'thaiMocDuongQuanDai',
    'Mộ': 'thaiMocDuongQuanDai',
    'Dưỡng': 'thaiMocDuongQuanDai',
    'Quan Đới': 'thaiMocDuongQuanDai',
  };
  const nhom = bang[truongSinh];
  if (!nhom) throw new Error(`Giai đoạn trường sinh không xác định: ${truongSinh}`);
  return nhom;
}

/** Thần sát gốc đứng đúng tại chi/can của trụ khách; bỏ trùng theo (id, viTri) */
/**
 * Thần sát của lá số mà trụ khách (vận/năm) "đi tới". Chỉ xét CHI: câu cổ thư c13/c08 nói "Thái Tuế tới"
 * chỗ Lộc Mã quý nhân / hung sát an sẵn — chỗ an là địa chi. Token dạng can (Tú Quý Nhân, Thiên Đức Hợp…)
 * hoặc cặp can-chi (Thập Ách Đại Bại…) là tính chất của trụ gốc, vận/năm không "tới" được.
 */
function satGap(chart: Chart, truong: TruongKhach): ThanSatGap[] {
  const ketQua: ThanSatGap[] = [];
  const daCo = new Set<string>();
  for (const s of chart.thanSat) {
    for (const token of s.ketQua.split(/,\s*/)) {
      if (!(token === truong.chi && CHI.includes(token))) continue;
      const key = `${s.id}|${token}`;
      if (daCo.has(key)) continue;
      daCo.add(key);
      ketQua.push({
        id: s.id,
        ten: s.ten,
        tenHan: s.tenHan,
        loai: s.loai,
        capDo: s.capDo,
        viTri: token,
        gocCo: s.truChua.length > 0,
      });
    }
  }
  return ketQua;
}

/** Trụ khách tính như trụ thứ 5 đứng ngoài tứ trụ */
function lapTruongKhach(chart: Chart, can: string, chi: string): TruongKhach {
  const nhatCan = chart.tuTru.nhat.can;
  const tangCan = tangCanCuaChi(chi);
  return {
    can,
    chi,
    canChi: `${can} ${chi}`,
    hanhCan: canNguHanh(can),
    hanhChi: chiNguHanh(chi),
    thapThanCan: thapThanCuaCan(nhatCan, can),
    tangCan,
    thapThanTangCan: thapThanCuaTangCan(nhatCan, tangCan),
    truongSinh: truongSinhTai(nhatCan, chi),
    vuongTuongCan: trangThaiVuongTuong(chart.tuTru.nguyet.chi, canNguHanh(can)).trangThai,
    vuongTuongChi: trangThaiVuongTuong(chart.tuTru.nguyet.chi, chiNguHanh(chi)).trangThai,
  };
}

function viTruCuaChi(chart: Chart, chi: string): KhoaTru {
  const k = CAC_TRU.find((x) => chart.tuTru[x].chi === chi);
  if (!k) throw new Error(`Không trụ nào mang chi ${chi}`);
  return k;
}

// ==================== NHÃN QUAN HỆ (chỉ dữ kiện, không có câu luận) ====================

/** Nhãn quan hệ chi khách ↔ một trụ gốc/vận */
function nhanChiVsTru(chiKhach: string, chiTru: string, doiTuong: string): NhanQuanHe | null {
  const q = quanHeChi(chiKhach, chiTru);
  switch (q) {
    case 'trung':
    case 'tuHinh':
      // 神峰通考 伏吟 — chi trùng chi trụ là phục ngâm
      return {
        ma: 'phucNgam',
        nhan: q === 'tuHinh' ? 'Phục ngâm (tự hình)' : 'Phục ngâm',
        doiTuong,
        tone: 'hung',
        ruleId: 'than-sat-co-thu/神峰通考·伏吟',
      };
    case 'lucXung':
      // 神峰通考 返吟 — chi xung chi trụ là phản ngâm
      return { ma: 'phanNgam', nhan: 'Phản ngâm', doiTuong, tone: 'hung', ruleId: 'than-sat-co-thu/神峰通考·返吟' };
    case 'lucHop': {
      const hoa = lucHopHoa(chiKhach, chiTru);
      return { ma: 'lucHop', nhan: `Lục hợp${hoa ? ` (hóa ${hoa})` : ''}`, doiTuong, tone: 'cat', ruleId: 'tuong-tac-chi/lucHop' };
    }
    case 'hinh':
      return { ma: 'hinh', nhan: 'Hình', doiTuong, tone: 'hung', ruleId: 'tuong-tac-chi/lucHinh' };
    case 'lucHai':
      return { ma: 'lucHai', nhan: 'Lục hại', doiTuong, tone: 'hung', ruleId: 'tuong-tac-chi/lucHai' };
    case 'banHop':
      return { ma: 'banHop', nhan: `Bán hợp ${banHopHoa(chiKhach, chiTru) ?? ''}`, doiTuong, tone: 'cat', ruleId: 'tuong-tac-chi/tamHop' };
    default:
      return null;
  }
}

/** Nhãn quan hệ can khách ↔ một trụ gốc/vận */
function nhanCanVsTru(canKhach: string, canTru: string, doiTuong: string): NhanQuanHe | null {
  const q = quanHeCan(canKhach, canTru);
  if (q === 'nguHop') {
    return { ma: 'nguHop', nhan: `Ngũ hợp (hóa ${nguHopHoa(canKhach, canTru) ?? ''})`, doiTuong, tone: 'cat', ruleId: 'tuong-tac-can/nguHop' };
  }
  if (q === 'khac') {
    return { ma: 'khac', nhan: `${canKhach} khắc ${canTru}`, doiTuong, tone: 'hung', ruleId: 'tuong-tac-can/quyTacThienKhac' };
  }
  if (q === 'biKhac') {
    return { ma: 'biKhac', nhan: `${canTru} khắc ${canKhach}`, doiTuong, tone: 'trung', ruleId: 'tuong-tac-can/quyTacThienKhac' };
  }
  return null;
}

const toneTheoGiaiDoan = (g: NhomGiaiDoan): ToneVanNam =>
  g === 'truongSinh' || g === 'lamQuanDeVuong' ? 'cat' : g === 'thaiMocDuongQuanDai' ? 'trung' : 'hung';

const toneTheoQuanHeNgu = (r: QuanHeNgu): ToneVanNam =>
  r === 'sinhNhat' || r === 'cungNhat' ? 'cat' : r === 'khacNhat' ? 'hung' : 'trung';

/** Nhãn của trụ khách (vận/năm) ↔ 4 trụ gốc + trường sinh + ngũ hành + thần sát */
function lapNhanKhachVsTruGoc(chart: Chart, truong: TruongKhach, gaps: ThanSatGap[], goi: 'vận' | 'năm'): NhanQuanHe[] {
  const nhan: NhanQuanHe[] = [];
  const nhatCan = chart.tuTru.nhat.can;
  const hanhNhatCan = canNguHanh(nhatCan);

  // chi khách ↔ chi 4 trụ gốc
  for (const k of CAC_TRU) {
    const chiTru = chart.tuTru[k].chi;
    const o = nhanChiVsTru(truong.chi, chiTru, `chi ${tenTru(k)} (${chiTru})`);
    if (o) nhan.push(o);
  }
  // can khách ↔ can 4 trụ gốc
  for (const k of CAC_TRU) {
    const canTru = chart.tuTru[k].can;
    const o = nhanCanVsTru(truong.can, canTru, `can ${tenTru(k)} (${canTru})`);
    if (o) nhan.push(o);
  }
  // trùng cả can chi
  for (const k of CAC_TRU) {
    if (truong.can === chart.tuTru[k].can && truong.chi === chart.tuTru[k].chi) {
      nhan.push({
        ma: 'phucNgam',
        nhan: 'Phục ngâm (trùng cả can chi)',
        doiTuong: tenTru(k),
        tone: 'hung',
        ruleId: 'than-sat-co-thu/神峰通考·伏吟',
      });
    }
  }
  // thiên khắc địa xung
  for (const k of CAC_TRU) {
    if (quanHeCan(truong.can, chart.tuTru[k].can) === 'khac' && quanHeChi(truong.chi, chart.tuTru[k].chi) === 'lucXung') {
      nhan.push({
        ma: 'thienKhacDiaXung',
        nhan: 'Thiên khắc địa xung',
        doiTuong: tenTru(k),
        tone: 'hung',
        ruleId: 'tuong-tac-can + tuong-tac-chi',
      });
    }
  }
  // 12 cung trường sinh của nhật can tại chi khách
  const g = nhomGiaiDoan(truong.truongSinh);
  nhan.push({
    ma: 'truongSinh',
    nhan: `Trường sinh: ${truong.truongSinh}`,
    doiTuong: `nhật can tại chi ${goi}`,
    tone: toneTheoGiaiDoan(g),
    ruleId: 'truong-sinh',
  });
  // ngũ hành của can/chi khách so với nhật can
  const ngu = (h: string, viTri: string): NhanQuanHe => {
    const r = nguHanhVsNhatCan(h, hanhNhatCan);
    return {
      ma: 'nguHanh',
      nhan: `${h} ${TEN_QUAN_HE_NGU[r]} ${hanhNhatCan}`,
      doiTuong: viTri,
      tone: toneTheoQuanHeNgu(r),
      ruleId: 'can-chi.json (ngũ hành tương sinh/khắc)',
    };
  };
  nhan.push(ngu(truong.hanhCan, `can ${goi}`));
  nhan.push(ngu(truong.hanhChi, `chi ${goi}`));
  // thần sát gốc đứng đúng vị trí khách
  for (const x of gaps) {
    nhan.push({
      ma: 'thanSat',
      nhan: x.ten,
      doiTuong: x.viTri,
      tone: x.loai === 'cat' ? 'cat' : x.loai === 'hung' ? 'hung' : 'trung',
      ruleId: 'than-sat.json',
    });
  }
  return nhan;
}

/** Nhãn năm ↔ đại vận (năm là khách so với vận) */
function lapNhanNamVsVan(canVan: string, chiVan: string, canNam: string, chiNam: string): NhanQuanHe[] {
  const nhan: NhanQuanHe[] = [];
  const oChi = nhanChiVsTru(chiNam, chiVan, `chi vận (${chiVan})`);
  if (oChi) nhan.push(oChi);
  const oCan = nhanCanVsTru(canNam, canVan, `can vận (${canVan})`);
  if (oCan) nhan.push(oCan);
  if (canNam === canVan && chiNam === chiVan) {
    nhan.push({
      ma: 'phucNgam',
      nhan: 'Phục ngâm (trùng cả can chi)',
      doiTuong: 'đại vận',
      tone: 'hung',
      ruleId: 'than-sat-co-thu/神峰通考·伏吟',
    });
  }
  if (quanHeCan(canNam, canVan) === 'khac' && quanHeChi(chiNam, chiVan) === 'lucXung') {
    nhan.push({
      ma: 'thienKhacDiaXung',
      nhan: 'Thiên khắc địa xung',
      doiTuong: 'đại vận',
      tone: 'hung',
      ruleId: 'tuong-tac-can + tuong-tac-chi',
    });
  }
  return nhan;
}

// ==================== NHÓM SAO TRONG GỐC (van.cacThan) ====================

type MaNhomThan = 'quan' | 'sat' | 'tai' | 'an' | 'thuc';

interface NhomThanGoc {
  ma: MaNhomThan;
  thanhVien: string[];
  tenThan: string;
  truCuaThan: string;
  hanh: string;
}

const CAC_NHOM_THAN: Array<{ ma: MaNhomThan; thanhVien: string[] }> = [
  { ma: 'quan', thanhVien: ['Chính Quan'] },
  { ma: 'sat', thanhVien: ['Thất Sát'] },
  { ma: 'tai', thanhVien: ['Chính Tài', 'Thiên Tài'] },
  { ma: 'an', thanhVien: ['Chính Ấn', 'Thiên Ấn'] },
  { ma: 'thuc', thanhVien: ['Thực Thần'] },
];

function lapNhomThanGoc(chart: Chart, hanhNhatCan: string): NhomThanGoc[] {
  const hanhNhom: Record<MaNhomThan, string> = {
    quan: hanhKhacNguoc(hanhNhatCan), // Quan/Sát khắc nhật can
    sat: hanhKhacNguoc(hanhNhatCan),
    tai: hanhKhac(hanhNhatCan), // Tài bị nhật can khắc
    an: hanhSinhNguoc(hanhNhatCan), // Ấn sinh nhật can
    thuc: hanhSinhRa(hanhNhatCan), // Thực do nhật can sinh
  };
  const ketQua: NhomThanGoc[] = [];
  for (const { ma, thanhVien } of CAC_NHOM_THAN) {
    const gap: Array<{ ten: string; tru: KhoaTru }> = [];
    for (const k of CAC_TRU) {
      const p = chart.tuTru[k];
      if (thanhVien.includes(p.thapThan)) gap.push({ ten: p.thapThan, tru: k });
      for (const tt of p.thapThanTangCan) {
        if (thanhVien.includes(tt)) gap.push({ ten: tt, tru: k });
      }
    }
    if (gap.length) {
      const tenThan = thanhVien.filter((v) => gap.some((g) => g.ten === v)).join(' / ');
      const tru = [...new Set(gap.map((g) => g.tru))].map(tenTru).join(', ');
      ketQua.push({ ma, thanhVien, tenThan, truCuaThan: tru, hanh: hanhNhom[ma] });
    }
  }
  return ketQua;
}

// ==================== LƯU NIÊN: can chi theo chu kỳ 60 ====================

function canChiCuaNam(nam: number): { can: string; chi: string; canChi: string } {
  const iCan = (((nam - 4) % 10) + 10) % 10;
  const iChi = (((nam - 4) % 12) + 12) % 12;
  return { can: CAN[iCan], chi: CHI[iChi], canChi: `${CAN[iCan]} ${CHI[iChi]}` };
}

// ==================== XÂY LUẬN GIẢI MỖI ĐẠI VẬN ====================

export function buildLuanGiaiVanNam(chart: Chart): LuanGiaiVanNam {
  const nhatCan = chart.tuTru.nhat.can;
  const hanhNhatCan = canNguHanh(nhatCan);
  const canGoc4 = CAC_TRU.map((k) => chart.tuTru[k].can);
  const chiGoc4 = CAC_TRU.map((k) => chart.tuTru[k].chi);
  const hanhDungThan = chart.dungThan.dungThan;
  const namSinh = Number(chart.input.ngayDuong.slice(0, 4));
  const van: LuanGiaiVan[] = [];

  for (const dv of chart.vanMay.daiVan) {
    const [canVan, chiVan] = dv.canChi.split(' ');
    const truong = lapTruongKhach(chart, canVan, chiVan);
    const gapsVan = satGap(chart, truong);
    const hanhCan = truong.hanhCan;
    const hanhChi = truong.hanhChi;
    const chungVan: Record<string, string | number> = {
      canVan,
      chiVan,
      canChiVan: truong.canChi,
      nhatCan,
      hanhNhatCan,
    };
    const doan: DoanVanNam[] = [];

    // ---- B1. nhãn vận ↔ tứ trụ gốc ----
    const nhanVan = lapNhanKhachVsTruGoc(chart, truong, gapsVan, 'vận');

    // ---- B2. Đoạn luận vận — phát theo thứ tự 1→11 ----

    // 1. van.cauTruc — cách xét trụ vận // a01, d01
    doan.push(
      phat('van.cauTruc', 'macDinh', {
        ...chungVan,
        thapThanCan: truong.thapThanCan,
        hanhCan,
        hanhChi,
        tangCan: truong.tangCan.join(', '),
        thapThanTangCan: truong.thapThanTangCan.join(', '),
      })
    );

    // 2. van.thapThan — can và chi vận thuộc nhóm sao nào // d02, e01
    const nc = thapThanNhom(truong.thapThanCan);
    const nh = thapThanNhomHanh(hanhChi, hanhNhatCan);
    if (nc === nh) {
      doan.push(
        phat('van.thapThan', nc, {
          ...chungVan,
          viTri: 'Can và chi vận',
          can: canVan,
          chi: chiVan,
          hanh: hanhGop(hanhCan, hanhChi),
          nhomThapThan: NHOM_THAP_THAN_LABEL[nc],
        })
      );
    } else {
      doan.push(
        phat('van.thapThan', nc, {
          ...chungVan,
          viTri: 'Can vận',
          can: canVan,
          chi: '',
          hanh: hanhCan,
          nhomThapThan: NHOM_THAP_THAN_LABEL[nc],
        })
      );
      doan.push(
        phat('van.thapThan', nh, {
          ...chungVan,
          viTri: 'Chi vận',
          can: '',
          chi: chiVan,
          hanh: hanhChi,
          nhomThapThan: NHOM_THAP_THAN_LABEL[nh],
        })
      );
    }

    // 3. van.cuongNhuc — vận trợ hay khắc hướng thân // d03, c19, c20
    const verd = chart.thanCuongNhuoc.verdict;
    if (verd !== 'can_bang') {
      const verdictVn = verd === 'cuong' ? 'cường' : 'nhược';
      const tro = (h: string): boolean => h === hanhNhatCan || hanhSinhRa(h) === hanhNhatCan;
      const khoaCn = (troH: boolean): string =>
        verd === 'cuong' ? (troH ? 'cuong_lech' : 'cuong_hop') : troH ? 'nhuoc_hop' : 'nhuoc_lech';
      const quanHeCn = (troH: boolean): string => (troH ? 'sinh, trợ' : 'khắc, tiết xuất');
      const troCan = tro(hanhCan);
      const troChi = tro(hanhChi);
      const khoaCan = khoaCn(troCan);
      const khoaChi = khoaCn(troChi);
      if (khoaCan === khoaChi) {
        doan.push(
          phat('van.cuongNhuc', khoaCan, {
            ...chungVan,
            verdict: verdictVn,
            viTri: 'Can và chi vận',
            can: canVan,
            chi: chiVan,
            hanh: hanhGop(hanhCan, hanhChi),
            quanHe: quanHeCn(troCan),
          })
        );
      } else {
        doan.push(
          phat('van.cuongNhuc', khoaCan, {
            ...chungVan,
            verdict: verdictVn,
            viTri: 'Can vận',
            can: canVan,
            chi: '',
            hanh: hanhCan,
            quanHe: quanHeCn(troCan),
          })
        );
        doan.push(
          phat('van.cuongNhuc', khoaChi, {
            ...chungVan,
            verdict: verdictVn,
            viTri: 'Chi vận',
            can: '',
            chi: chiVan,
            hanh: hanhChi,
            quanHe: quanHeCn(troChi),
          })
        );
      }
    }

    // 4. van.thieuThai — hành vận rơi vào chỗ ít/dày nhất trong tứ trụ // c30, c31, c31b
    const md = matDoNguHanh(canGoc4, chiGoc4);
    const cacCapHanh = Object.entries(md);
    const minV = Math.min(...cacCapHanh.map(([, v]) => v));
    const maxV = Math.max(...cacCapHanh.map(([, v]) => v));
    const itNhat =
      cacCapHanh.filter(([, v]) => v === minV).length === 1
        ? (cacCapHanh.find(([, v]) => v === minV) as [string, number])[0]
        : null;
    const dayNhat =
      cacCapHanh.filter(([, v]) => v === maxV).length === 1
        ? (cacCapHanh.find(([, v]) => v === maxV) as [string, number])[0]
        : null;
    const khoaThieu = (h: string): 'thieu' | 'thai' | null =>
      itNhat !== null && h === itNhat ? 'thieu' : dayNhat !== null && h === dayNhat ? 'thai' : null;
    const nhanThieu = (khoa: 'thieu' | 'thai'): string => (khoa === 'thieu' ? 'ít nhất' : 'dày nhất');
    const kThieuCan = khoaThieu(hanhCan);
    const kThieuChi = khoaThieu(hanhChi);
    if (kThieuCan !== null && kThieuCan === kThieuChi) {
      doan.push(
        phat('van.thieuThai', kThieuCan, {
          ...chungVan,
          viTri: 'Can và chi vận',
          can: canVan,
          chi: chiVan,
          hanh: hanhCan,
          thieuThai: nhanThieu(kThieuCan),
        })
      );
    } else {
      if (kThieuCan !== null) {
        doan.push(
          phat('van.thieuThai', kThieuCan, {
            ...chungVan,
            viTri: 'Can vận',
            can: canVan,
            chi: '',
            hanh: hanhCan,
            thieuThai: nhanThieu(kThieuCan),
          })
        );
      }
      if (kThieuChi !== null) {
        doan.push(
          phat('van.thieuThai', kThieuChi, {
            ...chungVan,
            viTri: 'Chi vận',
            can: '',
            chi: chiVan,
            hanh: hanhChi,
            thieuThai: nhanThieu(kThieuChi),
          })
        );
      }
    }

    // 5. van.truongSinh — nhật can tại chi vận // a04, c18, d04
    doan.push(phat('van.truongSinh', nhomGiaiDoan(truong.truongSinh), { ...chungVan, truongSinh: truong.truongSinh }));

    // 6. van.tuoi — lứa tuổi × giai đoạn của chi vận // c21, c22
    const tuoiVan = Math.round((dv.startAge + dv.endAge) / 2);
    const nhomTuoi = VAN_NAM_LUAN.theoTuoi.nhom.find((n) => tuoiVan >= n.tuoiTu && tuoiVan <= n.tuoiDen);
    if (nhomTuoi) {
      const nhomGiaiChi = VAN_NAM_LUAN.theoTuoi.nhom.find((n) => n.giaiDoan.includes(truong.truongSinh));
      if (nhomGiaiChi) {
        const khoaTuoi = nhomTuoi.giaiDoan.includes(truong.truongSinh) ? 'hop' : 'lech';
        doan.push(
          phat('van.tuoi', khoaTuoi, {
            ...chungVan,
            tuoi: tuoiVan,
            nhomTuoi: nhomTuoi.ten,
            // tenNhomGiaiDoan trong data đã có chữ "nhóm " ở đầu, câu luật cũng viết "nhóm {…}" → bỏ một
            giaiHop: boNhom(nhomTuoi.tenNhomGiaiDoan),
            giaiDoanChi: boNhom(nhomGiaiChi.tenNhomGiaiDoan),
          })
        );
      }
    }

    // 7. van.cacThan — hành vận × các nhóm sao có trong gốc // a02, a03
    const cacNhomGoc = lapNhomThanGoc(chart, hanhNhatCan);
    for (const nhom of cacNhomGoc) {
      const khoaViTri = (laCan: boolean, h: string): Array<{ khoa: string }> => {
        const tt = laCan ? [truong.thapThanCan] : truong.thapThanTangCan;
        const out: Array<{ khoa: string }> = [];
        let khoa: string | null = null;
        switch (nhom.ma) {
          case 'quan':
            khoa = hanhSinhRa(h) === nhom.hanh ? 'quan_sinh' : hanhKhac(h) === nhom.hanh ? 'quan_thuong' : null;
            break;
          case 'sat':
            khoa =
              hanhKhac(h) === nhom.hanh
                ? 'sat_che'
                : h === nhom.hanh || hanhSinhRa(h) === nhom.hanh
                  ? 'sat_tro'
                  : null;
            break;
          case 'tai':
            khoa =
              h === nhom.hanh || hanhSinhRa(h) === nhom.hanh
                ? 'tai_phu'
                : hanhKhac(h) === nhom.hanh
                  ? 'tai_kiep'
                  : null;
            break;
          case 'an':
            khoa =
              h === nhom.hanh || hanhSinhRa(h) === nhom.hanh
                ? 'an_vuong'
                : hanhKhac(h) === nhom.hanh
                  ? 'an_suy'
                  : null;
            break;
          case 'thuc':
            khoa =
              h === nhom.hanh || hanhSinhRa(h) === nhom.hanh
                ? 'thuc_sinh'
                : hanhKhac(h) === nhom.hanh
                  ? 'thuc_tieu'
                  : null;
            break;
        }
        if (khoa) out.push({ khoa });
        // vị trí mang đúng sao ấy trong gốc // a02
        if (nhom.ma === 'quan' && tt.includes('Chính Quan')) out.push({ khoa: 'coQuan_lenQuan' });
        if (nhom.ma === 'tai' && tt.some((x) => nhom.thanhVien.includes(x))) out.push({ khoa: 'coTai_lenTai' });
        return out;
      };
      const oCan = khoaViTri(true, hanhCan);
      const oChi = khoaViTri(false, hanhChi);
      const cacKhoa = [...new Set([...oCan.map((o) => o.khoa), ...oChi.map((o) => o.khoa)])];
      for (const khoa of cacKhoa) {
        const coCan = oCan.some((o) => o.khoa === khoa);
        const coChi = oChi.some((o) => o.khoa === khoa);
        const caHai = coCan && coChi;
        doan.push(
          phat('van.cacThan', khoa, {
            ...chungVan,
            viTri: caHai ? 'Can và chi vận' : coCan ? 'Can vận' : 'Chi vận',
            can: coCan ? canVan : '',
            chi: coChi ? chiVan : '',
            hanh: caHai ? hanhGop(hanhCan, hanhChi) : coCan ? hanhCan : hanhChi,
            tenThan: nhom.tenThan,
            truCuaThan: nhom.truCuaThan,
          })
        );
      }
    }

    // 8. van.chiGoc — chi vận gặp từng chi gốc // a05, c23, c27, b05, c28, c25, e03–e07, c11
    const tamDu = tamHopDu(chiVan, chiGoc4);
    if (tamDu) {
      const [c1, c2] = tamDu.chiTu;
      const k1 = viTruCuaChi(chart, c1);
      const k2 = viTruCuaChi(chart, c2);
      doan.push(
        phat('van.chiGoc', 'tamHop', {
          ...chungVan,
          chiTru: `${c1} (${tenTru(k1)}), ${c2} (${tenTru(k2)})`,
          tenTru: `${tenTru(k1)}, ${tenTru(k2)}`,
          cungTru: `${cungTru(k1)}, ${cungTru(k2)}`,
          nhan: `cộng đủ bộ tam hợp ${tamDu.hoa}`,
        })
      );
    }
    for (const k of CAC_TRU) {
      const chiTru = chart.tuTru[k].chi;
      const q = quanHeChi(chiVan, chiTru);
      if (!q) continue;
      let khoa: string;
      let nhan: string;
      if (q === 'lucHop') {
        khoa = 'lucHop';
        nhan = 'lục hợp';
      } else if (q === 'banHop') {
        if (tamDu && tamDu.chiTu.includes(chiTru)) continue; // cặp đã nằm trong đoạn tam hợp đủ
        khoa = 'banHop';
        nhan = `bán hợp ${banHopHoa(chiVan, chiTru) ?? ''}`;
      } else if (q === 'hinh') {
        khoa = 'hinh';
        nhan = 'hình';
      } else if (q === 'lucHai') {
        khoa = 'lucHai';
        nhan = 'lục hại';
      } else if (q === 'trung' || q === 'tuHinh') {
        khoa = 'phucNgam';
        nhan = 'phục ngâm';
      } else {
        khoa = 'phanNgam';
        nhan = 'phản ngâm';
      }
      doan.push(
        phat('van.chiGoc', khoa, {
          ...chungVan,
          chiTru,
          tenTru: tenTru(k),
          cungTru: cungTru(k),
          nhan,
        })
      );
    }

    // 9. van.thanSatGap — sát gốc mà chi vận đi tới // a05, c13, c15, c26, c28, d04, c24, c16
    const phatSatGapVan = (): DoanVanNam[] => {
      const out: DoanVanNam[] = [];
      const dsCat = gapsVan
        .filter((g) => g.loai === 'cat' || g.loai === 'trung')
        .map((g) => `${g.ten} (${g.viTri})`)
        .join(', ');
      const dsHung = gapsVan
        .filter((g) => g.loai === 'hung')
        .map((g) => `${g.ten} (${g.viTri})`)
        .join(', ');
      const gocCo = gapsVan.length > 0 && gapsVan.every((g) => g.gocCo) ? 'có' : 'không';
      const tham = { ...chungVan, viTri: `chi ${chiVan}`, dsCat, dsHung, gocCo };
      if (dsCat) out.push(phat('van.thanSatGap', 'cat', tham));
      if (dsHung) out.push(phat('van.thanSatGap', 'hung', tham));
      // câu "đi tới đúng chỗ Không Vong {dsHung}" chỉ được liệt kê sao Không Vong, không kéo theo mọi hung sát
      const dsKhongVong = gapsVan.filter((g) => g.id === 'khongVong').map((g) => `${g.ten} (${g.viTri})`).join(', ');
      if (dsKhongVong) out.push(phat('van.thanSatGap', 'khongVong', { ...tham, dsHung: dsKhongVong }));
      return out;
    };
    doan.push(...phatSatGapVan());

    // 10. van.nguHanh — quan hệ hành vận với nhật can // c05
    const rNguCan = nguHanhVsNhatCan(hanhCan, hanhNhatCan);
    const rNguChi = nguHanhVsNhatCan(hanhChi, hanhNhatCan);
    if (rNguCan === rNguChi) {
      doan.push(
        phat('van.nguHanh', rNguCan, {
          ...chungVan,
          viTri: 'Can và chi vận',
          can: canVan,
          chi: chiVan,
          hanh: hanhGop(hanhCan, hanhChi),
          quanHe: TEN_QUAN_HE_NGU[rNguCan],
        })
      );
    } else {
      doan.push(
        phat('van.nguHanh', rNguCan, {
          ...chungVan,
          viTri: 'Can vận',
          can: canVan,
          chi: '',
          hanh: hanhCan,
          quanHe: TEN_QUAN_HE_NGU[rNguCan],
        })
      );
      doan.push(
        phat('van.nguHanh', rNguChi, {
          ...chungVan,
          viTri: 'Chi vận',
          can: '',
          chi: chiVan,
          hanh: hanhChi,
          quanHe: TEN_QUAN_HE_NGU[rNguChi],
        })
      );
    }

    // 11. van.dungThan — hành vận so với dụng thần // a02
    const dNguCan = dungThanQuanHe(hanhCan, hanhDungThan);
    const dNguChi = dungThanQuanHe(hanhChi, hanhDungThan);
    if (dNguCan === dNguChi) {
      doan.push(
        phat('van.dungThan', dNguCan, {
          ...chungVan,
          viTri: 'Can và chi vận',
          can: canVan,
          chi: chiVan,
          hanh: hanhGop(hanhCan, hanhChi),
          dungThan: hanhDungThan,
        })
      );
    } else {
      doan.push(
        phat('van.dungThan', dNguCan, {
          ...chungVan,
          viTri: 'Can vận',
          can: canVan,
          chi: '',
          hanh: hanhCan,
          dungThan: hanhDungThan,
        })
      );
      doan.push(
        phat('van.dungThan', dNguChi, {
          ...chungVan,
          viTri: 'Chi vận',
          can: '',
          chi: chiVan,
          hanh: hanhChi,
          dungThan: hanhDungThan,
        })
      );
    }

    // ---- B3. Mỗi năm trong vận (startYear..endYear) ----
    const cacNam: LuanGiaiNam[] = [];
    for (let nam = dv.startYear; nam <= dv.endYear; nam++) {
      const tuoi = nam - namSinh + 1;
      const { can: canNam, chi: chiNam, canChi: canChiNam } = canChiCuaNam(nam);
      const truongNam = lapTruongKhach(chart, canNam, chiNam);
      const gapsNam = satGap(chart, truongNam);
      const hanhNam = truongNam.hanhCan;
      const hanhChiNam = truongNam.hanhChi;
      const chungNam: Record<string, string | number> = { nam, tuoi, canNam, chiNam, canChiNam };
      const doanNam: DoanVanNam[] = [];

      // nhãn năm ↔ đại vận + năm ↔ tứ trụ gốc
      const namVan = lapNhanNamVsVan(canVan, chiVan, canNam, chiNam);
      const namGoc = lapNhanKhachVsTruGoc(chart, truongNam, gapsNam, 'năm');

      // 1. nam.cauTruc — cách xét trụ năm // d01, a01
      doanNam.push(
        phat('nam.cauTruc', 'macDinh', {
          ...chungNam,
          thapThanNam: truongNam.thapThanCan,
          hanhNam,
          hanhChiNam,
          nhatCan,
          hanhNhatCan,
          tangCan: truongNam.tangCan.join(', '),
          thapThanTangCan: truongNam.thapThanTangCan.join(', '),
        })
      );

      // 2. nam.thapThan — ý nghĩa thập thần của can năm // d01
      doanNam.push(
        phat('nam.thapThan', 'macDinh', {
          ...chungNam,
          thapThanNam: truongNam.thapThanCan,
          yNghia: Y_NGHIA_THAP_THAN[truongNam.thapThanCan].replace(/[.!?]+$/, ''), // câu luật tự kết thúc bằng dấu chấm
        })
      );

      // 3. nam.binhLam — tuế vận bịnh lâm: năm trùng cả can chi với vận // a09, e08
      const coBinhLam = canNam === canVan && chiNam === chiVan;
      if (coBinhLam) {
        const viTriDuongNhan = (chart.thanSat.find((s) => s.id === 'duongNhan')?.ketQua ?? '')
          .split(/,\s*/)
          .includes(chiNam);
        const nhomCan = thapThanNhom(truongNam.thapThanCan);
        const nhomTang = truongNam.thapThanTangCan.map(thapThanNhom);
        const coHung =
          nhomCan === 'tyKiep' || nhomCan === 'quanSat' ||
          nhomTang.some((x) => x === 'tyKiep' || x === 'quanSat') ||
          viTriDuongNhan;
        const coCat =
          !coHung &&
          ((nhomCan === 'tai' || nhomCan === 'an') || nhomTang.some((x) => x === 'tai' || x === 'an'));
        const khoaBinhLam = coHung ? 'hungNhan' : coCat ? 'catNhan' : 'khac';
        const thapThanKhacNhom = truongNam.thapThanTangCan.filter((tt) => thapThanNhom(tt) !== nhomCan);
        doanNam.push(
          phat('nam.binhLam', khoaBinhLam, {
            ...chungNam,
            canChi: canChiNam,
            thapThan:
              `${truongNam.thapThanCan} (can)` + (thapThanKhacNhom.length ? ` / ${thapThanKhacNhom.join(' / ')}` : ''),
            duongNhan: viTriDuongNhan ? ` — chi ${chiNam} là Dương nhận của nhật can` : '',
          })
        );
      }

      // 4. nam.chanThaiTue — năm trùng trụ năm gốc // a08
      if (canNam === chart.tuTru.nien.can && chiNam === chart.tuTru.nien.chi) {
        const moTa: string[] = [];
        let coHoa = false;
        let coXung = false;
        const xetChi = (chiTru: string, tenDoi: string): void => {
          const q = quanHeChi(chiNam, chiTru);
          if (q === 'lucHop') {
            coHoa = true;
            moTa.push(`chi năm lục hợp chi ${tenDoi}`);
          } else if (q === 'lucXung') {
            coXung = true;
            moTa.push(`chi năm lục xung chi ${tenDoi}`);
          } else if (q === 'hinh') {
            coXung = true;
            moTa.push(`chi năm hình chi ${tenDoi}`);
          } else if (q === 'lucHai') {
            coXung = true;
            moTa.push(`chi năm lục hại chi ${tenDoi}`);
          }
        };
        const xetCan = (canTru: string, tenDoi: string): void => {
          const q = quanHeCan(canNam, canTru);
          if (q === 'nguHop') {
            coHoa = true;
            moTa.push(`can năm ngũ hợp can ${tenDoi}`);
          } else if (q === 'khac') {
            coXung = true;
            moTa.push(`can năm khắc can ${tenDoi}`);
          }
        };
        const xetHanh = (hanhDoi: string, tenDoi: string): void => {
          if (hanhSinhRa(hanhNam) === hanhDoi) {
            coHoa = true;
            moTa.push(`hành năm sinh hành ${tenDoi}`);
          }
        };
        xetChi(chiVan, 'vận');
        xetCan(canVan, 'vận');
        xetHanh(hanhCan, 'vận');
        xetChi(chart.tuTru.nhat.chi, 'ngày');
        xetCan(nhatCan, 'ngày');
        xetHanh(hanhNhatCan, 'ngày');
        // a08: "hòa thuận thì cát; NẾU gặp hình xung phá hại, tương chiến khắc thì hung" → vừa hòa vừa xung thì luận xung
        doanNam.push(
          phat('nam.chanThaiTue', coXung ? 'xung' : coHoa ? 'hoa' : 'trung', {
            ...chungNam,
            canChi: canChiNam,
            nhan: moTa.length ? moTa.join('; ') : 'không có quan hệ hợp hay xung',
          })
        );
      }

      // 5. nam.nhatNamTuongBinh — năm trùng trụ ngày // a10
      if (canNam === nhatCan && chiNam === chart.tuTru.nhat.chi) {
        doanNam.push(phat('nam.nhatNamTuongBinh', 'macDinh', { ...chungNam, canChi: canChiNam }));
      }

      // 6. nam.chanh — chanh Thái Tuế: xung khắc chéo // a08, d13
      const truNgay = { can: nhatCan, chi: chart.tuTru.nhat.chi };
      const truVan = { can: canVan, chi: chiVan };
      const truNam = { can: canNam, chi: chiNam };
      const coChanhNhat = xungKhacCanChi(truNgay, truNam);
      const coChanhNam = xungKhacCanChi(truNam, truNgay);
      if (coChanhNhat) {
        doanNam.push(phat('nam.chanh', 'nhat', { ...chungNam, canChi: canChiNam, doiTuong: 'trụ ngày' }));
      }
      if (xungKhacCanChi(truVan, truNam)) {
        doanNam.push(phat('nam.chanh', 'van', { ...chungNam, canChi: canChiNam, doiTuong: `đại vận ${truong.canChi}` }));
      }
      if (coChanhNam) {
        doanNam.push(phat('nam.chanh', 'nam', { ...chungNam, canChi: canChiNam, doiTuong: 'trụ ngày' }));
      }

      // 7. nam.tuVan — quan hệ năm ↔ vận (bỏ qua nếu đã phát bịnh lâm) // a06, a14, b01–b06, c04, c17, c29, d05–d07, d11, d14, e01, a13, b03
      if (!coBinhLam) {
        const qCanVanNam = quanHeCan(canVan, canNam);
        const qChiNamVan = quanHeChi(chiNam, chiVan);
        // cấp can đã có khoá khắc riêng (canVanKhacNam/canNamKhacVan) thì câu `khac` chung chỉ lặp lại ý + trích dẫn → không phát nữa
        const khacCapCan = qCanVanNam === 'khac' || quanHeCan(canNam, canVan) === 'khac';
        const cacKhoaTuVan: Array<{ khoa: string; nhan: string; ok: boolean }> = [
          { khoa: 'canVanKhacNam', nhan: 'vận khắc năm', ok: qCanVanNam === 'khac' },
          { khoa: 'canNamKhacVan', nhan: 'năm khắc vận', ok: quanHeCan(canNam, canVan) === 'khac' },
          { khoa: 'chiXung', nhan: 'năm xung vận', ok: qChiNamVan === 'lucXung' },
          { khoa: 'chiTrung', nhan: 'Thái Tuế áp vận', ok: chiNam === chiVan },
          { khoa: 'canHop', nhan: 'vận hợp can năm', ok: qCanVanNam === 'nguHop' },
          { khoa: 'chiHop', nhan: 'chi năm hợp chi vận', ok: qChiNamVan === 'lucHop' || qChiNamVan === 'banHop' },
          {
            khoa: 'sinh',
            nhan: 'vận năm tương sinh',
            ok: hanhSinhRa(hanhCan) === hanhNam || hanhSinhRa(hanhNam) === hanhCan,
          },
          {
            khoa: 'khac',
            nhan: 'vận năm tương khắc',
            ok:
              !khacCapCan &&
              (hanhKhac(hanhCan) === hanhNam ||
                hanhKhac(hanhNam) === hanhCan ||
                hanhKhac(hanhChi) === hanhChiNam ||
                hanhKhac(hanhChiNam) === hanhChi),
          },
          { khoa: 'hinh', nhan: 'chi năm hình chi vận', ok: qChiNamVan === 'hinh' },
          { khoa: 'hai', nhan: 'chi năm lục hại chi vận', ok: qChiNamVan === 'lucHai' },
        ];
        for (const { khoa, nhan: nhanTuVan, ok } of cacKhoaTuVan) {
          if (!ok) continue;
          doanNam.push(
            phat('nam.tuVan', khoa, { ...chungNam, canVan, chiVan, canChiVan: truong.canChi, nhan: nhanTuVan })
          );
        }
      }

      // 8. nam.nhatPhamTueQuan — can ngày khắc can năm // a06, a07, a11, d08–d10, e02
      if (quanHeCan(canNam, nhatCan) === 'biKhac' && !coChanhNhat) {
        const cachCuu: string[] = [];
        let cuuChe: string | null = null;
        let cuuHop: string | null = null;
        // đợt 13 — tách nguồn cứu: 3 trụ gốc trước, can đại vận sau (nhãn phải nói đúng dữ kiện)
        let cuuCheNguonVan = false;
        for (const x of [chart.tuTru.nien.can, chart.tuTru.nguyet.can, chart.tuTru.thoi.can]) {
          if (x === nhatCan) continue;
          if (!cuuChe && hanhKhac(canNguHanh(x)) === hanhNhatCan) cuuChe = x;
          if (!cuuHop && quanHeCan(x, canNam) === 'nguHop') cuuHop = x;
        }
        if (!cuuChe && canVan !== nhatCan && hanhKhac(canNguHanh(canVan)) === hanhNhatCan) {
          cuuChe = canVan;
          cuuCheNguonVan = true;
        }
        if (!cuuHop && quanHeCan(canVan, canNam) === 'nguHop') cuuHop = canVan;
        if (cuuChe) cachCuu.push(cuuCheNguonVan ? `đại vận có can ${cuuChe} khắc chế nhật can` : `trụ gốc có can ${cuuChe} khắc chế nhật can`);
        if (cuuHop) cachCuu.push(`có can ${cuuHop} hợp với can năm`);
        const amDuongNhat = canAmDuong(nhatCan);
        doanNam.push(
          phat('nam.nhatPhamTueQuan', cachCuu.length ? 'coCuu' : amDuongNhat === 'dương' ? 'duongCan' : 'amCan', {
            ...chungNam,
            canNhat: nhatCan,
            nhatCan,
            thapThanNam: truongNam.thapThanCan,
            amDuongNhat: `${amDuongNhat} can`,
            cachCuu: cachCuu.join('; '),
          })
        );
        // can ngày khắc can năm (nhật phạm tuế quân) mà hành can năm lại là hành dụng thần // a11
        if (hanhNam === hanhDungThan) {
          doanNam.push(phat('nam.tueLaDungThan', 'macDinh', { ...chungNam, hanhNam, dungThan: hanhDungThan }));
        }
      }

      // 9. nam.tueThuongNhat — can năm khắc can ngày // a06, a07
      if (quanHeCan(canNam, nhatCan) === 'khac' && !coChanhNam) {
        doanNam.push(
          phat('nam.tueThuongNhat', 'macDinh', {
            ...chungNam,
            canNam,
            canNhat: nhatCan,
            nhatCan,
            thapThanNam: truongNam.thapThanCan,
          })
        );
      }

      // 10. nam.huyKhi — can năm ngũ hợp can ngày/giờ // a13, d14
      if (quanHeCan(canNam, nhatCan) === 'nguHop') {
        doanNam.push(phat('nam.huyKhi', 'nhat', { ...chungNam, canTru: nhatCan, tenTru: tenTru('nhat') }));
      }
      if (quanHeCan(canNam, chart.tuTru.thoi.can) === 'nguHop') {
        doanNam.push(
          phat('nam.huyKhi', 'gio', { ...chungNam, canTru: chart.tuTru.thoi.can, tenTru: tenTru('thoi') })
        );
      }

      // 11. nam.phucNgamGoc — chi năm trùng chi gốc // e03, e05–e07, c11, a12, c09, d12
      for (const k of ['nien', 'nhat', 'nguyet', 'thoi'] as KhoaTru[]) {
        if (chiNam !== chart.tuTru[k].chi) continue;
        if (k === 'nien' && canNam === chart.tuTru.nien.can) continue;
        if (k === 'nhat' && canNam === nhatCan) continue;
        doanNam.push(
          phat('nam.phucNgamGoc', k, {
            ...chungNam,
            chiTru: chart.tuTru[k].chi,
            tenTru: tenTru(k),
            cungTru: cungTru(k),
          })
        );
      }

      // 12. nam.phanNgamGoc — chi năm xung chi gốc // e04, e05–e07, c11, a12, c12, a11, d12, c06
      for (const k of CAC_TRU) {
        if (quanHeChi(chiNam, chart.tuTru[k].chi) === 'lucXung') {
          doanNam.push(
            phat('nam.phanNgamGoc', k, {
              ...chungNam,
              chiTru: chart.tuTru[k].chi,
              tenTru: tenTru(k),
              cungTru: cungTru(k),
            })
          );
        }
      }

      // 13. nam.xungGocDaCo — cặp xung vốn có trong tứ trụ // a11
      const kXungDaCo = CAC_TRU.find((k) => quanHeChi(chiNam, chart.tuTru[k].chi) === 'lucXung');
      if (kXungDaCo && chiGoc4.includes(chiNam)) {
        doanNam.push(
          phat('nam.xungGocDaCo', 'macDinh', {
            ...chungNam,
            chiTru: chart.tuTru[kXungDaCo].chi,
            tenTru: tenTru(kXungDaCo),
            capXung: `${chiNam}–${chart.tuTru[kXungDaCo].chi}`,
          })
        );
      }

      // 14. nam.hopNgayGio — năm hợp chi ngày/giờ // c01, d07
      const tamDuNam = tamHopDu(chiNam, chiGoc4);
      for (const k of ['nhat', 'thoi'] as KhoaTru[]) {
        const chiTru = chart.tuTru[k].chi;
        const khoaHop = k === 'nhat' ? 'nhat' : 'gio';
        if (tamDuNam && tamDuNam.chiTu.includes(chiTru)) {
          doanNam.push(
            phat('nam.hopNgayGio', khoaHop, { ...chungNam, chiTru, tenTru: tenTru(k), loaiHop: 'cộng đủ tam hợp' })
          );
        } else if (quanHeChi(chiNam, chiTru) === 'lucHop') {
          doanNam.push(
            phat('nam.hopNgayGio', khoaHop, { ...chungNam, chiTru, tenTru: tenTru(k), loaiHop: 'lục hợp' })
          );
        }
      }

      // 15. nam.theoTru — chi năm hình/hại chi gốc // c12, a06
      for (const k of CAC_TRU) {
        const q = quanHeChi(chiNam, chart.tuTru[k].chi);
        if (q === 'hinh' || q === 'lucHai') {
          doanNam.push(
            phat('nam.theoTru', q === 'hinh' ? 'hinh' : 'hai', {
              ...chungNam,
              chiTru: chart.tuTru[k].chi,
              tenTru: tenTru(k),
              cungTru: cungTru(k),
              quanHe: q === 'hinh' ? 'hình' : 'hại',
            })
          );
        }
      }

      // 16. nam.nguHanh — quan hệ hành năm với nhật can // c05
      const rNguNamCan = nguHanhVsNhatCan(hanhNam, hanhNhatCan);
      const rNguNamChi = nguHanhVsNhatCan(hanhChiNam, hanhNhatCan);
      const thamNguNam = { ...chungNam, hanhNam, hanhChiNam, nhatCan, hanhNhatCan };
      if (rNguNamCan === rNguNamChi) {
        doanNam.push(
          phat('nam.nguHanh', rNguNamCan, {
            ...thamNguNam,
            viTri: 'Can và chi năm',
            can: canNam,
            chi: chiNam,
            hanh: hanhGop(hanhNam, hanhChiNam),
            quanHe: TEN_QUAN_HE_NGU[rNguNamCan],
          })
        );
      } else {
        doanNam.push(
          phat('nam.nguHanh', rNguNamCan, {
            ...thamNguNam,
            viTri: 'Can năm',
            can: canNam,
            chi: '',
            hanh: hanhNam,
            quanHe: TEN_QUAN_HE_NGU[rNguNamCan],
          })
        );
        doanNam.push(
          phat('nam.nguHanh', rNguNamChi, {
            ...thamNguNam,
            viTri: 'Chi năm',
            can: '',
            chi: chiNam,
            hanh: hanhChiNam,
            quanHe: TEN_QUAN_HE_NGU[rNguNamChi],
          })
        );
      }

      // 17. nam.truongSinh — nhật can tại chi năm // c28, c07
      const giaiNam = truongNam.truongSinh;
      const thamTruongNam = { ...chungNam, chiNam, nhatCan, truongSinh: giaiNam };
      if (giaiNam === 'Tử' || giaiNam === 'Tuyệt' || giaiNam === 'Mộc Dục' || giaiNam === 'Bệnh') {
        doanNam.push(phat('nam.truongSinh', 'tuTuyetBai', thamTruongNam));
      }
      if (giaiNam === 'Bệnh') {
        doanNam.push(phat('nam.truongSinh', 'benh', thamTruongNam));
      }
      if (giaiNam === 'Trường Sinh') {
        doanNam.push(phat('nam.truongSinh', 'truongSinh', thamTruongNam));
      }

      // 18. nam.thienLaDiaVong — chi năm rơi vào thiên la/địa võng // c32
      const laThienLa = chart.input.gender === 'nam' && (chiNam === 'Tuất' || chiNam === 'Hợi');
      const laDiaVong = chart.input.gender === 'nu' && (chiNam === 'Thìn' || chiNam === 'Tỵ');
      if (laThienLa || laDiaVong) {
        doanNam.push(
          phat('nam.thienLaDiaVong', laThienLa ? 'thienLa' : 'diaVong', {
            ...chungNam,
            gioiTinh: chart.input.gender,
            tenVong: laThienLa ? 'Thiên La' : 'Địa Võng',
          })
        );
      }

      // 19. nam.thanSatGap — sát gốc mà chi năm đi tới // c08, c13, c15, c03, d10, c10
      {
        const dsCat = gapsNam
          .filter((g) => g.loai === 'cat' || g.loai === 'trung')
          .map((g) => `${g.ten} (${g.viTri})`)
          .join(', ');
        const dsHung = gapsNam
          .filter((g) => g.loai === 'hung')
          .map((g) => `${g.ten} (${g.viTri})`)
          .join(', ');
        const gocCo = gapsNam.length > 0 && gapsNam.every((g) => g.gocCo) ? 'có' : 'không';
        const tham = { ...chungNam, canChiNam, viTri: `chi ${chiNam}`, dsCat, dsHung, gocCo };
        if (dsCat) doanNam.push(phat('nam.thanSatGap', 'cat', tham));
        if (dsHung) doanNam.push(phat('nam.thanSatGap', 'hung', tham));
        const dsKhongVong = gapsNam.filter((g) => g.id === 'khongVong').map((g) => `${g.ten} (${g.viTri})`).join(', ');
        if (dsKhongVong) doanNam.push(phat('nam.thanSatGap', 'khongVong', { ...tham, dsHung: dsKhongVong }));
      }

      // 20. nam.dungThan — hành năm so với dụng thần // a02
      const dNamCan = dungThanQuanHe(hanhNam, hanhDungThan);
      const dNamChi = dungThanQuanHe(hanhChiNam, hanhDungThan);
      if (dNamCan === dNamChi) {
        doanNam.push(
          phat('nam.dungThan', dNamCan, {
            ...chungNam,
            viTri: 'Can và chi năm',
            can: canNam,
            chi: chiNam,
            hanh: hanhGop(hanhNam, hanhChiNam),
            dungThan: hanhDungThan,
          })
        );
      } else {
        doanNam.push(
          phat('nam.dungThan', dNamCan, {
            ...chungNam,
            viTri: 'Can năm',
            can: canNam,
            chi: '',
            hanh: hanhNam,
            dungThan: hanhDungThan,
          })
        );
        doanNam.push(
          phat('nam.dungThan', dNamChi, {
            ...chungNam,
            viTri: 'Chi năm',
            can: '',
            chi: chiNam,
            hanh: hanhChiNam,
            dungThan: hanhDungThan,
          })
        );
      }

      // Sao Thái Tuế của năm (vòng 12 Thái Tuế tính từ chi tuổi)
      const saoNam: ThaiTueNam | null = thaiTueLuuNien(chart.tuTru.nien.chi, chiNam).saoNam;

      cacNam.push({
        nam,
        tuoi,
        canChi: canChiNam,
        truong: truongNam,
        namVan,
        namGoc,
        thaiTue: saoNam,
        thanSatGap: gapsNam,
        luanGiai: doanNam,
      });
    }

    van.push({
      chiSo: dv.chiSo,
      canChi: dv.canChi,
      startAge: dv.startAge,
      endAge: dv.endAge,
      startYear: dv.startYear,
      endYear: dv.endYear,
      truong,
      nhan: nhanVan,
      thanSatGap: gapsVan,
      luanGiai: doan,
      cacNam,
    });
  }

  return { quyUoc: [...VAN_NAM_LUAN.quyUoc], van };
}
