/**
 * Tử Vi — bổ sung đợt 4 + 4b (27/12/2026): sao Lưu Niên Văn Tinh (Tử Vi Giảng Minh — Vũ Tiến Phúc), nguồn chữ cho Thiên Quan / Thiên Phúc /
 * Thiên Trù (口诀 安天官天福貴人訣, 安天廚訣), lưu tháng (tháng Giêng ở cung ĐẤU QUÂN — 4 nguồn chữ), Lưu Khôi / Lưu Việt "an như nguyên cục".
 * Nguồn: docs/tham-khao/tu-binh-tu-vi-nguon-dot4.json, docs/tham-khao/tu-binh-nguon-dot4b.json — data sinh bởi scripts/bo-sung-tu-vi-dot4.py
 * (mọi trích dẫn được script kiểm lại với bản thảo; mọi bảng lập lại từ nguyên văn rồi so từng ô).
 */
import { describe, it, expect } from 'vitest';
import TQ from '../data/tu-vi/sao-tap-quy.json';
import DQ from '../data/tu-vi/dau-quan-luu-thang.json';
import TH from '../data/tu-vi/tieu-han-luu-dieu.json';
import { CAN } from '../src/engine/rules';
import { TAP_QUY } from '../src/tu-vi/data';
import { DAU_QUAN } from '../src/tu-vi/data';
import { anSao, type BoiCanhAnSao } from '../src/tu-vi';

const bcGia = (canNam: string): BoiCanhAnSao => ({ iGio: 0, thang: 1, ngay: 1, canNam, chiNam: 'Tý', cuc: 4, menhChi: 'Tý', thanChi: 'Tý', gioiTinh: 'nam', duongNamAmNu: false });
const viTri = (bc: BoiCanhAnSao, ten: string): string[] => anSao(bc).viTri.get(ten) ?? [];
const sao = (ten: string) => TAP_QUY.find((s) => s.ten === ten)!;

