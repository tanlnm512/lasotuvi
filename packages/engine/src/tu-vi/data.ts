// Nạp + kiểm tra cấu trúc toàn bộ data Tử Vi (data/tu-vi/*.json) một lần khi load; lệch cấu trúc thì ném lỗi ngay.
import tuViJson from '../../data/tu-vi/tu-vi.json';
import saoTheoCucJson from '../../data/tu-vi/sao-theo-cuc.json';
import saoPhuTinhJson from '../../data/tu-vi/sao-phu-tinh.json';
import saoTapQuyJson from '../../data/tu-vi/sao-tap-quy.json';
import saoVongJson from '../../data/tu-vi/sao-vong-12-cung.json';
import tuHoaJson from '../../data/tu-vi/tu-hoa.json';
import daiHanJson from '../../data/tu-vi/dai-han-luu-nien.json';
import thangNhuanJson from '../../data/tu-vi/thang-nhuan.json';
import menhThanChuJson from '../../data/tu-vi/menh-than-chu.json';
import doSangJson from '../../data/tu-vi/do-sang.json';
import tieuHanLuuDieuJson from '../../data/tu-vi/tieu-han-luu-dieu.json';
import dauQuanLuuThangJson from '../../data/tu-vi/dau-quan-luu-thang.json';
import { CAN, CHI } from '../engine/rules';
import type {
  Chieu, ChieuAmDuong, CheDoThangNhuan, KieuLuuThang, KieuMenhChu, KieuSaoTuyChinh, LoaiHoa, MaDoSang, NhomSao, Sao, SaoCuaVong,
  ThongTinCheDoThangNhuan, Vong,
} from './types';

const NHOM_SAO: readonly NhomSao[] = ['chính tinh', 'phụ tinh', 'lục sát', 'tạp quỹ', 'lộc-quyền-khoa-kỵ', 'vòng-12-cung'];
const AN_THEO: readonly Sao['anTheo'][] = [
  'cục', 'chòm sao', 'giờ', 'tháng', 'can năm', 'chi năm', 'chi năm + giờ', 'ngày', 'theo sao khác',
  'cung cố định', 'cung Mệnh/Thân', 'tuần năm', 'đẩu quân', 'vòng',
];
const AN_THEO_VONG: readonly Vong['anTheo'][] = ['theo cục', 'theo sao khác', 'chi năm'];
const CHIEU: readonly Chieu[] = ['thuận', 'nghịch'];
/** Sao tùy chọn — khóa phải là một trường boolean của TuyChinhTuVi */
export const SAO_TUY_CHINH: readonly KieuSaoTuyChinh[] = ['trietLoKongVong'];
export const CAC_KIEU_LUU_THANG: readonly KieuLuuThang[] = ['dau-quan', 'tieu-han-nguoc', 'tieu-han-thuan', 'tieu-han'];
export const LOAI_HOA_THEO_TEN: Readonly<Record<string, LoaiHoa>> = { 'Hóa Lộc': 'Lộc', 'Hóa Quyền': 'Quyền', 'Hóa Khoa': 'Khoa', 'Hóa Kỵ': 'Kỵ' };
/** Giá trị đặc biệt của trường khoi: lấy chi năm sinh làm gốc */
export const CHI_NAM = 'chi năm';
export const CHE_DO_THANG_NHUAN: readonly CheDoThangNhuan[] = ['theo-so-thang', 'nua-thang', 'thang-sau'];

function doiTuong(v: unknown, truong: string): Record<string, unknown> {
  if (typeof v !== 'object' || v === null || Array.isArray(v)) throw new Error(`Data Tử Vi: "${truong}" phải là đối tượng`);
  return v as Record<string, unknown>;
}

function chuoi(v: unknown, truong: string): string {
  if (typeof v !== 'string' || v.trim() === '') throw new Error(`Data Tử Vi: trường "${truong}" phải là chuỗi không rỗng`);
  return v;
}

function chuoiHoacNull(v: unknown, truong: string): string | null {
  return v === undefined || v === null ? null : chuoi(v, truong);
}

function soNguyen(v: unknown, truong: string): number {
  if (typeof v !== 'number' || !Number.isInteger(v)) throw new Error(`Data Tử Vi: trường "${truong}" phải là số nguyên`);
  return v;
}

function mang(v: unknown, truong: string): unknown[] {
  if (!Array.isArray(v)) throw new Error(`Data Tử Vi: trường "${truong}" phải là mảng`);
  return v;
}

function banGhiChuoi(v: unknown, truong: string): Record<string, string> {
  const o = doiTuong(v, truong);
  for (const [k, x] of Object.entries(o)) chuoi(x, `${truong}.${k}`);
  return o as Record<string, string>;
}

function banGhiSo(v: unknown, truong: string): Record<string, number> {
  const o = doiTuong(v, truong);
  for (const [k, x] of Object.entries(o)) soNguyen(x, `${truong}.${k}`);
  return o as Record<string, number>;
}

function motTrong<T extends string>(v: unknown, cacGiaTri: readonly T[], truong: string): T {
  const s = chuoi(v, truong);
  const tim = cacGiaTri.find((c) => c === s);
  if (!tim) throw new Error(`Data Tử Vi: trường "${truong}" = "${s}" không thuộc {${cacGiaTri.join(', ')}}`);
  return tim;
}

function tuyChon<T>(v: unknown | undefined, truong: string, ham: (x: unknown, t: string) => T): T | undefined {
  return v === undefined || v === null ? undefined : ham(v, truong);
}

