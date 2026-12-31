import type {
  BaiLuanTuVi,
  BaoCaoNam,
  Chart,
  ChartInput,
  ChuongTruyen,
  IdTruyenDocLap,
  LaSoInput,
  LaSoTuVi,
  LoaiLaSoInfo,
  LuanGiaiTuVi,
  LuanGiaiVanNam,
  LuuNienTuViKetQua,
  Que,
  TuyChinhTuVi,
  TuLieuQue,
} from '@tu-binh/engine';

async function getJson<T>(url: string, loi: string): Promise<T> {
  const res = await fetch(url);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error((data as { error?: string }).error ?? `${loi} (${res.status})`);
  return data as T;
}

export async function layDanhMucLaSo(): Promise<LoaiLaSoInfo[]> {
  const res = await fetch('/api/la-so/loai');
  if (!res.ok) throw new Error(`Không tải được danh mục lá số (${res.status})`);
  return (await res.json()) as LoaiLaSoInfo[];
}

/** Gọi BE (apps/be) qua proxy /api của Vite */
/** Lập lá số qua BE; `tuyChinh` chỉ dùng cho loai 'tu-vi' (thangNhuan, trietLoKongVong…) */
// BE trả lá Tử Bình (Chart) hoặc lá Tử Vi (LaSoTuVi) tùy `input.loai`
export async function layLaSo(input: ChartInput & { loai?: string; tuyChinh?: TuyChinhTuVi }): Promise<Chart | LaSoTuVi> {
  const res = await fetch('/api/chart', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(input),
  });
  const data = await res.json();
  if (!res.ok) {
    throw new Error((data as { error?: string }).error ?? `Lỗi máy chủ (${res.status})`);
  }
  return data as Chart | LaSoTuVi;
}

export interface KetQuaBaoCaoNam {
  chart: Chart;
  baoCao: BaoCaoNam;
}

export async function layBaoCaoNam(input: ChartInput, nam: number): Promise<KetQuaBaoCaoNam> {
  const res = await fetch('/api/bao-cao-nam', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ input, nam }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error((data as { error?: string }).error ?? `Lỗi máy chủ (${res.status})`);
  return data as KetQuaBaoCaoNam;
}

/** Luận giải đại vận & lưu niên của lá số Tử Bình (BE luôn ép loai 'tu-binh') */
export async function layVanNam(input: LaSoInput): Promise<LuanGiaiVanNam> {
  const res = await fetch('/api/van-nam', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(input),
  });
  const data = await res.json();
  if (!res.ok) throw new Error((data as { error?: string }).error ?? `Lỗi máy chủ (${res.status})`);
  return (data as { vanNam: LuanGiaiVanNam }).vanNam;
}

/** Dữ kiện bổ sung để tính lưu ngày / lưu giờ (流日/流时): ngày âm 1–30 của tháng lưu âm 1–12, giờ 0–23 (tùy chọn) */
export interface ThemLuuNgay {
  ngayAm: number;
  thangAm: number;
  /** Ngày thuộc tháng nhuận của năm xem: chia đôi từ ngày 16 (《紫微斗数精成》) — BE kiểm lại với lịch */
  nhuan?: boolean;
  gio?: number;
}

/** Kết quả lưu ngày / lưu giờ của BE (`luuNgay`, chỉ có khi gửi `them`) */
export interface KetQuaLuuNgay {
  ngayAm: number;
  thangAm: number;
  nhuan?: boolean;
  /** Tháng lưu thực sự dùng (khác thangAm khi là nửa sau của tháng nhuận) */
  thangHieuDung?: number;
  gio?: number;
  chiLuuThang: string;
  luuNhat: string;
  luuThoi?: string;
  cachTinh: string;
}

