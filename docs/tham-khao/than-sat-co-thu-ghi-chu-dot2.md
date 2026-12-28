# Ghi chú đợt 2 — trích thần sát còn thiếu từ cổ thư trên đĩa (2026-12-27)

File dữ liệu: `docs/tham-khao/than-sat-co-thu.json` (mảng `chuong` 37 → 62 mục; `khongCoTrongCoThu` 16 → 21). Brief: `/tmp/tu-binh-briefs/than-sat-co-thu-2.md`. Không sửa file nào trong `packages/` hay `apps/`; không tải trang web mới.

## 1. Nguyên tắc đã theo

- `vanBan` / `khoQuyet` cắt MÁY MÓC theo số dòng + cặp mốc chữ từ `docs/tham-khao/raw/than-sat-co-thu/*.wiki.txt` (script: nối dòng ngắt cứng, bỏ `==tiêu đề==`, `<onlyinclude>`, `{{Novel|}}`, `{{SKQS header|}}`, `{{SK anchor|}}`; `{{SK notes|X}}` → `(小字注：X)`; `{{SKchar|N}}` → `〔缺字#N〕` — đúng `ghiChuChung`).
- Mọi chuỗi chữ Hán trong 25 mục mới (kể cả trong lời phân tích) đều lấy qua hàm cắt chuỗi từ file, không gõ tay. Vì file bản giản thể viết chữ giản, `tenHan` của mục mới dùng đúng chữ của file (vd 剑锋煞, 旌钺煞, 总论诸神煞) — KHÁC quy ước phồn thể của 37 mục cũ; engine so tên nên chuẩn hóa giản/phồn.
- Thụt lề: file hiện có dùng **2 dấu cách** (`json.dumps(indent=2)` tái tạo đúng từng byte bản gốc). Brief ghi "thụt lề 1 (như file hiện có)" — đã giữ nguyên định dạng thật của file (indent=2) để 37 mục cũ không bị đổi một byte; `ensure_ascii=False`.
- Hệ 12 CUNG: trên đĩa chỉ có 命宫 («此法看是何月生人坐于何时，然后方定命坐何宫。先将所生之月从子上起正月，亥上二月，戌三，酉四，申五，未六、午七，已八，辰九，卯十，寅十一，丑十二，逆行十二位，次将所生之时加于所生之月，顺行十二位，逢卯即安命宫»); tên/thứ tự 11 cung còn lại (財帛, 田宅, 子女…) KHÔNG có bảng nào — các sát đo theo cung (剑锋煞, 日刑煞, 流血煞, 浮沉煞) vì vậy không lập được bảng đầy đủ.

## 2. Danh sách 25 mục mới (id · tên Hán · nguồn · dòng · trạng thái)

