import { useEffect, useState } from 'react';
import type { ReactElement } from 'react';
import { VAN_NAM_LUAN } from '@tu-binh/engine';
import type {
  ChartInput,
  DoanVanNam,
  LuanGiaiNam,
  LuanGiaiVan,
  LuanGiaiVanNam,
  NhanQuanHe,
} from '@tu-binh/engine';
import { layVanThang, type VanThangKetQua } from '../api';

/** Một mục cổ thư của van-nam-luan.json — tra theo id trong DoanVanNam.coThu */
interface MucCoThu {
  ten: string;
  nguon: string;
  trich: string;
  dich: string;
}

// Kho cổ thư dùng chung (khoá → nguyên văn + bản dịch tham khảo); cast để tra bằng id bất kỳ
const CO_THU = VAN_NAM_LUAN.coThu as unknown as Record<string, MucCoThu | undefined>;

/** Nhãn tone của một đoạn vận tháng — màu tái dùng chip/thẻ của view (cát xanh, hung đỏ, trung xám) */
const NHAN_TONE: Record<string, string> = { cat: 'cát', hung: 'hung', trung: 'trung' };

/** Khoá cache vận tháng của một (lá số, năm) — mở lại cùng năm không gọi API lần nữa */
const khoaVanThang = (input: ChartInput, nam: number): string => `${JSON.stringify(input)}|${nam}`;
const CACHE_VAN_THANG = new Map<string, VanThangKetQua>();

/** Khối "Vận tháng của năm X": mở ra mới gọi API một lần (cache), 12 hàng tháng theo ranh giới TIẾT, mỗi hàng expandable */
function VanThangNam({ input, nam }: { input: ChartInput; nam: number }): ReactElement | null {
  const khoa = khoaVanThang(input, nam);
  const [kq, setKq] = useState<VanThangKetQua | null>(() => CACHE_VAN_THANG.get(khoa) ?? null);
  const [dangTai, setDangTai] = useState(false);
  const [loi, setLoi] = useState<string | null>(null);

  useEffect(() => {
    const daCo = CACHE_VAN_THANG.get(khoa);
    if (daCo) {
      setKq(daCo);
      setLoi(null);
      return;
    }
    let bo = false; // bỏ kết quả của yêu cầu cũ khi khối unmount / đổi năm nhanh
    setDangTai(true);
    setLoi(null);
    layVanThang(input, nam)
      .then((k) => {
        CACHE_VAN_THANG.set(khoa, k);
        if (!bo) setKq(k);
      })
      .catch((e) => {
        if (!bo) setLoi((e as Error).message);
      })
      .finally(() => {
        if (!bo) setDangTai(false);
      });
    return () => {
      bo = true;
    };
  }, [input, nam, khoa]);

  if (dangTai) return <p className="muted">Đang lập vận tháng của năm {nam}…</p>;
  if (loi) return <div className="loi">⚠ {loi}</div>;
  if (!kq) return null;
  return (
    <div className="vn-van-thang">
      <p className="muted">{kq.ghiChuTietKhi}</p>
      {kq.thang.map((t) => (
        <details key={t.thang} className="vn-nguon">
          <summary>
            Tháng {t.thang} ({t.canChi}) · {t.tuNgay}→{t.denNgay} ({t.tenTietDau})
          </summary>
          {t.doan.length === 0 ? (
            <p className="muted">Không có đoạn luận cho tháng này.</p>
          ) : (
            t.doan.map((d, i) => (
              <div key={i} className="vn-doan">
                <h4>{d.chuDe}</h4>
                <p>{d.vanBan}</p>
                <span className={`vn-the vn-the--${d.tone}`}>{NHAN_TONE[d.tone] ?? d.tone}</span>{' '}
                <span className="vn-nguon-lead">
                  {d.ruleId} · {d.loai === 'heuristic' ? 'diễn giải heuristic' : 'quy tắc cổ thư'}
                </span>
              </div>
            ))
          )}
        </details>
      ))}
    </div>
  );
}

