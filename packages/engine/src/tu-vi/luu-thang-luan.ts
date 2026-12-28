/**
 * LUẬN LƯU THÁNG (流月) Tử Vi — luận TỪNG THÁNG của một NĂM XEM: 12 phần tử, mỗi phần tử gồm chi cung lưu tháng
 * (đúng cơ chế Đấu quân hiện có — `luuNienTuVi(lsv, nam, tuyChinh).luuThang`, tháng nhuận theo đúng chế độ
 * `thangNhuan` đã áp khi lập lá số), tên cung gốc của chi đó (THU_TU_12_CUNG của lá), sao chính tinh + độ sáng
 * tại cung lá ấy, can tháng theo NGŨ HỔ ĐỘN, lưu tứ hóa theo can tháng và tối đa 3 đoạn tham khảo đợt 7.
 *
 * canThang — nguồn 五虎遁, áp dụng lưu tháng theo lệ phổ biến, đối chiếu iztro: tháng Giêng mang can mở đầu của
 * bảng ngũ hổ độn theo can NĂM XEM (Giáp/Kỷ→Bính Dần, Ất/Canh→Mậu Dần, Bính/Tân→Canh Dần, Đinh/Nhâm→Nhâm Dần,
 * Mậu/Quý→Giáp Dần — khẩu quyết đã có trong data/rules/ngu-ho-don.json, đọc qua import JSON), mỗi tháng sau tiến
 * một can. Đây là quy ước của hệ Tử Bình (ranh giới tháng theo tiết khí) áp cho lưu tháng; iztro cũng lấy can lưu
 * tháng bằng FIVE_TIGER[can năm] + số tháng âm lịch (horoscopeDivide 'normal') nên lưu tứ hóa hai bên khớp nhau.
 *
 * thamKhao — nhóm luận THEO CUNG của đợt 7 ("Sao ở chi (mọi cung)" — 十二宫诸星得地富贵论 / 失陷贫贱论 trong
 * data/tu-vi/luan-giai-dot7.json): đoạn được lấy khi một vế của nó nêu đúng địa chi của cung lưu tháng VÀ trong
 * các sao vế ấy có ít nhất một sao CHÍNH TINH đang đứng ở cung ấy (cùng luật đọc `saoOChi` của engine đợt 7);
 * chuDe điền vào mẫu `mauChuDe.saoOChi` có sẵn của data, vanBan = bản dịch (`dich`) của data — engine KHÔNG tự
 * chế câu chữ, KHÔNG sửa nội dung. Tối đa 3 đoạn đầu khớp theo thứ tự khai báo của data; không thấy thì rỗng.
 *
 * Mọi hàm thuần — không dùng Date, không đọc file lúc chạy; chạy lại trên cùng đầu vào cho cùng kết quả.
 */
import dot7Json from '../../data/tu-vi/luan-giai-dot7.json';
import nguHoDonJson from '../../data/rules/ngu-ho-don.json';
import { canIndex } from '../engine/can-chi';
import { CAN } from '../engine/rules';
import { luuNienTuVi, luuTuHoaCuaCan } from './luu-nien';
import type { LaSoTuVi, LoaiHoa, TuyChinhTuVi } from './types';

// ── data (engine chỉ đọc) ──

/** Bảng ngũ hổ độn (data/rules/ngu-ho-don.json): can năm → can của tháng Dần */
const NGU_HO_DON = nguHoDonJson as unknown as { nguHoDon: Record<string, string>; tietKhaiThang: Record<string, string> };

/** Một vế câu luật đợt 7 đã được generator phân tích (khoá sao/chi là chữ Hán của 《全書》) */
interface VeDot7 {
  nguyenVan: string;
  sao: string[];
  chi: string[];
}

interface DoanDot7 {
  nhom: string;
  tenMucViet: string;
  dich: string;
  phanTich: { ve?: VeDot7[] };
}

interface DataDot7 {
  anhXaSao: Record<string, string[]>;
  anhXaChi: Record<string, string>;
  mauChuDe: Record<string, string>;
  doan: Record<string, DoanDot7>;
}

const DOT7 = dot7Json as unknown as DataDot7;
/** Nhóm đợt 7 luận theo cung: vế nêu đúng chi của cung VÀ có sao của cung ấy được nhắc → áp tại cung đó */
const NHOM_DOT7_THEO_CUNG = 'G.menhSaoChi';
/** Mẫu chuDe của data ứng với nhóm "Sao ở chi (mọi cung)" (luan-giai-dot7.json → mauChuDe.saoOChi) */
const MAU_SAO_O_CHI = 'saoOChi';
const SO_DOAN_THAM_KHAO_TOI_DA = 3;

// ── kết quả ──

