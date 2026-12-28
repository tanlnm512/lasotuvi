// Đợt 9 (28/12/2026) — ba định nghĩa CÓ NGUỒN mà các câu luật của 《紫微斗數全書》 dùng nhưng sách không định nghĩa.
// Mỗi hàm kèm đúng nguồn đã lưu trong docs/tham-khao/; bản tham chiếu Python (scripts/tu-vi-luan-dot7-oracle.py) tính cùng một cách.
import { canIndex, chiIndex, naAm } from '../engine/can-chi';
import { BANG_LUC_HOP } from '../engine/rules';
import napAmTruongSinh from '../../data/tu-vi/nap-am-truong-sinh.json';
import nguHanhSaoData from '../../data/tu-vi/ngu-hanh-sao.json';
import { TAP_QUY } from './data';
import { tuanKhongCua } from './dac-biet';

const CHI = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi'] as const;

// ─── 1. 空亡 trong Tử Vi = 截路空亡 (theo can năm) và 旬空 (theo tuần của NĂM sinh) ───
// 《全書》卷二: 安截路空亡诀 论本生年「甲己申酉宫，乙庚午未宫，丙辛辰巳宫，丁壬寅卯宫，戊癸子丑宫」; 安旬中空亡诀 论本生年
// 「甲子旬中空戌亥 …」 (raw/tu-vi-co-thu/zi-wei-dou-shu-quan-shu-juan-2.wiki.txt dòng 164–172). 《紫微斗数捷览》卷三: 「最宜看命、身，
// 及禄马不落空亡，截路最紧，旬空次之」. Nghiên cứu đợt 9: docs/tham-khao/tu-vi-cach-cuc-nguon-dot9.json (mục khongVong).
// Bảng 截路 của engine nằm ở data/tu-vi/sao-tap-quy.json (hai sao tuỳ chọn Triệt Lộ / Không Vong, đã đối chiếu iztro 10/10 can).

function maCuaSao(ten: string): Record<string, string> {
  const sao = TAP_QUY.find(s => s.ten === ten);
  const ma = sao?.ma;
  if (ma === undefined) throw new Error(`Data: sao "${ten}" không có bảng mã (ma)`);
  return ma;
}
const MA_TRIET_LO = maCuaSao('Triệt Lộ');
const MA_KHONG_VONG = maCuaSao('Không Vong');

/** [Triệt Lộ (chi đầu của cặp), Không Vong (chi thứ hai)] của 截路空亡 theo CAN NĂM SINH */
export function trietLoKhongVongTheoCan(canNam: string): [string, string] {
  const trietLo = MA_TRIET_LO[canNam];
  const khongVong = MA_KHONG_VONG[canNam];
  if (trietLo === undefined || khongVong === undefined) throw new Error(`Không có cặp 截路空亡 cho can ${canNam}`);
  return [trietLo, khongVong];
}

/** Hai chi 旬空 của một cặp can–chi (xem dac-biet.ts — theo tuần của năm sinh) */
export { tuanKhongCua };

// ─── 2. 昼生 / 夜生: tự 卯 đến 申 = ngày, tự 酉 đến 寅 = đêm ───
// 《紫微斗數》續道藏本: 「一日之間，自卯至申六時爲陽爲晝，自酉至寅六時爲陰爲夜」 (raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt dòng 1493;
// ảnh scan 冊168 tr.5 — đợt 9 đối chiếu); cùng ngưỡng: 《張果星宗》通微賦, 《星命總括》, Tử Vi Giảng Minh t1.
// NGƯỒN KHÁC ĐIỂM CHIA (ghi để biết, engine không dùng): 寅–未 / 申–丑 (《張果星宗》"升", 令東來), Dần–Thân (Giảng Minh t2) —
// xem docs/tham-khao/tu-vi-nguon-dot9-r2.json mục ngayDem.
const GIO_NGAY: readonly string[] = ['Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân'];

export function ngayHayDem(gio: number): 'ngay' | 'dem' {
  const chi = CHI[Math.floor((gio + 1) / 2) % 12]; // cùng cách chia giờ của engine (23:00–00:59 = Tý)
  return GIO_NGAY.includes(chi) ? 'ngay' : 'dem';
}

