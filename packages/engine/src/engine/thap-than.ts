import { THAP_THAN_RULES } from './rules';
import { canAmDuong, canNguHanh, hanhSinhRa, hanhKhac } from './can-chi';

const BANG_QUY_TAC = new Map(
  (THAP_THAN_RULES.quyTac as Array<{ quanHe: string; thapThan: string }>).map((r) => [r.quanHe, r.thapThan])
);

/**
 * Thập thần của can X so với Nhật Can Y — suy diễn tất định từ quan hệ Ngũ Hành
 * và tính âm dương, theo bảng quy tắc trong data/rules/thap-than.json.
 */
export function thapThanCuaCan(y: string, x: string): string {
  const hanhX = canNguHanh(x);
  const hanhY = canNguHanh(y);
  const cungAD = canAmDuong(x) === canAmDuong(y);

  let quanHe: string;
  if (hanhX === hanhY) {
    quanHe = cungAD ? 'Y và X cùng ngũ hành, cùng âm dương' : 'Y và X cùng ngũ hành, khác âm dương';
  } else if (hanhSinhRa(hanhY) === hanhX) {
    quanHe = cungAD ? 'Y sinh X, cùng âm dương' : 'Y sinh X, khác âm dương';
  } else if (hanhSinhRa(hanhX) === hanhY) {
    quanHe = cungAD ? 'X sinh Y, cùng âm dương' : 'X sinh Y, khác âm dương';
  } else if (hanhKhac(hanhY) === hanhX) {
    quanHe = cungAD ? 'Y khắc X, cùng âm dương' : 'Y khắc X, khác âm dương';
  } else if (hanhKhac(hanhX) === hanhY) {
    quanHe = cungAD ? 'X khắc Y, cùng âm dương' : 'X khắc Y, khác âm dương';
  } else {
    throw new Error(`Không xác định quan hệ ngũ hành giữa ${y} và ${x}`);
  }

  const thapThan = BANG_QUY_TAC.get(quanHe);
  if (!thapThan) throw new Error(`Thiếu quy tắc thập thần cho quan hệ: ${quanHe}`);
  return thapThan;
}

/** Thập thần của từng tàng can trong một chi, so với nhật can y */
export function thapThanCuaTangCan(y: string, tangCanList: string[]): string[] {
  return tangCanList.map((tc) => thapThanCuaCan(y, tc));
}
