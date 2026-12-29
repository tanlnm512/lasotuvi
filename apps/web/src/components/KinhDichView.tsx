import { useEffect, useState } from 'react';
import type { ChuongTruyen, IdTruyenDocLap, Que, TuLieuQue } from '@tu-binh/engine';
import { layDanhMucKinhDich, layTuLieuQue, layTruyenDocLap, type DanhMucKinhDich } from '../api';
import { Hex } from './BaoCaoNamView';

/** Cache module-level (mẫu CACHE_VAN_THANG của VanNamView) — toggle tab mount/unmount nhiều lần thì
 *  danh-mục + truyện chỉ fetch 1 lần, lần sau dùng lại (tư liệu quẻ theo `so` vẫn nạp riêng từng lần xem) */
let CACHE_DANH_MUC: DanhMucKinhDich | undefined;
type KetQuaTruyen = Awaited<ReturnType<typeof layTruyenDocLap>>;
const CACHE_TRUYEN = new Map<IdTruyenDocLap, KetQuaTruyen>();

/** Danh mục từ cache nếu đã có (lỗi fetch không cache — lần sau thử lại) */
function napDanhMucKinhDich(): Promise<DanhMucKinhDich> {
  return Promise.resolve(CACHE_DANH_MUC ?? layDanhMucKinhDich()).then((d) => {
    CACHE_DANH_MUC = d;
    return d;
  });
}

/** Truyện từ cache nếu đã có, chưa thì fetch và lưu */
function napTruyenDocLap(id: IdTruyenDocLap): Promise<KetQuaTruyen> {
  const daCo = CACHE_TRUYEN.get(id);
  if (daCo) return Promise.resolve(daCo);
  return layTruyenDocLap(id).then((kq) => {
    CACHE_TRUYEN.set(id, kq);
    return kq;
  });
}

/**
 * Trang tra cứu Kinh Dịch: 64 quẻ (quẻ từ, đại tượng, hào từ + tiểu tượng, thoán, văn ngôn)
 * và 5 truyện độc lập của Thập Dực. Chữ Hán là nguyên văn Wikisource; tiếng Việt là bản dịch THAM KHẢO.
 * Mọi tra cứu chạy trên BE — web chỉ hiển thị.
 */
export function KinhDichView({ so, onDoiSo }: { so: number; onDoiSo: (so: number) => void }) {
  const [danhMuc, setDanhMuc] = useState<DanhMucKinhDich | null>(null);
  const [tuLieu, setTuLieu] = useState<TuLieuQue | null>(null);
  const [loi, setLoi] = useState('');
  const [idTruyen, setIdTruyen] = useState<IdTruyenDocLap>('heTuThuong');
  const [truyen, setTruyen] = useState<{ id: IdTruyenDocLap; ten: string; chuong: ChuongTruyen[] } | null>(null);
  const [loiTruyen, setLoiTruyen] = useState('');

  useEffect(() => {
    napDanhMucKinhDich()
      .then(setDanhMuc)
      .catch((e: Error) => setLoi(e.message));
    napTruyenDocLap(idTruyen)
      .then(setTruyen)
      .catch((e: Error) => setLoiTruyen(e.message));
    // chỉ chạy lúc mở trang; đổi truyện xử lý ở xemTruyen()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    let conSong = true;
    setLoi('');
    layTuLieuQue(so)
      .then((kq) => {
        if (conSong) setTuLieu(kq);
      })
      .catch((e: Error) => {
        if (conSong) setLoi(e.message);
      });
    return () => {
      conSong = false;
    };
  }, [so]);

  function xemTruyen(id: IdTruyenDocLap) {
    setIdTruyen(id);
    setLoiTruyen('');
    napTruyenDocLap(id)
      .then(setTruyen)
      .catch((e: Error) => setLoiTruyen(e.message));
  }

  const q: Que | undefined = danhMuc?.que.find((x) => x.so === so);
  const doiTen = (n: number) => {
    if (n >= 1 && n <= 64) onDoiSo(n);
  };

  return (
    <>
      <section className="card">
        <h2>Kinh Dịch — 64 quẻ</h2>

        <div className="kd-toolbar">
          <button type="button" className="kd-btn" onClick={() => doiTen(so - 1)} disabled={so <= 1}>
            ◀ Quẻ trước
          </button>
          <label className="kd-chon">
            Quẻ số{' '}
            <select value={so} onChange={(e) => doiTen(Number(e.target.value))}>
              {danhMuc?.que.map((x) => (
                <option key={x.so} value={x.so}>
                  {x.so}. {x.tenDayDu}
                </option>
              ))}
            </select>
          </label>
          <button type="button" className="kd-btn" onClick={() => doiTen(so + 1)} disabled={so >= 64}>
            Quẻ sau ▶
          </button>
          <input
            type="number"
            className="kd-nhap-so"
            min={1}
            max={64}
            value={so}
            aria-label="Nhập số quẻ"
            onChange={(e) => {
              const n = Number(e.target.value);
              if (n >= 1 && n <= 64) onDoiSo(n);
            }}
          />
        </div>

        {loi && <div className="loi">⚠ {loi}</div>}

        {q && tuLieu && (
          <>
            <div className="kd-head">
              <div className="kd-hexcard">
                <Hex hao={q.hao} dong={0} />
                <p className="kd-ten">{q.tenDayDu}</p>
                <p className="kd-han" lang="zh">
                  {q.tenHan}
                </p>
                <p className="kd-sub">
                  Trên {q.trigramTren} · Dưới {q.trigramDuoi}
                  {q.nguHanh ? ` · thuộc ${q.nguHanh}` : ''}
                </p>
              </div>
              <div className="kd-headcopy">
                <h3 className="kd-h2">Quẻ từ</h3>
                <p className="kd-han" lang="zh">
                  {tuLieu.queTu.queTuHan}
                </p>
                <p className="kd-viet">{tuLieu.queTu.queTu}</p>
                <h3 className="kd-h2">Đại tượng</h3>
                <p className="kd-han" lang="zh">
                  {tuLieu.queTu.daiTuongHan}
                </p>
                <p className="kd-viet">{tuLieu.queTu.daiTuong}</p>
                {tuLieu.queTu.ghiChu && tuLieu.queTu.ghiChu.length > 0 && (
                  <p className="kd-nho">Dị bản: {tuLieu.queTu.ghiChu.join(' · ')}</p>
                )}
                <p className="kd-nho">Đại ý: {q.daiY}</p>
              </div>
            </div>

            <div className="kd-sec">
              <h3 className="kd-h2">Hào từ & tiểu tượng</h3>
              <HaoDanhSach tuLieu={tuLieu} />
            </div>

            <DoanTruyen ten="Thoán truyện" tuLieu={tuLieu} truong="thoan" />
            {tuLieu.vanNgon && <DoanTruyen ten="Văn ngôn" tuLieu={tuLieu} truong="vanNgon" />}

            <p className="kd-nguon">
              Chữ Hán: nguyên văn trang{' '}
              <a href={tuLieu.nguon.url} target="_blank" rel="noreferrer">
                {tuLieu.nguon.trang}
              </a>{' '}
              trên Wikisource (bản cứu {tuLieu.nguon.revid}). Tiếng Việt: bản dịch tham khảo (chưa đối chiếu bản in); 吉/凶 dịch
              là cát/hung.
            </p>
          </>
        )}
      </section>

      <section className="card">
        <h2>Thập Dực — các truyện độc lập</h2>
        <div className="kd-toolbar">
          <label className="kd-chon">
            Truyện{' '}
            <select value={idTruyen} onChange={(e) => xemTruyen(e.target.value as IdTruyenDocLap)}>
              {danhMuc?.truyen.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.ten}
                </option>
              ))}
            </select>
          </label>
          <span className="kd-nho">Thoán truyện và Văn ngôn nằm trong phần từng quẻ ở trên.</span>
        </div>
        {loiTruyen && <div className="loi">⚠ {loiTruyen}</div>}
        {truyen && truyen.id === idTruyen && (
          <>
            {truyen.chuong.map((c, i) => (
              <div key={`${truyen.id}-${i}`} className="kd-sec">
                <h3 className="kd-h2">
                  {truyen.ten} · {c.ten}
                </h3>
                <div className="kd-dong-truyen">
                  {c.han.map((h, k) =>
                    h ? (
                      <div key={k} className="kd-dong">
                        <p className="kd-han" lang="zh">
                          {h}
                        </p>
                        {c.viet[k] ? <p className="kd-viet">{c.viet[k]}</p> : <p className="kd-chua-dich">Chưa có bản dịch.</p>}
                      </div>
                    ) : null,
                  )}
                </div>
                <p className="kd-nguon">
                  Nguồn: trang {c.tenTrang} (bản cứu {c.revid})
                  {c.ghiChu.length > 0 && <>; dị bản: {c.ghiChu.join(' · ')}</>}
                </p>
              </div>
            ))}
          </>
        )}
      </section>
    </>
  );
}

