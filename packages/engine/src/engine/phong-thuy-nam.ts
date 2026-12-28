/**
 * PHONG THỦY NĂM (年神方位) — đợt 10 W5.
 *
 * Data: data/phong-thuy/phong-thuy-nam.json (đợt 10 W2, cắt máy từ raw) — 《欽定協紀辨方書》卷02/03/34 (Thái Tuế / Tuế Phá /
 * Tam Sát / 伏兵大禍 / 歲德 / 歲德合 + tên 九星), 《玉匣記》民俗吉凶日篇 (喜神/福神/財神方位歌); nguồn hiện đại: 九宮飛星圖 +
 * 流年紫白星起例 (年紫白入中), 命卦速查表 (fushantang) — chi tiết `nguon` của data. Quy ước data: các thần theo CHI năm
 * (Thái Tuế / Tuế Phá / Tam Sát / 伏兵大禍) và theo CAN năm (歲德 / 歲德合 / 喜神 / 福神 / 財神), năm tính theo năm HOA GIÁP (âm lịch).
 *
 * Các quyết định METHOD-HEURISTIC (nguồn hiện đại, 協紀辨方書 không chép — methodFlag của data):
 *  • Cửu tinh năm (年紫白入中) theo `quyTacNam` của data (2 nguồn hiện đại đối chéo khớp — 九宮飛星圖 + 流年紫白星起例):
 *    sao trung cung = ((10 − ((nam − 1864) % 9)) − 1) % 9 + 1 — Giáp Tý 1864 Nhất Bạch nhập trung, mỗi năm sau lùi 1 sao
 *    (1864→1 一白, 1924 中元甲子→4 四綠, 1984 下元甲子→7 七赤, 2024→3, 2027→9). Đường bay `loBay` của data là trật tự SỐ LẠC THƯ
 *    5→6→7→8→9→1→2→3→4 = 中→乾→兌→艮→離→坎→坤→震→巽 (163.com chép 「中一乾一兑一良一离一坎一坤一震一中」 — 良 là lỗi chữ của 艮,
 *    bước 9 nguồn lặp 中; data ghi loBay theo trật tự số Lạc thư — wiki dòng 5 「依九宮數序所飛移」). TRẬT TỰ CUNG ghi
 *    METHOD-HEURISTIC tại đây; nguồn hiển thị là trật tự số Lạc thư của data. Nhập trung rồi 順飛: cung kế nhận sao trung +1 (+2, …, mod 9 vòng 1..9).
 *  • Mệnh quẻ (命卦) theo `congThuc` của data (命卦速查表 — fushantang, METHOD-HEURISTIC): yy = 2 số cuối năm ÂM LỊCH;
 *    nam (100 − yy) ÷ 9 lấy dư, nữ (yy − 4) ÷ 9 lấy dư — BẮT BUỘC mod dương (JS % ra âm với yy < 4); dư 0 tính là 9 (ví dụ nguồn:
 *    1928 nam → 9 = 離 khớp bảng); dư 5 → nam 寄坤 nữ 寄艮 (五黃無卦). 1–9 ứng 卦: 1坎 2坤 3震 4巽 6乾 7兌 8艮 9離 (ghiChu của data).
 *    1924–1999 bảng nguồn khớp công thức (test assert); 2000–2013 bảng LỆCH công thức của chính nguồn (canhBao của data) → engine
 *    dùng công thức và gắn chuỗi canhBao; ≥2014 dùng công thức, không canhBao (data.bienThe: bảng theo năm HOA GIÁP, engine áp theo
 *    năm âm lịch; ranh giới 2000+ còn trường phái khác — ghi theo canhBao/bienThe của data).
 *  • Ánh xạ quẻ→hướng chuẩn 后天八卦: 坎Bắc 震Đông 巽Đông Nam 離Nam (Đông tứ); 乾Tây Bắc 艮Đông Bắc 坤Tây Nam 兌Tây (Tây tứ);
 *    nhóm Đông/Tây tứ mệnh (1,3,4,9 / 2,5,6,7,8) theo trích 福山堂 trong data (`dongTuMenh`/`tayTuMenh`).
 *
 * Tuế Phá: bảng lục xung có nguồn của repo (data/rules/tuong-tac-chi.json, expose qua TUONG_TAC_CHI_RULES.lucXung) — dự phòng
 * phép chi đối diện (chi + 6) mod 12 nếu bảng không khớp.
 * Chuỗi hiển thị tiếng Việt, chuỗi Hán giữ nguyên trích trong dấu ngoặc. Biến thể chữ của nguồn giữ nguyên trong trích — riêng key
 * 'Tị' (U+1ECB) của huong12Chi chuẩn hoá về 'Tỵ' (U+1EF5) như CHI của repo khi tra (cùng một chi 巳).
 */
