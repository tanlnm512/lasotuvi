# HANDBOOK — Kiến trúc & dữ liệu dự án Tu Bình

> **Đọc file này để HIỂU hệ thống** (có gì, ở đâu, vì sao vậy). Muốn biết **làm việc thế nào** thì đọc `PLAYBOOK.md`.
> Người mới (hoặc một phiên làm việc mới) chỉ cần hai file này + `SOURCES.md` khi cần nguồn; không phải đọc lại code.
> Chốt ngày 28/12/2026 (sau đợt 7). Con số đếm (test, file, kích thước) là của thời điểm đó — cách đếm lại ghi ở từng mục.
> Tài liệu này có thể lỗi thời. Sau khi đổi code/data chạy `python3 -I packages/engine/scripts/kiem-tai-lieu.py` — kiểm mọi đường dẫn, cờ lệnh, route, tên hàm ghi ở đây còn tồn tại (Phụ lục B).
> Tính đến 28/12/2026: engine ≈ 8.450 dòng TS (40 file), 46 file data JSON (26 + 14 + 6), 27 file test / 484 test, 24 script Python + 4 script TS.

---

## 0. Nguyên tắc bất di bất dịch (vi phạm một điều là sai, kể cả khi test xanh)

1. **Mọi bảng tra / quy tắc / câu luận phải trỏ về một nguồn văn bản.** Không giá trị nào tự chế, không "theo trí nhớ của mô hình".
   Mỗi file trong `packages/engine/data/**/*.json` phải có trường `source` chứa URL (test `rules-source.test.ts` khóa điều này).
2. **Chuỗi cổ thư phải được CẮT BẰNG CHƯƠNG TRÌNH** từ bản thảo đã tải trong `docs/tham-khao/raw/` (có revid + sha256). Không gõ tay chữ Hán.
3. **Data JSON của engine không bao giờ sửa tay** — luôn sinh lại bằng script generator. Muốn đổi giá trị thì sửa ở đúng một nơi:
   file nghiên cứu (`docs/tham-khao/*.json`) hoặc generator, rồi chạy lại script.
4. **Phương pháp có tham số/trường phái phải dán nhãn** `METHOD-HEURISTIC` (trường `methodFlag` hoặc `loai: 'heuristic'`), câu văn phải chứa chữ "heuristic".
5. **Thuật ngữ do user chốt: 吉 → "cát", 凶 → "hung"**, không dùng "tốt/xấu" (có test khóa). Bản dịch cổ thư luôn là **"dịch tham khảo"**, không phải bản dịch xuất bản.
6. **Engine không tự viết lời luận.** Với luận giải (đợt 5–7), engine chỉ tra đúng đoạn cổ thư cho đúng sao/cung/năm rồi điền tên vào mẫu chủ đề; khi sách không cho định nghĩa kiểm được thì **không dò và ghi lý do**, không suy diễn.
7. **Bốn lớp kiểm phải xanh trước khi coi là xong**: `npm run typecheck` (0 lỗi) · `npx vitest run --root packages/engine` (484/484) · `npm run verify` (16/16) · `python3 -I packages/engine/scripts/ra-soat-nguon.py` (LỖI 0).
8. **Mobile tạm hoãn** theo lệnh của user (`apps/mobile/` chỉ là placeholder) — không tự khởi động.
9. Chia việc: phần khối lượng lớn (dịch, code theo hợp đồng) giao cho sub-agent **GLM-5.3-Flash** (`flash-worker` / `flash-analyst`), **phiên chính (GLM-5.4) phải tự kiểm lại** trước khi báo xong (cách kiểm: `PLAYBOOK.md` P9).

---

## 1. Bản đồ hệ thống

### 1.1 Ba tầng và luồng dữ liệu

```
docs/tham-khao/raw/            bản thảo đã tải (bằng chứng: .wiki.txt, .txt, .json) — revid + sha256
        │  generator cắt máy (packages/engine/scripts/*.py)
        ▼
docs/tham-khao/*.json          FILE NGHIÊN CỨU: trich (nguyên văn) + dich (bản dịch) + ghiChu  ← nơi sửa tay DUY NHẤT
        │  generator --sinh  (kiểm trích/số dòng/sha256 rồi ghi)
        ▼
packages/engine/data/**        DATA của engine (JSON, trường `source`)  ← KHÔNG BAO GIỜ sửa tay
        │  import tĩnh lúc load (src/tu-vi/data.ts kiểm cấu trúc)
        ▼
packages/engine/src            ENGINE thuần TS (hàm thuần, không I/O, không Date)
        ├── npx tsx packages/engine/src/cli/index.ts        CLI
        └── apps/be  (node:http :8787)  ──proxy /api──▶  apps/web (Vite + React :5173)
                                                        apps/mobile (placeholder, tạm hoãn)

Kiểm chứng song song: tests/*.test.ts · scripts/verify-vectors.ts · đối chiếu iztro 2.7.1 · scripts/ra-soat-nguon.py → docs/tham-khao/thong-ke-nguon.md
Tài liệu: AGENTS.md (quy tắc, đọc đầu tiên) · HANDBOOK.md (hiểu) · PLAYBOOK.md (làm) · SOURCES.md (nguồn) · README.md (lệnh + trạng thái)
```

Repo là **npm workspaces**; từ 28/12/2026 dùng git — remote `https://github.com/tanlnm512/lasotuvi.git`, nhánh `main`, không có lịch sử trước ngày khởi tạo. Gốc: `package.json` (scripts `test`, `verify`, `typecheck`, `cli`, `be`, `web`), `tsconfig.base.json` (ES2022, `strict`, `resolveJsonModule`), `node_modules`.
`packages/engine/package.json`: dependencies `lunar-typescript` (lịch/tiết khí), devDependencies `iztro` (CHỈ dùng trong test để đối chiếu, không import lúc chạy), `vitest`, `tsx`, `typescript`.

### 1.2 Engine Tử Bình — `packages/engine/src/`

| File | Dòng | Vai trò — hàm chính |
|---|---|---|
| `index.ts` | 1 | Barrel: `export * from './engine'` |
| `engine/index.ts` | 269 | `buildChart(input: ChartInput): Chart` — lập lá Tử Bình: tứ trụ (qua `lunar-typescript`), Mệnh cung, Thai tức/khí, Thân cung, vận may, tự sự, luận giải, thần sát, vượng tướng, đại vận; đồng thời là barrel xuất mọi thứ của engine |
| `engine/types.ts` | 396 | Mọi kiểu công khai: `ChartInput`, `Pillar`, `Chart`, `DaVanEntry`, `LuanGiaiDoan`, `DoanVanNam`, `LuanGiaiVanNam`, `DoanTuVi`, `LuanGiaiTuVi`, `LuanDot7TuVi`, `TrangThaiLuanTuVi`… |
| `engine/loai-la-so.ts` | 70 | `CAC_LOAI_LA_SO` (`tu-binh` \| `tu-vi`), `lapLaSo(input)` phân loại → trả `Chart` hoặc `LaSoTuVi` (BE dùng) |
| `engine/rules.ts` | 121 | Nạp các JSON bảng Tử Bình thành hằng: `CAN`, `CHI`, `TIET_KHI_RULES`, `BANG_TAM_HOP`, `BANG_LUC_HOP`, `BANG_LUC_XUNG`, `BANG_LUC_HAI`, `BANG_NGU_HOP_CAN`, `TUONG_TAC_CHI_RULES`, `Y_NGHIA_*`, `DAI_VAN_RULES`… |
| `engine/can-chi.ts` | 87 | `tangCanCuaChi`, `naAm`, `canNguHanh`, `canThang` (can của một cung theo khoảng cách THÁNG), `canIndex/chiIndex`, `canAmDuong`, `hanhSinhRa/hanhKhac` |
| `engine/thap-than.ts` · `truong-sinh.ts` · `menh-cung.ts` · `thai-tuc.ts` · `mui-gio.ts` | nhỏ | Thập thần, Trường sinh, Mệnh cung, Thai tức/Thai khí/Thân cung (`anThaiTuc`, `anThanCung`), chuẩn hóa múi giờ/giờ Tý muộn |
| `engine/than-cuong-nhuoc.ts` · `dung-than.ts` · `vuong-tuong.ts` | nhỏ | Thân cường/nhược (điểm), Dụng thần (METHOD-HEURISTIC), Vượng tướng hưu tù tử |
| `engine/luan-giai.ts` | 523 | Luận giải Tử Bình từ bảng ý nghĩa + tương tác: `buildLuanGiai(chart)`, `buildTuSu(chart)`, `demThapThan`, `phatHienToHop`, `tuongTacGiuaCacChi`, `tuongTacCacCan` |
| `engine/luan-giai-van-nam.ts` | 1488 | **Đợt 5** — máy thực thi 32 quy tắc luận đại vận/lưu niên (`buildLuanGiaiVanNam(chart)`, `VAN_NAM_LUAN`) |
| `engine/luan-giai-tu-vi.ts` | 689 | **Đợt 6** — tra 550 đoạn 《紫微斗數全書》 (`buildLuanGiaiTuVi(lsv, cacNam)`, `TU_VI_LUAN`); từ đợt 7 còn GHÉP thêm kết quả đợt 7 vào kết quả trả về |
| `engine/luan-giai-tu-vi-dot7.ts` | 868 | **Đợt 7** — phép đối chiếu 539 đoạn phần còn lại (`buildLuanDot7(lsv, cacNam)`), là bản port 1:1 của oracle Python |
| `than-sat.ts` | 396 | **Máy thực thi** bảng thần sát (không chứa giá trị): `anThanSat(chart)`, `tamHoi`, `cauGiaoViTri`, `nguyenThanViTri`, `thapAchDaiBaiDanh`, `thaiTueLuuNien` |
| `bao-cao-nam.ts` | 462 | `buildBaoCaoNam(chart, nam)` — 12 tháng, quẻ Mai Hoa (heuristic), vòng 12 Thái Tuế, `thoanHan` |
| `kinh-dich.ts` | 283 | `tuLieuQue(so)`, `queTheoSo`, `thoanTruyenCua`, `vanNgonCua`, `truyenDocLap`, hằng `BAT_QUAI`, `QUE_64`, `TEN_TRUYEN_DOC_LAP`, `NGUON_KINH_DICH` |

