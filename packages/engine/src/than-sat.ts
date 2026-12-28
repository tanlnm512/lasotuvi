/**
 * THẦN SÁT TỬ BÌNH — bộ máy thực thi bảng khai báo trong data/rules/than-sat.json.
 *
 * Mỗi thần sát trong JSON có một `quyTac` (kiểu tra + bảng + trụ áp dụng); file này chỉ là máy thực thi,
 * KHÔNG chứa giá trị bảng nào. Mọi giá trị + nguồn cổ thư/nguồn Việt nằm trong JSON (xem SOURCES.md §2).
 * Các sát tính bằng công thức (Không Vong, Thập Ác Đại Bại, Câu Giáo, Nguyên Thần) có lời giải ngay tại hàm.
 */
import type { Chart, ThanSatLine } from './engine/types';
import THAN_SAT from '../data/rules/than-sat.json';
import TUONG_TAC from '../data/rules/tuong-tac-chi.json';
import { canIndex, chiIndex, canAmDuong } from './engine/can-chi';
import { CAN, CHI } from './engine/rules';

export type { ThanSatLine };

type KhoaTru = 'nien' | 'nguyet' | 'nhat' | 'thoi';
const TEN_TRU: Record<KhoaTru, string> = { nien: 'năm', nguyet: 'tháng', nhat: 'ngày', thoi: 'giờ' };
const CAC_TRU: KhoaTru[] = ['nien', 'nguyet', 'nhat', 'thoi'];
const mod = (n: number, m: number): number => ((n % m) + m) % m;

interface DinhNghiaSat {
  id: string;
  ten: string;
  tenHan: string;
  loai: ThanSatLine['loai'];
  quyTac: Record<string, any>;
  nguon: { kiemChung: string; capDo: string };
  bienThe?: string;
}

/** Kết quả thô của một lần tra: mốc tra + giá trị tìm được (+ nhãn phụ, vd "Thiên La") */
interface KetQuaTra {
  tra: string;
  ketQua: string[];
  nhan?: string;
  /** Ghi đè danh sách trụ chứa kết quả khi kết quả không phải là can/chi đơn (vd cặp "Tý–Ngọ" của Thiên Đồ Sát) */
  tru?: string[];
}

const DANH_SAT = Object.values(THAN_SAT.thanSat as Record<string, DinhNghiaSat>);
const SAT_THEO_ID = new Map(DANH_SAT.map((d) => [d.id, d]));
const BO = THAN_SAT.bo as Record<string, string[][]>;

/** Tên bộ (nhóm chi) chứa một chi, vd "Dần Ngọ Tuất" — theo định nghĩa trong JSON */
function boChua(bo: string[][], chi: string): string {
  const nhom = bo.find((b) => b.includes(chi));
  if (!nhom) throw new Error(`Chi ${chi} không thuộc bộ nào`);
  return nhom.join(' ');
}

/** Trụ nào chứa kết quả (chi, can, hoặc cặp can-chi) của thần sát — `chiTRu` giới hạn ở vài trụ (vd chỉ trụ giờ) */
function truChua(chart: Chart, ketQua: string[], chiTru: KhoaTru[] = CAC_TRU): string[] {
  const kq = ketQua.map((x) => x.trim()).filter(Boolean);
  return chiTru.filter((k) => {
    const p = chart.tuTru[k];
    return kq.some((x) => x === p.chi || x === p.can || x === `${p.can} ${p.chi}`);
  }).map((k) => TEN_TRU[k]);
}

const toKen = (v: string | string[] | undefined): string[] => (v === undefined ? [] : Array.isArray(v) ? v : [v]);

/** Chỉ số 0..59 của một cặp can chi trong hoa giáp */
function idx60(can: string, chi: string): number {
  const c = canIndex(can);
  const z = chiIndex(chi);
  for (let i = 0; i < 60; i++) if (i % 10 === c && i % 12 === z) return i;
  throw new Error(`Cặp can chi không hợp lệ: ${can} ${chi}`);
}

const canChi60 = (i: number): string => `${CAN[i % 10]} ${CHI[i % 12]}`;

/** Dương nam / âm nữ (quy tắc dùng cho Câu Giáo, Nguyên Thần) */
const duongNamAmNu = (chart: Chart): boolean => canAmDuong(chart.tuTru.nien.can) === 'dương' === (chart.input.gender === 'nam');