/** Vỏ gập của khối vận tháng — dữ liệu chỉ nạp khi người dùng mở ra (tránh gọi lúc load trang) */
function KhoiVanThang({ input, nam }: { input: ChartInput; nam: number }): ReactElement {
  const [mo, setMo] = useState(false);
  return (
    <details
      className="vn-quy-uoc"
      open={mo}
      onToggle={(e) => setMo((e.target as HTMLDetailsElement).open)}
    >
      <summary>Vận tháng của năm {nam} — 12 tháng theo ranh giới tiết</summary>
      {mo && <VanThangNam input={input} nam={nam} />}
    </details>
  );
}

/** Nhãn quan hệ tất định — chip màu theo tone; thần sát (ma 'thanSat') thêm dấu ★ */
function ChipQuanHe({ n }: { n: NhanQuanHe }): ReactElement {
  return (
    <span className={`vn-chip vn-chip--${n.tone}`} title={`${n.doiTuong} — ${n.ruleId}`}>
      {n.ma === 'thanSat' ? '★ ' : ''}
      {n.nhan}
    </span>
  );
}

/** Một đoạn luận giải vận/năm: chủ đề + câu + nhãn nguồn, mở ra thấy nguyên văn/dịch cổ thư */
function DoanVanNam({ d }: { d: DoanVanNam }): ReactElement {
  return (
    <div className="vn-doan">
      <h4>{d.chuDe}</h4>
      <p>{d.vanBan}</p>
      <span className={`vn-the vn-the--${d.tone}`}>
        {d.loai === 'heuristic' ? 'diễn giải heuristic' : 'quy tắc cổ thư (dịch tham khảo)'}
      </span>
      <details className="vn-nguon">
        <summary>Nguyên văn ({d.coThu.length})</summary>
        {d.coThu.map((id) => {
          const muc = CO_THU[id];
          if (!muc) return null;
          return (
            <blockquote key={id}>
              <div className="vn-nguon-ten">{muc.ten}</div>
              <p lang="zh">{muc.trich}</p>
              {muc.dich ? <p className="vn-nguon-dich">Dịch tham khảo: {muc.dich}</p> : null}
              <div className="vn-nguon-lead">{muc.nguon}</div>
            </blockquote>
          );
        })}
      </details>
    </div>
  );
}

/** Dòng của một năm lưu niên — bấm để mở dòng chi tiết (Thái Tuế, thần sát gặp, đoạn luanGiai, vận tháng) */
function NamHang({
  nam,
  namHienTai,
  mo,
  onDoi,
  input,
}: {
  nam: LuanGiaiNam;
  namHienTai: number;
  mo: boolean;
  onDoi: (nam: number) => void;
  input: ChartInput;
}): ReactElement {
  const laHienTai = nam.nam === namHienTai;
  return (
    <>
      <tr className={`vn-nam-nut${laHienTai ? ' vn-nam-hien-tai' : ''}`} onClick={() => onDoi(nam.nam)}>
        <td>{nam.nam}</td>
        <td>{nam.tuoi}</td>
        <td className="can-chi-cell">{nam.canChi}</td>
        <td>{nam.truong.thapThanCan}</td>
        <td>
          <span className="vn-nam-nhan">
            {[...nam.namVan, ...nam.namGoc].map((n, i) => (
              <ChipQuanHe key={i} n={n} />
            ))}
          </span>
        </td>
        <td>{nam.thaiTue?.ten ?? '—'}</td>
      </tr>
      {mo && (
        <tr className="vn-nam-chi-tiet">
          <td colSpan={6}>
            {nam.thaiTue && (
              <p className="vn-thai-tue">
                <b>
                  Thái Tuế: {nam.thaiTue.ten} <span lang="zh">{nam.thaiTue.tenHan}</span>
                </b>{' '}
                — {nam.thaiTue.yNghia}
              </p>
            )}
            {nam.thanSatGap.length > 0 && (
              <ul className="vn-gap">
                {nam.thanSatGap.map((s, i) => (
                  <li key={i}>
                    {s.ten} <span lang="zh">{s.tenHan}</span> ({s.loai}) — đi tới {s.viTri} · cấp kiểm chứng: {s.capDo}
                    {s.gocCo ? ' · tứ trụ gốc có sẵn → nặng' : ' · tứ trụ gốc không có → nhẹ'}
                  </li>
                ))}
              </ul>
            )}
            {nam.luanGiai.map((d, i) => (
              <DoanVanNam key={i} d={d} />
            ))}
            <KhoiVanThang input={input} nam={nam.nam} />
          </td>
        </tr>
      )}
    </>
  );
}

