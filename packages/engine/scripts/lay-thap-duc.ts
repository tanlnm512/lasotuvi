/**
 * LẤY KINH DỊCH NGUYÊN VĂN TỪ WIKISOURCE — chạy: npx tsx packages/engine/scripts/lay-thap-duc.ts [--lay] [--dong-bo]
 *
 * Nguồn: zh.wikisource.org (phạm vi công cộng) qua MediaWiki API `prop=revisions` (lấy wikitext + revid).
 *  - 64 trang 周易/<quẻ>   : 易經 (quẻ từ, hào từ) · 彖曰 (Thoán truyện) · 象曰 (đại tượng, tiểu tượng) · 文言曰 (Càn, Khôn)
 *  - 5 truyện độc lập       : 繫辭上 · 繫辭下 · 序卦 · 說卦 · 雜卦
 *  - 4 trang tổng hợp       : 彖 · 大象 · 小象 · 文言 — chỉ dùng ĐỐI CHIẾU chéo với phần trích từ từng quẻ
 *
 * Chế độ:
 *  --lay      tải các trang còn thiếu về docs/tham-khao/raw/kinh-dich/ (theo lô, nghỉ giữa các lô, thử lại khi bị giới hạn tốc độ)
 *  --nhap-dich (kèm --dong-bo) nạp bản dịch Việt tham khảo từ docs/tham-khao/dich-thap-duc/output/
 *             (tieu-tuong-N.json → trường tieuTuongViet; hao-tu-N.json → trường viet của hào từ;
 *              thap-duc-N.json → trường viet của Thoán/Văn ngôn/5 truyện độc lập; que-tu-N.json → queTu/daiTuong của quẻ)
 *             — chỉ nhận khi chữ Hán khớp tuyệt đối
 *  --xuat-nhap-dich  ghi đầu vào cho người dịch: input/thap-duc-N.json (Thập Dực, mỗi dòng {id, nhom, ten, han}) và
 *             input/que-tu-N.json (quẻ từ + đại tượng, {so, tenHan, queTuHan, queTu, daiTuongHan, daiTuong}); đầu ra cùng tên
 *             file ở output/ thêm trường viet / queTuViet / daiTuongViet, khóa theo id hoặc số quẻ
 *  --dong-bo  ghi chữ Hán (quẻ từ, đại tượng, hào từ, tiểu tượng, nhãn hào, chú dị bản) từ wikitext THẲNG VÀO
 *             data/kinh-dich/que-tu.json và hao-tu.json — bản dịch Việt đang có được giữ nguyên theo vị trí hào
 *  (mặc định) chỉ parse wikitext thô đã có → ghi data/kinh-dich/thap-duc.json
 *
 * Mọi lần chạy đều ĐỐI CHIẾU dữ liệu đang nạp với wikitext nguồn; lệch một ký tự nào thì báo và thoát mã 2 (không tự sửa).
 * Trường `viet` (dịch tham khảo) trong thap-duc.json được giữ nguyên khi chạy lại; chỉ phần chữ Hán là do script sinh.
 */
