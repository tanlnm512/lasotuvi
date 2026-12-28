import THAI_TUC from '../../data/rules/thai-tuc.json';
import { CAN, CHI } from './rules';
import { canIndex, chiIndex, naAm } from './can-chi';
import type { Pillar, ThaiHopInfo, ThanCungInfo } from './types';

const mod = (n: number, m: number): number => ((n % m) + m) % m;
const HOP_CAN = THAI_TUC.hop.can as Record<string, string>;
const HOP_CHI = THAI_TUC.hop.chi as Record<string, string>;

/** Một phép "hợp của trụ": can ngũ hợp + chi lục hợp của trụ đó, kèm nạp âm của cặp hợp */
function hopCuaTru(can: string, chi: string, cacTru: Pillar[], muc: ThaiHopInfo['muc']): ThaiHopInfo {
  const canHop = HOP_CAN[can];
  const chiHop = HOP_CHI[chi];
  const na = naAm(canHop, chiHop);
  return {
    muc,
    ten: muc === 'thaiTuc' ? THAI_TUC.thaiTuc.ten : THAI_TUC.thaiKhi.ten,
    tenHan: muc === 'thaiTuc' ? THAI_TUC.thaiTuc.tenHan : THAI_TUC.thaiKhi.tenHan,
    can: canHop,
    chi: chiHop,
    naAm: na.ten,
    nguHanh: na.nguHanh,
    // cặp hợp có THẬT trong tứ trụ hay chỉ "hư" («天干年月时有己字…地支年月时有丑字，即己丑也»; «乃只虚邀为是，不可拘泥»)
    coTrongTuTru: {
      can: cacTru.some((p) => p.can === canHop),
      chi: cacTru.some((p) => p.chi === chiHop),
    },
    mucKiemChung: muc === 'thaiTuc' ? THAI_TUC.thaiTuc.mucKiemChung : THAI_TUC.thaiKhi.mucKiemChung,
    congThuc: muc === 'thaiTuc' ? THAI_TUC.thaiTuc.congThuc : THAI_TUC.thaiKhi.congThuc,
  };
}

/**
 * THAI TỨC (胎息 / 受胎日) = hợp của TRỤ NGÀY; THAI KHÍ (受氣 / 胎气) = hợp của TRỤ GIỜ — 《五行精紀》卷11【五行胎息气象】
 * («受胎之日，与所生日为天地合»; «且先定其生时，遁取时之支合干»), xem data/rules/thai-tuc.json (ví dụ trong nguồn đã kiểm).
 */
export function anThaiTuc(tuTru: Record<'nien' | 'nguyet' | 'nhat' | 'thoi', Pillar>): { thaiTuc: ThaiHopInfo; thaiKhi: ThaiHopInfo } {
  const cacTru = [tuTru.nien, tuTru.nguyet, tuTru.nhat, tuTru.thoi];
  return {
    thaiTuc: hopCuaTru(tuTru.nhat.can, tuTru.nhat.chi, cacTru, 'thaiTuc'),
    thaiKhi: hopCuaTru(tuTru.thoi.can, tuTru.thoi.chi, cacTru, 'thaiKhi'),
  };
}

/**
 * THÂN CUNG (身宫) tứ trụ — phép "tháng thuận, giờ nghịch tới Dậu" của các bài web (sohu.com, 163.com, 新浪 朴易天下; cổ thư tứ trụ
 * không có — xem mucKiemChung):  (1) tháng 1 đặt ở Tý, đi THUẬN tới tháng sinh;  (2) đặt giờ sinh lên cung tháng, đếm NGHỊCH
 * (theo thứ tự giờ) tới giờ Dậu;  (3) can: từ CAN THÁNG cộng/trừ ĐÚNG khoảng cách tháng (Dần = 1 … Sửu = 12) tới cung Thân cung —
 * cung đứng SAU tháng sinh thì cộng, TRƯỚC thì trừ (「生月天干两头查，顺推逆推天干停」; 163.com lấy cùng kết quả bằng 五子遁 từ can năm)
 * = can tháng Ngũ Hổ Độn của cung đó, tương tự cách lấy can Mệnh cung. Sửa 27/12/2026: trước đây gập về bên ngắn (≤ 6 cung) —
 * lệch ví dụ 新浪 壬子 癸卯 壬寅 丙午 → 身宫 庚戌 (tháng 2 → cung 9: phải +7).
 */
export function anThanCung(nguyetCan: string, nguyetChi: string, gioChi: string): ThanCungInfo {
  const thang = mod(chiIndex(nguyetChi) - 2, 12) + 1; // Dần = 1 … Sửu = 12
  const chi = CHI[mod(thang - 1 + chiIndex(gioChi) - chiIndex('Dậu'), 12)];
  const thangCung = mod(chiIndex(chi) - 2, 12) + 1; // số tháng của cung Thân cung
  const can = CAN[mod(canIndex(nguyetCan) + (thangCung - thang), 10)];
  return { chi, can, mucKiemChung: THAI_TUC.thanCung.mucKiemChung, congThuc: THAI_TUC.thanCung.congThuc, ghiChu: THAI_TUC.thanCung.ghiChu };
}
