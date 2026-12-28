/**
 * LUẬN VẬN THÁNG của một năm xem (đợt 10) — máy thực thi quy tắc trong data/rules/van-thang-luan.json.
 *
 * Năm xem chia 12 tháng theo 12 TIẾT (Lập Xuân(nam) → … → Tiểu Hàn(nam+1), cùng nguồn tiết khí engine đã dùng —
 * lunar-typescript, mốc UTC+8): tháng 1 = Dần mở bằng Lập Xuân, tháng 12 = Sửu mở bằng Tiểu Hàn; can tháng theo
 * ngũ hổ tốc từ can năm xem (ngu-ho-don.json). Trụ tháng của năm xem là trụ thứ 5 tạm thời; các quy tắc MƯỢN
 * nguyên văn cổ thư nói về VẬN áp cho THÁNG (loai:heuristic), hai quy tắc data tái dùng bảng đợt 5.
 * Mọi hàm đều thuần — không phụ thuộc thời điểm chạy.
 */
import { Solar } from 'lunar-typescript';
import type { Chart, ToneVanNam } from './types';
import {
  CAN,
  CHI,
  BANG_LUC_HOP,
  BANG_NGU_HO_DON,
  BANG_TAM_HOP,
  HAN_VIET,
  NGU_HO_DON_RULES,
  Y_NGHIA_THAP_THAN,
  tietKhiToViet,
} from './rules';
import { canNguHanh, chiNguHanh } from './can-chi';
import { thapThanCuaCan } from './thap-than';
import { dungThanQuanHe, quanHeChi } from './luan-giai-van-nam';
import vanThangLuanJson from '../../data/rules/van-thang-luan.json';

// ==================== DỮ LIỆU (data/rules/van-thang-luan.json — engine chỉ đọc) ====================

interface QuyTacVanThang {
  id: string;
  ten: string;
  loai: 'data' | 'heuristic';
  tone: ToneVanNam;
  coThu: string[];
  chuDe: string;
  params: string[];
  vanBan: string;
  /** Chỉ jcFengShaThang: bảng can vượng 12 tháng (正月…十二月) chép nguyên văn từ 三命通會 卷三 */
  bang?: Record<string, string>;
  ghiChu?: string;
}

export interface VanThangLuanData {
  source: string;
  methodFlag: string;
  quyUoc: string[];
  coThu: Record<
    string,
    { ten: string; nguon: string; dong: string; trich: string; dich: string; file: string; sha256: string }
  >;
  quyTac: QuyTacVanThang[];
  /** file raw (tương đối docs/tham-khao/) → sha256 — do generator ghi */
  nguon: Record<string, string>;
}

/** Object data nguyên bản (coThu + quyTac) — để UI hiện nguyên văn/dịch */
export const VAN_THANG_LUAN = vanThangLuanJson as unknown as VanThangLuanData;

// ==================== HÀM PHÁT ĐOẠN ====================

/** Thay MỌI `{tham}` trong chuDe/vanBan của quy tắc `kieu`; thiếu hoặc thừa placeholder → throw (không bỏ lặng lẽ) */
function phat(kieu: string, tham: Record<string, string | number>): DoanVanThang {
  const quyTac = VAN_THANG_LUAN.quyTac.find((q) => q.id === kieu);
  if (!quyTac) {
    throw new Error(
      `Không tìm thấy quy tắc "${kieu}" trong van-thang-luan.json (đã có: ${VAN_THANG_LUAN.quyTac.map((q) => q.id).join(', ')})`
    );
  }
  // engine chỉ dùng tham số trong danh sách `params` của quy tắc — phần dư bị bỏ qua, không điền vào mẫu
  const thamDung: Record<string, string | number> = {};
  for (const [p, giaTri] of Object.entries(tham)) {
    if (quyTac.params.includes(p)) thamDung[p] = giaTri;
  }
  const dien = (mau: string, tenMau: string): string => {
    const conThieu = [
      ...new Set([...mau.matchAll(/\{([a-zA-Z0-9]+)\}/g)].map((m) => m[1])),
    ].filter((p) => !(p in thamDung));
    if (conThieu.length) {
      throw new Error(
        `Quy tắc "${kieu}" (${quyTac.ten}) — ${tenMau} thiếu tham số: ${conThieu.join(', ')}`
      );
    }
    const kq = mau.replace(/\{([a-zA-Z0-9]+)\}/g, (_, p) => String(thamDung[p]));
    if (kq.includes('{') || kq.includes('}')) {
      throw new Error(`Quy tắc "${kieu}" — ${tenMau} còn sót placeholder {…} sau khi điền: ${kq}`);
    }
    return kq;
  };
  return {
    chuDe: dien(quyTac.chuDe, 'chuDe'),
    vanBan: dien(quyTac.vanBan, 'vanBan'),
    ruleId: `van-thang-luan/${kieu}`,
    loai: quyTac.loai,
    tone: quyTac.tone,
    coThu: quyTac.coThu,
  };
}

