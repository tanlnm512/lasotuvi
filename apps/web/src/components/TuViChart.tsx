import { Fragment, useRef, useState } from 'react';
import type { CheDoThangNhuan, KieuLuuThang, LaSoTuVi, LuanGiaiTuVi, LuuNienTuViKetQua, NhomSao, SaoTatCa, TuyChinhTuVi } from '@tu-binh/engine';
import { layLuuNienTuVi, type KetQuaLuuNgay, type LuanHanThamKhaoMuc, type LuuThangLuanMuc, type ThemLuuNgay } from '../api';
// Bảng ngũ hành của sao (data/tu-vi/ngu-hanh-sao.json) — engine chưa re-export `cacHanhCuaSao` qua @tu-binh/engine nên web đọc thẳng JSON
import nguHanhSaoJson from '../../../../packages/engine/data/tu-vi/ngu-hanh-sao.json';

/**
 * Lá số Tử Vi bố trí 4×4 kiểu truyền thống: 12 cung quanh rìa,
 * ô giữa hiển thị thông tin chung (năm, cục, Mệnh/Thân, tứ hóa).
 * Chi bắt đầu từ Tỵ (góc dưới trái, quy ước vẽ truyền thống).
 */
const CHI_VI_TRI: Record<string, [number, number]> = {
  Tỵ: [0, 0], Ngọ: [0, 1], Mùi: [0, 2], Thân: [0, 3],
  Thìn: [1, 0], Tuất: [1, 3],
  Mão: [2, 0], Dậu: [2, 3],
  Dần: [3, 0], Sửu: [3, 1], Tý: [3, 2], Hợi: [3, 3],
};

const NAM_HIEN_TAI = new Date().getFullYear();

/** Các nhóm sao hiển thị trong cung (tứ hóa hiện badge tròn trước tên sao — đợt 14; vòng 12 cung có dòng riêng) */
const NHOM_TRONG_CUNG: Array<{ nhom: NhomSao; nhan: string; cls: string }> = [
  { nhom: 'chính tinh', nhan: '', cls: 'chinh-tinh' },
  { nhom: 'phụ tinh', nhan: 'phụ tinh', cls: 'phu-tinh' },
  { nhom: 'lục sát', nhan: 'lục sát', cls: 'luc-sat' },
  { nhom: 'tạp quỹ', nhan: 'tạp quỹ', cls: 'tap-quy' },
];

// ─── Đợt 14 — trình bày lá số cho người đọc dễ: màu ngũ hành tên sao, badge tứ hóa, ký hiệu độ sáng ───

/** Bảng ngũ hành của sao (ngu-hanh-sao.json, đợt 9); sao có nhiều hành (vd Thiên Đồng Thủy/Kim) dùng hành ĐẦU */
const BANG_NGU_HANH_SAO = (nguHanhSaoJson as { theoSao?: Record<string, { cacHanh?: string[] }> }).theoSao ?? {};
const hanhCuaSao = (ten: string): string | undefined => BANG_NGU_HANH_SAO[ten]?.cacHanh?.[0];

/** Hành → hậu tố class màu (.tv-hanh--* trong styles.css) — TuTru tái dùng cho can/chi/tàng can */
const MA_HANH: Record<string, string> = { Kim: 'kim', Mộc: 'moc', Thủy: 'thuy', Hỏa: 'hoa', Thổ: 'tho' };
export const lopHanh = (hanh?: string): string => (hanh && MA_HANH[hanh] ? `tv-hanh--${MA_HANH[hanh]}` : '');

/** Tứ hóa → badge tròn 1 chữ Hán trước tên sao + class màu; tooltip ghi rõ hóa gì theo can năm */
const BADGE_HOA: Record<string, { lop: string; chu: string }> = {
  Lộc: { lop: 'loc', chu: '禄' },
  Quyền: { lop: 'quyen', chu: '权' },
  Khoa: { lop: 'khoa', chu: '科' },
  Kỵ: { lop: 'ky', chu: '忌' },
};

/** 7 mức độ sáng (do-sang.json muc): ký tự tắt sau tên chính tinh + màu + câu giải nghĩa cho tooltip */
const KY_HIEU_DO_SANG: Record<string, { ky: string; lop: 'tot' | 'giua' | 'ham'; yNghia: string }> = {
  Miếu: { ky: 'M', lop: 'tot', yNghia: 'mức sáng nhất — sao tỏ rõ và phát huy mạnh nhất bản chất (tốt càng tốt, xấu càng dữ)' },
  Vượng: { ky: 'V', lop: 'tot', yNghia: 'mức sáng thứ hai — sao mạnh, phát huy tốt' },
  Đắc: { ky: 'Đ', lop: 'tot', yNghia: 'đắc địa — sao thuận ý, phát huy được tài năng' },
  Lợi: { ky: 'L', lop: 'giua', yNghia: 'còn lợi — sao khá, công năng vừa phải' },
  Bình: { ky: 'P', lop: 'giua', yNghia: 'bình hòa — sao trung bình, không mạnh không yếu' },
  Bất: { ky: 'N', lop: 'giua', yNghia: 'bất đắc địa — sao yếu, phát huy kém' },
  Hãm: { ky: 'H', lop: 'ham', yNghia: 'lạc hãm — mức yếu nhất, sao mất sáng' },
};

