import canChi from '../../data/rules/can-chi.json';
import tangCan from '../../data/rules/tang-can.json';
import thapThanRules from '../../data/rules/thap-than.json';
import naAmRules from '../../data/rules/na-am.json';
import truongSinhRules from '../../data/rules/truong-sinh.json';
import vuongTuongRules from '../../data/rules/vuong-tuong-huu-tu-tu.json';

import cuongNhuocRules from '../../data/rules/than-cuong-nhuoc.json';
import dungThanRules from '../../data/rules/dung-than.json';
import daiVanRules from '../../data/rules/dai-van.json';
import gioChiRules from '../../data/rules/gio-chi.json';
import nguHoDonRules from '../../data/rules/ngu-ho-don.json';
import tietKhiRules from '../../data/rules/tiet-khi.json';
import tuongTacChiRules from '../../data/rules/tuong-tac-chi.json';
import tuongTacCanRules from '../../data/rules/tuong-tac-can.json';
import nhatCanYNghia from '../../data/rules/nhat-can-y-nghia.json';
import thapThanYNghia from '../../data/rules/thap-than-y-nghia.json';
import truongSinhYNghia from '../../data/rules/truong-sinh-y-nghia.json';
import vuongTuongYNghia from '../../data/rules/vuong-tuong-y-nghia.json';
import diaChiYNghia from '../../data/rules/dia-chi-y-nghia.json';
import naAmYNghia from '../../data/rules/na-am-y-nghia.json';
import toHopLuanRules from '../../data/rules/to-hop-luan.json';

export const CAN_CHI = canChi;
export const TANG_CAN = tangCan;
export const THAP_THAN_RULES = thapThanRules;
export const NA_AM_RULES = naAmRules;
export const TRUONG_SINH_RULES = truongSinhRules;
export const VUONG_TUONG_RULES = vuongTuongRules;
export const CUONG_NHUOC_RULES = cuongNhuocRules;
export const DUNG_THAN_RULES = dungThanRules;
export const DAI_VAN_RULES = daiVanRules;
export const GIO_CHI_RULES = gioChiRules;
export const NGU_HO_DON_RULES = nguHoDonRules;
export const TIET_KHI_RULES = tietKhiRules;
export const TUONG_TAC_CHI_RULES = tuongTacChiRules;
export const TUONG_TAC_CAN_RULES = tuongTacCanRules;
export const NHAT_CAN_Y_NGHIA = nhatCanYNghia;
export const THAP_THAN_Y_NGHIA = thapThanYNghia;
export const TRUONG_SINH_Y_NGHIA = truongSinhYNghia;
export const VUONG_TUONG_Y_NGHIA = vuongTuongYNghia;
export const DIA_CHI_Y_NGHIA = diaChiYNghia;
export const NA_AM_Y_NGHIA = naAmYNghia;
export const TO_HOP_LUAN_RULES = toHopLuanRules;

export const BANG_LUC_XUNG = (tuongTacChiRules.lucXung.cacCap as [string, string][]).map(
  ([a, b]) => `${a}|${b}`
);
export const BANG_LUC_HOP = tuongTacChiRules.lucHop.cacCap as Array<{ cap: [string, string]; hoa: string }>;
export const BANG_LUC_HOP_KEY = BANG_LUC_HOP.map(({ cap }) => `${cap[0]}|${cap[1]}`);
export const BANG_TAM_HOP = tuongTacChiRules.tamHop.cacBo as Array<{ bo: string[]; hoa: string; ten: string }>;
export const BANG_LUC_HAI = (tuongTacChiRules.lucHai.cacCap as [string, string][]).map(
  ([a, b]) => `${a}|${b}`
);
export const BANG_LUC_HOP_CAP = BANG_LUC_HOP.map(({ cap }) => `${cap[0]}|${cap[1]}`);
export const BANG_NGU_HOP_CAN = tuongTacCanRules.nguHop.cacCap as Array<{ cap: [string, string]; hoa: string }>;
export const BANG_NGU_HOP_CAN_KEY = BANG_NGU_HOP_CAN.map(({ cap }) => `${cap[0]}|${cap[1]}`);
export const Y_NGHIA_NHAT_CAN = nhatCanYNghia.yNghia as Record<string, string>;
export const MANH_NHAT_CAN = (nhatCanYNghia.manh ?? {}) as Record<string, string>;
export const LUU_Y_NHAT_CAN = (nhatCanYNghia.luuY ?? {}) as Record<string, string>;
export const Y_NGHIA_THAP_THAN = thapThanYNghia.yNghia as Record<string, string>;
export const MO_RONG_THAP_THAN = (thapThanYNghia.moRong ?? {}) as Record<
  string,
  { manh: string; luuY: string }
