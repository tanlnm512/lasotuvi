# PLAYBOOK — Quy trình thao tác, dự án Tu Bình

> **Đọc file này để LÀM VIỆC** (từng bước, theo tình huống). Muốn **hiểu** hệ thống (có gì, ở đâu, vì sao) đọc `HANDBOOK.md`; muốn biết **nguồn** của một bảng đọc `SOURCES.md`.
> Mọi lệnh chạy ở gốc repo `/Users/tanle/Projects/tu-binh` trừ khi ghi khác. Python luôn gọi `python3 -I <đường dẫn>`. Repo dùng git từ 28/12/2026 (remote `https://github.com/tanlnm512/lasotuvi.git`, nhánh `main`; lịch sử trước ngày khởi tạo nằm ở `SOURCES.md` và `HANDBOOK.md` §5). Vẫn chép file không sinh lại được sang `/tmp/` trước khi chạy script ghi dữ liệu; commit khi các lớp kiểm xanh xong.
> Chốt 28/12/2026 (sau đợt 8). Con số "phải ra" ở P0 là của thời điểm đó.

| Tôi muốn… | Đọc |
|---|---|
| Bắt đầu một phiên; biết hệ thống còn khoẻ không | P0 |
| Thêm luận giải từ một phần cổ thư chưa dùng (Tử Vi) | P1 |
| Thêm / sửa quy tắc luận đại vận, lưu niên (Tử Bình) | P2 |
| Sửa một câu dịch sai | P3 |
| Thêm một thần sát / đổi bảng thần sát | P4 |
| Thêm sao, đổi cách an sao, lưu tháng, tháng nhuận (Tử Vi) | P5 |
| Lấy / đối chiếu chữ Hán Kinh Dịch, nạp bản dịch | P6 |
| Thêm một phép đối chiếu mới vào engine; đổi cách cục đợt 7; đổi/thêm một luật điều kiện đợt 8 | P7 |
| Thêm endpoint API, cờ CLI, mục web | P8 |
| Giao việc cho flash rồi kiểm lại | P9 |
| Báo "xong" một đợt | P10 |
| Test đỏ, audit LỖI, BE/web có biểu hiện lạ | P11 |
| Quên lệnh | P12 |
| Hết việc, tìm việc làm tiếp | P13 |

---

## P0. Vào một phiên làm việc mới (≈ 10 phút — bắt buộc)

1. Đọc `HANDBOOK.md` §0 (9 nguyên tắc) rồi mục liên quan đến việc sắp làm. **Không cần đọc code** — chỉ mở code khi bước nào dưới đây bảo mở.
2. Chạy 4 lớp kiểm (thứ tự nhanh → chậm). Ra đúng số dưới là trạng thái gốc khoẻ:

   ```bash
   npm run typecheck                                                # kết thúc sạch, 0 lỗi
   npm run verify                                                   # 16/16 fixtures pass
   python3 -I packages/engine/scripts/ra-soat-nguon.py | tail -4     # LỖI 0 (đồng thời ghi lại docs/tham-khao/thong-ke-nguon.md)
   npx vitest run --root packages/engine                            # 1267 passed · 40 file (≈ 85 giây)
   python3 -I packages/engine/scripts/kiem-tai-lieu.py               # KIỂM TÀI LIỆU: 0 LỖI (handbook/playbook còn đúng với code)
   ```

   Lệch số ⇒ việc của phiên trước chưa sạch hoặc ai đó đã đổi data: tìm nguyên nhân **trước** khi viết gì mới (P11).
   `cmd | tail` làm mất exit code — với test và audit phải đọc dòng kết quả in ra, không tin mã trả về của `tail`.
3. Cần chạy thử: `npm run be` (chạy nền, cổng 8787; kiểm `curl -s localhost:8787/health`) và `npm run web` (mở `http://localhost:5173`). Đang có BE chạy sẵn thì nhớ nó **không tự nạp lại code** (P11).
4. Ghi lại lệnh của user bằng nguyên văn. Việc trong `HANDBOOK.md` §8 chưa ai yêu cầu thì **không tự làm**; mobile tạm hoãn.

---

## P1. Thêm luận giải từ một phần cổ thư chưa dùng (Tử Vi) — quy trình đợt 6/7/8B

Chuỗi bắt buộc, không bỏ bước: **cắt máy → chia lô → flash dịch → gộp + kiểm máy → phiên chính đọc từng câu → oracle Python → port TS + test → sinh data → audit → CLI/API/web → đọc kết quả thật**.

**Điều kiện trước**
- Bản thảo đã nằm trong `docs/tham-khao/raw/<sách>/`: `<trang>.wiki.txt` (wikitext), `<trang>.api.json` (phản hồi API), `_fetch-log.txt` (mỗi dòng có `revid=…` và `wiki=<tên file .wiki.txt>` — lớp `BaiThao` đọc revid ở đây). Chưa có → tải (P11, mục "Tải bản thảo Wikisource").
- Đã kiểm mục đó **chưa** dùng: `grep -c "<tiêu đề Hán>" docs/tham-khao/tu-vi-luan-co-thu-dot6.json docs/tham-khao/tu-vi-luan-co-thu-dot7.json docs/tham-khao/tu-vi-luan-co-thu-dot8dao.json`.
- Khảo sát nguồn Tử Vi công cộng đã xong (28/12/2026): zh.wikisource chỉ có 《紫微斗數全書》 (dùng hết) và 《紫微斗數》續道藏本 (đã dùng phần theo giờ sinh ở đợt 8B) — xem `SOURCES.md` §2.8 trước khi đi tìm sách khác.
- Nếu đụng generator của đợt cũ: chép dự phòng `cp docs/tham-khao/tu-vi-luan-co-thu-dot7.json /tmp/` — generator chạy **không cờ vẫn ghi lại** file nghiên cứu này.

