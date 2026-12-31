import type { HanDanhGia } from '../tu-vi/luan-han-quan-3-danh-gia';

export type Gender = 'nam' | 'nu';
export type Calendar = 'duong' | 'am';

export interface DateInput {
  year: number;
  month: number;
  day: number;
  /** Chỉ dùng cho lịch âm: tháng nhuận */
  leap?: boolean;
}

export interface ChartInput {
  calendar: Calendar;
  date: DateInput;
  /** Giờ sinh theo giờ địa phương — bắt buộc */
  hour: number;
  minute: number;
  gender: Gender;
  /** Múi giờ địa phương của thời điểm sinh, mặc định +7 (Việt Nam) */
  tz: number;
}

export interface Pillar {
  tenTru: 'niên' | 'nguyệt' | 'nhật' | 'thời';
  can: string;
  chi: string;
  tangCan: string[];
  naAm: string;
  naAmNguHanh: string;
  thapThan: string;
  thapThanTangCan: string[];
  /** Trường sinh 12 cung: can của trụ tại chi của trụ */
  truongSinh: string;
}

export interface ThanCuongNhuoc {
  verdict: 'cuong' | 'nhuoc' | 'can_bang';
  diem: number;
  chiTiet: {
    dacLenh: { trangThai: string; diem: number; trongSo: number };
    dacDia: { diem: number; trongSo: number; chiTro: string[] };
    dacThe: { diem: number; trongSo: number; canTro: string[] };
  };
}

export interface DungThan {
  verdict: 'cuong' | 'nhuoc' | 'can_bang';
  dungThan: string;
  doCao: string;
  moTa: string;
}

export interface DaVanEntry {
  chiSo: number;
  canChi: string;
  startAge: number;
  endAge: number;
  startYear: number;
  endYear: number;
}

export interface LiuNienEntry {
  nam: number;
  tuoi: number;
  canChi: string;
}

export interface LuanGiaiDoan {
  chuDe: string;
  vanBan: string;
  /** Rule/data file mà nội dung dẫn ra — truy vết về nguồn */
  ruleId: string;
  /** 'data' = dẫn từ bảng kinh điển tất định; 'heuristic' = diễn giải mềm (METHOD-HEURISTIC) */
  loai: 'data' | 'heuristic';
}

export interface TuSuSection {
  tieuDe: string;
  noiDung: string;
}

/** Mệnh cung (命宫) — 《三命通會》卷二 論坐命宮 */
export interface MenhCungInfo {
  chi: string;
  can: string;
  mucKiemChung: string;
  ghiChu: string;
}

/** Kết quả một phép "hợp của trụ": Thai tức (hợp của TRỤ NGÀY) / Thai khí (hợp của TRỤ GIỜ) — xem src/engine/thai-tuc.ts */
export interface ThaiHopInfo {
  muc: 'thaiTuc' | 'thaiKhi';
  ten: string;
  tenHan: string;
  can: string;
  chi: string;
  naAm: string;
  nguHanh: string;
  /** Cặp hợp có THẬT trong tứ trụ (can / chi) hay chỉ "hư" */
  coTrongTuTru: { can: boolean; chi: boolean };
  mucKiemChung: string;
  congThuc: string;
}

/** Thân cung tứ trụ — phép của một bài web hiện đại (cổ thư tứ trụ không có; xem mucKiemChung) — xem src/engine/thai-tuc.ts */
export interface ThanCungInfo {
  chi: string;
  can: string;
  mucKiemChung: string;
  congThuc: string;
  ghiChu: string;
}

