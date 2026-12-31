import { useState } from 'react';
import type { ReactElement } from 'react';
import type { BaiLuanTuVi, ManhBaiLuan } from '@tu-binh/engine';

/** Một mảnh bài luận = một câu cổ thư CÓ SẢN của buildLuanGiaiTuVi mà máy chọn và xếp.
 *  Thanh trái tô theo tone (chỉ cát/hung — tái dùng màu `tt-dong--cat`/`tt-dong--hung` của Tóm tắt);
 *  chip "đã đối chiếu máy" khi engine đối chiếu cơ học khớp; chip "cùng ý ×N" khi quy ước khử trùng
 *  đã gộp N câu cùng điều kiện của các sách khác. Mở ra thấy nguyên văn Hán + dòng nguồn để truy ngược. */
function ManhKhoc({ m }: { m: ManhBaiLuan }): ReactElement {
  return (
    <div className={`bl-manh${m.tone === 'cat' ? ' tt-dong--cat' : m.tone === 'hung' ? ' tt-dong--hung' : ''}`}>
      <div className="bl-manh-dau">
        <strong>{m.chuDe}</strong>
        {m.tone !== 'trung' && <span className={`bl-tone bl-tone--${m.tone}`}>{m.tone === 'cat' ? 'cát' : 'hung'}</span>}
        {m.trangThai === 'khớp' && <span className="vn-chip">đã đối chiếu máy</span>}
        {m.cungNguon > 1 && (
          <span className="vn-chip" title="Số câu cùng điều kiện của các sách khác đã được gộp — quy ước khử trùng">
            cùng ý ×{m.cungNguon}
          </span>
        )}
      </div>
      <p className="tvl-van-ban bl-manh-van">{m.vanBan}</p>
      <details className="vn-nguon">
        <summary>Nguyên văn + nguồn</summary>
        <blockquote>
          <p lang="zh" className="tvl-van-ban">
            {m.trich}
          </p>
          {m.dieuKien && m.dieuKien.length > 0 && (
            <div className="tvl-dieu-kien-khung">
              <div className="tvl-dieu-kien-tieu-de">Đối chiếu vế điều kiện (tự động)</div>
              <ul className="tvl-dieu-kien">
                {m.dieuKien.map((dk, i) => (
                  <li key={i}>{dk}</li>
                ))}
              </ul>
            </div>
          )}
          {m.bienThe && m.bienThe.length > 0 && (
            <ul className="tvl-bien-the">
              {m.bienThe.map((bt, i) => (
                <li key={i} className={bt.dung === true ? 'tvl-bien-the--dung' : bt.dung === false ? 'tvl-bien-the--sai' : 'tvl-bien-the--khong'}>
                  <span className="tvl-bien-the-dau">{bt.dung === true ? '✓' : bt.dung === false ? '✗' : '·'}</span>
                  {bt.moTa}
                  {bt.ketQua.length > 0 && <span className="tvl-bien-the-kq"> — {bt.ketQua.join(' · ')}</span>}
                </li>
              ))}
            </ul>
          )}
          <div className="vn-nguon-lead">
            {m.nguon} (dòng {m.dong})
          </div>
          {m.ketLuan && <p className="tvl-ket-luan">Kết luận (phần chữ Hán của câu): {m.ketLuan}</p>}
          {m.ghiChu && <p className="tvl-ghi-chu">ghi chú: {m.ghiChu}</p>}
        </blockquote>
      </details>
    </div>
  );
}

/** Khối "Bài luận — đọc 5 phút" của lá số Tử Vi (đợt 15) — đặt sau Tóm tắt, trước bảng lá.
 *  METHOD-HEURISTIC: máy CHỌN và XẾP thứ tự các câu cổ thư đã có nguồn của engine, không sinh câu mới;
 *  2 chế độ xem (theo chủ đề / theo 12 cung — cùng một pool mảnh, chỉ khác cách nhóm) + đại hạn + vận năm. */
