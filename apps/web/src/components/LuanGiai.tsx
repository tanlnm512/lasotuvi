import type { Chart } from '@tu-binh/engine';

export function LuanGiai({ chart }: { chart: Chart }) {
  return (
    <section className="card">
      <h2>Luận giải chuyên sâu</h2>
      <p className="muted">
        Phần kỹ thuật: thuật ngữ Tử Bình + dẫn chiếu rules. "Dữ kiện kinh điển" = bảng tất định,
        "diễn giải heuristic" = phần mềm có tham số (xem SOURCES.md). Đọc phần Tự sự ở trên nếu bạn
        muốn ngôn ngữ thường ngày.
      </p>
      {chart.luanGiai.map((d, i) => (
        <div key={i} className="luan-doan">
          <h3>◈ {d.chuDe}</h3>
          <p>{d.vanBan}</p>
          <span className={`rule-tag ${d.loai}`}>
            {d.loai === 'data' ? 'dữ kiện kinh điển' : 'diễn giải heuristic'} · {d.ruleId}
          </span>
        </div>
      ))}
    </section>
  );
}