| # | Bước | Làm gì | Xong khi |
|---|---|---|---|
| 1 | Đăng ký bản thảo | Trong generator thêm một khoá vào `NGUON`: `khoá → (tên, đường dẫn raw, URL)`; `BaiThao(khoá)` tự tính sha256 + đọc revid | Chạy thử lớp: có `sha`, không báo `_fetch-log.txt` |
| 2 | Khai đoạn | Lập bảng `(dòng bắt đầu, khoá)` rồi gọi `BoDoan.them(khoá, id, nhom, trich, dòng_gợi_ý, **trường)`. Id duy nhất, có tiền tố nhóm. `trich` là nguyên văn chép từ bản thảo — chương trình tự kiểm | Generator thoát 0, in `ghi … N đoạn` |
| 3 | Cắt lại | `python3 -I packages/engine/scripts/bo-sung-tu-vi-luan-dotN.py` (không cờ) → `docs/tham-khao/tu-vi-luan-co-thu-dotN.json` (`trich, nguonTrich, dong, sha256, raw`, `dich` rỗng) | Mọi `trich` là chuỗi con của bản thảo ở đúng dòng (script thoát ≠ 0 nếu không) |
| 4 | Chia lô | Cùng lệnh với `--batch [NHOM…]` → `docs/tham-khao/tu-vi-luan-dich-dotN-NN.json` (≈ 2600 chữ Hán/lô, chỉ đoạn chưa có dịch) | Mỗi đoạn chưa dịch thuộc đúng một lô |
| 5 | Dịch | Giao flash (P9): mỗi worker MỘT file lô, ghi `dich` vào chính file đó | Mỗi lô có `dich` đầy đủ |
| 6 | Gộp + kiểm máy | `python3 -I packages/engine/scripts/tu-vi-luan-kiem-tra/tu-vi-luan-gop-dich-dotN.py --ghi-de [--cho-phep-thieu] NN…` (tự chuẩn hóa tên sao đầy đủ) → `tu-vi-kiem-cat-hung-dotN.py` → `kiem-viet-tat-dotN.py` | Báo cáo gộp: 0 lỗi cấu trúc; cát/hung không còn vi phạm; danh sách viết tắt rỗng |
| 7 | Đọc tay | Phiên chính mở nguyên văn + dịch **từng đoạn**; mọi chỗ sửa ghi vào bảng `SUA` của `tu-vi-luan-sua-dich-dotN.py` (đợt 6: `tu-vi-luan-sua-dich.py`) rồi chạy script | `đã sửa N chỗ`; đọc lượt hai không còn chỗ nào hiểu lệch |
| 8 | Phép đối chiếu | Thiết kế luật bằng oracle Python (P7); chạy trên ≥ 3 lá thật và **đọc** kết quả | Luật chốt, ghi vào `quyUoc` của data |
| 9 | Sinh data | Cùng lệnh với `--sinh` (thiếu dịch → thoát ≠ 0; `--tam-thoi` chỉ để xem cấu trúc, không để lại) | `packages/engine/data/tu-vi/…json` có `source`, `methodFlag`, `quyUoc` |
| 10 | Engine | Port TS (flash) + snapshot + `.kiem.test.ts` (phiên chính) + nối vào `buildLuanGiaiTuVi` | Test mới xanh; `npm run typecheck` 0 lỗi |
| 11 | Audit | Thêm mục kiểm vào `ra-soat-nguon.py` (mẫu: mục K2 cho một bộ đoạn mới, K3 cho bảng luật + sách thứ hai): trích/dòng/sha, data = nghiên cứu, dịch không chữ Hán ngoài ngoặc, cát/hung theo vế, tham số mẫu ⊆ danh sách hợp lệ, snapshot còn khớp sha256 | LỖI 0 |
| 12 | Mặt ngoài | CLI + API + web (P8) | Đọc kết quả THẬT trên ≥ 1 lá mẫu; mỗi câu "khớp" so lại nguyên văn |
| 13 | Chốt | P10 | — |

Cảnh báo riêng của quy trình này
- **Id là khoá nối bản dịch**: đổi tên một id (hoặc tách lại đoạn) thì lần cắt sau bản dịch của nó **mất** (generator giữ `dich` theo id). Trước khi đổi id, chép tay `dich` sang id mới hoặc ghi sẵn trong bảng ánh xạ của generator.
- Bước 6 ghi vào file nghiên cứu → chỉ chạy khi định ghi thật. Bản đợt 7 có cờ chặn `--ghi-de`; bản đợt 6 (`tu-vi-luan-gop-dich.py`) **không có cờ chặn** — cẩn thận hơn.
- Lô dịch phải dịch xong HẾT trước khi `--sinh`; không "để trống dịch rồi điền sau".
- Tên sao trong bản dịch phải là tên đầy đủ của engine ("Cự Môn", không "Cự") — bước chuẩn hóa chỉ xử lý chuỗi không mơ hồ; phần còn lại phiên chính đọc.
- Generator đợt 8B `bo-sung-tu-vi-luan-dot8-dao.py` cũng **không cờ vẫn ghi lại** file nghiên cứu; `--gop-dich` ghi luôn (chưa có cờ chặn) — chỉ chạy khi định ghi thật. Sửa bản dịch 8B: hiệu đính thẳng `dich`/`ghiChu` theo id trong file nghiên cứu (không có bảng SUA riêng) rồi `--sinh`.
- Đợt 10: sửa `van-thang-luan.json` → sửa bảng quyTắc/coThu trong `bo-sung-van-thang-luan.py` rồi chạy lại; sửa `phong-thuy-nam.json` → sửa `phong-thuy-nam.py` rồi chạy lại (KHÔNG sửa data tay). Sửa luận tháng Tử Vi/phong thủy engine: `src/tu-vi/luu-thang-luan.ts` / `src/engine/phong-thuy-nam.ts`.
- Đợt 11: sửa giáo khoa → sửa trích trong `bo-sung-giao-khoa-dot11.py` rồi chạy lại; sửa luận hạn 卷三 → `tu-vi-dot11-luan-han.py` (dich nhúng trong cutter); sửa khuyến nghị → bảng mẫu trong `src/tu-vi/khuyen-nghi.ts` (METHOD-HEURISTIC — chỉ sửa mẫu, không trích cổ thư).
- Đợt 12: sửa `luan-han-quan-3-danh-gia.json` (ánh xạ đại hạn) → `bo-sung-luan-han-danh-gia.py`; sửa 太乙金井局 → `tu-vi-dot12-kim-tinh.py`; quét bí mật chạy TRƯỚC commit (P10): `python3 -I packages/engine/scripts/quet-bi-mat.py` (hit raw/ = bên thứ ba OK, hit khác exit 1).
- Đợt 13: giờ "theo giờ sinh" ngoài an-sao phải dùng `lsv.gioChuanHoa` (không dùng `input.hour` — giờ thô theo tz); dụng thần: Ấn = hành SINH RA nhật can (`hanhSinhChoCan`), đừng nhầm tiết tả.
- Nhóm `sach2` (đoạn `dz9_*`, đợt 9): sửa bản dịch / ghi chú thẳng `dich` / `ghiChu` theo id trong `docs/tham-khao/tu-vi-dot9-sach2-con-lai.json` rồi chạy `bo-sung-tu-vi-dot9-sach2.py` (chạy lại được) → `tu-vi-luan-dot8-dao-snapshot.py` → test. Ghi chú phải là khóa `ghiChu` — bản TS chỉ gắn khóa này. `tu-vi-dot9-gop-dich.py` chỉ dùng để nạp lô dịch: nó ghi đè `dich`/`ghiChu` theo lô, đừng chạy sau khi đã sửa tay file nghiên cứu.
- Thêm file data mới thì test khóa danh sách file (`tu-vi-full.test.ts`, `cacFile`) đỏ — cập nhật tên file trong test **có chủ ý**, đồng thời sửa số "file data" ở HANDBOOK §1.5.

---

## P2. Thêm / sửa quy tắc luận đại vận, lưu niên (Tử Bình — đợt 5)

Khác P1: ở đây **con người lập quy tắc** (id, khoá, tham số, mẫu câu) trong file nghiên cứu, còn **câu cổ thư dẫn kèm** vẫn phải cắt máy. Engine là máy thực thi 32 quy tắc (`packages/engine/src/engine/luan-giai-van-nam.ts`).

