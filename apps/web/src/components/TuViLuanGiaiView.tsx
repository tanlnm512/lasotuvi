import { useState } from 'react';
import type { ReactElement } from 'react';
import type {
  DoanTuVi,
  LuanGiaiCungTuVi,
  LuanGiaiHanTuVi,
  LuanGiaiNamTuVi,
  LuanGiaiTuVi,
  LuanDot7TuVi,
  SaoOLuanGiai,
  ThamKhaoSaoTuVi,
  TrangThaiLuanTuVi,
} from '@tu-binh/engine';
import type { GiaoKhoaTuVi } from '../api';
import { chiLuanGiaiId } from './TuViChart'; // đợt 14 — anchor điều hướng lá ↔ luận giải (cùng quy ước với nút 📖 trên lá)

/** Chip của một sao trong luận giải: tên + độ sáng + hóa (độ sáng/hóa chỉ hiện khi bảng cổ thư có) */
function ChipSao({ s }: { s: SaoOLuanGiai }): ReactElement {
  return (
    <span className="vn-chip" title={s.tenHan ?? s.ten}>
      {s.ten}
      {s.doSang ? ` · ${s.doSang}` : ''}
      {s.hoa ? ` (Hóa ${s.hoa})` : ''}
    </span>
  );
}

/** Thẻ kết quả đối chiếu của engine (đợt 7): khớp = cát, không khớp = hung, không dò = trung tính */
function TheTrangThai({ tt }: { tt: TrangThaiLuanTuVi }): ReactElement {
  const lop = tt === 'khớp' ? 'vn-the--cat' : tt === 'không khớp' ? 'vn-the--hung' : 'vn-the--trung';
  return <span className={`vn-the ${lop}`}>{tt}</span>;
}

/** Một đoạn luận giải: chủ đề + bản dịch tham khảo; nhóm C kèm đối chiếu vế điều kiện, mở ra thấy nguyên văn Hán;
 *  đợt 8: câu khớp của bảng luật hiển thị thêm kết luận (chữ Hán của câu), biến thể (✓/✗/·) và ghi chú */
function DoanLuan({ d }: { d: DoanTuVi }): ReactElement {
  return (
    <div className="vn-doan">
      <h4>{d.chuDe}</h4>
      <p className="tvl-van-ban">{d.vanBan}</p>
      <div className="tvl-the-nhom">
        <span className="vn-the vn-the--trung">cổ thư · dịch tham khảo</span>
        {d.trangThai && <TheTrangThai tt={d.trangThai} />}
      </div>
      {d.dieuKien && d.dieuKien.length > 0 && (
        <div className="tvl-dieu-kien-khung">
          <div className="tvl-dieu-kien-tieu-de">Đối chiếu vế điều kiện (tự động)</div>
          <ul className="tvl-dieu-kien">
            {d.dieuKien.map((dk, i) => (
              <li key={i}>{dk}</li>
            ))}
          </ul>
        </div>
      )}
      {d.ketLuan && <p className="tvl-ket-luan">Kết luận (phần chữ Hán của câu): {d.ketLuan}</p>}
      {d.bienThe && d.bienThe.length > 0 && (
        <ul className="tvl-bien-the">
          {d.bienThe.map((bt, i) => (
            <li key={i} className={bt.dung === true ? 'tvl-bien-the--dung' : bt.dung === false ? 'tvl-bien-the--sai' : 'tvl-bien-the--khong'}>
              <span className="tvl-bien-the-dau">{bt.dung === true ? '✓' : bt.dung === false ? '✗' : '·'}</span>
              {bt.moTa}
              {bt.ketQua.length > 0 && <span className="tvl-bien-the-kq"> — {bt.ketQua.join(' · ')}</span>}
            </li>
          ))}
        </ul>
      )}
      {d.ghiChu && <p className="tvl-ghi-chu">ghi chú: {d.ghiChu}</p>}
      <details className="vn-nguon">
        <summary>Nguyên văn</summary>
        <blockquote>
          <p lang="zh">{d.trich}</p>
          <div className="vn-nguon-lead">
            {d.nguon} · dòng {d.dong}
          </div>
        </blockquote>
      </details>
    </div>
  );
}

/** Dòng sao dạng chữ trong header cung (muted, chỉ hiện khi cung có sao) */
function SaoDong({ sao }: { sao: SaoOLuanGiai[] }): ReactElement | null {
  if (sao.length === 0) return null;
  return <span className="tvl-sao">{sao.map((s) => s.ten).join(' · ')}</span>;
}

