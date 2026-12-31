import { useEffect, useRef, useState } from 'react';
import type { BaiLuanTuVi, Chart, LaSoInput, LaSoTuVi, LoaiLaSoInfo, LuanGiaiTuVi, LuanGiaiVanNam, TuyChinhTuVi } from '@tu-binh/engine';
import {
  layBaiLuanTuVi,
  layBaoCaoNam,
  layDanhMucLaSo,
  layLaSo,
  layLuanGiaiTuVi,
  layPhongThuyNam,
  layVanNam,
  type KetQuaBaoCaoNam,
  type PhongThuyNamKetQua,
  type GiaoKhoaTuVi,
} from './api';
import { BaoCaoNamView } from './components/BaoCaoNamView';
import { BaiLuanTuViView } from './components/BaiLuanTuViView';
import { InputForm, chuanHoaInput, type FormState } from './components/InputForm';
import { TuSu } from './components/TuSu';
import { TuTru } from './components/TuTru';
import { ThanSat } from './components/ThanSat';
import { TomTatLaSo } from './components/TomTatLaSo';
import { TuViChart } from './components/TuViChart';
import { TuViLuanGiaiView } from './components/TuViLuanGiaiView';
import { VanMay } from './components/VanMay';
import { VanNamView } from './components/VanNamView';
import { PhongThuyNamView } from './components/PhongThuyNamView';
import { LuanGiai } from './components/LuanGiai';
import { KinhDichView } from './components/KinhDichView';

type The = 'la-so' | 'kinh-dich';

const NAM_HIEN_TAI = new Date().getFullYear();

/** Số năm lưu niên của khối Bài luận (đợt 15c) — 49 năm như catalog của cochoc */
const SO_NAM_BAI_LUAN = 49;

