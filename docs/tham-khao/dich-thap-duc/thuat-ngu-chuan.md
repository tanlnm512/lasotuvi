# Bảng thuật ngữ chuẩn — bản dịch Kinh Dịch tham khảo (DICH-THAM-KHAO)

Lập ngày 27/12/2026 bằng chương trình (`python3 -I`) quét 1.208 dòng chữ Hán có dịch — trong 1.211 dòng của `output/` (386 hào từ, 386 tiểu tượng, 128 quẻ từ + đại tượng, 308 dòng Thập Dực; 3 dòng ngăn tiểu mục để trống) —
liệt kê các từ/cụm thường gặp (≥ 3 dòng), đếm các cách dịch đang có và chọn cách chiếm đa số. Áp dụng cho `output/que-tu-*.json`, `hao-tu-*.json`, `tieu-tuong-*.json`, `thap-duc-*.json` (nguồn sự thật; data engine được nạp lại từ đây).
Khi dịch phần mới hoặc hiệu đính: cột **«cách dịch chuẩn»** là cách bắt buộc; **«cách dịch phụ»** chấp nhận được khi văn cảnh đòi hỏi; các dòng ở mục «nhiều nghĩa» giữ nguyên vì chữ Hán ở đó thật sự mang nghĩa khác (多義), không ép thống nhất.

Quy tắc chọn: (1) ưu tiên cách đang chiếm đa số để phải sửa ít nhất; (2) một bản dịch tự nhiên, sát nghĩa; (3) khi đề xuất trong brief và đa số không trùng nhau thì theo đa số, ghi lý do ở cột ghi chú và ở bảng cuối.

Cột «lệch trước → còn»: số dòng chứa chữ Hán mà bản dịch không theo chuẩn (không tính cách phụ và dòng nhiều nghĩa), trước và sau đợt sửa ngày 27/12/2026 (chi tiết trong `nhat-ky-sua-thuat-ngu.md`).