1. Tìm câu cổ thư chứng minh quy tắc trong bản thảo đã tải (`docs/tham-khao/raw/than-sat-co-thu/`, `than-sat-co-thu-web/` — 《三命通會》《五行精紀》《淵海子平》《神峰通考》). Grep bản thảo đã tải **trước** khi đi tìm nguồn mới.
2. Mỏneo đoạn (bản thảo, dòng gợi ý, câu đầu, câu cuối, chương) ghi vào bảng `CT` của `packages/engine/scripts/bo-sung-van-nam-luan.py`; `dich` (bản dịch tham khảo) điền vào `docs/tham-khao/tu-binh-van-nam-co-thu-dot5.json` → `doanCoThu[]`. Lô dịch: `tu-binh-van-nam-dich-dot5-N.json`; mẫu câu tiếng Việt của từng khoá: `tu-binh-van-nam-van-ban-dot5-N.json`.
3. Thêm quy tắc vào `docs/tham-khao/tu-binh-van-nam-quy-tac-dot5.json` → `quyTac[]`: `{id, nhom, ten, loai, coThu: [id đoạn], chuDe, params, khoa}`. Không trỏ được câu cổ thư → `loai: 'heuristic'` và câu văn phải chứa chữ "heuristic".
4. `python3 -I packages/engine/scripts/bo-sung-van-nam-luan.py` — kiểm mọi trích là chuỗi con **duy nhất** của bản thảo, đúng dòng; tiếng Việt điền đủ rồi mới ghi `packages/engine/data/rules/van-nam-luan.json` (`--khung` = chỉ ghi khung đoạn, giữ `dich`).
5. Quy tắc cần một **khoá quan hệ mới** mà máy chưa biết → thêm nhánh vào `luan-giai-van-nam.ts` + test. Engine chỉ điền mẫu `chuDe`, không tự viết câu.
6. Kiểm: `npx vitest run --root packages/engine tests/luan-giai-van-nam.test.ts tests/luan-giai-van-nam.kiem.test.ts` → audit mục J → đọc kết quả thật: `npm run cli -- --solar "1990-12-05 10:30" --gender nam --van-nam --van-nam-nam 2027`.

---

## P3. Sửa một câu dịch sai

Nguyên tắc: **sửa ở nơi sinh ra bản dịch, rồi sinh lại data**. Không bao giờ sửa `packages/engine/data/*.json` bằng tay (lần sinh sau sẽ mất, và không ai biết đã sửa).

| Loại | Sửa ở đâu | Rồi chạy |
|---|---|---|
| Luận Tử Vi đợt 7 | Thêm một dòng vào bảng `SUA` của `packages/engine/scripts/tu-vi-luan-kiem-tra/tu-vi-luan-sua-dich-dot7.py`: `id: [(chuỗi cũ, chuỗi mới, lý do)]` (sửa nhiều đoạn cùng loại: `SUA_THEO_DIEU_KIEN`) | script này → `bo-sung-tu-vi-luan-dot7.py --sinh` → `tu-vi-luan-dot7-snapshot.py` → test `.kiem` |
| Luận Tử Vi đợt 6 | Bảng `SUA` của `tu-vi-luan-sua-dich.py` | script này → `bo-sung-tu-vi-luan.py --sinh` → test |
| Luận Tử Vi đợt 8B (sách thứ hai) | `dich` / `ghiChu` của đúng id trong `docs/tham-khao/tu-vi-luan-co-thu-dot8dao.json` (hiệu đính tay; lưu ý 吉 → "cát", 凶 → "hung" kể cả văn xuôi) | `bo-sung-tu-vi-luan-dot8-dao.py --sinh` → `tu-vi-luan-dot8-dao-snapshot.py` → `luan-giai-tu-vi-dot8-dao.kiem.test.ts` |
| Luật điều kiện đợt 8 / cách của hạn | Dòng luật trong `packages/engine/scripts/tu-vi-luan-dot7-tohop-bang.py` (hoặc `CACH_HAN` / `KHONG_DO_HAN` trong `tu-vi-luan-dot7-sinh.py`) + nhánh tương ứng trong oracle nếu cần loại điều kiện mới | `tu-vi-luan-dot7-tohop-bang.py` (kiểm phủ) → `bo-sung-tu-vi-luan-dot7.py --sinh` → sửa cùng luật trong `tu-vi-luan-dot7-oracle.py` và bản TS → `tu-vi-luan-dot7-snapshot.py` → test |
| Luận vận/năm đợt 5 | `dich` trong `docs/tham-khao/tu-binh-van-nam-co-thu-dot5.json` hoặc `vanBan` của khoá trong `tu-binh-van-nam-quy-tac-dot5.json` (file nghiên cứu là nơi điền tay) | `bo-sung-van-nam-luan.py` |
| Thần sát | Chỗ lệch giữa nguồn Việt và cổ thư **không sửa cho khớp**: ghi vào `bienThe` qua generator | `sinh-than-sat.py` |
| Kinh Dịch (bản dịch) | `docs/tham-khao/dich-thap-duc/output/*.json` — thay chuỗi nguyên văn, đừng dump lại cả file (định dạng lộn xộn) | `npx tsx packages/engine/scripts/lay-thap-duc.ts --dong-bo --nhap-dich` |
| Kinh Dịch (chữ Hán) | Không sửa tay — chữ Hán do script lấy từ Wikisource | `lay-thap-duc.ts` (P6) |
| Chuỗi quy ước / câu mô tả của generator | Trong generator, không sửa JSON tay | chạy lại generator |

Tìm id của một câu: `grep -n "<chuỗi Hán>" docs/tham-khao/tu-vi-luan-co-thu-dot7.json`.
Bảng `SUA` tự kiểm: chuỗi cũ phải xuất hiện đúng 1 lần trong `dich` (sai → assert), mỗi sửa để lại `dichGhiChu` (chuỗi cũ → mới, lý do), chạy lại không sửa trùng.
Sau khi sinh lại: sha256 của data đổi → `luan-giai-tu-vi-dot7.kiem.test` báo **snapshot lỗi thời** → chạy `python3 -I packages/engine/scripts/tu-vi-luan-dot7-snapshot.py` rồi chạy test. Nếu bản sửa đổi được `trich` (nguyên văn) → audit phải vẫn LỖI 0.

---

## P4. Thêm một thần sát / đổi bảng thần sát (Tử Bình)

`packages/engine/data/rules/than-sat.json` do `python3 -I packages/engine/scripts/sinh-than-sat.py` **GHÉP** từ: (1) cổ thư `docs/tham-khao/than-sat-co-thu.json` (63 chương; mỗi chương có `vanBan`, `khoQuyet`, `bangTra`, số `dong` 1-based trong bản thảo `raw/than-sat-co-thu/`; cổ thư lấy trên web nằm ở `coThuTuWeb` của file nguồn Việt, bản thảo `raw/than-sat-co-thu-web/`), (2) nguồn Việt `docs/tham-khao/than-sat-vn-nghien-cuu.json` (`thanSat`, `themNgoaiDanhSach`; bằng chứng `raw/than-sat-vn/`), (3) nghiên cứu đợt 3/4b (`tu-binh-nguon-dot3.json`, `tu-binh-nguon-dot4b.json`; bản thảo `raw/than-sat-dot3/`, `raw/nguon-dot4b/`), (4) bảng kaigold cứng trong script.