/** Một dòng thần sát đã an cho lá số (lớp phụ tham khảo — bảng tra có nguồn trong than-sat.json) */
export interface ThanSatLine {
  id: string;
  ten: string;
  tenHan: string;
  /** 'cat' = cát thần, 'hung' = hung thần, 'trung' = ý nghĩa tùy cảnh */
  loai: 'cat' | 'hung' | 'trung';
  /** Tra theo gì (vd "chi năm", "can ngày", "trụ ngày") */
  tra: string;
  /** Kết quả: chi/can/cụm chi tìm được */
  ketQua: string;
  /** Các trụ (năm/tháng/ngày/giờ) đang chứa chi/can mang sát */
  truChua: string[];
  moTa: string;
  /** Mức kiểm chứng của bảng: "cổ thư + nguồn Việt (khớp)" / "… (có chỗ lệch)" / "chỉ cổ thư" / "chỉ nguồn Việt (≥2 nguồn)" / "chỉ nguồn Việt (1 nguồn)" */
  capDo: string;
  /** Chỗ lệch giữa các nguồn / biến thể trường phái (rỗng nếu không có) */
  bienThe: string;
  /** Ghi chú kiểm chứng của bảng tra (nguon.kiemChung trong than-sat.json) */
  nguon: string;
}

export interface Chart {
  loai: 'tu-binh';
  input: ChartInput & { ngayDuong: string; ngayAm: string };
  tuTru: {
    nien: Pillar;
    nguyet: Pillar;
    nhat: Pillar;
    thoi: Pillar;
  };
  thaiNguyen: string;
  /** Mệnh cung theo 《三命通會》卷二 (xem src/engine/menh-cung.ts) */
  menhCung: MenhCungInfo;
  /** Thai tức = hợp của trụ NGÀY; Thai khí (受氣) = hợp của trụ GIỜ — 《五行精紀》卷11 (xem src/engine/thai-tuc.ts) */
  thaiTuc: ThaiHopInfo;
  thaiKhi: ThaiHopInfo;
  /** Thân cung — nguồn web hiện đại duy nhất, cổ thư tứ trụ không có (xem mucKiemChung) */
  thanCung: ThanCungInfo;
  vanMay: {
    huongDaiVan: 'thuận' | 'nghịch';
    lyDo: string;
    daiVan: DaVanEntry[];
    /** Lưu niên của đại vận đầu tiên */
    luuNien: LiuNienEntry[];
  };
  thanCuongNhuoc: ThanCuongNhuoc;
  dungThan: DungThan;
  /** Tự sự đọc cho người nghe — văn xuôi trau chuốt, tổng hợp từ dữ kiện có nguồn */
  tuSu: TuSuSection[];
  /** Luận giải tiếng Việt sinh từ rules có nguồn */
  luanGiai: LuanGiaiDoan[];
  /** Nhật can tại 12 chi (trường sinh) — dùng cho đắc địa */
  nhatCanTruongSinh: Record<string, string>;
  /** Thần sát đã an (xem src/than-sat.ts) — lớp phụ, không thay cấu trúc chính */
  thanSat: ThanSatLine[];
  vuongTuong: { mua: string; trangThai: string };
  quyUoc: {
    tyMuon: string;
    doTuoiDapVan: string;
    ranhGioiThang: string;
    /** Ghi chú trung thực về nguồn của phép tính Thai nguyên */
    thaiNguyen: string;
  };
  canhBao: string[];
}

// ==================== ĐỢT 5 — LUẬN ĐẠI VẬN + LƯU NIÊN (van-nam-luan.json) ====================

export type ToneVanNam = 'cat' | 'hung' | 'trung';

/** Một trụ "khách" — đại vận hoặc lưu niên — tính như một trụ thứ 5 đứng ngoài tứ trụ */
export interface TruongKhach {
  can: string;
  chi: string;
  canChi: string;
  /** Ngũ hành của can / của chi */
  hanhCan: string;
  hanhChi: string;
  /** Thập thần của CAN so với nhật can */
  thapThanCan: string;
  /** Tàng can của CHI và thập thần của từng tàng can so với nhật can (song song) */
  tangCan: string[];
  thapThanTangCan: string[];
  /** 12 cung trường sinh của NHẬT CAN tại chi này */
  truongSinh: string;
  /** Vượng tượng theo nguyệt lệnh gốc của hành can / hành chi */
  vuongTuongCan: string;
  vuongTuongChi: string;
}