### 1.3 Engine Tử Vi — `packages/engine/src/tu-vi.ts` + `src/tu-vi/`

| File | Vai trò |
|---|---|
| `src/tu-vi.ts` (301 dòng) | `buildLaSoTuVi(input, tuyChinh)` — lập lá: Mệnh/Thân, ngũ hành cục, 14 chính tinh, phụ tinh, lục sát, tạp quỹ, 4 vòng 12 cung, tứ hóa, đại hạn; `laSoTuViTomTat`; `luuNienTuVi(lsv, nam, {luuThang})`; các hàm `anSao, chiMotSao, anDaiHan, huongDaiHan, thangHieuDung, laDuongNamAmNu, chiTuyVi, nguHanhCucCuaCung, luuVongTheoNam`; hằng `CAC_SAO_AN_SAO, DANH_MUC_SAO, CHE_DO_THANG_NHUAN(_CT/_MAC_DINH), LOAI_HOA_THEO_TEN, THU_TU_12_CUNG` |
| `src/tu-vi/data.ts` (594) | Nạp + KIỂM cấu trúc 12 file `data/tu-vi/*.json` một lần lúc load; lệch cấu trúc → ném lỗi ngay |
| `src/tu-vi/an-sao.ts` · `theo-*.ts` | `anSao(bc, tuyChinh)` đi theo bảng an sao; `theo-can-nam`, `theo-chi-nam`, `theo-cuc`, `theo-ngay`, `theo-gio`, `theo-thang`, `theo-am-duong`, `theo-sao-khac` = các cách an |
| `src/tu-vi/dai-han.ts` · `luu-nien.ts` · `vong.ts` · `dac-biet.ts` · `dung-chung.ts` · `thang-nhuan.ts` · `types.ts` | Đại hạn; lưu niên (tiểu hạn, lưu diệu, lưu tứ hóa, lưu đại hạn, Đấu quân, 12 lưu tháng, lưu ngày/giờ `luuNhatLuuThoi`, `thangLuuCuaNgay`); 4 vòng 12 cung; hàm đặc biệt (`tuanKhongCua`); dùng chung; tháng nhuận; kiểu `LaSoTuVi`, `CungTuVi`, `TuyChinhTuVi`, `LuuNienTuViKetQua` |

**Tùy chọn của người dùng** (`ChartInput.tuyChinh: TuyChinhTuVi`, đi qua BE/CLI/web): `thangNhuan` ∈ `theo-so-thang` (mặc định) \| `nua-thang` (= iztro fixLeap) \| `thang-sau` · `menhChuTheo` (Mệnh chủ theo chi năm hoặc chi cung Mệnh) · `trietLoKongVong` (bật 2 sao tùy chọn Triệt Lộ + Không Vong) · `luuThang` ∈ `dau-quan` (mặc định) \| `tieu-han-nguoc` \| `tieu-han-thuan` \| `tieu-han`.

### 1.4 Luận giải — ba lớp, cùng một triết lý "engine chỉ tra + điền tên"

| Lớp | Data | Engine | Nội dung |
|---|---|---|---|
| Đợt 5 — luận đại vận + lưu niên (Tử Bình) | `data/rules/van-nam-luan.json`: `quyUoc` (9), `theoTuoi`, `coThu` (73 đoạn: `ten, nguon, trich, dich`), `quyTac` (32: 26 `data` + 6 `heuristic`; mỗi quy tắc `id, nhom, ten, loai, tone, coThu, chuDe, params, khoa`) | `engine/luan-giai-van-nam.ts` | Quan hệ vận/năm ↔ tứ trụ gốc (xung, hợp, tam hội, tam hợp, lục hại, lục hình, thiên khắc, tam hội Kình Đà…), nhãn `tone`, đoạn dẫn cổ thư |
| Đợt 6 — luận giải Tử Vi | `data/tu-vi/luan-giai.json`: `quyUoc`, `nguon`, `anhXaSao` (39 khoá Hán → tên engine), `anhXaHoa`, `anhXaCung`, `anhXaChi`, `mauChuDe`, `doan` (550) | `engine/luan-giai-tu-vi.ts` | Văn Mệnh 35 sao (`M.van`), câu theo nhóm địa chi 95 (`M.chi`), "sao ở cung" 255 + 8 câu chung (`C`, `C.chung`), hỏi–đáp 57 (`H`), sao trong hạn / nam mệnh / nữ mệnh / Mệnh (`M.han` 33, `M.nam` 25, `M.nu` 22, `M.menh` 3, `M.menh_han` 1), bài hạn chung + kỵ + cách cát (`L`, `L.anSao`, `L.kyCat`); `quyUoc` 13 câu, `mauChuDe` 12 khoá |
| Đợt 7 — bổ sung Tử Vi | `data/tu-vi/luan-giai-dot7.json`: `quyUoc` (9), `nguon`, `anhXaSao/Hoa/Chi/Can`, `quaiChi`, `mauChuDe`, `khoiViet`, `khoiNeo`, `cachRule` (56), `doan` (539, mỗi đoạn có `phanTich`) | `engine/luan-giai-tu-vi-dot7.ts` | Mệnh theo chi, sao ở chi, lưu niên theo chi Thái Tuế, cách cục (31 dò + 25 không dò), câu 论诸星同垣 tự ghép, tham khảo |

Kết quả `buildLuanGiaiTuVi(lsv, cacNam)` (đợt 6 + 7 gộp): `quyUoc`, `doiChieuTenSao`, `cacCung[12]{…, doan[], doanDot7[]}`, `daiHan[12]`, `luanHanChung`, `luuNien[]{nam, canChi, tuoi, tenCung, chiCung, sao, doan, doanDot7}`, `luanNienChung`, `quyUocDot7`, `dot7{menhChi, cachCuc (63 = 31 cách + 7 thơ + 25 không dò), thamKhao (118 nam / 51 nữ), thamKhaoSao (31 mục)}`.
Mỗi đoạn là `DoanTuVi{id, nhom, chuDe, vanBan, trich, nguon, dong, dieuKien?, trangThai?}` — `vanBan` = bản dịch tham khảo, `trich` = nguyên văn, `dieuKien` = từng dòng đối chiếu cơ học, `trangThai` ∈ `khớp` \| `không khớp` \| `không dò` (chỉ đợt 7).

### 1.5 Data của engine — `packages/engine/data/`

Quy ước chung: khóa ngoài cùng luôn có `source` (+ `note`); các bảng "ý nghĩa/luận" có `methodFlag: "METHOD-HEURISTIC"`.

**`rules/` (Tử Bình, 26 file)**

