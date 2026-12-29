/**
 * LUẬN GIẢI TỬ VI (đợt 6) — máy tra bảng trong data/tu-vi/luan-giai.json (trích 《紫微斗數全書》).
 *
 * Engine KHÔNG chứa câu luận nào: với mỗi cung/hạn/năm, tìm đúng đoạn cổ thư của sao đang ở đó
 * (khoá sao theo chữ 《全書》 qua anhXaSao; sao mang hóa thì thêm khoá hóa qua anhXaHoa) rồi điền tên sao/cung/tuổi
 * vào mẫu chuDe trong mauChuDe (hàm `dien` — thiếu tham số hoặc còn sót {…} thì throw, không bỏ lặng lẽ).
 * VanBan = bản dịch tham khảo. "Đối chiếu vế điều kiện" (chỉ nhóm C) là bước cơ học: cổ thư viết "X同…",
 * "加羊陀火铃空劫…", "庙/陷" — engine chỉ đánh dấu vế nào khớp với sao và độ sáng thực tế của cung, không suy diễn gì thêm.
 * Mọi hàm đều thuần — không dùng Date, gọi lại cho cùng lá số ra cùng kết quả.
 */
import type {
  DoanTuVi,
  LuanGiaiCungTuVi,
  LuanGiaiHanTuVi,
  LuanGiaiNamTuVi,
  LuanGiaiTuVi,
  LuanDot7TuVi,
  SaoOLuanGiai,
} from './types';
import { CAN, CHI } from './rules';
import type { CungTuVi, LaSoTuVi, LuuNienTuViKetQua } from '../tu-vi/types';
import { luuNienTuVi } from '../tu-vi/luu-nien';
import { GIAO_KHOA } from '../tu-vi/giao-khoa'; // đợt 11 — giáo khoa bổ ngữ cảnh (hiển thị, không tính)
import { luanHanDaiHan } from '../tu-vi/luan-han-quan-3-danh-gia'; // đợt 12 — máy hóa 行限宫歌 + 所忌诀 theo đại hạn
import tuViLuanJson from '../../data/tu-vi/luan-giai.json';
import { buildLuanDot7 } from './luan-giai-tu-vi-dot7';
import type { DoanGocDot7 } from './luan-giai-tu-vi-dot7';
import tuViLuanDot7Json from '../../data/tu-vi/luan-giai-dot7.json';
import { buildLuanDot8Dao } from './luan-giai-tu-vi-dot8-dao';
import type { DoanGocDot8Dao } from './luan-giai-tu-vi-dot8-dao';
import tuViLuanDot8DaoJson from '../../data/tu-vi/luan-giai-dot8-dao.json';

// ==================== DỮ LIỆU (data/tu-vi/luan-giai.json — engine chỉ đọc) ====================

/** Một đoạn trích cổ thư — shape của file data; `sao` = khoá chữ 《全書》 (魁钺 = nhóm Khôi+Việt) */
interface DoanLuanTuVi {
  nhom:
    | 'M.van'
    | 'M.chi'
    | 'M.nam'
    | 'M.nu'
    | 'M.han'
    | 'M.menh'
    | 'M.menh_han'
    | 'C'
    | 'C.chung'
    | 'H'
    | 'L'
    | 'L.anSao'
    | 'L.kyCat';
  sao: string[];
  /** chỉ nhóm C, C.chung: tên cung engine (Huynh Đệ, Phu Thê, …) */
  cung?: string;
  /** chỉ M.chi: các địa chi (chữ Hán) của câu */
  chiNhom?: string[];
  /** chỉ L.kyCat: địa chi TUỔI mà câu kỵ áp dụng */
  chiTuoi?: string[];
  ten: string;
  /** tiêu đề tiếng Việt (câu hỏi / tên mục) — có ở nhóm H, L, L.anSao, L.kyCat */
  tenViet?: string;
  trich: string;
  dich: string;
  nguonTrich: string;
  dong: number;
  sha256: string;
  raw: string;
  ghiChu?: string;
  trungLap?: number;
}

export interface TuViLuanData {
  source: string;
  methodFlag: string;
  provisional: boolean;
  note: string;
  quyUoc: string[];
  nguon: Record<string, { ten: string; raw: string; url: string; revid: string; sha256: string }>;
  /** khoá Hán → tên sao engine (vd "天空": ["Địa Không"], "魁钺": ["Thiên Khôi","Thiên Việt"], "岁君": []) */
  anhXaSao: Record<string, string[]>;
  /** giá trị `hoa` của sao engine → khoá Hán 《全書》 (vd "Quyền": "化权") — sao không mang tên "Hóa …" nên phải tra qua hóa */
  anhXaHoa: Record<string, string>;
  /** tên cung nguyên văn → tên cung engine */
  anhXaCung: Record<string, string>;
  /** "Tý": "子" … "Hợi": "亥" */
  anhXaChi: Record<string, string>;
  /** mẫu chủ đề — engine điền {tham} bằng hàm `dien` */
  mauChuDe: Record<string, string>;
  /** khoá = id đoạn */
  doan: Record<string, DoanLuanTuVi>;
}

/** Object data nguyên bản (quyUoc + doan) — để UI hiện quy ước phương pháp và truy vết nguồn */
export const TU_VI_LUAN = tuViLuanJson as unknown as TuViLuanData;

/** Đoạn đợt 7 trong data/tu-vi/luan-giai-dot7.json — chỉ lấy các trường dựng DoanTuVi; phép đối chiếu nằm ở luan-giai-tu-vi-dot7.ts */
interface DoanLuanDot7Data {
  nhom: string;
  trich: string;
  dich: string;
  nguonTrich: string;
  dong: number;
}
const DOT7_DATA = tuViLuanDot7Json as unknown as { quyUoc: string[]; doan: Record<string, DoanLuanDot7Data> };

