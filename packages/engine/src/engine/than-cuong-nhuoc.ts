import type { ThanCuongNhuoc } from './types';
import { CAN_CHI, CUONG_NHUOC_RULES } from './rules';
import { canNguHanh, hanhSinhRa } from './can-chi';
import { trangThaiVuongTuong } from './vuong-tuong';
import { tangCanCuaChi } from './can-chi';
import { thapThanCuaCan } from './thap-than';

const THAP_THAN_TRO = ['Tỷ Kiên', 'Kiếp Tài', 'Chính Ấn', 'Thiên Ấn'];

/**
 * Đánh giá Thân Cường/Nhược theo ba tiêu chuẩn cổ (Đắc Lệnh / Đắc Địa / Đắc Thế)
 * với tham số trong data/rules/than-cuong-nhuoc.json — METHOD-HEURISTIC, cấu hình được.
 */
export function danhGiaThanCuongNhuoc(
  nhatCan: string,
  chiThang: string,
  chi4: string[],
  can3: string[]
): ThanCuongNhuoc {
  const p = CUONG_NHUOC_RULES;

  // 1) Đắc lệnh: trạng thái ngũ hành nhật can theo nguyệt lệnh
  const vt = trangThaiVuongTuong(chiThang, canNguHanh(nhatCan));
  const diemLenh = (p.diemTrangThaiLenh as Record<string, number>)[vt.trangThai] ?? 0;

  // 2) Đắc địa: tàng can trợ (cùng hành nhật can, hoặc hành SINH RA nhật can — ấn).
  //    Đợt 13: trước đây dùng hanhSinhRa(hanhCan) (hành nhật can sinh ra — tiết tả) — ngược spec khungQuyTac.dacDia.
  const hanhCan = canNguHanh(nhatCan);
  const hanhSinhChoCan = (() => {
    for (const [nguon, dich] of Object.entries(CAN_CHI.nguHanhTuongSinh)) {
      if (dich === hanhCan) return nguon;
    }
    throw new Error(`Không tìm thấy hành sinh ${hanhCan}`);
  })();
  const chiTro: string[] = [];
  let diemDia = 0;
  const diemHoTro = p.diemHoTro as Record<string, number>;
  for (const chi of chi4) {
    let diemChi = 0;
    tangCanCuaChi(chi).forEach((tc, i) => {
      const h = canNguHanh(tc);
      const trongSo = i === 0 ? diemHoTro.chinhKhi : diemHoTro.phuKhi;
      if (h === hanhCan || h === hanhSinhChoCan) diemChi += trongSo;
    });
    diemChi = Math.min(1, diemChi);
    if (diemChi > 0) chiTro.push(chi);
    diemDia += diemChi;
  }
  diemDia = diemDia / chi4.length;

  // 3) Đắc thế: thiên can khác trợ (tỷ kiếp / ấn)
  const canTro: string[] = [];
  let diemThe = 0;
  for (const c of can3) {
    const tt = thapThanCuaCan(nhatCan, c);
    if (THAP_THAN_TRO.includes(tt)) {
      canTro.push(c);
      diemThe += 1;
    }
  }
  diemThe = diemThe / can3.length;

  const trongSo = p.trongSo as Record<string, number>;
  const tongTrongSo = trongSo.dacLenh + trongSo.dacDia + trongSo.dacThe;
  const diem =
    (diemLenh * trongSo.dacLenh + diemDia * trongSo.dacDia + diemThe * trongSo.dacThe) / tongTrongSo;

  const nguong = p.cacNguong as Record<string, number>;
  const verdict: ThanCuongNhuoc['verdict'] =
    diem >= nguong.cuong ? 'cuong' : diem <= nguong.nhuoc ? 'nhuoc' : 'can_bang';

  return {
    verdict,
    diem: Math.round(diem * 100) / 100,
    chiTiet: {
      dacLenh: { trangThai: vt.trangThai, diem: diemLenh, trongSo: trongSo.dacLenh },
      dacDia: { diem: Math.round(diemDia * 100) / 100, trongSo: trongSo.dacDia, chiTro },
      dacThe: { diem: Math.round(diemThe * 100) / 100, trongSo: trongSo.dacThe, canTro },
    },
  };
}