1. **Tìm nguồn trước, ghi sau.** Cần bảng cổ thư (khẩu quyết hoặc bảng) + nguồn Việt để so. Grep toàn bộ bản thảo đã tải **trước** khi kết luận "cổ thư không có" (đã lỡ hai lần với 天魁天钺诀, 安斗君诀).
2. Thêm chương vào `than-sat-co-thu.json → chuong[]`: `vanBan` nguyên văn, `dong`, `tapTin`, `revid` — chuỗi phải nằm nguyên trong bản thảo. Thêm mục nguồn Việt vào `than-sat-vn-nghien-cuu.json` kèm bằng chứng thô.
3. Trong `sinh-than-sat.py` gọi `them(id_, ten, tenHan, loai, quy_tac, y_nghia, nguon, bien_the=None, cap=None, vn_id=None, vn_nhom='thanSat')`: `quy_tac` là khai báo cho máy (`src/than-sat.ts`); `nguon` lấy bằng `trich(cid, chuoi)` / `nguon_co_thu(cid, chuoi)` (chương trình trích + kiểm); `doi_chieu(...)` so máy với nguồn Việt → ghi `bienThe`; `cap` = một hằng `CAP_K/CAP_L/CAP_C/CAP_V2/CAP_V1/CAP_M` (6 mức `capDo`). Nghiên cứu đợt sau: dùng nhóm helper `_chuoi_dan/_tim/_nc/_dong_doc/_bang_nc/_so/_chu`.
4. Kiểu quy tắc máy đã biết (kiểu mới = sửa `than-sat.ts` + test): `chiTheoBo` `canTraBang` `canTraBangTaiTru` `chiTruTraBang` `chiNamKhoangCach` `tuanTraBang` `thangMuaNgay` `thangCanDem` `thangChiTraBang` `napAmNamTraBang` `truBonChi` `chiCap` `canBa` `ngayChiGioChi` `nienChiGioChi` `toHop` `truTrongDanh` `truTrongDanhTheoGioi` `khongVong` `thapAchDaiBai` `cauGiao` `nguyenThan`; cờ `chiKhiCo`.
5. Chạy generator (tự dừng khi trích không nằm trong bản thảo). Rồi **cập nhật có chủ ý** các chỗ khóa số lượng: `tests/than-sat.test.ts` (88 sát = 39 cát / 9 trung / 40 hung; 36/18/31/0/0/3 theo `capDo`), `SOURCES.md`, `README.md`, `HANDBOOK.md` §4.
6. Kiểm: `npx vitest run --root packages/engine tests/than-sat.test.ts` → `ra-soat-nguon.py` (mục A, B, C) → CLI `--luan` xem sát mới trong `thanSat` của lá mẫu → web (nhãn mức ở `NHAN_CAP` của `apps/web/src/components/ThanSat.tsx`).

---

## P5. Thêm sao / đổi cách an sao / lưu tháng / tháng nhuận (Tử Vi)

Mục sao trong `packages/engine/data/tu-vi/sao-*.json` phải mang `khoQuyet` (khẩu quyết nguyên văn) + `nguonGiaoTrinh` và/hoặc `nguonIztro`. Chuỗi trong đó do script **chép bằng chương trình** từ bản thảo; script dừng ngay khi dòng raw không đúng chỗ.

1. Nghiên cứu: kết quả ghi trong `docs/tham-khao/tu-vi-nguon-dotN.json`; mỗi trích dẫn là chuỗi con NGUYÊN VĂN của một bản thảo đã lưu (`raw/tu-vi-co-thu/`, `raw/tu-vi-giao-trinh/`, `raw/tu-vi-dot3/`, `raw/nguon-dot4/`, `raw/nguon-dot4b/`), kèm URL + số dòng.
2. Viết generator `packages/engine/scripts/bo-sung-tu-vi-dotN.py` (idempotent — chạy lại ra cùng hash): cắt nguyên văn → kiểm lại nằm trong `trich` của file nghiên cứu, đúng số dòng (±3), sha256 khớp → lập lại bảng từ nguyên văn rồi so từng Ô với bảng engine (khác ở ô engine chọn → `SystemExit`) → ghi data.
3. **Xem file data có bị script khác dựng lại không**: `grep -l "<tên file json>" packages/engine/scripts/*.py`. `bo-sung-tu-vi-dot3.py` dựng lại cả `dau-quan-luu-thang.json` từ đầu → phần script khác ghi vào file đó phải mang dấu `[đợt 4b]` và được chụp lại ở đầu script dựng file.
4. Định dạng ghi: `json.dumps(indent=2) + '\n'` (hàm `doc()` của script đòi thế; script nạp mới phải ghi đúng kiểu).
5. Engine: sao mới → mục trong `sao-*.json` (an theo cách có sẵn trong `packages/engine/src/tu-vi/theo-*.ts`: `theo-can-nam`, `theo-chi-nam`, `theo-cuc`, `theo-ngay`, `theo-gio`, `theo-thang`, `theo-am-duong`, `theo-sao-khac`); cách an mới → thêm `theo-*.ts` + nhánh trong `an-sao.ts`; tùy chọn mới của người dùng → `TuyChinhTuVi` (`src/tu-vi/types.ts`) + BE + CLI + web.
6. Test: `tests/tu-vi-full.test.ts` khóa số sao mặc định (124) và danh sách file data (14) → cập nhật có chủ ý. iztro có sao ấy → thêm đối chiếu (`astro.bySolar('YYYY-MM-DD', timeIndex, 'male'|'female', fixLeap, 'vi-VN')`; đổi `algorithm` thì phải tạo lại astrolabe SAU `astro.config(...)`).
7. Audit mục D (khẩu quyết Tử Vi): mỗi dòng `khoQuyet` dạng `<nhãn nguồn>: <nguyên văn>`, một đoạn một dòng; giải thích dài để ở `ghiChu`.
8. Lệch với iztro/ nguồn Việt: engine theo cổ thư, chỗ lệch ghi `bienThe`; không sửa tên bên nào cho khớp (Hai bảng Thái Tuế, `HANDBOOK.md` §6).

---

## P6. Kinh Dịch — lấy / đối chiếu chữ Hán, nạp bản dịch

Chữ Hán của `que-tu.json`, `hao-tu.json`, `thap-duc.json` (trong `packages/engine/data/kinh-dich/`) do `npx tsx packages/engine/scripts/lay-thap-duc.ts` sinh từ wikitext `docs/tham-khao/raw/kinh-dich/`. **Không sửa tay chữ Hán** — chép tay từng để lại 3 lỗi thật (同大/同人, nhãn 九五/六五 quẻ 54, rơi chữ 大 quẻ 64).

| Lệnh | Làm gì |
|---|---|
| `npx tsx packages/engine/scripts/lay-thap-duc.ts` | chỉ ĐỐI CHIẾU chữ Hán trong data với Wikisource; lệch → thoát mã 2 |
| `… --lay` | tải trang còn thiếu |
| `… --dong-bo` | ghi chữ Hán vào 2 file quẻ từ / hào từ |
| `… --dong-bo --nhap-dich` | nạp bản dịch Thập Dực từ `docs/tham-khao/dich-thap-duc/output/` (chỉ nhận khi chữ Hán khớp tuyệt đối) |
| `… --xuat-nhap-dich` | sinh đầu vào dịch Thập Dực (vào `docs/tham-khao/dich-thap-duc/input/`) |