- `nguyetSat` · 月煞 (nằm trong chương 论天月德 — quyển 3) · 三命通會/卷三 (01-tam-minh-thong-hoi-quan-3.wiki.txt) dòng 480-481 · **có bảng rõ (neo = tháng); không nói gặp ở trụ nào**
- `thienHyThan` · 天喜神 (nằm trong chương 论天月德 — quyển 3) · 三命通會/卷三 (01-tam-minh-thong-hoi-quan-3.wiki.txt) dòng 487-487 · **có口诀; neo = mùa (theo tháng);「春戊」nghi 戌; không nói gặp ở trụ nào**
- `cuongDucSat` · 旌德煞 (nằm trong chương 论天月德 — quyển 3) · 三命通會/卷三 (01-tam-minh-thong-hoi-quan-3.wiki.txt) dòng 488-494 · **có口诀 nhưng mỏ neo mơ hồ (nhóm chi của tháng hay năm?); đích = can ngày/giờ**
- `cuongVietSat` · 旌钺煞 — loại 1 (theo GIỜ; nằm trong chương 论天月德 — quyển 3) · 三命通會/卷三 (01-tam-minh-thong-hoi-quan-3.wiki.txt) dòng 491-494 · **có口诀 nhưng mỏ neo mơ hồ (nhóm chi của tháng hay năm?); đích = chi giờ**
- `cuongVietSatLoai2` · 又有一种旌钺煞 — loại 2 (theo chi năm; chương 论天月德 — quyển 3) · 三命通會/卷三 (01-tam-minh-thong-hoi-quan-3.wiki.txt) dòng 496-498 · **có bảng rõ (neo = chi năm, chữ 人); không nói gặp ở trụ nào**
- `tamCongSat` · 三公煞 (chương 论天月德 — quyển 3) · 三命通會/卷三 (01-tam-minh-thong-hoi-quan-3.wiki.txt) dòng 500-502 · **có bảng rõ (neo = chi năm,「来克生年」); không nói gặp ở trụ nào**
- `thuyNiSat` · 水溺煞 (总论诸神煞 — quyển 3) · 三命通會/卷三 (01-tam-minh-thong-hoi-quan-3.wiki.txt) dòng 934-940 · **chỉ định nghĩa điều kiện; mỏ neo (trụ nào) mơ hồ**
- `quaKiemSat` · 挂剑煞 (总论诸神煞 — quyển 3) · 三命通會/卷三 (01-tam-minh-thong-hoi-quan-3.wiki.txt) dòng 942-945 · **chỉ định nghĩa điều kiện (toàn lá số); rõ**
- `thienHoaSat` · 天火煞 (总论诸神煞 — quyển 3) · 三命通會/卷三 (01-tam-minh-thong-hoi-quan-3.wiki.txt) dòng 947-951 · **chỉ định nghĩa điều kiện (toàn lá số);「五位」= năm/tháng/ngày/giờ/thai**
- `thienDoSat` · 天屠煞 (总论诸神煞 — quyển 3) · 三命通會/卷三 (01-tam-minh-thong-hoi-quan-3.wiki.txt) dòng 953-956 · **có bảng rõ (neo = ngày × giờ)**
- `loiTinhSat` · 雷霆煞 (总论诸神煞 — quyển 3) · 三命通會/卷三 (01-tam-minh-thong-hoi-quan-3.wiki.txt) dòng 961-967 · **có bảng rõ (neo = tháng); không nói gặp ở trụ nào**
- `achMoSat` · 宅墓煞 (总论诸神煞 — quyển 3) · 三命通會/卷三 (01-tam-minh-thong-hoi-quan-3.wiki.txt) dòng 988-989 · **có bảng rõ (neo = chi năm; 四庫全書 có ví dụ); hại phát khi có sát đến**
- `nhatHinhSat` · 日刑煞 (总论诸神煞 — quyển 3) · 三命通會/卷三 (01-tam-minh-thong-hoi-quan-3.wiki.txt) dòng 991-992 · **có口诀 nhưng mỏ neo mơ hồ (cách đếm + hệ 12 cung không có trên đĩa); bangTra null**
- `luuHuyetSat` · 流血煞 (总论诸神煞 — quyển 3) · 三命通會/卷三 (01-tam-minh-thong-hoi-quan-3.wiki.txt) dòng 994-995 · **có口诀 nhưng mỏ neo mơ hồ (kết quả phép đếm + hệ 12 cung); bangTra null**
- `kiemPhongSat` · 剑锋煞 (总论诸神煞 — quyển 3) · 三命通會/卷三 (01-tam-minh-thong-hoi-quan-3.wiki.txt) dòng 997-999 · **có bảng旬 rõ; mỏ neo (旬 của năm hay ngày) mơ hồ; đích cần hệ 12 cung**
- `cachPhongSat` · 戟锋煞 (总论诸神煞 — quyển 3) · 三命通會/卷三 (01-tam-minh-thong-hoi-quan-3.wiki.txt) dòng 1001-1004 · **có bảng rõ (neo = tháng → can; đích = can ngày và giờ)**
- `phucTramSat` · 浮沉煞 (总论诸神煞 — quyển 3) · 三命通會/卷三 (01-tam-minh-thong-hoi-quan-3.wiki.txt) dòng 1006-1010 · **có口诀; neo = năm nhưng cần hệ 12 cung (không có trên đĩa) → bảng cung = null**
- `phaSat` · 破煞 (总论诸神煞 — quyển 3) · 三命通會/卷三 (01-tam-minh-thong-hoi-quan-3.wiki.txt) dòng 1012-1014 · **có bảng rõ (điều kiện toàn lá số); loại 寅申巳亥**
- `loaiTaiSat` · 类财煞 / 幽微煞 (quyển 6 — 偏正财合论) · 三命通會/卷六 (01-tam-minh-thong-hoi-quan-6.wiki.txt) dòng 878-879 · **có bảng rõ (neo = chi năm);「甲号」nghi 甲己; không nói gặp ở trụ nào**
- `taiHoiSat` · 财会煞 (quyển 6 — 偏正财合论) · 三命通會/卷六 (01-tam-minh-thong-hoi-quan-6.wiki.txt) dòng 880-882 · **có bảng rõ (neo = chi năm); không nói gặp ở trụ nào**
- `khoDauQuy` · 库头鬼 / 轩车煞 / 库头财 (quyển 6 — 论杂气) · 三命通會/卷六 (01-tam-minh-thong-hoi-quan-6.wiki.txt) dòng 1082-1090 · **có bảng rõ (neo = can năm); trụ「见/忌」không nói thẳng**
- `moSat` · 墓煞 (quyển 6) · 三命通會/卷六 (01-tam-minh-thong-hoi-quan-6.wiki.txt) dòng 600-608 · **có bảng rõ (neo = can ngày); không nói gặp ở trụ nào**
- `phanAn` · 攀鞍 / 鞭策 (四庫全書 quyển 11 — 小字注 của 繼善篇, câu「若值攀鞍踐祿」) · 三命通會 (四庫全書本)/卷11 (01-tam-minh-thong-hoi-quan-11.wiki.txt) dòng 297-298 · **có bảng rõ (theo nhóm chi năm → 驛馬 ±1); tên biến thể 御/策 ở q.3**
- `bonSatNguQuy` · 四煞 / 五鬼 (四庫全書 quyển 11 — 小字注 của 繼善篇, câu「或逢四煞五鬼」) · 三命通會 (四庫全書本)/卷11 (01-tam-minh-thong-hoi-quan-11.wiki.txt) dòng 239-240 · **có口诀 nhưng đa nghĩa: hai bảng 五鬼 trong cùng quyển không khớp**
- `baiLocChucMa` · 背禄逐马 (quyển 6 — chương riêng) · 三命通會/卷六 (01-tam-minh-thong-hoi-quan-6.wiki.txt) dòng 667-674 · **chỉ định nghĩa điều kiện (背禄 = quan/lộc tuyệt; 逐马 = 財 bị劫夺); không có bảng**

