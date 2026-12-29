import type { ChartInput, Gender } from '../engine/types';

/** Nhóm sao của lá số Tử Vi */
export type NhomSao = 'chính tinh' | 'phụ tinh' | 'lục sát' | 'tạp quỹ' | 'lộc-quyền-khoa-kỵ' | 'vòng-12-cung';

export type Chieu = 'thuận' | 'nghịch';

/** Chiều an sao phụ thuộc dương nam–âm nữ hay âm nam–dương nữ */
export interface ChieuAmDuong {
  duongNamAmNu: Chieu;
  amNamDuongNu: Chieu;
}

/** Cách an sao — mỗi giá trị ứng một module trong src/tu-vi/ */
export type AnTheo =
  | 'cục'
  | 'chòm sao'
  | 'giờ'
  | 'tháng'
  | 'can năm'
  | 'chi năm'
  | 'chi năm + giờ'
  | 'ngày'
  | 'theo sao khác'
  | 'cung cố định'
  | 'cung Mệnh/Thân'
  | 'tuần năm'
  | 'đẩu quân'
  | 'vòng';

export type LoaiHoa = 'Lộc' | 'Quyền' | 'Khoa' | 'Kỵ';

/** Mã 7 mức độ sáng của cổ thư 《紫微斗數全書》: 庙/旺/得地/利益/平和/不得地/落陷 */
export type MaDoSang = 'miao' | 'wang' | 'de' | 'li' | 'ping' | 'bu' | 'xian';

/** Chi dùng để tra Mệnh chủ: chi năm sinh (Toàn Tập QNB, truyền thống Việt) hay chi cung Mệnh (cổ thư Toàn Thư) */
export type KieuMenhChu = 'chi năm sinh' | 'chi cung Mệnh';

/** Cách tính lưu tháng (流月): Đấu quân cổ thư (mặc định) hay 3 cách khởi tháng Giêng từ cung tiểu hạn của Chương 9 (hocvienlyso) */
export type KieuLuuThang = 'dau-quan' | 'tieu-han-nguoc' | 'tieu-han-thuan' | 'tieu-han';

/** Tùy chọn dạng công tắc của lá số: sao mang `canTuyChinh` chỉ được an khi tùy chọn cùng tên được bật */
export type KieuSaoTuyChinh = 'trietLoKongVong';

/** Một sao trong data (đã kiểm tra cấu trúc khi nạp) */
export interface Sao {
  ten: string;
  tenHan?: string;
  tenKhac?: string[];
  /** Tên tiếng Việt mà iztro dùng nếu khác engine (bảng map tên ở test) */
  tenIztroVi?: string;
  nhom: NhomSao;
  anTheo: AnTheo;
  /** Chi khởi (hoặc "chi năm") */
  khoi?: string;
  chieu?: Chieu;
  chieuAmDuong?: ChieuAmDuong;
  /** Sao hoặc cung làm gốc */
  khoiTu?: string;
  /** Số cung tính từ sao gốc, âm = nghịch */
  cach?: number;
  /** Dịch thêm sau khi đếm (ngày) */
  lech?: number;
  latGuongQua?: string;
  /** Bảng tra can/chi/tháng → chi (nhiều chi cách nhau bởi dấu cách) hoặc → tên sao (tứ hóa) */
  ma?: Record<string, string>;
  /** Bảng tra nhóm chi (tam hợp hoặc 3 chi kề nhau) → chi */
  maNhomChi?: Record<string, string>;
  congThuc?: string;
  bangDoiChieu?: Record<string, string>;
  viDu?: unknown[];
  khoQuyet: string | null;
  nguonGiaoTrinh: string | null;
  nguonIztro: string | null;
  ghiChu: string;
  /** Sao tùy chọn: tên tùy chọn (trong TuyChinhTuVi) phải bật thì mới được an */
  canTuyChinh?: KieuSaoTuyChinh;
}

export interface SaoCuaVong extends Sao {
  vong: string;
  thuTu: number;
}

export interface Vong {
  ten: string;
  anTheo: 'theo cục' | 'theo sao khác' | 'chi năm';
  khoiTu?: string;
  maCuc?: Record<string, string>;
  maNhomChi?: Record<string, string>;
  chieu?: Chieu;
  chieuAmDuong?: ChieuAmDuong;
  khoQuyet: string | null;
  nguonGiaoTrinh: string | null;
  nguonIztro: string | null;
  ghiChu: string;
  sao: SaoCuaVong[];
}

/** Ba cách xử lý tháng nhuận cho người sinh tháng nhuận — nguồn từng cách ở thang-nhuan.json */
export type CheDoThangNhuan = 'theo-so-thang' | 'nua-thang' | 'thang-sau';

export interface ThongTinCheDoThangNhuan {
  ten: string;
  moTa: string;
  nguon: string;
  /** Thiết lập iztro cho cùng cách; null = iztro không có cách này */
  iztro: { fixLeap: boolean } | null;
}

