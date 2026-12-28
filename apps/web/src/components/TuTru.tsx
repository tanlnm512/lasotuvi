import type { Chart, Pillar } from '@tu-binh/engine';
import { satTaiTru } from './ThanSat';

const TRU = [
  { key: 'nien', label: 'Niên trụ', sub: 'Gốc rễ · tổ tiên' },
  { key: 'nguyet', label: 'Nguyệt trụ', sub: 'Mái nhà · nguyệt lệnh' },
  { key: 'nhat', label: 'Nhật trụ', sub: 'Chính mình' },
  { key: 'thoi', label: 'Thời trụ', sub: 'Con cháu · hậu vận' },
] as const;

function CotTru({ chart, p, k }: { chart: Chart; p: Pillar; k: keyof Chart['tuTru'] }) {
  const sat = satTaiTru(chart, k);
  return (
    <div className="tru">
      <div className="tru-can">{p.can}</div>
      <div className="tru-thap-than">{p.thapThan}</div>
      <div className="tru-chi">{p.chi}</div>
      <div className="tru-tang">
        {p.tangCan.map((tc, i) => (
          <span key={tc + i} className="tang-can">
            {tc}
            <em>{p.thapThanTangCan[i]}</em>
          </span>
        ))}
      </div>
      <div className="tru-meta">Trường sinh: {p.truongSinh}</div>
      <div className="tru-meta">Na âm: {p.naAm}</div>
      {sat.length > 0 && (
        <div className="tru-sat">
          {sat.map((x) => (
            <span key={x}>{x}</span>
          ))}
        </div>
      )}
    </div>
  );
}

export function TuTru({ chart }: { chart: Chart }) {
  return (
    <section className="card">
      <h2>Tứ Trụ</h2>
      <div className="tru-grid">
        {TRU.map(({ key, label, sub }) => (
          <div key={key} className="tru-wrap">
            <div className="tru-label">
              <strong>{label}</strong>
              <span>{sub}</span>
            </div>
            <CotTru chart={chart} p={chart.tuTru[key]} k={key} />
          </div>
        ))}
      </div>
      <div className="tong-quan">
        <div>
          Thai nguyên: <strong>{chart.thaiNguyen}</strong> · Mệnh cung:{' '}
          <strong title={chart.menhCung.ghiChu}>
            {chart.menhCung.can} {chart.menhCung.chi}
          </strong>
        </div>
        <div>
          Thai tức: <strong title={chart.thaiTuc.congThuc}>{chart.thaiTuc.can} {chart.thaiTuc.chi}</strong> (hợp của trụ ngày) · Thai khí:{' '}
          <strong title={chart.thaiKhi.congThuc}>{chart.thaiKhi.can} {chart.thaiKhi.chi}</strong> (hợp của trụ giờ) · Thân cung:{' '}
          <strong title={chart.thanCung.ghiChu}>
            {chart.thanCung.can} {chart.thanCung.chi}
          </strong>
          <span className="muted"> ({chart.thanCung.mucKiemChung})</span>
        </div>
        <div>
          Nhật can <strong>{chart.tuTru.nhat.can}</strong> mùa {chart.vuongTuong.mua}: trạng thái{' '}
          <strong>{chart.vuongTuong.trangThai}</strong>
        </div>
        <div>
          Thân: <strong>{chart.thanCuongNhuoc.verdict === 'cuong' ? 'CƯỜNG' : chart.thanCuongNhuoc.verdict === 'nhuoc' ? 'NHƯỢC' : 'CÂN BẰNG'}</strong>{' '}
          (điểm {chart.thanCuongNhuoc.diem}) · Dụng thần:{' '}
          <strong className="dung-than">{chart.dungThan.dungThan}</strong>
        </div>
      </div>
      {chart.canhBao.length > 0 && (
        <div className="canh-bao">
          {chart.canhBao.map((w, i) => (
            <div key={i}>⚠ {w}</div>
          ))}
        </div>
      )}
    </section>
  );
}
