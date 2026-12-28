import { describe, it, expect } from 'vitest';
import { buildChart, type ChartInput } from '../src/engine';
import { chartOf, eightCharOf, vectors } from './helpers';
import type { Fixture } from './helpers';

/** Dựng input từ fixture, đổi giới tính khi cần */
function inputOf(fx: Fixture, gender?: 'nam' | 'nu'): ChartInput {
  const [datePart, timePart] = (fx.solar ?? fx.lunar!).split(' ');
  const [y, m, d] = datePart.split('-').map(Number);
  const [h, min] = timePart.split(':').map(Number);
  return {
    calendar: fx.solar ? 'duong' : 'am',
    date: { year: y, month: m, day: d, leap: fx.leap },
    hour: h,
    minute: min,
    gender: gender ?? fx.gender,
    tz: fx.tz,
  };
}

describe('Đại Vận — hướng thuận/nghịch theo Dương Nam Âm Nữ (4 trường hợp)', () => {
  it('nam sinh năm dương (Canh Thân 1980) → THUẬN', () => {
    const fx = (vectors.fixtures as Fixture[]).find((f) => f.id === 'davvan-duongnam')!;
    const c = buildChart(inputOf(fx, 'nam'));
    expect(c.tuTru.nien.can).toBe('Canh'); // can năm là dương
    expect(c.vanMay.huongDaiVan).toBe('thuận');
  });

  it('nam sinh năm âm (Ất Sửu 1985) → NGHỊCH', () => {
    const fx = (vectors.fixtures as Fixture[]).find((f) => f.id === 'davvan-amnam')!;
    const c = buildChart(inputOf(fx, 'nam'));
    expect(c.tuTru.nien.can).toBe('Ất'); // can năm là âm
    expect(c.vanMay.huongDaiVan).toBe('nghịch');
  });

  it('nữ sinh năm dương (Giáp Tý 1984) → NGHỊCH', () => {
    const fx = (vectors.fixtures as Fixture[]).find((f) => f.id === 'davvan-duongnu')!;
    const c = buildChart(inputOf(fx, 'nu'));
    expect(c.tuTru.nien.can).toBe('Giáp');
    expect(c.vanMay.huongDaiVan).toBe('nghịch');
  });

  it('nữ sinh năm âm (Đinh Mão 1987) → THUẬN', () => {
    const fx = (vectors.fixtures as Fixture[]).find((f) => f.id === 'davvan-amnu')!;
    const c = buildChart(inputOf(fx, 'nu'));
    expect(c.tuTru.nien.can).toBe('Đinh');
    expect(c.vanMay.huongDaiVan).toBe('thuận');
  });

  it('hướng của engine khớp Yun.isForward() của thư viện trên mọi fixture', () => {
    for (const fx of vectors.fixtures as Fixture[]) {
      const c = chartOf(fx);
      const ec = eightCharOf(c);
      const genderCode = fx.gender === 'nam' ? 1 : 0;
      const forward = ec.getYun(genderCode, 1).isForward();
      expect(c.vanMay.huongDaiVan).toBe(forward ? 'thuận' : 'nghịch');
    }
  });
});

describe('Đại Vận — trụ vận và độ dài', () => {
  it('thuận: vận đầu kế tiếp nguyệt trụ (fixture-chinh 1990-05-15 nam)', () => {
    const fx = (vectors.fixtures as Fixture[]).find((f) => f.id === 'fixture-chinh')!;
    const c = chartOf(fx);
    expect(c.vanMay.huongDaiVan).toBe('thuận');
    expect(`${c.tuTru.nguyet.can} ${c.tuTru.nguyet.chi}`).toBe('Tân Tỵ');
    expect(c.vanMay.daiVan[0].canChi).toBe('Nhâm Ngọ'); // nguyệt trụ + 1 trụ
    expect(c.vanMay.daiVan[1].canChi).toBe('Quý Mùi');
  });

  it('nghịch: vận đầu đi ngược nguyệt trụ (davvan-amnam 1985-02-20 nam)', () => {
    const fx = (vectors.fixtures as Fixture[]).find((f) => f.id === 'davvan-amnam')!;
    const c = chartOf(fx);
    expect(c.vanMay.huongDaiVan).toBe('nghịch');
    expect(`${c.tuTru.nguyet.can} ${c.tuTru.nguyet.chi}`).toBe('Mậu Dần');
    // năm Ất, nam → nghịch: nguyệt trụ Mậu Dần − 1 trụ = Đinh Sửu
    expect(c.vanMay.daiVan[0].canChi).toBe('Đinh Sửu');
  });

  it('mỗi đại vận kéo dài 10 tuổi', () => {
    for (const fx of vectors.fixtures as Fixture[]) {
      const c = chartOf(fx);
      for (const dv of c.vanMay.daiVan) {
        expect(dv.endAge - dv.startAge).toBe(9);
      }
    }
  });

  it('năm đầu lưu niên của vận 1 = năm bắt đầu vận 1', () => {
    for (const fx of vectors.fixtures as Fixture[]) {
      const c = chartOf(fx);
      expect(c.vanMay.luuNien[0].nam).toBe(c.vanMay.daiVan[0].startYear);
    }
  });

  it('lưu niên nối tiếp 10 năm liên tục', () => {
    const fx = (vectors.fixtures as Fixture[]).find((f) => f.id === 'fixture-chinh')!;
    const c = chartOf(fx);
    const nam = c.vanMay.luuNien.map((l) => l.nam);
    for (let i = 1; i < nam.length; i++) {
      expect(nam[i]).toBe(nam[i - 1] + 1);
    }
  });
});
