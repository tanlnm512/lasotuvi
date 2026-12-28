// Lưu niên: 12 cung lưu niên + vòng Thái Tuế, vòng Tướng Tinh + tiểu hạn + lưu diệu + lưu tứ hóa + Đấu quân/lưu tháng + lưu tinh Việt của năm cần xem
import { Lunar, LunarYear } from 'lunar-typescript';
import { chiIndex } from '../engine/can-chi';
import { hanGanZhiToViet } from '../engine/rules';
import { CACH_XU_LY_THANG_NHUAN, DAU_QUAN, LOAI_HOA_THEO_TEN, LUU_DAI_HAN, LUU_DIEU, LUU_NHAT_LUU_THOI, LUU_NIEN, LUU_TINH_VIET, THU_TU_12_CUNG, TIEU_HAN, TU_HOA, VONG } from './data';
import { luuVongTheoNam } from './vong';
import { tuanKhongCua } from './dac-biet';
import { chiTai } from './dung-chung';
import type { DaiHan, KieuLuuThang, LaSoTuVi, LoaiHoa, LuuNienTuViKetQua, SaoVongLuuNien, TuyChinhTuVi } from './types';

const NAM_MIN = 1900;
const NAM_MAX = 2100;

/** Năm lưu niên đổi theo Tết âm lịch: Lưu Mệnh ở cung chi năm, 12 cung lưu niên sắp y như bản mệnh */
export function luuNienTuVi(lsv: LaSoTuVi, nam: number, tuyChinh: Pick<TuyChinhTuVi, 'luuThang'> = {}): LuuNienTuViKetQua {
  if (!Number.isInteger(nam) || nam < NAM_MIN || nam > NAM_MAX) {
    throw new Error(`Năm lưu niên phải là số nguyên từ ${NAM_MIN} đến ${NAM_MAX} (nhận ${nam})`);
  }
  // lấy giữa năm âm lịch: can chi năm không đổi trong suốt năm âm
  const namCanChi = hanGanZhiToViet(Lunar.fromYmd(nam, 6, 1).getYearInGanZhi());
  const [canNam, chiNam] = namCanChi.split(' ') as [string, string];
  const goc = chiIndex(chiNam);
  const tuoiMu = nam - lsv.namAmSinh + 1;
  const tieuHan = tieuHanCuaNam(lsv, tuoiMu);
  const kieuLuuThang = tuyChinh.luuThang ?? DAU_QUAN.macDinh;
  const dauQuan = dauQuanCuaNam(lsv, chiNam, tieuHan?.chi ?? null, kieuLuuThang);
  return {
    nam,
    namCanChi,
    chiNam,
    luuMenhChi: chiNam,
    cacCung: THU_TU_12_CUNG.map((ten, k) => ({
      chi: chiTai(goc + k),
      tenCungLuuNien: `Lưu ${ten}`,
      tenCungBanMenh: tenCungTaiChi(lsv, chiTai(goc + k)),
    })),
    thaiTue: vongTheoNam('Thái Tuế', chiNam),
    tuongTinh: vongTheoNam('Tướng Tinh', chiNam),
    tuoiMu,
    daiHan: daiHanCuaNam(lsv.daiHan, nam),
    tieuHan,
    luuDaiHan: luuDaiHanCuaNam(lsv, nam, tuoiMu),
    luuDieu: anLuuDieu(canNam, chiNam),
    luuTinhViet: anLuuTinhViet(canNam, chiNam),
    dauQuan: dauQuan && { kieu: kieuLuuThang, chi: dauQuan.chi, tenCung: tenCungTaiChi(lsv, dauQuan.chi), cachTinh: dauQuan.cachTinh },
    luuThang: dauQuan
      ? Array.from({ length: 12 }, (_, k) => {
          const chi = chiTai(chiIndex(dauQuan.chi) + k);
          return { thang: k + 1, chi, tenCung: tenCungTaiChi(lsv, chi) };
        })
      : [],
    luuTuHoa: luuTuHoaCuaCan(canNam),
    quyUoc: `${LUU_NIEN.ranhGioiNam} ${LUU_NIEN.thuTuCung} Tuổi mụ: năm sinh tính 1 tuổi. `
      + `Lưu tháng: ${DAU_QUAN.kieu[kieuLuuThang]} ${dauQuan ? '' : '(KHÔNG tính được: năm xem trước năm sinh nên chưa có tiểu hạn) '}${DAU_QUAN.luuThang} `
      + `Tháng nhuận (người sinh tháng nhuận): ${CACH_XU_LY_THANG_NHUAN.map((c) => `${c.ten} → chế độ "${c.cheDoEngine}"`).join('; ')}.`,
  };
}

