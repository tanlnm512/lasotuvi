import { useState } from 'react';
import type { ChartInput, LoaiLaSoInfo } from '@tu-binh/engine';

export interface FormState {
  loai: string;
  calendar: 'duong' | 'am';
  solarDate: string;
  lunarDay: string;
  lunarMonth: string;
  lunarYear: string;
  leap: boolean;
  time: string;
  gender: 'nam' | 'nu';
  tz: number;
}

export const FORM_MAC_DINH: FormState = {
  loai: 'tu-binh',
  calendar: 'duong',
  solarDate: '',
  lunarDay: '',
  lunarMonth: '',
  lunarYear: '',
  leap: false,
  time: '',
  gender: 'nam',
  tz: 7,
};

export function chuanHoaInput(f: FormState): ChartInput & { loai?: string } {
  const timeMatch = f.time.match(/^(\d{1,2}):(\d{2})$/);
  if (!timeMatch) throw new Error('Hãy chọn giờ sinh (giờ:phút).');
  const hour = Number(timeMatch[1]);
  const minute = Number(timeMatch[2]);

  // MỌI loại lá số đều cho chọn dương hoặc âm lịch (engine tự chuyển đổi khi cần)
  if (f.calendar === 'duong') {
    if (!f.solarDate) throw new Error('Hãy chọn ngày sinh dương lịch.');
    const [y, m, d] = f.solarDate.split('-').map(Number);
    return {
      ...(f.loai === 'tu-binh' ? {} : { loai: f.loai }),
      calendar: 'duong',
      date: { year: y, month: m, day: d },
      hour,
      minute,
      gender: f.gender,
      tz: f.tz,
    };
  }

  const day = Number(f.lunarDay);
  const month = Number(f.lunarMonth);
  const year = Number(f.lunarYear);
  if (!day || !month || !year) throw new Error('Hãy nhập đủ ngày/tháng/năm âm lịch.');
  return {
    ...(f.loai === 'tu-binh' ? {} : { loai: f.loai }),
    calendar: 'am',
    date: { year, month, day, leap: f.leap },
    hour,
    minute,
    gender: f.gender,
    tz: f.tz,
  };
}

export function InputForm({
  danhMuc,
  onSubmit,
  loading,
}: {
  danhMuc: LoaiLaSoInfo[];
  onSubmit: (f: FormState) => void;
  loading: boolean;
}) {
  const [f, setF] = useState<FormState>(FORM_MAC_DINH);
  const loaiHienTai = danhMuc.find((l) => l.id === f.loai);
  const dungAm = f.calendar === 'am';

  const cap = (patch: Partial<FormState>) => setF((s) => ({ ...s, ...patch }));
  const chonLoai = (id: string) => {
    cap({ loai: id }); // giữ nguyên chế độ lịch và múi giờ người dùng đã chọn
  };

  return (
    <form
      className="form card"
      onSubmit={(e) => {
        e.preventDefault();
        onSubmit(f);
      }}
    >
      <div className="loai-selector">
        {danhMuc.map((l) => (
          <label key={l.id} className={`loai-card ${f.loai === l.id ? 'chon' : ''}`}>
            <input
              type="radio"
              name="loai-la-so"
              checked={f.loai === l.id}
              onChange={() => chonLoai(l.id)}
            />
            <div className="loai-ten">
              {l.ten}
              {!l.sanSang && <span className="badge sap-ra-mat">sắp ra mắt</span>}
            </div>
            <div className="loai-mota">{l.moTa}</div>
          </label>
        ))}
      </div>

      {loaiHienTai && !loaiHienTai.sanSang && (
        <div className="bao-sap-ra-mat">
          ⚙ Loại "{loaiHienTai.ten}" đang hoàn thiện — engine cần nạp bảng an kinh điển có nguồn
          trước khi tính được. Bạn vẫn có thể điền sẵn thông tin.
        </div>
      )}

      {dungAm ? (
        <>
          <div className="form-row three">
            <label>
              Ngày âm
              <input
                type="number"
                min={1}
                max={30}
                value={f.lunarDay}
                onChange={(e) => cap({ lunarDay: e.target.value })}
                placeholder="19"
              />
            </label>
            <label>
              Tháng âm
              <input
                type="number"
                min={1}
                max={12}
                value={f.lunarMonth}
                onChange={(e) => cap({ lunarMonth: e.target.value })}
                placeholder="10"
              />
            </label>
            <label>
              Năm âm
              <input
                type="number"
                min={1}
                max={9999}
                value={f.lunarYear}
                onChange={(e) => cap({ lunarYear: e.target.value })}
                placeholder="1990"
              />
            </label>
          </div>
          <label className="checkbox">
            <input type="checkbox" checked={f.leap} onChange={(e) => cap({ leap: e.target.checked })} />
            Tháng nhuận
          </label>
        </>
      ) : (
        <label>
          Ngày sinh (dương lịch)
          <input type="date" value={f.solarDate} onChange={(e) => cap({ solarDate: e.target.value })} />
        </label>
      )}

      <div className="form-row">
        <label>
          Loại lịch
          <div className="radio-group">
            <label className="radio">
              <input
                type="radio"
                checked={f.calendar === 'duong'}
                onChange={() => cap({ calendar: 'duong' })}
              />
              Dương lịch
            </label>
            <label className="radio">
              <input type="radio" checked={f.calendar === 'am'} onChange={() => cap({ calendar: 'am' })} />
              Âm lịch
            </label>
          </div>
        </label>
        <label>
          Giới tính
          <div className="radio-group">
            <label className="radio">
              <input type="radio" checked={f.gender === 'nam'} onChange={() => cap({ gender: 'nam' })} />
              Nam
            </label>
            <label className="radio">
              <input type="radio" checked={f.gender === 'nu'} onChange={() => cap({ gender: 'nu' })} />
              Nữ
            </label>
          </div>
        </label>
        <label>
          Giờ sinh (bắt buộc)
          <input type="time" value={f.time} onChange={(e) => cap({ time: e.target.value })} />
        </label>
        <label>
          Múi giờ
          <input
            type="number"
            step="0.5"
            min={-12}
            max={14}
            value={f.tz}
            onChange={(e) => cap({ tz: Number(e.target.value) })}
          />
        </label>
      </div>

      <button className="btn-primary" type="submit" disabled={loading}>
        {loading ? 'Đang tính...' : 'Lập lá số'}
      </button>
      <p className="hint">Giờ sinh là bắt buộc — sinh 23:00–23:59 tính theo ngày kế tiếp (Tử Bình).</p>
    </form>
  );
}
