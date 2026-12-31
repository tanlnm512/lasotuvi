# HANDBOOK — Kiến trúc & dữ liệu dự án Tu Bình

> **Đọc file này để HIỂU hệ thống** (có gì, ở đâu, vì sao vậy). Muốn biết **làm việc thế nào** thì đọc `PLAYBOOK.md`.
> Người mới (hoặc một phiên làm việc mới) chỉ cần hai file này + `SOURCES.md` khi cần nguồn; không phải đọc lại code.
> Chốt ngày 28/12/2026 (sau đợt 9). Con số đếm (test, file, kích thước) là của thời điểm đó — cách đếm lại ghi ở từng mục.
> Tài liệu này có thể lỗi thời. Sau khi đổi code/data chạy `python3 -I packages/engine/scripts/kiem-tai-lieu.py` — kiểm mọi đường dẫn, cờ lệnh, route, tên hàm ghi ở đây còn tồn tại (Phụ lục B).
> Tính đến 31/12/2026 (sau đợt 15): engine ≈ 12.100 dòng TS (52 file), 56 file data JSON (28 + 20 + 6 + 1 phong-thuy + 1 kim-tinh), 40 file test / 1268 test, 36 script Python ở `scripts/` (+ 9 trong `scripts/tu-vi-luan-kiem-tra/`) + 7 script TS.

---

## 0. Nguyên tắc bất di bất dịch (vi phạm một điều là sai, kể cả khi test xanh)

1. **Mọi bảng tra / quy tắc / câu luận phải trỏ về một nguồn văn bản.** Không giá trị nào tự chế, không "theo trí nhớ của mô hình".
   Mỗi file trong `packages/engine/data/**/*.json` phải có trường `source` chứa URL (test `rules-source.test.ts` khóa điều này).
2. **Chuỗi cổ thư phải được CẮT BẰNG CHƯƠNG TRÌNH** từ bản thảo đã tải trong `docs/tham-khao/raw/` (có revid + sha256). Không gõ tay chữ Hán.
3. **Data JSON của engine không bao giờ sửa tay** — luôn sinh lại bằng script generator. Muốn đổi giá trị thì sửa ở đúng một nơi:
   file nghiên cứu (`docs/tham-khao/*.json`) hoặc generator, rồi chạy lại script.
4. **Phương pháp có tham số/trường phái phải dán nhãn** `METHOD-HEURISTIC` (trường `methodFlag` hoặc `loai: 'heuristic'`), câu văn phải chứa chữ "heuristic".
5. **Thuật ngữ do user chốt: 吉 → "cát", 凶 → "hung"**, không dùng "tốt/xấu" (có test khóa). Bản dịch cổ thư luôn là **"dịch tham khảo"**, không phải bản dịch xuất bản.
6. **Engine không tự viết lời luận.** Với luận giải (đợt 5–8), engine chỉ tra đúng đoạn cổ thư cho đúng sao/cung/năm rồi điền tên vào mẫu chủ đề; khi sách không cho định nghĩa kiểm được thì **không dò và ghi lý do**, không suy diễn. Bảng luật điều kiện đợt 8 (225 câu 论诸星同垣) do NGƯỜI LẬP đọc từng câu + chú của sách mà viết, máy chỉ thi hành và **in từng dòng điều kiện** để người đọc đối chiếu lại.
7. **Năm lớp kiểm phải xanh trước khi coi là xong**: `npm run typecheck` (0 lỗi) · `npx vitest run --root packages/engine` (1268/1268) · `npm run verify` (16/16) · `python3 -I packages/engine/scripts/ra-soat-nguon.py` (LỖI 0) · `python3 -I packages/engine/scripts/quet-bi-mat.py` (SẠCH — đợt 12, quét bí mật cây + toàn lịch sử git).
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
| `engine/types.ts` | 417 | Mọi kiểu công khai: `ChartInput`, `Pillar`, `Chart`, `DaVanEntry`, `LuanGiaiDoan`, `DoanVanNam`, `LuanGiaiVanNam`, `DoanTuVi`, `LuanGiaiTuVi`, `LuanDot7TuVi`, `TrangThaiLuanTuVi`… |
| `engine/loai-la-so.ts` | 70 | `CAC_LOAI_LA_SO` (`tu-binh` \| `tu-vi`), `lapLaSo(input)` phân loại → trả `Chart` hoặc `LaSoTuVi` (BE dùng) |
| `engine/rules.ts` | 121 | Nạp các JSON bảng Tử Bình thành hằng: `CAN`, `CHI`, `TIET_KHI_RULES`, `BANG_TAM_HOP`, `BANG_LUC_HOP`, `BANG_LUC_XUNG`, `BANG_LUC_HAI`, `BANG_NGU_HOP_CAN`, `TUONG_TAC_CHI_RULES`, `Y_NGHIA_*`, `DAI_VAN_RULES`… |
| `engine/can-chi.ts` | 87 | `tangCanCuaChi`, `naAm`, `canNguHanh`, `canThang` (can của một cung theo khoảng cách THÁNG), `canIndex/chiIndex`, `canAmDuong`, `hanhSinhRa/hanhKhac` |
| `engine/thap-than.ts` · `truong-sinh.ts` · `menh-cung.ts` · `thai-tuc.ts` · `mui-gio.ts` | nhỏ | Thập thần, Trường sinh, Mệnh cung, Thai tức/Thai khí/Thân cung (`anThaiTuc`, `anThanCung`), chuẩn hóa múi giờ/giờ Tý muộn |
| `engine/than-cuong-nhuoc.ts` · `dung-than.ts` · `vuong-tuong.ts` | nhỏ | Thân cường/nhược (điểm), Dụng thần (METHOD-HEURISTIC), Vượng tướng hưu tù tử |
| `engine/luan-giai.ts` | 523 | Luận giải Tử Bình từ bảng ý nghĩa + tương tác: `buildLuanGiai(chart)`, `buildTuSu(chart)`, `demThapThan`, `phatHienToHop`, `tuongTacGiuaCacChi`, `tuongTacCacCan` |
| `engine/luan-giai-van-nam.ts` | 1488 | **Đợt 5** — máy thực thi 32 quy tắc luận đại vận/lưu niên (`buildLuanGiaiVanNam(chart)`, `VAN_NAM_LUAN`) |
| `engine/luan-giai-van-thang.ts` | — | **Đợt 10** — luận vận tháng: 12 tháng theo 12 TIẾT (`buildLuanVanThang(chart, nam)`, `VAN_THANG_LUAN`, ranh giới tiết lunar-typescript, can tháng ngũ hổ) |
| `engine/phong-thuy-nam.ts` | — | **Đợt 10** — phong thủy năm (`phongThuyNam(nam)`, `phongThuyNamCaNhan(nam, namAmSinh, gioiTinhNam)` — Thái Tuế/Tuế Phá/Tam Sát + Cửu Tinh năm + Mệnh quẻ Bát Trạch) |
| `tu-vi/luu-thang-luan.ts` | — | **Đợt 10** — luận 12 lưu tháng Tử Vi (`luanLuuThangTuVi(lsv, nam, tuyChinh?)` — cung gốc + sao + tứ hóa theo can tháng) |
| `tu-vi/giao-khoa.ts` · `tu-vi/luan-han-quan-3.ts` · `tu-vi/khuyen-nghi.ts` | — | **Đợt 11** — giáo khoa bổ ngữ (`GIAO_KHOA` 13 cung) · luận hạn 卷三 THAM KHẢO 90 đoạn (`luanHanThamKhao()`) · khuyến nghị theo tone + nhóm chủ đề (METHOD-HEURISTIC) |
| `engine/luan-giai-tu-vi.ts` | 746 | **Đợt 6** — tra 550 đoạn 《紫微斗數全書》 (`buildLuanGiaiTuVi(lsv, cacNam)`, `TU_VI_LUAN`); từ đợt 7 GHÉP thêm kết quả đợt 7; đợt 8 nối luật theo cung / luật hạn + 8 cách của hạn vào đại hạn / luật lưu vào lưu niên (dựng ngữ cảnh `luuNienTuVi` cho từng năm) và gắn sách thứ hai (`dot8Dao`) |
| `engine/luan-giai-tu-vi-dot7.ts` | 1614 | **Đợt 7 + 8** — phép đối chiếu 539 đoạn phần còn lại (`buildLuanDot7(lsv, cacNam, luuTheoNam)`), là bản port 1:1 của oracle Python: mục cũ (đợt 7) + mục H (đánh giá bảng luật điều kiện: `dg`, `danhGiaLuat`, `toHopLuat`) + mục I (`dgHan`, `cachHan`) |
| `engine/luan-giai-tu-vi-dot8-dao.ts` | 157 | **Đợt 8B** — sách thứ hai 《紫微斗數》續道藏本, phần theo GIỜ SINH (`buildLuanDot8Dao(lsv)`), port 1:1 của `tu-vi-luan-dot8-dao-oracle.py` |
| `tu-vi/bai-luan.ts` | 330 | **Đợt 15** — lớp BÀI LUẬN Tử Vi: composer CHỌN + XẾP mảnh luận có sẵn (`buildBaiLuanTuVi(lsv, luanGiai, opts?)`) — điểm ưu tiên theo quy ước (in trong `quyUoc`), khử trùng key `cung|sao` (4 nhóm khung `G.menhChiDat/G.menhChiDot/G.cach/H` miễn gộp chéo), 2 chế độ `chuDe`/`theoCung` + `daiHan` (kèm `luanHanQuan3`) + `luuNien`, cap 10/12/8/5 |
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
| Đợt 10 — vận tháng (Tử Bình) | `data/rules/van-thang-luan.json`: `coThu` (25 trích, assert đúng dòng), `quyTac` (9: 7 heuristic + 2 data) | `engine/luan-giai-van-thang.ts` | 12 tháng theo tiết khí; quy tắc tam hợp/xung/hợp năm, trùng/xung trụ tháng sinh, xung trụ ngày, 戟鋒煞逐月旺干, thập thần + dụng thần can tháng |
| Đợt 11 — giáo khoa + luận hạn 卷三 | `data/tu-vi/giao-khoa.json` (13 cung: yNghia 37 câu giáo trình + nguyenTacHai 卷二) · `data/tu-vi/luan-han-quan-3.json` (6 chương/90 đoạn) · `data/phong-thuy/phong-thuy-nam.json` (đợt 10) | `tu-vi/giao-khoa.ts` · `tu-vi/luan-han-quan-3.ts` | giáo khoa BỔ NGỮ CẢNH (không tính); luận hạn THAM KHẢO (không đánh giá) |
| Đợt 12 — máy hóa luận hạn đại hạn + Kim Tỉnh | `data/tu-vi/luan-han-quan-3-danh-gia.json` (36 ánh xạ 行限宫歌/所忌诀 + 47 boQua có lý do) · `data/tu-vi/thai-vat-kim-tinh.json` (bộ giờ 12 + bộ chi trần 12 đồ, THAM KHẢO) | `tu-vi/luan-han-quan-3-danh-gia.ts` · `tu-vi/thai-vat-kim-tinh.ts` | ánh xạ theo ĐẠI HẠN (诀 theo CHI NĂM SINH người); Kim Tỉnh không tính |
| Đợt 6 — luận giải Tử Vi | `data/tu-vi/luan-giai.json`: `quyUoc`, `nguon`, `anhXaSao` (39 khoá Hán → tên engine), `anhXaHoa`, `anhXaCung`, `anhXaChi`, `mauChuDe`, `doan` (550) | `engine/luan-giai-tu-vi.ts` | Văn Mệnh 35 sao (`M.van`), câu theo nhóm địa chi 95 (`M.chi`), "sao ở cung" 255 + 8 câu chung (`C`, `C.chung`), hỏi–đáp 57 (`H`), sao trong hạn / nam mệnh / nữ mệnh / Mệnh (`M.han` 33, `M.nam` 25, `M.nu` 22, `M.menh` 3, `M.menh_han` 1), bài hạn chung + kỵ + cách cát (`L`, `L.anSao`, `L.kyCat`); `quyUoc` 13 câu, `mauChuDe` 12 khoá |
| Đợt 7 — bổ sung Tử Vi | `data/tu-vi/luan-giai-dot7.json`: `quyUoc` (nay 14), `nguon`, `anhXaSao/Hoa/Chi/Can`, `quaiChi`, `mauChuDe`, `khoiViet`, `khoiNeo`, `cachRule` (nay 48), `doan` (539, mỗi đoạn có `phanTich`) | `engine/luan-giai-tu-vi-dot7.ts` | Mệnh theo chi, sao ở chi, lưu niên theo chi Thái Tuế, cách cục (31 dò + 17 không dò), câu 论诸星同垣 tự ghép (21 câu), tham khảo |
| Đợt 8 — bảng luật điều kiện + cách của hạn | cùng file `luan-giai-dot7.json`, thêm trong mỗi câu 论诸星同垣: `phanTich.luat` {`cung`, `nguCanh`, `dk`, `bt`, `vong`, `kl`, `ghiChu` hoặc `nd`}; gốc file: `loaiSao` (7 danh mục), `loaiSaoViet`, `vongViet`, `cachHanRule` (8), `mauChuDe.cachHan` | `engine/luan-giai-tu-vi-dot7.ts` (mục H, I) | 225 câu có luật (212 luận cung / 6 luật hạn / 7 luật lưu) đánh giá thành đoạn **khớp** kèm từng dòng điều kiện, kết luận, biến thể; 17 câu không dò (lý do); 8 cách 定杂局 của từng đại hạn (2 dò / 6 không dò) |
| Đợt 8B — sách thứ hai | `data/tu-vi/luan-giai-dot8-dao.json`: `quyUoc` (5), `nguon.dz`, `anhXaChi`, `phanKhacViet`, `mauChuDe`, `doan` (43: `D.thoiKe` 3, `D.menhTinhGio` 37, `D.thamKhao` 3) | `engine/luan-giai-tu-vi-dot8-dao.ts` | 《紫微斗數》續道藏本, chỉ phần theo giờ sinh: 1 câu luận giờ sinh của trẻ (khớp theo nhóm chi giờ), các đoạn mệnh tinh theo giờ + khắc (tham khảo — sách không định nghĩa ranh giới khắc), 3 câu tên 12 giờ |