function luuDaiHanCuaNam(lsv: LaSoTuVi, nam: number, tuoiMu: number): LuuNienTuViKetQua['luuDaiHan'] {
  const han = lsv.daiHan.find((d) => nam >= d.namBatDau && nam <= d.namKetThuc);
  if (!han) return null;
  const namThu = tuoiMu - han.tuoiBatDau + 1;
  const chi = viTriLuuDaiHan(han.chiCung, namThu, lsv.amDuong === 'dương nam' || lsv.amDuong === 'âm nữ');
  return {
    namThu,
    chi,
    tenCung: tenCungTaiChi(lsv, chi),
    goc: { chi: han.chiCung, tenCung: han.tenCung, tuoiBatDau: han.tuoiBatDau, tuoiKetThuc: han.tuoiKetThuc },
    cachTinh: `${LUU_DAI_HAN.cachTinh} ${LUU_DAI_HAN.trangThai} — ${LUU_DAI_HAN.ghiChuEngine}`,
  };
}

/**
 * Vị trí LƯU ĐẠI HẠN của năm thứ k (1..10) của một đại hạn có cung gốc ở chi `gocChi` — truyền thống Việt (Tử Vi Đẩu Số Tân Biên;
 * 5 nguồn văn bản đồng nhất, 29/29 giá trị thí dụ khớp — xem data dai-han-luu-nien.json → luuDaiHan; iztro và cổ thư Wikisource không có):
 * năm 1 = cung gốc; năm 2 và 4 = cung xung chiếu; năm 3 = xung chiếu ∓ 1 cung (dương nam/âm nữ LÙI, âm nam/dương nữ TIẾN);
 * năm 5–10 mỗi năm một cung thuận (dương nam/âm nữ) hoặc nghịch (âm nam/dương nữ); năm 10 về lại cung gốc.
 */
export function viTriLuuDaiHan(gocChi: string, namThu: number, duongNamAmNu: boolean): string {
  if (!Number.isInteger(namThu) || namThu < 1 || namThu > 10) throw new Error(`Năm thứ của đại hạn phải là số nguyên 1..10 (nhận ${namThu})`);
  const g = chiIndex(gocChi);
  const x = g + 6;
  const s = duongNamAmNu ? 1 : -1;
  return chiTai(namThu === 1 ? g : namThu === 2 || namThu === 4 ? x : namThu === 3 ? x - s : x + s * (namThu - 4));
}

/**
 * LƯU NGÀY / LƯU GIỜ (流日 / 流时) của một ngày giờ trong năm lưu niên: lấy cung của LƯU THÁNG kể là mùng 1 rồi thuận chiều mỗi cung một ngày;
 * lấy cung của lưu ngày kể là giờ Tý rồi thuận chiều mỗi cung một giờ (《紫微斗数精成》, hocvienlyso Chương 10, lichngaytot — xem
 * data dau-quan-luu-thang.json → luuNhatLuuThoi). `chiLuuThang` = chi của lưu tháng (xem ketQua.luuThang), `ngayAm` 1..30, `iGio` 0..11 (Tý = 0).
 */
export function luuNhatLuuThoi(chiLuuThang: string, ngayAm: number, iGio: number): { luuNhat: string; luuThoi: string; cachTinh: string } {
  if (!Number.isInteger(ngayAm) || ngayAm < 1 || ngayAm > 30) throw new Error(`Ngày âm lịch phải là số nguyên 1..30 (nhận ${ngayAm})`);
  if (!Number.isInteger(iGio) || iGio < 0 || iGio > 11) throw new Error(`Giờ sinh phải là số nguyên 0..11 (nhận ${iGio})`);
  const goc = chiIndex(chiLuuThang);
  return {
    luuNhat: chiTai(goc + ngayAm - 1),
    luuThoi: chiTai(goc + ngayAm - 1 + iGio),
    cachTinh: `${LUU_NHAT_LUU_THOI.luuNhat.cachTinh} ${LUU_NHAT_LUU_THOI.luuThoi.cachTinh}`,
  };
}

