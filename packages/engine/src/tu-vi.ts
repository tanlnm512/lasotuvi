import { Solar, Lunar } from 'lunar-typescript';
import type { ChartInput } from './engine/types';
import { chuanHoaMuiGio } from './engine/mui-gio';
import { canThang, canNguHanh, naAm } from './engine/can-chi';
import { CAN, CHI, hanGanZhiToViet } from './engine/rules';
import { anSao, chiMotSao } from './tu-vi/an-sao';
import {
  CHE_DO_THANG_NHUAN,
  CHE_DO_THANG_NHUAN_CT,
  CHE_DO_THANG_NHUAN_MAC_DINH,
  CHINH_TINH,
  DANH_MUC_SAO,
  DAI_HAN,
  GIO_CHI_SO_1,
  LUU_NIEN,
  MENH_THAN_CHU,
  MUC_DO_SANG,
  QUY_UOC_TY_MUON,
  SAO_TUY_CHINH,
  TEN_CUC,
  TEN_HOA_LINH,
  THU_TU_12_CUNG,
  VONG,
  maDoSang,
} from './tu-vi/data';
import { anDaiHan, huongDaiHan } from './tu-vi/dai-han';
import { luuNienTuVi } from './tu-vi/luu-nien';
import { thangHieuDung } from './tu-vi/thang-nhuan';
import { laDuongNamAmNu, tenAmDuong } from './tu-vi/theo-am-duong';
import { nguHanhCucCuaCung } from './tu-vi/theo-cuc';
import { saoVongTai } from './tu-vi/vong';
import type {
  BoiCanhAnSao,
  ChuSao,
  CungTuVi,
  KetQuaAnSao,
  KieuMenhChu,
  LaSoTuVi,
  LoaiHoa,
  SaoTatCa,
  TuyChinhTuVi,
  Vong,
  VongCung,
} from './tu-vi/types';

/** 12 phụ tinh của bản MVP + thứ tự cũ trong trường phuTinh — giữ nguyên để không vỡ code đang dùng */
const PHU_TINH_MVP = [
  'Lộc Tồn', 'Kình Dương', 'Đà La', 'Văn Xương', 'Văn Khúc', 'Tả Phụ',
  'Hữu Bật', 'Thiên Mã', 'Hỏa Tinh', 'Linh Tinh', 'Hồng Loan', 'Thiên Hỷ',
];
const THU_TU_HOA: LoaiHoa[] = ['Lộc', 'Quyền', 'Khoa', 'Kỵ'];
/** Tên vòng trong data ứng với mỗi trường của cung.vong */
const TEN_VONG: Record<keyof VongCung, string> = {
  truongSinh: 'Trường Sinh',
  bacSi: 'Bác Sĩ',
  thaiTue: 'Thái Tuế',
  tuongTinh: 'Tướng Tinh',
};

/** idx1: 1..12 đếm thuận từ Dần = 1 → trả về chi tương ứng */
const chiTuSo = (idx1: number): string => CHI[(2 + idx1 - 1) % 12]!;

/** Vị trí chi theo chỉ số 0..12 với Tý = 0 */
const idxChi = (chi: string): number => CHI.indexOf(chi);

/** URL trong một dòng dẫn nguồn "… (https://…), truy cập …" */
const urlTrongNguon = (dong: string): string => dong.match(/\((https?:\/\/[^)]+)\)/)?.[1] ?? dong;