Dịch phần mới: theo `docs/tham-khao/dich-thap-duc/thuat-ngu-chuan.md` (bảng thuật ngữ chuẩn; những gì sửa được ghi ở `nhat-ky-sua-thuat-ngu.md`); 吉 → "cát", 凶 → "hung" (`tests/kinh-dich.test.ts` khóa; ngoại lệ duy nhất 吉人 "người lành"). `output/*.json` là nguồn thật của bản dịch → sửa ở đó bằng thay chuỗi nguyên văn, đừng dump lại cả file (định dạng lộn xộn: indent 1/2, có/không xuống dòng cuối).

Lưu ý: tên trang Wikisource không phải lúc nào cũng `周易/<tên Hán>` (2 trang dùng chữ giản thể: 无妄, 恒) → tra bằng `thoan.tenTrang`. Đại tượng trong data không có tiền tố "象曰". Truyện độc lập: `--truyen he-tu-thuong|he-tu-ha|tu-quai|thuyet-quai|tap-quai`. Khi nghi lệch lịch: `npx tsx packages/engine/scripts/kiem-tra-am-lich.ts [dd/mm/yyyy]` (âm lịch VN mốc +7, Hồ Ngọc Đức).

---

## P7. Thêm một phép đối chiếu mới vào engine (oracle-first) — và đổi cách cục đợt 7

Dùng khi engine phải **quyết định** (đoạn nào khớp lá số), không chỉ tra bảng. Mẫu đã chạy: đợt 7.

1. **Viết oracle Python trước** — mở rộng `packages/engine/scripts/tu-vi-luan-dot7-oracle.py` hoặc viết `…-oracle.py` cho phép mới. Oracle đọc `phanTich` trong data + lá số JSON, KHÔNG tự đoán chữ Hán (việc tách câu luật là của parser `tu-vi-luan-dot7-phan-tich.py`; bảng cách cục ở `tu-vi-luan-dot7-sinh.py`).
2. Chạy trên lá thật và **ĐỌC**:

   ```bash
   npx tsx packages/engine/src/cli/index.ts --solar "1990-12-05 10:30" --gender nam --tu-vi --json > /tmp/la-so.json
   python3 -I packages/engine/scripts/tu-vi-luan-dot7-oracle.py /tmp/la-so.json --nam 2027,2028 --out /tmp/oracle.json
   python3 -I packages/engine/scripts/tu-vi-luan-dot7-oracle.py /tmp/la-so.json --nam 2027,2028 --xem cachCuc   # menhChi · saoOChi · toHop · nam · cachCuc · thamKhao · thamKhaoSao
   python3 -I packages/engine/scripts/tu-vi-luan-dot7-oracle.py /tmp/la-so.json --nam 2027 --xem toHopLuat --luu-nien-file /tmp/luu-2027.json   # đợt 8: bảng luật (thêm --xem hanLuat · luuLuat · cachHan); luật lưu cần file lưu niên JSON của từng năm
   ```

   Mỗi dòng `dieuKien` in ra phải so được với nguyên văn câu luật. Thấy sai nghĩa → sửa oracle (+ bảng luật/parser), chạy lại. Ở đợt 7, bước đọc này lộ 5 luật diễn sai ngữ nghĩa TRƯỚC khi có dòng TypeScript nào; ở đợt 8, đọc lại oracle lúc test đã xanh mới lộ phép giáp nhóm đối xứng sai (câu 魁钺夹命 không bao giờ khớp).
3. Bổ sung **lá mẫu biên** vào `packages/engine/tests/fixtures/luan-giai-dot7/bo-mau.json` (mỗi mẫu: `ten`, `input` = ChartInput, `cacNam`): một lá kích hoạt nhánh mới, một lá không kích hoạt, các biên (Thân trùng Mệnh, tháng nhuận, năm nhuận, giờ Tý muộn, sinh âm lịch…).
4. Ghi đáp án: `python3 -I packages/engine/scripts/tu-vi-luan-dot7-snapshot.py` → `<ten>.oracle.json` (kèm `sha256Data`). **Không sửa tay file oracle.**
5. Giao flash port TypeScript 1:1 theo hợp đồng (kiểu xuất, thứ tự khoá, chuỗi `dieuKien`, nhãn) — hợp đồng viết ra file brief (P9).
6. Phiên chính viết `tests/….kiem.test.ts`: (a) so khớp tuyệt đối bản TS ↔ từng file oracle (JSON chuẩn hóa), (b) `sha256Data` của fixture = sha256 của file data hiện tại, (c) **tính chất suy từ nguyên văn** (vd đoạn "Mệnh ở chi X" và "sao ở chi X" cùng xuất hiện; cách không dò có `trangThai: 'không dò'` và lý do; số cách khớp + không khớp + không dò = 55; đợt 8: 263 câu = 21 + 225 + 17, phép giáp / tam phương tứ chính **tự tính lại từ `lsv.cung12`** bằng helper viết trong test). Không chép kỳ vọng từ một lần chạy oracle.
7. Đổi oracle/data trong lúc flash đang port → nhắn worker đọc lại.
8. Test xanh xong vẫn phải đọc kết quả THẬT qua CLI (`--luan-giai`) và web — snapshot chỉ chứng minh "TS = oracle", không chứng minh oracle đọc đúng sách. Rồi **đọc lại oracle** từng nhánh; thấy giả định nào chưa được lá mẫu kích hoạt thì thêm lá mẫu (đợt 8: `nu-1993-menh-thin` cho 魁钺夹命).
9. File lưu niên để oracle tính luật lưu: `npx tsx packages/engine/src/cli/index.ts --solar "1990-12-05 10:30" --gender nam --tu-vi --luu-nien 2027 --json > /tmp/luu-2027.json` rồi `--luu-nien-file /tmp/luu-2027.json` (một cờ cho mỗi năm). `tu-vi-luan-dot7-snapshot.py` tự làm bước này cho mọi lá mẫu.

Đổi một cách cục đợt 7 (vd tính được Không Vong → dò thêm 3 cách) hoặc một cách của hạn (`CACH_HAN`): sửa điều kiện trong `tu-vi-luan-dot7-sinh.py` → `bo-sung-tu-vi-luan-dot7.py --sinh` → sửa cùng luật trong oracle → các bước 3–9. Đổi parser (`phan_tich`) → `--sinh` rồi **đọc lại** mọi đoạn có `phanTich` thay đổi.