| Chữ Hán | Cách dịch chuẩn | Cách dịch phụ được chấp nhận | Dòng | Lệch trước → còn | Ghi chú |
|---|---|---|---|---|---|
| 吉 | cát | — | 263 | 0 → 0 | QUY ƯỚC ĐÃ CHỐT (27/12/2026), test `packages/engine/tests/kinh-dich.test.ts` khóa; không dùng 'tốt', 'lành' (ngoại lệ 吉人 'người lành'). |
| 凶 | hung | — | 104 | 0 → 0 | QUY ƯỚC ĐÃ CHỐT, test khóa; không dùng 'xấu', 'mang họa'. |
| 元吉 | đại cát | — | 26 | 0 → 0 | Test khóa 黃裳元吉 → 'đại cát'. |
| 大吉 | đại cát | — | 9 | 0 → 0 | Không phân biệt với 元吉 (cùng mức 'rất cát'); toàn bộ đã dùng 'đại cát'. |
| 終吉 | cuối cùng cát | — | 11 | 6 → 0 | Theo đề xuất brief: trước khi sửa hai cách ngang nhau ('cuối cùng cát' và 'cuối cùng thì cát'); 'cuối cùng cát' song song với 'cuối cùng loạn' (初吉終亂). 有終吉 (hào 15 九三) là cụm khác: 'giữ được đến cuối thì cát'. |
| 初吉終亂 | Đầu cát, cuối cùng loạn | — | 1 | 0 → 0 | Test khóa /[Đđ]ầu cát, cuối cùng loạn/ (quẻ 63). |
| 征凶 | tiến lên thì hung | — | 14 | 6 → 0 | Đa số dùng 'tiến lên thì hung' (đề xuất brief 'tiến thì hung' ít hơn) → chọn theo đa số. |
| 貞凶 | giữ chính bền thì hung / giữ chính bền cũng hung | — | 9 | 7 → 0 | Đồng nhất 'giữ chính bền' (sửa 'giữ chính', 'chính', 'giữ bền', 'giữ mãi'). 蔑貞凶 (hào 23): 貞 làm tân ngữ → xem mục 貞. |
| 貞厲 | giữ chính bền thì (cũng, trong cảnh, mà vẫn) nguy | — | 11 | 6 → 0 | Trợ từ theo văn cảnh (thì/cũng/trong cảnh nguy/mà vẫn); đồng nhất 'giữ chính bền' như 貞凶. |
| 貞吝 | giữ chính bền cũng lúng túng | — | 4 | 1 → 0 | Toàn bộ đã dùng 'giữ chính bền cũng lúng túng'. |
| 利貞 (và 利X貞) | lợi ở chỗ giữ chính bền; lợi ở chỗ [X] giữ chính bền [Y] (利艱貞, 利永貞, 利居貞, 利女貞…) | hanh thông, lợi, chính bền (khi 亨利貞 là liệt kê ba từ) | 35 | 14 → 0 | Theo quẻ từ 'lợi ở chỗ giữ chính bền'; các cụm 利艱貞/利永貞/利居貞/利女貞/利君子貞/利幽人之貞/利武人之貞 theo cùng khuôn. Sửa 'lợi giữ chính bền', 'lợi chính bền', 'lợi và chính bền'. |
| 貞 | giữ chính bền (dạng chủ ngữ: chính bền) | — | 161 | 10 → 0 | Đa số áp đảo dùng 'giữ chính bền'/'chính bền' (đề xuất brief 'giữ chính bền'); sửa 'giữ chính', 'chính', 'giữ bền', 'bền chính' và 2 dòng thiếu dịch/dịch tự do (不可貞, 可貞). |
| 艱 | gian khó | — | 9 | 2 → 0 | Đa số 'gian khó'; sửa 'gian nan' (quẻ 36, hào 26 九三). |
| 元永貞 | nguyên (lớn), lâu dài, chính bền | giữ đức lớn, lâu dài, chính bền | 3 | 2 → 0 | Theo quẻ 8 比; sửa 'nguyên vĩnh chính bền' (Thoán 8), 'giữ đức lớn mà bền chính' (hào 45 九五). |
| 无咎 | không có lỗi lầm | — | 136 | 24 → 0 | Đề xuất brief và đa số trùng nhau; sửa 'không lỗi', 'không có lỗi', 'chẳng trách ai được' (1 dòng thiếu dịch, 1 dòng dịch tự do — ý cũ giữ trong ngoặc). |
| 悔亡 | hối tiếc tan | — | 24 | 9 → 0 | Đa số 'hối tiếc tan (mất)' (đề xuất 'hối tan' hoặc 'hối tiếc tan mất'); chọn 'hối tiếc tan' để nhất quán với 有悔/无悔 và sửa ít nhất. Sửa 'hối tan', 'hối tiếc tan mất', 1 dòng tự do. |
| 有悔 | có hối tiếc | thì hối tiếc | 12 | 5 → 0 | Đề xuất 'có hối' nhưng đa số đã dùng 'có hối tiếc' → theo đa số; sửa 'không có hối tiếc' ×2, 'hơi hối', 1 dòng thiếu dịch. |
| 无悔 | không hối tiếc | — | 7 | 2 → 0 | Đề xuất 'không hối' nhưng đa số đã dùng 'không hối tiếc' → theo đa số; sửa 2 dòng. |
| 悔吝 | hối tiếc và lúng túng | hối tiếc, lúng túng / hối tiếc lúng túng (dạng liệt kê) | 5 | 2 → 0 | 5 dòng ở Hệ Từ; sửa 'hẹp hòi' (2 dòng). |
| 吝 | lúng túng | — | 30 | 7 → 0 | Đề xuất 'lúng túng' hoặc 'hẹp hòi': đa số dùng 'lúng túng' → chọn. 吝 = lời phán kém cát một bậc, eo hẹp, khó khăn. |
| 厲 | nguy | — | 42 | 0 → 0 | Đồng nhất 'nguy' (phân biệt với 危 = 'nguy hiểm'); sửa 'nguy ngập'. |
| 亨 | hanh thông (Hanh khi là tên đức) | nguyên hanh (mở đầu lớn mà hanh thông) | 83 | 0 → 0 | Đa số 'hanh thông'; sửa 1 dòng Văn ngôn đọc 亨 thành 'Hằng' (tên bốn đức: Nguyên, Hanh, Lợi, Chính). |
| 元亨 | nguyên hanh thông | — | 12 | 2 → 0 | Theo quẻ 1 'Nguyên hanh thông'; sửa 2 dòng Thoán 'khởi đầu lớn và hanh thông'. |
| 大亨 | đại hanh thông | — | 6 | 4 → 0 | Sửa 'rất hanh thông' (Thoán 3, 17, 19, 25). |
| 利有攸往 | lợi có chỗ đi | — | 20 | 10 → 0 | Đa số 'lợi có chỗ đi (đến)' (quẻ từ + Thoán); sửa 'lợi cho việc tiến hành', 'lợi cho việc đi', 'lợi có việc đi', 'lợi việc đi xa', '… đi đến'. |
| 不利有攸往 | bất lợi cho việc đi | — | 3 | 1 → 0 | Dạng phủ định của 利有攸往; sửa 'bất lợi cho việc tiến hành'. |
| 小利有攸往 | có lợi nhỏ cho việc đi | — | 2 | 1 → 0 | Quẻ 22 và Thoán 22; sửa 1 dòng. |
| 勿用有攸往 | chớ nên có chỗ đi | — | 2 | 1 → 0 | Quẻ 3 và hào 33 初六; sửa 1 dòng. |
| 有攸往 | có chỗ đi | … cho việc đi (dạng phủ định / giảm nhẹ) | 34 | 12 → 0 | Sửa 'đi đâu', 'đi tới', 'tiến đi'. |
| 无攸利 | chẳng có lợi gì | — | 12 | 6 → 0 | Theo brief và đa số; sửa 'không có lợi gì', 'chẳng có gì lợi', 'chẳng lợi gì'. |
| 利涉大川 | lợi vượt sông lớn | bất lợi vượt sông lớn | 18 | 0 → 0 | Đồng nhất sẵn; 不可涉大川 'không thể vượt sông lớn'. |
| 利見大人 | lợi gặp đại nhân | — | 15 | 0 → 0 | Đồng nhất sẵn. |
| 有孚 | có lòng tin | — | 33 | 2 → 0 | Đa số 'có lòng tin'; sửa 'có tín', 'chắc chắn là vậy' (ý cũ giữ trong ngoặc). |
| 无不利 | không gì bất lợi | chẳng bất lợi | 22 | 3 → 0 | Đa số 'không gì bất lợi'; sửa 'chẳng gì bất lợi'. 'Chẳng bất lợi' (trích 直方大, 3 dòng) chấp nhận. |
| 有喜 | có niềm vui | — | 6 | 4 → 0 | Đa số 'niềm vui'; sửa 'tin vui', 'điềm mừng' (để phân biệt với 有慶). |
| 有慶 | có điềm mừng | nhiều điềm mừng (大有慶) | 12 | 0 → 0 | Đồng nhất sẵn. |
| 中行 | giữ giữa mà hành | trung đạo (得尚于中行) | 9 | 6 → 0 | Đồng nhất theo hào từ 42/43; sửa 'Đi giữa đường', 'hành động giữ giữa', 'hành động hợp đạo giữa'. 得尚于中行 dịch 'trung đạo' (danh từ) — chấp nhận. |
| 王假有廟 | vua đến miếu thờ | — | 4 | 2 → 0 | Sửa 2 dòng Thoán 'Vua đến nơi miếu'. |
| 王假之 | vua đạt đến | — | 2 | 1 → 0 | Sửa 1 dòng Thoán 'đạt tới'. |
| 王假有家 | vua đến với gia đình | — | 2 | 0 → 0 | Đồng nhất sẵn. |
| 取女 | cưới (vợ) / chớ cưới | — | 6 | 2 → 0 | Đồng nhất 'cưới'; sửa 2 dòng Thoán 'lấy nữ', 'lấy người con gái'. |
| 婚媾 | cầu hôn (匪寇婚媾: người đến cầu hôn) | người kết thân (婚媾有言) | 6 | 1 → 0 | Sửa 1 dòng 'cầu kết thân'. |
| 眚 | tai họa | họa | 8 | 1 → 0 | Đồng nhất với 災 'tai họa' (đa số); sửa 1 dòng Thoán 'lỗi lầm'. |
| 艮 (động từ) | dừng lại ở | Dừng lại (thật) đôn hậu (敦艮) | 12 | 9 → 0 | Hào từ 'Dừng (lại) ở', Tiểu tượng 'Ghim ở' → chuẩn 'dừng lại ở' (theo brief); sửa 9 dòng. Tên quẻ 艮 = 'Cấn'; 艮 = 止 'dừng' (lời giải nghĩa) không đổi. |
| 敦 | đôn hậu | thuần hậu (敦乎仁) | 7 | 1 → 0 | Đa số 'đôn hậu'; sửa 'dày dặn'. |
| 位不當也 | là vì vị trí không phù hợp | — | 17 | 2 → 0 | Sửa 'không thích hợp', 'không đúng'. |
| 象 | tượng | — | 19 | 1 → 0 | Sửa 1 dòng Thoán 'hình thế'. |
| 剛柔 | cương nhu / cương với nhu | — | 18 | 1 → 0 | Sửa 1 dòng 'cứng… mềm'. |
| 鉉 | thanh xách | — | 3 | 1 → 0 | Sửa 1 dòng 'cây quằng ngọc'. |
| 建侯 | lập chư hầu | — | 5 | 0 → 0 | Đồng nhất sẵn. |
| 大人 | đại nhân | — | 28 | 0 → 0 | Đồng nhất sẵn. |
| 小人 | tiểu nhân | — | 27 | 0 → 0 | Đồng nhất sẵn. |
| 君子 | quân tử | — | 113 | 0 → 0 | Đồng nhất sẵn. |
| 吉凶 | cát hung / cát với hung | cát, hung (dạng liệt kê) | 13 | 0 → 0 | Đồng nhất sẵn. |
| 聖人 | thánh nhân | — | 26 | 0 → 0 | Đồng nhất sẵn. |
| 先王 | vua trước | — | 7 | 0 → 0 | Đồng nhất sẵn (7 dòng đại tượng); không đổi sang 'tiên vương' để tránh sửa thêm. |
| 神明 | thần minh | — | 4 | 0 → 0 | Đồng nhất sẵn. |
| 八卦 | bát quái | — | 7 | 0 → 0 | Đồng nhất sẵn. |
| 陰陽 | âm dương | — | 5 | 0 → 0 | Đồng nhất sẵn. |
| 鬼神 | quỷ thần | — | 5 | 0 → 0 | Đồng nhất sẵn. |
| 四時 | bốn mùa | — | 9 | 0 → 0 | Đồng nhất sẵn. |

