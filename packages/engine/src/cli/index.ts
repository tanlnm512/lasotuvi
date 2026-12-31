import type { ChartInput, Chart } from '../engine';
import {
  buildChart, buildBaoCaoNam, buildLuanGiaiVanNam, buildLuanGiaiTuVi, buildLaSoTuVi, buildBaiLuanTuVi, luuNienTuVi, luanLuuThangTuVi, luuNhatLuuThoi, thangLuuCuaNgay, CAC_KIEU_LUU_THANG, CHE_DO_THANG_NHUAN, DAU_QUAN, LUU_NHAT_LUU_THOI, THU_TU_12_CUNG,
  buildLaSoPhiTinh, buildLuanVanThang, phongThuyNamCaNhan,
  type CheDoThangNhuan, type KieuLuuThang, type LaSoTuVi, type LuuNienTuViKetQua, type LaSoPhiTinh,
  type LuanGiaiVanNam, type DoanVanNam, type LuanGiaiTuVi, type DoanTuVi, type SaoOLuanGiai, type ThamKhaoSaoTuVi,
  type VanThangKetQua, type PhongThuyNamKetQua, type ThangLuan, type BaiLuanTuVi, type ManhBaiLuan,
} from '../engine';
import {
  queTheoSo,
  queTuCua,
  haoTuCua,
  thoanTruyenCua,
  vanNgonCua,
  truyenDocLap,
  NGUON_KINH_DICH,
  TEN_TRUYEN_DOC_LAP,
  type IdTruyenDocLap,
} from '../kinh-dich';

interface Args {
  solar?: string;
  lunar?: string;
  leap: boolean;
  gender: 'nam' | 'nu';
  tz: number;
  json: boolean;
  luan: boolean;
  baocao?: number;
  /** --que <1-64>: in nguyên văn Kinh Dịch của một quẻ */
  que?: number;
  /** --truyen <id>: in một truyện Thập Dực độc lập */
  truyen?: IdTruyenDocLap;
  /** --tu-vi: lập lá số Tử Vi Đẩu Số thay cho Tứ trụ */
  tuVi: boolean;
  /** --thang-nhuan <theo-so-thang|nua-thang|thang-sau>: quy ước tháng nhuận (chỉ dùng với --tu-vi) */
  thangNhuan?: CheDoThangNhuan;
  /** --luu-nien <năm>: lưu niên Tử Vi của năm đó (cùng --tu-vi) */
  luuNien?: number;
  /** --triet-lo: an thêm Triệt Lộ + Không Vong (截路空亡 cổ thư, theo can năm) — cùng --tu-vi */
  trietLo?: boolean;
  /** --luu-thang <dau-quan|tieu-han-nguoc|tieu-han-thuan|tieu-han>: cách tính lưu tháng (cùng --tu-vi) */
  luuThang?: KieuLuuThang;
  /** --luu-ngay <ngày/tháng âm> [--luu-gio <giờ 0-23>]: lưu nhật / lưu thời của ngày giờ đó trong năm lưu niên (cùng --luu-nien) */
  luuNgay?: { ngay: number; thang: number; nhuan?: boolean; gio?: number };
  /** --van-nam: in thêm "Luận đại vận & lưu niên" sau lá số Tử Bình */
  vanNam: boolean;
  /** --van-nam-nam <năm>: chỉ in chi tiết (toàn bộ đoạn luanGiai) của năm đó (cùng --van-nam) */
  vanNamNam?: number;
  /** --van-thang <năm>: luận vận tháng của năm đó — 12 tháng theo 12 tiết, trụ tháng ngũ hổ độn (cùng lá Tử Bình như --van-nam) */
  vanThang?: number;
  /** --phong-thuy <năm>: hướng năm (Thái Tuế/Tuế Phá/Tam Sát/Cửu Tinh…) — có input nên luôn kèm mệnh quẻ cá nhân */
  phongThuy?: number;
  /** --luan-giai: in thêm "LUẬN GIẢI TỬ VI (《紫微斗數全書》)" sau lá số Tử Vi (thiếu --tu-vi thì tự bật) */
  luanGiai: boolean;
  /** --luan-giai-nam <năm>: lưu niên trong phần luận giải Tử Vi (cùng --luan-giai) */
  luanGiaiNam?: number;
  /** --bai-luan: in thêm "BÀI LUẬN TỬ VI" (đợt 15 — máy chọn + xếp câu có nguồn) sau lá số Tử Vi (thiếu --tu-vi thì tự bật) */
  baiLuan: boolean;
  /** --bai-luan-so-nam <1-120>: số năm lưu niên của bài luận (đợt 15c; thiếu → 12; cùng --bai-luan) */
  baiLuanSoNam?: number;
  /** --phi-tinh: in thêm lá số 十八飛星 (Thập Bát Phi Tinh) — cùng --tu-vi */
  phiTinh?: boolean;
}

function usage(): string {
  return `Sử dụng:
  npx tsx src/cli/index.ts --solar "1990-05-15 14:30" --gender nam [--luan]
  npx tsx src/cli/index.ts --lunar "1990-04-21 14:30" [--leap] --gender nu --tz 7
  Tuỳ chọn: --tz <số> (múi giờ địa phương, mặc định +7) · --json (xuất JSON)
            --luan (in thêm phần luận giải tiếng Việt)
            --que <1-64> (in nguyên văn Kinh Dịch của quẻ: quẻ từ, hào từ, tiểu tượng, Thoán, Văn ngôn)
            --truyen <he-tu-thuong|he-tu-ha|tu-quai|thuyet-quai|tap-quai> (in một truyện Thập Dực)
            --tu-vi (lá số Tử Vi Đẩu Số: đủ sao, tứ hóa, đại hạn, lưu đại hạn) [--thang-nhuan theo-so-thang|nua-thang|thang-sau] [--triet-lo] [--phi-tinh (in thêm lá số 十八飛星 — Thập Bát Phi Tinh, data/tu-vi/thap-bat-phi-tinh.json)] [--luu-nien <năm> [--luu-thang dau-quan|tieu-han-nguoc|tieu-han-thuan|tieu-han] [--luu-ngay <ngày/tháng âm> [--luu-gio <giờ>] [--luu-nhuan]]
            --luan-giai (in thêm "LUẬN GIẢI TỬ VI (《紫微斗數全書》)": đối chiếu tên sao, Mệnh, 12 cung, đại hạn, lưu niên — ngầm bật --tu-vi) [--luan-giai-nam <năm> (1900-2100: luận lưu niên năm đó; thiếu → năm hiện tại)]
            --bai-luan (in thêm "BÀI LUẬN TỬ VI (đợt 15 — máy chọn + xếp câu có nguồn)": quy ước chọn, khái quát lá, chương chủ đề, đại hạn kèm 卷三, 12 năm lưu niên — ngầm bật --tu-vi) [--bai-luan-so-nam <1-120> (số năm lưu niên; thiếu → 12; web mặc định 49 kiểu cochoc)]
            --van-nam (in thêm "Luận đại vận & lưu niên": nhãn quan hệ vận/năm ↔ tứ trụ gốc, đoạn luanGiai có nguồn, bảng 10 năm) [--van-nam-nam <năm> (chỉ in chi tiết đoạn luanGiai của năm đó)]
            --van-thang <năm> (1900-2100: luận vận tháng của năm đó — 12 tháng theo 12 tiết Lập Xuân → Tiểu Hàn, can tháng ngũ hổ độn, mỗi tháng các đoạn quy tắc có nguồn)
            --phong-thuy <năm> (1900-2100: hướng năm — Thái Tuế, Tuế Phá, Tam Sát, 伏兵/大禍, 歲德/歲德合, Tài/Hỷ/Phúc thần, Cửu Tinh năm + mệnh quẻ cá nhân theo người nhập)
  Ghi chú: --leap dùng cho tháng nhuận khi nhập lịch âm.`;
}

