import { describe, it, expect } from 'vitest';
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import {
  QUE_64,
  queTheoSo,
  haoTuCua,
  haoTuTai,
  queTuCua,
  thoanTruyenCua,
  vanNgonCua,
  truyenDocLap,
  NGUON_KINH_DICH,
  DIBAN_THOAN_VAN_NGON,
  TEN_TRUYEN_DOC_LAP,
  type IdTruyenDocLap,
} from '../src/kinh-dich';

/** Mọi trường chữ Hán phải là văn thuần — không còn dấu vết wikitext */
const VET_WIKITEXT = /\{\{|\}\}|\[\[|\]\]|<span|<\/|'''|-\{|\}-/;

describe('Thập Dực (十翼) — nguyên văn Wikisource', () => {
  it('đủ Thoán truyện cho 64 quẻ, mỗi quẻ có revid & không lẫn wikitext', () => {
    for (const q of QUE_64) {
      const d = thoanTruyenCua(q);
      expect(d.han.length, `quẻ ${q.so}`).toBeGreaterThan(0);
      expect(d.han.every((x) => x.length > 0)).toBe(true);
      expect(d.revid, `quẻ ${q.so}`).toBeGreaterThan(0);
      expect(d.tenTrang).toMatch(/^周易\//);
      for (const x of d.han) expect(x, `quẻ ${q.so}`).not.toMatch(VET_WIKITEXT);
      expect(NGUON_KINH_DICH[d.tenTrang]?.revid, `quẻ ${q.so}`).toBe(d.revid);
    }
  });

  it('Văn ngôn chỉ có ở quẻ 1 Càn và quẻ 2 Khôn, chia 4 tiết', () => {
    for (const q of QUE_64) {
      const has = [1, 2].includes(q.so);
      expect(vanNgonCua(q) !== null, `quẻ ${q.so}`).toBe(has);
    }
    // Càn: Wikisource chia 4 tiết bằng 3 dấu ngăn; Khôn: một tiết liền, 7 dòng
    const c1 = vanNgonCua(queTheoSo(1))!;
    expect(c1.han.filter((x) => x === '')).toHaveLength(3);
    expect(c1.han.filter(Boolean).length).toBe(28);
    const c2 = vanNgonCua(queTheoSo(2))!;
    expect(c2.han.filter(Boolean).length).toBe(7);
    expect(c2.han[0]).toMatch(/^坤至柔而動也剛/);
    expect(vanNgonCua(queTheoSo(1))!.han[0]).toMatch(/^元者，善之長也/);
  });

  it('5 truyện độc lập đều có nội dung (Hệ Từ thượng/hạ, Tự Quái, Thuyết Quái, Tạp Quái)', () => {
    const ids: IdTruyenDocLap[] = ['heTuThuong', 'heTuHa', 'tuQuai', 'thuyetQuai', 'tapQuai'];
    for (const id of ids) {
      const chuong = truyenDocLap(id);
      const soChu = chuong.reduce((n, c) => n + c.han.join('').length, 0);
      expect(chuong.length, TEN_TRUYEN_DOC_LAP[id]).toBeGreaterThan(0);
      expect(soChu, TEN_TRUYEN_DOC_LAP[id]).toBeGreaterThan(300);
      for (const c of chuong) expect(c.revid).toBeGreaterThan(0);
    }
    // Hệ Từ thượng: 12 chương theo Wikisource
    expect(truyenDocLap('heTuThuong')).toHaveLength(12);
  });

  it('spot check nguyên văn các câu quen thuộc', () => {
    expect(thoanTruyenCua(queTheoSo(1)).han[0]).toMatch(/^大哉乾元，萬物資始，乃統天。/);
    expect(thoanTruyenCua(queTheoSo(14)).han.join('')).toContain('其德剛健而文明');
    const thuyetQuai = truyenDocLap('thuyetQuai').map((c) => c.han.join('')).join('');
    expect(thuyetQuai).toContain('天地定位，山澤通氣，雷風相薄，水火不相射。');
    expect(thuyetQuai).toContain('帝出乎震，齊乎巽，相見乎離');
    expect(thuyetQuai).toContain('乾為馬，坤為牛，震為龍，巽為雞，坎為豕，離為雉，艮為狗，兌為羊。');
    const tapQuai = truyenDocLap('tapQuai').map((c) => c.han.join('')).join('');
    expect(tapQuai).toContain('乾剛坤柔，比樂師憂。');
    const tuQuai = truyenDocLap('tuQuai').map((c) => c.han.join('')).join('');
    expect(tuQuai).toContain('有天地，然後萬物生焉。');
    // 雜卦 có hai bản trên Wikisource: "一篇" (bản chính) và "校詁版" (bản hiệu đính, dị bản chữ)
    const tap = truyenDocLap('tapQuai');
    expect(tap.map((c) => c.ten)).toEqual(['一篇', '校詁版']);
    expect(tap[1].han.join('')).toContain('隨。無事也'); // dị bản so với "隨无故也" ở bản chính
  });

  it('dị bản giữa hai bản hiệu đính Wikisource được ghi nhận (không âm thầm chọn một)', () => {
    expect(DIBAN_THOAN_VAN_NGON.length).toBeGreaterThan(10);
    const d1 = DIBAN_THOAN_VAN_NGON.find((d) => d.viTri === 'Thoán quẻ 1');
    expect(d1?.tuTrangQue).toContain('大和');
    expect(d1?.tuTrangTongHop).toContain('太和');
  });
});

describe('Kinh Dịch — dữ liệu chữ Hán khớp wikitext Wikisource (sinh lại bởi scripts/lay-thap-duc.ts)', () => {
  it('quẻ từ / đại tượng / hào từ / tiểu tượng: 64 quẻ, không lẫn wikitext', () => {
    for (const q of QUE_64) {
      const t = queTuCua(q);
      expect(t.queTuHan.length, `quẻ ${q.so}`).toBeGreaterThan(4); // quẻ 10 履 nguồn không ghi tên quẻ trước câu từ
      expect(t.queTuHan, `quẻ ${q.so}`).not.toMatch(VET_WIKITEXT);
      expect(t.daiTuongHan, `quẻ ${q.so}`).not.toMatch(VET_WIKITEXT);
      const hao = haoTuCua(q);
      expect(hao.length, `quẻ ${q.so}`).toBe(q.so === 1 || q.so === 2 ? 7 : 6);
      for (const h of hao) {
        expect(h.han, `quẻ ${q.so} ${h.label}`).not.toMatch(VET_WIKITEXT);
        expect(h.tieuTuong, `quẻ ${q.so} ${h.label}`).toBeTruthy();
        // mỗi hào có đúng một trong hai ký tự 九 (dương) / 六 (âm) trong nhãn
        expect(h.label).toMatch(/^(初[九六]|[九六][二三四五]|上[九六]|用[九六])$/);
      }
    }
  });

  it('nhãn hào khớp thế hào thực của quẻ (âm = 六, dương = 九)', () => {
    const SO_VI_TRI: Record<string, number> = { 初: 1, 二: 2, 三: 3, 四: 4, 五: 5, 上: 6 };
    for (const q of QUE_64) {
      for (const h of haoTuCua(q)) {
        if (/^用/.test(h.label)) continue;
        const viTri = /^初|^上/.test(h.label) ? SO_VI_TRI[h.label[0]] : SO_VI_TRI[h.label[1]];
        const duong = h.label.includes('九');
        expect(duong, `quẻ ${q.so} nhãn ${h.label} nhưng hào ${viTri} = ${q.hao[viTri - 1]}`).toBe(q.hao[viTri - 1] === 1);
      }
    }
  });

  it('các lỗi phát hiện khi đối chiếu ngày 27/12/2026 đã được sửa theo nguồn', () => {
    expect(haoTuTai(queTheoSo(54), 5).label).toBe('六五'); // trước ghi nhầm 九五
    expect(haoTuTai(queTheoSo(64), 4).han).toContain('三年有賞于大國'); // trước rơi chữ 大
    expect(haoTuTai(queTheoSo(13), 2).tieuTuong).toBe('同人于宗，吝道也。'); // trước ghi "同大于宗"
    expect(haoTuTai(queTheoSo(11), 6).tieuTuong).toContain('城復于隍'); // trước lọt chữ giản thể 复
  });

  it('mẫu dị bản {{另|A|B}} được tách: nguyên văn giữ A, dị bản vào ghiChu', () => {
    // quẻ 64 未濟 九四: "三年有賞于{{另|國|邦}}" → giữ 大國 (theo bản chính), ghi chú 另作邦
    const h = haoTuTai(queTheoSo(64), 4);
    expect(h.ghiChu).toContain('另作邦');
    // quẻ 14 大有 九二 tiểu tượng: "{{另|轝|車}}以載"
    const h14 = haoTuTai(queTheoSo(14), 2);
    expect(h14.tieuTuong).toContain('大轝以載');
    expect(h14.ghiChu).toContain('另作車');
  });
});

describe('Dịch Thập Dực — đầu vào/đầu ra của người phiên dịch đồng bộ với dữ liệu (scripts/lay-thap-duc.ts --xuat-nhap-dich)', () => {
  const DICH = join(__dirname, '../../../docs/tham-khao/dich-thap-duc');
  const daTa = JSON.parse(readFileSync(join(__dirname, '../data/kinh-dich/thap-duc.json'), 'utf-8')) as {
    thoanTruyen: Record<string, { han: string[]; viet: string[] }>;
    vanNgon: Record<string, { han: string[]; viet: string[] }>;
    truyenDocLap: Record<string, { han: string[]; viet: string[] }[]>;
  };

  /** Tìm dòng chữ Hán theo id (thoan-<quẻ>-<i>, vanngon-<quẻ>-<i>, truyen-<truyện>-<chương>-<i>) */
  const hanTheoId = (id: string): string | undefined => {
    const [loai, a, b, c] = id.split('-');
    if (loai === 'thoan') return daTa.thoanTruyen[a]?.han[Number(b)];
    if (loai === 'vanngon') return daTa.vanNgon[a]?.han[Number(b)];
    if (loai === 'truyen') return daTa.truyenDocLap[a]?.[Number(b)]?.han[Number(c)];
    return undefined;
  };

  it('mọi dòng input/thap-duc-N.json khớp chữ Hán đang nạp; phủ kín mọi dòng không rỗng, id không trùng', () => {
    const ds = readdirSync(join(DICH, 'input'))
      .filter((f) => /^thap-duc-\d+\.json$/.test(f))
      .sort()
      .flatMap((f) => JSON.parse(readFileSync(join(DICH, 'input', f), 'utf-8')) as Array<{ id: string; han: string }>);
    const idDaGap = new Set<string>();
    for (const d of ds) {
      expect(idDaGap.has(d.id), `id trùng: ${d.id}`).toBe(false);
      idDaGap.add(d.id);
      expect(hanTheoId(d.id), d.id).toBe(d.han);
    }
    const tongDong = [...Object.values(daTa.thoanTruyen), ...Object.values(daTa.vanNgon), ...Object.values(daTa.truyenDocLap).flat()]
      .flatMap((x) => x.han)
      .filter(Boolean).length;
    expect(ds).toHaveLength(tongDong);
  });

  it('đầu vào/đầu ra dịch quẻ từ + đại tượng (que-tu-N.json) đồng bộ với que-tu.json', () => {
    const que = (JSON.parse(readFileSync(join(__dirname, '../data/kinh-dich/que-tu.json'), 'utf-8')) as { 'quẻ': Array<{ so: number; queTuHan: string; queTu: string; daiTuongHan: string; daiTuong: string }> })['quẻ'];
    const doc = (thuMuc: string) =>
      readdirSync(join(DICH, thuMuc))
        .filter((f) => /^que-tu-\d+\.json$/.test(f))
        .sort()
        .flatMap((f) => JSON.parse(readFileSync(join(DICH, thuMuc, f), 'utf-8')) as Array<{ so: number; queTuHan: string; daiTuongHan: string; queTuViet?: string; daiTuongViet?: string }>);
    const nhap = doc('input');
    expect(nhap).toHaveLength(64);
    expect(new Set(nhap.map((d) => d.so)).size).toBe(64);
    for (const d of nhap) {
      const q = que.find((x) => x.so === d.so)!;
      expect(d.queTuHan, `quẻ ${d.so}`).toBe(q.queTuHan);
      expect(d.daiTuongHan, `quẻ ${d.so}`).toBe(q.daiTuongHan);
    }
    for (const d of doc('output')) {
      const q = que.find((x) => x.so === d.so)!;
      expect(d.queTuHan, `quẻ ${d.so}`).toBe(q.queTuHan);
      expect(d.daiTuongHan, `quẻ ${d.so}`).toBe(q.daiTuongHan);
      // que-tu.json luôn có bản dịch (thô hoặc đã hiệu đính) → nếu khác file output nghĩa là chưa chạy `--dong-bo --nhap-dich`
    }
  });

  it('bản dịch đã nạp (output/thap-duc-N.json) nằm đúng vị trí trong thap-duc.json', () => {
    const ds = readdirSync(join(DICH, 'output'))
      .filter((f) => /^thap-duc-\d+\.json$/.test(f))
      .flatMap((f) => JSON.parse(readFileSync(join(DICH, 'output', f), 'utf-8')) as Array<{ id: string; han: string; viet: string }>);
    // (file output có thể đã có trong khi chưa chạy `--dong-bo --nhap-dich` → chỉ đòi hỏi: dòng ĐÃ nạp thì phải trùng file output)
    let daNap = 0;
    for (const d of ds) {
      const [loai, a, b, c] = d.id.split('-');
      const doiTuong = loai === 'thoan' ? daTa.thoanTruyen[a] : loai === 'vanngon' ? daTa.vanNgon[a] : daTa.truyenDocLap[a]?.[Number(b)];
      const i = Number(loai === 'truyen' ? c : b);
      expect(doiTuong?.han[i], d.id).toBe(d.han);
      if (doiTuong?.viet[i]) {
        expect(doiTuong.viet[i], d.id).toBe(d.viet);
        daNap++;
      }
    }
    void daNap; // số dòng đã nạp — chỉ kiểm trùng khớp, không đòi hỏi nạp đủ (nạp khi người dịch báo cáo xong)
  });
});

