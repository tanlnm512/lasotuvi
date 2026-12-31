import { createServer, type IncomingMessage, type ServerResponse } from 'node:http';
import {
  lapLaSo,
  buildBaoCaoNam,
  buildLuanGiaiVanNam,
  buildLuanGiaiTuVi,
  buildBaiLuanTuVi,
  buildLaSoTuVi,
  buildLaSoPhiTinh,
  buildChart,
  buildLuanVanThang,
  phongThuyNam,
  phongThuyNamCaNhan,
  luuNienTuVi,
  luanLuuThangTuVi,
  luanHanThamKhao,
  luuNhatLuuThoi,
  thangLuuCuaNgay,
  LUU_NHAT_LUU_THOI,
  CAC_LOAI_LA_SO,
  LoaiLaSoChuaHoTroError,
  QUE_64,
  TEN_TRUYEN_DOC_LAP,
  NGUON_KINH_DICH,
  tuLieuQue,
  truyenDocLap,
  type IdTruyenDocLap,
  type LaSoInput,
  type Chart,
  type TuyChinhTuVi,
} from '@tu-binh/engine';

const PORT = Number(process.env.PORT ?? 8787);

/** Đường dẫn không gồm query string vd "/api/kinh-dich/que?so=1" → "/api/kinh-dich/que" */
const duongDan = (url?: string): string => (url ?? '').split('?')[0] ?? '';
const thamSo = (url?: string): URLSearchParams => new URL(url ?? '/', 'http://localhost').searchParams;

function sendJson(res: ServerResponse, status: number, data: unknown): void {
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' });
  res.end(JSON.stringify(data, null, 2));
}

function readBody(req: IncomingMessage): Promise<string> {
  return new Promise((resolve, reject) => {
    let body = '';
    req.on('data', (c) => (body += c));
    req.on('end', () => resolve(body));
    req.on('error', reject);
  });
}

/** Năm âm lịch (HOA GIÁP) của người sinh — đọc từ ngày âm "d/m/yyyy" mà engine ghi trong chart
 *  (Chart không có trường năm âm riêng; mệnh quẻ/phong thủy cá nhân cần năm ÂM LỊCH vì ranh giới Hoa Giáp khác năm dương) */
function namAmSinh(chart: Chart): number {
  const nam = /\/(\d{4})/.exec(chart.input.ngayAm)?.[1];
  if (!nam) throw new Error(`Không đọc được năm âm lịch từ ngày âm "${chart.input.ngayAm}"`);
  return Number(nam);
}

/** Cổng kiểm input Tử Bình ở mọi route nhận LaSoInput — đúng miền giá trị CLI chặn; sai miền (vd tz=99 dịch
 *  Date.UTC lệch −92h) → 400 với thông điệp rõ thay vì lá số SAI im lặng */
function kiemLaSoInput(input: LaSoInput): void {
  const { tz, hour, minute, date } = input ?? ({} as LaSoInput);
  if (!Number.isInteger(tz) || tz < -12 || tz > 14) throw new Error('input.tz phải là số nguyên từ -12 đến 14');
  if (!Number.isInteger(hour) || hour < 0 || hour > 23) throw new Error('input.hour phải là số nguyên từ 0 đến 23');
  if (!Number.isInteger(minute) || minute < 0 || minute > 59) throw new Error('input.minute phải là số nguyên từ 0 đến 59');
  const nam = date?.year;
  if (!Number.isInteger(nam) || nam < 1) throw new Error('input.date.year phải là số nguyên ≥ 1');
}

