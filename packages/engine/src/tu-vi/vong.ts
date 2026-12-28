// Bốn vòng 12 cung: Trường Sinh (khởi theo cục), Bác Sĩ (khởi tại Lộc Tồn), Thái Tuế và Tướng Tinh (khởi theo chi năm)
import { chiIndex } from '../engine/can-chi';
import { buoc, chiCuaSao, chiTai, nhomChiChua } from './dung-chung';
import { CHI_NAM } from './data';
import type { BoiCanhAnSao, Chieu, SaoCuaVong, SaoVongLuuNien, Vong } from './types';

export function anVong(vong: Vong, bc: BoiCanhAnSao, viTri: Map<string, string[]>): Map<string, string> {
  let goc: number;
  switch (vong.anTheo) {
    case 'theo cục': {
      // Trường Sinh: Kim Tứ cục khởi Tỵ, Mộc Tam khởi Hợi, Hỏa Lục khởi Dần, Thủy Nhị/Thổ Ngũ khởi Thân
      const khoi = vong.maCuc?.[String(bc.cuc)];
      if (!khoi) throw new Error(`An vòng ${vong.ten}: không có chi khởi cho cục ${bc.cuc}`);
      goc = chiIndex(khoi);
      break;
    }
    case 'theo sao khác': {
      if (!vong.khoiTu) throw new Error(`An vòng ${vong.ten}: thiếu khoiTu`);
      goc = chiCuaSao(vong.khoiTu, viTri);
      break;
    }
    case 'chi năm':
      goc = chiKhoiVongTheoChiNam(vong, bc.chiNam);
      break;
  }
  let chieu: Chieu | undefined = vong.chieu;
  if (vong.chieuAmDuong) chieu = bc.duongNamAmNu ? vong.chieuAmDuong.duongNamAmNu : vong.chieuAmDuong.amNamDuongNu;
  if (!chieu) throw new Error(`An vòng ${vong.ten}: thiếu chiều`);
  return datVong(vong, goc, buoc(chieu));
}

/** Vòng của một năm lưu niên: Thái Tuế ở cung chi năm, Tướng Tinh khởi theo tam hợp của chi năm (luôn thuận) */
export function luuVongTheoNam(vong: Vong, chiNam: string): SaoVongLuuNien[] {
  if (vong.anTheo !== 'chi năm' || !vong.chieu) throw new Error(`Vòng ${vong.ten} không an theo chi năm`);
  const goc = chiKhoiVongTheoChiNam(vong, chiNam);
  const huong = buoc(vong.chieu);
  return vong.sao.map((s) => ({ ten: s.ten, tenKhac: s.tenKhac ?? [], chi: chiTai(goc + huong * s.thuTu) }));
}

/** Tên sao của vòng đứng tại một chi (mỗi vòng mỗi chi đúng một sao) */
export function saoVongTai(banDo: Map<string, string>, chi: string, ds: SaoCuaVong[]): string {
  const tim = ds.find((s) => banDo.get(s.ten) === chi);
  if (!tim) throw new Error(`Vòng "${ds[0]?.vong ?? '?'}" không có sao nào ở ${chi}`);
  return tim.ten;
}

function chiKhoiVongTheoChiNam(vong: Vong, chiNam: string): number {
  if (vong.khoiTu === CHI_NAM) return chiIndex(chiNam);
  if (vong.maNhomChi) return chiIndex(nhomChiChua(vong.maNhomChi, chiNam, vong.ten));
  throw new Error(`An vòng ${vong.ten}: phải có khoiTu hoặc maNhomChi`);
}

function datVong(vong: Vong, goc: number, huong: number): Map<string, string> {
  const kq = new Map<string, string>();
  for (const s of vong.sao) kq.set(s.ten, chiTai(goc + huong * s.thuTu));
  return kq;
}