import PHONG_THUY_DATA from '../../data/phong-thuy/phong-thuy-nam.json';
import { CAN, CHI, HAN_VIET, TUONG_TAC_CHI_RULES, hanKyTuToViet } from './rules';
import { chiIndex } from './can-chi';

export interface HuongNam {
  ten: string;
  han: string;
  moTa: string;
  cauNguon?: string;
} // 1 mục của bảng hướng

export interface SaoOcung {
  sao: number;
  ten: string;
  tenSao: string;
  nguHanh: string;
  cung: string;
}

export interface PhongThuyNamKetQua {
  nam: number;
  canChiNam: string;
  thaiTue: { chi: string; huong: string }; // chi năm xem + nhãn hướng từ huong12Chi
  tuoiPha: { chi: string; huong: string }; // chi đối diện (lục xung)
  tamSat: { nhomChi: string[]; kietSat: string; taiSat: string; tueSat: string; huong: string };
  phuBinhDaiHoa: { phuBinh: string; daiHoa: string };
  tucDuc: string;
  tucDucHop: string; // can
  thanHuong: { taiThan: string; hyThan: string; phucThan: string }; // theo can năm xem
  cuuTinh: { saoTrungCung: number; ten: string; tenSao: string; nguHanh: string; bang9: SaoOcung[] };
  caNhan?: {
    chiNamSinh: string;
    quanHeThaiTue: string;
    menhQue?: {
      que: string;
      tenQueHan: string;
      dongTuMenh: boolean;
      huongTot: string[];
      huongXau: string[];
      canhBao?: string;
    };
  };
}

type CaNhanKetQua = NonNullable<PhongThuyNamKetQua['caNhan']>;
type MenhQueCaNhan = NonNullable<CaNhanKetQua['menhQue']>;

// ==================== DATA (đọc trực tiếp json đã sinh — không sinh lại) ====================

interface CauTrich {
  trich: string;
}
interface PhongThuyDataJson {
  huong12Chi: Record<string, string>;
  huongTheoNam: {
    thaiTue: { moTa: string; cau: CauTrich[] };
    tuoiPha: { moTa: string; cau: CauTrich[] };
    tamSat: {
      moTa: string;
      bang: Record<
        string,
        { dong: string; nguHanh: string; vi: { kietSat: string; taiSat: string; tueSat: string; huong: string } }
      >;
      cau: CauTrich[];
    };
    phuBinhDaiHoa: { moTa: string; bang: Record<string, { phuBinh: string; daiHoa: string }>; cau: CauTrich[] };
    tucDuc: { bang: Record<string, string> };
    tucDucHop: { bang: Record<string, string> };
  };
  thanTheoCan: {
    taiThan: { bang: Record<string, string> };
    hyThan: { bang: Record<string, string> };
    phucThan: { bang: Record<string, string> };
  };
  cuuTinhNam: {
    sao: Record<string, { ten: string; tenHan: string; tenSao: string; nguHanh: string }>;
    quyTacNam: { ngonNgu: string; methodFlag: string; ghiChu: string };
    loBay: number[];
  };
  menhQue: {
    congThuc: { nam: string; nu: string; du5: string; du0: string };
    dongTuMenh: number[];
    tayTuMenh: number[];
    bang1924_2013: Record<string, { hoaGia: string; nam: string; nu: string }>;
    bienThe: string;
    canhBao: { nam: number[]; congThucTra: Record<string, { nam: string; nu: string }> };
  };
}
const PT = PHONG_THUY_DATA as unknown as PhongThuyDataJson;