/** Tùy chọn bổ sung của lá số Tử Vi (mọi trường đều có mặc định trong data) */
export interface TuyChinhTuVi {
  thangNhuan?: CheDoThangNhuan;
  menhChuTheo?: KieuMenhChu;
  /** Bật thì an thêm Triệt Lộ + Không Vong (截路空亡 cổ thư, theo can năm) — mặc định tắt vì engine đã an Triệt Không theo tháng (Bài 15) */
  trietLoKongVong?: boolean;
  /** Cách tính lưu tháng của lưu niên (mặc định: dau-quan — cổ thư) */
  luuThang?: KieuLuuThang;
}

/** Dữ kiện đầu vào chung cho mọi module an sao */
export interface BoiCanhAnSao {
  /** Giờ sinh 0..11, Tý = 0 */
  iGio: number;
  /** Tháng âm hiệu dụng 1..12 (đã áp quy ước tháng nhuận) */
  thang: number;
  /** Ngày âm 1..30 */
  ngay: number;
  canNam: string;
  chiNam: string;
  /** Số cục 2..6 */
  cuc: number;
  menhChi: string;
  thanChi: string;
  gioiTinh: Gender;
  /** Dương nam hoặc âm nữ (đi thuận); còn lại nghịch */
  duongNamAmNu: boolean;
}

export interface KetQuaAnSao {
  /** Tên sao → chi (1 chi, hoặc 2 chi với Tuần/Triệt) */
  viTri: Map<string, string[]>;
  /** Tên sao bị hóa → loại hóa */
  hoa: Map<string, LoaiHoa>;
  /** Các vòng 12 cung: tên vòng → bản đồ tên sao → chi */
  vong: Map<string, Map<string, string>>;
}

export interface SaoTatCa {
  ten: string;
  tenHan?: string;
  nhom: NhomSao;
  hoa?: LoaiHoa;
  /** Tên mức độ sáng tại cung này (Miếu/Vượng/Đắc/Lợi/Bình/Bất/Hãm) — chỉ sao có trong bảng cổ thư */
  doSang?: string;
}

/** Mệnh chủ / Thân chủ của lá số (cổ thư 安命主 / 安身主) */
export interface ChuSao {
  ten: string;
  theo: KieuMenhChu;
  chiTra: string;
  /** Chi của (các) sao mang tên này trong lá số; "Hỏa Linh" của Thân chủ = Hỏa Tinh + Linh Tinh */
  viTri: string[];
  /** Cách tra còn lại của Mệnh chủ (Thân chủ luôn theo chi năm sinh) */
  phuongAnKhac?: { theo: KieuMenhChu; ten: string; chiTra: string };
  nguon: string;
}

/** Tên sao của 4 vòng 12 cung đứng tại một cung */
export interface VongCung {
  truongSinh: string;
  bacSi: string;
  thaiTue: string;
  tuongTinh: string;
}

export interface CungTuVi {
  tenCung: string;
  chi: string;
  can: string;
  /** 14 chính tinh đứng tại cung */
  sao: string[];
  /** 12 phụ tinh của bản MVP + nhãn "sao hóa X" — giữ nguyên nội dung để không vỡ code đang dùng */
  phuTinh: string[];
  /** true nếu là cung đang cư Thân */
  cuThan: boolean;
  /** Toàn bộ sao tại cung: chính tinh, phụ tinh, lục sát, tạp quỹ và 4 vòng 12 cung */
  saoTatCa: SaoTatCa[];
  vong: VongCung;
  /** Cung hạn 10 năm ứng với cung này */
  daiHan: DaiHan;
}

export interface ThongTinThangNhuan {
  /** Số tháng âm lịch (dương tính, kể cả tháng nhuận) */
  thangAm: number;
  laThangNhuan: boolean;
  /** Tháng dùng để an Mệnh/Thân và các sao an theo tháng */
  thangHieuDung: number;
  cheDo: CheDoThangNhuan;
  /** Các chế độ có thể chọn (nhãn lấy từ thang-nhuan.json) — để giao diện dựng ô chọn */
  cacCheDo: Array<{ kieu: CheDoThangNhuan; ten: string }>;
}

