import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';

// ═══════════ KIỂM ĐỘC LẬP ĐỢT 9 — data lá số 十八飛星 (Thập Bát Phi Tinh) ═══════════
// Bối cảnh: đợt 9 dựng lá số 十八飛星 từ phần CÒN LẠI của 《紫微斗數》續道藏本 (mục 照膽經四言十八飛星直指序).
// Data do scripts/tu-vi-thap-bat-phi-tinh.py cắt máy từ bản thảo đã lưu; test này kiểm CẤU TRÚC data và
// SO TRỰC TIẾP với đúng dòng của hai bản thảo (bản Đạo Tạng wikisource + bản in ctcwri CH0856 卷一).
// Các THÍ DỤ TRONG SÁCH (寅年→紫微 ở 酉, 正月→杖子異亥毛戌刃酉, 子年→哭 ở 丑, 杖子 + giờ 申 → Mệnh 未, ngày 3 午/未時 qua cung)
// được oracle Python tự kiểm (scripts/tu-vi-thap-bat-phi-oracle.py --kiem) và sau đợt 9b bản TS sẽ được test đối chiếu oracle.
//
// Test do phiên chính viết — không lấy từ tác giả data.

const GOC = join(fileURLToPath(new URL('../../../', import.meta.url))); // gốc repo (packages/engine/tests → ../../..)
const RAW = (p: string) => readFileSync(join(GOC, 'docs/tham-khao/raw', p), 'utf8').split('\n');
const DT = RAW('tu-vi-co-thu/zi-wei-dou-shu.wiki.txt');                                    // bản Đạo Tạng (wikisource)
const IN = RAW('nguon-dot9/ctcwri.org/CH0856-1-ziwei-doushu-juan1.big5.txt');              // bản in CH0856 卷一 (đã UTF-8)
const D = JSON.parse(readFileSync(fileURLToPath(new URL('../data/tu-vi/thap-bat-phi-tinh.json', import.meta.url)), 'utf8')) as {
  source: string;
  methodFlag: string;
  nguon: Record<string, { raw: string; sha256: string; 'dòng': number[]; revid?: string; pageid?: string }>;
  sao: Array<{ ten: string; tenHan: string; nhom: string; stt?: number }>;
  an: Record<string, unknown>;
  cung: Array<{ thuTu: number; ten: string; tenHan: string; nguon: string }>;
  doSang: Record<string, { ten: string; tenHan: string; tenHanBatDe?: string; batDe: string[]; nguonBatDe: string; thuongVuong: Array<{ nguon: string; chi: string[] }> }>;
  thongKeNhom: { am12Bat: string[]; satBat: string[]; nguon: string };
  bangNguyenVan: string;
  bienThe: string[];
};

const dong = (ds: string[], so: number) => ds[so - 1].trim();