| File | Khóa chính | Ai sinh / nguồn |
|---|---|---|
| `can-chi.json`, `thap-than.json`, `tang-can.json`, `na-am.json`, `truong-sinh.json`, `gio-chi.json`, `ngu-ho-don.json`, `tuong-tac-can.json`, `tuong-tac-chi.json`, `vuong-tuong-huu-tu-tu.json`, `tiet-khi.json`, `dai-van.json` | bảng tra tất định (can chi, thập thần, tàng can, nạp âm, trường sinh, giờ chi, ngũ hổ đôn, tương tác can/chi, vượng tướng, tiết khí, hướng đại vận) | 《淵海子平》《三命通會》 — xem `source` từng file |
| `nhat-can-y-nghia`, `thap-than-y-nghia`, `dia-chi-y-nghia`, `na-am-y-nghia`, `truong-sinh-y-nghia`, `vuong-tuong-y-nghia` (`.json`) | `yNghia` | Diễn giải tổng hợp — **METHOD-HEURISTIC** (đầu vào của `luan-giai.ts`, `buildTuSu`) |
| `than-cuong-nhuoc.json`, `dung-than.json` | `trongSo`, `cacNguong`, `khungQuyTac` | Trường phái Phù Dịch — METHOD-HEURISTIC |
| `to-hop-luan.json` | `cacToHop` | Tổ hợp kinh điển có điều kiện (《淵海子平》) |
| `menh-cung.json` | `congThuc`, `vanBan`, `viDu` | 《三命通會》卷二 論坐命宮 |
| `thai-tuc.json` | `hop`, `thaiTuc`, `thaiKhi`, `thanCung` | `scripts/bo-sung-thai-tuc.py` (Thai tức/khí: 《五行精紀》; Thân cung: nguồn web hiện đại, heuristic) |
| `than-sat.json` | `bo`, `thanSat`, `thaiTue`, `thongKe` | `scripts/sinh-than-sat.py` — GHÉP cổ thư × nguồn Việt; 88 sát + vòng 12 Thái Tuế; mỗi sát có `capDo` (6 mức), `khoQuyet`, `nguonGiaoTrinh`, `nguonIztro`, `bienThe` |
| `van-nam-luan.json` | xem §1.4 | `scripts/bo-sung-van-nam-luan.py` (đợt 5) |
| `bao-cao-nam.json` | `diem`, `nguong`, `quanHeChiDiem`, `lucNguHanh`, `phongDien` | Tham số báo cáo năm (tài liệu thuật toán của user) |

**`tu-vi/` (14 file)**: `tu-vi` (an Mệnh/Thân, cục, an Tử Vi) · `sao-theo-cuc` (14 chính tinh + `bangTraCuc`) · `sao-phu-tinh` (14 phụ tinh) · `sao-tap-quy` (tạp quỹ, gồm `Lưu Niên Văn Tinh`, 2 sao tùy chọn Triệt Lộ/Không Vong) · `sao-vong-12-cung` (4 vòng) · `tu-hoa` (tứ hóa theo can năm) · `dai-han-luu-nien` (đại hạn, lưu đại hạn) · `thang-nhuan` (3 chế độ) · `menh-than-chu` · `do-sang` (bảng 庙旺 của 《全書》) · `tieu-han-luu-dieu` (tiểu hạn, lưu diệu, lưu tinh Việt) · `dau-quan-luu-thang` (Đấu quân, lưu tháng, lưu ngày/giờ) · `luan-giai` (đợt 6) · `luan-giai-dot7` (đợt 7).
Mỗi mục sao trong các file `sao-*.json` đều có `khoQuyet` (khẩu quyết) + `nguonGiaoTrinh` và/hoặc `nguonIztro`; 124 sao mặc định + 2 sao tùy chọn. Nguồn: giáo trình Minh Tuệ (tuvisaigon.vn), cổ thư 《紫微斗數全書》《Toàn Tập》, đối chiếu `iztro` 2.7.1 (mã nguồn lưu ở `docs/tham-khao/raw/iztro/`).

**`kinh-dich/` (6 file)**: `bat-quai`, `que-64` (thứ tự Văn Vương + `daiY` nghĩa rút gọn), `que-tu` (quẻ từ + đại tượng), `hao-tu` (386 hào từ + tiểu tượng), `thap-duc` (Thập Dực: `nguonTrang`, `thoanTruyen`, `vanNgon`, `truyenDocLap`, `dibanThoanVanNgon`), `mai-hoa-map` (bảng mã quẻ Mai Hoa). Chữ Hán của `que-tu`, `hao-tu`, `thap-duc` do `scripts/lay-thap-duc.ts` sinh từ wikitext Wikisource — **không sửa tay**.

### 1.6 Scripts — `packages/engine/scripts/`

Python luôn chạy với `python3 -I`. Mọi script đều **idempotent** (chạy lại ra cùng kết quả) và **tự kiểm** trích dẫn trước khi ghi (không phải chuỗi con của bản thảo / sai số dòng / sai sha256 → thoát ≠ 0, không ghi).

| Script | Làm gì | Khi nào chạy |
|---|---|---|
| `sinh-than-sat.py` | Sinh `data/rules/than-sat.json` từ cổ thư × nguồn Việt (`docs/tham-khao/than-sat-co-thu.json`, `than-sat-vn-nghien-cuu.json`, các file nghiên cứu đợt 3/4) | Đổi nguồn thần sát |
| `bo-sung-tu-vi-dot2.py` · `-dot3.py` · `-dot4.py` | Nạp nguồn có đối chiếu cho data Tử Vi (Mệnh/Thân chủ, độ sáng, tiểu hạn, lưu diệu; Đấu quân/lưu tháng, Triệt Lộ/Không Vong, lưu tinh Việt, lưu đại hạn; Lưu Niên Văn Tinh, nguồn chữ Thiên Quan/Phúc/Trù) | Đổi nguồn Tử Vi an sao |
| `bo-sung-thai-tuc.py` | Sinh `data/rules/thai-tuc.json` (Thai tức, Thai khí, Thân cung) | Đổi nguồn Thai tức/Thân cung |
| `bo-sung-thang-nhuan-dot3.py` | Thêm chế độ tháng nhuận `thang-sau` + nguồn chữ cho 2 chế độ cũ | Đổi nguồn tháng nhuận |
| `bo-sung-van-nam-luan.py` | **Đợt 5**: cắt 75 đoạn cổ thư luận vận/năm, kiểm 110 câu luật → sinh `data/rules/van-nam-luan.json` | Đổi luận vận/năm |
| `bo-sung-tu-vi-luan.py` | **Đợt 6**: cắt 550 đoạn 《全書》; mặc định = cắt lại giữ bản dịch theo id, `--batch` = chia file dịch cho flash, `--sinh` = sinh `data/tu-vi/luan-giai.json` | Đổi luận Tử Vi đợt 6 |
| `bo-sung-tu-vi-luan-dot7.py` | **Đợt 7**: cắt 539 đoạn phần còn lại; `--batch [NHOM…]`, `--sinh [--tam-thoi]`; nạp parser + bảng cách | Đổi luận Tử Vi đợt 7 |
| `tu-vi-luan-dot7-phan-tich.py` | Parser đợt 7: tách câu luật thành khoá sao / can / chi / `token` cụm sao (trường `phanTich`) | Đổi cách hiểu câu luật |
| `tu-vi-luan-dot7-sinh.py` | Bảng cách cục (31 dò / 25 không dò) + mẫu chủ đề + quy ước → sinh data | Đổi cách cục |
| `tu-vi-luan-dot7-oracle.py` | **Bản tham chiếu Python** của phép đối chiếu đợt 7 (đặc tả cho bản TS). `oracle.py <la-so.json> --nam 2027,2028 [--out f] [--xem MỤC]` | Khi cần xem/dò phép đối chiếu |
| `tu-vi-luan-dot7-snapshot.py` | Ghi đáp án oracle của 8 lá mẫu vào `tests/fixtures/luan-giai-dot7/*.oracle.json` (kèm sha256 của data) | Sau khi đổi data hoặc oracle |
| `tu-vi-luan-kiem-tra/` | Bộ kiểm của đợt 6/7: gộp bản dịch flash (`tu-vi-luan-gop-dich*.py`), chuẩn hóa tên sao đầy đủ (`-day-du-ten-dot7.py`), bảng sửa tay (`-sua-dich-dot7.py`), kiểm 吉→cát/凶→hung (`tu-vi-kiem-cat-hung*.py`), quét tên viết tắt (`kiem-viet-tat-dot7.py`), tóm tắt yêu cầu dịch (`tom-tat-dich-dot7.md`) | Trong quy trình dịch (PLAYBOOK P1) |
| `lay-thap-duc.ts` | Lấy/đối chiếu chữ Hán Kinh Dịch từ Wikisource: không cờ = chỉ đối chiếu (lệch → thoát 2); `--lay` tải trang thiếu; `--dong-bo [--nhap-dich]` ghi chữ Hán / nạp bản dịch từ `docs/tham-khao/dich-thap-duc/output/`; `--xuat-nhap-dich` sinh đầu vào dịch | Đổi Kinh Dịch |
| `verify-vectors.ts` | Kiểm chứng độc lập tứ trụ (JDN + Độn, không dùng logic `lunar-typescript`) trên `tests/vectors.json` | `npm run verify` |
| `am-lich-vn.ts` · `kiem-tra-am-lich.ts` | Âm lịch Việt Nam (Hồ Ngọc Đức, mốc +7) làm bộ kiểm chéo cho phép đổi lịch; `kiem-tra-am-lich.ts [dd/mm/yyyy]` | Khi nghi lệch âm lịch |
| `kiem-tai-lieu.py` | **CHỈ ĐỌC**: kiểm mọi đường dẫn / cờ lệnh / `npm run` / route / tên hàm ghi trong `HANDBOOK.md`, `PLAYBOOK.md`, `AGENTS.md` còn tồn tại; tham chiếu chéo `P<n>`/`§n` trỏ mục có thật. Thoát ≠ 0 nếu có LỖI | Vào phiên mới; sau khi đổi code/data |
| `ra-soat-nguon.py` | Rà toàn bộ dẫn nguồn: so từng trích với bản thảo, số dòng, sha256, iztro, Kinh Dịch, URL (cache `docs/tham-khao/ra-soat-nguon-url.json`) → `docs/tham-khao/thong-ke-nguon.md`. Cờ `--kiem-url` (kiểm URL còn sống), `--khong-url`, `--khong-kinh-dich`. Thoát ≠ 0 nếu có LỖI | Trước khi báo xong bất kỳ việc nào đụng đến data |