/** Khối giáo khoa của một cung (đợt 11) — <details> MẶC ĐỊNH ĐÓNG, chỉ hiện khi BE trả `giaoKhoa` cho cung này:
 *  bên trong danh sách ý nghĩa + nguyên tắc hai (+ dịch tham khảo nếu có); thiếu mọi dữ liệu thì ẩn cả khối */
function GiaoKhoaCungKhoc({
  tenCung,
  chi,
  giaoKhoa,
}: {
  tenCung: string;
  chi: string;
  giaoKhoa?: GiaoKhoaTuVi | null;
}): ReactElement | null {
  // Khóa của record do BE đặt: dò tên cung trước, thiếu thì dò theo chi — không có dữ liệu nào thì ẩn
  const g = giaoKhoa?.[tenCung] ?? giaoKhoa?.[chi] ?? null;
  const yNghia = Array.isArray(g?.yNghia) ? g.yNghia : [];
  const nguyenTacHai = Array.isArray(g?.nguyenTacHai) ? g.nguyenTacHai : [];
  const dich = Array.isArray(g?.dich) ? g.dich : [];
  if (yNghia.length === 0 && nguyenTacHai.length === 0 && dich.length === 0) return null;
  return (
    <details className="tvl-muc tvl-giao-khoa">
      <summary>Ý nghĩa cung {tenCung} — giáo khoa</summary>
      {yNghia.length > 0 && (
        <>
          <div className="tvl-tieu-muc">Ý nghĩa ({yNghia.length})</div>
          <ul className="tvl-dieu-kien">
            {yNghia.map((y, i) => (
              <li key={i}>{y}</li>
            ))}
          </ul>
        </>
      )}
      {nguyenTacHai.length > 0 && (
        <>
          <div className="tvl-tieu-muc">Nguyên tắc hai ({nguyenTacHai.length})</div>
          <ul className="tvl-dieu-kien">
            {nguyenTacHai.map((n, i) => (
              <li key={i}>{n}</li>
            ))}
          </ul>
        </>
      )}
      {dich.length > 0 && (
        <>
          <div className="tvl-tieu-muc">Dịch tham khảo ({dich.length})</div>
          <ul className="tvl-dieu-kien">
            {dich.map((d, i) => (
              <li key={i}>{d}</li>
            ))}
          </ul>
        </>
      )}
    </details>
  );
}

/** Một cung trong "Mười hai cung" — Mệnh và Thân mở sẵn; đợt 11: khối giáo khoa trước phần luận của mỗi cung;
 *  đợt 14: kèm id anchor (lg-cung-…không dấu) để nút 📖 trên lá số Tử Vi cuộn tới */
function CungKhoc({ cung, giaoKhoa }: { cung: LuanGiaiCungTuVi; giaoKhoa?: GiaoKhoaTuVi | null }): ReactElement {
  const moSan = cung.laMenh || cung.laThan;
  return (
    <details className="tvl-cung" id={chiLuanGiaiId(cung.chi)} open={moSan}>
      <summary>
        <strong>{cung.tenCung}</strong>
        <span>
          — {cung.chi} — {cung.can}
        </span>
        {cung.laThan && <span className="vn-chip">Thân</span>}
        <SaoDong sao={cung.sao} />
      </summary>
      <GiaoKhoaCungKhoc tenCung={cung.tenCung} chi={cung.chi} giaoKhoa={giaoKhoa} />
      {(cung.doan.length > 0 || (cung.doanDot7?.length ?? 0) > 0) && (
        <div className="tvl-cung-than">
          {cung.doan.map((d, i) => (
            <DoanLuan key={i} d={d} />
          ))}
          {cung.doanDot7 && cung.doanDot7.length > 0 && (
            <>
              {/* đợt 8 — tách hai nhóm: câu "đơn giản" tự ghép và câu khớp theo bảng luật điều kiện (đoạn có ketLuan) */}
              <div className="tvl-tieu-muc">Sao ở chi · tổ hợp sao đơn giản (bổ sung)</div>
              {cung.doanDot7.filter((d) => !d.ketLuan).map((d) => (
                <DoanLuan key={d.id} d={d} />
              ))}
              {cung.doanDot7.some((d) => d.ketLuan) && (
                <>
                  <div className="tvl-tieu-muc">Luận theo bảng luật điều kiện (đợt 8)</div>
                  {cung.doanDot7.filter((d) => d.ketLuan).map((d) => (
                    <DoanLuan key={d.id} d={d} />
                  ))}
                </>
              )}
            </>
          )}
        </div>
      )}
    </details>
  );
}