/** Tuần (甲x) chứa một ngày → hai chi Không Vong của tuần */
function tuanCua(can: string, chi: string): { tuan: string; khongVong: string[] } {
  const bang = SAT_THEO_ID.get('khongVong')!.quyTac.bang as Record<string, string[]>;
  const dauChiIdx = mod(chiIndex(chi) - canIndex(can), 12);
  const tuan = `Giáp ${CHI[dauChiIdx]}`;
  const kv = bang[tuan];
  if (!kv) throw new Error(`Không có bảng Không Vong cho tuần ${tuan}`);
  return { tuan, khongVong: kv };
}

/** Vị trí Câu & Giáo theo chi năm — 《三命通會》論勾絞: dương nam/âm nữ Câu = chi năm +3, Giáo = −3; ngược lại cho âm nam/dương nữ */
export function cauGiaoViTri(chart: Chart): { cau: string; giao: string; cachTinh: string } {
  const i = chiIndex(chart.tuTru.nien.chi);
  const d = duongNamAmNu(chart);
  return {
    cau: CHI[mod(i + (d ? 3 : -3), 12)],
    giao: CHI[mod(i + (d ? -3 : 3), 12)],
    cachTinh: d ? 'dương nam / âm nữ' : 'âm nam / dương nữ',
  };
}

/** Vị trí Nguyên Thần — 《三命通會》論元辰: khối năm đối xung (cách 30), dương nam/âm nữ +1, âm nam/dương nữ −1 */
export function nguyenThanViTri(chart: Chart): string {
  const p = chart.tuTru.nien;
  return canChi60(mod(idx60(p.can, p.chi) + 30 + (duongNamAmNu(chart) ? 1 : -1), 60));
}

/** Danh sách ngày Thập Ác Đại Bại trong 60 hoa giáp — ngày mà Lộc của can ngày rơi vào Không Vong của tuần chứa ngày */
export function thapAchDaiBaiDanh(): string[] {
  const loc = SAT_THEO_ID.get('locThan')!.quyTac.bang as Record<string, string>;
  return Array.from({ length: 60 }, (_, i) => canChi60(i)).filter((_, i) => {
    const can = CAN[i % 10];
    const chi = CHI[i % 12];
    return tuanCua(can, chi).khongVong.includes(loc[can]);
  });
}