function kiemTraChi(chi: string, truong: string): string {
  if (!CHI.includes(chi)) throw new Error(`Data Tử Vi: "${truong}" = "${chi}" không phải địa chi`);
  return chi;
}

function kiemTraDanhSachChi(danhSach: string, truong: string): string {
  const cacChi = danhSach.split(' ');
  if (cacChi.length === 0 || cacChi.some((c) => !CHI.includes(c))) throw new Error(`Data Tử Vi: "${truong}" = "${danhSach}" không phải danh sách địa chi`);
  return danhSach;
}

function docChieuAmDuong(v: unknown, truong: string): ChieuAmDuong {
  const o = doiTuong(v, truong);
  return {
    duongNamAmNu: motTrong(o.duongNamAmNu, CHIEU, `${truong}.duongNamAmNu`),
    amNamDuongNu: motTrong(o.amNamDuongNu, CHIEU, `${truong}.amNamDuongNu`),
  };
}

function docSao(goc: unknown): Sao {
  const s = doiTuong(goc, 'sao');
  const ten = chuoi(s.ten, 'sao.ten');
  const t = (f: string): string => `${ten}.${f}`;
  return {
    ten,
    tenHan: tuyChon(s.tenHan, t('tenHan'), chuoi),
    tenKhac: tuyChon(s.tenKhac, t('tenKhac'), (v, x) => mang(v, x).map((e) => chuoi(e, x))),
    tenIztroVi: tuyChon(s.tenIztroVi, t('tenIztroVi'), chuoi),
    nhom: motTrong(s.nhom, NHOM_SAO, t('nhom')),
    anTheo: motTrong(s.anTheo, AN_THEO, t('anTheo')),
    khoi: tuyChon(s.khoi, t('khoi'), (v, x) => (chuoi(v, x) === CHI_NAM ? CHI_NAM : kiemTraChi(chuoi(v, x), x))),
    chieu: tuyChon(s.chieu, t('chieu'), (v, x) => motTrong(v, CHIEU, x)),
    chieuAmDuong: tuyChon(s.chieuAmDuong, t('chieuAmDuong'), docChieuAmDuong),
    khoiTu: tuyChon(s.khoiTu, t('khoiTu'), chuoi),
    cach: tuyChon(s.cach, t('cach'), soNguyen),
    lech: tuyChon(s.lech, t('lech'), soNguyen),
    latGuongQua: tuyChon(s.latGuongQua, t('latGuongQua'), (v, x) => kiemTraChi(chuoi(v, x), x)),
    ma: tuyChon(s.ma, t('ma'), (v, x) => {
      const b = banGhiChuoi(v, x);
      const laTuHoa = s.nhom === 'lộc-quyền-khoa-kỵ'; // bảng tứ hóa: can → tên sao
      for (const [k, gt] of Object.entries(b)) {
        const khoa = s.anTheo === 'can năm' ? CAN.includes(k) : s.anTheo === 'chi năm' ? CHI.includes(k) : /^(?:[1-9]|1[0-2])$/.test(k);
        if (!khoa) throw new Error(`Data Tử Vi: khóa "${x}.${k}" không khớp cách an "${s.anTheo}"`);
        if (!laTuHoa) kiemTraDanhSachChi(gt, `${x}.${k}`);
      }
      return b;
    }),
    maNhomChi: tuyChon(s.maNhomChi, t('maNhomChi'), (v, x) => {
      const b = banGhiChuoi(v, x);
      for (const [k, gt] of Object.entries(b)) {
        if (k.split(' ').some((c) => !CHI.includes(c))) throw new Error(`Data Tử Vi: khóa "${x}.${k}" không phải nhóm địa chi`);
        kiemTraChi(gt, `${x}.${k}`);
      }
      return b;
    }),
    congThuc: tuyChon(s.congThuc, t('congThuc'), chuoi),
    bangDoiChieu: tuyChon(s.bangDoiChieu, t('bangDoiChieu'), (v, x) => {
      const b = banGhiChuoi(v, x);
      for (const [k, gt] of Object.entries(b)) {
        kiemTraChi(k, `${x}.${k}`);
        kiemTraChi(gt, `${x}.${k}`);
      }
      return b;
    }),
    viDu: tuyChon(s.viDu, t('viDu'), mang),
    khoQuyet: chuoiHoacNull(s.khoQuyet, t('khoQuyet')),
    nguonGiaoTrinh: chuoiHoacNull(s.nguonGiaoTrinh, t('nguonGiaoTrinh')),
    nguonIztro: chuoiHoacNull(s.nguonIztro, t('nguonIztro')),
    ghiChu: typeof s.ghiChu === 'string' ? s.ghiChu : '',
    canTuyChinh: tuyChon(s.canTuyChinh, t('canTuyChinh'), (v, x) => motTrong(v, SAO_TUY_CHINH, x)),
  };
}

function kiemTraNguon(s: Sao): void {
  if (s.nguonIztro === null && s.nguonGiaoTrinh === null) throw new Error(`Data Tử Vi: sao "${s.ten}" không có nguồn nào`);
  if (s.khoQuyet !== null && s.nguonGiaoTrinh === null) throw new Error(`Data Tử Vi: sao "${s.ten}" có khoQuyet nhưng thiếu nguonGiaoTrinh`);
  if (s.canTuyChinh !== undefined && !s.nguonGiaoTrinh?.includes('cổ thư')) throw new Error(`Data Tử Vi: sao tùy chọn "${s.ten}" phải dẫn nguồn cổ thư`);
}

