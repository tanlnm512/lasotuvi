// Hàm chung cho các module an sao Tử Vi (đềm địa chi trên vòng 12 cung, Tý = 0)
import { CHI } from '../engine/rules';
import { chiIndex } from '../engine/can-chi';
import type { BoiCanhAnSao, Chieu, Sao } from './types';

/** Chi tại chỉ số vòng 0..11, nhận cả số âm */
export const chiTai = (i: number): string => CHI[((i % 12) + 12) % 12];

/** Chiều thành bước: thuận +1, nghịch −1 */
export const buoc = (chieu: Chieu): number => (chieu === 'thuận' ? 1 : -1);

/** Chỉ số chi năm sinh tính từ Tý = 0 */
export const chiNamSo = (bc: BoiCanhAnSao): number => chiIndex(bc.chiNam);

/** Giá trị bảng ghi một hoặc nhiều chi ("Tuất Hợi") */
export function tachChi(giaTri: string | undefined, sao: Sao): string[] {
  if (giaTri === undefined) throw new Error(`An sao ${sao.ten}: bảng tra không có khóa cần thiết`);
  const cacChi = giaTri.split(' ');
  if (cacChi.some((c) => !CHI.includes(c))) throw new Error(`An sao ${sao.ten}: giá trị "${giaTri}" không phải địa chi`);
  return cacChi;
}

/** Tìm trong bảng nhóm chi (khóa "Dần Ngọ Tuất") nhóm chứa chi cần tra */
export function nhomChiChua(bang: Record<string, string>, chi: string, ten: string): string {
  for (const [khoa, gt] of Object.entries(bang)) {
    if (khoa.split(' ').includes(chi)) return gt;
  }
  throw new Error(`An sao ${ten}: không có nhóm chi nào chứa ${chi}`);
}

/** Chỉ số chi của một sao đứng đúng một cung (sao gốc) */
export function chiCuaSao(ten: string, viTri: Map<string, string[]>): number {
  const v = viTri.get(ten);
  if (!v) throw new Error(`Chưa có vị trí của sao ${ten}`);
  if (v.length !== 1) throw new Error(`Sao ${ten} phải đứng đúng một cung`);
  return chiIndex(v[0]!);
}

/** Chỉ số chi của sao gốc (sao an theo sao khác, theo ngày) */
export function chiGoc(sao: Sao, viTri: Map<string, string[]>): number {
  if (!sao.khoiTu) throw new Error(`An sao ${sao.ten}: thiếu khoiTu`);
  return chiCuaSao(sao.khoiTu, viTri);
}

/** Chiều an sao khi phụ thuộc dương nam–âm nữ / âm nam–dương nữ, hoặc chiều cố định */
export function huongAnSao(sao: Sao, bc: BoiCanhAnSao): number {
  if (sao.chieuAmDuong) {
    return buoc(bc.duongNamAmNu ? sao.chieuAmDuong.duongNamAmNu : sao.chieuAmDuong.amNamDuongNu);
  }
  if (sao.chieu) return buoc(sao.chieu);
  throw new Error(`An sao ${sao.ten}: phải có chieu hoặc chieuAmDuong`);
}