/** Thực thi một định nghĩa thần sát → danh sách kết quả thô (chưa lọc) */
function theoQuyTac(dn: DinhNghiaSat, chart: Chart): KetQuaTra[] {
  const q = dn.quyTac;
  const p = chart.tuTru;
  const tru = (q.tru as KhoaTru[] | undefined) ?? [];
  switch (q.kieu) {
    // chi của trụ → tra theo bộ tam hợp / bốn mùa / tứ chính…
    case 'chiTheoBo':
      return tru.map((k) => {
        const bo = boChua(BO[q.bo as string], p[k].chi);
        const kq = toKen(q.bang[bo]);
        // nhãn phụ theo giá trị (vd Ám Kim: Tỵ = 吟呻, Dậu = 破碎, Sửu = 白衣)
        const nhan = q.nhanTheoKetQua?.[kq[0]];
        return { tra: `chi ${TEN_TRU[k]}`, ketQua: kq, nhan };
      });
    // can của trụ → tra bảng
    case 'canTraBang':
      return tru.map((k) => ({ tra: `can ${TEN_TRU[k]}`, ketQua: toKen(q.bang[p[k].can]) }));
    // can của trụ A → tra bảng; chỉ lập khi kết quả đứng ở trụ `truTai` (Dự Sát: 「若日禄在时上遇见…名曰誉煞」).
    // `bangTu` = id thần sát cấp bảng dùng chung (Lộc của 10 can) — không chép lại bảng
    case 'canTraBangTaiTru': {
      const truTai = (q.truTai as KhoaTru[] | undefined) ?? [];
      if (!truTai.length) throw new Error(`canTraBangTaiTru cần truTai (${dn.id})`);
      const bang = (q.bang ?? SAT_THEO_ID.get(q.bangTu as string)!.quyTac.bang) as Record<string, string>;
      return tru.map((k) => {
        const gt = bang[p[k].can];
        const tai = truTai.filter((t) => p[t].chi === gt || p[t].can === gt);
        return {
          tra: `can ${TEN_TRU[k]} → ${gt} phải ở ${TEN_TRU[truTai[0]]}`,
          ketQua: tai.length ? [gt] : [],
          tru: tai.map((t) => TEN_TRU[t]),
        };
      });
    }
    // chi của trụ → tra bảng 12 chi
    case 'chiTruTraBang':
      return tru.map((k) => ({ tra: `chi ${TEN_TRU[k]}`, ketQua: toKen(q.bang[p[k].chi]) }));
    // trụ (mặc định ngày) nằm trong danh sách can-chi
    case 'truTrongDanh': {
      const ds = tru.length ? tru : (['nhat'] as KhoaTru[]);
      return ds.map((k) => ({
        tra: `trụ ${TEN_TRU[k]}`,
        ketQua: q.danh.includes(`${p[k].can} ${p[k].chi}`) ? [`${p[k].can} ${p[k].chi}`] : [],
      }));
    }
    // chi tháng → tra bảng; kết quả phải CÓ trong lá số (chiKhiCo) mới tính là mang sát
    case 'thangChiTraBang':
      return [{ tra: 'chi tháng', ketQua: toKen(q.bang[p.nguyet.chi]) }];
    // chi tháng (mùa) → một hoặc vài cặp can chi; mang sát khi TRỤ NGÀY trùng một cặp trong đó
    case 'thangMuaNgay': {
      const ngay = `${p.nhat.can} ${p.nhat.chi}`;
      return [{ tra: `trụ ngày (mùa của chi tháng ${p.nguyet.chi})`, ketQua: toKen(q.bang[p.nguyet.chi]).filter((x) => x === ngay) }];
    }
    // ngũ hành NẠP ÂM của trụ năm → chi hoặc cặp can-chi cần gặp ở bất kỳ trụ nào (Học Đường, Từ Quán, Chính Ấn)
    case 'napAmNamTraBang': {
      const kq = toKen(q.bang[p.nien.naAmNguHanh]);
      return [{ tra: `nạp âm trụ năm (${p.nien.naAm})`, ketQua: kq }];
    }
    // trụ (mặc định ngày) nằm trong danh sách can-chi theo GIỚI TÍNH (Âm Dương Sát)
    case 'truTrongDanhTheoGioi': {
      const danh: string[] = q.danh[chart.input.gender] ?? [];
      return (tru.length ? tru : (['nhat'] as KhoaTru[])).map((k) => ({
        tra: `trụ ${TEN_TRU[k]}`,
        ketQua: danh.includes(`${p[k].can} ${p[k].chi}`) ? [`${p[k].can} ${p[k].chi}`] : [],
      }));
    }
    // bốn địa chi của tứ trụ đúng bằng một bộ (Quá Kiếm Sát: 「巳酉丑申四柱纯全」)
    case 'truBonChi': {
      const danh = q.danh as string[];
      const chi4 = CAC_TRU.map((k) => p[k].chi);
      return [{ tra: 'bốn địa chi', ketQua: danh.every((c) => chi4.includes(c)) ? [...danh] : [] }];
    }
    // hai chi của một cặp cùng xuất hiện trong tứ trụ
    case 'chiCap': {
      const chi4 = CAC_TRU.map((k) => p[k].chi);
      return (q.cap as string[][]).map(([a, b, nhan]) => ({
        tra: 'cặp chi trong tứ trụ',
        ketQua: chi4.includes(a) && chi4.includes(b) ? [a, b] : [],
        nhan,
      }));
    }
    // cả ba can của một bộ cùng xuất hiện trong 4 thiên can (Tam Kỳ)
    case 'canBa': {
      const can4 = CAC_TRU.map((k) => p[k].can);
      return (q.bo as string[][]).map(([x, y, z, nhan]) => {
        const viTri = [x, y, z].map((c) => can4.indexOf(c));
        const du = viTri.every((v) => v >= 0);
        const thuan = du && viTri[0] < viTri[1] && viTri[1] < viTri[2];
        return { tra: '4 thiên can', ketQua: du ? [x, y, z] : [], nhan: du ? `${nhan} (${thuan ? 'thuận bố' : 'đảo loạn'})` : nhan };
      });
    }
    // Lục Giáp Không Vong của trụ ngày: hai chi thiếu trong tuần 10 ngày chứa ngày
    case 'khongVong': {
      const { tuan, khongVong } = tuanCua(p.nhat.can, p.nhat.chi);
      return [{ tra: 'trụ ngày', ketQua: khongVong, nhan: `tuần ${tuan}` }];
    }
    // Thập Ác Đại Bại: ngày mà LỘC của can ngày rơi vào Không Vong của tuần chứa ngày
    case 'thapAchDaiBai': {
      const ngay = `${p.nhat.can} ${p.nhat.chi}`;
      return [{ tra: 'trụ ngày', ketQua: thapAchDaiBaiDanh().includes(ngay) ? [ngay] : [] }];
    }
    // Câu Giáo: chỉ lập khi lá số thật có chi Câu hoặc chi Giáo
    case 'cauGiao': {
      const { cau, giao, cachTinh } = cauGiaoViTri(chart);
      const chi4 = CAC_TRU.map((k) => p[k].chi);
      return [
        { tra: `chi năm (tính theo ${cachTinh})`, ketQua: chi4.includes(cau) ? [cau] : [], nhan: 'Câu' },
        { tra: `chi năm (tính theo ${cachTinh})`, ketQua: chi4.includes(giao) ? [giao] : [], nhan: 'Giáo' },
      ];
    }
    // Nguyên Thần: phải thấy ở trụ tháng/ngày/giờ mới lập
    case 'nguyenThan': {
      const kq = nguyenThanViTri(chart);
      const co = (['nguyet', 'nhat', 'thoi'] as KhoaTru[]).some((k) => `${p[k].can} ${p[k].chi}` === kq);
      return [{ tra: 'khối năm', ketQua: co ? [kq] : [] }];
    }
    // chi NĂM dịch đi n cung (dương = thuận, âm = nghịch) → chi; mỗi vị trí một nhãn. Dùng kèm chiKhiCo (Trạch Mộ Sát: 「命前五辰…命后五辰」)
    case 'chiNamKhoangCach':
      return ((q.viTri as Array<{ khoangCach: number; nhan?: string }>) ?? []).map((v) => ({
        tra: `chi năm ${v.khoangCach >= 0 ? '+' : '−'}${Math.abs(v.khoangCach)} cung`,
        ketQua: [CHI[mod(chiIndex(p.nien.chi) + v.khoangCach, 12)]],
        nhan: v.nhan,
      }));
    // tuần (甲x) chứa trụ → chi trong bảng; dùng kèm chiKhiCo (Kiếm Phong Sát: 「甲子旬剑辰锋戌…」).
    // Giá trị bảng là mảng chi, hoặc {nhãn: chi} (Kiếm Phong Sát: {kiếm: Thìn, phong: Tuất}) → mỗi nhãn một kết quả
    case 'tuanTraBang':
      return tru.flatMap((k) => {
        const { tuan } = tuanCua(p[k].can, p[k].chi);
        const v = q.bang[tuan];
        const tra = `tuần của trụ ${TEN_TRU[k]} (${tuan})`;
        if (v && !Array.isArray(v) && typeof v === 'object') {
          return Object.entries(v as Record<string, string>).map(([nhan, chi]) => ({ tra, ketQua: [chi], nhan }));
        }
        return [{ tra, ketQua: toKen(v as string | string[] | undefined) }];
      });
    // chi tháng → CAN; đếm số lần can đó đứng ở các trụ `tru` (mặc định ngày + giờ), từ `soLanToiThieu` lần trở lên mới lập
    // (Kích Phong Sát: 「逐月旺干加临，日时带两重者，凶」; Tân Đức Sát: 「寅午戌月丙日时」 — 1 lần). `traNhan` ghi tên mốc tra theo cổ thư
    case 'thangCanDem': {
      const cacTruDem = tru.length ? tru : (['nhat', 'thoi'] as KhoaTru[]);
      const toiThieu = q.soLanToiThieu ?? 2;
      return toKen(q.bang[p.nguyet.chi]).map((c) => {
        const o = cacTruDem.filter((k) => p[k].can === c);
        return {
          tra: q.traNhan ? String(q.traNhan).replace('{chi}', p.nguyet.chi) : `can tháng sinh ${p.nguyet.chi}`,
          ketQua: o.length >= toiThieu ? [c] : [],
          nhan: `${o.length}/${toiThieu} lần${o.length ? ` (${o.map((k) => TEN_TRU[k]).join(' + ')})` : ''}`,
          tru: o.map((k) => TEN_TRU[k]),
        };
      });
    }
    // cặp chi NGÀY × chi GIỜ nằm trong bảng {chi ngày: [chi giờ…]} (Thiên Đồ Sát: 「除子日午时，午日子时外，自余…」)
    case 'ngayChiGioChi': {
      const gio = toKen(q.bang[p.nhat.chi]);
      return [{
        tra: `chi ngày ${p.nhat.chi} × chi giờ ${p.thoi.chi}`,
        ketQua: gio.includes(p.thoi.chi) ? [`${p.nhat.chi}–${p.thoi.chi}`] : [],
        tru: [TEN_TRU.nhat, TEN_TRU.thoi],
      }];
    }
    // cặp chi NĂM × chi GIỜ nằm trong bảng {chi năm: chi giờ} (Quỷ Môn Quan: 「sanh năm Tý gặp giờ Dậu…」)
    case 'nienChiGioChi': {
      const gio = toKen(q.bang[p.nien.chi]);
      return [{
        tra: `chi năm ${p.nien.chi} × chi giờ ${p.thoi.chi}`,
        ketQua: gio.includes(p.thoi.chi) ? [`${p.nien.chi}–${p.thoi.chi}`] : [],
        tru: [TEN_TRU.nien, TEN_TRU.thoi],
      }];
    }
    // tổ hợp điều kiện trên cả lá số (Thiên Hỏa Sát): đủ MỌI chi `chiDu`, có ÍT NHẤT MỘT `canCo`, KHÔNG có bất kỳ `khongCo` nào
    case 'toHop': {
      const chi4 = CAC_TRU.map((k) => p[k].chi);
      const can4 = CAC_TRU.map((k) => p[k].can);
      const chiDu = q.chiDu as string[];
      const canCo = q.canCo as string[];
      const khongCo = q.khongCo as string[];
      const du = chiDu.every((c) => chi4.includes(c));
      const co = canCo.some((c) => can4.includes(c));
      const khong = !khongCo.some((c) => can4.includes(c) || chi4.includes(c));
      return [{
        tra: `đủ ${chiDu.join(' ')} · có ${canCo.join('/')} · không ${khongCo.join('/')}`,
        ketQua: du && co && khong ? [...chiDu] : [],
        nhan: [!du ? `thiếu chi ${chiDu.filter((c) => !chi4.includes(c)).join('/')}` : '', !co ? `không có ${canCo.join('/')}` : '', !khong ? `có ${khongCo.filter((c) => can4.includes(c) || chi4.includes(c)).join('/')}` : ''].filter(Boolean).join('; ') || undefined,
      }];
    }
    default:
      throw new Error(`Chưa hỗ trợ kiểu quy tắc: ${q.kieu} (${dn.id})`);
  }
}