// ─── 3. Vòng 12 giai đoạn theo NGŨ HÀNH NẠP ÂM của năm sinh (Thổ theo Thủy:水土同宮) ───
// 《張果星宗》五行長生例「以生年纳音所取」 + 《神峰通考》四生/四败/四官/四库/四绝 — data/tu-vi/nap-am-truong-sinh.json
// (generator scripts/nap-am-truong-sinh.py cắt máy). KHÔNG dùng vòng 10 can của Tử Bình (data/rules/truong-sinh.json: 戊 sinh ở Dần).
interface BangNapAm {
  giaiDoan: Array<{ han: string; viet: string }>;
  theoNguHanh: Record<string, string[]>;
}
const BANG = napAmTruongSinh as unknown as BangNapAm;

/** [12 chi theo thứ tự 12 giai đoạn] + tên nạp âm của năm; ném lỗi nếu can/chi lạ */
export function vongNapAmNamSinh(canNam: string, chiNam: string): { ten: string; nguHanh: string; chiTheoGiaiDoan: string[]; giaiDoan: string[] } {
  if (canIndex(canNam) < 0 || chiIndex(chiNam) < 0) throw new Error(`can/chi năm lạ: ${canNam} ${chiNam}`);
  const { ten, nguHanh } = naAm(canNam, chiNam);
  const chi = BANG.theoNguHanh[nguHanh];
  if (chi === undefined || chi.length !== 12) throw new Error(`Data nap-am-truong-sinh: thiếu hành ${nguHanh}`);
  return { ten, nguHanh, chiTheoGiaiDoan: chi, giaiDoan: BANG.giaiDoan.map(g => g.viet) };
}

/** Chi của một giai đoạn (theo đúng 12 giai đoạn của bảng) theo ngũ hành; ném lỗi nếu tên giai đoạn lạ */
export function chiGiaiDoanTheoHanh(hanh: string, giaiDoan: string): string {
  const i = BANG.giaiDoan.findIndex(g => g.viet === giaiDoan);
  const chi = i < 0 ? undefined : BANG.theoNguHanh[hanh]?.[i];
  if (chi === undefined) throw new Error(`Data nap-am-truong-sinh: không có "${giaiDoan}" của hành ${hanh}`);
  return chi;
}

// ─── 4. Ngũ hành của từng sao — 《紫微斗数捷览》 诸星属五行 + 《全書》 卷一/卷二: data/tu-vi/ngu-hanh-sao.json ───
// (generator scripts/tu-vi-ngu-hanh-sao.py cắt máy). Sao mà các sách chép khác nhau (巨门 天相 天同 贪狼 七杀) có nhiều hành trong cacHanh —
// engine tính cả mọi hành và in rõ hành khớp. Dùng cho 杀临绝地 (đất Tuyệt của ngũ hành sao) và 绝处逢生 (sao hành Kim sinh Thủy: "余仿此").
interface BangNguHanhSao {
  theoSao: Record<string, { cacHanh: string[]; nguon: Record<string, string[]> }>;
}
const NGU_HANH_SAO = (nguHanhSaoData as unknown as BangNguHanhSao).theoSao;

/** Các hành của sao theo sách (mọi hành sách nào chép); undefined = sao không nằm trong bảng */
export function cacHanhCuaSao(ten: string): string[] | undefined {
  return NGU_HANH_SAO[ten]?.cacHanh;
}

// ─── 5. Lục hợp của địa chi — data/rules/tuong-tac-chi.json (Tý–Sửu, Dần–Hợi, Mão–Tuất, Thìn–Dậu, Tỵ–Thân, Ngọ–Mùi) ───
// 《紫微斗数捷览》 注 明禄暗禄: "寅与亥合之谓也"; 注 科明禄暗: "天禄居寅，则寅与亥合".

/** Chi lục hợp với `chi`; 12 chi đều có cặp nên luôn trả về một chi */
export function chiLucHop(chi: string): string {
  const cap = BANG_LUC_HOP.find(({ cap: c }) => c[0] === chi || c[1] === chi);
  if (cap === undefined) throw new Error(`Không có cặp lục hợp cho chi ${chi}`);
  return cap.cap[0] === chi ? cap.cap[1] : cap.cap[0];
}

// Hành SINH ra hành nạp âm (五行相生, cho 绝处逢生 / 土居败地得廉贞: "金能生水" "火能生土") lấy ở hanhSinhRa() của engine/can-chi.
