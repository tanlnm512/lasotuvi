import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';
import { buildChart } from '../src/engine';
import { buildLuanVanThang, VAN_THANG_LUAN } from '../src/engine/luan-giai-van-thang';

// ═══════════ ĐỢT 10 — LUẬN VẬN THÁNG (data/rules/van-thang-luan.json + src/engine/luan-giai-van-thang.ts) ═══════════
// Kiểm độc lập với generator: trích cổ thư trong data phải là chuỗi con của nối ĐÚNG các dòng ghi trong `dong`
// của file raw (cùng cách test dot9 đọc bản thảo — ĐÈ lên assert của scripts/bo-sung-van-thang-luan.py).

const GOC = fileURLToPath(new URL('../../../', import.meta.url));

const chart = buildChart({
  calendar: 'duong',
  date: { year: 1990, month: 12, day: 5 },
  hour: 10,
  minute: 30,
  gender: 'nam',
  tz: 7,
});
// trụ gốc của lá cố định: Canh Ngọ · Đinh Hợi · Giáp Thìn · Kỷ Tỵ — can ngày Giáp, can giờ Kỷ

const kq = buildLuanVanThang(chart, 2027); // 2027 = Đinh Mùi → ngũ hổ: tháng 1 = Nhâm Dần … tháng 12 = Quý Sửu

const THU_TU_RULE = [
  'thangTamHopNam',
  'thangHoaNam',
  'thangXungNam',
  'thangTrungThangSinh',
  'thangXungThangSinh',
  'thangXungNgaySinh',
  'jcFengShaThang',
  'thapThangThang',
  'dungThanThang',
];
const ruleIdCua = (id: string): string => `van-thang-luan/${id}`;

/** Các quy tắc quan hệ đã phát của một tháng (bỏ 2 quy tắc data luôn phát), theo đúng thứ tự phát */
function ruleQuanHeThang(thang: { doan: Array<{ ruleId: string }> }): string[] {
  return thang.doan
    .map((d) => d.ruleId.replace('van-thang-luan/', ''))
    .filter((id) => !['thapThangThang', 'dungThanThang'].includes(id));
}

/** Đoạn của tháng, lọc theo thứ tự quy tắc trong hợp đồng */
function kiemThuTu(thang: { doan: Array<{ ruleId: string }> }): void {
  const viTri = thang.doan.map((d) => THU_TU_RULE.indexOf(d.ruleId.replace('van-thang-luan/', '')));
  for (let i = 0; i + 1 < viTri.length; i++) {
    expect(viTri[i], `tháng ${thang.doan[i].ruleId}`).toBeLessThan(viTri[i + 1]);
  }
  expect(viTri.every((v) => v >= 0), 'ruleId nằm ngoài danh sách quy tắc').toBe(true);
}

function isoNgay(s: string): number {
  const [y, m, d] = s.split('-').map(Number);
  return Date.UTC(y, m - 1, d);
}