export interface LaSoTuVi {
  loai: 'tu-vi';
  input: ChartInput & { ngayDuong: string; ngayAm: string };
  /** Đợt 13 — giờ ĐÃ chuẩn hóa về +7 (0–23; input.hour là giờ THÔ theo tz): mọi tính "theo giờ sinh"
   *  ngoài khung an sao (luận giờ sinh dot8, dot7 chiGioSinh/ngayDem, phi-tinh) phải dùng trường này */
  gioChuanHoa: number;
  namCanChi: string;
  menhCung: { chi: string; can: string };
  thanCung: { chi: string; can: string };
  cuc: { ten: string; so: number; tuNaAm: string };
  cung12: CungTuVi[];
  /** Vị trí 14 chính tinh theo chi, tiện tra nhanh */
  viTriSao: Record<string, string>;
  /** Vị trí 12 phụ tinh MVP theo chi */
  phuTinhSao: Record<string, string>;
  quyUoc: string[];
  /** Năm âm lịch sinh (mốc tính tuổi mụ, đại hạn) */
  namAmSinh: number;
  amDuong: 'dương nam' | 'âm nam' | 'dương nữ' | 'âm nữ';
  menhChu: ChuSao;
  thanChu: ChuSao;
  huongDaiHan: 'thuận' | 'nghịch';
  /** 12 cung hạn theo thứ tự đi hạn (chiSo 1 = hạn đầu tại cung Mệnh) */
  daiHan: DaiHan[];
  /** Vị trí mọi sao theo tên → chi (Tuần/Triệt có 2 chi) */
  viTriSaoTatCa: Record<string, string[]>;
  /** Sao bị hóa → loại hóa (theo can năm) */
  tuHoa: Record<string, LoaiHoa>;
  thangNhuan: ThongTinThangNhuan;
  quyUocThangNhuan: string;
}

/** Một cung hạn 10 năm */
export interface DaiHan {
  /** Thứ tự đi hạn: 1 = hạn đầu tại cung Mệnh */
  chiSo: number;
  chiCung: string;
  tenCung: string;
  namBatDau: number;
  namKetThuc: number;
  tuoiBatDau: number;
  tuoiKetThuc: number;
  canChi: string;
}

export interface CungLuuNien {
  chi: string;
  tenCungLuuNien: string;
  /** Tên cung bản mệnh đang ở cùng chi (12 cung lưu niên đè lên địa bàn cũ) */
  tenCungBanMenh: string;
}

/** Một sao của vòng 12 cung trong năm lưu niên (vòng Thái Tuế, vòng Tướng Tinh) và chi nó đứng */
export interface SaoVongLuuNien {
  ten: string;
  /** Tên khác ghi trong data (vd vòng Thái Tuế: Thiếu Dương còn gọi Thái Dương — tên bảng Tử Bình dùng) */
  tenKhac: string[];
  chi: string;
}

export interface LuuNienTuViKetQua {
  nam: number;
  namCanChi: string;
  chiNam: string;
  luuMenhChi: string;
  cacCung: CungLuuNien[];
  thaiTue: SaoVongLuuNien[];
  tuongTinh: SaoVongLuuNien[];
  /** Tuổi mụ trong năm lưu niên (năm lưu niên − năm âm lịch sinh + 1) */
  tuoiMu: number;
  /** Cung hạn 10 năm chứa năm lưu niên; null khi chưa khởi hạn hoặc đã vượt hạn cuối */
  daiHan: Pick<DaiHan, 'chiSo' | 'chiCung' | 'tenCung'> | null;
  /** Cung tiểu hạn (小限) của năm lưu niên theo tuổi mụ; null khi năm xem trước năm sinh */
  tieuHan: { tuoiMu: number; chi: string; tenCung: string; cachTinh: string } | null;
  /** Lưu đại hạn (Lưu Niên Đại Hạn — truyền thống Việt, xem data dai-han-luu-nien.json → luuDaiHan); null khi chưa khởi hạn / đã vượt hạn cuối */
  luuDaiHan: { namThu: number; chi: string; tenCung: string; goc: { chi: string; tenCung: string; tuoiBatDau: number; tuoiKetThuc: number }; cachTinh: string } | null;
  /** Lưu diệu của năm (Lưu Khôi, Lưu Việt, Lưu Lộc, Lưu Kình, Lưu Đà, Lưu Xương, Lưu Khúc, Lưu Mã, Lưu Loan, Lưu Hỷ, Lưu Niên Giải) */
  luuDieu: Array<{ ten: string; tenHan?: string; chi: string }>;
  /** Lưu tinh truyền thống Việt (Chương 39, Phong Nguyên — iztro không có): mỗi sao kèm các cung */
  luuTinhViet: Array<{ ten: string; tenHan?: string; cacChi: string[]; cachTinh: string; nguon: string }>;
  /** Đấu quân (斗君) của năm lưu niên = cung giữ tháng Giêng; null khi cách tính dựa trên tiểu hạn mà năm xem chưa có tiểu hạn */
  dauQuan: { kieu: KieuLuuThang; chi: string; tenCung: string; cachTinh: string } | null;
  /** Lưu tháng (流月): 12 tháng của năm lưu niên, mỗi tháng một cung đi thuận từ Đấu quân; rỗng khi không có Đấu quân */
  luuThang: Array<{ thang: number; chi: string; tenCung: string }>;
  /** Tứ hóa theo CAN LƯU NIÊN: sao bị hóa → loại hóa */
  luuTuHoa: Record<string, LoaiHoa>;
  quyUoc: string;
}
