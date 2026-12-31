/**
 * Đợt 15 (31/12/2026) — test lớp BÀI LUẬN Tử Vi (composer CHỌN + XẾP mảnh luận có sẵn — src/tu-vi/bai-luan.ts).
 * Dùng lá thật bằng cách gọi engine: (a) âm lịch 19/10/1990 giờ Tỵ nam — lá đối chiếu của đợt 15;
 * (b) dương lịch 1995-06-15 08:30 nữ — lá thứ hai chống overfit.
 * Composer không sinh câu mới: mọi mảnh output phải truy ngược được về pool buildLuanGiaiTuVi; test
 * tự TÍNH LẠI key khử trùng từ pool gốc (bằng các helper xuất ra của module) để so với output.
 */
import { describe, it, expect } from 'vitest';
import { buildLaSoTuVi } from '../src/tu-vi';
import { buildLuanGiaiTuVi } from '../src/engine/luan-giai-tu-vi';
import {
  buildBaiLuanTuVi,
  boSaoCuaChi,
  khoaGopManh,
  timSaoTrongVanBan,
  vanBanDoanTuVi,
} from '../src/tu-vi/bai-luan';
import type { BaiLuanTuVi, DoanTuVi, LuanGiaiTuVi, ManhBaiLuan } from '../src/engine/types';
import type { LaSoTuVi } from '../src/tu-vi/types';

// ── hai lá test: builder + luận giải gọi thẳng engine (cacNam đủ 12 năm theo hợp đồng) ──
interface KetQuaLa {
  lsv: LaSoTuVi;
  lg: LuanGiaiTuVi;
  bl: BaiLuanTuVi;
}
const lapLa = (calendar: 'duong' | 'am', y: number, m: number, d: number, h: number, min: number, gender: 'nam' | 'nu'): KetQuaLa => {
  const lsv = buildLaSoTuVi({ calendar, date: { year: y, month: m, day: d }, hour: h, minute: min, gender, tz: 7 });
  const cacNam = [...Array(12)].map((_, i) => lsv.namAmSinh + i);
  const lg = buildLuanGiaiTuVi(lsv, cacNam);
  return { lsv, lg, bl: buildBaiLuanTuVi(lsv, lg) };
};
const A: KetQuaLa = lapLa('am', 1990, 10, 19, 10, 30, 'nam'); // lá (a) — âm lịch 19/10/1990 giờ Tỵ nam
const B: KetQuaLa = lapLa('duong', 1995, 6, 15, 8, 30, 'nu'); // lá (b) — dương 1995-06-15 08:30 nữ

// ==================== HELPER KIỂM: tính lại key khử trùng từ pool gốc ====================

const NHOM_KHUNG: readonly string[] = ['H', 'G.menhChiDat', 'G.menhChiDot', 'G.cach'];

/** Pool kiểm: (id@chi) → key + đếm mảnh theo key + các nhóm xuất hiện theo key (tính đúng cách composer) */
interface PoolKiem {
  bangKey: Map<string, string>;
  demKey: Map<string, number>;
  cacNhomTheoKey: Map<string, Set<string>>;
}
/** Một id đợt 7 có thể áp tại NHIỀU cung (dp_01 xuất hiện ở cả Dậu/Tuất/Thìn) — tra phải theo id@chi */
const mID = (id: string, chi: string): string => `${id}@${chi}`;
const dungPoolKiem = (cacPhan: Array<{ doan: DoanTuVi[]; chi: string }>, lsv: LaSoTuVi): PoolKiem => {
  const pool: PoolKiem = { bangKey: new Map(), demKey: new Map(), cacNhomTheoKey: new Map() };
  for (const { doan, chi } of cacPhan) {
    const bs = boSaoCuaChi(lsv, chi);
    for (const d of doan) {
      // composer bỏ hẳn 'không khớp' + G.thamKhao trước khi gộp — pool kiểm cũng bỏ
      if (d.trangThai === 'không khớp' || d.nhom === 'G.thamKhao') continue;
      const key = khoaGopManh(chi, timSaoTrongVanBan(vanBanDoanTuVi(d), bs), d.nhom);
      pool.bangKey.set(mID(d.id, chi), key);
      pool.demKey.set(key, (pool.demKey.get(key) ?? 0) + 1);
      const nhom = pool.cacNhomTheoKey.get(key) ?? new Set<string>();
      nhom.add(d.nhom);
      pool.cacNhomTheoKey.set(key, nhom);
    }
  }
  return pool;
};

