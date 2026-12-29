import { describe, it, expect } from 'vitest';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';
import { LUAN_HAN_QUAN_3, luanHanThamKhao } from '../src/tu-vi/luan-han-quan-3';
import type { DoanLuanHan } from '../src/tu-vi/luan-han-quan-3';

// ═══════════ KIỂM ĐỘC LẬP ĐỢT 11 W2 — LUẬN HẠN 卷三 (tham khảo, KHÔNG đánh giá) ═══════════
// Bối cảnh: đợt 11 cắt 6 chương luận hạn của 《紫微斗數全書》卷三 (bản thảo Wikisource đã lưu đợt 9,
// revid 2268626) thành 90 đoạn trong data/tu-vi/luan-han-quan-3.json (generator scripts/tu-vi-dot11-luan-han.py,
// chuHan nối đúng dòng raw + dich tham khảo + tone suy máy) — module src/tu-vi/luan-han-quan-3.ts chỉ HIỂN THỊ
// trong khối lưu niên, không gắn điều kiện lá số. Số dòng chương ghi trong hợp đồng đợt 11, kiểm lại tại đây.

const GOC = fileURLToPath(new URL('../../../', import.meta.url));
const DONG_RAW = readFileSync(`${GOC}docs/tham-khao/raw/nguon-dot9/zh.wikisource.org/zi-wei-dou-shu-quan-shu-juan-3.wiki.txt`, 'utf8').split('\n');
type DoanJson = DoanLuanHan & { dong: number[] };
const DL = JSON.parse(readFileSync(fileURLToPath(new URL('../data/tu-vi/luan-han-quan-3.json', import.meta.url)), 'utf8')) as {
  methodFlag: string;
  ghiChu: string;
  quyUoc: string[];
  nguon: { ten: string; url: string; revid: string; raw: string; sha256: string };
  doan: DoanJson[];
};

const nen = (s: string) => s.replace(/[\s\u3000\u00a0]+/g, '');

// (tên chương, dòng TIÊU ĐỀ trong bản thảo, dòng tiêu đề kế — số dòng theo hợp đồng đợt 11)
const CHUONG: Array<[string, number, number, string]> = [
  ['论大限十年祸福何如', 106, 109, 'dai-han'],
  ['论二限太岁吉凶', 109, 112, 'nhi-han'],
  ['论行限分南北斗', 112, 117, 'nam-bac-dau'],
  ['论流年太岁吉凶星杀', 117, 120, 'luu-nien'],
  ['论大小限星辰过十二宫遇十二支所忌诀', 130, 143, 'nhi-cung-ky'],
  ['论立命行限宫歌', 143, 295, 'cung-ca'],
];
const SO_DOAN = [2, 1, 3, 1, 9, 74];

// cùng quy tắc suy tone ghi trong quyUoc của data (máy suy thô để sắp màu hiển thị)
const CHU_CAT = ['吉', '福'];
const CHU_HUNG = ['凶', '祸', '杀', '死', '亡'];
const suyTone = (chu: string): DoanLuanHan['tone'] => {
  const cat = CHU_CAT.some((c) => chu.includes(c));
  const hung = CHU_HUNG.some((c) => chu.includes(c));
  return cat && !hung ? 'cat' : hung && !cat ? 'hung' : 'trung';
};