/** Đoạn đợt 8B trong data/tu-vi/luan-giai-dot8-dao.json — chỉ lấy các trường dựng DoanTuVi; phép luận giờ sinh nằm ở luan-giai-tu-vi-dot8-dao.ts */
interface DoanLuanDot8DaoData {
  nhom: string;
  trich: string;
  dich: string;
  nguonTrich: string;
  dong: number;
  ghiChu?: string;
}
const DOT8DAO_DATA = tuViLuanDot8DaoJson as unknown as { quyUoc: string[]; doan: Record<string, DoanLuanDot8DaoData> };

// ==================== BẢNG TRA CƠ SỞ ====================

/** Tên sao engine → khoá Hán 《全書》 (đảo của anhXaSao; bỏ khoá có mảng rỗng như 岁君) */
const KHOA_THEO_TEN: Map<string, string> = new Map(
  Object.entries(TU_VI_LUAN.anhXaSao).flatMap(([khoa, cacTen]) =>
    cacTen.length ? cacTen.map((ten) => [ten, khoa] as const) : []
  )
);

/** Mọi đoạn của data — giữ nguyên thứ tự khi duyệt Object.values(doan), kèm id */
const DOAN_TAT_CA: Array<{ id: string; d: DoanLuanTuVi }> = Object.entries(TU_VI_LUAN.doan).map(
  ([id, d]) => ({ id, d })
);

/** 6 sát của 《全書》 (quy ước data: 天空 = Địa Không của engine) */
const LUC_SAT: string[] = ['擎羊', '陀罗', '火星', '铃星', '地劫', '天空'];

/**
 * Cụm chữ Hán trong câu cổ thư → các khoá sao mà cụm ấy chỉ tới. Ngoài tên riêng (tự có trong anhXaSao) còn có:
 * nhóm viết tắt (羊陀 = 擎羊+陀罗…), cách viết tắt 2 chữ (紫府, 日月, 科权禄, 权禄) và CHỮ LẺ 羊 陀 火 铃 空 劫 擎 忌
 * (天空地劫诀 dùng 空 cho 天空, 劫 cho 地劫; 忌 = 化忌) — đúng các cách viết thấy trong 255 câu "sao ở cung".
 * Các từ KHÔNG phải tên sao (加吉, 加杀, 遇贵, 逢凶…) không có trong bảng → không đối chiếu, không suy đoán.
 */
const CUM_SAO: Record<string, string[]> = {
  左右: ['左辅', '右弼'],
  昌曲: ['文昌', '文曲'],
  魁钺: ['魁钺'],
  羊陀: ['擎羊', '陀罗'],
  火铃: ['火星', '铃星'],
  空劫: ['天空', '地劫'],
  四杀: LUC_SAT,
  诸杀: LUC_SAT,
  紫府: ['紫微', '天府'],
  日月: ['太阳', '太阴'],
  科权禄: ['化科', '化权', '化禄'],
  权禄: ['化权', '化禄'],
  擎: ['擎羊'],
  羊: ['擎羊'],
  陀: ['陀罗'],
  火: ['火星'],
  铃: ['铃星'],
  空: ['天空'],
  劫: ['地劫'],
  忌: ['化忌'],
};

/** Cụm gồm chữ của sát/sao nhưng KHÔNG phải danh sách sao (không đối chiếu) — đứng trước CUM_SAO khi tách để không tách sai */
const CUM_BO_QUA: string[] = ['空亡', '劫杀'];

/**
 * Động từ đứng TRƯỚC danh sách sao trong câu cổ thư: "có thêm / gặp / cùng với" (加 见 逢 遇 会 同…) và
 * "không có" (无, hoặc 不+động từ: 不见羊陀火铃) — hai dạng sau là vế PHỦ ĐỊNH.
 */
const DONG_TU_THEM = /(不[加见見逢遇值会會同]|[加见見逢遇值会會同]|[无無])/g;

/** Chữ phủ định đứng ngay trước một cụm sao trong vế (太阳同无四杀 = cùng Thái Dương mà KHÔNG có tứ sát) */
const PHU_DINH = /[无無不非]/;

/** Danh sách sát đứng TRƯỚC động từ (vd 羊陀凑 = Kình Dương, Đà La chụm lại) — chỉ áp cho chữ của sát/trợ tinh */
const SAT_TRUOC_DONG_TU = new RegExp(
  `(?<![同加见見逢遇值会會${Object.keys(CUM_SAO).filter((k) => k.length === 1).join('')}])[${Object.keys(CUM_SAO).filter((k) => k.length === 1).join('')}]{1,10}(冲|沖|夹|夾|合|聚|凑|缠|纏)`,
  'g'
);

/** Mọi cụm nhận diện được, dài nhất trước — để tách chuỗi Hán từ trái sang phải */
const CUM_THEO_DO_DAI: string[] = [...Object.keys(CUM_SAO), ...Object.keys(TU_VI_LUAN.anhXaSao), ...CUM_BO_QUA]
  .filter((k, i, a) => a.indexOf(k) === i && k.length > 0)
  .sort((a, b) => b.length - a.length || (a < b ? -1 : 1));

/** Dấu kết thúc một vế trong câu cổ thư; 「、」 chỉ là dấu ngắt trong danh sách nên được bỏ qua chứ không kết thúc vế */
const KET_VE = /[，。；：\n]/;

/**
 * Chữ được phép đứng giữa động từ và tên sao đầu tiên mà không làm vế gãy: từ bổ nghĩa (遇凶恶空劫, 加诸吉星…)
 * và tên sao viết tắt còn thiếu (加廉杀破铃 = Liêm Trinh, Sát, Phá Quân, Linh Tinh). Chữ thường khác → không phải danh sách sao
 * (贪狼同招怨天相同…: "招怨" không phải tên sao, vế "天相同" là vế sau).
 */