/** An toàn bộ thần sát cho một lá số Tử Bình */
export function anThanSat(chart: Chart): ThanSatLine[] {
  const ketQua: ThanSatLine[] = [];
  for (const dn of DANH_SAT) {
    for (const kq of theoQuyTac(dn, chart)) {
      if (!kq.ketQua.length) continue;
      // `chiKhiCo`: chỉ coi là mang sát khi lá số THẤY chi/can đó (vd Thiên Đức phải thấy được can Đinh); kết quả khi đó
      // chỉ liệt kê đúng can/chi thấy được, và chỉ xét các trụ `chiKhiCoTru` nếu quy tắc giới hạn (vd Thiên Hình Sát chỉ xét giờ)
      if (dn.quyTac.chiKhiCo) {
        const chiTru = dn.quyTac.chiKhiCoTru ? (toKen(dn.quyTac.chiKhiCoTru) as KhoaTru[]) : CAC_TRU;
        const thay = kq.ketQua.filter((x) => truChua(chart, [x], chiTru).length);
        if (!thay.length) continue;
        kq.ketQua = thay;
      }
      const tru = kq.tru ?? truChua(chart, kq.ketQua);
      // nhãn phụ do kiểu quy tắc đặt (vd "Câu"/"Giáo"); nếu không có thì lấy nhãn theo từng giá trị (vd Kho Đầu Quỷ: "chính vị" / "phạm kỵ")
      const nhanTheoGia = kq.nhan ? '' : kq.ketQua.map((x) => dn.quyTac.nhanTheoKetQua?.[x]).filter(Boolean).join('; ');
      const nhan = kq.nhan || nhanTheoGia ? ` — ${kq.nhan || nhanTheoGia}` : '';
      ketQua.push({
        id: dn.id,
        ten: dn.ten,
        tenHan: dn.tenHan,
        loai: dn.loai,
        tra: kq.tra,
        ketQua: kq.ketQua.join(', '),
        truChua: tru,
        moTa: `${dn.ten}${nhan}: tra ${kq.tra} → ${kq.ketQua.join(', ')}${tru.length ? ` — nằm ở trụ ${tru.join(', ')}` : ''}`,
        nguon: dn.nguon.kiemChung,
        capDo: dn.nguon.capDo,
        bienThe: dn.bienThe ?? '',
      });
    }
  }
  return ketQua;
}