export function BaiLuanTuViView({ baiLuan }: { baiLuan: BaiLuanTuVi }): ReactElement {
  const [mode, setMode] = useState<'chu-de' | 'theo-cung'>('chu-de');
  const chuong = mode === 'chu-de' ? baiLuan.chuDe : baiLuan.theoCung;
  return (
    <details className="card bl-khoi" open>
      <summary>
        <h2>Bài luận — đọc 5 phút</h2>
      </summary>
      <p className="muted tt-ghi-chu">
        METHOD-HEURISTIC: máy chọn và xếp thứ tự các câu cổ thư đã có nguồn của engine — không sinh câu mới; quy ước
        chọn in ở dưới, mỗi mảnh truy ngược được về nguồn.
      </p>
      <div className="bl-che-do" role="group" aria-label="Chế độ xem">
        <button type="button" className={`bl-nut${mode === 'chu-de' ? ' bl-nut--chon' : ''}`} onClick={() => setMode('chu-de')}>
          Theo chủ đề
        </button>
        <button type="button" className={`bl-nut${mode === 'theo-cung' ? ' bl-nut--chon' : ''}`} onClick={() => setMode('theo-cung')}>
          Theo 12 cung
        </button>
      </div>
      <dl className="bl-khai-quat">
        {baiLuan.khaiQuat.map((k, i) => (
          <div key={i} className="bl-khai-quat-dong">
            <dt>{k.ten}</dt>
            <dd>{k.giaTri}</dd>
          </div>
        ))}
      </dl>
      {chuong
        .filter((c) => c.cacManh.length > 0) // chương rỗng (cùng ý engine) thì ẩn hẳn, không in tiêu đề kh
        .map((c) => (
          <details key={c.key} className="bl-chuong" open>
            <summary>
              <h3>
                {c.ten} <span className="bl-dem">{c.cacManh.length}</span>
              </h3>
            </summary>
            <div className="bl-chuong-than">
              {c.cacManh.map((m) => (
                <ManhKhoc key={`${m.id}@${m.cungChi ?? ""}`} m={m} />
              ))}
            </div>
          </details>
        ))}

      <h3>Đại hạn</h3>
      {baiLuan.daiHan.map((v) => (
        <details key={`${v.tuoiBatDau}-${v.chiCung}`} className="bl-van">
          <summary>
            Đại hạn {v.tuoiBatDau}–{v.tuoiKetThuc} tuổi — {v.tenCung} ({v.chiCung})
            {v.cacManh.length > 0 && <span className="bl-dem">{v.cacManh.length}</span>}
          </summary>
          <div className="bl-chuong-than">
            {v.cacManh.map((m) => (
              <ManhKhoc key={`${m.id}@${m.cungChi ?? ""}`} m={m} />
            ))}
            {v.luanHanQuan3.length > 0 && (
              <div className="bl-han3">
                {v.luanHanQuan3.map((q) => (
                  <div key={q.id} className="bl-han3-dong">
                    <code lang="zh">{q.chuHan}</code> — {q.dich}
                    {q.tone !== 'trung' && (
                      <span className={`bl-tone bl-tone--${q.tone}`}>{q.tone === 'cat' ? 'cát' : 'hung'}</span>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        </details>
      ))}

      <h3>Vận năm</h3>
      {baiLuan.luuNien.map((n) => (
        <div key={n.nam} className="bl-nam">
          <h4 className="bl-nam-dau">
            {n.nam} {n.canChi} (tuổi {n.tuoi}) — Thái Tuế ở {n.tenCung}/{n.chiCung}
          </h4>
          {n.cacManh.map((m) => (
            <ManhKhoc key={`${m.id}@${m.cungChi ?? ""}`} m={m} />
          ))}
        </div>
      ))}

      <details className="bl-quy-uoc">
        <summary>Quy ước chọn &amp; điểm ưu tiên (METHOD-HEURISTIC)</summary>
        <ul>
          {baiLuan.quyUoc.map((q, i) => (
            <li key={i}>{q}</li>
          ))}
        </ul>
      </details>
    </details>
  );
}