/** Mệnh chủ / Thân chủ: tra bảng 12 chi của cổ thư; "Hỏa Linh" = vị trí cả Hỏa Tinh lẫn Linh Tinh */
function chuSao(kq: KetQuaAnSao, tenChu: 'Mệnh chủ' | 'Thân chủ', bang: Record<string, string>, theo: KieuMenhChu, chiTra: string, phuongAnKhac?: ChuSao['phuongAnKhac']): ChuSao {
  const ten = bang[chiTra]!;
  const viTri = ten === TEN_HOA_LINH ? ['Hỏa Tinh', 'Linh Tinh'].flatMap((t) => kq.viTri.get(t) ?? []) : kq.viTri.get(ten) ?? [];
  if (!viTri.length) throw new Error(`${tenChu}: không tìm thấy vị trí sao ${ten} trong lá số`);
  // nguồn: con trỏ ngắn (khẩu quyết + dẫn nguồn đầy đủ nằm trong data/tu-vi/menh-than-chu.json)
  return { ten, theo, chiTra, viTri, ...(phuongAnKhac ? { phuongAnKhac } : {}), nguon: `data/tu-vi/menh-than-chu.json — ${[...new Set(MENH_THAN_CHU.nguon.map(urlTrongNguon))].join(' · ')}` };
}