/**
 * THÁNG LƯU HIỆU DỤNG (1..12 — thứ tự trong ketQua.luuThang) của một ngày âm trong NĂM XEM. Ngày rơi vào THÁNG NHUẬN k của năm xem thì
 * chia đôi (《紫微斗数精成》 排盘方法步骤 ⑥② 「在推算斗君流月时，逢闰月则将闰月一分为二，上半月自初一子时起至十五日亥时止，归上月来推查吉凶；
 * 自十六日子时起，至三十日亥时止，则归下个月来推查吉凶」 — data dau-quan-luu-thang.json → thangNhuan.cacCach[0]): mùng 1–15 về tháng k,
 * từ 16 về tháng k+1. `nhuan` = ngày đó thuộc tháng nhuận (kiểm lại với lịch của năm xem).
 */
export function thangLuuCuaNgay(nam: number, thangAm: number, ngayAm: number, nhuan = false): number {
  if (!Number.isInteger(thangAm) || thangAm < 1 || thangAm > 12) throw new Error(`Tháng âm lịch phải là số nguyên 1..12 (nhận ${thangAm})`);
  if (!Number.isInteger(ngayAm) || ngayAm < 1 || ngayAm > 30) throw new Error(`Ngày âm lịch phải là số nguyên 1..30 (nhận ${ngayAm})`);
  if (!nhuan) return thangAm;
  const thangNhuanNamXem = LunarYear.fromYear(nam).getLeapMonth();
  if (thangNhuanNamXem !== thangAm) throw new Error(`Năm ${nam} không có tháng nhuận ${thangAm} (${thangNhuanNamXem ? `tháng nhuận năm đó là ${thangNhuanNamXem}` : 'năm đó không có tháng nhuận'})`);
  if (ngayAm <= 15) return thangAm;
  if (thangAm === 12) throw new Error('Nửa sau của tháng nhuận 12 thuộc tháng Giêng năm sau — chưa tính được trong năm xem này');
  return thangAm + 1;
}

function vongTheoNam(tenVong: string, chiNam: string): SaoVongLuuNien[] {
  const vong = VONG.find((v) => v.ten === tenVong);
  if (!vong) throw new Error(`Data Tử Vi: thiếu vòng "${tenVong}"`);
  return luuVongTheoNam(vong, chiNam);
}

function tenCungTaiChi(lsv: LaSoTuVi, chi: string): string {
  const cung = lsv.cung12.find((c) => c.chi === chi);
  if (!cung) throw new Error(`Lá số không có cung ${chi}`);
  return cung.tenCung;
}

function daiHanCuaNam(daiHan: DaiHan[], nam: number): Pick<DaiHan, 'chiSo' | 'chiCung' | 'tenCung'> | null {
  const han = daiHan.find((d) => nam >= d.namBatDau && nam <= d.namKetThuc);
  return han ? { chiSo: han.chiSo, chiCung: han.chiCung, tenCung: han.tenCung } : null;
}

/** Tiểu hạn (小限): 1 tuổi mụ tại cung khởi theo nhóm chi NĂM SINH, nam thuận nữ nghịch, mỗi năm một cung, chu kỳ 12 năm */
export function tieuHanCuaNam(lsv: LaSoTuVi, tuoiMu: number): NonNullable<LuuNienTuViKetQua['tieuHan']> | null {
  if (!Number.isInteger(tuoiMu) || tuoiMu < TIEU_HAN.tuoiKhoi) return null;
  const chiNamSinh = lsv.namCanChi.split(' ')[1]!;
  const khoi = TIEU_HAN.cungKhoiTheoChiNam[chiNamSinh];
  if (!khoi) throw new Error(`Data Tử Vi: thiếu cung khởi tiểu hạn cho chi năm ${chiNamSinh}`);
  const chieu = lsv.input.gender === 'nam' ? TIEU_HAN.chieu.nam : TIEU_HAN.chieu.nu;
  const buoc = tuoiMu - TIEU_HAN.tuoiKhoi;
  const chi = chiTai(chiIndex(khoi) + (chieu === 'thuận' ? buoc : -buoc));
  const soBuoc = ((buoc % TIEU_HAN.chuKyNam) + TIEU_HAN.chuKyNam) % TIEU_HAN.chuKyNam;
  return {
    tuoiMu,
    chi,
    tenCung: tenCungTaiChi(lsv, chi),
    cachTinh: `1 tuổi mụ tại ${khoi} (chi năm ${chiNamSinh}), ${chieu === 'thuận' ? 'nam thuận' : 'nữ nghịch'}, mỗi năm một cung — năm nay +${soBuoc} cung`,
  };
}

