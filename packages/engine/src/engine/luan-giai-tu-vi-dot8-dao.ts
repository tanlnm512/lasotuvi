/**
 * LUẬN GIẢI TỬ VI (đợt 8B) — SÁCH THỨ HAI: 《紫微斗數》 bản 續道藏, phần tính được từ GIỜ SINH:
 * 論小兒時刻應例 (D.thoiKe), 命星時刻度數總論 (D.menhTinhGio), 定時刻例 (D.thamKhao).
 *
 * Sách này dùng hệ sao 十八飛星 và phép an sao riêng, KHÁC hệ 14 chính tinh của engine — để tránh trộn
 * hai hệ, đợt 8B chỉ dùng phần tính được từ giờ sinh (giờ Tý = 23:00–00:59, Sửu = 01:00–02:59, … — cùng
 * cách an Văn Xương/Văn Khúc của engine). Phần khắc (上/中/下) sách KHÔNG định nghĩa ranh giới khắc trong
 * giờ, nên engine in CẢ các phần của giờ sinh và không chọn theo phút — chỉ tham khảo, không gắn nhãn khớp.
 * Đợt 9: phần còn lại của sách (mọi đoạn id `dz9_*`) chỉ in THAM KHẢO vào nhóm `sach2`, không tính.
 *
 * Engine KHÔNG tự đọc câu Hán: chỉ tra `doan` trong data/tu-vi/luan-giai-dot8-dao.json rồi điền tham số
 * vào mẫu chuDe (mauChuDe) theo giờ sinh của lá số — không suy diễn gì thêm.
 *
 * Bản này là port NGUYÊN VĂN của oracle `scripts/tu-vi-luan-dot8-dao-oracle.py` (đặc tả chuẩn, 28/12/2026):
 * trên cùng một lá số, buildLuanDot8Dao phải cho kết quả trùng khớp tuyệt đối với chay() của oracle
 * (id, chuDe, từng dòng dieuKien, trangThai, thứ tự phần tử). Mọi hàm thuần — không dùng Date, không gọi
 * API Node, không đọc file lúc chạy; chạy lại trên cùng đầu vào cho cùng kết quả.
 */
import type { LaSoTuVi } from '../tu-vi/types';
import dot8DaoJson from '../../data/tu-vi/luan-giai-dot8-dao.json';

// ==================== KIỂU DATA (data/tu-vi/luan-giai-dot8-dao.json — engine chỉ đọc) ====================

/** D.han: phần còn lại của sách (đoạn id dz9_* đợt 9 — chỉ tham khảo, đi vào nhóm sach2) */
type NhomDot8Dao = 'D.thoiKe' | 'D.menhTinhGio' | 'D.thamKhao' | 'D.han';

interface DoanDot8Dao {
  nhom: NhomDot8Dao;
  tenMuc: string;
  /** đề mục tiếng Việt — bắt buộc ở đoạn dz9_* (điền mẫu sach2); đoạn cũ chỉ nhóm menhTinhGio dùng */
  tenMucViet?: string;
  /** các chi giờ của câu (thoiKe: nhóm 4 chi; menhTinhGio: một chi duy nhất) */
  chiGio?: string[];
  tenViet?: string;
  /** đề mục chữ Hán của 命星時刻度數總論 (天庫宮, 天貫 …) */
  tenSao?: string;
  /** khóa phần khắc (thuong/trung/ha) và nguyên văn của nó (上四刻, 中刻 …) */
  khac?: string;
  khacNguyenVan?: string;
}

interface DataDot8Dao {
  mauChuDe: Record<string, string>;
  /** chi tiếng Việt → chữ Hán (Tý → 子 …) — thứ tự key = Tý…Hợi, dùng làm danh sách 12 chi giờ */
  anhXaChi: Record<string, string>;
  /** nhãn tiếng Việt của phần khắc (thuong → 'nửa đầu giờ' …) */
  phanKhacViet: Record<string, string>;
  doan: Record<string, DoanDot8Dao>; // 1377 đoạn (dz9_* = 1334), thứ tự chèn = thứ tự file
}

// ==================== API CÔNG KHAI ====================

/** Đoạn đợt 8B ở dạng "gốc": chỉ id + nhom + chủ đề + diễn giải điều kiện. Id này tra vanBan/trich/nguon trong data. */
export interface DoanGocDot8Dao {
  id: string;
  nhom: string;
  chuDe: string;
  dieuKien?: string[];
  trangThai?: 'khớp';
}

export interface KetQuaDot8Dao {
  /** Địa chi của giờ sinh (23:00–00:59 = Tý, 01:00–02:59 = Sửu, …) */
  chiGio: string;
  /** Giờ đồng hồ 0–23 của lá số */
  gioSinh: number;
  /** 論小兒時刻應例 — câu khớp nhóm chi của giờ sinh (đúng 1 câu) */
  thoiKe: DoanGocDot8Dao[];
  /** 命星時刻度數總論 — mọi phần khắc của giờ sinh (tham khảo, không gắn nhãn khớp) */
  menhTinhGio: DoanGocDot8Dao[];
  /** 定時刻例 — tên gọi 12 giờ, chỉ in để tham khảo */
  thamKhao: DoanGocDot8Dao[];
  /** Đợt 9 — phần còn lại của sách thứ hai (mọi đoạn id dz9_*): chỉ in để tham khảo, không tính */
  sach2: DoanGocDot8Dao[];
}

// ==================== DỮ LIỆU (import tĩnh, cast qua unknown đúng MỘT lần) ====================