/** Nhãn quan hệ TẤT ĐỊNH giữa trụ khách (vận/năm) và trụ gốc hoặc trụ khách khác — tính từ bảng có nguồn */
export interface NhanQuanHe {
  /** Mã quan hệ, vd 'lucHop' | 'lucXung' | 'hinh' | 'lucHai' | 'banHop' | 'tamHop' | 'trungChi' | 'tuHinh' | 'nguHop' | 'khac' | 'biKhac' | 'sinh' | 'biSinh' | 'dongHanh' | 'phucNgam' | 'phanNgam' | 'thienKhacDiaXung' | 'thanSat' | 'nguHanh' | 'truongSinh' */
  ma: string;
  /** Chữ hiển thị: "Lục xung", "Ngũ hợp (hóa Kim)", "Phục ngâm", "Đào Hoa" … */
  nhan: string;
  /** Đối tượng so sánh: "chi tháng (Mão)", "can ngày (Giáp)", "trụ ngày", "đại vận" … */
  doiTuong: string;
  tone: ToneVanNam;
  /** Bảng/quy tắc nguồn: 'tuong-tac-chi/lucXung', 'tuong-tac-can/nguHop', 'than-sat.json', 'truong-sinh' … */
  ruleId: string;
}

/** Thần sát của lá số gốc đứng đúng tại chi (hoặc can) của vận/năm */
export interface ThanSatGap {
  id: string;
  ten: string;
  tenHan: string;
  loai: 'cat' | 'hung' | 'trung';
  /** Mức kiểm chứng của bảng sát (capDo trong than-sat.json) */
  capDo: string;
  /** Chi/can của vận/năm trúng vị trí sát */
  viTri: string;
  /** Tứ trụ gốc đã mang sẵn sát này — 《五行精紀》: có thì nặng, không thì nhẹ */
  gocCo: boolean;
}

/** Đoạn luận giải vận/năm — thêm nhãn tình tiết và id đoạn cổ thư minh chứng */
export interface DoanVanNam extends LuanGiaiDoan {
  tone: ToneVanNam;
  /** Khóa của `coThu` trong van-nam-luan.json (để UI hiện nguyên văn + dịch) */
  coThu: string[];
}

/** Sao Thái Tuế của năm (vòng 12 Thái Tuế — xem thaiTueLuuNien trong src/than-sat.ts) */
export interface ThaiTueNam {
  ten: string;
  tenHan: string;
  tenKhac: string[];
  yNghia: string;
  chi: string;
  coThuXacNhan: boolean;
}

export interface LuanGiaiNam {
  nam: number;
  tuoi: number;
  canChi: string;
  truong: TruongKhach;
  /** Quan hệ năm ↔ đại vận */
  namVan: NhanQuanHe[];
  /** Quan hệ năm ↔ tứ trụ gốc */
  namGoc: NhanQuanHe[];
  thaiTue: ThaiTueNam | null;
  thanSatGap: ThanSatGap[];
  luanGiai: DoanVanNam[];
}

export interface LuanGiaiVan {
  chiSo: number;
  canChi: string;
  startAge: number;
  endAge: number;
  startYear: number;
  endYear: number;
  truong: TruongKhach;
  /** Quan hệ chi/can vận ↔ tứ trụ gốc */
  nhan: NhanQuanHe[];
  thanSatGap: ThanSatGap[];
  luanGiai: DoanVanNam[];
  cacNam: LuanGiaiNam[];
}

export interface LuanGiaiVanNam {
  /** Ghi chú phương pháp (copy của quyUoc trong van-nam-luan.json) */
  quyUoc: string[];
  van: LuanGiaiVan[];
}

// ==================== ĐỢT 6 — LUẬN GIẢI TỬ VI (data/tu-vi/luan-giai.json — 《紫微斗數全書》) ====================

/** Một sao của cung/hạn trong luận giải Tử Vi — trường thiếu của lá số thì null */
export interface SaoOLuanGiai {
  ten: string;
  tenHan: string | null;
  nhom: string;
  doSang: string | null;
  hoa: string | null;
}

/** Kết quả đối chiếu cơ học của engine với câu cổ thư (đợt 7) — 'không dò' = sách không cho định nghĩa kiểm được */
export type TrangThaiLuanTuVi = 'khớp' | 'không khớp' | 'không dò';

