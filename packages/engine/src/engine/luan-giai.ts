import type { Chart, LuanGiaiDoan, TuSuSection } from './types';
import { canNguHanh, hanhKhac, hanhSinhRa } from './can-chi';
import { matDoNguHanh } from './dung-than';
import { trangThaiVuongTuong } from './vuong-tuong';
import {
  CAN,
  CHI,
  TUONG_TAC_CHI_RULES,
  BANG_LUC_XUNG,
  BANG_LUC_HOP,
  BANG_TAM_HOP,
  BANG_LUC_HAI,
  BANG_NGU_HOP_CAN,
  Y_NGHIA_NHAT_CAN,
  MANH_NHAT_CAN,
  LUU_Y_NHAT_CAN,
  Y_NGHIA_THAP_THAN,
  MO_RONG_THAP_THAN,
  Y_NGHIA_TRUONG_SINH,
  Y_NGHIA_VUONG_TUONG,
  Y_NGHIA_DIA_CHI,
  Y_NGHIA_NA_AM,
  TO_HOP_LUAN_RULES,
} from './rules';

const CAP = (a: string, b: string): string => `${a}|${b}`;

function timCapChi(danhSach: string[], a: string, b: string): boolean {
  return danhSach.includes(CAP(a, b)) || danhSach.includes(CAP(b, a));
}

/** Các tương tác giữa 4 chi: hội tam hợp (đủ/bán), lục hợp, xung, hại, hình */
export function tuongTacGiuaCacChi(chi4: string[]): LuanGiaiDoan[] {
  const doan: LuanGiaiDoan[] = [];
  const cacCap: Array<[string, string]> = [];
  for (let i = 0; i < chi4.length; i++) {
    for (let j = i + 1; j < chi4.length; j++) cacCap.push([chi4[i], chi4[j]]);
  }

  for (const bo of BANG_TAM_HOP) {
    const co = bo.bo.filter((c) => chi4.includes(c));
    if (co.length === 3) {
      doan.push({
        chuDe: `Hội tam hợp — ${bo.ten}`,
        vanBan: `Tứ trụ có đủ 3 chi ${bo.bo.join(', ')} → hội ${bo.hoa}: ba chi quy tụ thành thế ${bo.hoa} mạnh nhất trong các bộ tam hợp.`,
        ruleId: 'tuong-tac-chi/tamHop',
        loai: 'data',
      });
    } else if (co.length === 2) {
      doan.push({
        chuDe: `Bán hợp ${bo.hoa}`,
        vanBan: `Tứ trụ có 2/3 chi của hội ${bo.ten} (${co.join(', ')}): chỉ là bán hợp, thế ${bo.hoa} còn thiếu một chi, không đủ thành cục.`,
        ruleId: 'tuong-tac-chi/tamHop',
        loai: 'data',
      });
    }
  }

  for (const [a, b] of cacCap) {
    const hop = BANG_LUC_HOP.find(
      ({ cap }) => CAP(cap[0], cap[1]) === CAP(a, b) || CAP(cap[1], cap[0]) === CAP(a, b)
    );
    if (hop) {
      doan.push({
        chuDe: `Lục hợp ${a} — ${b}`,
        vanBan: `${a} và ${b} là cặp lục hợp${hop.hoa ? ` (quy ước hóa ${hop.hoa})` : ''}: hai chi gắn kết, quy tụ nhau.`,
        ruleId: 'tuong-tac-chi/lucHop',
        loai: 'data',
      });
    }
    if (timCapChi(BANG_LUC_XUNG, a, b)) {
      doan.push({
        chuDe: `Lục xung ${a} — ${b}`,
        vanBan: `${a} và ${b} là cặp lục xung: va chạm trực tiếp, động biến mạnh hơn các quan hệ khác giữa hai chi.`,
        ruleId: 'tuong-tac-chi/lucXung',
        loai: 'data',
      });
    }
    if (timCapChi(BANG_LUC_HAI, a, b)) {
      doan.push({
        chuDe: `Lục hại ${a} — ${b}`,
        vanBan: `${a} và ${b} là cặp lục hại: trở ngại âm thầm giữa hai chi.`,
        ruleId: 'tuong-tac-chi/lucHai',
        loai: 'data',
      });
    }
  }

  for (const chi of chi4) {
    if (
      (TUONG_TAC_CHI_RULES.lucHinh.tuHinh as string[]).includes(chi) &&
      chi4.filter((c) => c === chi).length >= 2
    ) {
      doan.push({
        chuDe: `Tự hình ${chi}`,
        vanBan: `Có từ hai chi ${chi} trùng nhau: ${chi} thuộc nhóm tự hình — chi tự hình với chính nó.`,
        ruleId: 'tuong-tac-chi/lucHinh',
        loai: 'data',
      });
    }
  }
  const voLe = TUONG_TAC_CHI_RULES.lucHinh.capVoLe as [string, string][];
  for (const [a, b] of cacCap) {
    if (voLe.some(([x, y]) => CAP(x, y) === CAP(a, b) || CAP(y, x) === CAP(a, b))) {
      doan.push({
        chuDe: `Hình vô lễ ${a} — ${b}`,
        vanBan: `${a} và ${b} là cặp hình vô lệ (Tý — Mão): một trong các cặp hình kinh điển.`,
        ruleId: 'tuong-tac-chi/lucHinh',
        loai: 'data',
      });
    }
  }
  // đợt 13 — cặp hình NẰM TRONG bộ ba hình (Dần–Tỵ, Tỵ–Thân, Thân–Dần, Sửu–Tuất, Tuất–Mùi, Mùi–Sửu):
  // trước đây chỉ nêu tự hình + hình vô lễ, các cặp này không bao giờ được nêu dù note data cam kết đủ.
  const boBaHinh = (TUONG_TAC_CHI_RULES.lucHinh as { boBaHinh?: Array<{ bo: string[]; ten: string }> }).boBaHinh ?? [];
  const daBaoHinh = new Set(doan.map((d) => d.chuDe));
  for (const bo of boBaHinh) {
    if (bo.bo.length !== 3) continue;
    for (const [a, b] of cacCap) {
      if (bo.bo.includes(a) && bo.bo.includes(b)) {
        const chuDe = `Hình ${a} — ${b} (bộ ${bo.bo.join(' ')} — ${bo.ten})`;
        if (daBaoHinh.has(chuDe)) continue;
        daBaoHinh.add(chuDe);
        doan.push({
          chuDe,
          vanBan: `${a} và ${b} cùng nằm trong bộ ba hình vô ân ${bo.bo.join(' — ')} (${bo.ten}) theo bảng tương tác địa chi.`,
          ruleId: 'tuong-tac-chi/lucHinh',
          loai: 'data',
        });
      }
    }
  }

  return doan;
}

