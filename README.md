# Tu Bình — app lá số Tử Bình Tứ Trụ

Monorepo 3 tầng, npm workspaces:

```
tu-binh/
├── packages/
│   └── engine/        # @tu-binh/engine — engine thuần TS (tứ trụ, thập thần, đại vận...)
│       ├── src/       #   mã nguồn engine + CLI
│       ├── data/       #   rules/ (bảng quy tắc Tử Bình, thần sát, Mệnh cung, Thai tức/Thân cung), tu-vi/ (bảng an Tử Vi),
│       │               #   kinh-dich/ (64 quẻ + hào từ + Thập Dực) — mọi file JSON có trường "source"
│       ├── tests/     #   1267 test (40 file) + vectors.json (16 fixtures kiểm chứng độc lập) + fixtures/luan-giai-dot7/ (12 đáp án oracle đợt 7–8) + fixtures/luan-giai-dot8-dao/ (12 đáp án oracle đợt 8B)
│       └── scripts/   #   verify-vectors.ts (suy diễn độc lập JDN + Độn), lay-thap-duc.ts (lấy/đối chiếu
                        #   chữ Hán Kinh Dịch từ Wikisource), sinh-than-sat.py (sinh than-sat.json từ cổ thư + nguồn Việt),
                        #   bo-sung-tu-vi-dot2.py / bo-sung-tu-vi-dot3.py (nạp nguồn có đối chiếu cho data Tử Vi),
                        #   bo-sung-thai-tuc.py (Thai tức/Thai khí/Thân cung), bo-sung-thang-nhuan-dot3.py (3 cách tháng nhuận),
                        #   bo-sung-tu-vi-dot4.py (đợt 4/4b: Lưu Niên Văn Tinh, nguồn chữ Thiên Quan/Phúc/Trù, lưu tháng, Lưu Khôi/Việt), ra-soat-nguon.py (rà soát + thống kê mọi dẫn nguồn)
                        #   bo-sung-van-nam-luan.py (đợt 5: cắt 75 đoạn cổ thư luận vận/năm, kiểm 110 câu luật → sinh data/rules/van-nam-luan.json),
                        #   bo-sung-tu-vi-luan.py (đợt 6: cắt 550 đoạn 《紫微斗數全書》 luận sao × cung/hạn/năm, chia đợt dịch, → sinh data/tu-vi/luan-giai.json),
                        #   tu-vi-luan-kiem-tra/ (đợt 6: gộp bản dịch flash, bảng sửa sau khi đối chiếu, kiểm 吉→cát/凶→hung từng dòng; có cả bản đợt 7)
                        #   bo-sung-tu-vi-luan-dot7.py (đợt 7: cắt 539 đoạn phần còn lại của 《紫微斗數全書》 → sinh data/tu-vi/luan-giai-dot7.json; dùng parser
                        #   tu-vi-luan-dot7-phan-tich.py (tách câu luật thành khoá sao/can/chi) + tu-vi-luan-dot7-sinh.py (bảng 31 cách cục dò được)),
                        #   tu-vi-luan-dot7-oracle.py (bản tham chiếu Python của phép đối chiếu — bản TS phải trùng khớp tuyệt đối),
                        #   tu-vi-luan-dot7-snapshot.py (ghi đáp án oracle của 12 lá mẫu cho test so TS ↔ oracle),
                        #   tu-vi-luan-dot7-tohop-bang.py (đợt 8: BẢNG LUẬT ĐIỀU KIỆN tay của 225 câu 论诸星同垣 + khung diễn điều kiện
                        #   tu-vi-luan-dot7-tohop-luat.py — kiểm phủ từng ký tự, 31/31 khoối; chạy file này để kiểm bảng),
                        #   bo-sung-tu-vi-luan-dot8-dao.py (đợt 8B: cắt 43 đoạn 《紫微斗數》續道藏本 theo GIỜ SINH → data/tu-vi/luan-giai-dot8-dao.json),
                        #   tu-vi-luan-dot8-dao-oracle.py + tu-vi-luan-dot8-dao-snapshot.py (bản tham chiếu + đáp án của đợt 8B),
                        #   ĐỢT 9: nap-am-truong-sinh.py (vòng 12 giai đoạn theo nạp âm năm) · tu-vi-ngu-hanh-sao.py (ngũ hành 25 sao) ·
                        #   tu-vi-thap-bat-phi-tinh.py (cắt máy lá số 十八飛星) · tu-vi-thap-bat-phi-oracle.py (oracle, --kiem thí dụ sách) ·
                        #   tu-vi-luan-dot7-phu-luat.ts (quét 6.000 lá phủ 228 câu + 48 cách) · tu-vi-luan-dot7-phu-snapshot.py (đáp án 276 lá phủ) ·
                        #   tu-vi-dot9-cat-con-lai.py + tu-vi-dot9-gop-dich.py + bo-sung-tu-vi-dot9-sach2.py (phần còn lại sách thứ hai: 1334 đoạn)
                        #   đợt 10: bo-sung-van-thang-luan.py (vận tháng) + phong-thuy-nam.py (data phong thủy năm) — đợt 11: bo-sung-giao-khoa-dot11.py + tu-vi-dot11-luan-han.py (giáo khoa + luận hạn 卷三)
                        #   đợt 12: quet-bi-mat.py (quét bí mật cây + lịch sử) + bo-sung-luan-han-danh-gia.py (máy hóa luận hạn đại hạn) + tu-vi-dot12-kim-tinh.py (bộ bảng 2 Kim Tỉnh)
                        #   đợt 12b PWA: apps/web/public/{manifest.webmanifest, sw.js, icon.svg} — cài lên màn hình chính, offline shell (/api luôn mạng)
                        #   kiem-tai-lieu.py (chỉ đọc: kiểm mọi đường dẫn/cờ lệnh/route trong HANDBOOK.md + PLAYBOOK.md + AGENTS.md còn tồn tại)
├── apps/
│   ├── be/            # @tu-binh/be  — API node:http (GET /health, GET /api/la-so/loai, POST /api/chart)
│   ├── web/           # @tu-binh/web — Phase 2: Vite + React + TS, chọn loại lá số, gọi BE qua proxy /api
│   └── mobile/        # @tu-binh/mobile — Phase 3 (placeholder)
├── SOURCES.md         # nguồn dữ liệu + mức độ kiểm chứng — ĐỌC TRƯỚC KHI SỬA RULES
├── HANDBOOK.md        # kiến trúc, data, quy ước, hệ thống kiểm chứng, quyết định đã chọn, cạm bẫy, backlog
├── PLAYBOOK.md        # quy trình thao tác theo tình huống (thêm nguồn, sửa bản dịch, oracle-first, giao flash, chốt đợt, sự cố)
├── AGENTS.md          # quy tắc bắt buộc cho agent/phiên làm việc mới + bốn lệnh kiểm — ĐỌC ĐẦU TIÊN
└── tsconfig.base.json
```

