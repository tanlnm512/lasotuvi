// Đợt 9b (28/12/2026) — lá số 十八飛星 (Thập Bát Phi Tinh) — port TypeScript NGUYÊN VĂN của bản tham chiếu
// Python scripts/tu-vi-thap-bat-phi-oracle.py (lap() + tu_lsv()). Thuật toán đọc THẲNG từ
// data/tu-vi/thap-bat-phi-tinh.json (《紫微斗數》續道藏本 mục 照膽經四言十八飛星直指序 + bản in ctcwri
// CH0856 卷一, generator tu-vi-thap-bat-phi-tinh.py cắt máy); chỉ cài cứng đúng những gì oracle cài cứng:
// bảng LỤC HỢP (天哭 tại chi hợp chi năm) và 6 NGÀY QUA CUNG [3, 8, 13, 18, 23, 28] sách nêu tường minh
// (giờ 午 chưa qua cung, từ giờ 未 qua cung — 例 DT 251 = IN 267).
// Thuần chức năng: không Date, không đọc file lúc chạy — cùng đầu vào cho cùng kết quả; mỗi bước dựng số
// ghi một dòng moTa đúng từng ký tự với f-string của oracle.
import phiTinhJson from '../../data/tu-vi/thap-bat-phi-tinh.json';
import { chiCuaGio, chiIndex } from '../engine/can-chi';
import type { LaSoTuVi } from './types';

interface DataPhiTinh {
  sao: Array<{ ten: string; tenHan: string }>;
  an: {
    nhom12: { thuTuTrao: string[] };
    sat4: { thuTuTrao: string[] };
    canAmDuong: { am: string[] };
  };
  cung: Array<{ ten: string; tenHan: string }>;
  khoQuyet: string;
  bienThe: string[];
}
const DATA = phiTinhJson as unknown as DataPhiTinh;

const CHI = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi'];
const mod12 = (n: number): number => ((n % 12) + 12) % 12; // Python % 12 luôn trả số không âm — JS phải chuẩn hoá

/** Tên Việt của một sao theo chữ Hán trong data; ném lỗi nếu data thiếu (như next() của oracle) */
const tenCua = (tenHan: string): string => {
  const s = DATA.sao.find((x) => x.tenHan === tenHan);
  if (!s) throw new Error(`Data thap-bat-phi-tinh.json: thiếu sao ${tenHan}`);
  return s.ten;
};

// dữ liệu dùng: bảng an + danh sách sao (nhóm 12 trao nghịch theo data; nhóm 4; 刑/姚; 哭; 命/身; 大限/小運; can âm/dương)
const NHOM12_TRAO = DATA.an.nhom12.thuTuTrao.map(tenCua); // 虛貴印壽空鸞庫貫文福祿 (11 sao 逆布 sau 紫微)
const SAO12: Array<[string, number]> = [
  [tenCua('紫微'), 0],
  ...NHOM12_TRAO.map((ten, k) => [ten, k + 1] as [string, number]),
];
const NHIOM4 = [tenCua('天杖'), ...DATA.an.sat4.thuTuTrao.map(tenCua)]; // 天杖, 異, 毛, 刃
const TEN: Record<string, string> = Object.fromEntries(DATA.sao.map((s) => [s.tenHan, s.ten]));
const NGAY_QUA_CUNG = [3, 8, 13, 18, 23, 28]; // sách nêu tường minh 6 ngày qua cung (giờ 午 chưa qua, từ giờ 未 qua cung)
const LUC_HOP: Record<string, string> = {
  Tý: 'Sửu', Sửu: 'Tý', Dần: 'Hợi', Hợi: 'Dần', Mão: 'Tuất', Tuất: 'Mão',
  Thìn: 'Dậu', Dậu: 'Thìn', Tỵ: 'Thân', Thân: 'Tỵ', Ngọ: 'Mùi', Mùi: 'Ngọ',
};