describe('Cấu trúc 12 tháng của năm xem (lá 1990-12-05 10:30 nam, năm 2027 Đinh Mùi)', () => {
  it('đủ 12 tháng, thứ tự 1..12, can chi theo ngũ hổ của can năm (Đinh → Nhâm Dần mở đầu, Quý Sửu kết thúc)', () => {
    expect(kq.thang).toHaveLength(12);
    expect(kq.thang.map((t) => t.thang)).toEqual([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]);
    const duKien = [
      'Nhâm Dần', 'Quý Mão', 'Giáp Thìn', 'Ất Tỵ', 'Bính Ngọ', 'Đinh Mùi',
      'Mậu Thân', 'Kỷ Dậu', 'Canh Tuất', 'Tân Hợi', 'Nhâm Tý', 'Quý Sửu',
    ];
    kq.thang.forEach((t, i) => expect(t.canChi, `tháng ${t.thang}`).toBe(duKien[i]));
    expect(kq.namCanChi).toBe('Đinh Mùi');
    expect(kq.nam).toBe(2027);
  });

  it('ranh giới tiết tăng dần: denNgay là ngày trước tiết kế tiếp, tháng 12 đóng trước Lập Xuân 2028', () => {
    for (let i = 0; i < 12; i++) {
      const t = kq.thang[i];
      expect(isoNgay(t.tuNgay), `tháng ${t.thang}`).toBeLessThan(isoNgay(t.denNgay));
      if (i + 1 < 12) {
        expect(isoNgay(kq.thang[i + 1].tuNgay)).toBe(isoNgay(t.denNgay) + 86_400_000);
      }
    }
    expect(kq.thang[0].tenTietDau).toContain('Lập Xuân');
    expect(kq.thang[0].tuNgay).toBe('2027-02-04'); // Lập Xuân 2027
    expect(kq.thang[11].tenTietDau).toBe('Tiểu Hàn');
    expect(kq.thang[11].tuNgay).toBe('2028-01-06'); // Tiểu Hàn (năm xem + 1)
    expect(kq.thang[11].denNgay).toBe('2028-02-03'); // ngày trước Lập Xuân 2028
  });

  it('ghiChuTietKhi cảnh báo mốc UTC+8 như engine đã có', () => {
    expect(kq.ghiChuTietKhi).toContain('UTC+8');
    expect(kq.ghiChuTietKhi).toContain('lunar-typescript');
  });

  it('mọi đoạn hợp lệ: ruleId/loai/tone/coThu đúng hợp đồng, không còn {…} sót', () => {
    const idCoThu = Object.keys(VAN_THANG_LUAN.coThu);
    for (const t of kq.thang) {
      expect(t.doan.length, `tháng ${t.thang}`).toBeGreaterThanOrEqual(2); // 2 đoạn data luôn phát
      kiemThuTu(t);
      for (const d of t.doan) {
        expect(d.ruleId.startsWith('van-thang-luan/')).toBe(true);
        expect(['data', 'heuristic']).toContain(d.loai);
        expect(['cat', 'hung', 'trung']).toContain(d.tone);
        for (const id of d.coThu) expect(idCoThu).toContain(id);
        expect(d.vanBan).not.toContain('{');
        expect(d.vanBan).not.toContain('}');
        expect(d.chuDe).not.toContain('{');
        expect(d.chuDe).not.toContain('}');
        expect(d.vanBan.length).toBeGreaterThanOrEqual(20);
        expect(d.chuDe).toContain(`Tháng ${t.thang}`);
      }
    }
  });

  it('thapThangThang + dungThanThang luôn phát ở cả 12 tháng, nội dung khớp lá cố định', () => {
    for (const t of kq.thang) {
      const [canThang, chiThang] = t.canChi.split(' ');
      const dThap = t.doan.find((d) => d.ruleId === ruleIdCua('thapThangThang'));
      const dDung = t.doan.find((d) => d.ruleId === ruleIdCua('dungThanThang'));
      expect(dThap, `tháng ${t.thang}`).toBeDefined();
      expect(dDung).toBeDefined();
      expect(dThap!.loai).toBe('data');
      expect(dDung!.loai).toBe('data');
      expect(dThap!.vanBan).toContain(canThang);
      expect(dThap!.vanBan).toContain('Giáp'); // nhật can của lá cố định
      expect(dDung!.vanBan).toContain('dụng thần');
      expect(dDung!.vanBan).toContain(t.tenTietDau);
      expect(dDung!.vanBan).toContain(chiThang);
    }
  });
});