const HUONG_12_CHI: Record<string, string> = {};
for (const [k, v] of Object.entries(PT.huong12Chi)) {
  // data key 'Tị' (U+1ECB) = chi 巳 ghi biến thể — chuẩn hoá về 'Tỵ' (U+1EF5) như CHI của repo
  HUONG_12_CHI[k === 'Tị' ? 'Tỵ' : k] = v;
}
const BANG_TAM_SAT = PT.huongTheoNam.tamSat.bang;
const BANG_PHU_BINH = PT.huongTheoNam.phuBinhDaiHoa.bang;
const BANG_TUC_DUC = PT.huongTheoNam.tucDuc.bang;
const BANG_TUC_DUC_HOP = PT.huongTheoNam.tucDucHop.bang;
const BANG_TAI_THAN = PT.thanTheoCan.taiThan.bang;
const BANG_HY_THAN = PT.thanTheoCan.hyThan.bang;
const BANG_PHUC_THAN = PT.thanTheoCan.phucThan.bang;
const BANG_SAO = PT.cuuTinhNam.sao;
const LO_BAY = PT.cuuTinhNam.loBay;
const DONG_TU_MENH = PT.menhQue.dongTuMenh;
const NAM_LECH_BANG = new Set(PT.menhQue.canhBao.nam);
const CANH_BAO_BANG_2000_2013 = 'bảng tra nguồn sai số 2000–2013 (canhBao trong data) — giá trị theo công thức của nguồn';

/** Hán → Việt cho can/chi (HAN_VIET của repo; bảng riêng chỉ để ghép chuỗi hiển thị) */
const VI_SANG_HAN: Record<string, string> = {};
const HAN_SANG_VI: Record<string, string> = {};
for (const [han, viet] of Object.entries(HAN_VIET)) {
  if (CAN.includes(viet) || CHI.includes(viet)) {
    VI_SANG_HAN[viet] = han;
    HAN_SANG_VI[han] = viet;
  }
}

/** Số dư dương kiểu Python (JS % ra số âm với số bị chia âm — ví dụ nữ mệnh (yy − 4) % 9 với yy < 4) */
function duDuong(n: number, m: number): number {
  return ((n % m) + m) % m;
}

/** Can-chi năm HOA GIÁP (âm lịch) — đúng công thức của repo (canChiCuaNam là hàm private trong luan-giai-van-nam.ts /
 * luan-giai-van-thang.ts / luan-giai-tu-vi.ts nên lặp lại đúng phép: neo (nam − 4), mod dương) */
function canChiCuaNam(nam: number): { can: string; chi: string; canChi: string } {
  const iCan = duDuong(nam - 4, 10);
  const iChi = duDuong(nam - 4, 12);
  return { can: CAN[iCan], chi: CHI[iChi], canChi: `${CAN[iCan]} ${CHI[iChi]}` };
}

// ==================== TUẾ PHÁ (lục xung từ tuong-tac-chi.json) ====================

const LUC_XUNG = TUONG_TAC_CHI_RULES.lucXung.cacCap as Array<[string, string]>;
const LUC_HAI = TUONG_TAC_CHI_RULES.lucHai.cacCap as Array<[string, string]>;
const LUC_HOP = (TUONG_TAC_CHI_RULES.lucHop.cacCap as unknown as Array<{ cap: [string, string] }>).map(
  (c) => c.cap
);
const BO_TAM_HOP = (TUONG_TAC_CHI_RULES.tamHop.cacBo as Array<{ bo: string[] }>).map((b) => b.bo);
const LUC_HINH = TUONG_TAC_CHI_RULES.lucHinh as unknown as {
  boBaHinh: Array<{ bo: string[]; ten: string }>;
  capVoLe: [string, string][];
  tuHinh: string[];
};
// bộ hình ĐÔI = các bộ ba (Dần Tỵ Thân; Sửu Tuất Mùi) + cặp vô lễ Tý–Mão; nhóm 4 chi Thìn Ngọ Dậu Hợi của data
// là TỰ HÌNH (mỗi chi hình chính nó) — tự hình chỉ gặp khi chi sinh trùng chi năm (đã khớp nhánh 值太歲)
const BO_HINH_DOI = LUC_HINH.boBaHinh.filter((b) => b.bo.length === 3).map((b) => b.bo);

function chiXung(chi: string): string {
  const cap = LUC_XUNG.find(([a, b]) => a === chi || b === chi);
  if (cap) return cap[0] === chi ? cap[1] : cap[0];
  // dự phòng: lục xung = chi đối diện trên vòng 12 chi ((chi + 6) mod 12)
  return CHI[duDuong(chiIndex(chi) + 6, 12)];
}

