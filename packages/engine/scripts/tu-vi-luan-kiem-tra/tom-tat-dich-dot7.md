# BRIEF DỊCH CỔ THƯ TỬ VI — ĐỢT 7 (các phần chưa dùng của 《紫微斗數全書》) — cho flash-worker

Nhiệm vụ: điền bản dịch tiếng Việt **tham khảo** cho từng đoạn trong file đợt được giao.
Chỉ sửa trường `dich` (và thêm `ghiChu` nếu cần). KHÔNG sửa `id`, `trich`, các trường khác. KHÔNG tạo file mới.

## File
Mỗi file là một mảng JSON, mỗi phần tử:
```
{"id": "...", "nhom": "G....", "ten": "...", "tenMuc": "...", "trich": "<nguyên văn>", "dich": ""}
```
(có thể có thêm `chiNhom`, `chiNam`, `khoi`, `bai`, `loaiCach`, `dinhNghia`, `tenKhoi`, `bienThe`.)

`nhom`:
- `G.menhChiDat` / `G.menhChiDot`: câu "X安命 …" — người **lập Mệnh ở cung X** (được đất / mất đất). `trich` = 1 dòng 4 vế 7 chữ.
- `G.menhSaoChi`: 得地富贵论 / 失陷贫贱论 — câu về **sao ở cung chi nào thì thế nào**. `trich` = 1 dòng 4 vế 7 chữ.
- `G.namChi`: 论太岁小限… — **lưu niên**: chi năm (`chiNam`) đến cung đó; `khoi` 1 = nhập miếu hóa cát, 2 = bất nhập miếu hóa hung, 3 = sao cát/hung của năm. Văn xuôi.
- `G.cach`: tên cách cục (`ten`) + định nghĩa (`dinhNghia`). "见前批注" = "xem chú thích phía trước".
- `G.thamKhao`: 斗数骨髓赋 (`bai: cot`, luận tổng, chủ yếu nam mệnh) / 女命骨髓赋 (`bai: nu`, nữ mệnh) / `gc_ngu_hanh` câu ngũ hành.
- `G.toHop`: 论诸星同垣 — mỗi dòng: **phần câu luận** (các vế 7 chữ viết liền, KHÔNG có dấu phẩy) rồi HAI DẤU CÁCH rồi **chú thích của sách** (văn xuôi, có thể dài). Vài dòng chỉ là dòng độ sáng ("陀罗 庙辰戌丑未 陷寅申巳亥") hoặc tiêu đề ("左辅右弼", "伤使").

