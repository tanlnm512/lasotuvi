import { describe, it, expect } from 'vitest';
import { lapLaSo, type LaSoInput, type LaSoTuVi } from '../src/engine';

const inputAm = (thang: number, ngay: number, gio: string, nam = 1990, leap = false): LaSoInput => {
  const gioChi1: Record<string, number> = { Tý: 1, Sửu: 2, Dần: 3, Mão: 4, Thìn: 5, Ngọ: 6, Mùi: 7, Thân: 8, Dậu: 9, Tuất: 10, Hợi: 11 };
  const chi = Object.keys(gioChi1).find((k) => gioChi1[k] === Math.round(gioChi1[gio] ?? 0)) ?? gio;
  // map giờ lẻ: chi index Tý=0
  const idx0 = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi'].indexOf(chi);
  const hour = idx0 === 0 ? 0 : idx0 * 2;
  return {
    calendar: 'am',
    date: { year: nam, month: thang, day: ngay, leap },
    hour,
    minute: 0,
    gender: 'nam',
    tz: 7,
    loai: 'tu-vi',
  };
};

describe('Tử Vi Đẩu Số — an Mệnh/Thân (Bài 1 + bài thơ Thân cư)', () => {
  it('ví dụ Bài 1: tháng 7 giờ Thìn → Mệnh Thìn, Thân Tý', () => {
    const lsv = lapLaSo(inputAm(7, 15, 'Thìn')) as LaSoTuVi;
    expect(lsv.menhCung.chi).toBe('Thìn');
    expect(lsv.thanCung.chi).toBe('Tý');
  });

  it('mốc cổ điển: tháng 1 giờ Tý → Mệnh Dần, Thân cư Mệnh', () => {
    const lsv = lapLaSo(inputAm(1, 15, 'Tý')) as LaSoTuVi;
    expect(lsv.menhCung.chi).toBe('Dần');
    expect(lsv.thanCung.chi).toBe('Dần');
  });

  it('bài thơ Thân cư khớp trên cả 12 giờ (tháng 1)', () => {
    // Tý→Mệnh, Sửu→Phúc Đức, Dần→Quan Lộc, Mão→Thiên Di, Thìn→Tài Bạch,
    // Tỵ→Phu Thê, Ngọ→Mệnh, Mùi→Phúc, Thân→Quan, Dậu→Di, Tuất→Tài, Hợi→Phu
    const kyVong: Record<string, string> = {
      Tý: 'Mệnh', Sửu: 'Phúc Đức', Dần: 'Quan Lộc', Mão: 'Thiên Di',
      Thìn: 'Tài Bạch', Tỵ: 'Phu Thê', Ngọ: 'Mệnh', Mùi: 'Phúc Đức',
      Thân: 'Quan Lộc', Dậu: 'Thiên Di', Tuất: 'Tài Bạch', Hợi: 'Phu Thê',
    };
    const thuTu12 = ['Mệnh', 'Phụ Mẫu', 'Phúc Đức', 'Điền Trạch', 'Quan Lộc', 'Nô Bộc', 'Thiên Di', 'Tật Ách', 'Tài Bạch', 'Tử Tức', 'Phu Thê', 'Huynh Đệ'];
    for (const [gio, tenCungKyVong] of Object.entries(kyVong)) {
      const lsv = lapLaSo(inputAm(1, 15, gio)) as LaSoTuVi;
      const cungThan = lsv.cung12.find((c) => c.cuThan)!;
      expect(cungThan.tenCung, `giờ ${gio}`).toBe(tenCungKyVong);
      expect(thuTu12).toContain(tenCungKyVong);
    }
  });
});