export default function App() {
  const [the, setThe] = useState<The>('la-so');
  const [soQueXem, setSoQueXem] = useState(1);
  const [chart, setChart] = useState<Chart | LaSoTuVi | null>(null);
  const [loi, setLoi] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [danhMuc, setDanhMuc] = useState<LoaiLaSoInfo[]>([]);
  const [namBaoCao, setNamBaoCao] = useState<number>(new Date().getFullYear() + 1);
  const [baoCao, setBaoCao] = useState<KetQuaBaoCaoNam | null>(null);
  const [dangLapBaoCao, setDangLapBaoCao] = useState(false);
  const [vanNam, setVanNam] = useState<LuanGiaiVanNam | null>(null);
  const [loiVanNam, setLoiVanNam] = useState<string | null>(null);
  const [luanGiaiTuVi, setLuanGiaiTuVi] = useState<LuanGiaiTuVi | null>(null);
  const [loiLuanGiaiTuVi, setLoiLuanGiaiTuVi] = useState<string | null>(null);
  const [dangTaiLuanGiaiTuVi, setDangTaiLuanGiaiTuVi] = useState(false);
  // Bài luận Tử Vi (đợt 15) — máy chọn + xếp các mảnh luận có nguồn; chỉ nạp cho lá Tử Vi, lỗi thì bỏ im lặng;
  // đợt 15c: xin 49 năm lưu niên từ năm mốc (kiểu catalog cochoc — mảnh theo chi + lưu hóa nên năm cách nhau 12 chi vẫn khác nhau phần can)
  const [baiLuanTuVi, setBaiLuanTuVi] = useState<BaiLuanTuVi | null>(null);
  // Giáo khoa theo tên cung (đợt 11) — BE chưa có khóa `giaoKhoa` trong response thì null, khối giáo khoa tự ẩn
  const [giaoKhoa, setGiaoKhoa] = useState<GiaoKhoaTuVi | null>(null);
  // Phong thủy năm (年神方位) — chỉ nạp khi người dùng mở khối trong tab Lập lá số
  const [ptnMo, setPtnMo] = useState(false);
  const [ptnNam, setPtnNam] = useState<number>(NAM_HIEN_TAI);
  const [ptn, setPtn] = useState<PhongThuyNamKetQua | null>(null);
  const [loiPtn, setLoiPtn] = useState<string | null>(null);
  const [dangTaiPtn, setDangTaiPtn] = useState(false);
  const maYeuCau = useRef(0); // bỏ kết quả của yêu cầu cũ khi người dùng thao tác nhanh (mẫu TuViChart) — tăng trước mỗi chuỗi fetch, .then/await phải kiểm ma === maYeuCau.current trước set state

  useEffect(() => {
    layDanhMucLaSo()
      .then(setDanhMuc)
      .catch(() => {
        // BE chưa chạy — UI vẫn hiển thị form, lỗi sẽ hiện khi submit
      });
  }, []);

  async function submit(f: FormState) {
    const ma = ++maYeuCau.current;
    setLoading(true);
    setLoi(null);
    setChart(null);
    setBaoCao(null);
    setVanNam(null);
    setLoiVanNam(null);
    setLuanGiaiTuVi(null);
    setLoiLuanGiaiTuVi(null);
    setGiaoKhoa(null);
    setBaiLuanTuVi(null);
    setPtnMo(false);
    setPtn(null);
    setLoiPtn(null);
    try {
      const input = chuanHoaInput(f);
      const laSo = await layLaSo(input);
      if (ma !== maYeuCau.current) return; // đã có yêu cầu mới hơn
      setChart(laSo);
      // Luận giải đại vận & lưu niên — chỉ với lá số Tử Bình; nạp nền, không chặn việc hiện lá số
      if (laSo.loai === 'tu-binh') {
        const inputTuBinh: LaSoInput = {
          calendar: input.calendar,
          date: input.date,
          hour: input.hour,
          minute: input.minute,
          gender: input.gender,
          tz: input.tz,
          loai: 'tu-binh',
        };
        layVanNam(inputTuBinh)
          .then((kq) => {
            if (ma === maYeuCau.current) setVanNam(kq);
          })
          .catch((e) => {
            if (ma === maYeuCau.current) setLoiVanNam((e as Error).message);
          });
      }
      // Luận giải Tử Vi Đẩu Số — chỉ với lá số Tử Vi; nạp nền, không chặn việc hiện lá số
      if (laSo.loai === 'tu-vi') {
        layLuanGiaiTuVi({ ...input, loai: 'tu-vi' })
          .then((kq) => {
            if (ma !== maYeuCau.current) return;
            setLuanGiaiTuVi(kq.luanGiaiTuVi);
            setGiaoKhoa(kq.giaoKhoa ?? null);
          })
          .catch((e) => {
            if (ma !== maYeuCau.current) return;
            setLoiLuanGiaiTuVi((e as Error).message);
          });
        // Bài luận "đọc 5 phút" (đợt 15) — máy chọn + xếp các mảnh luận có nguồn; lỗi thì bỏ im lặng (ẩn khối);
        // đợt 15c: xin 49 năm lưu niên từ năm hiện tại (kiểu cochoc)
        layBaiLuanTuVi({ ...input, loai: 'tu-vi' }, undefined, undefined, SO_NAM_BAI_LUAN)
          .then((kq) => {
            if (ma !== maYeuCau.current) return;
            setBaiLuanTuVi(kq);
          })
          .catch(() => {
            if (ma === maYeuCau.current) setBaiLuanTuVi(null);
          });
      }
    } catch (e) {
      if (ma !== maYeuCau.current) return;
      setLoi((e as Error).message);
    } finally {
      if (ma === maYeuCau.current) setLoading(false);
    }
  }

  /** Đổi tùy chọn của lá số Tử Vi (vd bật Triệt Lộ + Không Vong) → lập lại lá số qua BE */
  async function doiTuyChinhTuVi(tc: TuyChinhTuVi) {
    if (!chart || chart.loai !== 'tu-vi') return;
    const ma = ++maYeuCau.current;
    setLoading(true);
    setLoi(null);
    try {
      const laSoMoi = await layLaSo({ ...chart.input, tuyChinh: tc });
      if (ma !== maYeuCau.current) return; // đã có yêu cầu mới hơn
      setChart(laSoMoi);
      // Lập lại luận giải Tử Vi với tùy chọn mới (nạp nền, dùng lại input + tuyChinh mới)
      setLuanGiaiTuVi(null);
      setLoiLuanGiaiTuVi(null);
      setGiaoKhoa(null);
      setBaiLuanTuVi(null);
      layLuanGiaiTuVi(chart.input, tc)
        .then((kq) => {
          if (ma !== maYeuCau.current) return;
          setLuanGiaiTuVi(kq.luanGiaiTuVi);
          setGiaoKhoa(kq.giaoKhoa ?? null);
        })
        .catch((e) => {
          if (ma !== maYeuCau.current) return;
          setLoiLuanGiaiTuVi((e as Error).message);
        });
      // Bài luận cũng phụ thuộc tùy chọn (trệt lộ/không vong đổi điều kiện đối chiếu) → lập lại (đợt 15; 49 năm — đợt 15c)
      layBaiLuanTuVi(chart.input, tc, undefined, SO_NAM_BAI_LUAN)
        .then((kq) => {
          if (ma !== maYeuCau.current) return;
          setBaiLuanTuVi(kq);
        })
        .catch(() => {
          if (ma === maYeuCau.current) setBaiLuanTuVi(null);
        });
    } catch (e) {
      if (ma !== maYeuCau.current) return;
      setLoi((e as Error).message);
    } finally {
      if (ma === maYeuCau.current) setLoading(false);
    }
  }

  /** Luận lưu niên Tử Vi cho một năm khác (ô nhập trong khối "Lưu niên" của luận giải Tử Vi) */
  function xemNamLuanGiaiTuVi(nam: number) {
    if (!chart || chart.loai !== 'tu-vi') return;
    const ma = ++maYeuCau.current;
    const tuyChinh = (chart.input as LaSoTuVi['input'] & { tuyChinh?: TuyChinhTuVi }).tuyChinh;
    setDangTaiLuanGiaiTuVi(true);
    setLoiLuanGiaiTuVi(null);
    setBaiLuanTuVi(null);
    layLuanGiaiTuVi(chart.input, tuyChinh, nam)
      .then((kq) => {
        if (ma !== maYeuCau.current) return;
        setLuanGiaiTuVi(kq.luanGiaiTuVi);
        setGiaoKhoa(kq.giaoKhoa ?? null);
      })
      .catch((e) => {
        if (ma !== maYeuCau.current) return;
        setLoiLuanGiaiTuVi((e as Error).message);
      })
      .finally(() => {
        if (ma === maYeuCau.current) setDangTaiLuanGiaiTuVi(false);
      });
    // Bài luận dựng lại quanh năm mốc mới (`tuNam` = năm lưu niên người dùng chọn) — đợt 15; 49 năm — đợt 15c
    layBaiLuanTuVi(chart.input, tuyChinh, nam, SO_NAM_BAI_LUAN)
      .then((kq) => {
        if (ma !== maYeuCau.current) return;
        setBaiLuanTuVi(kq);
      })
      .catch(() => {
        if (ma === maYeuCau.current) setBaiLuanTuVi(null);
      });
  }

  async function lapBaoCao() {
    if (!chart || chart.loai !== 'tu-binh') return;
    setDangLapBaoCao(true);
    setLoi(null);
    setBaoCao(null);
    try {
      setBaoCao(await layBaoCaoNam(chart.input, namBaoCao));
    } catch (e) {
      setLoi((e as Error).message);
    } finally {
      setDangLapBaoCao(false);
    }
  }

  /** Nạp bảng hướng năm cho `nam` — chỉ chạy khi đã có lá số (BE nhận input để thêm khối cá nhân) */
  function taiPhongThuy(nam: number) {
    if (!chart) return;
    const ma = ++maYeuCau.current;
    setDangTaiPtn(true);
    setLoiPtn(null);
    layPhongThuyNam(chart.input, nam)
      .then((kq) => {
        if (ma === maYeuCau.current) setPtn(kq);
      })
      .catch((e) => {
        if (ma === maYeuCau.current) setLoiPtn((e as Error).message);
      })
      .finally(() => {
        if (ma === maYeuCau.current) setDangTaiPtn(false);
      });
  }

  /** Người dùng mở/gập khối phong thủy năm — mở lần đầu mới gọi API */
  function doiMoPhongThuy(mo: boolean) {
    setPtnMo(mo);
    if (mo && !ptn && !dangTaiPtn && !loiPtn) taiPhongThuy(ptnNam);
  }

  /** Xem một năm khác cho phong thủy năm (ô nhập + nút trong view) */
  function xemPhongThuyNam(nam: number) {
    setPtnNam(nam);
    setPtnMo(true);
    taiPhongThuy(nam);
  }

  return (
    <div className="khung">
      <header>
        <h1>Tu Bình</h1>
        <p className="tagline">Lập lá số Tử Bình Tứ Trụ — dữ kiện kinh điển có nguồn, không suy đoán</p>
      </header>

      <div className="tabs" role="tablist">
        <button type="button" role="tab" aria-selected={the === 'la-so'} className={`tab ${the === 'la-so' ? 'active' : ''}`} onClick={() => setThe('la-so')}>
          Lập lá số
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={the === 'kinh-dich'}
          className={`tab ${the === 'kinh-dich' ? 'active' : ''}`}
          onClick={() => setThe('kinh-dich')}
        >
          Kinh Dịch
        </button>
      </div>

      {the === 'kinh-dich' ? (
        <KinhDichView so={soQueXem} onDoiSo={setSoQueXem} />
      ) : (
        <>
      <InputForm danhMuc={danhMuc} onSubmit={submit} loading={loading} />

      {loi && <div className="loi">⚠ {loi}</div>}

      {chart && chart.loai === 'tu-vi' ? (
        <>
          <section className="card chart-head">
            <div className="ngay">
              <div>
                Dương lịch: <strong>{chart.input.ngayDuong}</strong>
              </div>
              <div>
                Âm lịch: <strong>{chart.input.ngayAm}</strong>
              </div>
              <div>
                Giới tính: <strong>{chart.input.gender}</strong> · Múi giờ:{' '}
                <strong>
                  {chart.input.tz >= 0 ? '+' : ''}
                  {chart.input.tz}
                </strong>
              </div>
            </div>
          </section>
          {/* Đợt 14 — tóm tắt đầu tab cũng cho lá Tử Vi: bullet cách cục khớp + Mệnh theo địa chi từ luanGiaiTuVi.dot7
              (bullet Tử Bình — verdict/vượng tượng/cảnh báo — lá này không có nên tự ẩn) */}
          <TomTatLaSo chart={chart} luanGiaiTuVi={luanGiaiTuVi} />
          {/* Đợt 15 — bài luận "đọc 5 phút" ngay sau tóm tắt; BE trả xong mới hiện (nạp nền sau lá số) */}
          {baiLuanTuVi !== null && <BaiLuanTuViView baiLuan={baiLuanTuVi} />}
          {/* Đợt 14 — truyền luận giải Tử Vi để tô gờ kết luận trên cung + cờ hiện nút 📖 điều hướng (chỉ khi luận giải đã nạp) */}
          <TuViChart lsv={chart} onDoiTuyChinh={doiTuyChinhTuVi} luanGiaiTuVi={luanGiaiTuVi} coLuanGiai={luanGiaiTuVi !== null} />
          <TuViLuanGiaiView
            luanGiai={luanGiaiTuVi}
            loi={loiLuanGiaiTuVi}
            namHienTai={NAM_HIEN_TAI}
            dangTai={dangTaiLuanGiaiTuVi}
            onXemNam={xemNamLuanGiaiTuVi}
            giaoKhoa={giaoKhoa}
          />
        </>
      ) : chart ? (
        <>
          <section className="card chart-head">
            <div className="ngay">
              <div>
                Dương lịch: <strong>{chart.input.ngayDuong}</strong>
              </div>
              <div>
                Âm lịch: <strong>{chart.input.ngayAm}</strong>
              </div>
              <div>
                Giới tính: <strong>{chart.input.gender}</strong> · Múi giờ:{' '}
                <strong>
                  {chart.input.tz >= 0 ? '+' : ''}
                  {chart.input.tz}
                </strong>
              </div>
            </div>
          </section>
          {/* Đợt 14 — tóm tắt "đọc 10 giây" đặt đầu tab Lập lá số của Tử Bình, trước Tứ Trụ
              (luanGiaiTuVi luôn null ở nhánh này vì chỉ nạp cho lá Tử Vi → bullet dot7 tự ẩn) */}
          <TomTatLaSo chart={chart} luanGiaiTuVi={luanGiaiTuVi} />
          <TuTru chart={chart} />
          <ThanSat chart={chart} />
          <TuSu chart={chart} />
          <VanMay chart={chart} />
          <VanNamView vanNam={vanNam} loi={loiVanNam} namHienTai={new Date().getFullYear()} input={chart.input} />
          <PhongThuyNamView
            nam={ptnNam}
            mo={ptnMo}
            kq={ptn}
            loi={loiPtn}
            dangTai={dangTaiPtn}
            onDoiMo={doiMoPhongThuy}
            onXemNam={xemPhongThuyNam}
          />
          <LuanGiai chart={chart} />
          <section className="card">
            <h2>Khải luận năm</h2>
            <p className="muted">
              Báo cáo phong cách "giấy dó & ấn son": tương tác lưu niên ↔ tứ trụ, lực ngũ hành, bốn
              phương diện, ma trận 12 tháng theo tiết khí (chấm ★ heuristic) và quẻ năm Mai Hoa mệnh–vận.
            </p>
            <div className="form-row">
              <label>
                Năm cần luận
                <input
                  type="number"
                  min={1900}
                  max={2100}
                  value={namBaoCao}
                  onChange={(e) => setNamBaoCao(Number(e.target.value))}
                />
              </label>
              <button className="btn-primary" type="button" onClick={lapBaoCao} disabled={dangLapBaoCao}>
                {dangLapBaoCao ? 'Đang lập...' : 'Lập báo cáo năm'}
              </button>
            </div>
          </section>
          {baoCao && (
            <BaoCaoNamView
              chart={chart}
              baoCao={baoCao.baoCao}
              onXemQue={(so) => {
                setSoQueXem(so);
                setThe('kinh-dich');
                window.scrollTo({ top: 0, behavior: 'smooth' });
              }}
            />
          )}
          <section className="card quy-uoc">
            <h2>Quy ước engine</h2>
            <ul>
              <li>{chart.quyUoc.tyMuon}</li>
              <li>{chart.quyUoc.ranhGioiThang}</li>
              <li>{chart.quyUoc.doTuoiDapVan}</li>
              <li>{chart.quyUoc.thaiNguyen}</li>
            </ul>
          </section>
        </>
      ) : null}
        </>
      )}

      <footer className="footer">
        Phase 2 · gọi <code>POST /api/chart</code>, <code>GET /api/kinh-dich/*</code> của <code>apps/be</code> · engine{' '}
        <code>@tu-binh/engine</code> — toàn bộ bảng tính toán có nguồn trong SOURCES.md
      </footer>
    </div>
  );
}