function parseArgs(argv: string[]): Args {
  const args: Args = { leap: false, gender: 'nam', tz: 7, json: false, luan: false, tuVi: false, vanNam: false, luanGiai: false, baiLuan: false };
  // --luu-gio/--luu-nhuan có thể đứng TRƯỚC --luu-ngay: giữ tạm, kiểm quan hệ & ghép vào luuNgay ở khối quan hệ cờ sau vòng parse
  let luuGioTruoc: number | undefined;
  let luuNhuanTruoc = false;
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--solar' || a === '--lunar') {
      const v = argv[++i];
      if (!v) throw new Error(`${a} cần giá trị "YYYY-MM-DD HH:MM"\n${usage()}`);
      args[a === '--solar' ? 'solar' : 'lunar'] = v;
    } else if (a === '--leap') {
      args.leap = true;
    } else if (a === '--gender') {
      const v = argv[++i];
      if (v !== 'nam' && v !== 'nu') throw new Error(`--gender chỉ nhận "nam" hoặc "nu"\n${usage()}`);
      args.gender = v;
    } else if (a === '--tz') {
      const v = Number(argv[++i]);
      if (!Number.isFinite(v) || v < -12 || v > 14) throw new Error(`--tz phải là số từ -12 đến 14\n${usage()}`);
      args.tz = v;
    } else if (a === '--json') {
      args.json = true;
    } else if (a === '--luan') {
      args.luan = true;
    } else if (a === '--van-nam') {
      args.vanNam = true;
    } else if (a === '--van-nam-nam') {
      const v = Number(argv[++i]);
      if (!Number.isInteger(v) || v < 1900 || v > 2100) throw new Error(`--van-nam-nam cần năm (1900-2100)\n${usage()}`);
      args.vanNamNam = v;
    } else if (a === '--van-thang') {
      const v = Number(argv[++i]);
      if (!Number.isInteger(v) || v < 1900 || v > 2100) throw new Error(`--van-thang cần năm (1900-2100)\n${usage()}`);
      args.vanThang = v;
    } else if (a === '--phong-thuy') {
      const v = Number(argv[++i]);
      if (!Number.isInteger(v) || v < 1900 || v > 2100) throw new Error(`--phong-thuy cần năm (1900-2100)\n${usage()}`);
      args.phongThuy = v;
    } else if (a === '--luan-giai') {
      args.luanGiai = true;
    } else if (a === '--bai-luan') {
      args.baiLuan = true;
    } else if (a === '--bai-luan-so-nam') {
      const v = Number(argv[++i]);
      if (!Number.isInteger(v) || v < 1 || v > 120) throw new Error(`--bai-luan-so-nam cần số năm (1-120)\n${usage()}`);
      args.baiLuanSoNam = v;
    } else if (a === '--luan-giai-nam') {
      const v = Number(argv[++i]);
      if (!Number.isInteger(v) || v < 1900 || v > 2100) throw new Error(`--luan-giai-nam cần năm (1900-2100)\n${usage()}`);
      args.luanGiaiNam = v;
    } else if (a === '--baocao') {
      const v = Number(argv[++i]);
      if (!Number.isInteger(v) || v < 1900 || v > 2100) throw new Error(`--baocao cần năm (1900-2100)\n${usage()}`);
      args.baocao = v;
    } else if (a === '--que') {
      const v = Number(argv[++i]);
      if (!Number.isInteger(v) || v < 1 || v > 64) throw new Error(`--que cần số quẻ 1-64\n${usage()}`);
      args.que = v;
    } else if (a === '--truyen') {
      // nhận dạng kebab-case (he-tu-thuong) hoặc camelCase (heTuThuong)
      const v = (argv[++i] ?? '').replace(/-([a-z])/g, (_m, c: string) => c.toUpperCase()) as IdTruyenDocLap;
      if (!Object.prototype.hasOwnProperty.call(TEN_TRUYEN_DOC_LAP, v)) throw new Error(`--truyen chỉ nhận: ${Object.keys(TEN_TRUYEN_DOC_LAP).join('|')}\n${usage()}`);
      args.truyen = v;
    } else if (a === '--tu-vi') {
      args.tuVi = true;
    } else if (a === '--phi-tinh') {
      args.phiTinh = true;
    } else if (a === '--thang-nhuan') {
      const v = argv[++i];
      if (!CHE_DO_THANG_NHUAN.includes(v as CheDoThangNhuan)) throw new Error(`--thang-nhuan chỉ nhận ${CHE_DO_THANG_NHUAN.join('|')}\n${usage()}`);
      args.thangNhuan = v as CheDoThangNhuan;
    } else if (a === '--luu-nien') {
      const v = Number(argv[++i]);
      if (!Number.isInteger(v) || v < 1900 || v > 2100) throw new Error(`--luu-nien cần năm (1900-2100)\n${usage()}`);
      args.luuNien = v;
    } else if (a === '--triet-lo') {
      args.trietLo = true;
    } else if (a === '--luu-thang') {
      const v = argv[++i];
      if (v !== 'dau-quan' && v !== 'tieu-han-nguoc' && v !== 'tieu-han-thuan' && v !== 'tieu-han') throw new Error(`--luu-thang chỉ nhận ${CAC_KIEU_LUU_THANG.join('|')}\n${usage()}`);
      args.luuThang = v;
    } else if (a === '--luu-ngay') {
      const v = argv[++i];
      const m = /^(\d{1,2})\/(\d{1,2})$/.exec(v ?? '');
      if (!m || Number(m[1]) < 1 || Number(m[1]) > 30 || Number(m[2]) < 1 || Number(m[2]) > 12) throw new Error(`--luu-ngay cần <ngày>/<tháng âm>, vd 15/8\n${usage()}`);
      args.luuNgay = { ngay: Number(m[1]), thang: Number(m[2]) };
    } else if (a === '--luu-gio') {
      const v = Number(argv[++i]);
      if (!Number.isInteger(v) || v < 0 || v > 23) throw new Error(`--luu-gio cần giờ 0-23\n${usage()}`);
      if (args.luuNgay) args.luuNgay.gio = v;
      else luuGioTruoc = v;
    } else if (a === '--luu-nhuan') {
      // ngày cần xem thuộc THÁNG NHUẬN của năm lưu niên: chia đôi từ ngày 16 (《紫微斗数精成》)
      if (args.luuNgay) args.luuNgay.nhuan = true;
      else luuNhuanTruoc = true;
    } else {
      throw new Error(`Tham số không nhận diện: ${a}\n${usage()}`);
    }
  }
  if (args.que || args.truyen) return args;
  if (args.luanGiaiNam && !args.luanGiai) throw new Error(`--luan-giai-nam chỉ dùng cùng --luan-giai\n${usage()}`);
  // --luan-giai luôn tính trên lá số Tử Vi: thiếu --tu-vi thì tự bật
  if (args.luanGiai) args.tuVi = true;
  // --bai-luan cũng luôn tính trên lá số Tử Vi (pool mảnh lấy từ kết quả luận giải)
  if (args.baiLuan) args.tuVi = true;
  if (args.baiLuanSoNam !== undefined && !args.baiLuan) throw new Error(`--bai-luan-so-nam chỉ dùng cùng --bai-luan\n${usage()}`);
  if (args.vanNamNam && !args.vanNam) throw new Error(`--van-nam-nam chỉ dùng cùng --van-nam\n${usage()}`);
  if (args.luuNien && !args.tuVi) throw new Error(`--luu-nien chỉ dùng cùng --tu-vi\n${usage()}`);
  if (args.phiTinh && !args.tuVi) throw new Error(`--phi-tinh chỉ dùng cùng --tu-vi\n${usage()}`);
  if (args.thangNhuan && !args.tuVi) throw new Error(`--thang-nhuan chỉ dùng cùng --tu-vi\n${usage()}`);
  if (args.trietLo && !args.tuVi) throw new Error(`--triet-lo chỉ dùng cùng --tu-vi\n${usage()}`);
  if (args.luuThang && !args.tuVi) throw new Error(`--luu-thang chỉ dùng cùng --tu-vi\n${usage()}`);
  // --luu-gio/--luu-nhuan chỉ dùng cùng --luu-ngay: kiểm SAU vòng parse để cờ thứ tự nào cũng nhận
  if (luuGioTruoc !== undefined) {
    if (!args.luuNgay) throw new Error(`--luu-gio chỉ dùng cùng --luu-ngay\n${usage()}`);
    args.luuNgay.gio = luuGioTruoc;
  }
  if (luuNhuanTruoc) {
    if (!args.luuNgay) throw new Error(`--luu-nhuan chỉ dùng cùng --luu-ngay\n${usage()}`);
    args.luuNgay.nhuan = true;
  }
  if (args.luuNgay && !args.luuNien) throw new Error(`--luu-ngay chỉ dùng cùng --luu-nien\n${usage()}`);
  if (!args.solar && !args.lunar) throw new Error(`Thiếu --solar hoặc --lunar\n${usage()}`);
  if (args.solar && args.lunar) throw new Error(`Chỉ được dùng một trong --solar/--lunar\n${usage()}`);
  return args;
}