Lưu ý quan trọng: 12 sát trong `总论诸神煞` (水溺/挂剑/天火/天屠/雷霆/宅墓/日刑/流血/剑锋/戟锋/浮沉/破) **đã có nguyên văn từ đợt 1** trong mục gộp `cacSatKhacTongLuan` (dong 922-1070), nhưng chỉ dưới dạng liệt kê, không có bangTra/mỏ neo riêng. Đợt 2 KHÔNG sửa mục cũ, chỉ tách thành mục riêng có phân tích; 月煞/天喜神/旌德/旌钺 tương tự đã nằm (dạng bảng gộp) trong `bangTra` của `nguyetDuc`. Nếu muốn tránh trùng, có thể gỡ các khóa con trong 2 mục gộp đó (không làm trong đợt này).

## 3. Kết quả grep chính xác (mục 3 của brief) — toàn bộ file `.wiki.txt`

| Chữ | Kết quả | Vị trí |
|---|---|---|
| 文曲 | KHÔNG | 0 hit / 13 file |
| 文昌 | có (1) | q.3 dòng 516 — khổ口诀 文昌贵 trong 论太极贵 (đã có chuong[vanXuong]) |
| 天壽 / 天寿 | KHÔNG | 0 hit |
| 胎星 | KHÔNG | 0 hit |
| 鬼門 / 鬼门 | có (1), không phải thần sát | q.3 dòng 802 «居四季而临鬼门，主妨害丧服哭泣之事，故曰白衣» (phương vị) |
| 火煞 | có (1), là một phần của 天火煞 | q.3 dòng 947 |
| 暗箭 | KHÔNG | 0 hit |
| 逐馬 / 逐马 | CÓ — chỉ là định nghĩa điều kiện, không có bảng | q.6 dòng 665-674 (chương riêng 背禄逐马), q.6 831-833, 淵海子平 dòng 32/476/1486/3476/4801, 四庫全書 q.11 232/366/437-440/510/566, q.12 54/398; q.2 325 là nghĩa "ngựa" thường → chuong[baiLocChucMa] |
| 攀籠 / 攀笼 | KHÔNG (0 hit) | nghi chép nhầm của 攀鞍 — CÓ quy tắc: 四庫全書 q.11 dòng 298 «○或曰馬前一辰為攀鞍馬後一辰為鞭策»; q.11 297-298, q.3 1066 → chuong[phanAn] |
| 身宮 / 身宫 | CÓ nhưng KHÔNG có cách tính | 四庫全書 q.11 dòng 46 (小字注 «人命中若遇凶神尅我身宮必求柱中何物能制傷我之神則彼自解不暇焉能及我哉» — 身宮 = thân/can ngày); q.3 633, q.5 185, q.9 105, 淵海 778, 3162 (thơ/phú) → chuong[thanCung] giữ nguyên |
| 胎息 | CÓ — chỉ NHẮC TÊN, không kèm cách tính | 四庫全書 q.12 dòng 465 «先推胎息之由次入變通之道»; 淵海子平 dòng 3596 «先推胎息之由，次入变通之化» (cùng một câu, mục 造微论) |
| 太歲十二宮 / 歲前 / 十二宮一太歲 (phồn) | KHÔNG (0 hit) | bản giản thể: «此十二宫一太岁歌» q.3 983 (vẫn chỉ 5/12 vị); «取太岁前五辰» q.3 974. 四庫全書 ghi 歲 bằng 嵗: «太嵗對為闕門有拱入格决主食禄職任皆近於朝堂要路之處嵗前第五位», «嵗前第五位為命宅後第五位為禄宅命宅為第宅家舎禄宅為田庄邱墓» (q.10 267-268); «又云言太嵗所臨十二宫之善惡遁亦只遁嵗神之干吉處作福凶處興禍者» (q.10 152, không kèm bảng) — vẫn KHÔNG có bảng 12 vị |
| 命宮 / 命宫 | CÓ (đã trích đợt 1) | q.2 dòng 509-522 (论坐命官) → chuong[menhCung]; nhắc lại q.2 965/968, q.3 640/992/994 |
| 胎元 | CÓ (đã trích đợt 1); không có cách tính mới | q.2 495-507 → chuong[thaiTietThaiNguyen]; thêm: 四庫全書 q.11 578 «五行絶處即是胎元生日逢之名曰受氣», q.12 408/469 (câu phú) |
| 天喜 | CÓ — 1 hit duy nhất | q.3 dòng 487 «此外又有天喜神，春戊，夏丑，秋辰、冬未，遇者主欢欣。» → chuong[thienHyThan] |
| 大耗 / 小耗 | CÓ nhưng chỉ là câu phú / nhắc kèm | 小耗: 四庫全書 q.11 dòng 179 + 淵海 3936 (cùng một câu); 大耗: q.2 684/690/883/887, q.3 687/932/938, 四庫全書 q.10 88/148/238/311/313, q.11 179/277/455 — không có vị trí/bảng |