Kết quả `buildLuanGiaiTuVi(lsv, cacNam)` (đợt 6 + 7 + 8 gộp): `quyUoc`, `doiChieuTenSao`, `cacCung[12]{…, doan[], doanDot7[]}` (đợt 8: `doanDot7` thêm câu khớp của bảng luật tại cung), `daiHan[12]{…, doanDot7 (luật hạn), cachDot7 (8 cách của hạn)}`, `luanHanChung`, `luuNien[]{nam, canChi, tuoi, tenCung, chiCung, sao, doan, doanDot7}` (đợt 8: thêm luật lưu của năm), `luanNienChung`, `quyUocDot7`, `dot7{menhChi, cachCuc (55 = 31 cách + 7 thơ + 17 không dò), thamKhao (118 nam / 51 nữ), thamKhaoSao (31 mục), demLuat}`, `dot8Dao{chiGio, gioSinh, thoiKe, menhTinhGio, thamKhao, quyUoc}`.
Mỗi đoạn là `DoanTuVi{id, nhom, chuDe, vanBan, trich, nguon, dong, dieuKien?, trangThai?, ketLuan?, bienThe?, ghiChu?}` — `vanBan` = bản dịch tham khảo, `trich` = nguyên văn, `dieuKien` = từng dòng đối chiếu cơ học, `trangThai` ∈ `khớp` \| `không khớp` \| `không dò` (đợt 7–8), `ketLuan` = phần kết luận của câu (chữ Hán), `bienThe` = biến thể của bảng luật (`dung` true / false / null khi sách không cho điều kiện).

Lớp đợt 15 xếp TRÊN các lớp trên, không thay chúng: `buildBaiLuanTuVi(lsv, luanGiai, {luuNienToiDa?})` đọc kết quả đã dựng, chấm điểm ưu tiên theo quy ước (in từng dòng trong `quyUoc`: +40 khớp / +30 mảnh khung hoặc chính tinh / nhóm +20…+5 / +15 tứ hóa / −15 tạp quỹ / −25 không dò), khử trùng cùng điều kiện (key `cung|tập sao` từ chuDe+dieuKien; nhóm khung `G.menhChiDat`/`G.menhChiDot`/`G.cach`/`H` chỉ gộp trong cùng nhóm), cap (chuDe ≤ 10, theoCung ≤ 12, đại hạn ≤ 8, lưu niên ≤ 5, luu-y ≤ 8 chỉ mảnh hung), tone 吉→cát / 凶→hung từ `ketLuan`. METHOD-HEURISTIC: máy chỉ chọn + xếp, không sinh câu; output `BaiLuanTuVi{quyUoc, khaiQuat (dữ kiện tĩnh), chuDe (6 chương chủ đề + luu-y), theoCung (12 chương cùng pool), daiHan[12] (+luanHanQuan3 ≤2), luuNien[]}`. API `POST /api/tu-vi/bai-luan`, CLI `--bai-luan`, web khối "Bài luận — đọc 5 phút" (toggle chủ đề/12 cung).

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