function docVong(goc: unknown): Vong {
  const v = doiTuong(goc, 'vong');
  const ten = chuoi(v.ten, 'vong.ten');
  const t = (f: string): string => `${ten}.${f}`;
  const chieu = tuyChon(v.chieu, t('chieu'), (x, y) => motTrong(x, CHIEU, y));
  const khoiTu = tuyChon(v.khoiTu, t('khoiTu'), chuoi);
  const anTheo = motTrong(v.anTheo, AN_THEO_VONG, t('anTheo'));
  if (anTheo === 'chi năm' && !chieu) throw new Error(`Data Tử Vi: vòng "${ten}" an theo chi năm phải có chiều`);
  if (anTheo === 'theo sao khác' && !khoiTu) throw new Error(`Data Tử Vi: vòng "${ten}" an theo sao khác phải có khoiTu`);
  const sao = mang(v.sao, t('sao')).map((g, i) => {
    const s = doiTuong(g, t(`sao[${i}]`));
    const cuaVong = { ...docSao(g), vong: chuoi(s.vong, `vong.ten.sao[${i}].vong`), thuTu: soNguyen(s.thuTu, `thuTu`) };
    if (cuaVong.vong !== ten) throw new Error(`Data Tử Vi: sao "${cuaVong.ten}" khai vòng "${cuaVong.vong}" nhưng nằm trong vòng "${ten}"`);
    return cuaVong;
  });
  if (sao.length !== 12) throw new Error(`Data Tử Vi: vòng "${ten}" phải đủ 12 sao (hiện ${sao.length})`);
  return {
    ten,
    anTheo,
    khoiTu,
    maCuc: tuyChon(v.maCuc, t('maCuc'), (x, y) => {
      const b = banGhiChuoi(x, y);
      for (const [k, gt] of Object.entries(b)) {
        if (!['2', '3', '4', '5', '6'].includes(k)) throw new Error(`Data Tử Vi: khóa "${y}.${k}" phải là số cục 2..6`);
        kiemTraChi(gt, `${y}.${k}`);
      }
      return b;
    }),
    maNhomChi: tuyChon(v.maNhomChi, t('maNhomChi'), (x, y) => {
      const b = banGhiChuoi(x, y);
      for (const gt of Object.values(b)) kiemTraChi(gt, y);
      return b;
    }),
    chieu,
    chieuAmDuong: tuyChon(v.chieuAmDuong, t('chieuAmDuong'), docChieuAmDuong),
    khoQuyet: chuoiHoacNull(v.khoQuyet, t('khoQuyet')),
    nguonGiaoTrinh: chuoiHoacNull(v.nguonGiaoTrinh, t('nguonGiaoTrinh')),
    nguonIztro: chuoiHoacNull(v.nguonIztro, t('nguonIztro')),
    ghiChu: typeof v.ghiChu === 'string' ? v.ghiChu : '',
    sao,
  };
}

function docNhomSao(goc: unknown, truong: string): Sao[] {
  const ds = mang(goc, truong).map(docSao);
  const tenDaCo = new Set<string>();
  for (const s of ds) {
    kiemTraNguon(s);
    if (tenDaCo.has(s.ten)) throw new Error(`Data Tử Vi: trùng tên sao "${s.ten}" trong ${truong}`);
    tenDaCo.add(s.ten);
  }
  return ds;
}

// ── tu-vi.json: Mệnh/Thân, cục, Tử Vi ──
const TV = doiTuong(tuViJson, 'tu-vi.json');
chuoi(TV.source, 'tu-vi.source');
const CHI_THU_TU = mang(TV.chiThuTu, 'chiThuTu').map((c) => kiemTraChi(chuoi(c, 'chiThuTu'), 'chiThuTu'));
if (CHI_THU_TU.join(' ') !== CHI.join(' ')) throw new Error('Data Tử Vi: chiThuTu phải đúng 12 chi theo thứ tự Tý..Hợi');

export const THU_TU_12_CUNG: string[] = (() => {
  const a = doiTuong(TV.anMenhThan, 'anMenhThan');
  const tt = mang(doiTuong(a.thuTu12Cung, 'anMenhThan.thuTu12Cung').tuMenh, 'thuTu12Cung.tuMenh').map((c) => chuoi(c, 'tuMenh'));
  if (tt.length !== 12 || new Set(tt).size !== 12) throw new Error('Data Tử Vi: thuTu12Cung.tuMenh phải đủ 12 tên cung khác nhau');
  return tt;
})();
export const QUY_TAC_MENH_THAN: string = chuoi(doiTuong(TV.anMenhThan, 'anMenhThan').congThuc, 'anMenhThan.congThuc');
export const GIO_CHI_SO_1: Record<string, number> = (() => {
  const b = banGhiSo(TV.gioChiSo1, 'gioChiSo1');
  for (const [k, v] of Object.entries(b)) {
    kiemTraChi(k, 'gioChiSo1');
    if (v < 1 || v > 12) throw new Error(`Data Tử Vi: gioChiSo1.${k} phải trong 1..12`);
  }
  return b;
})();
export const MA_NGU_HANH_CUC: Record<string, number> = (() => {
  const b = banGhiSo(doiTuong(TV.nguHanhCuc, 'nguHanhCuc').ma, 'nguHanhCuc.ma');
  for (const v of Object.values(b)) if (v < 2 || v > 6) throw new Error('Data Tử Vi: nguHanhCuc.ma phải là số cục 2..6');
  return b;
})();
export const TEN_CUC: Record<number, string> = { 2: 'Thủy Nhị', 3: 'Mộc Tam', 4: 'Kim Tứ', 5: 'Thổ Ngũ', 6: 'Hỏa Lục' };

