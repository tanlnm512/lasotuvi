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

/** Một đoạn luận giải: chủ đề + bản dịch tham khảo; nhóm C kèm đối chiếu vế điều kiện, mở ra thấy nguyên văn Hán */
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

/** Một cung trong "Mười hai cung" — Mệnh và Thân mở sẵn */
function CungKhoc({ cung }: { cung: LuanGiaiCungTuVi }): ReactElement {
  const moSan = cung.laMenh || cung.laThan;
  return (
    <details className="tvl-cung" open={moSan}>
      <summary>
        <strong>{cung.tenCung}</strong>
        <span>
          — {cung.chi} — {cung.can}
        </span>
        {cung.laThan && <span className="vn-chip">Thân</span>}
        <SaoDong sao={cung.sao} />
      </summary>
      {(cung.doan.length > 0 || (cung.doanDot7?.length ?? 0) > 0) && (
        <div className="tvl-cung-than">
          {cung.doan.map((d, i) => (
            <DoanLuan key={i} d={d} />
          ))}
          {cung.doanDot7 && cung.doanDot7.length > 0 && (
            <>
              <div className="tvl-tieu-muc">Sao ở chi · tổ hợp sao (bổ sung)</div>
              {cung.doanDot7.map((d) => (
                <DoanLuan key={d.id} d={d} />
              ))}
            </>
          )}
        </div>
      )}
    </details>
  );
}

/** Một đại hạn — hạn chứa năm hiện tại mở sẵn và tô vàng */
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

/** Phần đợt 7 gắn cả lá số: cách cục chia 3 nhóm kết quả, mục tham khảo và mục luận theo sao */
function KhoiDot7({ dot7 }: { dot7: LuanDot7TuVi }): ReactElement {
  const cachCucGom = gomCachCuc(dot7.cachCuc);
  return (
    <>
      <h3>Cách cục</h3>
      <p className="muted">
        Engine dò 31 cách có định nghĩa diễn được (kèm bài thơ minh họa); 25 cách khác sách không
        cho định nghĩa kiểm được nên không dò, ghi lý do.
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
        {dot7.thamKhaoSao.map((m) => (
          <MucThamKhaoSao key={m.tenKhoi} m={m} />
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
}: {
  luanGiai: LuanGiaiTuVi | null;
  loi: string | null;
  /** Năm hiện tại (App truyền vào để tính hạn mở sẵn và mặc định ô nhập năm) */
  namHienTai: number;
  /** Đang gọi lại API cho năm lưu niên mới */
  dangTai?: boolean;
  /** Nạp luận giải cho một năm lưu niên — App giữ việc gọi API */
  onXemNam?: (nam: number) => void;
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
        <CungKhoc key={`${c.tenCung}-${c.chi}`} cung={c} />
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

      {luanGiai.dot7 && <KhoiDot7 dot7={luanGiai.dot7} />}
    </section>
  );
}