/** Một cung của lá số 十八飛星 — sao tại cung đã sắp tên theo thứ tự chữ (cùng sorted() của oracle) */
export interface CungPhiTinh {
  thuTu: number;
  ten: string;
  tenHan: string;
  chi: string;
  sao: string[];
}

/** Kết quả dựng lá số 十八飛星 — đúng các trường oracle trả về (lap()) */
export interface LaSoPhiTinh {
  namCanChi: string;
  thang: number;
  ngay: number;
  nhuan: boolean;
  chiGio: string;
  canNam: string;
  chiNam: string;
  /** 陰/陽 của can năm PHÂN LOẠI THEO SÁCH: 甲丙戊庚壬 陰, 乙丁己辛癸 陽 (ngược thường — xem bienThe) */
  canNhieu: 'am' | 'duong';
  gioiTinh: 'nam' | 'nu';
  /** vị trí từng sao → chi */
  sao: Record<string, string>;
  menh: string;
  than: string;
  /** 12 cung theo thứ tự sách (cung k tại chi Mệnh − k, ngược chiều kim đồng hồ) */
  cung: CungPhiTinh[];
  daiHan: { nhom: string; moiCung: string; tuoiKhoiHan: null; thuTu: string[] };
  tieuVan: { nhom: string; moiCung: string; thuTu: string[] };
  /** từng bước dựng số — đúng nguyên văn f-string của oracle */
  moTa: string[];
  khoQuyet: string;
  bienThe: string[];
}