describe('Tử Vi đợt 4 + 4b — nguồn bổ sung sau rà soát nguồn', () => {
  it('Lưu Niên Văn Tinh: sao theo CAN NĂM của Tử Vi Giảng Minh — "Hàng Can ở đâu, Lưu Niên Văn Tinh ở đấy"', () => {
    const s = sao('Lưu Niên Văn Tinh');
    expect(s.tenHan).toBeUndefined(); // sách chỉ ghi tên Việt
    expect(s.anTheo).toBe('can năm');
    expect(s.nguonIztro).toBeNull(); // không có trong iztro
    expect(s.nguonGiaoTrinh).toContain('tuvilyso.net');
    expect(s.nguonGiaoTrinh).toContain('đọc bằng mắt');
    // 7 can có CHỮ trong sách (Tập 2 tr.94) + 3 can chỉ ở sơ đồ/thangpham; Nhâm theo chữ của sách (thangpham ghi Dậu)
    expect(s.ma).toEqual({ Giáp: 'Tỵ', Ất: 'Ngọ', Bính: 'Thân', Đinh: 'Dậu', Mậu: 'Thân', Kỷ: 'Dậu', Canh: 'Hợi', Tân: 'Tý', Nhâm: 'Dần', Quý: 'Mão' });
    for (const can of CAN) expect(viTri(bcGia(can), 'Lưu Niên Văn Tinh'), can).toEqual([s.ma![can]]);
    expect(s.khoQuyet).toContain('Nhâm ( Dần, Ngọ, Tuất): Lưu Niên Văn Tinh ở Dần');
    expect(s.khoQuyet).toContain('Như người tuổi Giáp, Lưu Niên Văn Tinh ở Tỵ');
    expect(s.khoQuyet).toContain('| Văn Tinh |  | Tỵ | Ngọ | Thân | Dậu | Thân | Dậu | Hợi | Tý | Dậu | Mão |');
    expect(s.ghiChu).toContain('thangpham.free.fr ghi Nhâm → Dậu');
    // là sao thường (không phải sao tùy chọn) → luôn được an
    expect(s.canTuyChinh).toBeUndefined();
  });

  it('Thiên Quan / Thiên Phúc / Thiên Trù: có nguồn CHỮ (口诀 Trung + bảng), khớp bảng đã nạp 10/10', () => {
    const kq = '甲喜羊雞乙龍猴　丙年蛇鼠一窩謀';
    const bangAb = {
      'Thiên Quan': '安天官星：甲年在未，乙年在辰，丙年在巳，丁年在寅，戊年在卯，己年在酉，庚年在亥，辛年在酉，壬年在戍，癸年在午。',
      'Thiên Phúc': '安天福星：甲年在酉，乙年在申，丙年在子，丁年在亥，戊年在卯，己年在寅，庚年在午，辛年在巳，壬年在午，癸年在巳。',
    } as const;
    for (const ten of ['Thiên Quan', 'Thiên Phúc'] as const) {
      const s = sao(ten);
      expect(s.khoQuyet, ten).toContain(kq);
      expect(s.khoQuyet, ten).toContain('庚豬馬辛雞蛇走，壬犬馬癸馬蛇遊。');
      expect(s.khoQuyet, ten).toContain(bangAb[ten]);
      expect(s.nguonGiaoTrinh, ten).toContain('gv_15.htm'); // ncc.com.tw 安星訣
      expect(s.nguonGiaoTrinh, ten).toContain('j3084.html'); // 福山堂 安星訣
      expect(s.nguonGiaoTrinh, ten).toContain('j3010.html'); // 福山堂 bảng thần sát tứ trụ
    }
    const tt = sao('Thiên Trù');
    expect(tt.khoQuyet).toContain('甲丁食蛇口　乙戊辛馬方　丙從鼠口得');
    expect(tt.khoQuyet).toContain('甲丁食蛇口，乙戊辛馬方。');
    expect(tt.ghiChu).toContain('BIẾN THỂ Quý → Tuất');
    expect(tt.ma!.Quý).toBe('Hợi');
    expect(viTri(bcGia('Quý'), 'Thiên Trù')).toEqual(['Hợi']);
    expect(viTri(bcGia('Kỷ'), 'Thiên Trù')).toEqual(['Thân']); // ví dụ Bài 10
    expect(viTri(bcGia('Bính'), 'Thiên Quan')).toEqual(['Tỵ']);
    expect(viTri(bcGia('Bính'), 'Thiên Phúc')).toEqual(['Tý']);
  });

  it('lưu tháng: 4 nguồn chữ nói tháng Giêng ở cung ĐẤU QUÂN; "khởi Dần" không có nguồn', () => {
    const lt = (DQ as { luuThang: { nguonThem: string[] } }).luuThang;
    const c4b = lt.nguonThem.filter((x) => x.includes('[đợt 4b]'));
    expect(c4b).toHaveLength(4);
    expect(c4b.join(' ')).toContain('Đấu quân tức là tháng giêng lưu Nguyệt');
    expect(c4b.join(' ')).toContain('斗君即是流月的正月');
    expect(c4b.join(' ')).toContain('亦即该流年的正月');
    expect(DAU_QUAN.macDinh).toBe('dau-quan');
    expect(DAU_QUAN.ghiChu).toContain('KHÔNG tìm thấy nguồn chữ nào nói tháng Giêng ở cung Dần cố định');
  });

  it('Lưu Khôi / Lưu Việt: 4 nguồn chữ xác nhận an như BẢN MỆNH theo thiên can của hạn/niên (không có bảng riêng)', () => {
    type LD = { ten: string; ma: Record<string, string>; nguon: string };
    const ds = (TH as unknown as { luuDieu: { danhSach: LD[]; ghiChu: string } }).luuDieu.danhSach;
    for (const ten of ['Lưu Khôi', 'Lưu Việt']) {
      const e = ds.find((x) => x.ten === ten)!;
      expect(e.nguon, ten).toContain('[đợt 4b]');
      expect(e.nguon, ten).toContain('lưu khôi, lưu việt, lưu lộc, lưu dương, lưu đà');
      expect(e.nguon, ten).toContain('流魁、流钺、流禄、流羊、流陀');
      expect(e.nguon, ten).toContain('安天魁天钺诀：甲戊庚丑未');
    }
    const khoi = ds.find((x) => x.ten === 'Lưu Khôi')!.ma;
    const viet = ds.find((x) => x.ten === 'Lưu Việt')!.ma;
    expect(khoi).toEqual({ Giáp: 'Sửu', Ất: 'Tý', Bính: 'Hợi', Đinh: 'Hợi', Mậu: 'Sửu', Kỷ: 'Tý', Canh: 'Sửu', Tân: 'Ngọ', Nhâm: 'Mão', Quý: 'Mão' });
    expect(viet).toEqual({ Giáp: 'Mùi', Ất: 'Thân', Bính: 'Dậu', Đinh: 'Dậu', Mậu: 'Mùi', Kỷ: 'Thân', Canh: 'Mùi', Tân: 'Dần', Nhâm: 'Tỵ', Quý: 'Tỵ' });
    expect((TH as { luuDieu: { ghiChu: string } }).luuDieu.ghiChu).toContain('[đợt 4b] Lưu Khôi / Lưu Việt: KHÔNG có bảng riêng');
  });
});