export function buildLaSoTuVi(input: ChartInput, tuyChinh: TuyChinhTuVi = {}): LaSoTuVi {
  // 1) Chuẩn hóa về ngày âm + giờ chi (múi giờ về +7 trước khi đổi lịch)
  const t = chuanHoaMuiGio(input);
  let solar: Solar;
  if (input.calendar === 'duong') {
    solar = Solar.fromYmdHms(t.y, t.m, t.d, t.h, t.min, 0);
  } else {
    const leap = input.date.leap ?? false;
    const lunarMonth = leap ? -input.date.month : input.date.month;
    solar = Lunar.fromYmdHms(t.y, lunarMonth, t.d, t.h, t.min, 0).getSolar();
  }
  const lunar = solar.getLunar();
  const amThang = lunar.getMonth();
  const laThangNhuan = amThang < 0;
  const ngayAm = lunar.getDay();
  const namAm = lunar.getYear();
  const cheDo = tuyChinh.thangNhuan ?? CHE_DO_THANG_NHUAN_MAC_DINH;
  const thang = thangHieuDung(Math.abs(amThang), laThangNhuan, ngayAm, cheDo);
  const namCanChi = hanGanZhiToViet(lunar.getYearInGanZhi()); // năm Tết (không phải Lập Xuân)
  const [namCan, nienChi] = namCanChi.split(' ');
  const iGio = Math.floor((t.h + 1) / 2) % 12; // Tý=0
  const gio1 = GIO_CHI_SO_1[CHI[iGio]!]!;

  // 2) An Mệnh & Thân (Bài 1): idx1 đếm thuận từ Dần = 1
  const menhIdx1 = (((thang - gio1) % 12) + 12) % 12 + 1; // Mệnh = (tháng − giờ) + 1
  const thanIdx1 = (((thang + gio1 - 2) % 12) + 12) % 12 + 1; // Thân = (tháng + giờ) − 1
  const menhChi = chiTuSo(menhIdx1);
  const thanChi = chiTuSo(thanIdx1);

  // 3) Can của cung Mệnh (Ngũ Hổ Độn từ can năm) + Ngũ hành cục (nạp âm của cung Mệnh, Bài 6)
  const menhCan = canThang(namCan, menhChi);
  const tuNaAm = naAm(menhCan, menhChi).ten;
  const soCuc = nguHanhCucCuaCung(menhCan, menhChi);

  // 4) An toàn bộ sao + 4 vòng bằng máy an sao (bảng trong data/tu-vi/)
  const boiCanh: BoiCanhAnSao = {
    iGio,
    thang,
    ngay: ngayAm,
    canNam: namCan,
    chiNam: nienChi,
    cuc: soCuc,
    menhChi,
    thanChi,
    gioiTinh: input.gender,
    duongNamAmNu: laDuongNamAmNu(namCan, input.gender),
  };
  const kq = anSao(boiCanh, tuyChinh);
  const daiHan = anDaiHan(boiCanh, namAm);
  // Mệnh chủ: mặc định theo chi năm sinh (Toàn Tập QNB) — đổi được bằng tùy chọn; Thân chủ luôn theo chi năm sinh
  const menhChuTheo = tuyChinh.menhChuTheo ?? MENH_THAN_CHU.menhChuMacDinh;
  const chiMenhChu = menhChuTheo === 'chi năm sinh' ? nienChi : menhChi;
  const chiCachKhac = menhChuTheo === 'chi năm sinh' ? 'chi cung Mệnh' : 'chi năm sinh';
  const menhChu = chuSao(kq, 'Mệnh chủ', MENH_THAN_CHU.menhChu, menhChuTheo, chiMenhChu, {
    theo: chiCachKhac,
    ten: MENH_THAN_CHU.menhChu[chiCachKhac === 'chi năm sinh' ? nienChi : menhChi]!,
    chiTra: chiCachKhac === 'chi năm sinh' ? nienChi : menhChi,
  });
  const thanChu = chuSao(kq, 'Thân chủ', MENH_THAN_CHU.thanChu, 'chi năm sinh', nienChi);
  const huong = huongDaiHan(boiCanh);

  // 5) 12 cung từ Mệnh (thuận, Bài 1) — gán sao vào cung theo chi
  const menhIdx0 = idxChi(menhChi);
  const cacVong = (Object.keys(TEN_VONG) as Array<keyof VongCung>).map((k) => ({ k, vong: timVong(TEN_VONG[k]!), banDo: banDoVong(kq, TEN_VONG[k]!) }));
  const cung12: CungTuVi[] = [];
  for (let i = 0; i < 12; i++) {
    const chi = CHI[(menhIdx0 + i) % 12]!;
    const taiCung = (ten: string): boolean => kq.viTri.get(ten)?.includes(chi) ?? false;
    let vong: VongCung = { truongSinh: '', bacSi: '', thaiTue: '', tuongTinh: '' };
    for (const { k, vong: v, banDo } of cacVong) vong = { ...vong, [k]: saoVongTai(banDo, chi, v.sao) };
    const saoTatCa: SaoTatCa[] = DANH_MUC_SAO.filter((s) => taiCung(s.ten)).map((s) => {
      const hoa = kq.hoa.get(s.ten);
      const muc = maDoSang(s.ten, chi);
      return { ten: s.ten, tenHan: s.tenHan, nhom: s.nhom, ...(hoa ? { hoa } : {}), ...(muc ? { doSang: MUC_DO_SANG[muc].ten } : {}) };
    });
    const phuTinh = PHU_TINH_MVP.filter(taiCung);
    for (const loai of THU_TU_HOA) {
      const biHoa = [...kq.hoa].find(([, l]) => l === loai);
      if (biHoa && taiCung(biHoa[0])) phuTinh.push(`${biHoa[0]} hóa ${loai}`);
    }
    const hanCung = daiHan.find((d) => d.chiCung === chi);
    if (!hanCung) throw new Error(`Không tìm thấy cung hạn cho ${chi}`);
    cung12.push({
      tenCung: THU_TU_12_CUNG[i]!,
      sao: CHINH_TINH.filter((s) => taiCung(s.ten)).map((s) => s.ten),
      chi,
      can: canThang(namCan, chi),
      phuTinh,
      cuThan: chi === thanChi,
      saoTatCa,
      vong,
      daiHan: hanCung,
    });
  }

  const amThangStr = `${ngayAm}/${Math.abs(amThang)}/${namAm}` + (laThangNhuan ? ' (tháng nhuận)' : '');
  const amDuong = tenAmDuong(namCan, input.gender);

  return {
    loai: 'tu-vi',
    gioChuanHoa: t.h, // đợt 13 — giờ đã chuẩn hóa +7 (input.hour là giờ thô theo tz)
    input: { ...input, ngayDuong: solar.toYmdHms(), ngayAm: amThangStr },
    namCanChi,
    menhCung: { chi: menhChi, can: menhCan },
    thanCung: { chi: thanChi, can: canThang(namCan, thanChi) },
    cuc: { ten: TEN_CUC[soCuc]!, so: soCuc, tuNaAm },
    cung12,
    viTriSao: Object.fromEntries(CHINH_TINH.map((s) => [s.ten, chiMotSao(kq, s.ten)])),
    phuTinhSao: Object.fromEntries(PHU_TINH_MVP.map((ten) => [ten, chiMotSao(kq, ten)])),
    quyUoc: [
      'Mệnh/Thân an theo công thức Bài 1 (thuận tháng từ Dần; Mệnh nghịch giờ, Thân thuận giờ) — đã kiểm chứng bằng bài thơ Thân cư 12 giờ.',
      `Ngũ hành cục = nạp âm của cung Mệnh: ${menhCan} ${menhChi} → ${tuNaAm} → ${TEN_CUC[soCuc]} Cục (${soCuc}).`,
      'An Tử Vi theo công thức Bài 7 (mượn a ≤ 5, đếm từ Dần, a lẻ lùi / a chẵn tiến).',
      '14 chính tinh an theo Bài 7 (chòm Tử Vi, chiều nghịch) + Bài 8 (Thiên Phủ đối xứng trục Dần–Thân, chòm thuận).',
      `Đại hạn: khởi từ cung Mệnh, tuổi mụ khởi = số cục (${soCuc}), mỗi cung ${DAI_HAN.soNamMoiCung} năm; ${amDuong} → ${huong}. `
        + 'Năm bắt đầu = năm âm lịch sinh + tuổi mụ − 1 (cổ thư Toàn Tập mục 49).',
      `${CHE_DO_THANG_NHUAN_CT[cheDo].moTa} (chế độ "${CHE_DO_THANG_NHUAN_CT[cheDo].ten}"; ${CHE_DO_THANG_NHUAN_CT[cheDo].nguon}).`,
      QUY_UOC_TY_MUON,
      `${LUU_NIEN.ranhGioiNam} ${LUU_NIEN.thuTuCung}`,
      'Khác biệt trường phái (engine theo giáo trình, iztro làm khác): Hỏa–Linh đếm theo dương nam/âm nữ (Bài 14); Giải Thần an cùng Phượng Các (Bài 13); '
        + 'Triệt Không tính theo tháng (Bài 15); Hóa Khoa tuổi Nhâm = Thiên Phủ (Bài 10).',
      `Mệnh chủ lấy theo ${menhChuTheo} (${MENH_THAN_CHU.menhChuTheo[menhChuTheo]}); Thân chủ theo ${MENH_THAN_CHU.thanChuCach}.`,
      'Độ sáng sao (Miếu/Vượng/Đắc/Lợi/Bình/Bất/Hãm) theo bảng 庙旺得地… của 《紫微斗數全書》卷二 — chỉ sao có trong bảng cổ thư mới có trường doSang.',
      ...(tuyChinh.trietLoKongVong
        ? ['Tùy chọn đang bật: an thêm Triệt Lộ + Không Vong (截路空亡) theo CAN năm sinh — cổ thư 《紫微斗數全書》卷二 安截路空亡诀 (甲己申酉宫，乙庚午未宫，丙辛辰巳宫，丁壬寅卯宫，戊癸子丑宫); sao Triệt Không mặc định (an theo tháng, Bài 15) vẫn được an.']
        : []),
    ],
    namAmSinh: namAm,
    amDuong,
    menhChu,
    thanChu,
    huongDaiHan: huong,
    daiHan,
    viTriSaoTatCa: Object.fromEntries(kq.viTri),
    tuHoa: Object.fromEntries(kq.hoa),
    thangNhuan: { thangAm: Math.abs(amThang), laThangNhuan, thangHieuDung: thang, cheDo, cacCheDo: CHE_DO_THANG_NHUAN.map((k) => ({ kieu: k, ten: CHE_DO_THANG_NHUAN_CT[k].ten })) },
    quyUocThangNhuan: CHE_DO_THANG_NHUAN_CT[cheDo].ten,
  };
}