/** Ngũ hợp và thiên khắc giữa các thiên can của 4 trụ */
export function tuongTacCacCan(can4: string[]): LuanGiaiDoan[] {
  const doan: LuanGiaiDoan[] = [];
  for (let i = 0; i < can4.length; i++) {
    for (let j = i + 1; j < can4.length; j++) {
      const a = can4[i];
      const b = can4[j];
      const hop = BANG_NGU_HOP_CAN.find(
        ({ cap }) => CAP(cap[0], cap[1]) === CAP(a, b) || CAP(cap[1], cap[0]) === CAP(a, b)
      );
      if (hop) {
        doan.push({
          chuDe: `Ngũ hợp ${a} — ${b}`,
          vanBan: `${a} và ${b} là cặp ngũ hợp thiên can (hóa ${hop.hoa}): hai can gắn kết với nhau.`,
          ruleId: 'tuong-tac-can/nguHop',
          loai: 'data',
        });
      }
      // thiên khắc: suy diễn tất định từ bảng khắc + cùng âm dương (rule trong tuong-tac-can.json)
      const hanhA = canNguHanh(a);
      const hanhB = canNguHanh(b);
      const idx = (c: string) => CAN.indexOf(c);
      if (hanhKhac(hanhA) === hanhB) {
        doan.push({
          chuDe: `Thiên khắc ${a} khắc ${b}`,
          vanBan: `${a} (${hanhA}) khắc trực tiếp ${b} (${hanhB})${
            idx(a) % 2 === idx(b) % 2 ? ' — khắc cùng tính âm dương nên rõ nét nhất' : ' — khắc khác âm dương nên dịu hơn'
          }.`,
          ruleId: 'tuong-tac-can/quyTacThienKhac',
          loai: 'data',
        });
      } else if (hanhKhac(hanhB) === hanhA) {
        doan.push({
          chuDe: `Thiên khắc ${b} khắc ${a}`,
          vanBan: `${b} (${hanhB}) khắc trực tiếp ${a} (${hanhA})${
            idx(a) % 2 === idx(b) % 2 ? ' — khắc cùng tính âm dương nên rõ nét nhất' : ' — khắc khác âm dương nên dịu hơn'
          }.`,
          ruleId: 'tuong-tac-can/quyTacThienKhac',
          loai: 'data',
        });
      }
    }
  }
  return doan;
}

/** Quan hệ hành của vận với dụng thần — heuristic định hướng, không phán cụ thể */
function quanHeVoiDungThan(hanhVan: string, hanhDungThan: string): string {
  if (hanhVan === hanhDungThan || hanhSinhRa(hanhVan) === hanhDungThan) {
    return 'vận cùng hành hoặc sinh ra hành dụng thần — định hướng trợ dụng';
  }
  if (hanhKhac(hanhVan) === hanhDungThan) {
    return 'vận khắc trực tiếp hành dụng thần — định hướng phản dụng, mọi việc cần cẩn trọng hơn';
  }
  if (hanhKhac(hanhDungThan) === hanhVan) {
    return 'vận bị hành dụng thần khắc — dụng thần đang kiềm chế vận, không phá dụng nhưng cũng không trợ';
  }
  return 'vận trung tính với dụng thần';
}

