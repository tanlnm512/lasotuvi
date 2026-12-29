// 太乙金井局陰陽玄妙論 (Thái Ất Kim Tỉnh Cục) — bảng hình 18 飛星 của 《紫微斗數》續道藏本, cắt máy từ bản này và
// đối chiếu bản 涵芬樓 (Kanripo KR5h0055) — data/tu-vi/thai-vat-kim-tinh.json sinh bởi scripts/tu-vi-dot12-kim-tinh.py:
// BỘ 1 (đợt 12) — 12 đồ theo 12 chi GIỜ sinh (DT 1483–1623 / KR 1168–1274); BỘ 2 (đợt 12b) — 12 đồ theo 12 chi TRẦN
// không chữ 時: 酉屬陰…申陽 (DT 1627–1743 / KR 1291–1342).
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

// ─── Đợt 12b: BỘ 2 — 12 đồ bảng hình theo CHI TRẦN (năm chi), không chữ 時: 酉屬陰…申陽 (DT 1627–1743 / KR 1291–1342) ───
export interface DoKimTinhChiTran {
  readonly id: string;              // 'kt2_<chi Hán>' — ví dụ 'kt2_子'
  readonly chiTran: string;         // tên Việt chuẩn của repo: 'Tý'…
  readonly dong: readonly number[]; // các dòng bản thảo wikisource của đồ (dòng nhãn + các dòng nội dung làm phẳng)
  readonly chuHan: string;          // nguyên văn của đồ, giữ đúng ký tự bản chép — không dịch (bảng hình)
  readonly ghiChu: string;          // GHI_CHU_THEO_CHI_TRAN (+ ' — ' + TRUNG_BO_1 nếu trùng nội dung bộ 1)
}

export const GHI_CHU_THEO_CHI_TRAN = 'bảng hình theo chi trần — tham khảo, không tính';
export const TRUNG_BO_1 = 'trùng nội dung bộ 1 sau chuẩn hóa';
/** Biên bộ 2 trong hai bản thảo — quyUoc đợt 12 đã ghi trước khi cắt. */
const BIEN_BO_2 = { dt: [1627, 1743] as const, kr: [1291, 1342] as const };
const CHI_TRAN_HAN = '子丑寅卯辰巳午未申酉戌亥'; // thứ tự chi trần của data (子→亥)

const chuanHoa = (s: string): string =>
  [...s.replace(/[\s　()¶]/g, '')].map((c) => ({ '禄': '祿', '阴': '陰', '隂': '陰', '峕': '時' })[c] ?? c).join('');
const boChuNguHanh = (s: string): string => [...s].filter((c) => !'木土水金火'.includes(c)).join(''); // chú ngũ hành chỉ có ở đồ 卯 bộ 1
const noiDung = (chuHan: string): string => chuanHoa(chuHan.split('\n').slice(1).join('\n'));        // bỏ dòng nhãn

function kiemDoChiTran(x: unknown, viTri: string): DoKimTinhChiTran {
  if (typeof x !== 'object' || x === null) throw new Error(`Data 太乙金井局: ${viTri} phải là đối tượng`);
  const d = x as Record<string, unknown>;
  const id = d['id'];
  if (typeof id !== 'string' || !new RegExp(`^kt2_[${CHI_TRAN_HAN}]$`).test(id)) throw new Error(`Data 太乙金井局: ${viTri} id phải là 'kt2_<chi Hán>'`);
  const chiTran = d['chiTran'];
  if (typeof chiTran !== 'string' || chiTran === '') throw new Error(`Data 太乙金井局: ${id} thiếu tên chiTran Việt`);
  const dong = d['dong'];
  if (!Array.isArray(dong) || dong.length < 2 || !dong.every((so) => typeof so === 'number' && Number.isInteger(so) && so >= 1))
    throw new Error(`Data 太乙金井局: ${id} 'dong' phải là mảng số dòng >= 1`);
  for (let i = 1; i < dong.length; i++) if (dong[i] <= dong[i - 1]) throw new Error(`Data 太乙金井局: ${id} 'dong' phải tăng dần`);
  const chuHan = d['chuHan'];
  if (typeof chuHan !== 'string' || chuHan === '' || !chuHan.includes(id.slice(4)))
    throw new Error(`Data 太乙金井局: ${id} thiếu nguyên văn chuHan (phải chứa chi trần ${id.slice(4)})`);
  const ghiChu = d['ghiChu'];
  if (ghiChu !== GHI_CHU_THEO_CHI_TRAN && ghiChu !== `${GHI_CHU_THEO_CHI_TRAN} — ${TRUNG_BO_1}`)
    throw new Error(`Data 太乙金井局: ${id} ghiChu phải là "${GHI_CHU_THEO_CHI_TRAN}" (± " — ${TRUNG_BO_1}")`);
  return { id, chiTran, dong: [...dong], chuHan, ghiChu };
}

