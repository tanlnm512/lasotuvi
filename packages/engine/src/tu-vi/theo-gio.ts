// Sao an theo GIỜ sinh: kể chi khởi là giờ Tý, đếm tới giờ sinh
import { chiIndex } from '../engine/can-chi';
import { chiTai, huongAnSao } from './dung-chung';
import type { BoiCanhAnSao, Sao } from './types';

export function anTheoGio(sao: Sao, bc: BoiCanhAnSao): string[] {
  if (!sao.khoi) throw new Error(`An sao ${sao.ten}: sao an theo giờ phải có khoi`);
  return [chiTai(chiIndex(sao.khoi) + huongAnSao(sao, bc) * bc.iGio)];
}
