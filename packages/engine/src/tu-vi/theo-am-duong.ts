// Âm dương năm sinh: can dương → dương nam/dương nữ, can âm → âm nam/âm nữ (cổ thư Toàn Tập mục 2)
import type { Gender } from '../engine/types';
import { DUONG_CAN } from './data';

/** true = dương nam hoặc âm nữ (đi thuận); false = âm nam hoặc dương nữ (đi nghịch) */
export function laDuongNamAmNu(canNam: string, gioiTinh: Gender): boolean {
  return DUONG_CAN.includes(canNam) === (gioiTinh === 'nam');
}

export function tenAmDuong(canNam: string, gioiTinh: Gender): 'dương nam' | 'âm nam' | 'dương nữ' | 'âm nữ' {
  const duong = DUONG_CAN.includes(canNam);
  if (gioiTinh === 'nam') return duong ? 'dương nam' : 'âm nam';
  return duong ? 'dương nữ' : 'âm nữ';
}