const CHU_CHEN = new Set([...'凶惡恶吉諸诸众星殺杀廉破武巨机府紫相貪贪日月忌耗']);

/** Số chữ thường tối đa giữa hai tên sao trong một danh sách (加忌及羊陀, 加擎羊罗陀火铃, 加日月巨机火铃) */
const GIOI_HAN_GIUA = 3;

/** Chữ được phép đứng ngay trước 忌 để 忌 được hiểu là Hóa Kỵ (空劫耗忌, 空劫忌, 逢凶杀忌, 加忌); "空劫深忌" = "rất kỵ", không phải Hóa Kỵ */
const TRUOC_KY = /[耗凶杀恶惡加见見逢遇值会會同不无無羊陀火铃空劫]/;

/** Một vế "thêm / gặp / không có sao" của câu: nhãn = chữ Hán như trong câu, phuDinh = cổ thư nói KHÔNG có các sao ấy */
export interface VeThem {
  nhan: string;
  cum: string;
  phuDinh: boolean;
}

/**
 * Tìm các vế "thêm / gặp sao" trong câu: cụm đứng ngay sau một động từ được tách thành các cụm sao nhận diện được.
 * Luật: tên sao ĐẦU phải đứng ngay sau động từ (chỉ CHU_CHEN hoặc chữ phủ định được chen vào); sau đó các tên sao
 * nối tiếp nhau cho tới dấu câu hoặc quá GIOI_HAN_GIUA chữ thường. Chữ phủ định đứng trước danh sách (不见羊陀火铃,
 * 同无四杀) áp cho cả danh sách liền ấy. Mỗi cụm chỉ báo một lần trong cả câu (giữ lần đầu), theo thứ tự trong câu.
 * (Xuất ra để script audit / test của phiên chính đối chiếu máy với toàn bộ 255 câu "sao ở cung".)
 */
export function cumSauDongTu(t: string): VeThem[] {
  const ungVien: Array<VeThem & { viTri: number }> = [];
  const day = (dongTu: string, cum: string, phuDinh: boolean, viTri: number, hauTo = ''): void => {
    const nhan = dongTu + (phuDinh && dongTu !== '' && !PHU_DINH.test(dongTu[0]) ? '无' : '') + cum + hauTo;
    ungVien.push({ nhan, cum, phuDinh, viTri });
  };
  for (const m of t.matchAll(DONG_TU_THEM)) {
    const dongTu = m[1];
    // "全无…", "有无…": 无 là vế của câu trước (见杀全无，紫微同…), không phải "không có [danh sách sao]"
    if ((dongTu === '无' || dongTu === '無') && /[全有]/.test(t[m.index! - 1] ?? '')) continue;
    const amDongTu = PHU_DINH.test(dongTu[0]);
    let am = amDongTu;
    let i = m.index! + dongTu.length;
    let thuong = 0;
    let daGap = false;
    while (i < t.length && !KET_VE.test(t[i])) {
      const cum = CUM_THEO_DO_DAI.find((k) => t.startsWith(k, i));
      if (cum !== undefined) {
        const batDau = i;
        i += cum.length;
        thuong = 0;
        if (CUM_BO_QUA.includes(cum)) continue;
        if (cum === '忌' && !TRUOC_KY.test(t[i - 2] ?? '')) continue;
        day(dongTu, cum, am, batDau);
        daGap = true;
        continue;
      }
      const c = t[i];
      if (PHU_DINH.test(c)) {
        am = true;
      } else if (!CHU_CHEN.has(c)) {
        if (!daGap) break;
        thuong += 1;
        if (thuong > GIOI_HAN_GIUA) break;
        if (!amDongTu) am = false;
      }
      i += 1;
    }
  }
  for (const m of t.matchAll(SAT_TRUOC_DONG_TU)) {
    let i = m.index!;
    const ketThuc = m.index! + m[0].length - m[1].length;
    while (i < ketThuc) {
      const cum = CUM_THEO_DO_DAI.find((k) => t.startsWith(k, i) && i + k.length <= ketThuc) ?? t[i];
      if (!CUM_BO_QUA.includes(cum)) day('', cum, false, i, m[1]);
      i += cum.length;
    }
  }
  // theo thứ tự trong câu (sort ổn định của JS giữ thứ tự nộp khi cùng vị trí)
  ungVien.sort((a, b) => a.viTri - b.viTri);
  const kq: VeThem[] = [];
  const daBao = new Set<string>();
  for (const v of ungVien) {
    const khoa = `${v.phuDinh ? '!' : ''}${v.cum}`;
    if (daBao.has(khoa)) continue;
    daBao.add(khoa);
    kq.push({ nhan: v.nhan, cum: v.cum, phuDinh: v.phuDinh });
  }
  return kq;
}

// ==================== HÀM ĐIỀN MẪU ====================

/** Thay MỌI {k} trong mẫu; thiếu tham số hoặc còn sót {…} sau khi điền → throw (không bỏ lặng lẽ) */
function dien(mau: string, tenMau: string, tham: Record<string, string | number>): string {
  const conThieu = [
    ...new Set([...mau.matchAll(/\{([a-zA-Z0-9]+)\}/g)].map((m) => m[1])),
  ].filter((p) => !(p in tham));
  if (conThieu.length) {
    throw new Error(`Mẫu chuDe "${tenMau}" thiếu tham số: ${conThieu.join(', ')}`);
  }
  const kq = mau.replace(/\{([a-zA-Z0-9]+)\}/g, (_, p) => String(tham[p]));
  if (kq.includes('{') || kq.includes('}')) {
    throw new Error(`Mẫu chuDe "${tenMau}" còn sót placeholder {…} sau khi điền: ${kq}`);
  }
  return kq;
}