// ── các nhóm sao ──
const CUC = doiTuong(saoTheoCucJson, 'sao-theo-cuc.json');
chuoi(CUC.source, 'sao-theo-cuc.source');
export const CHINH_TINH: Sao[] = docNhomSao(CUC.chinhTinh, 'chinhTinh');
export const BANG_TRA_CUC: Record<string, Record<string, number>> = (() => {
  const b = doiTuong(doiTuong(CUC.bangTraCuc, 'bangTraCuc').ma, 'bangTraCuc.ma');
  const kq: Record<string, Record<string, number>> = {};
  for (const [nhomCan, cot] of Object.entries(b)) {
    const can = nhomCan.split(' ');
    if (can.length !== 2 || can.some((c) => !CAN.includes(c))) throw new Error(`Data Tử Vi: khóa bangTraCuc "${nhomCan}" phải là cặp can`);
    const cotSo = banGhiSo(cot, `bangTraCuc.${nhomCan}`);
    const cotKq: Record<string, number> = {};
    for (const [capChi, so] of Object.entries(cotSo)) {
      const chi = capChi.split(' ');
      if (chi.length !== 2 || chi.some((c) => !CHI.includes(c))) throw new Error(`Data Tử Vi: khóa bangTraCuc "${capChi}" phải là cặp chi`);
      if (so < 2 || so > 6) throw new Error(`Data Tử Vi: bangTraCuc.${nhomCan}.${capChi} phải là số cục 2..6`);
      cotKq[capChi] = so;
    }
    kq[nhomCan] = cotKq;
  }
  return kq;
})();

function docFileSao(goc: unknown, tenFile: string): Sao[] {
  const f = doiTuong(goc, tenFile);
  chuoi(f.source, `${tenFile}.source`);
  return docNhomSao(f.sao, `${tenFile}.sao`);
}
export const PHU_TINH: Sao[] = docFileSao(saoPhuTinhJson, 'sao-phu-tinh.json');
export const TAP_QUY: Sao[] = docFileSao(saoTapQuyJson, 'sao-tap-quy.json');
export const TU_HOA: Sao[] = docFileSao(tuHoaJson, 'tu-hoa.json').map((s) => {
  if (s.anTheo !== 'can năm' || !s.ma || s.nhom !== 'lộc-quyền-khoa-kỵ') throw new Error(`Data Tử Vi: tứ hóa "${s.ten}" phải an theo can năm có bảng ma`);
  if (LOAI_HOA_THEO_TEN[s.ten] === undefined) throw new Error(`Data Tử Vi: tên tứ hóa "${s.ten}" không hợp lệ`);
  return s;
});
if (TU_HOA.length !== 4) throw new Error('Data Tử Vi: tu-hoa.json phải đủ 4 sao Lộc–Quyền–Khoa–Kỵ');

const V = doiTuong(saoVongJson, 'sao-vong-12-cung.json');
chuoi(V.source, 'sao-vong-12-cung.source');
export const VONG: Vong[] = mang(V.vong, 'vong').map(docVong);
export const SAO_CUA_VONG: SaoCuaVong[] = VONG.flatMap((v) => v.sao);
for (const s of SAO_CUA_VONG) kiemTraNguon(s);

// tên sao toàn cục phải duy nhất (kể cả vòng) để viTriSaoTatCa tra được 1-1
export const DANH_MUC_SAO: Sao[] = [...CHINH_TINH, ...PHU_TINH, ...TAP_QUY, ...SAO_CUA_VONG];
const TEN_TRUNG = DANH_MUC_SAO.map((s) => s.ten).filter((t, i, a) => a.indexOf(t) !== i);
if (TEN_TRUNG.length) throw new Error(`Data Tử Vi: trùng tên sao ${[...new Set(TEN_TRUNG)].join(', ')}`);

// ── đại hạn / lưu niên ──
const DH = doiTuong(daiHanJson, 'dai-han-luu-nien.json');
chuoi(DH.source, 'dai-han-luu-nien.source');
const amDuong = doiTuong(DH.amDuong, 'amDuong');
export const DUONG_CAN: string[] = mang(amDuong.duongCan, 'amDuong.duongCan').map((c) => chuoi(c, 'duongCan'));
export const AM_CAN: string[] = mang(amDuong.amCan, 'amDuong.amCan').map((c) => chuoi(c, 'amCan'));
if ([...DUONG_CAN, ...AM_CAN].sort().join(' ') !== [...CAN].sort().join(' ')) throw new Error('Data Tử Vi: duongCan + amCan phải đúng 10 can');
const dh = doiTuong(DH.daiHan, 'daiHan');
const chieuHan = doiTuong(dh.chieu, 'daiHan.chieu');
export const DAI_HAN = {
  khoiTu: chuoi(dh.khoiTu, 'daiHan.khoiTu'),
  soNamMoiCung: soNguyen(dh.soNamMoiCung, 'daiHan.soNamMoiCung'),
  soCung: soNguyen(dh.soCung, 'daiHan.soCung'),
  chieu: {
    duongNamAmNu: motTrong(chieuHan.duongNamAmNu, CHIEU, 'daiHan.chieu.duongNamAmNu'),
    amNamDuongNu: motTrong(chieuHan.amNamDuongNu, CHIEU, 'daiHan.chieu.amNamDuongNu'),
  },
  khoQuyet: chuoi(dh.khoQuyet, 'daiHan.khoQuyet'),
  nguon: chuoi(dh.nguon, 'daiHan.nguon'),
};
if (DAI_HAN.khoiTu !== 'Mệnh') throw new Error('Data Tử Vi: daiHan.khoiTu phải là "Mệnh"');
if (DAI_HAN.soCung !== THU_TU_12_CUNG.length) throw new Error('Data Tử Vi: daiHan.soCung phải bằng số cung (12)');
export const LUU_NIEN = {
  thuTuCung: chuoi(doiTuong(DH.luuNien, 'luuNien').thuTuCung, 'luuNien.thuTuCung'),
  ranhGioiNam: chuoi(doiTuong(DH.luuNien, 'luuNien').ranhGioiNam, 'luuNien.ranhGioiNam'),
  khoQuyet: chuoi(doiTuong(DH.luuNien, 'luuNien').khoQuyet, 'luuNien.khoQuyet'),
  nguon: chuoi(doiTuong(DH.luuNien, 'luuNien').nguon, 'luuNien.nguon'),
};

