import MENH_CUNG from '../../data/rules/menh-cung.json';
import { CHI } from './rules';
import { chiIndex, canThang } from './can-chi';
import type { MenhCungInfo } from './types';

const mod12 = (n: number): number => ((n % 12) + 12) % 12;

/**
 * An MỆNH CUNG (命宫) theo 《三命通會》卷二 論坐命宮 — tự triển khai từ口诀 (không dùng thư viện):
 *  1. "将所生之月从子上起正月…逆行十二位": 正月 (tháng Dần) đặt ở cung Tý, đếm nghịch tới tháng sinh.
 *  2. "将所生之时加于所生之月，顺行十二位，逢卯即安命宫": đặt giờ sinh lên cung tháng, đếm thuận,
 *     cung ứng với giờ Mão chính là Mệnh cung.
 *  3. "仍随甲子年起，亦如起月之法": can của cung theo Ngũ Hổ Độn từ can năm.
 * @param nguyetChi chi trụ tháng (月建 — tháng theo tiết khí, Dần = tháng 1)
 */
export function anMenhCung(nguyetChi: string, gioChi: string, namCan: string): MenhCungInfo {
  const thang = mod12(chiIndex(nguyetChi) - 2) + 1; // Dần = 1 … Sửu = 12
  const cungThang = mod12(1 - thang); // Tý = 0
  const buocThuan = mod12(3 - chiIndex(gioChi)); // đếm tới Mão (Tý = 0 → Mão = 3)
  const chi = CHI[mod12(cungThang + buocThuan)];
  return {
    chi,
    can: canThang(namCan, chi),
    mucKiemChung: 'KIỂM-CHÉO-ĐỘC-LẬP (cổ thư + lunar-typescript)',
    ghiChu: MENH_CUNG.congThuc,
  };
}