/** Lưu niên Tử Vi của một năm: 12 cung lưu niên + vòng Thái Tuế, vòng Tướng Tinh (+ lưu ngày/giờ nếu có `them`; đợt 10 thêm `luuThangLuan`; đợt 11 thêm `luanHanThamKhao`) */
export async function layLuuNienTuVi(input: ChartInput, nam: number, tuyChinh?: TuyChinhTuVi, them?: ThemLuuNgay): Promise<{ luuNien: LuuNienTuViKetQua; luuNgay?: KetQuaLuuNgay; luuThangLuan?: LuuThangLuanMuc[]; luanHanThamKhao?: LuanHanThamKhaoMuc[] }> {
  const res = await fetch('/api/tu-vi/luu-nien', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ input, nam, tuyChinh, ...(them ? { them } : {}) }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error((data as { error?: string }).error ?? `Lỗi máy chủ (${res.status})`);
  // Phòng hộ đợt 11: BE có thể đặt `luanHanThamKhao` ở gốc response hoặc trong luuNien — đọc cả hai chỗ, thiếu thì undefined
  const raw = data as {
    luuNien: LuuNienTuViKetQua & { luanHanThamKhao?: LuanHanThamKhaoMuc[] };
    luuNgay?: KetQuaLuuNgay;
    luuThangLuan?: LuuThangLuanMuc[];
    luanHanThamKhao?: LuanHanThamKhaoMuc[];
  };
  return {
    luuNien: raw.luuNien,
    luuNgay: raw.luuNgay,
    luuThangLuan: raw.luuThangLuan,
    luanHanThamKhao: raw.luanHanThamKhao ?? raw.luuNien?.luanHanThamKhao,
  };
}

// ---- Đợt 10 — vận tháng, phong thủy năm, luận lưu tháng (kiểu local: engine chưa expose qua @tu-binh/engine) ----

/** Một đoạn luận vận tháng của năm xem (giống shape DoanVanThang của engine đợt 10 W4) */
export interface DoanVanThang {
  chuDe: string;
  vanBan: string;
  ruleId: string;
  loai: 'data' | 'heuristic';
  tone: 'cat' | 'hung' | 'trung';
  coThu: string[];
}

/** Kết quả POST /api/van-thang: 12 tháng của năm xem theo ranh giới TIẾT (không phải đầu tháng âm) */
export interface VanThangKetQua {
  nam: number;
  namCanChi: string;
  ghiChuTietKhi: string;
  thang: Array<{
    thang: number;
    canChi: string;
    tuNgay: string;
    denNgay: string;
    tenTietDau: string;
    doan: DoanVanThang[];
  }>;
}

/** Luận vận tháng của năm `nam` cho lá số Tử Bình (BE trả `{ vanThang }` — unwrap như layVanNam) */
export async function layVanThang(input: ChartInput, nam: number): Promise<VanThangKetQua> {
  const res = await fetch('/api/van-thang', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ input, nam }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error((data as { error?: string }).error ?? `Lỗi máy chủ (${res.status})`);
  return (data as { vanThang: VanThangKetQua }).vanThang;
}

/** Giáo khoa một cung (đợt 11): ý nghĩa + nguyên tắc hai + dịch tham khảo — khóa tra là tên cung */
export interface GiaoKhoaCung {
  yNghia: string[];
  nguyenTacHai?: string[];
  dich?: string[];
}

/** Record giáo khoa theo tên cung — BE chưa có khóa `giaoKhoa` trong response thì undefined → UI ẩn khối */
export type GiaoKhoaTuVi = Record<string, GiaoKhoaCung | undefined>;

/** Một đoạn luận hạn tham khảo (《全書》卷三, đợt 11) — tone chỉ tô màu cát/hung, trung không tô */
export interface LuanHanThamKhaoMuc {
  id: string;
  chuong: string;
  chuHan: string;
  dich: string;
  tone: 'cat' | 'hung' | 'trung';
}

/** Kết quả POST /api/phong-thuy-nam (đợt 10 W5 — 年神方位; có `caNhan` khi BE nhận `input` lá số) */
export interface PhongThuyNamKetQua {
  nam: number;
  canChiNam: string;
  thaiTue: { chi: string; huong: string };
  tuoiPha: { chi: string; huong: string };
  tamSat: { nhomChi: string[]; kietSat: string; taiSat: string; tueSat: string; huong: string };
  phuBinhDaiHoa: { phuBinh: string; daiHoa: string };
  tucDuc: string;
  tucDucHop: string;
  thanHuong: { taiThan: string; hyThan: string; phucThan: string };
  cuuTinh: {
    saoTrungCung: number;
    ten: string;
    tenSao: string;
    nguHanh: string;
    bang9: Array<{ sao: number; ten: string; tenSao: string; nguHanh: string; cung: string }>;
  };
  caNhan?: {
    chiNamSinh: string;
    quanHeThaiTue: string;
    menhQue?: {
      que: string;
      tenQueHan: string;
      dongTuMenh: boolean;
      huongTot: string[];
      huongXau: string[];
      canhBao?: string;
    };
  };
}