// ── lưu đại hạn (đợt 3): truyền thống Việt (Tử Vi Đẩu Số Tân Biên) — 5 nguồn văn bản đồng nhất quy tắc, 29/29 giá trị thí dụ khớp công thức ──
const LDH = doiTuong(DH.luuDaiHan, 'luuDaiHan');
export const LUU_DAI_HAN = {
  ten: chuoi(LDH.ten, 'luuDaiHan.ten'),
  trangThai: chuoi(LDH.trangThai, 'luuDaiHan.trangThai'),
  cachTinh: chuoi(LDH.cachTinh, 'luuDaiHan.cachTinh'),
  khoQuyet: mang(LDH.khoQuyet, 'luuDaiHan.khoQuyet').map((k, i) => chuoi(k, `luuDaiHan.khoQuyet[${i}]`)),
  nguon: mang(LDH.nguon, 'luuDaiHan.nguon').map((n) => chuoi(doiTuong(n, 'luuDaiHan.nguon').url, 'luuDaiHan.nguon.url')),
  thiDu: (LDH.thiDu as Array<{ id: string; goc: string; duongNamAmNu: boolean; tuoiGoc: number; khop: string; bang: Record<string, string>; loaiGiaTri: string; trangThai: string }>)
    .map((t) => {
      doiTuong(t, 'luuDaiHan.thiDu');
      if (!t.id || !t.goc || typeof t.duongNamAmNu !== 'boolean' || typeof t.tuoiGoc !== 'number' || typeof t.bang !== 'object') throw new Error(`Data Tử Vi: luuDaiHan.thiDu "${t.id}" thiếu trường`);
      return t;
    }),
  ghiChu: chuoi(LDH.ghiChu, 'luuDaiHan.ghiChu'),
  ghiChuEngine: chuoi(LDH.ghiChuEngine, 'luuDaiHan.ghiChuEngine'),
};

// ── tháng nhuận / giờ Tý muộn ──
const TN = doiTuong(thangNhuanJson, 'thang-nhuan.json');
chuoi(TN.source, 'thang-nhuan.source');
const cheDo = doiTuong(TN.cheDo, 'cheDo');
export const CHE_DO_THANG_NHUAN_CT: Record<CheDoThangNhuan, ThongTinCheDoThangNhuan> = Object.fromEntries(
  CHE_DO_THANG_NHUAN.map((k) => {
    const c = doiTuong(cheDo[k], `cheDo.${k}`);
    const iz = c.iztro === null ? null : doiTuong(c.iztro, `cheDo.${k}.iztro`);
    if (iz !== null && typeof iz.fixLeap !== 'boolean') throw new Error(`Data Tử Vi: cheDo.${k}.iztro.fixLeap phải là boolean`);
    return [
      k,
      {
        ten: chuoi(c.ten, `cheDo.${k}.ten`),
        moTa: chuoi(c.moTa, `cheDo.${k}.moTa`),
        nguon: chuoi(c.nguon, `cheDo.${k}.nguon`),
        iztro: iz === null ? null : { fixLeap: iz.fixLeap },
      },
    ];
  }),
) as Record<CheDoThangNhuan, ThongTinCheDoThangNhuan>;
export const CHE_DO_THANG_NHUAN_MAC_DINH: CheDoThangNhuan = motTrong(TN.cheDoMacDinh, CHE_DO_THANG_NHUAN, 'cheDoMacDinh');
export const QUY_UOC_THANG_NHUAN: string = chuoi(TN.quyUocThangNhuan, 'quyUocThangNhuan');
export const QUY_UOC_TY_MUON: string = chuoi(doiTuong(TN.gioTyMuon, 'gioTyMuon').tuoiMuon, 'gioTyMuon.tuoiMuon');

// ── đợt 2 (27/12/2026): Mệnh chủ/Thân chủ, độ sáng, tiểu hạn, lưu diệu ──
const KIEU_MENH_CHU: readonly KieuMenhChu[] = ['chi năm sinh', 'chi cung Mệnh'];
const MA_DO_SANG: readonly MaDoSang[] = ['miao', 'wang', 'de', 'li', 'ping', 'bu', 'xian'];
/** Tên duy nhất không phải sao của lá số: cổ thư ghi 「火玲星」 cho Thân chủ tuổi Tý/Ngọ (= Hỏa Tinh + Linh Tinh) */
export const TEN_HOA_LINH = 'Hỏa Linh';

/** Bảng 12 địa chi → chuỗi (đủ và đúng 12 chi) */
function bang12Chuoi(v: unknown, truong: string): Record<string, string> {
  const b = banGhiChuoi(v, truong);
  if (Object.keys(b).sort().join(' ') !== [...CHI].sort().join(' ')) throw new Error(`Data Tử Vi: "${truong}" phải đủ đúng 12 địa chi`);
  return b;
}