**`tu-vi/` (15 file)**: `tu-vi` (an Mệnh/Thân, cục, an Tử Vi) · `sao-theo-cuc` (14 chính tinh + `bangTraCuc`) · `sao-phu-tinh` (14 phụ tinh) · `sao-tap-quy` (tạp quỹ, gồm `Lưu Niên Văn Tinh`, 2 sao tùy chọn Triệt Lộ/Không Vong) · `sao-vong-12-cung` (4 vòng) · `tu-hoa` (tứ hóa theo can năm) · `dai-han-luu-nien` (đại hạn, lưu đại hạn) · `thang-nhuan` (3 chế độ) · `menh-than-chu` · `do-sang` (bảng 庙旺 của 《全書》) · `tieu-han-luu-dieu` (tiểu hạn, lưu diệu, lưu tinh Việt) · `dau-quan-luu-thang` (Đấu quân, lưu tháng, lưu ngày/giờ) · `luan-giai` (đợt 6) · `luan-giai-dot7` (đợt 7 + 8) · `luan-giai-dot8-dao` (đợt 8B — sách thứ hai, hệ 十八飛星, chỉ phần theo giờ sinh). Test `tu-vi-full.test.ts` khóa danh sách 15 file này.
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
| `tu-vi-luan-dot7-sinh.py` | Bảng cách cục (31 dò / 17 không dò) + bảng cách của hạn `CACH_HAN` / `KHONG_DO_HAN` (2 dò / 6 không dò) + danh mục loại sao `LOAI_SAO` + mẫu chủ đề + quy ước → sinh data | Đổi cách cục / cách của hạn / danh mục loại sao |
| `tu-vi-luan-dot7-tohop-bang.py` | **Đợt 8** — BẢNG LUẬT ĐIỀU KIỆN tay của 225 câu 论诸星同垣 (31 khoối, mỗi dòng kèm chú `# <câu Hán>`); chạy không cờ = kiểm phủ từng ký tự (`31 khoối OK · 0 khoối lỗi`) | Đổi một luật điều kiện |
| `tu-vi-luan-dot7-tohop-luat.py` | Khung diễn điều kiện của bảng luật (helpers `R`, `RV`, `V`, `BT`, `ND`, `T`, `GIAP`, `LOAI`, `TAI`…), `kiem_phu` (mọi khoá của câu phải được luật dùng), `ap_dung(ds, LUAT)` → ghi `phanTich.luat`; được `bo-sung-tu-vi-luan-dot7.py` nạp | Đổi loại điều kiện / ngữ nghĩa |
| `tu-vi-luan-dot7-oracle.py` | **Bản tham chiếu Python** của phép đối chiếu đợt 7 + 8 (đặc tả cho bản TS; mục H = bảng luật, mục I = cách của hạn). `oracle.py <la-so.json> --nam 2027,2028 [--out f] [--xem MỤC] [--luu-nien-file F…]` (luật lưu cần file lưu niên JSON của từng năm) | Khi cần xem/dò phép đối chiếu |
| `tu-vi-luan-dot7-snapshot.py` | Ghi đáp án oracle của 12 lá mẫu vào `tests/fixtures/luan-giai-dot7/*.oracle.json` (kèm sha256 của data; tự chạy CLI lấy lá + lưu niên từng năm) | Sau khi đổi data hoặc oracle |
| `bo-sung-tu-vi-luan-dot8-dao.py` | **Đợt 8B** — cắt 43 đoạn sách thứ hai (giữ bản dịch theo id); `--batch` chia lô dịch, `--gop-dich`, `--sinh [--tam-thoi]` → `data/tu-vi/luan-giai-dot8-dao.json` | Đổi phần sách thứ hai theo giờ sinh |
| `tu-vi-luan-dot8-dao-oracle.py` · `tu-vi-luan-dot8-dao-snapshot.py` | **Đợt 8B** — bản tham chiếu (đọc lá JSON, in giờ sinh / chi giờ / 3 nhóm đoạn) và ghi đáp án của 12 lá mẫu vào `tests/fixtures/luan-giai-dot8-dao/` | Sau khi đổi data hoặc oracle 8B |
| `tu-vi-luan-kiem-tra/` | Bộ kiểm của đợt 6/7: gộp bản dịch flash (`tu-vi-luan-gop-dich*.py`), chuẩn hóa tên sao đầy đủ (`-day-du-ten-dot7.py`), bảng sửa tay (`-sua-dich-dot7.py`), kiểm 吉→cát/凶→hung (`tu-vi-kiem-cat-hung*.py`), quét tên viết tắt (`kiem-viet-tat-dot7.py`), tóm tắt yêu cầu dịch (`tom-tat-dich-dot7.md`) | Trong quy trình dịch (PLAYBOOK P1) |
| `lay-thap-duc.ts` | Lấy/đối chiếu chữ Hán Kinh Dịch từ Wikisource: không cờ = chỉ đối chiếu (lệch → thoát 2); `--lay` tải trang thiếu; `--dong-bo [--nhap-dich]` ghi chữ Hán / nạp bản dịch từ `docs/tham-khao/dich-thap-duc/output/`; `--xuat-nhap-dich` sinh đầu vào dịch | Đổi Kinh Dịch |
| `verify-vectors.ts` | Kiểm chứng độc lập tứ trụ (JDN + Độn, không dùng logic `lunar-typescript`) trên `tests/vectors.json` | `npm run verify` |
| `am-lich-vn.ts` · `kiem-tra-am-lich.ts` | Âm lịch Việt Nam (Hồ Ngọc Đức, mốc +7) làm bộ kiểm chéo cho phép đổi lịch; `kiem-tra-am-lich.ts [dd/mm/yyyy]` | Khi nghi lệch âm lịch |
| `kiem-tai-lieu.py` | **CHỈ ĐỌC**: kiểm mọi đường dẫn / cờ lệnh / `npm run` / route / tên hàm ghi trong `HANDBOOK.md`, `PLAYBOOK.md`, `AGENTS.md` còn tồn tại; tham chiếu chéo `P<n>`/`§n` trỏ mục có thật. Thoát ≠ 0 nếu có LỖI | Vào phiên mới; sau khi đổi code/data |
| `ra-soat-nguon.py` | Rà toàn bộ dẫn nguồn: so từng trích với bản thảo, số dòng, sha256, iztro, Kinh Dịch, URL (cache `docs/tham-khao/ra-soat-nguon-url.json`) → `docs/tham-khao/thong-ke-nguon.md`. Cờ `--kiem-url` (kiểm URL còn sống), `--khong-url`, `--khong-kinh-dich`. Thoát ≠ 0 nếu có LỖI | Trước khi báo xong bất kỳ việc nào đụng đến data |

Các mục kiểm của `ra-soat-nguon.py` (thứ tự trong file, cũng là thứ tự dòng trong bảng thống kê): A1 cổ thư thần sát · A2 cổ thư web · B nguồn Việt thần sát · C data thần sát · D Tử Vi khẩu quyết · E nghiên cứu các đợt · F iztro · G Kinh Dịch · H URL · H2 sha256 · **J luận vận/năm (đợt 5)** · **K luận Tử Vi (đợt 6)** · **K2 luận Tử Vi đợt 7** · **K3 luận Tử Vi đợt 8** (bảng luật: chạy lại `ap_dung` trên data và so với `phanTich.luat` đã lưu; từng câu có luật / không dò; tên sao / chi / can / cung của luật; điều kiện cần ngữ cảnh năm lưu chỉ ở luật lưu; danh mục loại sao; đủ 8 cách của hạn và tách khỏi cách cục; có lá mẫu khớp phép giáp đối xứng; sách thứ hai: trích đúng dòng, sha256, revid, bản dịch, data = file nghiên cứu, đáp án oracle còn khớp data).

### 1.7 Tests — `packages/engine/tests/` (40 file, 1268 test)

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
| **`luan-giai-tu-vi-dot7.kiem.test`** (49) | 49 | Đợt 7 + 8: bản TS **trùng khớp tuyệt đối** với đáp án oracle của 12 lá (kèm sha256 data), thứ tự key, tính chất độc lập, tích hợp `buildLuanGiaiTuVi`; đợt 8 thêm 12 test độc lập (263 = 21 + 225 + 17; danh mục loại sao; `demLuat` suy từ bảng luật; 2 cách của hạn tự tính từ lá số; luật hạn / luật lưu / cung Thân / phép giáp hai chiều tự tính lại; tích hợp đại hạn / lưu niên / cung) |
| **`luan-giai-tu-vi-dot8-dao.kiem.test`** (17) | 17 | Đợt 8B: bản TS trùng khớp tuyệt đối với oracle của 12 lá (kèm sha256 data); bảng 24 giờ → địa chi giờ, mỗi giờ đúng 1 câu luận giờ sinh, 3 đoạn mệnh tinh (giờ Hợi 4), 3 câu tham khảo, thuần, tích hợp `dot8Dao` |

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
| `POST /api/tu-vi/luu-nien` | `{input, nam, tuyChinh?, them?{ngayAm, thangAm, nhuan?, gio?}}` | `{luuNien, luuThangLuan? (đợt 10 — luận 12 lưu tháng), luanHanThamKhao (đợt 11 — 90 đoạn 卷三), luuNgay?}` |
| `POST /api/van-thang` | `{input, nam}` (luôn Tử Bình) | `{vanThang}` — 12 tháng theo tiết khí (đợt 10) |
| `POST /api/phong-thuy-nam` | `{nam, input?}` (input → bản cá nhân mệnh quẻ) | `{phongThuy}` — hướng năm + Cửu Tinh + cá nhân (đợt 10) |
| `POST /api/tu-vi/luan-giai` | `{input, tuyChinh?, nam?}` | `{luanGiaiTuVi}` — đợt 11 thêm `giaoKhoa` (13 cung) |
| `POST /api/tu-vi/luan-giai` | `{input, tuyChinh?, nam?}` (thiếu `nam` → năm hiện tại) | `{luanGiaiTuVi}` (≈ 0,8 MB kèm đợt 7–8: 539 đoạn + câu khớp của bảng luật + 8 cách của hạn + sách thứ hai) |
| `POST /api/tu-vi/bai-luan` | `{input, tuyChinh?, tuNam?, soNam?}` (`tuNam` = năm ĐẦU cửa sổ lưu niên, 1900–2100; `soNam` = số năm 1–120, thiếu → 12; web xin 49 kiểu cochoc) | `{baiLuan}` — build luanGiai với cửa sổ năm rồi `buildBaiLuanTuVi(lsv, lg, {luuNienToiDa: soNam})` |
| `GET /api/kinh-dich/danh-muc` | — | `{que, truyen, nguonTrang}` |
| `GET /api/kinh-dich/que?so=N` | — | `tuLieuQue(so)` |
| `GET /api/kinh-dich/truyen?id=…` | — | `{id, ten, chuong}` |

BE chỉ là lớp bọc mỏng: mọi tính toán ở engine; **BE không tự nạp lại code** (không có watch) — sửa engine xong phải khởi động lại (PLAYBOOK P11).

**CLI — `npx tsx packages/engine/src/cli/index.ts`** (hoặc `npm run cli -- …`). Nhập: `--solar "YYYY-MM-DD HH:MM"` hoặc `--lunar "…" [--leap]`, `--gender nam|nu`, `--tz <số>` (mặc định 7). Ra: `--json` (JSON đẹp), mặc định in chữ.

