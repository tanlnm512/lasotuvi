// Đợt 15 (31/12/2026) — lớp BÀI LUẬN Tử Vi: composer CHỌN + XẾP các mảnh luận CÓ SẢN của
// buildLuanGiaiTuVi (đợt 6–8, data/tu-vi/luan-giai.json + luan-giai-dot7.json). Engine KHÔNG sinh câu
// mới và KHÔNG dò thêm luật: mỗi ManhBaiLuan là một DoanTuVi đã có nguồn (trich/nguon/dong giữ nguyên),
// máy chỉ chấm điểm ưu tiên theo quy ước (in từng dòng trong kết quả — quyUoc), khử trùng trùng lặp
// (cùng cung + cùng tập sao = cùng điều kiện → giữ 1 câu, số mảnh bị gộp ghi vào cungNguon) rồi xếp vào
// chương (chuDe/theoCung của bản mệnh, daiHan, luuNien). METHOD-HEURISTIC: máy chỉ chọn và xếp thứ tự,
// mọi câu đều truy ngược được về pool gốc. Hàm thuần — không dùng Date, cùng input ra cùng JSON.
// Test: tests/tu-vi-bai-luan.test.ts (lá âm lịch 19/10/1990 giờ Tỵ nam + lá dương 1995-06-15 nữ).
import { CHI } from '../engine/rules';
import type {
  BaiLuanTuVi,
  ChuongBaiLuan,
  DaiHanBaiLuan,
  DoanTuVi,
  LuuNienBaiLuan,
  LuanGiaiTuVi,
  ManhBaiLuan,
  ToneBaiLuan,
} from '../engine/types';
import type { LaSoTuVi, LoaiHoa, NhomSao } from './types';

// ==================== QUY ƯỚC CHỌN (in nguyên văn vào kết quả — BaiLuanTuVi.quyUoc) ====================

const QUY_UOC_BAI_LUAN: readonly string[] = [
  'Nguồn: mọi mảnh bài luận là câu cổ thư CÓ SẢN của buildLuanGiaiTuVi (đợt 6–8, 《紫微斗數全書》); máy chỉ chọn và xếp, không đặt thêm câu.',
  'METHOD-HEURISTIC: máy chỉ chọn và xếp thứ tự các câu đã có nguồn, không sinh câu mới.',
  "Điểm ưu tiên: +40 nếu mảnh có trạng thái đối chiếu 'khớp', −25 nếu 'không dò' (mảnh 'không khớp' và nhóm tham khảo G.thamKhao bị bỏ hẳn).",
  '+30 cho mảnh thuộc dot7.menhChi (得地/失陷诀 Mệnh theo chi) và cho cách cục khớp (G.cach trangThai khớp).',
  '+30 nếu điều kiện mảnh nêu chính tinh của lá (so tên sao với danh sách chính tinh tại cung/tam hợp); −15 nếu chỉ toàn tạp quỹ.',
  '+20 nhóm C/G.menhSaoChi; +15 nhóm G.toHop; +10 nhóm M.van/C.chung/H; +5 nhóm M.chi/M.menh/M.nam/M.nu; nhóm M.han/M.menh_han +10 ở đại hạn/lưu niên.',
  '+15 nếu mảnh nhắc sao đang hóa của lá (bốn sao tứ hóa theo can năm).',
  'Khử trùng: cùng cung + cùng tập sao (so chuỗi chuDe+dieuKien với sao thật của lá thuộc cung hoặc tam hợp, KHÔNG quét danh sách sao toàn cục) chỉ giữ mảnh ưu tiên cao nhất — cungNguon = số mảnh bị gộp; cùng điểm thì giữ id nhỏ hơn.',
  'Luật miễn gộp: các nhóm khung G.menhChiDat, G.menhChiDot (Mệnh theo chi 得地/失陷), G.cach (cách cục) và H (hỏi–đáp) chỉ gộp trong cùng nhóm — câu khung trả lời câu hỏi khác câu sao-lẻ dù cùng bộ sao, nên key của 4 nhóm này thêm suffix nhóm riêng.',
  'Cap: chương theo cung ≤ 12 mảnh, chương chủ đề ≤ 10 (lưu ý ≤ 8), mỗi đại hạn ≤ 8, mỗi lưu niên ≤ 5; luanHanQuan3 tối đa 2 đoạn 卷三 mỗi vận.',
  'Thứ tự trong chương: ưu tiên giảm dần; cùng điểm xếp theo id tăng dần (so chuỗi).',
  "Bản dịch cổ thư là 'dịch tham khảo'; tone suy từ ketLuan chữ Hán của câu: 吉 → cát, 凶 → hung, còn lại trung (không suy tone từ nội dung tiếng Việt).",
];

