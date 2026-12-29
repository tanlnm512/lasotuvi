/**
 * Tử Vi Đẩu Số toàn tập — đối chiếu iztro 2.7.1 (chỉ dùng trong test) + kiểm data + quy tắc giáo trình.
 *
 * Oracle: npm iztro@2.7.1 (MIT), commit 1a7f2a9e37b0eef91d4928e37aa3c768102a6f39 (tag v2.7.1), mã nguồn lưu ở
 * docs/tham-khao/raw/iztro/. Tên tiếng Việt của iztro lấy từ node_modules/iztro/lib/i18n/locales/vi-VN/star.js (cùng commit).
 * Engine KHÔNG import iztro ở runtime (có test riêng ở cuối file).
 */
import { describe, it, expect } from 'vitest';
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { Lunar, LunarYear } from 'lunar-typescript';
import { astro, version as IZTRO_VERSION } from 'iztro';
import type { Config } from 'iztro/lib/data/types';
import type { ChartInput, Gender } from '../src/engine/types';
import { chiIndex, canThang } from '../src/engine/can-chi';
import { mapTruongSinh } from '../src/engine/truong-sinh';
import { CAN } from '../src/engine/rules';
import { lapLaSo, type LaSoTuVi as LaSoTuViQuaEngine } from '../src/engine';
import {
  buildLaSoTuVi,
  luuNienTuVi,
  anSao,
  anDaiHan,
  huongDaiHan,
  nguHanhCucCuaCung,
  thangHieuDung,
  laDuongNamAmNu,
  DANH_MUC_SAO,
  CHE_DO_THANG_NHUAN_CT,
  CHE_DO_THANG_NHUAN_MAC_DINH,
  LOAI_HOA_THEO_TEN,
  type LaSoTuVi,
  type CheDoThangNhuan,
  type LoaiHoa,
  type BoiCanhAnSao,
  type DaiHan,
  type VongCung,
} from '../src/tu-vi';
import { BANG_TRA_CUC, CHINH_TINH, PHU_TINH, TAP_QUY, TU_HOA, VONG } from '../src/tu-vi/data';
import { chiTai } from '../src/tu-vi/dung-chung';
import type { Sao } from '../src/tu-vi/types';
import { thaiTueLuuNien } from '../src/than-sat';

// ── cấu hình iztro ──
const IZTRO_COMMIT = '1a7f2a9e37b0eef91d4928e37aa3c768102a6f39';
type Astrolabe = ReturnType<typeof astro.bySolar>;
const CAU_HINH_IZTRO: Config = {
  yearDivide: 'normal', // năm đổi theo Tết âm lịch (một năm âm lịch = một năm can chi)
  // brief ghi 'forward' nhưng iztro 2.7.1 chỉ nhận 'normal' | 'exact' ('forward' ném "invalid horoscopeDivide.")
  horoscopeDivide: 'normal',
  dayDivide: 'current', // Tý muộn (23:00–23:59) giữ ngày hiện tại — quy ước của engine (QUY_UOC_TY_MUON)
  ageDivide: 'normal',
  algorithm: 'default', // bản mệnh; 'zhongzhou' thêm Kiếp Sát / Triệt Không / Tuần Trung của phái Trung Châu
  language: 'vi-VN',
  // Hóa Khoa tuổi Nhâm = Thiên Phủ theo giáo trình Bài 10 ("Tứ hóa tuổi Nhâm: Lương – vi – Phủ – Vũ"); mặc định iztro là Tả Phụ
  mutagens: { Nhâm: ['Thiên Lương', 'Tử Vi', 'Thiên Phủ', 'Vũ Khúc'] },
};
astro.config(CAU_HINH_IZTRO);

// ── bảng map tên iztro (vi-VN) → tên engine; ghi theo từng ngữ cảnh vì iztro dùng trùng tên giữa các vòng ──
// Nguồn thứ tự: src/star/decorativeStar.ts @1a7f2a9 (ts12shen, jq12shen, getBoShi12) + vi-VN/star.js; đối chiếu cổ thư §47, §48 và giáo trình Bài 9
const KHONG_MAP: Record<string, string> = {};
/** sao bản mệnh (major/minor/adjective): iztro viết khác chính tả */
const MAP_NATAL: Record<string, string> = {
  'Tả Phù': 'Tả Phụ', 'Đài Phụ': 'Thai Phụ', 'Phụng Các': 'Phượng Các', 'Quả Tú': 'Quả Túc',
};
/** vòng Bác Sĩ */
const MAP_BAC_SI: Record<string, string> = {
  'Bác Sỹ': 'Bác Sĩ', 'Lực Sỹ': 'Lực Sĩ', 'Phi Liêm': 'Phi Liêm (vòng Bác Sĩ)',
};
/** vòng Thái Tuế (岁前十二神): Tuế Kiện = Thái Tuế, Hối Khí = Thiếu Dương, Quán Tác = Thiếu Âm, Tiểu Hao = Tử Phù, Đại Hao = Tuế Phá, Thiên Đức = Phúc Đức, Bệnh Phù = Trực Phù */
const MAP_THAI_TUE: Record<string, string> = {
  'Tuế Kiện': 'Thái Tuế', 'Hối Khí': 'Thiếu Dương', 'Quán Tác': 'Thiếu Âm', 'Tiểu Hao': 'Tử Phù',
  'Đại Hao': 'Tuế Phá', 'Thiên Đức': 'Phúc Đức', 'Bệnh Phù': 'Trực Phù',
};
/** vòng Tướng Tinh (将前十二神) — tên trùng sao bản mệnh nên engine gọi kèm tên vòng */
const MAP_TUONG_TINH: Record<string, string> = {
  'Phan Án': 'Bàn An', 'Hoa Cái': 'Hoa Cái (vòng Tướng Tinh)',
  'Kiếp Sát': 'Kiếp Sát (vòng Tướng Tinh)', 'Hàm Trì': 'Hàm Trì (vòng Tướng Tinh)',
};
/** tên cung: iztro vi-VN gọi "Tử Nữ" (palace.js childrenPalace); giáo trình và engine dùng "Tử Tức" */
const MAP_CUNG_IZTRO: Record<string, string> = { 'Tử Nữ': 'Tử Tức' };

// ── khác biệt trường phái đã ghi nhận trong data (test đối chiếu xử lý tường minh, không bỏ qua lặng lẽ) ──
/** iztro tách 截路空亡 thành 2 sao an theo can năm (cổ thư §39); engine an Triệt Không theo THÁNG (giáo trình Bài 15) */
const IZTRO_TRUONG_PHAI: string[] = ['Triệt Lộ', 'Không Vong'];
/** tên bị ảnh hưởng khác biệt trường phái, bỏ khỏi so tập ở CẢ HAI phía: Triệt Không (xem trên) và Giải Thần (engine an cùng Phượng Các theo Bài 13, iztro an theo tháng) */
const KHAC_TRUONG_PHAI: string[] = ['Triệt Không', 'Giải Thần'];
/** sao chỉ có trong giáo trình, iztro không có (Kiếp Sát bản mệnh chỉ có ở thuật toán zhongzhou) */
const CHI_ENGINE = ['Quốc Ấn', 'Đường Phù', 'Thiên Y', 'Thiên Giải', 'Địa Giải', 'Thiên La', 'Địa Võng', 'Đẩu Quân', 'Kiếp Sát', 'Lưu Hà', 'Lưu Niên Văn Tinh']; // + đợt 4: sao của Tử Vi Giảng Minh
/** Hỏa–Linh: engine theo Bài 14 (âm dương nam nữ đổi chiều), iztro luôn đếm thuận — test kiểm đúng quan hệ này */
const HOA_LINH = ['Hỏa Tinh', 'Linh Tinh'];
const TEN_ENGINE = new Set(DANH_MUC_SAO.map((s) => s.ten));
const tenNatal = (ten: string): string => MAP_NATAL[ten] ?? ten;
const LUC_CAT = ['Tả Phụ', 'Hữu Bật', 'Văn Xương', 'Văn Khúc', 'Thiên Khôi', 'Thiên Việt'];
const LUC_SAT = ['Kình Dương', 'Đà La', 'Hỏa Tinh', 'Linh Tinh', 'Địa Không', 'Địa Kiếp'];

// ── bộ mốc sinh tất định ──
const SEED = 20261226;
const SO_MOC_NGAU_NHIEN = 300;
const THOI_GIAN_CHAY = 120_000;

