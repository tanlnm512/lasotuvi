import { Solar, Lunar } from 'lunar-typescript';
import type { Chart, ChartInput, Pillar, DaVanEntry, LiuNienEntry } from './types';
import { DAI_VAN_RULES, hanGanZhiToViet, tietKhiToViet } from './rules';
import { tangCanCuaChi, naAm, canNguHanh } from './can-chi';
import { thapThanCuaCan, thapThanCuaTangCan } from './thap-than';
import { mapTruongSinh } from './truong-sinh';
import { trangThaiVuongTuong } from './vuong-tuong';
import { danhGiaThanCuongNhuoc } from './than-cuong-nhuoc';
import { chonDungThan } from './dung-than';
import { buildLuanGiai, buildTuSu } from './luan-giai';
import { anThanSat } from '../than-sat';
import { anMenhCung } from './menh-cung';
import { anThanCung, anThaiTuc } from './thai-tuc';

export * from './types';
export { anMenhCung } from './menh-cung';
export { anThanCung, anThaiTuc } from './thai-tuc';
export {
  CAC_LOAI_LA_SO,
  lapLaSo,
  LoaiLaSoChuaHoTroError,
  type LoaiLaSo,
  type LoaiLaSoInfo,
  type LaSoInput,
  type KetQuaLaSo,
} from './loai-la-so';
export {
  buildLaSoTuVi,
  laSoTuViTomTat,
  luuNienTuVi,
  luanLuuThangTuVi,
  anSao,
  chiMotSao,
  anDaiHan,
  huongDaiHan,
  thangHieuDung,
  laDuongNamAmNu,
  chiTuyVi,
  nguHanhCucCuaCung,
  luuVongTheoNam,
  CAC_SAO_AN_SAO,
  DANH_MUC_SAO,
  CHE_DO_THANG_NHUAN,
  CHE_DO_THANG_NHUAN_CT,
  CHE_DO_THANG_NHUAN_MAC_DINH,
  LOAI_HOA_THEO_TEN,
  THU_TU_12_CUNG,
  type LaSoTuVi,
  type CungTuVi,
  type DaiHan,
  type LuuNienTuViKetQua,
  type ThangLuan,
  type SaoTatCa,
  type VongCung,
  type TuyChinhTuVi,
  type CheDoThangNhuan,
  type ThongTinThangNhuan,
  type LoaiHoa,
  type NhomSao,
  type Sao,
  type CungLuuNien,
  type SaoVongLuuNien,
  type Vong,
} from '../tu-vi';
export { buildLaSoPhiTinh, type LaSoPhiTinh, type CungPhiTinh } from '../tu-vi/phi-tinh'; // đợt 9b — lá số 十八飛星 (Thập Bát Phi Tinh)
export { khuyenNghiCuaDoan, type ToneKhuyenNghi } from '../tu-vi/khuyen-nghi';
export { GIAO_KHOA, XEP_HANG_SAO, giaoKhoaCung, type GiaoKhoaCung } from '../tu-vi/giao-khoa'; // đợt 11 — giáo khoa bổ ngữ cảnh
export { LUAN_HAN_QUAN_3, luanHanThamKhao, type DoanLuanHan } from '../tu-vi/luan-han-quan-3'; // đợt 11 — luận hạn 《全書》卷三 (tham khảo) // đợt 11 — bảng mẫu câu khuyến nghị theo tone + nhóm chủ đề (mẫu do người lập bảng đặt, xem ghi chú METHOD-HEURISTIC trong module)
export {
  luanHanDaiHan,
  LUAN_HAN_DANH_GIA,
  LUAN_HAN_BO_QUA,
  LUAN_HAN_GHI_CHU_BO_QUO,
  type DoanHanDanhGia,
  type HanDanhGia,
  type DongDanhGia,
  type DongBoQua,
} from '../tu-vi/luan-han-quan-3-danh-gia'; // đợt 12 — máy hóa luận hạn 卷三 (行限宫歌 + 所忌诀) theo đại hạn
export { buildBaiLuanTuVi } from '../tu-vi/bai-luan'; // đợt 15 — bài luận Tử Vi: composer chọn + xếp mảnh luận có sẵn (kiểu BaiLuanTuVi… đã xuất qua `export * from './types'` ở trên)
export {
  dauQuanCuaNam,
  anLuuTinhViet,
  viTriLuuDaiHan,
  luuNhatLuuThoi,
  thangLuuCuaNgay,
  tuanKhongCua,
  DAU_QUAN,
  CAC_KIEU_LUU_THANG,
  LUU_TINH_VIET,
  LUU_DAI_HAN,
  LUU_NHAT_LUU_THOI,
  CACH_XU_LY_THANG_NHUAN,
  SAO_TUY_CHINH,
  type KieuLuuThang,
  type KieuSaoTuyChinh,
  type DinhNghiaLuuTinhViet,
} from '../tu-vi';
export { buildBaoCaoNam, type BaoCaoNam, type ThangBaoCao, type QueNam, type LucHanh } from '../bao-cao-nam';
export { buildLuanGiaiVanNam, VAN_NAM_LUAN } from './luan-giai-van-nam'; // kiểu LuanGiaiVanNam… đã xuất qua `export * from './types'` ở trên
export { buildLuanGiaiTuVi, TU_VI_LUAN } from './luan-giai-tu-vi'; // kiểu LuanGiaiTuVi… đã xuất qua `export * from './types'` ở trên
export { buildLuanDot8Dao, type DoanGocDot8Dao, type KetQuaDot8Dao } from './luan-giai-tu-vi-dot8-dao'; // đợt 8B — kiểu riêng không nằm trong types.ts nên xuất kèm
export {
  buildLuanVanThang,
  VAN_THANG_LUAN,
  type VanThangLuanData,
  type DoanVanThang,
  type ThangEntry,
  type VanThangKetQua,
} from './luan-giai-van-thang'; // đợt 10 — luận vận tháng của năm xem (12 tháng theo tiết khí)
export {
  phongThuyNam,
  phongThuyNamCaNhan,
  type HuongNam,
  type SaoOcung,
  type PhongThuyNamKetQua,
} from './phong-thuy-nam'; // đợt 10 — hướng phong thủy năm (年神方位) + mệnh quẻ cá nhân
export {
  anThanSat,
  tamHoi,
  cauGiaoViTri,
  nguyenThanViTri,
  thapAchDaiBaiDanh,
  thaiTueLuuNien,
  type ThanSatLine,
  type TamHoiKetQua,
  type SaoThaiTue,
} from '../than-sat';
export {
  BAT_QUAI,
  QUE_64,
  TEN_TRUYEN_DOC_LAP,
  NGUON_KINH_DICH,
  DIBAN_THOAN_VAN_NGON,
  queTheoSo,
  queTuCua,
  haoTuCua,
  thoanTruyenCua,
  vanNgonCua,
  truyenDocLap,
  tuLieuQue,
  type BatQuai,
  type Que,
  type QueTu,
  type HaoTuLine,
  type DoanTruyen,
  type ChuongTruyen,
  type IdTruyenDocLap,
  type TuLieuQue,
} from '../kinh-dich';