/** Can chi của một năm dương lịch (chu kỳ 60: (năm-4) mod 10/12) */
function namCanChi(nam: number): { can: string; chi: string; canChi: string } {
  const iCan = (((nam - 4) % 10) + 10) % 10;
  const iChi = (((nam - 4) % 12) + 12) % 12;
  return { can: CAN[iCan], chi: CHI[iChi], canChi: `${CAN[iCan]} ${CHI[iChi]}` };
}

const VAI_TRO_TRU: Record<string, string> = {
  niên: 'trụ gốc rễ — phản ánh gia cảnh, tổ tiên và giai đoạn đầu đời',
  nguyệt: 'trụ mái nhà — quan trọng nhất vì giữ nguyệt lệnh; nói về cha mẹ, sự nghiệp và trung vận',
  nhật: 'trụ chính mình — cặp nhật can/nhật chi nói về bản thân và mối duyên vợ chồng',
  thời: 'trụ hậu vận — nói về con cháu, thành quả cuối đời và tương lai xa',
};

/** Sinh toàn bộ luận giải chi tiết từ lá số đã tính — mọi câu đều dẫn từ rules có nguồn */
export function buildLuanGiai(chart: Chart): LuanGiaiDoan[] {
  const doan: LuanGiaiDoan[] = [];
  const nhatCan = chart.tuTru.nhat.can;
  const chi4 = [chart.tuTru.nien.chi, chart.tuTru.nguyet.chi, chart.tuTru.nhat.chi, chart.tuTru.thoi.chi];
  const can4 = [chart.tuTru.nien.can, chart.tuTru.nguyet.can, chart.tuTru.nhat.can, chart.tuTru.thoi.can];
  const hanhNhatCan = canNguHanh(nhatCan);

  // 1. Tổng quan nhật can
  doan.push({
    chuDe: 'Nhật can — bản chất chủ mệnh',
    vanBan: `Nhật can ${nhatCan} (${hanhNhatCan}) là can chủ mệnh: ${Y_NGHIA_NHAT_CAN[nhatCan]} Thế mạnh: ${MANH_NHAT_CAN[nhatCan]} Điểm cần lưu ý: ${LUU_Y_NHAT_CAN[nhatCan]}`,
    ruleId: 'nhat-can-y-nghia',
    loai: 'heuristic',
  });

  // 2. Nguyệt lệnh — yếu tố quyết định nhất
  const giaiNguyet = chart.nhatCanTruongSinh[chart.tuTru.nguyet.chi];
  doan.push({
    chuDe: `Nguyệt lệnh — bối cảnh quan trọng nhất`,
    vanBan: `Nhật can ${nhatCan} sinh mùa ${chart.vuongTuong.mua} (tháng ${chart.tuTru.nguyet.chi}): ${hanhNhatCan} ở trạng thái ${chart.vuongTuong.trangThai} — ${Y_NGHIA_VUONG_TUONG[chart.vuongTuong.trangThai]} Xét theo trường sinh, ${nhatCan} đang ở giai đoạn ${giaiNguyet} tại chi ${chart.tuTru.nguyet.chi} — ${Y_NGHIA_TRUONG_SINH[giaiNguyet]} Đây là trọng số lớn nhất khi đánh giá thân cường/nhược.`,
    ruleId: 'vuong-tuong-huu-tu-tu + truong-sinh (nguyệt lệnh)',
    loai: 'heuristic',
  });

  // 3. Cường nhược + dụng thần
  const verd = chart.thanCuongNhuoc.verdict;
  const verdVN = verd === 'cuong' ? 'CƯỜNG' : verd === 'nhuoc' ? 'NHƯỢC' : 'CÂN BẰNG';
  const huongDung =
    verd === 'cuong'
      ? `Thân cường nên định hướng hành động là Tiết (tiêu hao) và Khắc (kỷ luật): nên đẩy mạnh ${chart.dungThan.dungThan} và các hành nó tương sinh; hạn chế tăng thêm lực cho ${hanhNhatCan}.`
      : verd === 'nhuoc'
        ? `Thân nhược nên định hướng hành động là Sinh (hỗ trợ) và Trợ (đồng hành): nên tranh thủ ${hanhSinhRa(hanhNhatCan)} và ${hanhNhatCan} trong môi trường/thời điểm/công việc; tránh kéo thêm ${hanhKhac(hanhNhatCan)} áp đảo.`
        : `Thân cân bằng nên giữ nền tảng hiện tại, bổ sung hành ${chart.dungThan.dungThan} khi cần định hướng.`;
  doan.push({
    chuDe: 'Thân cường/nhược — dụng thần và định hướng hành động',
    vanBan: `Thân ${verdVN} (điểm ${chart.thanCuongNhuoc.diem}): đắc lệnh ${chart.thanCuongNhuoc.chiTiet.dacLenh.trangThai}, đắc địa ${chart.thanCuongNhuoc.chiTiet.dacDia.diem} (chi trợ: ${chart.thanCuongNhuoc.chiTiet.dacDia.chiTro.join(', ') || '—'}), đắc thế ${chart.thanCuongNhuoc.chiTiet.dacThe.diem} (can trợ: ${chart.thanCuongNhuoc.chiTiet.dacThe.canTro.join(', ') || '—'}). Dụng thần đề xuất: ${chart.dungThan.dungThan}. ${huongDung}`,
    ruleId: 'than-cuong-nhuoc + dung-than (METHOD-HEURISTIC)',
    loai: 'heuristic',
  });

  // 4. Đắc địa — nhật can tại 4 chi
  const dacDiaChi = chi4.map((chi) => `${chi} (${chart.nhatCanTruongSinh[chi]})`);
  const cacGiai = chi4.map((chi) => chart.nhatCanTruongSinh[chi]);
  const diemManhChi = chi4.filter((chi) =>
    ['Đế Vượng', 'Lâm Quan', 'Trường Sinh'].includes(chart.nhatCanTruongSinh[chi])
  );
  doan.push({
    chuDe: 'Đắc địa — nhật can tại 4 chi',
    vanBan: `Nhật can ${nhatCan} đứng tại các chi: ${dacDiaChi.join(', ')}. ${diemManhChi.length > 0 ? `Tại ${diemManhChi.join(', ')} nhật can ở giai đoạn vững (${diemManhChi.map((c) => chart.nhatCanTruongSinh[c]).join(', ')}) — có chỗ dựa thực chất ở những phương diện tương ứng.` : 'Không có chi nào thuộc nhóm vững (Trường Sinh/Lâm Quan/Đế Vượng) — chỗ dựa chủ yếu dựa vào can và nguyệt lệnh.'} ${cacGiai.includes('Tuyệt') || cacGiai.includes('Tử') ? 'Có chi đang ở giai đoạn yếu (Tử/Tuyệt) — những lĩnh vực tương ứng chi đó cần thận trọng và dưỡng lại từ đầu.' : ''}`,
    ruleId: 'truong-sinh + truong-sinh-y-nghia',
    loai: 'heuristic',
  });

  // 5. Luận từng trụ — tách luận CAN và CHI
  for (const key of ['nien', 'nguyet', 'nhat', 'thoi'] as const) {
    const p = chart.tuTru[key];
    // sức của sao theo mùa: trạng thái ngũ hành của can trụ trong nguyệt lệnh
    const ttCanTru = trangThaiVuongTuong(chart.tuTru.nguyet.chi, canNguHanh(p.can));

    doan.push({
      chuDe: `Trụ ${key} — thiên can ${p.can} (${p.thapThan})`,
      vanBan: `${p.thapThan} so với nhật can ${nhatCan}: ${Y_NGHIA_THAP_THAN[p.thapThan]} Mặt mạnh: ${MO_RONG_THAP_THAN[p.thapThan].manh} Mặt cần lưu ý: ${MO_RONG_THAP_THAN[p.thapThan].luuY} Về sức mạnh theo thời sinh, sao này mang hành ${canNguHanh(p.can)} đang ở trạng thái ${ttCanTru.trangThai} trong mùa ${ttCanTru.mua} — ${Y_NGHIA_VUONG_TUONG[ttCanTru.trangThai]} Trụ này nằm ở ${VAI_TRO_TRU[key]}.`,
      ruleId: 'thap-than-y-nghia (moRong) + vuong-tuong-huu-tu-tu',
      loai: 'heuristic',
    });

    const yNaAm = Y_NGHIA_NA_AM[p.naAm];
    doan.push({
      chuDe: `Trụ ${key} — địa chi ${p.chi}`,
      vanBan: `Chi ${p.chi}: ${Y_NGHIA_DIA_CHI[p.chi]} Tàng can ${p.tangCan.join(', ')} mang thập thần ${p.thapThanTangCan.join(', ')} — năng lượng cốt lõi nằm dưới bề mặt thiên can. ${nhatCan} tại ${p.chi} ở giai đoạn ${chart.nhatCanTruongSinh[p.chi]} — ${Y_NGHIA_TRUONG_SINH[chart.nhatCanTruongSinh[p.chi]]} Na âm ${p.can} ${p.chi} = ${p.naAm}: ${yNaAm}`,
      ruleId: 'dia-chi-y-nghia + na-am-y-nghia + tang-can',
      loai: 'heuristic',
    });
  }

  // 6. Tương tác chi (xung/hợp/hại/hình/tam hợp) — phần data tất định
  const tuongTacChi = tuongTacGiuaCacChi(chi4);
  if (tuongTacChi.length > 0) doan.push(...tuongTacChi);
  else
    doan.push({
      chuDe: 'Tương tác địa chi',
      vanBan: `Bốn chi ${chi4.join(', ')} không tạo cặp xung/hợp/hại/hình kinh điển nào.`,
      ruleId: 'tuong-tac-chi',
      loai: 'data',
    });

  // 7. Tương tác thiên can (ngũ hợp + khắc) — phần data tất định
  const tuongTacCan = tuongTacCacCan(can4);
  if (tuongTacCan.length > 0) doan.push(...tuongTacCan);

  // 8. Đại vận — đủ 8 vận + lưu niên năm hiện tại
  const hanhDungThan = chart.dungThan.dungThan;
  const moDau =
    chart.vanMay.huongDaiVan === 'thuận'
      ? 'Đại vận đi THUẬN từ nguyệt trụ'
      : 'Đại vận đi NGHỊCH từ nguyệt trụ';
  doan.push({
    chuDe: 'Đại vận — tổng quan',
    vanBan: `${moDau}. Quy ước đắp vận: 3 ngày = 1 năm; hướng xác định theo dương nam/âm nữ thuận, âm nam/dương nữ nghịch. Dụng thần của lá số là ${hanhDungThan}.`,
    ruleId: 'dai-van',
    loai: 'data',
  });
  for (const dv of chart.vanMay.daiVan) {
    const hanhVan = canNguHanh(dv.canChi.split(' ')[0]);
    const hanhVanChi = dv.canChi.split(' ')[1];
    doan.push({
      chuDe: `Đại vận ${dv.canChi} (${dv.startAge}–${dv.endAge} tuổi, ${dv.startYear}–${dv.endYear})`,
      vanBan: `Vận mang can ${dv.canChi.split(' ')[0]} (hành ${hanhVan}) và chi ${hanhVanChi}. Hành vận ${hanhVan} — ${quanHeVoiDungThan(hanhVan, hanhDungThan)}. ${hanhVan === hanhDungThan ? 'Đây là vận gần nhất với dụng thần trong chu kỳ — giai đoạn đáng chú ý nhất.' : ''} (Định hướng tổng quát theo phù dực; luận chi tiết cần soi vào tứ trụ gốc.)`,
      ruleId: 'dung-than + dai-van (METHOD-HEURISTIC)',
      loai: 'heuristic',
    });
  }

  // Lưu niên năm hiện tại
  const namHienTai = new Date().getFullYear();
  const vanChua = chart.vanMay.daiVan.find((dv) => namHienTai >= dv.startYear && namHienTai <= dv.endYear);
  const namHC = namCanChi(namHienTai);
  doan.push({
    chuDe: `Lưu niên ${namHienTai} (${namHC.canChi})`,
    vanBan: vanChua
      ? `Năm ${namHienTai} đang nằm trong đại vận ${vanChua.canChi} (${vanChua.startAge}–${vanChua.endAge} tuổi). Năm ${namHC.canChi} mang hành ${canNguHanh(namHC.can)} — ${quanHeVoiDungThan(canNguHanh(namHC.can), hanhDungThan)}. Chi ${namHC.chi} của năm: ${chi4.includes(namHC.chi) ? 'trùng chi có sẵn trong tứ trụ — năng lượng năm cộng hưởng trực tiếp với lá số gốc.' : 'không trùng chi nào trong tứ trụ — ảnh hưởng năm ăn nông hơn.'}`
      : `Năm ${namHienTai} (${namHC.canChi}) nằm ngoài phạm vi 8 đại vận đã tính. Hành năm ${canNguHanh(namHC.can)} — ${quanHeVoiDungThan(canNguHanh(namHC.can), hanhDungThan)}.`,
    ruleId: 'dai-van + can-chi (chu kỳ 60) + dung-than (METHOD-HEURISTIC)',
    loai: 'heuristic',
  });

  // Thần sát — lớp phụ tham khảo, chỉ DẪN bảng (không diễn giải thêm)
  if (chart.thanSat.length) {
    const nhom = (loai: string) =>
      chart.thanSat.filter((t) => t.loai === loai).map((t) => `${t.ten} (${t.ketQua}, tra ${t.tra})`);
    const cat = nhom('cat');
    const hung = nhom('hung');
    const trung = nhom('trung');
    doan.push({
      chuDe: 'Thần sát (lớp phụ)',
      vanBan:
        'Thần sát là lớp tham khảo bên cạnh cấu trúc chính (cường nhược, cách cục, dụng thần) — không lấy một sao để kết luận. ' +
        (cat.length ? `Cát thần: ${cat.join('; ')}. ` : '') +
        (hung.length ? `Hung thần: ${hung.join('; ')}. ` : '') +
        (trung.length ? `Trung tính: ${trung.join('; ')}. ` : '') +
        'Trong ngoặc là chi/can mang sát và mốc tra; để biết rơi vào trụ nào thì đối chiếu tứ trụ.',
      ruleId: 'than-sat.json',
      loai: 'data',
    });
  }

  return doan;
}