/** Một đoạn luận giải lấy từ TU_VI_LUAN.doan — engine chỉ điền tên vào mẫu chuDe, vanBan = bản dịch tham khảo */
export interface DoanTuVi {
  id: string;
  nhom: string;
  chuDe: string;
  vanBan: string;
  /** Nguyên văn cổ thư (có \n giữa các dòng thơ) */
  trich: string;
  /** Chuỗi dẫn nguồn = nguonTrich trong data */
  nguon: string;
  dong: number;
  /** Nhóm C của đợt 6 và mọi đoạn đợt 7 — đối chiếu cơ học các vế điều kiện của câu cổ thư (xem buildLuanGiaiTuVi) */
  dieuKien?: string[];
  /** CHỈ đoạn đợt 7 có phép đối chiếu cho kết luận (xem src/engine/luan-giai-tu-vi-dot7.ts) */
  trangThai?: TrangThaiLuanTuVi;
  /** Đợt 8 — chỉ ở đoạn khớp của bảng luật 论诸星同垣: kết luận của các vế khớp (phần chữ Hán của câu, các vế nối bằng '|') */
  ketLuan?: string;
  /** Đợt 8 — biến thể của câu luật: kiểm và in kèm, không làm đổi trạng thái khớp (dung null = biến thể không có điều kiện) */
  bienThe?: Array<{ moTa: string; dung: boolean | null; ketQua: string[] }>;
  /** Đợt 8 — ghi chú của bảng luật (chú của sách gắn với câu) */
  ghiChu?: string;
}

/** Một cung của lá số kèm các đoạn cổ thư tương ứng */
export interface LuanGiaiCungTuVi {
  tenCung: string;
  chi: string;
  can: string;
  laMenh: boolean;
  laThan: boolean;
  sao: SaoOLuanGiai[];
  doan: DoanTuVi[];
  /** Đợt 7: câu "sao ở chi" (得地/失陷论) áp được + câu 论诸星同垣 ghép được tại cung — rỗng nếu không có */
  doanDot7?: DoanTuVi[];
}

/** Một đại hạn 10 năm kèm các đoạn cổ thư tương ứng — đúng thứ tự lsv.daiHan */
export interface LuanGiaiHanTuVi {
  chiSo: number;
  tenCung: string;
  chiCung: string;
  tuoiBatDau: number;
  tuoiKetThuc: number;
  namBatDau: number;
  namKetThuc: number;
  sao: SaoOLuanGiai[];
  doan: DoanTuVi[];
  /** Đợt 8: các câu 限 của 论诸星同垣 (bảng luật hạn) khớp tại đại hạn này — rỗng nếu không có */
  doanDot7?: DoanTuVi[];
  /** Đợt 8: 8 cách 定杂局 (cachHanRule) đánh giá tại đại hạn này — rỗng nếu không có */
  cachDot7?: DoanTuVi[];
}

/** Một năm lưu niên kèm các đoạn cổ thư tương ứng — theo mảng cacNam truyền vào */
export interface LuanGiaiNamTuVi {
  nam: number;
  canChi: string;
  tuoi: number;
  tenCung: string;
  chiCung: string;
  sao: SaoOLuanGiai[];
  doan: DoanTuVi[];
  /** Đợt 7: 3 khối 论太岁小限… của chi Thái Tuế năm ấy (nhập miếu hóa cát / bất nhập miếu hóa hung / danh sách cát-hung) */
  doanDot7?: DoanTuVi[];
}

/** Toàn mục 论诸星同垣 (卷三) của một mục sao có neo trong lá số — chỉ in ra để tham khảo, không kết luận */
export interface ThamKhaoSaoTuVi {
  /** Nhãn mục nguyên văn (tên sao + dòng độ sáng ghi ở đầu mục) */
  tenKhoi: string;
  tenKhoiViet: string;
  mucViet: string;
  /** Các sao neo (khoá đầu mục) đang có trong lá số */
  neoPresent: string[];
  doan: DoanTuVi[];
}