describe('Quy tắc quan hệ tháng–năm / tháng–tứ trụ gốc', () => {
  it('2027 (Mùi): tháng Mão/Hợi tam hợp năm, tháng Ngọ lục hợp năm, tháng Sửu xung năm', () => {
    const theoChi = Object.fromEntries(kq.thang.map((t) => [t.canChi.split(' ')[1], ruleQuanHeThang(t)]));
    expect(theoChi['Mão']).toContain('thangTamHopNam');
    expect(theoChi['Hợi']).toContain('thangTamHopNam');
    expect(theoChi['Ngọ']).toContain('thangHoaNam');
    expect(theoChi['Sửu']).toContain('thangXungNam');
    // tháng tam hợp / lục hợp KHÔNG phát thangXungNam
    for (const chi of ['Mão', 'Hợi', 'Ngọ']) {
      expect(theoChi[chi], `chi ${chi}`).not.toContain('thangXungNam');
    }
    // chi tháng trùng chi năm (tháng Mùi của năm Mùi) không tính tam hợp hay lục hợp
    expect(theoChi['Mùi']).not.toContain('thangTamHopNam');
    expect(theoChi['Mùi']).not.toContain('thangHoaNam');
  });

  it('2027: tháng Hợi trùng trụ tháng sinh; tháng Tỵ xung trụ tháng sinh; tháng Tuất xung trụ ngày sinh', () => {
    const theoChi = Object.fromEntries(kq.thang.map((t) => [t.canChi.split(' ')[1], ruleQuanHeThang(t)]));
    expect(theoChi['Hợi']).toContain('thangTrungThangSinh'); // trụ tháng sinh của lá là Đinh Hợi
    expect(theoChi['Mão']).not.toContain('thangTrungThangSinh');
    expect(theoChi['Tỵ']).toContain('thangXungThangSinh'); // Tỵ xung Hợi
    expect(theoChi['Hợi']).not.toContain('thangXungThangSinh'); // trùng thì không phải xung
    expect(theoChi['Tuất']).toContain('thangXungNgaySinh'); // Tuất xung Thìn (trụ ngày sinh)
    expect(theoChi['Thìn']).not.toContain('thangXungNgaySinh'); // trùng ngày chi không phát
  });

  it('năm Tý (2032): tháng Ngọ phát thangXungNam; tháng tam hợp Thìn/Thân có thangTamHopNam và không xung', () => {
    const kqT = buildLuanVanThang(chart, 2032); // Nhâm Tý
    expect(kqT.namCanChi).toBe('Nhâm Tý');
    const theoThang = Object.fromEntries(kqT.thang.map((t) => [t.thang, t]));
    expect(theoThang[5].canChi).toBe('Bính Ngọ');
    expect(ruleQuanHeThang(theoThang[5])).toContain('thangXungNam');
    for (const k of [3, 7]) {
      expect(theoThang[k].canChi, `tháng ${k}`).toBe(['Giáp Thìn', 'Mậu Thân'][k === 3 ? 0 : 1]);
      const rules = ruleQuanHeThang(theoThang[k]);
      expect(rules).toContain('thangTamHopNam');
      expect(rules, `tháng ${k}`).not.toContain('thangXungNam');
    }
  });

  it('năm Thân (2028): tháng Tý/Thìn có thangTamHopNam', () => {
    const kqT = buildLuanVanThang(chart, 2028); // Mậu Thân
    expect(kqT.namCanChi).toBe('Mậu Thân');
    const theoThang = Object.fromEntries(kqT.thang.map((t) => [t.thang, t]));
    expect(theoThang[11].canChi).toBe('Giáp Tý');
    expect(theoThang[3].canChi).toBe('Bính Thìn');
    expect(ruleQuanHeThang(theoThang[11])).toContain('thangTamHopNam');
    expect(ruleQuanHeThang(theoThang[3])).toContain('thangTamHopNam');
  });

  it('trật tự đoạn trong một tháng đúng hợp đồng: tamHop → hoa → xungNam → trungThangSinh → xungThangSinh → xungNgaySinh → jcFengSha → thapThang → dungThan', () => {
    const theoThang = Object.fromEntries(kq.thang.map((t) => [t.thang, t]));
    expect(ruleQuanHeThang(theoThang[10])).toEqual(['thangTamHopNam', 'thangTrungThangSinh']);
    expect(ruleQuanHeThang(theoThang[12])).toEqual(['thangXungNam']);
    expect(ruleQuanHeThang(theoThang[5])).toEqual(['thangHoaNam']);
    expect(ruleQuanHeThang(theoThang[1])).toEqual(['jcFengShaThang']);
    expect(ruleQuanHeThang(theoThang[3])).toEqual([]); // tháng Thìn không gặp quy tắc quan hệ nào trong 2027
  });
});

describe('jcFengShaThang (Giác Phong sát) — can ngày/giờ gốc trùng can vượng tháng', () => {
  it('lá cố định (can ngày Giáp, can giờ Kỷ): tháng 1 vượng 甲 phát, tháng 6 vượng 己 phát, các tháng khác không', () => {
    const phatTai = kq.thang.filter((t) => t.doan.some((d) => d.ruleId === ruleIdCua('jcFengShaThang'))).map((t) => t.thang);
    expect(phatTai).toEqual([1, 6]);
    const d1 = kq.thang[0].doan.find((d) => d.ruleId === ruleIdCua('jcFengShaThang'))!;
    expect(d1.tone).toBe('hung');
    expect(d1.vanBan).toContain('甲');
    expect(d1.vanBan).toContain('can ngày (Giáp)');
    const d6 = kq.thang[5].doan.find((d) => d.ruleId === ruleIdCua('jcFengShaThang'))!;
    expect(d6.vanBan).toContain('can giờ (Kỷ)');
    for (const k of [2, 7, 12]) {
      const d = kq.thang[k - 1].doan.find((x) => x.ruleId === ruleIdCua('jcFengShaThang'));
      expect(d, `tháng ${k}`).toBeUndefined();
    }
  });

  it('tháng 12 bảng ghi 巳 (chữ chi theo nguyên văn) — không can nào trùng, không bao giờ phát', () => {
    const feng = VAN_THANG_LUAN.quyTac.find((q) => q.id === 'jcFengShaThang');
    expect(feng?.bang?.['十二月']).toBe('巳');
    for (const nam of [2027, 2032, 2043]) {
      const kqT = buildLuanVanThang(chart, nam);
      expect(kqT.thang[11].doan.some((d) => d.ruleId === ruleIdCua('jcFengShaThang')), `năm ${nam}`).toBe(false);
    }
  });
});