| Cờ | Thêm gì | Khóa JSON tương ứng |
|---|---|---|
| (không cờ) · `--luan` | lá Tử Bình; `--luan` thêm luận giải + tự sự | gốc là chính `Chart` (`luanGiai`, `tuSu` nằm ở gốc) |
| `--van-nam [--van-nam-nam <năm>]` | luận đại vận + lưu niên | `{chart, vanNam}` |
| `--van-thang <năm>` | luận vận tháng 12 tháng theo tiết khí (đợt 10) | `{chart, vanThang}` |
| `--phong-thuy <năm>` | hướng năm + Cửu Tinh + cá nhân theo lá (đợt 10) | `{chart, phongThuy}` |
| `--tu-vi --luu-nien <năm>` | (đợt 10/11) JSON `luuNien.luuThangLuan` + văn bản 'Luận lưu tháng' 1 dòng/tháng | `luuNien` |
| `--baocao <năm>` | khải luận năm | `{chart, baoCao}` |
| `--que <1-64>` · `--truyen <id>` | quẻ (cùng `tuLieuQue`), một truyện Thập Dực | `{que, queTu, haoTu, thoan, vanNgon}` · danh sách chương |
| `--tu-vi` | lá số Tử Vi đủ sao + đại hạn | `laSo` |
| `--thang-nhuan <kieu>` · `--triet-lo` | tùy chọn tháng nhuận, Triệt Lộ/Không Vong | trong `laSo` (gốc `{laSo, luuNien?, luuNgay?}`) |
| `--luu-nien <năm>` | lưu niên (12 cung lưu, 2 vòng, tiểu hạn, lưu đại hạn, lưu diệu, lưu tứ hóa, Đấu quân + 12 lưu tháng) | `luuNien` |
| `--luu-ngay <ngày/tháng âm> [--luu-gio <0-23>] [--luu-nhuan]` | lưu ngày / lưu giờ (cùng `--luu-nien`; thiếu giờ → chỉ lưu ngày) | `luuNgay` |
| `--luu-thang <kieu>` | cách tính lưu tháng | trong `luuNien` |
| `--luan-giai [--luan-giai-nam <năm>]` | luận giải Tử Vi (đợt 6 + 7 + 8 + sách thứ hai; thiếu năm → năm hiện tại; tự bật `--tu-vi`) | `luanGiaiTuVi` (gốc `{laSo, luanGiaiTuVi}`) |
| `--bai-luan [--bai-luan-so-nam <1-120>]` | bài luận Tử Vi (đợt 15 — quy ước + khái quát + chương chủ đề + đại hạn kèm 卷三 + lưu niên; tự bật `--tu-vi`; số năm cửa sổ theo `--bai-luan-so-nam`, thiếu → 12; cùng `--luan-giai-nam` thì năm đó là ĐẦU cửa sổ và hai phần dùng chung một build) | `baiLuanTuVi` (gốc `{laSo, luanGiaiTuVi, baiLuanTuVi}`) |

**Web — `apps/web/src/`** (Vite + React + TS; chỉ import *type* từ engine, mọi tính toán qua BE; dev server lắng nghe `[::1]:5173` → mở `http://localhost:5173`).
`App.tsx` giữ state: `the` (tab `la-so` | `kinh-dich`), `chart`, `danhMuc`, `baoCao`, `vanNam`, `luanGiaiTuVi`, `baiLuanTuVi` (đợt 15) (+ cờ lỗi/đang tải). `api.ts` = 10 hàm gọi BE (`layDanhMucLaSo`, `layLaSo`, `layBaoCaoNam`, `layVanNam`, `layLuuNienTuVi`, `layLuanGiaiTuVi`, `layBaiLuanTuVi`, `layDanhMucKinhDich`, `layTuLieuQue`, `layTruyenDocLap`). Components: `InputForm` (biểu mẫu, chọn loại lá số) · `TuTru` · `ThanSat` (nhãn mức `capDo` ở `NHAN_CAP`) · `VanMay` · `TuSu` · `LuanGiai` · `VanNamView` · `BaoCaoNamView` · `TomTatLaSo` (tóm tắt đợt 14) · `BaiLuanTuViView` (bài luận đợt 15 — toggle 2 chế độ, chip đối chiếu/cùng ý, đại hạn + vận năm) · `TuViChart` (bảng 12 cung + tùy chọn + lưu niên) · `TuViLuanGiaiView` (luận giải đợt 6 + 7 + 8: kết luận / biến thể / ghi chú của câu khớp, luật theo cung, luật hạn + 8 cách của hạn, sách thứ hai) · `KinhDichView`. CSS một file `styles.css` (tiền tố class: `vn-` chung, `tvl-` luận giải Tử Vi, `tv-` lá Tử Vi, `tt-` tóm tắt, `bl-` bài luận, `bc-` báo cáo năm).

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

## 4. Hệ thống kiểm chứng — các lớp kiểm, lớp sau không thay lớp trước (đợt 12 thêm lớp quét bí mật: `quet-bi-mat.py`)

| Lớp | Công cụ | Chứng minh điều gì | KHÔNG chứng minh |
|---|---|---|---|
| 1. Test & kiểu | `npx vitest run --root packages/engine`, `npm run typecheck` | Hành vi theo hợp đồng; kiểu dữ liệu; **khóa số lượng** (sát, sao, file data, cát/hung) để mọi thay đổi data là thay đổi có chủ ý | Rằng hợp đồng/nguồn đọc đúng |
| 2. Kiểm độc lập | `npm run verify` (tứ trụ bằng JDN + Độn trên 16 fixture); `am-lich.test` (âm lịch VN mốc +7 của Hồ Ngọc Đức); test đối chiếu `iztro` 2.7.1 (656 lá tất định + 10.944 ô lưu tháng); `luan-giai-tu-vi-dot7.kiem.test` + `luan-giai-tu-vi-dot8-dao.kiem.test` (TS = oracle Python trên 12 lá) | Hai phép tính độc lập đồng thuận → mức **KIỂM-CHÉO-ĐỘC-LẬP** / **KIỂM-CHÉO-THƯ-VIỆN** | Rằng hai bên cùng đọc đúng sách (lỗi hiểu có thể lặp ở cả hai) |
| 3. Audit nguồn | `python3 -I packages/engine/scripts/ra-soat-nguon.py` → `docs/tham-khao/thong-ke-nguon.md` | Mỗi trích dẫn có mặt trong đúng bản thảo đã tải (4 mức khớp), đúng số dòng, sha256, URL, bản dịch không còn chữ Hán ngoài ngoặc, cát/hung theo vế, bảng cách cục, **bảng luật điều kiện = data, điều kiện lưu chỉ ở luật lưu, đủ 8 cách của hạn**, đáp án oracle còn khớp data | Độ đúng của bản dịch; việc *gán* bảng vào quy tắc đúng hay không |
| 4. Kiểm tay của phiên chính | Đọc đối chiếu nguyên văn từng bản dịch (đợt 5: 17 chỗ sửa/75 đoạn; đợt 6: 53/550; đợt 7: 61/539; đợt 8B: 8 chỗ/43 đoạn); đọc toàn bộ code do flash viết; **đọc kết quả THẬT** trên lá mẫu qua CLI/web/API và so với nguyên văn; với bảng luật: đọc lại từng nhánh của oracle và **tự tính lại từ lá số** | Quán tính "test xanh" không che được lỗi hiểu sách (đợt 7: nhờ đọc kết quả CLI mới thấy câu thơ được tự ghép dù chú của sách kèm điều kiện; đợt 8: bản TS = oracle mà cả hai sai phép giáp nhóm đối xứng — chỉ lộ khi người đọc tự tính lại) | — |

Mức kiểm chứng của một dữ kiện (định nghĩa ở `SOURCES.md` bảng đầu): **KIỂM-CHÉO-ĐỘC-LẬP** · **KIỂM-CHÉO-THƯ-VIỆN** · **METHOD-HEURISTIC** · **DỊCH-THAM-KHẢO** (`methodFlag: "DICH-THAM-KHAO"` trong data luận giải). Thần sát dùng 6 mức `capDo` (cổ thư khớp nguồn Việt / cổ thư có chỗ lệch / chỉ cổ thư / nguồn hiện đại ≥2…).