/** chuDe = mẫu trong mauChuDe đã điền tên; thiếu mẫu → throw */
function chuDeTuMau(tenMau: string, tham: Record<string, string | number>): string {
  if (!Object.prototype.hasOwnProperty.call(TU_VI_LUAN.mauChuDe, tenMau)) {
    throw new Error(
      `Không tìm thấy mẫu chuDe "${tenMau}" trong mauChuDe (đã có: ${Object.keys(TU_VI_LUAN.mauChuDe).join(', ')})`
    );
  }
  return dien(TU_VI_LUAN.mauChuDe[tenMau], tenMau, tham);
}

/** Đoạn đợt 7 trả về cho UI: chủ đề + đối chiếu lấy từ kết quả luan-giai-tu-vi-dot7.ts, vanBan/trich/nguon tra theo id trong data đợt 7 */
function lapDoanDot7(g: DoanGocDot7): DoanTuVi {
  const d = DOT7_DATA.doan[g.id];
  if (!d) throw new Error(`Không tìm thấy đoạn id "${g.id}" trong data đợt 7 (luan-giai-dot7.json)`);
  return {
    id: g.id,
    nhom: d.nhom,
    chuDe: g.chuDe,
    vanBan: d.dich,
    trich: d.trich,
    nguon: d.nguonTrich,
    dong: d.dong,
    ...(g.dieuKien !== undefined ? { dieuKien: g.dieuKien } : {}),
    ...(g.trangThai !== undefined ? { trangThai: g.trangThai } : {}),
    // đợt 8 — chỉ ở đoạn khớp của bảng luật 论诸星同垣: kết luận, biến thể và ghi chú của bảng luật
    ...(g.ketLuan !== undefined ? { ketLuan: g.ketLuan } : {}),
    ...(g.bienThe !== undefined ? { bienThe: g.bienThe } : {}),
    ...(g.ghiChu !== undefined ? { ghiChu: g.ghiChu } : {}),
  };
}

/** Đoạn đợt 8B trả về cho UI: chủ đề + điều kiện lấy từ kết quả luan-giai-tu-vi-dot8-dao.ts, vanBan/trich/nguon/ghiChu tra theo id trong data đợt 8B */
function lapDoanDot8Dao(g: DoanGocDot8Dao): DoanTuVi {
  const d = DOT8DAO_DATA.doan[g.id];
  if (!d) throw new Error(`Không tìm thấy đoạn id "${g.id}" trong data đợt 8B (luan-giai-dot8-dao.json)`);
  return {
    id: g.id,
    nhom: d.nhom,
    chuDe: g.chuDe,
    vanBan: d.dich,
    trich: d.trich,
    nguon: d.nguonTrich,
    dong: d.dong,
    ...(g.dieuKien !== undefined ? { dieuKien: g.dieuKien } : {}),
    ...(g.trangThai !== undefined ? { trangThai: g.trangThai } : {}),
    ...(d.ghiChu !== undefined ? { ghiChu: d.ghiChu } : {}),
  };
}

/** Đoạn trả về cho UI: vanBan = bản dịch tham khảo, trich = nguyên văn, nguon = chuỗi dẫn nguồn */
function lapDoan(id: string, chuDe: string, dieuKien?: string[]): DoanTuVi {
  const d = TU_VI_LUAN.doan[id];
  if (!d) throw new Error(`Không tìm thấy đoạn id "${id}" trong TU_VI_LUAN.doan`);
  return {
    id,
    nhom: d.nhom,
    chuDe,
    vanBan: d.dich,
    trich: d.trich,
    nguon: d.nguonTrich,
    dong: d.dong,
    ...(dieuKien ? { dieuKien } : {}),
  };
}

// ==================== HÀM CƠ SỞ ====================

/** Tên engine hiển thị của một khoá Hán (魁钺 → "Thiên Khôi + Thiên Việt") */
const tenSaoCuaKhoa = (khoa: string): string => (TU_VI_LUAN.anhXaSao[khoa] ?? []).join(' + ');

/** Khoá Hán hóa → giá trị `hoa` của sao engine (đảo của anhXaHoa) — tự kiểm tên "Hóa …" khớp anhXaSao, lệch thì throw */
const HOA_THEO_KHOA: Map<string, string> = new Map(
  Object.entries(TU_VI_LUAN.anhXaHoa).map(([hoa, khoa]) => {
    if (TU_VI_LUAN.anhXaSao[khoa]?.length !== 1 || TU_VI_LUAN.anhXaSao[khoa][0] !== `Hóa ${hoa}`) {
      throw new Error(
        `anhXaHoa "${hoa}" → "${khoa}" không khớp anhXaSao ("${(TU_VI_LUAN.anhXaSao[khoa] ?? []).join(', ')}")`
      );
    }
    return [khoa, hoa] as const;
  })
);

/** Các sao của cung khớp một khoá Hán: khoá thường → sao trùng tên; khoá hóa → sao đang mang hóa ấy (kèm "(hóa X)") */
function saoKhop(khoa: string, cung: CungTuVi): string[] {
  const hoa = HOA_THEO_KHOA.get(khoa);
  if (hoa !== undefined) return cung.saoTatCa.filter((s) => s.hoa === hoa).map((s) => `${s.ten} (hóa ${hoa})`);
  return (TU_VI_LUAN.anhXaSao[khoa] ?? []).filter((ten) => cung.saoTatCa.some((s) => s.ten === ten));
}

