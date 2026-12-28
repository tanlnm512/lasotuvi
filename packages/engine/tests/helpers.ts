import { readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { Solar } from 'lunar-typescript';
import type { Chart, ChartInput } from '../src/engine';
import { buildChart } from '../src/engine';

export const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');

export const vectors = JSON.parse(readFileSync(join(ROOT, 'tests/vectors.json'), 'utf-8'));

export interface Fixture {
  id: string;
  solar?: string;
  lunar?: string;
  leap?: boolean;
  gender: 'nam' | 'nu';
  tz: number;
  expected: { nien: string; nguyet: string; nhat: string; thoi: string };
  published?: string;
}

export function chartOf(fx: Fixture): Chart {
  const [datePart, timePart] = (fx.solar ?? fx.lunar!).split(' ');
  const [y, m, d] = datePart.split('-').map(Number);
  const [h, min] = timePart.split(':').map(Number);
  const input: ChartInput = {
    calendar: fx.solar ? 'duong' : 'am',
    date: { year: y, month: m, day: d, leap: fx.leap },
    hour: h,
    minute: min,
    gender: fx.gender,
    tz: fx.tz,
  };
  return buildChart(input);
}

export function pillarStr(p: Chart['tuTru']['nien']): string {
  return `${p.can} ${p.chi}`;
}

/** Dịch "YYYY-MM-DD HH:MM:SS" (ngayDuong của engine) thành các thành phần số */
export function parseNgayDuong(ngayDuong: string): {
  year: number;
  month: number;
  day: number;
  hour: number;
  minute: number;
} {
  const m = ngayDuong.match(/^(\d{4})-(\d{2})-(\d{2}) (\d{2}):(\d{2}):(\d{2})$/);
  if (!m) throw new Error(`ngayDuong không đúng định dạng: ${ngayDuong}`);
  return { year: +m[1], month: +m[2], day: +m[3], hour: +m[4], minute: +m[5] };
}

/** Dựng lại EightChar sect=1 đúng như engine đã làm, từ lá số đã tính */
export function eightCharOf(c: Chart) {
  const t = parseNgayDuong(c.input.ngayDuong);
  const ec = Solar.fromYmdHms(t.year, t.month, t.day, t.hour, t.minute, 0).getLunar().getEightChar();
  ec.setSect(1);
  return ec;
}