Các mục kiểm của `ra-soat-nguon.py` (thứ tự trong file, cũng là thứ tự dòng trong bảng thống kê): A1 cổ thư thần sát · A2 cổ thư web · B nguồn Việt thần sát · C data thần sát · D Tử Vi khẩu quyết · E nghiên cứu các đợt · F iztro · G Kinh Dịch · H URL · H2 sha256 · **J luận vận/năm (đợt 5)** · **K luận Tử Vi (đợt 6)** · **K2 luận Tử Vi đợt 7**.

### 1.7 Tests — `packages/engine/tests/` (27 file, 484 test)

Chạy: `npx vitest run --root packages/engine [file…]` (toàn bộ ≈ 80 giây; chậm nhất là `tu-vi-dot3` ≈ 80 s và `tu-vi-dot2` ≈ 30 s vì đối chiếu iztro hàng nghìn lá). Vitest KHÔNG kiểm kiểu → luôn chạy thêm `npm run typecheck`.

| File | Test | Kiểm gì |
|---|---|---|
| `tu-tru` (23), `tang-can-na-am` (20), `thap-than` (27), `truong-sinh` (9), `dai-van` (10), `menh-cung` (5), `cuong-nhuoc` (4), `thai-tuc` (7), `loai-la-so` (5), `am-lich` (6) | 116 | Nền tảng Tử Bình (tứ trụ, tàng can, nạp âm, thập thần, đại vận, Mệnh cung, cường nhược, Thai tức/Thân cung, phân loại lá số, âm lịch) |
| `than-sat` (59) | 59 | Bảng thần sát: **khóa số lượng** (88 sát = 39 cát / 9 trung / 40 hung theo `capDo`), từng quy tắc, vòng Thái Tuế |
| `luan-giai` (26), `bao-cao-nam` (11), `kinh-dich` (30), `thap-duc` (12) | 79 | Luận giải + tự sự Tử Bình, báo cáo năm (quẻ Mai Hoa heuristic), Kinh Dịch (khóa cát/hung), Thập Dực |
| `rules-source` (34) | 34 | Mọi file data có `source` chứa URL, khoá hợp lệ |
| `luan-giai-van-nam.test` (12) · **`luan-giai-van-nam.kiem.test`** (16) | 28 | Đợt 5: test theo hợp đồng · test độc lập của phiên chính |
| `tu-vi` (16), `tu-vi-full` (33), `tu-vi-dot2` (18), `tu-vi-dot3` (16), `tu-vi-dot4` (4), `tu-vi-luu-dai-han` (7) | 94 | Tử Vi: an sao, **đối chiếu iztro 2.7.1** (352 + 304 lá tất định, seed 20261226; 10.944 ô lưu tháng), tháng nhuận, Triệt Lộ/Không Vong, lưu đại hạn; `tu-vi-full` còn khóa danh sách file data và số sao mặc định (124) |
| `luan-giai-tu-vi.test` (19) · **`.kiem.test`** (26) | 45 | Đợt 6 |
| **`luan-giai-tu-vi-dot7.kiem.test`** (29) | 29 | Đợt 7: bản TS **trùng khớp tuyệt đối** với đáp án oracle của 8 lá (kèm sha256 data), thứ tự key, tính chất độc lập, tích hợp `buildLuanGiaiTuVi` |

Quy ước đặt tên: `X.test.ts` = test theo hợp đồng/luận giải; **`X.kiem.test.ts` = test phiên chính viết ĐỘC LẬP** với bộ fixture riêng (`tests/vectors.json`, `tests/fixtures/`), không lấy kỳ vọng từ tác giả của đoạn code được kiểm.

### 1.8 BE · CLI · Web

**BE — `apps/be/src/index.ts`** (node:http, không framework, cổng `8787` hoặc `PORT`; CORS mở; helper `duongDan(url)` tách query, `thamSo(url)` lấy query, `sendJson`, `readBody`; lỗi → `{error}` với mã 400, loại lá số chưa hỗ trợ → 501).

| Method + đường dẫn | Body / Query | Trả về |
|---|---|---|
| `GET /health` | — | `{ok, service}` |
| `GET /api/la-so/loai` | — | `CAC_LOAI_LA_SO` (nguồn sự thật cho UI) |
| `POST /api/chart` | `{calendar, date{year,month,day,leap?}, hour, minute, gender, tz, loai?, tuyChinh?}` | `Chart` (Tử Bình) hoặc `LaSoTuVi` |
| `POST /api/bao-cao-nam` | `{input, nam}` | `{chart, baoCao}` |
| `POST /api/van-nam` | `{input}` (luôn Tử Bình) | `{vanNam}` — 8 đại vận + 80 năm |
| `POST /api/tu-vi/luu-nien` | `{input, nam, tuyChinh?, them?{ngayAm, thangAm, nhuan?, gio?}}` | `{luuNien, luuNgay?}` |
| `POST /api/tu-vi/luan-giai` | `{input, tuyChinh?, nam?}` (thiếu `nam` → năm hiện tại) | `{luanGiaiTuVi}` (≈ 640 KB kèm đợt 7) |
| `GET /api/kinh-dich/danh-muc` | — | `{que, truyen, nguonTrang}` |
| `GET /api/kinh-dich/que?so=N` | — | `tuLieuQue(so)` |
| `GET /api/kinh-dich/truyen?id=…` | — | `{id, ten, chuong}` |

BE chỉ là lớp bọc mỏng: mọi tính toán ở engine; **BE không tự nạp lại code** (không có watch) — sửa engine xong phải khởi động lại (PLAYBOOK P11).

**CLI — `npx tsx packages/engine/src/cli/index.ts`** (hoặc `npm run cli -- …`). Nhập: `--solar "YYYY-MM-DD HH:MM"` hoặc `--lunar "…" [--leap]`, `--gender nam|nu`, `--tz <số>` (mặc định 7). Ra: `--json` (JSON đẹp), mặc định in chữ.

| Cờ | Thêm gì | Khóa JSON tương ứng |
|---|---|---|
| (không cờ) · `--luan` | lá Tử Bình; `--luan` thêm luận giải + tự sự | gốc là chính `Chart` (`luanGiai`, `tuSu` nằm ở gốc) |
| `--van-nam [--van-nam-nam <năm>]` | luận đại vận + lưu niên | `{chart, vanNam}` |
| `--baocao <năm>` | khải luận năm | `{chart, baoCao}` |
| `--que <1-64>` · `--truyen <id>` | quẻ (cùng `tuLieuQue`), một truyện Thập Dực | `{que, queTu, haoTu, thoan, vanNgon}` · danh sách chương |
| `--tu-vi` | lá số Tử Vi đủ sao + đại hạn | `laSo` |
| `--thang-nhuan <kieu>` · `--triet-lo` | tùy chọn tháng nhuận, Triệt Lộ/Không Vong | trong `laSo` (gốc `{laSo, luuNien?, luuNgay?}`) |
| `--luu-nien <năm>` | lưu niên (12 cung lưu, 2 vòng, tiểu hạn, lưu đại hạn, lưu diệu, lưu tứ hóa, Đấu quân + 12 lưu tháng) | `luuNien` |
| `--luu-ngay <ngày/tháng âm> [--luu-gio <0-23>] [--luu-nhuan]` | lưu ngày / lưu giờ (cùng `--luu-nien`; thiếu giờ → chỉ lưu ngày) | `luuNgay` |
| `--luu-thang <kieu>` | cách tính lưu tháng | trong `luuNien` |
| `--luan-giai [--luan-giai-nam <năm>]` | luận giải Tử Vi (đợt 6 + 7; thiếu năm → năm hiện tại; tự bật `--tu-vi`) | `luanGiaiTuVi` (gốc `{laSo, luanGiaiTuVi}`) |

