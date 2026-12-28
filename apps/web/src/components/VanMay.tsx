import type { Chart } from '@tu-binh/engine';

export function VanMay({ chart }: { chart: Chart }) {
  return (
    <section className="card">
      <h2>
        Đại Vận <span className={chart.vanMay.huongDaiVan === 'thuận' ? 'badge thuan' : 'badge nghich'}>
          {chart.vanMay.huongDaiVan.toUpperCase()}
        </span>
      </h2>
      <p className="muted">{chart.vanMay.lyDo}</p>
      <table className="bang">
        <thead>
          <tr>
            <th>Vận</th>
            <th>Can chi</th>
            <th>Tuổi</th>
            <th>Năm</th>
          </tr>
        </thead>
        <tbody>
          {chart.vanMay.daiVan.map((dv) => (
            <tr key={dv.chiSo}>
              <td>{dv.chiSo}</td>
              <td className="can-chi-cell">{dv.canChi}</td>
              <td>
                {dv.startAge}–{dv.endAge}
              </td>
              <td>
                {dv.startYear}–{dv.endYear}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <h3>Lưu niên — đại vận đầu ({chart.vanMay.daiVan[0]?.canChi})</h3>
      <div className="luu-nien">
        {chart.vanMay.luuNien.map((ln) => (
          <div key={ln.nam} className="luu-nien-chip">
            <strong>{ln.canChi}</strong>
            <span>
              {ln.nam} · {ln.tuoi} tuổi
            </span>
          </div>
        ))}
      </div>
    </section>
  );
}
