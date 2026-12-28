// Hai sao có thuật toán riêng: Tuần Không (旬空 — theo tuần của năm sinh) và Đẩu Quân (斗君 — Thái Tuế − tháng + giờ)
import { canIndex, chiIndex } from '../engine/can-chi';
import { chiNamSo, chiTai } from './dung-chung';
import type { BoiCanhAnSao, Sao } from './types';

/**
 * Tuần Không — Bài 15: từ chi năm sinh ghép can-chi thuận tới can Quý, an Tuần ở HAI cung kế tiếp.
 * Tương đương quyết cổ thư §38 "Giáp Tý tuần trung Tuất Hợi không..."
 */
/** Hai cung Tuần Không (旬中空亡) của một cặp can–chi: 2 cung kế tiếp sau can Quý kể từ chi đó */
export function tuanKhongCua(can: string, chi: string): string[] {
  const chiQuy = chiIndex(chi) + (canIndex('Quý') - canIndex(can));
  return [chiTai(chiQuy + 1), chiTai(chiQuy + 2)];
}

export function anTuanNam(_sao: Sao, bc: BoiCanhAnSao): string[] {
  return tuanKhongCua(bc.canNam, bc.chiNam);
}

/** Đẩu Quân — Bài 15: từ cung Thái Tuế (chi năm) kể tháng Giêng đếm nghịch tới tháng sinh, rồi kể giờ Tý đếm thuận tới giờ sinh */
export function anDauQuan(_sao: Sao, bc: BoiCanhAnSao): string[] {
  return [chiTai(chiNamSo(bc) - (bc.thang - 1) + bc.iGio)];
}