/** Nguyên văn Kinh Dịch của một quẻ: quẻ từ, đại tượng, hào từ + tiểu tượng, Thoán, Văn ngôn (nếu có) */
function formatQue(so: number): string {
  const q = queTheoSo(so);
  const t = queTuCua(q);
  const th = thoanTruyenCua(q);
  const vn = vanNgonCua(q);
  const L: string[] = [];
  const nguon = (tenTrang: string) => {
    const n = NGUON_KINH_DICH[tenTrang];
    return n ? `${tenTrang} · revid ${n.revid} · ${n.url}` : tenTrang;
  };
  L.push(`═════ QUẺ ${q.so} · ${q.ten} (${q.tenHan}) — ${q.tenDayDu} ═════`);
  L.push(`Nguồn: ${nguon(th.tenTrang)}`);
  L.push('');
  L.push(`Quẻ từ   ${t.queTuHan}`);
  L.push(`         ${t.queTu}`);
  if (t.ghiChu?.length) L.push(`         [dị bản Wikisource: ${t.ghiChu.join('; ')}]`);
  L.push(`Đại tượng ${t.daiTuongHan}`);
  L.push(`          ${t.daiTuong}`);
  for (const h of haoTuCua(q)) {
    L.push(`  ${h.label}  ${h.han}`);
    L.push(`        ${h.viet}`);
    if (h.tieuTuong) {
      L.push(`      小象 ${h.tieuTuong}`);
      L.push(`          ${h.tieuTuongViet || '(chưa có bản dịch tham khảo)'}`);
    }
    if (h.ghiChu?.length) L.push(`      [dị bản Wikisource: ${h.ghiChu.join('; ')}]`);
  }
  L.push('');
  L.push(`Thoán truyện`);
  th.han.forEach((d, i) => {
    L.push(`  ${d}`);
    if (th.viet[i]) L.push(`    ⇒ ${th.viet[i]}`);
  });
  if (vn) {
    L.push('');
    L.push('Văn ngôn');
    vn.han.forEach((d, i) => {
      if (!d) {
        L.push('  ——');
        return;
      }
      L.push(`  ${d}`);
      if (vn.viet[i]) L.push(`    ⇒ ${vn.viet[i]}`);
    });
  }
  return L.join('\n');
}

/** Một truyện Thập Dực độc lập (Hệ Từ thượng/hạ, Tự Quái, Thuyết Quái, Tạp Quái) */
function formatTruyen(id: IdTruyenDocLap): string {
  const chuong = truyenDocLap(id);
  const L: string[] = [`═════ ${TEN_TRUYEN_DOC_LAP[id].toUpperCase()} ═════`];
  if (!chuong.length) return L[0] + '\n(chưa có dữ liệu)';
  const n = NGUON_KINH_DICH[chuong[0].tenTrang];
  L.push(`Nguồn: ${chuong[0].tenTrang} · revid ${chuong[0].revid} · ${n?.url ?? ''}`);
  for (const c of chuong) {
    L.push('');
    L.push(`— ${c.ten || '(đầu)'} —`);
    c.han.forEach((d, i) => {
      L.push(`  ${d}`);
      if (c.viet[i]) L.push(`    ⇒ ${c.viet[i]}`);
    });
    if (c.ghiChu.length) L.push(`  [dị bản Wikisource: ${c.ghiChu.join('; ')}]`);
  }
  return L.join('\n');
}

function parseDateTime(s: string): { year: number; month: number; day: number; hour: number; minute: number } {
  const m = s.trim().match(/^(\d{4})-(\d{1,2})-(\d{1,2})[ T](\d{1,2}):(\d{2})$/);
  if (!m) throw new Error(`Định dạng thời gian không hợp lệ: "${s}" — cần "YYYY-MM-DD HH:MM"`);
  const [, y, mo, d, h, mi] = m;
  const v = { year: +y, month: +mo, day: +d, hour: +h, minute: +mi };
  if (v.month < 1 || v.month > 12) throw new Error(`Tháng không hợp lệ: ${v.month}`);
  if (v.day < 1 || v.day > 31) throw new Error(`Ngày không hợp lệ: ${v.day}`);
  if (v.hour < 0 || v.hour > 23) throw new Error(`Giờ không hợp lệ: ${v.hour}`);
  if (v.minute < 0 || v.minute > 59) throw new Error(`Phút không hợp lệ: ${v.minute}`);
  return v;
}

function formatPillar(c: Chart, ten: 'nien' | 'nguyet' | 'nhat' | 'thoi', tenHien: string): string {
  const p = c.tuTru[ten];
  const lines = [
    `${tenHien.padEnd(11)}: ${p.can} ${p.chi}  (na âm: ${p.naAm})`,
    `    Tàng can  : ${p.tangCan.join(', ')}   → thập thần: ${p.thapThanTangCan.join(', ')}`,
    `    Thập thần : ${p.thapThan}   | Trường sinh: ${p.truongSinh}`,
  ];
  return lines.join('\n');
}

function formatText(c: Chart, hienLuanGiai: boolean): string {
  const L: string[] = [];
  L.push('═══════════════ LÁ SỐ TỬ BÌNH TỨ TRỤ ═══════════════');
  L.push(`Ngày dương: ${c.input.ngayDuong}`);
  L.push(`Ngày âm   : ${c.input.ngayAm}`);
  L.push(`Giới tính : ${c.input.gender}  | Múi giờ sinh: ${c.input.tz >= 0 ? '+' + c.input.tz : c.input.tz}`);
  L.push('');
  L.push(formatPillar(c, 'nien', 'Niên trụ'));
  L.push(formatPillar(c, 'nguyet', 'Nguyệt trụ'));
  L.push(formatPillar(c, 'nhat', 'Nhật trụ'));
  L.push(formatPillar(c, 'thoi', 'Thời trụ'));
  L.push(`Thai nguyên: ${c.thaiNguyen}  | Mệnh cung: ${c.menhCung.can} ${c.menhCung.chi}  (${c.menhCung.mucKiemChung})`);
  L.push(`Thai tức: ${c.thaiTuc.can} ${c.thaiTuc.chi} (hợp của trụ ngày; nạp âm ${c.thaiTuc.naAm})  | Thai khí: ${c.thaiKhi.can} ${c.thaiKhi.chi} (hợp của trụ giờ)  (${c.thaiTuc.mucKiemChung})`);
  L.push(`Thân cung: ${c.thanCung.can} ${c.thanCung.chi}  (${c.thanCung.mucKiemChung})`);
  if (c.thanSat.length) {
    L.push('');
    L.push('Thần sát (lớp phụ — bảng tra có nguồn):');
    for (const t of c.thanSat) L.push(`  • ${t.ten}: ${t.ketQua}  (tra ${t.tra}; ${t.loai})`);
  }
  L.push('');
  L.push(`Nhật can "${c.tuTru.nhat.can}" trong mùa ${c.vuongTuong.mua}: ${c.vuongTuong.trangThai}`);
  const cn = c.thanCuongNhuoc;
  const verd = cn.verdict === 'cuong' ? 'CƯỜNG' : cn.verdict === 'nhuoc' ? 'NHƯỢC' : 'CÂN BẰNG';
  L.push(
    `Thân cường/nhược: ${verd} (điểm ${cn.diem}) — đắc lệnh ${cn.chiTiet.dacLenh.trangThai} (${cn.chiTiet.dacLenh.diem}), ` +
      `đắc địa ${cn.chiTiet.dacDia.diem} [${cn.chiTiet.dacDia.chiTro.join(', ') || '—'}], đắc thế ${cn.chiTiet.dacThe.diem} [${cn.chiTiet.dacThe.canTro.join(', ') || '—'}]`
  );
  L.push(`⚠ Phương pháp cường/nhược & dụng thần là heuristic cấu hình được (METHOD-HEURISTIC)`);
  L.push(`Dụng thần: ${c.dungThan.dungThan} — ${c.dungThan.moTa}`);
  L.push('');
  L.push(`Đại vận (${c.vanMay.huongDaiVan}): ${c.vanMay.lyDo}`);
  for (const dv of c.vanMay.daiVan) {
    L.push(`  Vận ${dv.chiSo}: ${dv.canChi}  | ${dv.startAge}–${dv.endAge} tuổi (${dv.startYear}–${dv.endYear})`);
  }
  L.push('');
  const first = c.vanMay.daiVan[0];
  if (first) L.push(`Lưu niên vận đầu (${first.canChi}):`);
  for (const ln of c.vanMay.luuNien) {
    L.push(`  ${ln.nam} (${ln.tuoi} tuổi): ${ln.canChi}`);
  }
  L.push('');
  if (hienLuanGiai) {
    L.push('─────────────── TỰ SỰ (ngôn ngữ cho người đọc) ───────────────');
    for (const s of c.tuSu) {
      L.push(`\n◆ ${s.tieuDe}`);
      L.push(`  ${s.noiDung}`);
    }
    L.push('\n─────────────── LUẬN GIẢI CHUYÊN SÂU (sinh từ rules có nguồn) ───────────────');
    for (const d of c.luanGiai) {
      L.push(`\n◈ ${d.chuDe}`);
      L.push(`  ${d.vanBan}`);
      L.push(`  [${d.loai === 'data' ? 'dữ kiện kinh điển' : 'diễn giải heuristic'} — ${d.ruleId}]`);
    }
    L.push('');
  }
  L.push('Quy ước:');
  L.push(`  • ${c.quyUoc.tyMuon}`);
  L.push(`  • ${c.quyUoc.ranhGioiThang}`);
  L.push(`  • ${c.quyUoc.doTuoiDapVan}`);
  L.push(`  • ${c.quyUoc.thaiNguyen}`);
  for (const w of c.canhBao) L.push(`⚠ ${w}`);
  return L.join('\n');
}