function dsChuoi(v: unknown, truong: string): string[] {
  return mang(v, truong).map((x, i) => chuoi(x, `${truong}[${i}]`));
}

// ── Mệnh chủ / Thân chủ ──
const MC = doiTuong(menhThanChuJson, 'menh-than-chu.json');
chuoi(MC.source, 'menh-than-chu.source');
const cachLay = doiTuong(MC.cachLay, 'cachLay');
export const MENH_THAN_CHU: {
  menhChu: Record<string, string>;
  thanChu: Record<string, string>;
  /** Giá trị iztro của Thân chủ (chỉ để đối chiếu: iztro lấy Hỏa Tinh cho cả Tý và Ngọ) */
  thanChuIztro: Record<string, string> | null;
  menhChuMacDinh: KieuMenhChu;
  menhChuTheo: Record<KieuMenhChu, string>;
  thanChuCach: string;
  khoQuyet: string;
  nguon: string[];
  ghiChu: string;
} = {
  menhChu: bang12Chuoi(MC.menhChu, 'menhChu'),
  thanChu: bang12Chuoi(MC.thanChu, 'thanChu'),
  thanChuIztro: MC.thanChuIztro === undefined || MC.thanChuIztro === null ? null : bang12Chuoi(MC.thanChuIztro, 'thanChuIztro'),
  menhChuMacDinh: motTrong(cachLay.menhChuMacDinh, KIEU_MENH_CHU, 'cachLay.menhChuMacDinh'),
  menhChuTheo: Object.fromEntries(KIEU_MENH_CHU.map((k) => [k, chuoi(doiTuong(cachLay.menhChuTheo, 'cachLay.menhChuTheo')[k], `cachLay.menhChuTheo.${k}`)])) as Record<KieuMenhChu, string>,
  thanChuCach: chuoi(cachLay.thanChu, 'cachLay.thanChu'),
  khoQuyet: chuoi(MC.khoQuyet, 'khoQuyet'),
  nguon: dsChuoi(MC.nguon, 'nguon'),
  ghiChu: typeof MC.ghiChu === 'string' ? MC.ghiChu : '',
};

// ── Độ sáng ──
const DS = doiTuong(doSangJson, 'do-sang.json');
chuoi(DS.source, 'do-sang.source');
const mucRaw = doiTuong(DS.muc, 'muc');
export const MUC_DO_SANG: Record<MaDoSang, { ten: string; tenHan: string; tenDayDu?: string }> = Object.fromEntries(
  MA_DO_SANG.map((k) => {
    const m = doiTuong(mucRaw[k], `muc.${k}`);
    return [k, { ten: chuoi(m.ten, `muc.${k}.ten`), tenHan: chuoi(m.tenHan, `muc.${k}.tenHan`), ...(m.tenDayDu === undefined ? {} : { tenDayDu: chuoi(m.tenDayDu, `muc.${k}.tenDayDu`) }) }];
  }),
) as Record<MaDoSang, { ten: string; tenHan: string; tenDayDu?: string }>;
/** Sao → (chi → mã mức); chỉ sao có trong bảng cổ thư */
export const DO_SANG_THEO_SAO: Record<string, Record<string, MaDoSang>> = (() => {
  const goc = doiTuong(DS.theoSao, 'theoSao');
  const kq: Record<string, Record<string, MaDoSang>> = {};
  for (const [sao, cot] of Object.entries(goc)) {
    const b = doiTuong(cot, `theoSao.${sao}`);
    kq[sao] = Object.fromEntries(
      Object.entries(b).map(([chi, muc]) => {
        kiemTraChi(chi, `theoSao.${sao}`);
        const m = chuoi(muc, `theoSao.${sao}.${chi}`);
        if (!(MA_DO_SANG as readonly string[]).includes(m)) throw new Error(`Data Tử Vi: "theoSao.${sao}.${chi}" = "${m}" không phải mã độ sáng`);
        return [chi, m as MaDoSang];
      }),
    );
  }
  return kq;
})();

/** Mức độ sáng của một sao tại một chi; undefined = sao không có trong bảng cổ thư */
export function maDoSang(sao: string, chi: string): MaDoSang | undefined {
  return DO_SANG_THEO_SAO[sao]?.[chi];
}

// ── Tiểu hạn ──
const TH = doiTuong(tieuHanLuuDieuJson, 'tieu-han-luu-dieu.json');
chuoi(TH.source, 'tieu-han-luu-dieu.source');
const th = doiTuong(TH.tieuHan, 'tieuHan');
const thChieu = doiTuong(th.chieu, 'tieuHan.chieu');
export const TIEU_HAN = {
  cungKhoiTheoChiNam: bang12Chuoi(th.cungKhoiTheoChiNam, 'tieuHan.cungKhoiTheoChiNam'),
  chieu: {
    nam: motTrong(thChieu.nam, CHIEU, 'tieuHan.chieu.nam'),
    nu: motTrong(thChieu.nu, CHIEU, 'tieuHan.chieu.nu'),
  },
  tuoiKhoi: soNguyen(th.tuoiKhoi, 'tieuHan.tuoiKhoi'),
  chuKyNam: soNguyen(th.chuKyNam, 'tieuHan.chuKyNam'),
  dongHanTuoiNho: banGhiChuoi(th.dongHanTuoiNho, 'tieuHan.dongHanTuoiNho'),
  khoQuyet: chuoi(th.khoQuyet, 'tieuHan.khoQuyet'),
  nguon: dsChuoi(th.nguon, 'tieuHan.nguon'),
  ghiChu: typeof th.ghiChu === 'string' ? th.ghiChu : '',
};
if (TIEU_HAN.tuoiKhoi !== 1 || TIEU_HAN.chuKyNam !== 12) throw new Error('Data Tử Vi: tiểu hạn phải khởi 1 tuổi và chu kỳ 12 năm');