/** Phần đợt 7 gắn với cả lá số (không gắn cung/năm) — xem src/engine/luan-giai-tu-vi-dot7.ts */
export interface LuanDot7TuVi {
  /** 得地合格诀 "X安命" + 失陷破格诀 theo địa chi của cung Mệnh */
  menhChi: DoanTuVi[];
  /** 定富/贵/贫贱/杂局 + 论…格: 31 cách dò được (kèm bài thơ minh họa) + 17 cách không dò (ghi lý do) */
  cachCuc: DoanTuVi[];
  /** Câu ngũ hành ngộ bát quái, 骨髓赋 theo giới, 论人…, 十等论 — chỉ in để tham khảo */
  thamKhao: DoanTuVi[];
  /** Toàn mục 论诸星同垣 của các mục sao có trong lá số */
  thamKhaoSao: ThamKhaoSaoTuVi[];
  /** Đợt 8 — số lần kiểm / số lần khớp của bảng luật 论诸星同垣: ở cung (kiem/khop), ở đại hạn (hanKiem/hanKhop), ở lưu niên (luuKiem/luuKhop) */
  demLuat: { kiem: number; khop: number; hanKiem: number; hanKhop: number; luuKiem: number; luuKhop: number };
}

/** Kết quả luận giải Tử Vi — máy tra bảng data/tu-vi/luan-giai.json (xem src/engine/luan-giai-tu-vi.ts) */
export interface LuanGiaiTuVi {
  quyUoc: string[];
  /** Đoạn l_an_khong — đối chiếu tên sao 《全書》 ↔ engine */
  doiChieuTenSao: DoanTuVi[];
  /** 12 cung, đúng thứ tự lsv.cung12 */
  cacCung: LuanGiaiCungTuVi[];
  /** 12 đại hạn, đúng thứ tự lsv.daiHan */
  daiHan: LuanGiaiHanTuVi[];
  /** l_dai_han, l_nhi_han, l_nam_bac_dau */
  luanHanChung: DoanTuVi[];
  /** Lưu niên từng năm theo mảng cacNam truyền vào */
  luuNien: LuanGiaiNamTuVi[];
  /** l_luu_nien, l_duong_da_diep_binh, l_that_sat_trung_phung, l_ky_cat_ke_2 */
  luanNienChung: DoanTuVi[];
  /** Đợt 7 (data/tu-vi/luan-giai-dot7.json): quy ước phương pháp của data đợt 7 */
  quyUocDot7?: string[];
  /** Đợt 7 — phần gắn cả lá số; phần theo cung / theo năm nằm ở cacCung[].doanDot7 và luuNien[].doanDot7 */
  dot7?: LuanDot7TuVi;
  /** Đợt 8B — sách Tử Vi THỨ HAI (《紫微斗數》 bản 續道藏): luận theo GIỜ SINH — xem src/engine/luan-giai-tu-vi-dot8-dao.ts */
  dot8Dao: {
    chiGio: string;
    gioSinh: number;
    thoiKe: DoanTuVi[];
    menhTinhGio: DoanTuVi[];
    thamKhao: DoanTuVi[];
    /** Đợt 9 — phần còn lại của sách (1334 đoạn dz9_*): chỉ hiển thị THAM KHẢO, không tính */
    sach2: DoanTuVi[];
    quyUoc: string[];
  };
  /** Đợt 11 — giáo khoa bổ ngữ cảnh (data/tu-vi/giao-khoa.json): ý nghĩa + nguyên tắc từng cung, KHÔNG tham gia tính.
   *  (Đợt 12: bỏ `[k: string]: unknown` — giao diện GiaoKhoaCung của module giáo khoa không có chữ chỉ mục nên phép gán `giaoKhoa: GIAO_KHOA` ở luan-giai-tu-vi.ts từng lỗi TS2322 từ đợt 11, tsc -p packages/engine không qua) */
  giaoKhoa?: Record<string, { yNghia: string[]; nguyenTacHai?: string[]; dich?: string[] }>;
  /** Đợt 12 — máy hóa 行限宫歌 + 所忌诀 (卷三) theo ĐẠI HẠN: mỗi đại hạn ghép đúng các đoạn ánh xạ theo chi cung (xem src/tu-vi/luan-han-quan-3-danh-gia.ts) */
  luanHanDaiHan?: HanDanhGia[];
}

// ==================== ĐỢT 15 — BÀI LUẬN TỬ VI (composer CHỌN + XẾP mảnh luận có sẵn — xem src/tu-vi/bai-luan.ts) ====================

