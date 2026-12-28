import { describe, it, expect } from 'vitest';
import { buildChart } from '../src/engine';
import { chartOf, pillarStr, vectors } from './helpers';
import type { Fixture } from './helpers';

describe('Tứ Trụ — đối chiếu vectors.json (hai phép tính độc lập đồng thuận)', () => {
  for (const fx of vectors.fixtures as Fixture[]) {
    it(`fixture ${fx.id} khớp trụ kỳ vọng`, () => {
      const c = chartOf(fx);
      expect(pillarStr(c.tuTru.nien)).toBe(fx.expected.nien);
      expect(pillarStr(c.tuTru.nguyet)).toBe(fx.expected.nguyet);
      expect(pillarStr(c.tuTru.nhat)).toBe(fx.expected.nhat);
      expect(pillarStr(c.tuTru.thoi)).toBe(fx.expected.thoi);
    });
  }

  it('fixture canhlong khớp lá số lịch sử công bố (辛卯 丁酉 庚午 丙子)', () => {
    const c = chartOf(vectors.fixtures[0]);
    // Nguồn: bát tự Càn Long công bố rộng rãi — mọi trụ phải khớp
    expect(pillarStr(c.tuTru.nien)).toBe('Tân Mão');
    expect(pillarStr(c.tuTru.nguyet)).toBe('Đinh Dậu');
    expect(pillarStr(c.tuTru.nhat)).toBe('Canh Ngọ');
    expect(pillarStr(c.tuTru.thoi)).toBe('Bính Tý');
  });

  it('trụ tháng đổi tại TIẾT KHÍ (Kinh Trập 2024-03-05), không phải mùng 1 âm lịch', () => {
    const truoc = chartOf((vectors.fixtures as Fixture[]).find((f) => f.id === 'kinhtrup-truoc')!);
    const sau = chartOf((vectors.fixtures as Fixture[]).find((f) => f.id === 'kinhtrup-sau')!);
    // Cùng ngày dương, chênh 3 giờ: trụ ngày giữ nguyên (giờ khác → trụ giờ khác tự nhiên)
    expect(pillarStr(truoc.tuTru.nhat)).toBe(pillarStr(sau.tuTru.nhat));
    expect(pillarStr(truoc.tuTru.nien)).toBe(pillarStr(sau.tuTru.nien));
    expect(pillarStr(truoc.tuTru.nguyet)).toBe('Bính Dần');
    expect(pillarStr(sau.tuTru.nguyet)).toBe('Đinh Mão');
  });

  it('Tý muộn (23:30) đổi trụ ngày theo ngày kế tiếp; 22:30 giữ nguyên ngày', () => {
    const tyMuon = chartOf((vectors.fixtures as Fixture[]).find((f) => f.id === 'tymuon-2330')!);
    const truoc = chartOf((vectors.fixtures as Fixture[]).find((f) => f.id === 'tymuon-control-2230')!);
    expect(pillarStr(tyMuon.tuTru.nhat)).toBe('Bính Ngọ');
    expect(pillarStr(truoc.tuTru.nhat)).toBe('Ất Tỵ');
    expect(pillarStr(tyMuon.tuTru.thoi)).toBe('Mậu Tý');
    expect(pillarStr(truoc.tuTru.thoi)).toBe('Đinh Hợi');
  });

  it('năm đổi tại Lập Xuân, không phải Tết âm lịch', () => {
    const truoc = chartOf((vectors.fixtures as Fixture[]).find((f) => f.id === 'truoctetlaxuan1984')!);
    const sau = chartOf((vectors.fixtures as Fixture[]).find((f) => f.id === 'sautetlaxuan1984')!);
    expect(pillarStr(truoc.tuTru.nien)).toBe('Quý Hợi');
    expect(pillarStr(sau.tuTru.nien)).toBe('Giáp Tý');
  });

  it('nhập lịch âm (tháng nhuận 2/2023) ra đúng ngày dương 05/04/2023 và đúng tứ trụ', () => {
    const fx = (vectors.fixtures as Fixture[]).find((f) => f.id === 'amlich-nhuarn2-2023')!;
    const c = chartOf(fx);
    expect(c.input.ngayDuong.slice(0, 10)).toBe('2023-04-05');
    expect(c.input.ngayAm).toContain('nhuận');
    expect(pillarStr(c.tuTru.nien)).toBe('Quý Mão');
    expect(pillarStr(c.tuTru.nguyet)).toBe('Bính Thìn');
    expect(pillarStr(c.tuTru.nhat)).toBe('Quý Tỵ');
    expect(pillarStr(c.tuTru.thoi)).toBe('Đinh Tỵ');
  });

  it('nhập lịch âm và dương lịch cùng thời điểm cho cùng lá số', () => {
    const duong = chartOf({
      id: 'roundtrip-duong',
      solar: '1990-05-15 14:30',
      gender: 'nam',
      tz: 7,
      expected: { nien: '', nguyet: '', nhat: '', thoi: '' },
    });
    const am = chartOf({
      id: 'roundtrip-am',
      lunar: '1990-04-21 14:30',
      gender: 'nam',
      tz: 7,
      expected: { nien: '', nguyet: '', nhat: '', thoi: '' },
    });
    expect(duong.input.ngayDuong).toBe(am.input.ngayDuong);
    expect(pillarStr(duong.tuTru.nhat)).toBe(pillarStr(am.tuTru.nhat));
  });

  it('thiếu giờ sinh phải báo lỗi thay vì đoán', () => {
    expect(() =>
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      (buildChart as any)({
        calendar: 'duong',
        date: { year: 1990, month: 5, day: 15 },
        hour: undefined,
        minute: undefined,
        gender: 'nam',
        tz: 7,
      })
    ).toThrow(/Giờ sinh là bắt buộc/);
  });
});