/** Một đoạn luanGiai của vận/năm: nhãn [loai|tone] + chủ đề + câu, dòng thụt lề nguồn cổ thư */
function inDoanVanNam(L: string[], d: DoanVanNam): void {
  L.push(`  [${d.loai}|${d.tone}] ${d.chuDe}: ${d.vanBan}`);
  L.push(`    nguồn: ${d.coThu.join(', ')}`);
}

/** Luận đại vận & lưu niên: mỗi vận — dòng tiêu đề, nhãn quan hệ, các đoạn luanGiai, bảng 10 năm;
 *  `chiTietNam` (cùng --van-nam-nam): chỉ in chi tiết đoạn luanGiai của đúng năm đó */
function formatVanNam(vn: LuanGiaiVanNam, chiTietNam?: number): string {
  const L: string[] = ['═════ LUẬN ĐẠI VẬN & LƯU NIÊN ═════'];
  for (const van of vn.van) {
    L.push('');
    L.push(
      `Vận ${van.chiSo} · ${van.canChi} · ${van.startAge}–${van.endAge} tuổi · ${van.startYear}–${van.endYear} · ` +
        `can ${van.truong.thapThanCan} · nhật can tại chi vận: ${van.truong.truongSinh}`
    );
    if (van.nhan.length) L.push(`  ${van.nhan.map((n) => n.nhan).join(' · ')}`);
    for (const d of van.luanGiai) inDoanVanNam(L, d);
    for (const nam of van.cacNam) {
      const nhanNam = [...nam.namVan, ...nam.namGoc].map((n) => n.nhan).join(' · ');
      L.push(
        `  ${nam.nam} (${nam.tuoi} tuổi) ${nam.canChi} · ${nam.truong.thapThanCan} · Thái Tuế: ${nam.thaiTue?.ten ?? '—'} · ${nhanNam || '—'}`
      );
      if (chiTietNam === nam.nam) for (const d of nam.luanGiai) inDoanVanNam(L, d);
    }
  }
  return L.join('\n');
}

/** Một đoạn luận giải Tử Vi: [nhóm] chủ đề: bản dịch tham khảo, dòng thụt lề nguồn (id đoạn + số dòng trong cổ thư);
 *  đoạn đợt 7 (nhóm G.*) in thêm nhãn khớp/không khớp/không dò và từng dòng đối chiếu điều kiện;
 *  đợt 8: câu khớp của bảng luật in thêm kết luận (chữ Hán của câu), biến thể và ghi chú */
function inDoanTuVi(L: string[], d: DoanTuVi): void {
  const dot7 = d.nhom.startsWith('G.');
  L.push(`  [${d.nhom}${d.trangThai ? `|${d.trangThai}` : ''}] ${d.chuDe}: ${d.vanBan}`);
  if (dot7) for (const dk of d.dieuKien ?? []) L.push(`    đối chiếu: ${dk}`);
  if (d.ketLuan) L.push(`    kết luận (phần chữ Hán của câu): ${d.ketLuan}`);
  for (const bt of d.bienThe ?? []) {
    const dau = bt.dung === true ? '✓' : bt.dung === false ? '✗' : '·';
    L.push(bt.ketQua.length > 0 ? `    biến thể ${dau} ${bt.moTa} — ${bt.ketQua.join(' · ')}` : `    biến thể ${dau} ${bt.moTa} (sách không cho điều kiện kiểm)`);
  }
  if (d.ghiChu) L.push(`    ghi chú: ${d.ghiChu}`);
  L.push(`    nguồn: ${d.id} (dòng ${d.dong})`);
}

