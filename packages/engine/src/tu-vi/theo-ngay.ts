// Sao an theo NGÀY sinh: kể cung của sao gốc là mồng 1, đếm tới ngày sinh
import { buoc, chiGoc, chiTai } from './dung-chung';
import type { BoiCanhAnSao, Sao } from './types';

export function anTheoNgay(sao: Sao, bc: BoiCanhAnSao, viTri: Map<string, string[]>): string[] {
  if (!sao.chieu) throw new Error(`An sao ${sao.ten}: sao an theo ngày phải có chieu`);
  // Tam Thai (Tả Phụ thuận), Bát Tọa (Hữu Bật nghịch); Ân Quang/Thiên Quý đếm tới ngày rồi lùi 1 (lech = -1)
  return [chiTai(chiGoc(sao, viTri) + buoc(sao.chieu) * (bc.ngay - 1) + (sao.lech ?? 0))];
}