/** Pool bản mệnh: 12 cung (doan + doanDot7) + dot7.menhChi + cachCuc (composer bỏ 'không khớp' khi gộp) */
const poolBanMenh = (lg: LuanGiaiTuVi, lsv: LaSoTuVi): PoolKiem => {
  const cacPhan = lg.cacCung.map((cung) => ({ doan: [...cung.doan, ...(cung.doanDot7 ?? [])], chi: cung.chi }));
  const chiMenh = lsv.menhCung.chi;
  cacPhan.push({ doan: lg.dot7?.menhChi ?? [], chi: chiMenh });
  cacPhan.push({ doan: lg.dot7?.cachCuc ?? [], chi: chiMenh });
  return dungPoolKiem(cacPhan, lsv);
};

/** Một chương: mảnh phải truy ngược được về pool, không trùng key, cungNguon = số mảnh cùng key trong pool */
const kiemChuong = (tenChuong: string, cacManh: ManhBaiLuan[], pool: PoolKiem): void => {
  const daKey = new Set<string>();
  for (const m of cacManh) {
    const kTra = m.cungChi !== undefined ? mID(m.id, m.cungChi) : m.id;
    const key = pool.bangKey.get(kTra);
    if (key === undefined) throw new Error(`(${tenChuong}) mảnh ${m.id} không truy ngược được về pool`);
    expect(daKey.has(key), `(${tenChuong}) trùng key khử trùng: ${key}`).toBe(false);
    daKey.add(key);
    expect(
      m.cungNguon,
      `(${tenChuong}) cungNguon của ${m.id} phải bằng số mảnh cùng key trong pool`
    ).toBe(pool.demKey.get(key));
    if (NHOM_KHUNG.includes(m.nhom)) {
      // luật miễn gộp nhóm khung: key phải có suffix nhóm và nhóm chỉ gộp trong cùng nhóm (không chéo)
      expect(key.endsWith(`|${m.nhom}`), `(${tenChuong}) ${m.id} (${m.nhom}) key phải có suffix nhóm: ${key}`).toBe(true);
      expect(
        [...(pool.cacNhomTheoKey.get(key) ?? new Set<string>())],
        `(${tenChuong}) ${m.id} gộp chéo nhóm khung: ${[...(pool.cacNhomTheoKey.get(key) ?? [])].join(', ')}`
      ).toEqual([m.nhom]);
    }
  }
};

/** Toàn bộ chương của một lá: chuDe + theoCung (pool bản mệnh), daiHan (pool vận), luuNien (pool năm) */
const kiemKhuTrung = (ten: string, lsv: LaSoTuVi, lg: LuanGiaiTuVi, bl: BaiLuanTuVi): void => {
  const poolBM = poolBanMenh(lg, lsv);
  for (const c of bl.chuDe) kiemChuong(`${ten} chuDe/${c.key}`, c.cacManh, poolBM);
  for (const c of bl.theoCung) kiemChuong(`${ten} ${c.key}`, c.cacManh, poolBM);
  for (const h of bl.daiHan) {
    const v = lg.daiHan.find((x) => x.chiCung === h.chiCung && x.tuoiBatDau === h.tuoiBatDau);
    if (v === undefined) throw new Error(`${ten}: không tìm thấy vận ${h.chiCung} (${h.tuoiBatDau}) trong lg.daiHan`);
    const pool = dungPoolKiem(
      [
        { doan: v.doan, chi: v.chiCung },
        { doan: v.doanDot7 ?? [], chi: v.chiCung },
        { doan: (v.cachDot7 ?? []).filter((d) => d.trangThai === 'khớp'), chi: v.chiCung },
      ],
      lsv
    );
    kiemChuong(`${ten} daiHan ${h.tuoiBatDau}-${h.tuoiKetThuc}`, h.cacManh, pool);
  }
  for (const n of bl.luuNien) {
    const nam = lg.luuNien.find((x) => x.nam === n.nam);
    if (nam === undefined) throw new Error(`${ten}: không tìm thấy lưu niên ${n.nam} trong lg.luuNien`);
    const pool = dungPoolKiem(
      [
        { doan: nam.doan, chi: nam.chiCung },
        { doan: nam.doanDot7 ?? [], chi: nam.chiCung },
      ],
      lsv
    );
    kiemChuong(`${ten} luuNien ${n.nam}`, n.cacManh, pool);
  }
};

