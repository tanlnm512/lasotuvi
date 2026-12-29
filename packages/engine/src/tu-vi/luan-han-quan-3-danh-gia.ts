// Đợt 12 (29/12/2026) — MÁY HÓA LUẬN HẠN 卷三 (行限宫歌 + 所忌诀) theo ĐẠI HẠN của lá số.
// Data: data/tu-vi/luan-han-quan-3-danh-gia.json (generator scripts/bo-sung-luan-han-danh-gia.py — ánh xạ đọc
// NGUYÊN VĂN dòng 130–295 của bản thảo 《紫微斗數全書》卷三: mỗi dòng nêu id đoạn → cung hiện bằng TÊN HÁN NHƯ
// ĐỀ CÂU (子宫…亥宫 — 行限宫歌 nói theo chi cung, không phải 命宫/兄弟宫), đoạn không nêu cung tường minh →
// boQua kèm lý do, KHÔNG gán mù; chiNeu chỉ chương 所忌诀 = chi kiêng duy nhất bản thảo nêu ở chú).
// HAI ngữ nghĩa ghép theo chương (sửa đợt 12 sau soát chéo):
//   · 行限宫歌 (32 đoạn): cungHien là CUNG HÀNH HẠN — ghép khi đại hạn của lá đi đúng chi ấy (đại hạn ở Dần →
//     「到寅宫」); 8 đoạn có chữ 生人 trong thân câu kèm ghiChu nhắc điều kiện can/chi năm sinh (đọc thân câu).
//   · 所忌诀 (4 đoạn): cungHien là CHI NĂM SINH nêu ở đề (「人生子命」 = người sinh Tý) — chỉ ghép cho lá đúng
//     chi năm sinh; chiNeu có → cảnh báo khi đại hạn đi vào đúng chi ấy; chiNeu thiếu (kiêng nhiều chi) → ghép
//     mọi đại hạn. Mỗi đoạn 诀 ghép được luôn mang ghiChu tiếng Việt nêu rõ điều kiện.
// 7 đoạn của 4 chương văn xuôi còn lại giữ vai trò tham khảo như đợt 11 (src/tu-vi/luan-han-quan-3.ts).
// Hàm thuần — không dùng Date, cùng lá số ra cùng kết quả.
import danhGiaJson from '../../data/tu-vi/luan-han-quan-3-danh-gia.json';
import { CAN_CHI } from '../engine/rules';
import { LUAN_HAN_QUAN_3 } from './luan-han-quan-3';
import type { LaSoTuVi } from './types';

/** Một đoạn hành hạn đã máy hóa — cung là tên Hán như đề câu (子宫…亥宫); chi = chi kiêng của 所忌诀; ghiChu = điều kiện áp */
export interface DoanHanDanhGia {
  id: string;
  cung: string;
  chi?: string;
  ghiChu?: string;
  chuHan: string;
  dich: string;
  tone: 'cat' | 'hung' | 'trung';
}

/** Kết quả của MỘT đại hạn — đúng thứ tự lsv.daiHan */
export interface HanDanhGia {
  chiCungDaiHan: string;
  tuoiBatDau: number;
  tuoiKetThuc: number;
  doan: DoanHanDanhGia[];
}

/** Một dòng ánh xạ trong data — `chung` là chữ nguyên văn làm bằng chứng ánh xạ */
export interface DongDanhGia {
  idDoan: string;
  cungHien: string;
  chiNeu?: string;
  vaiTro: string;
  chung: string;
  ghiChu?: string;
}

/** Một dòng boQua / ghiChuBoQuo trong data */
export interface DongBoQua {
  idDoan: string;
  lyDo: string;
}

interface DataDanhGia {
  methodFlag: string;
  quyUoc: string[];
  danhGia: DongDanhGia[];
  ghiChuBoQuo: DongBoQua[];
  boQua: DongBoQua[];
}

const DATA = danhGiaJson as unknown as DataDanhGia;

// ==================== KIỂM KHI NẠP — lệch data thì ném lỗi (giống LUAN_HAN_QUAN_3) ====================

const nen = (s: string): string => s.replace(/[\s\u3000\u00a0]+/g, '');
const CHU_CHI = /^[子丑寅卯辰巳午未申酉戌亥]$/;
const CHU_CHI_CUNG = /^[子丑寅卯辰巳午未申酉戌亥]宫$/;
const CHUONG_MAY_HOA = ['论大小限星辰过十二宫遇十二支所忌诀', '论立命行限宫歌'];
const TEN_KY = CHUONG_MAY_HOA[0];
const GHI_CHU_SINH_NHAN =
  'câu nêu điều kiện can/chi năm sinh (đọc thân câu trước khi kết luận) — không phải kết luận áp cho mọi người';

const BANG_DOAN = new Map(LUAN_HAN_QUAN_3.map((d) => [d.id, d]));
const ID_2_CHUONG = new Set(
  LUAN_HAN_QUAN_3.filter((d) => CHUONG_MAY_HOA.includes(d.chuong)).map((d) => d.id)
);