// ==================== HẰNG SỐ CƠ SỞ ====================

/** 12 TIẾT mở tháng, đúng thứ tự Lập Xuân → Tiểu Hàn (không lấy 中氣) — khớp tietKhaiThang của ngu-ho-don.json */
const CAK_TIET_MO_THANG = [
  'Lập Xuân',
  'Kinh Trập',
  'Thanh Minh',
  'Lập Hạ',
  'Mang Chủng',
  'Tiểu Thử',
  'Lập Thu',
  'Bạch Lộ',
  'Hàn Lộ',
  'Lập Đông',
  'Đại Tuyết',
  'Tiểu Hàn',
];

/** Khóa bảng bang của jcFengShaThang theo tháng 1..12 (nguyên văn 三命通會 卷三) */
const KHOA_BANG_FENG = ['正月', '二月', '三月', '四月', '五月', '六月', '七月', '八月', '九月', '十月', '十一月', '十二月'];

const GHI_CHU_TIET_KHI =
  'Ranh giới các tháng lấy từ 12 tiết khí (Lập Xuân → Tiểu Hàn) do lunar-typescript tính, mốc theo khung UTC+8 — ' +
  'không khẳng định phút chính xác của từng tiết; thời điểm sát ranh giới tiết cần kiểm chứng thêm trước khi ' +
  'kết luận trụ tháng của tháng ấy.';

const TEN_QUAN_HE_DUNG_THAN: Record<ReturnType<typeof dungThanQuanHe>, string> = {
  tro: 'sinh, trợ cho',
  khacDung: 'khắc vào',
  biDungKhac: 'bị dụng thần khắc',
  trungTinh: 'trung tính với',
};

/** Can chi của năm theo chu kỳ 60 (cùng phép luan-giai-van-nam.ts) */
function canChiCuaNam(nam: number): { can: string; chi: string; canChi: string } {
  const iCan = (((nam - 4) % 10) + 10) % 10;
  const iChi = (((nam - 4) % 12) + 12) % 12;
  return { can: CAN[iCan], chi: CHI[iChi], canChi: `${CAN[iCan]} ${CHI[iChi]}` };
}

/** Ngày trước (ISO yyyy-mm-dd) — denNgay của tháng = NGÀY TRƯỚC tiết kế tiếp */
function luiMotNgay(iso: string): string {
  const [y, m, d] = iso.split('-').map(Number);
  return new Date(Date.UTC(y, m - 1, d) - 86_400_000).toISOString().slice(0, 10);
}

/**
 * 13 mốc tiết của năm xem `nam`: 12 tiết mở tháng (Lập Xuân(nam) → … → Tiểu Hàn(nam+1)) + Lập Xuân(nam+1)
 * làm mốc ĐÓNG tháng 12. Bảng tiết khí của một probe giữa năm `nam` chứa đủ cả 13 mốc (không phụ thuộc
 * thời điểm chạy): khóa Hán giản thể hoặc mã pinyin (XIAO_HAN, LI_CHUN…) — tietKhiToViet nhận cả hai.
 */
function lapRanhGioiThang(nam: number): Array<{ tenTiet: string; ngay: string }> {
  const bang = Solar.fromYmd(nam, 6, 15).getLunar().getJieQiTable();
  const tim = (tenTiet: string, namTiet: number): string => {
    const o = Object.entries(bang).find(([key, s]) => tietKhiToViet(key) === tenTiet && s.getYear() === namTiet);
    if (!o) throw new Error(`Không tìm thấy tiết "${tenTiet}" năm ${namTiet} trong bảng tiết khí probe năm ${nam}`);
    return o[1].toYmd();
  };
  const mo = CAK_TIET_MO_THANG.map((tenTiet, i) => ({ tenTiet, ngay: tim(tenTiet, i < 11 ? nam : nam + 1) }));
  return [...mo, { tenTiet: 'Lập Xuân', ngay: tim('Lập Xuân', nam + 1) }];
}