Trạng thái khóa tại 28/12/2026 sau đợt 8 (đổi thì phải cập nhật test + SOURCES.md + README): 521 test/28 file · verify 16/16 · audit LỖI 0 (96 chỗ "cần soát tay" đã đọc, đều là trích ghép từ câu hoặc thơ tách dòng khác số vế) · thần sát 88 (39 cát/9 trung/40 hung) · Tử Vi 124 sao mặc định + 2 sao tùy chọn, 15 file data · luận vận/năm 75 đoạn/32 quy tắc (26 data + 6 heuristic) · luận Tử Vi đợt 6: 550 đoạn · đợt 7: 539 đoạn, cách cục 31 dò + 17 không dò · đợt 8: 263 câu 论诸星同垣 = 21 đơn giản + 225 có luật (212 cung / 6 hạn / 7 lưu) + 17 không dò, 7 danh mục loại sao, cách của hạn 2 dò / 6 không dò, 12 lá mẫu oracle (mỗi lá 26–45 câu luật khớp; 122/225 câu khớp ở ≥ 1 lá) · đợt 8B: 43 đoạn sách thứ hai.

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
| Đợt 8 + 8B | 28/12 | Độ sâu luận Tử Vi: **bảng luật điều kiện tay** cho 225 câu 论诸星同垣 (khung kiểm phủ từng ký tự; luật cung / luật hạn / luật lưu), 8 cách 定杂局 gắn vào đại hạn, **sách Tử Vi thứ hai** 《紫微斗數》續道藏本 (chỉ phần theo giờ sinh — 43 đoạn); sửa 3 lỗi oracle (tam phương tứ chính, cung Thân, giáp nhóm đối xứng) | `tu-vi-luan-dot7-tohop-bang.py`, `tu-vi-luan-dot7-tohop-luat.py`, oracle mục H/I, `luan-giai-dot8-dao.json`, `luan-giai-tu-vi-dot8-dao.ts`, `bo-sung-tu-vi-luan-dot8-dao.py`, audit K3; SOURCES §2.8 |
| Đợt 12 | 29/12 | **Mục 4–5–6–7**: quét bí mật tự động (`quet-bi-mat.py` — cây + toàn lịch sử, PLAYBOOK P10 + AGENTS lớp 5); máy hóa luận hạn 卷三 theo đại hạn (36 đoạn, 诀 theo chi năm sinh — phiên chính bắt 2 lỗi ngữ nghĩa worker sửa; API `luanHanDaiHan`); **kc_quy_10 马头带剑 máy hóa** (dị bản cát SDZJ0170 — cách không dò 3→2); 太乙金井局 12 đồ tham khảo; 3 dị bản ghi nguồn (身宫/丙戊/限吉); hunt nguồn 4 nhóm (`docs/tham-khao/tu-vi-dot12-hunt-nguon.json`) | `quet-bi-mat.py`, `bo-sung-luan-han-danh-gia.py`, `luan-han-quan-3-danh-gia.ts/json`, `tu-vi-dot12-kim-tinh.py`, `thai-vat-kim-tinh.ts/json`, `raw/nguon-dot12/`, SOURCES §2.12 |
| Đợt 12b | 29/12 | **PWA** (manifest + sw.js — `/api/` luôn mạng, navigate offline → shell, tĩnh cache-first; đăng ký chỉ PROD; kiểm trình duyệt production: SW đăng ký + 4 precache) + **bộ bảng 2 太乙金井局 theo chi trần** (12/12 đồ DT 1627–1743 đối chiếu KR 1291–1342; 6/12 trùng bộ 1; lệch 卯 ô 15–18 ghi quyUoc) — commit f3f2273 + e8546e2 | `apps/web/public/{manifest.webmanifest,sw.js,icon.svg}`, `main.tsx`, `index.html`, WC files |
| Đợt 13 | 29–30/12 | **Audit src 3 luồng song song — 22 finding đã vá hết**: 2 P1 dụng thần chiều sinh sai (dung-than nhược + than-cuong-nhuoc đắc địa — 2 test neo lỗi cập nhật: fixture-chinh → CÂN BẰNG/Mộc); giờ THÔ → `LaSoTuVi.gioChuanHoa` (dot8/dot7/phi-tinh — xác nhận chạy thật tz 8); BE cổng `kiemLaSoInput` + hasOwnProperty truyện (BE+CLI); guard `maYeuCau` App.tsx; cache Kinh Dịch; 9 P3 (regex 平和, nhãn tuế-quân 2 nguồn, cặp hình bộ ba, cảnh báo tiết khí +1h, thứ tự cờ --luu-gio…) — commit e8546e2 (gộp) + bb74d5e + 5e46fd7 | `quet-bi-mat.py` (đợt 12), sửa 9 file engine/be/cli/web, SOURCES §2.13, HANDBOOK §7 |
| Đợt 14 | 31/12 | **Trình bày lá số + luận giải cho người đọc** (badge tứ hóa màu, độ sáng 7 mức, màu ngũ hành, gờ cát/hung, nút cuộn 📖; Tử Bình: màu can/chi/tàng can + badge DỤNG + trường sinh; TomTatLaSo "đọc 10 giây" — METHOD-HEURISTIC chọn máy ≤ 7 bullet) | `TomTatLaSo.tsx`, sửa 4 component + styles + vite.config, SOURCES — |
| Đợt 15 | 31/12 | **Lớp BÀI LUẬN Tử Vi** (học cấu trúc catalog của tuvi.cochoc.net — PDF in 173 trang người dùng cung cấp, không lưu vào repo; không dùng điểm huyền khí/cung khí vì không có nguồn đã cắt): composer `buildBaiLuanTuVi` CHỌN + XẾP mảnh luận có sẵn của đợt 6–8 (không sinh câu, không dò thêm) theo quy ước điểm ưu tiên in công khai; khử trùng cùng điều kiện (chọn 1 + đếm nguồn `cungNguon`; 4 nhóm khung miễn gộp chéo); 2 chế độ xem chủ đề/12 cung + đại hạn kèm 卷三 + 12 năm lưu niên; web "Bài luận — đọc 5 phút" đặt sau Tóm tắt | `tu-vi/bai-luan.ts`, types đợt 15, `tu-vi-bai-luan.test.ts` (10 test, 2 lá), CLI `--bai-luan`, API `/api/tu-vi/bai-luan`, `BaiLuanTuViView.tsx` |
| Đợt 11 | 28/12 | **Học cách trình bày luận giải của xemtuong.net (5 trang render lưu `raw/nguon-dot11-xemtuong/`), áp 4 lớp**: ① giáo khoa bổ ngữ cảnh (data `giao-khoa.json` cắt giáo trình Minh Tuệ + 全書 卷二 — 13 khóa cung/Thân, 37 câu, hiển thị trước phần luận mỗi cung); ② luận hạn 《全書》卷三 THAM KHẢO (data `luan-han-quan-3.json` — 6 chương/90 đoạn cắt máy: 论大限十年祸福/论二限太岁吉凶/论行限分南北斗/论流年太岁吉凶星杀/论大小限星辰过十二宫诀/论立命行限宫歌, hiển thị trong khối lưu niên); ③ khuyến nghị hành động (`khuyen-nghi.ts` — bảng mẫu theo tone + nhóm chủ đề, METHOD-HEURISTIC); ④ web 2 cột Vận tốt/xấu + khuyến nghị dưới từng đoạn vận tháng; API: `/api/tu-vi/luan-giai` thêm `giaoKhoa`, `/api/tu-vi/luu-nien` thêm `luanHanThamKhao` | `bo-sung-giao-khoa-dot11.py`, `giao-khoa.json`, `giao-khoa.ts`, `tu-vi-dot11-luan-han.py`, `luan-han-quan-3.json`, `luan-han-quan-3.ts`, `khuyen-nghi.ts`, SOURCES §2.11 |
| Đợt 10 | 28/12 | **Luận năm theo từng tháng + phong thủy năm**: vận tháng Tử Bình (12 tháng theo tiết khí, 9 quy tắc × 25 trích 三命通會/淵海子平/五行精紀/神峰通考, 7/9 METHOD-HEURISTIC); luận lưu tháng Tử Vi (cung gốc + sao + độ sáng + tứ hóa theo can tháng, đối chiếu iztro 144 ô); phong thủy năm (協紀辨方書 9 卷 + 玉匣記 cắt máy: Thái Tuế/Tuế Phá/Tam Sát/歲德/伏兵大禍/財神·喜神·福神 + Cửu Tinh năm METHOD-HEURISTIC + Mệnh quẻ Bát Trạch cá nhân — bảng nguồn sai 2000–2013, engine dùng công thức + canhBao); CLI `--van-thang`/`--phong-thuy` + `--luu-nien` thêm `luuThangLuan`, API `/api/van-thang` + `/api/phong-thuy-nam` + `luuThangLuan`, web `VanNamView` (12 tháng) + `TuViChart` (lưu tháng) + `PhongThuyNamView` | `bo-sung-van-thang-luan.py`, `van-thang-luan.json`, `luan-giai-van-thang.ts`, `luu-thang-luan.ts`, `phong-thuy-nam.py`, `data/phong-thuy/phong-thuy-nam.json`, `phong-thuy-nam.ts`, SOURCES §2.10, raw/phong-thuy-co-thu/ + raw/phong-thuy-vn/ |
| Đợt 9 | 28/12 | **"Tìm nguồn cho đủ"** + **lá số 十八飛星**: 12 câu luật + 17 cách "không dò" có định nghĩa cắt máy (昼生/夜生 續道藏本; 空亡 = 截路空亡 + 旬空; vòng nạp âm 12 giai đoạn; ngũ hành 25 sao từ 捷览; 明禄暗禄; chú 捷览 cho cách 见前批注); quét phủ phát hiện 6 cách đợt 7 không bao giờ khớp (1 lỗi điều kiện, 3 đọc lại, 2 bất khả thi cấu trúc kèm `chungMinh`); 228/228 câu luật + 48/48 cách có lá mẫu phủ (TS so oracle sha256 trên 276 lá); lá số 十八飛星 (data 23 sao/12 cung, oracle tự kiểm thí dụ sách, TS + CLI `--phi-tinh` + API `/api/tu-vi/phi-tinh`, 20 fixtures); phần còn lại của sách thứ hai cắt máy 1334 đoạn, dịch 10 lô flash (phiên chính đọc hết), nhóm `sach2` chỉ hiển thị tham khảo | `nap-am-truong-sinh.py`, `tu-vi-ngu-hanh-sao.py`, `tu-vi-thap-bat-phi-tinh.py`, `tu-vi-thap-bat-phi-oracle.py`, `phi-tinh.ts`, `tu-vi-dot9-cat-con-lai.py`, `tu-vi-dot9-gop-dich.py`, `bo-sung-tu-vi-dot9-sach2.py`, `tu-vi-luan-dot7-phu-luat.ts` + `phu-luat.json`/`phu-cach.json`/`phu-oracle.json`, `luan-giai-tu-vi-dot9-cau-truc.test.ts`, `thap-bat-phi-tinh.json`, `tu-vi-dot9-sach2-con-lai.json`, SOURCES §2.9 |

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
- **Cách cục đợt 7** (đọc lại nguyên văn sau khi có oracle): cách ghi "身命" chỉ cần Mệnh **hoặc** Thân; 两重华盖 = Lộc Tồn hoặc Hóa Lộc tọa Mệnh gặp cả Địa Kiếp và Địa Không; 科权禄主格 theo câu thơ cần cả Hóa Lộc và Hóa Quyền; 陷 = chỉ độ sáng Hãm; điều kiện độ sáng chỉ xét sao có mặt ở cung; cách không dò được thì **không dò, ghi lý do** (sách chỉ ghi "见前批注" mà bản Wikisource không có chú ấy; dùng Không Vong mà engine chưa tính; định nghĩa mâu thuẫn) — nay 17 cách của lá số (đợt 7: 25; 8 cách 定杂局 là cách của hạn, chuyển sang đại hạn ở đợt 8).
- **Câu 论诸星同垣 chỉ tự ghép khi**: câu 7 chữ chỉ gồm tên sao + động từ + kết luận, **phần chú của sách không nêu điều kiện nào khác** (vd "命在寅申方论", "夜生人合局" → không ghép), và có từ hai cụm sao (hoặc một cụm kèm địa chi/can). Cụm viết tắt (昌曲, 左右, 羊陀…) = "một trong"; cụm đầu neo ở cung, các cụm sau phải có trong cung hoặc tam phương tứ chính.
- **Tam phương tứ chính** = cung đó + hai cung tam hợp (chi ±4) + cung đối (chi +6). "Giáp" (夹) = nằm ở hai cung kề, **mỗi bên một**, thử cả hai chiều; nhóm đối xứng (魁钺 | 魁钺, 科权禄 | 科权禄) = hai sao KHÁC NHAU của cùng nhóm ở hai bên (đợt 8 sửa: trước đó cả hai nhóm cùng lấy sao đầu tiên tìm được nên không bao giờ khớp).
- **Bảng luật điều kiện đợt 8** (đọc §2.8 SOURCES trước khi sửa): luật do NGƯỜI LẬP viết trong `tu-vi-luan-dot7-tohop-bang.py`, không do parser; `dk` = điều kiện bắt buộc (chú sách nói 方论 / 合格 / 合局 / 俱到), `bt` = biến thể chỉ in không chặn (chú chỉ nói mức độ), `vong` = câu nhiều vế (vế nào khớp thì lấy kết luận vế ấy). Câu ghi "mọi cung" nhưng chú của sách buộc ở Mệnh/Thân thì chuyển về Mệnh / Thân Mệnh và ghi `ghiChu` "theo chú: …" (22 câu). Luật ghi cung "Thân" được đánh giá ở cung có cờ `cuThan` (Thân cung giữ tên cung gốc). 17 câu không dò: sách không định nghĩa (sinh ngày/đêm, Không Vong, Mệnh mạnh/yếu, vòng Trường Sinh nạp âm, "二官符"…) — ghi lý do từng câu, không tự chọn ngưỡng. Điều kiện độ sáng chỉ xét sao có mặt ở cung (sao cùng tam phương tứ chính không xét).
- **8 cách 定杂局 là cách của ĐẠI HẠN**: đánh giá tại từng đại hạn trong `cachHan`; 2 cách có định nghĩa cơ học (风云际会 = tam phương tứ chính của cung hạn có Lộc Tồn hoặc Hóa Lộc **và** có Thiên Mã; 衣锦还乡 = hạn kết thúc sau 40 tuổi **và** vòng Trường Sinh của cung hạn là Mộ), 6 cách không dò. Phần sách nói thêm không đo được ("身命虽弱") in ở dòng "thêm (engine không kiểm)".
- **Sách Tử Vi thứ hai chỉ lấy phần theo giờ sinh**: 《紫微斗數》續道藏本 dùng hệ sao 十八飛星 với phép an riêng — không trộn vào hệ 14 chính tinh của engine; ranh giới khắc trong giờ sách không định nghĩa nên không chọn theo phút, không gắn nhãn khớp.
- **Phân loại 陰陽 của 10 can trong lá số 十八飛星 theo SÁCH**: 「甲丙戊庚壬屬陰，乙丁己辛癸屬陽」 (ngược cách chia quen thuộc) — cả hai bản đều chép vậy; dùng cho đại hạn/tiểu vận của lá số này. Đại hạn KHÔNG có tuổi khởi hạn trong sách → kết quả chỉ ghi chuỗi cung, không bịa số tuổi.
- **Thân cung 十八飛星 = 2,5 ngày/cung逆數 từ cung 天杖**, ngày qua cung nêu tường minh 3/8/13/18/23/28 (giờ 午 chưa qua, từ giờ 未 qua) → công thức t = (ngày−1) + 0,5 nếu giờ từ 未 trở đi; cung = chi 天杖 − ⌊t/2,5⌋.
- **Nhóm sach2 (phần còn lại sách thứ hai) chỉ hiển thị tham khảo** — 1334 đoạn gồm các bài thơ/luận hạn của hệ 十八飛星, không gắn điều kiện tính vào engine; 太乙金井局 là bảng hình không có văn giải.
- **Quy ước cát/hung áp cho cả văn xuôi**: flash dịch 吉 là "lành" (đợt 8B sửa 5 chỗ) — máy kiểm theo vế (`ra-soat-nguon.py`) rồi vẫn phải đọc.