// ==================== NHẬN DIỆN SAO THẬT TRONG VĂN BẢN MẢNH (cho key khử trùng + điểm) ====================

/** Văn bản dùng để so tên sao của một mảnh: chuDe + từng dòng dieuKien (đối chiếu cơ học) */
export function vanBanDoanTuVi(d: DoanTuVi): string {
  return [d.chuDe, ...(d.dieuKien ?? [])].join('\n');
}

/**
 * Bảng sao thật của lá tại một chi: cung ấy + 2 cung tam hợp — tên sao → nhóm.
 * Bỏ sao của 4 vòng 12 cung (nhom 'vòng-12-cung') — tên vòng trùng tên sao thường gây khớp sai.
 */
export function boSaoCuaChi(lsv: LaSoTuVi, cungChi: string): Map<string, NhomSao> {
  const bo = new Map<string, NhomSao>();
  const i = CHI.indexOf(cungChi);
  if (i < 0) return bo;
  for (const k of [0, 4, 8]) {
    const cung = lsv.cung12.find((c) => c.chi === CHI[(i + k) % 12]);
    for (const s of cung?.saoTatCa ?? []) {
      if (s.nhom === 'vòng-12-cung') continue;
      if (!bo.has(s.ten)) bo.set(s.ten, s.nhom);
    }
  }
  return bo;
}

/** Tập tên sao thật (cung + tam hợp) xuất hiện trong văn bản — sắp alphabet, dùng cho key + điểm ưu tiên */
export function timSaoTrongVanBan(text: string, boSao: Map<string, NhomSao>): string[] {
  const kq: string[] = [];
  for (const [ten] of boSao) if (text.includes(ten)) kq.push(ten);
  return kq.sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));
}

/** Các nhóm khung được miễn gộp chéo (y như H) — đúng 4 nhóm, kể tên trong quyUoc */
const NHOM_KHUNG: ReadonlySet<string> = new Set(['H', 'G.menhChiDat', 'G.menhChiDot', 'G.cach']);

/**
 * Key khử trùng của mảnh: `cungChi|tập sao (alphabet, nối ',')`.
 * Các nhóm KHUNG (G.menhChiDat, G.menhChiDot, G.cach, H) thêm suffix nhóm riêng — chỉ gộp trong cùng
 * nhóm: câu khung trả lời câu hỏi khác câu sao-lẻ dù cùng bộ sao, gộp chéo là mất câu khung.
 */
export function khoaGopManh(cungChi: string, sao: string[], nhom: string): string {
  const saoXep = [...sao].sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));
  return `${cungChi}|${saoXep.join(',')}` + (NHOM_KHUNG.has(nhom) ? `|${nhom}` : '');
}

/** tone của mảnh: ketLuan chữ Hán chứa 吉 → 'cat', 凶 → 'hung', còn lại 'trung' */
const toneCuaKetLuan = (ketLuan?: string): ToneBaiLuan =>
  ketLuan?.includes('吉') ? 'cat' : ketLuan?.includes('凶') ? 'hung' : 'trung';

// ==================== ĐIỂM ƯU TIÊN + KHỬ TRÙNG ====================

/** Điểm nhóm — đúng bảng quy ước (nhóm M.han/M.menh_han chỉ ở ngữ cảnh hạn/lưu niên) */
const DIEM_NHOM: Record<string, number> = {
  C: 20,
  'G.menhSaoChi': 20,
  'G.toHop': 15,
  'M.van': 10,
  'C.chung': 10,
  H: 10,
  'M.chi': 5,
  'M.menh': 5,
  'M.nam': 5,
  'M.nu': 5,
};

const diemNhom = (nhom: string, laHan: boolean): number => {
  if (laHan && (nhom === 'M.han' || nhom === 'M.menh_han')) return 10;
  return Object.prototype.hasOwnProperty.call(DIEM_NHOM, nhom) ? DIEM_NHOM[nhom]! : 0;
};

