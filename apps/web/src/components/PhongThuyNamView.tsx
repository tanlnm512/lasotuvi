import { useState } from 'react';
import type { ReactElement } from 'react';
import type { PhongThuyNamKetQua } from '../api';

/** Vị trí [hàng, cột] của từng cung trong lưới 3×3 (trên = Nam, dưới = Bắc — bố cục 后天八卦 chuẩn) */
const VI_TRI_CUNG: Record<string, [number, number]> = {
  Tốn: [0, 0], Ly: [0, 1], Khôn: [0, 2],
  Chấn: [1, 0], Trung: [1, 1], Đoài: [1, 2],
  Cấn: [2, 0], Khảm: [2, 1], Càn: [2, 2],
};
/** Nhãn hướng của từng cung — chú thích trong ô lưới Cửu Tinh */
const HUONG_CUNG: Record<string, string> = {
  Tốn: 'Đông Nam', Ly: 'Nam', Khôn: 'Tây Nam',
  Chấn: 'Đông', Trung: 'Trung', Đoài: 'Tây',
  Cấn: 'Đông Bắc', Khảm: 'Bắc', Càn: 'Tây Bắc',
};

/** Lưới 3×3 Cửu Tinh phi tinh: mỗi ô = sao bay vào cung đó (ô Trung cung tô nổi) */
function LuoiCuuTinh({ kq }: { kq: PhongThuyNamKetQua }): ReactElement {
  const oTheoCung = new Map(kq.cuuTinh.bang9.map((o) => [o.cung, o]));
  const hang = 3;
  return (
    <div className="ptn-luoi">
      {Array.from({ length: hang }, (_, r) =>
        Object.keys(VI_TRI_CUNG)
          .filter((cung) => VI_TRI_CUNG[cung][0] === r)
          .sort((a, b) => VI_TRI_CUNG[a][1] - VI_TRI_CUNG[b][1])
          .map((cung) => {
            const o = oTheoCung.get(cung);
            return (
              <div key={cung} className={`ptn-o${cung === 'Trung' ? ' ptn-o--trung' : ''}`}>
                <div className="ptn-o-cung">
                  {cung} ({HUONG_CUNG[cung] ?? ''})
                </div>
                {o ? (
                  <div>
                    <strong>{o.ten}</strong> <span lang="zh">{o.tenSao}</span>
                    <div className="ptn-o-hanh">
                      {o.sao} · {o.nguHanh}
                    </div>
                  </div>
                ) : (
                  <div className="ptn-o-hanh">—</div>
                )}
              </div>
            );
          }),
      )}
    </div>
  );
}

