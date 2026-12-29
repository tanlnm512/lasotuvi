import { describe, it, expect } from 'vitest';
import { tuongTacGiuaCacChi, tuongTacCacCan, demThapThan } from '../src/engine/luan-giai';
import { chartOf, vectors } from './helpers';
import type { Fixture } from './helpers';

describe('Tương tác địa chi — bảng kinh điển', () => {
  it('lục xung Tý — Ngọ được phát hiện', () => {
    const kq = tuongTacGiuaCacChi(['Ngọ', 'Dần', 'Tý', 'Thân']);
    expect(kq.some((d) => d.chuDe.includes('Lục xung Ngọ — Tý') || d.chuDe.includes('Lục xung Tý — Ngọ'))).toBe(true);
  });

  it('lục hợp Sửu — Tý (hóa Thổ) được phát hiện', () => {
    const kq = tuongTacGiuaCacChi(['Tý', 'Sửu', 'Dần', 'Mão']);
    const hop = kq.find((d) => d.chuDe.includes('Lục hợp'));
    expect(hop).toBeDefined();
    expect(hop!.vanBan).toContain('hóa Thổ');
  });

  it('đủ 3 chi Thân Tý Thìn → hội Thủy; thiếu 1 chi → chỉ bán hợp', () => {
    const du = tuongTacGiuaCacChi(['Thân', 'Tý', 'Thìn', 'Ngọ']);
    const hoi = du.find((d) => d.chuDe.includes('Hội tam hợp'));
    expect(hoi).toBeDefined();
    expect(hoi!.vanBan).toContain('Thủy');

    const ban = tuongTacGiuaCacChi(['Thân', 'Tý', 'Mão', 'Ngọ']);
    const banHop = ban.find((d) => d.chuDe.includes('Bán hợp'));
    expect(banHop).toBeDefined();
  });

  it('lục hại Dậu — Tuất và hình vô lễ Tý — Mão được phát hiện', () => {
    const hai = tuongTacGiuaCacChi(['Dậu', 'Tuất', 'Dần', 'Mão']);
    expect(hai.some((d) => d.chuDe.includes('Lục hại'))).toBe(true);

    const voLe = tuongTacGiuaCacChi(['Tý', 'Mão', 'Tỵ', 'Dậu']);
    expect(voLe.some((d) => d.chuDe.includes('Hình vô lễ'))).toBe(true);
  });

  it('tự hình khi có 2 chi Thìn trùng', () => {
    const kq = tuongTacGiuaCacChi(['Thìn', 'Thìn', 'Dần', 'Mão']);
    expect(kq.some((d) => d.chuDe.includes('Tự hình'))).toBe(true);
  });

  it('bộ chi không xung/hại/vô lễ thì không sinh các đoạn đó (Dần-Thìn-Mùi-Dậu)', () => {
    // kiểm tra tay từng cặp của bộ Dần-Thìn-Mùi-Dậu:
    // xung: không cặp nào thuộc 6 cặp xung ✓ | hại: không ✓ | vô lễ Tý-Mão: không có Tý/Mão cùng nhau? Mão có nhưng Tý không ✓
    // (cặp Thìn-Dậu là lục hợp — được nêu, không phải xung/hại)
    const kq = tuongTacGiuaCacChi(['Dần', 'Thìn', 'Mùi', 'Dậu']);
    expect(kq.some((d) => d.chuDe.includes('Lục xung'))).toBe(false);
    expect(kq.some((d) => d.chuDe.includes('Lục hại'))).toBe(false);
    expect(kq.some((d) => d.chuDe.includes('Hình vô lễ'))).toBe(false);
    expect(kq.some((d) => d.chuDe.includes('Lục hợp Thìn — Dậu'))).toBe(true);
  });
});

