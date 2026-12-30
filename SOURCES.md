# SOURCES — Nguồn dữ liệu & mức độ kiểm chứng

> Cấu trúc dự án (monorepo): `packages/engine` (engine + CLI + data + tests) và
> `apps/be` | `apps/web` | `apps/mobile`. Mọi đường dẫn engine dưới đây tính từ `packages/engine/`.

Nguyên tắc của engine: **mọi bảng tra/rule đều trỏ về một nguồn**, không giá trị nào tự chế.
Ba mức độ tin cậy được đánh dấu rõ:

| Mức | Ý nghĩa |
|---|---|
| **KIỂM CHÉO-ĐỘC-LẬP** | Giá trị được xác nhận bởi hai phép tính độc lập đồng thuận (chi tiết ở §3) |
| **KIỂM-CHÉO-THƯ-VIỆN** | Bảng của engine đối chiếu trùng khớp lunar-typescript 1.8.8 qua test tự động |
| **METHOD-HEURISTIC** | Phương pháp có tham số (trường phái khác nhau có thể chọn khác); cấu hình trong JSON, không phải bảng kinh điển tuyệt đối |

---

## 0. Thống kê & rà soát máy toàn bộ dẫn nguồn (28/12/2026)

`python3 -I packages/engine/scripts/ra-soat-nguon.py [--kiem-url] [--khong-kinh-dich]` so **từng đoạn trích dẫn** trong data và trong các file nghiên cứu với
**đúng bản thảo đã tải về** trong `docs/tham-khao/raw/` (bỏ khoảng trắng, bỏ markup Wikisource; 4 mức: nguyên vẹn → theo câu → bỏ dấu câu/phủ ≥90 % → KHÔNG khớp),
kiểm số dòng ghi, kiểm dẫn chiếu iztro (file + số dòng), đối chiếu chữ Hán Kinh Dịch (`lay-thap-duc.ts`), gom và kiểm tra mọi URL, rồi ghi
**`docs/tham-khao/thong-ke-nguon.md`** (bảng theo nhóm, theo mức kiểm chứng, theo trang cổ thư, theo site Việt, danh sách chỗ cần soát, danh sách URL không trả 200).
Con số dưới đây là bản chép ngày 28/12/2026 (sau đợt 5 + 6 + 7 + 8) — số mới nhất luôn ở file được sinh.

> **Lưu ý bảo mật về `raw/` (rà soát 28/12/2026, quét toàn bộ lịch sử git)**: các trang HTML công khai đã tải về có thể chứa **nhận diện công khai của CHỦ TRANG gốc** (Google API key dạng `AIza…`, OAuth client ID `…apps.googleusercontent.com`, reCAPTCHA site key, Facebook/Zalo App ID) — hiện diện ở 6 trang `lichngaytot.com` + `kaigold.vn` tải đợt 3–4 (khóa browser-side, ai mở trang gốc cũng thấy; **không phải bí mật của dự án** — mã nguồn/data của dự án và lịch sử git đều không có khóa riêng, service account hay file `.env`). Giữ NGUYÊN VĂN theo nguyên tắc bằng chứng `raw/` (2/6 file có sha256 neo trong `tu-binh-tu-vi-nguon-dot4.json`).

| Nhóm kiểm | Kết quả |
|---|---|
| Cổ thư thần sát — 63 chương Wikisource (`than-sat-co-thu.json`) | 110/110 đoạn khớp bản thảo (108 nguyên vẹn, 2 ghép từ câu có mặt đủ: 60 và 24 câu); 327 câu口诀 |
| Cổ thư lấy trên web — 43 mục (`coThuTuWeb`) | 42/42 đoạn nguyên vẹn; 1 mục là ghi nhận "không tìm thấy" (暗箭/暗鏡: đã đếm bằng chương trình trong toàn bộ cổ thư đã tải — 0 lần) |
| Nguồn Việt thần sát (`than-sat-vn-nghien-cuu.json`) | 202 nguồn trên 13 site, 138 trang đã tải làm bằng chứng (`raw/than-sat-vn/`); 202/202 trích khớp (138 nguyên vẹn, 64 ghép từ câu của bảng dạng hàng/cột) |
| Đoạn 「…」 trong `than-sat.json` so với kho cổ thư (Tử Bình + Tử Vi) | 128/128 có mặt (88 sát) |
| Khẩu quyết Tử Vi (12 file data) so với kho 182 file bản thảo | 599 đoạn: 557 nguyên vẹn (387 + 170 sau khi bỏ nhãn nguồn đứng trước), 13 ghép từ câu, 7 khác ở mép/đoạn giải thích bị lược, 6 phủ 97–99 % (trích có lược đoạn chú thích), 15 là lời diễn giải, 1 đoạn lệch đã soát tay (mục "Không Vong": phần Hán nguyên vẹn, đuôi là chú thích của người lập bảng) — **0 không khớp** |
| Trích dẫn trong file nghiên cứu (bước tìm nguồn) | Tử Vi đợt 2: 85/85 nguyên vẹn · Tử Vi đợt 3: 72 nguyên vẹn + 2 ảnh sách gốc (đọc bằng mắt, không so máy được) · Tử Bình đợt 3: 102/102 (92 nguyên vẹn, 10 ngắn) · Tử Vi + Tử Bình đợt 4: 125/125 (124 nguyên vẹn, 1 ngắn) · Tử Bình đợt 4b: 45/45 nguyên vẹn · **Luận vận/năm đợt 5** (`tu-binh-van-nam-co-thu-dot5.json`): 75/75 (74 nguyên vẹn, 1 ngắn; 75/75 số dòng khớp; 75/75 có bản dịch) · **Luận Tử Vi đợt 6** (`tu-vi-luan-co-thu-dot6.json`): 550/550 (547 nguyên vẹn, 3 ngắn; 550/550 số dòng khớp; 550/550 có bản dịch không còn chữ Hán ngoài ngoặc chú thích; 75/75 tiêu đề tiếng Việt khớp file dịch; 4/4 phép ánh xạ hóa khớp) · **Luận Tử Vi bổ sung đợt 7** (`tu-vi-luan-co-thu-dot7.json`): 539/539 trích nằm đúng dòng bản thảo (538 nguyên vẹn, 1 dòng tiêu đề mục 2 chữ); 539/539 có bản dịch không còn chữ Hán ngoài ngoặc; 131 vế chứa 吉/凶 đã soát cát/hung; 6 file dịch theo lô · data `luan-giai-dot7.json`: 539/539 trích khớp file nghiên cứu và bản thảo; 74 tiêu đề + 27 tên mục + 31 nhãn mục tiếng Việt khớp file dịch; bảng cách cục 31 dò được / 17 không dò (+ 8 cách 定杂局 của đại hạn — đợt 8); 12/12 đáp án oracle còn hiện hành với data; có lá mẫu khớp phép giáp nhóm đối xứng (魁钺夹命) · **Luận Tử Vi đợt 8 — bảng luật điều kiện 论诸星同垣** (mục **K3** của `ra-soat-nguon.py`): bảng luật chạy lại trên data khớp 539/539 đoạn; 225 câu có luật (212 luận cung + 6 luật hạn + 7 luật lưu) / 21 câu đơn giản / 17 câu không dò (có lý do); 7 danh mục loại sao đúng số sao; 8 cách của hạn (2 dò / 6 không dò) đủ, tách khỏi cách cục của lá số; điều kiện cần ngữ cảnh năm lưu chỉ nằm trong luật lưu; 12/12 đáp án oracle · **Sách Tử Vi thứ hai — 《紫微斗數》續道藏本** (`tu-vi-luan-co-thu-dot8dao.json`): 43/43 trích nguyên vẹn, đúng dòng bản thảo; 43/43 có bản dịch, 14 ghi chú lỗi chữ của bản in; 7 vế 吉/凶 soát cát/hung; data `luan-giai-dot8-dao.json`: 43/43 khớp file nghiên cứu và bản thảo; 12/12 đáp án oracle |
| Dẫn chiếu iztro | 131/131 đúng file + số dòng |
| Chữ Hán Kinh Dịch so với Wikisource | `lay-thap-duc.ts` thoát 0 |
| Mã sha256 của bản thảo ghi trong data + file nghiên cứu | 3577/3577 là tiền tố của sha256 thật của file (243 file bản thảo) |
| URL được dẫn (data + nghiên cứu + SOURCES.md) | 458 URL khác nhau trên 67 host; kiểm lại còn sống ngày 28/12/2026: 358 trả 200 (1 trong đó là trang chặn), 99 không trả 200 (12 đã chết 404 — trong đó 9 là ảnh bảng gốc trên hocvienlyso.org, đã ghi rõ ở từng mục là "ảnh đã chết"; 7 không kết nối được (archive.org timeout, huyenhocvadoisong.com hết DNS); 75 bị Wikimedia giới hạn 429 tạm khi kiểm lại; 5 chống bot / sai dạng URL (403 ×3, 400 ×1, 521 ×1) — đều có bản thảo đã tải từ trước) — danh sách từng dòng ở mục 9 của file thống kê |

Lần chạy đầu (trước khi sửa) phát hiện **3 lỗi chép trong `sao-tap-quy.json` (4 chuỗi khẩu quyết)**: "Quil Hợi" và "tuất hơi" thay cho "Quí Hợi"/"tuất hợi"
của bản gốc, và "Cách sau cung an Văn Khúc" bị thiếu chữ "an" (2 sao Thai Phụ, Phong Cáo) — đã sửa về nguyên văn của bản thảo đã tải. Các báo động khác
là giả (do markup Wikisource, nhãn nguồn đứng trước trích dẫn, bảng dạng hàng/cột) và được chương trình xử lý đúng chứ không sửa data. Từ đợt 3 mọi chuỗi
dẫn nguồn mới đều được cắt bằng chương trình từ bản thảo và các script nạp (`bo-sung-*.py`, `sinh-than-sat.py`) kiểm lại từng trích trước khi ghi.

Rà soát tay sau đó tìm thêm được một nguồn cổ thư đã nằm sẵn trong kho: bảng **Thiên Khôi / Thiên Việt** (từng "chỉ nguồn Việt — 1 nguồn") trùng原 văn口诀 安天魁天钺诀
của 《紫微斗數全書》卷二 (khớp 10/10 can) → nâng lên "cổ thư + nguồn Việt (khớp)"; đồng thời phát hiện ghi chú cũ "khớp hoàn toàn với Thiên Ất Quý Nhân" sai ở nhóm
Bính/Đinh (全書: 丙丁猪狗位 = Hợi/Tuất; Thiên Ất Quý Nhân: Hợi/Dậu) — đã sửa trong `than-sat.json` (có test).

**Đợt 4 + 4b (27/12/2026) — hai lượt tìm nguồn bổ sung sau rà soát** (`docs/tham-khao/tu-binh-tu-vi-nguon-dot4.json`, `tu-binh-nguon-dot4b.json`; bản thảo `raw/nguon-dot4/`, `raw/nguon-dot4b/`), nạp bằng generator script có kiểm lại từng trích (chuỗi con nguyên vẹn của bản thảo, đúng số dòng, sha256) và so từng Ô bảng với engine (`sinh-than-sat.py`, `bo-sung-thai-tuc.py`, `bo-sung-tu-vi-dot4.py`):

- **Thần sát**: 9 sát từng "chỉ nguồn Việt" nay có cổ thư hoặc ≥2 nguồn hiện đại — Văn Xương (《選擇紀要》 10/10; 《果老星宗》 lệch ô Tân), Quốc Ấn (《果老星宗》 q568 10/10), Tứ Phế (《五行精紀》 + 《協紀辨方書》 10/10), Lưu Hà (《神峰通考》 10/10), Phi Đao (khớp bảng 飛刃/唐符 《果老星宗》 — tên 飛刀 không có trong cổ thư), Phúc Tinh Quý Nhân (《神峰通考》 8/10), Thiên Y (cổ thư 《協紀辨方書》 cho cách KHÁC), Học Sĩ + Thập Linh Nhật (chưa thấy cổ thư; ≥2 nguồn hiện đại 10/10) → **không còn sát nào ở mức "chỉ nguồn Việt"**; thêm sat Thiên Quan Quý Nhân (《淵海子平》); nguồn thứ hai cho Thiên Quan, Quỷ Môn Quan, Tân Đức Sát, Tân Việt Sát loại 1.
- **Tử Bình**: Thai tức thêm nguồn Việt (Lịch ngày TỐT, Phong Thủy Tường Minh) + 4 nguồn Trung (9 ví dụ khớp 9/9); **Thân cung: sửa một lỗi engine** — can của Thân cung phải là can tháng cộng/trừ ĐÚNG khoảng cách tháng tới cung Thân cung, trước đó code gập về bên ngắn (≤ 6 cung) nên sai ở lá 「壬子 癸卯 壬寅 丙午 → 身宫 庚戌」; 3 thí dụ của 3 nguồn (sohu, 163, 新浪) nay khớp (có test).
- **Tử Vi**: nạp sao **Lưu Niên Văn Tinh** (Tử Vi Giảng Minh — Vũ Tiến Phúc; Tập 1 tr.27 sơ đồ + Tập 2 tr.94 chữ; an theo hàng can tuổi; lệch 1 ô Nhâm với thangpham.free.fr); Thiên Quan / Thiên Phúc / Thiên Trù có nguồn CHỮ (口诀 安天官天福貴人訣, 安天廚訣 + bảng ab.newdu, 福山堂 — khớp 10/10); lưu tháng: 4 nguồn chữ đều nói tháng Giêng ở cung **Đấu quân** ("khởi Dần" không có nguồn); Lưu Khôi/Lưu Việt: 4 trang chữ xác nhận an như bản mệnh theo can của hạn/niên.
- **Vẫn không tìm được** (đã tra, ghi để không lặp lại — chi tiết §5 mục 5 và 7): Kiếm Phong Sát theo tuần và Lưu Tinh Hỏa Sát (không có nguồn thứ hai); Phiên Lồng, Ám Kính, Trục Mã, Thiên Thọ, Thai Tinh, Thiên Phú (đợt 4b quét 406 file Việt + web — không có bảng tứ trụ); nguồn tiếng Việt cho Thân cung (tứ trụ); 截空 1 cung của iztro zhongzhou.

**Đợt 5 + 6 (28/12/2026) — hai bộ luận giải mới, cùng quy trình** (cắt máy bằng chương trình → flash dịch → phiên chính đọc đối chiếu → generator sinh data): mục **J** và **K** của `ra-soat-nguon.py` kiểm trích dẫn, số dòng, bản dịch, khoá của `data/rules/van-nam-luan.json` (mục J) và `data/tu-vi/luan-giai.json` (mục K: thêm kiểm tiêu đề tiếng Việt, bảng ánh xạ hóa, hai khoá `斗君`/`岁君` phải rỗng, dòng quy ước giải thích). LỖI 0; 93 chỗ "cần soát tay" là danh sách cũ (trích ghép từ câu của đợt 1–4). Phần kiểm máy KHÔNG phủ được — độ đúng của bản dịch — do phiên chính đọc: đợt 5 sửa 17 chỗ/75 đoạn, đợt 6 sửa 53 chỗ/550 đoạn (chi tiết §2.5, §2.6). **Đợt 7** (cùng quy trình, mục **K2** của `ra-soat-nguon.py`: thêm kiểm trích đúng dòng, cát/hung theo vế, bảng cách cục, tiêu đề tiếng Việt, đáp án oracle còn khớp data): LỖI 0; 96 chỗ "cần soát tay" = 93 cũ + 3 câu thơ đợt 7 dịch tách dòng khác số vế Hán (đã đọc, là lành); phiên chính sửa 61 chỗ/539 đoạn và — nhờ đọc kết quả bản tham chiếu Python trên lá thật — sửa 5 luật cách cục + 1 lỗi đối chiếu + quy tắc câu 论诸星同垣 tự ghép (chi tiết §2.7). **Đợt 8** (mục **K3** của `ra-soat-nguon.py`: chạy lại bảng luật điều kiện trên data và so với `phanTich.luat` đã lưu; kiểm từng câu có luật / không dò, tên sao / chi / can / cung của luật, số sao từng danh mục loại sao, đủ 8 cách của hạn; sách thứ hai: trích đúng dòng, sha256, revid, bản dịch, data khớp file nghiên cứu, đáp án oracle còn khớp data): LỖI 0; 96 chỗ "cần soát tay" giữ nguyên (93 cũ + 3 câu thơ đợt 7); phiên chính lập tay bảng luật 225 câu (31/31 khoối qua kiểm phủ từng ký tự), soát lại 131 câu ghi "mọi cung" với chú của sách (chuyển 19 câu về Mệnh/Thân Mệnh), đọc lại toàn bộ hàm đánh giá điều kiện của oracle (sửa 3 lỗi oracle: tam phương tứ chính báo đúng khi thiếu sao; luật ghi cung Thân chưa từng được đánh giá ở cung Thân; phép giáp nhóm đối xứng không bao giờ khớp) và đọc đối chiếu cả 43 đoạn bản dịch của sách thứ hai (sửa 8 chỗ dịch — trong đó 5 chỗ 吉 dịch thành "lành" thay cho "cát" — và ghi 14 ghi chú về lỗi chữ của bản in) (chi tiết §2.8).

Chương trình KHÔNG kiểm được: (1) độ đúng của việc **gán bảng vào sát/quy tắc** (chỉ kiểm tra chuỗi trích có nằm trong bản thảo, số dòng, url) — phần đó
do người lập bảng đọc và ghi ở `ghiChu`/`trangThai`; (2) nội dung **ảnh** (bảng chụp trong sách); (3) trang web đã thay đổi sau khi tải (kiểm URL chỉ cho biết
còn sống hay không). Danh sách 93 chỗ "cần soát tay" của đợt 1–6 trong file thống kê đều là trích ghép từ câu hoặc trích có lược — đã đọc lại từng dòng.

## 1. Phần thiên văn / lịch pháp — thư viện `lunar-typescript` 1.8.8 (MIT)