import { chuanHoaMuiGio } from './mui-gio';

function lapPillar(
  tenTru: Pillar['tenTru'],
  can: string,
  chi: string,
  nhatCan: string
): Pillar {
  const tc = tangCanCuaChi(chi);
  const na = naAm(can, chi);
  return {
    tenTru,
    can,
    chi,
    tangCan: tc,
    naAm: na.ten,
    naAmNguHanh: na.nguHanh,
    thapThan: thapThanCuaCan(nhatCan, can),
    thapThanTangCan: thapThanCuaTangCan(nhatCan, tc),
    truongSinh: mapTruongSinh(can)[chi],
  };
}

export function buildChart(input: ChartInput): Chart {
  if (input.hour === undefined || input.hour === null || Number.isNaN(input.hour)) {
    throw new Error('Giờ sinh là bắt buộc để an thời trụ. Hãy cung cấp giờ sinh chính xác.');
  }
  const t = chuanHoaMuiGio(input);

  let solar: Solar;
  if (input.calendar === 'am') {
    const leap = input.date.leap ?? false;
    // lunar-typescript: tháng âm dương lịch quy ước tháng nhuận là số âm
    const lunarMonth = leap ? -input.date.month : input.date.month;
    const lunar = Lunar.fromYmdHms(t.y, lunarMonth, t.d, t.h, t.min, 0);
    solar = lunar.getSolar();
  } else {
    solar = Solar.fromYmdHms(t.y, t.m, t.d, t.h, t.min, 0);
  }
  const lunar = solar.getLunar();
  const ec = lunar.getEightChar();
  // sect=1: chuẩn kinh điển — ngày đổi tại giờ Tý (23:00), Tý muộn tính theo NGÀY KẾ TIẾP
  ec.setSect(1);

  const nienCan = hanGanZhiToViet(ec.getYearGan());
  const nienChi = hanGanZhiToViet(ec.getYearZhi());
  const nguyetCan = hanGanZhiToViet(ec.getMonthGan());
  const nguyetChi = hanGanZhiToViet(ec.getMonthZhi());
  const nhatCan = hanGanZhiToViet(ec.getDayGan());
  const nhatChi = hanGanZhiToViet(ec.getDayZhi());
  const thoiCan = hanGanZhiToViet(ec.getTimeGan());
  const thoiChi = hanGanZhiToViet(ec.getTimeZhi());

  const tuTru = {
    nien: lapPillar('niên', nienCan, nienChi, nhatCan),
    nguyet: lapPillar('nguyệt', nguyetCan, nguyetChi, nhatCan),
    nhat: lapPillar('nhật', nhatCan, nhatChi, nhatCan),
    thoi: lapPillar('thời', thoiCan, thoiChi, nhatCan),
  };

  // Đại vận — lunar-typescript gender: 1 = nam, 0 = nữ; sect=1 (3 ngày = 1 năm)
  const genderCode = input.gender === 'nam' ? 1 : 0;
  const yun = ec.getYun(genderCode, 1);
  const forward = yun.isForward();
  const amDuongCanNam = ['Giáp', 'Bính', 'Mậu', 'Canh', 'Nhâm'].includes(nienCan) ? 'dương' : 'âm';
  const lyDo = `Năm sinh can ${amDuongCanNam} + ${input.gender === 'nam' ? 'nam' : 'nữ'} → đại vận ${forward ? 'THUẬN' : 'NGHỊCH'} (${DAI_VAN_RULES.source.split('—')[0].trim()})`;

  const daiVanRaw = yun.getDaYun(9); // chỉ số 0 là giai đoạn trước khi đắp vận (không có trụ)
  const namSinh = solar.getYear();
  const daiVan: DaVanEntry[] = daiVanRaw.slice(1).map((dy, i) => ({
    chiSo: i + 1,
    canChi: hanGanZhiToViet(dy.getGanZhi()),
    startAge: dy.getStartAge(),
    endAge: dy.getEndAge(),
    // tuổi mụ bắt đầu từ năm sinh + startAge - 1 (đối chiếu LiuNian.getYear() của thư viện)
    startYear: namSinh + dy.getStartAge() - 1,
    endYear: namSinh + dy.getEndAge() - 1,
  }));

  const luuNienRaw = daiVanRaw[1]?.getLiuNian(10) ?? [];
  const luuNien: LiuNienEntry[] = luuNienRaw.map((ln) => ({
    nam: ln.getYear(),
    tuoi: ln.getAge(),
    canChi: hanGanZhiToViet(ln.getGanZhi()),
  }));

  // Cường nhược + dụng thần
  const chi4 = [nienChi, nguyetChi, nhatChi, thoiChi];
  const can4 = [nienCan, nguyetCan, nhatCan, thoiCan];
  const can3 = can4.filter((_, i) => i !== 2);
  const cuongNhuoc = danhGiaThanCuongNhuoc(nhatCan, nguyetChi, chi4, can3);
  const dungThan = chonDungThan(nhatCan, cuongNhuoc.verdict, can4, chi4);

  // Nhật can trường sinh tại 12 chi + vượng tương
  const nhatCanTruongSinh = mapTruongSinh(nhatCan);
  const vtFull = trangThaiVuongTuong(nguyetChi, canNguHanh(nhatCan));

  // Cảnh báo gần tiết khí (thư viện tính tiết khí theo khung UTC+8)
  const canhBao: string[] = [];
  // đợt 13 — quy nowMs sang khung +8 để cùng khung với mốc tiết khí (trước đây lệch 1h)
  const nowMs = Date.UTC(t.y, t.m - 1, t.d, t.h, t.min) + 3600_000;
  for (const [tenHan, s] of Object.entries(lunar.getJieQiTable())) {
    const ten = tietKhiToViet(tenHan);
    const jieMs = Date.UTC(s.getYear(), s.getMonth() - 1, s.getDay(), s.getHour(), s.getMinute());
    const chenhLechPhut = Math.abs(nowMs - jieMs) / 60_000;
    if (chenhLechPhut <= 60) {
      canhBao.push(
        `Thời điểm sinh chỉ cách ranh giới tiết khí "${ten}" ~${Math.round(chenhLechPhut)} phút. ` +
          `Nguồn tính tiết khí của lunar-typescript mốc theo khung UTC+8 — hãy kiểm chứng ngày sinh trước khi kết luận trụ tháng.`
      );
    }
  }

  const amThang = lunar.getMonth();
  const ngayAm =
    `${lunar.getDay()}/${Math.abs(amThang)}/${lunar.getYear()}` + (amThang < 0 ? ' (tháng nhuận)' : '');

  const chart: Chart = {
    loai: 'tu-binh',
    input: {
      ...input,
      ngayDuong: solar.toYmdHms(),
      ngayAm,
    },
    tuTru,
    thaiNguyen: hanGanZhiToViet(ec.getTaiYuan()),
    menhCung: anMenhCung(nguyetChi, thoiChi, nienCan),
    ...anThaiTuc(tuTru),
    thanCung: anThanCung(nguyetCan, nguyetChi, thoiChi),
    vanMay: { huongDaiVan: forward ? 'thuận' : 'nghịch', lyDo, daiVan, luuNien },
    thanCuongNhuoc: cuongNhuoc,
    dungThan,
    tuSu: [],
    luanGiai: [],
    thanSat: [],
    nhatCanTruongSinh,
    vuongTuong: { mua: vtFull.mua, trangThai: vtFull.trangThai },
    quyUoc: {
      tyMuon: 'Sinh 23:00–23:59 (Tý muộn): theo chuẩn kinh điển đổi ngày tại giờ Tý — trụ nhật/thời tính theo NGÀY KẾ TIẾP (EightChar sect=1). Trường phái Tý muộn giữ ngày hiện tại dùng sect=2 và cần cấu hình lại.',
      doTuoiDapVan: 'Đắp đại vận theo quy ước cổ 3 ngày = 1 năm (lunar-typescript sect=1)',
      ranhGioiThang: 'Trụ tháng đổi tại TIẾT KHÍ (không phải mùng 1 tháng âm lịch) — chuẩn 《渊海子平》',
      thaiNguyen:
        'Thai nguyên dùng phép phổ biến "can tháng tiến 1, chi tháng tiến 3" (lunar-typescript getTaiYuan). Lưu ý nguồn: ' +
        'phép này KHÔNG thấy trong bản Wikisource của 《淵海子平》 và 《三命通會》; 《三命通會》"論胎元" ghi một phép khác ' +
        '(lấy ngày cách sinh 300 ngày — cùng can chi với ngày sinh). Mệnh cung thì có nguồn cổ thư đầy đủ (《三命通會》卷二 論坐命宮).',
    },
    canhBao,
  };
  chart.thanSat = anThanSat(chart);
  chart.luanGiai = buildLuanGiai(chart);
  chart.tuSu = buildTuSu(chart);
  return chart;
}
