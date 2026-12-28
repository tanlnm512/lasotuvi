// Tháng hiệu dụng cho người sinh tháng nhuận — chế độ lấy trong thang-nhuan.json
import type { CheDoThangNhuan } from './types';

/**
 * "theo-so-thang": tháng nhuận n tính như tháng n.
 * "nua-thang": ngày 1–15 tính tháng n, ngày 16 trở đi tính tháng n + 1 (tháng 13 quay về 1).
 * "thang-sau": tháng nhuận n luôn tính như tháng n + 1 — 《紫微斗数精成》「在排命盘时，凡遇闰月出生的，作下一个月来推排」 (mệnh bàn).
 */
export function thangHieuDung(thangAm: number, laThangNhuan: boolean, ngayAm: number, cheDo: CheDoThangNhuan): number {
  if (!laThangNhuan || cheDo === 'theo-so-thang') return thangAm;
  if (cheDo === 'thang-sau') return (thangAm % 12) + 1;
  return ngayAm > 15 ? (thangAm % 12) + 1 : thangAm;
}
