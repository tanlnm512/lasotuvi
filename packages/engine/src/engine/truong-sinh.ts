import { CHI, TRUONG_SINH_RULES, BANG_TRUONG_SINH } from './rules';
import { chiIndex } from './can-chi';

const GIAI_DOAN = TRUONG_SINH_RULES.giaiDoan as string[];

/**
 * Máp Trường Sinh thập nhị cung của một thiên can trên 12 địa chi
 * (chi → giai đoạn), suy ra từ vị trí Trường Sinh và chiều thuận/nghịch
 * trong data/rules/truong-sinh.json.
 */
export function mapTruongSinh(can: string): Record<string, string> {
  const viTri = BANG_TRUONG_SINH[can];
  if (!viTri) throw new Error(`Thiếu vị trí trường sinh cho can: ${can}`);
  const iBatDau = chiIndex(viTri.tai);
  const buoc = viTri.chieu === 'thuận' ? 1 : -1;

  const map: Record<string, string> = {};
  for (let j = 0; j < 12; j++) {
    const iChi = (iBatDau + buoc * j + 12 * 12) % 12;
    map[CHI[iChi]] = GIAI_DOAN[j];
  }
  return map;
}

/** Giai đoạn trường sinh của can tại một chi cụ thể */
export function truongSinhTai(can: string, chi: string): string {
  const map = MAP_CACHE.get(can) ?? mapTruongSinh(can);
  MAP_CACHE.set(can, map);
  const giaiDoan = map[chi];
  if (!giaiDoan) throw new Error(`Giai đoạn trường sinh không xác định: ${can} tại ${chi}`);
  return giaiDoan;
}

const MAP_CACHE = new Map<string, Record<string, string>>();