/** Anchor không dấu của chi cho điều hướng lá ↔ luận giải (id khối cung trong TuViLuanGiaiView);
 *  Tý và Tỵ bỏ dấu đều thành "Ty" nên Tỵ nhận hậu tố -2 để khỏi trùng id */
const CHI_ANCHOR: Record<string, string> = {
  Tý: 'Ty', Sửu: 'Suu', Dần: 'Dan', Mão: 'Mao', Thìn: 'Thin', Tỵ: 'Ty-2',
  Ngọ: 'Ngo', Mùi: 'Mui', Thân: 'Than', Dậu: 'Dau', Tuất: 'Tuat', Hợi: 'Hoi',
};
export function chiLuanGiaiId(chi: string): string {
  return `lg-cung-${CHI_ANCHOR[chi] ?? chi}`;
}

/** Gờ kết luận từng cung từ luận giải đã nạp: có đoạn 'không khớp' → hung (đỏ), chỉ có 'khớp' → cát (xanh), còn lại trung (xám) */
function gopTrangThaiCung(luanGiaiTuVi: LuanGiaiTuVi | null | undefined): Map<string, 'hung' | 'cat' | 'trung'> {
  const kq = new Map<string, 'hung' | 'cat' | 'trung'>();
  if (!luanGiaiTuVi?.cacCung) return kq;
  for (const c of luanGiaiTuVi.cacCung) {
    const tt = [...c.doan, ...(c.doanDot7 ?? [])].map((d) => d.trangThai);
    kq.set(c.chi, tt.includes('không khớp') ? 'hung' : tt.includes('khớp') ? 'cat' : 'trung');
  }
  return kq;
}

/** Một sao trong cung (đợt 14): tên tô màu theo ngũ hành + badge tứ hóa tròn trước tên +
 *  ký hiệu độ sáng 1 chữ sau tên (CHỈ chính tinh; sao ngoài bảng độ sáng thì không có ký hiệu) */
function SaoTrongCung({ s, canNam, chinhTinh }: { s: SaoTatCa; canNam: string; chinhTinh: boolean }) {
  const hoa = s.hoa ? BADGE_HOA[s.hoa] : undefined;
  const ds = chinhTinh && s.doSang ? KY_HIEU_DO_SANG[s.doSang] : undefined;
  return (
    <span className={`tv-sao${chinhTinh ? ' tv-sao--chinh' : ''} ${lopHanh(hanhCuaSao(s.ten))}`}>
      {hoa && (
        <span className={`tv-hoa tv-hoa--${hoa.lop}`} lang="zh" title={`Hóa ${s.hoa} (${hoa.chu}) theo can năm ${canNam} — ${s.ten}`}>
          {hoa.chu}
        </span>
      )}
      {s.ten}
      {ds && (
        <span className={`tv-dosang tv-dosang--${ds.lop}`} title={`${s.doSang} — ${ds.yNghia} (bảng 7 mức độ sáng 庙旺得利益平陷 của cổ thư)`}>
          {ds.ky}
        </span>
      )}
      {!chinhTinh && s.doSang ? ` · ${s.doSang}` : ''}
    </span>
  );
}

const tenSao = (s: SaoTatCa) => (s.hoa ? `${s.ten} (Hóa ${s.hoa})` : s.ten);
const tenChu = (c: LaSoTuVi['menhChu']) => `${c.ten}${c.viTri.length ? ` (${c.viTri.join(', ')})` : ''}`;
/** Chuỗi sao chính tháng lưu (tên + độ sáng khi có) và tứ hóa của tháng lưu — cho khối "Luận lưu tháng" */
const chuoiSaoChinhThang = (t: LuuThangLuanMuc) => t.saoChinh.map((s) => (s.doSang ? `${s.ten} (${s.doSang})` : s.ten)).join(', ');
const chuoiHoaThang = (t: LuuThangLuanMuc) => t.hoaThang.map((h) => `${h.tenSao} (Hóa ${h.loai})`).join(', ');

