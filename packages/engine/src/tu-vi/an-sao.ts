// Máy an sao: đọc bảng sao trong data và gọi module tương ứng cách an; trả vị trí mọi sao + nhãn tứ hóa + các vòng
import { CHINH_TINH, LOAI_HOA_THEO_TEN, PHU_TINH, TAP_QUY, TU_HOA, VONG } from './data';
import { anDauQuan, anTuanNam } from './dac-biet';
import { anChomSao, anTuyVi } from './theo-cuc';
import { anTheoCanNam } from './theo-can-nam';
import { anTheoChiNam } from './theo-chi-nam';
import { anTheoGio } from './theo-gio';
import { anTheoNgay } from './theo-ngay';
import { anCungCoDinh, anCungMenhThan, anTheoSaoKhac } from './theo-sao-khac';
import { anTheoThang } from './theo-thang';
import { anVong } from './vong';
import type { BoiCanhAnSao, KetQuaAnSao, LoaiHoa, Sao, TuyChinhTuVi } from './types';

/** Toàn bộ sao đơn (không tính sao của vòng và tứ hóa), theo thứ tự file data */
export const CAC_SAO_AN_SAO: Sao[] = [...CHINH_TINH, ...PHU_TINH, ...TAP_QUY];

/** Máy an sao; `tuyChinh` bật/tắt các sao tùy chọn (sao mang `canTuyChinh` chỉ được an khi tùy chọn đó bật) */
export function anSao(bc: BoiCanhAnSao, tuyChinh: TuyChinhTuVi = {}): KetQuaAnSao {
  const viTri = new Map<string, string[]>();
  const dat = (ten: string, chi: string[]): void => {
    if (viTri.has(ten)) throw new Error(`An sao: ${ten} bị an hai lần`);
    if (chi.length === 0) throw new Error(`An sao: ${ten} không có cung nào`);
    viTri.set(ten, chi);
  };

  // những sao không phụ thuộc sao khác — an ngay
  const conLai: Sao[] = [];
  for (const sao of CAC_SAO_AN_SAO) {
    if (sao.canTuyChinh && !tuyChinh[sao.canTuyChinh]) continue; // sao tùy chọn đang tắt
    switch (sao.anTheo) {
      case 'cục': dat(sao.ten, anTuyVi(sao, bc)); break;
      case 'giờ': dat(sao.ten, anTheoGio(sao, bc)); break;
      case 'tháng': dat(sao.ten, anTheoThang(sao, bc)); break;
      case 'can năm': dat(sao.ten, anTheoCanNam(sao, bc)); break;
      case 'chi năm':
      case 'chi năm + giờ': dat(sao.ten, anTheoChiNam(sao, bc)); break;
      case 'cung cố định': dat(sao.ten, anCungCoDinh(sao, bc)); break;
      case 'cung Mệnh/Thân': dat(sao.ten, anCungMenhThan(sao, bc)); break;
      case 'tuần năm': dat(sao.ten, anTuanNam(sao, bc)); break;
      case 'đẩu quân': dat(sao.ten, anDauQuan(sao, bc)); break;
      default: conLai.push(sao); // chòm sao, theo sao khác, ngày — cần biết vị trí sao gốc trước
    }
  }

  // giải nốt theo phụ thuộc (Tử Vi → Thiên Phủ → chòm; Lộc Tồn → Kình/Đà; Tả Phụ → Tam Thai...)
  let tienTrinh = conLai.length > 0;
  while (conLai.length > 0 && tienTrinh) {
    tienTrinh = false;
    for (let i = conLai.length - 1; i >= 0; i--) {
      const sao = conLai[i]!;
      if (sao.khoiTu !== undefined && !viTri.has(sao.khoiTu)) continue;
      switch (sao.anTheo) {
        case 'chòm sao': dat(sao.ten, anChomSao(sao, viTri)); break;
        case 'theo sao khác': dat(sao.ten, anTheoSaoKhac(sao, viTri)); break;
        case 'ngày': dat(sao.ten, anTheoNgay(sao, bc, viTri)); break;
        default: throw new Error(`An sao: ${sao.ten} không đúng cách an phụ thuộc`);
      }
      conLai.splice(i, 1);
      tienTrinh = true;
    }
  }
  if (conLai.length > 0) {
    throw new Error(`An sao: không an được ${conLai.map((s) => `${s.ten} (cần ${s.khoiTu ?? '?'})`).join(', ')}`);
  }

  // tứ hóa: nhãn gắn vào sao được chỉ định theo can năm
  const hoa = new Map<string, LoaiHoa>();
  for (const tua of TU_HOA) {
    const dich = tua.ma?.[bc.canNam];
    const loai = LOAI_HOA_THEO_TEN[tua.ten];
    if (!dich || !loai || !viTri.has(dich)) throw new Error(`Tứ hóa: can ${bc.canNam} hóa vào sao không có trong lá số`);
    hoa.set(dich, loai);
  }

  // các vòng 12 cung (mỗi sao vòng cũng đưa vào viTri để tra chung)
  const vong = new Map<string, Map<string, string>>();
  for (const v of VONG) {
    const banDo = anVong(v, bc, viTri);
    vong.set(v.ten, banDo);
    for (const [ten, chi] of banDo) dat(ten, [chi]);
  }
  return { viTri, hoa, vong };
}

/** Chi của một sao theo tên; ném lỗi nếu sao không đứng đúng một cung */
export function chiMotSao(kq: KetQuaAnSao, ten: string): string {
  const v = kq.viTri.get(ten);
  if (!v || v.length !== 1) throw new Error(`Sao ${ten} không đứng đúng một cung`);
  return v[0]!;
}
