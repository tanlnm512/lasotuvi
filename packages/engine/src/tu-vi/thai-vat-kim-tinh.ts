// 太乙金井局陰陽玄妙論 (Thái Ất Kim Tỉnh Cục) — 12 đồ bảng hình 18 飛星 theo 12 chi GIỜ sinh, cắt máy từ
// 《紫微斗數》續道藏本 và đối chiếu bản 涵芬樓 (Kanripo KR5h0055) — data/tu-vi/thai-vat-kim-tinh.json
// sinh bởi scripts/tu-vi-dot12-kim-tinh.py.
// CHỈ HIỂN THỊ THAM KHẢO: bảng hình đã bị làm phẳng thành dòng chữ — giữ nguyên dòng, KHÔNG dựng lại lưới ô,
// KHÔNG suy ra cung nào chứa sao nào, KHÔNG tính, KHÔNG nối API/web (ghiChu 'bảng hình — tham khảo, không tính').
import ktJson from '../../data/tu-vi/thai-vat-kim-tinh.json';

export interface DoKimTinh {
  readonly id: string;              // 'kt_<chi Hán>' — ví dụ 'kt_卯'
  readonly chi: string;             // tên Việt chuẩn của repo: 'Mão'…
  readonly dong: readonly number[]; // các dòng bản thảo wikisource của đồ (dòng nhãn + các dòng nội dung làm phẳng)
  readonly chuHan: string;          // nguyên văn của đồ, giữ đúng ký tự bản chép — không dịch (bảng hình)
  readonly ghiChu: string;          // luôn là 'bảng hình — tham khảo, không tính'
}

export const GHI_CHU_KIM_TINH = 'bảng hình — tham khảo, không tính';

function kiemDo(x: unknown, viTri: string): DoKimTinh {
  if (typeof x !== 'object' || x === null) throw new Error(`Data 太乙金井局: ${viTri} phải là đối tượng`);
  const d = x as Record<string, unknown>;
  const id = d['id'];
  if (typeof id !== 'string' || !/^kt_[\u4e00-\u9fff]$/.test(id)) throw new Error(`Data 太乙金井局: ${viTri} id phải là 'kt_<chi Hán>'`);
  const chi = d['chi'];
  if (typeof chi !== 'string' || chi === '') throw new Error(`Data 太乙金井局: ${id} thiếu tên chi Việt`);
  const dong = d['dong'];
  if (!Array.isArray(dong) || dong.length < 2 || !dong.every((so) => typeof so === 'number' && Number.isInteger(so) && so >= 1))
    throw new Error(`Data 太乙金井局: ${id} 'dong' phải là mảng số dòng >= 1`);
  for (let i = 1; i < dong.length; i++) if (dong[i] <= dong[i - 1]) throw new Error(`Data 太乙金井局: ${id} 'dong' phải tăng dần`);
  const chuHan = d['chuHan'];
  if (typeof chuHan !== 'string' || chuHan === '' || !chuHan.includes(id.slice(3)))
    throw new Error(`Data 太乙金井局: ${id} thiếu nguyên văn chuHan (phải chứa chi ${id.slice(3)})`);
  if (d['ghiChu'] !== GHI_CHU_KIM_TINH) throw new Error(`Data 太乙金井局: ${id} ghiChu phải là "${GHI_CHU_KIM_TINH}"`);
  return { id, chi, dong: [...dong], chuHan, ghiChu: d['ghiChu'] };
}

const CAC_DO_JSON: unknown = ktJson['do'];
if (!Array.isArray(CAC_DO_JSON)) throw new Error('Data 太乙金井局: thiếu mảng "do"');
const CAC_DO = CAC_DO_JSON.map((x, i) => kiemDo(x, `đồ thứ ${i + 1}`));
if (CAC_DO.length !== 12) throw new Error(`Data 太乙金井局: phải đủ 12 đồ (thấy ${CAC_DO.length})`);
const IDS = new Set(CAC_DO.map((d) => d.id));
if (IDS.size !== 12) throw new Error('Data 太乙金井局: id đồ bị trùng');
const CHIS = new Set(CAC_DO.map((d) => d.chi));
if (CHIS.size !== 12) throw new Error('Data 太乙金井局: chi bị trùng');

/** 12 đồ 太乙金井局 theo thứ tự sách (卯辰巳午未申時陽 — 酉戌亥子丑寅時陰). Bảng hình tham khảo — không tính. */
export const THAI_VAT_KIM_TINH: readonly DoKimTinh[] = CAC_DO;

const THEO_CHI: ReadonlyMap<string, DoKimTinh> = new Map(THAI_VAT_KIM_TINH.map((d) => [d.chi, d]));

/** Đồ Kim Tỉnh theo chi GIỜ sinh (tên Việt 'Tý'…'Hợi') — chỉ để hiển thị tham khảo; chi lạ thì ném lỗi. */
export function kimTinhTheoChi(chi: string): DoKimTinh {
  const d = THEO_CHI.get(chi);
  if (!d) throw new Error(`太乙金井局: không có đồ cho chi "${chi}" — chỉ có 12 đồ theo chi giờ (${THAI_VAT_KIM_TINH.map((x) => x.chi).join(' ')})`);
  return d;
}