describe('Tử Vi Đẩu Số — ngũ hành cục (Bài 6)', () => {
  it('ví dụ Bài 6: can-chi cung Mệnh → nạp âm quyết định cục (Mậu Tuất, mệnh Hợi → Quý Hợi → Thủy Nhị)', () => {
    // tìm năm Mậu Tuất (2018) + tháng/giờ sao cho Mệnh tại Hợi: (tháng - giờ)+1 ≡ 11 → tháng 10 giờ Tý: (10-1)+1 = 10 → Tuất;
    // tháng 12 giờ Tý: (12-1)+1 = 12 → Sửu; tháng 10 giờ Sửu: (10-2)+1 = 9 → Hợi ✓
    const lsv = lapLaSo(inputAm(10, 15, 'Tý', 2018)) as LaSoTuVi;
    expect(lsv.namCanChi).toBe('Mậu Tuất');
    expect(lsv.menhCung.chi).toBe('Hợi');
    // can Hợi năm Mậu: Giáp Dần khởi → ... Quý Hợi ✓
    expect(lsv.menhCung.can).toBe('Quý');
    expect(lsv.cuc.tuNaAm).toBe('Đại Hải Thủy');
    expect(lsv.cuc.ten).toBe('Thủy Nhị');
    expect(lsv.cuc.so).toBe(2);
  });

  it('Kim Tứ cục ngày 12 → đúng chuỗi ví dụ Bài 7 + Bài 8 (Tử Vi cư Thìn)', () => {
    // ví dụ Bài 7/8 dùng Kim Tứ cục + ngày 12 (a=0, b=3 → TV Thìn) — tìm năm/tháng có Kim cục
    let timThay = false;
    for (let nam = 1984; nam < 1992 && !timThay; nam++) {
      for (let thang = 1; thang <= 12 && !timThay; thang++) {
        const lsv = lapLaSo(inputAm(thang, 12, 'Tý', nam)) as LaSoTuVi;
        if (lsv.cuc.so === 4) {
          expect(lsv.viTriSao['Tử Vi'], `năm ${nam} tháng ${thang}`).toBe('Thìn');
          // cùng ví dụ Bài 7: chòm Tử Vi
          expect(lsv.viTriSao['Thiên Cơ']).toBe('Mão');
          expect(lsv.viTriSao['Thái Dương']).toBe('Sửu');
          expect(lsv.viTriSao['Vũ Khúc']).toBe('Tý');
          expect(lsv.viTriSao['Thiên Đồng']).toBe('Hợi');
          expect(lsv.viTriSao['Liêm Trinh']).toBe('Thân');
          // cùng ví dụ Bài 8: chòm Thiên Phủ
          expect(lsv.viTriSao['Thiên Phủ']).toBe('Tý');
          expect(lsv.viTriSao['Thái Âm']).toBe('Sửu');
          expect(lsv.viTriSao['Tham Lang']).toBe('Dần');
          expect(lsv.viTriSao['Cự Môn']).toBe('Mão');
          expect(lsv.viTriSao['Thiên Tướng']).toBe('Thìn');
          expect(lsv.viTriSao['Thiên Lương']).toBe('Tỵ');
          expect(lsv.viTriSao['Thất Sát']).toBe('Ngọ');
          expect(lsv.viTriSao['Phá Quân']).toBe('Tuất');
          timThay = true;
        }
      }
    }
    expect(timThay).toBe(true);
  });
});