const kiemCaps = (ten: string, bl: BaiLuanTuVi): void => {
  for (const c of bl.chuDe) {
    const cap = c.key === 'luu-y' ? 8 : 10;
    expect(c.cacManh.length, `${ten} chuDe/${c.key} ≤ ${cap}`).toBeLessThanOrEqual(cap);
  }
  for (const c of bl.theoCung) expect(c.cacManh.length, `${ten} ${c.key} ≤ 12`).toBeLessThanOrEqual(12);
  for (const h of bl.daiHan) {
    expect(h.cacManh.length, `${ten} daiHan ${h.tuoiBatDau} ≤ 8`).toBeLessThanOrEqual(8);
    expect(h.luanHanQuan3.length, `${ten} daiHan ${h.tuoiBatDau} luanHanQuan3 ≤ 2`).toBeLessThanOrEqual(2);
  }
  for (const n of bl.luuNien) expect(n.cacManh.length, `${ten} luuNien ${n.nam} ≤ 5`).toBeLessThanOrEqual(5);
};

/** Mọi mảnh của mọi chế độ xuất ra */
const cacManhTatCa = (bl: BaiLuanTuVi): ManhBaiLuan[] => [
  ...bl.chuDe.flatMap((c) => c.cacManh),
  ...bl.theoCung.flatMap((c) => c.cacManh),
  ...bl.daiHan.flatMap((h) => h.cacManh),
  ...bl.luuNien.flatMap((n) => n.cacManh),
];

// ==================== TEST ====================