import { readFileSync, writeFileSync, readdirSync, existsSync, mkdirSync } from 'node:fs';
import { join, dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const RAW = join(ROOT, '../../docs/tham-khao/raw/kinh-dich');
const DIR_KINH_DICH = join(ROOT, 'data/kinh-dich');
const OUT = join(DIR_KINH_DICH, 'thap-duc.json');
const UA = 'tu-binh-engine/1.0 (lay kinh dich; du an ca nhan)';
const API = 'https://zh.wikisource.org/w/api.php';
const NGAY_LAY = '2026-12-27';

/** Tên trang Wikisource khác với tên quẻ quen thuộc (Wikisource dùng 无妄, 恒) */
const TEN_TRANG_DICH: Record<string, string> = { 無妄: '周易/无妄', 恆: '周易/恒' };

const QUE_64 = (JSON.parse(readFileSync(join(DIR_KINH_DICH, 'que-64.json'), 'utf-8')) as { que: Array<{ so: number; tenHan: string }> }).que;
const TRUYEN_DOC_LAP: Array<{ id: string; tenTrang: string }> = [
  { id: 'heTuThuong', tenTrang: '周易/繫辭上' },
  { id: 'heTuHa', tenTrang: '周易/繫辭下' },
  { id: 'tuQuai', tenTrang: '周易/序卦' },
  { id: 'thuyetQuai', tenTrang: '周易/說卦' },
  { id: 'tapQuai', tenTrang: '周易/雜卦' },
];
const TRANG_TONG_HOP = ['周易/彖', '周易/大象', '周易/小象', '周易/文言'];

export interface Trang {
  tenTrang: string;
  revid: number;
  wikitext: string;
}

export interface Dong {
  /** độ sâu của danh sách = số dấu * ở đầu dòng (0 = dòng chữ thường) */
  doSau: number;
  /** '#' = mục đánh số, ':' = dòng ngăn trống, '' = dòng chữ */
  loai: '#' | ':' | '';
  han: string;
  ghiChu: string[];
}

/** Bỏ marker wikitext, GIỮ NGUYÊN từng chữ Hán của bản Wikisource (kể cả chữ dị như 无/無, 羣/群) */
export function lamSach(wt: string): { vanBan: string; ghiChu: string[] } {
  const ghiChu: string[] = [];
  let s = wt;
  s = s.replace(/-\{T\|[\s\S]*?\}-/g, ''); // -{T|周易/乾}- : chỉ là tên trang
  // -{...}- : chỉ dẫn chuyển đổi chữ; bản này dùng để KHOÁ một chữ (vd -{无}-) → giữ chữ bên trong
  for (let i = 0; i < 6 && /-\{/.test(s); i++) {
    s = s.replace(/-\{([^{}]*)\}-/g, (_m, inner: string) => {
      const parts = inner.split(';').map((p) => p.trim());
      const coNgonNgu = parts.filter((p) => /^[a-z-]+:/.test(p));
      const chon = coNgonNgu.find((p) => /^zh-(hant|tw|hk):/.test(p)) ?? coNgonNgu[0] ?? parts[0];
      return chon.replace(/^[a-z-]+:/, '');
    });
  }
  // {{另|A|B}} : Wikisource ghi "A, bản khác chép B" → giữ A, tách B ra ghiChu
  s = s.replace(/\{\{另\|([^|{}]*)\|?([^{}]*)\}\}/g, (_m, chinh: string, khac: string) => {
    if (khac) ghiChu.push(`另作${khac}`);
    return chinh;
  });
  // {{*|X}} : chú dị bản của Wikisource (vd {{*|一作太和}}) → tách ra khỏi nguyên văn
  s = s.replace(/\{\{\*\|([^{}]*)\}\}/g, (_m, note: string) => {
    ghiChu.push(note);
    return '';
  });
  s = s.replace(/\{\{gap\}\}/g, '');
  s = s.replace(/<ref[^>]*\/>/g, '').replace(/<ref[^>]*>[\s\S]*?<\/ref>/g, '');
  s = s.replace(/\[\[(?:File|Image):[^\]]*\]\]/gi, '');
  s = s.replace(/\[\[(?:[^\]|]*)\|([^\]]*)\]\]/g, '$1').replace(/\[\[([^\]]*)\]\]/g, '$1');
  s = s.replace(/<span[^>]*>|<\/span>/g, '');
  s = s.replace(/'''?/g, '');
  s = s.replace(/&nbsp;/g, ' ').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
  // văn cổ không có khoảng trắng nghĩa; nguồn có vài khoảng gõ nhặt (vd "亨。 利涉")
  s = s.replace(/\s+/g, '');
  return { vanBan: s.trim(), ghiChu };
}

/**
 * Chuyển wikitext thành các "phan" (mỗi tiêu đề == … == mở một phan) gồm các dòng có cấu trúc.
 * `chuThuongLaNoiDung` = true cho các truyện độc lập: dòng không có marker * vẫn là nội dung.
 */
export function docWikitext(wt: string): Array<{ phan: string; dong: Dong[] }> {
  // thẻ <span> bị ngắt dòng giữa chừng ở một số trang (vd 周易/坤)
  const vanBan = wt.replace(/<span\s*\n\s*/g, '<span ');
  const phans: Array<{ phan: string; dong: Dong[] }> = [];
  let hienTai = { phan: '', dong: [] as Dong[] };
  phans.push(hienTai);
  const conLai: string[] = [];
  let trongKhung = false; // đang ở trong khung tiêu đề {{header2 … }} / {{Header … }} của Wikisource
  for (const raw of vanBan.split('\n')) {
    if (trongKhung) {
      if (/\}\}\s*$/.test(raw)) trongKhung = false;
      continue;
    }
    // mẫu Wikisource chiếm nguyên dòng ({{Header|…}}, {{NoteTA|…}}) → bỏ; mẫu mở đầu nhiều dòng → vào khung
    if (/^\s*\{\{/.test(raw) && !/^\s*\{\{gap\}\}/.test(raw)) {
      const dongCuaMa = raw.indexOf('}}');
      if (dongCuaMa < 0) trongKhung = true;
      if (dongCuaMa < 0 || raw.slice(dongCuaMa + 2).trim() === '') continue;
    }
    const mTieuDe = /^(=+)\s*(.+?)\s*\1\s*$/.exec(raw);
    if (mTieuDe) {
      hienTai = { phan: mTieuDe[2], dong: [] };
      phans.push(hienTai);
      continue;
    }
    const m = /^(\**)\s*([#:]?)(.*)$/.exec(raw);
    if (!m) continue;
    const { vanBan: han, ghiChu } = lamSach(m[3]);
    if (m[1]) {
      // dòng `*:` trống là dấu ngăn tiểu mục của bản Wikisource → giữ lại làm dấu phân đoạn
      if (!han && m[2] === ':') hienTai.dong.push({ doSau: m[1].length, loai: ':', han: '', ghiChu });
      else if (han) hienTai.dong.push({ doSau: m[1].length, loai: m[2] as Dong['loai'], han, ghiChu });
      continue;
    }
    if (!han) continue; // dòng trống / mẫu đơn lẻ (NoteTA…)
    hienTai.dong.push({ doSau: 0, loai: '', han, ghiChu });
  }
  if (conLai.length) console.warn(`  ⚠ ${conLai.length} dòng chưa xử lý:`, conLai.slice(0, 3));
  return phans;
}

export function docTrangTuRaw(): Map<string, Trang> {
  const ketQua = new Map<string, Trang>();
  if (!existsSync(RAW)) return ketQua;
  for (const f of readdirSync(RAW).filter((x) => x.startsWith('api-') && x.endsWith('.json'))) {
    const json = JSON.parse(readFileSync(join(RAW, f), 'utf-8'));
    const theoTen = new Map<string, Trang>();
    for (const p of Object.values<any>(json.query?.pages ?? {})) {
      const rv = p.revisions?.[0];
      if (!rv) continue;
      theoTen.set(p.title, { tenTrang: p.title, revid: rv.revid, wikitext: rv.slots.main['*'] });
    }
    for (const [ten, trang] of theoTen) ketQua.set(ten, trang);
    // trang đổi hướng / tên bị chuẩn hóa → tra được cả bằng tên gốc lẫn tên đích (mỗi tên về ĐÚNG trang của nó)
    for (const r of [...(json.query.normalized ?? []), ...(json.query.redirects ?? [])]) {
      const dich = theoTen.get(r.to);
      if (dich) ketQua.set(r.from, dich);
    }
  }
  return ketQua;
}

function slug(t: string): string {
  return t.replace(/[^\p{L}\p{N}]+/gu, '-');
}

async function layTrang(titles: string[]): Promise<void> {
  const url =
    `${API}?action=query&format=json&prop=revisions&rvprop=content|ids&rvslots=main&redirects=1` +
    `&titles=${encodeURIComponent(titles.join('|'))}`;
  for (let lan = 1; ; lan++) {
    const res = await fetch(url, { headers: { 'User-Agent': UA } });
    const body = await res.text();
    let json: any;
    try {
      json = JSON.parse(body);
    } catch {
      // Wikimedia giới hạn tốc độ → lùi luỹ thừa rồi thử lại
      const giay = Math.min(120, 15 * 2 ** (lan - 1));
      console.warn(`  ! bị giới hạn tốc độ (lần ${lan}) — nghỉ ${giay}s`);
      if (lan >= 7) throw new Error(`Wikimedia từ chối sau ${lan} lần: ${body.slice(0, 120)}`);
      await new Promise((r) => setTimeout(r, giay * 1000));
      continue;
    }
    if (!json.query?.pages) throw new Error(`Phản hồi lạ: ${body.slice(0, 200)}`);
    writeFileSync(join(RAW, `api-${slug(titles[0])}.json`), JSON.stringify(json), 'utf-8');
    return;
  }
}

async function taiVe(): Promise<void> {
  mkdirSync(RAW, { recursive: true });
  const daCo = docTrangTuRaw();
  const tatCa = [...QUE_64.map((q) => TEN_TRANG_DICH[q.tenHan] ?? `周易/${q.tenHan}`), ...TRUYEN_DOC_LAP.map((t) => t.tenTrang), ...TRANG_TONG_HOP];
  const canLay = tatCa.filter((t) => !daCo.has(t));
  console.log(`Đã có ${daCo.size} trang · cần lấy ${canLay.length} trang`);
  const LO = 20;
  for (let i = 0; i < canLay.length; i += LO) {
    const lo = canLay.slice(i, i + LO);
    process.stdout.write(`  lô ${i / LO + 1}: ${lo[0]} … ${lo[lo.length - 1]} … `);
    await layTrang(lo);
    console.log('xong');
    await new Promise((r) => setTimeout(r, 3000));
  }
}

// ---------- parse ----------

export interface DoanTruyen {
  tenTrang: string;
  revid: number;
  /** Mỗi phần tử = một dòng của bản Wikisource ('' = dấu ngăn tiểu mục) */
  han: string[];
  ghiChu: string[];
  /** Dịch Việt THAM KHẢO (DICH-THAM-KHAO), song song với `han` — rỗng = chưa dịch */
  viet: string[];
}

const LABEL_HAO = /^(初[九六]|[九六][二三四五]|上[九六]|用[九六])[：:，,](.*)$/;

export function parseTrangQue(trang: Trang) {
  const phans = docWikitext(trang.wikitext);
  const tenMuc = new Map<string, Dong[]>();
  let muc = '';
  for (const p of phans) {
    for (const d of p.dong) {
      // dòng tiêu đề mục (`*'''彖曰：'''`) mở mục mới
      const mMuc = /^(易經|彖曰|象曰|文言曰)[：:]?$/.exec(d.han);
      if (mMuc) {
        muc = mMuc[1];
        if (!tenMuc.has(muc)) tenMuc.set(muc, []);
        continue;
      }
      if (!tenMuc.has(muc)) tenMuc.set(muc, []);
      tenMuc.get(muc)!.push(d);
    }
  }
  const kinh = tenMuc.get('易經') ?? [];
  const tuong = tenMuc.get('象曰') ?? [];
  // quẻ từ = dòng chữ đầu, cộng các dòng tiếp nối (***) nếu quẻ từ bị tách nhiều dòng (vd 周易/坤)
  const queTuDong: Dong[] = [];
  for (const d of kinh) {
    if (d.loai === '#' && queTuDong.length) break;
    if (d.loai !== '#' && queTuDong.length < d.doSau) queTuDong.push(d);
  }
  const gom = (ds: Dong[]): DoanTruyen => ({
    tenTrang: trang.tenTrang,
    revid: trang.revid,
    han: ds.map((d) => d.han),
    ghiChu: ds.flatMap((d) => d.ghiChu),
    viet: [],
  });
  return {
    queTu: queTuDong.map((d) => d.han).join(''),
    queTuGhiChu: queTuDong.flatMap((d) => d.ghiChu),
    haoTu: kinh
      .filter((d) => d.loai === '#')
      .map((d) => {
        const m = LABEL_HAO.exec(d.han);
        return m ? { label: m[1], han: m[2], ghiChu: d.ghiChu } : { label: '', han: d.han, ghiChu: d.ghiChu };
      }),
    daiTuong: tuong.find((d) => d.loai === '')?.han ?? '',
    tieuTuong: tuong.filter((d) => d.loai === '#'),
    thoan: gom(tenMuc.get('彖曰') ?? []),
    vanNgon: gom(tenMuc.get('文言曰') ?? []),
    cacMuc: [...tenMuc.keys()].filter(Boolean),
  };
}

/** Truyện độc lập: mảng chương { ten, han[], ghiChu[], viet[] } */
function parseTruyenDocLap(trang: Trang) {
  return docWikitext(trang.wikitext)
    .filter((p) => p.dong.length)
    .map((p) => ({
      ten: p.phan,
      tenTrang: trang.tenTrang,
      revid: trang.revid,
      han: p.dong.map((d) => d.han),
      ghiChu: p.dong.flatMap((d) => d.ghiChu),
      viet: [] as string[],
    }));
}

interface Lenh {
  /** --dong-bo: ghi chữ Hán + nhãn + chú dị bản vào 2 file dữ liệu cũ, GIỮ nguyên bản dịch Việt theo vị trí */
  dongBo: boolean;
  /** --nhap-dich: nạp bản dịch Việt tham khảo từ docs/tham-khao/dich-thap-duc/output/ (chỉ nhận khi chữ Hán khớp tuyệt đối) */
  nhapDich: boolean;
  /** --xuat-nhap-dich: ghi đầu vào dịch Thập Dực vào docs/tham-khao/dich-thap-duc/input/thap-duc-N.json rồi thoát */
  xuatNhapDich: boolean;
}

const DICH_DIR = join(ROOT, '../../docs/tham-khao/dich-thap-duc/output');
const DICH_NHAP_DIR = join(ROOT, '../../docs/tham-khao/dich-thap-duc/input');

/** Một dòng cần dịch trong Thập Dực — `id` ổn định qua các lần sinh lại (thoan-<quẻ>-<dòng>, vanngon-<quẻ>-<dòng>, truyen-<truyện>-<chương>-<dòng>) */
interface DongThapDuc {
  id: string;
  nhom: string;
  ten: string;
  han: string;
  viet?: string;
}

const TEN_TRUYEN_TIET: Record<string, string> = { heTuThuong: '繫辭上 (Hệ Từ thượng)', heTuHa: '繫辭下 (Hệ Từ hạ)', tuQuai: '序卦 (Tự Quái)', thuyetQuai: '說卦 (Thuyết Quái)', tapQuai: '雜卦 (Tạp Quái)' };

/** Gộp các file dịch theo tiền tố (vd tieu-tuong-1.json … tieu-tuong-6.json) */
function gopDich(tienTo: string, truongHan: string): Map<string, DongDich> {
  const gop = new Map<string, DongDich>();
  if (!existsSync(DICH_DIR)) return gop;
  for (const f of readdirSync(DICH_DIR).filter((x) => x.startsWith(tienTo) && x.endsWith('.json')).sort()) {
    for (const [k, v] of docDich(f, truongHan)) gop.set(k, v);
  }
  return gop;
}

/** Một quẻ trong bản dịch quẻ từ + đại tượng do người phiên dịch ghi (output/que-tu-N.json) */
interface DongDichQueTu {
  so: number;
  queTuHan: string;
  daiTuongHan: string;
  queTuViet: string;
  daiTuongViet: string;
}

/** Gộp bản dịch quẻ từ/đại tượng (output/que-tu-N.json) → Map theo số quẻ */
function gopDichQueTu(): Map<number, DongDichQueTu> {
  const gop = new Map<number, DongDichQueTu>();
  if (!existsSync(DICH_DIR)) return gop;
  for (const f of readdirSync(DICH_DIR).filter((x) => x.startsWith('que-tu-') && x.endsWith('.json')).sort()) {
    for (const d of JSON.parse(readFileSync(join(DICH_DIR, f), 'utf-8')) as DongDichQueTu[]) {
      if (typeof d.queTuHan !== 'string' || typeof d.daiTuongHan !== 'string') throw new Error(`${f}: dòng thiếu queTuHan / daiTuongHan`);
      gop.set(d.so, d);
    }
  }
  return gop;
}

interface DongDich {
  so: number;
  label: string;
  tieuTuong?: string;
  han?: string;
  tieuTuongViet?: string;
  viet?: string;
}

/** Đọc bản dịch tham khảo do người phiên dịch ghi; khóa = "số quẻ|nhãn hào" */
function docDich(tapTin: string, truongHan: string): Map<string, DongDich> {
  const f = join(DICH_DIR, tapTin);
  const ketQua = new Map<string, DongDich>();
  if (!existsSync(f)) return ketQua;
  for (const d of JSON.parse(readFileSync(f, 'utf-8')) as DongDich[]) {
    if (typeof d[truongHan as 'han'] !== 'string') throw new Error(`${tapTin}: dòng thiếu trường chữ Hán "${truongHan}"`);
    ketQua.set(`${d.so}|${d.label}`, d);
  }
  return ketQua;
}

/** Gộp bản dịch Thập Dực (output/thap-duc-N.json) → Map theo id */
function gopDichThapDuc(): Map<string, DongThapDuc> {
  const gop = new Map<string, DongThapDuc>();
  if (!existsSync(DICH_DIR)) return gop;
  for (const f of readdirSync(DICH_DIR).filter((x) => x.startsWith('thap-duc-') && x.endsWith('.json')).sort()) {
    for (const d of JSON.parse(readFileSync(join(DICH_DIR, f), 'utf-8')) as DongThapDuc[]) {
      if (typeof d.han !== 'string' || typeof d.id !== 'string') throw new Error(`${f}: dòng thiếu id / han`);
      gop.set(d.id, d);
    }
  }
  return gop;
}

/** Liệt kê mọi dòng chữ Hán cần dịch trong thap-duc.json, theo thứ tự cố định */
function dongCanDich(cu: NonNullable<ReturnType<typeof docCu>>): DongThapDuc[] {
  const tenQue = new Map(QUE_64.map((q) => [String(q.so), q.tenHan]));
  const ds: DongThapDuc[] = [];
  const them = (id: string, nhom: string, ten: string, han: string[]) =>
    han.forEach((h, i) => {
      if (h) ds.push({ id: `${id}-${i}`, nhom, ten: `${ten} — dòng ${i + 1}`, han: h });
    });
  for (const [so, d] of Object.entries(cu.thoanTruyen)) them(`thoan-${so}`, 'Thoán truyện 彖', `Quẻ ${so} ${tenQue.get(so) ?? ''}`, d.han);
  for (const [so, d] of Object.entries(cu.vanNgon)) them(`vanngon-${so}`, 'Văn ngôn 文言', `Quẻ ${so} ${tenQue.get(so) ?? ''}`, d.han);
  for (const [id, chuong] of Object.entries(cu.truyenDocLap)) chuong.forEach((c, i) => them(`truyen-${id}-${i}`, TEN_TRUYEN_TIET[id] ?? id, `${TEN_TRUYEN_TIET[id] ?? id} ${c.ten}`, c.han));
  return ds;
}

/** --xuat-nhap-dich: chia thành các phần ~NHIP chữ (không tách một quẻ/chương), ghi input/thap-duc-N.json */
function xuatNhapDich(cu: NonNullable<ReturnType<typeof docCu>>): void {
  const NHIP = 2200;
  const soChu = (ds: DongThapDuc[]): number => ds.reduce((n, x) => n + x.han.length, 0);
  // đơn vị nhỏ nhất không bị tách = một quẻ (Thoán / Văn ngôn) hoặc một chương (truyện độc lập)
  const donVi: DongThapDuc[][] = [];
  for (const d of dongCanDich(cu)) {
    const khoaDonVi = d.id.replace(/-\d+$/, '');
    if (!donVi.length || donVi[donVi.length - 1][0].id.replace(/-\d+$/, '') !== khoaDonVi) donVi.push([]);
    donVi[donVi.length - 1].push(d);
  }
  const phan: DongThapDuc[][] = [];
  for (const dv of donVi) {
    const cuoi = phan[phan.length - 1];
    if (cuoi && cuoi[0].nhom === dv[0].nhom && soChu(cuoi) + soChu(dv) <= NHIP) cuoi.push(...dv);
    else phan.push([...dv]);
  }
  // phần đuôi quá ngắn thì gộp vào phần trước (chấp nhận vượt NHIP chút, tối đa 1.45×)
  for (let i = phan.length - 1; i > 0; i--) {
    if (soChu(phan[i]) > NHIP / 2 || soChu(phan[i - 1]) + soChu(phan[i]) > NHIP * 1.45) continue;
    phan[i - 1].push(...phan.splice(i, 1)[0]);
    i--;
  }
  // quẻ từ + đại tượng: 64 quẻ chia 2 phần (1–32, 33–64) từ que-tu.json đang nạp
  const queTuAll = (JSON.parse(readFileSync(join(DIR_KINH_DICH, 'que-tu.json'), 'utf-8'))['quẻ'] as Array<{ so: number; queTuHan: string; queTu: string; daiTuongHan: string; daiTuong: string; ghiChu?: string[] }>).map(
    (q) => ({
      so: q.so,
      tenHan: QUE_64.find((x) => x.so === q.so)?.tenHan ?? '',
      queTuHan: q.queTuHan,
      queTu: q.queTu,
      daiTuongHan: q.daiTuongHan,
      daiTuong: q.daiTuong,
      ghiChu: q.ghiChu ?? [],
    }),
  );
  const phanQue = [queTuAll.slice(0, 32), queTuAll.slice(32)];
  mkdirSync(DICH_NHAP_DIR, { recursive: true });
  phanQue.forEach((ds, i) => writeFileSync(join(DICH_NHAP_DIR, `que-tu-${i + 1}.json`), JSON.stringify(ds, null, 1) + '\n', 'utf-8'));
  phanQue.forEach((ds, i) => console.log(`  input/que-tu-${i + 1}.json — ${ds.length} quẻ (quẻ từ + đại tượng) — ${ds[0].tenHan} … ${ds[ds.length - 1].tenHan}`));
  phan.forEach((ds, i) => writeFileSync(join(DICH_NHAP_DIR, `thap-duc-${i + 1}.json`), JSON.stringify(ds, null, 1) + '\n', 'utf-8'));
  phan.forEach((ds, i) =>
    console.log(
      `  input/thap-duc-${i + 1}.json — ${ds.length} dòng / ${soChu(ds)} chữ — ${ds[0].ten.split(' — ')[0]} … ${ds[ds.length - 1].ten.split(' — ')[0]}`,
    ),
  );
}

/** Đọc thap-duc.json đang có (null nếu chưa có) */
function docCu() {
  if (!existsSync(OUT)) return null;
  return JSON.parse(readFileSync(OUT, 'utf-8')) as {
    thoanTruyen: Record<string, DoanTruyen>;
    vanNgon: Record<string, DoanTruyen>;
    truyenDocLap: Record<string, Array<DoanTruyen & { ten: string }>>;
  };
}

function main(lenh: Lenh): void {
  const cu = docCu();
  if (lenh.xuatNhapDich) {
    if (!cu) throw new Error('Chưa có thap-duc.json — chạy không cờ trước');
    xuatNhapDich(cu);
    return;
  }
  const trang = docTrangTuRaw();
  let lech = 0;
  const baoLech = (thongBao: string) => {
    lech++;
    console.log(`  ✗ ${thongBao}`);
  };

  // 1) 64 trang quẻ — đối chiếu + (nếu --dong-bo) ghi chữ Hán vào que-tu.json, hao-tu.json
  const fQueTu = join(DIR_KINH_DICH, 'que-tu.json');
  const fHaoTu = join(DIR_KINH_DICH, 'hao-tu.json');
  const queTuJson = JSON.parse(readFileSync(fQueTu, 'utf-8'));
  const haoTuJson = JSON.parse(readFileSync(fHaoTu, 'utf-8'));
  const gocDoiChieu =
    `Chữ Hán do scripts/lay-thap-duc.ts --dong-bo sinh lại từ wikitext zh.wikisource.org (MediaWiki API; revid từng trang trong thap-duc.json) ngày ${NGAY_LAY}; ` +
    `bản thảo gốc lưu ở docs/tham-khao/raw/kinh-dich/. `;
  const thoanTruyen: Record<string, DoanTruyen> = {};
  const vanNgon: Record<string, DoanTruyen> = {};
  const nguonTrang: Record<string, { revid: number; url: string }> = {};
  const dichTieuTuong = lenh.nhapDich ? gopDich('tieu-tuong-', 'tieuTuong') : new Map<string, DongDich>();
  const dichHaoTu = lenh.nhapDich ? gopDich('hao-tu-', 'han') : new Map<string, DongDich>();
  const dichQueTu = lenh.nhapDich ? gopDichQueTu() : new Map<number, DongDichQueTu>();
  let daLay = 0;
  for (const q of QUE_64) {
    const t = trang.get(TEN_TRANG_DICH[q.tenHan] ?? `周易/${q.tenHan}`);
    if (!t) continue;
    daLay++;
    const x = parseTrangQue(t);
    nguonTrang[t.tenTrang] = { revid: t.revid, url: `https://zh.wikisource.org/wiki/${encodeURIComponent(t.tenTrang)}` };
    const qCu = queTuJson['quẻ'][q.so - 1];
    const hCu = haoTuJson['quẻ'][q.so - 1].hao as Array<{ label: string; han: string; viet: string; tieuTuong?: string; tieuTuongViet?: string; ghiChu?: string[] }>;
    const doi = (ten: string, cu0: unknown, moi: unknown) => {
      if (cu0 === moi) return;
      if (lenh.dongBo) console.log(`  ~ quẻ ${q.so} ${ten}: "${cu0}" → "${moi}"`);
      else baoLech(`quẻ ${q.so} ${ten}: đang nạp "${cu0}" ≠ nguồn "${moi}"`);
    };
    if (!x.queTu || !x.daiTuong || !x.haoTu.length || x.haoTu.some((h) => !h.label)) {
      baoLech(`quẻ ${q.so}: parse trang thiếu / nhãn hào không nhận diện được (${t.tenTrang})`);
      continue;
    }
    doi('quẻ từ', qCu.queTuHan, x.queTu);
    doi('đại tượng', qCu.daiTuongHan, x.daiTuong);
    doi('số hào', hCu.length, x.haoTu.length);
    x.haoTu.forEach((h, i) => {
      doi(`hào từ ${h.label}`, hCu[i]?.label, h.label);
      doi(`hào từ ${h.label}`, hCu[i]?.han, h.han);
      doi(`tiểu tượng ${h.label}`, hCu[i]?.tieuTuong, x.tieuTuong[i]?.han);
    });
    if (lenh.dongBo) {
      qCu.queTuHan = x.queTu;
      qCu.daiTuongHan = x.daiTuong;
      // bản dịch quẻ từ/đại tượng chỉ được nhận khi người dịch làm trên ĐÚNG chữ Hán đang nạp
      const dQ = dichQueTu.get(q.so);
      if (dQ?.queTuViet && dQ.daiTuongViet && dQ.queTuHan === x.queTu && dQ.daiTuongHan === x.daiTuong) {
        qCu.queTu = dQ.queTuViet;
        qCu.daiTuong = dQ.daiTuongViet;
      } else if (dQ) baoLech(`bản dịch quẻ từ quẻ ${q.so} làm trên chữ Hán khác với nguồn — không nạp`);
      if (x.queTuGhiChu.length) qCu.ghiChu = x.queTuGhiChu;
      if (hCu.length === x.haoTu.length) {
        x.haoTu.forEach((h, i) => {
          hCu[i].label = h.label;
          hCu[i].han = h.han;
          hCu[i].tieuTuong = x.tieuTuong[i]?.han;
          const gc = [...h.ghiChu, ...(x.tieuTuong[i]?.ghiChu ?? [])];
          if (gc.length) hCu[i].ghiChu = gc;
          else delete hCu[i].ghiChu;
          // bản dịch chỉ được nhận khi người dịch làm trên ĐÚNG chữ Hán đang nạp
          const khoa = `${q.so}|${h.label}`;
          const dTT = dichTieuTuong.get(khoa);
          if (dTT?.tieuTuongViet && dTT.tieuTuong === hCu[i].tieuTuong) hCu[i].tieuTuongViet = dTT.tieuTuongViet;
          else if (dTT) baoLech(`bản dịch tiểu tượng ${khoa} làm trên chữ Hán khác với nguồn — không nạp`);
          const dHT = dichHaoTu.get(khoa);
          if (dHT?.viet && dHT.han === h.han) hCu[i].viet = dHT.viet;
          else if (dHT) baoLech(`bản dịch hào từ ${khoa} làm trên chữ Hán khác với nguồn — không nạp`);
        });
      }
    }
    thoanTruyen[String(q.so)] = { ...x.thoan, viet: cu?.thoanTruyen?.[String(q.so)]?.viet ?? [] };
    if (x.vanNgon.han.length) vanNgon[String(q.so)] = { ...x.vanNgon, viet: cu?.vanNgon?.[String(q.so)]?.viet ?? [] };
  }

  // 2) 5 truyện độc lập
  const truyenDocLap: Record<string, ReturnType<typeof parseTruyenDocLap>> = {};
  for (const { id, tenTrang } of TRUYEN_DOC_LAP) {
    const t = trang.get(tenTrang);
    if (!t) continue;
    nguonTrang[t.tenTrang] = { revid: t.revid, url: `https://zh.wikisource.org/wiki/${encodeURIComponent(t.tenTrang)}` };
    truyenDocLap[id] = parseTruyenDocLap(t).map((chuong, i) => ({ ...chuong, viet: cu?.truyenDocLap?.[id]?.[i]?.viet ?? [] }));
  }

  // 2b) nạp bản dịch Thập Dực (output/thap-duc-N.json) theo id — chỉ nhận khi chữ Hán khớp tuyệt đối với nguồn
  const dichThapDuc = lenh.nhapDich ? gopDichThapDuc() : new Map<string, DongThapDuc>();
  let dongDaNhan = 0;
  const napDich = (d: { han: string[]; viet: string[] }, tienTo: string): void => {
    d.viet = d.han.map((h, i) => {
      if (!h) return d.viet[i] ?? '';
      const x = dichThapDuc.get(`${tienTo}-${i}`);
      if (x?.viet && x.han === h) {
        dongDaNhan++;
        return x.viet;
      }
      if (x) baoLech(`bản dịch Thập Dực ${tienTo}-${i} làm trên chữ Hán khác với nguồn — không nạp`);
      return d.viet[i] ?? '';
    });
  };
  for (const [so, d] of Object.entries(thoanTruyen)) napDich(d, `thoan-${so}`);
  for (const [so, d] of Object.entries(vanNgon)) napDich(d, `vanngon-${so}`);
  for (const [id, chuong] of Object.entries(truyenDocLap)) chuong.forEach((c, i) => napDich(c, `truyen-${id}-${i}`));
  if (lenh.nhapDich) console.log(`  → đã nạp ${dongDaNhan} dòng dịch Thập Dực (output/thap-duc-*.json)`);

  // 3) đối chiếu chéo với 2 trang tổng hợp 周易/彖, 周易/文言 — Wikisource có hai bản hiệu đính khác dấu câu,
  //    nên chỉ so chuỗi chữ Hán (bỏ dấu câu, chuẩn hóa cặp chữ biến thể); phần còn lệch là DỊ BẢN giữa hai bản.
  //    (Trang tổng hợp 周易/小象 chép bằng chữ giản thể → không dùng để so.)
  const BANG_DANG: Record<string, string> = { 無: '无', 於: '于', 説: '說', 羣: '群', 衆: '眾', 恒: '恆', 冇: '无' };
  const chuHanh = (x: string): string => x.replace(/[^\u3400-\u9fff]/g, '').replace(/[無於説羣衆恒]/g, (c) => BANG_DANG[c]);
  const phanTongHop = (ten: string): Record<string, string> => {
    const t = trang.get(ten);
    const ketQua: Record<string, string> = {};
    if (!t) return ketQua;
    for (const p of docWikitext(t.wikitext)) {
      // tiêu đề mục: "乾（卦一）" (彖) hoặc "乾文言" (文言)
      const ten = p.phan.replace(/[（(]卦.*$/, '').replace(/文言$/, '');
      if (ten) ketQua[ten] = p.dong.map((d) => d.han).join('').replace(/^文言曰/, '');
    }
    return ketQua;
  };
  const thoanTongHop = phanTongHop('周易/彖');
  const vanNgonTongHop = phanTongHop('周易/文言');
  const diban: Array<{ viTri: string; tuTrangQue: string; tuTrangTongHop: string }> = [];
  const soVoiTongHop = (nhan: string, so: number, tuQue: string, tongHop: string | undefined) => {
    if (tongHop === undefined) return `quẻ ${so} (${nhan}): trang tổng hợp không có mục này`;
    if (chuHanh(tuQue) === chuHanh(tongHop)) return '';
    let i = 0;
    const a = chuHanh(tuQue);
    const b = chuHanh(tongHop);
    while (i < a.length && i < b.length && a[i] === b[i]) i++;
    diban.push({ viTri: `${nhan} quẻ ${so}`, tuTrangQue: a.slice(Math.max(0, i - 6), i + 10), tuTrangTongHop: b.slice(Math.max(0, i - 6), i + 10) });
    return '';
  };
  const loiTongHop: string[] = [];
  for (const q of QUE_64) {
    const so = String(q.so);
    // trang tổng hợp có thể ghi tên quẻ theo dáng chữ khác (無妄/无妄, 恆/恒) → thử cả hai tên
    const tenTrang = trang.get(TEN_TRANG_DICH[q.tenHan] ?? `周易/${q.tenHan}`)?.tenTrang.slice(3) ?? q.tenHan;
    const mucTongHop = (nguon: Record<string, string>): string | undefined => nguon[tenTrang] ?? nguon[q.tenHan];
    if (thoanTruyen[so]) {
      const l = soVoiTongHop('Thoán', q.so, thoanTruyen[so].han.join(''), mucTongHop(thoanTongHop));
      if (l) loiTongHop.push(l);
    }
    if (vanNgon[so]) {
      const l = soVoiTongHop('Văn ngôn', q.so, vanNgon[so].han.join(''), mucTongHop(vanNgonTongHop));
      if (l) loiTongHop.push(l);
    }
  }
  for (const l of loiTongHop) console.log(`  ? ${l}`);
  const doiChieuCheo = loiTongHop.length;
  for (const d of diban) console.log(`  ≈ dị bản ${d.viTri}: trang quẻ "…${d.tuTrangQue}…" ≠ trang tổng hợp "…${d.tuTrangTongHop}…"`);

  const soChu = (ds: string[]): number => ds.reduce((n, x) => n + x.length, 0);
  const thongKe = {
    thoan: Object.values(thoanTruyen).reduce((n, d) => n + d.han.length, 0),
    vanNgon: Object.values(vanNgon).reduce((n, d) => n + d.han.filter((x) => x).length, 0),
    truyen: Object.values(truyenDocLap).flat().reduce((n, c) => n + c.han.length, 0),
    chuThoan: Object.values(thoanTruyen).reduce((n, d) => n + soChu(d.han), 0),
    chuVanNgon: Object.values(vanNgon).reduce((n, d) => n + soChu(d.han), 0),
    chuTruyen: Object.values(truyenDocLap).flat().reduce((n, c) => n + soChu(c.han), 0),
  };
  const out = {
    source:
      `Thập Dực (十翼) NGUYÊN VĂN — trích từ zh.wikisource.org (phạm vi công cộng) qua MediaWiki API, truy cập ${NGAY_LAY}; ` +
      `bản thảo wikitext + revid từng trang lưu tại docs/tham-khao/raw/kinh-dich/ và trường nguonTrang. ` +
      `Bộ chữ giữ đúng bản Wikisource (无/無, 羣/群, 恆/恒… không chuẩn hóa). Phần ` +
      `dịch Việt (trường viet) là DỊCH THAM KHẢO (DICH-THAM-KHAO), chưa hiệu đính theo bản in; rỗng = chưa dịch.`,
    note:
      'Thoán truyện (彖) & Văn ngôn (文言) lấy từ chính 64 trang 周易/<quẻ>; 繫辭上/下 · 序卦 · 說卦 · 雜卦 là 5 trang riêng ' +
      '(Wikisource đặt tại 易傳/…). Mỗi phần tử han = một dòng của bản Wikisource ("" = dấu ngăn tiểu mục); ' +
      'ghiChu = chú dị bản của Wikisource đã tách khỏi nguyên văn; khoảng trắng trong câu đã bỏ. ' +
      `Đối chiếu chéo Thoán & Văn ngôn với trang tổng hợp 周易/彖 · 文言 (so chuỗi chữ Hán sau khi bỏ dấu câu): ` +
      `${doiChieuCheo} mục không so được; ${diban.length} dị bản chữ giữa hai bản hiệu đính của Wikisource (xem truong dibanThoan).`,
    nguonTrang,
    thoanTruyen,
    vanNgon,
    truyenDocLap,
    /** Dị bản chữ giữa trang 周易/<quẻ> và trang tổng hợp 周易/彖 · 周易/文言 (hai bản hiệu đính trên Wikisource) */
    dibanThoanVanNgon: diban,
  };
  if (lenh.dongBo) {
    const dau = ` [Chữ Hán sinh lại và đối chiếu với wikitext Wikisource ngày ${NGAY_LAY} bởi scripts/lay-thap-duc.ts --dong-bo; ghiChu = dị bản Wikisource ghi chú.]`;
    if (!queTuJson.source.includes('lay-thap-duc.ts')) queTuJson.source += dau;
    if (!haoTuJson.source.includes('lay-thap-duc.ts')) haoTuJson.source += dau;
    writeFileSync(fQueTu, JSON.stringify(queTuJson, null, 12), 'utf-8');
    writeFileSync(fHaoTu, JSON.stringify(haoTuJson, null, 12), 'utf-8');
    console.log('  → đã ghi chữ Hán mới vào que-tu.json, hao-tu.json');
  }
  writeFileSync(OUT, JSON.stringify(out, null, 12), 'utf-8');
  console.log(
    `Trang quẻ ${daLay}/64 · Thoán ${Object.keys(thoanTruyen).length} quẻ / ${thongKe.thoan} đoạn / ${thongKe.chuThoan} chữ · ` +
      `Văn ngôn ${Object.keys(vanNgon).length} quẻ / ${thongKe.vanNgon} đoạn / ${thongKe.chuVanNgon} chữ · ` +
      `truyện độc lập ${Object.keys(truyenDocLap).join(', ') || '—'} / ${thongKe.truyen} đoạn / ${thongKe.chuTruyen} chữ · ` +
      `lệch dữ liệu cũ: ${lech} · không so được với trang tổng hợp: ${doiChieuCheo} · dị bản giữa hai bản: ${diban.length}`,
  );
  if (lech || doiChieuCheo) process.exitCode = 2; // dị bản (diban) không tính là lỗi
}

// chỉ chạy khi được gọi trực tiếp (npx tsx …/lay-thap-duc.ts), không chạy khi bị import
if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const lenh: Lenh = {
    dongBo: process.argv.includes('--dong-bo'),
    nhapDich: process.argv.includes('--nhap-dich'),
    xuatNhapDich: process.argv.includes('--xuat-nhap-dich'),
  };
  (process.argv.includes('--lay') ? taiVe() : Promise.resolve())
    .then(() => main(lenh))
    .catch((e) => {
      console.error(e);
      process.exit(1);
    });
}