describe('Tương tác thiên can (ngũ hợp + thiên khắc)', () => {
  it('Giáp — Kỷ hóa Thổ được phát hiện', () => {
    const kq = tuongTacCacCan(['Giáp', 'Bính', 'Kỷ', 'Nhâm']);
    const hop = kq.find((d) => d.chuDe.includes('Ngũ hợp Giáp — Kỷ'));
    expect(hop).toBeDefined();
    expect(hop!.vanBan).toContain('hóa Thổ');
  });

  it('thiên khắc: phát hiện đủ các cặp khắc kinh điển (Giáp-Mậu, Canh-Giáp, Bính-Canh)', () => {
    const kq = tuongTacCacCan(['Giáp', 'Bính', 'Mậu', 'Canh']);
    expect(kq.some((d) => d.chuDe.includes('Thiên khắc Giáp khắc Mậu'))).toBe(true);
    expect(kq.some((d) => d.chuDe.includes('Thiên khắc Canh khắc Giáp'))).toBe(true);
    expect(kq.some((d) => d.chuDe.includes('Thiên khắc Bính khắc Canh'))).toBe(true);
    // cả 3 cặp cùng tính âm dương
    for (const d of kq.filter((x) => x.chuDe.includes('Thiên khắc'))) {
      expect(d.vanBan).toContain('cùng tính âm dương');
    }
  });

  it('bộ can không ngũ hợp lẫn khắc (Bính-Đinh-Mậu-Kỷ) → không sinh đoạn tương tác', () => {
    // kiểm tra tay: Bính-Đinh-Mậu-Kỷ chỉ có quan hệ sinh/cùng hành, không cặp ngũ hợp, không khắc
    expect(tuongTacCacCan(['Bính', 'Đinh', 'Mậu', 'Kỷ'])).toEqual([]);
  });

  it('Giáp-Kỷ vừa ngũ hợp vừa khắc (Mộc khắc Thổ) — đúng kinh điển', () => {
    const kq = tuongTacCacCan(['Giáp', 'Bính', 'Kỷ', 'Nhâm']);
    expect(kq.some((d) => d.chuDe.includes('Ngũ hợp Giáp — Kỷ'))).toBe(true);
    expect(kq.some((d) => d.chuDe.includes('Thiên khắc Giáp khắc Kỷ'))).toBe(true);
    expect(kq.find((d) => d.chuDe.includes('Giáp khắc Kỷ'))!.vanBan).toContain('khác âm dương');
  });
});