const D = dot8DaoJson as unknown as DataDot8Dao;
const DOAN = D.doan;
const CHI = Object.keys(D.anhXaChi); // Tý…Hợi

/** Số dư dương kiểu Python (JS % ra số âm với số bị chia âm) */
function duDuong(n: number, m: number): number {
  return ((n % m) + m) % m;
}

/** Khung giờ đồng hồ '23:00–00:59' của giờ chi (khung_gio của oracle). */
function khungGio(chi: string): string {
  const dau = duDuong(2 * CHI.indexOf(chi) - 1, 24);
  const ket = duDuong(dau + 1, 24);
  return `${String(dau).padStart(2, '0')}:00–${String(ket).padStart(2, '0')}:59`;
}

/** Điền tham số vào mẫu chuDe; thiếu tham số hoặc còn sót {…} → throw, không bỏ lặng lẽ. */
function dien(mau: string, tham: Record<string, string | number>): string {
  const s = D.mauChuDe[mau];
  const conThieu = (s.match(/\{([a-zA-Z0-9]+)\}/g) ?? [])
    .map(k => k.slice(1, -1))
    .filter(p => !Object.prototype.hasOwnProperty.call(tham, p));
  if (conThieu.length > 0) throw new Error(`mauChuDe ${mau} thiếu tham số: ${conThieu.join(', ')}`);
  const kq = s.replace(/\{([a-zA-Z0-9]+)\}/g, (_toanBo: string, p: string) => String(tham[p]));
  if (/\{[a-zA-Z0-9]+\}/.test(kq)) throw new Error(`mauChuDe ${mau} còn sót {…} sau khi điền: ${kq}`);
  return kq;
}

/** Đoạn dạng "gốc": id + nhom + chuDe (+ dieuKien / trangThai khi khác None — không có key thì bỏ trống). */
function doan(id: string, chuDe: string, dieuKien?: string[], trangThai?: 'khớp'): DoanGocDot8Dao {
  const d = DOAN[id];
  const kq: DoanGocDot8Dao = { id, nhom: d.nhom, chuDe };
  if (dieuKien !== undefined) kq.dieuKien = dieuKien;
  if (trangThai !== undefined) kq.trangThai = trangThai;
  return kq;
}

/** Giờ đồng hồ 0–23 → địa chi giờ: 23:00–00:59 = Tý, 01:00–02:59 = Sửu, … (cùng cách an Văn Xương/Văn Khúc của engine). */
export function chiGioCuaGio(gio: number): string {
  return CHI[Math.floor((gio + 1) / 2) % 12] as string;
}

// ==================== chay() của oracle — mọi hàm thuần theo giờ sinh của lá số ====================

export function buildLuanDot8Dao(lsv: LaSoTuVi): KetQuaDot8Dao {
  const gio = lsv.gioChuanHoa ?? lsv.input.hour; // đợt 13 — giờ chuẩn hóa +7 (trước đây dùng giờ THÔ, lệch khi tz ≠ 7)
  if (!Number.isInteger(gio) || gio < 0 || gio > 23) throw new Error(`giờ sinh phải là số nguyên 0–23 (nhận ${gio})`);
  const chi = chiGioCuaGio(gio);
  const kq: KetQuaDot8Dao = { chiGio: chi, gioSinh: gio, thoiKe: [], menhTinhGio: [], thamKhao: [], sach2: [] };
  for (const [id, d] of Object.entries(DOAN)) {
    if (d.nhom === 'D.thoiKe') {
      if ((d.chiGio ?? []).includes(chi)) {
        kq.thoiKe.push(
          doan(
            id,
            dien('thoiKe', { chi, gio: khungGio(chi), nhom: (d.chiGio ?? []).join('/') }),
            [
              `giờ sinh ${String(gio).padStart(2, '0')}:xx thuộc giờ ${chi} (${khungGio(chi)}); câu nêu nhóm ${(d.chiGio ?? []).join('/')} → khớp`,
            ],
            'khớp'
          )
        );
      }
    } else if (d.nhom === 'D.menhTinhGio') {
      if ((d.chiGio ?? [''])[0] === chi) {
        kq.menhTinhGio.push(
          doan(
            id,
            dien('menhTinhGio', { tenViet: d.tenViet ?? '', muc: d.tenMucViet ?? '', tenSao: d.tenSao ?? '' }),
            [
              `giờ sinh ${String(gio).padStart(2, '0')}:xx thuộc giờ ${chi} (${khungGio(chi)}); phần khắc nguyên văn: ${d.khacNguyenVan} (${D.phanKhacViet[d.khac ?? '']})`,
              'sách không định nghĩa ranh giới khắc trong giờ → in cả các phần của giờ sinh, không chọn theo phút (tham khảo)',
            ]
          )
        );
      }
    } else if (id.startsWith('dz9_')) {
      // đợt 9 — phần còn lại của sách: hiển thị THAM KHẢO (không tính), chuDe từ mẫu sach2 theo tenMucViet
      kq.sach2.push(doan(id, dien('sach2', { muc: d.tenMucViet ?? '' })));
    } else if (d.nhom === 'D.thamKhao') {
      kq.thamKhao.push(doan(id, dien('thamKhao', { tenViet: d.tenViet ?? '' }), ['tên gọi 12 giờ — chỉ in để tham khảo']));
    } else {
      throw new Error(`nhóm đoạn đợt 8B không biết: ${d.nhom}`);
    }
  }
  return kq;
}
