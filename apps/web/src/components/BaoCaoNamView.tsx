import type { BaoCaoNam, Chart } from '@tu-binh/engine';

const HAN_CAN: Record<string, string> = {
  Giáp: '甲', Ất: '乙', Bính: '丙', Đinh: '丁', Mậu: '戊',
  Kỷ: '己', Canh: '庚', Tân: '辛', Nhâm: '壬', Quý: '癸',
};
const HAN_CHI: Record<string, string> = {
  Tý: '子', Sửu: '丑', Dần: '寅', Mão: '卯', Thìn: '辰', Tỵ: '巳',
  Ngọ: '午', Mùi: '未', Thân: '申', Dậu: '酉', Tuất: '戌', Hợi: '亥',
};
const HAN_HANH: Record<string, string> = { Kim: '金', Mộc: '木', Thủy: '水', Hỏa: '火', Thổ: '土' };

/** Vẽ quẻ 6 hào (từ hào 6 trên xuống hào 1 dưới); `dong` = vị trí hào động cần tô (0 = không có) */
export function Hex({ hao, dong }: { hao: number[]; dong: number }) {
  // hiển thị từ hào 6 (trên) xuống hào 1 (dưới)
  return (
    <div className="bc-hex">
      {[5, 4, 3, 2, 1, 0].map((i) => (
        <div key={i} className={`bc-hl ${hao[i] === 1 ? 'yang' : 'yin'} ${i + 1 === dong ? 'moving' : ''}`}>
          <i /><i />
        </div>
      ))}
    </div>
  );
}