describe('Data integrity — chặn ngược lên raw (đọc file như test dot9, ĐÈ lên generator)', () => {
  const ID_QUY_TAC = [
    'thangTamHopNam', 'thangXungNam', 'thangHoaNam', 'thangTrungThangSinh', 'thangXungThangSinh',
    'thangXungNgaySinh', 'jcFengShaThang', 'thapThangThang', 'dungThanThang',
  ];

  it('đủ 9 quy tắc theo hợp đồng; mọi coThu id quy tắc trỏ tới tồn tại; quy tắc mượn là heuristic + có cổ thư', () => {
    expect(VAN_THANG_LUAN.quyTac.map((q) => q.id)).toEqual(ID_QUY_TAC);
    expect(VAN_THANG_LUAN.quyUoc).toHaveLength(3);
    expect(VAN_THANG_LUAN.methodFlag).toContain('METHOD-HEURISTIC');
    const idCoThu = Object.keys(VAN_THANG_LUAN.coThu);
    for (const q of VAN_THANG_LUAN.quyTac) {
      if (q.loai === 'heuristic') {
        expect(q.coThu.length, q.id).toBeGreaterThan(0);
        expect(q.vanBan.toLowerCase(), q.id).toContain('heuristic');
      } else {
        expect(q.coThu, q.id).toEqual([]); // 2 quy tắc data không mượn cổ thư
      }
      for (const id of q.coThu) expect(idCoThu, `${q.id} → ${id}`).toContain(id);
    }
  });

  it('trich của MỖI coThu là chuỗi con của nối ĐÚNG các dòng `dong` trong file raw (bỏ mọi khoảng trắng)', () => {
    const nen = (s: string) => s.replace(/[\s\u3000\u00a0]+/g, '');
    for (const [id, c] of Object.entries(VAN_THANG_LUAN.coThu)) {
      expect(c.file.startsWith('docs/tham-khao/raw/'), id).toBe(true);
      const [dongDau, dongCuoi] = c.dong.includes('-') ? c.dong.split('-').map(Number) : [Number(c.dong), Number(c.dong)];
      const raw = readFileSync(join(GOC, c.file), 'utf8').split('\n');
      const noi = nen(Array.from({ length: dongCuoi - dongDau + 1 }, (_, i) => raw[dongDau - 1 + i] ?? '').join(''));
      expect(noi.includes(nen(c.trich)), `${id} (dòng ${c.dong})`).toBe(true);
    }
  });

  it('sha256 từng file raw trong data (cả coThu và nguon) khớp file thật', () => {
    const shaCua = (file: string): string => createHash('sha256').update(readFileSync(join(GOC, file))).digest('hex');
    for (const [file, sha] of Object.entries(VAN_THANG_LUAN.nguon)) {
      expect(file.startsWith('docs/tham-khao/raw/'), file).toBe(true);
      expect(sha, file).toBe(shaCua(file));
    }
    for (const [id, c] of Object.entries(VAN_THANG_LUAN.coThu)) {
      expect(c.sha256, id).toBe(shaCua(c.file));
      expect(VAN_THANG_LUAN.nguon[c.file], id).toBe(shaCua(c.file));
    }
  });

  it('mỗi coThu đủ 7 trường (ten/nguon/dong/trich/dich/file/sha256), dich tham khảo không rỗng', () => {
    for (const [id, c] of Object.entries(VAN_THANG_LUAN.coThu)) {
      expect(Object.keys(c).sort(), id).toEqual(['dich', 'dong', 'file', 'nguon', 'sha256', 'ten', 'trich']);
      expect(c.trich.length, id).toBeGreaterThan(5);
      expect(c.dich.trim().length, id).toBeGreaterThan(5);
      expect(c.nguon).toContain(`dòng ${c.dong}`);
      expect(c.nguon).toContain('「');
    }
    expect(Object.keys(VAN_THANG_LUAN.coThu)).toHaveLength(25);
  });

  it('bảng Giác Phong sát trong data chép đúng nguyên văn 12 tháng', () => {
    const feng = VAN_THANG_LUAN.quyTac.find((q) => q.id === 'jcFengShaThang');
    expect(feng?.bang).toEqual({
      正月: '甲', 二月: '乙', 三月: '戊', 四月: '丙', 五月: '丁', 六月: '己',
      七月: '庚', 八月: '辛', 九月: '戊', 十月: '壬', 十一月: '癸', 十二月: '巳',
    });
  });

  it('kết quả tất định: cùng lá số + cùng năm → cùng kết quả (chạy 2 lần JSON bằng nhau)', () => {
    for (const nam of [2027, 2032]) {
      expect(JSON.stringify(buildLuanVanThang(chart, nam))).toBe(JSON.stringify(buildLuanVanThang(chart, nam)));
    }
  });
});