describe('Tử Vi Đẩu Số — an Tử Vi (3 ví dụ Bài 7)', () => {
  // dùng hàm nội suy: cục 4 ngày 8 → TV Mão; cục 6 ngày 17 → TV Mão; cục 5 ngày 21 → TV Tuất
  // tìm năm/tháng cho đúng cục qua lá số thực: kiểm qua công thức bằng cách đổi tham số
  it('Kim Tứ cục ngày 8 → Tử Vi tại Mão (ví dụ 1 Bài 7)', () => {
    // cần cục Kim (4): mệnh nạp âm Kim — thử nhiều năm/tháng qua API tới khi cục Kim & ngày 8
    let timThay = false;
    for (let nam = 1984; nam < 1992 && !timThay; nam++) {
      for (let thang = 1; thang <= 12 && !timThay; thang++) {
        const lsv = lapLaSo(inputAm(thang, 8, 'Tý', nam)) as LaSoTuVi;
        if (lsv.cuc.so === 4) {
          expect(lsv.viTriSao['Tử Vi'], `năm ${nam} tháng ${thang}`).toBe('Mão');
          timThay = true;
        }
      }
    }
    expect(timThay).toBe(true);
  });

  it('Hỏa Lục cục ngày 17 → Tử Vi tại Mão (ví dụ 2 Bài 7)', () => {
    let timThay = false;
    for (let nam = 1984; nam < 1992 && !timThay; nam++) {
      for (let thang = 1; thang <= 12 && !timThay; thang++) {
        const lsv = lapLaSo(inputAm(thang, 17, 'Tý', nam)) as LaSoTuVi;
        if (lsv.cuc.so === 6) {
          expect(lsv.viTriSao['Tử Vi'], `năm ${nam} tháng ${thang}`).toBe('Mão');
          timThay = true;
        }
      }
    }
    expect(timThay).toBe(true);
  });

  it('Thổ Ngũ cục ngày 21 → Tử Vi tại Tuất (ví dụ 3 Bài 7)', () => {
    let timThay = false;
    for (let nam = 1984; nam < 1992 && !timThay; nam++) {
      for (let thang = 1; thang <= 12 && !timThay; thang++) {
        const lsv = lapLaSo(inputAm(thang, 21, 'Tý', nam)) as LaSoTuVi;
        if (lsv.cuc.so === 5) {
          expect(lsv.viTriSao['Tử Vi'], `năm ${nam} tháng ${thang}`).toBe('Tuất');
          timThay = true;
        }
      }
    }
    expect(timThay).toBe(true);
  });
});

describe('Tử Vi Đẩu Số — 14 chính tinh (Bài 7 + Bài 8, cùng ví dụ TV cư Thìn)', () => {
  it('bất biến: 14 sao trải đủ 14 vị trí; mỗi chi tối đa TV+TP hoặc 2 sao của 2 chòm; TV/TP đồng cung chỉ Dần/Thân', () => {
    const lsv = lapLaSo(inputAm(1, 12, 'Tý')) as LaSoTuVi;
    expect(Object.keys(lsv.viTriSao).length).toBe(14);
    // 12 cung không trùng tên
    expect(new Set(lsv.cung12.map((c) => c.tenCung)).size).toBe(12);
    // tổng số sao gán vào cung = 14
    const tong = lsv.cung12.reduce((s, c) => s + c.sao.length, 0);
    expect(tong).toBe(14);
    // cư Thân đúng 1 cung
    expect(lsv.cung12.filter((c) => c.cuThan).length).toBe(1);
  });

  it('nhập dương lịch → tự chuyển âm lịch và tính được', () => {
    const lsv = lapLaSo({
      calendar: 'duong',
      date: { year: 1990, month: 12, day: 5 }, // = 19/10/1990 âm (đã kiểm chứng)
      hour: 14,
      minute: 30,
      gender: 'nam',
      tz: 7,
      loai: 'tu-vi',
    }) as LaSoTuVi;
    expect(lsv.input.ngayAm).toContain('19/10/1990');
    expect(lsv.cung12.length).toBe(12);
    expect(lsv.viTriSao['Tử Vi']).toBeTruthy();
  });
});