## Tài liệu để tiếp tục phát triển (không cần đọc lại code)

| File | Đọc khi nào |
|---|---|
| `AGENTS.md` | Trước khi làm bất cứ việc gì — quy tắc không được phá + bốn lệnh kiểm |
| `HANDBOOK.md` | Muốn **hiểu** hệ thống: có gì, ở đâu, vì sao vậy (§0 nguyên tắc, §1 bản đồ, §2 mô hình dữ liệu, §3 quy ước, §4 kiểm chứng, §5 lịch sử đợt, §6 quyết định đã chọn, §7 cạm bẫy, §8 backlog) |
| `PLAYBOOK.md` | Muốn **làm** một việc: P0 vào phiên mới → P1–P8 quy trình theo tình huống → P9 giao flash → P10 chốt → P11 sự cố → P12 lệnh nhanh |
| `SOURCES.md` | Đụng đến dữ liệu: nguồn của từng bảng + mức kiểm chứng |

Sau khi đổi code/data, kiểm tài liệu còn đúng: `python3 -I packages/engine/scripts/kiem-tai-lieu.py` (phải ra 0 LỖI).

## Lệnh hay dùng (chạy ở root)

```bash
npm install                 # link workspaces
npm test                    # toàn bộ test các workspace
npm run verify              # kiểm chứng độc lập 16 fixtures tứ trụ (JDN + Độn, không dùng lunar-typescript)
npm run typecheck           # tsc --noEmit các workspace
npm run cli -- --solar "1990-05-15 14:30" --gender nam        # CLI engine
npm run cli -- --solar "1990-05-15 14:30" --gender nam --luan # + luận giải tiếng Việt
npm run cli -- --lunar "1990-04-21 14:30" --gender nu --json  # nhập âm lịch
npm run cli -- --solar "1990-12-05 10:30" --gender nam --baocao 2027  # + khải luận năm (quẻ Mai Hoa, 12 tháng)
npm run cli -- --solar "1990-12-05 10:30" --gender nam --van-nam                 # + luận giải 8 đại vận và từng năm trong vận (32 quy tắc / 110 trường hợp, dẫn cổ thư)
npm run cli -- --solar "1990-12-05 10:30" --gender nam --van-nam --van-nam-nam 2027  # in luận giải chi tiết của năm 2027
npm run cli -- --solar "1990-12-05 10:30" --gender nam --luan-giai --luan-giai-nam 2027  # + luận giải Tử Vi (Mệnh, 12 cung, đại hạn, lưu niên 2027 — trích 《紫微斗數全書》; kèm bổ sung đợt 7: sao ở chi, cách cục, luận theo sao; đợt 8: bảng luật điều kiện 论诸星同垣 theo cung/hạn/lưu, 8 cách của đại hạn, sách thứ hai luận theo giờ sinh)
npm run cli -- --solar "1990-12-05 10:30" --gender nam --bai-luan   # + BÀI LUẬN Tử Vi (đợt 15: máy chọn + xếp câu có nguồn — quy ước, khái quát, chương chủ đề, đại hạn kèm 卷三, 12 năm lưu niên; --bai-luan-so-nam 49 mở rộng cửa sổ kiểu cochoc)
npm run cli -- --solar "1990-12-05 10:30" --gender nam --luan --que 14 --truyen tu-quai  # + quẻ, Thập Dực
npm run cli -- --solar "1990-12-05 10:30" --gender nam --tu-vi --luu-nien 2027              # lá số Tử Vi đủ sao + lưu niên (tiểu hạn, lưu diệu, lưu tháng, lưu tinh)
npm run cli -- --solar "1990-12-05 10:30" --gender nam --tu-vi --triet-lo --luu-nien 2027 --luu-thang tieu-han-nguoc  # + Triệt Lộ/Không Vong (cổ thư), lưu tháng theo Chương 9
npm run cli -- --solar "1987-06-01 10:30" --gender nam --tu-vi --luu-nien 2026 --luu-ngay 15/8 --luu-gio 14    # + lưu đại hạn, lưu ngày/lưu giờ của 15/8 âm (kèm giờ)
npm run cli -- --solar "1987-06-01 10:30" --gender nam --tu-vi --luu-nien 2023 --luu-ngay 20/2 --luu-nhuan   # ngày 20 tháng nhuận 2/2023 → tính như tháng 3 (《紫微斗数精成》 chia đôi tháng nhuận)
npm run cli -- --lunar "2023-02-04 10:30" --leap --gender nam --tu-vi --thang-nhuan thang-sau   # sinh tháng nhuận: 3 quy ước có nguồn (theo-so-thang | nua-thang | thang-sau)
npx tsx packages/engine/scripts/lay-thap-duc.ts            # đối chiếu chữ Hán Kinh Dịch với Wikisource (thoát 2 nếu lệch)
python3 -I packages/engine/scripts/sinh-than-sat.py         # sinh lại data/rules/than-sat.json từ cổ thư + nguồn Việt
python3 -I packages/engine/scripts/bo-sung-tu-vi-dot2.py    # nạp lại nguồn đợt 2 (Mệnh/Thân chủ, độ sáng, tiểu hạn, lưu diệu…) cho data Tử Vi
python3 -I packages/engine/scripts/bo-sung-tu-vi-dot3.py    # nạp lại nguồn đợt 3 (Đấu quân/lưu tháng, Triệt Lộ/Không Vong, lưu tinh Việt, lưu đại hạn, lưu nhật/lưu thời) cho data Tử Vi
python3 -I packages/engine/scripts/bo-sung-thai-tuc.py    # sinh lại data/rules/thai-tuc.json (Thai tức, Thai khí, Thân cung — từ nghiên cứu đợt 3 + 4)
python3 -I packages/engine/scripts/bo-sung-tu-vi-dot4.py    # nạp lại nguồn đợt 4/4b (sao Lưu Niên Văn Tinh, nguồn chữ Thiên Quan/Thiên Phúc/Thiên Trù, lưu tháng, Lưu Khôi/Lưu Việt) cho data Tử Vi
python3 -I packages/engine/scripts/bo-sung-van-nam-luan.py  # sinh lại data/rules/van-nam-luan.json (luận vận/năm) từ file nghiên cứu; kiểm từng câu luật trước khi ghi
python3 -I packages/engine/scripts/bo-sung-tu-vi-luan.py --sinh   # cắt lại (giữ bản dịch theo id) + sinh data/tu-vi/luan-giai.json (luận Tử Vi, 550 đoạn đã dịch đủ); --batch chia đợt dịch cho flash
python3 -I packages/engine/scripts/ra-soat-nguon.py       # rà soát mọi trích dẫn so với bản thảo đã tải + thống kê nguồn → docs/tham-khao/thong-ke-nguon.md (--kiem-url: kiểm URL còn sống)
python3 -I packages/engine/scripts/kiem-tai-lieu.py       # kiểm HANDBOOK.md / PLAYBOOK.md / AGENTS.md còn đúng với code (đường dẫn, cờ lệnh, route; thoát ≠ 0 nếu lệch)
python3 -I packages/engine/scripts/bo-sung-tu-vi-luan-dot7.py --sinh   # đợt 7: cắt lại 539 đoạn (giữ bản dịch theo id) + sinh data/tu-vi/luan-giai-dot7.json
python3 -I packages/engine/scripts/tu-vi-luan-dot7-snapshot.py         # đợt 7: ghi lại đáp án oracle (chạy lại sau khi đổi data hoặc oracle)
python3 -I packages/engine/scripts/tu-vi-luan-dot7-oracle.py /tmp/la-so.json --nam 2027,2028 --xem cachCuc   # xem phép đối chiếu đợt 7/8 trên một lá số JSON (--tu-vi --json; --luu-nien-file cho luật lưu)
python3 -I packages/engine/scripts/tu-vi-luan-dot7-tohop-bang.py         # đợt 8: kiểm phủ bảng luật điều kiện tay của 225 câu (31 khoối OK · 0 lỗi); sửa bảng xong → bo-sung-tu-vi-luan-dot7.py --sinh
python3 -I packages/engine/scripts/bo-sung-tu-vi-luan-dot8-dao.py --sinh   # đợt 8B: cắt lại 43 đoạn sách thứ hai (giữ bản dịch theo id) + sinh data/tu-vi/luan-giai-dot8-dao.json
python3 -I packages/engine/scripts/tu-vi-luan-dot8-dao-snapshot.py       # đợt 8B: ghi lại đáp án oracle (chạy lại sau khi đổi data hoặc oracle)
python3 -I packages/engine/scripts/bo-sung-thang-nhuan-dot3.py   # thêm chế độ tháng nhuận "thang-sau" (《紫微斗数精成》) + nguồn chữ cho 2 chế độ đã có
npm run be                  # chạy BE tại http://localhost:8787
npm run web                 # chạy web tại http://localhost:5173 (cần BE đang chạy)
```

