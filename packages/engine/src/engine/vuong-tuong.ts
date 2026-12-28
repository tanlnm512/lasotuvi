import { BANG_VUONG_TUONG } from './rules';
import { chiNguHanh } from './can-chi';

/**
 * Mùa theo nguyệt chi (tiết khí) — Dần+Mão Xuân, Tỵ+Ngọ Hạ, Thân+Dậu Thu,
 * Hợi+Tý Đông, Thìn+Tuất+Sửu+Mùi Tứ Quý (thổ vượng).
 */
export function muaCuaThang(chiThang: string): string {
  const mua: Record<string, string> = {
    Dần: 'Xuân',
    Mão: 'Xuân',
    Tỵ: 'Hạ',
    Ngọ: 'Hạ',
    Thân: 'Thu',
    Dậu: 'Thu',
    Hợi: 'Đông',
    Tý: 'Đông',
    Thìn: 'Tứ Quý',
    Tuất: 'Tứ Quý',
    Sửu: 'Tứ Quý',
    Mùi: 'Tứ Quý',
  };
  const v = mua[chiThang];
  if (!v) throw new Error(`Không xác định mùa cho chi: ${chiThang}`);
  return v;
}

/** Trạng thái Vượng/Tương/Hưu/Tù/Tử của một ngũ hành theo mùa (nguyệt lệnh) */
export function trangThaiVuongTuong(chiThang: string, hanh: string): { mua: string; trangThai: string } {
  const mua = muaCuaThang(chiThang);
  const bang = BANG_VUONG_TUONG[mua];
  const trangThai = Object.entries(bang).find(([, h]) => h === hanh)?.[0];
  if (!trangThai) throw new Error(`Không xác định trạng thái của hành ${hanh} trong mùa ${mua}`);
  return { mua, trangThai };
}

/** Ngũ hành của nguyệt lệnh = hành chi của tháng */
export function hanhNguyetLenh(chiThang: string): string {
  return chiNguHanh(chiThang);
}