/** Tên ngắn của một cách 定杂局: lấy "cách {tenViet} (chữ Hán)" từ chủ đề — dùng cho danh sách 8 cách của đại hạn */
function tenCachHan(chuDe: string): string {
  const m = / — cách (.+?) \((.+?)\):/.exec(chuDe);
  return m ? `${m[1]} (${m[2]})` : chuDe;
}

/** Một đại hạn — hạn chứa năm hiện tại mở sẵn và tô vàng; đợt 8 kèm luật hạn và 8 cách 定杂局 của hạn */
function HanKhoc({ han, namHienTai }: { han: LuanGiaiHanTuVi; namHienTai: number }): ReactElement {
  const chuaHienTai = namHienTai >= han.namBatDau && namHienTai <= han.namKetThuc;
  return (
    <details className={`tvl-han${chuaHienTai ? ' tvl-han--hien-tai' : ''}`} open={chuaHienTai}>
      <summary>
        <span className="tvl-han-so">Hạn {han.chiSo}</span>
        <strong>{han.tenCung}</strong>
        <span>@ {han.chiCung}</span>
        <span>
          {han.tuoiBatDau}–{han.tuoiKetThuc} tuổi
        </span>
        <span>
          {han.namBatDau}–{han.namKetThuc}
        </span>
      </summary>
      <div className="tvl-cung-than">
        {han.sao.length > 0 && (
          <div className="vn-nhan">
            {han.sao.map((s, i) => (
              <ChipSao key={i} s={s} />
            ))}
          </div>
        )}
        {han.doan.map((d, i) => (
          <DoanLuan key={i} d={d} />
        ))}
        {han.doanDot7 && han.doanDot7.length > 0 && (
          <>
            <div className="tvl-tieu-muc">Luật hạn — 论诸星同垣</div>
            {han.doanDot7.map((d) => (
              <DoanLuan key={d.id} d={d} />
            ))}
          </>
        )}
        {han.cachDot7 && han.cachDot7.length > 0 && (
          <>
            <div className="tvl-tieu-muc">Định tạp cục của hạn</div>
            {han.cachDot7.map((d) => (
              <details key={d.id} className="tvl-cung tvl-cach" open={d.trangThai === 'khớp'}>
                <summary>
                  <strong>{tenCachHan(d.chuDe)}</strong>
                  {d.trangThai && <TheTrangThai tt={d.trangThai} />}
                </summary>
                <div className="tvl-cung-than">
                  <DoanLuan d={d} />
                </div>
              </details>
            ))}
          </>
        )}
      </div>
    </details>
  );
}

/** Một năm lưu niên đã nạp: header năm · can chi · tuổi · cung lưu niên, sao, các đoạn */
function NamKhoc({ nam }: { nam: LuanGiaiNamTuVi }): ReactElement {
  return (
    <div className="tvl-nam">
      <div className="tvl-dau">
        <span className="tvl-han-so">{nam.nam}</span>
        <strong>{nam.canChi}</strong>
        <span>{nam.tuoi} tuổi</span>
        <span>
          {nam.tenCung} @ {nam.chiCung}
        </span>
      </div>
      {nam.sao.length > 0 && (
        <div className="vn-nhan">
          {nam.sao.map((s, i) => (
            <ChipSao key={i} s={s} />
          ))}
        </div>
      )}
      {nam.doan.map((d, i) => (
        <DoanLuan key={i} d={d} />
      ))}
      {nam.doanDot7 && nam.doanDot7.length > 0 && (
        <>
          <div className="tvl-tieu-muc">Thái Tuế, tiểu hạn gặp sao trong cung — 论太岁小限</div>
          {nam.doanDot7.map((d) => (
            <DoanLuan key={d.id} d={d} />
          ))}
        </>
      )}
    </div>
  );
}

/** Ghép bài thơ minh họa (id có hậu tố `_t`) vào cách cùng tiền tố — giữ thứ tự mảng cachCuc; thơ lẻ không ghép được thì bỏ qua */
function gomCachCuc(cachCuc: DoanTuVi[]): Array<{ cach: DoanTuVi; tho?: DoanTuVi }> {
  const ketQua: Array<{ cach: DoanTuVi; tho?: DoanTuVi }> = [];
  for (const d of cachCuc) {
    if (d.id.endsWith('_t')) {
      const cach = ketQua.find((x) => x.cach.id === d.id.slice(0, -2));
      if (cach && !cach.tho) cach.tho = d;
    } else {
      ketQua.push({ cach: d });
    }
  }
  return ketQua;
}