Nguồn duy nhất phần engine **mượn** phép tính: <https://github.com/6tail/lunar-typescript>
(bản TypeScript của thư viện lunar của 6tail, đối tác lunar-python/lunar-java/lunar-c#...)

- Đổi lịch dương ↔ âm (kể cả tháng nhuận): `Solar`/`Lunar`.
- Mốc 24 tiết khí: `getJieQiTable()` — tính theo khung giờ UTC+8 (Bắc Kinh). **Đây là phụ thuộc
  duy nhất không thể kiểm chứng offline bằng công thức tay**: mốc tiết khí cần quan sát thiên văn
  hoặc bảng lịch công bố. Lưu ý thực tế: người sinh trong khoảng ≤1 giờ trước/sau ranh giới tiết khí
  nên kiểm chứng riêng — engine tự in cảnh báo khi sinh gần mốc tiết khí.
- Trụ năm/tháng (Exact): ranh giới tại Lập Xuân / tiết khí; trụ ngày & Tý muộn: EightChar `sect=1`
  (ngày đổi tại 23:00 — chuẩn kinh điển, xem §2).

## 2. Các bảng kinh điển — file `packages/engine/data/rules/*.json`

| File | Nội dung | Nguồn kinh điển | Mức kiểm chứng |
|---|---|---|---|
| `can-chi.json` | 10 can, 12 chi, ngũ hành, âm dương, sinh/khắc, Hán-Việt | 《渊海子平》chương can chi — chuẩn chung mọi kinh điển Tử Bình | KIỂM-CHÉO-THƯ-VIỆN (`LunarUtil.GAN/ZHI`) |
| `tang-can.json` | Tàng can 12 chi (chính khí đầu) | 《渊海子平》bảng 藏干 | KIỂM-CHÉO-THƯ-VIỆN (`ZHI_HIDE_GAN`); chi Tỵ có biến thể thứ tự phụ khí 丙戊庚/丙庚戊 — engine theo thư viện, ghi chú trong file |
| `thap-than.json` | 10 định nghĩa thập thần (quan hệ ngũ hành × âm dương) | 《渊海子平》định nghĩa 十神 — suy diễn tất định | KIỂM-CHÉO-THƯ-VIỆN (`SHI_SHEN`) trùng khớp trên mọi fixture; riêng trụ ngày thư viện không định nghĩa (can = nhật can), engine trả "Tỷ Kiên" theo bảng tra Việt Nam |
| `na-am.json` | 30 na âm / 60 hoa giáp | Tam thập na âm thống nhất 《渊海子平》《三命通会》 | KIỂM-CHÉO-THƯ-VIỆN (`NAYIN`) |
| `truong-sinh.json` | Trường sinh thập nhị cung 10 can (vị trí + chiều) | 《渊海子平》五行寄生十二宫 (dương sinh thuận, âm sinh nghịch) | KIỂM-CHÉO-THƯ-VIỆN (`CHANG_SHENG_OFFSET` + `EightChar.getDiShi` trên 12 chi × 5 fixtures). **Ghi chú trường phái**: Tử Bình Chân Thuyền tranh luận chiều nghịch can âm — engine theo phái Uyên Hải Tử Bình (chuẩn phổ biến VN) |
| `vuong-tuong-huu-tu-tu.json` | Vượng Tương Hưu Tù Tử theo nguyệt lệnh | 《渊海子平》旺相休囚死 | KIỂM-CHÉO-THƯ-VIỆN (trùng khớp chuẩn chung qua đối chiếu lá số; thư viện không expose bảng riêng) |
| `gio-chi.json` | Ranh giờ 12 chi + Ngũ Thử Độn | 口诀 "Giáp Kỷ hoàn gia Giáp..." (Uyên Hải Tử Bình) | KIỂM-CHÉO-ĐỘC-LẬP + THƯ-VIỆN |
| `ngu-ho-don.json` | Ngũ Hổ Độn an can tháng + tiết khai tháng | 口诀 "Giáp Kỷ chi niên Bính tác thủ..." | KIỂM-CHÉO-ĐỘC-LẬP + THƯ-VIỆN |
| `dai-van.json` | Hướng đại vận (Dương nam/Âm nữ thuận; Âm nam/Dương nữ nghịch), quy ước 3 ngày = 1 năm | 《渊海子平》阳男阴女顺排 | KIỂM-CHÉO-THƯ-VIỆN (logic `class Yun` của thư viện y hệt); kiểm chứng 4 trường hợp (§3) |
| `tiet-khi.json` | Tên Hán-Việt 24 tiết khí + mã pinyin của thư viện | Chuẩn lịch pháp | đối chiếu khóa runtime của thư viện |
| `tuong-tac-chi.json` | Lục xung, lục hợp (+hóa), tam hợp hội cục, lục hại, lục hình/tự hình | 《渊海子平》《三命通会》 — bảng cặp chuẩn kinh điển | KIỂM-CHÉO-KINH-ĐIỂN (unit test từng cặp); phần "hóa" có biến thể sách — đã ghi chú trong file |
| `tuong-tac-can.json` | Ngũ hợp thiên can (+hóa); thiên khắc suy diễn tất định từ bảng khắc + âm dương | 《渊海子平》天干五合 | KIỂM-CHÉO-KINH-ĐIỂN (unit test) |
| `nhat-can-y-nghia.json` | **METHOD-HEURISTIC** — ý nghĩa/tượng 10 nhật can + trường `manh`/`luuY` | Diễn giải từ chương luận thập can 《渊海子平》+ sách luận VN | METHOD-HEURISTIC (diễn giải mềm) |
| `thap-than-y-nghia.json` | **METHOD-HEURISTIC** — ý nghĩa 10 thập thần + trường `moRong` (mặt mạnh/lưu ý) | Chương luận thập thần 《渊海子平》《三命通会》 | METHOD-HEURISTIC (diễn giải mềm) |
| `truong-sinh-y-nghia.json` | **METHOD-HEURISTIC** — ý nghĩa 12 giai đoạn trường sinh | Chương luận Trường Sinh 《渊海子平》 | METHOD-HEURISTIC (diễn giải mềm) |
| `vuong-tuong-y-nghia.json` | **METHOD-HEURISTIC** — ý nghĩa 5 trạng thái mùa | Chương luận nguyệt lệnh 《渊海子平》 | METHOD-HEURISTIC (diễn giải mềm) |
| `dia-chi-y-nghia.json` | **METHOD-HEURISTIC** — tượng + thiên hướng 12 địa chi | Chương luận địa chi 《渊海子平》+ sách luận VN | METHOD-HEURISTIC (diễn giải mềm) |
| `na-am-y-nghia.json` | **METHOD-HEURISTIC** — ý nghĩa 30 na âm (lớp luận phụ phái Nạp Âm, ghi chú rõ) | Hình tượng tên na âm, truyền thống Nạp Âm 《渊海子平》 | METHOD-HEURISTIC (diễn giải mềm) |
| `to-hop-luan.json` | **METHOD-HEURISTIC** — 5 tổ hợp kinh điển có điều kiện (Thương quan kiến quan, Quan sát hỗn tạp, Tỷ kiếp tranh tài, Sát + Chính Ấn / Thiên Ấn hóa giải); điều kiện dạng dữ liệu (thập thần × vị trí × ngưỡng) | 《渊海子平》: chương luận Thương Quan, Quan Sát hỗn tạp, Tỷ Kiên Kiếp Tài, Ấn | Điều kiện dữ liệu tất định; văn bản luận heuristic |
| `than-cuong-nhuoc.json` | **METHOD-HEURISTIC** — chấm điểm Đắc Lệnh/Đắc Địa/Đắc Thế (trọng số 0.4/0.3/0.3, ngưỡng cường ≥0.5, nhược ≤0.35) | Thuật ngữ cổ điển; công thức chấm điểm là tổng hợp — **không phải bảng kinh điển tuyệt đối** | METHOD-HEURISTIC, cấu hình được |
| `dung-than.json` | **METHOD-HEURISTIC** — chọn dụng thần theo phái Phù Dực (扶抑) | Nguyên tắc cổ; cách chọn ứng viên là heuristic | METHOD-HEURISTIC, cấu hình được |
| `menh-cung.json` | Mệnh cung (命宫): phép an + nguyên văn + ví dụ cổ thư | 《三命通會》卷二 論坐命宮 (zh.wikisource revid 2292392) | **KIỂM-CHÉO-ĐỘC-LẬP**: công thức tự triển khai từ口诀 khớp ví dụ cổ thư (Giáp Tý, tháng 3, giờ Tuất → Đinh Mão) và khớp `EightChar.getMingGong` của thư viện trên mốc sinh tất định |
| `thai-tuc.json` | **Thai tức (胎息/受胎日) = can ngũ hợp + chi lục hợp của TRỤ NGÀY; Thai khí (受氣) = hợp của TRỤ GIỜ** (kèm nạp âm và cờ "có trong tứ trụ"); **Thân cung (身宫)** tứ trụ — sinh bởi `packages/engine/scripts/bo-sung-thai-tuc.py` từ `docs/tham-khao/tu-binh-nguon-dot3.json` (đợt 3) và `tu-binh-tu-vi-nguon-dot4.json` (đợt 4), không gõ tay. | Thai tức/Thai khí: 《五行精紀》卷11【五行胎息气象】「受胎之日，与所生日为天地合」「且先定其生时，遁取时之支合干」 (zh.wikisource revid 10494296) + 福山堂《四柱雜篇》推息元法 + 网易「渊海探心」起息法/起变法; bảng ngũ hợp/lục hợp cắt từ 《神峰通考》. Thai tức (đợt 4): Lịch ngày TỐT (phép + ví dụ + bảng đối chiếu 60 ngày), Phong Thủy Tường Minh (neo trụ ngày), 新浪 谢咏, 算准网 (gọi 息元), 转运盘, 惠定观象 (3 ví dụ). Thân cung: sohu.com「八字胎元、命宫、身宫查法及作用」「子起正月顺查行。生月支上起生时，逆推至酉知身宫」 + 网易 163.com (「身宫同样从子起正月，顺推至生月…逆推至酉」; 「生年五子元遁…顺延至酉为辛干」; 戊戌岁 甲子月 申时 → 辛酉) + 新浪 朴易天下 (「月建天干两头数，顺推逆推干五行」; 坤造 壬子 癸卯 壬寅 丙午 → 身宫 庚戌, 命宫 戊申) + 神机阁 (bản sao của sohu) — chỉ có nguồn web hiện đại, cổ thư tứ trụ chỉ có Mệnh cung | Thai tức/Thai khí: **KIỂM-CHÉO** (cổ thư + nguồn web Việt/Trung; 9 + 3 ví dụ trong nguồn khớp công thức 9/9, 3/3; bảng 60 ngày của Lịch ngày TỐT khớp 57/60 — 3 ô Giáp Ngọ/Giáp Thìn/Giáp Dần ghi Ất thay Kỷ). Thân cung: **METHOD-HEURISTIC** (nguồn chỉ là web hiện đại; 3 thí dụ của 3 nguồn khớp công thức, gồm 1 thí dụ cung đứng TRƯỚC tháng sinh; **sửa lỗi 27/12/2026**: can của Thân cung = can tháng cộng/trừ ĐÚNG khoảng cách tháng (Dần = 1 … Sửu = 12) tới cung Thân cung = can tháng Ngũ Hổ Độn của cung đó — trước đó code gập về bên ngắn ≤ 6 cung nên sai ở lá 壬子 癸卯 壬寅 丙午 → 庚戌; 2口诀 cổ thư về 身宫 thuộc hệ thần số tinh tú, cần vị trí Mặt Trăng — ghi trong `coThuKhacHe`) |
| `than-sat.json` | **88 thần sát Tử Bình + vòng 12 Thái Tuế** (39 cát / 9 trung / 40 hung) — sinh bởi `packages/engine/scripts/sinh-than-sat.py` (không gõ tay). Cát: Thiên Ất Quý Nhân, Thiên Đức, Thiên Đức Hợp, Nguyệt Đức, Nguyệt Đức Hợp, Nguyệt Không, Thiên Xạ, Thiên Hỷ (Thiên Hỷ Thần), Đức Quý Nhân (Đức), Tú Quý Nhân (Tú), Tam Kỳ Quý Nhân, Thái Cực Quý Nhân, Văn Xương Quý, Văn Tinh Quý, Thiên Ấn Quý, Thiên Phúc Quý Nhân, Học Đường, Từ Quán, Lộc Thần, Kim Dư, Tướng Tinh, Văn Xương, Thiên Y, Quốc Ấn Quý Nhân, Phúc Tinh Quý Nhân, Thiên Khôi / Thiên Việt, Học Sĩ (Học Đường theo can ngày), Nhật Quý, Nhật Đức, Chính Ấn (thần sát), Thập Linh Nhật, Loại Tài Sát (U Vi Sát), Kho Đầu Tài, Phan An, Dự Sát; **đợt 3:** Tân Đức Sát 旌德煞, Tân Việt Sát (loại 1 — chi năm → chi giờ) 旌鉞煞, Thiên Quan (天官 quý nhân — theo can năm); **đợt 4b:** Thiên Quan Quý Nhân (天官貴人 《淵海子平》 「天官遁甲入羊裙」 — bảng KHÁC 天官貴 《五行精紀》, tra can ngày). Trung: Dịch Mã (Trạch Mã), Hoa Cái, Khôi Cang, Hồng Diễm, Âm Dương Sát, Lôi Đình Sát, Tài Hội Sát, Tam Công Sát, Kho Đầu Quỷ (Hiên Xa Sát). Hung: Đào Hoa, Kiếp Sát, Vong Thần, Lục Ách, Tai Sát, Ám Kim Đức Sát, Cô Thần, Quả Tú, Thiên La Địa Võng, Câu Giáo Sát, Lục Giáp Không Vong, Thập Ác Đại Bại, Nguyên Thần, Âm Dương Xô Lệch, Bát Chuyên, Cửu Xú, Cô Loan Quá Xước, Tự Võng Sát, Thiên Hình Sát, Quá Kiếm Sát, Nhật Nhẫn, Kim Thần, Dương Nhận, Tứ Phế, Lưu Hà, Phi Đao, Nguyệt Sát, Thiên Đồ Sát, Kích Phong Sát, Trạch Mộ Sát, Phá Sát, Tân Việt Sát (loại 2 — theo chi năm), Mộ Sát, Thiên Hỏa Sát, Đại Hao, Tiểu Hao, Phù Trầm Sát (vị trí bước 1); **đợt 3:** Kiếm Phong Sát (theo tuần của năm) 劍鋒煞, Quỷ Môn Quan 鬼門關, Lưu Tinh Hỏa Sát 流星火煞. | (1) 《三命通會》《淵海子平》《五行精紀》… trên zh.wikisource.org — nguyên văn trong `docs/tham-khao/than-sat-co-thu.json` (63 chương, 327 chuỗi đã đối chiếu máy với wikitext thô, kèm revid từng trang; bản thảo `docs/tham-khao/raw/than-sat-co-thu/`) + 43 mục cổ thư lấy trên web ở đợt 2 (khóa `coThuTuWeb`, bản thảo `docs/tham-khao/raw/than-sat-co-thu-web/`); (2) nghiên cứu bảng tra tiếng Việt 26–27/12/2026 `docs/tham-khao/than-sat-vn-nghien-cuu.json` (đợt 1 + đợt 2: `thanSat` / `themNgoaiDanhSach` / `khongTimThay` / `coThuTuWeb`; bằng chứng `docs/tham-khao/raw/than-sat-vn/`); (3) kaigold.vn 25/12/2026; (4) **đợt 3** `docs/tham-khao/tu-binh-nguon-dot3.json` — 《五行精紀》《三命通會》(Wikisource + 圖書集成)《選擇紀要》《星命溯源》 và 1 trang phatgiao.org.vn, bản thảo `docs/tham-khao/raw/than-sat-dot3/`; 6 sat mới đều có bảng lập lại từ nguyên văn + đối chiếu máy | Mỗi sát ghi `capDo` (5 mức): **32 "cổ thư + nguồn Việt (khớp)"**, 13 "cổ thư + nguồn Việt (có chỗ lệch)", 33 "chỉ cổ thư", 4 "chỉ nguồn Việt (≥2 nguồn)", 5 "chỉ nguồn Việt (1 nguồn)" (27/12/2026). Builder SO MÁY bảng cổ thư với bảng nguồn Việt và ghi kết quả vào `bienThe` (vd "khớp 12/12"); dị bản giữa các cổ thư cũng ghi trong `bienThe`. Không Vong: KIỂM-CHÉO-THƯ-VIỆN (`getDayXunKong`, 60 ngày). `src/than-sat.ts` chỉ là máy thực thi, KHÔNG chứa giá trị bảng. Vòng 12 Thái Tuế: 19 nguồn đồng thuận, 6/12 vị trí khớp 《三命通會》卷三. Sát chưa nạp + lý do: §5 mục 5. |

### Luận giải tự động (`src/engine/luan-giai.ts`) — bản chi tiết

- `buildLuanGiai(chart)` sinh **~23 đoạn luận** tiếng Việt **từ dữ kiện đã tính + bảng ý nghĩa trên**;
  mỗi đoạn ghi `ruleId` (truy vết về file rules) và `loai`: `data` (dẫn bảng kinh điển tất định)
  hoặc `heuristic` (diễn giải mềm METHOD-HEURISTIC).
- Cấu trúc mục: nhật can (+mạnh/lưu ý) → nguyệt lệnh (trạng thái mùa + giai đoạn trường sinh của
  nhật can tại nguyệt chi) → cường/nhược + dụng thần + **định hướng hành động** → đắc địa (nhật can
  tại 4 chi) → 8 mục từng trụ (thiên can và địa chi **tách riêng**: thập thần mở rộng, tượng chi,
  tàng can, trường sinh, na âm có ý nghĩa) → tương tác chi (hội/bán hợp, lục hợp, xung, hại, hình,
  tự hình) → tương tác can (ngũ hợp + thiên khắc suy diễn tất định) → **đủ 8 đại vận** (mỗi vận quan
  hệ với dụng thần) → **lưu niên năm hiện tại** (nằm vận nào, hành năm so dụng thần, chi năm có trùng
  tứ trụ) .
- Đoạn đại vận chỉ cho **định hướng quan hệ với dụng thần** (trợ/phản/trung tính), không phán
  chi tiết — phần này cần soi trụ gốc, đã ghi chú trong văn bản.
- CLI: thêm cờ `--luan` để in luận giải; `--json` luôn chứa field `luanGiai`.

### Tự sự cho người đọc (`chart.tuSu`, `buildTuSu`)

- Lớp **ngôn ngữ thường ngày** tổng hợp mọi dữ kiện đã tính thành 6 đoạn văn xuôi: bản chất
  (thập thần nổi bật + mật độ ngũ hành — đếm trên số vị trí động theo tàng can), việc làm &
  sự nghiệp (theo tỉ lệ nhóm Quan/Ấn/Tài năng), tài lộc (Chính/Thiên Tài + cảnh báo tỷ kiếp),
  gia đạo (nhật chi + trụ thời + hướng đại vận), **tổ hợp cổ thư** (kích hoạt có điều kiện từ
  `to-hop-luan.json`), vận trình & lời nhắc (vận gần dụng thần nhất + lưu ý lưu niên + disclaimer).
- Mọi mệnh đề đều suy từ dữ kiện chart đã tính — narrative không thêm nhận định ngoài data;
  kết thúc bằng disclaimer rõ ràng ("bản đồ địa hình, không phải lời tiên đoán chắc nịch").
- JSON: `chart.tuSu` (Web render ở card "Tự sự — đọc cho bạn", Luận giải chuyên sâu bên dưới);
  CLI `--luan` in TỰ SỰ trước, chuyên sâu sau.

### 2.1 Module Kinh Dịch 64 quẻ (`data/kinh-dich/` + `src/kinh-dich.ts`)

- **Thuộc hệ Kinh Dịch, KHÔNG thuộc Tử Bình cốt lõi** — module độc lập, không dùng trong
  `buildChart()`. (Nhiều app gắn "quẻ vận" như tính năng phụ; muốn nối sau thì làm tầng riêng.)
- `bat-quai.json`: 8 trigram (tên, tượng, ngũ hành bát quái, 3 hào nhị phân từ dưới lên,
  thành viên gia đình) — chuẩn kinh điển Thuyết Quái truyện.
- `que-64.json`: 64 quẻ thứ tự Văn Vương — cấu trúc trigram dưới/trên + tên Hán **đối chiếu
  Wikipedia tiếng Việt bài "Kinh Dịch" (truy cập 22/12/2026, khớp 100%)**; đại ý từng quẻ từ
  bài "Ý nghĩa cơ bản của 64 quẻ trong Kinh Dịch" — tuvisaigon.vn (truy cập 22/12/2026).
- Module tính 6 hào **tự động từ cấu trúc trigram** (tránh gõ tay 384 hào — 0 lỗi chép);
  test khóa: đủ 64 số, mỗi cặp trigram dùng đúng 1 lần, 8 quẻ thuần đúng vị trí, hào quẻ
  Càn/Khôn/Ký Tế/Vị Tế, khứ hồi tra-hào ↔ tra-số, quẻ hỗn hợp KHÔNG gán ngũ hành (tránh suy đoán).
- Chữ Hán của quẻ từ · đại tượng · hào từ · tiểu tượng **không gõ tay**: sinh bởi
  `packages/engine/scripts/lay-thap-duc.ts` từ wikitext zh.wikisource.org (MediaWiki API, revid từng trang),
  bản thảo gốc lưu ở `docs/tham-khao/raw/kinh-dich/`. Chạy lại `npx tsx packages/engine/scripts/lay-thap-duc.ts`
  để đối chiếu dữ liệu đang nạp với nguồn (lệch một ký tự → báo, thoát mã 2).

### 2.1.1 Thập Dực (十翼) — `data/kinh-dich/thap-duc.json` (27/12/2026)

| Nội dung | Số lượng | Trang Wikisource |
|---|---|---|
| Thoán truyện 彖曰 | 64/64 quẻ, 68 đoạn, 3.641 chữ | 64 trang `周易/<quẻ>` (mục 彖曰) |
| Văn ngôn 文言 | 2/2 quẻ (Càn 28 dòng chia 4 tiết, Khôn 7 dòng) | `周易/乾`, `周易/坤` |
| Hệ Từ thượng / hạ | 12 + 9 chương | `易傳/繫辭上`, `易傳/繫辭下` |
| Tự Quái · Thuyết Quái · Tạp Quái | 2 · 11 chương · 2 bản (一篇 + 校詁版) | `易傳/序卦`, `易傳/說卦`, `易傳/雜卦` |

- **Đối chiếu chéo**: Thoán & Văn ngôn so chuỗi chữ Hán (bỏ dấu câu) với trang tổng hợp `周易/彖`, `周易/文言`
  — một bản hiệu đính khác trên Wikisource; 16 chỗ chữ dị nhau được ghi trong `dibanThoanVanNgon` (vd 大和/太和,
  橈/撓, 征/徵; trang tổng hợp có chỗ chép nhầm như 因 thay 困). Trang tổng hợp `周易/小象` chép bằng chữ giản thể
  nên không dùng để so. Chú dị bản trong từng trang (`{{另|A|B}}`, `{{*|…}}`) được tách vào trường `ghiChu`,
  nguyên văn giữ chữ A của bản chính. Bản chính Wikisource cũng còn lọt chữ giản thể ở chỗ không có chú dị bản — đã thấy:
  tiểu tượng quẻ 29 坎 hào 4 "剛柔**济**也" (các bản 王弼/朱熹 chép 際) — engine giữ đúng chữ của nguồn, không tự sửa.
- **Lỗi dữ liệu phát hiện & sửa khi đối chiếu (27/12/2026)** — bản nạp ngày 25/12 lấy qua bước làm sạch thủ công:
  quẻ 13 tiểu tượng 六二 "同**大**于宗" → "同**人**于宗"; quẻ 54 hào 5 nhãn "九五" → "**六五**" (hào âm);
  quẻ 64 hào từ 九四 bị rơi chữ → "三年有賞于**大**國"; quẻ 11 tiểu tượng lọt chữ giản thể "城**复**" → "城**復**";
  quẻ 7 "畜眾" → "畜衆", quẻ 14 "大車" → "大轝" (theo bản chính + ghi dị bản "另作車");
  2 chỗ 无/無 theo đúng từng trang. Test `tests/thap-duc.test.ts` khoá các lỗi này.
- **Dịch Việt** (trường `viet`, `tieuTuongViet`, `queTu`, `daiTuong`): DỊCH THAM KHẢO (DICH-THAM-KHAO) do người phiên dịch
  trong dự án dịch, đối chiếu 周易注 (王弼) / 周易正義 (孔穎達) / 周易本義 (朱熹) trên Wikisource; thuật ngữ 吉/凶 = cát/hung
  (**user chốt 27/12/2026**). Test `tests/kinh-dich.test.ts` khóa quy ước trên toàn bộ bản dịch: mọi dòng có 吉 phải chứa "cát",
  mọi dòng có 凶 phải chứa "hung" — ngoại lệ duy nhất 吉人 "người lành" (Hệ Từ hạ, không phải lời phán đoán).
  Nạp bằng `lay-thap-duc.ts --dong-bo --nhap-dich` (chỉ nhận khi chữ Hán khớp tuyệt đối với nguồn); đầu vào sinh bởi
  `lay-thap-duc.ts --xuat-nhap-dich`; test `tests/thap-duc.test.ts` khóa input/output đồng bộ với dữ liệu.
  **Trạng thái 27/12/2026 — đã dịch đủ và đã hiệu đính lại toàn bộ** (bản thô ngày 25/12 là dịch máy, có lỗi thật như 輿尸 "chở
  thiếp", 屯其膏 "bôi trơn bị vón", 失得勿恤 "mũi tên trở về"): Thoán truyện 68/68 dòng · Văn ngôn 35/35 · Hệ Từ thượng 25/25 ·
  Hệ Từ hạ 35/35 · Tự Quái 63/63 · Thuyết Quái 50/50 · Tạp Quái 32/32 (cả hai bản) = **308/308 dòng Thập Dực**;
  hào từ **386/386**; tiểu tượng **386/386**; quẻ từ + đại tượng **128/128**. Mỗi phần dịch tự kiểm: JSON hợp lệ, đủ phần tử,
  chữ Hán trùng khớp tuyệt đối với đầu vào, bản dịch không lẫn chữ Hán. Các chỗ phải chọn cách hiểu giữa các bản chú được ghi
  trong ngoặc ngay trong bản dịch. Dị bản bản gốc Wikisource phát hiện khi dịch: 大有 九四 hào từ 尫 / tiểu tượng 彭.
  **Rà nhất quán thuật ngữ (27/12/2026 — XONG)**: bảng `docs/tham-khao/dich-thap-duc/thuat-ngu-chuan.md` lập bằng chương trình quét 1.208 dòng có dịch (61 thuật ngữ: chữ Hán → cách dịch chuẩn bắt buộc, cách phụ chấp nhận được; 23 thuật ngữ nhiều nghĩa giữ nguyên, không ép thống nhất). Sửa **164 dòng** (172 phép thay chuỗi, chỉ trường tiếng Việt, chữ Hán giữ nguyên tuyệt đối) ở 18/21 file `output/` — nhật ký từng dòng `nhat-ky-sua-thuat-ngu.md`; nạp lại vào data bằng `lay-thap-duc.ts --dong-bo --nhap-dich`. Kiểm lại trên nội dung BE trả về (64 quẻ + 5 truyện): không còn 吉/凶 dịch bằng "tốt/xấu"; 20 từ "tốt/xấu" còn lại là nghĩa thường (xấu hổ 恥, tốt đẹp 嘉/善, ngựa tốt 良馬, tiếng tốt 譽).
  Riêng cát/hung đã rà xong ngày 27/12 trên 1.211 dòng (287 chữ 吉, 117 chữ 凶): sửa 12 dòng còn dịch 吉 là "tốt" hoặc bỏ quên,
  凶 là "mang họa" / "việc không may"; sửa ở `output/` rồi nạp lại. Các "tốt/xấu" còn lại là nghĩa thường (xấu hổ 慚, tốt đẹp 嘉/善, ngựa tốt 良馬).
- Truy xuất: `thoanTruyenCua(que)`, `vanNgonCua(que)`, `truyenDocLap(id)` trong `src/kinh-dich.ts`; báo cáo năm
  trả `thoanHan` (quẻ gốc + quẻ biến) và hiển thị ở mục Quẻ năm; CLI `--que <1-64>`, `--truyen <id>`.

### 2.2 Kiến trúc đa loại lá số (`src/engine/loai-la-so.ts`)

- `CAC_LOAI_LA_SO` — danh mục nguồn sự thật cho UI: Tử Bình và Tử Vi Đẩu Số (cả hai sẵn sàng;
  Tử Vi toàn tập — xem §2.3).
- `lapLaSo(input)` — điểm vào duy nhất theo `input.loai` (mặc định tu-binh); loại lạ ném
  `LoaiLaSoChuaHoTroError`. Mọi loại đều nhận dương hoặc âm lịch (engine tự chuyển) + múi giờ.

### 2.3 Engine Tử Vi Đẩu Số toàn tập (`data/tu-vi/*.json` + `src/tu-vi.ts` + `src/tu-vi/`)

12 file dữ liệu, **130 mục = 126 sao + 4 nhãn tứ hóa** (124 sao an mặc định + 2 sao TÙY CHỌN Triệt Lộ/Không Vong); mỗi sao mang `khoQuyet` (nguyên văn), nguồn,
`nguonIztro`, ví dụ và ghi chú — **sau đợt 2 (27/12/2026) không mục nào còn thiếu `khoQuyet`** (trước đợt 2 có 19 mục null). Mọi口诀 đều dẫn trang giáo trình đã tải về
(`docs/tham-khao/raw/tu-vi-giao-trinh/`, 34 trang, truy cập 27/12/2026 00:11–00:41 GMT+7).

| File | Nội dung | Nguồn |
|---|---|---|
| `tu-vi.json` | An Mệnh/Thân (công thức tháng∓giờ), ngũ hành cục = nạp âm cung Mệnh, an Tử Vi theo cục | Giáo trình **"Tự học Tử Vi Đẩu Số" (Minh Tuệ, hocvienlyso.org)** đăng tại tuvisaigon.vn — Bài 1, 5, 6, 7, 8 |
| `sao-theo-cuc.json` | 14 chính tinh + bảng đối chiếu cục (chép nguyên văn bảng chữ của giáo trình) | Bài 7, 8 |
| `sao-phu-tinh.json` | 8 phụ tinh (Tả Hữu, Văn Xương, Văn Khúc, Khôi Việt, Lộc Tồn, Thiên Mã) + 6 lục sát (Kình Đà, Hỏa Linh, Không Kiếp) | Bài 9, 13, 14 |
| `sao-tap-quy.json` | 49 tạp quỹ (Hồng Loan, Thiên Hỷ, Hoa Cái, Thiên Hình, Thiên Diêu, Thiên La Địa Võng, Quốc Ấn…, + **Lưu Hà** 流霞 đợt 2, + 2 sao tùy chọn **Triệt Lộ** 截路 / **Không Vong** 空亡 đợt 3 — chỉ an khi bật `tuyChinh.trietLoKongVong`) | Bài 10, 13, 14, 15, 16 + cổ thư Toàn Tập (§58 cho Lưu Hà) + cổ thư 《紫微斗數全書》卷二 安截路空亡诀 / 安旬中空亡诀 / 安斗君诀 (đợt 3) |
| `sao-vong-12-cung.json` | 4 vòng × 12 = 48: Trường Sinh, Bác Sĩ, Thái Tuế, Tướng Tinh | Bài 9, 15 + trang "Vòng Thái Tuế – thập nhị vận niên" |
| `tu-hoa.json` | Tứ hóa Lộc–Quyền–Khoa–Kỵ theo can năm | Bài 10 + cổ thư Toàn Tập phần 1 §21 |
| `dai-han-luu-nien.json` | Hướng đại hạn theo dương nam/âm nữ, tuổi khởi hạn, 12 cung hạn; lưu niên (đổi theo Tết âm lịch); **đợt 3: `luuDaiHan` — lưu đại hạn (Lưu Niên Đại Hạn)**: năm 1 = cung gốc; năm 2 và 4 = cung xung chiếu; năm 3 = xung chiếu ∓1 (dương nam/âm nữ lùi, âm nam/dương nữ tiến); năm 5–10 mỗi năm một cung thuận/nghịch; năm 10 về cung gốc — kèm 7 khối nguyên văn, 7 thí dụ, 2 ảnh sách gốc | Đại hạn: cổ thư **"Hợp tịnh Thập Bát Phi Tinh sách thiên Tử Vi Đẩu Số toàn tập (phần 1)"** mục 49 "Định Đại Hạn" (tuvisaigon.vn) + Bài 2. Lưu đại hạn: truyền thống Việt — sách **Tử Vi Đẩu Số Tân Biên** (Vân Đằng Thái Thứ Lang) qua 5 văn bản: hocvienlyso Chương 7 (+ bản sao sonchu.vn), lyso.vn (bản chép sách + 2 ảnh), tuvi.cohoc.net (Anh Việt), tuvihiendai.vn/huyenhocvietnam.vn §8.4, sonchu.vn Chương 17 — 6/7 thí dụ khớp cả 55 giá trị, 1 thí dụ lệch quy tắc (ghi là nguồn mâu thuẫn); **không có** trong iztro lẫn cổ thư Wikisource đã lưu |
| `thang-nhuan.json` | Quy ước tháng nhuận (**3 chế độ** — thêm `thang-sau` 27/12/2026) và giờ Tý muộn | Toàn bộ 34 trang giáo trình KHÔNG nêu cách tính tháng nhuận; nguồn chữ cho cả 3 cách (lichngaytot.com, 《紫微斗数精成》) ghi ở `cheDo[*].nguon` — nạp bởi `packages/engine/scripts/bo-sung-thang-nhuan-dot3.py`, xem mục Tháng nhuận dưới |
| `menh-than-chu.json` | Mệnh chủ (命主) / Thân chủ (身主): 12 chi → sao. Mệnh chủ tra theo **chi năm sinh** (mặc định) hoặc **chi cung Mệnh** (phương án thay thế, trả kèm `phuongAnKhac`) — hai bảng là cùng một ánh xạ, chỉ khác chi dùng để tra; Thân chủ theo chi năm sinh | Cổ thư 《紫微斗數全書》卷二 安命主 / 安身主 (zh.wikisource revid 1963110); Toàn Tập (QNB) §29–30; hocvienlyso Chương 4 (38)(39) + "Bàn về Mệnh chủ – Thân chủ"; 福山堂; ncc.com.tw 安星訣 |
| `do-sang.json` | Độ sáng 7 mức Miếu/Vượng/Đắc/Lợi/Bình/Bất/Hãm (232 ô, khớp iztro 232/232; cổ thư có thêm Lộc Tồn ở 8 chi); bảng chữ cổ thư chép nguyên văn (`bangNguyenVan`) + bảng đối chiếu | Bảng 庙/旺/得地… cuối 安身命例, 《紫微斗數全書》卷二 (revid 1963110); định nghĩa mức: Minh Tuệ bài 17 |
| `tieu-han-luu-dieu.json` | Tiểu hạn (小限): cung khởi theo nhóm chi năm, 1 tuổi mụ, nam thuận nữ nghịch, chu kỳ 12 năm; 11 lưu diệu của năm (Lưu Khôi/Việt/Lộc/Kình/Đà/Xương/Khúc/Mã/Loan/Hỷ/Niên Giải); lưu tứ hóa theo can năm; **đợt 3:** lưu tinh truyền thống Việt (Lưu Thiên Khốc, Lưu Thiên Hư, Lưu Tuần, Lưu Triệt) + mục `xacNhan` so máy Chương 39 với lưu diệu/vòng Thái Tuế; **bổ sung đợt 3:** nguồn thứ hai lasotuvi.com.vn (2025), cổ thư đối chiếu 安丧门白虎吊客官府四飞星诀 / 安天哭天虚星诀, dị bản 起天哭例 của 《全集》 và hai cách an Lưu Triệt (theo can năm — engine — hay theo tháng); **đợt 4b:** 4 trang chữ xác nhận Lưu Khôi/Lưu Việt (và Lộc/Kình/Đà) an như BẢN MỆNH theo thiên can của hạn/niên — không có bảng riêng | 安小限诀 / 安童限诀, 安流禄流羊流陀诀 《紫微斗數全書》卷二; Toàn Tập §50–51, §53, §56–57; hocvienlyso Chương 8, Chương 39, Chương 4 (44)(45); ncc.com.tw 起小限訣; Chương 39 + Phong Nguyên (lưu tinh) + lasotuvi.com.vn 2025 (nguồn thứ hai) + 《紫微斗數全書》卷二 四飞星诀 / 天哭天虚星诀 |
| `dau-quan-luu-thang.json` | **Đấu quân (斗君) + lưu tháng (流月)** của năm lưu niên: tháng Giêng tại cung Đấu quân = chi năm xem − (tháng sinh − 1) + giờ sinh; 12 tháng đi thuận, mỗi cung một tháng; 3 biến thể khởi từ cung tiểu hạn (Chương 9) chọn bằng `tuyChinh.luuThang`; **đợt 3:** `thangNhuan` (3 cách xử lý tháng nhuận, mỗi cách có dẫn nguồn) và `luuNhatLuuThoi` — **lưu nhật (流日)**: cung lưu tháng kể mùng 1, thuận mỗi cung 1 ngày; **lưu thời (流时)**: cung lưu ngày kể giờ Tý, thuận mỗi cung 1 giờ; **đợt 4b:** 4 nguồn chữ (hocvienlyso, 99986luck.com, chinazwds.com, 《紫微斗数精成》) xác nhận tháng Giêng ở cung ĐẤU QUÂN — không có nguồn nào nói khởi Dần | Cổ thư 《紫微斗數全書》卷二 安斗君诀 「于流年太岁宫起正月逆至本生月，又从本生月起子顺数至本生时安斗君」 (zh.wikisource revid 1963110, dòng 145–149; khớp iztro `horoscope().monthly`) + giáo trình Bài 15, Toàn Tập §52; biến thể: hocvienlyso Chương 9; **đợt 3:** tháng nhuận — 《紫微斗数精成》 (国学典籍网 ab.newdu.com: 斗君流月 chia đôi tháng nhuận) vs lichngaytot.com (coi là 1 tháng); lưu nhật — hocvienlyso Chương 10 + 《紫微斗数精成》 定流日; lưu thời — 《紫微斗数精成》 定流时 + lichngaytot.com |

- **Mâu thuẫn nguồn đã xét**: ví dụ Bài 6 (tháng 4 giờ Ngọ → Mệnh Hợi, đếm thuận giờ) mâu thuẫn Bài 1 — engine
  chọn Bài 1 vì khớp bài thơ Thân cư 12/12 giờ + trùng chuẩn cổ Trung Hoa; ghi chú trong data file.
- **Đối chiếu độc lập với iztro 2.7.1** (MIT, tag v2.7.1, commit `1a7f2a9e…`; mã nguồn lưu ở `docs/tham-khao/raw/iztro/`;
  engine KHÔNG import iztro lúc chạy — chỉ dùng trong test). Test `tests/tu-vi-full.test.ts` (seed 20261226), bộ mốc
  352 lá × 12 cung = 4.224 cung (300 mốc ngẫu nhiên, 10 can năm, 42 lá tháng nhuận, 26 lá giờ 23): Mệnh/Thân/cục, tập tên sao
  tại từng cung, tứ hóa, đại hạn từng cung, lưu niên (12 cung lưu, vòng Thái Tuế, vòng Tướng Tinh, tuổi mụ, cung hạn) —
  **0 lệch**; tháng nhuận 0 lệch ở cả hai chế độ.
  **Đợt 2 (27/12/2026)** — `tests/tu-vi-dot2.test.ts` (18 test) so thêm trên 304 lá (1940–2030, bước 5 năm × 4 tháng × 4 giờ × 2 giới): Mệnh chủ (cả hai cách tra)
  và Thân chủ với `algorithm='zhongzhou'`; độ sáng 14 chính tinh (đủ 12 chi) + ≥198 ô; tiểu hạn 3 năm/lá với `horoscope().age`; 11 lưu diệu + lưu tứ hóa với
  `yearly.stars`/`yearly.mutagen` — **0 lệch**; riêng ví dụ cổ thư và thí dụ Minh Tuệ kiểm tay trong test (Mệnh Ngọ → Phá Quân; Đinh Mão → Lưu Hà ở Thìn).
  **Đợt 4 + 4b (27/12/2026)** — `tests/tu-vi-dot4.test.ts` (4 test): sao Lưu Niên Văn Tinh an theo can năm khớp bảng Tử Vi Giảng Minh (10 can); Thiên Quan/Thiên Phúc/Thiên Trù có khẩu quyết + bảng nguồn chữ; lưu tháng 4 nguồn "tháng Giêng ở cung Đấu quân"; Lưu Khôi/Lưu Việt +5 nguồn. Thần sát/Thai tức/Thân cung đợt 4: xem test trong `than-sat.test.ts` (59 test) và `thai-tuc.test.ts` (7 test).
  **Đợt 3 (27/12/2026)** — `tests/tu-vi-dot3.test.ts` (13 test): lưu tháng khớp iztro `horoscope().monthly` trên 304 lá × 3 năm × 12 tháng (10.944 ô, 0 lệch);
  người sinh tháng nhuận sau ngày 15 (5 năm × 2 giờ × 2 giới): chế độ `nua-thang` khớp iztro 240/240 ô, chế độ mặc định lệch đúng 1 cung;
  Triệt Lộ/Không Vong (khi bật) khớp iztro mặc định trên 304 lá; 旬中空亡 cổ thư = Tuần Không của engine trên 60 cặp can chi; thí dụ trong nguồn: Chương 39
  (năm Mùi → Lưu Thiên Khốc Hợi, Lưu Thiên Hư Sửu), Phong Nguyên (Giáp Dần → Lưu Tuần Tý Sửu, Lưu Triệt Thân Dậu).
- **Khác biệt trường phái (engine theo giáo trình, iztro làm khác — test kiểm đúng quan hệ này)**: Hỏa Tinh – Linh Tinh
  đổi chiều theo dương nam/âm nữ (iztro luôn thuận); Giải Thần an cùng Phượng Các (iztro theo tháng); Triệt Không theo tháng
  (iztro + cổ thư §39 theo can năm bằng Triệt Lộ + Không Vong — 3 nhóm can giữa của engine là suy diễn, ghi trong `ghiChu`; từ đợt 3 bản cổ thư
  安截路空亡诀 có sẵn qua tùy chọn `trietLoKongVong`);
  Tuần Không 2 cung (iztro 1 cung); Hóa Khoa tuổi Nhâm = Thiên Phủ (iztro: Tả Phụ).
- **Tháng nhuận**: giáo trình không nêu → engine giữ quy ước sẵn có làm mặc định và thêm chế độ lựa chọn, ghi kết quả ở
  `lsv.thangNhuan`, `lsv.quyUocThangNhuan`: `theo-so-thang` (mặc định: tháng nhuận n tính như tháng n; = iztro `fixLeap=false`)
  và `nua-thang` (ngày 1–15 tính tháng n, từ 16 tính tháng n+1; = iztro `fixLeap=true`).
  **Nguồn chữ (đợt 3 + rà soát 27/12/2026)**: lichngaytot.com — "tháng nhuận … vẫn coi là 1 tháng" (= `theo-so-thang`); 《紫微斗数精成》 (国学典籍网) — với 斗君流月 thì
  chia đôi tháng nhuận (= `nua-thang`), nhưng với MỆNH BÀN thì 「在排命盘时，凡遇闰月出生的，作下一个月来推排，例如闰一月出生作二月来推排命盘」 → chế độ thứ ba
  **`thang-sau`** (tháng nhuận n luôn tính là n+1; iztro không có). Nạp bởi `packages/engine/scripts/bo-sung-thang-nhuan-dot3.py` (cắt nguyên văn từ bản thảo, chạy lại được); chọn bằng
  `tuyChinh.thangNhuan` / CLI `--thang-nhuan theo-so-thang|nua-thang|thang-sau`; mặc định không đổi.
- **Nguồn đợt 2 (27/12/2026)**: 19 mục trước đây `khoQuyet: null` (cả vòng Tướng Tinh và Phi Liêm, Thiên Đức, Nguyệt Đức, Niên Giải, Thiên Vu,
  Thiên Nguyệt, Âm Sát) nay đều có `khoQuyet` + nguồn văn bản: nghiên cứu `docs/tham-khao/tu-vi-nguon-dot2.json` (cổ thư 《紫微斗數全書》卷一/二/三 +
  《全覽》 lấy qua API Wikisource kèm revid, bản dịch Toàn Tập, hocvienlyso, ncc.com.tw, 108s.tw, 福山堂; mọi `trich` là chuỗi con cắt bằng chương trình
  từ bản thảo `raw/tu-vi-co-thu/`, `raw/tu-vi-giao-trinh/`). Nạp vào data bằng `packages/engine/scripts/bo-sung-tu-vi-dot2.py` (chép nguyên văn, chạy lại được).
  Chỗ đáng chú: vòng Tướng Tinh và Thiên Vu/Thiên Nguyệt/Âm Sát/Phi Liêm (theo chi năm) KHÔNG có trong cổ thư Wikisource — nguồn là các trang khẩu诀
  (ncc, fushantang, 108s) + bản dịch Chương 4, trùng chú thích trong mã iztro; Nguyệt Đức cổ thư Toàn Thư khởi từ **Tý** còn Toàn Tập/Chương 4/iztro khởi từ **Tỵ**
  — engine giữ Tỵ (đang dùng, = iztro), lệch ghi trong `ghiChu`; Lưu Hà 流霞 có hai biến thể khác nhau ở can Đinh/Canh — engine theo bảng có thí dụ kiểm được
  (Bài 10 Minh Tuệ: Đinh Mão → Lưu Hà ở Thìn), biến thể kia ở `bienThe`.
- **Nguồn đợt 3 (27/12/2026)** — `packages/engine/scripts/bo-sung-tu-vi-dot3.py` (chép nguyên văn bằng chương trình, chạy lại được): ba口诀 cổ thư trong
  《紫微斗數全書》卷二 (zh.wikisource revid 1963110) trước đó chưa dùng: 安斗君诀 (→ lưu tháng), 安截路空亡诀 「甲己申酉宫…」 (→ 2 sao tùy chọn, khớp iztro
  10/10 can), 安旬中空亡诀 (→ xác nhận Tuần Không 6/6 tuần), 安丧门白虎吊客官府四飞星诀 (→ xác nhận 4 sao vòng Thái Tuế: Tang Môn +2, Bạch Hổ +8, Quan Phù +4,
  Điếu Khách +10). Ghi nhận cũ "截空/旬 trung chỉ có ở iztro zhongzhou" được sửa: 截路空亡 và 旬中空亡 CÓ cổ thư; chỉ 截空 1 cung là riêng zhongzhou.
  Lưu tinh truyền thống Việt (Chương 39, Phong Nguyên — iztro không có): Lưu Thiên Khốc (Ngọ nghịch), Lưu Thiên Hư (Ngọ thuận), Lưu Tuần, Lưu Triệt;
  các bảng Chương 39 cho Lộc/Kình/Đà/Mã/Thái Tuế/Tang Môn/Bạch Hổ so máy khớp lưu diệu + vòng Thái Tuế engine đã có.
- **Nguồn đợt 3 — phần nạp từ nghiên cứu nền** (`docs/tham-khao/tu-vi-nguon-dot3.json`; nạp bằng mục (5) của `bo-sung-tu-vi-dot3.py`; 74 trích dẫn của file nghiên cứu:
  72 là chuỗi con nguyên văn của bản thảo `raw/tu-vi-dot3/`, 2 là ảnh sách gốc đọc bằng mắt): **lưu đại hạn** (`luuDaiHan` — xem dòng bảng trên); **lưu tinh Việt nguồn thứ hai**
  (lasotuvi.com.vn 2025: năm 2024 → Lưu Tang Môn Ngọ, Lưu Bạch Hổ Tý; năm Mão → Lưu Thiên Khốc Mão — trùng Chương 39 và cổ thư 安丧门白虎吊客官府四飞星诀 / 安天哭天虚星诀;
  dị bản 起天哭例 của 《全集》 an 天哭 theo lục hợp chi năm — engine không theo; 1 bài lyso ghi Lưu Tuần lệch bảng 旬中空亡) → `tieu-han-luu-dieu.json → luuTinhViet.xacNhan`;
  **tháng nhuận** (2 cách khác nhau, engine có cả hai — xem §4) và **lưu nhật/lưu thời** → `dau-quan-luu-thang.json → thangNhuan`, `luuNhatLuuThoi`.
- **Đã lấp ở đợt 4 + 4b (27/12/2026)**: lưu niên Văn Tinh — nạp theo sách Tử Vi Giảng Minh (lệch 1 ô Nhâm với thangpham.free.fr, ghi trong `ghiChu`); Thiên Quan/Thiên Phúc/Thiên Trù — có nguồn chữ; lưu tháng "khởi Dần" — không có nguồn, 4 nguồn chữ đều nói cung Đấu quân (= cách mặc định của engine). **Còn lại**: 截空 1 cung của iztro zhongzhou (không có cổ thư); 2 bảng giáo trình chỉ còn dạng ảnh đã chết (Hỏa Tinh–Linh Tinh, biến thể tứ hóa Canh–Tân–Nhâm — bảng engine vẫn khớp iztro + cổ thư). Chi tiết: §5 mục 7.
- Truy xuất: `buildLaSoTuVi(input, tuyChinh)` (`thangNhuan`, `menhChuTheo`, `trietLoKongVong`), `luuNienTuVi(lsv, nam, {luuThang})` (trả `dauQuan`, `luuThang`,
  `luuTinhViet`, **`luuDaiHan`**), `viTriLuuDaiHan(gocChi, namThu, duongNamAmNu)`, `luuNhatLuuThoi(chiLuuThang, ngayAm, iGio)`, `thangLuuCuaNgay(nam, thangAm, ngayAm, nhuan)` (tháng nhuận của NĂM XEM chia đôi từ ngày 16 khi tính lưu ngày — 《紫微斗数精成》 ⑥②);
  API `POST /api/chart {loai:'tu-vi', tuyChinh?}`, `POST /api/tu-vi/luu-nien {input, nam, tuyChinh?: {luuThang}, them?: {ngayAm, thangAm, nhuan?, gio?}}` (→ `luuNgay` kèm `thangHieuDung`);
  CLI `--tu-vi [--thang-nhuan …] [--triet-lo] [--luu-nien <năm> [--luu-thang dau-quan|tieu-han-nguoc|tieu-han-thuan|tieu-han] [--luu-ngay <ngày/tháng âm> [--luu-gio <giờ>] [--luu-nhuan]]]`;
  Web: lưới 12 cung đủ sao (kèm độ sáng), Mệnh chủ (ô chọn 2 cách tra) + Thân chủ, 4 vòng, đại hạn, lưu niên + tiểu hạn + **lưu đại hạn** + lưu diệu + lưu tứ hóa +
  Đấu quân/lưu tháng (ô chọn tháng, tô cung) + **lưu ngày/lưu giờ** (ô nhập ngày âm + giờ, tô cung, nhãn) + lưu tinh Việt, ô chọn Triệt Lộ + Không Vong, ô chọn
  quy ước tháng nhuận 3 cách (chỉ hiện khi sinh tháng nhuận; nhãn lấy từ `lsv.thangNhuan.cacCheDo`) — tất cả tính trên BE. Báo cáo máy đọc: `docs/tham-khao/tu-vi-full-bao-cao.json`.

### 2.4 Báo cáo luận năm (`data/rules/bao-cao-nam.json` + `src/bao-cao-nam.ts`)

- Nguồn: tài liệu **"Thuật toán Tử Bình & Kinh Dịch — tham chiếu tái sử dụng"** user cung cấp
  kèm dự án (25/12/2026, kèm prototype `tu-binh-dinh-mui-2027.html`) — bản sao lưu trong
  `docs/tham-khao/` của dự án. Base lịch pháp Meeus ch.25 (khớp thuật toán Hồ Ngọc Đức, TZ=7,
  sai số ~15 phút); Mai Hoa Dịch số Thiệu Ung.
- Đã nạp: trụ năm mốc Lập Xuân (neo Giáp Tý 1984); 12 trụ tháng theo tiết + **cửa sổ tiết khí**
  (lunar-typescript, quy đổi +7); ma trận tương tác lưu niên ↔ tứ trụ gốc + đại vận; **chấm điểm
  12 tháng ★** (công thức §12: gốc 6, dụng ±1.5, chi quan hệ ±2/+1/−2/−1, cap ±3, ngưỡng 5 nấc);
  **lực ngũ hành** nhãn theo dụng thần; **quẻ năm Mai Hoa biến thể mệnh–vận** (§11: chi số năm xem
  + tháng/ngày/giờ số của lá số → mod 8 quái, mod 6 hào động; quẻ biến lật hào; thể–dụng) — khớp
  vector tài liệu: lá số 05/12/1990 10:00, năm 2027 → **Hỏa Thiên Đại Hữu, ngũ hào động → Thuần Càn**;
  bốn phương diện sinh tự động từ dữ kiện + 6 luật; toàn bộ dán nhãn **METHOD-HEURISTIC** (§12).
- **Data đã "về" từ đính kèm** (đối chiếu chéo 64/64 trong tests/kinh-dich.test.ts):
  `data/kinh-dich/mai-hoa-map.json` = HEXKEY (mã thượng+ hạ quái → quẻ Văn Vương) trích từ script
  của mẫu; `docs/tham-khao/` lưu bản gốc 2 tệp đính kèm. Biến thể tên đã chuẩn hóa trong test:
  Quán/Quan (觀), Cần/Nhu (需), Tụy/Tụ (萃), quẻ thuần "Thuần Càn"/"Càn vi Thiên".
- API: `POST /api/bao-cao-nam {input, nam}`; CLI: `--baocao <năm>`; Web: card "Khải luận năm" →
  `BaoCaoNamView` (phong cách giấy dó & ấn son port từ mẫu đính kèm).
- ~~Quẻ từ 卦辞 + đại tượng 象曰~~ ✅ **ĐÃ NẬP (đêm 25/12/2026)**: `data/kinh-dich/que-tu.json` —
  nguyên văn cổ trích từ **zh.wikisource.org** các trang 周易/<quẻ> (phạm vi công cộng, qua
  MediaWiki API, 3 lượt) cho đủ **64/64 quẻ**; kèm bản dịch Việt THAM KHẢO
  **DICH-THAM-KHAO** (dịch trong dự án, đã hiệu đính 27/12/2026 — chưa đối chiếu với một bản dịch xuất bản nào). Truy xuất:
  `queTuCua(que)`; báo cáo năm hiển thị quẻ từ + đại tượng trong mục Quẻ năm (Web + CLI + JSON).
- ~~Hào từ 爻辞~~ ✅ **ĐÃ NẬP (đêm 25/12/2026)**: `data/kinh-dich/hao-tu.json` — nguyên văn cổ
  **386 câu = 64 quẻ × 6 hào + 用九 (Càn) + 用六 (Khôn)** trích từ cùng các trang Wikisource
  (MediaWiki API); kèm bản dịch Việt THAM KHẢO (DICH-THAM-KHAO). Truy xuất: `haoTuCua(que)` (toàn
  bộ), `haoTuTai(que, viTri1to6)` (đúng câu theo vị trí, label suy 初/上/九/六); báo cáo năm hiển thị
  **hào động** (nguyên văn + dịch) trong mục Quẻ năm.
- **Tiểu tượng 小象** ✅ **ĐÃ NẬP (25/12/2026 đêm)**: 386/386 câu nguyên văn cổ (Wikisource,
  qua MediaWiki API) nạp vào trường `tieuTuong` của mỗi hào trong `hao-tu.json`. Dịch Việt THAM KHẢO
  (DICH-THAM-KHAO) đã dịch đủ 386/386, lưu ở `docs/tham-khao/dich-thap-duc/output/tieu-tuong-1..6.json`
  (nạp bằng `lay-thap-duc.ts --dong-bo --nhap-dich`, chỉ nhận khi chữ Hán khớp tuyệt đối). Truy xuất qua `haoTuCua(que)`.
- **Văn ngôn 文言 Càn/Khôn** ✅ **ĐÃ NẠP (27/12/2026)** cùng toàn bộ Thập Dực — xem §2.1.1.

### 2.5 Luận giải đại vận + lưu niên — đợt 5 (`data/rules/van-nam-luan.json` + `src/engine/luan-giai-van-nam.ts`, 28/12/2026)

Mỗi đại vận và từng năm trong vận được đối chiếu với tứ trụ gốc, rồi ghi ra **các đoạn luận có dẫn nguồn**: mỗi đoạn = một quy tắc (`kieu`) + một trường hợp (`khoa`) của data, engine chỉ điền tham số vào câu đã viết sẵn. Engine **không tự viết lời nào**.

- **Cổ thư dùng (5 bản, đều Wikisource, có revid + sha256 bản thảo)**: 《三命通會》卷二 (bản thảo `raw/than-sat-co-thu/01-tam-minh-thong-hoi-quan-2.wiki.txt`, revid 2292392), 《三命通會》四庫全書本 卷十一 (`…-quan-11.wiki.txt`, 761705), 《五行精紀》 (`raw/than-sat-co-thu-web/02-ngu-hanh-tinh-ky.wiki.txt`, 10494296), 《淵海子平》 (`raw/than-sat-co-thu/02-uyen-hai-tu-binh.wiki.txt`, 2593607), 《神峰通考》 (`raw/than-sat-co-thu-web/01-than-phong-thong-khao.wiki.txt`, 1378606).
- **75 đoạn trích** cắt bằng chương trình (`scripts/bo-sung-van-nam-luan.py`: khớp chuỗi con bỏ khoảng trắng, kiểm duy nhất, ghi số dòng + sha256), 73 đoạn được quy tắc dùng (2 đoạn c02, c14 chỉ ở file nghiên cứu); file nghiên cứu `docs/tham-khao/tu-binh-van-nam-co-thu-dot5.json`. Phân bố: 《五行精紀》 31, 《三命通會》卷二 14, 《淵海子平》 14, 《神峰通考》 8, 《三命通會》四庫 卷十一 6.
- **32 quy tắc / 110 trường hợp** (`docs/tham-khao/tu-binh-van-nam-quy-tac-dot5.json` → sinh ra data, ~146 KB): 11 quy tắc vận (cấu trúc trụ vận, thập thần, cường nhược, hành thiếu/thái, trường sinh, lứa tuổi, vận × các nhóm thần có trong gốc, chi vận gặp chi gốc, thần sát gặp, ngũ hành với nhật can, dụng thần) + 21 quy tắc năm (cấu trúc, năm × vận, bịnh lâm, thần sát, chân Thái Tuế, nhật năm tương bình, chanh, nhật phạm tuế quân, tuế là dụng thần, tuế thương nhật, hợi u, phản/phục ngâm với gốc, xung gốc đã có, hợp/xung/hình/hại với trụ ngày–giờ, ngũ hành, trường sinh, thiên la địa võng, thập thần, dụng thần). Tone: 57 hung, 32 cát, 21 trung.
- **Quy tắc cổ thư (26)**: câu `vanBan` là **bản dịch tham khảo + áp vào trường hợp**. Nơi các sách không đồng ý (vận khắc năm hay năm khắc vận nặng hơn; vận Thương quan hung hay cát) thì nêu cả hai, không tự chọn.
- **Diễn giải heuristic (6, dán nhãn `heuristic`, hiện "diễn giải heuristic" trên UI/CLI)**: `van.cuongNhuc`, `van.thieuThai`, `van.dungThan`, `nam.thapThan`, `nam.tueLaDungThan`, `nam.dungThan` — vì thân cường/nhược, dụng thần, độ thiếu/dày của hành và ý nghĩa thập thần của năm vốn là cách xét có tham số, cổ thư không có câu riêng cho từng trường hợp.
- **Quan hệ tất định** (xung, hợp, hình, hại, ngũ hợp, khắc, sinh, trường sinh, thập thần, thần sát, vòng Thái Tuế) lấy từ các bảng có nguồn đã có: `tuong-tac-chi.json`, `tuong-tac-can.json`, `can-chi.json`, `truong-sinh.json`, `thap-than.json`, `than-sat.json`.
- **Quy trình làm**: GLM-5.3-Flash (sub-agent) khởi thảo bản dịch 75 đoạn + 110 câu luật + code engine/BE/CLI/web theo hợp đồng do phiên chính viết; **GLM-5.4 (phiên chính) kiểm lại**: đọc đối chiếu từng bản dịch với nguyên văn (sửa 17 chỗ trong 16 đoạn — vd 偏官 là Thất Quan chứ không phải "Thiên Sát", 掩 là "yểm/che", 併/c15 "kho (建庫)"), đọc lại 110 câu (sửa 5 chỗ — vd câu lạm "lục hại = hình chiến", dịch sai a07), đọc toàn bộ 1.463 dòng engine, chạy bộ test kỳ vọng độc lập (viết tay từ hợp đồng, không nhìn code).
- **Những điểm phiên chính quyết định lại khi kiểm** (đều có test khóa): (1) hợp đồng gốc ghi sai "hành của nhóm Quan/Sát = hành bị nhật can khắc" — Flash tự phát hiện và chọn đúng (Quan/Sát = hành khắc nhật can), khớp nghĩa các câu trong data; (2) câu `nam.tuVan/khac` chỉ phát khi cấp can chưa có khoá khắc riêng, tránh lặp cùng trích dẫn; (3) chân Thái Tuế vừa "hòa" vừa "xung" → luận xung (a08: "nếu gặp hình xung phá hại, tương chiến khắc thì hung"); (4) chanh Thái Tuế = can khắc **VÀ** chi xung (đúng ví dụ a08: ngày Quý Tỵ gặp năm Đinh Hợi); (5) **thần sát "gặp" chỉ tính CHI** của vận/năm — cổ thư nói "Thái Tuế tới" chỗ Lộc Mã quý nhân/hung sát, vị trí an là địa chi; token can (Tú Quý Nhân, Thiên Đức Hợp…) và cặp can-chi (Thập Ách Đại Bại…) là tính chất trụ gốc, không tính (bản nháp của Flash kêu cả token can); (6) câu Không Vong chỉ liệt kê sao Không Vong.
- **Kiểm máy** (mục J của `ra-soat-nguon.py`): nghiên cứu 75/75 dòng khớp bản thảo (74 nguyên vẹn, 1 ngắn), 75/75 có bản dịch; data 73/73 đoạn nguyên vẹn (72 + 1 ngắn), 32 quy tắc, 110 khoá hợp lệ, 0 khoá trống. **Test**: `tests/luan-giai-van-nam.test.ts` (12 — Flash) + `tests/luan-giai-van-nam.kiem.test.ts` (16 — kỳ vọng suy tay: vận 1, vận 4, các năm 1996/2002/2023/2027/2050/2030 của lá 05/12/1990 10:30).
- API: `POST /api/van-nam {input}` → `{vanNam}` (luôn lập theo Tử Bình; ~1,3 MB cho 8 vận × 10 năm); CLI: `--van-nam [--van-nam-nam <năm>]`, `--json` in `{chart, vanNam}`; Web: card "Luận giải đại vận & lưu niên" (`VanNamView`) — bấm vận/năm để mở, mỗi đoạn có "Nguyên văn (n)" hiện trích Hán + dịch tham khảo + dẫn nguồn.
- **Giới hạn**: không kết luận tổng hợp tốt/xấu cho cả vận/năm (chỉ liệt kê dữ kiện + câu cổ thư); 12 cung trường sinh của vận/năm lấy theo **nhật can** (cổ thư không nói rõ lấy can nào); khi thân cân bằng mà nhiều hành cùng thấp nhất, engine lấy hành đứng trước trong bảng (nay ghi rõ trong `dungThan.moTa`, vd lá mẫu "2 hành hoà ở mức 1.5 (Kim, Thủy)").

### 2.6 Luận giải Tử Vi Đẩu Số — đợt 6 (`data/tu-vi/luan-giai.json` + `src/engine/luan-giai-tu-vi.ts`, 28/12/2026)

Trước đợt này lá Tử Vi chỉ an sao, không có chữ nghĩa. Nay **mọi câu luận là trích 《紫微斗數全書》** (zh.wikisource, 3 quyển, có revid + sha256 bản thảo trong `raw/tu-vi-co-thu/`), engine chỉ tra đúng câu cổ thư cho đúng sao ở đúng cung rồi điền tên vào mẫu chủ đề — **không tự viết lời luận nào**.

- **Cắt máy 550 đoạn** (`scripts/bo-sung-tu-vi-luan.py`; file nghiên cứu `docs/tham-khao/tu-vi-luan-co-thu-dot6.json`), mỗi đoạn là chuỗi con nguyên vẹn của bản thảo ở đúng số dòng (mục K của `ra-soat-nguon.py`):
  - 卷二 · 一 命宫: 35 sao có đoạn văn luận khi ở Mệnh (`M.van`), **95 câu theo nhóm địa chi của Mệnh** (子午/卯酉/寅申/巳亥/辰戌/丑未 hoặc nhóm tam hợp — engine tra theo chi cung Mệnh), 25诀 nam mệnh, 22诀 nữ mệnh, 33诀 "vào hạn" (đại hạn/lưu niên), 3诀 vào Mệnh, 1诀 dùng cho cả Mệnh và hạn.
  - 卷二 · 11 cung còn lại (兄弟…父母): **255 dòng "sao X ở cung Y"** (dòng bị xuống dòng giữa câu đã nối lại theo dấu câu; 22 đoạn nhiều dòng) + 8 đoạn chung của cung (cách xem子女/疾厄/父母, 5 bài định cách của cung 官禄).
  - 卷一 諸星問答論: **57 đoạn** hỏi–đáp tính chất sao (37 bài, bài có thơ được tách thành từng cụm văn/thơ).
  - 卷三: 7 đoạn luận đại hạn/nhị hạn/nam bắc đẩu/lưu niên/羊陀迭并/七杀重逢 + **8 câu kỵ诀 gắn với địa chi TUỔI** + 1 đoạn phép an 天空地劫.
- **Đối chiếu tên sao** (có bằng chứng trong chính cổ thư): 《全書》 gọi sao **Địa Không** là "天空" — 天空地劫诀 卷二 "亥上起子顺安劫，逆向便是天空乡" trùng phép an Địa Kiếp/Địa Không của engine (an theo giờ, nghịch từ Hợi); KHÁC sao Thiên Không (an theo chi năm). "魁钺" = Thiên Khôi + Thiên Việt; "岁君" = Thái Tuế lưu niên. Bảng `anhXaSao` (39 khoá) nằm trong data.
- **Cách engine ghép** (hợp đồng do phiên chính viết, chỉnh sau khi đọc lại nguyên văn): cung Mệnh → với từng sao: văn Mệnh, câu nhóm chi, bài quyết theo giới tính, bài hỏi–đáp; **sao mang hóa** (thuộc tính `hoa` của trụ năm sinh) lấy thêm các bài 化禄/化权/化科/化忌 (bảng `anhXaHoa`); cung khác → đúng dòng "sao ở cung", kèm **đối chiếu cơ học vế điều kiện**: (1) "X同…" — cung có sao X không; (2) "thêm/gặp sao" sau động từ 加 见 逢 遇 会 同, nhận diện cả cách viết tắt của sách (加羊火, 加擎陀火铃空劫, 加廉杀破铃, 会紫府左右, 遇左右昌曲魁钺) và **vế phủ định** (不见羊陀火铃, 同无四杀 = chỉ áp khi cung KHÔNG có các sát ấy; "见杀全无，紫微同…" không tính là phủ định); từ nói chung (加吉, 加杀, 遇贵) không đối chiếu; (3) "庙/旺/陷" — báo độ sáng thực tế của sao từ lá số. Bộ nhận diện được đối chiếu máy với cả 255 câu cung (197 câu có vế; nhãn luôn là chữ có trong câu) và khóa bằng test; đại hạn → bài quyết vào hạn của sao ở cung hạn; lưu niên → Thái Tuế năm tới cung nào (theo chi năm) thì lấy bài quyết vào hạn của sao ở cung ấy + bài luận Thái Tuế + câu kỵ theo chi tuổi.
- **Không ghép**: 12 câu "斗君过度在某宫" — nguyên văn (`m_van_斗君`) nói về Đẩu Quân **ngày mùng một tháng Giêng của năm lưu niên**, mà 《全書》 không cho phép tính vị trí ấy theo năm → engine không gán vào cung nào (đã in quy ước trong `quyUoc`); khoá `斗君`, `岁君` trong `anhXaSao` là mảng rỗng (audit kiểm).
- **Quy trình**: GLM-5.3-Flash dịch (16 đợt file) + dịch 75 tiêu đề tiếng Việt (`tu-vi-luan-ten-viet-dot6.json`), và viết engine/BE/CLI/web theo hợp đồng; **GLM-5.4 (phiên chính) kiểm**: máy kiểm từng bản dịch (JSON, id, không còn chữ Hán ngoài ngoặc, số dòng thơ, 吉→cát/凶→hung theo từng dòng — 282 dòng Hán chứa 吉/凶, 7 đoạn thơ tách dòng không đều đọc tay), **đọc đối chiếu nguyên văn cả 550 đoạn**, lập bảng sửa 53 chỗ có ghi chú (`dichGhiChu`: 临 dịch nhầm thành "đắc" ở 12 vế, 降福 thành "hàng phúc", 蔭 thành "âm", 良人 = chồng…; công cụ ở `scripts/tu-vi-luan-kiem-tra/`); đọc toàn bộ code engine và sửa những chỗ hợp đồng chưa thấy (ở trên); bộ test kỳ vọng độc lập `tests/luan-giai-tu-vi.kiem.test.ts` (26 test) bên cạnh 19 test của flash.
- API: `POST /api/tu-vi/luan-giai {input, tuyChinh?, nam?}` → `{luanGiaiTuVi}` (thiếu `nam` → năm hiện tại; lá mẫu 1990-12-05 10:30 nam: 192 KB, 101 đoạn — Mệnh 20, mỗi đại hạn 2–6, lưu niên 7); CLI: `--tu-vi --luan-giai [--luan-giai-nam <năm>]`; Web: mục "Luận giải Tử Vi Đẩu Số (《紫微斗數全書》)" (`TuViLuanGiaiView`: đối chiếu tên sao, Mệnh, 12 cung, đại hạn, lưu niên nhập năm, quy ước phương pháp; mỗi đoạn có bản dịch, đối chiếu vế, nguyên văn + nguồn).
- **Giới hạn**: chỉ 《紫微斗數全書》; sao không có câu riêng trong sách (Hồng Loan, Thiên Hỷ, Hàm Trì, Hoa Cái, Cô Thần, Quả Túc, Thiên Khốc/Thiên Hư trong 12 cung, sao vòng Bác Sĩ/Tướng Tinh/Thái Tuế, Tuần/Triệt, lưu tinh…) **không được luận**; bản in có nhiều chỗ lỗi chữ (đã ghi `ghiChu` từng đoạn, không sửa nguyên văn); bản dịch là tham khảo; không kết luận tổng hợp tốt/xấu.

### 2.7 Luận giải Tử Vi Đẩu Số — bổ sung đợt 7 (`data/tu-vi/luan-giai-dot7.json` + `src/engine/luan-giai-tu-vi-dot7.ts`, 28/12/2026)

Đợt 6 chỉ dùng 卷二 + 諸星問答 + vài mục 卷三 của 《紫微斗數全書》. Đợt 7 lấy **các phần còn lại** của cùng bộ (3 bản thảo Wikisource đã tải ở đợt 6 — revid + sha256 trong `raw/tu-vi-co-thu/`), cùng nguyên tắc: **không câu luận nào do máy tự viết**, mọi câu là trích cắt bằng chương trình, engine chỉ đọc kết quả phân tích.

- **Cắt máy 539 đoạn** (`scripts/bo-sung-tu-vi-luan-dot7.py`; file nghiên cứu `docs/tham-khao/tu-vi-luan-co-thu-dot7.json`; mỗi trích kiểm là chuỗi con của **đúng dòng** bản thảo — mục **K2** của `ra-soat-nguon.py`):
  - 卷一 十二宫诸星得地合格诀 (12 câu "X安命" theo địa chi Mệnh) + 失陷破格诀 (9 câu theo nhóm chi) → nhóm `G.menhChiDat`/`G.menhChiDot`.
  - 卷一 得地富贵论 (10 câu) + 失陷贫贱论 (6 câu): "sao ở chi nào thì thế nào" → `G.menhSaoChi` (16 đoạn, mỗi đoạn 4 vế thơ 7 chữ).
  - 卷一 定富局 (6) / 定贵局 (27) / 定贫贱局 (8) / 定杂局 (8) = 49 cách cục; 论对面朝斗格…论贪狼遇火名为火贵格 = 7 cách + 7 bài thơ → `G.cach` (63 đoạn).
  - 卷一 斗数骨髓赋 (84 câu, nam mệnh) / 女命骨髓赋 (17 câu); 论人有无商贾之命…论人命内犯孤克者, 论寿夭淫荡…论定人一身驳杂 (12 mục, 23 đoạn); 定富贵贫贱十等论 (10 đoạn); 论立命行限宫歌 (8 câu ngũ hành ngộ bát quái) → `G.thamKhao` (102 đoạn).
  - 卷三 论太岁小限星辰庙陷遇十二宫中吉凶: 12 địa chi × 3 khối (nhập miếu hóa cát / bất nhập miếu hóa hung / danh sách sao cát-hung của chi) → `G.namChi` (36 đoạn).
  - 卷三 论诸星同垣各司所宜…: 31 mục, **268 dòng** (từng dòng 7 chữ + chú của sách) → `G.toHop`.
- **Phân tích câu luật bằng chương trình** (`scripts/tu-vi-luan-dot7-phan-tich.py` → trường `phanTich` của mỗi đoạn): tokenizer tách từng vế thành **khoá sao** (theo `anhXaSao` của đợt 6 + nhóm viết tắt có trong chính sách: 昌曲, 左右, 羊陀, 火铃, 空劫, 四杀 = 羊陀火铃 theo chính sách chú, 诸杀 = 6 sát khi sách nói 加杀/凶杀, 紫府, 日月, 机月同梁…, và **chữ lẻ có ngữ cảnh** như 机/梁/贪/破/昌/曲/阴/月…), **can năm sinh** (庚辛生人, 甲人, 丙子生人), **địa chi** (子宫, 卯酉, 辰戍 — 戍 là cách viết lặp của 戌), **phần còn lại**; với 论诸星同垣 lưu thêm `token` = từng cụm sao theo thứ tự câu (tên viết đủ = một cụm một sao; tắt 昌曲 = một cụm "một trong hai"). Engine **không tự đọc câu Hán**.
- **Bảng cách cục** (`scripts/tu-vi-luan-dot7-sinh.py`): 56 cách có đoạn trích → **31 cách diễn được thành điều kiện cơ học** (8 loại: sao ở cung — một trong hay cả nhóm; sao giáp hai bên = nằm ở hai cung kề, mỗi bên một; tam phương tứ chính; cung đối; địa chi; độ sáng; Thân cung; chính tinh duy nhất) và **17 cách không dò** (11 cách bản Wikisource chỉ ghi "见前批注" mà không có chú ấy; 2 cách định nghĩa không diễn được; 3 cách dùng Không Vong — engine không tính; 1 cách (日月反背) là khái niệm vị trí chưa rõ). 8 cách 定杂局 là cách của ĐẠI HẠN: đợt 7 để "không dò", từ đợt 8 đánh giá tại từng đại hạn (§2.8). Phiên chính soát lại từng luật với nguyên văn sau khi có bản tham chiếu và sửa 5 luật: cách ghi "身命" chỉ cần Mệnh **hoặc** Thân; 陷地 = chỉ độ sáng Hãm; 两重华盖 = Lộc Tồn hoặc Hóa Lộc tọa Mệnh gặp **cả** Địa Kiếp và Địa Không; 科权禄主格 theo câu thơ cần cả Hóa Lộc và Hóa Quyền; điều kiện độ sáng chỉ xét sao có mặt ở cung.
- **Bản tham chiếu Python — "đáp án" của bản TypeScript** (`scripts/tu-vi-luan-dot7-oracle.py`, phiên chính viết): toàn bộ phép đối chiếu (Mệnh theo chi, sao ở chi, lưu niên theo chi, cách cục, câu 论诸星同垣 tự ghép, tham khảo). Bản TS `luan-giai-tu-vi-dot7.ts` (flash port theo hợp đồng) phải **trùng khớp tuyệt đối** (id, chủ đề, từng dòng đối chiếu, trạng thái, thứ tự) trên 12 lá mẫu nam/nữ, lịch âm, tháng nhuận, giờ Tý/Ngọ/Thân, Thân trùng Mệnh, năm trước 1984 (đợt 7 có 8 lá; đợt 8 thêm 4 lá để phủ hết các loại điều kiện của bảng luật, trong đó 1 lá có 魁钺夹命) — đáp án ở `tests/fixtures/luan-giai-dot7/*.oracle.json` (sinh bởi `scripts/tu-vi-luan-dot7-snapshot.py`, kèm sha256 của data — đổi data mà chưa sinh lại thì test báo), test `tests/luan-giai-tu-vi-dot7.kiem.test.ts` do phiên chính viết. Chạy oracle trên một lá: `npx tsx packages/engine/src/cli/index.ts --solar "1990-12-05 10:30" --gender nam --tu-vi --json > /tmp/la-so.json && python3 -I packages/engine/scripts/tu-vi-luan-dot7-oracle.py /tmp/la-so.json --nam 2027,2028 --xem cachCuc`.
- **Quy ước đối chiếu** (in nguyên văn trong `quyUocDot7` của API/CLI/web): *Mệnh theo chi* — báo vị trí từng sao được nhắc (ở Mệnh / tam phương tứ chính / ngoài) và can năm sinh, không gắn khớp/không khớp. *Sao ở chi* — một vế được áp khi vế nêu đúng chi của cung **và** có ít nhất một sao được nhắc ở cung ấy; in rõ các sao còn thiếu. *Lưu niên* — Thái Tuế năm đến cung nào lấy 3 khối của chi ấy; vế khớp khi cung năm có ít nhất một sao được nhắc **và** can năm sinh thuộc danh sách (vế không nêu sao/can thì chỉ cần vế kia); khối 3 chỉ báo sao cát/hung có mặt. *Cách cục* — khớp/không khớp kèm diễn giải từng điều kiện; phần sách nói thêm mà engine không kiểm được ghi ở `them`/`khongKiem`. *论诸星同垣* — chỉ tự ghép câu "đơn giản": câu 7 chữ chỉ gồm tên sao + động từ + kết luận (không độ sáng/giới/hạn/cung/động từ vị trí) **và phần chú của sách không nêu điều kiện nào khác** (phát hiện khi đọc kết quả thật: "机月同梁作吏人" có chú "命在寅申方论…", "太阴居子" chú "夜生人合局", "梁宿太阴" chú "梁居酉，月居巳"… — những câu này không tự ghép); phải có từ hai cụm sao (hoặc một cụm kèm địa chi/can năm sinh — câu "禄马最喜交驰" chỉ một cụm viết tắt nên không tự ghép): cụm đầu neo ở cung, mỗi cụm còn lại phải có "một trong" các sao của cụm trong cung hoặc tam phương tứ chính; còn 21/268 câu đạt chuẩn đơn giản, tùy lá ghép được 3–6 câu. Đợt 7 in các câu còn lại nguyên ở mục "Luận theo sao" để tham khảo; **từ đợt 8** 225 câu trong số đó có bảng luật điều kiện và được đánh giá (§2.8), 17 câu vẫn chỉ tham khảo vì sách không cho tiêu chuẩn kiểm được.
- **Quy trình**: GLM-5.3-Flash dịch 6 lô (theo brief `scripts/tu-vi-luan-kiem-tra/tom-tat-dich-dot7.md`) + dịch 74 tiêu đề cách/bài, 27 tên mục, 31 nhãn mục 论诸星同垣 sang tiếng Việt (`tu-vi-luan-ten-viet-dot7.json`), rồi port engine và viết web theo hợp đồng của phiên chính; **GLM-5.4 (phiên chính) kiểm**: máy kiểm từng bản dịch (id, số dòng, chữ Hán ngoài ngoặc, tên sao viết đủ, 吉→cát/凶→hung theo 131 vế), **đọc đối chiếu nguyên văn cả 539 đoạn** — sửa 61 chỗ có ghi chú trong `dichGhiChu` (孝服 = tang phục, 灾晦 = tai uế, 忌宿 = sao Hóa Kỵ, 巨破 = Cự Môn + Phá Quân, 羊刃 = Kình Dương, 寅月 = tháng Dần, đợt dịch chèn thừa chữ "Giáp" trước danh sách can, tên sao viết tắt…; công cụ ở `scripts/tu-vi-luan-kiem-tra/` — script gộp có cờ `--ghi-de` để không chạy nhầm), viết bản tham chiếu Python rồi đọc kết quả của nó trên lá thật (phát hiện 5 luật cách cục sai ngữ nghĩa như trên), đọc toàn bộ code TS và so với oracle bằng test.
- Tích hợp: `buildLuanGiaiTuVi` (đợt 6) thêm `cacCung[].doanDot7` (sao ở chi + tổ hợp ghép được), `luuNien[].doanDot7` (3 khối của chi năm), `dot7` {`menhChi`, `cachCuc` (63 lúc đợt 7; từ đợt 8 là 55: 31 cách + 7 thơ + 17 không dò — 8 cách 定杂局 chuyển sang đại hạn), `thamKhao` (118 nam / 51 nữ), `thamKhaoSao` (31 mục)} và `quyUocDot7`; `DoanTuVi.trangThai` = khớp / không khớp / không dò. API `POST /api/tu-vi/luan-giai` giữ nguyên shape, chỉ thêm trường. CLI `--luan-giai` in thêm phần "LUẬN GIẢI BỔ SUNG". Web: thẻ trạng thái, quy ước bổ sung, Mệnh theo địa chi, đoạn bổ sung trong mỗi cung/năm, mục Cách cục (3 nhóm Khớp / Không khớp / Không dò), Tham khảo, Luận theo sao.
- **Giới hạn**: bản dịch là tham khảo (đợt dịch là máy, đã đọc sửa nhưng không phải bản dịch xuất bản); cách cục của lá số chỉ dò được 31/48 cách; câu 论诸星同垣 có độ sáng/giới/hạn không tự ghép (đợt 8 lập bảng luật cho các câu này — §2.8); 斗数骨髓赋, 女命骨髓赋, 论人…, thập đẳng luận chỉ in kèm vị trí sao được nhắc, **không lấy ra để kết luận**; đại hạn đợt 7 không có bài mới (đợt 8 gắn 定杂局 vào hạn — §2.8); không kết luận tổng hợp tốt/xấu.

### 2.8 Luận giải Tử Vi Đẩu Số — đợt 8: bảng luật điều kiện 论诸星同垣 + 8 cách 定杂局 của đại hạn + sách thứ hai (`data/tu-vi/luan-giai-dot7.json` mở rộng, `data/tu-vi/luan-giai-dot8-dao.json` + `src/engine/luan-giai-tu-vi-dot8-dao.ts`, 28/12/2026)

**A. Bảng luật điều kiện cho các câu còn lại của 论诸星同垣 (卷三).** Đợt 7 chỉ tự ghép được 21 câu "đơn giản" trong 263 câu có phân tích dạng câu. Đợt 8 lập **bảng luật do người lập** — mỗi câu một dòng, đọc từ câu 7 chữ và phần chú của chính sách (bản thảo `raw/tu-vi-co-thu/zi-wei-dou-shu-quan-shu-juan-3.wiki.txt`, revid 2268626):

- **Bảng luật** (`scripts/tu-vi-luan-dot7-tohop-bang.py`, phiên chính viết tay, 31 khoối = 31 mục sao của 论诸星同垣): **225 câu có luật** (212 luận tại cung, 6 luật hạn — câu có chữ 限, 7 luật lưu — câu nói lưu niên) và **17 câu không dò**. Mỗi dòng: `cung` (cung áp dụng: mọi cung hoặc danh sách cung — 22 câu mang ghi chú "theo chú: …", trong đó 19 câu chuyển từ "mọi cung" về Mệnh / Thân Mệnh vì chú của sách buộc ở Mệnh/Thân), `dk` (điều kiện **bắt buộc**: chú sách nói 方论 / 合格 / 合局 / 俱到 / 是也), `bt` (**biến thể**: chú chỉ nói mức độ như "加杀平常", "吉多则美" — engine in ✓/✗, không làm đổi trạng thái khớp), `vong` (câu nhiều vế: vế nào khớp thì lấy kết luận vế ấy), `kl` (phần kết luận của câu, dùng làm chủ đề), `nd` + lý do (không dò).
- **Khung diễn điều kiện + kiểm phủ từng ký tự** (`scripts/tu-vi-luan-dot7-tohop-luat.py`): 24 loại điều kiện được dùng trong bảng — sao ở cung (`trong`: một trong / đủ tất cả / ít nhất n), tam phương tứ chính (`tup`), cung đối (`doi`), hai cung kề (`ke`), chính tinh duy nhất (`donThu`), hai nhóm giáp hai bên (`giap`), tổ hợp (`batKy` / `tatCa` / `khong` / `motNhom`), **loại sao** (`loaiSao`: cát tinh, tứ sát, sát tinh, hung tinh, hóa cát, Hóa Kỵ — theo chính chú 卷三, xem dưới), địa chi của cung (`chi`), chi ở đối/kề/tam phương (`chiVi`), chi năm sinh, can năm sinh (`can`), giới tính, độ sáng (`doSang`), vòng Trường Sinh / Bác Sĩ / Thái Tuế / Tướng Tinh (`vong`), cung đích danh (`taiCung` / `taiLoai`), lưu diệu / lưu hóa / lưu vòng Thái Tuế (`luuDieu`, `luuHoa`, `luuVong`), đại hạn về cung gốc (`hanTaiGoc`). **Kiểm phủ**: bộ kiểm đọc lại câu Hán của data; mọi khoá sao, can, chi, cung, độ sáng, vế kết luận của câu phải được luật dùng đúng (31/31 khoối OK) — không câu nào lập luật theo trí nhớ, không chữ nào của câu bị bỏ dangling.
- **Danh mục loại sao** (`LOAI_SAO` trong `tu-vi-luan-dot7-sinh.py`, căn cứ 卷三): cát tinh = 15 sao của "六夹" mục 命宫 (紫府 = Tử Vi, Thiên Phủ; 左右; 昌曲; 魁钺; 科权禄 = Hóa Khoa/Quyền/Lộc; 日月) + Thiên Tướng ("三方合紫微，天相，天府吉") + Lộc Tồn ("得禄存吉"); tứ sát = Kình, Đà, Hỏa, Linh (chú của 《全書》 mục 擎羊: "四杀羊陀火铃也"); sát tinh = tứ sát + Địa Kiếp, Địa Không ("诸杀" khi sách nói 加杀/凶杀); hung tinh = sát tinh + Hóa Kỵ; hóa cát = Hóa Lộc/Quyền/Khoa. In nguyên văn trong `quyUocDot7`.
- **Data** (generator `bo-sung-tu-vi-luan-dot7.py --sinh` gọi `ap_dung` của khung): mỗi câu có `phanTich.luat`; thêm `loaiSao`, `loaiSaoViet`, `cachHanRule`; 14 đoạn quy ước. Data không bao giờ sửa tay; mục **K3** của `ra-soat-nguon.py` chạy lại bảng luật trên data và so khớp 539/539.
- **Bản tham chiếu Python** (`tu-vi-luan-dot7-oracle.py` mục H, phiên chính viết): đánh giá từng điều kiện thành một dòng diễn giải (sao nào, ở đâu, còn thiếu gì, → đúng/sai) rồi mới tới kết luận; kết quả mới `toHopLuat` (đoạn khớp theo cung), `hanLuat` (theo cung đại hạn), `luuLuat` (theo năm rồi cung), `demLuat` (đã kiểm / khớp ở cung, ở hạn, ở lưu). Nhờ **đọc lại toàn bộ hàm đánh giá** và đọc kết quả thật trên lá mẫu phát hiện 3 lỗi oracle: (1) tam phương tứ chính báo "đúng" khi không có sao nào trong tam phương tứ chính (thiếu nhánh gán sai — số khớp trên lá giảm 74 → 28); (2) luật ghi cung "Thân" chưa bao giờ được đánh giá ở cung Thân (Thân cung giữ tên cung gốc — nhận qua cờ `cuThan`); (3) **phép giáp (夹) với nhóm đối xứng** (魁钺 | 魁钺, 科权禄 | 科权禄) không bao giờ khớp — cả hai nhóm cùng lấy sao đầu tiên tìm được nên luôn trùng nhau; câu `魁钺夹命为奇格` (sách chú: Mệnh ở Thìn, Khôi ở Mão, Việt ở Tỵ) bị đánh sai. Sửa: thử cả hai chiều (nhóm 1 ở cung kề này, nhóm 2 ở cung kề kia, rồi ngược lại); thêm lá mẫu `nu-1993-menh-thin` (Quý Dậu, 10/3 âm giờ Tý: Khôi ở Huynh Đệ, Việt ở Phụ Mẫu giáp Mệnh ở Thìn) và test độc lập tính lại phép giáp từ lá số.
- Kết quả trên 12 lá mẫu: mỗi lá 26–45 câu luật khớp (cung + hạn + lưu); **122/225 câu luật khớp ở ít nhất một lá**; 108 câu còn lại cần cấu hình đặc thù (can năm sinh, độ sáng, cung đích danh, lưu diệu…) nên không khớp lá mẫu nào — không có nghĩa là sai, nhưng cũng **chưa được kiểm trên lá có cấu hình ấy**.
- **17 câu không dò, lý do từng câu** (in trong kết quả): 3 câu đòi sinh ban ngày / ban đêm mà sách không định nghĩa ngưỡng (日照雷门, 太阴居子, 月朗天门); 2 câu đòi 空亡 không rõ là Tuần Không hay Không Vong (日月疾厄, 马遇空亡); 1 câu chú nói Thái Tuế và Bạch Hổ cùng đến một cung — trong vòng Thái Tuế hai sao cách nhau 8 cung (廉贞白虎); 1 câu đòi "绝地" theo ngũ hành của sao mà sách không cho ngũ hành từng sao (杀临绝地); 1 câu "二官符" sách không giải thích (七杀流羊); 1 cách "见前批注" nhưng bản in không có chú (明禄暗禄); 1 câu không nói sao nào là 冲破 của Lộc (禄逢冲破); 4 câu Mệnh mạnh/yếu, 官杀重, 命弱身强 sách không định nghĩa cách đo (命实运生, 命衰运弱, 命有吉星官杀重, 命弱身强); 3 câu đòi vòng Trường Sinh của NGŨ HÀNH NẠP ÂM năm sinh mà engine chưa tính (纳音墓库, 生逢败地, 绝处逢生).

**B. 8 cách 定杂局 (卷一) gắn vào đại hạn.** Đợt 7 ghi "8 cách của hạn" rồi bỏ qua. Đợt 8 đánh giá tại **từng đại hạn** (`cachHanRule` trong data, `cachHan` trong kết quả theo đúng thứ tự `daiHan`): 2 cách diễn được thành điều kiện cơ học — **风云际会** (thơ "二限逢禄马": tam phương tứ chính của cung hạn có Lộc Tồn hoặc Hóa Lộc **và** có Thiên Mã), **衣锦还乡** ("四十后行墓运": đại hạn kết thúc sau 40 tuổi **và** vòng Trường Sinh của cung hạn là Mộ); 6 cách không dò, ghi lý do: 限破恶星而行吉地, 前限接后限连绵不分, 一年好一年不好, 限前则发限衰不发, 命衰限好 — định nghĩa không có tiêu chuẩn cơ học; 禄马空亡 — dùng Không Vong, engine không tính. Phần sách nói thêm mà engine không đo ("身命虽弱", "少年不遂") in ở dòng "thêm (engine không kiểm): …". `cachCuc` của lá số giảm 63 → 55 (31 cách dò + 7 thơ + 17 không dò).

**C. Sách Tử Vi thứ hai — 《紫微斗數》續道藏本 (đợt 8B).** Khảo sát 28/12/2026: trên zh.wikisource chỉ có hai văn bản Tử Vi thuộc phạm vi công cộng — 《紫微斗數全書》 (đã dùng hết đợt 6–7) và **《紫微斗數》** (pageid 254072, revid 11135824, 27/12/2026 tải, 3.111 dòng, `raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt`, sha256 `223de663…`, url `https://zh.wikisource.org/wiki/紫微斗數`). Bản này thuộc 續道藏, dùng hệ sao **十八飛星** (紫微, 天虛, 天貴, 天印, 天壽, 紅鸞, 天庫, 天貫, 文昌, 天福, 天祿, 天杖, 天異, 毛頭, 天刃, 天姚, 天刑, 天哭) và phép an sao riêng — KHÁC hệ 14 chính tinh của engine. Bản khác trên archive.org (mục `20210924_20210924_0434` 《飛星紫微斗數》, 中州古籍出版社 1995, bản điểm câu hiện đại còn bản quyền, OCR lỗi nhiều) **loại**. Đợt 8B chỉ lấy phần tính được ngay từ **giờ sinh**, không cần dựng lá số 十八飛星:
- 論小兒時刻應例 (卷一, bản thảo dòng 73–79): 3 câu theo nhóm địa chi giờ sinh (子午卯酉 / 寅申巳亥 / 辰戌丑未) → `thoiKe`; khớp khi giờ sinh thuộc nhóm chi của câu.
- 命星時刻度數總論 (dòng 89–187): 37 đoạn theo giờ sinh và phần khắc trong giờ (上 / 中 / 下刻) → `menhTinhGio`; sách **không định nghĩa ranh giới khắc** (một giờ chia mấy khắc, mỗi khắc bao nhiêu phút) nên engine in cả các đoạn của giờ sinh, **không chọn theo phút, không gắn nhãn khớp** — chỉ tham khảo. Giờ Hợi có 4 đoạn (sách có hai bài 天貫分宮 cho 上四刻).
- 定時刻例 (dòng 81–87): 3 câu tên gọi 12 giờ → `thamKhao`.
Cắt máy (`scripts/bo-sung-tu-vi-luan-dot8-dao.py`, tái dùng `BaiThao`/`BoDoan` của đợt 6: trích phải là chuỗi con của đúng dòng bản thảo, đúng số dòng, sha256) → file nghiên cứu `docs/tham-khao/tu-vi-luan-co-thu-dot8dao.json` → GLM-5.3-Flash dịch 1 lô (`tu-vi-luan-dich-dot8dao-01.json`, 43/43) → **phiên chính đọc đối chiếu nguyên văn cả 43 đoạn**: sửa 8 chỗ dịch (Giờ Thân là giờ bữa chiều; "兄弟森杖" = huynh đệ chẳng được nhờ, không phải "ghê gế"; câu luận giờ sinh nhóm 子午卯酉; 5 chỗ 吉 được dịch thành "lành" → "cát" theo quy ước) và ghi 14 `ghiChu` về lỗi chữ của bản Wikisource (天印官 = 天印宮, 兄弟森杖, 中未 = 中末…). Oracle `tu-vi-luan-dot8-dao-oracle.py` (phiên chính viết) → 12 đáp án `tests/fixtures/luan-giai-dot8-dao/` (`tu-vi-luan-dot8-dao-snapshot.py`); bản TS `luan-giai-tu-vi-dot8-dao.ts` do flash port; test `luan-giai-tu-vi-dot8-dao.kiem.test.ts` phiên chính viết **trước** khi port (so oracle + tính chất độc lập: bảng 24 giờ → địa chi giờ, mỗi giờ đúng một câu luận giờ sinh, 3 đoạn mệnh tinh (giờ Hợi 4), đúng 3 câu tham khảo, thuần, tích hợp).

**Tích hợp (đợt 8)** — `buildLuanGiaiTuVi` thêm: `cacCung[].doanDot7` có thêm các câu luật khớp tại cung (kèm `ketLuan`, `bienThe`, `ghiChu`); `daiHan[].doanDot7` (luật hạn của 论诸星同垣) và `daiHan[].cachDot7` (8 cách định杂局 của đại hạn); `luuNien[].doanDot7` có thêm luật lưu của năm; `dot7.demLuat`; `dot8Dao` {`chiGio`, `gioSinh`, `thoiKe`, `menhTinhGio`, `thamKhao`, `quyUoc`}. `DoanTuVi` thêm `ketLuan` / `bienThe` / `ghiChu`. API `POST /api/tu-vi/luan-giai` giữ nguyên shape, chỉ thêm trường. CLI in diễn giải từng điều kiện, kết luận, biến thể, 8 cách của hạn và mục mới "SÁCH THỨ HAI — luận theo giờ sinh". Web: ghi chú / kết luận / biến thể trong thẻ đoạn; nhóm "Luận theo bảng luật điều kiện (đợt 8)" ở từng cung; nhóm "Luật hạn" và "Định tạp cục của hạn" ở từng đại hạn; mục sách thứ hai.

**Quy trình đợt 8**: phiên chính (GLM-5.4) lập bảng luật, khung kiểm phủ, oracle, data, test; GLM-5.3-Flash làm theo hợp đồng của phiên chính (nhiệm vụ A port lõi `luan-giai-tu-vi-dot7.ts`; nhiệm vụ B đồng bộ 3 chỗ oracle đổi, tích hợp `types.ts` / `luan-giai-tu-vi.ts`, CLI, web, module `luan-giai-tu-vi-dot8-dao.ts`) và báo đúng 1 test đỏ do chính phiên chính gây ra (test khóa danh sách file data chưa thêm file mới); phiên chính kiểm lại: `npm run typecheck` 0 lỗi, toàn bộ 521 test engine pass (trong đó 49 test đợt 7/8 + 17 test đợt 8B), `npm run verify` 16/16, đọc `git diff` toàn bộ file flash sửa, đọc output CLI thật trên lá mới (đối chiếu từng dòng điều kiện với câu Hán), rồi **đọc lại oracle** và tìm ra lỗi giáp ở trên —flash port đúng oracle nên hai bản cùng sai; lỗi chỉ lộ khi người đọc tự tính lại từ lá số.

**Giới hạn**: bản dịch là tham khảo; 17 câu 论诸星同垣 không dò (lý do từng câu ở trên); bảng luật là cách đọc của người lập — mọi điều kiện in rõ trong kết quả để đối chiếu, không kết luận tổng hợp tốt/xấu; luật hạn đánh giá tại cung của đại hạn theo 12 cung cố định của lá số; sách Đạo Tạng: chỉ phần theo giờ sinh, phần còn lại (12 cung theo sao 十八飛星, luận 18 sao, 卷二 太乙金井局, 卷三) cần dựng lá số 十八飛星 riêng — chưa làm, chờ quyết định; ranh giới khắc trong giờ sách không cho.

### 2.9 Đợt 9 (28/12/2026) — "tìm nguồn cho đủ" + lá số 十八飛星 của sách thứ hai

Mục tiêu đợt 9 theo yêu cầu: (1) các câu luật / cách cục "không dò" phải có NGUỒN để trở nên tính được (hoặc chứng minh không thể tính);
(2) dựng **lá số 十八飛星** để dùng phần còn lại của 《紫微斗數》續道藏本.

**A. Định nghĩa có nguồn cho các câu "không dò" của bảng luật 论诸星同垣** (file nghiên cứu `docs/tham-khao/tu-vi-cach-cuc-nguon-dot9.json` + `tu-vi-nguon-dot9-r2.json`, 231 trích dẫn tự kiểm máy 0 lỗi):

- **昼生/夜生** (3 câu): `src/tu-vi/dinh-nghia-dot9.ts` — 《紫微斗數》續道藏本 "自卯至申六時爲陽爲晝，自酉至寅六時爲陰爲夜" (đối chiếu ảnh scan 冊168 + 3 nguồn khác; biến thể chia 寅–未/申–丑 ghi `bienThe`).
- **空亡** (2 câu + cách): 截路空亡 theo can năm (甲己→申酉…) + 旬空 theo tuần của NĂM sinh — 《全書》卷二 hai 口诀 đều "论本生年"; 《捷览》 "截路最紧，旬空次之"; định nghĩa `KHONG_VONG(loai)` (triet/tuan/caHai).
- **Vòng 12 giai đoạn theo nạp âm năm** (3 câu 纳音): `data/tu-vi/nap-am-truong-sinh.json` (generator `nap-am-truong-sinh.py` cắt máy 《張果星宗》五行長生例 "以生年纳音所取", đối chiếu 25 vị trí với 《神峰通考》) — `VONG_NAP_AM('Mộ'|'Tuyệt'|…)`.
- **Ngũ hành từng sao** (杀临绝地 · 绝处逢生): `data/tu-vi/ngu-hanh-sao.json` (generator `tu-vi-ngu-hanh-sao.py` cắt bài 诸星属五行 của 《紫微斗数捷览》 dòng 839–965 + 《全書》卷一/卷二; 25 sao; 5 sao các sách chép khác nhau ghi đủ mọi hành vào `cacHanh`).
- **明禄暗禄 / 科明暗禄 / 禄逢冲破 / 二官符**: diễn từ chú 《捷览》 (lục hợp `LUC_HOP` từ `data/rules/tuong-tac-chi.json`; 禄逢冲破 từ chú "却被忌来冲破"; 二官符 = sao 官符 của vòng Bác Sĩ + vòng Thái Tuế, ghi METHOD).
- **Kết quả**: 263 câu = **21 đơn giản + 228 có luật + 14 không dò** (8 không dò là cấu hình KHÔNG THỂ xảy ra, kèm `chungMinh` = bằng chứng cấu trúc kiểm máy trên 12 bộ sắp xếp chính tinh; bảng luật `tu-vi-luan-dot7-tohop-bang.py` "31 khoối OK").
- **Lá mẫu phủ**: `scripts/tu-vi-luan-dot7-phu-luat.ts --ghi` quét 6.000 lá → **228/228 câu luật có lá mẫu** (`tests/fixtures/luan-giai-dot7/phu-luat.json`); bản TS so oracle bằng sha256 trên **276 lá phủ** (`phu-oracle.json`, test `luan-giai-tu-vi-dot9-cau-truc.test.ts`).

**B. 17 cách cục "见前批注" → có định nghĩa** (chú 《紫微斗数捷览》 định贵局/定贫贱局): 17 cách diễn thành điều kiện cơ học (七杀朝斗, 日月并明, 明珠出海, 日月同临, 科权禄拱, 府相朝垣, 紫府朝垣, 文星暗拱, 巨机居卯, 明禄暗禄, 科明暗禄, 生不逢时, 禄逢两杀, 马落空亡, 日月藏辉, 禄马佩印, 马头带剑…); quét phủ phát hiện **6 cách của đợt 7 không bao giờ khớp lá**: 1 lỗi điều kiện (禄马佩印), 3 cách đọc lại theo nguồn khác (财与囚仇 / 财印夹禄 / 金舆扶驾), 2 cách bất khả thi cấu trúc (财荫夹印 · 荫印拱身 — 天梁 luôn ở cung kế sau 天相) → **48/48 cách có lá mẫu** (`phu-cach.json`); chỉ còn 马头带剑 không dò (các nguồn mâu thuẫn nhau).

**C. Lá số 十八飛星 (Thập Bát Phi Tinh)** — mục 照膽經四言十八飛星直指序 của 《紫微斗數》續道藏本 (bản thảo dòng 191–334), đối chiếu chéo từng câu với bản in ctcwri CH0856 卷一:

- **Data** (`data/tu-vi/thap-bat-phi-tinh.json`, generator `tu-vi-thap-bat-phi-tinh.py` cắt máy, 45 câu 例 hai bản đối chiếu): 18 sao (12 紫微組 + 杖異毛刃 + 姚刑) + 天哭 ngoài 18 + 4 sao thêm (三台 八座 龍池 鳳閣); bảng 廟地/廟旺 của 18 sao từ bản in (dòng 850–1214, 1293–1335); thứ tự 12 cung đánh số 一…十二 (tên cuối là 相貌宮 Tướng Mạo — không đổi thành Phụ Mẫu).
- **Thuật toán an sao** (theo chính văn 例): 紫微組 從未起子順數至 chi năm rồi 逆布 11 sao; 杖組 從子起正月逆數至 tháng sinh; 刑從酉 / 姚從丑 順數 theo tháng; 哭 tại chi lục hợp chi năm; **Mệnh** 從杖起 giờ sinh順數 đến 卯 (thí dụ sách: 杖 ở 子 + giờ 申 → Mệnh 未); **Thân** 從杖逆數 mỗi cung 2,5 ngày với quy tắc 6 ngày qua cung 3/8/13/18/23/28 "午時不過宮未時過宮" (bản in có đủ câu); **大限** 10 năm/cung (陽男陰女 từ Mệnh thuận, 陰男陽女 từ 申 nghịch), **小運** 1 năm/cung ngược lại; phân loại 陰陽 của 10 can **theo sách** (甲丙戊庚壬 = 陰 — ngược thường, ghi biến thể); sách không ghi tuổi khởi hạn (in rõ trong kết quả).
- **Bản tham chiếu** (`tu-vi-thap-bat-phi-oracle.py`) tự kiểm đúng các thí dụ trong sách (`--kiem`); **bản TS** (`src/tu-vi/phi-tinh.ts`, port GLM-5.3-Flash theo hợp đồng, phiên chính kiểm lại deep-equal 5 lá + 20 fixtures) — `buildLaSoPhiTinh(lsv)`; test `tu-vi-thap-bat-phi.kiem.test.ts` so TS↔oracle tuyệt đối trên 20 lá phủ nhánh (tháng nhuận, Tý muộn, 6 ngày qua cung cả hai nhánh 午/未, ngày 30, dương lịch); test data `tu-vi-thap-bat-phi-du-lieu.test.ts` đối chiếu từng dòng data với hai bản thảo.
- **CLI/API**: cờ `--phi-tinh` (JSON `.phiTinh` + văn bản); `POST /api/tu-vi/phi-tinh`.

**D. Phần còn lại của sách thứ hai** (~22,9k chữ): cắt máy `tu-vi-dot9-cat-con-lai.py` → `docs/tham-khao/tu-vi-dot9-sach2-con-lai.json` (1336 bản ghi, bỏ 2 bản mẫu Wikisource → 1334 đoạn: 論次序, 推論生歲掌法, 精粹限歌斷, 限數斷歌, ○運限定論, 太乙金井局 — bảng hình không văn giải, chỉ tham khảo; 骨肉三局賦) — dịch theo lô GLM-5.3-Flash, phiên chính đọc đối chiếu từng câu trước khi vào data. **258 đoạn có `ghiChu`** (cờ "nguyên văn khó đọc / nghi là …" và 7 chú giải điển tích): phiên chính đọc hết 258 ghi chú; máy kiểm mỗi ghi chú trích đúng chữ Hán của chính đoạn (test `tu-vi-dot9-sach2.kiem.test.ts`). Ghi chú dùng khóa `ghiChu` như đợt 8B — bản TS gắn khóa này vào kết quả (web in "ghi chú: …").

### 2.10 Đợt 10 (28/12/2026) — luận năm theo từng tháng + phong thủy năm

**A. Vận tháng Tử Bình** (`data/rules/van-thang-luan.json` + `engine/luan-giai-van-thang.ts`): 12 tháng của năm xem (trụ theo ngũ hổ tốc `data/rules/ngu-ho-don.json`, ranh giới là 12 TIẾT qua lunar-typescript — cùng nguồn tiết khí engine đã dùng, mốc UTC+8). 9 quy tắc dẫn 25 trích cổ thư đã cắt máy (三命通會 卷二/十/十二, 淵海子平, 五行精紀, 神峰通考 — mỗi trích assert đúng dòng raw; bảng trích nhúng trong generator `bo-sung-van-thang-luan.py` (25 bản ghi gốc từng lưu `/tmp` đợt W1 — nhúng lại vào generator để không phụ thuộc máy)): tháng tam hợp/xung/hợp chi năm xem (五行精紀 "運之三合處為有吉之月，運之四衝處為有兇月" + "太岁与月建相和作福"), trùng/xung trụ tháng sinh (月令 = 運元 "最怕大運並嵗君來衝"), xung trụ ngày (返吟), 戟鋒煞逐月旺干 (三命通會 卷三 "逐月旺干加临，日时带两重者，凶" — bảng nguyên văn ghi tháng 12 là 巳, nghi lỗi khắc của 己, quy tắc không phát), thập thần + dụng thần của can tháng. **7/9 quy tắc METHOD-HEURISTIC**: nguyên văn nói VẬN/DẠI VẬN, áp tương tự cho tháng — data ghi rõ.

**B. Luận lưu tháng Tử Vi** (`src/tu-vi/luu-thang-luan.ts`): 12 lưu tháng (Đấu quân hiện có) → cung gốc + sao chính + độ sáng (`do-sang.json`) + tứ hóa theo can tháng (ngũ hổ tốc, đối chiếu iztro `monthly.mutagen` 144 ô) + tối đa 3 đoạn tham khảo đợt 7 (`G.menhSaoChi`, nguyên văn data).

**C. Phong thủy năm** (`data/phong-thuy/phong-thuy-nam.json` + `engine/phong-thuy-nam.ts`, raw mới trong `raw/phong-thuy-co-thu/` + `raw/phong-thuy-vn/`):
- **協紀辨方書** 欽定 (zh.wikisource 四庫全書本, 卷02/03/04–08/09/10/34, revid 787335–787382): 太歲 (卷三 "百神之統…不可向"), 歲破 = 太歲所衝之辰 ("子年在午順行十二辰"), 三煞 đủ bảng 4 nhóm (卷三 劫煞/災煞/歲煞 李鼎祚 + 考原 "申子辰合水局…三煞在南方巳午未"), 伏兵大禍 (bảng can), 歲德/歲德合 (bảng can 卷三), 九星名義 (卷二 貪狼一白屬水…右弼九紫屬火), 制煞/坐向 (卷三四 "太歳可坐不可向三煞可向不可坐"). 卷09 立成 (年神方位) bảng là ảnh chưa chép chữ — chỉ cắt được tiêu đề.
- **玉匣記** (revid 14252043): 喜神方位歌, 福神方位歌, 財神方位歌 (bảng can→hướng; mục chọn NGÀY — áp cho can NĂM theo lệ thông thư, ghi biến thể).
- **年紫白入中**: 協紀 không có quy tắc này; lấy từ nguồn hiện đại đối chéo khớp (zh.wikipedia [九宮飛星圖](https://zh.wikipedia.org/wiki/九宮飛星圖) revid 94009983 trích 星曆考原 "上元甲子中宮起一白，中元甲子起四綠，下元甲子起七赤" + www.163.com) — **METHOD-HEURISTIC**. Công thức: Giáp Tý 1864 = Nhất Bạch nhập trung, mỗi năm lùi 1 sao; vào trung rồi 順飛 theo Lạc thư.
- **Mệnh quẻ (Bát Trạch, cá nhân theo lá)**: bảng + công thức 福山堂 (fushantang.com j0168, nam (100−yy)÷9, nữ (yy−4)÷9, dư 5 nam寄坤 nữ寄艮; Đông tứ mệnh 1·3·4·9) + nguồn chéo yixiansheng.com — **METHOD-HEURISTIC**. Phát hiện: **bảng nguồn sai 14/14 năm 2000–2013** (lặp hàng cũ) — data cắt nguyên + `canhBao`, engine dùng công thức và gắn cảnh báo; bảng khớp công thức 76/76 năm 1924–1999.
- API `POST /api/phong-thuy-nam`, CLI `--phong-thuy`, web `PhongThuyNamView`.

### 2.11 Đợt 11 (28/12/2026) — lớp trình bày luận giải (học từ xemtuong.net)

**Bằng chứng học cách trình bày**: `raw/nguon-dot11-xemtuong/` — 5 trang render (Cloudflare chặn curl; lưu bằng trình duyệt, log `_log-tai.txt`): 3 bài viết lý thuyết + kết quả luận giải trọn đời (284k chữ) + ghi chép diễn đàn Tử Vi (VĐTT/Tàng Sơn/Tử Vân). Bốn lớp áp dụng, NỘI DUNG vẫn đi qua nguồn đã lưu:
1. **Giáo khoa bổ ngữ cảnh** (`data/tu-vi/giao-khoa.json`, generator `bo-sung-giao-khoa-dot11.py`): ý nghĩa 12 cung + Thân cắt nguyên văn giáo trình Minh Tuệ (`raw/tu-vi-giao-trinh/tuvisaigon.vn/y-nghia-12-cung…txt` — 37 câu, 37/37 khớp nguyên văn) + nguyên tắc Hán từ 全書 卷二 (chương cung + 安身命例 cho Thân) + cách xếp hạng sao (7 mức 庙旺… ở cuối 安身命例 — cùng nguồn do-sang.json). Hiển thị TRƯỚC phần luận mỗi cung trên web, `<details>` đóng; không tham gia tính.
2. **Luận hạn 《全書》卷三 — THAM KHẢO** (`data/tu-vi/luan-han-quan-3.json`, cutter `tu-vi-dot11-luan-han.py`): 6 chương/90 đoạn (论大限十年祸福何如 2 · 论二限太岁吉凶 1 · 论行限分南北斗 3 · 论流年太岁吉凶星杀 1 · 论大小限星辰过十二宫遇十二支所忌诀 9 · 论立命行限宫歌 74), dich tham khảo, tone suy máy từ chữ 吉/凶/祸/福 trong đoạn (quy tắc ghi trong `quyUoc`). Hiển thị trong khối lưu niên; KHÔNG gắn điều kiện lá số.
3. **Khuyến nghị hành động** (`src/tu-vi/khuyen-nghi.ts`): bảng mẫu cố định theo tone + nhóm chủ đề — METHOD-HEURISTIC (mẫu do người lập bảng đặt, KHÔNG trích cổ thư).
4. **Web 2 cột Vận tốt/xấu + khuyến nghị** dưới từng đoạn vận tháng (VanNamView).
API: `/api/tu-vi/luan-giai` thêm `giaoKhoa` (13 khóa); `/api/tu-vi/luu-nien` thêm `luanHanThamKhao` (90 đoạn).

### 2.12 Đợt 12 (29/12/2026) — quét bí mật + máy hóa luận hạn 卷三 + đóng 3 "không dò"

- **Quét bí mật tự động** (`quet-bi-mat.py`, PLAYBOOK P10 + AGENTS): cây làm việc + TOÀN lịch sử git, 4 mẫu; hit `raw/` = bên thứ ba giữ nguyên (xem §0), hit khác → thoát 1.
- **Máy hóa luận hạn 卷三 theo ĐẠI HẠN** (`luan-han-quan-3-danh-gia.json` + `luan-han-quan-3-danh-gia.ts`): 36 đoạn ánh xạ tường minh (行限宫歌 32 theo cung hành hạn + 所忌诀 4 theo CHI NĂM SINH người, hạn đi vào chi bị kiêng — bản thảo 「人生子命忌寅申」), 47 đoạn mơ hồ boQua có lý do; API `luan-giai` khóa `luanHanDaiHan`; `chiCungDaiHan` tiếng Việt; 8 câu có điều kiện 生人 gắn ghi chú cảnh báo đối chiếu.
- **马头带剑 (kc_quy_10) máy hóa** — hết "không dò": dị bản CÁT 《新锓希夷陈先生紫微斗数全书》万历刻本 (识典古籍 SDZJ0170, raw/nguon-dot12/, render trình duyệt) 「同贪羊陀居午位，丙戊镇御边疆」 (đồng thời chứng minh wikisource 「丙戌」 là lỗi in của 丙戊) — dk: Mệnh ở 午 có (天同+Thái Âm HOẶC Tham Lang) + Kình/Đà, can năm 丙/戊 (cấu trúc an sao: 天同/贪狼 không đồng cung; 丙戊 thì 禄在巳 → 擎羊 đúng ở 午). Lá mẫu phủ thật: âm 1998-10-09 09:58 nữ (nhánh Tham Lang) + âm 1986-01-01 16:00 nam (nhánh Thiên Đồng-Thái Âm). Dị bản HUNG 「马头带剑非夭折则主刑伤」 (太微赋/骨髓赋 — 卷一 có cả 3 đọc: cát/hung/chê 格) + chú 《捷览》「羊刃在午守命，卯次之，酉又次之」 — ghi `bt` tham khảo chưa máy hóa. **Cách không dò còn 2** (kc_phu_01/04 — cấu hình bất khả thi).
- **太乙金井局**: cắt máy 12/12 đồ từ text (`thai-vat-kim-tinh.json` + module, cutter `tu-vi-dot12-kim-tinh.py`) — wikisource làm phẳng đối chiếu Kanripo KR5h0055 (10/12 trùng, 2 lệch đã biết); THAM KHẢO không tính. Bộ bảng thứ hai (theo chi trần, DT 1627–1743 / KR 1291–1342) ĐÃ cắt đợt 12b — khóa `theoChiTran` (12 đồ; 6/12 trùng nội dung bộ 1 sau chuẩn hóa, lệch hai bản chỉ ở 卯 ô 15–18).
- **3 dị bản ghi nguồn**: 身宫 (十八飛星 đại hạn — cả DT lẫn Kanripo chép 「從申宫逆數」, đọc 「身宫」 là tu từ bản hợp校本 hiện đại → bienThe, không đổi logic); 丙戊 (kc_quy_10 — lỗi in wikisource); 限吉 (kc_tap_07 — 捷览 「命有正星，限吉则发」 thay 「限前」).
- **Hunt nguồn** (`/tmp/tu-binh-briefs/dot12-hunt-nguon.json`): 10 nguồn đã mở + đánh giá đầy đủ/1 phần/không cho 4 nhóm giới hạn.

### 2.13 Đợt 13 (29/12/2026) — audit src 3 luồng song song + vá 22 finding

3 agent audit chỉ-đọc (engine Tử Bình / modules Tử Vi / BE+CLI+web) với chuẩn "mỗi lỗi phải có bangChung trace (đầu vào → kỳ vọng → thực tế)" — 22 finding (P1×2, P2×8, P3×12); kết quả lưu `/tmp/tu-binh-briefs/dot13-audit-*.json` (engine-binh đã chép trạng thái đã-sửa vào SOURCE này). Đã vá + xác nhận:

- **2 P1 dụng thần**: `dung-than.ts` nhánh thân nhược + `than-cuong-nhuoc.ts` đắc địa dùng `hanhSinhRa(hanhCan)` (hành nhật can sinh ra — TIẾT TẢ) thay vì hành SINH RA nhật can (ẤN) — ngược `khungQuyTac` của chính data. Sửa theo spec; 2 test neo kỳ vọng cũ cập nhật (fixture-chinh: Canh Kim tử mùa Hạ nhưng 4/4 chi có Thổ ấn → **cân bằng**, dụng thần bổ Mộc — bàn tay kiểm điểm 0.8 đắc địa + 0.67 tỷ can).
- **P2 giờ THÔ vs +7**: `lsv.input.hour` là giờ thô theo tz — dot8-dao/dot7 (chiGioSinh + ngayDem)/phi-tinh từng dùng giờ thô → lệch 1 giờ chi khi tz ≠ 7 (xác nhận chạy thật: input 23h tz 8 → lá Hợi nhưng luận giờ sinh trả Tý). Thêm `LaSoTuVi.gioChuanHoa` — 3 module đọc trường này; tz=7 không đổi kết quả.
- **P2 BE/web**: `in`-prototype bypass route truyện (BE + CLI) → hasOwnProperty; BE nhận tz/hour ngoài miền → lá sai im lặng → hàm `kiemLaSoInput()` ở cổng mọi route LaSoInput; App.tsx fetch nền thiếu guard phiên (đối chứng TuViChart có) → `maYeuCau` ref.
- **P3**: /api/bao-cao-nam thiếu kiểm nam · them.gio 0..23 · --baocao isInteger · --luu-gio thứ tự cờ · cache Kinh Dịch · regex 平和 · nhãn tuế-quân tách nguồn trụ gốc/đại vận · cặp hình bộ ba trong tương tác chi · cảnh báo tiết khí lệch khung +7/+8 (quy đổi nowMs).
- **Quyết thiết kế (ghi, không đổi)**: giờ trụ Tử Bình đánh giá trên khung +7 — chỉ đúng mặc định tz=7 (HANDBOOK §7).
- Bộ bảng 2 太乙金井局 xem §2.12b (commit e8546e2).

## 3. Kiểm chứng độc lập — `packages/engine/scripts/verify-vectors.ts` + `packages/engine/tests/vectors.json`

Cột trụ được xác nhận bằng **hai phép tính độc lập đồng thuận** trên 16 fixtures:

1. Engine: lunar-typescript (quy trình §1 + bảng §2).
2. `verify-vectors.ts`: **không dùng logic pillars của thư viện**:
   - Trụ ngày: công thức JDN lịch Gregorian (Fliegel–Van Flandern) neo mốc công bố
     **1949-10-01 = Giáp Tý (甲子)**, tự kiểm chéo bằng mốc công bố thứ hai **2000-01-01 = Mậu Ngọ (戊午)** —
     hai mốc phải nhất quán modulo 60, nếu lệch script DỪNG ngay.
   - Trụ năm: số học `(năm−4) mod 10/12` + ranh giới Lập Xuân (so thời điểm tuyệt đối).
   - Trụ tháng/giờ: Ngu Hổ Độn / Ngu Thử Độn áp dụng tay.
   - Thái Nguyên: can tháng +1, chi tháng +3 (phép phổ biến — xem lưu ý nguồn ở mục 5, điểm 4).
   - *Mượn duy nhất mốc thời gian tiết khí từ thư viện (phần thiên văn, §1).*

Nguồn công bố bên ngoài: fixture **Càn Long (1711-09-25 00:00)** = 辛卯 丁酉 庚午 丙子
(Tân Mão / Đinh Dậu / Canh Ngọ / Bính Tý) — bát tự lưu trong Khâm định Đại Thanh hội điển /
tư liệu cung Thanh, phổ biến rộng rãi trong sách Tử Bình — **engine khớp cả 4 trụ**.

Các ranh giới được test riêng (`packages/engine/tests/tu-tru.test.ts`):
- Ranh giới Lập Xuân (1984-01-15 vs 1984-02-05; 2000-01-01 vs 2000-02-05).
- Ranh giới tiết khí Kinh Trập 2024-03-05 (~10:23 giờ VN): 08:00 và 11:00 cùng ngày khác trụ tháng.
- Tý muộn: 23:30 đổi trụ ngày theo ngày kế tiếp (sect=1); 22:30 giữ nguyên.
- Hướng đại vận 4 trường hợp: dương nam/âm nữ THUẬN, âm nam/dương nữ NGHỊCH + khớp `Yun.isForward()`.

Chạy kiểm chứng: `npx vitest run --root packages/engine` (381 test / 22 file, 27/12/2026) và `npm run verify` (16 fixtures, thoát ≠0 nếu lệch).

### 3.1 Âm lịch Việt Nam — kiểm chéo riêng

- `packages/engine/scripts/am-lich-vn.ts`: thuật toán **Âm lịch Việt Nam** (mốc +7) của
  Hồ Ngọc Đức ("Âm lịch Việt Nam", public domain, chuẩn các trang xem ngày VN) — bộ đối
  chiếu ĐỘC LẬP với lunar-typescript (âm lịch CN, mốc +8; hai lịch có thể lệch ±1 ngày
  quanh mùng 1 ở một số năm, điển hình 1985 lệch cả tháng trong 109 ngày).
- `packages/engine/scripts/kiem-tra-am-lich.ts`: đối chiếu 2 phép tính cho một ngày
  bất kỳ + khứ hồi; chạy `npx tsx packages/engine/scripts/kiem-tra-am-lich.ts [dd/mm/yyyy]`.
- Test `packages/engine/tests/am-lich.test.ts` khoá hành vi: năm 1990 hai lịch đồng thuận
  từng ngày; mốc neo công bố (Tết Canh Ngọ 27/01/1990 = mùng 1 cả VN/CN; Tết Ất Sửu 1985:
  VN 21/01 vs CN 20/02 — khác biệt được phát hiện đúng).
- Nguồn công bố ngày 05/12/1990 = 19/10 Canh Ngọ (ngày Giáp Thìn, tháng Đinh Hợi):
  Báo Nghệ An, Báo Lâm Đồng, xemlicham.com — khớp engine.

## 4. Quy ước đã chọn (có sẵn trong output metadata)

| Quy ước | Lựa chọn | Ghi chú |
|---|---|---|
| Tý muộn (23:00–23:59) | Đổi ngày tại giờ Tý — trụ nhật/thời theo NGÀY KẾ TIẾP (`sect=1`) | Trường phái "Tý muộn giữ ngày hiện tại" dùng `sect=2` — phải cấu hình lại nếu muốn đổi |
| Thứ tự tàng can chi Tỵ | Bính, Canh, Mậu (theo thư viện) | Tam mệnh thông hội liệt 丙戊庚 — tập giống nhau, khác thứ tự phụ khí |
| Chiều trường sinh can âm | Nghịch (phái Uyên Hải Tử Bình) | Tử Bình Chân Thuyền có trường phái khác |
| Đếm tuổi đắp đại vận | 3 ngày = 1 năm (`sect=1` của Yun) | Thư viện có sect=2 tính chính xác đến giây |
| Thập thần trụ ngày | Tỷ Kiên (can trụ ngày ≡ nhật can) | Thư viện không định nghĩa giá trị này |
| Múi giờ | Input mặc định GMT+7; mốc tiết khí thư viện tính theo UTC+8 | Sinh gần ranh giới tiết khí engine tự cảnh báo |
| Thần sát "phải thấy mới lập" | Lộc Thần, Thiên/Nguyệt Đức (+Hợp), Câu Giáo, Nguyên Thần chỉ lập dòng khi lá số **thực có** can/chi đó trong tứ trụ (`chiKhiCo` trong `than-sat.json`) | Nhiều bảng tra liệt kê vị trí kể cả khi không có trong lá số — engine không lập để tránh báo "mang sát" vô nghĩa |
| Câu Giáo / Nguyên Thần theo âm dương nam nữ | Dựa vào **âm dương của CAN NĂM** so với giới tính (dương nam / âm nữ một cách; âm nam / dương nữ ngược lại) | 《三命通會》論勾絞: "阳男阴命…"/"阴男阳命…" (原文 dùng 阴命 = nữ); một số nguồn Việt chỉ chia theo can năm không xét giới tính |
| 12 Thái Tuế | Bảng 12 vị trí từ chi tuổi (19 nguồn Việt đồng thuận); tên hiển thị theo ptm + cổ thư, `tenKhac` ghi tên nguồn Tử Vi | 6/12 vị trí (Thái Tuế, Tang Môn, Quan Phù, Tử Phù, Điếu Khách, Bệnh Phù) khớp 《三命通會》 「五官六死十二病，三丧十一吊来临」 |
| Hai bảng Thái Tuế khác tên 3 sao | Lá Tử Vi lưu niên giữ tên gọi của giáo trình Tử Vi/iztro (Thiếu Dương, Thiếu Âm, Trực Phù); báo cáo Tử Bình giữ tên Thái Dương, Thái Âm, Bệnh Phù. Không đổi tên bên nào — chỉ ghi `tenKhac` và hiện kèm "tức …" | Hai bảng lấy từ hai nguồn độc lập; test `tu-vi-full.test.ts` so 12/12 vị trí theo khoảng cách tới Thái Tuế, chỉ lệch tên |
| Mốc vòng Thái Tuế | Tử Bình neo Thái Tuế ở **chi tuổi** rồi đọc sao đứng tại chi năm; lá Tử Vi lưu niên neo Thái Tuế ở **chi năm lưu niên** | Mỗi bên theo nguồn của mình — so sánh trực tiếp "sao tại chi X" giữa hai màn hình chỉ đúng khi chi năm = chi tuổi |
| Mệnh chủ (Tử Vi) | Tra theo **chi năm sinh** làm mặc định; trả kèm phương án theo **chi cung Mệnh** | Hai cách cho kết quả khác nhau (vd Đinh Mão, Mệnh Sửu → Văn Khúc theo chi năm / Cự Môn theo cung Mệnh). Truyền thống Việt (Toàn Tập QNB §29, Minh Tuệ) dùng chi năm; cổ thư 《全書》安命主 và iztro mặc định dùng cung Mệnh. Web có ô chọn |
| Thân chủ (Tử Vi) | Chi năm sinh; Tý/Ngọ → **Hỏa Linh** | Theo cổ thư 「子午人火玲星…」 + Toàn Tập; iztro zhongzhou ghi Hỏa Tinh (ghi trong `thanChuIztro`) |
| Độ sáng sao (Tử Vi) | 7 mức theo bảng 《紫微斗數全書》卷二; chỉ sao có trong bảng mới có trường `doSang` | Bảng cổ thư dùng tên 得地/利益/平和/不得地 = iztro đắc/lợi/bình/bất |
| Tiểu hạn (Tử Vi) | Cung khởi theo nhóm chi NĂM SINH, 1 tuổi mụ, nam thuận nữ nghịch, chu kỳ 12 | Cổ thư không nói tuổi mụ hay tuổi tuế; Chương 8 + ví dụ Minh Tuệ dùng tuổi mụ |
| Lưu diệu năm (Tử Vi) | Lưu Kình/Đà = Lộc Tồn lưu niên ±1 cung; các sao khác dùng bảng bản mệnh theo can/chi năm lưu niên | Nguồn chỉ nói "an như nguyên cục"; khớp iztro trên 304 lá × 3 năm |
| Đại Hao / Tiểu Hao | Chi năm **+6 / +5** (vị trí Tuế Phá / Tử Phù của vòng 12 Thái Tuế); lập khi bất kỳ trụ nào thấy chi đó | 3 văn bản cổ thư + đa số nguồn Việt đồng thuận; 《五行精紀》q.33 đảo (+5/+6) và 3 định nghĩa khác ở nguồn Việt ghi trong `bienThe` |
| Lưu tháng (Tử Vi) | Mặc định **Đấu quân cổ thư** 安斗君诀: từ cung chi năm xem kể tháng Giêng, nghịch đến tháng sinh, thuận đến giờ sinh; 12 tháng đi thuận | Trùng Bài 15 và iztro (0 lệch trên 10.944 ô). Chương 9 (hocvienlyso) cho 3 cách khởi từ cung tiểu hạn — chọn bằng `tuyChinh.luuThang`; 3 cách đó cần tiểu hạn nên không tính được cho năm xem trước năm sinh |
| Triệt Lộ + Không Vong (Tử Vi) | **Tắt** mặc định; bật bằng `tuyChinh.trietLoKongVong` | Là 截路空亡 cổ thư theo CAN năm (khớp iztro mặc định). Engine mặc định giữ Triệt Không theo THÁNG (Bài 15) — hai cách cho vị trí khác nhau |
| Lưu tinh Việt (Tử Vi) | Tính mặc định trong lưu niên: Lưu Thiên Khốc, Lưu Thiên Hư, Lưu Tuần, Lưu Triệt theo can/chi NĂM XEM | Chỉ có ở giáo trình Việt (Chương 39, Phong Nguyên), iztro không có — tách khỏi `luuDieu` để không lẫn với bộ đối chiếu iztro |
| Tháng nhuận (Tử Vi) | Mặc định `theo-so-thang` (tháng nhuận n tính là tháng n; = iztro `fixLeap=false`); tùy chọn `nua-thang` (mùng 1–15 tính tháng n, từ 16 tính tháng n+1; = iztro `fixLeap=true`) và `thang-sau` (tháng nhuận n luôn tính là tháng n+1; iztro không có) | Cả 3 cách đều có nguồn chữ: lichngaytot.com (coi là 1 tháng); 《紫微斗数精成》 — chia đôi cho 斗君流月 (= `nua-thang`), tính làm tháng sau cho mệnh bàn (= `thang-sau`). Xem `thang-nhuan.json → cheDo` và `dau-quan-luu-thang.json → thangNhuan` |
| Lưu đại hạn (Tử Vi) | Năm 1 = cung gốc; năm 2, 4 = cung xung chiếu; năm 3 = xung chiếu ∓1; năm 5–10 thuận (dương nam/âm nữ) hoặc nghịch (âm nam/dương nữ) | Truyền thống Việt (Tân Biên), 5 văn bản đồng nhất về quy tắc; iztro và cổ thư Wikisource không có; 1 thí dụ mâu thuẫn được ghi lại |
| Lưu ngày / lưu giờ (Tử Vi) | Cung lưu tháng kể mùng 1, thuận mỗi cung 1 ngày; cung lưu ngày kể giờ Tý, thuận mỗi cung 1 giờ. Ngày rơi vào tháng nhuận của NĂM XEM: mùng 1–15 về tháng đó, từ 16 về tháng sau | hocvienlyso Chương 10 + 《紫微斗数精成》 + lichngaytot.com đồng thuận về quy tắc; phép chia đôi tháng nhuận cho 斗君流月 là câu ② của 《紫微斗数精成》 (cùng đoạn với `nua-thang`); nguồn không cho thí dụ kiểm riêng |
| Thai tức / Thai khí (Tử Bình) | Thai tức = ngũ hợp + lục hợp của **TRỤ NGÀY**; Thai khí (受氣) = hợp của **TRỤ GIỜ** | 《五行精紀》卷11 nêu cả hai phép với tên 入胎日/受胎日 và 受气/胎气; 2 nguồn web (福山堂 息元, 网易 起息/起变) gọi phép theo ngày là "thai tức" — engine đi theo cách gọi này; **đợt 4:** 6 nguồn nữa (Việt: Lịch ngày TỐT, Phong Thủy Tường Minh; Trung: 新浪, 算准网, 转运盘, 惠定观象) — 9 ví dụ khớp 9/9; bảng 60 ngày của Lịch ngày TỐT lệch 3 ô (Ất thay Kỷ) |
| Thân cung (Tử Bình) | Tháng 1 đặt ở Tý đi **thuận** tới tháng sinh, đặt giờ sinh lên đó đếm **nghịch** tới giờ Dậu; can = can tháng cộng/trừ **đúng khoảng cách tháng** (Dần = 1 … Sửu = 12) tới cung Thân cung — tức can tháng Ngũ Hổ Độn của cung đó | **METHOD-HEURISTIC**: chỉ có ở 4 trang web hiện đại (sohu.com, 163.com, 新浪, 神机阁); cổ thư tứ trụ chỉ có Mệnh cung. **Sửa lỗi 27/12/2026 (đợt 4)**: trước đó gập về bên ngắn (≤ 6 cung) → sai can ở lá 壬子 癸卯 壬寅 丙午 (ra Mậu Tuất, đúng là 庚戌); 3 thí dụ của 3 nguồn nay khớp |
| Phù Trầm Sát | Chỉ nạp **bước 1**: từ Tuất khởi Tý đi nghịch đến chi năm (= chi năm −2) | Cổ thư tiếp tục đếm từ CUNG MỆNH rồi luận theo cung — Tử Bình không có hệ 12 cung; nguồn Việt cũng dừng ở bước 1 |

## 5. Những chỗ KHÔNG thể "chuẩn tuyệt đối" (khai báo trung thực)

1. **Thân cường/nhược + dụng thần** (METHOD-HEURISTIC): các trường phái chấm khác nhau
   (phù dực vs bệnh thuốc vs cân bằng điều hậu). Engine công bố tham số trong JSON để cấu hình.
2. **Mốc tiết khí**: phụ thuộc thuật toán thiên văn của thư viện (khung UTC+8). Người sinh
   sát ranh giới tiết khí cần kiểm chứng ngoài (bảng thiên văn/紫金山天文台).
3. **Biến thể lịch sử**: các sách cổ chép lệch nhau một số chi tiết (thứ tự tàng can Tỵ,
   chiều can âm trường sinh) — engine chọn một phái và ghi chú rõ trong từng file JSON.
4. **Thai nguyên** (27/12/2026): engine dùng phép phổ biến "can tháng tiến 1, chi tháng tiến 3"
   (lunar-typescript `getTaiYuan`). Kiểm tra lại bản Wikisource thì phép này **KHÔNG thấy** trong
   《淵海子平》 lẫn 《三命通會》 (ghi chú cũ "theo 《渊海子平》" là chưa kiểm chứng — đã bỏ).
   《三命通會》卷二 "論胎元" ghi một phép khác: "以当生前三百日为十月之气…譬甲子日生便以甲子为受胎之日"
   (ngày cách sinh 300 ngày → cùng can chi với ngày sinh). Engine giữ phép phổ biến, dán nhãn rõ trong
   `chart.quyUoc.thaiNguyen`; **Thai tức (胎息) và Thân cung (身宫)** từ 27/12/2026 (đợt 3) đã nạp — không theo thư viện mà theo nguồn đã tải: Thai tức/Thai khí theo 《五行精紀》卷11 (KIỂM-CHÉO, xem §2 `thai-tuc.json`); Thân cung chỉ có ở các bài web hiện đại (METHOD-HEURISTIC), cổ thư tứ trụ không có — đợt 4 (27/12/2026) bổ sung 3 nguồn và **sửa cách lấy can** (xem §4).
5. **Thần sát** (27/12/2026, sau đợt 4 + 4b): 88 sát (+ vòng 12 Thái Tuế), mỗi sát mang `capDo` 6 mức — "cổ thư + nguồn Việt (khớp)" (36), "cổ thư + nguồn Việt (có chỗ lệch)" (18),
   "chỉ cổ thư" (31), "chỉ nguồn Việt ≥2 nguồn" (0), "chỉ nguồn Việt 1 nguồn" (0), "nguồn hiện đại ≥2 (chưa có cổ thư)" (3: Học Sĩ, Thập Linh Nhật, Thiên Quan Quý Nhân). Bảng tra cùng một sát ở các sách khác nhau (điển hình: Thiên Ất can Canh — kaigold.vn ghi Dần Ngọ,
   《三命通會》 ghi Sửu Mùi; Dương Nhẫn can âm "Lộc tiền nhất vị" (cổ thư, ptm) hay "Đế Vượng" (Thiệu Vĩ Hoa); Thái Cực Mậu/Kỷ có Thân theo cổ thư; Thiên Hỷ
   cổ thư "春戊夏丑秋辰冬未" khác phép chi năm −3 của nguồn Việt; Từ Quán cổ thư theo nạp âm năm, nguồn Việt theo can) — engine theo
   cổ thư khi có cổ thư, chỗ lệch ghi trong `bienThe` kèm bảng nguồn Việt. Dị bản GIỮA CÁC CỔ THƯ cũng ghi trong `bienThe` (《五行精紀》q.33 đảo Đại/Tiểu Hao;
   q.23 đọc khác ở 月煞/戟锋煞/天火煞; 天喜神 春戊/春戌; 旌德 biến thể 「又…见辛」 = bảng Nguyệt Đức Hợp). Thập Ác Đại Bại engine tính theo quy tắc "Lộc của can ngày
   rơi vào Không Vong của tuần" nên KHÔNG có 乙丑 (cổ thư +口诀 ptm chép 乙丑 — nghi lỗi chép của 己丑).
   Thiên Hình Sát: nguyên văn 「甲人丙时」 được đọc là 申人 (OCR) — ghi rõ trong dữ liệu.
   **Đợt 3 nạp thêm 6 sat** (nguồn `docs/tham-khao/tu-binh-nguon-dot3.json`, bản thảo `raw/than-sat-dot3/`): 旌德煞 「寅午戌月丙日时」 (tháng → can ngày/giờ), 旌钺煞 loại 1 「寅午戌人寅时」 (chi năm → chi giờ), 劍鋒煞 theo tuần (bản 圖書集成 viết 「甲子旬人」 → engine lấy tuần của NĂM; cổ thư luận theo 12 cung nên phần "chi ở bất kỳ trụ nào" là METHOD-HEURISTIC; 2 bảng ptm lệch cổ thư), 鬼門關 (bảng 12 chi của phatgiao.org.vn — nguồn duy nhất; 口诀 《五行精紀》q.23 khớp 8/8 chi đọc được), 天官貴 「甲戀金雞乙愛猴」 theo CAN NĂM (《五行精紀》; 《選擇紀要》 tra theo can ngày; bảng ptm trạch nhật lệch Nhâm/Quý), 流星火煞 (《星命溯源》 chú nhỏ, tháng → chi — ngữ cảnh gốc là phép hành hạn của hệ thần số). **Chưa nạp — không tìm thấy bảng tứ trụ**: Văn Khúc (cổ thư chỉ có bài 文曲星歌; bảng can → chi chỉ ở sách chọn ngày), Thiên Thọ (天壽 chỉ là tên cách 天壽朝元格), Thiên Phú (天富 chỉ ở sách chọn ngày), Thai Tinh (胎星 chỉ được nhắc tên; 胎神 là sát của hệ thần số), Phiên Lồng, Ám Kính (chưa xác định được chữ Hán), Trục Mã (chỉ có trong cụm 背禄逐马); Hỏa Sát (không có sat tên 火煞 riêng — 天火煞 đã nạp; nếu ý là 流星火煞 thì đã nạp ở trên). **Cổ thư có口诀 nhưng chưa nạp vì cần hệ 12 CUNG hoặc chỉ là điều kiện** (chi tiết `mucTieu.moNeo` trong file nghiên cứu đợt 3): 日刑煞 và 流血煞 (đích = cung Mệnh/tam hợp/xung chiếu; cách đếm chưa đọc được duy nhất), 水溺煞 (3 cặp can chi 丙子/癸未/癸丑, không nói ở trụ nào), 四煞/五鬼 (3 cách giải nghĩa mâu thuẫn trong chính cổ thư), 背禄逐马 (điều kiện can ngày × chi tháng, có ví dụ); chỉ được nhắc tên: 晦氣煞/轉趾煞, 宅舍/破宅煞/田園,
   控神/邀神/窺神/迫神煞, 沐浴煞/隔角/折腰煞/执拗煞/平头煞.
   **Nạp một phần**: 浮沉煞 (chỉ vị trí bước 1 — cổ thư luận tiếp theo CUNG, cần hệ 12 cung); 大耗/小耗 (định nghĩa
   đông đồng thuận nhất chi năm +6/+5; 3 định nghĩa khác ở nguồn Việt ghi trong `bienThe`). Trường `yNghia` của mọi sat là diễn giải tóm tắt (METHOD-HEURISTIC).
   **Đợt 4 + 4b (27/12/2026) — cổ thư tìm thêm cho 9 sát từng "chỉ nguồn Việt"** (nguồn `docs/tham-khao/tu-binh-tu-vi-nguon-dot4.json`, `tu-binh-nguon-dot4b.json`, bản thảo `raw/nguon-dot4/`, `raw/nguon-dot4b/`; nạp bởi mục "NẠP NGHIÊN CỨU ĐỢT 4 + 4B" trong `sinh-than-sat.py`, mỗi bảng lập lại từ nguyên văn rồi so từng ô): Văn Xương — 《選擇紀要》 bảng 年干 10/10, 《果老星宗》 q568/q587 口诀 「庚豬辛犬/辛戌」 lệch ô Tân (戌 — engine Tý); Quốc Ấn — 《果老星宗》 q568 「祿前八位號唐符，第九名為國印宮」 + bảng 10/10 (cổ thư chỉ gọi 國印); Tứ Phế — 《五行精紀》 + 《協紀辨方書》 10/10, dị bản 圖書集成 q600 「丁未」 thay 「丁巳」 (giải luôn chỗ "Bính Tý" sai của lophoctutru); Lưu Hà — 《神峰通考》 「甲鸡乙犬丙羊加…」 10/10 (chấm dứt chỗ bất định Đinh → Dậu/Thân); Phi Đao — bảng trùng 10/10 với 飛刃 (又名 唐符) của 《果老星宗》, nhưng chữ 飛刀 không có trong cổ thư — chỉ khớp về BẢNG, không kết luận về tên; Phúc Tinh Quý Nhân — 《神峰通考》 8/10 (Ất/Quý chỉ nêu Sửu), 《三命通會》卷六 và bảng 《選擇紀要》 lệch; Thiên Y — cổ thư duy nhất 《協紀辨方書》 cho cách KHÁC (「正月起戌」), cách của engine (chi tháng − 1) có ở 3 nguồn Trung hiện đại + Đông Quang (Việt); Học Sĩ, Thập Linh Nhật — chưa thấy cổ thư, ≥2 nguồn hiện đại khớp 10/10. **Thêm sat** Thiên Quan Quý Nhân (「天官遁甲入羊裙」 dẫn theo 《淵海子平》 — 163.com; neo CAN NGÀY; bảng khác hẳn 天官貴 《五行精紀》 và bảng 天官 của Tử Vi — ba bảng trùng tên). **Nguồn thứ hai**: Thiên Quan (3 cổ thư cùng họ口诀: 圖書集成 q557, 《事林廣記》續集 c11, 《星學大成》c01; suanzhun.net + 琴鹤堂 nói rõ neo CAN NĂM), Quỷ Môn Quan (sina.cn bảng 12 cặp khớp 12/12; 《星平会海》 c5; sjxfs168 lệch 4 cặp), Tân Đức Sát (圖書集成 q557 月德貴人 — trùng khít sat Nguyệt Đức; kaigold gọi là Nguyệt đức quý nhân), Tân Việt Sát loại 1 (bảng khớp, mỏ neo khác nhau: 琴鹤堂 chi NĂM ↔ 福山堂 chi THÁNG). **Vẫn không tìm được**: nguồn thứ hai cho Kiếm Phong Sát (theo tuần) và Lưu Tinh Hỏa Sát; bảng tứ trụ cho 6 tên Phiên Lồng, Ám Kính, Trục Mã, Thiên Thọ, Thai Tinh, Thiên Phú (đợt 4b quét 406 file Việt + web: Trục Mã/Thiên Phú chỉ là sao trạch nhật; Thiên Thọ chỉ là sao Tử Vi / cách 天壽朝元). **Khảo sát tên trên 6 trang tổng hợp hiện đại** (zhuxingsheng.com, 福山堂, Phong Thủy Tường Minh, lishirenwu.com, kaigold.vn, thayungkhiem.vn — chỉ ghi nhận tên, không đối chiếu bảng): 23/29 sat "chỉ cổ thư" thấy tên ở ≥1 trang; 6 sat không thấy ở trang nào: Loại Tài Sát, Tài Hội Sát, Kho Đầu Quỷ, Kho Đầu Tài, Dự Sát, Ám Kim Đức Sát.
6. **Bản dịch Việt** (`viet`, `tieuTuongViet` trong `data/kinh-dich/`): DỊCH THAM KHẢO do người phiên dịch trong
   dự án dịch, **không phải bản in** — dùng để đọc hiểu, không dùng để trích dẫn học thuật; chữ Hán mới là bản gốc.
7. **Tử Vi — những chỗ chưa có nguồn hoặc nguồn yếu (sau đợt 3, 27/12/2026)**: (a) lưu niên Văn Tinh — **đã nạp đợt 4** theo sách Tử Vi Giảng Minh (Thiên Phúc Vũ Tiến Phúc; Tập 1 tr.27 sơ đồ + Tập 2 tr.94 chữ; bản PDF, bản chữ pdftotext và ảnh render trong `raw/nguon-dot4/tuvilyso.net/`): an theo HÀNG CAN TUỔI; sách cho CHỮ 7 can, 3 can (Ất, Canh, Tân) chỉ ở sơ đồ (đọc bằng mắt) + bảng thangpham.free.fr; **lệch 1 ô Nhâm** (sách: Dần; thangpham: Dậu) — engine theo sách; hocvienlyso xếp sao vào nhóm "an theo can"; cổ thư Wikisource không có; ảnh Bài 10 vẫn chết;
   (b) Lưu Khôi/Lưu Việt — không có bảng riêng và cổ thư Tử Vi đã tải không có 流魁/流鉞; **đợt 4b có 4 trang chữ** (hocvienlyso ×2, 99986luck.com + bản gốc) nói "an như nguyên cục" theo thiên can của hạn/niên; bảng bản mệnh 安天魁天钺诀 khớp 10/10 — engine dùng bảng bản mệnh (= iztro); (c) lưu tinh truyền thống Việt:
   Lưu Thiên Khốc/Hư/Tuần/Triệt **đã nạp** (đợt 2), đợt 3 có thêm nguồn thứ hai (lasotuvi.com.vn) và cổ thư đối chiếu; Lưu Triệt theo CAN năm (Phong Nguyên, 安截路空亡诀,
   thangpham) khác giáo trình Bài 15 (theo tháng) — engine theo can, ghi cả hai; 1 bài lyso ghi Lưu Tuần lệch bảng 旬中空亡; (d) **lưu đại hạn đã nạp** (đợt 3) theo truyền thống
   Việt — không có trong iztro và cổ thư Wikisource đã lưu; (e) lưu tháng khởi từ cung DẦN: **không có nguồn** — đợt 4b tìm lại: 4 nguồn chữ (hocvienlyso, 99986luck.com, chinazwds.com, 《紫微斗数精成》) đều nói tháng Giêng ở cung ĐẤU QUÂN (= cách mặc định của engine), không nạp cách khởi Dần; lưu nhật/lưu thời
   **đã nạp** (quy tắc rõ ở 3 nguồn, nhưng nguồn không cho thí dụ để kiểm riêng); (f) vòng Tướng Tinh, Phi Liêm (theo chi năm), Thiên Vu/Thiên Nguyệt/Âm Sát không có trong cổ thư
   Wikisource — nguồn là trang khẩu诀 + bản dịch Chương 4; (g) 截空 1 cung của iztro zhongzhou không có cổ thư (截路空亡 2 cung và 旬中空亡 thì CÓ, đã nạp đợt 3); (h) các bảng
   giáo trình chỉ còn dạng ảnh đã chết (`an-sao-luu-ha.png`, `bang-an-tu-hoa.png`, ảnh lưu niên Văn Tinh ở hocvienlyso.org; ảnh huyenhocvadoisong.com — site mất DNS) — bảng
   engine vẫn khớp iztro và/hoặc cổ thư; **đợt 4 đã có nguồn chữ thay thế** cho Thiên Quan/Thiên Phúc/Thiên Trù (口诀 安天官天福貴人訣, 安天廚訣 — ncc.com.tw, 福山堂; bảng 国学典籍网, 福山堂 tứ trụ; biến thể Thiên Trù Quý → Tuất ở thangpham + sơ đồ Tử Vi Giảng Minh) và Văn Tinh (sách Tử Vi Giảng Minh); riêng Hỏa–Linh và tứ hóa Canh–Tân–Nhâm vẫn chỉ còn iztro + cổ thư; (i) tháng nhuận: nguồn nêu 3 cách — coi là 1 tháng (lichngaytot.com), chia đôi từ ngày 16
   (《紫微斗数精成》 cho 斗君流月; = iztro `fixLeap=true`), và riêng MỆNH BÀN thì 《精成》 tính tháng nhuận làm tháng sau hẳn — engine có đủ 3 cách (thêm `thang-sau` ngày 27/12/2026), mặc định không đổi;
   (j) các chỗ hai trường phái khác nhau và engine chọn một: Mệnh chủ (2 cách tra, trả cả hai), Thân chủ Tý/Ngọ (Hỏa Linh — iztro: Hỏa Tinh), Nguyệt Đức (Tỵ — cổ thư
   Toàn Thư: Tý), Lưu Hà can Đinh/Canh, Hỏa–Linh (âm dương nam nữ đổi chiều — iztro luôn thuận), Triệt Không (tháng — iztro: can năm; cổ thư có sẵn qua `trietLoKongVong`),
   Hóa Khoa tuổi Nhâm (Thiên Phủ — iztro: Tả Phụ). Đã tải nhưng chưa dùng: Chương 6, 31, "Lưu niên".