>;
export const Y_NGHIA_TRUONG_SINH = truongSinhYNghia.yNghia as Record<string, string>;
export const Y_NGHIA_VUONG_TUONG = vuongTuongYNghia.yNghia as Record<string, string>;
export const Y_NGHIA_DIA_CHI = diaChiYNghia.yNghia as Record<string, string>;
export const Y_NGHIA_NA_AM = naAmYNghia.yNghia as Record<string, string>;

/** Chuyển can chi Hán văn từ lunar-typescript sang tên Việt ("庚午" → "Canh Ngọ") */
export function hanGanZhiToViet(s: string): string {
  return [...s].map(hanKyTuToViet).join(' ');
}

/** Dịch một ký tự Hán đơn (can/chi) */
export function hanKyTuToViet(ch: string): string {
  const v = HAN_VIET[ch];
  if (!v) throw new Error(`Không nhận diện được ký tự Hán: ${ch}`);
  return v;
}

/** Tên Việt của tiết khí từ khóa getJieQiTable() (chữ giản thể hoặc mã pinyin) */
export function tietKhiToViet(key: string): string {
  const v = BANG_TIET_KHI_HAN[key] ?? BANG_TIET_KHI_PINYIN[key];
  if (!v) throw new Error(`Không nhận diện được tiết khí: ${key}`);
  return v;
}

/** Bảng na âm tra nhanh theo "Can Chi" (vd "Giáp Tý") */
export const NA_AM_TABLE: Record<string, { ten: string; nguHanh: string }> = {};
for (const row of NA_AM_RULES.naAm) {
  for (const canChi of row.cacCanChi) {
    NA_AM_TABLE[canChi] = { ten: row.ten, nguHanh: row.nguHanh };
  }
}

/** Danh sách can / chi theo thứ tự chuẩn */
export const CAN: string[] = CAN_CHI.thienCan.map((c) => c.ten);
export const CHI: string[] = CAN_CHI.diaChi.map((c) => c.ten);

export const CAN_INFO = new Map(CAN_CHI.thienCan.map((c) => [c.ten, c]));
export const CHI_INFO = new Map(CAN_CHI.diaChi.map((c) => [c.ten, c]));

// Các bảng tra keyof-chuỗi: nạp từ JSON nhưng tra cứu bằng string → khai báo Record
export const BANG_TANG_CAN = TANG_CAN.tangCan as Record<string, string[]>;
export const BANG_NGU_THU_DON = GIO_CHI_RULES.nguThuDon as Record<string, string>;
export const BANG_NGU_HO_DON = NGU_HO_DON_RULES.nguHoDon as Record<string, string>;
export const HANH_SINH = CAN_CHI.nguHanhTuongSinh as Record<string, string>;
export const HANH_KHAC = CAN_CHI.nguHanhTuongKhac as Record<string, string>;
export const BANG_TIET_KHI_HAN = TIET_KHI_RULES.hanGianThe as Record<string, string>;
export const BANG_TIET_KHI_PINYIN = TIET_KHI_RULES.maPinyin as Record<string, string>;
export const BANG_TRUONG_SINH = TRUONG_SINH_RULES.viTriTruongSinh as Record<
  string,
  { tai: string; chieu: string }
>;
export const BANG_VUONG_TUONG = VUONG_TUONG_RULES.mua as Record<string, Record<string, string>>;
export const HAN_VIET: Record<string, string> = {
  ...CAN_CHI.hanVietCan,
  ...CAN_CHI.hanVietChi,
};