// ==================== TỰ SỰ (ngôn ngữ cho người đọc) ====================

interface DieuKienThapThan {
  thapThan: string;
  viTri: 'can' | 'tang' | 'batKy';
  toiThieu?: number;
  toiDa?: number;
}

interface ToHopRule {
  id: string;
  ten: string;
  yeuCau?: DieuKienThapThan[];
  hanChe?: DieuKienThapThan[];
  vanBan: string;
}

export interface ThapThanCounts {
  [ten: string]: { can: number; tang: number; tong: number };
}

/** Đếm thập thần trên tất cả vị trí (4 thiên can + tổng tàng can của 4 chi — số tùy chi, không cố định 12) */
export function demThapThan(chart: Chart): ThapThanCounts {
  const dem: ThapThanCounts = {};
  const tang = (tt: string, vitri: 'can' | 'tang') => {
    dem[tt] = dem[tt] ?? { can: 0, tang: 0, tong: 0 };
    dem[tt][vitri] += 1;
    dem[tt].tong += 1;
  };
  for (const key of ['nien', 'nguyet', 'nhat', 'thoi'] as const) {
    tang(chart.tuTru[key].thapThan, 'can');
    for (const tt of chart.tuTru[key].thapThanTangCan) tang(tt, 'tang');
  }
  return dem;
}