Kết luận cho engine (cần nguồn web khác): 文曲, 天壽, 胎星, 暗箭, 攀籠 (nếu đúng là 攀鞍 thì đã có), bảng 12 thái tuế, hệ 12 cung, 悬针煞, 白虎 (định nghĩa).

## 4. Kiểm 劍鋒煞: «旬» của trụ nào?

Chữ 剑锋煞 chỉ xuất hiện 1 lần trong 13 file (q.3 dòng 997). 四庫全書 q.10-12 và 淵海子平 không có (các hit 劍 / 剑锋 là纳音 剑锋金 hoặc thành ngữ). KHÔNG có chỗ nào nói rõ 旬 tính theo trụ nào. Bối cảnh trong cùng quyển: «甲子旬中，巳酉丑生人马在亥，乙丑人丁亥，己巳人乙亥，癸酉人癸亥» (论驿马: 旬 theo NĂM — 乙丑/己巳/癸酉 là năm) và «命中犯者，当以日上见之为是，其余不论» (十惡大敗: 旬 theo NGÀY). Câu «随在各宫断，如第五宫露，损子；第四宫露，损田宅» cho thấy đích đo theo CUNG.

## 5. Kết quả kiểm tra "khoQuyet là chuỗi con của wikitext" (sau khi ghi JSON)

