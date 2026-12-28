import { Solar, Lunar } from 'lunar-typescript';
import type { Chart } from './engine/types';
import {
  CAN,
  CHI,
  TUONG_TAC_CHI_RULES,
  BANG_LUC_XUNG,
  BANG_LUC_HOP,
  BANG_TAM_HOP,
  BANG_LUC_HAI,
  hanGanZhiToViet,
  tietKhiToViet,
} from './engine/rules';
import { canNguHanh, hanhKhac, hanhSinhRa, tangCanCuaChi, canIndex, chiIndex, canThang } from './engine/can-chi';
import { QUE_64, queTuCua, haoTuTai, thoanTruyenCua } from './kinh-dich';
import { thaiTueLuuNien, type SaoThaiTue } from './than-sat';
import BAO_CAO from '../data/rules/bao-cao-nam.json';

export interface ThangBaoCao {
  thu: number;
  can: string;
  chi: string;
  batDau: string;
  ketThuc: string;
  diem: number;
  sao: number;
  tenNhan: string;
  tuongTac: Array<{ noiDung: string; tone: 'seal' | 'warm' | 'cold' | 'hot' }>;
  luuY: string;
}

export interface LucHanh {
  hanh: string;
  so: number;
  nhan: string;
  text: string;
}

export interface QueNam {
  thuong: { ten: string; hanh: string };
  ha: { ten: string; hanh: string };
  hao: number[];
  dongHao: number;
  tenQue: string;
  soQue: number;
  daiY: string;
  /** Nguyên văn cổ 卦辞 (Wikisource 周易) */
  queTuHan: string;
  /** Bản dịch Việt THAM KHẢO (DICH-THAM-KHAO) */
  queTu: string;
  /** Nguyên văn cổ 大象 */
  daiTuongHan: string;
  daiTuong: string;
  /** Nguyên văn cổ 爻辞 của HÀO ĐỘNG */
  dongHaoTuHan: string;
  /** Bản dịch Việt tham khảo của hào động */
  dongHaoTu: string;
  dongHaoLabel: string;
  /** Nguyên văn cổ 小象 của hào động */
  dongTieuTuongHan: string;
  /** Dịch Việt tham khảo của tiểu tượng hào động (rỗng nếu chưa dịch) */
  dongTieuTuong: string;
  /** Thoán truyện (彖曰) nguyên văn của quẻ gốc — mỗi phần tử một đoạn */
  thoanHan: string[];
  /** Dịch Việt tham khảo song song với thoanHan (rỗng nếu chưa dịch) */
  thoan: string[];
  /** Thoán truyện nguyên văn của quẻ biến */
  bienThoanHan: string[];
  /** Dịch Việt tham khảo song song với bienThoanHan (rỗng nếu chưa dịch) */
  bienThoan: string[];
  bienTen: string;
  bienSo: number;
  the: { ten: string; hanh: string };
  dung: { ten: string; hanh: string };
  nhanTheDung: string;
  congThuc: string;
}

export interface BaoCaoNam {
  nam: number;
  namCanChi: string;
  thang12: ThangBaoCao[];
  topVuong: ThangBaoCao[];
  topXau: ThangBaoCao[];
  toHopNam: Array<{ truCung: string; canNhan: string; chiNhan: string; doc: string }>;
  lucNguHanh: LucHanh[];
  phongDien: Array<{ ten: string; coHoi: string[]; ruiRo: string[]; hanhDong: string[] }>;
  que: QueNam;
  /** Vòng 12 Thái Tuế lưu niên tính từ chi TUỔI: sao chủ của năm xem + 12 vị trí (bảng thaiTue trong than-sat.json) */
  thaiTue: { chiNamSinh: string; chiNamXem: string; saoNam: SaoThaiTue | null; viTri: SaoThaiTue[] };
  luat: string[];
  quyUoc: string[];
}