## 7. Cạm bẫy đã gặp (mỗi dòng là một lần bị thật)

**Đợt 10**
- **Flash-analyst chỉ ĐỌC** — không có công cụ ghi file; hợp đồng bắt "lưu file JSON kết quả" cho analyst là sai procedural (W1 đợt 10 phải nhờ phiên chính lưu). Muốn analyst ghi file thì giao `flash-worker` với phạm vi đọc.
- **"Big5" phải kiểm byte trước khi decode**: trang fushantang tải về decode strict UTF-8 sạch 100% (tên file `.big5.txt` của đợt 10 là misleading — nội dung đã là UTF-8).
- **Bảng tra web có thể tự sai với công thức của chính nó**: bảng mệnh quẻ fushantang lặp hàng cũ cho 2000–2013 (14/14 ô lệch công thức, máy kiểm 76/76 khớp ≤1999). Cắt nguyên + ghi `canhBao` từng năm lệch; engine ưu tiên công thức của nguồn, bảng chỉ dùng để assert vùng khớp.
- **Cổ thư chép chữ gần**: 夘/卯, 已/巳, 属/屬 trong 協紀; 已(=己) trong bảng 命卦 — giữ nguyên văn trong trích, bảng giá trị dùng chữ chuẩn, liệt kê ở `quyUoc`.
- **Quy tắc sách KHÔNG có** (年紫白入中, mệnh quẻ): ghi METHOD-HEURISTIC + nguồn hiện đại đối chéo 2 nguồn; đừng tự chế "nguồn cổ thư".
- **Bảng 戟鋒煞 nguyên văn ghi tháng 12 là 巳** (chữ chi, nghi lỗi khắc của 己) → quy tắc theo nguyên văn: không bao giờ phát tháng 12, ghi chú trong data.
- Kiểm mệnh quẻ bằng công thức viết tay trong script kiểm phiên chính — hai ô "LỆCH" đầu là do phiên chính tự ghi nhầm kỳ vọng (1996 nam = 巽, 2004 nam = 乾); đối chiếu công thức trước khi kết luận engine sai.

**Đợt 9**
- `sha256(duong)` băm nhầm CHUỖI ĐƯỜNG DẪN (duong.encode()) thay vì nội dung file — cutter A-2 ghi sha sai, audit chặn kịp; helper phải luôn `open(...).read()`.
- `dict(sorted(...))` theo id kiểu chuỗi làm dz9_g_999 đứng sau dz9_g_1334 — sort phải theo (tiền tố, SỐ).
- `vongNapAm` tra NGƯỢC chiều (lấy chi theo tên giai đoạn thay vì tên giai đoạn theo chi) — chỉ lộ ra khi quét phủ lá mẫu; mọi bảng tra hai chiều phải có test ở cả hai chiều.
- Câu 例 của bản Đạo Tạng tưởng bị đứt vì đọc bằng `awk substr` 180 ký tự — kiểm nguyên văn phải in ĐỦ dòng.
- Hàm đánh giá điều kiện cách cục cũ của oracle (danh_gia_dk — đã bỏ) đè lên `_cuoi` khi chèn hằng — chèn khối mới phải giữ nguyên hàm sẵn có; chạy oracle TRƯỚC KHI sửa bảng để sớm thấy NameError.
- **Gộp lô dịch làm mất 239/258 ghi chú** (thấy lúc soát trước khi commit): khối ghi `ghiChu` của `tu-vi-dot9-gop-dich.py` bị thụt lề ra ngoài vòng lặp khi bổ sung bước bỏ bản mẫu wiki → chỉ lô 01 có ghi chú. Audit im lặng vì nó so data với file nghiên cứu mà cả hai cùng thiếu; sau đó ghi chú lại được chép dưới khóa `dichGhiChu`, trong khi bản TS chỉ gắn `ghiChu` như đợt 8B. Bài học: script nạp đầu vào từ ngoài (lô dịch, file người khác gửi) phải tự kiểm số mục vào = số mục ra; test phải đi tới ĐÚNG khóa người dùng thấy.
- **Generator nối chuỗi ở mỗi lần chạy**: `bo-sung-tu-vi-dot9-sach2.py` gắn đuôi `source`/`note` mỗi lần chạy → chạy 4 lần thì phần đợt 9 lặp 4 lần. Generator phải chạy lại được (gỡ phần của lần trước rồi nối một lần); kiểm bằng cách sinh hai lần so sha và so với bản `git show HEAD:` của data. Sinh lại từ bản HEAD khi file trên đĩa đã bị lần chạy cũ làm hỏng.
- **Sort toàn bộ theo id làm xáo thứ tự đoạn cũ**: 43 đoạn đợt 8B bị sắp lại theo mã Unicode thay vì thứ tự sách (kết quả từng nhóm không đổi nhưng file thì khác). Thêm đoạn mới vào data có thứ tự phải GIỮ thứ tự gốc của đoạn cũ, chỉ sắp theo số cho đoạn mới.
- Quy tắc kiểm chính tả "chi 子 = Tý" viết bằng `\bTí\b` trong JS khớp nhầm "Tính" (biên từ của JS chỉ tính ASCII) — dùng `(?<![\p{L}])…(?![\p{L}])` với cờ `u`.

**Đợt 13 — audit src (29/12/2026, 22 finding → đã xử lý)**
- **2 P1 dụng thần cùng chiều sinh SAI**: `dung-than.ts` nhánh thân nhược + `than-cuong-nhuoc.ts` đắc địa dùng `hanhSinhRa(hanhCan)` (hành NHẬT CAN sinh ra — tiết tả) thay vì hành SINH RA nhật can (Ấn) — ngược chính khungQuyTac của data. Bài học: biến tên `hanhSinhCan` dễ hiểu ngược chiều — thêm hàm suy ngược `hanhSinhChoCan` có tên tường minh; test fixture từng neo kết quả lỗi (bình luận "Thủy sinh Kim" sai bản thân nó) — khi sửa lỗi logic phải soi lại cả test neo.
- **Giờ THÔ vs giờ chuẩn hóa +7**: `lsv.input.hour` là giờ thô theo tz; mọi tính "theo giờ sinh" ngoài khung an sao (dot8, dot7 chiGioSinh/ngayDem, phi-tinh) phải dùng `lsv.gioChuanHoa` (đợt 13 thêm vào LaSoTuVi). tz=7 hai bên trùng nên lỗi chỉ lộ khi tz≠7.
- **Thiết kế (không đổi)**: giờ trụ Tử Bình đánh giá trên khung +7 sau khi dịch từ tz — chỉ đúng mặc định tz=7; tz≠7 là giới hạn đã ghi (đối tượng muốn giờ địa phương nơi sinh cần phần mở rộng sau). Cảnh báo tiết khí so trên khung +8 (đã quy đổi nowMs +1h).
- **Audit phải có bằng chứng trace** (trường  trong file kết quả audit) (đầu vào → kỳ vọng → thực tế) — 3 agent audit đợt 13 báo 22 finding, phiên chính triage: P1×2 + P2×3 + P3×9 sửa; báo cáo sai có chứng minh phản bác bị bỏ.