interface MocSinh { nhan: string; nam: number; thang: number; ngay: number; gio: number; phut: number; gioiTinh: Gender }

/** mulberry32 — PRNG tất định theo seed để bộ mốc sinh lặp lại y hệt giữa các lần chạy */
function taoPrng(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** giờ sinh (0..23, khung +7) → chỉ số giờ 0..11 với Tý = 0; Tý muộn gộp về Tý của cùng ngày */
const iGioCua = (gio: number): number => Math.floor((gio + 1) / 2) % 12;

const sangInput = (m: MocSinh): ChartInput => ({
  calendar: 'duong', date: { year: m.nam, month: m.thang, day: m.ngay }, hour: m.gio, minute: m.phut, gender: m.gioiTinh, tz: 7,
});

function mocNgauNhien(rand: () => number, i: number): MocSinh {
  const gioiTinh: Gender = rand() < 0.5 ? 'nam' : 'nu';
  return {
    nhan: `ngẫu nhiên #${i}`,
    nam: 1936 + Math.floor(rand() * 100),
    thang: 1 + Math.floor(rand() * 12),
    ngay: 1 + Math.floor(rand() * 28),
    gio: Math.floor(rand() * 24),
    phut: rand() < 0.5 ? 0 : 30,
    gioiTinh,
  };
}

function dsMocSinh(): MocSinh[] {
  const rand = taoPrng(SEED);
  const ds: MocSinh[] = [];
  for (let i = 0; i < SO_MOC_NGAU_NHIEN; i++) ds.push(mocNgauNhien(rand, i));
  // đủ 10 can năm: 1984 Giáp … 1993 Quý (tháng 6–8 để chắc chắn nằm trong năm âm lịch cùng số)
  const mocNam: Array<[number, number, number, number, Gender]> = [
    [1984, 7, 15, 0, 'nam'], [1985, 6, 20, 1, 'nu'], [1986, 8, 8, 3, 'nam'], [1987, 7, 12, 5, 'nu'], [1988, 6, 25, 7, 'nam'],
    [1989, 8, 16, 9, 'nu'], [1990, 7, 7, 11, 'nam'], [1991, 6, 3, 13, 'nu'], [1992, 7, 21, 15, 'nam'], [1993, 8, 30, 17, 'nu'],
  ];
  for (const [nam, thang, ngay, gio, gioiTinh] of mocNam) ds.push({ nhan: `cột mốc can năm ${nam}`, nam, thang, ngay, gio, phut: 0, gioiTinh });
  // tháng nhuận: mọi năm có tháng nhuận 1990–2035 (bảng lịch của lunar-typescript), ngày 8 và 22 của tháng nhuận → hai nửa tháng
  for (let nam = 1990; nam <= 2035; nam++) {
    const thangNhuan = LunarYear.fromYear(nam).getLeapMonth();
    if (thangNhuan <= 0) continue;
    for (const [ngayAm, gioiTinh] of [[8, 'nam'], [22, 'nu']] as const) {
      const solar = Lunar.fromYmd(nam, -thangNhuan, ngayAm).getSolar();
      ds.push({
        nhan: `tháng nhuận ${thangNhuan}/${nam}, ngày ${ngayAm}`,
        nam: solar.getYear(), thang: solar.getMonth(), ngay: solar.getDay(), gio: 6, phut: 0, gioiTinh,
      });
    }
  }
  // Tý muộn 23:xx (quy ước giữ ngày hiện tại)
  const mocTyMuon: Array<[number, number, number]> = [[1950, 1, 15], [1966, 7, 2], [1984, 11, 9], [1990, 3, 30], [2001, 5, 20], [2014, 12, 25], [2020, 8, 17], [2033, 10, 1]];
  for (const [nam, thang, ngay] of mocTyMuon) {
    ds.push({ nhan: `Tý muộn 23:15 năm ${nam}`, nam, thang, ngay, gio: 23, phut: 15, gioiTinh: nam % 2 === 0 ? 'nu' : 'nam' });
  }
  return ds;
}

interface LaDaXay { moc: MocSinh; lsv: LaSoTuVi }
let boMauCache: LaDaXay[] | null = null;
const ngayAmCua = (lsv: LaSoTuVi): number => Number(lsv.input.ngayAm.split('/')[0]);

function daPhuDu(la: LaDaXay[]): boolean {
  if (new Set(la.map((x) => x.lsv.cuc.so)).size !== 5) return false;
  if (new Set(la.map((x) => iGioCua(x.moc.gio))).size !== 12) return false;
  if (new Set(la.map((x) => x.lsv.namCanChi.split(' ')[0])).size !== 10) return false;
  const thang = new Set(la.filter((x) => !x.lsv.thangNhuan.laThangNhuan).map((x) => x.lsv.thangNhuan.thangAm));
  if (thang.size !== 12) return false;
  const nhuan = la.filter((x) => x.lsv.thangNhuan.laThangNhuan);
  if (nhuan.length < 12 || !nhuan.some((x) => ngayAmCua(x.lsv) <= 15) || !nhuan.some((x) => ngayAmCua(x.lsv) > 15)) return false;
  if (new Set(la.map((x) => x.lsv.amDuong)).size !== 4) return false;
  return la.some((x) => x.moc.gio === 23);
}

/** bộ mốc sinh (đã dựng lá) — thêm mốc ngẫu nhiên tới khi phủ đủ 5 cục, 10 can năm, 12 giờ, 12 tháng, tháng nhuận 2 nửa, 4 loại âm dương */
function boMau(): LaDaXay[] {
  if (boMauCache) return boMauCache;
  const la: LaDaXay[] = dsMocSinh().map((moc) => ({ moc, lsv: buildLaSoTuVi(sangInput(moc)) }));
  const rand = taoPrng(SEED + 1);
  for (let i = 0; i < 400 && !daPhuDu(la); i++) {
    const moc = mocNgauNhien(rand, SO_MOC_NGAU_NHIEN + i);
    la.push({ moc, lsv: buildLaSoTuVi(sangInput(moc)) });
  }
  boMauCache = la;
  return la;
}

// ── đối chiếu một lá ──
interface LoaiLech { menhThanCuc: string[]; tapSao: string[]; hoaLinh: string[]; tuan: string[]; tuHoa: string[]; daiHan: string[] }
const lechMoi = (): LoaiLech => ({ menhThanCuc: [], tapSao: [], hoaLinh: [], tuan: [], tuHoa: [], daiHan: [] });
interface KetQuaDoiChieu { moc: MocSinh; lsv: LaSoTuVi; iz: Astrolabe; lech: LoaiLech }
const tatCaLech = (kq: KetQuaDoiChieu): string[] => Object.values(kq.lech).flat();
const daThayTuIztro = new Set<string>(); // tên engine đã gặp trong output iztro (dùng kiểm tính đầy đủ của bảng map)

function doiChieuLa(moc: MocSinh, cheDo: CheDoThangNhuan): KetQuaDoiChieu {
  const lsv = buildLaSoTuVi(sangInput(moc), { thangNhuan: cheDo });
  const fixLeap = CHE_DO_THANG_NHUAN_CT[cheDo].iztro?.fixLeap ?? false; // cách không có trong iztro thì so với iztro mặc định của cờ
  const iz = astro.bySolar(lsv.input.ngayDuong.slice(0, 10), iGioCua(moc.gio), moc.gioiTinh === 'nam' ? 'male' : 'female', fixLeap, 'vi-VN');
  const lech = lechMoi();
  const nhan = `${moc.nhan} (${lsv.input.ngayDuong}, ${moc.gioiTinh}, ${cheDo}): `;

  if (iz.earthlyBranchOfSoulPalace !== lsv.menhCung.chi) lech.menhThanCuc.push(`${nhan}Mệnh iztro ${iz.earthlyBranchOfSoulPalace} ≠ engine ${lsv.menhCung.chi}`);
  if (iz.earthlyBranchOfBodyPalace !== lsv.thanCung.chi) lech.menhThanCuc.push(`${nhan}Thân iztro ${iz.earthlyBranchOfBodyPalace} ≠ engine ${lsv.thanCung.chi}`);
  if (iz.fiveElementsClass !== `${lsv.cuc.ten} Cục`) lech.menhThanCuc.push(`${nhan}cục iztro ${iz.fiveElementsClass} ≠ engine ${lsv.cuc.ten} Cục`);

  const hoaIz = new Map<string, string>();
  const hoaEn = new Map<string, LoaiHoa>();
  let tuanIz: string | null = null;
  for (const p of iz.palaces) {
    const chi = p.earthlyBranch;
    const cung = lsv.cung12.find((c) => c.chi === chi);
    if (!cung) {
      lech.tapSao.push(`${nhan}engine không có cung ${chi}`);
      continue;
    }
    const izSet = new Set<string>();
    const them = (ten: string, bang: Record<string, string>, boiCanh: string): void => {
      const tenEngine = bang[ten] ?? ten;
      if (!TEN_ENGINE.has(tenEngine) && !IZTRO_TRUONG_PHAI.includes(tenEngine)) lech.tapSao.push(`${nhan}tên iztro chưa có trong bảng map: ${boiCanh} "${ten}"`);
      izSet.add(tenEngine);
      if (TEN_ENGINE.has(tenEngine)) daThayTuIztro.add(tenEngine);
    };
    for (const s of [...p.majorStars, ...p.minorStars, ...p.adjectiveStars]) {
      them(s.name, MAP_NATAL, 'bản mệnh');
      if (s.mutagen) hoaIz.set(tenNatal(s.name), s.mutagen);
    }
    them(p.changsheng12, KHONG_MAP, 'vòng Trường Sinh');
    them(p.boshi12, MAP_BAC_SI, 'vòng Bác Sĩ');
    them(p.jiangqian12, MAP_TUONG_TINH, 'vòng Tướng Tinh');
    them(p.suiqian12, MAP_THAI_TUE, 'vòng Thái Tuế');
    if (izSet.has('Tuần Không')) tuanIz = chi;

    const enSet = new Set(cung.saoTatCa.map((s) => s.ten));
    for (const s of cung.saoTatCa) if (s.hoa) hoaEn.set(s.ten, s.hoa);

    // bỏ các sao thuộc khác biệt trường phái đã ghi nhận rồi so phần còn lại
    for (const t of IZTRO_TRUONG_PHAI) izSet.delete(t);
    for (const t of KHAC_TRUONG_PHAI) {
      izSet.delete(t);
      enSet.delete(t);
    }
    for (const t of CHI_ENGINE) enSet.delete(t);
    for (const t of HOA_LINH) {
      izSet.delete(t);
      enSet.delete(t);
    }
    izSet.delete('Tuần Không');
    enSet.delete('Tuần Không');
    const chiIz = [...izSet].filter((t) => !enSet.has(t));
    const chiEn = [...enSet].filter((t) => !izSet.has(t));
    if (chiIz.length || chiEn.length) lech.tapSao.push(`${nhan}cung ${chi}: iztro có mà engine thiếu [${chiIz}], engine có mà iztro thiếu [${chiEn}]`);

    // khoảng tuổi đại hạn từng cung
    const [tuoiDau, tuoiCuoi] = p.decadal.range;
    if (tuoiDau !== cung.daiHan.tuoiBatDau || tuoiCuoi !== cung.daiHan.tuoiKetThuc) {
      lech.daiHan.push(`${nhan}đại hạn cung ${chi}: iztro ${tuoiDau}–${tuoiCuoi} ≠ engine ${cung.daiHan.tuoiBatDau}–${cung.daiHan.tuoiKetThuc}`);
    }
    if (`${p.decadal.heavenlyStem} ${p.decadal.earthlyBranch}` !== cung.daiHan.canChi) {
      lech.daiHan.push(`${nhan}can chi cung hạn ${chi}: iztro ${p.decadal.heavenlyStem} ${p.decadal.earthlyBranch} ≠ engine ${cung.daiHan.canChi}`);
    }
  }

  // Tuần Không: iztro đánh MỘT cung (đầu cặp) — phải thuộc cặp 2 cung của engine
  const tuanEn = lsv.viTriSaoTatCa['Tuần Không'] ?? [];
  if (!tuanIz || !tuanEn.includes(tuanIz)) lech.tuan.push(`${nhan}Tuần Không iztro ${tuanIz} không thuộc cặp engine [${tuanEn}]`);

  // Hỏa–Linh: engine theo Bài 14 (DƯƠNG NAM–ÂM NỮ: Hỏa thuận, Linh nghịch; ÂM NAM–DƯƠNG NỮ ngược lại), iztro luôn thuận
  const iGio = iGioCua(moc.gio);
  const chiNam = lsv.namCanChi.split(' ')[1] ?? '';
  const duongNamAmNu = lsv.amDuong === 'dương nam' || lsv.amDuong === 'âm nữ';
  const chiSaoIz = (ten: string): string | null => {
    const p = iz.palaces.find((q) => [...q.majorStars, ...q.minorStars, ...q.adjectiveStars].some((s) => tenNatal(s.name) === ten));
    return p ? p.earthlyBranch : null;
  };
  for (const ten of HOA_LINH) {
    const sao = PHU_TINH.find((s) => s.ten === ten);
    if (!sao?.maNhomChi || !sao.chieuAmDuong) throw new Error(`data thiếu maNhomChi/chieuAmDuong của ${ten}`);
    const khoi = Object.entries(sao.maNhomChi).find(([nhom]) => nhom.split(' ').includes(chiNam))?.[1];
    if (!khoi) {
      lech.hoaLinh.push(`${nhan}${ten}: không có chi khởi cho chi năm ${chiNam}`);
      continue;
    }
    const buocEngine = sao.chieuAmDuong[duongNamAmNu ? 'duongNamAmNu' : 'amNamDuongNu'] === 'thuận' ? 1 : -1;
    const kyVongEngine = chiTai(chiIndex(khoi) + buocEngine * iGio);
    const kyVongIz = chiTai(chiIndex(khoi) + iGio);
    if (lsv.viTriSaoTatCa[ten]?.[0] !== kyVongEngine) lech.hoaLinh.push(`${nhan}${ten} engine ${lsv.viTriSaoTatCa[ten]} ≠ quy tắc Bài 14 (${kyVongEngine})`);
    if (chiSaoIz(ten) !== kyVongIz) lech.hoaLinh.push(`${nhan}${ten} iztro ${chiSaoIz(ten)} ≠ quy tắc iztro luôn thuận (${kyVongIz})`);
  }

  // tứ hóa: nhãn hóa của iztro (đã cấu hình Hóa Khoa Nhâm = Thiên Phủ) phải trùng nhãn trong engine
  if (JSON.stringify([...hoaIz].sort()) !== JSON.stringify([...hoaEn].sort())) {
    lech.tuHoa.push(`${nhan}tứ hóa iztro [${[...hoaIz]}] ≠ engine [${[...hoaEn]}]`);
  }
  if (hoaEn.size !== 4 || new Set(hoaEn.values()).size !== 4) lech.tuHoa.push(`${nhan}engine phải có đúng 4 nhãn hóa khác nhau: [${[...hoaEn]}]`);
  if (Object.keys(lsv.tuHoa).length !== 4) lech.tuHoa.push(`${nhan}lsv.tuHoa phải có 4 mục: ${JSON.stringify(lsv.tuHoa)}`);
  return { moc, lsv, iz, lech };
}

let ketQuaCache: KetQuaDoiChieu[] | null = null;
/** đối chiếu toàn bộ bộ mốc ở chế độ tháng nhuận mặc định (tính một lần, dùng chung cho các test) */
function ketQuaDoiChieu(): KetQuaDoiChieu[] {
  if (!ketQuaCache) ketQuaCache = boMau().map(({ moc }) => doiChieuLa(moc, CHE_DO_THANG_NHUAN_MAC_DINH));
  return ketQuaCache;
}

/** lưu niên 3 năm mỗi lá: 12 cung lưu, vòng Thái Tuế, vòng Tướng Tinh, tuổi mụ, cung hạn chứa năm */
function doiChieuLuuNien(moc: MocSinh, lsv: LaSoTuVi, iz: Astrolabe): string[] {
  const lech: string[] = [];
  const chiTheoIdx = new Map<number, string>(iz.palaces.map((p): [number, string] => [p.index, p.earthlyBranch]));
  const idxTheoChi = new Map<string, number>(iz.palaces.map((p): [string, number] => [p.earthlyBranch, p.index]));
  for (const nam of [...new Set([lsv.namAmSinh + 1, lsv.namAmSinh + 25, lsv.namAmSinh + 40])]) {
    const ln = luuNienTuVi(lsv, nam);
    const h = iz.horoscope(`${nam}-6-1`);
    const y = h.yearly;
    const nhan = `${moc.nhan} lưu niên ${nam}: `;
    if (`${y.heavenlyStem} ${y.earthlyBranch}` !== ln.namCanChi) lech.push(`${nhan}can chi năm iztro ${y.heavenlyStem} ${y.earthlyBranch} ≠ engine ${ln.namCanChi}`);
    if (y.earthlyBranch !== ln.luuMenhChi) lech.push(`${nhan}Lưu Mệnh iztro ${y.earthlyBranch} ≠ engine ${ln.luuMenhChi}`);
    if (h.age.nominalAge !== ln.tuoiMu) lech.push(`${nhan}tuổi mụ iztro ${h.age.nominalAge} ≠ engine ${ln.tuoiMu}`);
    if (ln.cacCung.length !== 12 || ln.cacCung[0]?.tenCungLuuNien !== 'Lưu Mệnh') {
      lech.push(`${nhan}12 cung lưu niên phải bắt đầu từ Lưu Mệnh: ${JSON.stringify(ln.cacCung.map((c) => c.tenCungLuuNien))}`);
    }
    for (const c of ln.cacCung) {
      const idx = idxTheoChi.get(c.chi);
      const tenIz = idx === undefined ? '?' : (MAP_CUNG_IZTRO[y.palaceNames[idx]] ?? y.palaceNames[idx]);
      if (tenIz !== c.tenCungLuuNien.replace(/^Lưu /, '')) lech.push(`${nhan}cung ${c.chi}: iztro "${tenIz}" ≠ engine "${c.tenCungLuuNien}"`);
    }
    for (const s of ln.thaiTue) {
      const idx = idxTheoChi.get(s.chi);
      const tenIz = idx === undefined ? '' : (y.yearlyDecStar.suiqian12[idx] ?? '');
      if ((MAP_THAI_TUE[tenIz] ?? tenIz) !== s.ten) lech.push(`${nhan}vòng Thái Tuế tại ${s.chi}: iztro "${tenIz}" ≠ engine "${s.ten}"`);
    }
    for (const s of ln.tuongTinh) {
      const idx = idxTheoChi.get(s.chi);
      const tenIz = idx === undefined ? '' : (y.yearlyDecStar.jiangqian12[idx] ?? '');
      if ((MAP_TUONG_TINH[tenIz] ?? tenIz) !== s.ten) lech.push(`${nhan}vòng Tướng Tinh tại ${s.chi}: iztro "${tenIz}" ≠ engine "${s.ten}"`);
    }
    if (ln.daiHan) {
      const chiHanIz = h.decadal.index >= 0 ? chiTheoIdx.get(h.decadal.index) : undefined;
      if (chiHanIz !== ln.daiHan.chiCung) lech.push(`${nhan}cung hạn của năm: iztro ${chiHanIz} ≠ engine ${ln.daiHan.chiCung}`);
    }
  }
  return lech;
}

// ═══════════════ A. ĐỐI CHIẾU IZTRO ═══════════════
describe('Tử Vi toàn tập — đối chiếu iztro (≥300 lá tất định)', () => {
  it('dùng iztro 2.7.1 đúng commit đã lưu', () => {
    expect(IZTRO_VERSION).toBe('2.7.1');
    expect(IZTRO_COMMIT).toBe('1a7f2a9e37b0eef91d4928e37aa3c768102a6f39');
  });

  it('bộ mốc sinh phủ 5 cục, 10 can năm, 12 giờ, 12 tháng, tháng nhuận (2 nửa), 4 loại âm dương, có Tý muộn', () => {
    const la = boMau();
    expect(la.length).toBeGreaterThanOrEqual(300);
    expect(daPhuDu(la)).toBe(true);
  }, THOI_GIAN_CHAY);

  it('Mệnh/Thân/cục khớp iztro trên toàn bộ bộ mốc', () => {
    const lech = ketQuaDoiChieu().flatMap((kq) => kq.lech.menhThanCuc);
    expect(lech.slice(0, 20)).toEqual([]);
  }, THOI_GIAN_CHAY);

  it('tập tên sao tại từng chi khớp iztro (sau khi tách các khác biệt trường phái đã ghi nhận)', () => {
    const ds = ketQuaDoiChieu();
    const lech = ds.flatMap((kq) => kq.lech.tapSao);
    expect(lech.slice(0, 20)).toEqual([]);
  }, THOI_GIAN_CHAY);

  it('Hỏa–Linh: engine theo Bài 14 (âm dương nam nữ đổi chiều), iztro luôn thuận — khác biệt đúng như ghi nhận', () => {
    const ds = ketQuaDoiChieu();
    expect(ds.flatMap((kq) => kq.lech.hoaLinh).slice(0, 20)).toEqual([]);
    // chỉ trùng vị trí khi giờ Tý hoặc Ngọ (thuận và nghịch cách nhau đúng 6 cung)
    let soLaThucSuLech = 0;
    for (const { moc, lsv } of ds) {
      if (iGioCua(moc.gio) % 6 !== 0) soLaThucSuLech++;
      expect(lsv.viTriSaoTatCa['Hỏa Tinh'], moc.nhan).toHaveLength(1);
    }
    expect(soLaThucSuLech).toBeGreaterThan(0);
  }, THOI_GIAN_CHAY);

  it('tứ hóa khớp iztro (đã cấu hình Hóa Khoa tuổi Nhâm = Thiên Phủ theo Bài 10)', () => {
    const ds = ketQuaDoiChieu();
    expect(ds.flatMap((kq) => kq.lech.tuHoa).slice(0, 20)).toEqual([]);
    const laNham = ds.filter((kq) => kq.lsv.namCanChi.startsWith('Nhâm '));
    expect(laNham.length).toBeGreaterThan(0);
    for (const { lsv } of laNham) expect(lsv.tuHoa['Thiên Phủ'], lsv.input.ngayDuong).toBe('Khoa');
  }, THOI_GIAN_CHAY);

  it('Tuần Không: cung iztro đánh luôn thuộc cặp 2 cung của engine', () => {
    expect(ketQuaDoiChieu().flatMap((kq) => kq.lech.tuan).slice(0, 20)).toEqual([]);
  }, THOI_GIAN_CHAY);

  it('khoảng tuổi đại hạn từng cung khớp iztro (khởi từ Mệnh, tuổi mụ = số cục, 10 năm/cung, thuận/nghịch theo âm dương)', () => {
    expect(ketQuaDoiChieu().flatMap((kq) => kq.lech.daiHan).slice(0, 20)).toEqual([]);
  }, THOI_GIAN_CHAY);

  it('lưu niên khớp iztro: 12 cung lưu, vòng Thái Tuế, vòng Tướng Tinh, tuổi mụ, cung hạn của năm (3 năm/lá)', () => {
    const ds = ketQuaDoiChieu();
    const lech = ds.flatMap((kq) => doiChieuLuuNien(kq.moc, kq.lsv, kq.iz));
    expect(lech.slice(0, 20)).toEqual([]);
  }, THOI_GIAN_CHAY);

  it('tháng nhuận: chế độ "nửa tháng" khớp iztro fixLeap=true; chế độ mặc định "theo số tháng" khớp fixLeap=false', () => {
    const nhuan = boMau().filter((x) => x.lsv.thangNhuan.laThangNhuan);
    expect(nhuan.length).toBeGreaterThanOrEqual(12);
    expect(CHE_DO_THANG_NHUAN_CT[CHE_DO_THANG_NHUAN_MAC_DINH].iztro?.fixLeap).toBe(false);
    expect(CHE_DO_THANG_NHUAN_CT['nua-thang'].iztro?.fixLeap).toBe(true);
    const lech: string[] = [];
    for (const { moc, lsv: macDinh } of nhuan) {
      const kq = doiChieuLa(moc, 'nua-thang');
      expect(kq.lsv.thangNhuan.cheDo, moc.nhan).toBe('nua-thang');
      expect(kq.lsv.quyUocThangNhuan, moc.nhan).toBe(CHE_DO_THANG_NHUAN_CT['nua-thang'].ten);
      // iztro: lunarDay > 15 thì tính tháng sau (src/utils/index.ts fixLunarMonthIndex)
      const kyVong = ngayAmCua(macDinh) > 15 ? (macDinh.thangNhuan.thangAm % 12) + 1 : macDinh.thangNhuan.thangAm;
      expect(kq.lsv.thangNhuan.thangHieuDung, moc.nhan).toBe(kyVong);
      lech.push(...tatCaLech(kq));
    }
    expect(lech.slice(0, 20)).toEqual([]);
  }, THOI_GIAN_CHAY);

  it('tổng kết: 0 khác biệt ngoài các điểm đã ghi nhận; bảng map tên phủ đủ hai chiều với iztro', () => {
    const ds = ketQuaDoiChieu();
    const lech = ds.flatMap(tatCaLech);
    expect(lech.length, ` Khác biệt: ${lech.slice(0, 20).join(' | ')}`).toBe(0);
    // mọi sao engine (trừ nhãn tứ hóa) đều phải xuất hiện trong output iztro, chỉ trừ danh sách đã ghi nhận
    const chuaThay = DANH_MUC_SAO.filter((s) => !daThayTuIztro.has(s.ten)).map((s) => s.ten).sort();
    expect(chuaThay).toEqual([...CHI_ENGINE, 'Triệt Không'].sort());
    for (const ten of [...CHI_ENGINE, ...KHAC_TRUONG_PHAI]) {
      expect(DANH_MUC_SAO.find((s) => s.ten === ten)?.ghiChu.length, ten).toBeGreaterThan(0);
    }
  }, THOI_GIAN_CHAY);
});

// ═══════════════ B. DATA ═══════════════
const LA_CO_DINH: MocSinh = { nhan: 'lá cố định', nam: 1990, thang: 5, ngay: 15, gio: 11, phut: 30, gioiTinh: 'nam' }; // 21/4/1990 Canh Ngọ giờ Ngọ
const laCoDinh = (): LaSoTuVi => buildLaSoTuVi(sangInput(LA_CO_DINH));
const thuTu = (a: string[]): string[] => [...a].sort();
/** số cung một sao phải chiếm: Tuần (2), sao có bảng tra trả về cặp chi (Triệt: 2), còn lại 1 */
function soCungKyVong(s: Sao): number {
  if (s.anTheo === 'tuần năm') return 2;
  return Object.values(s.ma ?? {}).some((v) => v.includes(' ')) ? 2 : 1;
}
function docJson(file: string): Record<string, unknown> {
  const parsed: unknown = JSON.parse(readFileSync(file, 'utf8'));
  if (typeof parsed !== 'object' || parsed === null || Array.isArray(parsed)) throw new Error(`${file}: gốc không phải object`);
  return Object.fromEntries(Object.entries(parsed));
}

describe('Tử Vi toàn tập — data', () => {
  it('mỗi sao trong data xuất hiện đúng số cung hợp lệ trên lá cố định; không có sao nào ngoài data (sao tùy chọn tắt không an)', () => {
    const lsv = laCoDinh();
    const dem = new Map<string, number>();
    for (const c of lsv.cung12) for (const s of c.saoTatCa) dem.set(s.ten, (dem.get(s.ten) ?? 0) + 1);
    // sao mang canTuyChinh (Triệt Lộ, Không Vong — cổ thư 截路空亡) chỉ an khi bật tùy chọn: xem tests/tu-vi-dot3.test.ts
    const saoMacDinh = DANH_MUC_SAO.filter((s) => !s.canTuyChinh);
    expect(saoMacDinh.length).toBe(124); // 123 + Lưu Niên Văn Tinh (đợt 4)
    expect(dem.size).toBe(saoMacDinh.length);
    for (const s of saoMacDinh) {
      const kyVong = soCungKyVong(s);
      expect(dem.get(s.ten), s.ten).toBe(kyVong);
      expect(lsv.viTriSaoTatCa[s.ten], s.ten).toHaveLength(kyVong);
      const taiCung = lsv.cung12.filter((c) => c.saoTatCa.some((x) => x.ten === s.ten)).map((c) => c.chi);
      expect(thuTu(taiCung), s.ten).toEqual(thuTu(lsv.viTriSaoTatCa[s.ten] ?? []));
    }
  });

  it('không trùng tên: toàn cục, trong mỗi cung, và 4 vòng mỗi vòng phủ đúng 12 chi', () => {
    const lsv = laCoDinh();
    expect(new Set(DANH_MUC_SAO.map((s) => s.ten)).size).toBe(DANH_MUC_SAO.length);
    expect(Object.keys(lsv.viTriSaoTatCa).length).toBe(DANH_MUC_SAO.filter((s) => !s.canTuyChinh).length);
    for (const c of lsv.cung12) expect(new Set(c.saoTatCa.map((s) => s.ten)).size, c.chi).toBe(c.saoTatCa.length);
    const truong: Array<keyof VongCung> = ['truongSinh', 'bacSi', 'thaiTue', 'tuongTinh'];
    for (const k of truong) {
      const cacTen = lsv.cung12.map((c) => c.vong[k]);
      expect(new Set(cacTen).size, k).toBe(12);
      const vong = VONG.find((v) => v.sao.some((s) => s.ten === cacTen[0]));
      expect(thuTu(cacTen), k).toEqual(thuTu(vong?.sao.map((s) => s.ten) ?? []));
    }
  });

  it('đủ 14 chính tinh, lục cát, lục sát, Hóa Lộc/Quyền/Khoa/Kỵ; sao/phuTinh cũ là tập con của saoTatCa', () => {
    const lsv = laCoDinh();
    expect(CHINH_TINH).toHaveLength(14);
    expect(Object.keys(lsv.viTriSao)).toHaveLength(14);
    for (const ten of [...LUC_CAT, ...LUC_SAT]) {
      expect(TEN_ENGINE.has(ten), ten).toBe(true);
      expect(lsv.viTriSaoTatCa[ten], ten).toHaveLength(1);
    }
    const nhanHoa = new Set(lsv.cung12.flatMap((c) => c.saoTatCa.map((s) => s.hoa).filter((h): h is LoaiHoa => h !== undefined)));
    expect([...nhanHoa].sort()).toEqual(['Khoa', 'Kỵ', 'Lộc', 'Quyền'].sort());
    expect(new Set(Object.values(lsv.tuHoa))).toEqual(new Set<LoaiHoa>(['Lộc', 'Quyền', 'Khoa', 'Kỵ']));
    for (const c of lsv.cung12) {
      expect(c.sao, c.chi).toEqual(c.saoTatCa.filter((s) => s.nhom === 'chính tinh').map((s) => s.ten));
      for (const t of c.phuTinh) {
        if (t.includes(' hóa ')) expect(c.saoTatCa.some((s) => `${s.ten} hóa ${s.hoa ?? ''}` === t), `${c.chi} ${t}`).toBe(true);
        else expect(c.saoTatCa.some((s) => s.ten === t), `${c.chi} ${t}`).toBe(true);
      }
      expect(c.daiHan.chiCung, c.chi).toBe(c.chi);
    }
  });

  it('mọi file data có source (URL); mọi sao có khoQuyet hoặc null kèm ghi chú "chỉ có iztro"; nguồn iztro ghi commit', () => {
    const thuMucData = fileURLToPath(new URL('../data/tu-vi/', import.meta.url));
    const cacFile = ['dai-han-luu-nien.json', 'sao-phu-tinh.json', 'sao-tap-quy.json', 'sao-theo-cuc.json', 'sao-vong-12-cung.json', 'thang-nhuan.json', 'tu-hoa.json', 'tu-vi.json',
      'menh-than-chu.json', 'do-sang.json', 'tieu-han-luu-dieu.json', 'dau-quan-luu-thang.json', 'luan-giai.json', 'luan-giai-dot7.json', 'luan-giai-dot8-dao.json',
      // đợt 9: vòng 12 giai đoạn theo ngũ hành nạp âm + ngũ hành từng sao (generator nap-am-truong-sinh.py, tu-vi-ngu-hanh-sao.py — cắt máy từ bản thảo đã lưu)
      'nap-am-truong-sinh.json', 'ngu-hanh-sao.json',
      'thap-bat-phi-tinh.json',   // đợt 9: lá số 十八飛星 (generator tu-vi-thap-bat-phi-tinh.py — cắt máy từ 續道藏本 + bản in)
      'giao-khoa.json',   // đợt 11: giáo khoa bổ ngữ cảnh từng cung (generator bo-sung-giao-khoa-dot11.py — cắt máy giáo trình + 卷二)
      'luan-han-quan-3.json',   // đợt 11: luận hạn 《全書》卷三 — THAM KHẢO, không đánh giá (cutter tu-vi-dot11-luan-han.py)
      'luan-han-quan-3-danh-gia.json',   // đợt 12: bảng ánh xạ ĐẠI HẠN 2 chương hành hạn (generator bo-sung-luan-han-danh-gia.py — ánh xạ nguyên văn dòng 130–295)
      'thai-vat-kim-tinh.json'];   // đợt 12: 太乙金井局 12 đồ — THAM KHẢO (cutter tu-vi-dot12-kim-tinh.py)
    expect(readdirSync(thuMucData).filter((f) => f.endsWith('.json')).sort()).toEqual([...cacFile].sort());
    for (const f of cacFile) {
      const src = docJson(join(thuMucData, f)).source;
      expect(typeof src === 'string' && src.includes('http'), f).toBe(true);
      // file nào dẫn iztro thì phải ghi đủ commit hash
      if (typeof src === 'string' && src.includes('iztro')) expect(src, f).toContain(IZTRO_COMMIT);
    }
    // đợt 10: data phong-thuy/phong-thuy-nam.json (generator phong-thuy-nam.py) — khóa thư mục mới + methodFlag
    const thuMucPhongThuy = fileURLToPath(new URL('../data/phong-thuy/', import.meta.url));
    expect(readdirSync(thuMucPhongThuy).filter((f) => f.endsWith('.json')).sort()).toEqual(['phong-thuy-nam.json']);
    const pt10 = docJson(join(thuMucPhongThuy, 'phong-thuy-nam.json')) as {
      source: string;
      methodFlag: string;
      menhQue: { methodFlag: string };
      cuuTinhNam: { quyTacNam: { methodFlag: string } };
    };
    expect(pt10.source).toContain('http');
    expect(pt10.methodFlag).toContain('CUT-MAY-FROM-RAW');
    expect(pt10.menhQue.methodFlag).toContain('METHOD-HEURISTIC');
    expect(pt10.cuuTinhNam.quyTacNam.methodFlag).toContain('METHOD-HEURISTIC');
    // đợt 10: data/rules/van-thang-luan.json (generator bo-sung-van-thang-luan.py) — 25 trích + 9 quy tắc
    const vt10 = docJson(fileURLToPath(new URL('../data/rules/van-thang-luan.json', import.meta.url))) as {
      source: string;
      methodFlag: string;
      coThu: Record<string, unknown>;
      quyTac: unknown[];
    };
    expect(vt10.source).toContain('http');
    expect(vt10.methodFlag).toContain('METHOD-HEURISTIC');
    expect(Object.keys(vt10.coThu)).toHaveLength(25);
    expect(vt10.quyTac).toHaveLength(9);
    for (const s of [...DANH_MUC_SAO, ...TU_HOA]) {
      expect(s.ten.length > 0 && typeof s.ghiChu === 'string', s.ten).toBe(true);
      expect(s.khoQuyet === null || s.khoQuyet.length > 0, s.ten).toBe(true);
      expect(s.nguonGiaoTrinh === null || s.nguonGiaoTrinh.includes('http'), s.ten).toBe(true);
      expect(s.nguonIztro === null || s.nguonIztro.includes('github.com/SylarLong/iztro'), s.ten).toBe(true);
      if (s.khoQuyet === null) expect(s.ghiChu, s.ten).toContain('iztro');
    }
    // sao không có nguồn iztro = đúng các sao chỉ có trong giáo trình
    expect(DANH_MUC_SAO.filter((s) => !s.nguonIztro).map((s) => s.ten).sort()).toEqual(CHI_ENGINE.filter((t) => t !== 'Kiếp Sát').sort());
    // không có khẩu quyết giáo trình ⇔ không có nguồn giáo trình; từ đợt 2 (27/12/2026) mọi sao ĐỀU có nguồn văn bản (19 sao + vòng Tướng Tinh trước đó chỉ có iztro)
    const khongKhoQuyet = DANH_MUC_SAO.filter((s) => s.khoQuyet === null).map((s) => s.ten).sort();
    expect(DANH_MUC_SAO.filter((s) => !s.nguonGiaoTrinh).map((s) => s.ten).sort()).toEqual(khongKhoQuyet);
    expect(khongKhoQuyet).toEqual([]);
    for (const v of VONG) {
      expect(v.khoQuyet !== null && v.nguonGiaoTrinh !== null, v.ten).toBe(true);
      for (const s of v.sao) expect(s.khoQuyet !== null && s.nguonGiaoTrinh?.includes('http'), s.ten).toBe(true);
    }
    // sao mới/điền nguồn đợt 2: nguồn văn bản ghi URL
    for (const ten of ['Phi Liêm', 'Thiên Đức', 'Nguyệt Đức', 'Niên Giải', 'Thiên Vu', 'Thiên Nguyệt', 'Âm Sát', 'Lưu Hà']) {
      const s = DANH_MUC_SAO.find((x) => x.ten === ten)!;
      expect(s.khoQuyet!.length, ten).toBeGreaterThan(20);
      expect(s.nguonGiaoTrinh!.includes('http'), ten).toBe(true);
    }
    for (const s of TU_HOA) expect(Object.keys(s.ma ?? {}), s.ten).toHaveLength(10);
  });

  it('bảng tra cục của giáo trình khớp nạp âm của can chi cung Mệnh (10 can × 12 chi = 120 tổ hợp)', () => {
    let dem = 0;
    for (const [capCan, cot] of Object.entries(BANG_TRA_CUC)) {
      for (const can of capCan.split(' ')) {
        expect(CAN, can).toContain(can);
        for (const [capChi, cuc] of Object.entries(cot)) {
          for (const chi of capChi.split(' ')) {
            // cục lấy theo nạp âm của can-chi CUNG; can cung suy từ can năm bằng Ngũ Hổ Đôn
            expect(nguHanhCucCuaCung(canThang(can, chi), chi), `${can} ${chi}`).toBe(cuc);
            dem++;
          }
        }
      }
    }
    expect(dem).toBe(120);
  });

  it('bảng map tên iztro ↔ engine trong test khớp trường tenIztroVi của data', () => {
    const tuData = (ds: Sao[]): Record<string, string> => Object.fromEntries(ds.filter((s) => s.tenIztroVi).map((s) => [s.tenIztroVi as string, s.ten]));
    expect(tuData([...CHINH_TINH, ...PHU_TINH, ...TAP_QUY])).toEqual(MAP_NATAL);
    for (const [tenVong, bang] of [['Bác Sĩ', MAP_BAC_SI], ['Thái Tuế', MAP_THAI_TUE], ['Tướng Tinh', MAP_TUONG_TINH]] as const) {
      const vong = VONG.find((v) => v.ten === tenVong);
      expect(tuData(vong?.sao ?? []), tenVong).toEqual(bang);
    }
    const vongTruongSinh = VONG.find((v) => v.ten === 'Trường Sinh');
    expect(tuData(vongTruongSinh?.sao ?? [])).toEqual({});
  });
});

// ═══════════════ C. QUY TẮC GIÁO TRÌNH (iztro không có hoặc làm khác) ═══════════════
const bcGia = (canNam: string, chiNam: string, phu: Partial<BoiCanhAnSao> = {}): BoiCanhAnSao => ({
  iGio: 0, thang: 1, ngay: 1, canNam, chiNam, cuc: 4, menhChi: 'Tý', thanChi: 'Tý', gioiTinh: 'nam', duongNamAmNu: false, ...phu,
});
const viTri = (bc: BoiCanhAnSao, ten: string): string[] => anSao(bc).viTri.get(ten) ?? [];

describe('Tử Vi toàn tập — quy tắc giáo trình mà iztro không có hoặc làm khác', () => {
  it('Tuần Không (Bài 15 ví dụ 1–3; cổ thư §38): an ở 2 cung thiếu can của tuần', () => {
    expect(thuTu(viTri(bcGia('Đinh', 'Tỵ'), 'Tuần Không'))).toEqual(['Sửu', 'Tý']);
    expect(thuTu(viTri(bcGia('Tân', 'Sửu'), 'Tuần Không'))).toEqual(['Thìn', 'Tỵ']);
    expect(thuTu(viTri(bcGia('Bính', 'Ngọ'), 'Tuần Không'))).toEqual(['Dần', 'Mão']);
    const cot: Array<[string, string]> = [['Tý', 'Tuất Hợi'], ['Tuất', 'Thân Dậu'], ['Thân', 'Ngọ Mùi'], ['Ngọ', 'Thìn Tỵ'], ['Thìn', 'Dần Mão'], ['Dần', 'Tý Sửu']];
    for (const [chiNam, kyVong] of cot) expect(thuTu(viTri(bcGia('Giáp', chiNam), 'Tuần Không')), chiNam).toEqual(thuTu(kyVong.split(' ')));
  });

  it('Triệt Không (Bài 15: tính theo tháng): Giáp–Kỷ → Tuất Hợi, Mậu–Quý → Tý Sửu (còn 3 nhóm là suy diễn, ghi trong data)', () => {
    for (const [can, kyVong] of [['Giáp', 'Tuất Hợi'], ['Kỷ', 'Tuất Hợi'], ['Mậu', 'Tý Sửu'], ['Quý', 'Tý Sửu']] as const) {
      expect(thuTu(viTri(bcGia(can, 'Tý'), 'Triệt Không')), can).toEqual(thuTu(kyVong.split(' ')));
    }
  });

  it('Phá Toái (cổ thư §46): Tý Ngọ Mão Dậu → Tỵ; Dần Thân Tỵ Hợi → Dậu; Thìn Tuất Sửu Mùi → Sửu', () => {
    for (const [chiNam, kyVong] of [['Tý', 'Tỵ'], ['Ngọ', 'Tỵ'], ['Mão', 'Tỵ'], ['Dậu', 'Tỵ'], ['Dần', 'Dậu'], ['Thân', 'Dậu'], ['Tỵ', 'Dậu'], ['Hợi', 'Dậu'], ['Thìn', 'Sửu'], ['Tuất', 'Sửu'], ['Sửu', 'Sửu'], ['Mùi', 'Sửu']] as const) {
      expect(viTri(bcGia('Giáp', chiNam), 'Phá Toái'), chiNam).toEqual([kyVong]);
    }
  });

  it('Thiên Không ở cung sau Thái Tuế; Đẩu Quân đếm nghịch tháng rồi thuận giờ từ Thái Tuế (Bài 15)', () => {
    expect(viTri(bcGia('Quý', 'Mùi'), 'Thiên Không')).toEqual(['Thân']);
    // năm Tý: Thái Tuế at Tý = tháng Giêng; tháng 3 → Tuất; từ Tuất kể giờ Tý, giờ Dần (iGio 2) → Tý
    expect(viTri(bcGia('Quý', 'Tý', { thang: 3, iGio: 2 }), 'Đẩu Quân')).toEqual(['Tý']);
    expect(viTri(bcGia('Quý', 'Tý', { thang: 1, iGio: 0 }), 'Đẩu Quân')).toEqual(['Tý']);
  });

  it('Quốc Ấn = Lộc Tồn + 8, Đường Phù = Lộc Tồn − 7 (Bài 10)', () => {
    expect(viTri(bcGia('Giáp', 'Tý'), 'Quốc Ấn')).toEqual(['Tuất']);
    expect(viTri(bcGia('Giáp', 'Tý'), 'Đường Phù')).toEqual(['Mùi']);
    const locTon = TAP_QUY.concat(PHU_TINH).find((s) => s.ten === 'Lộc Tồn');
    expect(Object.keys(locTon?.ma ?? {})).toHaveLength(10);
    for (const can of CAN) {
      const loc = viTri(bcGia(can, 'Tý'), 'Lộc Tồn')[0];
      expect(loc, can).toBeDefined();
      expect(viTri(bcGia(can, 'Tý'), 'Quốc Ấn'), can).toEqual([chiTai(chiIndex(loc ?? '') + 8)]);
      expect(viTri(bcGia(can, 'Tý'), 'Đường Phù'), can).toEqual([chiTai(chiIndex(loc ?? '') - 7)]);
    }
  });

  it('thí dụ bảng tra Bài 10: Thiên Quan, Thiên Phúc (tuổi Bính), Thiên Trù (tuổi Kỷ)', () => {
    expect(viTri(bcGia('Bính', 'Tý'), 'Thiên Quan')).toEqual(['Tỵ']);
    expect(viTri(bcGia('Bính', 'Tý'), 'Thiên Phúc')).toEqual(['Tý']);
    expect(viTri(bcGia('Kỷ', 'Hợi'), 'Thiên Trù')).toEqual(['Thân']);
  });

  it('Thai Phụ – Phong Cáo (Bài 14 thí dụ: giờ Tý → Văn Khúc Thìn → Thai Phụ Ngọ, Phong Cáo Dần)', () => {
    expect(viTri(bcGia('Giáp', 'Tý', { iGio: 0 }), 'Văn Khúc')).toEqual(['Thìn']);
    expect(viTri(bcGia('Giáp', 'Tý', { iGio: 0 }), 'Thai Phụ')).toEqual(['Ngọ']);
    expect(viTri(bcGia('Giáp', 'Tý', { iGio: 0 }), 'Phong Cáo')).toEqual(['Dần']);
  });

  it('Thiên Y cùng Thiên Diêu; Giải Thần cùng Phượng Các (Bài 13)', () => {
    for (const thang of [1, 4, 7, 11]) {
      const bc = bcGia('Canh', 'Ngọ', { thang, iGio: 3 });
      expect(viTri(bc, 'Thiên Y'), `tháng ${thang}`).toEqual(viTri(bc, 'Thiên Diêu'));
      expect(viTri(bc, 'Giải Thần'), `tháng ${thang}`).toEqual(viTri(bc, 'Phượng Các'));
    }
  });

  it('Lộc Tồn treo tại Lâm Quan của can (bảng trường sinh data/rules) — Nhâm → Hợi, Quý → Tý', () => {
    for (const can of CAN) {
      const lamQuan = Object.entries(mapTruongSinh(can)).find(([, trangThai]) => trangThai === 'Lâm Quan')?.[0];
      expect(viTri(bcGia(can, 'Tý'), 'Lộc Tồn'), can).toEqual([lamQuan]);
    }
    expect(viTri(bcGia('Nhâm', 'Tý'), 'Lộc Tồn')).toEqual(['Hợi']);
    expect(viTri(bcGia('Quý', 'Tý'), 'Lộc Tồn')).toEqual(['Tý']);
    // cổ thư §24: Lộc Tồn tại Tý thì Kình ở Sửu, Đà ở Hợi
    expect(viTri(bcGia('Quý', 'Tý'), 'Kình Dương')).toEqual(['Sửu']);
    expect(viTri(bcGia('Quý', 'Tý'), 'Đà La')).toEqual(['Hợi']);
  });

  it('tứ hóa 10 can đúng bảng giáo trình Bài 10', () => {
    // nguyên văn Bài 10: Giáp: Liêm–Phá–Vũ Dương; Ất: Cơ–Lương–Vi–Âm; Bính: Đồng–Cơ–Xương–Liêm; Đinh: Âm–Đồng–Cơ–Cự;
    // Mậu: Tham–Nguyệt–Bật–Cơ; Kỷ: Vũ–Tham–Lương–Khúc; Canh: Nhật–Vũ–Âm–Đồng; Tân: Cự–Dương–Khúc–Xương; Nhâm: Lương–vi–Phủ–Vũ; Quý: Phá–Môn–Âm–Tham
    const kyVong: Record<string, string[]> = {
      Giáp: ['Liêm Trinh', 'Phá Quân', 'Vũ Khúc', 'Thái Dương'], Ất: ['Thiên Cơ', 'Thiên Lương', 'Tử Vi', 'Thái Âm'],
      Bính: ['Thiên Đồng', 'Thiên Cơ', 'Văn Xương', 'Liêm Trinh'], Đinh: ['Thái Âm', 'Thiên Đồng', 'Thiên Cơ', 'Cự Môn'],
      Mậu: ['Tham Lang', 'Thái Âm', 'Hữu Bật', 'Thiên Cơ'], Kỷ: ['Vũ Khúc', 'Tham Lang', 'Thiên Lương', 'Văn Khúc'],
      Canh: ['Thái Dương', 'Vũ Khúc', 'Thái Âm', 'Thiên Đồng'], Tân: ['Cự Môn', 'Thái Dương', 'Văn Khúc', 'Văn Xương'],
      Nhâm: ['Thiên Lương', 'Tử Vi', 'Thiên Phủ', 'Vũ Khúc'], Quý: ['Phá Quân', 'Cự Môn', 'Thái Âm', 'Tham Lang'],
    };
    const thuTuHoa: LoaiHoa[] = ['Lộc', 'Quyền', 'Khoa', 'Kỵ'];
    for (const can of CAN) {
      // bảng trong data: mỗi loại hóa → sao bị hóa theo can
      const theoData = thuTuHoa.map((loai) => TU_HOA.find((h) => LOAI_HOA_THEO_TEN[h.ten] === loai)?.ma?.[can]);
      expect(theoData, can).toEqual(kyVong[can]);
      // máy an sao gắn đúng nhãn vào đúng sao
      const hoa = anSao(bcGia(can, 'Tý')).hoa;
      expect(kyVong[can].map((ten) => hoa.get(ten) ?? ''), can).toEqual(thuTuHoa);
    }
    const lsv = laCoDinh(); // Canh Ngọ
    expect(lsv.tuHoa).toEqual({ 'Thái Dương': 'Lộc', 'Vũ Khúc': 'Quyền', 'Thái Âm': 'Khoa', 'Thiên Đồng': 'Kỵ' });
  });

  it('đại hạn theo cổ thư §49: dương nam/âm nữ thuận, âm nam/dương nữ nghịch, khởi tại Mệnh với tuổi = số cục', () => {
    expect(laDuongNamAmNu('Giáp', 'nam')).toBe(true);
    expect(laDuongNamAmNu('Ất', 'nu')).toBe(true);
    expect(laDuongNamAmNu('Giáp', 'nu')).toBe(false);
    expect(laDuongNamAmNu('Ất', 'nam')).toBe(false);
    const bc = { ...bcGia('Canh', 'Tý'), menhChi: 'Tý', cuc: 4, duongNamAmNu: true };
    const ds = anDaiHan(bc, 1984);
    const tomTat = (d: DaiHan): string[] => [d.tenCung, d.chiCung, String(d.tuoiBatDau), String(d.tuoiKetThuc)];
    expect(ds).toHaveLength(12);
    expect(ds.slice(0, 2).map(tomTat)).toEqual([['Mệnh', 'Tý', '4', '13'], ['Phụ Mẫu', 'Sửu', '14', '23']]);
    expect(ds[0]?.namBatDau).toBe(1984 + 4 - 1);
    expect(huongDaiHan(bc)).toBe('thuận');
    const nghich = anDaiHan({ ...bc, duongNamAmNu: false }, 1984);
    expect(huongDaiHan({ ...bc, duongNamAmNu: false })).toBe('nghịch');
    expect(nghich[0] && tomTat(nghich[0])).toEqual(['Mệnh', 'Tý', '4', '13']);
    expect(nghich[1] && tomTat(nghich[1])).toEqual(['Phụ Mẫu', 'Hợi', '14', '23']);
  });

  it('lưu niên: Lưu Mệnh tại chi năm, 12 cung đếm thuận, vòng Thái Tuế + Tướng Tinh của năm, tuổi mụ, cung hạn', () => {
    const ln = luuNienTuVi(laCoDinh(), 2027); // 2027 Đinh Mùi
    expect([ln.nam, ln.namCanChi, ln.chiNam, ln.luuMenhChi, ln.tuoiMu]).toEqual([2027, 'Đinh Mùi', 'Mùi', 'Mùi', 38]);
    expect(ln.cacCung.map((c) => `${c.chi}:${c.tenCungLuuNien}`).slice(0, 3)).toEqual(['Mùi:Lưu Mệnh', 'Thân:Lưu Phụ Mẫu', 'Dậu:Lưu Phúc Đức']);
    expect(ln.cacCung[7]).toEqual({ chi: 'Dần', tenCungLuuNien: 'Lưu Tật Ách', tenCungBanMenh: 'Điền Trạch' });
    expect(ln.thaiTue.map((s) => `${s.ten}@${s.chi}`).slice(0, 3)).toEqual(['Thái Tuế@Mùi', 'Thiếu Dương@Thân', 'Tang Môn@Dậu']);
    expect(ln.thaiTue.map((s) => s.ten)).toEqual(['Thái Tuế', 'Thiếu Dương', 'Tang Môn', 'Thiếu Âm', 'Quan Phù', 'Tử Phù', 'Tuế Phá', 'Long Đức', 'Bạch Hổ', 'Phúc Đức', 'Điếu Khách', 'Trực Phù']);
    expect(ln.tuongTinh[0]).toEqual({ ten: 'Tướng Tinh', tenKhac: [], chi: 'Mão' }); // Hợi Mão Mùi năm → Tướng Tinh Mão
    expect(ln.daiHan).toEqual({ chiSo: 4, chiCung: 'Dần', tenCung: 'Điền Trạch' }); // 38 tuổi thuộc hạn 35–44
    expect(() => luuNienTuVi(laCoDinh(), 1899)).toThrow();
  });

  it('vòng Thái Tuế Tử Vi khớp vòng Thái Tuế Tử Bình (hai bảng hai nguồn, chỉ khác tên vài sao)', () => {
    const lsv = laCoDinh();
    const chiNamSinh = lsv.namCanChi.split(' ')[1]!; // Ngọ
    // Bảng Tử Bình neo Thái Tuế ở chi tuổi; lá lưu niên Tử Vi neo ở chi năm → so ở năm cùng chi với chi tuổi (2026 Bính Ngọ)
    const tb = thaiTueLuuNien(chiNamSinh, chiNamSinh).viTri;
    const tv = luuNienTuVi(lsv, 2026).thaiTue;
    expect(tv[0]).toMatchObject({ ten: 'Thái Tuế', chi: chiNamSinh });
    expect(tv.map((s) => s.chi)).toEqual(tb.map((s) => s.chi)); // cùng mốc, cùng chiều thuận
    for (let k = 0; k < 12; k++) {
      const a = tb[k]!, b = tv[k]!;
      expect(a.khoangCach).toBe(k);
      const cungMotSao = a.ten === b.ten || b.tenKhac.includes(a.ten) || a.tenKhac.includes(b.ten);
      if (!cungMotSao) throw new Error(`cách Thái Tuế ${k} cung: Tử Bình "${a.ten}" ≠ Tử Vi "${b.ten}"`);
    }
    // tên khác lấy từ data để người đọc đối chiếu được với báo cáo Tử Bình
    expect(tv.filter((s) => s.tenKhac.length).map((s) => `${s.ten}=${s.tenKhac.join('/')}`)).toEqual([
      'Thiếu Dương=Thái Dương', 'Thiếu Âm=Thái Âm', 'Phúc Đức=Thiên Đức', 'Trực Phù=Bệnh Phù',
    ]);
  });

  it('tháng nhuận: hai chế độ đúng quy ước ghi trong data', () => {
    expect(CHE_DO_THANG_NHUAN_MAC_DINH).toBe('theo-so-thang');
    expect(thangHieuDung(4, true, 10, 'theo-so-thang')).toBe(4);
    expect(thangHieuDung(4, true, 22, 'theo-so-thang')).toBe(4);
    expect(thangHieuDung(4, true, 15, 'nua-thang')).toBe(4);
    expect(thangHieuDung(4, true, 16, 'nua-thang')).toBe(5);
    expect(thangHieuDung(12, true, 22, 'nua-thang')).toBe(1);
    expect(thangHieuDung(3, false, 22, 'nua-thang')).toBe(3);
  });

  it('API công cộng lapLaSo vẫn trả đủ trường cũ và có thêm trường mới', () => {
    const lsv = lapLaSo({ ...sangInput(LA_CO_DINH), loai: 'tu-vi' }) as LaSoTuViQuaEngine;
    expect(lsv.cung12).toHaveLength(12);
    expect(lsv.cung12.some((c) => c.phuTinh.length > 0)).toBe(true);
    expect(typeof lsv.viTriSao['Tử Vi']).toBe('string');
    expect(lsv.cung12[0]?.saoTatCa.length).toBeGreaterThan(0);
    expect(lsv.daiHan[0]?.tuoiBatDau).toBe(lsv.cuc.so);
    expect(lsv.cung12.every((c) => c.phuTinh.every((t) => c.saoTatCa.some((s) => s.ten === t || `${s.ten} hóa ${s.hoa ?? ''}` === t)))).toBe(true);
  });

  it('engine runtime không import iztro (iztro chỉ là oracle trong test)', () => {
    const thuMucSrc = fileURLToPath(new URL('../src/', import.meta.url));
    const cacFile = ['tu-vi.ts', ...readdirSync(join(thuMucSrc, 'tu-vi')).filter((f) => f.endsWith('.ts')).map((f) => join('tu-vi', f))];
    for (const f of cacFile) {
      const ma = readFileSync(join(thuMucSrc, f), 'utf8');
      expect(/from\s+['"]iztro|require\(['"]iztro|import\(['"]iztro/.test(ma), f).toBe(false);
    }
  });
});
