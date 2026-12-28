import type { Chart, ThanSatLine } from '@tu-binh/engine';

const TRU: Array<[keyof Chart['tuTru'], string]> = [
  ['nien', 'Năm'],
  ['nguyet', 'Tháng'],
  ['nhat', 'Ngày'],
  ['thoi', 'Giờ'],
];

const NHOM: Array<[ThanSatLine['loai'], string, string]> = [
  ['cat', 'Cát thần', 'ts-cat'],
  ['trung', 'Trung tính', 'ts-trung'],
  ['hung', 'Hung thần', 'ts-hung'],
];

/** Tên các sát nằm đúng tại một trụ — để gắn nhãn nhỏ trong ô trụ (không tính Không Vong vì nghĩa khác) */
export function satTaiTru(chart: Chart, key: keyof Chart['tuTru']): string[] {
  const nhan = TRU.find(([k]) => k === key)![1];
  return chart.thanSat
    .filter((t) => !t.ten.includes('Không Vong') && t.truChua.includes(nhan))
    .map((t) => t.ten.replace(/ \(.*?\)/g, ''));
}

/** Nhãn ngắn của mức kiểm chứng — nhãn đầy đủ + chỗ lệch nằm trong tooltip */
const NHAN_CAP: Record<string, string> = {
  'cổ thư + nguồn Việt (khớp)': 'cổ thư + Việt, khớp',
  'cổ thư + nguồn Việt (có chỗ lệch)': 'cổ thư + Việt, có lệch',
  'chỉ cổ thư': 'chỉ cổ thư',
  'chỉ nguồn Việt (≥2 nguồn)': 'chỉ nguồn Việt ≥2',
  'chỉ nguồn Việt (1 nguồn)': 'chỉ nguồn Việt, 1 nguồn',
  'nguồn hiện đại ≥2 (chưa có cổ thư)': 'hiện đại ≥2, chưa cổ thư',
};

export function ThanSat({ chart }: { chart: Chart }) {
  if (!chart.thanSat.length) return null;
  return (
    <section className="card">
      <h2>Thần sát</h2>
      <p className="muted">
        Lớp tham khảo bên cạnh cấu trúc chính — bảng tra có nguồn (cổ thư 《三命通會》《淵海子平》 + nguồn Việt), mỗi dòng
        ghi mức kiểm chứng (di chuột lên nhãn để xem chỗ lệch giữa các nguồn). Không lấy một sao để kết luận.
      </p>
      <div className="ts-bang">
        {NHOM.map(([loai, ten, lop]) => {
          const ds = chart.thanSat.filter((t) => t.loai === loai);
          if (!ds.length) return null;
          return (
            <div key={loai} className={`ts-nhom ${lop}`}>
              <h3>{ten}</h3>
              <ul>
                {ds.map((t, i) => {
                  const tru = t.truChua;
                  const khongVong = t.ten.includes('Không Vong');
                  return (
                    <li key={i}>
                      <b>{t.ten}</b>
                      <span className="ts-kq">{t.ketQua}</span>
                      <span className="ts-tra">tra {t.tra}</span>
                      <span
                        className={`ts-cap${t.capDo.includes('1 nguồn') ? ' ts-cap-it' : t.capDo.includes('lệch') ? ' ts-cap-lech' : ''}`}
                        title={`${t.capDo}.${t.bienThe ? `\n${t.bienThe}` : ''}\n${t.nguon}`}
                      >
                        {NHAN_CAP[t.capDo] ?? t.capDo}
                      </span>
                      {tru.length > 0 && (
                        <span className="ts-tru">{khongVong ? `chi không vong rơi vào trụ ${tru.join(', ')}` : `nằm ở trụ ${tru.join(', ')}`}</span>
                      )}
                    </li>
                  );
                })}
              </ul>
            </div>
          );
        })}
      </div>
    </section>
  );
}
