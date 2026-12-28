/**
 * KIỂM CHỨNG ĐỘC LẬP — chạy: npm run verify
 *
 * Suy diễn Tứ Trụ KHÔNG dùng logic pillars của lunar-typescript:
 *  - Trụ ngày: công thức JDN lịch Gregorian + mốc công bố 1949-10-01 = Giáp Tý
 *    (tự kiểm chéo bằng mốc thứ hai 2000-01-01 = Mậu Ngọ).
 *  - Trụ năm: số học (year-4) mod 10/12; ranh giới là mốc Lập Xuân (so sánh thời điểm tuyệt đối).
 *  - Trụ tháng: chi từ bảng tiết (tiết khai tháng), can từ Ngu Hổ Độn.
 *  - Trụ giờ: chi từ giờ lẻ GIỜ ĐỊA PHƯƠNG NƠI SINH, can từ Ngu Thử Độn; Tý muộn (≥23:00) đổi trụ ngày.
 *  - Thái Nguyên: can tháng +1, chi tháng +3 (《渊海子平》: 月干进一位，月支进三位).
 *
 * Mốc tiết khí (mốc thời gian thiên văn) lấy từ bảng jieqi của lunar-typescript
 * (khung +8) — phần duy nhất mượn thư viện, được ghi rõ trong SOURCES.md.
 * So sánh kết quả với tests/vectors.json và với engine buildChart.
 */
import { readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { Solar } from 'lunar-typescript';
import { buildChart } from '../src/engine';
import { tietKhiToViet, CAN, CHI, TIET_KHI_RULES } from '../src/engine/rules';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const vectors = JSON.parse(readFileSync(join(ROOT, 'tests/vectors.json'), 'utf-8'));

// ---------- Công thức lịch độc lập ----------
function jdn(y: number, m: number, d: number): number {
  const a = Math.floor((14 - m) / 12);
  const y2 = y + 4800 - a;
  const m2 = m + 12 * a - 3;
  return (
    d + Math.floor((153 * m2 + 2) / 5) + 365 * y2 + Math.floor(y2 / 4) - Math.floor(y2 / 100) + Math.floor(y2 / 400) - 32045
  );
}

const ANCHOR = { y: 1949, m: 10, d: 1 }; // Giáp Tý
const ANCHOR_2 = { y: 2000, m: 1, d: 1 }; // Mậu Ngọ

function truNgayTheoJdn(soNgayTuyetDoi: number): { can: string; chi: string } {
  const diff = soNgayTuyetDoi - jdn(ANCHOR.y, ANCHOR.m, ANCHOR.d);
  return { can: CAN[((diff % 10) + 10) % 10], chi: CHI[((diff % 12) + 12) % 12] };
}

// Tự kiểm chéo mốc: hai mốc công bố phải nhất quán với nhau
(function kiemChuaMocAnchors() {
  const t2 = truNgayTheoJdn(jdn(ANCHOR_2.y, ANCHOR_2.m, ANCHOR_2.d));
  if (t2.can !== 'Mậu' || t2.chi !== 'Ngọ') {
    throw new Error(
      `Mốc kiểm chéo 2000-01-01 suy ra ${t2.can} ${t2.chi} nhưng nguồn công bố là Mậu Ngọ — mốc neo sai, DỪNG lại.`
    );
  }
})();

const NGU_HO: Record<string, string> = {
  Giáp: 'Bính', Kỷ: 'Bính', Ất: 'Mậu', Canh: 'Mậu', Bính: 'Canh',
  Tân: 'Canh', Đinh: 'Nhâm', Nhâm: 'Nhâm', Mậu: 'Giáp', Quý: 'Giáp',
};
const NGU_THU: Record<string, string> = {
  Giáp: 'Giáp', Kỷ: 'Giáp', Ất: 'Bính', Canh: 'Bính', Bính: 'Mậu',
  Tân: 'Mậu', Đinh: 'Canh', Nhâm: 'Canh', Mậu: 'Nhâm', Quý: 'Nhâm',
};

/** Tự suy diễn Tứ Trụ. Input là giờ địa phương nơi sinh (múi giờ tz) */
function suyDienDocLap(solarStr: string, tz: number) {
  const [datePart, timePart] = solarStr.split(' ');
  const [y, m, d] = datePart.split('-').map(Number);
  const [h, min] = timePart.split(':').map(Number);

  // Thời điểm tuyệt đối (ms UTC) của lúc sinh và của từng mốc tiết khí
  const absSinh = Date.UTC(y, m - 1, d, h, min) - tz * 3600_000;
  const absOf = (s: ReturnType<typeof Solar.fromYmdHms>) =>
    Date.UTC(s.getYear(), s.getMonth() - 1, s.getDay(), s.getHour(), s.getMinute()) - 8 * 3600_000;

  // Bảng tiết khí quanh thời điểm (khung +8 của thư viện → quy đổi tuyệt đối)
  const bangTiet = Solar.fromYmdHms(y, m, d, 12, 0, 0).getLunar().getJieQiTable();
  const tietThang: Array<[string, string]> = [
    ['立春', 'Dần'], ['惊蛰', 'Mão'], ['清明', 'Thìn'], ['立夏', 'Tỵ'], ['芒种', 'Ngọ'], ['小暑', 'Mùi'],
    ['立秋', 'Thân'], ['白露', 'Dậu'], ['寒露', 'Tuất'], ['立冬', 'Hợi'], ['大雪', 'Tý'], ['小寒', 'Sửu'],
  ];
  const lapXuanMs = Math.min(
    ...Object.entries(bangTiet)
      .filter(([k]) => tietKhiToViet(k) === 'Lập Xuân')
      .map(([, s]) => absOf(s))
      .filter((ms) => ms <= absSinh + 370 * 86400_000)
      // chọn Lập Xuân gần nhất trước (hoặc sau nếu bảng chỉ có năm sau)
  );

  // Năm: ranh giới Lập Xuân theo thời điểm tuyệt đối
  const truocLapXuan = absSinh < lapXuanMs;
  const namLich = y - (truocLapXuan ? 1 : 0);
  const iCanNam = ((namLich - 4) % 10 + 10) % 10;
  const iChiNam = ((namLich - 4) % 12 + 12) % 12;
  const nien = `${CAN[iCanNam]} ${CHI[iChiNam]}`;

  // Chi tháng: tiết mở tháng có mốc lớn nhất ≤ thời điểm sinh
  let chiThang = 'Sửu';
  let bestMs = -Infinity;
  for (const [han, chi] of tietThang) {
    for (const [k, s] of Object.entries(bangTiet)) {
      if (tietKhiToViet(k) === tietKhiToViet(han)) {
        const ms = absOf(s);
        if (ms <= absSinh && ms > bestMs) {
          bestMs = ms;
          chiThang = chi;
        }
      }
    }
  }

  // Can tháng: Ngu Hổ Độn từ can năm
  const iCanThang =
    (CAN.indexOf(NGU_HO[CAN[iCanNam]]) + (CHI.indexOf(chiThang) - CHI.indexOf('Dần') + 12) % 12) % 10;
  const nguyet = `${CAN[iCanThang]} ${chiThang}`;

  // Ngày: giờ địa phương; Tý muộn (≥23:00) → trụ ngày theo ngày kế tiếp
  const jdnHieuLuc = jdn(y, m, d) + (h >= 23 ? 1 : 0);
  const { can: canNgay, chi: chiNgay } = truNgayTheoJdn(jdnHieuLuc);
  const iCanNgay = CAN.indexOf(canNgay);
  const nhat = `${canNgay} ${chiNgay}`;

  // Giờ: chi từ giờ địa phương, can từ Ngu Thử Độn theo can ngày hiệu lực
  const iChiGio = Math.floor((h + 1) / 2) % 12;
  const iCanGio = (CAN.indexOf(NGU_THU[canNgay]) + iChiGio) % 10;
  const thoi = `${CAN[iCanGio]} ${CHI[iChiGio]}`;

  // Thái Nguyên: can nguyệt trụ +1, chi nguyệt trụ +3
  const thaiNguyen = `${CAN[(iCanThang + 1) % 10]} ${CHI[(CHI.indexOf(chiThang) + 3) % 12]}`;

  return { nien, nguyet, nhat, thoi, thaiNguyen };
}

function parseSolar(s: string): { y: number; m: number; d: number; h: number; min: number } {
  const [datePart, timePart] = s.split(' ');
  const [y, m, d] = datePart.split('-').map(Number);
  const [h, min] = timePart.split(':').map(Number);
  return { y, m, d, h, min };
}

interface Fixture {
  id: string;
  solar?: string;
  lunar?: string;
  leap?: boolean;
  gender: 'nam' | 'nu';
  tz: number;
  expected: { nien: string; nguyet: string; nhat: string; thoi: string };
  published?: string;
}

let pass = 0;
const fails: string[] = [];

for (const fx of vectors.fixtures as Fixture[]) {
  const t = parseSolar(fx.solar ?? fx.lunar!);
  const engineChart = buildChart({
    calendar: fx.solar ? 'duong' : 'am',
    date: { year: t.y, month: t.m, day: t.d, leap: fx.leap },
    hour: t.h,
    minute: t.min,
    gender: fx.gender,
    tz: fx.tz,
  });

  // Suy diễn độc lập luôn trên NGÀY DƯƠNG/GIỜ ĐỊA PHƯƠNG (engine đã chuẩn hóa về khung +7)
  const solarVN = engineChart.input.ngayDuong.slice(0, 16); // "1990-05-15 14:30"
  const indep = suyDienDocLap(solarVN, fx.tz);

  const got = {
    nien: `${engineChart.tuTru.nien.can} ${engineChart.tuTru.nien.chi}`,
    nguyet: `${engineChart.tuTru.nguyet.can} ${engineChart.tuTru.nguyet.chi}`,
    nhat: `${engineChart.tuTru.nhat.can} ${engineChart.tuTru.nhat.chi}`,
    thoi: `${engineChart.tuTru.thoi.can} ${engineChart.tuTru.thoi.chi}`,
  };

  const checks: Array<[string, string, string]> = [
    ['nien  vectors', fx.expected.nien, got.nien],
    ['nguyet vectors', fx.expected.nguyet, got.nguyet],
    ['nhat  vectors', fx.expected.nhat, got.nhat],
    ['thoi  vectors', fx.expected.thoi, got.thoi],
    ['nien  docLap', indep.nien, got.nien],
    ['nguyet docLap', indep.nguyet, got.nguyet],
    ['nhat  docLap', indep.nhat, got.nhat],
    ['thoi  docLap', indep.thoi, got.thoi],
    ['thai  docLap', indep.thaiNguyen, engineChart.thaiNguyen],
  ];
  const loi = checks.filter(([, a, b]) => a !== b);
  if (loi.length === 0) {
    pass++;
    console.log(`✓ ${fx.id}: ${got.nien} / ${got.nguyet} / ${got.nhat} / ${got.thoi}`);
  } else {
    for (const [k, expected, actual] of loi) {
      fails.push(`✗ ${fx.id} [${k}]: kỳ vọng=${expected} ≠ thực tế=${actual}`);
    }
  }
}

console.log(`\nKết quả: ${pass}/${vectors.fixtures.length} fixtures pass, ${fails.length} lỗi.`);
if (fails.length > 0) {
  console.error(fails.join('\n'));
  process.exit(1);
}
