import type { DungThan } from './types';
import { CAN_CHI } from './rules';
import { canNguHanh, hanhSinhRa, hanhKhac, tangCanCuaChi } from './can-chi';

/**
 * Mật độ ngũ hành trong lá số: 4 thiên can tính đầy, tàng can: chính khí 1, phụ khí 0.5.
 * Tham số heuristic nằm trong data/rules/dung-than.json (METHOD-HEURISTIC).
 */
export function matDoNguHanh(can4: string[], chi4: string[]): Record<string, number> {
  const matDo: Record<string, number> = { Kim: 0, Mộc: 0, Thủy: 0, Hỏa: 0, Thổ: 0 };
  for (const c of can4) matDo[canNguHanh(c)] += 1;
  for (const z of chi4) {
    tangCanCuaChi(z).forEach((tc, i) => {
      matDo[canNguHanh(tc)] += i === 0 ? 1 : 0.5;
    });
  }
  return matDo;
}

/** Hành khắc h — suy ra ngược chiều từ bảng tương khắc data/rules/can-chi.json */
function hanhNaoKhac(h: string): string {
  for (const [nguon, dich] of Object.entries(CAN_CHI.nguHanhTuongKhac)) {
    if (dich === h) return nguon;
  }
  throw new Error(`Không tìm thấy hành khắc ${h}`);
}

/** Hành SINH ra h (ấn của h) — suy ra ngược chiều từ bảng tương sinh data/rules/can-chi.json.
 *  Đợt 13: nhánh 'nhuoc' từng nhầm dùng hanhSinhRa(hanhCan) (hành nhật can sinh ra — TIẾT TẢ)
 *  thay vì hành sinh ra nhật can (ẤN) — ngược khungQuyTac.nhuoc của dung-than.json. */
function hanhSinhChoCan(h: string): string {
  for (const [nguon, dich] of Object.entries(CAN_CHI.nguHanhTuongSinh)) {
    if (dich === h) return nguon;
  }
  throw new Error(`Không tìm thấy hành sinh ${h}`);
}

/**
 * Chọn Dụng Thần theo trường phái Phù Dực (data/rules/dung-than.json):
 * - Thân cường: hành khắc nhật can (quan sát) hoặc hành nhật can sinh ra (tiết tả),
 *   ưu tiên hành có mật độ cao trong lá số.
 * - Thân nhược: hành sinh nhật can (ấn tinh) hoặc hành cùng nhật can (tỷ kiếp),
 *   ưu tiên hành có mật độ cao.
 * - Cân bằng: hành mật độ thấp nhất (bổ khiếm).
 */
export function chonDungThan(
  nhatCan: string,
  verdict: DungThan['verdict'],
  can4: string[],
  chi4: string[]
): DungThan {
  const matDo = matDoNguHanh(can4, chi4);
  const hanhCan = canNguHanh(nhatCan);
  const hanhSinhCan = hanhSinhRa(hanhCan);
  const hanhQuanSat = hanhNaoKhac(hanhCan);

  let ungVien: string[];
  let moTa: string;
  if (verdict === 'cuong') {
    ungVien = [hanhQuanSat, hanhSinhCan];
    moTa = 'Thân cường — dụng thần tiết tả hoặc khắc chế (phù dực)';
  } else if (verdict === 'nhuoc') {
    ungVien = [hanhSinhChoCan(hanhCan), hanhCan]; // đợt 13 — Ấn (hành sinh ra nhật can), trước đây nhầm tiết tả
    moTa = 'Thân nhược — dụng thần sinh phù hoặc trợ lực (phù dực)';
  } else {
    ungVien = Object.keys(matDo);
    moTa = 'Thân cân bằng — dụng thần bổ hành khiếm (mật độ thấp nhất)';
  }

  const dungThan =
    verdict === 'can_bang'
      ? ungVien.reduce((a, b) => (matDo[b] < matDo[a] ? b : a))
      : ungVien.reduce((a, b) => (matDo[b] > matDo[a] ? b : a));

  // Nhiều hành hoà đúng ở mức được chọn: engine lấy hành đứng trước trong danh sách ứng viên (thứ tự bảng ngũ hành) — nói rõ ra
  const mucChon = matDo[dungThan];
  const hoa = ungVien.filter((h) => matDo[h] === mucChon);
  if (hoa.length > 1) {
    moTa += ` — ${hoa.length} hành hoà ở mức ${mucChon} (${hoa.join(', ')}): engine lấy hành đứng trước, không phải quy tắc kinh điển`;
  }

  return {
    verdict,
    dungThan,
    doCao: matDo[dungThan].toFixed(1),
    moTa,
  };
}