/** Lục hợp hóa của cặp chi a–b (bảng tuong-tac-chi.json) */
function lucHopHoa(a: string, b: string): string | null {
  const hop = BANG_LUC_HOP.find(({ cap: cp }) => (cp[0] === a && cp[1] === b) || (cp[1] === a && cp[0] === b));
  return hop ? hop.hoa : null;
}

// ==================== XÂY LUẬN 12 THÁNG CỦA NĂM XEM ====================

export interface DoanVanThang {
  chuDe: string;
  vanBan: string;
  ruleId: string;
  loai: 'data' | 'heuristic';
  tone: ToneVanNam;
  coThu: string[];
}

export interface ThangEntry {
  /** 1..12 */
  thang: number;
  /** Trụ tháng (vd 'Bính Dần') — tháng 1 = Dần … tháng 12 = Sửu */
  canChi: string;
  /** Ranh giới TIẾT mở tháng (ISO yyyy-mm-dd) */
  tuNgay: string;
  /** NGÀY TRƯỚC tiết kế tiếp (ISO yyyy-mm-dd) */
  denNgay: string;
  /** Tên tiết mở tháng (vd 'Lập Xuân') */
  tenTietDau: string;
  doan: DoanVanThang[];
}

export interface VanThangKetQua {
  nam: number;
  namCanChi: string;
  ghiChuTietKhi: string;
  thang: ThangEntry[];
}