export interface TamHoiKetQua {
  ten: string;
  hoa: string;
  bo: string[];
}

/** Tam hội phương vị: đủ 3 chi liền nhau trong lá số (bảng tuong-tac-chi.json → tamHoi) */
export function tamHoi(chi4: string[]): TamHoiKetQua | null {
  const bang = TUONG_TAC.tamHoi.cacHoi as Array<{ bo: string[]; ten: string; hoa: string }>;
  for (const hoi of bang) {
    if (hoi.bo.every((c) => chi4.includes(c))) return { ten: hoi.ten, hoa: hoi.hoa, bo: hoi.bo };
  }
  return null;
}

export interface SaoThaiTue {
  /** Khoảng cách (số cung, theo chiều thuận) từ chi TUỔI đến vị trí của sao trong lá số gốc (0..11) */
  khoangCach: number;
  ten: string;
  tenHan: string;
  /** Tên gọi khác ở các nguồn Tử Vi (vd Thiếu Dương, Trực Phù) */
  tenKhac: string[];
  /** Diễn giải tóm tắt từ nguồn Việt — METHOD-HEURISTIC */
  yNghia: string;
  /** Chi của vị trí đó */
  chi: string;
  /** Cổ thư xác nhận vị trí này không (《三命通會》 — 6/12 vị trí) */
  coThuXacNhan: boolean;
}