**Web — `apps/web/src/`** (Vite + React + TS; chỉ import *type* từ engine, mọi tính toán qua BE; dev server lắng nghe `[::1]:5173` → mở `http://localhost:5173`).
`App.tsx` giữ state: `the` (tab `la-so` | `kinh-dich`), `chart`, `danhMuc`, `baoCao`, `vanNam`, `luanGiaiTuVi` (+ cờ lỗi/đang tải). `api.ts` = 9 hàm gọi BE (`layDanhMucLaSo`, `layLaSo`, `layBaoCaoNam`, `layVanNam`, `layLuuNienTuVi`, `layLuanGiaiTuVi`, `layDanhMucKinhDich`, `layTuLieuQue`, `layTruyenDocLap`). Components: `InputForm` (biểu mẫu, chọn loại lá số) · `TuTru` · `ThanSat` (nhãn mức `capDo` ở `NHAN_CAP`) · `VanMay` · `TuSu` · `LuanGiai` · `VanNamView` · `BaoCaoNamView` · `TuViChart` (bảng 12 cung + tùy chọn + lưu niên) · `TuViLuanGiaiView` (luận giải đợt 6 + 7) · `KinhDichView`. CSS một file `styles.css` (tiền tố class: `vn-` chung, `tvl-` luận giải Tử Vi, `tv-` lá Tử Vi, `bc-` báo cáo năm).

## 2. Mô hình dữ liệu chính

```
ChartInput  { calendar: 'duong'|'am', date{year, month, day, leap?}, hour, minute, gender: 'nam'|'nu', tz }
LaSoInput   = ChartInput + { loai?: 'tu-binh'|'tu-vi', tuyChinh?: TuyChinhTuVi }      (BE / lapLaSo)

Chart (Tử Bình)  { loai:'tu-binh', input{…, ngayDuong, ngayAm},
                   tuTru{nien, nguyet, nhat, thoi},        Pillar = {tenTru, can, chi, tangCan[], naAm, naAmNguHanh, thapThan, thapThanTangCan[], truongSinh}
                   thaiNguyen, menhCung, thaiTuc, thaiKhi, thanCung,      (mỗi mục: can, chi, công thức, mức kiểm chứng)
                   vanMay{huongDaiVan, lyDo, daiVan[], luuNien[]}, thanCuongNhuoc{verdict, diem, chiTiet}, dungThan{verdict, dungThan, doCao, moTa},
                   tuSu[], luanGiai[], thanSat[], nhatCanTruongSinh (chi → tên), vuongTuong{mua, trangThai}, quyUoc{tyMuon, doTuoiDapVan, ranhGioiThang, thaiNguyen}, canhBao[] }

LaSoTuVi (Tử Vi) { loai:'tu-vi', input{…}, namCanChi, namAmSinh, amDuong, menhCung{chi, can}, thanCung{chi, can},
                   cuc{ten, so, tuNaAm},                            ten = "Mộc Tam" → ngũ hành = từ đầu
                   cung12[12]: CungTuVi{tenCung, chi, can, sao[], phuTinh[], cuThan, saoTatCa[], vong{truongSinh, bacSi, thaiTue, tuongTinh}, daiHan},
                                     saoTatCa[]: SaoTatCa{ten, tenHan?, nhom, hoa?, doSang?}   nhom ∈ 'chính tinh'|'phụ tinh'|'lục sát'|'tạp quỹ'|'lộc-quyền-khoa-kỵ'|'vòng-12-cung'
                   viTriSao, viTriSaoTatCa, phuTinhSao, quyUoc[], thangNhuan{thangAm, laThangNhuan, thangHieuDung, cheDo, cacCheDo}, quyUocThangNhuan,
                   menhChu, thanChu, huongDaiHan, tuHoa, daiHan[12]{chiSo, tenCung, chiCung, tuoiBatDau, tuoiKetThuc, namBatDau, namKetThuc} … }
LuuNienTuViKetQua { nam, namCanChi, chiNam, tuoiMu, luuMenhChi, cacCung[], thaiTue[], tuongTinh[], daiHan?, tieuHan?, luuDaiHan?, luuDieu[], luuTuHoa, dauQuan?, luuThang[12], luuTinhViet[] }
LuanGiaiVanNam    { quyUoc[], van[8]{chiSo, canChi, startAge, endAge, startYear, endYear, truong, nhan[], thanSatGap[], luanGiai[], cacNam[10]{nam, tuoi, canChi, truong, namVan[], namGoc[], thaiTue?, thanSatGap[], luanGiai[]}} }
                  mỗi đoạn: DoanVanNam{chuDe, vanBan, ruleId, loai: 'data'|'heuristic', tone, coThu[]} — `ruleId` trỏ về `quyTac[].id` của van-nam-luan.json
LuanGiaiTuVi      (xem §1.4)
```

Tên sao Tử Vi của engine là tiếng Việt đầy đủ ("Vũ Khúc", "Thiên Phủ", "Địa Không"…). 《全書》 gọi Địa Không là "天空" — bảng `anhXaSao` trong data luận giải đổi khoá Hán → tên engine ("天空" → ["Địa Không"], "魁钺" → ["Thiên Khôi","Thiên Việt"], "岁君"/"斗君" → [] vì không phải sao an trong lá).

## 3. Quy ước kỹ thuật

- **Hàm engine thuần**: không `Date`, không I/O, không biến toàn cục thay đổi — cùng đầu vào cho cùng kết quả. Ngoại lệ duy nhất: BE/CLI lấy năm hiện tại khi thiếu `nam`.
- **Data JSON import tĩnh** (`import x from '../../data/….json'`, `resolveJsonModule: true`). JSON lớn/cấu trúc không đều → cast một lần `as unknown as <Interface>` rồi dùng interface tự khai báo (ví dụ `TU_VI_LUAN`, `DOT7_DATA`, `D` trong `luan-giai-tu-vi-dot7.ts`).
- **TypeScript strict, không `any`**; mảng/đối tượng tuỳ chọn luôn xử lý `undefined` (BE cũ có thể thiếu trường mới). Thêm kiểu mới vào `engine/types.ts` (được `export *`) — web chỉ cần import type.
- **Đặt tên tiếng Việt có dấu** cho hàm/biến/trường dữ liệu (`buildLaSoTuVi`, `cung12`, `saoTatCa`); tên module/file không dấu, kebab-case. Comment tiếng Việt; mỗi file logic có doc-comment đầu file nêu rõ data đọc gì và vì sao.
- **Thiếu tham số/mẫu thì throw**, không bỏ lặng lẽ (hàm `dien`/`chuDeTuMau` ném lỗi khi mẫu chủ đề còn `{…}`).
- **Mẫu chủ đề** (`mauChuDe`) nằm trong data; engine chỉ điền `{tham số}`. Thêm tham số mới → thêm vào data + vào danh sách tham số hợp lệ của audit (mục K/K2 của `ra-soat-nguon.py`).
- **Id có tiền tố nhóm** để trace: `c_Phụ Mẫu_太阳` (đợt 6: `m_van_<sao>`, `m_chi_<sao>_<n>`, `m_han_<sao>`, `m_nam_<sao>`, `m_nu_<sao>`, `m_menh_<sao>`, `c_<Cung>_<sao>`, `c_<Cung>_chung_<n>`, `h_<tt>_<sao>_<n>`, `l_*`), đợt 7: `dd_<chi>` `sp_<chi>` `dc_NN` `dp_NN` `gc_ngu_hanh` `tk_cot_NN`/`tk_nu_NN` `tn_<chi>_<1..3>` `kc_<phu|quy|ban|tap>_NN` `cg_NN`(+`_t`) `ln_NN_k` `td_NN` `ty_<tenKhoi>_NN`.
- **File nghiên cứu** (`docs/tham-khao/*.json`) do người lập bảng điền tiếng Việt; chương trình chỉ kiểm, không tự sửa. Mỗi sửa tay để lại dấu vết: trường `dichGhiChu`/`ghiChu` ghi chuỗi cũ → mới và lý do (script `tu-vi-luan-sua-dich*.py` làm việc này có assert).
- **Sửa chuỗi quy ước hiển thị** (ví dụ cách mô tả một phép đối chiếu) thì sửa trong generator rồi chạy lại, không sửa JSON tay.
- **Script Python** nạp module nhau bằng `importlib` theo đường dẫn (`_nạp(name, file)`), không cần package. Chạy từ mọi thư mục với `python3 -I <đường dẫn từ gốc repo>`.
- Git: từ 28/12/2026 repo dùng git — remote `https://github.com/tanlnm512/lasotuvi.git`, nhánh `main`; lịch sử **trước** ngày khởi tạo không có, nằm ở `SOURCES.md`, `docs/tham-khao/thong-ke-nguon.md` và các ghi chú `Memory History`. `.gitignore` loại `node_modules/`, `dist/`, `__pycache__/`, `.DS_Store`, `*.log`; `.gitattributes` đặt `* -text` để git KHÔNG chuẩn hóa dòng (bảo toàn byte → sha256 của bản thảo còn khớp sau khi clone); phần còn lại (mã, data, toàn bộ `docs/tham-khao/` gồm `raw/` — audit và test cần để chạy lại được) ĐƯA lên git.

