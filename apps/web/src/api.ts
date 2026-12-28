import type {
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

/** Lưu niên Tử Vi của một năm: 12 cung lưu niên + vòng Thái Tuế, vòng Tướng Tinh (+ lưu ngày/giờ nếu có `them`) */
export async function layLuuNienTuVi(input: ChartInput, nam: number, tuyChinh?: TuyChinhTuVi, them?: ThemLuuNgay): Promise<{ luuNien: LuuNienTuViKetQua; luuNgay?: KetQuaLuuNgay }> {
  const res = await fetch('/api/tu-vi/luu-nien', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ input, nam, tuyChinh, ...(them ? { them } : {}) }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error((data as { error?: string }).error ?? `Lỗi máy chủ (${res.status})`);
  return data as { luuNien: LuuNienTuViKetQua; luuNgay?: KetQuaLuuNgay };
}

/** Luận giải Tử Vi Đẩu Số theo 《紫微斗數全書》: đối chiếu tên sao, 12 cung, đại hạn + lưu niên của `nam` (mặc định năm hiện tại ở BE) */
export async function layLuanGiaiTuVi(input: LaSoInput, tuyChinh?: TuyChinhTuVi, nam?: number): Promise<LuanGiaiTuVi> {
  const res = await fetch('/api/tu-vi/luan-giai', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ input, tuyChinh, nam }),
  });
  const data = await res.json();
  if (!res.ok) throw new Error((data as { error?: string }).error ?? `Lỗi máy chủ (${res.status})`);
  return (data as { luanGiaiTuVi: LuanGiaiTuVi }).luanGiaiTuVi;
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