/** Đợt 7 — cách cục: khớp in đủ (kèm đối chiếu), không khớp chỉ tên, không dò ghi lý do */
function inCachCuc(L: string[], ds: DoanTuVi[]): void {
  const ten = (d: DoanTuVi): string => d.chuDe.replace(/^Cách cục (.+?) \(.+$/, '$1');
  const khop = ds.filter((d) => d.trangThai === 'khớp');
  const khongKhop = ds.filter((d) => d.trangThai === 'không khớp' && !d.id.endsWith('_t'));
  const khongDo = ds.filter((d) => d.trangThai === 'không dò');
  L.push(`  ✓ khớp (${khop.filter((d) => !d.id.endsWith('_t')).length} cách${khop.length ? ', kèm bài thơ minh họa' : ''}):`);
  for (const d of khop) inDoanTuVi(L, d);
  L.push(`  ✗ không khớp (${khongKhop.length}): ${khongKhop.map((d) => `${ten(d)} (${d.id})`).join(' · ') || '—'}`);
  L.push(`  ? không dò (${khongDo.length}):`);
  for (const d of khongDo) L.push(`      ${ten(d)} (${d.id}) — ${(d.dieuKien ?? [''])[0].replace(/^không dò: /, '')}`);
}

/** Đợt 8 — 8 cách 定杂局 của MỘT đại hạn: khớp in đủ (kèm đối chiếu), không khớp chỉ tên, không dò ghi lý do */
function inCachHan(L: string[], ds: DoanTuVi[]): void {
  const ten = (d: DoanTuVi): string => d.chuDe.replace(/^Đại hạn .+? — cách (.+?) \(.+$/, '$1');
  const khop = ds.filter((d) => d.trangThai === 'khớp');
  const khongKhop = ds.filter((d) => d.trangThai === 'không khớp' && !d.id.endsWith('_t'));
  const khongDo = ds.filter((d) => d.trangThai === 'không dò');
  L.push(`    ✓ định杂局 khớp (${khop.length} cách):`);
  for (const d of khop) inDoanTuVi(L, d);
  L.push(`    ✗ không khớp (${khongKhop.length}): ${khongKhop.map((d) => `${ten(d)} (${d.id})`).join(' · ') || '—'}`);
  L.push(`    ? không dò (${khongDo.length}):`);
  for (const d of khongDo) L.push(`      ${ten(d)} (${d.id}) — ${(d.dieuKien ?? [''])[0].replace(/^không dò: /, '')}`);
}

/** Đợt 7 — 论诸星同垣 theo mục sao: chỉ nêu mục nào có câu engine tự ghép được (đoạn in ở phần mười hai cung) */
function inThamKhaoSao(L: string[], ds: ThamKhaoSaoTuVi[]): void {
  L.push(`  ${ds.length} mục sao có trong lá số (toàn mục, chỉ in để tham khảo):`);
  for (const m of ds) {
    const ghep = m.doan.filter((d) => d.dieuKien?.some((x) => x.startsWith('câu đơn giản — engine tự ghép')));
    L.push(`    • ${m.tenKhoiViet} — ${m.doan.length} câu${ghep.length ? `, engine tự ghép ${ghep.length} câu` : ''}`);
  }
}

/** Nhãn sao của luận giải: tên + hóa + độ sáng (cùng cách hiển thị với formatTuVi) */
function nhanSaoLuanGiai(ds: SaoOLuanGiai[]): string {
  return ds.map((s) => `${s.ten}${s.hoa ? ` (Hóa ${s.hoa}${s.doSang ? `, ${s.doSang}` : ''})` : s.doSang ? ` (${s.doSang})` : ''}`).join(', ') || '—';
}

/** Luận giải Tử Vi Đẩu Số theo 《紫微斗數全書》: đối chiếu tên sao, Mệnh, 12 cung, đại hạn, lưu niên */
function formatLuanGiaiTuVi(lg: LuanGiaiTuVi): string {
  const L: string[] = ['═════ LUẬN GIẢI TỬ VI (《紫微斗數全書》) ═════'];
  L.push('');
  L.push('Đối chiếu tên sao (《全書》 ↔ engine):');
  for (const d of lg.doiChieuTenSao) inDoanTuVi(L, d);
  const menh = lg.cacCung.find((c) => c.laMenh);
  if (menh) {
    L.push('');
    L.push(`Cung Mệnh ${menh.can} ${menh.chi}${menh.laThan ? ' (cư Thân)' : ''} — ${nhanSaoLuanGiai(menh.sao)}:`);
    for (const d of menh.doan) inDoanTuVi(L, d);
  }
  L.push('');
  L.push('Mười hai cung:');
  for (const c of lg.cacCung) {
    const nDot7 = c.doanDot7?.length ?? 0;
    L.push(`  ${c.tenCung}@${c.chi}${c.laThan ? ' (cư Thân)' : ''} · ${nhanSaoLuanGiai(c.sao)} · ${c.doan.length} đoạn${nDot7 ? ` (+${nDot7} đoạn đợt 7)` : ''}`);
    // Mệnh đã in chi tiết đoạn ở trên, chỉ còn tóm tắt
    if (c.doan.length && !c.laMenh) for (const d of c.doan) inDoanTuVi(L, d);
    // đợt 7: câu "sao ở chi" áp được + câu 论诸星同垣 ghép được tại cung
    for (const d of c.doanDot7 ?? []) inDoanTuVi(L, d);
  }
  L.push('');
  L.push('Luận hạn chung:');
  for (const d of lg.luanHanChung) inDoanTuVi(L, d);
  L.push('');
  L.push('Mười hai đại hạn:');
  for (const h of lg.daiHan) {
    L.push(`  Hạn ${String(h.chiSo).padStart(2)}: ${h.tenCung} (${h.chiCung}) ${h.tuoiBatDau}–${h.tuoiKetThuc} tuổi = ${h.namBatDau}–${h.namKetThuc} — ${nhanSaoLuanGiai(h.sao)}`);
    for (const d of h.doan) inDoanTuVi(L, d);
    // đợt 8: luật hạn — 论诸星同垣 khớp tại đại hạn này
    if (h.doanDot7?.length) {
      L.push('    luật hạn — 论诸星同垣:');
      for (const d of h.doanDot7) inDoanTuVi(L, d);
    }
    // đợt 8: 8 cách 定杂局 của đại hạn — khớp in đủ, không khớp chỉ tên, không dò ghi lý do
    if (h.cachDot7?.length) inCachHan(L, h.cachDot7);
  }
  L.push('');
  L.push('Luận lưu niên chung:');
  for (const d of lg.luanNienChung) inDoanTuVi(L, d);
  if (lg.luuNien.length) {
    for (const n of lg.luuNien) {
      L.push('');
      L.push(`──────── Lưu niên ${n.nam} (${n.canChi}) · ${n.tuoi} tuổi mụ — ${n.tenCung} (${n.chiCung}) — ${nhanSaoLuanGiai(n.sao)} ────────`);
      for (const d of n.doan) inDoanTuVi(L, d);
      // đợt 7: 3 khối 论太岁小限星辰庙陷遇十二宫中吉凶 của chi Thái Tuế
      for (const d of n.doanDot7 ?? []) inDoanTuVi(L, d);
    }
  }
  if (lg.dot7) {
    const d7 = lg.dot7;
    L.push('');
    L.push('═════ LUẬN GIẢI BỔ SUNG (《紫微斗數全書》: 得地/失陷诀, 定富/贵/贫贱/杂局, 论…格, 骨髓赋, 论诸星同垣 — bản dịch tham khảo) ═════');
    L.push('');
    L.push('Mệnh theo địa chi (卷一 十二宫诸星得地合格诀 / 失陷破格诀):');
    for (const d of d7.menhChi) inDoanTuVi(L, d);
    L.push('');
    L.push('Cách cục (卷一 定富局/定贵局/定贫贱局/定杂局, 论…格):');
    inCachCuc(L, d7.cachCuc);
    L.push('');
    L.push(`Tham khảo (chỉ in, không kết luận) — ${d7.thamKhao.length} đoạn:`);
    for (const d of d7.thamKhao) L.push(`  • ${d.chuDe} (${d.id})`);
    L.push('');
    L.push('论诸星同垣 (卷三):');
    const dem = d7.demLuat;
    L.push(
      `  bảng luật điều kiện — đã kiểm ${dem.kiem} / khớp ${dem.khop} ở cung · đã kiểm ${dem.hanKiem} / khớp ${dem.hanKhop} ở đại hạn · ` +
        `đã kiểm ${dem.luuKiem} / khớp ${dem.luuKhop} ở lưu niên`
    );
    inThamKhaoSao(L, d7.thamKhaoSao);
    L.push('');
    L.push('Quy ước đợt 7:');
    for (const q of lg.quyUocDot7 ?? []) L.push(`  • ${q}`);
  }
  // đợt 8B — sách thứ hai (《紫微斗數》 bản 續道藏): luận theo giờ sinh
  const d8 = lg.dot8Dao;
  L.push('');
  L.push('═════ SÁCH THỨ HAI — 《紫微斗數》續道藏本: luận theo giờ sinh ═════');
  L.push('');
  L.push(`Giờ sinh ${String(d8.gioSinh).padStart(2, '0')}:xx → giờ ${d8.chiGio}:`);
  L.push('论小儿时刻应例 (luận giờ sinh của trẻ — câu khớp nhóm chi của giờ):');
  for (const d of d8.thoiKe) inDoanTuVi(L, d);
  L.push('命星时刻度数总论 (mệnh tinh theo phần khắc — tham khảo, không chọn theo phút):');
  for (const d of d8.menhTinhGio) inDoanTuVi(L, d);
  L.push('定时刻例 (tên gọi 12 giờ — tham khảo):');
  for (const d of d8.thamKhao) inDoanTuVi(L, d);
  // đợt 9 — phần còn lại của sách: quá dài để in văn bản, chỉ tóm tắt một dòng (đầy đủ trong JSON/web)
  L.push(`Phần còn lại của sách thứ hai (sach2): ${d8.sach2.length} đoạn tham khảo — xem JSON/web`);
  return L.join('\n');
}

/** Đợt 15 — một mảnh bài luận: dòng tiêu đề chủ đề, nội dung (giữ nguyên xuống dòng), dòng nguồn thu gọn
 *  kèm nhãn trạng thái đối chiếu máy, tone cát/hung và số nguồn bị gộp khi khử trùng */
function inManhBaiLuan(L: string[], m: ManhBaiLuan): void {
  const nhan: string[] = [];
  if (m.trangThai === 'khớp') nhan.push('[đã đối chiếu máy]');
  if (m.tone === 'hung') nhan.push('[hung]');
  else if (m.tone === 'cat') nhan.push('[cát]');
  if (m.cungNguon > 1) nhan.push(`(cùng ý: ${m.cungNguon} nguồn)`);
  L.push(`  · ${m.chuDe}`);
  for (const dong of m.vanBan.split('\n')) L.push(`    ${dong}`);
  for (const dk of m.dieuKien ?? []) L.push(`    đối chiếu: ${dk}`);
  for (const bt of m.bienThe ?? []) {
    const dau = bt.dung === true ? '✓' : bt.dung === false ? '✗' : '·';
    L.push(bt.ketQua.length > 0 ? `    biến thể ${dau} ${bt.moTa} — ${bt.ketQua.join(' · ')}` : `    biến thể ${dau} ${bt.moTa} (sách không cho điều kiện kiểm)`);
  }
  L.push(`    nguồn: ${m.nguon} (dòng ${m.dong})${nhan.length ? ` ${nhan.join(' ')}` : ''}`);
}

/** Đợt 15 — bài luận Tử Vi: quy ước chọn, khái quát lá, các chương chủ đề, 12 đại hạn (kèm 卷三),
 *  lưu niên; chế độ theo cung chỉ có trong JSON (khóa theoCung) nên ở văn bản chỉ ghi chú một dòng */
function formatBaiLuanTuVi(bl: BaiLuanTuVi): string {
  const L: string[] = ['═════ BÀI LUẬN TỬ VI (đợt 15 — máy chọn + xếp câu có nguồn) ═════'];
  L.push('');
  L.push('Quy ước chọn (máy chỉ chọn + xếp, không sinh câu):');
  for (const q of bl.quyUoc) L.push(`  • ${q}`);
  L.push('');
  L.push('Khái quát:');
  for (const k of bl.khaiQuat) L.push(`  ${k.ten}: ${k.giaTri}`);
  L.push('');
  L.push('Chương chủ đề:');
  for (const c of bl.chuDe) {
    L.push(`■ ${c.ten}`);
    if (c.cacManh.length === 0) L.push('  (không có câu nào được chọn)');
    for (const m of c.cacManh) inManhBaiLuan(L, m);
  }
  L.push('');
  L.push('Chế độ theo cung: xem --json (khóa theoCung)');
  L.push('');
  L.push('Mười hai đại hạn:');
  for (const v of bl.daiHan) {
    L.push(`■ Đại hạn ${v.tuoiBatDau}–${v.tuoiKetThuc} tuổi — ${v.tenCung} (${v.chiCung})`);
    for (const m of v.cacManh) inManhBaiLuan(L, m);
    for (const q of v.luanHanQuan3) L.push(`  - [卷三] ${q.chuHan} — ${q.dich} [${q.tone === 'cat' ? 'cát' : q.tone}]`);
  }
  L.push('');
  L.push('Lưu niên:');
  for (const n of bl.luuNien) {
    L.push(`■ Vận năm ${n.nam} ${n.canChi} (tuổi ${n.tuoi}) — Thái Tuế ở ${n.tenCung}/${n.chiCung}`);
    for (const m of n.cacManh) inManhBaiLuan(L, m);
  }
  return L.join('\n');
}

const NHOM_SAO: Array<{ nhom: LaSoTuVi['cung12'][number]['saoTatCa'][number]['nhom']; nhan: string }> = [
  { nhom: 'chính tinh', nhan: 'chính tinh' },
  { nhom: 'lộc-quyền-khoa-kỵ', nhan: 'tứ hóa' },
  { nhom: 'phụ tinh', nhan: 'phụ tinh' },
  { nhom: 'lục sát', nhan: 'lục sát' },
  { nhom: 'tạp quỹ', nhan: 'tạp quỹ' },
];

/** Lá số Tử Vi: 12 cung với mọi nhóm sao, 4 vòng 12 cung, đại hạn; kèm lưu niên nếu có */
function formatTuVi(lsv: LaSoTuVi, ln?: LuuNienTuViKetQua, luuNgay?: { ngay: number; thang: number; nhuan?: boolean; thangHieuDung?: number; gio?: number; chiLuuThang: string }, thangLuan?: ThangLuan[]): string {
  const L: string[] = [];
  L.push('═══════════════ LÁ SỐ TỬ VI ĐẤU SỐ ═══════════════');
  L.push(`Ngày dương: ${lsv.input.ngayDuong}  | Ngày âm: ${lsv.input.ngayAm}  | Giới tính: ${lsv.input.gender} (${lsv.amDuong})`);
  L.push(`Năm: ${lsv.namCanChi}  | Cục: ${lsv.cuc.ten} (${lsv.cuc.so}) — nạp âm ${lsv.cuc.tuNaAm}  | Mệnh: ${lsv.menhCung.can} ${lsv.menhCung.chi}  | Thân cư: ${lsv.thanCung.chi}`);
  L.push(`Hướng đại hạn: ${lsv.huongDaiHan}  | Tháng: ${lsv.thangNhuan.laThangNhuan ? `tháng nhuận ${lsv.thangNhuan.thangAm}` : `tháng ${lsv.thangNhuan.thangAm}`} → ${lsv.quyUocThangNhuan}`);
  L.push(`Tứ hóa theo can năm: ${Object.entries(lsv.tuHoa).map(([sao, loai]) => `Hóa ${loai} = ${sao}@${lsv.viTriSaoTatCa[sao]?.join('/') ?? '?'}`).join(' · ')}`);
  const chu = (c: LaSoTuVi['menhChu']): string => `${c.ten}@${c.viTri.join('/')} (tra theo ${c.theo} ${c.chiTra})`;
  L.push(`Mệnh chủ: ${chu(lsv.menhChu)}${lsv.menhChu.phuongAnKhac ? ` · cách cổ thư Toàn Thư: theo ${lsv.menhChu.phuongAnKhac.theo} → ${lsv.menhChu.phuongAnKhac.ten}` : ''}`);
  L.push(`Thân chủ: ${chu(lsv.thanChu)}`);
  L.push('');
  for (const c of lsv.cung12) {
    L.push(`[${c.tenCung}] ${c.can} ${c.chi}${c.cuThan ? ' (cư Thân)' : ''} — đại hạn ${c.daiHan.tuoiBatDau}–${c.daiHan.tuoiKetThuc} tuổi (${c.daiHan.canChi})`);
    for (const n of NHOM_SAO) {
      const ds = c.saoTatCa.filter((s) => s.nhom === n.nhom);
      if (ds.length) L.push(`    ${n.nhan.padEnd(10)}: ${ds.map((s) => `${s.ten}${s.hoa ? ` (Hóa ${s.hoa}${s.doSang ? `, ${s.doSang}` : ''})` : s.doSang ? ` (${s.doSang})` : ''}`).join(', ')}`);
    }
    L.push(`    vòng      : Trường sinh ${c.vong.truongSinh} · Bác sĩ ${c.vong.bacSi} · Thái Tuế ${c.vong.thaiTue} · Tướng tinh ${c.vong.tuongTinh}`);
  }
  L.push('');
  L.push(`Đại hạn (${lsv.huongDaiHan}):`);
  for (const d of lsv.daiHan) L.push(`  Hạn ${String(d.chiSo).padStart(2)}: ${d.tenCung} (${d.chiCung}) ${d.tuoiBatDau}–${d.tuoiKetThuc} tuổi = ${d.namBatDau}–${d.namKetThuc}`);
  if (ln) {
    L.push('');
    L.push(`──────── LƯU NIÊN ${ln.nam} (${ln.namCanChi}) — ${ln.tuoiMu} tuổi mụ ────────`);
    L.push(`Lưu Mệnh tại ${ln.luuMenhChi}${ln.daiHan ? ` · nằm trong đại hạn ${ln.daiHan.tenCung} (${ln.daiHan.chiCung})` : ' · ngoài đại hạn'}`);
    L.push(`  ${ln.cacCung.map((c) => `${c.tenCungLuuNien}@${c.chi}`).join(' · ')}`);
    L.push(`  Vòng Thái Tuế : ${ln.thaiTue.map((s) => `${s.ten}${s.tenKhac.length ? ` (tên khác: ${s.tenKhac.join(', ')})` : ''}@${s.chi}`).join(' · ')}`);
    L.push(`  Vòng Tướng Tinh: ${ln.tuongTinh.map((s) => `${s.ten}@${s.chi}`).join(' · ')}`);
    L.push(`  Tiểu hạn    : ${ln.tieuHan ? `${ln.tieuHan.tuoiMu} tuổi mụ tại [${ln.tieuHan.tenCung}] ${ln.tieuHan.chi} — ${ln.tieuHan.cachTinh}` : 'không có (năm xem trước năm sinh)'}`);
    L.push(`  Lưu đại hạn : ${ln.luuDaiHan ? `năm thứ ${ln.luuDaiHan.namThu} của đại hạn [${ln.luuDaiHan.goc.tenCung}] ${ln.luuDaiHan.goc.chi} (${ln.luuDaiHan.goc.tuoiBatDau}–${ln.luuDaiHan.goc.tuoiKetThuc} tuổi) → [${ln.luuDaiHan.tenCung}] ${ln.luuDaiHan.chi} — ${ln.luuDaiHan.cachTinh}` : 'không có (ngoài đại hạn)'}`);
    L.push(`  Lưu diệu    : ${ln.luuDieu.map((s) => `${s.ten}@${s.chi}`).join(' · ')}`);
    L.push(`  Lưu tứ hóa  : ${Object.entries(ln.luuTuHoa).map(([sao, loai]) => `Hóa ${loai} = ${sao}`).join(' · ')} (theo can năm lưu niên, cùng bảng tứ hóa của lá số)`);
    L.push(`  Đấu quân    : ${ln.dauQuan ? `tháng Giêng tại [${ln.dauQuan.tenCung}] ${ln.dauQuan.chi} — ${DAU_QUAN.kieu[ln.dauQuan.kieu]}` : 'không tính được (cách dựa trên tiểu hạn nhưng năm xem trước năm sinh)'} — ${DAU_QUAN.luuThang}`);
    L.push(`  Lưu tháng   : ${ln.luuThang.map((t) => `tháng ${t.thang} [${t.tenCung}] ${t.chi}`).join(' · ')}`);
    // đợt 10 — luận lưu tháng: 1 dòng/tháng (chi tiết đầy đủ trong JSON luuNien.luuThangLuan)
    if (thangLuan?.length) {
      L.push('  Luận lưu tháng:');
      for (const t of thangLuan) {
        L.push(
          `    Tháng ${t.thang}: ${t.chi} @ ${t.cungGoc} — ` +
            `${t.saoChinh.map((s) => `${s.ten}${s.doSang ? ` (${s.doSang})` : ''}`).join(', ') || 'vô chính tinh'} — ` +
            `${t.hoaThang.map((h) => `Hóa ${h.loai} = ${h.tenSao}`).join(', ') || '—'}`
        );
      }
    }
    if (luuNgay) {
      const g = luuNgay.gio;
      const kq = luuNhatLuuThoi(luuNgay.chiLuuThang, luuNgay.ngay, g === undefined ? 0 : Math.floor((g + 1) / 2) % 12); // thiếu giờ → iGio 0, chỉ dùng lưu ngày
      L.push(`  Lưu ngày    : ${luuNgay.ngay}/${luuNgay.thang} âm${luuNgay.nhuan ? ` (tháng nhuận${luuNgay.thangHieuDung !== luuNgay.thang ? ` → nửa sau tính là tháng ${luuNgay.thangHieuDung}` : ''})` : ''}${g === undefined ? '' : ` lúc ${String(g).padStart(2, '0')}h`} → lưu ngày tại ${kq.luuNhat}${g === undefined ? '' : ` · lưu giờ tại ${kq.luuThoi}`} — ${g === undefined ? LUU_NHAT_LUU_THOI.luuNhat.cachTinh : kq.cachTinh}`);
    }
    L.push(`  Lưu tinh VN : ${ln.luuTinhViet.map((s) => `${s.ten}@${s.cacChi.join(' ')}`).join(' · ')} (truyền thống Việt: Chương 39, Phong Nguyên; iztro không có)`);
    L.push(`  ${ln.quyUoc}`);
  }
  L.push('');
  L.push('Quy ước:');
  for (const q of lsv.quyUoc) L.push(`  • ${q}`);
  return L.join('\n');
}

/** Đợt 9b — lá số 十八飛星: từng bước dựng số một dòng (moTa), đủ 12 cung theo thứ tự sách, Mệnh/Thân,
 *  đại hạn/tiểu vận và khẩu quyết — port của _in() của oracle */
function formatPhiTinh(pt: LaSoPhiTinh): string {
  const L: string[] = [];
  L.push('═════ LÁ SỐ THẬP BÁT PHI TINH (十八飛星) ═════');
  for (const m of pt.moTa) L.push(`  ${m}`);
  L.push(`  Mệnh ${pt.menh} · Thân ${pt.than} · ${pt.namCanChi} tháng ${pt.thang} ngày ${pt.ngay} giờ ${pt.chiGio} · can năm ${pt.canNhieu} theo sách`);
  for (const c of pt.cung) L.push(`  [${String(c.thuTu).padStart(2)}] ${c.ten} (${c.chi}): ${c.sao.join(', ')}`);
  L.push('');
  L.push(`Đại hạn ${pt.daiHan.nhom} — ${pt.daiHan.moiCung}/cung, sách không ghi tuổi khởi hạn: ${pt.daiHan.thuTu.join(' → ')}`);
  L.push(`Tiểu vận ${pt.tieuVan.nhom} — ${pt.tieuVan.moiCung}/cung: ${pt.tieuVan.thuTu.join(' → ')}`);
  L.push('');
  L.push(`Khẩu quyết: ${pt.khoQuyet.slice(0, 180)}…`);
  return L.join('\n');
}

/** Năm âm lịch (Hoa Giáp) của người sinh — đọc từ ngày âm "d/m/yyyy" mà engine ghi trong chart
 *  (Chart không có trường năm âm riêng; năm âm cần chính xác cho mệnh quẻ vì ranh giới Hoa Giáp khác năm dương) */
function namAmSinhCuaChart(chart: Chart): number {
  const nam = /\/(\d{4})/.exec(chart.input.ngayAm)?.[1];
  if (!nam) throw new Error(`Không đọc được năm âm lịch từ ngày âm "${chart.input.ngayAm}"`);
  return Number(nam);
}

/** Đợt 10 — luận vận tháng của một năm: 12 khối theo 12 tiết, mỗi đoạn một dòng [tone] + bản luật + nguồn */
function formatVanThang(vt: VanThangKetQua): string {
  const L: string[] = [`═════ Luận vận tháng của năm ${vt.nam} (${vt.namCanChi}) ═════`];
  for (const t of vt.thang) {
    L.push('');
    L.push(`Tháng ${t.thang} (${t.canChi}) · từ ${t.tuNgay} (${t.tenTietDau}) đến ${t.denNgay}`);
    for (const d of t.doan) {
      L.push(`  [${d.tone}] ${d.chuDe}`);
      L.push(`    ${d.vanBan}`);
      L.push(`    (${d.ruleId} · ${d.loai} · coThu: ${d.coThu.join(', ') || '—'})`);
    }
  }
  L.push('');
  L.push(`Ghi chú: ${vt.ghiChuTietKhi}`);
  return L.join('\n');
}

/** Đợt 10 — hướng năm: Thái Tuế/Tuế Phá/Tam Sát + 伏兵大禍, 歲德/歲德合, Tài/Hỷ/Phúc thần, Cửu Tinh 9 cung; kèm cá nhân nếu có */
function formatPhongThuy(pt: PhongThuyNamKetQua): string {
  const L: string[] = [`Hướng năm ${pt.nam} (${pt.canChiNam})`];
  L.push(`  Thái Tuế: ${pt.thaiTue.chi} — hướng ${pt.thaiTue.huong}`);
  L.push(`  Tuế Phá : ${pt.tuoiPha.chi} — hướng ${pt.tuoiPha.huong}`);
  L.push(`  Tam Sát : ${pt.tamSat.nhomChi.join(', ')} — hướng ${pt.tamSat.huong} (Kiết Sát ${pt.tamSat.kietSat} · Tai Sát ${pt.tamSat.taiSat} · Tuế Sát ${pt.tamSat.tueSat})`);
  L.push(`  Phục Binh (伏兵) ${pt.phuBinhDaiHoa.phuBinh} · Đại Hòa (大禍) ${pt.phuBinhDaiHoa.daiHoa}`);
  L.push(`  Tuế Đức (歲德) ${pt.tucDuc} · Tuế Đức Hợp (歲德合) ${pt.tucDucHop}`);
  L.push(`  Tài Thần ${pt.thanHuong.taiThan} · Hỷ Thần ${pt.thanHuong.hyThan} · Phúc Thần ${pt.thanHuong.phucThan}`);
  L.push(`Cửu Tinh năm: sao trung cung ${pt.cuuTinh.saoTrungCung} (${pt.cuuTinh.ten} ${pt.cuuTinh.tenSao}, ${pt.cuuTinh.nguHanh})`);
  for (const o of pt.cuuTinh.bang9) L.push(`  ${o.cung}: ${o.sao} ${o.ten} (${o.nguHanh})`);
  if (pt.caNhan) {
    L.push('Cá nhân:');
    L.push(`  Chi năm sinh ${pt.caNhan.chiNamSinh} — ${pt.caNhan.quanHeThaiTue}`);
    const q = pt.caNhan.menhQue;
    if (q) {
      L.push(`  Mệnh quẻ: ${q.que} (${q.tenQueHan}) — ${q.dongTuMenh ? 'Đông tứ mệnh' : 'Tây tứ mệnh'}`);
      L.push(`  Hướng tốt: ${q.huongTot.join(', ')} · Hướng xấu: ${q.huongXau.join(', ')}`);
      if (q.canhBao) L.push(`  ⚠ ${q.canhBao}`);
    }
  }
  return L.join('\n');
}

function main(): void {
  const args = parseArgs(process.argv.slice(2));
  if (args.que) {
    if (args.json) {
      const q = queTheoSo(args.que);
      console.log(JSON.stringify({ que: q, queTu: queTuCua(q), haoTu: haoTuCua(q), thoan: thoanTruyenCua(q), vanNgon: vanNgonCua(q) }, null, 2));
    } else console.log(formatQue(args.que));
    return;
  }
  if (args.truyen) {
    if (args.json) console.log(JSON.stringify(truyenDocLap(args.truyen), null, 2));
    else console.log(formatTruyen(args.truyen));
    return;
  }
  const dt = parseDateTime(args.solar ?? args.lunar!);
  const input: ChartInput = {
    calendar: args.solar ? 'duong' : 'am',
    date: { year: dt.year, month: dt.month, day: dt.day, leap: args.leap },
    hour: dt.hour,
    minute: dt.minute,
    gender: args.gender,
    tz: args.tz,
  };
  if (args.tuVi) {
    const lsv = buildLaSoTuVi(input, { thangNhuan: args.thangNhuan, trietLoKongVong: args.trietLo });
    const ln = args.luuNien ? luuNienTuVi(lsv, args.luuNien, { luuThang: args.luuThang }) : undefined;
    // đợt 10 — luận lưu tháng của năm xem (cùng cách tính lưu tháng --luu-thang): JSON luuNien.luuThangLuan + khối văn bản ngắn;
    // năm xem trước năm sinh không đủ 12 lưu tháng → bỏ khóa (đúng hành vi cũ của --luu-nien)
    const thangLuan = (() => {
      if (!args.luuNien) return undefined;
      try {
        return luanLuuThangTuVi(lsv, args.luuNien, { luuThang: args.luuThang });
      } catch {
        return undefined;
      }
    })();
    const luuNienKq = ln ? { ...ln, ...(thangLuan ? { luuThangLuan: thangLuan } : {}) } : undefined;
    const thangHieuDung = args.luuNgay ? thangLuuCuaNgay(args.luuNien ?? 0, args.luuNgay.thang, args.luuNgay.ngay, args.luuNgay.nhuan === true) : undefined;
    const thangXem = thangHieuDung ? ln?.luuThang[thangHieuDung - 1] : undefined;
    if (args.luuNgay && !thangXem) throw new Error(`Không tính được lưu tháng ${args.luuNgay.thang} của năm ${args.luuNien} (năm xem trước năm sinh nên chưa có tiểu hạn)\n`);
    const luuNgay = args.luuNgay && thangXem ? { ...args.luuNgay, thangHieuDung: thangHieuDung as number, chiLuuThang: thangXem.chi } : undefined;
    // thiếu --luu-gio → chỉ lưu ngày (như BE): không xuất luuThoi
    const luuNgayKq = luuNgay
      ? luuNgay.gio === undefined
        ? { luuNhat: luuNhatLuuThoi(luuNgay.chiLuuThang, luuNgay.ngay, 0).luuNhat, cachTinh: LUU_NHAT_LUU_THOI.luuNhat.cachTinh }
        : (() => {
            const kq = luuNhatLuuThoi(luuNgay.chiLuuThang, luuNgay.ngay, Math.floor((luuNgay.gio as number + 1) / 2) % 12);
            return { luuNhat: kq.luuNhat, luuThoi: kq.luuThoi, cachTinh: kq.cachTinh };
          })()
      : undefined;
    // thiếu --luan-giai-nam → luận lưu niên năm hiện tại (như BE và web);
    // đợt 15 — --bai-luan cần pool lưu niên đủ số năm liên tiếp (hợp đồng của buildBaiLuanTuVi) → cùng một
    // build cho cả hai phần, không tính 2 lần (--luan-giai-nam nếu có là năm ĐẦU của cửa sổ; đợt 15c: số năm
    // của cửa sổ theo --bai-luan-so-nam, mặc định 12)
    const namDauLg = args.luanGiaiNam ?? new Date().getFullYear();
    const soNamLg = args.baiLuanSoNam ?? 12;
    const lg = args.luanGiai || args.baiLuan
      ? buildLuanGiaiTuVi(lsv, args.baiLuan ? [...Array(soNamLg)].map((_, i) => namDauLg + i) : [namDauLg])
      : undefined;
    const bl = args.baiLuan && lg ? buildBaiLuanTuVi(lsv, lg, { luuNienToiDa: soNamLg }) : undefined;
    const pt = args.phiTinh ? buildLaSoPhiTinh(lsv) : undefined;
    if (args.json) {
      // --luan-giai/--bai-luan: { laSo, luanGiaiTuVi, baiLuanTuVi }; khi dùng thêm cờ cũ (--luu-nien/--luu-ngay) thì in kèm kết quả đó
      if (lg) console.log(JSON.stringify({ laSo: lsv, luanGiaiTuVi: lg, ...(bl ? { baiLuanTuVi: bl } : {}), ...(luuNienKq ? { luuNien: luuNienKq } : {}), ...(luuNgay ? { luuNgay: { ...luuNgay, ...luuNgayKq } } : {}), ...(pt ? { phiTinh: pt } : {}) }, null, 2));
      else console.log(JSON.stringify({ laSo: lsv, luuNien: luuNienKq, luuNgay: luuNgay && { ...luuNgay, ...luuNgayKq }, ...(pt ? { phiTinh: pt } : {}) }, null, 2));
    } else {
      console.log(formatTuVi(lsv, ln, luuNgay, thangLuan));
      if (args.luanGiai && lg) console.log(formatLuanGiaiTuVi(lg));
      if (bl) console.log(formatBaiLuanTuVi(bl));
      if (pt) console.log(formatPhiTinh(pt));
    }
    return;
  }
  const chart = buildChart(input);
  if (args.vanNam) {
    const vanNam = buildLuanGiaiVanNam(chart);
    if (args.json) {
      console.log(JSON.stringify({ chart, vanNam }, null, 2));
    } else {
      console.log(formatText(chart, args.luan));
      console.log(formatVanNam(vanNam, args.vanNamNam));
    }
    return;
  }
  // đợt 10 — luận vận tháng của năm xem: 12 tháng theo 12 tiết trên cùng lá Tử Bình (như --van-nam)
  if (args.vanThang) {
    const vanThang = buildLuanVanThang(chart, args.vanThang);
    if (args.json) console.log(JSON.stringify({ chart, vanThang }, null, 2));
    else console.log(formatVanThang(vanThang));
    return;
  }
  // đợt 10 — hướng phong thủy năm (năm HOA GIÁP/âm lịch): bản chung + bản cá nhân (mệnh quẻ theo người nhập, CLI luôn có input)
  if (args.phongThuy) {
    const phongThuy = phongThuyNamCaNhan(args.phongThuy, namAmSinhCuaChart(chart), input.gender === 'nam');
    if (args.json) console.log(JSON.stringify({ chart, phongThuy }, null, 2));
    else console.log(formatPhongThuy(phongThuy));
    return;
  }
  if (args.baocao) {
    const bc = buildBaoCaoNam(chart, args.baocao);
    const L: string[] = [];
    L.push(`═════ KHẢI LUẬN NĂM ${bc.namCanChi} ${bc.nam} ═════`);
    L.push('Ma trận tương tác lưu niên ↔ tứ trụ gốc:');
    for (const t of bc.toHopNam) L.push(`  • ${t.truCung}: ${t.canNhan} | ${t.chiNhan} — ${t.doc}`);
    L.push('');
    L.push('Lực ngũ hành năm:');
    for (const l of bc.lucNguHanh) L.push(`  • ${l.hanh} (×${l.so}): ${l.nhan} — ${l.text}`);
    L.push('');
    L.push('Mười hai tháng (tiết khí):');
    for (const t of bc.thang12) {
      L.push(`  ${t.can} ${t.chi} (${t.batDau}–${t.ketThuc}): ${'★'.repeat(t.sao)} ${t.tenNhan} — ${t.tuongTac.map((x) => x.noiDung).join('; ') || 'vô tương tác'}`);
      L.push(`      → ${t.luuY}`);
    }
    L.push('');
    const tt = bc.thaiTue.saoNam;
    L.push(
      `Thái Tuế lưu niên: tuổi ${bc.thaiTue.chiNamSinh}, năm ${bc.namCanChi} → ${tt ? `${tt.ten} (${tt.tenHan}${tt.tenKhac.length ? ` · tên khác: ${tt.tenKhac.join(', ')}` : ''}) — ${tt.yNghia}` : 'không xác định'}`,
    );
    L.push(`  (vị trí: ${bc.thaiTue.viTri.map((v) => `${v.chi}=${v.ten}`).join(' · ')})`);
    L.push(`Cửa sổ vàng: ${bc.topVuong.map((t) => `${t.can} ${t.chi}`).join(', ')}`);
    L.push(`Vùng đỏ: ${bc.topXau.map((t) => `${t.can} ${t.chi}`).join(', ')}`);
    L.push('');
    L.push(`Quẻ năm: ${bc.que.tenQue} — ${bc.que.dongHao === 6 ? 'thượng' : `${bc.que.dongHao}`} hào động → biến ${bc.que.bienTen}`);
    L.push(`  Thể/Dụng: ${bc.que.the.ten} (${bc.que.the.hanh}) / ${bc.que.dung.ten} (${bc.que.dung.hanh}) — ${bc.que.nhanTheDung}`);
    L.push(`  Thoán truyện: ${bc.que.thoanHan.join('')}`);
    if (bc.que.thoan.some(Boolean)) L.push(`    ⇒ ${bc.que.thoan.filter(Boolean).join(' ')}`);
    L.push(`  ${bc.que.congThuc}`);
    if (args.json) console.log(JSON.stringify({ chart, baoCao: bc }, null, 2));
    else console.log(L.join('\n'));
    return;
  }
  if (args.json) {
    console.log(JSON.stringify(chart, null, 2));
  } else {
    console.log(formatText(chart, args.luan));
  }
}

try {
  main();
} catch (e) {
  console.error(`Lỗi: ${(e as Error).message}`);
  process.exit(1);
}