/** Nhãn lựa chọn cách tính lưu tháng (流月) — mã kieu phải trùng KieuLuuThang của engine; mô tả lấy từ kết quả BE */
const TEN_LUU_THANG: Array<{ kieu: KieuLuuThang; nhan: string }> = [
  { kieu: 'dau-quan', nhan: 'Đấu quân cổ thư (mặc định)' },
  { kieu: 'tieu-han-nguoc', nhan: 'Chương 9 cách 1 — từ tiểu hạn, nghịch' },
  { kieu: 'tieu-han-thuan', nhan: 'Chương 9 cách 2 — từ tiểu hạn, thuận' },
  { kieu: 'tieu-han', nhan: 'Chương 9 cách 3 — tiểu hạn là tháng Giêng' },
];
const TEN_THANG = ['Giêng', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', 'Chạp'];

export function TuViChart({
  lsv,
  onDoiTuyChinh,
  luanGiaiTuVi,
  coLuanGiai,
}: {
  lsv: LaSoTuVi;
  onDoiTuyChinh?: (tc: TuyChinhTuVi) => Promise<void>;
  /** Luận giải Tử Vi đã nạp (đợt 14 — App truyền); có thì viền trái cung tô theo kết luận khớp/hung của cung đó */
  luanGiaiTuVi?: LuanGiaiTuVi | null;
  /** Trang có phần luận giải Tử Vi (App truyền khi luanGiai đã nạp) → hiện nút 📖 điều hướng tới luận giải cung */
  coLuanGiai?: boolean;
}) {
  // tùy chọn đã dùng để lập lá số này (BE echo lại trong input)
  const tuyChinh: TuyChinhTuVi = (lsv.input as LaSoTuVi['input'] & { tuyChinh?: TuyChinhTuVi }).tuyChinh ?? {};
  const cungTheoChi = new Map(lsv.cung12.map((c) => [c.chi, c]));
  const canNam = lsv.namCanChi.split(' ')[0]; // can năm — dùng cho tooltip badge tứ hóa
  const gocCung = gopTrangThaiCung(luanGiaiTuVi); // rỗng khi chưa truyền luanGiaiTuVi → cung không có gờ màu
  const boHienLuong = useRef<number | undefined>(undefined); // setTimeout gỡ class highlight 2 giây

  /** Nút 📖 trên cung → mở khối luận giải của cung đó, cuộn tới + tô sáng 2 giây (đợt 14) */
  function moLuanGiaiCung(chi: string) {
    const el = document.getElementById(chiLuanGiaiId(chi));
    if (!el) return; // luận giải chưa nạp hoặc lỗi → không cuộn
    if (el instanceof HTMLDetailsElement && !el.open) el.open = true;
    el.classList.remove('lg-highlight');
    void el.offsetWidth; // ép reflow để chạy lại animation nếu bấm liên tiếp
    el.classList.add('lg-highlight');
    el.scrollIntoView({ behavior: 'smooth', block: 'start' });
    if (boHienLuong.current !== undefined) window.clearTimeout(boHienLuong.current);
    boHienLuong.current = window.setTimeout(() => el.classList.remove('lg-highlight'), 2000);
  }
  // Mệnh chủ có 2 cách tra (chi năm sinh theo Toàn Tập QNB ↔ chi cung Mệnh theo cổ thư Toàn Thư); lá số mang cả hai
  const [menhChuTheo, setMenhChuTheo] = useState<'macDinh' | 'khac'>('macDinh');
  const menhChuHien = menhChuTheo === 'macDinh' || !lsv.menhChu.phuongAnKhac ? lsv.menhChu : { ...lsv.menhChu, ...lsv.menhChu.phuongAnKhac, viTri: lsv.viTriSaoTatCa[lsv.menhChu.phuongAnKhac.ten] ?? [] };
  const [hienTapQuy, setHienTapQuy] = useState(true);
  const [hienVong, setHienVong] = useState(true);
  const [namLuuNien, setNamLuuNien] = useState(NAM_HIEN_TAI);
  const [luuThangKieu, setLuuThangKieu] = useState<KieuLuuThang>('dau-quan');
  const [thangChon, setThangChon] = useState(1);
  const [luuNien, setLuuNien] = useState<LuuNienTuViKetQua | null>(null);
  // lưu ngày / lưu giờ (流日/流时): nhập ngày âm (1–30) và giờ (0–23, tùy chọn) của tháng lưu đang chọn
  const [ngayAmChon, setNgayAmChon] = useState('');
  const [gioChon, setGioChon] = useState('');
  const [nhuanChon, setNhuanChon] = useState(false); // ngày cần xem thuộc tháng nhuận của năm lưu niên
  const [luuNgay, setLuuNgay] = useState<KetQuaLuuNgay | null>(null);
  const [luuThangLuan, setLuuThangLuan] = useState<LuuThangLuanMuc[] | null>(null);
  // Luận hạn tham khảo (đợt 11 — 《全書》卷三): BE chưa có khóa `luanHanThamKhao` thì null → khối tự ẩn
  const [luanHanThamKhao, setLuanHanThamKhao] = useState<LuanHanThamKhaoMuc[] | null>(null);
  const [dangTai, setDangTai] = useState(false);
  const [loi, setLoi] = useState('');
  const maYeuCau = useRef(0); // bỏ kết quả của yêu cầu cũ khi người dùng đổi số nhanh

  // tên kèm tên khác để đối chiếu với vòng Thái Tuế của báo cáo Tử Bình (vd Thiếu Dương = Thái Dương)
  const thaiTueTheoChi = new Map((luuNien?.thaiTue ?? []).map((s) => [s.chi, s.tenKhac.length ? `${s.ten} (tức ${s.tenKhac.join(', ')})` : s.ten]));
  const luuCungTheoChi = new Map((luuNien?.cacCung ?? []).map((c) => [c.chi, c.tenCungLuuNien]));
  const luuDieuTheoChi = new Map<string, string[]>();
  for (const s of luuNien?.luuDieu ?? []) luuDieuTheoChi.set(s.chi, [...(luuDieuTheoChi.get(s.chi) ?? []), s.ten]);
  const luuTinhTheoChi = new Map<string, string[]>();
  for (const s of luuNien?.luuTinhViet ?? []) for (const chi of s.cacChi) luuTinhTheoChi.set(chi, [...(luuTinhTheoChi.get(chi) ?? []), s.ten]);
  const thangHien = luuNien?.luuThang.find((t) => t.thang === thangChon);
  const tenCungTai = (chi: string) => cungTheoChi.get(chi)?.tenCung ?? ''; // tên cung bản mệnh đứng tại chi

  /** Dữ kiện lưu ngày/giờ hợp lệ từ ô nhập (tháng = tháng lưu đang chọn); undefined nếu chưa nhập ngày */
  function themHienTai(thang = thangChon, ngay = ngayAmChon, gio = gioChon, nhuan = nhuanChon): ThemLuuNgay | undefined {
    const n = Number(ngay);
    if (ngay === '' || !Number.isInteger(n) || n < 1 || n > 30) return undefined;
    const g = gio === '' ? undefined : Number(gio);
    return { ngayAm: n, thangAm: thang, ...(nhuan ? { nhuan: true } : {}), ...(g === undefined ? {} : { gio: g }) };
  }

  async function tai(tc: TuyChinhTuVi, them?: ThemLuuNgay) {
    const ma = ++maYeuCau.current;
    setDangTai(true);
    setLoi('');
    try {
      const kq = await layLuuNienTuVi(lsv.input, namLuuNien, tc, them);
      if (ma !== maYeuCau.current) return; // đã có yêu cầu mới hơn
      setLuuNien(kq.luuNien);
      setLuuNgay(kq.luuNgay ?? null);
      setLuuThangLuan(kq.luuThangLuan ?? null);
      setLuanHanThamKhao(kq.luanHanThamKhao ?? null);
    } catch (e) {
      if (ma !== maYeuCau.current) return;
      setLuuNien(null);
      setLuuNgay(null);
      setLuuThangLuan(null);
      setLuanHanThamKhao(null);
      setLoi((e as Error).message);
    } finally {
      if (ma === maYeuCau.current) setDangTai(false);
    }
  }

  /** Đổi tháng lưu / ngày / giờ / tháng nhuận → tính lại lưu ngày+giờ ngay (chỉ khi đã có ngày hợp lệ) */
  function doiNgayGio(thang: number, ngay: string, gio: string, nhuan: boolean) {
    setThangChon(thang);
    setNgayAmChon(ngay);
    setGioChon(gio);
    setNhuanChon(nhuan);
    const them = themHienTai(thang, ngay, gio, nhuan);
    if (them) void tai({ ...tuyChinh, luuThang: luuThangKieu }, them);
    else setLuuNgay(null);
  }

  function xemLuuNien() {
    void tai({ ...tuyChinh, luuThang: luuThangKieu }, themHienTai());
  }

  return (
    <section className="card">
      <h2>Lá số Tử Vi Đẩu Số</h2>
      <div className="tv-info">
        <span>Năm: <strong>{lsv.namCanChi}</strong></span>
        <span>Cục: <strong>{lsv.cuc.ten} ({lsv.cuc.so})</strong> — nạp âm {lsv.cuc.tuNaAm}</span>
        <span>Mệnh: <strong>{lsv.menhCung.can} {lsv.menhCung.chi}</strong></span>
        <span>
          Mệnh chủ: <strong>{tenChu(menhChuHien)}</strong> <em>(theo {menhChuHien.theo})</em>
          {lsv.menhChu.phuongAnKhac && (
            <select className="tv-chon-menh-chu" value={menhChuTheo} onChange={(e) => setMenhChuTheo(e.target.value as 'macDinh' | 'khac')} title="Hai cách tra Mệnh chủ: chi năm sinh (Toàn Tập QNB, truyền thống Việt) hoặc chi cung Mệnh (cổ thư Toàn Thư)">
              <option value="macDinh">chi năm sinh — {lsv.menhChu.theo === 'chi năm sinh' ? lsv.menhChu.ten : lsv.menhChu.phuongAnKhac.ten}</option>
              <option value="khac">chi cung Mệnh — {lsv.menhChu.theo === 'chi cung Mệnh' ? lsv.menhChu.ten : lsv.menhChu.phuongAnKhac.ten}</option>
            </select>
          )}
        </span>
        <span>Thân chủ: <strong title="「子午人火玲星」: cổ thư ghi Hỏa Linh cho tuổi Tý/Ngọ">{tenChu(lsv.thanChu)}</strong> (theo chi năm sinh)</span>
        <span>Thân cư: <strong>{lsv.thanCung.chi}</strong></span>
        <span>Hướng đại hạn: <strong>{lsv.huongDaiHan}</strong></span>
      </div>

      <div className="tv-ctrl">
        <label><input type="checkbox" checked={hienTapQuy} onChange={(e) => setHienTapQuy(e.target.checked)} /> Tạp quỹ</label>
        <label><input type="checkbox" checked={hienVong} onChange={(e) => setHienVong(e.target.checked)} /> 4 vòng 12 cung</label>
        {onDoiTuyChinh && (
          <label title="截路空亡 cổ thư (《紫微斗數全書》卷二 安截路空亡诀: 甲己申酉宫…) an theo can năm. Mặc định tắt vì engine đã an Triệt Không theo tháng (Bài 15).">
            <input type="checkbox" className="tv-chon-triet-lo" checked={!!tuyChinh.trietLoKongVong} onChange={(e) => void onDoiTuyChinh({ ...tuyChinh, trietLoKongVong: e.target.checked })} /> Triệt Lộ + Không Vong (cổ thư)
          </label>
        )}
        {onDoiTuyChinh && lsv.thangNhuan.laThangNhuan && (
          <label className="tv-thang-nhuan" title="Người sinh tháng nhuận: 3 quy ước, mỗi cách đều có dẫn nguồn (ghi ở phần quy ước dưới lá số). Mặc định: tháng nhuận n tính như tháng n.">
            Tháng nhuận{' '}
            <select className="tv-chon-thang-nhuan" value={tuyChinh.thangNhuan ?? lsv.thangNhuan.cheDo} onChange={(e) => void onDoiTuyChinh({ ...tuyChinh, thangNhuan: e.target.value as CheDoThangNhuan })}>
              {lsv.thangNhuan.cacCheDo.map((c) => (
                <option key={c.kieu} value={c.kieu}>{c.ten}</option>
              ))}
            </select>
          </label>
        )}
        <label>
          Lưu niên năm{' '}
          <input type="number" min={1900} max={2100} value={namLuuNien} onChange={(e) => setNamLuuNien(Number(e.target.value))} />
        </label>
        <label title="Cách tính lưu tháng (流月): cổ thư 安斗君诀 (trùng Bài 15, iztro) hoặc 3 cách khởi tháng Giêng từ cung tiểu hạn của Chương 9">
          Lưu tháng{' '}
          <select className="tv-chon-luu-thang" value={luuThangKieu} onChange={(e) => setLuuThangKieu(e.target.value as KieuLuuThang)}>
            {TEN_LUU_THANG.map((o) => (
              <option key={o.kieu} value={o.kieu}>{o.nhan}</option>
            ))}
          </select>
        </label>
        <button type="button" onClick={xemLuuNien} disabled={dangTai}>{dangTai ? 'Đang tính…' : 'Xem lưu niên'}</button>
        {loi && <span className="tv-loi">⚠ {loi}</span>}
      </div>
      {luuNien && (
        <p className="tv-luu-nien">
          Lưu niên <strong>{luuNien.nam} ({luuNien.namCanChi})</strong> — {luuNien.tuoiMu} tuổi mụ · Lưu Mệnh tại{' '}
          <strong>{luuNien.luuMenhChi}</strong>
          {luuNien.daiHan ? ` · nằm trong đại hạn ${luuNien.daiHan.tenCung} (${luuNien.daiHan.chiCung})` : ' · ngoài đại hạn'} · vòng Thái Tuế của năm ghi ở từng cung
        </p>
      )}
      {luuNien && (
        <p className="tv-luu-nien tv-luu-nien-them">
          {luuNien.tieuHan ? (
            <>Tiểu hạn: <strong>{luuNien.tieuHan.tuoiMu} tuổi mụ</strong> tại [<strong>{luuNien.tieuHan.tenCung}</strong>] {luuNien.tieuHan.chi}
              <span className="tv-giai-thich"> ({luuNien.tieuHan.cachTinh})</span>. </>
          ) : 'Không có tiểu hạn (năm xem trước năm sinh). '}
          {luuNien.luuDaiHan ? (
            <>Lưu đại hạn <span lang="zh">流年大限</span>: năm thứ <strong>{luuNien.luuDaiHan.namThu}</strong> của đại hạn [{luuNien.luuDaiHan.goc.tenCung}] {luuNien.luuDaiHan.goc.chi} ({luuNien.luuDaiHan.goc.tuoiBatDau}–{luuNien.luuDaiHan.goc.tuoiKetThuc} tuổi) → tại [<strong>{luuNien.luuDaiHan.tenCung}</strong>] <strong>{luuNien.luuDaiHan.chi}</strong>
              <span className="tv-giai-thich" title={luuNien.luuDaiHan.cachTinh}> (truyền thống Việt — Tử Vi Đẩu Số Tân Biên; iztro không có)</span>. </>
          ) : 'Không có lưu đại hạn (ngoài đại hạn). '}
          Lưu diệu của năm: {luuNien.luuDieu.map((s) => <span key={s.ten} className="tv-luu-dieu">{s.ten} <span lang="zh">{s.tenHan ?? ''}</span> {s.chi}</span>)}
          <span className="tv-giai-thich"> · lưu tứ hóa (can {luuNien.namCanChi.split(' ')[0]}): {Object.entries(luuNien.luuTuHoa).map(([sao, loai]) => `Hóa ${loai} ${sao}`).join(', ')}</span>
        </p>
      )}
      {luuNien && (
        <p className="tv-luu-nien tv-luu-nien-them">
          Đấu quân <span lang="zh">斗君</span> (tháng Giêng) tại [<strong>{luuNien.dauQuan?.tenCung}</strong>] <strong>{luuNien.dauQuan?.chi}</strong>
          <span className="tv-giai-thich"> — {luuNien.dauQuan?.cachTinh}</span> · xem{' '}
          <select className="tv-chon-thang" value={thangChon} onChange={(e) => doiNgayGio(Number(e.target.value), ngayAmChon, gioChon, nhuanChon)} title="Lưu tháng hạn: 12 tháng của năm lưu niên, mỗi tháng một cung đi thuận từ Đấu quân">
            {TEN_THANG.map((t, i) => (
              <option key={i + 1} value={i + 1}>tháng {t}</option>
            ))}
          </select>{' '}
          tại [<strong>{thangHien?.tenCung}</strong>] <strong>{thangHien?.chi}</strong> — 12 tháng đi thuận, mỗi cung một tháng.
          <br />
          Lưu ngày <span lang="zh">流日</span> / lưu giờ <span lang="zh">流时</span>:{' '}
          <label className="tv-luu-ngay-nhap">ngày âm{' '}
            <input type="number" className="tv-ngay-am" min={1} max={30} value={ngayAmChon} placeholder="1–30" onChange={(e) => doiNgayGio(thangChon, e.target.value, gioChon, nhuanChon)} />
          </label>{' '}
          <label className="tv-luu-ngay-nhap">giờ{' '}
            <input type="number" className="tv-gio" min={0} max={23} value={gioChon} placeholder="0–23" onChange={(e) => doiNgayGio(thangChon, ngayAmChon, e.target.value, nhuanChon)} />
          </label>{' '}
          <label className="tv-luu-ngay-nhap" title="Ngày thuộc tháng nhuận của năm lưu niên: nửa đầu (mùng 1–15) về tháng đó, từ 16 tính là tháng sau (《紫微斗数精成》). Nếu năm đó không có tháng nhuận này, máy chủ báo lỗi.">
            <input type="checkbox" className="tv-luu-ngay-nhuan" checked={nhuanChon} onChange={(e) => doiNgayGio(thangChon, ngayAmChon, gioChon, e.target.checked)} /> tháng nhuận
          </label>
          <span className="tv-giai-thich"> — cung lưu tháng kể mùng 1, thuận mỗi cung 1 ngày; cung lưu ngày kể giờ Tý, thuận mỗi cung 1 giờ (hocvienlyso Chương 10; 《紫微斗数精成》; lichngaytot.com — nguồn không cho thí dụ kiểm riêng)</span>
          {luuNgay && (
            <>
              {' '}→ {luuNgay.ngayAm}/{luuNgay.thangAm} âm{luuNgay.nhuan ? ` (tháng nhuận${luuNgay.thangHieuDung !== luuNgay.thangAm ? ` → nửa sau tính là tháng ${luuNgay.thangHieuDung}` : ''})` : ''}: lưu ngày tại [<strong>{tenCungTai(luuNgay.luuNhat)}</strong>] <strong>{luuNgay.luuNhat}</strong>
              {luuNgay.luuThoi && <> · {luuNgay.gio}h: lưu giờ tại [<strong>{tenCungTai(luuNgay.luuThoi)}</strong>] <strong>{luuNgay.luuThoi}</strong></>}
            </>
          )}
          <br />
          Lưu tinh (truyền thống Việt): {luuNien.luuTinhViet.map((s) => (
            <span key={s.ten} className="tv-luu-dieu tv-luu-tinh-viet" title={s.cachTinh}>{s.ten} <span lang="zh">{s.tenHan ?? ''}</span> {s.cacChi.join(' ')}</span>
          ))}
          <span className="tv-giai-thich"> — Chương 39, Phong Nguyên; iztro không có</span>
        </p>
      )}
      {luuNien && luuThangLuan && luuThangLuan.length > 0 && (
        <div className="tvl-muc tv-luu-thang-luan">
          <div className="tvl-tieu-muc">Luận lưu tháng — năm {luuNien.nam} ({luuNien.namCanChi})</div>
          {luuThangLuan.map((t) => (
            <div key={t.thang} className="tvl-dau" title={`Trụ tháng: ${t.canThang} ${t.chi}`}>
              <span className="tvl-han-so">T{t.thang}</span>
              <span>
                · <strong>{t.chi}</strong> @ {t.cungGoc} — {chuoiSaoChinhThang(t) || '—'} —{' '}
                <span className="tvl-sao">{chuoiHoaThang(t) || '—'}</span>
              </span>
            </div>
          ))}
          {luuThangLuan.some((t) => (t.thamKhao?.length ?? 0) > 0) && (
            <details className="vn-nguon">
              <summary>
                Tham khảo cổ thư ({luuThangLuan.reduce((s, t) => s + (t.thamKhao?.length ?? 0), 0)} đoạn)
              </summary>
              {luuThangLuan.flatMap((t) =>
                (t.thamKhao ?? []).map((tk, i) => (
                  <div key={`${t.thang}-${tk.id}-${i}`} className="vn-doan">
                    <h4>
                      T{t.thang} · {t.chi} — {tk.chuDe}
                    </h4>
                    <p>{tk.vanBan}</p>
                  </div>
                )),
              )}
            </details>
          )}
        </div>
      )}

      {luanHanThamKhao && luanHanThamKhao.length > 0 && (
        <details className="tvl-muc tv-luan-han-tham-khao">
          <summary>Luận hạn — tham khảo (《全書》卷三) ({luanHanThamKhao.length} đoạn)</summary>
          {luanHanThamKhao.map((m, i) => (
            <div key={m.id ?? `lh-${i}`} className="vn-doan">
              <div className="tvl-dau">
                {/* đợt 11 — chỉ tô màu cát/hung; đoạn TRUNG không tô màu */}
                {m.tone === 'cat' && <span className="vn-the vn-the--cat">cát</span>}
                {m.tone === 'hung' && <span className="vn-the vn-the--hung">hung</span>}
                {m.tone !== 'cat' && m.tone !== 'hung' && <span className="muted">trung</span>}
                {m.chuong && <span className="tvl-sao">{m.chuong}</span>}
              </div>
              {m.dich && <p>{m.dich}</p>}
              {m.chuHan && (
                <p lang="zh" className="tvl-sao">
                  {m.chuHan}
                </p>
              )}
            </div>
          ))}
        </details>
      )}

      <div className="tv-grid">
        {Array.from({ length: 4 }, (_, r) =>
          Array.from({ length: 4 }, (_, c) => {
            if (r >= 1 && r <= 2 && c >= 1 && c <= 2) {
              // ô trung tâm 2×2
              return c === 1 && r === 1 ? (
                <div key={`${r}-${c}`} className="tv-center tv-center-top">
                  <div>Ngày dương: {lsv.input.ngayDuong.slice(0, 10)}</div>
                  <div>Ngày âm: {lsv.input.ngayAm}</div>
                </div>
              ) : c === 1 && r === 2 ? (
                <div key={`${r}-${c}`} className="tv-center">
                  <div>Mệnh: {lsv.menhCung.can} {lsv.menhCung.chi}</div>
                  <div>Thân cư: {lsv.thanCung.chi}</div>
                </div>
              ) : c === 2 && r === 1 ? (
                <div key={`${r}-${c}`} className="tv-center">
                  <div className="tv-tuhoa">Tứ hóa (can năm):</div>
                  {Object.entries(lsv.tuHoa).map(([sao, loai]) => (
                    <div key={sao} className="tv-tuhoa-dong">Hóa {loai}: {sao} @ {lsv.viTriSaoTatCa[sao]?.join('/') ?? '?'}</div>
                  ))}
                </div>
              ) : (
                <div key={`${r}-${c}`} className="tv-center">
                  <div>{lsv.amDuong}</div>
                  <div>{lsv.thangNhuan.laThangNhuan ? `Tháng nhuận ${lsv.thangNhuan.thangAm}` : `Tháng ${lsv.thangNhuan.thangAm}`} âm lịch</div>
                </div>
              );
            }
            const chi = Object.keys(CHI_VI_TRI).find((k) => {
              const [rr, cc] = CHI_VI_TRI[k];
              return rr === r && cc === c;
            })!;
            const cung = cungTheoChi.get(chi)!;
            const laLuuMenh = luuNien?.luuMenhChi === chi;
            // Đợt 14 — gờ kết luận (chỉ khi luanGiaiTuVi đã nạp): hung đỏ / cát xanh / trung hoặc không có đoạn → xám
            const goc = luanGiaiTuVi ? gocCung.get(chi) ?? 'trung' : undefined;
            return (
              <div key={chi} className={`tv-cung ${cung.cuThan ? 'cu-than' : ''} ${cung.tenCung === 'Mệnh' ? 'cung-menh' : ''} ${laLuuMenh ? 'luu-menh' : ''} ${luuNien?.tieuHan?.chi === chi ? 'tieu-han' : ''} ${thangHien?.chi === chi ? 'luu-thang' : ''} ${luuNien?.luuDaiHan?.chi === chi ? 'luu-dai-han' : ''} ${luuNgay?.luuNhat === chi ? 'luu-ngay' : ''} ${luuNgay?.luuThoi === chi ? 'luu-gio' : ''} ${goc ? `tv-cung--${goc}` : ''}`}>
                <div className="tv-cung-head">
                  <span className="tv-cung-ten">
                    {cung.tenCung}
                    {coLuanGiai && (
                      <button
                        type="button"
                        className="tv-link-lg"
                        aria-label={`Xem luận giải cung ${cung.tenCung} (${cung.chi})`}
                        title={`Xem luận giải cung ${cung.tenCung} ở khối "Luận giải Tử Vi Đẩu Số" bên dưới`}
                        onClick={() => moLuanGiaiCung(chi)}
                      >
                        📖
                      </button>
                    )}
                  </span>
                  <span className="tv-cung-chi">{cung.can} {cung.chi}</span>
                </div>
                {luuCungTheoChi.has(chi) && <div className="tv-luu-cung">{luuCungTheoChi.get(chi)}</div>}
                <div className="tv-cung-sao">
                  {cung.sao.length > 0 ? (
                    NHOM_TRONG_CUNG.filter((n) => n.nhom === 'chính tinh').map((n) => (
                      <div key={n.nhom} className={`tv-nhom ${n.cls}`}>
                        {cung.saoTatCa.filter((s) => s.nhom === n.nhom).map((s, i) => (
                          <Fragment key={s.ten}>
                            {i > 0 && ', '}
                            <SaoTrongCung s={s} canNam={canNam} chinhTinh />
                          </Fragment>
                        ))}
                      </div>
                    ))
                  ) : (
                    <em className="tv-vo-tinh">vô chính tinh</em>
                  )}
                  {NHOM_TRONG_CUNG.filter((n) => n.nhom !== 'chính tinh' && n.nhom !== 'tạp quỹ').map((n) => {
                    const ds = cung.saoTatCa.filter((s) => s.nhom === n.nhom);
                    return ds.length ? (
                      <div key={n.nhom} className={`tv-nhom ${n.cls}`}>
                        <span className="tv-nhom-nhan">{n.nhan}:</span>{' '}
                        {ds.map((s, i) => (
                          <Fragment key={s.ten}>
                            {i > 0 && ', '}
                            <SaoTrongCung s={s} canNam={canNam} chinhTinh={false} />
                          </Fragment>
                        ))}
                      </div>
                    ) : null;
                  })}
                  {hienTapQuy && cung.saoTatCa.some((s) => s.nhom === 'tạp quỹ') && (
                    <div className="tv-nhom tap-quy">
                      <span className="tv-nhom-nhan">tạp quỹ:</span> {cung.saoTatCa.filter((s) => s.nhom === 'tạp quỹ').map(tenSao).join(', ')}
                    </div>
                  )}
                </div>
                {hienVong && (
                  <div className="tv-vong">
                    TS {cung.vong.truongSinh} · BS {cung.vong.bacSi} · TT {cung.vong.thaiTue} · Tướng {cung.vong.tuongTinh}
                  </div>
                )}
                {thaiTueTheoChi.has(chi) && <div className="tv-thai-tue-nam">Thái Tuế {luuNien!.nam}: {thaiTueTheoChi.get(chi)}</div>}
                {luuDieuTheoChi.has(chi) && <div className="tv-luu-dieu-nam">Lưu diệu: {luuDieuTheoChi.get(chi)!.join(', ')}</div>}
                {luuTinhTheoChi.has(chi) && <div className="tv-luu-dieu-nam tv-luu-tinh-nam">Lưu tinh: {luuTinhTheoChi.get(chi)!.join(', ')}</div>}
                {thangHien?.chi === chi && <div className="tv-luu-thang-tag">Lưu tháng {TEN_THANG[thangChon - 1]}</div>}
                {luuNien?.tieuHan?.chi === chi && <div className="tv-tieu-han-tag">Tiểu hạn {luuNien.tuoiMu} tuổi</div>}
                {luuNien?.luuDaiHan?.chi === chi && <div className="tv-luu-dai-han-tag" title={luuNien.luuDaiHan.cachTinh}>Lưu đại hạn {luuNien.tuoiMu} tuổi</div>}
                {luuNgay?.luuNhat === chi && <div className="tv-luu-ngay-tag" title={luuNgay.cachTinh}>Lưu ngày {luuNgay.ngayAm}/{luuNgay.thangAm}</div>}
                {luuNgay?.luuThoi === chi && <div className="tv-luu-gio-tag" title={luuNgay.cachTinh}>Lưu giờ {luuNgay.gio}h</div>}
                <div className="tv-han">Hạn {cung.daiHan.tuoiBatDau}–{cung.daiHan.tuoiKetThuc} tuổi</div>
                {cung.cuThan && <div className="tv-than-tag"> cư Thân</div>}
              </div>
            );
          })
        )}
      </div>
      <div className="tv-quy-uoc">
        {lsv.quyUoc.map((q, i) => (
          <div key={i}>• {q}</div>
        ))}
        <div>• {lsv.quyUocThangNhuan}</div>
      </div>
    </section>
  );
}
