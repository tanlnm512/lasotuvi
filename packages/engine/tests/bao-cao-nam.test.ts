import { describe, it, expect } from 'vitest';
import { buildChart, buildBaoCaoNam } from '../src/engine';
import { queTheoSo, haoTuCua } from '../src/kinh-dich';

const chartGoc = buildChart({
  calendar: 'duong',
  date: { year: 1990, month: 12, day: 5 },
  hour: 10,
  minute: 0,
  gender: 'nam',
  tz: 7,
});

describe('Báo cáo năm — test vectors tài liệu §14', () => {
  it('lá số gốc (05/12/1990 10:00) ra đúng tứ trụ tài liệu: Canh Ngọ · Đinh Hợi · Giáp Thìn · Kỷ Tỵ', () => {
    expect(`${chartGoc.tuTru.nien.can} ${chartGoc.tuTru.nien.chi}`).toBe('Canh Ngọ');
    expect(`${chartGoc.tuTru.nguyet.can} ${chartGoc.tuTru.nguyet.chi}`).toBe('Đinh Hợi');
    expect(`${chartGoc.tuTru.nhat.can} ${chartGoc.tuTru.nhat.chi}`).toBe('Giáp Thìn');
    expect(`${chartGoc.tuTru.thoi.can} ${chartGoc.tuTru.thoi.chi}`).toBe('Kỷ Tỵ');
  });
});

describe('Báo cáo năm 2027 (Đinh Mùi) cho lá số gốc', () => {
  const bc = buildBaoCaoNam(chartGoc, 2027);

  it('trụ năm 2027 = Đinh Mùi', () => {
    expect(bc.namCanChi).toBe('Đinh Mùi');
  });

  it('12 tháng đúng chuỗi can chi tài liệu (Nhâm Dần → Quý Sửu)', () => {
    const kyVong = ['Nhâm Dần', 'Quý Mão', 'Giáp Thìn', 'Ất Tỵ', 'Bính Ngọ', 'Đinh Mùi', 'Mậu Thân', 'Kỷ Dậu', 'Canh Tuất', 'Tân Hợi', 'Nhâm Tý', 'Quý Sửu'];
    bc.thang12.forEach((t, i) => {
      expect(`${t.can} ${t.chi}`, `tháng ${i + 1}`).toBe(kyVong[i]);
    });
  });

  it('mở cửa từ Lập Xuân (tháng 1 bắt đầu ~04/02/2027)', () => {
    expect(bc.thang12[0].batDau).toBe('04/02');
  });

  it('ma trận tương tác: Ngọ–Mùi lục hợp, Mùi–Thìn vô xung hình hại (Bài 03 của tài liệu)', () => {
    const namGoc = bc.toHopNam.find((t) => t.truCung === 'Năm gốc')!;
    expect(namGoc.chiNhan).toContain('Lục hợp');
    const ngayGoc = bc.toHopNam.find((t) => t.truCung === 'Ngày gốc')!;
    expect(ngayGoc.chiNhan).not.toContain('Xung');
    const gioGoc = bc.toHopNam.find((t) => t.truCung === 'Giờ gốc')!;
    expect(gioGoc.canNhan).toContain('Kỷ'); // Đinh sinh Kỷ
  });

  it('quẻ năm = Mai Hoa mệnh-vận: Hỏa Thiên Đại Hữu (quẻ 14), ngũ hào động, biến Thuần Càn (quẻ 1)', () => {
    expect(bc.que.soQue).toBe(14);
    expect(bc.que.tenQue).toContain('Đại Hữu');
    expect(bc.que.hao).toEqual([1, 1, 1, 1, 0, 1]); // Càn dưới + Ly trên, ngũ hào Âm
    expect(bc.que.dongHao).toBe(5);
    expect(bc.que.bienSo).toBe(1);
    expect(bc.que.bienTen).toContain('Càn');
  });

  it('thể-dụng: ngũ hào ở thượng quái Ly → Dụng Hỏa, Thể Càn Kim — Dụng khắc Thể (rèn trong lửa)', () => {
    expect(bc.que.dung.ten).toBe('Ly');
    expect(bc.que.dung.hanh).toBe('Hỏa');
    expect(bc.que.the.ten).toBe('Càn');
    expect(bc.que.the.hanh).toBe('Kim');
    expect(bc.que.nhanTheDung).toContain('áp lực rèn');
  });

  it('đủ cấu trúc: 12 tháng, điểm/★/nhãn, 4 phương diện, 6 luật, lực ngũ hành', () => {
    expect(bc.thang12.length).toBe(12);
    for (const t of bc.thang12) {
      expect(t.sao).toBeGreaterThanOrEqual(1);
      expect(t.sao).toBeLessThanOrEqual(5);
      expect(['Vượng nhất', 'Vượng', 'Trung', 'Thủ', 'Thủ nhất']).toContain(t.tenNhan);
      expect(t.batDau).toMatch(/^\d{2}\/\d{2}$/);
    }
    expect(bc.phongDien.length).toBe(4);
    expect(bc.luat.length).toBe(6);
    expect(bc.lucNguHanh.length).toBe(5);
    expect(bc.topVuong.length).toBe(3);
    expect(bc.topXau.length).toBe(3);
  });

  it('tự hình chỉ nhận khi trùng chi; cặp chi khác nhau trong nhóm 4 chi không bị gán hình', () => {
    const thinh = bc.thang12.find((t) => t.chi === 'Thìn')!;
    for (const x of thinh.tuongTac) {
      if (x.noiDung.includes('Thìn–Ngọ') || x.noiDung.includes('Ngọ–Thìn')) {
        throw new Error(`Thìn–Ngọ (khác chi) không được gán tự hình: ${x.noiDung}`);
      }
    }
    const dm = bc.thang12.find((t) => t.chi === 'Mùi')!;
    expect(dm.tuongTac.some((x) => x.noiDung.includes('Mùi–Mùi'))).toBe(true); // trùng chi năm
  });
});