function HaoDanhSach({ tuLieu }: { tuLieu: TuLieuQue }) {
  return (
    <div className="kd-hao">
      {tuLieu.hao.map((h, i) => (
        <div key={h.label} className="kd-line">
          <div className="kd-dong-hao">
            <div>
              <span className="kd-label" lang="zh">
                {h.label}
              </span>{' '}
              <span className="kd-han" lang="zh">
                {h.han}
              </span>
            </div>
            <p className="kd-viet">{h.viet}</p>
            {h.tieuTuong && (
              <div className="kd-tieu-tuong">
                <div>
                  <span className="kd-nhan-nho">小象</span>{' '}
                  <span className="kd-han kd-han-nho" lang="zh">
                    {h.tieuTuong}
                  </span>
                </div>
                {h.tieuTuongViet ? (
                  <p className="kd-viet">{h.tieuTuongViet}</p>
                ) : (
                  <p className="kd-chua-dich">Chưa có bản dịch tiểu tượng.</p>
                )}
              </div>
            )}
            {h.ghiChu && h.ghiChu.length > 0 && <p className="kd-nho">Dị bản: {h.ghiChu.join(' · ')}</p>}
          </div>
          <span className="kd-vitri" title={`Hào ${i + 1} (tính từ dưới lên)`}>
            {i + 1}
          </span>
        </div>
      ))}
    </div>
  );
}

function DoanTruyen({ ten, tuLieu, truong }: { ten: string; tuLieu: TuLieuQue; truong: 'thoan' | 'vanNgon' }) {
  const d = tuLieu[truong];
  if (!d) return null;
  const coDich = d.viet.length === d.han.length && d.viet.some(Boolean);
  return (
    <div className="kd-sec">
      <h3 className="kd-h2">{ten}</h3>
      <div className="kd-dong-truyen">
        {d.han.map((h, k) =>
          h ? (
            <div key={k} className="kd-dong">
              <p className="kd-han" lang="zh">
                {h}
              </p>
              {d.viet[k] ? <p className="kd-viet">{d.viet[k]}</p> : <p className="kd-chua-dich">Chưa có bản dịch.</p>}
            </div>
          ) : null,
        )}
      </div>
      {!coDich && <p className="kd-chua-dich">Đoạn này chưa có bản dịch tham khảo.</p>}
    </div>
  );
}