/** Tên hiển thị của một khoá sao TẠI CUNG: chỉ các sao của khoá đang thật sự ở cung (khoá hóa kèm "(hóa X)"); không có thì lấy đủ tên của khoá */
function tenSaoTaiCung(khoa: string, cung: CungTuVi): string {
  const co = saoKhop(khoa, cung);
  return co.length ? co.join(' + ') : tenSaoCuaKhoa(khoa);
}

/** Tên hiển thị của nhiều khoá tại cung — dùng cho {sao} trong cungSao/hanSao/namSao */
const tenNhieuKhoaTaiCung = (cacKhoa: string[], cung: CungTuVi): string =>
  cacKhoa.map((k) => tenSaoTaiCung(k, cung)).join(' + ');

/**
 * Khoá Hán của các sao trong cung — theo thứ tự saoTatCa, mỗi khoá một lần; sao không có khoá → bỏ qua.
 * Sao mang hóa (thuộc tính `hoa`) thì thêm cả khoá hóa (化禄/化权/化科/化忌) ngay sau khoá của chính nó.
 */
const khoaCua = (cung: CungTuVi): string[] => {
  const kq: string[] = [];
  for (const s of cung.saoTatCa) {
    const khoa = KHOA_THEO_TEN.get(s.ten);
    if (khoa !== undefined && !kq.includes(khoa)) kq.push(khoa);
    if (s.hoa) {
      const khoaHoa = TU_VI_LUAN.anhXaHoa[s.hoa];
      if (khoaHoa !== undefined && !kq.includes(khoaHoa)) kq.push(khoaHoa);
    }
  }
  return kq;
};

/** Sao của một cung — đúng shape SaoOLuanGiai, trường thiếu của lá số thì null */
const saoCua = (cung: CungTuVi): SaoOLuanGiai[] =>
  cung.saoTatCa.map((s) => ({
    ten: s.ten,
    tenHan: s.tenHan ?? null,
    nhom: s.nhom,
    doSang: s.doSang ?? null,
    hoa: s.hoa ?? null,
  }));

/** Chi Hán của chi tiếng Việt (anhXaChi: "Ngọ" → "午"); thiếu → throw */
function chiHan(chiViet: string): string {
  if (!Object.prototype.hasOwnProperty.call(TU_VI_LUAN.anhXaChi, chiViet)) {
    throw new Error(
      `anhXaChi không có chi "${chiViet}" (đã có: ${Object.keys(TU_VI_LUAN.anhXaChi).join(', ')})`
    );
  }
  return TU_VI_LUAN.anhXaChi[chiViet];
}

/** Đoạn id có trong data không (không so sánh !== undefined để khỏi vướng TS2367 trên index signature) */
const coDoan = (id: string): boolean => Object.prototype.hasOwnProperty.call(TU_VI_LUAN.doan, id);

/** Can chi của năm theo chu kỳ 60 — neo 1984 = Giáp Tý (2027 → "Đinh Mùi") */
function canChiCuaNam(nam: number): string {
  const lech = nam - 1984;
  const can = CAN[((lech % CAN.length) + CAN.length) % CAN.length];
  const chi = CHI[((lech % CHI.length) + CHI.length) % CHI.length];
  return `${can} ${chi}`;
}

// ==================== ĐỐI CHIẾU VẾ ĐIỀU KIỆN (chỉ nhóm C — cơ học, không suy diễn) ====================

/**
 * Đối chiếu các vế điều kiện trong nguyên văn với sao/độ sáng thực tế của cung:
 * 1) vế "cùng cung" (X同… / X同度), 2) vế "thêm sát" (加/见/逢 + nhóm sát), 3) độ sáng (庙/旺/…/陷).
 */
function doiChieuDieuKien(d: DoanLuanTuVi, cung: CungTuVi): string[] {
  const t = d.trich;
  const tenTrongCung = new Set(cung.saoTatCa.map((s) => s.ten));
  const kq: string[] = [];

  // 1) vế "cùng cung": mỗi khoá X có "X同" trong nguyên văn — khớp nếu cung thật sự có sao X; mỗi vế chỉ báo một lần
  for (const [khoa, cacTen] of Object.entries(TU_VI_LUAN.anhXaSao)) {
    if (!cacTen.length || !t.includes(`${khoa}同`)) continue;
    const co = cacTen.filter((ten) => tenTrongCung.has(ten));
    kq.push(
      co.length
        ? `vế 「${khoa}同…」: cung có ${co.join(' + ')} → áp được`
        : `vế 「${khoa}同…」: cung không có ${cacTen.join(' + ')} → không áp`
    );
  }

  // 2) vế "thêm / gặp / không có sao": động từ + danh sách sao (加羊陀火铃空劫, 会左右魁钺, 加羊火…; 不见羊陀火铃, 同无四杀 là phủ định)
  for (const { nhan, cum, phuDinh } of cumSauDongTu(t)) {
    const cacKhoa = CUM_SAO[cum] ?? [cum];
    const co = cacKhoa.flatMap((k) => saoKhop(k, cung));
    const tatCa = cacKhoa.flatMap((k) => TU_VI_LUAN.anhXaSao[k] ?? []);
    const dung = phuDinh ? co.length === 0 : co.length > 0;
    kq.push(
      `vế 「${nhan}…」 (${tatCa.join(' + ')}): ${co.length ? `cung có ${co.join(' + ')}` : 'cung không có'} → ${dung ? 'áp được' : 'không áp'}`
    );
  }

  // 3) độ sáng: câu có nói 庙/旺/陷… thì báo mức độ sáng (từ lá số) của từng sao của đoạn đang ở cung
  const veDoSang = [...new Set(t.match(/入庙旺|庙旺|不得地|得地|利益|和平|平和|[入落坐守居]?庙|陷[地宫]?|旺/g) ?? [])]; // đợt 13 — thêm 平和 (3 câu nhóm C ghi 平和 bị sót vế độ sáng)
  if (veDoSang.length) {
    for (const khoa of d.sao) {
      for (const ten of TU_VI_LUAN.anhXaSao[khoa] ?? []) {
        if (!tenTrongCung.has(ten)) continue;
        const saoTaiCung = cung.saoTatCa.find((s) => s.ten === ten);
        kq.push(
          `vế độ sáng 「${veDoSang.join(', ')}」 — độ sáng ${ten} tại cung: ${saoTaiCung?.doSang ?? 'lá số không ghi'}`
        );
      }
    }
  }
  return kq;
}