/** Bảng hướng năm (年神方位) + khối cá nhân mệnh quẻ; toàn khối nằm trong <details> — App chỉ gọi API khi người dùng mở ra */
export function PhongThuyNamView({
  nam,
  mo,
  kq,
  loi,
  dangTai,
  onDoiMo,
  onXemNam,
}: {
  /** Năm xem hiện tại của App (mặc định năm hiện tại nếu chưa chọn) */
  nam: number;
  /** Khối đang mở hay gập — mở lần đầu mới kích hoạt gọi API */
  mo: boolean;
  kq: PhongThuyNamKetQua | null;
  loi: string | null;
  dangTai: boolean;
  /** Bật/tắt khối — App nạp dữ liệu khi mở lần đầu */
  onDoiMo: (mo: boolean) => void;
  /** Xem một năm khác (ô nhập + nút) */
  onXemNam: (nam: number) => void;
}): ReactElement {
  const [namNhap, setNamNhap] = useState(nam);
  const p = kq;
  return (
    <section className="card ptn-khoi">
      <h2>Phong thủy năm — hướng năm (年神方位)</h2>
      <p className="muted">
        Vị trí các thần năm theo chi/can năm xem (Thái Tuế, Tuế Phá, Tam Sát, 伏兵大禍, 歲德/歲德合) và
        theo can năm (Tài/Hỷ/Phúc thần), kèm lưới Cửu Tinh năm 紫白入中. Có lá số thì thêm khối cá nhân
        mệnh quẻ theo năm sinh.
      </p>
      <div className="form-row">
        <label>
          Năm xem (theo năm âm lịch Hoa Giáp)
          <input
            type="number"
            min={1900}
            max={2100}
            value={namNhap}
            onChange={(e) => setNamNhap(Number(e.target.value))}
          />
        </label>
        <button className="btn-primary" type="button" disabled={dangTai} onClick={() => onXemNam(namNhap)}>
          {dangTai ? 'Đang lập...' : 'Xem năm này'}
        </button>
      </div>
      <details
        className="ptn-mo"
        open={mo}
        onToggle={(e) => onDoiMo((e.target as HTMLDetailsElement).open)}
      >
        <summary>
          {p ? `Bảng hướng năm ${p.nam} — ${p.canChiNam}` : dangTai ? 'Đang lập…' : `Mở bảng hướng năm ${namNhap}`}
        </summary>
        {loi && <div className="loi">⚠ {loi}</div>}
        {dangTai && <p className="muted">Đang lập bảng hướng năm…</p>}
        {p && !dangTai && (
          <>
            <table className="bang ptn-bang">
              <thead>
                <tr>
                  <th>Mục</th>
                  <th>Giá trị</th>
                </tr>
              </thead>
              <tbody>
                <tr>
                  <td>Thái Tuế <span lang="zh">太歲</span></td>
                  <td>
                    <strong>{p.thaiTue.chi}</strong> — <span lang="zh">{p.thaiTue.huong}</span>
                  </td>
                </tr>
                <tr>
                  <td>Tuế Phá <span lang="zh">歲破</span></td>
                  <td>
                    <strong>{p.tuoiPha.chi}</strong> — <span lang="zh">{p.tuoiPha.huong}</span>
                  </td>
                </tr>
                <tr>
                  <td>Tam Sát <span lang="zh">三煞</span></td>
                  <td>
                    <strong>{p.tamSat.nhomChi.join(' ')}</strong> — Kiếp Sát {p.tamSat.kietSat} · Tai Sát{' '}
                    {p.tamSat.taiSat} · Tuế Sát {p.tamSat.tueSat} — hướng <span lang="zh">{p.tamSat.huong}</span>
                  </td>
                </tr>
                <tr>
                  <td>Phục Binh · Đại Họa <span lang="zh">伏兵大禍</span></td>
                  <td>
                    {p.phuBinhDaiHoa.phuBinh} · {p.phuBinhDaiHoa.daiHoa}
                  </td>
                </tr>
                <tr>
                  <td>
                    Tuế Đức / Tuế Đức hợp <span lang="zh">歲德/歲德合</span>
                  </td>
                  <td>
                    {p.tucDuc} · {p.tucDucHop}
                  </td>
                </tr>
                <tr>
                  <td>Tài thần <span lang="zh">財神</span></td>
                  <td>{p.thanHuong.taiThan}</td>
                </tr>
                <tr>
                  <td>Hỷ thần <span lang="zh">喜神</span></td>
                  <td>{p.thanHuong.hyThan}</td>
                </tr>
                <tr>
                  <td>Phúc thần <span lang="zh">福神</span></td>
                  <td>{p.thanHuong.phucThan}</td>
                </tr>
                <tr>
                  <td>Cửu Tinh <span lang="zh">九星</span></td>
                  <td>
                    Sao trung cung: <strong>{p.cuuTinh.saoTrungCung} — {p.cuuTinh.ten}</strong>{' '}
                    <span lang="zh">{p.cuuTinh.tenSao}</span> ({p.cuuTinh.nguHanh})
                  </td>
                </tr>
              </tbody>
            </table>
            <LuoiCuuTinh kq={p} />
            {p.caNhan && (
              <div className="ptn-ca-nhan">
                <div className="tvl-tieu-muc">Cá nhân theo lá số</div>
                <p>
                  Chi năm sinh: <strong>{p.caNhan.chiNamSinh}</strong> — so với Thái Tuế:{' '}
                  <strong>{p.caNhan.quanHeThaiTue}</strong>
                </p>
                {p.caNhan.menhQue && (
                  <>
                    <p>
                      Mệnh quẻ: <strong>{p.caNhan.menhQue.que} <span lang="zh">{p.caNhan.menhQue.tenQueHan}</span></strong>{' '}
                      — {p.caNhan.menhQue.dongTuMenh ? 'Đông tứ mệnh' : 'Tây tứ mệnh'}
                    </p>
                    <p>
                      Hướng tốt: {p.caNhan.menhQue.huongTot.join(' · ')}
                      <br />
                      Hướng xấu: {p.caNhan.menhQue.huongXau.join(' · ')}
                    </p>
                    {p.caNhan.menhQue.canhBao && <div className="ptn-canh-bao">⚠ {p.caNhan.menhQue.canhBao}</div>}
                  </>
                )}
              </div>
            )}
          </>
        )}
      </details>
    </section>
  );
}