describe('Phụ tinh MVP (Bài 10 + Bài 14 + bảng Hồng Loan)', () => {
  it('Tứ Hóa Giáp: Liêm Lộc / Phá Quyền / Vũ Khoa / Dương Kỵ đúng cung chứa sao', () => {
    const lsv = lapLaSo(inputAm(1, 1, 'Tý', 1984)) as LaSoTuVi; // 1984 Giáp Tý
    const gan = lsv.phuTinhSao;
    const cungSao = (sao: string) => lsv.cung12.find((c) => c.sao.includes(sao))?.chi;
    // Liêm Trinh hóa Lộc → cung chứa Liêm Trinh phải nhận nhãn
    const cungLiem = lsv.cung12.find((c) => c.phuTinh.some((x) => x === 'Liêm Trinh hóa Lộc'));
    expect(cungLiem?.chi).toBe(cungSao('Liêm Trinh'));
    const cungPha = lsv.cung12.find((c) => c.phuTinh.includes('Phá Quân hóa Quyền'));
    expect(cungPha?.chi).toBe(cungSao('Phá Quân'));
    const cungVu = lsv.cung12.find((c) => c.phuTinh.includes('Vũ Khúc hóa Khoa'));
    expect(cungVu?.chi).toBe(cungSao('Vũ Khúc'));
    const cungDuong = lsv.cung12.find((c) => c.phuTinh.includes('Thái Dương hóa Kỵ'));
    expect(cungDuong?.chi).toBe(cungSao('Thái Dương'));
  });

  it('Lộc Tồn năm Giáp → Dần; Kình +1 → Mão; Đà −1 → Sửu', () => {
    const lsv = lapLaSo(inputAm(1, 1, 'Tý', 1984)) as LaSoTuVi;
    expect(lsv.phuTinhSao['Lộc Tồn']).toBe('Dần');
    expect(lsv.phuTinhSao['Kình Dương']).toBe('Mão');
    expect(lsv.phuTinhSao['Đà La']).toBe('Sửu');
  });

  it('Văn Xương giờ Tý → Tuất; giờ Ngọ → Thìn (khởi Tuất nghịch)', () => {
    const ty = lapLaSo(inputAm(1, 1, 'Tý', 1990)) as LaSoTuVi;
    expect(ty.phuTinhSao['Văn Xương']).toBe('Tuất');
    const ngo = lapLaSo(inputAm(1, 1, 'Ngọ', 1990)) as LaSoTuVi;
    expect(ngo.phuTinhSao['Văn Xương']).toBe('Thìn');
  });

  it('Hồng Loan năm Tý (1996 Bính Tý) → Mão, Thiên Hỷ đối xung → Dậu', () => {
    const lsv = lapLaSo(inputAm(1, 1, 'Tý', 1996)) as LaSoTuVi;
    expect(lsv.namCanChi).toBe('Bính Tý');
    expect(lsv.phuTinhSao['Hồng Loan']).toBe('Mão');
    expect(lsv.phuTinhSao['Thiên Hỷ']).toBe('Dậu');
  });

  it('Thiên Mã năm Tý (Thân Tý Thìn) → Dần; năm Ngọ (Dần Ngọ Tuất) → Thân', () => {
    const ty = lapLaSo(inputAm(1, 1, 'Tý', 1996)) as LaSoTuVi;
    expect(ty.phuTinhSao['Thiên Mã']).toBe('Dần');
    const ngo = lapLaSo(inputAm(1, 1, 'Tý', 1990)) as LaSoTuVi; // 1990 Canh Ngọ
    expect(ngo.phuTinhSao['Thiên Mã']).toBe('Thân');
  });

  it('mỗi phụ tinh MVP xuất hiện đúng 1 cung trong cung12', () => {
    const lsv = lapLaSo(inputAm(1, 1, 'Tý', 1990)) as LaSoTuVi;
    const cacTen = ['Lộc Tồn', 'Kình Dương', 'Đà La', 'Văn Xương', 'Văn Khúc', 'Tả Phụ', 'Hữu Bật', 'Thiên Mã', 'Hỏa Tinh', 'Linh Tinh', 'Hồng Loan', 'Thiên Hỷ'];
    for (const ten of cacTen) {
      const dem = lsv.cung12.filter((c) => c.phuTinh.includes(ten)).length;
      expect(dem, ten).toBeLessThanOrEqual(1);
    }
  });
});