// ==================== MÁY TRA BẢNG ====================

/**
 * Đoạn nhóm M của MỘT khoá sao tại cung Mệnh — lấy lần lượt: văn luận sao ở Mệnh (M.van) →
 * câu theo nhóm địa chi (M.chi) → 诀 vào Mệnh (M.menh / M.menh_han) → 诀 giới tính (M.nam / M.nu) →
 * bài hỏi–đáp tính chất sao (H — 諸星問答論). Khoá hóa (vd 化权) cũng đi qua đủ các lớp như một khoá sao.
 */
function doanMenhCuaKhoa(khoa: string, cung: CungTuVi, laNu: boolean): DoanTuVi[] {
  const kq: DoanTuVi[] = [];
  const sao = tenSaoTaiCung(khoa, cung);
  const chiCung = chiHan(cung.chi);

  // 1) văn luận sao ở Mệnh (卷二)
  for (const { id, d } of DOAN_TAT_CA) {
    if (d.nhom !== 'M.van' || !d.sao.includes(khoa)) continue;
    kq.push(lapDoan(id, chuDeTuMau('menhVan', { sao, saoHan: khoa, chi: cung.chi })));
  }
  // 2) câu theo nhóm địa chi của Mệnh (子午/卯酉/寅申/巳亥/辰戌/丑未 hoặc nhóm tam hợp)
  for (const { id, d } of DOAN_TAT_CA) {
    if (d.nhom !== 'M.chi' || !d.sao.includes(khoa) || !(d.chiNhom?.includes(chiCung) ?? false)) continue;
    kq.push(
      lapDoan(id, chuDeTuMau('menhChi', { sao, saoHan: khoa, chi: cung.chi, nhomChi: d.chiNhom!.join('/') }))
    );
  }
  // 3) 诀 sao vào Mệnh (đoạn M.menh_han dùng chung cho cả hạn)
  for (const { id, d } of DOAN_TAT_CA) {
    if ((d.nhom !== 'M.menh' && d.nhom !== 'M.menh_han') || !d.sao.includes(khoa)) continue;
    kq.push(lapDoan(id, chuDeTuMau('menhMenh', { sao })));
  }
  // 4) 诀 nam mệnh / nữ mệnh theo giới tính
  const nhomGioiTinh = laNu ? 'M.nu' : 'M.nam';
  for (const { id, d } of DOAN_TAT_CA) {
    if (d.nhom !== nhomGioiTinh || !d.sao.includes(khoa)) continue;
    kq.push(lapDoan(id, chuDeTuMau('menhGioiTinh', { gioi: laNu ? 'Nữ' : 'Nam', sao })));
  }
  // 5) bài hỏi–đáp tính chất sao (卷一 諸星問答論)
  for (const { id, d } of DOAN_TAT_CA) {
    if (d.nhom !== 'H' || !d.sao.includes(khoa)) continue;
    kq.push(lapDoan(id, chuDeTuMau('hoiDap', { sao, cauHoi: d.tenViet ?? d.ten })));
  }
  return kq;
}

/** Đoạn "sao X vào hạn" (M.han / M.menh_han có khoá trùng sao của cung hạn) */
function doanHanCuaCung(cung: CungTuVi, han: { chiSo: number; tuoiBatDau: number; tuoiKetThuc: number }): DoanTuVi[] {
  const kq: DoanTuVi[] = [];
  const K = khoaCua(cung);
  for (const { id, d } of DOAN_TAT_CA) {
    if ((d.nhom !== 'M.han' && d.nhom !== 'M.menh_han') || !d.sao.some((k) => K.includes(k))) continue;
    kq.push(
      lapDoan(
        id,
        chuDeTuMau('hanSao', {
          so: han.chiSo,
          tuoi: `${han.tuoiBatDau}–${han.tuoiKetThuc}`,
          cung: cung.tenCung,
          chi: cung.chi,
          sao: tenNhieuKhoaTaiCung(d.sao.filter((k) => K.includes(k)), cung),
        })
      )
    );
  }
  return kq;
}

/** Đoạn "sao X vào hạn" + các cách chung của NĂM lưu niên tại cung Thái Tuế */
function doanNamCuaCung(cung: CungTuVi, nam: number, canChi: string, tuoi: number, chiNamSinh: string): DoanTuVi[] {
  const kq: DoanTuVi[] = [];
  const chung = { nam, canChi, tuoi, cung: cung.tenCung, chi: cung.chi };
  const K = khoaCua(cung);

  // 1) 诀 vào hạn của sao đang ở cung Thái Tuế của năm
  for (const { id, d } of DOAN_TAT_CA) {
    if ((d.nhom !== 'M.han' && d.nhom !== 'M.menh_han') || !d.sao.some((k) => K.includes(k))) continue;
    kq.push(
      lapDoan(id, chuDeTuMau('namSao', { ...chung, sao: tenNhieuKhoaTaiCung(d.sao.filter((k) => K.includes(k)), cung) }))
    );
  }
  // 2) 诀 của 岁君 (Thái Tuế lưu niên) và câu "Thái Tuế đi qua cung ấy" của 卷二 (nếu có)
  for (const { id, d } of DOAN_TAT_CA) {
    if (!d.sao.includes('岁君')) continue;
    if (d.nhom !== 'M.han' && !(d.nhom === 'C' && d.cung === cung.tenCung)) continue;
    kq.push(lapDoan(id, chuDeTuMau('namChung', chung)));
  }
  // 3) câu kỵ theo địa chi TUỔI (卷三 所忌诀) — đối chiếu chi NĂM SINH
  for (const { id, d } of DOAN_TAT_CA) {
    if (d.nhom !== 'L.kyCat' || !(d.chiTuoi?.includes(chiNamSinh) ?? false)) continue;
    kq.push(lapDoan(id, chuDeTuMau('namChung', chung)));
  }
  return kq;
}

