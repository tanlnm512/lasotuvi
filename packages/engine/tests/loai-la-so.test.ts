import { describe, it, expect } from 'vitest';
import { lapLaSo, CAC_LOAI_LA_SO, LoaiLaSoChuaHoTroError, type LaSoInput, type KetQuaLaSo } from '../src/engine';

const inputCoBan: LaSoInput = {
  calendar: 'duong',
  date: { year: 1990, month: 5, day: 15 },
  hour: 14,
  minute: 30,
  gender: 'nam',
  tz: 7,
};

describe('Registry loại lá số', () => {
  it('danh mục có đúng 2 loại, CẢ HAI sẵn sàng; MỌI loại cho chọn lịch + múi giờ', () => {
    expect(CAC_LOAI_LA_SO.map((l) => l.id).sort()).toEqual(['tu-binh', 'tu-vi']);
    expect(CAC_LOAI_LA_SO.find((l) => l.id === 'tu-binh')!.sanSang).toBe(true);
    expect(CAC_LOAI_LA_SO.find((l) => l.id === 'tu-vi')!.sanSang).toBe(true);
    for (const l of CAC_LOAI_LA_SO) {
      expect(l.input.canLeap).toBe(true);
      expect(l.input.canTz).toBe(true); // múi giờ là option cho mọi loại
      expect(l.input.calendar).toBe('duong'); // mặc định hiển thị dương lịch, người dùng tự đổi
    }
  });

  it('lapLaSo mặc định là Tử Bình (không cần trường loai)', () => {
    const chart = lapLaSo(inputCoBan) as Extract<KetQuaLaSo, { loai: 'tu-binh' }>;
    expect(chart.loai).toBe('tu-binh');
    expect(chart.tuTru.nien.can).toBe('Canh');
    expect(chart.tuTru.nien.chi).toBe('Ngọ');
  });

  it('lapLaSo loai=tu-binh trả đúng lá số', () => {
    const chart = lapLaSo({ ...inputCoBan, loai: 'tu-binh' }) as Extract<KetQuaLaSo, { loai: 'tu-binh' }>;
    expect(`${chart.tuTru.nhat.can} ${chart.tuTru.nhat.chi}`).toBe('Canh Thìn');
  });

  it('lapLaSo loai=tu-vi trả lá số Tử Vi (không còn lỗi 501)', () => {
    const lsv = lapLaSo({ ...inputCoBan, loai: 'tu-vi' }) as Extract<KetQuaLaSo, { loai: 'tu-vi' }>;
    expect(lsv.loai).toBe('tu-vi');
    expect(lsv.cung12.length).toBe(12);
    expect(Object.keys(lsv.viTriSao).length).toBe(14);
  });

  it('loai không hợp lệ cũng bị chặn', () => {
    expect(() =>
      lapLaSo({ ...inputCoBan, loai: 'la-so-tren-troi' as unknown as LaSoInput['loai'] })
    ).toThrow(LoaiLaSoChuaHoTroError);
  });
});