## Gọi API BE

```bash
curl -s localhost:8787/health
curl -s localhost:8787/api/la-so/loai        # danh mục loại lá số (nguồn sự thật cho UI)
curl -s -X POST localhost:8787/api/chart -H 'Content-Type: application/json' \
  -d '{"calendar":"duong","date":{"year":1990,"month":5,"day":15},"hour":14,"minute":30,"gender":"nam","tz":7}'
curl -s -X POST localhost:8787/api/chart -H 'Content-Type: application/json' \
  -d '{...như trên..., "loai":"tu-vi", "tuyChinh":{"trietLoKongVong":true}}'   # lá số Tử Vi (124 sao + độ sáng, Mệnh/Thân chủ, tứ hóa, đại hạn; tùy chọn bật Triệt Lộ + Không Vong)
curl -s -X POST localhost:8787/api/bao-cao-nam -H 'Content-Type: application/json' \
  -d '{"input":{...như trên...},"nam":2027}'        # khải luận năm (12 tháng ★ heuristic, quẻ Mai Hoa, vòng 12 Thái Tuế)
curl -s -X POST localhost:8787/api/van-nam -H 'Content-Type: application/json' \
  -d '{"calendar":"duong","date":{"year":1990,"month":12,"day":5},"hour":10,"minute":30,"gender":"nam","tz":7}'  # luận giải 8 đại vận + 80 năm (luôn theo Tử Bình) → {vanNam}
curl -s -X POST localhost:8787/api/tu-vi/luan-giai -H 'Content-Type: application/json' \
  -d '{"input":{...như trên..., "loai":"tu-vi"},"nam":2027}'   # luận giải Tử Vi: Mệnh, 12 cung, 12 đại hạn, lưu niên 2027 (trích 《紫微斗數全書》) → {luanGiaiTuVi}
                                                                #   + đợt 7: doanDot7 theo cung/năm, dot7 {menhChi, cachCuc, thamKhao, thamKhaoSao}, quyUocDot7
                                                                #   + đợt 8: doanDot7 có thêm câu khớp của bảng luật điều kiện (ketLuan/bienThe/ghiChu); daiHan[].doanDot7 + cachDot7 (8 cách của hạn); dot7.demLuat; dot8Dao
curl -s -X POST localhost:8787/api/tu-vi/bai-luan -H 'Content-Type: application/json' \
  -d '{"input":{...như trên..., "loai":"tu-vi"},"tuNam":2026}'   # bài luận Tử Vi (đợt 15): máy chọn + xếp câu có nguồn, 12 năm lưu niên từ tuNam → {baiLuan}
curl -s -X POST localhost:8787/api/tu-vi/luu-nien -H 'Content-Type: application/json' \
  -d '{"input":{...như trên...},"nam":2027,"tuyChinh":{"luuThang":"dau-quan"}}'  # lưu niên Tử Vi (12 cung lưu, 2 vòng, tiểu hạn, lưu đại hạn, lưu diệu, lưu tứ hóa, Đấu quân + 12 lưu tháng, lưu tinh Việt)
curl -s -X POST localhost:8787/api/tu-vi/luu-nien -H 'Content-Type: application/json' \
  -d '{"input":{...như trên...},"nam":2027,"them":{"ngayAm":15,"thangAm":8,"gio":14}}'  # + lưu ngày / lưu giờ của 15/8 âm (bỏ "gio" để chỉ tính lưu ngày)
```