/** Tiêu đề tiếng Việt của đoạn (tenViet do bản dịch cung cấp); thiếu thì dùng tiêu đề chữ Hán trong data */
const tenCuaDoan = (id: string): string => TU_VI_LUAN.doan[id].tenViet ?? TU_VI_LUAN.doan[id].ten;

/**
 * Luận giải Tử Vi từ lá số: cung Mệnh (đủ 5 lớp nhóm M + hỏi–đáp), 11 cung còn lại (nhóm C/C.chung),
 * 12 đại hạn, luận hạn chung, lưu niên từng năm và luận lưu niên chung.
 * Đợt 7 (luan-giai-tu-vi-dot7.ts) ghép thêm: doanDot7 của từng cung / từng năm, và phần gắn cả lá số (dot7, quyUocDot7).
 * Hàm thuần — không dùng Date, cùng lá số và cùng cacNam ra cùng kết quả.
 */
export function buildLuanGiaiTuVi(lsv: LaSoTuVi, cacNam: number[] = []): LuanGiaiTuVi {
  const laNu = lsv.input.gender === 'nu';
  // các năm lưu niên: tăng dần, bỏ trùng — dùng cho cả lưu niên đợt 6 và luận theo chi năm của đợt 7
  const cacNamXep = [...new Set(cacNam)].sort((a, b) => a - b);
  // đợt 7 (data/tu-vi/luan-giai-dot7.json): Mệnh theo chi, sao ở chi, tổ hợp 论诸星同垣, cách cục, lưu niên theo chi, tham khảo
  // đợt 8 — ngữ cảnh năm lưu cho luật lưu: mọi năm đã xếp đều dựng lưu niên
  // (năm trước năm sinh có thể thiếu đại hạn/tiểu hạn — luuNienTuVi trả null và engine vẫn chạy được)
  const luuTheoNam = Object.fromEntries(cacNamXep.map((n) => [String(n), luuNienTuVi(lsv, n)])) as Record<string, LuuNienTuViKetQua>;
  const dot7 = buildLuanDot7(lsv, cacNamXep, luuTheoNam);

  // B) đối chiếu tên sao 《全書》 ↔ engine (mục l_an_khong)
  const doiChieuTenSao: DoanTuVi[] = [];
  if (coDoan('l_an_khong')) {
    doiChieuTenSao.push(lapDoan('l_an_khong', chuDeTuMau('anhXa', { tenMuc: tenCuaDoan('l_an_khong') })));
  }

  // A) 12 cung — đúng thứ tự lsv.cung12
  const cacCung: LuanGiaiCungTuVi[] = lsv.cung12.map((cung) => {
    const laMenh = cung.tenCung === 'Mệnh';
    const K = khoaCua(cung);
    const doan: DoanTuVi[] = [];
    if (laMenh) {
      // cung Mệnh: mỗi khoá sao (theo thứ tự saoTatCa, mỗi khoá một lần) lấy đủ 5 lớp đoạn
      for (const khoa of K) doan.push(...doanMenhCuaKhoa(khoa, cung, laNu));
    } else {
      // 11 cung còn lại: dòng "sao X ở cung Y" (nhóm C — có đối chiếu vế điều kiện) rồi cách xem chung (C.chung)
      for (const { id, d } of DOAN_TAT_CA) {
        if (d.nhom !== 'C' || d.cung !== cung.tenCung) continue;
        const khoaGap = d.sao.filter((k) => K.includes(k));
        if (!khoaGap.length) continue;
        doan.push(
          lapDoan(
            id,
            chuDeTuMau('cungSao', {
              sao: tenNhieuKhoaTaiCung(khoaGap, cung),
              saoHan: khoaGap.join('+'),
              cung: cung.tenCung,
              chi: cung.chi,
            }),
            doiChieuDieuKien(d, cung)
          )
        );
      }
      for (const { id, d } of DOAN_TAT_CA) {
        if (d.nhom !== 'C.chung' || d.cung !== cung.tenCung) continue;
        doan.push(lapDoan(id, chuDeTuMau('cungChung', { cung: cung.tenCung, chi: cung.chi })));
      }
    }
    return {
      tenCung: cung.tenCung,
      chi: cung.chi,
      can: cung.can,
      laMenh,
      laThan: cung.cuThan,
      sao: saoCua(cung),
      doan,
      // đợt 7: câu "sao ở chi" (得地/失陷论) áp được rồi câu 论诸星同垣 ghép được tại cung
      // đợt 8: thêm các câu khớp theo bảng luật điều kiện (luật cung) — chỉ đoạn khớp
      doanDot7: [...(dot7.saoOChi[cung.tenCung] ?? []), ...(dot7.toHop[cung.tenCung] ?? []), ...(dot7.toHopLuat[cung.tenCung] ?? [])].map(lapDoanDot7),
    };
  });

  // C) 12 đại hạn — đúng thứ tự lsv.daiHan; không tìm thấy cung → mảng rỗng (không throw)
  const daiHan: LuanGiaiHanTuVi[] = lsv.daiHan.map((han) => {
    const cung = lsv.cung12.find((c) => c.tenCung === han.tenCung) ?? null;
    return {
      chiSo: han.chiSo,
      tenCung: han.tenCung,
      chiCung: han.chiCung,
      tuoiBatDau: han.tuoiBatDau,
      tuoiKetThuc: han.tuoiKetThuc,
      namBatDau: han.namBatDau,
      namKetThuc: han.namKetThuc,
      sao: cung ? saoCua(cung) : [],
      doan: cung ? doanHanCuaCung(cung, han) : [],
      // đợt 8: các câu 限 của 论诸星同垣 (bảng luật hạn) khớp tại đại hạn này + 8 cách 定杂局 của đại hạn
      doanDot7: (dot7.hanLuat[han.tenCung] ?? []).map(lapDoanDot7),
      cachDot7: (dot7.cachHan.find((h) => h.chiSo === han.chiSo)?.doan ?? []).map(lapDoanDot7),
    };
  });

  // luận hạn chung (卷三) — chuDe = tiêu đề tiếng Việt của mục
  const luanHanChung = ['l_dai_han', 'l_nhi_han', 'l_nam_bac_dau']
    .filter(coDoan)
    .map((id) => lapDoan(id, tenCuaDoan(id)));

  // D) lưu niên — tăng dần, bỏ trùng; năm rơi ra ngoài 12 cung đã an thì bỏ qua
  const chiNamSinh = chiHan(lsv.namCanChi.split(' ')[1]);
  const luuNien: LuanGiaiNamTuVi[] = [];
  for (const nam of cacNamXep) {
    const canChi = canChiCuaNam(nam);
    const chiViet = canChi.split(' ')[1];
    const cung = lsv.cung12.find((c) => c.chi === chiViet) ?? null;
    if (!cung) continue;
    const tuoi = nam - lsv.namAmSinh + 1;
    luuNien.push({
      nam,
      canChi,
      tuoi,
      tenCung: cung.tenCung,
      chiCung: cung.chi,
      sao: saoCua(cung),
      doan: doanNamCuaCung(cung, nam, canChi, tuoi, chiNamSinh),
      // đợt 7: 3 khối 论太岁小限星辰庙陷遇十二宫中吉凶 của chi Thái Tuế năm ấy
      // đợt 8: thêm mọi đoạn khớp của bảng luật lưu năm ấy (theo thứ tự tenCung của object luuLuat)
      doanDot7: [...(dot7.nam[String(nam)] ?? []), ...Object.values(dot7.luuLuat[String(nam)] ?? {}).flat()].map(lapDoanDot7),
    });
  }

  // luận lưu niên chung: 卷三 (l_*), rồi hai đoạn văn 卷二 về Thái Tuế lưu niên và Đẩu Quân ngày mùng một tháng Giêng
  const luanNienChung = [
    'l_luu_nien',
    'l_duong_da_diep_binh',
    'l_that_sat_trung_phung',
    'l_ky_cat_ke_2',
    'm_van_岁君',
    'm_van_斗君',
  ]
    .filter(coDoan)
    .map((id) => lapDoan(id, tenCuaDoan(id)));

  // đợt 7 — phần gắn cả lá số (đợt 8 thêm đếm của bảng luật 论诸星同垣)
  const dot7DayDu: LuanDot7TuVi = {
    menhChi: dot7.menhChi.map(lapDoanDot7),
    cachCuc: dot7.cachCuc.map(lapDoanDot7),
    thamKhao: dot7.thamKhao.map(lapDoanDot7),
    thamKhaoSao: dot7.thamKhaoSao.map((m) => ({
      tenKhoi: m.tenKhoi,
      tenKhoiViet: m.tenKhoiViet,
      mucViet: m.mucViet,
      neoPresent: m.neoPresent,
      doan: m.doan.map(lapDoanDot7),
    })),
    demLuat: dot7.demLuat,
  };

  // đợt 8B — sách thứ hai (《紫微斗數》 bản 續道藏): luận theo giờ sinh, chuyển từng đoạn qua DoanTuVi
  const dot8Dao = buildLuanDot8Dao(lsv);

  return {
    quyUoc: TU_VI_LUAN.quyUoc,
    doiChieuTenSao,
    cacCung,
    daiHan,
    luanHanChung,
    luuNien,
    luanNienChung,
    quyUocDot7: DOT7_DATA.quyUoc,
    dot7: dot7DayDu,
    dot8Dao: {
      chiGio: dot8Dao.chiGio,
      gioSinh: dot8Dao.gioSinh,
      thoiKe: dot8Dao.thoiKe.map(lapDoanDot8Dao),
      menhTinhGio: dot8Dao.menhTinhGio.map(lapDoanDot8Dao),
      thamKhao: dot8Dao.thamKhao.map(lapDoanDot8Dao),
      sach2: dot8Dao.sach2.map(lapDoanDot8Dao),
      quyUoc: DOT8DAO_DATA.quyUoc,
    },
    // đợt 11 — giáo khoa bổ ngữ cảnh từng cung (xemtuong-style: dạy trước, luận sau); dữ liệu tĩnh từ data
    giaoKhoa: GIAO_KHOA,
    // đợt 12 — máy hóa 行限宫歌 + 所忌诀 của 卷三 theo ĐẠI HẠN: mỗi đại hạn ghép đúng các đoạn ánh xạ
    // theo chi cung (36 đoạn nêu tường minh cung; phần mơ hồ của bản thảo nằm trong boQua của data)
    luanHanDaiHan: luanHanDaiHan(lsv),
  };
}