/** Kiểm tra một điều kiện thập thần (toiThieu/toiDa trên vị trí chỉ định) */
function datDieuKien(dem: ThapThanCounts, dk: DieuKienThapThan): boolean {
  const so = dem[dk.thapThan];
  const value = dk.viTri === 'can' ? (so?.can ?? 0) : dk.viTri === 'tang' ? (so?.tang ?? 0) : (so?.tong ?? 0);
  if (dk.toiThieu !== undefined && value < dk.toiThieu) return false;
  if (dk.toiDa !== undefined && value > dk.toiDa) return false;
  return true;
}

/** Phát hiện tổ hợp kinh điển từ bảng điều kiện trong data/rules/to-hop-luan.json */
export function phatHienToHop(chart: Chart): Array<{ id: string; ten: string; vanBan: string }> {
  const dem = demThapThan(chart);
  const ketQua: Array<{ id: string; ten: string; vanBan: string }> = [];
  for (const rule of TO_HOP_LUAN_RULES.cacToHop as ToHopRule[]) {
    const okYeuCau = (rule.yeuCau ?? []).every((dk) => datDieuKien(dem, dk));
    const okHanChe = (rule.hanChe ?? []).every((dk) => datDieuKien(dem, dk));
    if (okYeuCau && okHanChe) ketQua.push({ id: rule.id, ten: rule.ten, vanBan: rule.vanBan });
  }
  return ketQua;
}