/** Tone của một mảnh bài luận — suy từ ketLuan chữ Hán của câu gốc: 吉 → cát, 凶 → hung, còn lại trung */
export type ToneBaiLuan = 'cat' | 'hung' | 'trung';

/** Một mảnh bài luận = một câu cổ thư CÓ SẢN của buildLuanGiaiTuVi mà máy chọn và xếp (không sinh câu mới) */
export interface ManhBaiLuan {
  id: string;
  chuDe: string;
  vanBan: string;
  /** Giữ nguyên nếu mảnh gốc có (kết luận của bảng luật 论诸星同垣 đợt 8) */
  ketLuan?: string;
  /** Giữ nguyên nếu mảnh gốc có — trạng thái đối chiếu cơ học (mảnh đợt 7–8) để UI in nhãn "đã đối chiếu" */
  trangThai?: TrangThaiLuanTuVi;
  /** Giữ nguyên nếu mảnh gốc có — từng vế điều kiện đối chiếu cơ học (in trong khối bung để người đọc đối chiếu lại) */
  dieuKien?: string[];
  /** Giữ nguyên nếu mảnh gốc có — biến thể của câu luật (dung true/false/null khi sách không cho điều kiện) */
  bienThe?: Array<{ moTa: string; dung: boolean | null; ketQua: string[] }>;
  trich: string;
  nguon: string;
  dong: number;
  /** Chi cung của mảnh (pool bản mệnh: chi cung; đại hạn: chiCung vận; lưu niên: chiCung năm) */
  cungChi?: string;
  nhom: string;
  /** Số mảnh cùng key bị gộp vào khi khử trùng (≥ 1) */
  cungNguon: number;
  tone: ToneBaiLuan;
  /** Điểm ưu tiên của quy ước chọn — in trong quyUoc để người đọc đối chiếu lại */
  uuTien: number;
  ghiChu?: string;
}

/** Một chương bài luận: nhóm mảnh theo cách xem */
export interface ChuongBaiLuan {
  key: string;
  ten: string;
  cacManh: ManhBaiLuan[];
}

/** Bài luận của một đại hạn 10 năm */
export interface DaiHanBaiLuan {
  tuoiBatDau: number;
  tuoiKetThuc: number;
  tenCung: string;
  chiCung: string;
  /** Chọn từ doan + doanDot7 + cachDot7 (chỉ trangThai 'khớp') của vận — tối đa 8 mảnh */
  cacManh: ManhBaiLuan[];
  /** Đoạn 卷三 行限宫歌/所忌诀 khớp vận (luanHanDaiHan) — tối đa 2, tone giữ nguyên của data đợt 12 */
  luanHanQuan3: Array<{ id: string; chuHan: string; dich: string; tone: ToneBaiLuan }>;
}

/** Bài luận của một năm lưu niên */
export interface LuuNienBaiLuan {
  nam: number;
  canChi: string;
  tuoi: number;
  tenCung: string;
  chiCung: string;
  /** Chọn từ doan + doanDot7 của năm — tối đa 5 mảnh */
  cacManh: ManhBaiLuan[];
}

/** Kết quả lớp bài luận Tử Vi — máy chỉ CHỌN và XẾP các mảnh luận có nguồn, quy ước in từng dòng trong quyUoc */
export interface BaiLuanTuVi {
  /** Quy ước chọn in rõ + nhãn METHOD-HEURISTIC */
  quyUoc: string[];
  /** Dữ kiện tĩnh của lá (lấy thẳng từ LaSoTuVi — không kèm lời luận); trường lá thiếu thì bỏ mục đó */
  khaiQuat: Array<{ ten: string; giaTri: string }>;
  /** Chế độ "chủ đề": các chương cố định (ban-than, su-nghiep, tai-loc, gia-dao, suc-khoe, xa-hoi, luu-y) */
  chuDe: ChuongBaiLuan[];
  /** Chế độ "theo cung": 12 chương đúng thứ tự cacCung — CÙNG pool mảnh đã chọn của bản mệnh, chỉ khác cách nhóm */
  theoCung: ChuongBaiLuan[];
  daiHan: DaiHanBaiLuan[];
  luuNien: LuuNienBaiLuan[];
}