Tổng: **61 thuật ngữ** trong bảng; 1558 lượt dòng chứa các thuật ngữ trên.

## Các thuật ngữ nhiều nghĩa (giữ nguyên, không ép thống nhất)

| Thuật ngữ | Dòng | Bản dịch đang giữ (trích) | Lý do |
|---|---|---|---|
| 吉 | truyen-heTuHa-8-2 | Kẻ sắp phản bội thì lời nói xấu hổ; kẻ trong lòng nghi ngờ thì lời nói phân nhán… | 吉人 = 'người lành' — ngoại lệ duy nhất, đã chốt trong test |
| 利貞 (và 利X貞) | vanngon-1-24 | Càn nguyên là cái khiến muôn vật khởi đầu mà hanh thông. Lợi và Chính là tính và… | 利貞者，性情也: 'Lợi và Chính' là tên đức (danh từ) |
| 貞 | hào từ 16 六五 | Mang bệnh kinh niên — mãi vẫn không chết.… | 貞疾 = 'mang bệnh kinh niên' (貞 = bền, thường xuyên) — nhiều nghĩa |
| 貞 | tiểu tượng 16 六五 | Lục ngũ mang bệnh kinh niên — là vì cưỡi lên hào cương (âm nằm trên dương). Mà l… | 貞疾 — nhiều nghĩa |
| 貞 | hào từ 56 六二 | Lữ khách dừng ở quán trọ, mang theo tiền của, được đầy tớ trung thành.… | 得僮僕貞 = 'đầy tớ trung thành' (貞 = trung thành) — nhiều nghĩa |
| 貞 | tiểu tượng 56 六二 | Được đứa tôi trung thành — là rốt cuộc không có gì phải trách (không bị lừa gạt,… | 得童僕貞 — nhiều nghĩa |
| 貞 | hào từ 23 初六 | Giường bị bóc mòn từ phần chân — cái chính bị tiêu diệt thì hung.… | 蔑貞凶: 貞 làm tân ngữ ('cái chính bị tiêu diệt') — cấu trúc khác |
| 貞 | hào từ 23 六二 | Giường bị bóc mòn đến khung giường — cái chính bị tiêu diệt thì hung.… | 蔑貞凶 — cấu trúc khác |
| 貞 | thoan-7-0 | Sư là đám đông. Chính bền là ngay chính. Có thể lấy sự ngay chính mà dựng đám đô… | 貞，正也: lời định nghĩa 'Chính bền là ngay chính' |
| 貞 | vanngon-1-0 | Nguyên là điều thiện đứng đầu. Hanh là chỗ hội tụ của điều tốt đẹp. Lợi là sự hò… | 貞者，事之幹也 + danh sách bốn đức 'Nguyên, Hanh, Lợi, Chính' (tên đức, danh từ) |
| 貞 | vanngon-1-24 | Càn nguyên là cái khiến muôn vật khởi đầu mà hanh thông. Lợi và Chính là tính và… | 利貞者，性情也: 'Lợi và Chính' — tên đức, danh từ |
| 吝 | truyen-thuyetQuai-10-1 | Khôn là đất, là mẹ, là vải vóc, là cái nồi, là sự hẹp hòi, là sự đồng đều, là bò… | 吝嗇 = 'hẹp hòi' (bo xỉ) — khác nghĩa với lời phán 吝 |
| 亨 | hào từ 14 九三 | Bậc công hầu dâng lễ cho thiên tử — tiểu nhân không thể làm được.… | 公用亨于天子: 亨 thông 享 = 'dâng lễ' — nhiều nghĩa |
| 亨 | tiểu tượng 14 九三 | Công được đãi thiên tử — tiểu nhân thì hại.… | 亨 thông 享 — nhiều nghĩa |
| 亨 | hào từ 17 上六 | Phải trói buộc thì mới theo, rồi lại ghì chặt thêm — vua nhờ đó mà cúng tế ở núi… | 王用亨于西山: 亨 thông 享 = 'cúng tế' — nhiều nghĩa |
| 亨 | tiểu tượng 46 六四 | Vua tế lễ ở núi Kỳ — là việc thuận theo lẽ (thuận lòng người mà lập nên việc).… | 王用亨于岐山: 亨 thông 享 = 'tế lễ' — nhiều nghĩa |
| 亨 | hào từ 47 九二 | Khốn vì rượu thịt (quá no đầy), người đeo khăn che gối đỏ đang tới — lợi cho việ… | 利用亨祀: 亨 thông 享 = 'cúng tế' — nhiều nghĩa |
| 亨 | thoan-50-0 | Đỉnh là (quẻ) có hình tượng cái đỉnh. Đem gỗ vào lửa, là nấu nướng. Thánh nhân n… | 亨飪也 / 亨以享上帝 / 大亨以養聖賢: 亨 = 烹 'nấu' — nhiều nghĩa |
| 元亨 | thoan-50-0 | Đỉnh là (quẻ) có hình tượng cái đỉnh. Đem gỗ vào lửa, là nấu nướng. Thánh nhân n… | 'nguyên hanh (mở đầu lớn mà hanh thông)' — có chú giải, giữ |
| 大亨 | thoan-50-0 | Đỉnh là (quẻ) có hình tượng cái đỉnh. Đem gỗ vào lửa, là nấu nướng. Thánh nhân n… | 大亨以養聖賢: 亨 = 烹 'nấu' — nhiều nghĩa |
| 有孚 | hào từ 40 六五 | Quân tử chỉ có giải trừ — cát; có bằng chứng nơi tiểu nhân (thấy tiểu nhân lui đ… | 有孚于小人: 孚 hiểu là 'bằng chứng' (cách hiểu khác) — nhiều nghĩa |
| 有孚 | hào từ 44 初六 | Buộc vào chốt kim loại (thứ chặn bánh xe) — giữ chính bền thì cát; có chỗ đi thì… | 羸豕，孚，蹢躅: 孚 gộp trong 'bồn chồn nhảy nhót', không dịch riêng — nhiều nghĩa |
| 艮 (động từ) | thoan-52-0 | Cấn là dừng. Đến lúc nên dừng thì dừng, đến lúc nên đi thì đi, động tĩnh không l… | 'Cấn ở chỗ dừng' — lời Truyện dẫn giải 艮其止, giữ |

## Các cụm theo văn cảnh (đã tự thống nhất hoặc không cần một cách dịch duy nhất)

| Chữ Hán | Các cách dịch đang có | Ghi chú |
|---|---|---|
| 勿用 | chớ dùng; đừng dùng (quân); chớ cưới; chớ nên có chỗ đi; chớ lấy đó mà giữ chính bền mãi | theo tân ngữ của 用; đã sửa 1 dòng 'mười năm không dùng' → 'chớ dùng' cho khớp hào từ |
| 有終 | giữ được đến cuối (quân tử有終); trọn việc (无成有終); có kết quả (无初有終) | theo văn cảnh |
| 有言 | có lời qua tiếng lại / có lời cà kheo / có lời trách móc | theo văn cảnh |
| 天下 | thiên hạ; 'dưới trời' trong 4 đại tượng tả cảnh (上天下澤, 天下雷行, 天下有山, 天下有風) | nghĩa đen giữ nguyên |
| 征吉 / 往吉 | tiến lên thì cát; tiến về Nam thì cát (南征吉); cứ tiến thì cát | theo văn cảnh |
| 小亨 / 光亨 | hanh thông ở mức nhỏ; hanh thông sáng láng | 2 dòng mỗi cụm, đồng nhất sẵn |
| 金柅 | chốt kim loại (thứ chặn bánh xe) | 1 dòng |
| 姤 (tên quẻ) | Cấu | đồng nhất toàn bộ |
| 攸 | có chỗ (đi) — 攸往; việc — 君子攸行 | tiểu từ, theo văn cảnh |
| 其 | cái / mình / của nó / bậc… | đại từ, theo văn cảnh |

## Đối chiếu với đề xuất ban đầu của brief

| Thuật ngữ | Đề xuất trong brief | Đã chọn | Lý do |
|---|---|---|---|
| 无咎 | không có lỗi lầm | giữ nguyên đề xuất | đa số (~112/136) |
| 悔亡 | hối tan, hoặc hối tiếc tan mất | **hối tiếc tan** | đa số (10 dòng nguyên văn; 14 nếu gộp 'tan mất'); nhất quán với 有悔 / 无悔 dùng 'hối tiếc' |
| 有悔 | có hối | **có hối tiếc** | đa số đã dùng 'có hối tiếc' |
| 无悔 | không hối | **không hối tiếc** | đa số đã dùng 'không hối tiếc' |
| 吝 | lúng túng, hoặc hẹp hòi | **lúng túng** | đa số; 吝 = lời phán kém cát một bậc, eo hẹp, khó khăn (không phải 'bo xỉ' — 吝嗇 mới là 'hẹp hòi') |
| 厲 | nguy | giữ nguyên đề xuất | toàn bộ đã dùng 'nguy' |
| 貞 | giữ chính bền | giữ nguyên đề xuất (dạng chủ ngữ 'chính bền' chấp nhận) | đa số áp đảo |
| 吉 / 元吉 / 終吉 / 貞凶 | cát / đại cát / cuối cùng cát / giữ chính bền thì hung | giữ nguyên đề xuất | đã đồng nhất sẵn hoặc sửa về đúng đề xuất |
| 征凶 | tiến thì hung | **tiến lên thì hung** | đa số (8/14 dòng) |
| 亨 / 元亨 | hanh thông / nguyên hanh thông (theo quẻ 1) | giữ nguyên đề xuất | quẻ 1 dùng 'Nguyên hanh thông' |
| 利貞 | lợi ở chỗ giữ chính bền | giữ nguyên đề xuất (mở rộng cho 利X貞) | quẻ từ dùng thống nhất |
| 利有攸往 | một cách duy nhất (vd lợi việc đi xa / lợi có chỗ đi) | **lợi có chỗ đi** | đa số (10/25 dòng: quẻ từ + Thoán) |
| 利涉大川 | một cách | lợi vượt sông lớn | 20/20 dòng đã đồng nhất |
| 利見大人 / 无攸利 / 有孚 | lợi gặp đại nhân / chẳng có lợi gì / có lòng tin | giữ nguyên đề xuất | đã đồng nhất sẵn hoặc đa số |
| 艮 (động từ) | dừng lại ở | giữ nguyên đề xuất | sửa 'Ghim ở' ở tiểu tượng |
| 大人 / 小人 / 君子 / 位不當也 | đại nhân / tiểu nhân / quân tử / là vì vị trí không phù hợp | giữ nguyên đề xuất | đã đồng nhất sẵn |