describe('Luận giải chi tiết — cấu trúc và nội dung', () => {
  it('mọi đoạn có chủ đề/văn bản/ruleId/loại hợp lệ và đủ chi tiết', () => {
    const c = chartOf(vectors.fixtures[0] as Fixture);
    expect(c.luanGiai.length).toBeGreaterThanOrEqual(18); // chi tiết: ~25-30 đoạn
    for (const d of c.luanGiai) {
      expect(d.chuDe.length).toBeGreaterThan(0);
      expect(d.vanBan.length).toBeGreaterThan(10);
      expect(d.ruleId.length).toBeGreaterThan(0);
      expect(['data', 'heuristic']).toContain(d.loai);
    }
  });

  it('mỗi trụ được luận riêng thiên can VÀ địa chi (8 mục)', () => {
    const c = chartOf(vectors.fixtures[0] as Fixture);
    for (const tu of ['nien', 'nguyet', 'nhat', 'thoi']) {
      expect(c.luanGiai.some((d) => d.chuDe === `Trụ ${tu} — thiên can ${c.tuTru[tu as 'nien'].can} (${c.tuTru[tu as 'nien'].thapThan})`)).toBe(true);
      expect(c.luanGiai.some((d) => d.chuDe === `Trụ ${tu} — địa chi ${c.tuTru[tu as 'nien'].chi}`)).toBe(true);
    }
  });

  it('có mục nguyệt lệnh riêng (yếu tố quan trọng nhất)', () => {
    const c = chartOf((vectors.fixtures as Fixture[]).find((f) => f.id === 'fixture-chinh')!);
    const muc = c.luanGiai.find((d) => d.chuDe.includes('Nguyệt lệnh'));
    expect(muc).toBeDefined();
    expect(muc!.vanBan).toContain('mùa Hạ');
    expect(muc!.vanBan).toContain('tử');
  });

  it('có mục đắc địa — nhật can tại 4 chi dùng map trường sinh', () => {
    const c = chartOf((vectors.fixtures as Fixture[]).find((f) => f.id === 'fixture-chinh')!);
    const muc = c.luanGiai.find((d) => d.chuDe.includes('Đắc địa'));
    expect(muc).toBeDefined();
    for (const chi of ['Ngọ', 'Tỵ', 'Thìn', 'Mùi']) {
      expect(muc!.vanBan).toContain(chi);
    }
  });

  it('luận Na Âm có ý nghĩa theo bảng na-am-y-nghia', () => {
    const c = chartOf((vectors.fixtures as Fixture[]).find((f) => f.id === 'fixture-chinh')!);
    const muc = c.luanGiai.find((d) => d.vanBan.includes('Na âm Canh Ngọ'));
    expect(muc).toBeDefined();
    expect(muc!.vanBan).toContain('Lộ Bàng Thổ');
    expect(muc!.vanBan.length).toBeGreaterThan(120); // có câu ý nghĩa na âm
  });

  it('luận giải có mục cường/nhược + dụng thần + định hướng hành động', () => {
    const fx = (vectors.fixtures as Fixture[]).find((f) => f.id === 'fixture-chinh')!;
    const c = chartOf(fx);
    const muc = c.luanGiai.find((d) => d.chuDe.includes('Thân cường/nhược'));
    expect(muc).toBeDefined();
    expect(muc!.vanBan).toContain('CÂN BẰNG'); // đợt 13: đắc địa đếm đúng Ấn Thổ ở 4 chi → cân bằng (trước đây neo lỗi nhược)
    expect(muc!.vanBan).toContain(c.dungThan.dungThan);
    expect(muc!.vanBan).toContain('định hướng');
  });

  it('LUỌN ĐỦ 8 đại vận (không còn slice 4 vận đầu)', () => {
    const c = chartOf((vectors.fixtures as Fixture[]).find((f) => f.id === 'fixture-chinh')!);
    const soMucVan = c.luanGiai.filter((d) => d.chuDe.startsWith('Đại vận') && !d.chuDe.includes('tổng quan')).length;
    expect(soMucVan).toBe(8);
    expect(c.luanGiai.some((d) => d.chuDe.includes('Kỷ Sửu'))).toBe(true); // vận cuối
  });

  it('có mục lưu niên năm hiện tại với can chi đúng chu kỳ 60', () => {
    const c = chartOf((vectors.fixtures as Fixture[]).find((f) => f.id === 'fixture-chinh')!);
    const nam = new Date().getFullYear();
    const iCan = (((nam - 4) % 10) + 10) % 10;
    const iChi = (((nam - 4) % 12) + 12) % 12;
    const can = ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý'][iCan];
    const chi = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi'][iChi];
    const muc = c.luanGiai.find((d) => d.chuDe.includes(`Lưu niên ${nam}`));
    expect(muc).toBeDefined();
    expect(muc!.chuDe).toContain(`${can} ${chi}`);
  });

  it('fixture-chinh (Canh Ngọ + Mùi) phát hiện lục hợp Ngọ-Mùi trong luận giải', () => {
    const c = chartOf((vectors.fixtures as Fixture[]).find((f) => f.id === 'fixture-chinh')!);
    expect(c.luanGiai.some((d) => d.chuDe.includes('Lục hợp Ngọ — Mùi'))).toBe(true);
  });

  it('mục đại vận tổng quan nêu đúng hướng và dụng thần', () => {
    const fx = (vectors.fixtures as Fixture[]).find((f) => f.id === 'davvan-amnam')!;
    const c = chartOf(fx);
    const tongQuan = c.luanGiai.find((d) => d.chuDe.includes('Đại vận — tổng quan'));
    expect(tongQuan!.vanBan).toContain('NGHỊCH');
    expect(tongQuan!.vanBan).toContain(c.dungThan.dungThan);
  });

  it('buildChart luôn gắn luanGiai vào Chart', () => {
    const c = chartOf((vectors.fixtures as Fixture[]).find((f) => f.id === 'canhlong')!);
    expect(Array.isArray(c.luanGiai)).toBe(true);
    expect(c.luanGiai.length).toBeGreaterThan(0);
  });
});