const THANG_TU_TIET: Array<{ tiet: string; chi: string }> = [
  { tiet: 'Lập Xuân', chi: 'Dần' },
  { tiet: 'Kinh Trập', chi: 'Mão' },
  { tiet: 'Thanh Minh', chi: 'Thìn' },
  { tiet: 'Lập Hạ', chi: 'Tỵ' },
  { tiet: 'Mang Chủng', chi: 'Ngọ' },
  { tiet: 'Tiểu Thử', chi: 'Mùi' },
  { tiet: 'Lập Thu', chi: 'Thân' },
  { tiet: 'Bạch Lộ', chi: 'Dậu' },
  { tiet: 'Hàn Lộ', chi: 'Tuất' },
  { tiet: 'Lập Đông', chi: 'Hợi' },
  { tiet: 'Đại Tuyết', chi: 'Tý' },
  { tiet: 'Tiểu Hàn', chi: 'Sửu' },
];

/** Trụ năm theo mốc Lập Xuân — chu kỳ 60 neo Giáp Tý 1984 */
function namTru(nam: number): { can: string; chi: string } {
  const idx = (((nam - 1984) % 60) + 60) % 60;
  return { can: CAN[idx % 10], chi: CHI[idx % 12] };
}

function idx60(can: string, chi: string): number {
  const c = canIndex(can);
  const z = chiIndex(chi);
  for (let i = c; i < 60; i += 10) if (i % 12 === z) return i;
  return 0;
}

/** Instant (ms, khung +7) của một tiết trong bảng jieqi của năm chỉ định */
function timTiet(bangTuNam: number, tenTiet: string): number {
  const lunar = Solar.fromYmd(bangTuNam, 6, 15).getLunar();
  for (const [key, s] of Object.entries(lunar.getJieQiTable())) {
    if (tietKhiToViet(key) === tenTiet) {
      // bảng tiết khí của thư viện ở khung +8 → quy đổi +7
      return Date.UTC(s.getYear(), s.getMonth() - 1, s.getDay(), s.getHour(), s.getMinute()) - 3600_000;
    }
  }
  throw new Error(`Không tìm thấy tiết ${tenTiet} trong bảng năm ${bangTuNam}`);
}

function fmtWindow(ms: number): string {
  const d = new Date(ms);
  const p = (n: number) => String(n).padStart(2, '0');
  return `${p(d.getUTCDate())}/${p(d.getUTCMonth() + 1)}`;
}

interface QuanHe { loai: string; tone: 'seal' | 'warm' | 'cold' | 'hot'; nhan: string }

/** Quan hệ chi a–b: trùng/tự hình/hợp/xung/hình/hại/bán hợp tam hợp */
function chiQuanHe(a: string, b: string): QuanHe | null {
  const cap = (x: string, y: string) => `${x}|${y}`;
  const co = (list: string[]) => list.includes(cap(a, b)) || list.includes(cap(b, a));
  if (a === b) {
    if ((TUONG_TAC_CHI_RULES.lucHinh.tuHinh as string[]).includes(a)) return { loai: 'tuHinh', tone: 'cold', nhan: 'Tự hình' };
    return { loai: 'trung', tone: 'warm', nhan: 'Trùng chi' };
  }
  if (co(BANG_LUC_HOP.map(({ cap }) => `${cap[0]}|${cap[1]}`))) {
    const hop = BANG_LUC_HOP.find(
      ({ cap }) => cap[0] === a || cap[1] === a
    )!;
    return { loai: 'hop', tone: 'seal', nhan: `Lục hợp${hop.hoa ? ` (hóa ${hop.hoa})` : ''}` };
  }
  if (co(BANG_LUC_XUNG)) return { loai: 'xung', tone: 'hot', nhan: 'Lục xung' };
  // hình cặp đôi: chỉ xét 2 bộ ba hình thật (Sửu-Mùi-Tuất, Dần-Tỵ-Thân) + cặp Tý-Mão;
  // nhóm 4 chi tự hình KHÔNG ghép cặp khác nhau (tự hình chỉ khi trùng chi, đã xử lý ở trên)
  const bo3 = (TUONG_TAC_CHI_RULES.lucHinh.boBaHinh as Array<{ bo: string[]; ten: string }>)
    .filter((h) => h.bo.length === 3)
    .find((h) => h.bo.includes(a) && h.bo.includes(b));
  if (bo3) return { loai: 'hinh', tone: 'cold', nhan: `Hình (${bo3.ten})` };
  if (co(BANG_LUC_HAI)) return { loai: 'hai', tone: 'cold', nhan: 'Lục hại' };
  const ban = BANG_TAM_HOP.find((bo) => bo.bo.includes(a) && bo.bo.includes(b));
  if (ban) return { loai: 'banhop', tone: 'seal', nhan: `Bán hợp ${ban.hoa}` };
  return null;
}