const idDanhGia = new Set<string>();
for (const r of DATA.danhGia) {
  if (!BANG_DOAN.has(r.idDoan)) throw new Error(`Danh giá hành hạn: idDoan lạ "${r.idDoan}"`);
  if (idDanhGia.has(r.idDoan)) throw new Error(`Danh giá hành hạn: idDoan trùng "${r.idDoan}"`);
  if (!CHU_CHI_CUNG.test(r.cungHien)) throw new Error(`Danh giá hành hạn: ${r.idDoan} cungHien lạ "${r.cungHien}"`);
  if (r.vaiTro !== 'daiHan') throw new Error(`Danh giá hành hạn: ${r.idDoan} vaiTro phải là "daiHan"`);
  const d = BANG_DOAN.get(r.idDoan)!;
  if (!nen(r.chung) || !nen(d.chuHan).includes(nen(r.chung))) {
    throw new Error(`Danh giá hành hạn: ${r.idDoan} bằng chứng "chung" không nằm trong chuHan của đoạn`);
  }
  if (r.chiNeu !== undefined && (!CHU_CHI.test(r.chiNeu) || !nen(d.chuHan).includes(r.chiNeu))) {
    throw new Error(`Danh giá hành hạn: ${r.idDoan} chiNeu lạ "${r.chiNeu}"`);
  }
  // ghiChu: 行限宫歌 — chỉ đoạn có 生人 mới được nhắc điều kiện can/chi năm sinh; 所忌诀 có chiNeu → ghiChu nguồn chú
  if (d.chuong === TEN_KY) {
    if (r.chiNeu === undefined && r.ghiChu !== undefined) {
      throw new Error(`Danh giá hành hạn: ${r.idDoan} (诀) bỏ chiNeu thì lý do phải nằm ở ghiChuBoQuo của data`);
    }
  } else if (nen(d.chuHan).includes('生人') ? r.ghiChu !== GHI_CHU_SINH_NHAN : r.ghiChu !== undefined) {
    throw new Error(`Danh giá hành hạn: ${r.idDoan} ghiChu không khớp quy tắc 生人 của data`);
  }
  idDanhGia.add(r.idDoan);
}
for (const b of DATA.boQua) {
  if (!ID_2_CHUONG.has(b.idDoan) || idDanhGia.has(b.idDoan)) {
    throw new Error(`Danh giá hành hạn: boQua "${b.idDoan}" lạ hoặc trùng dòng ánh xạ`);
  }
  if (!b.lyDo.trim()) throw new Error(`Danh giá hành hạn: boQua "${b.idDoan}" thiếu lý do`);
}
// phủ kín: ánh xạ + boQua == đúng 83 đoạn của 2 chương máy hóa, không thừa không thiếu
if (idDanhGia.size + DATA.boQua.length !== ID_2_CHUONG.size) {
  throw new Error(
    `Danh giá hành hạn: ánh xạ (${idDanhGia.size}) + boQua (${DATA.boQua.length}) phải phủ kín ${ID_2_CHUONG.size} đoạn của 2 chương`
  );
}
// 所忌诀 bỏ chiNeu thì phải có lý do trong ghiChuBoQuo — và chỉ những dòng ấy mới có
const thieuChiNeu = DATA.danhGia
  .filter((r) => r.chiNeu === undefined && BANG_DOAN.get(r.idDoan)?.chuong === TEN_KY)
  .map((r) => r.idDoan)
  .sort();
const ghiChuBoQuo = [...DATA.ghiChuBoQuo].map((g) => g.idDoan).sort();
if (JSON.stringify(thieuChiNeu) !== JSON.stringify(ghiChuBoQuo)) {
  throw new Error('Danh giá hành hạn: ghiChuBoQuo phải khớp đúng các dòng 诀 thiếu chiNeu');
}

// ==================== BẢNG TRA CƠ SỞ ====================

/** chi Việt ↔ chi Hán của data rules (Tý ↔ 子 … Hợi ↔ 亥) — đủ 12 chi, kiểm khi nạp */
const CHI_HAN_THEO_VIET: Readonly<Record<string, string>> = Object.fromEntries(
  Object.entries(CAN_CHI.hanVietChi).map(([han, viet]) => [viet, han]),
);
const CHI_VIET_THEO_HAN: Readonly<Record<string, string>> = { ...CAN_CHI.hanVietChi };
if (Object.keys(CHI_HAN_THEO_VIET).length !== 12 || Object.keys(CHI_VIET_THEO_HAN).length !== 12) {
  throw new Error('Danh giá hành hạn: bảng chi Hán ↔ Việt phải đủ 12 chi');
}

// ==================== MÁY GHÉP ĐẠI HẠN ====================