/** Một mảnh pool kèm điểm đã chấm + key khử trùng */
interface ManhNguon {
  d: DoanTuVi;
  cungChi: string;
  sao: string[];
  diem: number;
  key: string;
}

function manhNguon(
  d: DoanTuVi,
  cungChi: string,
  boSao: Map<string, NhomSao>,
  tuHoa: Record<string, LoaiHoa>,
  laHan: boolean,
  khoi30: boolean
): ManhNguon {
  const sao = timSaoTrongVanBan(vanBanDoanTuVi(d), boSao);
  let diem = 0;
  if (d.trangThai === 'khớp') diem += 40;
  else if (d.trangThai === 'không dò') diem -= 25;
  if (khoi30) diem += 30;
  if (sao.some((ten) => boSao.get(ten) === 'chính tinh')) diem += 30;
  else if (sao.length > 0 && sao.every((ten) => boSao.get(ten) === 'tạp quỹ')) diem -= 15;
  diem += diemNhom(d.nhom, laHan);
  if (sao.some((ten) => Object.prototype.hasOwnProperty.call(tuHoa, ten))) diem += 15;
  return { d, cungChi, sao, diem, key: khoaGopManh(cungChi, sao, d.nhom) };
}

const sapManh = (a: ManhBaiLuan, b: ManhBaiLuan): number =>
  b.uuTien - a.uuTien || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0);

/** Đoạn pool thành ManhBaiLuan (giữ nguyên nguồn, tone suy từ ketLuan) */
function lapManh(m: ManhNguon, cungNguon: number): ManhBaiLuan {
  const d = m.d;
  return {
    id: d.id,
    chuDe: d.chuDe,
    vanBan: d.vanBan,
    ...(d.ketLuan !== undefined ? { ketLuan: d.ketLuan } : {}),
    ...(d.trangThai !== undefined ? { trangThai: d.trangThai } : {}),
    ...(d.dieuKien !== undefined ? { dieuKien: d.dieuKien } : {}),
    ...(d.bienThe !== undefined ? { bienThe: d.bienThe } : {}),
    trich: d.trich,
    nguon: d.nguon,
    dong: d.dong,
    cungChi: m.cungChi,
    nhom: d.nhom,
    cungNguon,
    tone: toneCuaKetLuan(d.ketLuan),
    uuTien: m.diem,
    ...(d.ghiChu !== undefined ? { ghiChu: d.ghiChu } : {}),
  };
}

/**
 * Chọn mảnh từ pool: bỏ hẳn 'không khớp' + nhóm G.thamKhao; cùng key giữ mảnh điểm cao nhất
 * (cùng điểm → id nhỏ hơn) và đếm số mảnh bị gộp vào cungNguon; sắp ưu tiên giảm dần.
 */
function chonManh(pool: ManhNguon[]): ManhBaiLuan[] {
  const boLoc = pool.filter((m) => m.d.trangThai !== 'không khớp' && m.d.nhom !== 'G.thamKhao');
  const theoKey = new Map<string, ManhNguon[]>();
  for (const m of boLoc) {
    const nhomCungKey = theoKey.get(m.key);
    if (nhomCungKey !== undefined) nhomCungKey.push(m);
    else theoKey.set(m.key, [m]);
  }
  const ketQua: ManhBaiLuan[] = [];
  for (const cungKey of theoKey.values()) {
    const chon = cungKey.reduce(
      (b, m) => (m.diem > b.diem || (m.diem === b.diem && m.d.id < b.d.id) ? m : b),
      cungKey[0]
    );
    ketQua.push(lapManh(chon, cungKey.length));
  }
  return ketQua.sort(sapManh);
}

// ==================== CẤU TRÚC CHƯƠNG CHỦ ĐỀ (mảnh lấy từ pool bản mệnh theo cung tương ứng) ====================

const CHUONG_CHU_DE: ReadonlyArray<{ key: string; ten: string; cacCung: readonly string[] }> = [
  { key: 'ban-than', ten: 'Bản thân & tính cách', cacCung: ['Mệnh'] },
  { key: 'su-nghiep', ten: 'Sự nghiệp — Quan lộc', cacCung: ['Quan Lộc'] },
  { key: 'tai-loc', ten: 'Tài lộc — Tài bạch', cacCung: ['Tài Bạch'] },
  { key: 'gia-dao', ten: 'Gia đạo — Phu thê, Tử tức, Phụ mẫu, Huynh đệ', cacCung: ['Phu Thê', 'Tử Tức', 'Phụ Mẫu', 'Huynh Đệ'] },
  { key: 'suc-khoe', ten: 'Sức khỏe — Tật ách', cacCung: ['Tật Ách'] },
  { key: 'xa-hoi', ten: 'Đời sống xã hội — Thiên di, Nô bộc, Phúc đức, Điền trạch', cacCung: ['Thiên Di', 'Nô Bộc', 'Phúc Đức', 'Điền Trạch'] },
];

