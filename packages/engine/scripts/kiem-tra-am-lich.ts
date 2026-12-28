/**
 * KIỂM TRA PHÉP ĐỔI DƯƠNG ↔ ÂM LỊCH — chạy: npx tsx packages/engine/scripts/kiem-tra-am-lich.ts [dd/mm/yyyy]
 *
 * Đối chiếu engine (lunar-typescript, âm lịch CN mốc +8) với ÂM LỊCH VIỆT NAM
 * (thuật toán Hồ Ngọc Đức công bố, mốc +7) — xem scripts/am-lich-vn.ts.
 * Không có tham số → kiểm tra ngày mẫu 05/12/1990.
 */
import { Solar, Lunar } from 'lunar-typescript';
import { buildChart } from '../src/engine';
import { duongSangAm, fmtAm, type AmLich } from './am-lich-vn';

function thuVienSangAm(y: number, m: number, d: number): AmLich {
  const lunar = Solar.fromYmd(y, m, d).getLunar();
  const amThang = lunar.getMonth();
  return { day: lunar.getDay(), month: Math.abs(amThang), year: lunar.getYear(), leap: amThang < 0 };
}

const [dd, mm, yy] = (process.argv[2] ?? '5/12/1990').split('/').map(Number);

// 1. Hai phép tính độc lập
const hnd = duongSangAm(dd, mm, yy);
const cn = thuVienSangAm(yy, mm, dd);
const chart = buildChart({
  calendar: 'duong',
  date: { year: yy, month: mm, day: dd },
  hour: 10,
  minute: 30,
  gender: 'nam',
  tz: 7,
});
console.log(`Ngày ${dd}/${mm}/${yy}:`);
console.log(`  Âm lịch VN (Hồ Ngọc Đức, +7): ${fmtAm(hnd)}`);
console.log(`  Âm lịch CN (lunar-typescript): ${fmtAm(cn)}`);
console.log(`  Engine trả về:                ${chart.input.ngayAm}`);
console.log(
  `  VN vs CN: ${hnd.day === cn.day && hnd.month === cn.month && hnd.leap === cn.leap ? 'ĐỒNG THUẬN' : 'LỆCH ±1 NGÀY (chú ý ranh giới tháng)'}`
);

// 2. Khứ hồi thư viện
const solarNguoc = Lunar.fromYmd(hnd.year, hnd.leap ? -hnd.month : hnd.month, hnd.day).getSolar();
const quayLai = thuVienSangAm(solarNguoc.getYear(), solarNguoc.getMonth(), solarNguoc.getDay());
console.log(
  `  Khứ hồi âm→dương→âm: ${solarNguoc.toYmd()} → ${fmtAm(quayLai)} — ${quayLai.day === hnd.day && quayLai.month === hnd.month && quayLai.leap === hnd.leap ? 'NHẤT QUÁN ✓' : 'LỆCH ✗'}`
);

// 3. Tứ trụ (đổi lịch chỉ là hiển thị; trụ phụ thuộc tiết khí/ngày — in để đối chiếu)
console.log(
  `  Tứ trụ: ${chart.tuTru.nien.can} ${chart.tuTru.nien.chi} / ${chart.tuTru.nguyet.can} ${chart.tuTru.nguyet.chi} / ${chart.tuTru.nhat.can} ${chart.tuTru.nhat.chi} / ${chart.tuTru.thoi.can} ${chart.tuTru.thoi.chi}`
);