/**
 * Máy hóa 行限宫歌 + 所忌诀 theo ĐẠI HẠN — hai ngữ nghĩa theo chương (90 đoạn data chỉ có 36 đoạn nêu
 * tường minh cung/chi; phần mơ hồ đã vào boQua của data, KHÔNG gán mù):
 *   · 行限宫歌: ghép theo CUNG HÀNH HẠN — đại hạn ở Dần → các đoạn 「到寅宫」; đoạn có 生人 kèm ghiChu nhắc
 *     điều kiện can/chi năm sinh (đọc thân câu trước khi kết luận).
 *   · 所忌诀: cungHien là CHI NĂM SINH nêu ở đề — chỉ ghép khi chi năm sinh của lá (lsv.namCanChi) trùng;
 *     chiNeu có → chỉ ghép khi đại hạn đi vào đúng chi ấy; chiNeu thiếu (kiêng nhiều chi) → ghép mọi đại hạn.
 *     Mỗi đoạn 诀 ghép được luôn mang ghiChu tiếng Việt nêu rõ điều kiện.
 * `chiCungDaiHan` = chi cung đại hạn NHƯ engine ghi ở lsv.daiHan.chiCung (tiếng Việt, vd "Ngọ").
 * Hàm thuần — cùng lá số ra cùng kết quả.
 */
export function luanHanDaiHan(lsv: LaSoTuVi): HanDanhGia[] {
  // chi NĂM SINH của lá (từ can chi năm) — chương 所忌诀 tra theo chi này, không phải theo chi đại hạn
  const chiSinhHan = CHI_HAN_THEO_VIET[lsv.namCanChi.split(' ')[1] ?? ''];
  if (!chiSinhHan) throw new Error(`luanHanDaiHan: chi năm sinh lạ "${lsv.namCanChi}"`);
  return lsv.daiHan.map((han) => {
    const chiHan = CHI_HAN_THEO_VIET[han.chiCung];
    if (!chiHan) throw new Error(`luanHanDaiHan: chi cung đại hạn lạ "${han.chiCung}"`);
    const cung = `${chiHan}宫`;
    const doan = DATA.danhGia
      .filter((r) => {
        const d = BANG_DOAN.get(r.idDoan)!;
        if (d.chuong === TEN_KY) {
          if (r.cungHien !== `${chiSinhHan}宫`) return false; // quy tắc của người sinh chi khác → không áp
          return r.chiNeu === undefined || r.chiNeu === chiHan; // chiNeu có → chỉ khi đại hạn đi vào chi ấy
        }
        return r.cungHien === cung; // 行限宫歌: ghép theo cung hành hạn
      })
      .map((r) => {
        const d = BANG_DOAN.get(r.idDoan);
        if (!d) throw new Error(`luanHanDaiHan: không tìm thấy đoạn "${r.idDoan}" trong LUAN_HAN_QUAN_3`);
        let ghiChu = r.ghiChu;
        if (d.chuong === TEN_KY) {
          const vietSinh = CHI_VIET_THEO_HAN[r.cungHien[0] ?? ''] ?? r.cungHien[0];
          const ghiKy =
            r.chiNeu !== undefined
              ? `quy tắc 所忌诀 áp cho người sinh năm ${vietSinh} — cảnh báo khi đại hạn đi vào ${CHI_VIET_THEO_HAN[r.chiNeu] ?? r.chiNeu}`
              : `quy tắc 所忌诀 áp cho người sinh năm ${vietSinh} — bản thảo kiêng nhiều chi nên ghép cho mọi đại hạn (xem ghiChuBoQuo của data)`;
          ghiChu = r.ghiChu ? `${ghiKy}; ${r.ghiChu}` : ghiKy;
        }
        return {
          id: r.idDoan,
          cung,
          ...(r.chiNeu !== undefined ? { chi: r.chiNeu } : {}),
          ...(ghiChu !== undefined ? { ghiChu } : {}),
          chuHan: d.chuHan,
          dich: d.dich,
          tone: d.tone,
        };
      });
    return { chiCungDaiHan: han.chiCung, tuoiBatDau: han.tuoiBatDau, tuoiKetThuc: han.tuoiKetThuc, doan };
  });
}

/** Toàn bộ dòng ánh xạ (36 dòng, đúng thứ tự data) — bản sao, nơi gọi tự do hiển thị */
export const LUAN_HAN_DANH_GIA: readonly DongDanhGia[] = [...DATA.danhGia];

/** Các đoạn KHÔNG máy hóa được (47 đoạn) kèm lý do đọc nguyên văn — đúng thứ tự data */
export const LUAN_HAN_BO_QUA: readonly DongBoQua[] = [...DATA.boQua];

/** Lý do bỏ chiNeu của các dòng ánh xạ 所忌诀 nêu nhiều chi / thơ–chú mâu thuẫn (001, 006) */
export const LUAN_HAN_GHI_CHU_BO_QUO: readonly DongBoQua[] = [...DATA.ghiChuBoQuo];

/** Quy ước phương pháp ánh xạ (bản sao của quyUoc trong data) */
export const QUY_UOC_LUAN_HAN_DANH_GIA: readonly string[] = [...DATA.quyUoc];
