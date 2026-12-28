import type { Chart, ChartInput } from './types';
import { buildChart } from './index';
import { buildLaSoTuVi, type LaSoTuVi } from '../tu-vi';
import type { TuyChinhTuVi } from '../tu-vi/types';

export type LoaiLaSo = 'tu-binh' | 'tu-vi';
export type KetQuaLaSo = Chart | LaSoTuVi;

export interface LoaiLaSoInfo {
  id: LoaiLaSo;
  ten: string;
  moTa: string;
  /** true = engine tính được đầy đủ */
  sanSang: boolean;
  input: {
    /** Chế độ lịch mặc định hiển thị — người dùng vẫn chọn được dương/âm */
    calendar: 'duong' | 'am';
    canLeap: boolean;
    canTz: boolean;
  };
}

/**
 * Danh mục các loại lá số — nguồn sự thật duy nhất cho CLI/BE/Web hiển thị selector.
 * MỌI loại đều cho người dùng chọn input dương hoặc âm lịch (engine tự chuyển đổi),
 * và đều có tùy chọn múi giờ.
 */
export const CAC_LOAI_LA_SO: LoaiLaSoInfo[] = [
  {
    id: 'tu-binh',
    ten: 'Tử Bình Tứ Trụ',
    moTa: 'Tứ Trụ (Niên/Nguyệt/Nhật/Thời), thập thần, cường nhược, dụng thần, đại vận, lưu niên.',
    sanSang: true,
    input: { calendar: 'duong', canLeap: true, canTz: true },
  },
  {
    id: 'tu-vi',
    ten: 'Tử Vi Đẩu Số',
    moTa: '12 cung Mệnh/Thân, ngũ hành cục, 14 chính tinh, phụ tinh, lục sát, tạp quỹ, 4 vòng 12 cung, tứ hóa theo can năm, đại hạn, lưu niên, quy ước tháng nhuận (giáo trình Minh Tuệ + đối chiếu iztro 2.7.1).',
    sanSang: true,
    input: { calendar: 'duong', canLeap: true, canTz: true },
  },
];

export class LoaiLaSoChuaHoTroError extends Error {
  readonly loai: string;
  readonly goiY: string;

  constructor(loai: string) {
    super(`Loại lá số "${loai}" không tồn tại trong danh mục hỗ trợ.`);
    this.name = 'LoaiLaSoChuaHoTroError';
    this.loai = loai;
    this.goiY = `Các loại hỗ trợ: ${CAC_LOAI_LA_SO.map((l) => l.id).join(', ')}.`;
  }
}

export interface LaSoInput extends ChartInput {
  /** Mặc định 'tu-binh' */
  loai?: LoaiLaSo;
  /** Tùy chọn của lá số Tử Vi (thangNhuan, menhChuTheo, trietLoKongVong…); bỏ qua với Tử Bình */
  tuyChinh?: TuyChinhTuVi;
}

/** Điểm vào duy nhất để lập lá số theo loại */
export function lapLaSo(input: LaSoInput): KetQuaLaSo {
  const loai = input.loai ?? 'tu-binh';
  if (loai === 'tu-binh') return buildChart(input);
  if (loai === 'tu-vi') return buildLaSoTuVi(input, input.tuyChinh);
  throw new LoaiLaSoChuaHoTroError(loai);
}