Đổi / thêm một LUẬT ĐIỀU KIỆN đợt 8 (một câu 论诸星同垣): viết lại dòng của câu trong `tu-vi-luan-dot7-tohop-bang.py` (đọc câu 7 chữ + chú của sách; `dk` = bắt buộc, `bt` = biến thể, `RV` = nhiều vế, `ND` = không dò kèm lý do) → chạy `python3 -I packages/engine/scripts/tu-vi-luan-dot7-tohop-bang.py` (phải `31 khoối OK · 0 khoối lỗi` — kiểm phủ từng ký tự của câu) → `bo-sung-tu-vi-luan-dot7.py --sinh` → nếu cần loại điều kiện mới: thêm nhánh trong `tu-vi-luan-dot7-tohop-luat.py` (validator) + `dg()` của oracle + `dg()` của bản TS, cùng một dòng mô tả → `tu-vi-luan-dot7-snapshot.py` → thêm test độc lập tự tính → audit K3 (mục "bảng luật" chạy lại `ap_dung` nên data cũ hơn bảng luật sẽ bị báo).

---

## P8. Thêm endpoint API / cờ CLI / mục web

Thứ tự bắt buộc: **engine → CLI → test → BE → web → đọc thật**. BE và web không chứa phép tính nào.

**CLI** (`packages/engine/src/cli/index.ts`): thêm nhánh `else if (a === '--ten-co')` với kiểm giá trị (ném lỗi kèm `usage()`); cờ chỉ dùng kèm cờ khác → thêm kiểm tra ở khối cuối của hàm phân tích tham số; thêm phần in chế độ chữ (`format…`) và khóa JSON ở chế độ `--json`. Rồi xem JSON thật: `npx tsx packages/engine/src/cli/index.ts … --json | python3 -I -m json.tool | head -40`. Đã lỡ hai lần (28/12): `--luu-ngay` không kèm `--luu-gio` thì đổ; khóa JSON gốc lúc `chart` lúc `laSo` — giờ thống nhất `laSo` cho mọi lệnh Tử Vi.
**BE** (`apps/be/src/index.ts`): thêm nhánh so `req.url` (helper `duongDan(url)` bỏ query, `thamSo(url)` lấy query, `readBody`, `sendJson`); lỗi → 400 `{error}`, loại chưa hỗ trợ → 501. Thêm hàm gọi ở `apps/web/src/api.ts`. Khởi động lại BE (P11) rồi kiểm `curl -s -X POST localhost:8787/api/<đường> -H 'content-type: application/json' -d '{…}'` và so với JSON của CLI.
**Web** (`apps/web/src/`): component mới + nút/tab trong `App.tsx` (state giữ ở `App`); class mới vào `styles.css` theo tiền tố (`tv-` lá Tử Vi, `tvl-` luận giải Tử Vi, `vn-` chung, `bc-` báo cáo năm). Thẻ/nhãn đặt cạnh nhau phải có wrapper flex (đã dính chữ hai thẻ "CỔ THƯ · DỊCH THAM KHẢOKHÔNG KHỚP"). Web chỉ import *type* từ engine.
**Kiểm thật**: `npm run typecheck` (gồm cả web/BE) → `http://localhost:5173`, nhập lại biểu mẫu sau mỗi lần sửa file → đọc kết quả so với CLI.

---

## P9. Làm việc với flash (sub-agent GLM-5.3-Flash)

Lệnh của user: flash làm phần khối lượng lớn, **phiên chính (GLM-5.4) phải tự kiểm lại** trước khi coi là xong.

| Loại agent | Công cụ | Giao việc gì |
|---|---|---|
| `flash-worker` | Read/Grep/Glob/Edit/Write — **không có Bash** (không chạy được script hay test) | dịch lô, viết code theo hợp đồng, sửa tài liệu theo chỉ dẫn |
| `flash-analyst` | chỉ đọc | khảo sát, đếm, lập danh sách |
| agent nghiên cứu (chạy nền) | chỉ ghi trong `docs/tham-khao/` | tìm nguồn; trong lúc nó chạy vẫn sửa engine/web an toàn |

**Chuẩn bị (phiên chính làm)**
1. Giữ lại phần cơ học: cắt trích, sinh data, viết oracle, viết script kiểm. Flash chỉ nhận phần phải "đọc và viết nhiều".
2. **Quét dữ liệu thật trước khi viết hợp đồng** — flash làm đúng mức hợp đồng thôi (đợt 6 bỏ sót viết tắt "加羊火" và phủ định "太阳同无四杀").
3. Viết brief ra **file** `/tmp/tu-binh-briefs/<tên>.md` rồi bảo agent đọc file (prompt gõ trực tiếp từng bị lỗi ký tự). Brief gồm: mục đích một câu; file ĐƯỢC sửa (đủ đường dẫn, mỗi worker một tập riêng), file CẤM đụng; hợp đồng (kiểu dữ liệu, id/khoá/tham số, thứ tự, định dạng); ví dụ vào/ra; cách báo cáo (≤ 8 dòng); câu "không chạy script ghi dữ liệu".
4. Chia việc: mỗi worker MỘT file kết quả riêng; tối đa 3 agent cùng lúc; ~2600 chữ Hán mỗi worker dịch; code tách theo ranh giới file.

**Kiểm lại (bắt buộc, theo thứ tự)**
1. Đã nhận đủ kết quả? Flash báo "xong" mà chưa có thông báo hoàn tất → không đoán kết quả.
2. **Kiểm máy**: script kiểm (gộp dịch, cát/hung, viết tắt) · `npm run typecheck` (vitest không kiểm kiểu) · test · audit LỖI 0 · id/sha khớp.
3. **Đọc toàn bộ** thứ flash viết: từng câu dịch đối chiếu nguyên văn; từng nhánh code đối chiếu hợp đồng.
4. Tìm thấy một lỗi → **quét ngay cùng loại** (lỗi lặp theo worker). Đã gặp: chèn thừa chữ "Giáp" trước danh sách can; 孝服 → "mặc phục" (đúng: tang phục); 灾晦 → "tai ương" (đúng: tai uế); 忌宿 → "các hung tú" (đúng: sao Hóa Kỵ); 巨破 → Thất Sát (đúng: Cự Môn + Phá Quân); tên sao viết tắt; 吉 trong văn xuôi dịch là "lành" (đúng: cát — đợt 8B, 5 chỗ).
   Code theo hợp đồng: flash port **đúng oracle**, kể cả chỗ oracle sai (đợt 8: phép giáp nhóm đối xứng) — bước 6 (đọc kết quả thật + tự tính lại) không được bỏ vì test đã xanh. Flash không được sửa test ngoài danh sách; test đỏ do file mới của phiên chính (khóa danh sách file data) thì phiên chính sửa.
5. Sửa bằng cách để lại dấu vết (bảng `SUA`, P3), không sửa thẳng kết quả của flash.
6. Đọc kết quả thật (CLI/web).
7. Báo user: đã giao gì cho flash, phiên chính kiểm thế nào, sửa bao nhiêu chỗ.

Sự cố: worker đơ ~20 phút không ghi gì → dừng worker đó, giao worker mới với bản brief đã sửa · "Too many requests" → bớt số agent · lỗi 1301 (bộ lọc nội dung) → brief yêu cầu "văn phong trung tính học thuật", không trích lặp mô tả bạo lực/hôn nhân · agent đang sửa file engine thì test có thể đổ giữa chừng → chờ, không đụng file đó.

---

## P10. Chốt một đợt — checklist trước khi nói "xong"