export function buildLuanVanThang(chart: Chart, nam: number): VanThangKetQua {
  const nhatCan = chart.tuTru.nhat.can;
  const { can: canNam, chi: chiNam, canChi: canChiNam } = canChiCuaNam(nam);
  const hanhDungThan = chart.dungThan.dungThan;
  const ranh = lapRanhGioiThang(nam);

  // can tháng theo ngũ hổ tốc: can mở tháng Dần của năm can `canNam`
  const canMoDau = BANG_NGU_HO_DON[canNam];
  if (!canMoDau) throw new Error(`Ngũ hổ độn không có can năm ${canNam}`);
  const iCanMoDau = CAN.indexOf(canMoDau);
  if (iCanMoDau < 0) throw new Error(`Can mở tháng "${canMoDau}" không có trong danh sách can`);

  const thang: ThangEntry[] = [];
  for (let k = 1; k <= 12; k++) {
    const chiThang = CHI[(k + 1) % 12];
    const canThang = CAN[(iCanMoDau + k - 1) % 10];
    const canChi = `${canThang} ${chiThang}`;
    const tenTietDau = ranh[k - 1].tenTiet;
    // tự kiểm lộ trình: tiết mở tháng phải khớp bảng tiết khai tháng của ngũ hổ độn (Dần: Lập Xuân … Sửu: Tiểu Hàn)
    const tietKhai = (NGU_HO_DON_RULES.tietKhaiThang as Record<string, string>)[chiThang];
    if (tietKhai !== tenTietDau) {
      throw new Error(`Tháng ${k} (${chiThang}) mở bằng tiết "${tenTietDau}" — lệch bảng tietKhaiThang (${tietKhai})`);
    }
    const chung: Record<string, string | number> = {
      thang: k,
      canChi,
      canThang,
      chiThang,
      tenTietDau,
      chiNam,
      canChiNam,
    };
    const doan: DoanVanThang[] = [];

    // 1. thangTamHopNam — chi tháng cùng bộ tam hợp (tam hợp chính) với chi năm xem // 8529, 8297
    const boTamHop = chiThang !== chiNam ? BANG_TAM_HOP.find((b) => b.bo.includes(chiThang) && b.bo.includes(chiNam)) : undefined;
    if (boTamHop) {
      doan.push(
        phat('thangTamHopNam', {
          ...chung,
          boTamHop: boTamHop.bo.join(', '),
          hoaTamHop: boTamHop.hoa,
        })
      );
    }

    // 2. thangHoaNam — chi tháng lục hợp chi năm xem // 5510
    if (quanHeChi(chiThang, chiNam) === 'lucHop') {
      doan.push(
        phat('thangHoaNam', { ...chung, hoaLucHop: lucHopHoa(chiThang, chiNam) ?? '' })
      );
    }

    // 3. thangXungNam — chi tháng xung chi năm xem // 8529, 8297
    if (quanHeChi(chiThang, chiNam) === 'lucXung') {
      doan.push(phat('thangXungNam', chung));
    }

    // 4. thangTrungThangSinh — chi tháng xem TRÙNG chi trụ tháng sinh // 8413, 8295
    const chiThangSinh = chart.tuTru.nguyet.chi;
    if (chiThang === chiThangSinh) {
      doan.push(phat('thangTrungThangSinh', { ...chung, chiThangSinh }));
    }

    // 5. thangXungThangSinh — chi tháng xem XUNG chi trụ tháng sinh // 634, q10-10, q10-11
    if (quanHeChi(chiThang, chiThangSinh) === 'lucXung') {
      doan.push(phat('thangXungThangSinh', { ...chung, chiThangSinh }));
    }

    // 6. thangXungNgaySinh — chi tháng xem xung chi trụ ngày sinh // 634, 5893
    const chiNgaySinh = chart.tuTru.nhat.chi;
    if (quanHeChi(chiThang, chiNgaySinh) === 'lucXung') {
      doan.push(phat('thangXungNgaySinh', { ...chung, chiNgaySinh }));
    }

    // 7. jcFengShaThang — can ngày hoặc can giờ gốc trùng can vượng của tháng (bảng 戟鋒煞) // 1001-1004
    const feng = VAN_THANG_LUAN.quyTac.find((q) => q.id === 'jcFengShaThang');
    const vuongCanHan = feng?.bang?.[KHOA_BANG_FENG[k - 1]];
    if (!vuongCanHan) throw new Error(`Bảng Giác Phong sát thiếu tháng ${k} (${KHOA_BANG_FENG[k - 1]})`);
    // bảng chép chữ Hán (甲乙…) — quy về tên Việt của engine để so với can ngày/giờ; giá trị không phải can
    // (tháng 12 bảng ghi 巳 — chữ chi) thì không can nào trùng
    const vuongCanViet = HAN_VIET[vuongCanHan];
    if (!vuongCanViet) throw new Error(`Không nhận diện được can vượng "${vuongCanHan}" của tháng ${k}`);
    const viTriGap: string[] = [];
    if (nhatCan === vuongCanViet) viTriGap.push(`can ngày (${nhatCan})`);
    if (chart.tuTru.thoi.can === vuongCanViet) viTriGap.push(`can giờ (${chart.tuTru.thoi.can})`);
    if (viTriGap.length) {
      doan.push(phat('jcFengShaThang', { ...chung, vuongCan: vuongCanHan, viTriGap: viTriGap.join(' và ') }));
    }

    // 8. thapThangThang — thập thần của can tháng so với nhật can (luôn phát) // data đợt 5
    const thapThan = thapThanCuaCan(nhatCan, canThang);
    doan.push(
      phat('thapThangThang', {
        ...chung,
        nhatCan,
        thapThan,
        // câu luật tự kết thúc bằng dấu chấm — bỏ dấu của ý nghĩa gốc
        yNghia: Y_NGHIA_THAP_THAN[thapThan].replace(/[.!?]+$/, ''),
      })
    );

    // 9. dungThanThang — hành can/chi tháng so với dụng thần (luôn phát) // data đợt 5
    const hanhCan = canNguHanh(canThang);
    const hanhChi = chiNguHanh(chiThang);
    doan.push(
      phat('dungThanThang', {
        ...chung,
        dungThan: hanhDungThan,
        hanh: hanhCan,
        quanHe: TEN_QUAN_HE_DUNG_THAN[dungThanQuanHe(hanhCan, hanhDungThan)],
        hanhChi,
        quanHeChi: TEN_QUAN_HE_DUNG_THAN[dungThanQuanHe(hanhChi, hanhDungThan)],
      })
    );

    thang.push({
      thang: k,
      canChi,
      tuNgay: ranh[k - 1].ngay,
      denNgay: luiMotNgay(ranh[k].ngay),
      tenTietDau,
      doan,
    });
  }

  return { nam, namCanChi: canChiNam, ghiChuTietKhi: GHI_CHU_TIET_KHI, thang };
}