const CAC_DO_CT_JSON: unknown = ktJson['theoChiTran'];
if (!Array.isArray(CAC_DO_CT_JSON)) throw new Error('Data 太乙金井局: thiếu mảng "theoChiTran"');
const CAC_DO_CT = CAC_DO_CT_JSON.map((x, i) => kiemDoChiTran(x, `đồ chi trần thứ ${i + 1}`));
if (CAC_DO_CT.length !== 12) throw new Error(`Data 太乙金井局: phải đủ 12 đồ chi trần (thấy ${CAC_DO_CT.length})`);
if (new Set(CAC_DO_CT.map((d) => d.id)).size !== 12) throw new Error('Data 太乙金井局: id đồ chi trần bị trùng');
if (new Set(CAC_DO_CT.map((d) => d.chiTran)).size !== 12) throw new Error('Data 太乙金井局: chiTran bị trùng');
if (CAC_DO_CT.map((d) => d.id.slice(4)).join('') !== CHI_TRAN_HAN) throw new Error('Data 太乙金井局: 12 đồ chi trần phải theo đúng thứ tự 子丑寅卯辰巳午未申酉戌亥');

// khi nạp: ghiChu "trùng bộ 1" phải khớp thực tế (chuẩn hoá như cutter: bỏ chú ngũ hành, quy 禄→祿, bỏ khoảng trắng/ngoặc)
const NOI_DUNG_BO_1 = new Set(THAI_VAT_KIM_TINH.map((d) => boChuNguHanh(noiDung(d.chuHan))));
for (const d of CAC_DO_CT) {
  if (NOI_DUNG_BO_1.has(noiDung(d.chuHan)) !== d.ghiChu.includes(TRUNG_BO_1))
    throw new Error(`Data 太乙金井局: ${d.id} ghiChu không khớp mức trùng nội dung với bộ 1`);
}

// khi nạp: phủ kín biên bộ 2 — dòng nào trong biên cũng phải nằm trong bangNguyenVan (đã cắt) hoặc boQua (kèm lý do)
const DONG_DA_CUT = (ban: 'DT' | 'KR'): Set<number> => {
  const [d1, d2] = ban === 'DT' ? BIEN_BO_2.dt : BIEN_BO_2.kr;
  const kq = new Set<number>();
  for (const row of (ktJson['bangNguyenVan'] as string).split('\n')) {
    const m = new RegExp(`^${ban} (\\d+): `).exec(row);
    if (!m) continue;
    const so = Number(m[1]);
    if (so >= d1 && so <= d2) kq.add(so);
  }
  return kq;
};
const BO_QUA_JSON: unknown = ktJson['boQua'];
if (!Array.isArray(BO_QUA_JSON)) throw new Error('Data 太乙金井局: thiếu mảng "boQua"');
const DA_PHU: Record<'DT' | 'KR', Set<number>> = { DT: DONG_DA_CUT('DT'), KR: DONG_DA_CUT('KR') };
for (const e of BO_QUA_JSON) {
  const q = e as Record<string, unknown>;
  const ban = q['ban'];
  if (ban !== 'DT' && ban !== 'KR') throw new Error('Data 太乙金井局: boQua.ban phải là "DT" hoặc "KR"');
  const dongQ = q['dong'];
  if (!Array.isArray(dongQ) || !dongQ.every((so) => typeof so === 'number' && Number.isInteger(so) && so >= 1))
    throw new Error('Data 太乙金井局: boQua.dong phải là mảng số dòng >= 1');
  if (typeof q['lyDo'] !== 'string' || q['lyDo'] === '') throw new Error(`Data 太乙金井局: boQua ${ban} thiếu lý do`);
  const [d1, d2] = ban === 'DT' ? BIEN_BO_2.dt : BIEN_BO_2.kr;
  for (const so of dongQ) {
    if (so < d1 || so > d2) throw new Error(`Data 太乙金井局: boQua ${ban} ${so} nằm ngoài biên bộ 2`);
    if (DA_PHU[ban].has(so)) throw new Error(`Data 太乙金井局: dòng ${ban} ${so} bị tính hai lần (cắt + boQua)`);
    DA_PHU[ban].add(so);
  }
}
for (const ban of ['DT', 'KR'] as const) {
  const [d1, d2] = ban === 'DT' ? BIEN_BO_2.dt : BIEN_BO_2.kr;
  for (let so = d1; so <= d2; so++)
    if (!DA_PHU[ban].has(so)) throw new Error(`Data 太乙金井局: dòng ${ban} ${so} trong biên bộ 2 không được cắt cũng không nằm trong boQua`);
}

/** 12 đồ 太乙金井局 theo chi TRẦN, đúng thứ tự 子丑寅卯辰巳午未申酉戌亥. Bảng hình tham khảo — không tính. */
export const THEO_CHI_TRAN: readonly DoKimTinhChiTran[] = CAC_DO_CT;

const THEO_CHI_TRAN_MAP: ReadonlyMap<string, DoKimTinhChiTran> = new Map(THEO_CHI_TRAN.map((d) => [d.chiTran, d]));

/** Đồ Kim Tỉnh theo chi TRẦN (tên Việt 'Tý'…'Hợi') — chỉ để hiển thị tham khảo; chi trần lạ thì ném lỗi. */
export function kimTinhTheoChiTran(chiTran: string): DoKimTinhChiTran {
  const d = THEO_CHI_TRAN_MAP.get(chiTran);
  if (!d) throw new Error(`太乙金井局: không có đồ cho chi trần "${chiTran}" — chỉ có 12 đồ theo chi trần (${THEO_CHI_TRAN.map((x) => x.chiTran).join(' ')})`);
  return d;
}