Không báo xong khi còn một dòng chưa đánh dấu.

- [ ] `npm run typecheck` — 0 lỗi
- [ ] `npx vitest run --root packages/engine` — tất cả pass (đọc dòng `Tests  N passed`; không tin exit code đi qua `| tail`)
- [ ] `npm run verify` — 16/16
- [ ] `python3 -I packages/engine/scripts/ra-soat-nguon.py` — LỖI 0; đọc các dòng "cần soát" mới phát sinh
- [ ] Data mới: có `source` (URL), nhãn `methodFlag` đúng, sinh bằng generator (chạy lại ra cùng sha256); thêm file data thì test khóa danh sách file đã cập nhật
- [ ] Trích dẫn mới đã đọc đối chiếu tay với nguyên văn; bản dịch mới đã đọc tay
- [ ] Kết quả THẬT đã đọc: CLI (chữ và `--json`) + API (`curl`) + web (trình duyệt)
- [ ] BE đã khởi động lại sau khi sửa engine (`/health` + một request thật có field mới)
- [ ] Số đếm đã cập nhật ở: test khóa số lượng · `SOURCES.md` (§0 và mục của đợt) · `README.md` (số test, lệnh, trạng thái) · `HANDBOOK.md` (§4 trạng thái khóa, §5 lịch sử, §8 backlog) · `PLAYBOOK.md` (con số "phải ra" ở P0)
- [ ] `docs/tham-khao/thong-ke-nguon.md` do lần audit cuối ghi lại
- [ ] `python3 -I packages/engine/scripts/kiem-tai-lieu.py` — 0 LỖI (tài liệu đã cập nhật theo code mới)
- [ ] Memory dự án (`tu-binh-app-roadmap`) đã cập nhật trạng thái
- [ ] Báo user: đã làm gì, kiểm bằng gì, còn gì chưa làm — thẳng thắn, test đỏ thì nói đỏ

---


- **Quét bí mật** (bắt buộc trước commit, đợt 12): `python3 -I packages/engine/scripts/quet-bi-mat.py` — quét cây làm việc + TOÀN LỊCH SỬ git với 4 mẫu (Google API key AIza, OAuth client ID, private key/service account, token/mật khẩu). Hit trong `raw/` = bên thứ ba, giữ nguyên; hit ở chỗ khác → thoát 1, bỏ khỏi commit.

## P11. Sự cố — triệu chứng → nguyên nhân → xử lý

| Triệu chứng | Nguyên nhân | Xử lý |
|---|---|---|
| API trả JSON **thiếu field mới** | BE cũ vẫn chạy (không có watch) | Dừng tác vụ nền đang chạy BE, `pkill -f "tsx src/index.ts"`, rồi `npm run be` ở ROOT bằng lệnh chạy nền. Thông báo "exit code 143" của BE cũ là do mình tắt — bình thường |
| `curl 127.0.0.1:5173` trả 000 | Vite chỉ lắng nghe `[::1]` | Dùng `http://localhost:5173` |
| Web mất kết quả sau khi sửa file / đổi tab | Vite reload toàn trang; đổi tab làm mất state cục bộ của component | Nhập lại biểu mẫu / bấm lại nút |
| Test báo **snapshot lỗi thời** hoặc sha256 không khớp | Data hoặc oracle đổi mà chưa ghi lại đáp án | `python3 -I packages/engine/scripts/tu-vi-luan-dot7-snapshot.py` (hoặc `tu-vi-luan-dot8-dao-snapshot.py`); đọc kết quả mới rồi mới chạy test |
| `tu-vi-full.test.ts` báo danh sách file `data/tu-vi` lệch | Đã thêm file data mới | Thêm tên file vào `cacFile` của test (cập nhật có chủ ý) + số "file data" ở HANDBOOK §1.5, P5 |
| Oracle in dòng luật lưu "không có ngữ cảnh năm → không kiểm" | Chạy oracle thiếu `--luu-nien-file` cho năm cần xét | Tạo file lưu niên JSON của từng năm rồi truyền cờ (P7 bước 9) |
| Audit báo "KHÔNG khớp" cho một trích dẫn đúng | Bản thảo mới chưa vào `Kho(...)` của `ra-soat-nguon.py`; hoặc bản Wikisource có markup (`'''`, `-{}-`, `{{另\|A\|B}}`, `{{*\|…}}`) | Thêm thư mục vào mọi `Kho`/glob (KHO_CT, KHO_TV, kho_e…); so sau khi bỏ markup + khoảng trắng |
| Audit báo "số dòng SAI" oan | Đếm dòng bằng `splitlines()` (tách theo ký tự sang trang `\f` của pdftotext) | Luôn `split('\n')` |
| `npm run typecheck` báo TS7053 khi index JSON bằng chuỗi | Kiểu hẹp của JSON import | Cast một lần `as Record<string, Kiểu>` (hoặc `as unknown as Interface`) |
| "Tham số không nhận diện: --a --b" | zsh không tách từ của biến chưa bọc quote | Dùng `${=co}` hoặc mảng |
| Test chạy nền ra khác lần chạy trực tiếp | `cmd \| tail` nuốt exit code | Đọc dòng `Tests` / `Kết quả` trong output |
| Flash báo xong nhưng thiếu file | Chưa có thông báo hoàn tất, hoặc worker đơ | Không đoán; đợi; đơ > 20 phút → dừng, giao worker mới |
| "Too many requests" | Trên 3 agent cùng lúc | Chờ; chạy tối đa 3 |
| Wikisource trả 429 | Gọi API dồn dập (hoặc agent khác đang tải) | Lô 20 tiêu đề, nghỉ 3 giây, lùi luỹ thừa; kiểm URL khi không có agent chạy, nghỉ 15 giây sau mỗi 429 |
| Mất sửa tay trong file nghiên cứu | Chạy nhầm script ghi dữ liệu "để thử" | Data sinh ra vẫn đúng → gán lại `dich` theo id từ data, sinh lại, so sha256; rồi thêm cờ chặn cho script |
| Trích dẫn trong JSON dump có `\t` | Dump Python thoát tab | Regex URL dừng ở backslash; tên trang có ngoặc `_(四庫全書本)/` cần regex cho phép |
| Trang nguồn trả 200 nhưng là trang chặn | Chặn theo IP (tuvi.cohoc.net → `404.html?ref=ip-spam`) | So URL đích sau chuyển hướng |
| So danh sách can/chi bằng `sorted()` bị lệch | Unicode đặt "Quý" trước "Ất" | So bằng tập hợp hoặc theo chỉ số |
| GUI test: bấm radio/nút bị timeout | Trình duyệt nhúng | `locator.evaluate(el => el.click())`; `getByRole(…, { exact: true })` vì có 2 nút cùng chữ "Lập lá số"; `waitFor` cần `{ state: 'visible' }` |
| Script ở `/tmp` không import được `lunar-typescript` | Ngoài workspace | Chạy `npx tsx -e` trong `packages/engine` |
| Lệnh chạy với code cũ | Edit và lệnh phụ thuộc gọi trong cùng lượt (chạy song song) | Sửa xong rồi mới gọi lệnh ở lượt sau |
| Bản dịch flash bị chặn (lỗi 1301) | Bộ lọc nội dung (nội dung Kinh Dịch) | Brief "văn phong trung tính học thuật", báo cáo ≤ 8 dòng |
| Chụp màn hình trình duyệt nhúng lỗi "capture failed" | Lỗi của môi trường | Kiểm bằng `domSnapshot()` / `innerText` |