## Trạng thái các loại lá số

| Loại | Trạng thái |
|---|---|
| **Tử Bình Tứ Trụ** | ✅ Tứ trụ, thập thần, cường nhược/dụng thần, đại vận/lưu niên, Mệnh cung, **Thai tức / Thai khí** (《五行精紀》卷11 — hợp của trụ ngày / trụ giờ), Thân cung (nguồn web hiện đại — dán nhãn rõ; đợt 4 sửa cách lấy can), **88 thần sát + vòng 12 Thái Tuế** (nguyên văn 《三命通會》《淵海子平》《五行精紀》《星命溯源》《選擇紀要》《協紀辨方書》《神峰通考》《果老星宗》… đối chiếu máy với nguồn Việt/Trung hiện đại; mỗi sát ghi 1 trong 6 mức kiểm chứng — 54 sát có cổ thư đối chiếu được (36 khớp, 18 có chỗ lệch ghi rõ), 31 chỉ có cổ thư, 3 chỉ có nguồn hiện đại ≥2, không sát nào còn "chỉ nguồn Việt"; sat chưa nạp và lý do ghi ở SOURCES.md §5), luận giải + tự sự, khải luận năm (quẻ Mai Hoa, 12 tháng, Thái Tuế), **luận giải đại vận + từng lưu niên** (32 quy tắc / 110 trường hợp trên 73 đoạn 《三命通會》《五行精紀》《淵海子平》《神峰通考》, mỗi đoạn hiện nguyên văn + dịch tham khảo; 6 quy tắc heuristic được dán nhãn). Kèm module **Kinh Dịch**: 64 quẻ từ, 386 hào từ, 386 tiểu tượng, Thập Dực (308 dòng) nguyên văn từ Wikisource + dịch Việt tham khảo đã hiệu đính và rà nhất quán thuật ngữ (吉/凶 dịch là cát/hung, có test khóa) |
| **Tử Vi Đẩu Số** | ✅ 124 sao (14 chính tinh, phụ tinh, lục sát, tạp quỹ — gồm Lưu Niên Văn Tinh của Tử Vi Giảng Minh) + độ sáng, Mệnh chủ/Thân chủ, tứ hóa, 4 vòng 12 cung, đại hạn, lưu niên + tiểu hạn + **lưu đại hạn** (truyền thống Việt) + lưu diệu + lưu tứ hóa + **lưu tháng (Đấu quân cổ thư)** + **lưu ngày/lưu giờ** + **lưu tinh truyền thống Việt**, 3 quy ước tháng nhuận (mỗi cách có nguồn; chọn trên web/API/CLI), sao tùy chọn Triệt Lộ + Không Vong (cổ thư) — mọi sao đều có khẩu quyết/nguồn văn bản (giáo trình Minh Tuệ + cổ thư 《紫微斗數全書》《Toàn Tập》), **luận giải theo 《紫微斗數全書》** (550 đoạn cắt máy: văn Mệnh 35 sao, 95 câu theo nhóm chi, 255 dòng sao × 11 cung, 57 bài hỏi–đáp,诀 vào hạn, luận đại hạn/lưu niên, kỵ诀 theo chi tuổi, bài luận Hóa Lộc/Quyền/Khoa/Kỵ cho sao mang hóa; đối chiếu cơ học vế điều kiện kèm vế phủ định; bản dịch tham khảo đã đối chiếu nguyên văn toàn bộ 550 đoạn; sao không có câu riêng trong sách không suy diễn), **bổ sung đợt 7** — các phần còn lại của sách, 539 đoạn cắt máy: Mệnh theo địa chi, sao ở chi, lưu niên theo chi Thái Tuế, 31 cách cục dò được trên lá số (+25 cách sách không cho định nghĩa kiểm được), câu 论诸星同垣 ghép được, phú/luận người/thập đẳng luận in để tham khảo; bản TypeScript phải trùng khớp tuyệt đối với bản tham chiếu Python trên 12 lá mẫu (có test), SOURCES.md §2.7), **đợt 8 — độ sâu luận Tử Vi**: **bảng luật điều kiện do người lập** cho 225/263 câu 论诸星同垣 (24 loại điều kiện: sao ở cung, tam phương tứ chính, giáp, đối, kề, độ sáng, can/chi năm sinh, giới tính, vòng Trường Sinh/Thái Tuế, lưu diệu/lưu hóa…; kiểm phủ từng ký tự nên không có luật nào lập theo trí nhớ; mỗi dòng điều kiện in ra để đối chiếu; 17 câu không dò có lý do), luật hạn đánh giá tại từng đại hạn + 8 cách 定杂局 của đại hạn (2 dò / 6 không dò), **sách Tử Vi thứ hai** 《紫微斗數》續道藏本 — phần tính theo giờ sinh (43 đoạn: luận giờ sinh của trẻ, mệnh tinh theo giờ và khắc, tên 12 giờ), SOURCES.md §2.8), **đối chiếu thư viện iztro 2.7.1 trên 352 lá (bộ 1) + 304 lá (bộ đợt 2, 3 — gồm 10.944 ô lưu tháng), 0 lệch** (khác biệt trường phái được ghi rõ). Xem SOURCES.md §2.3 |

Nguyên tắc dự án: **mọi bảng tính toán phải có nguồn tài liệu** (`data/rules/*.json` + `data/tu-vi/*.json` có trường
`source`), không suy đoán. Chi tiết mức độ kiểm chứng từng bảng xem `SOURCES.md`; thống kê + kết quả rà soát máy mọi dẫn nguồn: `docs/tham-khao/thong-ke-nguon.md` (sinh bởi `packages/engine/scripts/ra-soat-nguon.py`).