/** An lưu diệu theo CAN/CHI NĂM LƯU NIÊN bằng bảng khai báo (bảng trùng của sao bản mệnh; Kình/Đà = Lộc ± 1 cung) */
export function anLuuDieu(canNam: string, chiNam: string): LuuNienTuViKetQua['luuDieu'] {
  const daAn = new Map<string, string>();
  const kq: LuuNienTuViKetQua['luuDieu'] = [];
  for (const d of LUU_DIEU) {
    let chi: string;
    if (d.anTheo === 'theo sao khác') {
      const goc = daAn.get(d.khoiTu!);
      if (!goc) throw new Error(`Lưu diệu ${d.ten}: chưa an ${d.khoiTu}`);
      chi = chiTai(chiIndex(goc) + d.cach!);
    } else {
      const gt = d.ma![d.anTheo === 'can năm' ? canNam : chiNam];
      if (!gt) throw new Error(`Lưu diệu ${d.ten}: bảng không có ${d.anTheo === 'can năm' ? `can ${canNam}` : `chi ${chiNam}`}`);
      chi = gt;
    }
    daAn.set(d.ten, chi);
    kq.push(d.tenHan ? { ten: d.ten, tenHan: d.tenHan, chi } : { ten: d.ten, chi });
  }
  return kq;
}

/** Giờ sinh 0..11 (Tý = 0) đọc từ chuỗi ngày dương lịch của lá số */
const iGioSinh = (lsv: LaSoTuVi): number => Math.floor((Number(lsv.input.ngayDuong.slice(11, 13)) + 1) / 2) % 12;

/**
 * Đấu quân (斗君) của năm xem = cung giữ tháng Giêng (lưu tháng). Mặc định theo cổ thư 安斗君诀: từ cung có chi năm xem kể tháng Giêng,
 * đếm NGHỊCH đến tháng sinh, tại đó kể giờ Tý đếm THUẬN đến giờ sinh. Trả null khi cách tính dựa trên tiểu hạn mà năm xem chưa có tiểu hạn.
 */
export function dauQuanCuaNam(lsv: LaSoTuVi, chiNamXem: string, chiTieuHan: string | null, kieu: KieuLuuThang): { chi: string; cachTinh: string } | null {
  const buocThang = lsv.thangNhuan.thangHieuDung - 1;
  const iGio = iGioSinh(lsv);
  if (kieu === 'dau-quan') return { chi: chiTai(chiIndex(chiNamXem) - buocThang + iGio), cachTinh: DAU_QUAN.cachTinh };
  if (!chiTieuHan) return null;
  const goc = chiIndex(chiTieuHan);
  const cachTinh = DAU_QUAN.kieu[kieu];
  if (kieu === 'tieu-han-nguoc') return { chi: chiTai(goc - buocThang + iGio), cachTinh };
  if (kieu === 'tieu-han-thuan') return { chi: chiTai(goc + buocThang + iGio), cachTinh };
  return { chi: chiTieuHan, cachTinh };
}

/** An lưu tinh truyền thống Việt theo CAN/CHI NĂM XEM bằng bảng khai báo (Chương 39, Phong Nguyên — iztro không có) */
export function anLuuTinhViet(canNam: string, chiNam: string): LuuNienTuViKetQua['luuTinhViet'] {
  return LUU_TINH_VIET.map((d) => {
    let cacChi: string[];
    if (d.anTheo === 'chi năm') cacChi = [chiTai(chiIndex(d.khoi!) + chiIndex(chiNam) * (d.chieu === 'thuận' ? 1 : -1))];
    else if (d.anTheo === 'tuần năm') cacChi = tuanKhongCua(canNam, chiNam);
    else {
      const gt = d.ma![canNam];
      if (!gt) throw new Error(`Lưu tinh ${d.ten}: bảng không có can ${canNam}`);
      cacChi = gt.split(' ');
    }
    return { ten: d.ten, ...(d.tenHan ? { tenHan: d.tenHan } : {}), cacChi, cachTinh: d.cachTinh, nguon: d.nguon };
  });
}

/** Tứ hóa theo CAN LƯU NIÊN — cùng bảng tứ hóa của lá số (Chương 4 (45): lưu tứ hóa an giống nguyên cục) */
export function luuTuHoaCuaCan(canNam: string): Record<string, LoaiHoa> {
  const kq: Record<string, LoaiHoa> = {};
  for (const tua of TU_HOA) {
    const dich = tua.ma?.[canNam];
    const loai = LOAI_HOA_THEO_TEN[tua.ten];
    if (!dich || !loai) throw new Error(`Lưu tứ hóa: can ${canNam} không có bảng tứ hóa`);
    kq[dich] = loai;
  }
  return kq;
}