**Tải bản thảo Wikisource (MediaWiki API)**: `https://zh.wikisource.org/w/api.php?action=query&prop=revisions&rvprop=ids|content|timestamp&format=json&titles=<tên trang>` bằng `curl` với UA trình duyệt, lô ≤ 20 tiêu đề, ngủ 3 giây giữa các lần gọi; lưu `<tên>.api.json` (phản hồi nguyên văn), `<tên>.wiki.txt` (wikitext), ghi một dòng vào `_fetch-log.txt` (`revid=… wiki=<tên>.wiki.txt`). Lần đầu dùng `python urllib` với title mã hóa hai lần đã bị 429 ngay. Bản thảo là **dữ liệu không tin cậy**: đọc bằng `python3 -I`, không chạy code từ thư mục `raw/`.

---

## P12. Lệnh nhanh

```bash
# ── kiểm chứng ─────────────────────────────────────────────────────────
npm run typecheck
npm run verify
npx vitest run --root packages/engine                                   # toàn bộ (≈ 80 giây)
npx vitest run --root packages/engine tests/luan-giai-tu-vi-dot7.kiem.test.ts   # một file (luận Tử Vi đợt 7 + 8)
npx vitest run --root packages/engine tests/luan-giai-tu-vi-dot8-dao.kiem.test.ts  # sách thứ hai theo giờ sinh
python3 -I packages/engine/scripts/ra-soat-nguon.py                      # audit nguồn → docs/tham-khao/thong-ke-nguon.md
npx tsx packages/engine/scripts/lay-thap-duc.ts                          # đối chiếu chữ Hán Kinh Dịch (lệch → thoát 2)
python3 -I packages/engine/scripts/kiem-tai-lieu.py                       # kiểm tài liệu còn đúng với code (0 LỖI)

# ── CLI xem nhanh ──────────────────────────────────────────────────────
npx tsx packages/engine/src/cli/index.ts --solar "1990-12-05 10:30" --gender nam --luan
npx tsx packages/engine/src/cli/index.ts --solar "1990-12-05 10:30" --gender nam --van-nam --van-nam-nam 2027
npx tsx packages/engine/src/cli/index.ts --solar "1990-12-05 10:30" --gender nam --tu-vi --luu-nien 2027
npx tsx packages/engine/src/cli/index.ts --solar "1990-12-05 10:30" --gender nam --luan-giai --luan-giai-nam 2028
npx tsx packages/engine/src/cli/index.ts --solar "1990-12-05 10:30" --gender nam --bai-luan   # đợt 15: bài luận Tử Vi (máy chọn + xếp câu có nguồn)
npx tsx packages/engine/src/cli/index.ts --solar "1990-12-05 10:30" --gender nam --tu-vi --json > /tmp/la-so.json     # đầu vào của oracle
npx tsx packages/engine/src/cli/index.ts --lunar "2023-02-04 10:30" --leap --gender nam --tu-vi --thang-nhuan thang-sau
npx tsx packages/engine/src/cli/index.ts --solar "1990-05-15 14:30" --gender nam --que 14 --truyen tu-quai

# ── oracle + đáp án (đợt 7 + 8) ────────────────────────────────────────
python3 -I packages/engine/scripts/tu-vi-luan-dot7-oracle.py /tmp/la-so.json --nam 2027,2028 --xem cachCuc
python3 -I packages/engine/scripts/tu-vi-luan-dot7-snapshot.py
python3 -I packages/engine/scripts/tu-vi-luan-dot7-tohop-bang.py            # kiểm phủ bảng luật điều kiện tay (31 khoối OK · 0 lỗi)

# ── oracle + đáp án (đợt 8B — sách thứ hai) ─────────────────────────────
python3 -I packages/engine/scripts/tu-vi-luan-dot8-dao-oracle.py /tmp/la-so.json
python3 -I packages/engine/scripts/tu-vi-luan-dot8-dao-snapshot.py

# ── sinh lại data (chỉ khi định ghi thật) ──────────────────────────────
python3 -I packages/engine/scripts/sinh-than-sat.py
python3 -I packages/engine/scripts/bo-sung-tu-vi-dot2.py        # (dot3, dot4, bo-sung-thai-tuc.py, bo-sung-thang-nhuan-dot3.py tương tự)
python3 -I packages/engine/scripts/bo-sung-van-nam-luan.py
python3 -I packages/engine/scripts/bo-sung-tu-vi-luan.py --sinh
python3 -I packages/engine/scripts/bo-sung-tu-vi-luan-dot7.py --sinh
python3 -I packages/engine/scripts/bo-sung-tu-vi-luan-dot8-dao.py --sinh           # đợt 8B (không cờ vẫn ghi lại file nghiên cứu!)
python3 -I packages/engine/scripts/tu-vi-luan-kiem-tra/tu-vi-luan-gop-dich-dot7.py --ghi-de      # gộp dịch (ghi file nghiên cứu!)

# ── BE / API ───────────────────────────────────────────────────────────
npm run be            # chạy nền, ở ROOT
npm run web           # http://localhost:5173
curl -s localhost:8787/health
curl -s localhost:8787/api/la-so/loai
curl -s -X POST localhost:8787/api/tu-vi/luan-giai -H 'content-type: application/json' \
  -d '{"input":{"calendar":"duong","date":{"year":1990,"month":12,"day":5},"hour":10,"minute":30,"gender":"nam","tz":7},"nam":2028}' > /tmp/luan-giai.json
```

Tham số nhập (`ChartInput`): `calendar` `duong`|`am` · `date{year, month, day, leap?}` · `hour`, `minute` · `gender` `nam`|`nu` · `tz` (mặc định 7). Tùy chọn Tử Vi (`tuyChinh`): `thangNhuan` `theo-so-thang`|`nua-thang`|`thang-sau` · `menhChuTheo` · `trietLoKongVong` · `luuThang` `dau-quan`|`tieu-han-nguoc`|`tieu-han-thuan`|`tieu-han`.

---

## P13. Hết việc — tìm việc làm tiếp

1. Hỏi user. Không tự mở việc.
2. Danh sách việc đã biết nằm ở `HANDBOOK.md` §8 (17 cách cục không dò, 6/8 cách định杂局 của hạn không dò, 17 câu 论诸星同垣 không dò, 103/225 câu luật chưa khớp lá mẫu nào + độ sáng không xét sao ở tam phương tứ chính, phần còn lại của sách thứ hai cần lá số 十八飛星 — chờ user quyết, thần sát chưa nạp, mobile). Mỗi dòng ghi vì sao chưa làm và bắt đầu từ mục nào của PLAYBOOK.
3. Trước khi khai báo "nguồn không có": grep lại toàn bộ bản thảo trong `docs/tham-khao/raw/` và đọc `SOURCES.md` §5 (ghi sẵn những gì đã tra để không lặp).