export function BaoCaoNamView({
  chart,
  baoCao: bc,
  onXemQue,
}: {
  chart: Chart;
  baoCao: BaoCaoNam;
  /** Mở trang tra cứu Kinh Dịch ở quẻ này (không có thì không hiện nút) */
  onXemQue?: (so: number) => void;
}) {
  const truKeys = [
    ['nien', 'Năm · gốc rễ'], ['nguyet', 'Tháng · nghề nghiệp'],
    ['nhat', 'Ngày · bản thân'], ['thoi', 'Giờ · đầu ra'],
  ] as const;

  return (
    <div className="bc">
      {/* ---- HERO ---- */}
      <div className="bc-hero">
        <div>
          <p className="bc-kicker">
            {chart.input.gender === 'nam' ? 'Nam' : 'Nữ'} mạng {chart.tuTru.nien.can} {chart.tuTru.nien.chi} · Khải luận lưu niên
          </p>
          <h1 className="bc-title">
            {bc.namCanChi.split(' ')[0]} {bc.namCanChi.split(' ')[1]}{' '}
            <span className="bc-seal-ink">{bc.nam}</span>
          </h1>
          <p className="bc-tagline">
            Khải luận năm theo Tử Bình — tự động từ engine có nguồn: tương tác lưu niên, lực ngũ hành,
            mười hai tháng và quẻ năm (Mai Hoa mệnh–vận).
          </p>
          <div className="bc-chips">
            <span className="v-chip">Dụng thần bản mệnh: <b>{chart.dungThan.dungThan}</b></span>
            <span className="v-chip">Thân: <b>{chart.thanCuongNhuoc.verdict === 'cuong' ? 'Cường' : chart.thanCuongNhuoc.verdict === 'nhuoc' ? 'Nhược' : 'Cân bằng'} ({chart.thanCuongNhuoc.diem})</b></span>
            <span className="v-chip">Đại vận hiện tại: <b>{bc.toHopNam.find((t) => t.truCung.startsWith('Đại vận'))?.truCung.split(' ')[1] ?? '—'}</b></span>
            <span className="v-chip">Quẻ năm: <b>{bc.que.tenQue.split(' ')[1] ?? bc.que.tenQue}</b></span>
          </div>
        </div>
        <div className="bc-seal-block">
          <svg className="bc-seal" width="140" height="140" viewBox="0 0 150 150" role="img" aria-label={`Ấn triện ${bc.namCanChi}`}>
            <rect x="4" y="4" width="142" height="142" rx="14" fill="#b23a2c" />
            <rect x="16" y="16" width="118" height="118" rx="8" fill="none" stroke="#f4f1e6" strokeOpacity="0.55" strokeWidth="2" />
            <text x="75" y="66" textAnchor="middle" fontSize="44" fontWeight="600" fill="#f4f1e6">
              {HAN_CAN[bc.namCanChi.split(' ')[0]]}
            </text>
            <text x="75" y="122" textAnchor="middle" fontSize="44" fontWeight="600" fill="#f4f1e6">
              {HAN_CHI[bc.namCanChi.split(' ')[1]]}
            </text>
          </svg>
          <span className="bc-seal-cap">Ấn triện · {bc.nam}</span>
        </div>
      </div>

      {/* ---- TƯ TRỤ ---- */}
      <section className="bc-sec">
        <h2 className="bc-h2">Tứ Trụ bản mệnh</h2>
        <div className="bc-pillars">
          {truKeys.map(([key, label]) => {
            const p = chart.tuTru[key];
            const laNhat = key === 'nhat';
            return (
              <div key={key} className={`bc-pillar ${laNhat ? 'is-day' : ''}`}>
                {laNhat && <span className="bc-flag">Nhật chủ</span>}
                <span className="p-tag">{label}</span>
                <span className="p-han">{HAN_CAN[p.can]}</span>
                <span className="p-han chi">{HAN_CHI[p.chi]}</span>
                <span className="p-ten">{p.can} {p.chi}</span>
                <span className="p-sub">{p.thapThan} · tàng {p.tangCan.join(', ')}</span>
                <span className="p-nap">{p.naAm}</span>
              </div>
            );
          })}
        </div>
      </section>

      {/* ---- MA TRẬN LƯU NIÊN ---- */}
      <section className="bc-sec">
        <h2 className="bc-h2">Ma trận lưu niên ↔ tứ trụ gốc</h2>
        <div className="bc-tablewrap">
          <table className="bc-table">
            <thead>
              <tr><th>Trụ so với năm {bc.namCanChi}</th><th>Thiên can</th><th>Địa chi</th><th>Đọc</th></tr>
            </thead>
            <tbody>
              {bc.toHopNam.map((t) => (
                <tr key={t.truCung}>
                  <td>{t.truCung}</td>
                  <td>{t.canNhan}</td>
                  <td>{t.chiNhan}</td>
                  <td>{t.doc}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="bc-forces">
          {bc.lucNguHanh.map((l) => (
            <div key={l.hanh} className="bc-force">
              <div className="f-top">
                <span className="f-han">{HAN_HANH[l.hanh]}</span>
                <span className="f-name">{l.hanh} ×{l.so}</span>
              </div>
              <div className="f-label">{l.nhan}</div>
              <p>{l.text}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ---- VÒNG 12 THÁI TUẾ LƯU NIÊN ---- */}
      {bc.thaiTue?.saoNam && (
        <section className="bc-sec">
          <h2 className="bc-h2">Vòng 12 Thái Tuế — năm {bc.nam}</h2>
          <p className="bc-tt-sao">
            Tuổi <b>{bc.thaiTue.chiNamSinh}</b>, năm {bc.namCanChi} rơi vào cung{' '}
            <b>{bc.thaiTue.saoNam.ten}</b> <span lang="zh">{bc.thaiTue.saoNam.tenHan}</span>
            {bc.thaiTue.saoNam.tenKhac.length > 0 && <em> (nguồn Tử Vi gọi: {bc.thaiTue.saoNam.tenKhac.join(', ')})</em>}
            {bc.thaiTue.saoNam.coThuXacNhan ? '' : ' — vị trí này cổ thư đã tra không nêu, theo bảng nguồn Việt'}
            {bc.thaiTue.saoNam.yNghia ? `. Ý nghĩa (nguồn Việt): ${bc.thaiTue.saoNam.yNghia}.` : '.'}
          </p>
          <div className="bc-tt-ring">
            {bc.thaiTue.viTri.map((v) => (
              <div key={v.khoangCach} className={`bc-tt${v.chi === bc.thaiTue.chiNamXem ? ' bc-tt-hien-tai' : ''}`}>
                <span className="chi">{v.chi}</span>
                <span className="ten">{v.ten}</span>
                <span className="han" lang="zh">{v.tenHan}</span>
              </div>
            ))}
          </div>
          <p className="bc-tt-ghichu">
            Bảng 12 vị trí tính từ chi tuổi: 19 nguồn Việt đồng thuận; 6/12 vị trí (Thái Tuế, Tang Môn, Quan Phù, Tử Phù, Điếu Khách, Bệnh Phù)
            được 《三命通會》卷三 xác nhận. Ý nghĩa từng sao là diễn giải tham khảo (METHOD-HEURISTIC).
          </p>
        </section>
      )}

      {/* ---- BỐN PHƯƠNG DIỆN ---- */}
      <section className="bc-sec">
        <h2 className="bc-h2">Bốn phương diện</h2>
        <div className="bc-domains">
          {bc.phongDien.map((d) => (
            <div key={d.ten} className="bc-dom">
              <h3>{d.ten}</h3>
              <div className="bc-grp"><p className="bc-glabel">Cơ hội</p><p>{d.coHoi.join(' ')}</p></div>
              <div className="bc-grp"><p className="bc-glabel cold">Rủi ro</p><p>{d.ruiRo.join(' ')}</p></div>
              <div className="bc-grp"><p className="bc-glabel ink">Hành động</p><p>{d.hanhDong.join(' ')}</p></div>
            </div>
          ))}
        </div>
        <p className="bc-note">⚠ Bốn phương diện sinh TỰ ĐỘNG từ dữ kiện (heuristic) — tham khảo nhanh, không thay bài luận tay.</p>
      </section>

      {/* ---- MA TRẬN 12 THÁNG ---- */}
      <section className="bc-sec">
        <h2 className="bc-h2">Ma trận 12 tháng (theo tiết khí)</h2>
        <div className="bc-mstrip">
          {bc.thang12.map((t) => (
            <div
              key={t.chi + t.thu}
              className={`bc-ms ${
                t.sao === 5 ? 'best' : t.sao === 4 ? 'good' : t.sao === 3 ? 'mid' : t.sao === 2 ? 'def' : 'worst'
              }`}
            >
              <span className="n">{String(t.thu).padStart(2, '0')}</span>
              <span className="z">{HAN_CHI[t.chi]}</span>
            </div>
          ))}
        </div>
        <div className="bc-tablewrap">
          <table className="bc-table">
            <thead>
              <tr><th>Tháng</th><th>Cửa sổ (≈)</th><th>Tương tác với lá số</th><th>Khí vận</th><th>Lệnh hành động</th></tr>
            </thead>
            <tbody>
              {bc.thang12.map((t) => (
                <tr key={t.chi + t.thu}>
                  <td>{t.can} {t.chi}</td>
                  <td>{t.batDau} – {t.ketThuc}</td>
                  <td>{t.tuongTac.map((x) => x.noiDung).join('; ') || 'Vô tương tác'}</td>
                  <td>{'★'.repeat(t.sao)}<br /><small>{t.tenNhan}</small></td>
                  <td>{t.luuY}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="bc-callouts">
          <div className="bc-callout best">
            <h3>Ba tháng vượng nhất</h3>
            <ol>{bc.topVuong.map((t) => <li key={t.chi}><b>{t.can} {t.chi}</b> ({t.batDau}–{t.ketThuc}) — {t.luuY}</li>)}</ol>
          </div>
          <div className="bc-callout worst">
            <h3>Ba tháng xấu nhất</h3>
            <ol>{bc.topXau.map((t) => <li key={t.chi}><b>{t.can} {t.chi}</b> ({t.batDau}–{t.ketThuc}) — {t.luuY}</li>)}</ol>
          </div>
        </div>
      </section>

      {/* ---- QUẺ NĂM ---- */}
      <section className="bc-sec">
        <h2 className="bc-h2">Quẻ năm (Mai Hoa mệnh–vận)</h2>
        <div className="bc-que">
          <div className="bc-hexwrap">
            <div className="bc-hexcard">
              <Hex hao={bc.que.hao} dong={bc.que.dongHao} />
              <p className="bc-hexname">{bc.que.tenQue}</p>
              <p className="bc-hexsub">Thượng {bc.que.thuong.ten} ({bc.que.thuong.hanh}) · Hạ {bc.que.ha.ten} ({bc.que.ha.hanh}) · Quẻ {bc.que.soQue}</p>
            </div>
            <div className="bc-arrow">→ <small>{bc.que.dongHao === 6 ? 'Thượng' : `${bc.que.dongHao}`} hào động</small></div>
            <div className="bc-hexcard ghost">
              <Hex hao={bc.que.hao.map((h, i) => (i + 1 === bc.que.dongHao ? (h === 1 ? 0 : 1) : h))} dong={0} />
              <p className="bc-hexname">{bc.que.bienTen}</p>
              <p className="bc-hexsub">Quẻ biến</p>
            </div>
          </div>
          <div className="bc-que-copy">
            <p className="bc-qlabel">Quẻ từ <span lang="zh">{bc.que.queTuHan}</span></p>
            <p>{bc.que.queTu}</p>
            <p className="bc-qlabel">Đại tượng <span lang="zh">{bc.que.daiTuongHan}</span></p>
            <p>{bc.que.daiTuong}</p>
            <p className="bc-qlabel">
              Hào động — {bc.que.dongHaoLabel} <span lang="zh">{bc.que.dongHaoTuHan}</span>
            </p>
            <p>{bc.que.dongHaoTu}</p>
            {bc.que.dongTieuTuongHan && (
              <>
                <p className="bc-qlabel">Tiểu tượng <span lang="zh">{bc.que.dongTieuTuongHan}</span></p>
                <p>{bc.que.dongTieuTuong}</p>
              </>
            )}
            <p className="bc-qlabel">Thoán truyện <span lang="zh">{bc.que.thoanHan.join('')}</span></p>
            {bc.que.thoan.length === bc.que.thoanHan.length && bc.que.thoan.some(Boolean) ? (
              <p>{bc.que.thoan.join(' ')}</p>
            ) : (
              <p className="bc-chua-dich">Nguyên văn Thoán truyện — chưa có bản dịch tham khảo.</p>
            )}
            <p className="bc-qlabel">Thoán truyện quẻ biến <span lang="zh">{bc.que.bienThoanHan.join('')}</span></p>
            {bc.que.bienThoan.length === bc.que.bienThoanHan.length && bc.que.bienThoan.some(Boolean) ? (
              <p>{bc.que.bienThoan.join(' ')}</p>
            ) : (
              <p className="bc-chua-dich">Nguyên văn Thoán truyện — chưa có bản dịch tham khảo.</p>
            )}
            <p className="bc-qlabel">Quẻ ý (đại ý)</p>
            <p>{bc.que.daiY}</p>
            <p className="bc-qlabel">Thể – Dụng</p>
            <p>
              Dụng: <strong>{bc.que.dung.ten} ({bc.que.dung.hanh})</strong> — Thể: <strong>{bc.que.the.ten} ({bc.que.the.hanh})</strong>.{' '}
              {bc.que.nhanTheDung}
            </p>
            <p className="bc-qlabel">Công thức</p>
            <p>{bc.que.congThuc}</p>
            {onXemQue && (
              <p className="kd-xem-them">
                <button type="button" className="kd-btn" onClick={() => onXemQue(bc.que.soQue)}>
                  Xem trọn quẻ {bc.que.soQue} (hào từ, tiểu tượng, văn ngôn)
                </button>
                {bc.que.bienSo !== bc.que.soQue && (
                  <button type="button" className="kd-btn" onClick={() => onXemQue(bc.que.bienSo)}>
                    Xem trọn quẻ biến {bc.que.bienSo}
                  </button>
                )}
              </p>
            )}
          </div>
        </div>
      </section>

      {/* ---- SÁU LUẬT ---- */}
      <section className="bc-sec">
        <h2 className="bc-h2">Sáu luật của năm</h2>
        <div className="bc-laws">
          {bc.luat.map((l, i) => (
            <div key={i} className="bc-law"><b>{String(i + 1).padStart(2, '0')}</b><p>{l}</p></div>
          ))}
        </div>
      </section>

      <p className="bc-legal">
        Báo cáo sinh TỰ ĐỘNG từ engine (chấm tháng & dụng thần là heuristic theo tài liệu thuật toán §12 —
        tham khảo, không thay bài luận tay). Quy tắc cổ điển có nguồn trong SOURCES.md.
      </p>
    </div>
  );
}