**Dữ liệu & trích dẫn**
- Số dòng bản thảo phải đếm bằng `split('\n')`, **không dùng `splitlines()`** (ký tự sang trang `\f` của pdftotext làm báo "số dòng SAI" oan).
- Bản Wikisource xuống dòng giữa chừng, in đậm `'''…'''`, dùng `-{}-`, `{{另|A|B}}`, `{{*|…}}` → so chuỗi sau khi bỏ khoảng trắng và markup; đếm dòng bằng offset gốc.
- Thêm thư mục bản thảo mới vào `docs/tham-khao/raw/` thì phải thêm vào mọi `Kho(...)`/glob của `ra-soat-nguon.py` (KHO_CT, KHO_TV, kho_e…) nếu không trích sẽ bị báo KHÔNG khớp.
- Khi thêm quote vào `khoQuyet` (Tử Vi): mỗi dòng một đoạn dạng `<nhãn nguồn>: <nguyên văn>`; không dán nhãn giải thích vào giữa đoạn trích; giải thích dài để ở `ghiChu`.
- Trước khi ghi "chưa tìm thấy cổ thư" cho một bảng: **grep lại toàn bộ bản thảo đã tải** (天魁天钺诀, 安斗君诀, 安截路空亡诀 từng nằm sẵn trong raw mà vẫn bị ghi "chỉ nguồn Việt").
- **Raw tải từ web công khai có thể chứa nhận diện công khai của CHỦ TRANG** (Google API key `AIza…`, OAuth client ID, reCAPTCHA site key, Facebook/Zalo App ID — thấy ở 6 trang lichngaytot.com/kaigold.vn tải đợt 3–4): giữ nguyên văn (2/6 file có sha256 neo trong nghiên cứu), KHÔNG phải bí mật của dự án. Rà soát bảo mật phải quét **TOÀN LỊCH SỬ git** (git grep trên danh sách MỌI commit do rev-list in ra — không chỉ cây làm việc) với cả mẫu `AIza[0-9A-Za-z_-]{35}` + `apps\.googleusercontent\.com` + `BEGIN (RSA )?PRIVATE KEY` — các lần quét trước commit từng chỉ quét file mới của đợt nên bỏ sót file cũ.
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
- **Port đúng oracle thì hai bản cùng sai** (28/12, đợt 8: phép giáp nhóm đối xứng sai ở oracle, bản TS port y hệt, test xanh) → sau khi xanh phải **đọc lại oracle** và viết test độc lập TỰ TÍNH lại từ lá số; test đó phải có lá mẫu kích hoạt nhánh (thêm `nu-1993-menh-thin` cho 魁钺夹命).
- Thêm file data mới → test khóa danh sách file (`tu-vi-full.test.ts`) đỏ; flash báo đúng nhưng không được sửa test đó — phiên chính cập nhật có chủ ý (28/12).
- Test độc lập của chính phiên chính cũng sai giả định (28/12, đợt 8: 4/12 test mới đỏ ở lần chạy đầu — đếm nhầm 2 câu lưu không dò vào số luật lưu, so danh sách sort một bên, số năm ngữ cảnh khác `cacNam`, giả định mọi cung đều có đoạn đợt 7) → sửa TEST, không nới engine; mỗi lần sửa phải hiểu vì sao.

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
| Cách cục chỉ còn kc_quy_10 (马头带剑) không dò | Các nguồn mâu thuẫn nhau về cả tính chất lẫn điều kiện (hung 擎羊 ở 卦 vs cát 天同太阴/贪狼 + 擎羊 năm 丙戊 vs "马前" không định nghĩa) — xem SOURCES §2.9B | `KHONG_DO` trong `tu-vi-luan-dot7-sinh.py` |
| 5/8 cách 定杂局 của đại hạn không dò | Định nghĩa không có tiêu chuẩn cơ học (kc_tap_02/05/06/07/08); kc_tap_03 禄衰马困 đợt 9 đã dò được (空亡 có nguồn) | `CACH_HAN` / `KHONG_DO_HAN` trong `tu-vi-luan-dot7-sinh.py` |
| 14 câu 论诸星同垣 không dò (giảm từ 26) | 8 câu là cấu hình KHÔNG THỂ xảy ra (kèm `chungMinh` kiểm máy); 12 câu đợt 9 đã có định nghĩa có nguồn; còn lại đòi đo Mệnh mạnh/yếu, xung phá nhiều nghĩa… | `nd` trong bảng luật `tu-vi-luan-dot7-tohop-bang.py` |
| (đã xử lý đợt 9) 228/228 câu luật + 48/48 cách có lá mẫu | Quét phủ `tu-vi-luan-dot7-phu-luat.ts --ghi`; TS so oracle bằng sha256 trên 276 lá phủ | `tests/fixtures/luan-giai-dot7/phu-*.json` |
| (đã xử lý đợt 9) Phần còn lại của sách thứ hai | Lá số 十八飛星 đã dựng (A-1); 1334 đoạn còn lại cắt máy + dịch 10 lô → nhóm sach2 chỉ tham khảo | `tu-vi-dot9-cat-con-lai.py`, `bo-sung-tu-vi-dot9-sach2.py` |
| Câu 斗君 lưu niên | Sách không cho phép tính vị trí Đấu quân ngày mùng 1 tháng Giêng theo năm | — |
| Thân cung Tử Bình chỉ có nguồn web hiện đại | Chưa tìm được cổ thư | SOURCES.md §5 |
| Thần sát chưa nạp (Kiếm Phong Sát theo tuần, Lưu Tinh Hỏa Sát chỉ 1 nguồn; Phiên Lồng, Ám Kính, Trục Mã, Thiên Thọ, Thai Tinh, Thiên Phú) | Đã tra, chưa có nguồn thứ hai/bảng tứ trụ | SOURCES.md §5 mục 5 và 7 (có ghi những gì đã tra để không lặp) |
| Thêm cổ thư Tử Vi ngoài 《全書》 | Chưa có yêu cầu | PLAYBOOK P1 |
| Mobile | User tạm hoãn | Chờ user bỏ lệnh |

## Phụ lục — thuật ngữ của dự án

| Từ | Nghĩa |
|---|---|
| **đợt N** | Một đợt phát triển (batch) có tên file hậu tố `dotN`/`-dot7` (đợt 5, 6, 7, 8) hoặc `dot2/3/4` (nguồn Tử Vi, thần sát) |
| **raw** | Thư mục bản thảo đã tải `docs/tham-khao/raw/` — bằng chứng nguồn, là dữ liệu không tin cậy (không chạy code từ đó) |
| **file nghiên cứu** | JSON ở `docs/tham-khao/` do người lập bảng điền tiếng Việt + trích cắt máy; **nơi sửa tay duy nhất** |
| **data** | JSON trong `packages/engine/data/` do generator sinh; engine import tĩnh |
| **generator** | Script cắt + sinh data (`bo-sung-*.py`, `sinh-than-sat.py`), tự kiểm trước khi ghi |
| **lô dịch** | File `*-dich-dotN-MM.json` chia nhỏ cho flash dịch (≈2600 chữ Hán/lô) |
| **gộp / SUA** | Bước gộp bản dịch vào file nghiên cứu (`tu-vi-luan-gop-dich*.py`); **SUA** = bảng sửa tay sau khi phiên chính đọc đối chiếu (`tu-vi-luan-sua-dich*.py`) |
| **flash** | Sub-agent GLM-5.3-Flash (`flash-worker` sửa được file, `flash-analyst` chỉ đọc); **phiên chính** = GLM-5.4 tự kiểm |
| **oracle** | Bản tham chiếu Python của một phép đối chiếu (`tu-vi-luan-dot7-oracle.py`, `tu-vi-luan-dot8-dao-oracle.py`) — đặc tả cho bản TS |
| **bảng luật** | Bảng điều kiện do người lập cho các câu có điều kiện (`tu-vi-luan-dot7-tohop-bang.py` → `phanTich.luat`); khác parser: người đọc câu, máy chỉ kiểm phủ và thi hành |
| **snapshot / đáp án oracle** | Kết quả oracle ghi sẵn ở `tests/fixtures/…/*.oracle.json` để test so với TS (kèm sha256 của data) |
| **`.kiem.test.ts`** | Test phiên chính viết độc lập với tác giả code |
| **K / K2 / K3 / J** | Các mục kiểm của `ra-soat-nguon.py` (K = luận Tử Vi đợt 6, K2 = đợt 7, K3 = đợt 8 + sách thứ hai, J = luận vận/năm đợt 5) |
| **cát / hung** | 吉 / 凶 — quy ước bắt buộc |
| **tam phương tứ chính** | Cung đó + hai cung tam hợp + cung đối |
| **dấu câu gốc** | 「…」 trong nguyên văn; bản dịch giữ nghĩa, không giữ ký tự |

## Phụ lục B — kiểm tài liệu này còn đúng (và cách cập nhật)

Tài liệu ở gốc repo (`AGENTS.md`, `HANDBOOK.md`, `PLAYBOOK.md`) mô tả code; code đổi thì tài liệu lệch. Hai việc giữ cho nó sống:

1. **Kiểm máy** — `python3 -I packages/engine/scripts/kiem-tai-lieu.py` (chỉ đọc, thoát ≠ 0 nếu lệch). Nó kiểm: mọi đường dẫn/tên file trong backtick và trong khối lệnh tồn tại (chấp nhận đường dẫn tương đối của `packages/engine`, tên file trần, chỗ giữ chỗ `NN`/`N`/`X`/`*`, đuôi `-dot3.py`); mọi cờ `--…` có trong CLI hoặc một script; mọi route `/api/…` có trong BE; mọi `npm run <tên>` có trong `package.json`; tên hàm/hằng có trong mã nguồn (không thấy → THẮC MẮC); tham chiếu `PLAYBOOK P<n>` / `HANDBOOK §n` trỏ mục có thật. Nó **không** kiểm được: con số đếm (test, số đoạn, số sao), câu chữ mô tả hành vi, và các file ngoài repo (`/tmp/…`, `~/.Trash/…`).
2. **Cập nhật tay theo checklist P10 của `PLAYBOOK.md`** — mỗi đợt xong phải sửa: con số "phải ra" ở P0, bảng trạng thái khóa ở §4, lịch sử ở §5, backlog ở §8; thêm quyết định mới vào §6 và cạm bẫy mới vào §7 (mỗi dòng phải là một lần bị thật, ghi ngày).

Quy ước viết để lần sau không phải đọc code: mỗi bảng nêu **đường dẫn file**, **khóa dữ liệu**, **hàm**, và **cách đếm lại**; không chép nội dung code vào tài liệu.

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
- **Port đúng oracle thì hai bản cùng sai** (28/12, đợt 8: phép giáp nhóm đối xứng sai ở oracle, bản TS port y hệt, test xanh) → sau khi xanh phải **đọc lại oracle** và viết test độc lập TỰ TÍNH lại từ lá số; test đó phải có lá mẫu kích hoạt nhánh (thêm `nu-1993-menh-thin` cho 魁钺夹命).
- Thêm file data mới → test khóa danh sách file (`tu-vi-full.test.ts`) đỏ; flash báo đúng nhưng không được sửa test đó — phiên chính cập nhật có chủ ý (28/12).
- Test độc lập của chính phiên chính cũng sai giả định (28/12, đợt 8: 4/12 test mới đỏ ở lần chạy đầu — đếm nhầm 2 câu lưu không dò vào số luật lưu, so danh sách sort một bên, số năm ngữ cảnh khác `cacNam`, giả định mọi cung đều có đoạn đợt 7) → sửa TEST, không nới engine; mỗi lần sửa phải hiểu vì sao.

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
| 17 cách cục đợt 7 chưa dò được | Sách không cho định nghĩa kiểm được: 11 cách chỉ ghi "见前批注", 3 cách dùng Không Vong, 1 cách (日月反背) là khái niệm vị trí chưa rõ, 2 cách định nghĩa mâu thuẫn | Nếu tính được Không Vong → thêm điều kiện vào `tu-vi-luan-dot7-sinh.py` + oracle + snapshot (PLAYBOOK P7) |
| 6/8 cách 定杂局 của đại hạn không dò | Định nghĩa không có tiêu chuẩn cơ học (限破恶星而行吉地, 前限接后限连绵不分, 一年好一年不好, 限前则发限衰不发, 命衰限好); 1 cách dùng Không Vong | `CACH_HAN` / `KHONG_DO_HAN` trong `tu-vi-luan-dot7-sinh.py` |
| 17 câu 论诸星同垣 không dò (lý do từng câu trong `phanTich.luat.nd`) | Sách không định nghĩa: 3 câu sinh ngày/đêm, 2 câu Không Vong, 3 câu vòng Trường Sinh theo nạp âm, 1 câu Thái Tuế + Bạch Hổ cùng cung (không thể), 1 câu 绝地 theo ngũ hành sao, "二官符", 明禄暗禄, 冲破 của Lộc, Mệnh mạnh/yếu, 官杀重… | Từng câu: đọc lại nguyên văn; nếu chọn được định nghĩa có nguồn → thêm luật trong `tu-vi-luan-dot7-tohop-bang.py` (PLAYBOOK P7) |
| 103/225 câu luật chưa khớp lá mẫu nào; độ sáng chỉ xét sao ở cung | Cần lá có cấu hình đặc thù (can năm sinh, cung đích danh, lưu diệu…) để kiểm; `doSang` chưa có biến `vi: tup` | Thêm lá mẫu vào `tests/fixtures/luan-giai-dot7/bo-mau.json` khi cần; mở rộng `doSang` trong khung luật + oracle + TS |
| Sách thứ hai 《紫微斗數》續道藏本 — phần còn lại | Cần lá số 十八飛星 (18 sao, phép an riêng trong 卷一) — có dựng hay không là quyết định của user | `docs/tham-khao/raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt` (revid 11135824); bắt đầu từ `bo-sung-tu-vi-luan-dot8-dao.py` |
| Câu 斗君 lưu niên | Sách không cho phép tính vị trí Đấu quân ngày mùng 1 tháng Giêng theo năm | — |
| Thân cung Tử Bình chỉ có nguồn web hiện đại | Chưa tìm được cổ thư | SOURCES.md §5 |
| Thần sát chưa nạp (Kiếm Phong Sát theo tuần, Lưu Tinh Hỏa Sát chỉ 1 nguồn; Phiên Lồng, Ám Kính, Trục Mã, Thiên Thọ, Thai Tinh, Thiên Phú) | Đã tra, chưa có nguồn thứ hai/bảng tứ trụ | SOURCES.md §5 mục 5 và 7 (có ghi những gì đã tra để không lặp) |
| Thêm cổ thư Tử Vi ngoài 《全書》 | Chưa có yêu cầu | PLAYBOOK P1 |
| Mobile | User tạm hoãn | Chờ user bỏ lệnh |

## Phụ lục — thuật ngữ của dự án

| Từ | Nghĩa |
|---|---|
| **đợt N** | Một đợt phát triển (batch) có tên file hậu tố `dotN`/`-dot7` (đợt 5, 6, 7, 8) hoặc `dot2/3/4` (nguồn Tử Vi, thần sát) |
| **raw** | Thư mục bản thảo đã tải `docs/tham-khao/raw/` — bằng chứng nguồn, là dữ liệu không tin cậy (không chạy code từ đó) |
| **file nghiên cứu** | JSON ở `docs/tham-khao/` do người lập bảng điền tiếng Việt + trích cắt máy; **nơi sửa tay duy nhất** |
| **data** | JSON trong `packages/engine/data/` do generator sinh; engine import tĩnh |
| **generator** | Script cắt + sinh data (`bo-sung-*.py`, `sinh-than-sat.py`), tự kiểm trước khi ghi |
| **lô dịch** | File `*-dich-dotN-MM.json` chia nhỏ cho flash dịch (≈2600 chữ Hán/lô) |
| **gộp / SUA** | Bước gộp bản dịch vào file nghiên cứu (`tu-vi-luan-gop-dich*.py`); **SUA** = bảng sửa tay sau khi phiên chính đọc đối chiếu (`tu-vi-luan-sua-dich*.py`) |
| **flash** | Sub-agent GLM-5.3-Flash (`flash-worker` sửa được file, `flash-analyst` chỉ đọc); **phiên chính** = GLM-5.4 tự kiểm |
| **oracle** | Bản tham chiếu Python của một phép đối chiếu (`tu-vi-luan-dot7-oracle.py`, `tu-vi-luan-dot8-dao-oracle.py`) — đặc tả cho bản TS |
| **bảng luật** | Bảng điều kiện do người lập cho các câu có điều kiện (`tu-vi-luan-dot7-tohop-bang.py` → `phanTich.luat`); khác parser: người đọc câu, máy chỉ kiểm phủ và thi hành |
| **snapshot / đáp án oracle** | Kết quả oracle ghi sẵn ở `tests/fixtures/…/*.oracle.json` để test so với TS (kèm sha256 của data) |
| **`.kiem.test.ts`** | Test phiên chính viết độc lập với tác giả code |
| **K / K2 / K3 / J** | Các mục kiểm của `ra-soat-nguon.py` (K = luận Tử Vi đợt 6, K2 = đợt 7, K3 = đợt 8 + sách thứ hai, J = luận vận/năm đợt 5) |
| **cát / hung** | 吉 / 凶 — quy ước bắt buộc |
| **tam phương tứ chính** | Cung đó + hai cung tam hợp + cung đối |
| **dấu câu gốc** | 「…」 trong nguyên văn; bản dịch giữ nghĩa, không giữ ký tự |

## Phụ lục B — kiểm tài liệu này còn đúng (và cách cập nhật)

Tài liệu ở gốc repo (`AGENTS.md`, `HANDBOOK.md`, `PLAYBOOK.md`) mô tả code; code đổi thì tài liệu lệch. Hai việc giữ cho nó sống:

1. **Kiểm máy** — `python3 -I packages/engine/scripts/kiem-tai-lieu.py` (chỉ đọc, thoát ≠ 0 nếu lệch). Nó kiểm: mọi đường dẫn/tên file trong backtick và trong khối lệnh tồn tại (chấp nhận đường dẫn tương đối của `packages/engine`, tên file trần, chỗ giữ chỗ `NN`/`N`/`X`/`*`, đuôi `-dot3.py`); mọi cờ `--…` có trong CLI hoặc một script; mọi route `/api/…` có trong BE; mọi `npm run <tên>` có trong `package.json`; tên hàm/hằng có trong mã nguồn (không thấy → THẮC MẮC); tham chiếu `PLAYBOOK P<n>` / `HANDBOOK §n` trỏ mục có thật. Nó **không** kiểm được: con số đếm (test, số đoạn, số sao), câu chữ mô tả hành vi, và các file ngoài repo (`/tmp/…`, `~/.Trash/…`).
2. **Cập nhật tay theo checklist P10 của `PLAYBOOK.md`** — mỗi đợt xong phải sửa: con số "phải ra" ở P0, bảng trạng thái khóa ở §4, lịch sử ở §5, backlog ở §8; thêm quyết định mới vào §6 và cạm bẫy mới vào §7 (mỗi dòng phải là một lần bị thật, ghi ngày).

Quy ước viết để lần sau không phải đọc code: mỗi bảng nêu **đường dẫn file**, **khóa dữ liệu**, **hàm**, và **cách đếm lại**; không chép nội dung code vào tài liệu.