/** Một đại vận — header bấm mở/đóng (mặc định đóng, riêng vận chứa năm hiện tại mở sẵn) */
function VanKhoc({ van, namHienTai, input }: { van: LuanGiaiVan; namHienTai: number; input: ChartInput }): ReactElement {
  const chuaHienTai = namHienTai >= van.startYear && namHienTai <= van.endYear;
  const [mo, setMo] = useState(chuaHienTai);
  const [namMo, setNamMo] = useState<Set<number>>(new Set());
  const doiNam = (nam: number): void => {
    setNamMo((prev) => {
      const tiep = new Set(prev);
      if (tiep.has(nam)) tiep.delete(nam);
      else tiep.add(nam);
      return tiep;
    });
  };
  return (
    <div className={`vn-van${chuaHienTai ? ' vn-van--hien-tai' : ''}`}>
      <button type="button" className="vn-van-dau" onClick={() => setMo(!mo)}>
        <span className="vn-van-so">Vận {van.chiSo}</span>
        <strong>{van.canChi}</strong>
        <span>
          {van.startAge}–{van.endAge} tuổi
        </span>
        <span>
          {van.startYear}–{van.endYear}
        </span>
        <span className="vn-chip">{van.truong.thapThanCan}</span>
        <span className="vn-chip">Trường sinh: {van.truong.truongSinh}</span>
        <span className="vn-chip">Vượng tượng: {van.truong.vuongTuongCan}</span>
      </button>
      {mo && (
        <div className="vn-van-than">
          <p className="vn-tang-can">
            Tàng can:{' '}
            {van.truong.tangCan.map((tc, i) => `${tc} (${van.truong.thapThanTangCan[i] ?? '—'})`).join(', ')}
          </p>
          {van.nhan.length > 0 && (
            <div className="vn-nhan">
              {van.nhan.map((n, i) => (
                <ChipQuanHe key={i} n={n} />
              ))}
            </div>
          )}
          {van.luanGiai.map((d, i) => (
            <DoanVanNam key={i} d={d} />
          ))}
          <table className="bang vn-bang-nam">
            <thead>
              <tr>
                <th>Năm</th>
                <th>Tuổi</th>
                <th>Can chi</th>
                <th>Thập thần (can năm)</th>
                <th>Nhãn năm</th>
                <th>Thái Tuế</th>
              </tr>
            </thead>
            <tbody>
              {van.cacNam.map((nam) => (
                <NamHang key={nam.nam} nam={nam} namHienTai={namHienTai} mo={namMo.has(nam.nam)} onDoi={doiNam} input={input} />
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

export function VanNamView({
  vanNam,
  loi,
  namHienTai,
  input,
}: {
  vanNam: LuanGiaiVanNam | null;
  loi: string | null;
  namHienTai: number;
  /** Input lá số gốc — dùng cho khối "Vận tháng của năm X" trong chi tiết từng năm */
  input: ChartInput;
}): ReactElement | null {
  if (loi) {
    return (
      <section className="card vn-khoi">
        <h2>Luận giải đại vận & lưu niên</h2>
        <div className="loi">⚠ {loi}</div>
      </section>
    );
  }
  if (!vanNam) {
    return (
      <section className="card">
        <h2>Luận giải đại vận & lưu niên</h2>
        <p className="muted">Đang lập…</p>
      </section>
    );
  }
  return (
    <section className="card vn-khoi">
      <h2>Luận giải đại vận & lưu niên</h2>
      <p className="muted">
        Mỗi đại vận và từng năm trong vận được đối chiếu với tứ trụ gốc theo bảng tương tác có nguồn;
        câu luận là bản dịch tham khảo từ cổ thư (đoạn 'quy tắc cổ thư') hoặc phần diễn giải có dán nhãn
        heuristic. Bấm vào vận/năm để mở chi tiết.
      </p>
      <details className="vn-quy-uoc">
        <summary>Quy ước phương pháp</summary>
        <ul>
          {vanNam.quyUoc.map((q, i) => (
            <li key={i}>{q}</li>
          ))}
        </ul>
      </details>
      {vanNam.van.map((v) => (
        <VanKhoc key={v.chiSo} van={v} namHienTai={namHienTai} input={input} />
      ))}
    </section>
  );
}