function canQuanHe(a: string, b: string): QuanHe | null {
  const nguhop = [
    ['Giáp', 'Kỷ'], ['Ất', 'Canh'], ['Bính', 'Tân'], ['Đinh', 'Nhâm'], ['Mậu', 'Quý'],
  ];
  if (nguhop.some(([x, y]) => (x === a && y === b) || (x === b && y === a))) {
    return { loai: 'hop', tone: 'seal', nhan: 'Ngũ hợp' };
  }
  const hA = canNguHanh(a);
  const hB = canNguHanh(b);
  if (hanhKhac(hA) === hB) return { loai: 'khac', tone: 'hot', nhan: `${a} khắc ${b}` };
  if (hanhKhac(hB) === hA) return { loai: 'bikhac', tone: 'cold', nhan: `${b} khắc ${a}` };
  if (hanhSinhRa(hA) === hB) return { loai: 'sinh', tone: 'warm', nhan: `${a} sinh ${b}` };
  if (hanhSinhRa(hB) === hA) return { loai: 'sinhNguoc', tone: 'warm', nhan: `${b} sinh ${a}` };
  if (hA === hB) return { loai: 'dong', tone: 'warm', nhan: 'Đồng hành' };
  return null;
}

/** Bits 3 hào từ dưới lên cho quái số Mai Hoa (1 Càn … 8 Khôn) */
const TRIT: Record<number, number[]> = {
  1: [1, 1, 1], 2: [1, 1, 0], 3: [1, 0, 1], 4: [1, 0, 0],
  5: [0, 1, 1], 6: [0, 1, 0], 7: [0, 0, 1], 8: [0, 0, 0],
};
const TRI_TEN: Record<number, { ten: string; hanh: string }> = {
  1: { ten: 'Càn', hanh: 'Kim' }, 2: { ten: 'Đoài', hanh: 'Kim' }, 3: { ten: 'Ly', hanh: 'Hỏa' },
  4: { ten: 'Chấn', hanh: 'Mộc' }, 5: { ten: 'Tốn', hanh: 'Mộc' }, 6: { ten: 'Khảm', hanh: 'Thủy' },
  7: { ten: 'Cấn', hanh: 'Thổ' }, 8: { ten: 'Khôn', hanh: 'Thổ' },
};
const bitsToNum = (b: number[]): number => 8 - (b[0] * 4 + b[1] * 2 + b[2]);