/** Gom các đoạn sach2 (đợt 9 — phần còn lại của sách) theo chuDe = tên mục — giữ thứ tự xuất hiện trong data */
function gomSach2(sach2: DoanTuVi[]): Array<{ chuDe: string; doan: DoanTuVi[] }> {
  const nhom: Array<{ chuDe: string; doan: DoanTuVi[] }> = [];
  const viTri = new Map<string, number>();
  for (const d of sach2) {
    const i = viTri.get(d.chuDe);
    if (i === undefined) {
      viTri.set(d.chuDe, nhom.length);
      nhom.push({ chuDe: d.chuDe, doan: [d] });
    } else {
      nhom[i].doan.push(d);
    }
  }
  return nhom;
}

/** Một đoạn sach2: nguyên văn (trich) + bản dịch (vanBan) + ghi chú (nếu có) + id · dòng nguồn nhỏ mờ —
 *  nằm trong nhóm <details> đóng, không dùng DoanLuan để khỏi lặp chip/hàng điều kiện của các nhóm có tính */
function DoanSach2({ d }: { d: DoanTuVi }): ReactElement {
  return (
    <div className="vn-doan">
      <p lang="zh">{d.trich}</p>
      <p className="tvl-van-ban">{d.vanBan}</p>
      {d.ghiChu && <p className="tvl-ghi-chu">ghi chú: {d.ghiChu}</p>}
      <div className="muted">
        {d.id} · dòng {d.dong}
      </div>
    </div>
  );
}

/** Tên ngắn của cách cục: bỏ tiền tố "Cách cục " và cụm chữ Hán trong ngoặc đơn đầu tiên */
function tenCach(chuDe: string): string {
  const tienTo = 'Cách cục ';
  if (!chuDe.startsWith(tienTo)) return chuDe;
  const phanConLai = chuDe.slice(tienTo.length);
  const moNgoac = phanConLai.indexOf(' (');
  return moNgoac >= 0 ? phanConLai.slice(0, moNgoac) : phanConLai;
}

/** Thứ tự in 3 nhóm cách cục theo kết quả đối chiếu: khớp (cát) → không khớp (hung) → không dò (trung tính) */
const NHOM_CACH_CUC: Array<{ nhan: string; tt: TrangThaiLuanTuVi }> = [
  { nhan: 'Khớp', tt: 'khớp' },
  { nhan: 'Không khớp', tt: 'không khớp' },
  { nhan: 'Không dò', tt: 'không dò' },
];

/** Một mục 论诸星同垣: tên khối + các sao neo đang có trong lá số + số câu, chỉ in để tham khảo */
function MucThamKhaoSao({ m }: { m: ThamKhaoSaoTuVi }): ReactElement {
  return (
    <details className="tvl-cung">
      <summary>
        <strong>{m.tenKhoiViet}</strong>
        {m.neoPresent.map((ten) => (
          <span key={ten} className="vn-chip">
            {ten}
          </span>
        ))}
        <span className="tvl-sao">{m.doan.length} câu</span>
      </summary>
      <div className="tvl-cung-than">
        {m.doan.map((d) => (
          <DoanLuan key={d.id} d={d} />
        ))}
      </div>
    </details>
  );
}

/** Phần đợt 7 gắn cả lá số: cách cục chia 3 nhóm kết quả, mục tham khảo, mục luận theo sao (kèm đếm bảng luật đợt 8)
 *  và mục sách thứ hai — luận theo giờ sinh (đợt 8B, 《紫微斗數》 bản Đạo Tạng) */
