// Sao an theo THÁNG sinh: kể chi khởi là tháng Giêng, đếm tới tháng sinh (tháng đã áp quy ước tháng nhuận)
import { chiIndex } from '../engine/can-chi';
import { buoc, chiTai, tachChi } from './dung-chung';
import type { BoiCanhAnSao, Sao } from './types';

export function anTheoThang(sao: Sao, bc: BoiCanhAnSao): string[] {
  if (sao.ma) return tachChi(sao.ma[String(bc.thang)], sao);
  if (!sao.khoi || !sao.chieu) throw new Error(`An sao ${sao.ten}: sao an theo tháng phải có (khoi, chieu) hoặc ma`);
  return [chiTai(chiIndex(sao.khoi) + buoc(sao.chieu) * (bc.thang - 1))];
}
