import type { Chart } from '@tu-binh/engine';

export function TuSu({ chart }: { chart: Chart }) {
  return (
    <section className="card tu-su">
      <h2>Tự sự — đọc cho bạn</h2>
      <p className="muted">
        Tổng hợp từ dữ kiện đã tính, viết lại bằng ngôn ngữ thường ngày. Phần chuyên sâu (thuật ngữ +
        dẫn nguồn) nằm bên dưới.
      </p>
      {chart.tuSu.map((s, i) => (
        <div key={i} className="tu-su-doan">
          <h3>{s.tieuDe}</h3>
          {s.noiDung.split('\n\n').map((doan, j) => (
            <p key={j}>{doan}</p>
          ))}
        </div>
      ))}
    </section>
  );
}