describe('Báo cáo năm — hào động có hào từ', () => {
  it('hào động ngũ hào quẻ 14 = 六五 (hào Âm) "厥孚交如，威如；吉" (nguyên văn + dịch)', () => {
    const bc = buildBaoCaoNam(chartGoc, 2027);
    expect(bc.que.dongHaoLabel).toBe('六五');
    expect(bc.que.dongHaoTuHan).toContain('厥孚交如');
    expect(bc.que.dongHaoTu.length).toBeGreaterThan(20);
    // đối chiếu hào từ gốc của quẻ 14 (mẫu HTML cũng vẽ hào động dạng Âm)
    const cau = haoTuCua(queTheoSo(bc.que.soQue)).find((h) => h.label === '六五');
    expect(cau!.han).toBe(bc.que.dongHaoTuHan);
  });
});

describe('Báo cáo năm — vòng 12 Thái Tuế lưu niên', () => {
  it('lá gốc (tuổi Ngọ) năm 2027 Đinh Mùi → Thái Dương (+1); đủ 12 vị trí từ chi tuổi; tuổi Tý năm 2032 Tý → Thái Tuế', () => {
    const bc = buildBaoCaoNam(chartGoc, 2027);
    expect(bc.namCanChi).toBe('Đinh Mùi');
    expect(bc.thaiTue).toMatchObject({ chiNamSinh: 'Ngọ', chiNamXem: 'Mùi' });
    expect(bc.thaiTue.saoNam).toMatchObject({ ten: 'Thái Dương', khoangCach: 1, tenHan: '太陽', coThuXacNhan: false });
    expect(bc.thaiTue.viTri.map((v) => v.chi)).toEqual(['Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi', 'Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ']);
    expect(bc.thaiTue.viTri.filter((v) => v.coThuXacNhan).map((v) => v.ten)).toEqual(['Thái Tuế', 'Tang Môn', 'Quan Phù', 'Tử Phù', 'Điếu Khách', 'Bệnh Phù']);
    expect(bc.quyUoc.some((q) => q.includes('Vòng Thái Tuế'))).toBe(true);
    // năm 2026 Bính Ngọ: năm trùng chi tuổi → Thái Tuế
    expect(buildBaoCaoNam(chartGoc, 2026).thaiTue.saoNam).toMatchObject({ ten: 'Thái Tuế', khoangCach: 0, coThuXacNhan: true });
  });
});