interface DongThaiTue {
  khoangCach: number;
  ten: string;
  tenHan: string;
  tenKhac: string[];
  yNghia: string;
  nguon: string | null;
  nguonViet: string;
}

/**
 * 12 Thái Tuế lưu niên: các sao đứng CỐ ĐỊNH tính từ chi TUỔI (Thái Tuế = 0, Tang Môn = +2, Quan Phù = +4, Tử Phù = +5,
 * Điếu Khách = +10, Bệnh Phù = +11/−1…); năm XEM rơi vào cung sao nào thì "gặp" sao đó. Bảng `thaiTue` trong than-sat.json
 * (19 nguồn Việt đồng thuận; 6/12 vị trí được 《三命通會》卷三 xác nhận — xem `nguon` từng dòng).
 */
export function thaiTueLuuNien(chiNamSinh: string, chiNamXem: string): { saoNam: SaoThaiTue | null; viTri: SaoThaiTue[] } {
  const thuTu = (THAN_SAT as { thaiTue?: { thuTu: DongThaiTue[] } }).thaiTue?.thuTu;
  if (!thuTu) throw new Error('Chưa nạp bảng 12 Thái Tuế — xem data/rules/than-sat.json');
  const viTri = thuTu.map((s) => ({
    khoangCach: s.khoangCach,
    ten: s.ten,
    tenHan: s.tenHan,
    tenKhac: s.tenKhac ?? [],
    yNghia: s.yNghia ?? '',
    chi: CHI[mod(chiIndex(chiNamSinh) + s.khoangCach, 12)],
    coThuXacNhan: Boolean(s.nguon),
  }));
  const saoNam = viTri.find((s) => s.chi === chiNamXem) ?? null;
  return { saoNam, viTri };
}
