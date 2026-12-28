// Sao an theo CAN năm sinh: tra bảng can → chi (Triệt Không chiếm 2 cung)
import { tachChi } from './dung-chung';
import type { BoiCanhAnSao, Sao } from './types';

export function anTheoCanNam(sao: Sao, bc: BoiCanhAnSao): string[] {
  return tachChi(sao.ma?.[bc.canNam], sao);
}