## Quy tắc dịch
1. **Trung thành, đủ ý, không thêm bớt, không bình luận.** Giữ đúng điều kiện: 同 (cùng cung), 加/凑 (thêm, có thêm), 会/逢/遇 (gặp, hội), 守 (cầm ca), 夹 (giáp hai bên kề), 拱/照 (củng chiếu/chiếu), 冲 (xung), 临 (lâm đến), 居 (ở), 入庙 (nhập miếu), 陷 (hãm), 生人 (người sinh năm…), 守岁限/岁限 (cầm cung tuổi hạn = lưu niên), 大小二限 (đại hạn, tiểu hạn), 身命 (Thân cung và Mệnh), 三方 (tam phương), 对宫 (cung đối), 正曜 (chính diệu), 入格 (nhập cách/hợp cách).
2. **Thuật ngữ Hán–Việt bắt buộc**:
   - Sao: 紫微 Tử Vi · 天机/机 Thiên Cơ · 太阳/日/阳 Thái Dương · 武曲/武 Vũ Khúc · 天同 Thiên Đồng · 廉贞/贞/廉 (sách in lẫn 廉真) Liêm Trinh · 天府/府 Thiên Phủ · 太阴/阴/月 Thái Âm · 贪狼/贪 (in lẫn 贪狠) Tham Lang · 巨门/巨 Cự Môn · 天相/相 Thiên Tướng · 天梁/梁 Thiên Lương · 七杀/杀 Thất Sát · 破军/破 Phá Quân · 文昌/昌 Văn Xương · 文曲/曲 Văn Khúc · 左辅/左/辅 Tả Phụ · 右弼/右/弼 Hữu Bật · 天魁/魁 Thiên Khôi · 天钺/钺 Thiên Việt · 禄存/禄 Lộc Tồn · 擎羊/羊/刃 Kình Dương · 陀罗/陀 Đà La · 火星/火 Hỏa Tinh · 铃星/铃 Linh Tinh · 地劫/劫 Địa Kiếp · **天空/空 → Địa Không** (sách này gọi sao Địa Không là 天空 — dịch "Địa Không", KHÔNG dịch "Thiên Không") · 天马/马 Thiên Mã · 天伤/伤 Thiên Thương · 天使/使 Thiên Sứ · 天刑/刑 Thiên Hình · 化禄 Hóa Lộc · 化权/权 Hóa Quyền · 化科/科 Hóa Khoa · 化忌/忌 Hóa Kỵ · 太岁/岁君 Thái Tuế · 白虎 Bạch Hổ · 将军 Tướng Quân · 力士 Lực Sĩ.
   - "杀/四杀/杀曜/凶杀" khi là sát tinh nói chung → "sát tinh"/"tứ sát"/"sát diệu"/"hung sát" (四杀 = Kình, Đà, Hỏa, Linh); "刑忌" = Thiên Hình và Hóa Kỵ; "劫空/空劫" = Địa Kiếp và Địa Không; "羊陀" = Kình Dương và Đà La; "火铃" = Hỏa Tinh và Linh Tinh; "昌曲" = Văn Xương và Văn Khúc; "辅弼/左右" = Tả Phụ và Hữu Bật; "魁钺" = Thiên Khôi và Thiên Việt; "日月" = Thái Dương và Thái Âm; "机月同梁" = Thiên Cơ, Thái Âm, Thiên Đồng, Thiên Lương; "杀破狼" = Thất Sát, Phá Quân, Tham Lang; "君臣" = Tử Vi và Thiên Tướng (giữ "quân thần").
   - "化吉" → "hóa cát"; "吉曜/吉星" → "cát diệu/cát tinh"; "入庙/庙旺/得地" → "nhập miếu/miếu vượng/đắc địa"; "反背" → "phản bối"; "墓库/四墓" → "mộ khố/tứ mộ"; "长生" → "trường sinh"; "禄马交驰" → "Lộc Mã giao trì".
   - Cung: 命宫 Mệnh · 兄弟 Huynh Đệ · 妻妾/妻宫 Phu Thê · 子女 Tử Tức · 财帛 Tài Bạch · 疾厄 Tật Ách · 迁移 Thiên Di · 奴仆 Nô Bộc · 官禄 Quan Lộc · 田宅/田宅宫/财宅 Điền Trạch · 福德/幅德 Phúc Đức · 父母 Phụ Mẫu · 身宫 Thân cung.
   - Độ sáng: 庙 miếu · 旺 vượng · 得地 đắc địa · 利益 lợi ích · 和平/平 bình hòa · 不得地 bất đắc địa · 陷 hãm · 无陷 không hãm.
   - Địa chi: 子 Tý · 丑 Sửu · 寅 Dần · 卯 Mão · 辰 Thìn · 巳 Tỵ · 午 Ngọ · 未 Mùi · 申 Thân · 酉 Dậu · 戌 Tuất (sách in lẫn 戍/西/末 — vẫn là 戌 Tuất) · 亥 Hợi.
   - Thiên can: 甲 Giáp · 乙 Ất · 丙 Bính · 丁 Đinh · 戊 Mậu · 己 Kỷ · 庚 Canh · 辛 Tân · 壬 Nhâm · 癸 Quý. "六甲" → "sáu năm Giáp"; "甲丁己命/生人" → "người sinh năm Giáp, Đinh, Kỷ"; "甲人" → "người tuổi Giáp".
   - Quái trong câu ngũ hành: 坎 Khảm (phương Tý, Bắc) · 离 Ly (phương Ngọ, Nam) · 艮 Cấn (phương Sửu–Mùi, Đông Bắc) · 兑 Đoài (phương Dậu, Tây) · 震 Chấn (phương Dần–Mão, Đông) · 巽 Tốn (phương Tỵ–Hợi, Đông Nam).
   - Điển cố (孟子, 贾谊, 颜回, 李广, 西施, 吕后, 楚王, 绿珠, 邓通, 仲尼, 孙膑, 赵高, 安乐山, 项羽, 屈原, 石崇) giữ tên Hán–Việt, có thể chú ngắn trong ngoặc vuông.
3. **吉 → cát, 凶 → hung** (luôn luôn; 吉凶 → "cát hung"; 不吉 → "bất cát"; 至公卿... giữ).
4. **Chia dòng của `dich`**:
   - Văn xuôi và thơ có dấu phẩy (tất cả nhóm trừ `G.toHop`): **mỗi vế ngắt bởi ，；。 là một dòng** (`\n` giữa các dòng). Số dòng `dich` = số vế của `trich`. Vế chỉ toàn tên sao (danh sách) dịch thành một dòng danh sách: "Lộc Tồn, Thiên Cơ, Thiên Đồng, …".
   - `G.toHop`: phần câu luận (trước hai dấu cách) → mỗi vế 7 chữ (hoặc vế 4/6 chữ nếu câu không đủ 7) một dòng; phần chú thích của sách → **một dòng** bắt đầu bằng `[chú sách: …]`. Dòng chỉ có độ sáng → một dòng `[độ sáng sách ghi: Đà La miếu tại Thìn, Tuất, Sửu, Mùi; hãm tại Dần, Thân, Tỵ, Hợi]`; dòng tiêu đề → `[tiêu đề mục: Tả Phụ, Hữu Bật]`.
5. Chữ Hán chỉ được giữ lại trong ngoặc vuông để chú thích; phần dịch không còn chữ Hán lẫn.
6. Chỗ không chắc: vẫn dịch theo nghĩa hợp lý nhất và ghi vào `"ghiChu": "..."` của phần tử đó (không để trống `dich`).

## Cách làm
- Đọc file đợt bằng công cụ Read, dịch, rồi ghi lại NGUYÊN cấu trúc bằng công cụ Write (cùng đường dẫn, cùng số phần tử, cùng thứ tự, mỗi phần tử có `dich` không rỗng).
- File dài (120 phần tử): có thể dịch làm 2–3 lượt — ghi file sau lượt 1 với các phần tử chưa dịch giữ `dich: ""`, rồi ghi tiếp; nhưng kết quả cuối phải đủ.
- JSON hợp lệ (`\"` trong chuỗi, dùng `\n` thật trong chuỗi cho xuống dòng, không dấu phẩy thừa). Sau khi ghi, Read lại để tự kiểm JSON và số phần tử.
- Báo cáo: số phần tử đã dịch, các `id` có `ghiChu`, các chỗ nguyên văn có thể lỗi in.