function KhoiDot7({ dot7, dot8Dao }: { dot7: LuanDot7TuVi; dot8Dao: LuanGiaiTuVi['dot8Dao'] }): ReactElement {
  const cachCucGom = gomCachCuc(dot7.cachCuc);
  return (
    <>
      <h3>Cách cục</h3>
      <p className="muted">
        Engine dò 31 cách có định nghĩa diễn được (kèm bài thơ minh họa); 17 cách khác sách không
        cho định nghĩa kiểm được nên không dò, ghi lý do; 8 cách định杂局 xem ở từng đại hạn.
      </p>
      {NHOM_CACH_CUC.map((nhom) => {
        // Đoạn không có kết quả đối chiếu (trangThai thiếu) tính như "không dò"
        const cac = cachCucGom.filter((x) => (x.cach.trangThai ?? 'không dò') === nhom.tt);
        return (
          <div key={nhom.tt}>
            <div className="tvl-tieu-muc">
              {nhom.nhan} ({cac.length})
            </div>
            {cac.map(({ cach, tho }) => (
              <details key={cach.id} className="tvl-cung tvl-cach" open={cach.trangThai === 'khớp'}>
                <summary>
                  <strong>{tenCach(cach.chuDe)}</strong>
                  {cach.trangThai && <TheTrangThai tt={cach.trangThai} />}
                </summary>
                <div className="tvl-cung-than">
                  <DoanLuan d={cach} />
                  {tho && <DoanLuan d={tho} />}
                </div>
              </details>
            ))}
          </div>
        );
      })}

      <details className="tvl-muc">
        <summary>
          Tham khảo — ngũ hành ngộ bát quái, phú theo giới, luận người, thập đẳng luận (
          {dot7.thamKhao.length} đoạn, chỉ in không kết luận)
        </summary>
        {dot7.thamKhao.map((d) => (
          <DoanLuan key={d.id} d={d} />
        ))}
      </details>

      <details className="tvl-muc">
        <summary>Luận theo sao — 论诸星同垣 ({dot7.thamKhaoSao.length} mục, chỉ in để tham khảo)</summary>
        <p className="muted">
          Bảng luật điều kiện (đợt 8): đã kiểm {dot7.demLuat.kiem} / khớp {dot7.demLuat.khop} ở cung ·
          đã kiểm {dot7.demLuat.hanKiem} / khớp {dot7.demLuat.hanKhop} ở đại hạn · đã kiểm{' '}
          {dot7.demLuat.luuKiem} / khớp {dot7.demLuat.luuKhop} ở lưu niên.
        </p>
        {dot7.thamKhaoSao.map((m) => (
          <MucThamKhaoSao key={m.tenKhoi} m={m} />
        ))}
      </details>

      <details className="tvl-muc">
        <summary>
          Luận theo giờ sinh — 《紫微斗數》 bản Đạo Tạng (sách thứ hai) · giờ {dot8Dao.chiGio} ({dot8Dao.gioSinh}h)
        </summary>
        <div className="tvl-tieu-muc">论小儿时刻应例 — luận giờ sinh của trẻ (câu khớp nhóm chi của giờ)</div>
        {dot8Dao.thoiKe.map((d) => (
          <DoanLuan key={d.id} d={d} />
        ))}
        <div className="tvl-tieu-muc">命星时刻度数总论 — mệnh tinh theo phần khắc (tham khảo, không chọn theo phút)</div>
        {dot8Dao.menhTinhGio.map((d) => (
          <DoanLuan key={d.id} d={d} />
        ))}
        <div className="tvl-tieu-muc">定时刻例 — tên gọi 12 giờ (tham khảo)</div>
        {dot8Dao.thamKhao.map((d) => (
          <DoanLuan key={d.id} d={d} />
        ))}
        {/* đợt 9 — phần còn lại của sách: gom theo tên mục, mỗi mục một <details> đóng (quá dài để mở sẵn) */}
        <div className="tvl-tieu-muc">Phần còn lại của sách — tham khảo ({dot8Dao.sach2.length} đoạn)</div>
        {gomSach2(dot8Dao.sach2).map((g) => (
          <details key={g.chuDe} className="tvl-muc">
            <summary>
              {g.chuDe} ({g.doan.length} đoạn)
            </summary>
            {g.doan.map((d) => (
              <DoanSach2 key={d.id} d={d} />
            ))}
          </details>
        ))}
      </details>
    </>
  );
}