/**
 * Quan hệ chi năm sinh ↔ chi Thái Tuế — chỉ nêu quan hệ MÁY TÍNH ĐƯỢC từ data/rules/tuong-tac-chi.json
 * (trùng / lục xung / hình / hại / hợp / tam hợp), KHÔNG chế câu phán. Thứ tự ưu tiên khi một cặp rơi vào
 * nhiều quan hệ: trùng > xung > hình > hại > hợp > tam hợp.
 */
function quanHeThaiTue(chiSinh: string, chiNam: string): string {
  if (chiSinh === chiNam) return 'năm sinh NẰM ĐÚNG cung Thái Tuế (值太歲)';
  const doiNguoc = ([a, b]: [string, string]): boolean =>
    (a === chiSinh && b === chiNam) || (b === chiSinh && a === chiNam);
  if (LUC_XUNG.some(doiNguoc)) return 'năm sinh XUNG Thái Tuế (沖太歲) — chi năm sinh chính là chi Tuế Phá';
  if (
    BO_HINH_DOI.some((bo) => bo.includes(chiSinh) && bo.includes(chiNam)) ||
    LUC_HINH.capVoLe.some(doiNguoc)
  ) {
    return 'năm sinh HÌNH chi Thái Tuế (刑太歲)';
  }
  if (LUC_HAI.some(doiNguoc)) return 'năm sinh HẠI Thái Tuế (害太歲)';
  if (LUC_HOP.some(doiNguoc)) return 'năm sinh HỢP Thái Tuế (合太歲)';
  if (BO_TAM_HOP.some((bo) => bo.includes(chiSinh) && bo.includes(chiNam))) {
    return 'năm sinh TAM HỢP cùng bộ với chi Thái Tuế (三合)';
  }
  return 'chi năm sinh không trùng/xung/hình/hại/hợp/tam hợp với chi Thái Tuế';
}

// ==================== CỬU TINH NĂM (年紫白入中 — METHOD-HEURISTIC theo quyTacNam của data) ====================

/** Sao trung cung năm: Giáp Tý 1864 Nhất Bạch, mỗi năm lùi 1 sao (1864→1, 1924→4, 1984→7, 2024→3, 2027→9) */
function saoTrungCung(nam: number): number {
  return ((10 - duDuong(nam - 1864, 9)) - 1) % 9 + 1;
}

/** Đường bay loBay của data = trật tự số Lạc thư 5→6→7→8→9→1→2→3→4 (nguồn hiển thị) → tên cung tương ứng */
const CUNG_THEO_SO_LAC_THU: Record<number, string> = {
  5: 'Trung',
  6: 'Càn',
  7: 'Đoài',
  8: 'Cấn',
  9: 'Ly',
  1: 'Khảm',
  2: 'Khôn',
  3: 'Chấn',
  4: 'Tốn',
};

function bang9CuaNam(saoTrung: number): SaoOcung[] {
  return LO_BAY.map((soLacThu, i) => {
    const cung = CUNG_THEO_SO_LAC_THU[soLacThu];
    const sao = duDuong(saoTrung - 1 + i, 9) + 1;
    const info = BANG_SAO[String(sao)];
    return { sao, ten: info.ten, tenSao: info.tenSao, nguHanh: info.nguHanh, cung };
  });
}

// ==================== CHUỖI HIỂN THỊ ====================

/** 'Tỵ (巳)' — tên Việt trước, trích Hán trong ngoặc */
function hanSangViet(han: string): string {
  return `${hanKyTuToViet(han)} (${han})`;
}

/** giá trị hướng của data dạng 'HÁN(Tiếng Việt)' (vd '東北(Đông Bắc)', '艮(Đông Bắc)') → hiển thị Việt trước: 'Đông Bắc (東北)' */
function vietHoaNhanHuong(giaTri: string): string {
  const m = /^(\p{Script=Han}+)\((.+)\)$/u.exec(giaTri);
  if (!m) return giaTri;
  return `${m[2]} (${m[1]})`;
}

function trichCau(cau: CauTrich[] | undefined): string | undefined {
  if (!cau || cau.length === 0) return undefined;
  return cau.map((c) => `«${c.trich}»`).join(' ');
}