/** Thập thần nổi bật nhất (số lần xuất hiện nhiều nhất trên các vị trí) */
function thapThanNoiBat(dem: ThapThanCounts): Array<{ ten: string; so: number }> {
  return Object.entries(dem)
    .map(([ten, c]) => ({ ten, so: c.tong }))
    .sort((a, b) => b.so - a.so)
    .filter((x) => x.so > 0);
}

function tongViTri(chart: Chart): number {
  return (
    4 +
    chart.tuTru.nien.tangCan.length +
    chart.tuTru.nguyet.tangCan.length +
    chart.tuTru.nhat.tangCan.length +
    chart.tuTru.thoi.tangCan.length
  );
}

/**
 * Tự sự đọc cho người nghe: tổng hợp mọi dữ kiện đã tính thành văn xuôi trau chuốt.
 * Mọi mệnh đề đều truy vết về dữ kiện của chart (không thêm nhận định ngoài data).
 */
export function buildTuSu(chart: Chart): TuSuSection[] {
  const nhatCan = chart.tuTru.nhat.can;
  const hanhCan = canNguHanh(nhatCan);
  const chi4 = [chart.tuTru.nien.chi, chart.tuTru.nguyet.chi, chart.tuTru.nhat.chi, chart.tuTru.thoi.chi];
  const dem = demThapThan(chart);
  const noiBat = thapThanNoiBat(dem);
  const matDo = matDoNguHanh(
    [chart.tuTru.nien.can, chart.tuTru.nguyet.can, chart.tuTru.nhat.can, chart.tuTru.thoi.can],
    chi4
  );
  const hanhManh = Object.entries(matDo).sort((a, b) => b[1] - a[1]);
  const cacToHop = phatHienToHop(chart);
  const verd = chart.thanCuongNhuoc.verdict;
  const hanhDung = chart.dungThan.dungThan;

  const tuSu: TuSuSection[] = [];

  // 1. Khái quát bản chất
  const soViTri = tongViTri(chart);
  tuSu.push({
    tieuDe: 'Bạn là ai — khái quát bản chất',
    noiDung: `Lá số của bạn có nhật can ${nhatCan} — trong Tử Bình, đây là "bạn" thực sự của lá số, ví như mặt trời của cả hệ. ${Y_NGHIA_NHAT_CAN[nhatCan]} Lá số của bạn nghiêng về hành ${hanhManh[0][0]} (dày nhất) và mỏng hành ${hanhManh[4][0]} (ít nhất) — đại khái điều bạn làm dễ tỏa ra ở phương diện ${hanhManh[0][0]}, còn mảng ${hanhManh[4][0]} cần chủ động bồi đắp mới đủ. Điều nổi bật nhất trong cách tổ chức lá số của bạn là chủ đề ${noiBat[0].ten} (xuất hiện ${noiBat[0].so}/${soViTri} vị trí)${
      noiBat[1] && noiBat[1].so === noiBat[0].so ? ` cùng ${noiBat[1].ten} (cũng ${noiBat[1].so} lần)` : ''
    } — nghĩa là ${Y_NGHIA_THAP_THAN[noiBat[0].ten].split('—')[0].trim().toLowerCase()} là mảng đậm nhất trong đời bạn.`,
  });

  // 2. Công việc & sự nghiệp
  const quan = ['Chính Quan', 'Thất Sát'];
  const an = ['Chính Ấn', 'Thiên Ấn'];
  const thuong = ['Thương Quan', 'Thực Thần'];
  const coQuan = quan.reduce((s, t) => s + (dem[t]?.tong ?? 0), 0);
  const coAn = an.reduce((s, t) => s + (dem[t]?.tong ?? 0), 0);
  const coThuong = thuong.reduce((s, t) => s + (dem[t]?.tong ?? 0), 0);
  const yNghiaNhieuNhat = noiBat[0].ten;
  tuSu.push({
    tieuDe: 'Việc làm và sự nghiệp',
    noiDung: `Sự nghiệp trong Tử Bình thường nhìn vào nhóm tinh: quyền lực (Chính Quan, Thất Sát), học vấn (Chính Ấn, Thiên Ấn) và tài năng (Thương Quan, Thực Thần). Lá số của bạn có nhóm quyền ${coQuan} vị, nhóm ấn ${coAn} vị, nhóm tài năng ${coThuong} vị. ${
      coQuan >= coAn && coQuan >= coThuong
        ? 'Trọng tâm nghiêng về quyền và trách nhiệm: bạn phù hợp vai trò quản, chịu áp lực tốt hơn mặt bằng chung, con đường chức tước chính thống sẽ phản hồi rõ với nỗ lực của bạn.'
        : coAn >= coThuong
          ? 'Trọng tâm nghiêng về Ấn tinh: học hành, văn bằng, người dẫn dắt đóng vai trò lớn trong sự nghiệp của bạn; con đường chuyên môn — học sâu làm sâu — hợp hơn nhảy việc theo trend.'
          : 'Trọng tâm nghiêng về tài năng biểu đạt: bạn tạo giá trị bằng chính sản phẩm/bài luận/điều mình làm ra, nhảy việc hoặc đa nhiệm ít gây tổn hại như với người khác, miễn là công việc cho bạn nói lên tiếng.'
    } Chủ đề nổi bật ${yNghiaNhieuNhat} — ${Y_NGHIA_THAP_THAN[yNghiaNhieuNhat].split('—')[1].trim()}.${
      verd === 'nhuoc'
        ? ` Nhật can ${nhatCan} ở thế nhược nên đừng ôm quyền quá sớm — đi với người có Ấn (mentor, hệ thống) sẽ đỡ sức hơn một mình gánh.`
        : verd === 'cuong'
          ? ` Nhật can ${nhatCan} đủ lực tự chủ — bạn gánh được vai lớn, điều cần cân nhắc là đừng quá mạnh tay với người cùng team.`
          : ''
    }`,
  });

  // 3. Tài lộc
  const chinhTai = dem['Chính Tài']?.tong ?? 0;
  const thienTai = dem['Thiên Tài']?.tong ?? 0;
  const tyKiepTong = (dem['Tỷ Kiên']?.tong ?? 0) + (dem['Kiếp Tài']?.tong ?? 0);
  tuSu.push({
    tieuDe: 'Tài lộc',
    noiDung: `Tài tinh của bạn: Chính Tài (lương, thu nhập bền) ${chinhTai} vị, Thiên Tài (cơ hội, buôn bán) ${thienTai} vị. ${
      chinhTai > thienTai
        ? 'Đường tiền của bạn an nhất ở thu nhập đều và tích lũy dài hạn; đầu tư lướt sóng không phải thế mạnh.'
        : thienTai > chinhTai
          ? 'Bạn có nhạy cảm cơ hội: thu nhập dễ đến từ nhiều nguồn, việc chính + việc tay trái hợp với bạn hơn một chiếc lương duy nhất; điều cần rèn là dừng đúng lúc và ghi chép sổ sách.'
          : 'Hai nguồn tài cân bằng — bạn vừa giữ được lương ổn định vừa nắm được cơ hội lẻ, miễn là có kỷ luật ghi chép.'
    }${
      tyKiepTong >= 3
        ? ` Tỷ-kiếp khá đông (${tyKiepTong} vị) — cổ thư nhắc chuyện "anh em tranh tài": khoản tiền chung, góp vốn, cho mượn cần văn bản rõ ràng ngay từ đầu.`
        : ' Tỷ-kiếp không dày nên tiền bạc ít vướng câu chuyện chia xẻ với người cùng vai vế.'
    }`,
  });

  // 4. Gia đạo & các mối quan hệ
  const nhatChi = chart.tuTru.nhat.chi;
  tuSu.push({
    tieuDe: 'Gia đạo và các mối quan hệ',
    noiDung: `Nhật chi (chi dưới ngày sinh) là "ngôi nhà" của bạn và cũng là vị trí nói về mối duyên chính. Chi của bạn là ${nhatChi}: ${Y_NGHIA_DIA_CHI[nhatChi].split('—')[1].trim()} Tàng can trong ${nhatChi} mang ${chart.tuTru.nhat.thapThanTangCan.join(', ')} — khuôn mặt thật của đời sống hai người thuộc về những chủ đề đó. Trụ thời (chỗ con cháu, hậu vận) có ${chart.tuTru.thoi.thapThan} — ${Y_NGHIA_THAP_THAN[chart.tuTru.thoi.thapThan].split('—')[0].trim()}, gợi ý rằng những gì bạn gieo về sau sẽ liên quan mảng này. ${
      chart.vanMay.huongDaiVan === 'thuận'
        ? 'Đại vận đi thuận: các mối quan hệ và môi trường của bạn thường chuyển mình theo chiều đang mở, ít bị đảo ngược bất ngờ.'
        : 'Đại vận đi nghịch: các mối quan hệ và môi trường dễ có những vòng quay ngược chiều — không xấu, nhưng cần chuẩn bị tinh thần cho việc đổi bài nhiều lần.'
    }`,
  });

  // 5. Tổ hợp đáng chú ý (nếu có)
  if (cacToHop.length > 0) {
    tuSu.push({
      tieuDe: 'Những tổ hợp cổ thư nhắc đến trong lá số của bạn',
      noiDung: cacToHop.map((t) => `「${t.ten}」— ${t.vanBan}`).join('\n\n'),
    });
  }

  // 6. Vận trình & lời nhắc
  const namHienTai = new Date().getFullYear();
  const vanChua = chart.vanMay.daiVan.find((dv) => namHienTai >= dv.startYear && namHienTai <= dv.endYear);
  const vanGanDung =
    chart.vanMay.daiVan.find((dv) => canNguHanh(dv.canChi.split(' ')[0]) === hanhDung) ??
    chart.vanMay.daiVan.find((dv) => hanhSinhRa(canNguHanh(dv.canChi.split(' ')[0])) === hanhDung);
  tuSu.push({
    tieuDe: 'Vận trình và lời nhắc',
    noiDung: `Đại vận của bạn đi ${chart.vanMay.huongDaiVan}. Dụng thần của lá số là ${hanhDung} — nói đơn giản, những năm và môi trường mang màu sắc ${hanhDung} sẽ "cho" bạn nhiều hơn; ngược lại, giai đoạn mang hành khắc ${hanhDung} là lúc nên đi chậm, củng cố thay vì mở rộng.${
      vanGanDung ? ` Vận ${vanGanDung.canChi} (${vanGanDung.startAge}–${vanGanDung.endAge} tuổi) mang màu sắc gần dụng thần nhất — đây là chặng đáng kỳ vọng nhất nếu bạn chuẩn bị từ sớm.` : ''
    } Hiện tại (năm ${namHienTai}) bạn đang${vanChua ? ` trong vận ${vanChua.canChi} (${vanChua.startAge}–${vanChua.endAge} tuổi)` : ' ngoài phạm vi 8 vận đã tính'} — chi tiết từng năm xem phần chuyên sâu bên dưới. Lời nhắc cuối, và cũng là lời nhắc quan trọng nhất: bản luận này suy từ dữ kiện và bảng quy tắc có nguồn — nó mô tả xu hướng chứ không phải lời tiên đoán chắc nịch; hãy dùng nó như bản đồ địa hình, còn bước đi vẫn là của bạn.`,
  });

  return tuSu;
}