const server = createServer(async (req, res) => {
  // CORS mở cho web/mobile gọi ở máy local
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET,POST,OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
  if (req.method === 'OPTIONS') {
    res.writeHead(204);
    res.end();
    return;
  }

  if (req.method === 'GET' && req.url === '/health') {
    sendJson(res, 200, { ok: true, service: 'tu-binh-be' });
    return;
  }

  // Danh mục loại lá số — nguồn sự thật cho UI hiển thị selector
  if (req.method === 'GET' && req.url === '/api/la-so/loai') {
    sendJson(res, 200, CAC_LOAI_LA_SO);
    return;
  }

  // lá số; với loai 'tu-vi' nhận thêm input.tuyChinh (thangNhuan, trietLoKongVong…)
  if (req.method === 'POST' && req.url === '/api/chart') {
    try {
      const body = await readBody(req);
      const input = JSON.parse(body) as LaSoInput;
      kiemLaSoInput(input);
      const chart = lapLaSo(input);
      sendJson(res, 200, chart);
    } catch (e) {
      if (e instanceof LoaiLaSoChuaHoTroError) {
        sendJson(res, 501, { error: e.message, goiY: e.goiY, loai: e.loai });
      } else {
        sendJson(res, 400, { error: (e as Error).message });
      }
    }
    return;
  }

  if (req.method === 'POST' && req.url === '/api/bao-cao-nam') {
    try {
      const body = await readBody(req);
      const { input, nam } = JSON.parse(body) as { input: LaSoInput; nam: number };
      kiemLaSoInput(input);
      if (!Number.isInteger(nam) || nam < 1900 || nam > 2100) throw new Error('nam phải là số nguyên từ 1900 đến 2100');
      const chart = lapLaSo({ ...input, loai: 'tu-binh' }) as Chart;
      const baoCao = buildBaoCaoNam(chart, nam);
      sendJson(res, 200, { chart, baoCao });
    } catch (e) {
      sendJson(res, 400, { error: (e as Error).message });
    }
    return;
  }

  // Luận giải đại vận & lưu niên — luôn tính trên lá số Tử Bình (body: ChartInput JSON)
  if (req.method === 'POST' && req.url === '/api/van-nam') {
    try {
      const body = await readBody(req);
      const input = JSON.parse(body) as LaSoInput;
      kiemLaSoInput(input);
      const chart = lapLaSo({ ...input, loai: 'tu-binh' }) as Chart;
      sendJson(res, 200, { vanNam: buildLuanGiaiVanNam(chart) });
    } catch (e) {
      sendJson(res, 400, { error: (e as Error).message });
    }
    return;
  }

  // Luận vận tháng của năm xem — 12 tháng theo 12 tiết trên lá số Tử Bình (đợt 10; body: { input: ChartInput, nam })
  if (req.method === 'POST' && req.url === '/api/van-thang') {
    try {
      const body = await readBody(req);
      const { input, nam } = JSON.parse(body) as { input: LaSoInput; nam: number };
      kiemLaSoInput(input);
      if (!Number.isInteger(nam) || nam < 1900 || nam > 2100) throw new Error('nam phải là số nguyên từ 1900 đến 2100');
      const chart = buildChart(input);
      sendJson(res, 200, { vanThang: buildLuanVanThang(chart, nam) });
    } catch (e) {
      sendJson(res, 400, { error: (e as Error).message });
    }
    return;
  }

  // Hướng phong thủy năm (年神方位 — năm HOA GIÁP/âm lịch): bản chung; có input → thêm bản CÁ NHÂN (đợt 10)
  if (req.method === 'POST' && req.url === '/api/phong-thuy-nam') {
    try {
      const body = await readBody(req);
      const { nam, input } = JSON.parse(body) as { nam: number; input?: LaSoInput };
      if (!Number.isInteger(nam) || nam < 1900 || nam > 2100) throw new Error('nam phải là số nguyên từ 1900 đến 2100');
      if (input !== undefined) kiemLaSoInput(input);
      if (input === undefined) {
        sendJson(res, 200, { phongThuy: phongThuyNam(nam) });
        return;
      }
      // cá nhân cần GIỚI TÍNH nam/nữ của người sinh (mệnh quẻ theo công thức nam/nữ khác nhau)
      if (input.gender !== 'nam' && input.gender !== 'nu') {
        sendJson(res, 501, { error: 'input.gender chỉ nhận "nam"/"nu" — giá trị khác chưa được hỗ trợ ở endpoint này' });
        return;
      }
      const chart = buildChart(input);
      sendJson(res, 200, { phongThuy: phongThuyNamCaNhan(nam, namAmSinh(chart), input.gender === 'nam') });
    } catch (e) {
      sendJson(res, 400, { error: (e as Error).message });
    }
    return;
  }

  // Lưu niên Tử Vi: 12 cung lưu niên + vòng Thái Tuế, vòng Tướng Tinh của năm xem; kèm luận lưu tháng (đợt 10)
  if (req.method === 'POST' && req.url === '/api/tu-vi/luu-nien') {
    try {
      const body = await readBody(req);
      // them: { ngayAm 1..30, thangAm 1..12, nhuan? (ngày thuộc tháng nhuận của năm xem), gio? 0..23 } → lưu nhật / lưu thời (流日/流时) của ngày giờ đó
      const { input, nam, tuyChinh, them } = JSON.parse(body) as { input: LaSoInput; nam: number; tuyChinh?: TuyChinhTuVi; them?: { ngayAm: number; thangAm: number; nhuan?: boolean; gio?: number } };
      kiemLaSoInput(input);
      const lsv = buildLaSoTuVi(input, tuyChinh);
      const luuNien = luuNienTuVi(lsv, nam, tuyChinh); // tuyChinh.luuThang: cách tính lưu tháng
      // đợt 10 — luận 12 lưu tháng (cùng cách tính tuyChinh.luuThang); năm xem trước năm sinh không đủ 12 tháng → bỏ khóa, đúng hành vi cũ
      let luuThangLuan: ReturnType<typeof luanLuuThangTuVi> | undefined;
      try {
        luuThangLuan = luanLuuThangTuVi(lsv, nam, tuyChinh);
      } catch {
        luuThangLuan = undefined;
      }
      let luuNgay: { ngayAm: number; thangAm: number; nhuan?: boolean; thangHieuDung?: number; gio?: number; chiLuuThang: string; luuNhat: string; luuThoi?: string; cachTinh: string } | undefined;
      if (them) {
        const { ngayAm, thangAm, nhuan, gio } = them;
        if (typeof ngayAm !== 'number' || typeof thangAm !== 'number') throw new Error('them cần ngayAm (1..30) và thangAm (1..12)');
        if (gio !== undefined && (!Number.isInteger(gio) || gio < 0 || gio > 23)) throw new Error('them.gio phải là số nguyên từ 0 đến 23');
        const thangHieuDung = thangLuuCuaNgay(nam, thangAm, ngayAm, nhuan === true); // tháng nhuận của năm xem chia đôi từ ngày 16
        const thangXem = luuNien.luuThang[thangHieuDung - 1];
        if (!thangXem) throw new Error(`Không tính được lưu tháng ${thangAm} của năm ${nam} (năm xem trước năm sinh nên chưa có tiểu hạn)`);
        const kq = luuNhatLuuThoi(thangXem.chi, ngayAm, gio === undefined ? 0 : Math.floor((gio + 1) / 2) % 12);
        luuNgay = {
          ngayAm, thangAm, ...(nhuan === true ? { nhuan: true, thangHieuDung } : {}), gio, chiLuuThang: thangXem.chi, luuNhat: kq.luuNhat,
          ...(gio === undefined ? { cachTinh: LUU_NHAT_LUU_THOI.luuNhat.cachTinh } : { luuThoi: kq.luuThoi, cachTinh: kq.cachTinh }),
        };
      }
      sendJson(res, 200, { luuNien, ...(luuThangLuan ? { luuThangLuan } : {}), luanHanThamKhao: luanHanThamKhao(), ...(luuNgay ? { luuNgay } : {}) }); // đợt 11 — luận hạn 《全書》卷三 (tham khảo)
    } catch (e) {
      sendJson(res, 400, { error: (e as Error).message });
    }
    return;
  }

  // Lá số 十八飛星 (Thập Bát Phi Tinh) của 《紫微斗數》續道藏本 — cùng input Tử Vi
  if (req.method === 'POST' && req.url === '/api/tu-vi/phi-tinh') {
    try {
      const body = await readBody(req);
      const { input, tuyChinh } = JSON.parse(body) as { input: LaSoInput; tuyChinh?: TuyChinhTuVi };
      kiemLaSoInput(input);
      sendJson(res, 200, { phiTinh: buildLaSoPhiTinh(buildLaSoTuVi(input, tuyChinh)) });
    } catch (e) {
      sendJson(res, 400, { error: (e as Error).message });
    }
    return;
  }

  // Luận giải Tử Vi Đẩu Số theo 《紫微斗數全書》: đối chiếu tên sao, Mệnh, 12 cung, đại hạn, lưu niên
  if (req.method === 'POST' && req.url === '/api/tu-vi/luan-giai') {
    try {
      const body = await readBody(req);
      // body: { input: LaSoInput (trường `loai` nếu gửi kèm sẽ bị bỏ qua — endpoint này luôn lập lá Tử Vi), tuyChinh?: TuyChinhTuVi, nam?: number (lưu niên; thiếu → năm hiện tại) }
      const { input, tuyChinh, nam } = JSON.parse(body) as { input: LaSoInput; tuyChinh?: TuyChinhTuVi; nam?: number };
      kiemLaSoInput(input);
      const lsv = buildLaSoTuVi(input, tuyChinh);
      const cacNam = nam ? [nam] : [new Date().getFullYear()]; // không truyền nam → luận năm hiện tại
      sendJson(res, 200, { luanGiaiTuVi: buildLuanGiaiTuVi(lsv, cacNam) });
    } catch (e) {
      sendJson(res, 400, { error: (e as Error).message });
    }
    return;
  }

  // Bài luận Tử Vi (đợt 15): máy chọn + xếp các câu cổ thư CÓ SẢN của luận giải — không sinh câu mới
  if (req.method === 'POST' && req.url === '/api/tu-vi/bai-luan') {
    try {
      const body = await readBody(req);
      // body: { input: LaSoInput (trường `loai` nếu gửi kèm sẽ bị bỏ qua — endpoint này luôn lập lá Tử Vi), tuyChinh?: TuyChinhTuVi, tuNam?: number (năm ĐẦU cửa sổ lưu niên; thiếu → năm hiện tại), soNam?: number (số năm lưu niên 1–120; thiếu → 12; đợt 15c — web xin 49 kiểu cochoc) }
      const { input, tuyChinh, tuNam, soNam } = JSON.parse(body) as { input: LaSoInput; tuyChinh?: TuyChinhTuVi; tuNam?: number; soNam?: number };
      kiemLaSoInput(input);
      if (tuNam !== undefined && (!Number.isInteger(tuNam) || tuNam < 1900 || tuNam > 2100)) throw new Error('tuNam phải là số nguyên từ 1900 đến 2100');
      if (soNam !== undefined && (!Number.isInteger(soNam) || soNam < 1 || soNam > 120)) throw new Error('soNam phải là số nguyên từ 1 đến 120');
      const soNamDung = soNam ?? 12;
      const lsv = buildLaSoTuVi(input, tuyChinh);
      const namDau = tuNam ?? new Date().getFullYear();
      const cacNam = [...Array(soNamDung)].map((_, i) => namDau + i); // pool lưu niên đủ số năm liên tiếp — hợp đồng của buildBaiLuanTuVi
      sendJson(res, 200, { baiLuan: buildBaiLuanTuVi(lsv, buildLuanGiaiTuVi(lsv, cacNam), { luuNienToiDa: soNamDung }) });
    } catch (e) {
      sendJson(res, 400, { error: (e as Error).message });
    }
    return;
  }

  // Kinh Dịch: danh mục 64 quẻ + 5 truyện độc lập (cho bộ chọn của trang tra cứu)
  if (req.method === 'GET' && duongDan(req.url) === '/api/kinh-dich/danh-muc') {
    sendJson(res, 200, {
      que: QUE_64,
      truyen: (Object.keys(TEN_TRUYEN_DOC_LAP) as IdTruyenDocLap[]).map((id) => ({ id, ten: TEN_TRUYEN_DOC_LAP[id] })),
      nguonTrang: NGUON_KINH_DICH,
    });
    return;
  }

  // Tư liệu một quẻ: quẻ từ, đại tượng, hào từ + tiểu tượng, thoán truyện, văn ngôn (quẻ 1, 2)
  if (req.method === 'GET' && duongDan(req.url) === '/api/kinh-dich/que') {
    const so = Number(thamSo(req.url).get('so'));
    if (!Number.isInteger(so) || so < 1 || so > 64) {
      sendJson(res, 400, { error: 'Tham số "so" phải là số nguyên từ 1 đến 64' });
      return;
    }
    try {
      sendJson(res, 200, tuLieuQue(so));
    } catch (e) {
      sendJson(res, 400, { error: (e as Error).message });
    }
    return;
  }

  // Một truyện độc lập của Thập Dực: Hệ Từ thượng/hạ, Tự Quái, Thuyết Quái, Tạp Quái
  if (req.method === 'GET' && duongDan(req.url) === '/api/kinh-dich/truyen') {
    const id = thamSo(req.url).get('id') ?? '';
    if (!Object.prototype.hasOwnProperty.call(TEN_TRUYEN_DOC_LAP, id)) {
      sendJson(res, 400, { error: `Tham số "id" phải là một trong: ${Object.keys(TEN_TRUYEN_DOC_LAP).join(', ')}` });
      return;
    }
    sendJson(res, 200, { id, ten: TEN_TRUYEN_DOC_LAP[id as IdTruyenDocLap], chuong: truyenDocLap(id as IdTruyenDocLap) });
    return;
  }

  sendJson(res, 404, {
    error:
      'Không tìm thấy endpoint. Dùng GET /health, GET /api/la-so/loai, GET /api/kinh-dich/danh-muc, GET /api/kinh-dich/que?so=N, GET /api/kinh-dich/truyen?id=…, ' +
      'POST /api/chart, POST /api/bao-cao-nam, POST /api/tu-vi/luu-nien, POST /api/tu-vi/luan-giai, POST /api/tu-vi/bai-luan, POST /api/tu-vi/phi-tinh, POST /api/van-nam, POST /api/van-thang hoặc POST /api/phong-thuy-nam.',
  });
});

server.listen(PORT, () => {
  console.log(`Tu Binh BE đang chạy tại http://localhost:${PORT}`);
  console.log('  GET  /health · /api/la-so/loai · /api/kinh-dich/danh-muc · /api/kinh-dich/que?so=N · /api/kinh-dich/truyen?id=…');
  console.log('  POST /api/chart, POST /api/van-nam, POST /api/van-thang, POST /api/phong-thuy-nam  (body: ChartInput JSON của @tu-binh/engine)');
  console.log('  POST /api/bao-cao-nam · POST /api/tu-vi/luu-nien · POST /api/tu-vi/luan-giai · POST /api/tu-vi/bai-luan · POST /api/tu-vi/phi-tinh');
});
