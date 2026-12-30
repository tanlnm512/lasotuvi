import type { ReactElement } from 'react';
import type { Chart, LaSoTuVi, LuanGiaiTuVi } from '@tu-binh/engine';

/** Nhãn tiếng Việt của verdict thân cường/nhược (giống dòng "Thân:" ở Tứ Trụ) */
const NHAN_VERDICT: Record<string, string> = { cuong: 'CƯỜNG', nhuoc: 'NHƯỢC', can_bang: 'CÂN BẰNG' };

/** Câu đầu của một văn bản CÓ SẢN — METHOD-HEURISTIC: máy chỉ CHỌN câu, không sinh câu mới */
function cauDau(t: string): string {
  if (!t) return '';
  const vi = t.search(/[.!?…](\s|$)|\n/);
  if (vi < 0) return t.trim();
  const doan = t[vi] === '\n' ? t.slice(0, vi) : t.slice(0, vi + 1);
  return doan.trim();
}

interface MucTomTat {
  /** Nhãn nguồn ngắn in trước câu (id đoạn / tên trường của engine) */
  nguon: string;
  text: string;
  tone?: 'cat' | 'hung' | 'trung';
}

/** METHOD-HEURISTIC — chọn máy TỐI ĐA 7 bullet (mỗi bullet 1 câu, cắt câu đầu của văn bản có sẵn) từ kết luận có nguồn;
 *  ưu tiên: verdict → mùa/trạng thái → cách cục khớp → cảnh báo → Mệnh theo địa chi;
 *  lá thiếu trường nào (vd lá Tử Vi không có thanCuongNhuoc) thì bullet đó tự ẩn, không thay bằng câu suy đoán.
 *  `luanGiaiTuVi` chỉ có ở nhánh Tử Vi — nguồn của bullet cách cục khớp (dot7.cachCuc) và Mệnh theo địa chi (dot7.menhChi). */
export function chonMuc(chart: Chart | LaSoTuVi, luanGiaiTuVi: LuanGiaiTuVi | null | undefined): MucTomTat[] {
  const muc: MucTomTat[] = [];
  // Các trường TỬ BÌNH — lá Tử Vi không có, probe qua Partial (thiếu → tự ẩn)
  const tb = chart as Partial<Chart>;

  // 1 — Verdict cường/nhược + dụng thần (ghép 1 dòng)
  const tn = tb.thanCuongNhuoc;
  const dt = tb.dungThan;
  if (tn?.verdict && dt?.dungThan) {
    muc.push({
      nguon: 'than-cuong-nhuoc + dung-than',
      text: `Thân ${NHAN_VERDICT[tn.verdict] ?? tn.verdict}${tn.diem !== undefined ? ` (điểm ${tn.diem})` : ''} — dụng thần ${dt.dungThan}.`,
    });
  }

  // 2 — Vượng tượng: mùa + trạng thái của nhật can (kèm đắc lệnh khi có)
  const vt = tb.vuongTuong;
  if (vt?.mua && vt?.trangThai) {
    const dacLenh = tn?.chiTiet?.dacLenh?.trangThai;
    muc.push({
      nguon: 'vuong-tuong',
      text: `Nhật can mùa ${vt.mua}: ${vt.trangThai}${dacLenh ? ` — đắc lệnh: ${dacLenh}` : ''}.`,
    });
  }

  // 3 — Cách cục KHỚP từ dot7 của luận giải Tử Vi (tối đa 2; khớp = cát theo quy ước trangThai chung của luận giải)
  const cachKhop = (luanGiaiTuVi?.dot7?.cachCuc ?? []).filter((d) => d.trangThai === 'khớp').slice(0, 2);
  for (const d of cachKhop) muc.push({ nguon: d.id, text: cauDau(d.chuDe), tone: 'cat' });

  // 4 — Cảnh báo của engine (nếu có)
  for (const w of tb.canhBao ?? []) muc.push({ nguon: 'canh-bao', text: cauDau(w), tone: 'hung' });

  // 5 — Kết luận Mệnh theo địa chi của dot7 — 得地合格诀 + 失陷破格诀 (tối đa 2; đoạn không có trường tone
  //     nên KHÔNG tô màu, không giả tone; dot7.menhChi rỗng → bỏ)
  const menhChi = (luanGiaiTuVi?.dot7?.menhChi ?? []).slice(0, 2);
  for (const d of menhChi) muc.push({ nguon: d.id, text: cauDau(d.chuDe) });

  return muc.slice(0, 7);
}

/** Khối "Tóm tắt lá số" — đặt ĐẦU tab Lập lá số, render cho CẢ hai loại lá:
 *  lá Tử Bình hiện verdict/vượng tượng/cảnh báo; lá Tử Vi hiện cách cục khớp + Mệnh theo địa chi của dot7 (đợt 14).
 *  METHOD-HEURISTIC: chọn máy từ kết luận có nguồn của engine, không sinh câu mới; thiếu dữ liệu thì bullet tự ẩn */
export function TomTatLaSo({
  chart,
  luanGiaiTuVi,
}: {
  chart: Chart | LaSoTuVi;
  /** Luận giải Tử Vi đã nạp (App truyền; nhánh Tử Bình luôn null → bullet dot7 tự ẩn) */
  luanGiaiTuVi?: LuanGiaiTuVi | null;
}): ReactElement | null {
  const muc = chonMuc(chart, luanGiaiTuVi);
  if (muc.length === 0) return null; // chẳng còn bullet nào → ẩn cả khối
  return (
    <details className="card tt-tom-tat" open>
      <summary>
        <h2>Tóm tắt — đọc 10 giây</h2>
      </summary>
      <p className="muted tt-ghi-chu">
        METHOD-HEURISTIC: máy CHỌN từ các kết luận có nguồn của engine (bảng kinh điển, cách cục đợt 7, heuristic có
        ruleId) — mỗi bullet là câu có sẵn, cắt câu đầu, không sinh câu mới.
      </p>
      <ul className="tt-dan">
        {muc.map((m, i) => (
          <li key={i} className={`tt-dong${m.tone ? ` tt-dong--${m.tone}` : ''}`}>
            <span className="tt-nguon">{m.nguon}</span>
            {m.text}
          </li>
        ))}
      </ul>
    </details>
  );
}
