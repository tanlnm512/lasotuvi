// Đại hạn: khởi từ cung Mệnh, tuổi khởi = số cục, mỗi cung 10 năm; dương nam–âm nữ thuận, âm nam–dương nữ nghịch
import { canThang, chiIndex } from '../engine/can-chi';
import { DAI_HAN, THU_TU_12_CUNG } from './data';
import { buoc, chiTai } from './dung-chung';
import type { BoiCanhAnSao, DaiHan } from './types';

export function huongDaiHan(bc: BoiCanhAnSao): 'thuận' | 'nghịch' {
  return bc.duongNamAmNu ? DAI_HAN.chieu.duongNamAmNu : DAI_HAN.chieu.amNamDuongNu;
}

/** 12 cung hạn theo thứ tự đi hạn; năm = năm âm lịch sinh + tuổi mụ − 1 */
export function anDaiHan(bc: BoiCanhAnSao, namAmSinh: number): DaiHan[] {
  const huong = buoc(huongDaiHan(bc));
  const goc = chiIndex(bc.menhChi);
  return Array.from({ length: DAI_HAN.soCung }, (_, k) => {
    const chi = chiTai(goc + huong * k);
    const tuoiBatDau = bc.cuc + DAI_HAN.soNamMoiCung * k;
    const tuoiKetThuc = tuoiBatDau + DAI_HAN.soNamMoiCung - 1;
    return {
      chiSo: k + 1,
      chiCung: chi,
      tenCung: THU_TU_12_CUNG[k]!,
      namBatDau: namAmSinh + tuoiBatDau - 1,
      namKetThuc: namAmSinh + tuoiKetThuc - 1,
      tuoiBatDau,
      tuoiKetThuc,
      canChi: `${canThang(bc.canNam, chi)} ${chi}`,
    };
  });
}