describe('đợt 11 — data luan-han-quan-3.json (90 đoạn, 6 chương luận hạn 卷三)', () => {
  it('đủ 6 chương đúng số dòng hợp đồng (tiêu đề + biên giới chương khớp bản thảo)', () => {
    for (const [ten, dau, cuoi] of CHUONG) {
      expect(DONG_RAW[dau - 1]!, `tiêu đề chương ${ten}`).toBe(`===${ten}===`);
      expect(DONG_RAW[cuoi - 1]!.startsWith('==='), `chương ${ten} kết trước tiêu đề kế dòng ${cuoi}`).toBe(true);
    }
    expect(DONG_RAW[119]!).toBe('===论阴骘延寿==='); // biên sau 论流年太岁吉凶星杀
    expect(DONG_RAW[294]!).toBe('===论诸星同垣各司所宜分别富贵贫贱夭寿==='); // biên sau 论立命行限宫歌
    expect(new Set(DL.doan.map((d) => d.chuong))).toEqual(new Set(CHUONG.map(([ten]) => ten)));
  });

  it('đủ 90 đoạn: mỗi chương đúng số đoạn theo hợp đồng, id đúng mẫu lh_<slug>_<stt>, không trùng', () => {
    expect(DL.doan).toHaveLength(90);
    expect(LUAN_HAN_QUAN_3).toHaveLength(90);
    const theoSlug = new Map<string, number>();
    for (const d of DL.doan) {
      const m = new RegExp(`^lh_([a-z-]+)_(\\d{3})$`).exec(d.id);
      expect(m, `id lạ: ${d.id}`).not.toBeNull();
      theoSlug.set(m![1]!, (theoSlug.get(m![1]!) ?? 0) + 1);
    }
    expect([...theoSlug.entries()]).toEqual(CHUONG.map(([, , , slug], i) => [slug, SO_DOAN[i]]));
    expect(new Set(DL.doan.map((d) => d.id)).size).toBe(90);
    expect(LUAN_HAN_QUAN_3.map((d) => d.id)).toEqual(DL.doan.map((d) => d.id)); // thứ tự module = thứ tự data
    expect(DL.doan[0]!.id).toBe('lh_dai-han_001');
    expect(DL.doan[89]!.id).toBe('lh_cung-ca_074');
  });

  it('chuHan của MỌI đoạn là chuỗi con của nối ĐÚNG các dòng khai báo trong bản thảo; không dính thẻ <poem>', () => {
    for (const d of DL.doan) {
      expect(d.dong.length, d.id).toBeGreaterThan(0);
      const noi = nen(d.dong.map((k) => DONG_RAW[k - 1] ?? '').join(''));
      expect(noi.length, `${d.id}: dòng ${d.dong.join(',')} trống`).toBeGreaterThan(0);
      expect(noi.includes(nen(d.chuHan)), `${d.id} (dòng ${d.dong.join(',')})`).toBe(true);
      expect(d.chuHan, d.id).not.toMatch(/<\/?poem>/);
    }
  });

  it('mỗi chương phủ KÍN body bản thảo (nối mọi đoạn theo thứ tự == body, đã bỏ thẻ <poem>) — không thừa không thiếu', () => {
    for (const [ten, dau, cuoi] of CHUONG) {
      const body = nen(DONG_RAW.slice(dau, cuoi - 1).filter((l) => l.trim() && l.trim() !== '<poem>' && l.trim() !== '</poem>').join(''));
      const noi = nen(DL.doan.filter((d) => d.chuong === ten).map((d) => d.chuHan).join(''));
      expect(noi, `chương ${ten} (dòng ${dau + 1}–${cuoi - 1})`).toBe(body);
    }
  });

  it('mỗi đoạn có dich không chữ Hán ngoài ngoặc vuông; chữ Hán trong ngoặc (nếu có) đúng là chữ của chính đoạn', () => {
    for (const d of DL.doan) {
      expect(d.dich.trim().length, d.id).toBeGreaterThan(0);
      expect(d.dich.replace(/\[[^\]]*\]/g, ''), d.id).not.toMatch(/[\u3400-\u9fff]/);
      for (const cum of d.dich.match(/\[([^\]]*)\]/g) ?? []) {
        const trong = cum.slice(1, -1);
        if (trong) expect(nen(d.chuHan), `${d.id}: [${trong}] không nằm trong chuHan`).toContain(nen(trong));
      }
    }
  });

  it('tone hợp lệ và khớp đúng quy tắc suy từ chữ trong chính đoạn; quyUoc của data ghi rõ quy tắc', () => {
    for (const d of DL.doan) {
      expect(['cat', 'hung', 'trung']).toContain(d.tone);
      expect(d.tone, `${d.id}: tone ${d.tone} không khớp quy tắc`).toBe(suyTone(d.chuHan));
    }
    const quy = DL.quyUoc.join(' ');
    for (const chu of [...CHU_CAT, ...CHU_HUNG]) expect(quy, `quyUoc thiếu chữ ${chu}`).toContain(chu);
    for (const t of ['cat', 'hung', 'trung']) expect(quy).toContain(`"${t}"`);
  });

  it('nguon khớp bản thảo thật: sha256 + revid + đường dẫn raw (bản thảo không đổi)', () => {
    const sha = createHash('sha256').update(readFileSync(`${GOC}docs/tham-khao/raw/nguon-dot9/zh.wikisource.org/zi-wei-dou-shu-quan-shu-juan-3.wiki.txt`)).digest('hex');
    expect(DL.nguon.sha256).toBe(sha);
    expect(DL.nguon.revid).toBe('2268626');
    expect(DL.nguon.raw).toBe('raw/nguon-dot9/zh.wikisource.org/zi-wei-dou-shu-quan-shu-juan-3.wiki.txt');
    expect(DL.methodFlag).toBe('DICH-THAM-KHAO');
    expect(DL.ghiChu).toContain('KHÔNG đánh giá');
  });
});

describe('đợt 11 — module src/tu-vi/luan-han-quan-3.ts (tham khảo, KHÔNG đánh giá)', () => {
  it('luanHanThamKhao() và LUAN_HAN_QUAN_3: đủ 90 đoạn, mỗi bản ghi đúng 5 trường của DoanLuanHan', () => {
    const moc = luanHanThamKhao();
    expect(moc).toHaveLength(90);
    for (const d of moc) expect(Object.keys(d).sort()).toEqual(['chuHan', 'chuong', 'dich', 'id', 'tone']);
    for (const d of moc) expect(['cat', 'hung', 'trung']).toContain(d.tone);
  });

  it('determinism: gọi nhiều lần cho kết quả deep-equal nhau và khớp thứ tự data', () => {
    const a = luanHanThamKhao();
    const b = luanHanThamKhao();
    expect(a).toEqual(b);
    expect(a).toEqual(LUAN_HAN_QUAN_3);
    expect(a.map((d) => d.id)).toEqual(DL.doan.map((d) => d.id));
    // lẫn lộn chương? mỗi chuỗi id tăng dần đúng stt trong chương
    for (const [, , , slug] of CHUONG) {
      const cacStt = a.filter((d) => d.id.startsWith(`lh_${slug}_`)).map((d) => Number(d.id.slice(-3)));
      expect(cacStt, slug).toEqual(cacStt.map((_, i) => i + 1));
    }
  });

  it('hiển thị một mẫu: đoạn đầu chương dài lh_cung-ca_001 là thơ 金人遇坎, đoạn 凶 có tone hung', () => {
    const tho = LUAN_HAN_QUAN_3.find((d) => d.id === 'lh_cung-ca_001')!;
    expect(tho.chuHan.startsWith('金人遇坎命须伤')).toBe(true);
    const hung = LUAN_HAN_QUAN_3.filter((d) => d.tone === 'hung').map((d) => d.id);
    expect(hung).toContain('lh_cung-ca_005'); // 子年…不入庙化凶
    expect(hung).not.toContain('lh_cung-ca_003'); // …入庙化吉
  });
});
