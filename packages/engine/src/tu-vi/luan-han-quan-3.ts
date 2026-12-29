// Đợt 11 (28/12/2026) — LUẬN HẠN 卷三 《紫微斗數全書》 — PHẦN THAM KHẢO, KHÔNG ĐÁNH GIÁ.
// 6 chương luận hạn (论大限十年祸福何如 · 论二限太岁吉凶 · 论行限分南北斗 · 论流年太岁吉凶星杀 ·
// 论大小限星辰过十二宫遇十二支所忌诀 · 论立命行限宫歌) cắt máy từ bản thảo Wikisource đã lưu đợt 9
// (raw/nguon-dot9/zh.wikisource.org/zi-wei-dou-shu-quan-shu-juan-3.wiki.txt, revid 2268626) vào
// data/tu-vi/luan-han-quan-3.json — generator: scripts/tu-vi-dot11-luan-han.py (chuHan nối đúng dòng raw,
// dich là DỊCH THAM KHẢO, tone suy máy từ chữ trong đoạn — quy tắc trong quyUoc của data).
//
// Dùng để HIỂN THỊ trong khối lưu niên (giống nhóm sach2 đợt 9): KHÔNG gắn điều kiện lá số, KHÔNG tham gia
// bất kỳ phép tính/đánh giá nào của engine.
import luanHanQuan3Json from '../../data/tu-vi/luan-han-quan-3.json';

export interface DoanLuanHan {
  id: string;
  chuong: string;
  chuHan: string;
  dich: string;
  tone: 'cat' | 'hung' | 'trung';
}

interface DoanJson extends Omit<DoanLuanHan, 'tone'> {
  tone: string;
  dong: number[];
}

const DATA = luanHanQuan3Json as { doan: DoanJson[] };

const TONE_HOP_LE = (t: string): t is DoanLuanHan['tone'] => t === 'cat' || t === 'hung' || t === 'trung';

/** 90 đoạn luận hạn 卷三 — thứ tự data (6 chương theo thứ tự sách); lệch data thì ném lỗi khi load */
export const LUAN_HAN_QUAN_3: readonly DoanLuanHan[] = DATA.doan.map((d) => {
  if (!TONE_HOP_LE(d.tone)) throw new Error(`Data luan-han-quan-3: tone lạ "${d.tone}" ở ${d.id}`);
  if (!d.chuHan.trim() || !d.dich.trim()) throw new Error(`Data luan-han-quan-3: đoạn ${d.id} thiếu chuHan/dich`);
  return { id: d.id, chuong: d.chuong, chuHan: d.chuHan, dich: d.dich, tone: d.tone };
});

/** Toàn bộ 90 đoạn tham khảo, đúng thứ tự data — bản sao, nơi gọi tự do hiển thị (KHÔNG đánh giá) */
export function luanHanThamKhao(): DoanLuanHan[] {
  return [...LUAN_HAN_QUAN_3];
}