describe('Tự sự (ngôn ngữ cho người đọc) + tổ hợp kinh điển', () => {
  it('chart có tuSu đủ 6 mục, văn xuôi không chứa tag kỹ thuật', () => {
    const c = chartOf((vectors.fixtures as Fixture[]).find((f) => f.id === 'fixture-chinh')!);
    expect(c.tuSu.length).toBeGreaterThanOrEqual(6);
    const cacTieuDe = c.tuSu.map((s) => s.tieuDe);
    expect(cacTieuDe.some((t) => t.includes('bản chất'))).toBe(true);
    expect(cacTieuDe.some((t) => t.toLowerCase().includes('việc làm'))).toBe(true);
    expect(cacTieuDe.some((t) => t.includes('Tài lộc'))).toBe(true);
    expect(cacTieuDe.some((t) => t.includes('Gia đạo'))).toBe(true);
    expect(cacTieuDe.some((t) => t.includes('Vận trình'))).toBe(true);
    for (const s of c.tuSu) {
      expect(s.noiDung).not.toContain('METHOD-HEURISTIC');
      expect(s.noiDung).not.toContain('ruleId');
      expect(s.noiDung.length).toBeGreaterThan(60);
    }
  });

  it('tự sự nêu đúng thập thần nổi bật và dụng thần bằng ngôn ngữ người đọc', () => {
    const c = chartOf((vectors.fixtures as Fixture[]).find((f) => f.id === 'fixture-chinh')!);
    const khaiQuat = c.tuSu.find((s) => s.tieuDe.includes('bản chất'))!;
    expect(khaiQuat.noiDung).toContain('Tỷ Kiên'); // nổi bật nhất của fixture-chinh (3/12)
    const vanTrinh = c.tuSu.find((s) => s.tieuDe.includes('Vận trình'))!;
    expect(vanTrinh.noiDung).toContain(c.dungThan.dungThan);
    expect(vanTrinh.noiDung).toContain('bản đồ địa hình'); // ngôn ngữ ví von cho người đọc
  });

  it('tổ hợp: fixture-chinh có Thương Quan + Chính Quan → Thương quan kiến quan', () => {
    const c = chartOf((vectors.fixtures as Fixture[]).find((f) => f.id === 'fixture-chinh')!);
    // Thương Quan (thời can Quý + tàng Thìn), Chính Quan (tàng Ngọ + tàng Mùi) → đủ điều kiện
    const muc = c.tuSu.find((s) => s.tieuDe.includes('tổ hợp cổ thư'));
    expect(muc).toBeDefined();
    expect(muc!.noiDung).toContain('Thương quan kiến quan');
  });

  it('phatHienToHop: tổ hợp chỉ kích hoạt khi đủ điều kiện (kiểm tra ngược)', () => {
    const c = chartOf((vectors.fixtures as Fixture[]).find((f) => f.id === 'canhlong')!);
    // Tân Mão / Đinh Dậu / Canh Ngọ / Bính Tý, nhật can Canh:
    // Tỷ Kiên: 1 (canh niên) + 1 (tàng Tỵ? — không) → ít; Chính Tài: có
    // Điều kiện ty-kiep-trong-tai (Tỷ Kiên ≥2 + Kiếp Tài ≥1 + Tài ≤1) không thể đủ
    const coTrangTai = c.tuSu.some((s) => s.noiDung.includes('tỷ kiếp tranh tài'));
    expect(coTrangTai).toBe(false);
  });

  it('demThapThan đếm đúng tổng vị trí = 4 can + tổng tàng can (động theo chi)', () => {
    const c = chartOf((vectors.fixtures as Fixture[]).find((f) => f.id === 'fixture-chinh')!);
    const dem = demThapThan(c);
    const tong = Object.values(dem).reduce((s, v) => s + v.tong, 0);
    const soTang = [c.tuTru.nien, c.tuTru.nguyet, c.tuTru.nhat, c.tuTru.thoi].reduce(
      (s, p) => s + p.tangCan.length,
      0
    );
    expect(tong).toBe(4 + soTang);
    expect(tong).toBe(15); // bộ này: Ngọ(2)+Tỵ(3)+Thìn(3)+Mùi(3) = 11 tàng can + 4 can
  });
});