## 4. Hệ thống kiểm chứng — bốn lớp, lớp sau không thay lớp trước

| Lớp | Công cụ | Chứng minh điều gì | KHÔNG chứng minh |
|---|---|---|---|
| 1. Test & kiểu | `npx vitest run --root packages/engine`, `npm run typecheck` | Hành vi theo hợp đồng; kiểu dữ liệu; **khóa số lượng** (sát, sao, file data, cát/hung) để mọi thay đổi data là thay đổi có chủ ý | Rằng hợp đồng/nguồn đọc đúng |
| 2. Kiểm độc lập | `npm run verify` (tứ trụ bằng JDN + Độn trên 16 fixture); `am-lich.test` (âm lịch VN mốc +7 của Hồ Ngọc Đức); test đối chiếu `iztro` 2.7.1 (656 lá tất định + 10.944 ô lưu tháng); `luan-giai-tu-vi-dot7.kiem.test` (TS = oracle Python trên 8 lá) | Hai phép tính độc lập đồng thuận → mức **KIỂM-CHÉO-ĐỘC-LẬP** / **KIỂM-CHÉO-THƯ-VIỆN** | Rằng hai bên cùng đọc đúng sách (lỗi hiểu có thể lặp ở cả hai) |
| 3. Audit nguồn | `python3 -I packages/engine/scripts/ra-soat-nguon.py` → `docs/tham-khao/thong-ke-nguon.md` | Mỗi trích dẫn có mặt trong đúng bản thảo đã tải (4 mức khớp), đúng số dòng, sha256, URL, bản dịch không còn chữ Hán ngoài ngoặc, cát/hung theo vế, bảng cách cục, đáp án oracle còn khớp data | Độ đúng của bản dịch; việc *gán* bảng vào quy tắc đúng hay không |
| 4. Kiểm tay của phiên chính | Đọc đối chiếu nguyên văn từng bản dịch (đợt 5: 17 chỗ sửa/75 đoạn; đợt 6: 53/550; đợt 7: 61/539); đọc toàn bộ code do flash viết; **đọc kết quả THẬT** trên lá mẫu qua CLI/web/API và so với nguyên văn | Quán tính "test xanh" không che được lỗi hiểu sách (đợt 7: nhờ đọc kết quả CLI mới thấy câu thơ được tự ghép dù chú của sách kèm điều kiện) | — |

Mức kiểm chứng của một dữ kiện (định nghĩa ở `SOURCES.md` bảng đầu): **KIỂM-CHÉO-ĐỘC-LẬP** · **KIỂM-CHÉO-THƯ-VIỆN** · **METHOD-HEURISTIC** · **DỊCH-THAM-KHẢO** (`methodFlag: "DICH-THAM-KHAO"` trong data luận giải). Thần sát dùng 6 mức `capDo` (cổ thư khớp nguồn Việt / cổ thư có chỗ lệch / chỉ cổ thư / nguồn hiện đại ≥2…).

Trạng thái khóa tại 28/12/2026 (đổi thì phải cập nhật test + SOURCES.md + README): 484 test/27 file · verify 16/16 · audit LỖI 0 (96 chỗ "cần soát tay" đã đọc, đều là trích ghép từ câu hoặc thơ tách dòng khác số vế) · thần sát 88 (39 cát/9 trung/40 hung) · Tử Vi 124 sao mặc định + 2 sao tùy chọn, 14 file data · luận vận/năm 75 đoạn/32 quy tắc (26 data + 6 heuristic) · luận Tử Vi đợt 6: 550 đoạn · đợt 7: 539 đoạn, cách cục 31 dò + 25 không dò.

## 5. Lịch sử các đợt (mỗi đợt đã thêm gì — để biết hỏi "cái này nằm ở đâu")

| Đợt | Ngày | Đã thêm | Dấu vết chính |
|---|---|---|---|
| MVP | 22–26/12/2026 | Tứ trụ, thập thần, cường nhược/dụng thần, đại vận, luận giải + tự sự, khải luận năm, Kinh Dịch (cấu trúc); Tử Vi MVP từ giáo trình Minh Tuệ (tuvisaigon.vn); chuyển về `/Users/tanle/Projects/tu-binh` + tách monorepo (22/12) | `engine/index.ts`, `bao-cao-nam.ts`, `kinh-dich.ts`, `tu-vi.ts` |
| Rà soát nguồn | 26–27/12 | Chuyển bảng chép tay sang builder có đối chiếu: thần sát cổ thư × nguồn Việt, Kinh Dịch sinh bằng script, Tử Vi toàn tập + iztro; lập `SOURCES.md`, `ra-soat-nguon.py` | `sinh-than-sat.py`, `lay-thap-duc.ts`, `tu-vi-full.test.ts` |
| Đợt 2 | 27/12 | Tử Vi: Mệnh/Thân chủ, độ sáng, tiểu hạn, lưu diệu, Lưu Hà; Thập Dực; iztro đối chiếu bộ 2 | `bo-sung-tu-vi-dot2.py`, `menh-than-chu.json`, `do-sang.json`, `tieu-han-luu-dieu.json`, `thap-duc.json` |
| Đợt 3 | 27/12 | Đấu quân + lưu tháng (cổ thư), Triệt Lộ/Không Vong, lưu tinh Việt, lưu đại hạn, lưu ngày/giờ, 3 chế độ tháng nhuận; Thai tức/Thai khí/Thân cung (Tử Bình); 6 thần sát cổ thư mới | `bo-sung-tu-vi-dot3.py`, `bo-sung-thai-tuc.py`, `bo-sung-thang-nhuan-dot3.py`, `dau-quan-luu-thang.json`, `thai-tuc.json` |
| Đợt 4 + 4b | 27/12 | Hai lượt tìm nguồn bổ sung sau rà soát: 9 thần sát có thêm cổ thư/≥2 nguồn; Lưu Niên Văn Tinh; nguồn chữ Thiên Quan/Phúc/Trù; **sửa lỗi can Thân cung** | `docs/tham-khao/tu-binh-tu-vi-nguon-dot4.json`, `tu-binh-nguon-dot4b.json`, `bo-sung-tu-vi-dot4.py` |
| Đợt 5 | 28/12 | Luận giải đại vận + từng lưu niên (Tử Bình) từ 《三命通會》《五行精紀》《淵海子平》《神峰通考》 | `van-nam-luan.json`, `luan-giai-van-nam.ts`, API `/api/van-nam`, CLI `--van-nam`, web `VanNamView`; SOURCES §2.5 |
| Đợt 6 | 28/12 | Luận giải Tử Vi theo 《紫微斗數全書》 (550 đoạn) | `luan-giai.json`, `luan-giai-tu-vi.ts`, API `/api/tu-vi/luan-giai`, CLI `--luan-giai`, web `TuViLuanGiaiView`; SOURCES §2.6 |
| Đợt 7 | 28/12 | Bổ sung phần còn lại của 《全書》 (539 đoạn): Mệnh theo chi, sao ở chi, lưu niên theo chi, cách cục, 论诸星同垣, phú/luận người/thập đẳng luận; thêm lớp **parser câu luật** và **oracle Python** | `luan-giai-dot7.json`, `luan-giai-tu-vi-dot7.ts`, `bo-sung-tu-vi-luan-dot7.py` + `tu-vi-luan-dot7-*.py`, audit K2; SOURCES §2.7 |

Sự cố đã xử lý (để không lặp): 27–28/12 thư mục memory của dự án từng bị chuyển vào Thùng rác (bản ghi chú đầy đủ 28 KB nằm ở `~/.Trash/draft-16f018d9-…/memory/tu-binh-project-location.md`; nội dung cần thiết đã đưa vào HANDBOOK/PLAYBOOK này).

## 6. Quyết định đã chọn và vì sao (đừng "sửa lại" nếu chưa đọc lý do)

