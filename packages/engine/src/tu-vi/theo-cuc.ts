// Sao an theo CỤC: Tử Vi (cục + ngày sinh) kéo theo hai chòm 14 chính tinh
import { chiIndex, naAm } from '../engine/can-chi';
import { MA_NGU_HANH_CUC } from './data';
import { chiGoc, chiTai } from './dung-chung';
import type { BoiCanhAnSao, Sao } from './types';

/** Ngũ hành cục = số cục theo ngũ hành nạp âm của can-chi cung Mệnh (tu-vi.json nguHanhCuc) */
export function nguHanhCucCuaCung(can: string, chi: string): number {
  const na = naAm(can, chi);
  const so = MA_NGU_HANH_CUC[na.nguHanh];
  if (so === undefined) throw new Error(`Không có số cục cho nạp âm ${na.ten} (${na.nguHanh})`);
  return so;
}

/**
 * An Tử Vi — công thức mượn a (Bài 7 giáo trình; ghi trong sao-theo-cuc.json):
 * tìm a nhỏ nhất để (ngày + a) chia hết cho số cục, b = (ngày + a) / cục;
 * đếm thuận từ Dần = 1 đến b; a lẻ lùi a cung, a chẵn tiến a cung.
 */
export function chiTuyVi(cuc: number, ngay: number): string {
  let a = 0;
  while ((ngay + a) % cuc !== 0) a++; // a luôn nhỏ hơn số cục nên vòng lặp luôn dừng
  const b = (ngay + a) / cuc;
  const goc = chiIndex('Dần') + b - 1;
  return chiTai(goc + (a % 2 === 1 ? -a : a));
}

export function anTuyVi(_sao: Sao, bc: BoiCanhAnSao): string[] {
  return [chiTuyVi(bc.cuc, bc.ngay)];
}

/** Sao chòm: cach = số cung so với sao gốc (âm = nghịch), hoặc lật gương qua trục (Thiên Phủ) */
export function anChomSao(sao: Sao, viTri: Map<string, string[]>): string[] {
  const goc = chiGoc(sao, viTri);
  if (sao.latGuongQua) {
    // đối xứng qua trục Dần–Thân: chỉ số = 2 × chỉ số trục − chỉ số gốc
    return [chiTai(2 * chiIndex(sao.latGuongQua) - goc)];
  }
  if (sao.cach === undefined) throw new Error(`An sao ${sao.ten}: chòm sao phải có cach hoặc latGuongQua`);
  return [chiTai(goc + sao.cach)];
}
