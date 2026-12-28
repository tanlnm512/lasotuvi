import {
  CAN,
  CHI,
  CAN_INFO,
  CHI_INFO,
  BANG_TANG_CAN,
  NA_AM_TABLE,
  BANG_NGU_THU_DON,
  BANG_NGU_HO_DON,
  HANH_SINH,
  HANH_KHAC,
} from './rules';

export function canIndex(can: string): number {
  const i = CAN.indexOf(can);
  if (i < 0) throw new Error(`Thiên can không hợp lệ: ${can}`);
  return i;
}

export function chiIndex(chi: string): number {
  const i = CHI.indexOf(chi);
  if (i < 0) throw new Error(`Địa chi không hợp lệ: ${chi}`);
  return i;
}

export function canAmDuong(can: string): 'dương' | 'âm' {
  return CAN_INFO.get(can)!.amDuong as 'dương' | 'âm';
}

export function canNguHanh(can: string): string {
  return CAN_INFO.get(can)!.nguHanh;
}

export function chiNguHanh(chi: string): string {
  return CHI_INFO.get(chi)!.nguHanh;
}

export function ganZhi(iCan: number, iChi: number): string {
  return `${CAN[iCan % 10]} ${CHI[iChi % 12]}`;
}

export function tangCanCuaChi(chi: string): string[] {
  const v = BANG_TANG_CAN[chi];
  if (!v) throw new Error(`Không có tàng can cho chi: ${chi}`);
  return v;
}

export function naAm(can: string, chi: string): { ten: string; nguHanh: string } {
  const v = NA_AM_TABLE[`${can} ${chi}`];
  if (!v) throw new Error(`Không có na âm cho tổ hợp: ${can} ${chi}`);
  return v;
}

/** Chi của giờ sinh theo giờ lẻ (23:00-00:59 = Tý) — theo data/rules/gio-chi.json */
export function chiCuaGio(hour: number): string {
  const idx = Math.floor((hour + 1) / 2) % 12;
  return CHI[idx];
}

/** Can của giờ sinh theo Ngũ Thử Độn (data/rules/gio-chi.json) */
export function canCuaGio(canNgay: string, chiGio: string): string {
  const batDau = BANG_NGU_THU_DON[canNgay];
  const khoangCach = chiIndex(chiGio); // giờ Tý = chỉ số 0
  return CAN[(canIndex(batDau) + khoangCach) % 10];
}

/** Can của tháng theo Ngũ Hổ Độn (data/rules/ngu-ho-don.json), tháng Dần = bắt đầu */
export function canThang(canNam: string, chiThang: string): string {
  const batDau = BANG_NGU_HO_DON[canNam];
  const khoangCach = (chiIndex(chiThang) - chiIndex('Dần') + 12) % 12;
  return CAN[(canIndex(batDau) + khoangCach) % 10];
}

/**
 * Sinh/khắc ngũ hành — từ data/rules/can-chi.json (tương sinh / tương khắc).
 */
export function hanhSinhRa(hanh: string): string {
  const v = HANH_SINH[hanh];
  if (!v) throw new Error(`Ngũ hành không hợp lệ: ${hanh}`);
  return v;
}

export function hanhKhac(hanh: string): string {
  const v = HANH_KHAC[hanh];
  if (!v) throw new Error(`Ngũ hành không hợp lệ: ${hanh}`);
  return v;
}