// ── Lưu diệu ──
export interface DinhNghiaLuuDieu {
  ten: string;
  tenHan?: string;
  anTheo: 'can năm' | 'chi năm' | 'theo sao khác';
  ma?: Record<string, string>;
  khoiTu?: string;
  cach?: number;
  giongSaoBanMenh?: string;
  nguon: string;
}
const ld = doiTuong(TH.luuDieu, 'luuDieu');
export const LUU_DIEU: DinhNghiaLuuDieu[] = mang(ld.danhSach, 'luuDieu.danhSach').map((g, i) => {
  const t = (f: string): string => `luuDieu.danhSach[${i}].${f}`;
  const o = doiTuong(g, `luuDieu.danhSach[${i}]`);
  const ten = chuoi(o.ten, t('ten'));
  const anTheo = motTrong(o.anTheo, ['can năm', 'chi năm', 'theo sao khác'] as const, t('anTheo'));
  const ma = tuyChon(o.ma, t('ma'), (v, x) => {
    const b = banGhiChuoi(v, x);
    const khoaDung = Object.keys(b).sort().join(' ') === (anTheo === 'can năm' ? [...CAN] : [...CHI]).sort().join(' ');
    if (!khoaDung) throw new Error(`Data Tử Vi: "${x}" phải là bảng đủ ${anTheo === 'can năm' ? '10 can' : '12 chi'}`);
    for (const [k, gt] of Object.entries(b)) kiemTraChi(gt, `${x}.${k}`);
    return b;
  });
  if (anTheo !== 'theo sao khác' && !ma) throw new Error(`Data Tử Vi: lưu diệu "${ten}" an theo ${anTheo} phải có bảng ma`);
  const cach = tuyChon(o.cach, t('cach'), soNguyen);
  const khoiTu = tuyChon(o.khoiTu, t('khoiTu'), chuoi);
  if (anTheo === 'theo sao khác' && (khoiTu === undefined || cach === undefined)) throw new Error(`Data Tử Vi: lưu diệu "${ten}" an theo sao khác phải có khoiTu và cach`);
  return {
    ten,
    tenHan: tuyChon(o.tenHan, t('tenHan'), chuoi),
    anTheo,
    ma,
    khoiTu,
    cach,
    giongSaoBanMenh: tuyChon(o.giongSaoBanMenh, t('giongSaoBanMenh'), chuoi),
    nguon: chuoi(o.nguon, t('nguon')),
  };
});
export const LUU_DIEU_GHI_CHU = {
  khoQuyet: chuoi(ld.khoQuyet, 'luuDieu.khoQuyet'),
  nguon: dsChuoi(ld.nguon, 'luuDieu.nguon'),
  ghiChu: typeof ld.ghiChu === 'string' ? ld.ghiChu : '',
};
// lưu diệu "an giống nguyên cục" phải trùng bảng của sao bản mệnh
const TEN_SAO_BAN_MENH = new Set(DANH_MUC_SAO.map((s) => s.ten));
// Mệnh chủ/Thân chủ phải là sao có trong lá số (hoặc "Hỏa Linh")
for (const [truong, bang] of [['menhChu', MENH_THAN_CHU.menhChu], ['thanChu', MENH_THAN_CHU.thanChu]] as const) {
  for (const [chi, ten] of Object.entries(bang)) {
    if (!TEN_SAO_BAN_MENH.has(ten) && ten !== TEN_HOA_LINH) throw new Error(`Data Tử Vi: "${truong}.${chi}" = "${ten}" không phải tên sao của lá số`);
  }
}
for (const d of LUU_DIEU) {
  if (d.giongSaoBanMenh !== undefined) {
    if (!TEN_SAO_BAN_MENH.has(d.giongSaoBanMenh)) throw new Error(`Data Tử Vi: lưu diệu "${d.ten}" ghi giongSaoBanMenh = sao không có trong lá số`);
    if (!d.nguon.includes('http')) throw new Error(`Data Tử Vi: lưu diệu "${d.ten}" thiếu nguồn (http)`);
  }
}

