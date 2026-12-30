import type { Chart, Pillar } from '@tu-binh/engine';
import { satTaiTru } from './ThanSat';
import { lopHanh } from './TuViChart'; // đợt 14 — cùng bảng màu ngũ hành .tv-hanh--* với lá số Tử Vi

const TRU = [
  { key: 'nien', label: 'Niên trụ', sub: 'Gốc rễ · tổ tiên' },
  { key: 'nguyet', label: 'Nguyệt trụ', sub: 'Mái nhà · nguyệt lệnh' },
  { key: 'nhat', label: 'Nhật trụ', sub: 'Chính mình' },
  { key: 'thoi', label: 'Thời trụ', sub: 'Con cháu · hậu vận' },
] as const;

/** Ngũ hành của 10 thiên can và 12 địa chi (bảng kinh điển) — tô màu tên trụ (đợt 14) */
const HANH_CAN: Record<string, string> = {
  Giáp: 'Mộc', Ất: 'Mộc', Bính: 'Hỏa', Đinh: 'Hỏa', Mậu: 'Thổ', Kỷ: 'Thổ',
  Canh: 'Kim', Tân: 'Kim', Nhâm: 'Thủy', Quý: 'Thủy',
};
const HANH_CHI: Record<string, string> = {
  Tý: 'Thủy', Sửu: 'Thổ', Dần: 'Mộc', Mão: 'Mộc', Thìn: 'Thổ', Tỵ: 'Hỏa',
  Ngọ: 'Hỏa', Mùi: 'Thổ', Thân: 'Kim', Dậu: 'Kim', Tuất: 'Thổ', Hợi: 'Thủy',
};

function CotTru({ chart, p, k }: { chart: Chart; p: Pillar; k: keyof Chart['tuTru'] }) {
  const sat = satTaiTru(chart, k);
  // Đợt 14 — badge DỤNG: trụ có can hoặc tàng can mang hành dụng thần
  const hanhDung = chart.dungThan?.dungThan;
  const coDungThan = !!hanhDung && (HANH_CAN[p.can] === hanhDung || p.tangCan.some((tc) => HANH_CAN[tc] === hanhDung));
  // Đợt 14 — trường sinh của NHẬT can tại chi trụ này (khác "Trường sinh" của can trụ); thiếu dữ liệu → ẩn
  const tsNhat = chart.nhatCanTruongSinh?.[p.chi];
  return (
    <div className="tru">
      {coDungThan && hanhDung && (
        <span className="tru-badge-dung" title={`Trụ chứa hành ${hanhDung} (can hoặc tàng can) — hành Dụng thần của lá số`}>
          DỤNG
        </span>
      )}
      <div className={`tru-can ${lopHanh(HANH_CAN[p.can])}`}>{p.can}</div>
      <div className="tru-thap-than">{p.thapThan}</div>
      <div className={`tru-chi ${lopHanh(HANH_CHI[p.chi])}`}>{p.chi}</div>
      {tsNhat && (
        <div className="tru-ts-nhat" title={`12 cung trường sinh của nhật can ${chart.tuTru.nhat.can} tại chi ${p.chi}`}>
          Nhật can: {tsNhat}
        </div>
      )}
      <div className="tru-tang">
        {p.tangCan.map((tc, i) => (
          <span key={tc + i} className={`tang-can ${lopHanh(HANH_CAN[tc])} ${i === 0 ? 'tang-can--chinh' : 'tang-can--phu'}`}>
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
