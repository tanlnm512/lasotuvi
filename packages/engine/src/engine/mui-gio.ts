import type { ChartInput } from './types';

export const TZ_CO_SO = 7; // lunar-typescript & lá số Việt Nam làm việc trên khung giờ +7

/** Chuyển giờ địa phương bất kỳ về khung +7 trước khi tính toán (mọi loại lá số đều qua đây) */
export function chuanHoaMuiGio(input: ChartInput): { y: number; m: number; d: number; h: number; min: number } {
  const { y, m, d, h, min } = {
    y: input.date.year,
    m: input.date.month,
    d: input.date.day,
    h: input.hour,
    min: input.minute,
  };
  const shift = TZ_CO_SO - input.tz;
  if (shift === 0) return { y, m, d, h, min };
  const ms = Date.UTC(y, m - 1, d, h, min) + shift * 3600_000;
  const t = new Date(ms);
  return {
    y: t.getUTCFullYear(),
    m: t.getUTCMonth() + 1,
    d: t.getUTCDate(),
    h: t.getUTCHours(),
    min: t.getUTCMinutes(),
  };
}