export function buildBaoCaoNam(chart: Chart, nam: number): BaoCaoNam {
  const P = BAO_CAO;
  const nhatCan = chart.tuTru.nhat.can;
  const dungHanh = chart.dungThan.dungThan;

  // ---- Trụ năm ----
  const namT = namTru(nam);
  const chiNamXem = chiIndex(namT.chi) + 1; // số chi năm xem (Tý=1…Mùi=8)

  // ---- Đại vận hiện tại ----
  const vanHienTai = chart.vanMay.daiVan.find((dv) => nam >= dv.startYear && nam <= dv.endYear);
  const vanCan = vanHienTai ? vanHienTai.canChi.split(' ')[0] : null;
  const vanChi = vanHienTai ? vanHienTai.canChi.split(' ')[1] : null;

  // ---- 12 tháng: trụ + cửa sổ tiết khí + tương tác + điểm ----
  const chiGoc = new Set([chart.tuTru.nien.chi, chart.tuTru.nguyet.chi, chart.tuTru.nhat.chi, chart.tuTru.thoi.chi]);
  if (vanChi) chiGoc.add(vanChi);
  chiGoc.add(namT.chi); // trùng trụ năm cũng là tương tác (phục tang)
  const canVan = vanCan;

  const windows = THANG_TU_TIET.map(({ tiet }) => {
    const bangTuNam = tiet === 'Tiểu Hàn' ? nam + 1 : nam;
    return timTiet(bangTuNam, tiet);
  });

  const thang12: ThangBaoCao[] = THANG_TU_TIET.map(({ chi }, i) => {
    const can = canThang(namT.can, chi);
    const batDau = fmtWindow(windows[i]);
    const ketThucMs = i === 11 ? windows[0] + 365 * 24 * 3600 * 1000 : windows[i + 1];
    const ketThuc = fmtWindow(ketThucMs);

    // tương tác chi tháng vs {chi gốc ∪ chi vận}
    const cacQuanHe: string[] = [];
    let diemChi = 0;
    for (const g of chiGoc) {
      const q = chiQuanHe(chi, g);
      if (!q) continue;
      const key = (P.quanHeChiDiem as Record<string, string>)[q.loai];
      const thamSo = (P.diem as Record<string, number>);
      diemChi += thamSo[key] ?? 0;
      cacQuanHe.push(`${chi}–${g}: ${q.nhan}`);
    }

    // điểm dụng thần theo can tháng
    const hanhThang = canNguHanh(can);
    let diemDung = 0;
    if (hanhThang === dungHanh) diemDung += P.diem.dungThan;
    else if (hanhSinhRa(hanhThang) === dungHanh) diemDung += P.diem.dungThan * 0.5;
    else if (hanhKhac(dungHanh) === hanhThang) diemDung += P.diem.dungKhacNo; // dụng khắc lại nó

    // can tháng khắc can đại vận −1
    let khacVan = false;
    if (canVan && hanhKhac(hanhThang) === canNguHanh(canVan)) {
      diemChi -= Math.abs(P.diem.canKhacCanVan);
      khacVan = true;
    }

    const diem =
      P.diem.goc + diemDung + Math.max(-P.diem.capTuyetDoi, Math.min(P.diem.capTuyetDoi, diemChi));
    const nguong = (P.nguong as Array<{ min: number; sao: number; ten: string }>).find((n) => diem >= n.min)!;

    const tuongTac = cacQuanHe.map((noiDung) => {
      const tone: ThangBaoCao['tuongTac'][number]['tone'] =
        /hợp|Bán hợp/.test(noiDung) ? 'seal' : /xung/.test(noiDung) ? 'hot' : /hình|hại|Tự/.test(noiDung) ? 'cold' : 'warm';
      return { noiDung, tone };
    });
    if (khacVan) tuongTac.push({ noiDung: `${can} khắc ${canVan} (can đại vận)`, tone: 'hot' });

    return {
      thu: i + 1,
      can,
      chi,
      batDau,
      ketThuc: fmtWindow(ketThucMs),
      diem: Math.round(diem * 10) / 10,
      sao: nguong.sao,
      tenNhan: nguong.ten,
      tuongTac,
      luuY:
        nguong.sao >= 4
          ? 'Cửa sổ bung sức — ký kết, showcase, quyết định lớn.'
          : nguong.sao <= 2
            ? 'Phòng thủ — không ký dưới áp lực, giữ tiền và lời nói.'
            : 'Duy trì nhịp, hoàn tất việc dở.',
    };
  });

  const sapXep = [...thang12].sort((x, y) => y.diem - x.diem);
  const topVuong = sapXep.slice(0, 3);
  const topXau = sapXep.slice(-3).reverse();

  // ---- Lực ngũ hành: hiện diện trong trụ năm + đại vận, nhãn theo dụng thần ----
  const demHanh: Record<string, number> = { Kim: 0, Mộc: 0, Thủy: 0, Hỏa: 0, Thổ: 0 };
  const dem = (can: string, chi: string) => {
    demHanh[canNguHanh(can)] += 1;
    for (const tc of tangCanCuaChi(chi)) demHanh[canNguHanh(tc)] += 0.5;
  };
  dem(namT.can, namT.chi);
  if (vanCan && vanChi) dem(vanCan, vanChi);
  const lucNguHanh: LucHanh[] = (Object.keys(demHanh) as string[]).map((hanh) => {
    let nhan: string;
    if (hanh === dungHanh) nhan = 'dung';
    else if (hanhSinhRa(hanh) === dungHanh) nhan = 'sinhDung';
    else if (hanhKhac(hanh) === dungHanh) nhan = 'khacDung';
    else if (hanhSinhRa(dungHanh) === hanh) nhan = 'dungSinh';
    else nhan = 'trungTinh';
    const labels = (P.lucNguHanh.labels as Record<string, string>);
    return {
      hanh,
      so: demHanh[hanh],
      nhan: labels[nhan],
      text:
        nhan === 'dung'
          ? 'Hành dụng thần hiện diện trong năm — sức mạnh và cơ hội đồng hành.'
          : nhan === 'sinhDung'
            ? 'Nuôi dưỡng gián tiếp dụng thần — nguồn lực nền, hiệu quả chậm mà bền.'
            : nhan === 'khacDung'
              ? 'Đối trọng của dụng thần — giai đoạn/mảng này cần thận trọng hơn.'
              : nhan === 'dungSinh'
                ? 'Nhận lực từ dụng thần — dễ phát huy khi có nền tảng sẵn.'
                : 'Không tác động mạnh đến dụng thần — giữ vai trò nền.',
    };
  });

  // ---- Tổ hợp lưu niên ↔ tứ trụ gốc + đại vận (bảng ma trận) ----
  const toHopNam: BaoCaoNam['toHopNam'] = [];
  const cacTruSo: Array<{ truCung: string; can: string; chi: string }> = [
    { truCung: 'Năm gốc', can: chart.tuTru.nien.can, chi: chart.tuTru.nien.chi },
    { truCung: 'Tháng gốc', can: chart.tuTru.nguyet.can, chi: chart.tuTru.nguyet.chi },
    { truCung: 'Ngày gốc', can: chart.tuTru.nhat.can, chi: chart.tuTru.nhat.chi },
    { truCung: 'Giờ gốc', can: chart.tuTru.thoi.can, chi: chart.tuTru.thoi.chi },
  ];
  if (vanCan && vanChi) cacTruSo.push({ truCung: `Đại vận ${vanCan}${vanChi}`, can: vanCan, chi: vanChi });

  for (const tru of cacTruSo) {
    const cq = canQuanHe(namT.can, tru.can);
    const qz = chiQuanHe(namT.chi, tru.chi);
    const canNhan = cq ? cq.nhan : 'Không tương tác';
    const chiNhan = qz ? qz.nhan : 'Vô tương tác';
    const doc =
      cq?.loai === 'khac'
        ? 'Áp lực từ năm đè lên trụ này — lĩnh vực tương ứng cần phương án chủ động.'
        : cq?.loai === 'bikhac' || cq?.loai === 'sinhNguoc'
          ? 'Trụ này nuôi năng lượng năm — cho đi nhiều, nên cân bằng.'
          : cq?.loai === 'hop'
            ? 'Ngũ hợp: gắn kết, cơ hội qua kết nối.'
            : qz?.loai === 'hop' || qz?.loai === 'banhop'
              ? 'Hợp chi: môi trường và người kéo vào vòng thành viên mới.'
              : qz?.loai === 'xung'
                ? 'Xung chi: động biến mạnh ở lĩnh vực của trụ — phòng thủ và quyết đoán đúng lúc.'
                : qz?.loai === 'hinh' || qz?.loai === 'hai'
                  ? 'Hình/hại: ma lách nhỏ, giấy tờ và lời nói cần cẩn thận.'
                  : 'Nền ổn định, không có va chạm lớn.';
    toHopNam.push({ truCung: tru.truCung, canNhan, chiNhan, doc });
  }

  // ---- Quẻ năm — Mai Hoa biến thể mệnh–vận (theo tài liệu §11) ----
  const dayIdx = idx60(nhatCan, chart.tuTru.nhat.chi);
  const mNum = ((chiIndex(chart.tuTru.nguyet.chi) - 2 + 12) % 12) + 1;
  const dayNum = dayIdx + 1;
  const hourNum = chiIndex(chart.tuTru.thoi.chi) + 1;
  const tong = chiNamXem + mNum + dayNum;
  const upper = tong % 8 === 0 ? 8 : tong % 8;
  const lower = (tong + hourNum) % 8 === 0 ? 8 : (tong + hourNum) % 8;
  const dongHao = (tong + hourNum) % 6 === 0 ? 6 : (tong + hourNum) % 6;

  const hao = [...TRIT[lower], ...TRIT[upper]];
  const queGoc = QUE_64.find((q) => q.hao.join('') === hao.join(''))!;
  const queTuGoc = queTuCua(queGoc);
  const haoDong = haoTuTai(queGoc, dongHao);
  const thoanGoc = thoanTruyenCua(queGoc);
  const haoBien = [...hao];
  haoBien[dongHao - 1] = haoBien[dongHao - 1] === 1 ? 0 : 1;
  const bienUpper = bitsToNum(haoBien.slice(3));
  const bienLower = bitsToNum(haoBien.slice(0, 3));
  const queBien = QUE_64.find(
    (q) => q.hao.join('') === [...TRIT[bienLower], ...TRIT[bienUpper]].join('')
  )!;
  const thoanBien = thoanTruyenCua(queBien);

  const dungLaTren = dongHao >= 4;
  const dung = TRI_TEN[dungLaTren ? upper : lower];
  const the = TRI_TEN[dungLaTren ? lower : upper];
  let nhanTheDung: string;
  if (the.hanh === dung.hanh) nhanTheDung = 'Đồng khí — hai quái cùng hành, sự việc đi đều như dự tính.';
  else if (hanhSinhRa(dung.hanh) === the.hanh) nhanTheDung = 'Dụng sinh Thể — thuận lợi tự nhiên, được nuôi.';
  else if (hanhSinhRa(the.hanh) === dung.hanh) nhanTheDung = 'Thể sinh Dụng — hao tổn vì việc, cho đi trước nhận sau.';
  else if (hanhKhac(dung.hanh) === the.hanh) nhanTheDung = 'Dụng khắc Thể — áp lực rèn; đau nhưng thành khí nếu chịu đúng khuôn.';
  else nhanTheDung = 'Thể khắc Dụng — bạn nắm chủ động, việc nằm trong tầm kiểm soát.';

  const que: QueNam = {
    thuong: TRI_TEN[upper],
    ha: TRI_TEN[lower],
    hao,
    dongHao,
    tenQue: queGoc.tenDayDu,
    soQue: queGoc.so,
    daiY: queGoc.daiY,
    queTuHan: queTuGoc.queTuHan,
    queTu: queTuGoc.queTu,
    daiTuongHan: queTuGoc.daiTuongHan,
    daiTuong: queTuGoc.daiTuong,
    dongHaoTuHan: haoDong.han,
    dongHaoTu: haoDong.viet,
    dongHaoLabel: haoDong.label,
    dongTieuTuongHan: haoDong.tieuTuong ?? '',
    dongTieuTuong: haoDong.tieuTuongViet ?? '',
    thoanHan: thoanGoc.han,
    thoan: thoanGoc.viet,
    bienThoanHan: thoanBien.han,
    bienThoan: thoanBien.viet,
    bienTen: queBien.tenDayDu,
    bienSo: queBien.so,
    the: { ten: the.ten, hanh: the.hanh },
    dung: { ten: dung.ten, hanh: dung.hanh },
    nhanTheDung,
    congThuc: `Chi số năm xem (${chiNamXem}) + số tháng gốc (${mNum}) + số ngày gốc (${dayNum}) → thượng quái; + số giờ gốc (${hourNum}) → hạ quái & hào động. Cùng số, cùng quẻ — không ngẫu nhiên.`,
  };

  // ---- Bốn phương diện (sinh từ dữ kiện) ----
  const listTen = (ds: ThangBaoCao[]) => ds.map((t) => `tháng ${t.can} ${t.chi} (${t.batDau}–${t.ketThuc})`).join(', ');
  const phongDienSrc = P.phongDien as unknown as Record<string, Record<string, string>>;
  const phongDien = ['suNghiep', 'taiChinh', 'tinhCamGiaDao', 'sucKhoe'].map((key) => {
    const t = phongDienSrc[key];
    const fill = (s: string) =>
      s.replaceAll('{thangVuong}', listTen(topVuong)).replaceAll('{thangXau}', listTen(topXau)).replaceAll('{dung}', dungHanh);
    return {
      ten: key === 'suNghiep' ? 'Sự nghiệp' : key === 'taiChinh' ? 'Tài chính' : key === 'tinhCamGiaDao' ? 'Tình cảm – Gia đạo' : 'Sức khỏe',
      coHoi: [fill(t.coHoi)],
      ruiRo: [fill(t.ruiRo)],
      hanhDong: [fill(t.hanhDong)],
    };
  });

  // ---- Sáu luật ----
  const luat = [
    `Dụng thần ${dungHanh} — cả năm ưu tiên môi trường, việc và mảng mang hành ${dungHanh}.`,
    `Cửa sổ vàng: ${listTen(topVuong)} — ký kết và khởi động lớn.`,
    `Vùng đỏ: ${listTen(topXau)} — phòng thủ, không ký dưới áp lực.`,
    `Quy tắc 24 giờ với tin nhắn nóng trong tháng xung/hại.`,
    `Quỹ dự phòng trước vùng đỏ; giao dịch lớn chỉ trong cửa sổ vàng.`,
    `Quẻ năm ${queGoc.tenDayDu} (${dongHao === 6 ? 'thượng' : dongHao === 1 ? 'sơ' : `${dongHao}`} hào động): ${queGoc.daiY}`,
  ];

  return {
    nam,
    namCanChi: `${namT.can} ${namT.chi}`,
    thang12,
    topVuong,
    topXau,
    toHopNam,
    lucNguHanh,
    phongDien,
    que,
    thaiTue: { chiNamSinh: chart.tuTru.nien.chi, chiNamXem: namT.chi, ...thaiTueLuuNien(chart.tuTru.nien.chi, namT.chi) },
    luat,
    quyUoc: [
      'Mười hai tháng tính theo TIẾT KHÍ (Lập Xuân mở năm), cửa sổ xấp xỉ theo giờ Việt Nam (+7).',
      'Vòng Thái Tuế: 12 sao tính từ chi TUỔI (bảng 19 nguồn Việt; 6/12 vị trí được 《三命通會》 xác nhận); ý nghĩa từng sao là diễn giải tham khảo.',
      'Chấm tháng là HEURISTIC tự động (tài liệu thuật toán §12) — tham khảo nhanh, không thay bài luận tay.',
      'Quẻ năm dùng biến thể Mai Hoa mệnh–vận: cùng lá số + cùng năm xem → cùng quẻ, không ngẫu nhiên.',
    ],
  };
}