function timVong(ten: string): Vong {
  const v = VONG.find((x) => x.ten === ten);
  if (!v) throw new Error(`Data Tử Vi: thiếu vòng "${ten}"`);
  return v;
}

function banDoVong(kq: KetQuaAnSao, ten: string): Map<string, string> {
  const m = kq.vong.get(ten);
  if (!m) throw new Error(`An sao: không có vòng "${ten}"`);
  return m;
}

export function laSoTuViTomTat(lsv: LaSoTuVi): string {
  const menh = lsv.cung12[0]!;
  return (
    `Mệnh an ${lsv.menhCung.can} ${lsv.menhCung.chi} (${lsv.cuc.ten} Cục) — cư Thân tại ${lsv.thanCung.chi}. ` +
    `Sao tại cung Mệnh: ${menh.sao.join(', ') || 'vô chính tinh'}. ` +
    `14 chính tinh: ${Object.entries(lsv.viTriSao).map(([s, c]) => `${s}@${c}`).join(', ')}.`
  );
}

// giữ các helper dùng kiểm chứng
export { idxChi, CAN, CHI, canNguHanh };

// ── type + hàm mới (barrel ở src/engine/index.ts nối sau) ──
export type {
  AnTheo,
  BoiCanhAnSao,
  CheDoThangNhuan,
  Chieu,
  ChieuAmDuong,
  ChuSao,
  CungLuuNien,
  DaiHan,
  KetQuaAnSao,
  KieuLuuThang,
  KieuMenhChu,
  KieuSaoTuyChinh,
  LoaiHoa,
  MaDoSang,
  LuuNienTuViKetQua,
  NhomSao,
  Sao,
  SaoCuaVong,
  SaoTatCa,
  SaoVongLuuNien,
  ThongTinCheDoThangNhuan,
  ThongTinThangNhuan,
  TuyChinhTuVi,
  Vong,
  VongCung,
} from './tu-vi/types';
export type { LaSoTuVi, CungTuVi } from './tu-vi/types';
export { luuNienTuVi, tieuHanCuaNam, anLuuDieu, luuTuHoaCuaCan, dauQuanCuaNam, anLuuTinhViet, viTriLuuDaiHan, luuNhatLuuThoi, thangLuuCuaNgay } from './tu-vi/luu-nien';
export { luanLuuThangTuVi, type ThangLuan } from './tu-vi/luu-thang-luan'; // đợt 10 — luận lưu tháng (流月) của một năm xem
export { anSao, chiMotSao, CAC_SAO_AN_SAO } from './tu-vi/an-sao';
export {
  DANH_MUC_SAO,
  DAU_QUAN,
  CAC_KIEU_LUU_THANG,
  DO_SANG_THEO_SAO,
  LUU_DIEU,
  LUU_DIEU_GHI_CHU,
  LUU_TINH_VIET,
  LUU_DAI_HAN,
  LUU_NHAT_LUU_THOI,
  CACH_XU_LY_THANG_NHUAN,
  MENH_THAN_CHU,
  MUC_DO_SANG,
  TIEU_HAN,
  type DinhNghiaLuuDieu,
  type DinhNghiaLuuTinhViet,
  CHE_DO_THANG_NHUAN,
  CHE_DO_THANG_NHUAN_CT,
  CHE_DO_THANG_NHUAN_MAC_DINH,
  LOAI_HOA_THEO_TEN,
  THU_TU_12_CUNG,
  maDoSang,
} from './tu-vi/data';
export { anDaiHan, huongDaiHan } from './tu-vi/dai-han';
export { tuanKhongCua } from './tu-vi/dac-biet';
export { thangHieuDung } from './tu-vi/thang-nhuan';
export { laDuongNamAmNu } from './tu-vi/theo-am-duong';
export { chiTuyVi, nguHanhCucCuaCung } from './tu-vi/theo-cuc';
export { luuVongTheoNam } from './tu-vi/vong';
export { SAO_TUY_CHINH } from './tu-vi/data';