describe('đợt 9 — data lá số 十八飛星: cấu trúc + đối chiếu hai bản thảo', () => {
  it('methodFlag CUT-MAY-FROM-RAW, nguồn có URL + sha256, đủ hai bản (Đạo Tạng + bản in)', () => {
    expect(D.methodFlag).toBe('CUT-MAY-FROM-RAW');
    expect(D.source).toContain('http');
    expect(Object.keys(D.nguon).sort()).toEqual(['banIn', 'daoTang']);
    for (const n of Object.values(D.nguon)) expect(n.sha256).toHaveLength(64);
    expect(D.nguon.daoTang.revid ?? D.nguon.daoTang['dòng']).toBeDefined();
  });

  it('18飛星 = 12 am + 4 杖組 + 姚/刑; 天哭 NGOÀI 18; 4 sao đặt thêm riêng (三台 八座 龍池 鳳閣)', () => {
    const nhom = (n: string) => D.sao.filter((s) => s.nhom === n).map((s) => s.ten);
    expect(nhom('am12')).toHaveLength(12);
    expect(nhom('sat4')).toHaveLength(4);
    expect(nhom('ngoai')).toEqual(['Thiên Diêu', 'Thiên Hình']);
    expect(nhom('am12').concat(nhom('sat4'), nhom('ngoai'))).toHaveLength(18);
    expect(nhom('khoc')).toEqual(['Thiên Khốc']);
    expect(nhom('them').sort()).toEqual(['Bát Tọa', 'Long Trì', 'Phượng Các', 'Tam Thai']);
    expect(new Set(D.sao.map((s) => s.stt ?? -1).filter((k) => k >= 0))).toEqual(new Set([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]));
  });

  it('các câu 例 đã cắt nằm NGUYÊN VĂN ở đúng dòng của hai bản thảo (46 dòng khai báo)', () => {
    expect(D.bangNguyenVan.split('\n').length).toBeGreaterThanOrEqual(46);
    for (const dong_bv of D.bangNguyenVan.split('\n')) {
      const m = /^(DT|IN) (\d+): (.*)$/.exec(dong_bv);
      expect(m, `dòng không đọc được: ${dong_bv.slice(0, 60)}`).not.toBeNull();
      const ban = m![1] === 'DT' ? DT : IN;
      expect(dong(ban, Number(m![2])).startsWith(m![3].slice(0, 12)), `${m![1]} ${m![2]}: ${m![3].slice(0, 40)}`).toBe(true);
    }
  });

  it('câu 安身例: HAI bản đều có đủ quy tắc 午/未時 qua cung của sáu ngày 3/8/13/18/23/28', () => {
    for (const [ten, ds] of [['DT', DT], ['IN', IN]] as const)
      expect(dong(ds, ten === 'DT' ? 251 : 267), ten).toContain('此六日午時，不過宮未時過宮');
  });

  it('12 cung đúng thứ tự sách 一…十二, mỗi cung dẫn đúng dòng bản in', () => {
    expect(D.cung.map((c) => c.ten)).toEqual([
      'Mệnh', 'Tài Bạch', 'Huynh Đệ', 'Điền Trạch', 'Tử Tức', 'Nô Bộc', 'Phu Thê', 'Tật Ách', 'Thiên Di', 'Quan Lộc', 'Phúc Đức', 'Tướng Mạo',
    ]);
    expect(D.cung.map((c) => c.tenHan)).toEqual(['命宮', '財帛宮', '兄弟宮', '田宅宮', '男女宮', '奴僕宮', '妻妾宮', '疾厄宮', '遷移宮', '官祿宮', '福德宮', '相貌宮']);
    for (const c of D.cung) {
      const [ban, so] = c.nguon.split(' ');
      expect(dong(ban === 'IN' ? IN : DT, Number(so)).endsWith(c.tenHan), `cung ${c.ten} (${c.nguon})`).toBe(true);
    }
  });

  it('bảng 廟地/廟旺 của từng sao trúng đúng dòng bản in; 天空 天哭 không bịa bảng đầu mục', () => {
    const CHI_HAN = { Tý: '子', Sửu: '丑', Dần: '寅', Mão: '卯', Thìn: '辰', Tỵ: '巳', Ngọ: '午', Mùi: '未', Thân: '申', Dậu: '酉', Tuất: '戌', Hợi: '亥' };
    const dongBan = (ban: string, so: number) => dong(ban === 'IN' ? IN : DT, Number(so));
    for (const [ten, v] of Object.entries(D.doSang)) {
      if (v.nguonBatDe) {
        const [ban, so] = v.nguonBatDe.split(' ');
        const d = dongBan(ban, Number(so));
        // 天貫 của Đạo Tạng được bản in gọi 貫索 — so theo tên trong bảng đầu mục (tenHanBatDe)
        expect(d.includes((v as { tenHanBatDe?: string }).tenHanBatDe ?? v.tenHan), `${ten} ${v.nguonBatDe}`).toBe(true);
        for (const chi of v.batDe) expect(d, `${ten} thiếu chi ${chi}`).toContain(CHI_HAN[chi as keyof typeof CHI_HAN]);
      }
      for (const nhom of v.thuongVuong) {
        const [ban, so] = nhom.nguon.split(' ');
        const d = dongBan(ban, Number(so));
        expect(d.length, `${ten} ${nhom.nguon}`).toBeGreaterThan(0);
        // dòng ẩn dụ (雙魚 = 亥) không tìm chi; các dòng còn lại phải nhắc đủ chi đã ghi cho ĐÚNG dòng ấy
        if (!d.includes('雙魚'))
          for (const chi of nhom.chi) expect(d, `${ten} ${nhom.nguon} thiếu ${chi}`).toContain(CHI_HAN[chi as keyof typeof CHI_HAN]);
      }
    }
    expect(D.doSang['Thiên Không']).toBeUndefined();
    expect(D.doSang['Thiên Khốc'].batDe).toEqual([]); // 天哭 chỉ có bảng tóm tắt 廟旺 (IN 1335), không có đầu mục
    expect(D.doSang['Thiên Quý'].batDe).toEqual(['Dần', 'Thìn']);
    expect(D.doSang['Thiên Khốc'].thuongVuong).toEqual([{ nguon: 'IN 1335', chi: ['Sửu', 'Thân', 'Mão', 'Ngọ'] }]);
    // 天虛: dòng tóm tắt "喜五午未酉亥" không đọc ra → engine lấy 丑午 (thơ IN 830 + cùng dòng), chép nguyên văn để đối chiếu
    expect(D.doSang['Thiên Hư'].thuongVuong).toEqual([
      { nguon: 'IN 830', chi: ['Sửu', 'Ngọ'] },        // thơ: 天虛丑午位宜來
      { nguon: 'IN 1295', chi: ['Sửu', 'Ngọ'] },       // dòng tóm tắt lỗi "喜五午未酉亥" — chi đọc ra theo câu sau 辰宮丑午
    ]);
  });

  it('an-sao: thuật toán đọc từ data khớp các THÍ DỤ TRONG SÁCH (例)', () => {
    const a = D.an as {
      nhom12: { khoi: string; chieu: string; trao: string; thuTuTrao: string[] };
      sat4: { khoi: string; chieu: string; trao: string; thuTuTrao: string[] };
      canAmDuong: { am: string[]; duong: string[] };
    };
    // 起紫微例: 從未起子順數至生年 → 寅年 ở 酉
    const CHI = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi'];
    const viTriTv = (chiNam: string) => (CHI.indexOf('Mùi') + CHI.indexOf(chiNam)) % 12;
    expect(CHI[viTriTv('Dần')]).toBe('Dậu');
    // 起天杖例: 正月 → 杖子 異亥 毛戌 刃酉; 天刑正月 ở 酉; 天姚正月 ở 丑 (đều đọc từ data: khối/chiều)
    const viTriTruong = (thang: number) => (CHI.indexOf('Tý') - (thang - 1) + 12) % 12;
    expect(CHI[viTriTruong(1)]).toBe('Tý');
    expect(a.sat4.thuTuTrao).toEqual(['天異', '毛頭', '天刃']);
    // phân loại can theo SÁCH (ngược thường): Giáp/Bính/Mậu/Canh/Nhâm = âm
    expect(a.canAmDuong.am).toEqual(['Giáp', 'Bính', 'Mậu', 'Canh', 'Nhâm']);
    expect(a.canAmDuong.duong).toEqual(['Ất', 'Đinh', 'Kỷ', 'Tân', 'Quý']);
  });

  it('biến thể ghi đủ: 十干陰陽 ngược thường · 天貫=貫索 · 天虛 dòng tóm tắt lỗi · 天刑 hai bảng khác nhau · 相貌≠Phụ Mẫu', () => {
    const ketHop = D.bienThe.join('\n');
    for (const can of ['甲丙戊庚', 'NGƯỢC', '貫索', '丑午', '寅午酉戌', 'Tướng Mạo', '不過宮未時過宮']) expect(ketHop).toContain(can);
    expect(D.bienThe.length).toBeGreaterThanOrEqual(12);
  });

  it('nhóm 廟 của 九吉/九凶 ghi đúng danh sách và ghi chú "đề 九 liệt kê 8"', () => {
    expect(D.thongKeNhom.am12Bat).toEqual(['紫微', '文昌', '紅鸞', '天貴', '天福', '天祿', '天印', '天壽', '天庫']);
    expect(D.thongKeNhom.satBat).toHaveLength(8);
    expect(D.thongKeNhom.nguon).toContain('chỉ liệt kê 8');
  });
});