/** Dựng lá số 十八飛星. thang = tháng ÂM (đã lấy |giá trị|; tháng nhuận chỉ ghi chú — sách không nói). */
function lap(namCanChi: string, thang: number, ngay: number, hour: number, gioiTinh: 'nam' | 'nu'): LaSoPhiTinh {
  const cach = namCanChi.indexOf(' ');
  if (cach <= 0) throw new Error(`Năm can-chi không đọc được: "${namCanChi}"`);
  const canNam = namCanChi.slice(0, cach);
  const chiNam = namCanChi.slice(cach + 1);
  const chiGio = chiCuaGio(hour);
  const moTa: string[] = [];

  // (1) nhóm 12: 從未上起子 順數至 chi năm → 紫; 11 sao 逆布
  const viTriTv = mod12(chiIndex('Mùi') + chiIndex(chiNam));
  const sao: Record<string, string> = {};
  for (const [ten, k] of SAO12) sao[ten] = CHI[mod12(viTriTv - k)]!;
  moTa.push(
    `nhóm 12 (紫微→天祿): 從未上起子 順數至 chi năm ${chiNam} → ${TEN['紫微']} ở ${CHI[viTriTv]}; ` +
      `11 sao 逆布 theo thứ tự ${NHOM12_TRAO.slice(0, 3).join(' · ')}…`
  );
  if (sao[TEN['紫微']] !== CHI[viTriTv]) throw new Error('Assert oracle: 紫微 không ở 從未起子順數至 chi năm'); // assert của oracle

  // (2) nhóm 4: 從子上起正月 逆數至 tháng sinh → 天杖; 逆布 異毛刃
  const viTriTruong = mod12(chiIndex('Tý') - (thang - 1));
  NHIOM4.forEach((ten, k) => {
    sao[ten] = CHI[mod12(viTriTruong - k)]!;
  });
  moTa.push(`nhóm 4 (天杖→天刃): 從子上起正月 逆數至 tháng ${thang} → ${NHIOM4[0]} ở ${sao[NHIOM4[0]]}; 逆布 ${NHIOM4[1]} · ${NHIOM4[2]} · ${NHIOM4[3]}`);

  // (3) 刑 / 姚: 從酉 / 從丑 起 正月 順數至 tháng sinh
  sao[TEN['天刑']] = CHI[mod12(chiIndex('Dậu') + thang - 1)]!;
  sao[TEN['天姚']] = CHI[mod12(chiIndex('Sửu') + thang - 1)]!;
  moTa.push(`${TEN['天刑']}: 從酉起正月 順數 → ${sao[TEN['天刑']]}; ${TEN['天姚']}: 從丑起正月 順數 → ${sao[TEN['天姚']]}`);

  // (4) 哭: chi lục hợp của chi năm
  sao[TEN['天哭']] = LUC_HOP[chiNam]!;
  moTa.push(`${TEN['天哭']}: hợp với chi năm ${chiNam} → ${sao[TEN['天哭']]}`);

  // (5) Mệnh: 從杖星宮起 giờ sinh 順數 đến 卯
  const menh = CHI[mod12(viTriTruong + (chiIndex('Mão') - chiIndex(chiGio)))]!;
  moTa.push(`Mệnh: 從杖 (${sao[NHIOM4[0]]}) 起 giờ ${chiGio} 順數 đến 卯 → ${menh}`);

  // (6) Thân: 從杖上逆數 mỗi cung 2,5 ngày; 6 ngày qua cung (giờ 午 chưa qua, từ giờ 未 qua)
  const nua = [0, 7, 8, 9, 10, 11].includes(chiIndex(chiGio)) ? 0.5 : 0.0; // 未…子: nửa ngày sau ranh giới 午/未
  const t = ngay - 1 + nua;
  const buoc = Math.trunc(t / 2.5);
  const than = CHI[mod12(viTriTruong - buoc)]!;
  const ghiQua =
    NGAY_QUA_CUNG.includes(ngay)
      ? ` (ngày qua cung ${ngay}: giờ ${chiGio} ${nua ? 'từ 未 — ĐÃ qua cung' : 'chưa đến 未 — CHƯA qua cung'})`
      : '';
  moTa.push(`Thân: 從杖 (${sao[NHIOM4[0]]}) 逆數 ${buoc} cung (${t.toFixed(1)} ngày ÷ 2,5)${ghiQua} → ${than}`);

  // (7) cung theo thứ tự sách: cung k tại chi Mệnh − k (ngược chiều kim đồng hồ)
  const iMenh = chiIndex(menh);
  const cung: CungPhiTinh[] = DATA.cung.map((c, k) => {
    const chi = CHI[mod12(iMenh - k)]!;
    return {
      thuTu: k + 1,
      ten: c.ten,
      tenHan: c.tenHan,
      chi,
      sao: Object.keys(sao).filter((ten) => sao[ten] === chi).sort(),
    };
  });
  moTa.push('12 cung: ' + cung.map((c) => `${c.ten}(${c.chi})`).join(', '));

  // (8) 大限 / 小運: phân loại 陰陽 của can năm THEO SÁCH (甲丙戊庚壬 陰 / 乙丁己辛癸 陽)
  const amHayDuong: 'am' | 'duong' = DATA.an.canAmDuong.am.includes(canNam) ? 'am' : 'duong';
  const duongNamAmNu = (amHayDuong === 'duong' && gioiTinh === 'nam') || (amHayDuong === 'am' && gioiTinh === 'nu');
  const nhom = duongNamAmNu ? '陽男陰女' : '陰男陽女';
  const iMenhCung = cung.findIndex((c) => c.ten === 'Mệnh');
  if (iMenhCung < 0) throw new Error('Không tìm thấy cung Mệnh trong 12 cung'); // next() của oracle nâng lỗi nếu thiếu
  let daiHan: string[];
  let tieuVan: string[];
  if (duongNamAmNu) {
    // 大限: 從命宮順數; 小運: 從申宮逆數
    daiHan = Array.from({ length: 12 }, (_, k) => cung[mod12(iMenhCung + k)]!.ten);
    // 逆數 từ cung ở chi 申: danh sách cung đi NGƯỢC thứ tự cung, bắt đầu cung có chi 申
    const khoiTv = cung.findIndex((c) => c.chi === 'Thân');
    if (khoiTv < 0) throw new Error('Không tìm thấy cung ở chi Thân trong 12 cung');
    tieuVan = Array.from({ length: 12 }, (_, k) => cung[mod12(khoiTv - k)]!.ten);
    moTa.push(`đại hạn ${nhom}: 從命宮順數 10 năm/cung → ${daiHan.slice(0, 4).join(' → ')}…; tiểu vận: 從申宮逆數 → ${tieuVan.slice(0, 4).join(' → ')}…`);
  } else {
    // 大限: 從申宮逆數; 小運: 從命宮順數
    const khoiDh = cung.findIndex((c) => c.chi === 'Thân');
    if (khoiDh < 0) throw new Error('Không tìm thấy cung ở chi Thân trong 12 cung');
    daiHan = Array.from({ length: 12 }, (_, k) => cung[mod12(khoiDh - k)]!.ten);
    tieuVan = Array.from({ length: 12 }, (_, k) => cung[mod12(iMenhCung + k)]!.ten);
    moTa.push(`đại hạn ${nhom}: 從申宮逆數 10 năm/cung → ${daiHan.slice(0, 4).join(' → ')}…; tiểu vận: 從命宮順數 → ${tieuVan.slice(0, 4).join(' → ')}…`);
  }

  // (9) 4 sao them: 三台/八座 (tháng rồi ngày), 龍池/鳳閣 (giờ)
  const sanTai = mod12(chiIndex('Tuất') + thang - 1);
  sao[TEN['三台']] = CHI[mod12(sanTai + ngay - 1)]!;
  const batToa = mod12(chiIndex('Thìn') + thang - 1);
  sao[TEN['八座']] = CHI[mod12(batToa + ngay - 1)]!;
  sao[TEN['龍池']] = CHI[mod12(chiIndex('Thìn') + chiIndex(chiGio))]!;
  sao[TEN['鳳閣']] = CHI[mod12(chiIndex('Tuất') - chiIndex(chiGio))]!;
  moTa.push(`${TEN['三台']}(${sao[TEN['三台']]}) · ${TEN['八座']}(${sao[TEN['八座']]}) · ${TEN['龍池']}(${sao[TEN['龍池']]}) · ${TEN['鳳閣']}(${sao[TEN['鳳閣']]})`);

  // sao vào cung tính lại SAU khi đủ 23 sao (4 sao them an sau cùng — như vòng lặp cuối của oracle)
  for (const c of cung) c.sao = Object.keys(sao).filter((ten) => sao[ten] === c.chi).sort();

  return {
    namCanChi,
    thang,
    ngay,
    nhuan: false,
    chiGio,
    canNam,
    chiNam,
    canNhieu: amHayDuong,
    gioiTinh,
    sao: Object.fromEntries(Object.keys(sao).sort().map((k) => [k, sao[k]!])),
    menh,
    than,
    cung,
    daiHan: { nhom, moiCung: '10 năm', tuoiKhoiHan: null, thuTu: daiHan },
    tieuVan: { nhom, moiCung: '1 năm', thuTu: tieuVan },
    moTa,
    khoQuyet: DATA.khoQuyet,
    bienThe: DATA.bienThe,
  };
}

/** Lấy (năm can-chi, tháng, ngày, giờ, giới) từ lá số CLI — port tu_lsv của oracle */
export function buildLaSoPhiTinh(lsv: LaSoTuVi): LaSoPhiTinh {
  const va = String(lsv.input.ngayAm).replace(' (tháng nhuận)', '');
  const bo = va.split('/');
  if (bo.length !== 3) throw new Error(`ngayAm không đọc được (cần ngày/tháng/năm): "${lsv.input.ngayAm}"`);
  const ngay = Number(bo[0]);
  const thang = Math.abs(Number(bo[1]));
  const nhuan = String(lsv.input.ngayAm).includes(' (tháng nhuận)');
  const kq = lap(lsv.namCanChi, thang, ngay, lsv.gioChuanHoa ?? lsv.input.hour, lsv.input.gender); // đợt 13 — giờ chuẩn hóa +7
  kq.nhuan = nhuan;
  return kq;
}