- 323/323 câu `khoQuyet` (257 câu mục cũ + 66 câu mục mới, kể cả `nguonPhu`) là chuỗi con của file `.wiki.txt` tương ứng sau khi bỏ marker wikitext và xuống dòng; 322/323 khớp ngay cả khi chỉ bỏ xuống dòng (1 câu còn lại nằm trong小字注 của 四庫全書 nên có marker `{{SK notes|}}`).
- 43/43 đoạn `vanBan` mới (chính + nguonPhu) là chuỗi con của file.
- 998/998 chuỗi chữ Hán trong 25 mục mới (trừ `tenTrang`/`url`/`juan`) là chuỗi con của ít nhất 1 file (846 nằm ngay trong `tapTin` của mục đó).
- 16/16 chuỗi Hán trong «…» của các kết luận mới/sửa trong `khongCoTrongCoThu` có trong file; ngoài «…» chỉ còn nhãn tên viết phồn thể theo quy ước cũ của mảng.
- 37 mục cũ: giống hệt bản gốc (so đối tượng JSON); `nguonDanhSach`, `ghiChuChung` không đổi. Script kiểm: `/tmp/tubinh-scripts/verify.py`.

## 6. Phát hiện thêm trên đĩa CHƯA trích vào JSON (để làm đợt sau)

- 晦氣煞 / 轉趾煞 (lưu niên) — `01-tam-minh-thong-hoi-quan-10.wiki.txt` dòng 10: «凡陽刃格嵗運最怕衝合太嵗干合日時干者為晦氣煞日時干支與流年干支同為轉趾煞如庚申日見庚申或庚寅太嵗之類輕則逺遷重則毁屋破財»
- 宅舍 / 破宅煞 / 田園 / 命宅 / 禄宅 / 闕門 (theo 命 hoặc theo thái tuế) — `01-tam-minh-thong-hoi-quan-10.wiki.txt` dòng 30: «凡命前五辰爲宅舎若遇有氣及吉神臨之主有好宅門閥崇峻子孫華顯假令甲申人宅舎在丑»
- 控神煞 / 邀神煞 / 窺神煞 / 迫神煞 (孤寡 + 太歲) — `01-tam-minh-thong-hoi-quan-11.wiki.txt` dòng 274: «寅卯辰人遇太歲在巳寅人勾絞卯人喪弔辰人謂之控神煞又謂之邀神煞主阻礙抑塞天年亦太歲不可在寡宿之上如寅卯辰人遇太歲在丑辰人勾絞卯人喪弔寅人謂之窺神煞»
- 波浪限 (鬼谷子) — `01-tam-minh-thong-hoi-quan-11.wiki.txt` dòng 283: «»
- 沐浴煞 / 隔角 / 孤辰寡宿 (định nghĩa ngắn) — `01-tam-minh-thong-hoi-quan-11.wiki.txt` dòng 292: «沐浴煞長生第二位子午卯酉是也孤辰寡宿巳論於前隔角寅申巳亥是也»
- 四魔 / 八難 / 九厄 — phương hướng xuất nhập, không phải thần sát mệnh — `01-tam-minh-thong-hoi-quan-11.wiki.txt` dòng 285: «»
- 折腰煞 (chỉ định nghĩa: «伤日») — `01-tam-minh-thong-hoi-quan-2.wiki.txt` dòng 489: «伤日不利己身，名折腰煞，伤时不利子孙»
- 执拗煞 (nhi đồng: «带午未多者») — `01-tam-minh-thong-hoi-quan-7.wiki.txt` dòng 455: ««带午未多者，名执拗煞» (xem dòng 455)»
- 誉煞 (日禄在时) — `01-tam-minh-thong-hoi-quan-7.wiki.txt` dòng 579: ««若日禄在时上遇见» (xem dòng 579)»
- 平头煞 (chỉ nhắc trong các mục 六甲日…时断, q.8-9) — `01-tam-minh-thong-hoi-quan-8.wiki.txt` dòng 154: ««甲己为平头煞» (xem dòng 154)»