// ==================== COMPOSER ====================

/**
 * Lớp bài luận Tử Vi — chọn + xếp các mảnh luận CÓ SẢN của `luanGiai` (kết quả buildLuanGiaiTuVi).
 * Hợp đồng: người gọi phải truyền `luanGiai` đã build với `cacNam` đủ 12 năm; `luuNienToiDa` cắt số
 * năm lưu niên xuất ra (mặc định 12). Hàm thuần — cùng input ra cùng JSON.
 */
export function buildBaiLuanTuVi(
  lsv: LaSoTuVi,
  luanGiai: LuanGiaiTuVi,
  opts?: { luuNienToiDa?: number }
): BaiLuanTuVi {
  const luuNienToiDa = opts?.luuNienToiDa ?? 12;
  const tuHoa = lsv.tuHoa;
  const boSaoTheoChi = new Map<string, Map<string, NhomSao>>();
  const boSao = (chi: string): Map<string, NhomSao> => {
    const co = boSaoTheoChi.get(chi);
    if (co !== undefined) return co;
    const bo = boSaoCuaChi(lsv, chi);
    boSaoTheoChi.set(chi, bo);
    return bo;
  };

  // ── pool bản mệnh: 12 cung (doan + doanDot7) + dot7.menhChi + cachCuc (bỏ 'không khớp') ──
  const chiMenh = lsv.menhCung.chi;
  const poolMenh: ManhNguon[] = [];
  for (const cung of luanGiai.cacCung) {
    const bs = boSao(cung.chi);
    for (const d of cung.doan) poolMenh.push(manhNguon(d, cung.chi, bs, tuHoa, false, false));
    for (const d of cung.doanDot7 ?? []) poolMenh.push(manhNguon(d, cung.chi, bs, tuHoa, false, false));
  }
  for (const d of luanGiai.dot7?.menhChi ?? []) {
    poolMenh.push(manhNguon(d, chiMenh, boSao(chiMenh), tuHoa, false, true));
  }
  for (const d of luanGiai.dot7?.cachCuc ?? []) {
    if (d.trangThai === 'không khớp') continue;
    poolMenh.push(manhNguon(d, chiMenh, boSao(chiMenh), tuHoa, false, d.trangThai === 'khớp'));
  }
  const poolChon = chonManh(poolMenh);

  // ── khaiQuat: dữ kiện tĩnh của lá, lấy thẳng từ LaSoTuVi (không kèm lời luận) ──
  const khaiQuat: Array<{ ten: string; giaTri: string }> = [];
  khaiQuat.push({ ten: 'Ngày âm lịch', giaTri: lsv.input.ngayAm });
  khaiQuat.push({ ten: 'Giới tính', giaTri: lsv.input.gender === 'nam' ? 'Nam' : 'Nữ' });
  khaiQuat.push({ ten: 'Cung Mệnh', giaTri: `${chiMenh} (nạp âm: ${lsv.cuc.tuNaAm})` });
  khaiQuat.push({ ten: 'Ngũ hành cục', giaTri: `${lsv.cuc.ten} (cục ${lsv.cuc.so})` });
  const cungThan = lsv.cung12.find((c) => c.cuThan);
  if (cungThan !== undefined) khaiQuat.push({ ten: 'Thân cư', giaTri: `${cungThan.tenCung} (${cungThan.chi})` });
  khaiQuat.push({ ten: 'Mệnh chủ', giaTri: lsv.menhChu.ten });
  khaiQuat.push({ ten: 'Thân chủ', giaTri: lsv.thanChu.ten });
  for (const hoa of ['Lộc', 'Quyền', 'Khoa', 'Kỵ'] as LoaiHoa[]) {
    const e = Object.entries(tuHoa).find(([, h]) => h === hoa);
    if (e === undefined) continue;
    const [saoHoa] = e;
    if (!Object.prototype.hasOwnProperty.call(lsv.viTriSao, saoHoa)) continue;
    khaiQuat.push({ ten: `Hóa ${hoa}`, giaTri: `${saoHoa}@cung ${lsv.viTriSao[saoHoa]}` });
  }

  // ── chuDe: các chương cố định, mảnh lấy từ pool bản mệnh đã chọn của các cung tương ứng ──
  const tenCungCuaChi = new Map(lsv.cung12.map((c) => [c.chi, c.tenCung]));
  const chuDe: ChuongBaiLuan[] = [];
  for (const c of CHUONG_CHU_DE) {
    const boCung = new Set(c.cacCung);
    const cacManh = poolChon
      .filter((m) => {
        const ten = m.cungChi !== undefined ? tenCungCuaChi.get(m.cungChi) : undefined;
        return ten !== undefined && boCung.has(ten);
      })
      .slice(0, 10);
    chuDe.push({ key: c.key, ten: c.ten, cacManh });
  }
  // luu-y — mục lục cảnh báo: TOÀN pool, chỉ mảnh hung, ≤ 8; trống thì ẩn (web tự ẩn chương rỗng)
  const luuY = poolChon.filter((m) => m.tone === 'hung').slice(0, 8);
  if (luuY.length > 0) chuDe.push({ key: 'luu-y', ten: 'Điểm cần lưu ý', cacManh: luuY });

  // ── theoCung: 12 chương đúng thứ tự cacCung, CÙNG pool đã chọn, cap 12 mảnh/chương ──
  const theoCung: ChuongBaiLuan[] = luanGiai.cacCung.map((cung, i) => ({
    key: `cung-${i}`,
    ten: `Cung ${cung.tenCung.toUpperCase()} (${cung.chi})`,
    cacManh: poolChon.filter((m) => m.cungChi === cung.chi).slice(0, 12),
  }));

  // ── daiHan: mỗi vận — pool doan + doanDot7 + cachDot7 (chỉ 'khớp'), key theo chiCung vận, cap 8 ──
  const daiHan: DaiHanBaiLuan[] = luanGiai.daiHan.map((v) => {
    const bs = boSao(v.chiCung);
    const pool: ManhNguon[] = [];
    for (const d of v.doan) pool.push(manhNguon(d, v.chiCung, bs, tuHoa, true, false));
    for (const d of v.doanDot7 ?? []) pool.push(manhNguon(d, v.chiCung, bs, tuHoa, true, false));
    for (const d of v.cachDot7 ?? []) {
      if (d.trangThai === 'khớp') pool.push(manhNguon(d, v.chiCung, bs, tuHoa, true, false));
    }
    const luanHan = (luanGiai.luanHanDaiHan ?? []).find(
      (h) => h.chiCungDaiHan === v.chiCung && h.tuoiBatDau === v.tuoiBatDau
    );
    return {
      tuoiBatDau: v.tuoiBatDau,
      tuoiKetThuc: v.tuoiKetThuc,
      tenCung: v.tenCung,
      chiCung: v.chiCung,
      cacManh: chonManh(pool).slice(0, 8),
      luanHanQuan3: (luanHan?.doan ?? [])
        .slice(0, 2)
        .map((d) => ({ id: d.id, chuHan: d.chuHan, dich: d.dich, tone: d.tone })),
    };
  });

  // ── luuNien: các năm của luanGiai.luuNien sắp tăng dần, cắt theo luuNienToiDa, cap 5 mảnh/năm ──
  const luuNien: LuuNienBaiLuan[] = [...luanGiai.luuNien]
    .sort((a, b) => a.nam - b.nam)
    .slice(0, luuNienToiDa)
    .map((n) => {
      const bs = boSao(n.chiCung);
      const pool: ManhNguon[] = [];
      for (const d of n.doan) pool.push(manhNguon(d, n.chiCung, bs, tuHoa, true, false));
      for (const d of n.doanDot7 ?? []) pool.push(manhNguon(d, n.chiCung, bs, tuHoa, true, false));
      return {
        nam: n.nam,
        canChi: n.canChi,
        tuoi: n.tuoi,
        tenCung: n.tenCung,
        chiCung: n.chiCung,
        cacManh: chonManh(pool).slice(0, 5),
      };
    });

  return {
    quyUoc: [...QUY_UOC_BAI_LUAN],
    khaiQuat,
    chuDe,
    theoCung,
    daiHan,
    luuNien,
  };
}