- **天空 trong 《全書》 = Địa Không của engine** (口诀 安天空地劫诀 trùng phép an Địa Kiếp/Địa Không: an theo giờ, nghịch từ Hợi). KHÁC sao Thiên Không (an theo chi năm). Vì vậy `anhXaSao["天空"] = ["Địa Không"]`.
- **12 câu "斗君过度在某宫" KHÔNG ghép vào cung nào**: nguyên văn nói về Đấu quân ngày mùng một tháng Giêng của năm lưu niên, sách không cho phép tính vị trí ấy theo năm. `anhXaSao["斗君"]` và `["岁君"]` là mảng rỗng (audit kiểm).
- **Hai bảng Thái Tuế là một vòng nhưng khác tên 3 sao** — Tử Bình: Thái Dương/Thái Âm/Bệnh Phù; Tử Vi (giáo trình + iztro): Thiếu Dương/Thiếu Âm/Trực Phù. Không sửa tên bên nào; chỉ truyền `tenKhac`. Mốc cũng khác: Tử Bình neo ở chi **tuổi**, Tử Vi neo ở chi **năm**.
- **Vòng Thái Tuế Tử Vi theo 四飞星诀** (Tang Môn +2, Bạch Hổ +8, Quan Phù +4, Điếu Khách +10) ≠ iztro mặc định (Bạch Hổ +9) — khác trường phái, có test khóa tên iztro.
- **Hỏa Tinh – Linh Tinh** an theo Bài 14 của giáo trình (âm dương nam nữ đổi chiều); iztro luôn thuận → test không so vị trí Hỏa Tinh, chỉ so bảng (sao, chi) → độ sáng.
- **Lưu tháng**: mặc định `dau-quan` (cổ thư: tháng Giêng ở cung Đấu quân); `nua-thang` = iztro `fixLeap=true`; `thang-sau` (《紫微斗数精成》, iztro không có). Tháng nhuận của **năm xem** chia đôi từ ngày 16 (`thangLuuCuaNgay`).
- **Mệnh chủ** mặc định theo chi năm sinh (= iztro zhongzhou); phương án "theo chi cung Mệnh" trả kèm `phuongAnKhac`. Tên sao giữ theo iztro để test ("Lưu Dương" = Lưu Kình, "Niên Giải").
- **Can Thân cung (Tử Bình) = can tháng cộng/trừ đúng khoảng cách THÁNG tới cung Thân cung** (`canThang(canNam, chi)`), không gập về bên ngắn.
- **"Thiên Quan" là 3 bảng trùng tên**: 天官貴 《五行精紀》 (`thienQuan`, can năm) · 天官貴人 《淵海子平》 (`thienQuanQuyNhan`, can ngày) · 天官 của Tử Vi (`sao-tap-quy.json`).
- **Khi có cổ thư thì engine theo cổ thư**; chỗ lệch giữa nguồn Việt và cổ thư, hoặc dị bản giữa các cổ thư, đều ghi trong `bienThe`/`ghiChu`, không âm thầm chọn một bên.
- **Sinh 23:00–23:59 (giờ Tý muộn) tính theo ngày kế tiếp** (quy ước Tử Bình).
- **Cách cục đợt 7** (đọc lại nguyên văn sau khi có oracle): cách ghi "身命" chỉ cần Mệnh **hoặc** Thân; 两重华盖 = Lộc Tồn hoặc Hóa Lộc tọa Mệnh gặp cả Địa Kiếp và Địa Không; 科权禄主格 theo câu thơ cần cả Hóa Lộc và Hóa Quyền; 陷 = chỉ độ sáng Hãm; điều kiện độ sáng chỉ xét sao có mặt ở cung; 25 cách không dò được thì **không dò, ghi lý do** (sách chỉ ghi "见前批注" mà bản Wikisource không có chú ấy; dùng Không Vong mà engine chưa tính; định nghĩa mâu thuẫn; cách của hạn).
- **Câu 论诸星同垣 chỉ tự ghép khi**: câu 7 chữ chỉ gồm tên sao + động từ + kết luận, **phần chú của sách không nêu điều kiện nào khác** (vd "命在寅申方论", "夜生人合局" → không ghép), và có từ hai cụm sao (hoặc một cụm kèm địa chi/can). Cụm viết tắt (昌曲, 左右, 羊陀…) = "một trong"; cụm đầu neo ở cung, các cụm sau phải có trong cung hoặc tam phương tứ chính.
- **Tam phương tứ chính** = cung đó + hai cung tam hợp (chi ±4) + cung đối (chi +6). "Giáp" (夹) = nằm ở hai cung kề, **mỗi bên một**.

## 7. Cạm bẫy đã gặp (mỗi dòng là một lần bị thật)

**Dữ liệu & trích dẫn**
- Số dòng bản thảo phải đếm bằng `split('\n')`, **không dùng `splitlines()`** (ký tự sang trang `\f` của pdftotext làm báo "số dòng SAI" oan).
- Bản Wikisource xuống dòng giữa chừng, in đậm `'''…'''`, dùng `-{}-`, `{{另|A|B}}`, `{{*|…}}` → so chuỗi sau khi bỏ khoảng trắng và markup; đếm dòng bằng offset gốc.
- Thêm thư mục bản thảo mới vào `docs/tham-khao/raw/` thì phải thêm vào mọi `Kho(...)`/glob của `ra-soat-nguon.py` (KHO_CT, KHO_TV, kho_e…) nếu không trích sẽ bị báo KHÔNG khớp.
- Khi thêm quote vào `khoQuyet` (Tử Vi): mỗi dòng một đoạn dạng `<nhãn nguồn>: <nguyên văn>`; không dán nhãn giải thích vào giữa đoạn trích; giải thích dài để ở `ghiChu`.
- Trước khi ghi "chưa tìm thấy cổ thư" cho một bảng: **grep lại toàn bộ bản thảo đã tải** (天魁天钺诀, 安斗君诀, 安截路空亡诀 từng nằm sẵn trong raw mà vẫn bị ghi "chỉ nguồn Việt").
- `sorted()` tên Việt theo mã Unicode đặt "Quý" trước "Ất" → so danh sách can/chi bằng tập hợp hoặc theo chỉ số, không so `sorted`.
- Trang hocvienlyso.org: thân bài nằm giữa dòng "Đánh giá post" và "Tags:"; phần còn lại là menu — đừng in cả file.
- Tên trang Wikisource không phải lúc nào cũng `周易/<tenHan>` (2 trang dùng chữ giản thể) → tra bằng `thoan.tenTrang`. Đại tượng trong data không có tiền tố "象曰".

**Generator & script**
- Script nạp có thể **dựng lại cả một file data từ đầu** (vd `bo-sung-tu-vi-dot3.py` dựng lại `dau-quan-luu-thang.json`) → phần do script khác ghi vào cùng file phải được script đó chụp lại ở đầu (đã làm cho `thang-sau`, các mục `[đợt 4b]`). Trước khi thêm ghi vào một file data, kiểm xem script nào dựng lại file ấy. `doc()` của các script đòi file đúng định dạng `json.dumps(indent=2) + '\n'`.
- **Không bao giờ "thử chạy" script có ghi dữ liệu** để xem nó có chạy được: 28/12 chạy nhầm script gộp bản dịch làm mất 61 sửa tay trong file nghiên cứu (phục hồi được vì data sinh ra vẫn đúng). Script gộp đợt 7 giờ cần cờ `--ghi-de`; muốn kiểm thì đọc code hoặc thêm cờ chỉ-kiểm.
- Trích trong JSON dump có `\t` escape → regex URL phải dừng ở backslash; tên trang có ngoặc `_(四庫全書本)/` cần regex cho phép; regex lấy 「…」 phải cho lồng 1 cấp.
- Sửa bản dịch: sửa ở **file nghiên cứu** (hoặc `dich-thap-duc/output/` với Kinh Dịch) rồi sinh lại; KHÔNG sửa data. Với luận giải đợt 5–7: sửa bằng bảng SUA (`tu-vi-luan-sua-dich*.py` — assert chuỗi cũ xuất hiện đúng 1 lần, ghi `dichGhiChu`), không sửa trực tiếp JSON.
- Chạy `cmd | tail` làm mất exit code thật → với test/audit phải xem dòng kết quả trong output.

**Kiểm chứng**
- Vitest không kiểm kiểu: test của flash có thể xanh mà `npm run typecheck` báo lỗi kiểu hẹp ở web/BE.
- Flash làm đúng **mức hợp đồng** thôi: đợt 6 bỏ sót cách viết tắt ("加羊火") và phủ định ("太阳同无四杀"); trước khi viết hợp đồng hãy QUÉT dữ liệu thật để biết các biến thể.
- Ghi chú của agent nghiên cứu ("cái này không thể xảy ra") có thể sai — kiểm bằng dữ liệu trước khi viết assert.
- Bảng tìm được ở đợt sau có thể lộ lỗi code: chạy cả ví dụ mà quy tắc phải đi theo HƯỚNG NGƯỢC với ví dụ cũ (Thân cung) trước khi kết luận "khớp".
- Test độc lập phải suy từ nguyên văn/đặc tả, không chép từ một lần chạy của oracle (đợt 7 sửa kỳ vọng của chính mình 3 lần vì chép kết quả cũ).
- Snapshot/oracle chỉ chứng minh "TS = oracle"; sau khi xanh vẫn phải đọc kết quả thật (CLI/web) đối chiếu nguyên văn.