Ghi chú: 12 sát kiểu «X人见YZ» theo can/chi năm trong 四庫全書 (vd q.11 dòng 240: «命前四辰曰四煞乃寅申巳亥四衝之刼煞也命前五辰曰五鬼乃子人見辰亥人見卯也») hay các bảng theo 大運/太歲 trong 小字注 繼善篇 còn nhiều; đợt này chỉ trích những bảng có quy tắc tường minh và kiểm được bằng ví dụ.


## 7. Xử lý tiếp mục §6 (đợt 3, 27/12/2026) — kết luận ghi trong `khongCoTrongCoThu` của JSON

| Mục §6 | Kết luận |
|---|---|
| 誉煞 (q.7 dòng 579-580) | **ĐÃ NẠP** thành `chuong[duSat]` + engine `duSat` (kiểu `canTraBangTaiTru`, mượn bảng 十干祿 của `locThan`): can ngày → Lộc phải là chi giờ. Hai ví dụ 「六丙日得癸巳时」「六壬日得辛亥时」 khớp bảng Lộc; cùng cấu hình 日祿歸時 ở 四庫本 q.11 dòng 373-374, 380 (thêm vào `nguonPhu`, cắt máy). |
| 晦氣煞 / 轉趾煞 (q.10 dòng 10) | Luật LƯU NIÊN × lá số; câu mở 「凡陽刃格嵗運最怕衝合太嵗」; ví dụ 「庚寅太嵗」 cho ngày 庚申 không trùng can chi → chưa đọc duy nhất; engine chỉ an trên 4 trụ gốc → chưa nạp. |
| 宅舍 / 破宅煞 / 田園 (q.10 dòng 30, 32) | Vị trí CUNG theo chi năm (+5 / −1 / −5), có ví dụ; ±5 trùng Trạch/Mộ của 宅墓煞; luận吉凶 phụ thuộc 有氣 + nạp âm「宅」xét theo tháng sinh → không thành sat riêng. |
| 控神 / 邀神 / 窺神 / 迫神煞 (q.11 dòng 274) | Điều kiện lưu niên × vị trí thái tuế + 勾絞/喪弔 → chưa nạp. |
| 沐浴煞 / 隔角 (q.11 dòng 292) | Không nói ngũ hành của trụ nào; ví dụ 卯日丑時 không khớp chữ 寅申巳亥 → không nạp. |
| 折腰煞 (q.2 489), 执拗煞 (q.7 455), 平头煞 (q.8 154) | Chữ 伤 không định nghĩa / 多 không định lượng / chỉ nhắc trong 六甲日己巳时断 → không nạp. |
| 波浪限, 四魔/八難/九厄 | Không phải thần sát mệnh (giới hạn theo tuổi / phương hướng) — không nạp. |

`chuong` 62 → 63 mục; `khongCoTrongCoThu` 21 → 29 dòng. Script cắt máy: `/tmp/tubinh-scripts/add_du_sat.py`, `add_ghi_chu_dot3.py` (14 chuỗi Hán trong「」của đợt 3 đều là chuỗi con của wikitext thô).
