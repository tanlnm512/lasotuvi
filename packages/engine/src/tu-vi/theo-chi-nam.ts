// Sao an theo CHI năm sinh (thuần túy hoặc kết hợp giờ): Hồng Loan, Thiên Mã, Hàm Trì, Phi Liêm, Hỏa–Linh...
import { chiIndex } from '../engine/can-chi';
import { buoc, chiNamSo, chiTai, huongAnSao, nhomChiChua, tachChi } from './dung-chung';
import { CHI_NAM } from './data';
import type { BoiCanhAnSao, Sao } from './types';

export function anTheoChiNam(sao: Sao, bc: BoiCanhAnSao): string[] {
  const nam = chiNamSo(bc);
  if (sao.anTheo === 'chi năm + giờ') {
    // vị trí khởi theo nhóm chi năm (bảng ảnh của giáo trình đã mất — lấy bảng iztro), rồi đếm theo giờ
    if (!sao.maNhomChi) throw new Error(`An sao ${sao.ten}: sao an theo chi năm + giờ phải có maNhomChi`);
    const goc = chiIndex(nhomChiChua(sao.maNhomChi, bc.chiNam, sao.ten));
    return [chiTai(goc + huongAnSao(sao, bc) * bc.iGio)];
  }
  if (sao.maNhomChi) return [nhomChiChua(sao.maNhomChi, bc.chiNam, sao.ten)];
  if (sao.ma) return tachChi(sao.ma[bc.chiNam], sao);
  if (!sao.khoi) throw new Error(`An sao ${sao.ten}: sao an theo chi năm phải có khoi, ma hoặc maNhomChi`);
  // đếm chi năm từ Tý = 0 (Long Trì: Thìn thuận; Thiên Khốc: Ngọ nghịch; Thiên Không: chi năm + 1)
  const goc = sao.khoi === CHI_NAM ? nam : chiIndex(sao.khoi);
  return [chiTai(goc + (sao.cach ?? 0) + (sao.chieu ? buoc(sao.chieu) * nam : 0))];
}
