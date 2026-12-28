// Sao an theo SAO KHÁC (Kình/Đà tính từ Lộc Tồn, Thiên Hỷ từ Hồng Loan...) và theo CUNG (cố định hoặc Mệnh/Thân)
import { CHI } from '../engine/rules';
import { chiIndex } from '../engine/can-chi';
import { chiGoc, chiNamSo, chiTai } from './dung-chung';
import { THU_TU_12_CUNG } from './data';
import type { BoiCanhAnSao, Sao } from './types';

export function anTheoSaoKhac(sao: Sao, viTri: Map<string, string[]>): string[] {
  if (sao.cach === undefined) throw new Error(`An sao ${sao.ten}: sao an theo sao khác phải có cach`);
  return [chiTai(chiGoc(sao, viTri) + sao.cach)];
}

/** Cung cố định: một chi (Thiên La ở Thìn) hoặc một cung trong 12 cung (Thiên Thương ở Nô Bộc) */
export function anCungCoDinh(sao: Sao, bc: BoiCanhAnSao): string[] {
  if (!sao.khoiTu) throw new Error(`An sao ${sao.ten}: sao an cố định phải có khoiTu`);
  if (CHI.includes(sao.khoiTu)) return [sao.khoiTu];
  const thuTu = THU_TU_12_CUNG.indexOf(sao.khoiTu);
  if (thuTu < 0) throw new Error(`An sao ${sao.ten}: "${sao.khoiTu}" không phải chi cũng không phải tên cung`);
  return [chiTai(chiIndex(bc.menhChi) + thuTu)];
}

/** Từ cung Mệnh (hoặc Thân) khởi Tý, đếm thuận tới chi năm sinh: Thiên Tài, Thiên Thọ */
export function anCungMenhThan(sao: Sao, bc: BoiCanhAnSao): string[] {
  if (sao.khoiTu !== 'Mệnh' && sao.khoiTu !== 'Thân') throw new Error(`An sao ${sao.ten}: khoiTu phải là Mệnh hoặc Thân`);
  return [chiTai(chiIndex(sao.khoiTu === 'Mệnh' ? bc.menhChi : bc.thanChi) + chiNamSo(bc))];
}