/** Bảng hướng 3 thần theo chi năm (mục HuongNam — `han` là nhãn hướng dùng cho kết quả trả về) */
function bangHuongNam(hanThaiTue: string, hanTuoiPha: string, hanTamSat: string): HuongNam[] {
  return [
    { ten: 'Thái Tuế (太歲)', han: hanThaiTue, moTa: PT.huongTheoNam.thaiTue.moTa, cauNguon: trichCau(PT.huongTheoNam.thaiTue.cau) },
    { ten: 'Tuế Phá (歲破)', han: hanTuoiPha, moTa: PT.huongTheoNam.tuoiPha.moTa, cauNguon: trichCau(PT.huongTheoNam.tuoiPha.cau) },
    { ten: 'Tam Sát (三煞)', han: hanTamSat, moTa: PT.huongTheoNam.tamSat.moTa, cauNguon: trichCau(PT.huongTheoNam.tamSat.cau) },
  ];
}

// ==================== PHONG THỦY NĂM (theo chi/can năm xem) ====================

/** Phong thủy năm theo năm HOA GIÁP (âm lịch) — phần chung, không cần lá số */
export function phongThuyNam(nam: number): PhongThuyNamKetQua {
  const { can, chi, canChi } = canChiCuaNam(nam);
  const hanChi = VI_SANG_HAN[chi];
  const hanCan = VI_SANG_HAN[can];

  // Thái Tuế đóng tại cung chi năm; Tuế Phá = chi xung (lục xung của repo)
  const chiPha = chiXung(chi);
  const hanThaiTue = HUONG_12_CHI[chi];
  if (!hanThaiTue) throw new Error(`huong12Chi thiếu chi: ${chi}`);
  const hanTuoiPha = HUONG_12_CHI[chiPha];
  if (!hanTuoiPha) throw new Error(`huong12Chi thiếu chi: ${chiPha}`);

  // Tam Sát = 3 chi liên tiếp của nhóm tam hợp NGƯỢC chi năm (bảng data tra bằng chi Hán của năm)
  const tamSatKey = Object.keys(BANG_TAM_SAT).find((k) => k.includes(hanChi));
  if (!tamSatKey) throw new Error(`tamSat thiếu nhóm chi: ${chi}`);
  const vi = BANG_TAM_SAT[tamSatKey].vi;
  // nhãn Hán của hướng tam sát = phần chi trong ngoặc của giá trị data ('Nam(巳午未)' → '巳午未')
  const mHuong = /\(([^()]*)\)$/.exec(vi.huong);
  const hanTamSat = mHuong ? mHuong[1] : vi.huong;
  const huongNam = bangHuongNam(hanThaiTue, hanTuoiPha, hanTamSat);

  // 伏兵大禍 cùng nhóm chi tam sát (bảng data)
  const phuBinh = BANG_PHU_BINH[tamSatKey];

  // 歲德 / 歲德合 theo can năm
  const hanTucDuc = BANG_TUC_DUC[hanCan];
  if (!hanTucDuc) throw new Error(`tucDuc thiếu can: ${can}`);
  const hanTucDucHop = BANG_TUC_DUC_HOP[hanCan];
  if (!hanTucDucHop) throw new Error(`tucDucHop thiếu can: ${can}`);

  // 喜神/福神/財神 theo can năm (đủ 10 can trong data)
  const hanTaiThan = BANG_TAI_THAN[hanCan];
  const hanHyThan = BANG_HY_THAN[hanCan];
  const hanPhucThan = BANG_PHUC_THAN[hanCan];
  if (!hanTaiThan || !hanHyThan || !hanPhucThan) throw new Error(`thanTheoCan thiếu can: ${can}`);

  // Cửu tinh năm
  const trung = saoTrungCung(nam);
  const saoInfo = BANG_SAO[String(trung)];

  return {
    nam,
    canChiNam: canChi,
    thaiTue: { chi, huong: huongNam[0].han },
    tuoiPha: { chi: chiPha, huong: huongNam[1].han },
    tamSat: {
      nhomChi: [...tamSatKey].map((h) => HAN_SANG_VI[h]),
      kietSat: hanSangViet(vi.kietSat),
      taiSat: hanSangViet(vi.taiSat),
      tueSat: hanSangViet(vi.tueSat),
      huong: vi.huong,
    },
    phuBinhDaiHoa: { phuBinh: hanSangViet(phuBinh.phuBinh), daiHoa: hanSangViet(phuBinh.daiHoa) },
    tucDuc: hanSangViet(hanTucDuc),
    tucDucHop: hanSangViet(hanTucDucHop),
    thanHuong: {
      taiThan: vietHoaNhanHuong(hanTaiThan),
      hyThan: vietHoaNhanHuong(hanHyThan),
      phucThan: vietHoaNhanHuong(hanPhucThan),
    },
    cuuTinh: { saoTrungCung: trung, ten: saoInfo.ten, tenSao: saoInfo.tenSao, nguHanh: saoInfo.nguHanh, bang9: bang9CuaNam(trung) },
  };
}