describe('đợt 15 — bài luận Tử Vi (composer chọn + xếp mảnh luận có sẵn)', () => {
  it('ổn định: cùng input gọi hai lần ra JSON bằng nhau; luuNienToiDa cắt số năm', () => {
    expect(JSON.stringify(buildBaiLuanTuVi(A.lsv, A.lg))).toBe(JSON.stringify(buildBaiLuanTuVi(A.lsv, A.lg)));
    expect(JSON.stringify(buildBaiLuanTuVi(A.lsv, A.lg, { luuNienToiDa: 5 }))).toBe(
      JSON.stringify(buildBaiLuanTuVi(A.lsv, A.lg, { luuNienToiDa: 5 }))
    );
    expect(A.bl.luuNien.length).toBe(12); // mặc định 12 năm
    expect(buildBaiLuanTuVi(A.lsv, A.lg, { luuNienToiDa: 5 }).luuNien.length).toBe(5);
  });

  it('đợt 15c — cửa sổ lưu niên rộng (kiểu cochoc): lg 20 năm → bl giữ 20; luuNienToiDa cắt đúng; năm tăng dần không trùng', () => {
    const cacNam20 = [...Array(20)].map((_, i) => A.lsv.namAmSinh + i);
    const lg20 = buildLuanGiaiTuVi(A.lsv, cacNam20);
    expect(lg20.luuNien.length).toBe(20);
    const bl20 = buildBaiLuanTuVi(A.lsv, lg20, { luuNienToiDa: 20 });
    expect(bl20.luuNien.length).toBe(20);
    expect(bl20.luuNien.map((n) => n.nam)).toEqual(cacNam20); // đúng thứ tự, đủ 20 năm riêng biệt
    // mặc định (không opts) vẫn cắt còn 12 dù pool có 20 năm
    expect(buildBaiLuanTuVi(A.lsv, lg20).luuNien.length).toBe(12);
    // mọi năm đều qua khử trùng + caps
    kiemCaps('(a) lg20', bl20);
    kiemKhuTrung('(a) lg20', A.lsv, lg20, bl20);
  });

  it('lá (a): quy ước (có dòng METHOD-HEURISTIC + dòng miễn gộp 4 nhóm khung), khaiQuat ≥ 5, cấu trúc chương', () => {
    const bl = A.bl;
    expect(bl.quyUoc.length).toBeGreaterThan(0);
    expect(bl.quyUoc.some((l) => l.includes('METHOD-HEURISTIC: máy chỉ chọn và xếp thứ tự các câu đã có nguồn, không sinh câu mới'))).toBe(true);
    expect(
      bl.quyUoc.some((l) => l.includes('G.menhChiDat') && l.includes('G.menhChiDot') && l.includes('G.cach') && l.includes('H')),
      'quyUoc phải có một dòng nêu luật miễn gộp của 4 nhóm khung'
    ).toBe(true);

    expect(bl.khaiQuat.length).toBeGreaterThanOrEqual(5);
    const timKQ = (ten: string): { ten: string; giaTri: string } => {
      const e = bl.khaiQuat.find((x) => x.ten === ten);
      if (e === undefined) throw new Error(`khaiQuat phải có mục "${ten}"`);
      return e;
    };
    expect(timKQ('Ngày âm lịch').giaTri).toBe('19/10/1990');
    expect(timKQ('Giới tính').giaTri).toBe('Nam');
    expect(timKQ('Cung Mệnh').giaTri).toMatch(/^Ngọ \(nạp âm: .+\)$/);
    expect(timKQ('Ngũ hành cục').giaTri).toContain('(cục 3)');
    expect(timKQ('Thân cư').giaTri).toBe('Phu Thê (Thìn)');
    expect(timKQ('Mệnh chủ').giaTri).toBe('Phá Quân');
    expect(timKQ('Thân chủ').giaTri).toBe('Hỏa Linh');
    expect(timKQ('Hóa Lộc').giaTri).toBe('Thái Dương@cung Mùi');
    expect(timKQ('Hóa Quyền').giaTri).toBe('Vũ Khúc@cung Ngọ');
    expect(timKQ('Hóa Khoa').giaTri).toBe('Thái Âm@cung Mùi');
    expect(timKQ('Hóa Kỵ').giaTri).toBe('Thiên Đồng@cung Tỵ');

    expect(bl.chuDe.map((c) => c.key)).toEqual(['ban-than', 'su-nghiep', 'tai-loc', 'gia-dao', 'suc-khoe', 'xa-hoi', 'luu-y']);
    expect(bl.theoCung.length).toBe(12);
    expect(bl.theoCung.map((c) => c.key)).toEqual([...Array(12)].map((_, i) => `cung-${i}`));
    expect(bl.theoCung[0].ten).toBe('Cung MỆNH (Ngọ)');
    expect(bl.theoCung.every((c) => /^Cung .+ \(.+\)$/.test(c.ten))).toBe(true);
    // ban-than ← cung Mệnh: mọi mảnh của chương phải ở chi Mệnh
    const banThan = bl.chuDe.find((c) => c.key === 'ban-than');
    if (banThan === undefined) throw new Error('chuDe phải có chương ban-than');
    expect(banThan.cacManh.every((m) => m.cungChi === 'Ngọ')).toBe(true);
    // luu-y chỉ nhận mảnh hung
    const luuY = bl.chuDe.find((c) => c.key === 'luu-y');
    if (luuY !== undefined) expect(luuY.cacManh.every((m) => m.tone === 'hung')).toBe(true);
  });

  it('lá (a): CHỐT — dd_午 và cách cục khớp kc_quy_19 nằm trong chương ban-than', () => {
    // data thật: lá (a) có đúng 1 cách cục khớp
    const cachKhop = A.lg.dot7?.cachCuc.filter((d) => d.trangThai === 'khớp') ?? [];
    expect(cachKhop.map((d) => d.id)).toEqual(['kc_quy_19']);
    const banThan = A.bl.chuDe.find((c) => c.key === 'ban-than');
    if (banThan === undefined) throw new Error('chuDe phải có chương ban-than');
    const ids = banThan.cacManh.map((m) => m.id);
    expect(ids, `dd_午 phải nằm trong ban-than (có: ${ids.join(', ')})`).toContain('dd_午');
    expect(ids).toContain('kc_quy_19');
  });

  it('caps: chuDe ≤ 10 (lưu ý ≤ 8), theoCung ≤ 12, daiHan ≤ 8, luuNien ≤ 5, luanHanQuan3 ≤ 2', () => {
    kiemCaps('(a)', A.bl);
    kiemCaps('(b)', B.bl);
  });

  it('khử trùng: không chương nào có 2 mảnh cùng key (tính lại key từ pool gốc)', () => {
    kiemKhuTrung('(a)', A.lsv, A.lg, A.bl);
    kiemKhuTrung('(b)', B.lsv, B.lg, B.bl);
  });

  it('miễn gộp nhóm khung: mảnh khung chỉ gộp trong cùng nhóm — dd_午 (khung) và dc_03 (sao-lẻ) cùng bộ sao vẫn cùng nằm trong ban-than', () => {
    // key của dd_午 có suffix nhóm G.menhChiDat nên không bị gộp vào dc_03 dù cùng bộ sao {Thiên Phủ, Tử Vi}
    const banThan = A.bl.chuDe.find((c) => c.key === 'ban-than');
    if (banThan === undefined) throw new Error('chuDe phải có chương ban-than');
    const ids = banThan.cacManh.map((m) => m.id);
    expect(ids).toContain('dd_午');
    expect(ids).toContain('dc_03');
    const dd = banThan.cacManh.find((m) => m.id === 'dd_午');
    if (dd === undefined) throw new Error('dd_午 phải nằm trong ban-than');
    expect(dd.nhom).toBe('G.menhChiDat');
    expect(dd.cungChi).toBe('Ngọ');
    // mảnh đợt 7–8 giữ nguyên trạng thái đối chiếu để UI in nhãn "đã đối chiếu"
    expect(dd.trangThai).toBeUndefined(); // menhChi không có đối chiếu
    expect(banThan.cacManh.find((m) => m.id === 'dc_03')?.trangThai).toBe('khớp');
    // mảnh nghẹn kiểu "见前批注" (kc_quy_19) phải mang theo đối chiếu + biến thể để khối bung tự chứa đủ nội dung
    const kc = banThan.cacManh.find((m) => m.id === 'kc_quy_19');
    if (kc === undefined) throw new Error('kc_quy_19 phải nằm trong ban-than');
    expect((kc.dieuKien ?? []).length).toBeGreaterThan(0);
    expect((kc.bienThe ?? []).length).toBeGreaterThan(0);
  });

  it('tone: ketLuan chứa 吉 → cat, chứa 凶 → hung, còn lại trung — trên toàn output lá (a)', () => {
    let coKetLuan = 0;
    let coCat = 0;
    let coHung = 0;
    for (const m of cacManhTatCa(A.bl)) {
      if (m.ketLuan === undefined) {
        expect(m.tone, `${m.id} không có ketLuan → trung`).toBe('trung');
        continue;
      }
      coKetLuan += 1;
      const cat = m.ketLuan.includes('吉');
      const hung = m.ketLuan.includes('凶');
      if (cat) {
        coCat += 1;
        expect(m.tone, m.id).toBe('cat');
      } else if (hung) {
        coHung += 1;
        expect(m.tone, m.id).toBe('hung');
      } else {
        expect(m.tone, m.id).toBe('trung');
      }
    }
    expect(coKetLuan).toBeGreaterThan(0);
    // bảng luật có vế 吉/凶: trên lá (a) thực tế có 5 mảnh khớp có ketLuan chứa 凶
    if (coCat + coHung === 0) console.log(`CẢNH BÁO: lá (a) không có mảnh ketLuan chứa 吉/凶 (coKetLuan=${coKetLuan})`);
    expect(coCat + coHung).toBeGreaterThan(0);
  });

  it('luanHanQuan3: đúng đoạn 卷三 khớp vận (tối đa 2), tone giữ nguyên của data đợt 12', () => {
    for (const KQ of [A, B]) {
      for (const h of KQ.bl.daiHan) {
        const nguon = (KQ.lg.luanHanDaiHan ?? []).find(
          (x) => x.chiCungDaiHan === h.chiCung && x.tuoiBatDau === h.tuoiBatDau
        );
        if (nguon === undefined) throw new Error(`lá ${KQ.lsv.input.ngayAm}: vận ${h.chiCung} thiếu mục luanHanDaiHan`);
        expect(h.luanHanQuan3.length).toBeLessThanOrEqual(2);
        h.luanHanQuan3.forEach((q, j) => {
          const d = nguon.doan[j];
          expect(q.id, `vận ${h.chiCung} mảnh ${j}`).toBe(d.id);
          expect(q.chuHan).toBe(d.chuHan);
          expect(q.dich).toBe(d.dich);
          expect(q.tone).toBe(d.tone);
          expect(['cat', 'hung', 'trung']).toContain(q.tone);
        });
      }
    }
  });

  it('nguồn nguyên vẹn: mọi mảnh giữ trich/nguon/dong của mảnh gốc trong pool', () => {
    const poolBM = poolBanMenh(A.lg, A.lsv);
    const timGoc = (id: string, chi: string | undefined): DoanTuVi | undefined => {
      for (const cung of A.lg.cacCung) {
        if (chi !== undefined && cung.chi !== chi) continue;
        const d = [...cung.doan, ...(cung.doanDot7 ?? [])].find((x) => x.id === id);
        if (d !== undefined) return d;
      }
      return [...(A.lg.dot7?.menhChi ?? []), ...(A.lg.dot7?.cachCuc ?? [])].find((x) => x.id === id);
    };
    for (const m of cacManhTatCa(A.bl)) {
      expect(m.trich.length, m.id).toBeGreaterThan(0);
      expect(m.nguon.length, m.id).toBeGreaterThan(0);
      expect(m.dong, m.id).toBeGreaterThan(0);
      expect(m.cungNguon, m.id).toBeGreaterThanOrEqual(1);
      if (m.cungChi !== undefined && poolBM.bangKey.has(mID(m.id, m.cungChi))) {
        const goc = timGoc(m.id, m.cungChi);
        if (goc !== undefined) {
          expect(m.trich, m.id).toBe(goc.trich);
          expect(m.vanBan, m.id).toBe(goc.vanBan);
        }
      }
    }
  });

  it('lá (b) nữ 1995-06-15: chạy không ném lỗi, quy ước không rỗng, caps đạt, khử trùng đúng', () => {
    const bl = B.bl;
    expect(bl.quyUoc.length).toBeGreaterThan(0);
    expect(bl.quyUoc.some((l) => l.includes('METHOD-HEURISTIC'))).toBe(true);
    expect(bl.khaiQuat.length).toBeGreaterThanOrEqual(5);
    expect(bl.theoCung.length).toBe(12);
    for (const k of ['ban-than', 'su-nghiep', 'tai-loc', 'gia-dao', 'suc-khoe', 'xa-hoi']) {
      expect(bl.chuDe.some((c) => c.key === k), `chuDe phải có chương ${k}`).toBe(true);
    }
    expect(bl.luuNien.length).toBe(12);
    kiemCaps('(b)', bl);
    kiemKhuTrung('(b)', B.lsv, B.lg, bl);
  });
});