export interface ThangLuan {
  thang: number; // 1..12 (lưu tháng hiệu dụng như ketQua.luuThang)
  chi: string; // chi cung lưu tháng
  cungGoc: string; // tên cung gốc của chi đó (vd. 'Tài Bạch') — THU_TU_12_CUNG của lá (tenCung cung lá tại chi)
  saoChinh: Array<{ ten: string; doSang?: string }>; // sao chính tinh tại chi đó (doSang chỉ có khi sao có trong bảng cổ thư)
  hoaThang: Array<{ tenSao: string; loai: LoaiHoa }>; // lưu tứ hóa THEO CAN THÁNG (cùng bảng tứ hóa của lá số)
  canThang: string; // can của tháng (ngũ hổ độn từ can năm xem)
  thamKhao?: Array<{ id: string; chuDe: string; vanBan: string }>; // tối đa 3 đoạn đợt 7 của sao chính TẠI cungGoc đó
}

/** Đoạn tham khảo đợt 7 khớp một cung lưu tháng: cùng luật đọc `saoOChi` của engine đợt 7 — chỉ các vế
 * nêu đích danh chi của cung, và sao được nhắc trùng với sao CHÍNH TINH đang đứng ở cung ấy mới tính. */
function thamKhaoDot7(chi: string, tenCung: string, saoChinh: string[]): NonNullable<ThangLuan['thamKhao']> {
  const chiHan = DOT7.anhXaChi[chi];
  if (!chiHan) throw new Error(`Data đợt 7: thiếu ánh xạ chi "${chi}"`);
  const mau = DOT7.mauChuDe[MAU_SAO_O_CHI];
  if (!mau) throw new Error(`Data đợt 7: thiếu mẫu chuDe "${MAU_SAO_O_CHI}"`);
  const kq: NonNullable<ThangLuan['thamKhao']> = [];
  for (const [id, d] of Object.entries(DOT7.doan)) {
    if (kq.length >= SO_DOAN_THAM_KHAO_TOI_DA) break;
    if (d.nhom !== NHOM_DOT7_THEO_CUNG) continue;
    const saoKhop = new Set<string>();
    for (const v of d.phanTich.ve ?? []) {
      if (v.sao.length === 0 || v.chi.length === 0 || !v.chi.includes(chiHan)) continue;
      for (const khoa of v.sao) for (const ten of DOT7.anhXaSao[khoa] ?? []) {
        if (saoChinh.includes(ten)) saoKhop.add(ten);
      }
    }
    if (saoKhop.size === 0) continue;
    const chuDe = mau
      .replaceAll('{sao}', [...saoKhop].join(', '))
      .replaceAll('{chi}', chi)
      .replaceAll('{cung}', tenCung)
      .replaceAll('{muc}', d.tenMucViet);
    if (chuDe.includes('{') || chuDe.includes('}')) throw new Error(`Mẫu chuDe "${MAU_SAO_O_CHI}" còn sót placeholder sau khi điền: ${chuDe}`);
    kq.push({ id, chuDe, vanBan: d.dich });
  }
  return kq;
}

/**
 * Luận 12 lưu tháng của năm xem `nam` trên lá số `lsv`. Tùy chọn `tuyChinh.luuThang` đổi cách khởi Đấu quân
 * (mặc định: cổ thư); chế độ tháng nhuận thuộc về lá số (`lsv.thangNhuan`) — đã áp khi `buildLaSoTuVi`.
 * Năm xem theo cách tính tiểu hạn mà chưa có tiểu hạn (năm xem trước năm sinh) → ném lỗi thay vì trả thiếu tháng.
 */
export function luanLuuThangTuVi(lsv: LaSoTuVi, nam: number, tuyChinh: Pick<TuyChinhTuVi, 'luuThang'> = {}): ThangLuan[] {
  const ln = luuNienTuVi(lsv, nam, tuyChinh);
  if (ln.luuThang.length !== 12) {
    throw new Error(`Lưu tháng năm ${nam} không tính được (cách "${tuyChinh.luuThang ?? 'mặc định'}" cần tiểu hạn mà năm xem chưa có) — cần đủ 12 tháng`);
  }
  const canNamXem = ln.namCanChi.split(' ')[0]!;
  const canDauThang = NGU_HO_DON.nguHoDon[canNamXem]; // ngũ hổ độn: can của tháng Dần (tháng Giêng)
  if (!canDauThang) throw new Error(`Ngũ hổ độn: bảng không có can năm ${canNamXem}`);
  return ln.luuThang.map((lt, k) => {
    const cung = lsv.cung12.find((c) => c.chi === lt.chi);
    if (!cung) throw new Error(`Lá số không có cung ${lt.chi}`);
    const canThang = CAN[(canIndex(canDauThang) + k) % 10]!; // tháng Giêng = can mở đầu, tháng sau tiến một can
    return {
      thang: lt.thang,
      chi: lt.chi,
      cungGoc: cung.tenCung, // tên cung theo THU_TU_12_CUNG của lá tại chi lưu tháng
      saoChinh: cung.sao.map((ten) => {
        const doSang = cung.saoTatCa.find((s) => s.ten === ten)?.doSang; // bỏ qua khi sao không có trong bảng độ sáng
        return doSang ? { ten, doSang } : { ten };
      }),
      hoaThang: Object.entries(luuTuHoaCuaCan(canThang)).map(([tenSao, loai]) => ({ tenSao, loai })),
      canThang,
      thamKhao: thamKhaoDot7(lt.chi, cung.tenCung, cung.sao),
    };
  });
}