// ==================== MỆNH QUẾ CÁ NHÂN (命卦 — METHOD-HEURISTIC theo congThuc của data) ====================

/** 1–9 ứng 卦 theo ghiChu của data: 1坎 2坤 3震 4巽 6乾 7兌 8艮 9離 */
const QUE_THEO_SO: Record<number, { que: string; han: string }> = {
  1: { que: 'Khảm', han: '坎' },
  2: { que: 'Khôn', han: '坤' },
  3: { que: 'Chấn', han: '震' },
  4: { que: 'Tốn', han: '巽' },
  6: { que: 'Càn', han: '乾' },
  7: { que: 'Đoài', han: '兌' },
  8: { que: 'Cấn', han: '艮' },
  9: { que: 'Ly', han: '離' },
};

/** ánh xạ quẻ→hướng chuẩn 后天八卦; nhóm Đông/Tây tứ mệnh theo trích 福山堂 trong data */
const HUONG_THEO_QUE: Record<string, string> = {
  Khảm: 'Bắc',
  Chấn: 'Đông',
  Tốn: 'Đông Nam',
  Ly: 'Nam',
  Càn: 'Tây Bắc',
  Cấn: 'Đông Bắc',
  Khôn: 'Tây Nam',
  Đoài: 'Tây',
};
const NHOM_QUE_DONG = ['Khảm', 'Chấn', 'Tốn', 'Ly'];
const NHOM_QUE_TAY = ['Càn', 'Cấn', 'Khôn', 'Đoài'];

function menhQueCaNhan(namAmSinh: number, gioiTinhNam: boolean): MenhQueCaNhan {
  const yy = duDuong(namAmSinh, 100);
  // công thức primary của data — mod dương bắt buộc; dư 0 tính là 9; dư 5 → nam 寄坤 nữ 寄艮 (五黃無卦)
  const du = gioiTinhNam ? duDuong(100 - yy, 9) : duDuong(yy - 4, 9);
  const so = du === 0 ? 9 : du;
  const que = so === 5 ? (gioiTinhNam ? { que: 'Khôn', han: '坤' } : { que: 'Cấn', han: '艮' }) : QUE_THEO_SO[so];
  const nhomMinh = NHOM_QUE_DONG.includes(que.que) ? NHOM_QUE_DONG : NHOM_QUE_TAY;
  const nhomKia = nhomMinh === NHOM_QUE_DONG ? NHOM_QUE_TAY : NHOM_QUE_DONG;
  const kq: MenhQueCaNhan = {
    que: que.que,
    tenQueHan: que.han,
    dongTuMenh: DONG_TU_MENH.includes(so),
    huongTot: nhomMinh.map((q) => HUONG_THEO_QUE[q]),
    huongXau: nhomKia.map((q) => HUONG_THEO_QUE[q]),
  };
  // 2000–2013: bảng nguồn LỆCH công thức của chính nguồn (canhBao của data) → dùng công thức, gắn canhBao; ≥2014 không canhBao
  if (NAM_LECH_BANG.has(namAmSinh)) kq.canhBao = CANH_BAO_BANG_2000_2013;
  return kq;
}

/**
 * Phong thủy năm CÁ NHÂN — thêm mệnh quẻ + quan hệ với Thái Tuế theo năm âm lịch sinh.
 * `namAmSinh` là NĂM ÂM LỊCH (HOA GIÁP) của người: chiNamSinh suy từ đó (tham số chi năm sinh đơn thuần không đủ
 * để biết năm âm — ranh giới Hoa Giáp khác năm dương); `gioiTinhNam` = true cho nam mệnh.
 */
export function phongThuyNamCaNhan(nam: number, namAmSinh: number, gioiTinhNam: boolean): PhongThuyNamKetQua {
  const kq = phongThuyNam(nam);
  const chiNamSinh = CHI[duDuong(namAmSinh - 4, 12)];
  chiIndex(chiNamSinh); // ràng buộc chi hợp lệ
  kq.caNhan = {
    chiNamSinh,
    quanHeThaiTue: quanHeThaiTue(chiNamSinh, kq.thaiTue.chi),
    menhQue: menhQueCaNhan(namAmSinh, gioiTinhNam),
  };
  return kq;
}