// ── Đấu quân + lưu tháng (đợt 3) ──
const DQ = doiTuong(dauQuanLuuThangJson, 'dau-quan-luu-thang');
const DQ_DAU = doiTuong(DQ.dauQuan, 'dauQuan');
const DQ_THANG = doiTuong(DQ.luuThang, 'luuThang');
const DQ_KIEU = doiTuong(DQ.kieuLuuThang, 'kieuLuuThang');
export const DAU_QUAN = {
  macDinh: motTrong(DQ_KIEU.macDinh, CAC_KIEU_LUU_THANG, 'kieuLuuThang.macDinh'),
  kieu: Object.fromEntries(CAC_KIEU_LUU_THANG.map((k) => [k, chuoi(DQ_KIEU[k], `kieuLuuThang.${k}`)])) as Record<KieuLuuThang, string>,
  khoQuyet: chuoi(DQ_DAU.khoQuyet, 'dauQuan.khoQuyet'),
  cachTinh: chuoi(DQ_DAU.cachTinh, 'dauQuan.cachTinh'),
  congThuc: chuoi(DQ_DAU.congThuc, 'dauQuan.congThuc'),
  luuThang: chuoi(DQ_DAU.luuThang, 'dauQuan.luuThang'),
  nguon: dsChuoi(DQ_DAU.nguon, 'dauQuan.nguon'),
  ghiChu: typeof DQ_THANG.ghiChu === 'string' ? DQ_THANG.ghiChu : '',
};
if (soNguyen(DQ_THANG.soThang, 'luuThang.soThang') !== 12 || motTrong(DQ_THANG.chieu, CHIEU, 'luuThang.chieu') !== 'thuận') {
  throw new Error('Data Tử Vi: lưu tháng phải là 12 tháng đi thuận từ Đấu quân');
}
// ── tháng nhuận (2 cách có nguồn) + lưu nhật / lưu thời (đợt 3, nạp từ nghiên cứu tu-vi-nguon-dot3.json) ──
const DQ_LNT = doiTuong(DQ?.luuNhatLuuThoi, 'dauQuan.luuNhatLuuThoi');
const DQ_TN = doiTuong(DQ?.thangNhuan, 'dauQuan.thangNhuan');
export const LUU_NHAT_LUU_THOI = {
  luuNhat: { ten: chuoi(doiTuong(DQ_LNT.luuNhat, 'luuNhatLuuThoi.luuNhat').ten, 'luuNhat.ten'), cachTinh: chuoi(doiTuong(DQ_LNT.luuNhat, 'luuNhatLuuThoi.luuNhat').cachTinh, 'luuNhat.cachTinh') },
  luuThoi: { ten: chuoi(doiTuong(DQ_LNT.luuThoi, 'luuNhatLuuThoi.luuThoi').ten, 'luuThoi.ten'), cachTinh: chuoi(doiTuong(DQ_LNT.luuThoi, 'luuNhatLuuThoi.luuThoi').cachTinh, 'luuThoi.cachTinh') },
};
export const CACH_XU_LY_THANG_NHUAN: Array<{ ten: string; moTa: string; cheDoEngine: string }> = (DQ_TN.cacCach as unknown[]).map((c) => {
  const o = doiTuong(c, 'thangNhuan.cacCach');
  return { ten: chuoi(o.ten, 'thangNhuan.ten'), moTa: chuoi(o.moTa, 'thangNhuan.moTa'), cheDoEngine: chuoi(o.cheDoEngine, 'thangNhuan.cheDoEngine') };
});

// ── Lưu tinh truyền thống Việt (đợt 3) ──
export interface DinhNghiaLuuTinhViet {
  ten: string;
  tenHan?: string;
  anTheo: 'chi năm' | 'can năm' | 'tuần năm';
  khoi?: string;
  chieu?: Chieu;
  ma?: Record<string, string>;
  cachTinh: string;
  nguon: string;
}
const LTV = doiTuong(TH.luuTinhViet, 'luuTinhViet');
export const LUU_TINH_VIET: DinhNghiaLuuTinhViet[] = mang(LTV.danhSach, 'luuTinhViet.danhSach').map((g, i) => {
  const t = (f: string): string => `luuTinhViet.danhSach[${i}].${f}`;
  const o = doiTuong(g, `luuTinhViet.danhSach[${i}]`);
  const ten = chuoi(o.ten, t('ten'));
  const anTheo = motTrong(o.anTheo, ['chi năm', 'can năm', 'tuần năm'] as const, t('anTheo'));
  const ma = tuyChon(o.ma, t('ma'), (v, x) => {
    const b = banGhiChuoi(v, x);
    if (Object.keys(b).sort().join(' ') !== [...CAN].sort().join(' ')) throw new Error(`Data Tử Vi: "${x}" phải là bảng đủ 10 can`);
    for (const [k, gt] of Object.entries(b)) kiemTraDanhSachChi(gt, `${x}.${k}`);
    return b;
  });
  const khoi = tuyChon(o.khoi, t('khoi'), (v, x) => kiemTraChi(chuoi(v, x), x));
  const chieu = tuyChon(o.chieu, t('chieu'), (v, x) => motTrong(v, CHIEU, x));
  if (anTheo === 'chi năm' && (khoi === undefined || chieu === undefined)) throw new Error(`Data Tử Vi: lưu tinh "${ten}" an theo chi năm phải có khoi và chieu`);
  if (anTheo === 'can năm' && !ma) throw new Error(`Data Tử Vi: lưu tinh "${ten}" an theo can năm phải có bảng ma`);
  return {
    ten,
    tenHan: tuyChon(o.tenHan, t('tenHan'), chuoi),
    anTheo,
    khoi,
    chieu,
    ma,
    cachTinh: chuoi(o.cachTinh, t('cachTinh')),
    nguon: chuoi(o.nguon, t('nguon')),
  };
});
// lưu tinh "cùng bảng với sao bản mệnh" phải thật sự trùng khai báo của sao đó
for (const d of LUU_TINH_VIET) {
  if (d.anTheo !== 'chi năm') continue;
  const goc = DANH_MUC_SAO.find((s) => s.ten === d.ten.replace(/^Lưu /, '')); // Lưu Thiên Khốc ↔ Thiên Khốc
  if (!goc || goc.anTheo !== 'chi năm' || goc.khoi !== d.khoi || goc.chieu !== d.chieu) {
    throw new Error(`Data Tử Vi: lưu tinh "${d.ten}" không trùng cách an của sao bản mệnh tương ứng`);
  }
  if (!d.nguon.includes('http')) throw new Error(`Data Tử Vi: lưu tinh "${d.ten}" thiếu nguồn (http)`);
}