/** Hướng năm (年神方位) của `nam`; `input` lá số (không null) → BE thêm khối cá nhân mệnh quẻ */
export async function layPhongThuyNam(input: ChartInput | null, nam: number): Promise<PhongThuyNamKetQua> {
  const res = await fetch('/api/phong-thuy-nam', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ nam, ...(input ? { input } : {}) }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error((data as { error?: string }).error ?? `Lỗi máy chủ (${res.status})`);
  return (data as { phongThuy: PhongThuyNamKetQua }).phongThuy;
}

/** Một tháng trong khối "Luận lưu tháng" Tử Vi (đợt 10 — BE thêm vào kết quả /api/tu-vi/luu-nien) */
export interface LuuThangLuanMuc {
  thang: number;
  chi: string;
  /** Tên cung bản mệnh đứng tại chi lưu tháng */
  cungGoc: string;
  saoChinh: Array<{ ten: string; doSang?: string }>;
  hoaThang: Array<{ tenSao: string; loai: string }>;
  canThang: string;
  thamKhao?: Array<{ id: string; chuDe: string; vanBan: string }>;
}

/** Luận giải Tử Vi Đẩu Số theo 《紫微斗數全書》: đối chiếu tên sao, 12 cung, đại hạn + lưu niên của `nam` (mặc định năm hiện tại ở BE); đợt 11 kèm `giaoKhoa` nếu BE đã có */
export async function layLuanGiaiTuVi(input: LaSoInput, tuyChinh?: TuyChinhTuVi, nam?: number): Promise<{ luanGiaiTuVi: LuanGiaiTuVi; giaoKhoa?: GiaoKhoaTuVi }> {
  const res = await fetch('/api/tu-vi/luan-giai', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ input, tuyChinh, nam }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error((data as { error?: string }).error ?? `Lỗi máy chủ (${res.status})`);
  // Phòng hộ đợt 11: BE có thể đặt `giaoKhoa` ở gốc response hoặc trong luanGiaiTuVi — đọc cả hai chỗ, thiếu thì undefined
  const raw = data as { luanGiaiTuVi: LuanGiaiTuVi & { giaoKhoa?: GiaoKhoaTuVi }; giaoKhoa?: GiaoKhoaTuVi };
  return { luanGiaiTuVi: raw.luanGiaiTuVi, giaoKhoa: raw.giaoKhoa ?? raw.luanGiaiTuVi?.giaoKhoa };
}

/** Bài luận Tử Vi (đợt 15): máy CHỌN + XẾP các mảnh luận CÓ SẢN của buildLuanGiaiTuVi, không sinh câu mới;
 *  `tuNam` = năm ĐẦU cửa sổ lưu niên, `soNam` = số năm (1–120, thiếu → 12; web mặc định xin 49 kiểu cochoc — đợt 15c).
 *  BE trả `{ baiLuan }` — unwrap như layVanNam */
export async function layBaiLuanTuVi(input: LaSoInput, tuyChinh?: TuyChinhTuVi, tuNam?: number, soNam?: number): Promise<BaiLuanTuVi> {
  const res = await fetch('/api/tu-vi/bai-luan', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ input, tuyChinh, tuNam, soNam }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error((data as { error?: string }).error ?? `Lỗi máy chủ (${res.status})`);
  return (data as { baiLuan: BaiLuanTuVi }).baiLuan;
}

export interface DanhMucKinhDich {
  que: Que[];
  truyen: Array<{ id: IdTruyenDocLap; ten: string }>;
  nguonTrang: Record<string, { revid: number; url: string }>;
}

/** Danh mục 64 quẻ + 5 truyện độc lập của Thập Dực + nguồn từng trang Wikisource */
export function layDanhMucKinhDich(): Promise<DanhMucKinhDich> {
  return getJson<DanhMucKinhDich>('/api/kinh-dich/danh-muc', 'Không tải được danh mục Kinh Dịch');
}

/** Tư liệu một quẻ: quẻ từ, đại tượng, hào từ + tiểu tượng, thoán truyện, văn ngôn (quẻ 1, 2) */
export function layTuLieuQue(so: number): Promise<TuLieuQue> {
  return getJson<TuLieuQue>(`/api/kinh-dich/que?so=${so}`, 'Không tải được quẻ');
}

/** Một truyện độc lập của Thập Dực (Hệ Từ thượng/hạ, Tự Quái, Thuyết Quái, Tạp Quái) */
export function layTruyenDocLap(id: IdTruyenDocLap): Promise<{ id: IdTruyenDocLap; ten: string; chuong: ChuongTruyen[] }> {
  return getJson(`/api/kinh-dich/truyen?id=${encodeURIComponent(id)}`, 'Không tải được truyện');
}