/** Luận giải Tử Vi Đẩu Số (《紫微斗數全書》) — nạp nền sau lá số, gọi lại khi đổi năm lưu niên */
export function TuViLuanGiaiView({
  luanGiai,
  loi,
  namHienTai,
  dangTai = false,
  onXemNam,
  giaoKhoa,
}: {
  luanGiai: LuanGiaiTuVi | null;
  loi: string | null;
  /** Năm hiện tại (App truyền vào để tính hạn mở sẵn và mặc định ô nhập năm) */
  namHienTai: number;
  /** Đang gọi lại API cho năm lưu niên mới */
  dangTai?: boolean;
  /** Nạp luận giải cho một năm lưu niên — App giữ việc gọi API */
  onXemNam?: (nam: number) => void;
  /** Giáo khoa theo tên cung (đợt 11) — BE chưa có khóa `giaoKhoa` thì undefined, khối giáo khoa tự ẩn */
  giaoKhoa?: GiaoKhoaTuVi | null;
}): ReactElement | null {
  const [namNhap, setNamNhap] = useState(namHienTai);
  if (loi) {
    return (
      <section className="card vn-khoi">
        <h2>Luận giải Tử Vi Đẩu Số</h2>
        <div className="loi">⚠ {loi}</div>
      </section>
    );
  }
  if (!luanGiai) {
    return (
      <section className="card">
        <h2>Luận giải Tử Vi Đẩu Số</h2>
        <p className="muted">Đang lập…</p>
      </section>
    );
  }
  const menh = luanGiai.cacCung.find((c) => c.laMenh) ?? null;
  return (
    <section className="card vn-khoi">
      <h2>Luận giải Tử Vi Đẩu Số (《紫微斗數全書》)</h2>
      <p className="muted">
        Toàn bộ câu luận lấy từ cổ thư theo bản dịch tham khảo; engine chỉ tra bảng và điền tên
        sao/cung vào mẫu chủ đề. Bấm vào từng mục để mở chi tiết.
      </p>
      <details className="vn-quy-uoc">
        <summary>Quy ước phương pháp</summary>
        <ul>
          {luanGiai.quyUoc.map((q, i) => (
            <li key={i}>{q}</li>
          ))}
        </ul>
      </details>
      {luanGiai.quyUocDot7 && luanGiai.quyUocDot7.length > 0 && (
        <details className="vn-quy-uoc">
          <summary>Quy ước phương pháp — phần bổ sung (得地/失陷诀, cách cục, 论诸星同垣)</summary>
          <ul>
            {luanGiai.quyUocDot7.map((q, i) => (
              <li key={i}>{q}</li>
            ))}
          </ul>
        </details>
      )}

      <details className="tvl-muc">
        <summary>Đối chiếu tên sao</summary>
        {luanGiai.doiChieuTenSao.map((d, i) => (
          <DoanLuan key={i} d={d} />
        ))}
      </details>

      {menh && (
        <div className="tvl-menh">
          <h3>Cung Mệnh</h3>
          <div className="vn-nhan">
            {menh.sao.map((s, i) => (
              <ChipSao key={i} s={s} />
            ))}
          </div>
          {menh.doan.map((d, i) => (
            <DoanLuan key={i} d={d} />
          ))}
          {luanGiai.dot7?.menhChi.length ? (
            <>
              <div className="tvl-tieu-muc">Mệnh theo địa chi — 得地合格诀 · 失陷破格诀</div>
              {luanGiai.dot7.menhChi.map((d) => (
                <DoanLuan key={d.id} d={d} />
              ))}
            </>
          ) : null}
        </div>
      )}

      <h3>Mười hai cung</h3>
      {luanGiai.cacCung.map((c) => (
        <CungKhoc key={`${c.tenCung}-${c.chi}`} cung={c} giaoKhoa={giaoKhoa} />
      ))}

      <h3>Đại hạn</h3>
      {luanGiai.luanHanChung.length > 0 && (
        <div className="tvl-chung">
          {luanGiai.luanHanChung.map((d, i) => (
            <DoanLuan key={i} d={d} />
          ))}
        </div>
      )}
      {luanGiai.daiHan.map((h) => (
        <HanKhoc key={h.chiSo} han={h} namHienTai={namHienTai} />
      ))}

      <h3>Lưu niên</h3>
      <div className="form-row">
        <label>
          Năm cần luận
          <input
            type="number"
            min={1900}
            max={2100}
            value={namNhap}
            onChange={(e) => setNamNhap(Number(e.target.value))}
          />
        </label>
        <button
          className="btn-primary"
          type="button"
          disabled={dangTai || !onXemNam}
          onClick={() => onXemNam?.(namNhap)}
        >
          {dangTai ? 'Đang lập...' : 'Luận năm này'}
        </button>
      </div>
      {luanGiai.luanNienChung.length > 0 && (
        <div className="tvl-chung">
          {luanGiai.luanNienChung.map((d, i) => (
            <DoanLuan key={i} d={d} />
          ))}
        </div>
      )}
      {luanGiai.luuNien.map((n) => (
        <NamKhoc key={n.nam} nam={n} />
      ))}

      {luanGiai.dot7 && <KhoiDot7 dot7={luanGiai.dot7} dot8Dao={luanGiai.dot8Dao} />}
    </section>
  );
}