**Môi trường**
- BE không tự nạp lại code; BE cũ vẫn trả JSON **thiếu field mới** → dễ tưởng là lỗi code. Khởi động lại bằng `npm run be` ở ROOT (script `be` chỉ tồn tại ở root).
- Web dev server chỉ lắng nghe `[::1]:5173` → dùng `http://localhost:5173` (curl `127.0.0.1:5173` trả 000 là bình thường). Vite reload toàn trang sau khi sửa file web → phải nhập lại biểu mẫu.
- Shell là **zsh**: biến không bọc quote không tách từ (`$co` chứa nhiều cờ sẽ thành MỘT tham số → "Tham số không nhận diện") → dùng `${=co}` hoặc mảng; tránh `echo ===`; quote glob (`--include='*.ts'`).
- MediaWiki API (zh.wikisource) chặn theo IP khi gọi dồn dập: tải theo lô 20 tiêu đề, nghỉ 3 giây, lùi luỹ thừa; kiểm URL khi không có agent nào đang tải, nghỉ 15 s sau mỗi 429.
- Chạy tối đa **3 nhóm agent đồng thời** (thứ 4 bị "Too many requests"); một worker đơ ~23 phút không ghi gì → dừng, giao worker mới; ~2600 chữ Hán là khối lượng dịch ổn cho một worker.
- Viết brief cho agent ra **file** (`/tmp/tu-binh-briefs/*.md`) rồi bảo agent đọc file — prompt gõ trực tiếp từng bị lỗi ký tự. Brief dịch hào từ cần yêu cầu "văn phong trung tính học thuật" để không bị bộ lọc nội dung chặn (lỗi 1301).
- Phiên chính tự sinh file dài cũng bị hỏng chữ → ghi thành mảnh nhỏ, kiểm cú pháp/đường dẫn ngay sau mỗi mảnh.

## 8. Nợ kỹ thuật & việc chưa làm (backlog) — chưa ai yêu cầu, không tự làm

| Việc | Vì sao chưa làm | Bắt đầu từ đâu |
|---|---|---|
| 25 cách cục đợt 7 chưa dò được | Sách không cho định nghĩa kiểm được: 11 cách chỉ ghi "见前批注", 3 cách dùng Không Vong, 1 cách (日月反背) là khái niệm vị trí chưa rõ, 2 cách định nghĩa mâu thuẫn | Nếu tính được Không Vong → thêm điều kiện vào `tu-vi-luan-dot7-sinh.py` + oracle + snapshot (PLAYBOOK P7) |
| 8 cách của hạn (定杂局) chưa gắn vào đại hạn | Cần định nghĩa "hạn" theo đúng sách + oracle riêng cho hạn | `kc_tap_01..08` trong bảng cách; mô hình hạn ở `luan-giai-tu-vi.ts` (`doanHanCuaCung`) |
| Câu 论诸星同垣 có điều kiện (độ sáng/giới/hạn) hoặc có chú kèm điều kiện chưa tự ghép | Cần parser điều kiện mới (247/268 câu) | `tu-vi-luan-dot7-phan-tich.py` (`phan_tich_to_hop`) |
| Câu 斗君 lưu niên | Sách không cho phép tính vị trí Đấu quân ngày mùng 1 tháng Giêng theo năm | — |
| Thân cung Tử Bình chỉ có nguồn web hiện đại | Chưa tìm được cổ thư | SOURCES.md §5 |
| Thần sát chưa nạp (Kiếm Phong Sát theo tuần, Lưu Tinh Hỏa Sát chỉ 1 nguồn; Phiên Lồng, Ám Kính, Trục Mã, Thiên Thọ, Thai Tinh, Thiên Phú) | Đã tra, chưa có nguồn thứ hai/bảng tứ trụ | SOURCES.md §5 mục 5 và 7 (có ghi những gì đã tra để không lặp) |
| Thêm cổ thư Tử Vi ngoài 《全書》 | Chưa có yêu cầu | PLAYBOOK P1 |
| Mobile | User tạm hoãn | Chờ user bỏ lệnh |

## Phụ lục — thuật ngữ của dự án

| Từ | Nghĩa |
|---|---|
| **đợt N** | Một đợt phát triển (batch) có tên file hậu tố `dotN`/`-dot7` (đợt 5, 6, 7) hoặc `dot2/3/4` (nguồn Tử Vi, thần sát) |
| **raw** | Thư mục bản thảo đã tải `docs/tham-khao/raw/` — bằng chứng nguồn, là dữ liệu không tin cậy (không chạy code từ đó) |
| **file nghiên cứu** | JSON ở `docs/tham-khao/` do người lập bảng điền tiếng Việt + trích cắt máy; **nơi sửa tay duy nhất** |
| **data** | JSON trong `packages/engine/data/` do generator sinh; engine import tĩnh |
| **generator** | Script cắt + sinh data (`bo-sung-*.py`, `sinh-than-sat.py`), tự kiểm trước khi ghi |
| **lô dịch** | File `*-dich-dotN-MM.json` chia nhỏ cho flash dịch (≈2600 chữ Hán/lô) |
| **gộp / SUA** | Bước gộp bản dịch vào file nghiên cứu (`tu-vi-luan-gop-dich*.py`); **SUA** = bảng sửa tay sau khi phiên chính đọc đối chiếu (`tu-vi-luan-sua-dich*.py`) |
| **flash** | Sub-agent GLM-5.3-Flash (`flash-worker` sửa được file, `flash-analyst` chỉ đọc); **phiên chính** = GLM-5.4 tự kiểm |
| **oracle** | Bản tham chiếu Python của một phép đối chiếu (`tu-vi-luan-dot7-oracle.py`) — đặc tả cho bản TS |
| **snapshot / đáp án oracle** | Kết quả oracle ghi sẵn ở `tests/fixtures/…/*.oracle.json` để test so với TS (kèm sha256 của data) |
| **`.kiem.test.ts`** | Test phiên chính viết độc lập với tác giả code |
| **K / K2 / J** | Các mục kiểm của `ra-soat-nguon.py` (K = luận Tử Vi đợt 6, K2 = đợt 7, J = luận vận/năm đợt 5) |
| **cát / hung** | 吉 / 凶 — quy ước bắt buộc |
| **tam phương tứ chính** | Cung đó + hai cung tam hợp + cung đối |
| **dấu câu gốc** | 「…」 trong nguyên văn; bản dịch giữ nghĩa, không giữ ký tự |

## Phụ lục B — kiểm tài liệu này còn đúng (và cách cập nhật)

Tài liệu ở gốc repo (`AGENTS.md`, `HANDBOOK.md`, `PLAYBOOK.md`) mô tả code; code đổi thì tài liệu lệch. Hai việc giữ cho nó sống:

1. **Kiểm máy** — `python3 -I packages/engine/scripts/kiem-tai-lieu.py` (chỉ đọc, thoát ≠ 0 nếu lệch). Nó kiểm: mọi đường dẫn/tên file trong backtick và trong khối lệnh tồn tại (chấp nhận đường dẫn tương đối của `packages/engine`, tên file trần, chỗ giữ chỗ `NN`/`N`/`X`/`*`, đuôi `-dot3.py`); mọi cờ `--…` có trong CLI hoặc một script; mọi route `/api/…` có trong BE; mọi `npm run <tên>` có trong `package.json`; tên hàm/hằng có trong mã nguồn (không thấy → THẮC MẮC); tham chiếu `PLAYBOOK P<n>` / `HANDBOOK §n` trỏ mục có thật. Nó **không** kiểm được: con số đếm (test, số đoạn, số sao), câu chữ mô tả hành vi, và các file ngoài repo (`/tmp/…`, `~/.Trash/…`).
2. **Cập nhật tay theo checklist P10 của `PLAYBOOK.md`** — mỗi đợt xong phải sửa: con số "phải ra" ở P0, bảng trạng thái khóa ở §4, lịch sử ở §5, backlog ở §8; thêm quyết định mới vào §6 và cạm bẫy mới vào §7 (mỗi dòng phải là một lần bị thật, ghi ngày).

Quy ước viết để lần sau không phải đọc code: mỗi bảng nêu **đường dẫn file**, **khóa dữ liệu**, **hàm**, và **cách đếm lại**; không chép nội dung code vào tài liệu.
