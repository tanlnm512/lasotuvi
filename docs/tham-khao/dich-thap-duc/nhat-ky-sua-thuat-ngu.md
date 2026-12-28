# Nhật ký sửa thuật ngữ — bản dịch Kinh Dịch tham khảo (quẻ từ, hào từ, tiểu tượng, Thập Dực)

Ngày 27/12/2026. Bảng thuật ngữ chuẩn: `thuat-ngu-chuan.md` (cùng thư mục). Chỉ sửa **trường tiếng Việt** (`queTuViet`, `daiTuongViet`, `viet`, `tieuTuongViet`) của các dòng có thuật ngữ lệch chuẩn;
chữ Hán (cùng `so`, `label`, `id`, `nhom`, `ten`, `tenHan`) giữ nguyên tuyệt đối. Mỗi phép sửa là thay một chuỗi con trong đúng một dòng, có đối chiếu chữ Hán (chương trình từ chối nếu dòng không chứa thuật ngữ hoặc chuỗi cũ không xuất hiện đúng 1 lần).
Áp dụng bằng cách thay chuỗi JSON nguyên văn trong file (không dump lại file): thụt lề, xuống dòng, dòng trống, có/không có newline cuối của từng file không đổi.

Tổng: **164 dòng** (172 phép thay chuỗi) trong 18/21 file; 3 file không có dòng lệch.

## Số dòng đã sửa theo file

| File | Số dòng đã sửa |
|---|---|
| `hao-tu-1.json` | 13 |
| `hao-tu-2.json` | 13 |
| `hao-tu-3.json` | 7 |
| `hao-tu-4.json` | 20 |
| `hao-tu-5.json` | 18 |
| `hao-tu-6.json` | 6 |
| `que-tu-1.json` | 6 |
| `que-tu-2.json` | 4 |
| `thap-duc-1.json` | 18 |
| `thap-duc-2.json` | 16 |
| `thap-duc-3.json` | 1 |
| `thap-duc-4.json` | 2 |
| `thap-duc-5.json` | 0 |
| `thap-duc-6.json` | 0 |
| `thap-duc-7.json` | 0 |
| `tieu-tuong-1.json` | 8 |
| `tieu-tuong-2.json` | 7 |
| `tieu-tuong-3.json` | 6 |
| `tieu-tuong-4.json` | 3 |
| `tieu-tuong-5.json` | 9 |
| `tieu-tuong-6.json` | 7 |
| **Tổng** | **164** |

Các trường hợp đặc biệt (không chỉ là đổi cách dịch): dòng thiếu dịch thuật ngữ (đã bổ sung), dòng dịch tự do (đã đưa về chuẩn, ý cũ giữ trong ngoặc) — ghi rõ ở mục tương ứng dưới.

## Danh sách từng dòng (cũ → mới)

Mỗi mục: khóa dòng · trường · thuật ngữ · chữ Hán (đối chiếu) · bản dịch cũ và mới.

### `hao-tu-1.json` (13 dòng)

- **hào từ 1 九三** (`viet`) — thuật ngữ: 无咎
  - Hán: 君子終日乾乾，夕惕若；厲，无咎。
  - Cũ: Quân tử suốt ngày kiệm lực, đêm càng cảnh giác — dù nguy vẫn không lỗi.
  - Mới: Quân tử suốt ngày kiệm lực, đêm càng cảnh giác — dù nguy vẫn không có lỗi lầm.
- **hào từ 2 用六** (`viet`) — thuật ngữ: 利永貞
  - Hán: 利永貞。
  - Cũ: Lợi giữ chính bền mãi mãi.
  - Mới: Lợi ở chỗ giữ chính bền mãi mãi.
- **hào từ 3 六二** (`viet`) — thuật ngữ: 貞
  - Hán: 屯如邅如，乘馬班如，匪寇婚媾，女子貞不字，十年乃字。
  - Cũ: Khó nhọc, quay quẩn dậm chân; cưỡi ngựa quay vòng không tiến — không phải giặc mà là người đến cầu hôn; người con gái giữ chính, chưa chịu gả, mười năm sau mới chịu.
  - Mới: Khó nhọc, quay quẩn dậm chân; cưỡi ngựa quay vòng không tiến — không phải giặc mà là người đến cầu hôn; người con gái giữ chính bền, chưa chịu gả, mười năm sau mới chịu.
- **hào từ 3 六四** (`viet`) — thuật ngữ: 婚媾
  - Hán: 乘馬班如，求婚媾，往，吉无不利。
  - Cũ: Cưỡi ngựa quay vòng không tiến, đi cầu kết thân — cứ tiến thì cát, không gì bất lợi.
  - Mới: Cưỡi ngựa quay vòng không tiến, đi cầu hôn — cứ tiến thì cát, không gì bất lợi.
- **hào từ 5 初九** (`viet`) — thuật ngữ: 无咎
  - Hán: 需于郊，利用恆，无咎。
  - Cũ: Chờ ở ngoại thành — lợi bền tâm, không lỗi.
  - Mới: Chờ ở ngoại thành — lợi bền tâm, không có lỗi lầm.
- **hào từ 5 九二** (`viet`) — thuật ngữ: 終吉
  - Hán: 需于沙，小有言，終吉。
  - Cũ: Chờ ở bãi cát — có chút lời qua tiếng lại, cuối cùng thì cát.
  - Mới: Chờ ở bãi cát — có chút lời qua tiếng lại, cuối cùng cát.
- **hào từ 6 初六** (`viet`) — thuật ngữ: 終吉
  - Hán: 不永所事，小有言，終吉。
  - Cũ: Không kéo dài vụ kiện — có chút lời qua tiếng lại, cuối cùng thì cát.
  - Mới: Không kéo dài vụ kiện — có chút lời qua tiếng lại, cuối cùng cát.
- **hào từ 6 六三** (`viet`) — thuật ngữ: 終吉
  - Hán: 食舊德，貞厲，終吉。或從王事，无成。
  - Cũ: Hưởng đức cũ, giữ chính bền trong cảnh nguy — cuối cùng thì cát; nếu theo làm việc của vua thì không có công thành.
  - Mới: Hưởng đức cũ, giữ chính bền trong cảnh nguy — cuối cùng cát; nếu theo làm việc của vua thì không có công thành.
- **hào từ 7 六五** (`viet`) — thuật ngữ: 貞凶
  - Hán: 田有禽，利執言，无咎。長子帥師，弟子輿尸，貞凶。
  - Cũ: Ruộng có thú vào — lợi cho việc bắt giữ, không có lỗi lầm. Con trưởng thống lĩnh quân, con thứ (cầm quân) thì quân phải chở xác về — dù giữ chính cũng hung.
  - Mới: Ruộng có thú vào — lợi cho việc bắt giữ, không có lỗi lầm. Con trưởng thống lĩnh quân, con thứ (cầm quân) thì quân phải chở xác về — dù giữ chính bền cũng hung.
- **hào từ 9 上九** (`viet`) — thuật ngữ: 征凶
  - Hán: 既雨既處，尚得載，婦貞厲，月幾望，君子征凶。
  - Cũ: Đã mưa rồi lại yên — (âm đã) được chở đầy; người vợ giữ chính bền cũng nguy; trăng gần tròn; quân tử tiến thì hung.
  - Mới: Đã mưa rồi lại yên — (âm đã) được chở đầy; người vợ giữ chính bền cũng nguy; trăng gần tròn; quân tử tiến lên thì hung.
- **hào từ 10 初九** (`viet`) — thuật ngữ: 无咎
  - Hán: 素履，往无咎。
  - Cũ: Đi giản dị theo thường — không lỗi.
  - Mới: Đi giản dị theo thường — không có lỗi lầm.
- **hào từ 10 九四** (`viet`) — thuật ngữ: 終吉
  - Hán: 履虎尾，愬愬終吉。
  - Cũ: Đạp đuôi hổ — sợ hãi mà dè dặt, cuối cùng thì cát.
  - Mới: Đạp đuôi hổ — sợ hãi mà dè dặt, cuối cùng cát.
- **hào từ 10 九五** (`viet`) — thuật ngữ: 貞厲
  - Hán: 夬履，貞厲。
  - Cũ: Bước đi dứt khoát (chuyên quyết) — dù giữ chính cũng nguy.
  - Mới: Bước đi dứt khoát (chuyên quyết) — dù giữ chính bền cũng nguy.

### `hao-tu-2.json` (13 dòng)

- **hào từ 11 上六** (`viet`) — thuật ngữ: 吝
  - Hán: 城復于隍，勿用師，自邑告命，貞吝。
  - Cũ: Thành sập xuống hào — đừng dùng quân; mệnh lệnh chỉ ban từ chính ấp của mình; dù giữ chính bền cũng còn hẹp hòi.
  - Mới: Thành sập xuống hào — đừng dùng quân; mệnh lệnh chỉ ban từ chính ấp của mình; dù giữ chính bền cũng lúng túng.
- **hào từ 12 九四** (`viet`) — thuật ngữ: 无咎
  - Hán: 有命，无咎，疇離祉。
  - Cũ: Có mệnh trời — không lỗi, đồng bè cùng hưởng phúc.
  - Mới: Có mệnh trời — không có lỗi lầm, đồng bè cùng hưởng phúc.
- **hào từ 13 六二** (`viet`) — thuật ngữ: 吝
  - Hán: 同人于宗，吝。
  - Cũ: Chỉ kết người đồng chí trong dòng họ — hẹp hòi, lúng túng.
  - Mới: Chỉ kết người đồng chí trong dòng họ — lúng túng.
- **hào từ 13 上九** (`viet`) — thuật ngữ: 无悔
  - Hán: 同人于郊，無悔。
  - Cũ: Kết người đồng chí nơi ngoại thành — không có hối tiếc.
  - Mới: Kết người đồng chí nơi ngoại thành — không hối tiếc.
- **hào từ 14 九二** (`viet`) — thuật ngữ: 有攸往 + 无咎
  - Hán: 大轝以載，有攸往，无咎。
  - Cũ: Xe lớn chở nặng — đi đâu cũng không lỗi.
  - Mới: Xe lớn chở nặng — có chỗ đi thì không có lỗi lầm.
- **hào từ 17 九四** (`viet`) — thuật ngữ: 貞凶
  - Hán: 隨有獲，貞凶。有孚在道，以明，何咎。
  - Cũ: Theo người mà chiếm được về mình — dù chính cũng hung; nhưng có lòng tin, ở đúng đạo mà sáng suốt — còn lỗi gì.
  - Mới: Theo người mà chiếm được về mình — dù giữ chính bền cũng hung; nhưng có lòng tin, ở đúng đạo mà sáng suốt — còn lỗi gì.
- **hào từ 18 初六** (`viet`) — thuật ngữ: 終吉
  - Hán: 幹父之蠱，有子考，无咎，厲終吉。
  - Cũ: Sửa việc hỏng của cha — có người con như thế thì cha không có lỗi lầm; tuy nguy, cuối cùng vẫn cát.
  - Mới: Sửa việc hỏng của cha — có người con như thế thì cha không có lỗi lầm; tuy nguy, cuối cùng cát.
- **hào từ 18 九二** (`viet`) — thuật ngữ: 不可貞 — *dịch tự do → chuẩn, giữ ý 'cứng nhắc'*
  - Hán: 幹母之蠱，不可貞。
  - Cũ: Sửa việc hỏng của mẹ — không nên quá cứng nhắc.
  - Mới: Sửa việc hỏng của mẹ — không thể giữ chính bền một cách cứng nhắc.
- **hào từ 18 九三** (`viet`) — thuật ngữ: 有悔
  - Hán: 幹父之蠱，小有悔，无大咎。
  - Cũ: Sửa việc hỏng của cha — hơi hối, không lỗi lớn.
  - Mới: Sửa việc hỏng của cha — hơi có hối tiếc, không có lỗi lớn.
- **hào từ 19 六三** (`viet`) — thuật ngữ: 无攸利
  - Hán: 甘臨，无攸利。既憂之，无咎。
  - Cũ: Cai trị bằng ngọt xớt — chẳng có gì lợi; đã biết lo thì không có lỗi lầm.
  - Mới: Cai trị bằng ngọt xớt — chẳng có lợi gì; đã biết lo thì không có lỗi lầm.
- **hào từ 20 上九** (`viet`) — thuật ngữ: 无咎
  - Hán: 觀其生，君子无咎。
  - Cũ: Soi đời sống người khác — quân tử không lỗi.
  - Mới: Soi đời sống người khác — quân tử không có lỗi lầm.
- **hào từ 21 九四** (`viet`) — thuật ngữ: 利艱貞
  - Hán: 噬乾胏，得金矢，利艱貞，吉。
  - Cũ: Cắn miếng thịt khô còn xương, được vàng và mũi tên — lợi giữ chính bền trong gian khó thì cát.
  - Mới: Cắn miếng thịt khô còn xương, được vàng và mũi tên — lợi ở chỗ giữ chính bền trong gian khó thì cát.
- **hào từ 21 六五** (`viet`) — thuật ngữ: 貞厲
  - Hán: 噬乾肉，得黃金，貞厲，无咎。
  - Cũ: Cắn miếng thịt khô, được vàng — chính bền mà vẫn nguy, nhưng không có lỗi lầm.
  - Mới: Cắn miếng thịt khô, được vàng — giữ chính bền mà vẫn nguy, nhưng không có lỗi lầm.

### `hao-tu-3.json` (7 dòng)

- **hào từ 22 六五** (`viet`) — thuật ngữ: 吝 + 終吉
  - Hán: 賁於丘園，束帛戔戔，吝，終吉。
  - Cũ: Trang điểm ở vườn đồi — bó lụa ít ỏi — hẹp hòi, nhưng cuối cùng thì cát.
  - Mới: Trang điểm ở vườn đồi — bó lụa ít ỏi — lúng túng, nhưng cuối cùng cát.
- **hào từ 24 六四** (`viet`) — thuật ngữ: 中行
  - Hán: 中行獨復。
  - Cũ: Đi giữa đường, một mình quay về.
  - Mới: Giữ giữa mà hành, một mình quay về.
- **hào từ 25 六二** (`viet`) — thuật ngữ: 利有攸往
  - Hán: 不耕穫，不菑畬，則利有攸往。
  - Cũ: Chưa cày đã gặt, chưa khai hoang đã thành ruộng — thì lợi cho việc đi.
  - Mới: Chưa cày đã gặt, chưa khai hoang đã thành ruộng — thì lợi có chỗ đi.
- **hào từ 25 九五** (`viet`) — thuật ngữ: 有喜
  - Hán: 无妄之疾，勿藥有喜。
  - Cũ: Bệnh ngoài ý muốn — không cần thuốc, tự có tin vui.
  - Mới: Bệnh ngoài ý muốn — không cần thuốc, tự có niềm vui.
- **hào từ 26 九三** (`viet`) — thuật ngữ: 利艱貞 + 利有攸往
  - Hán: 良馬逐，利艱貞，吉。日閑輿衛，利有攸往。
  - Cũ: Ngựa tốt đua nhau tiến — giữ chính bền trong gian nan thì có lợi, cát; ngày ngày rèn luyện việc xe cộ và phòng vệ — lợi cho việc đi.
  - Mới: Ngựa tốt đua nhau tiến — lợi ở chỗ giữ chính bền trong gian khó, cát; ngày ngày rèn luyện việc xe cộ và phòng vệ — lợi có chỗ đi.
- **hào từ 27 六三** (`viet`) — thuật ngữ: 貞凶 + 无攸利
  - Hán: 拂頤，貞凶，十年勿用，无攸利。
  - Cũ: Trái đạo nuôi dưỡng — dù chính bền cũng hung; mười năm chớ dùng, chẳng lợi gì.
  - Mới: Trái đạo nuôi dưỡng — dù giữ chính bền cũng hung; mười năm chớ dùng, chẳng có lợi gì.
- **hào từ 28 九五** (`viet`) — thuật ngữ: 无咎
  - Hán: 枯楊生華，老婦得其士夫，无咎无譽。
  - Cũ: Cây dương khô nở hoa — vợ già được chồng trẻ — không có lỗi, cũng không có tiếng khen.
  - Mới: Cây dương khô nở hoa — vợ già được chồng trẻ — không có lỗi lầm, cũng không có tiếng khen.

### `hao-tu-4.json` (20 dòng)

- **hào từ 32 九二** (`viet`) — thuật ngữ: 悔亡
  - Hán: 悔亡。
  - Cũ: Hối tan.
  - Mới: Hối tiếc tan.
- **hào từ 33 初六** (`viet`) — thuật ngữ: 勿用有攸往
  - Hán: 遯尾，厲，勿用有攸往。
  - Cũ: Ẩn lui mà ở cuối đuôi — nguy; chớ có đi tới đâu.
  - Mới: Ẩn lui mà ở cuối đuôi — nguy; chớ nên có chỗ đi.
- **hào từ 34 初九** (`viet`) — thuật ngữ: 有孚 — *dịch tự do → chuẩn, ý cũ giữ trong ngoặc*
  - Hán: 壯于趾，征凶，有孚。
  - Cũ: Mạnh ở ngón chân — tiến lên thì hung, chắc chắn là vậy.
  - Mới: Mạnh ở ngón chân — tiến lên thì hung, có lòng tin (chắc chắn là vậy).
- **hào từ 34 九四** (`viet`) — thuật ngữ: 悔亡
  - Hán: 貞吉悔亡，藩決不羸，壯于大轝之腹。
  - Cũ: Giữ chính bền thì cát, hối tan — hàng rào đã vỡ ra, sừng không còn vướng, mạnh như thân xe lớn.
  - Mới: Giữ chính bền thì cát, hối tiếc tan — hàng rào đã vỡ ra, sừng không còn vướng, mạnh như thân xe lớn.
- **hào từ 34 六五** (`viet`) — thuật ngữ: 无悔
  - Hán: 喪羊于易，无悔。
  - Cũ: Mất dê một cách dễ dàng — không có hối tiếc.
  - Mới: Mất dê một cách dễ dàng — không hối tiếc.
- **hào từ 35 六三** (`viet`) — thuật ngữ: 悔亡
  - Hán: 眾允，悔亡。
  - Cũ: Mọi người tin theo — hối tan.
  - Mới: Mọi người tin theo — hối tiếc tan.
- **hào từ 35 六五** (`viet`) — thuật ngữ: 悔亡
  - Hán: 悔亡，矢得勿恤，往吉无不利。
  - Cũ: Hối tan — được hay mất cũng đừng lo âu; cứ tiến thì cát, không gì bất lợi.
  - Mới: Hối tiếc tan — được hay mất cũng đừng lo âu; cứ tiến thì cát, không gì bất lợi.
- **hào từ 36 初九** (`viet`) — thuật ngữ: 有攸往
  - Hán: 明夷于飛，垂其翼。君子于行，三日不食，有攸往，主人有言。
  - Cũ: Minh Di trong lúc bay — rủ cánh xuống. Quân tử trên đường đi, ba ngày không ăn; cứ đi tới thì chủ nhà có lời trách móc.
  - Mới: Minh Di trong lúc bay — rủ cánh xuống. Quân tử trên đường đi, ba ngày không ăn; có chỗ đi thì chủ nhà có lời trách móc.
- **hào từ 36 六五** (`viet`) — thuật ngữ: 利貞
  - Hán: 箕子之明夷，利貞。
  - Cũ: Cảnh Minh Di của Cơ Tử — lợi giữ chính bền.
  - Mới: Cảnh Minh Di của Cơ Tử — lợi ở chỗ giữ chính bền.
- **hào từ 37 初九** (`viet`) — thuật ngữ: 悔亡
  - Hán: 閑有家，悔亡。
  - Cũ: Rào giữ gia đình — hối tan.
  - Mới: Rào giữ gia đình — hối tiếc tan.
- **hào từ 37 九三** (`viet`) — thuật ngữ: 悔厲
  - Hán: 家人嗃嗃，悔厲吉；婦子嘻嘻，終吝。
  - Cũ: Người trong nhà nghiêm khắc chặt chẽ — dù hối tiếc, nguy ngập nhưng cát; vợ con cười đùa quá trớn — cuối cùng lúng túng.
  - Mới: Người trong nhà nghiêm khắc chặt chẽ — dù có hối tiếc, có nguy nhưng cát; vợ con cười đùa quá trớn — cuối cùng lúng túng.
- **hào từ 38 初九** (`viet`) — thuật ngữ: 悔亡 + 无咎
  - Hán: 悔亡，喪馬勿逐，自復；見惡人无咎。
  - Cũ: Hối tan: ngựa mất đừng đuổi, tự về; gặp kẻ dữ — không lỗi.
  - Mới: Hối tiếc tan: ngựa mất đừng đuổi, tự về; gặp kẻ dữ — không có lỗi lầm.
- **hào từ 38 九二** (`viet`) — thuật ngữ: 无咎
  - Hán: 遇主于巷，无咎。
  - Cũ: Gặp chủ trong ngõ — không lỗi.
  - Mới: Gặp chủ trong ngõ — không có lỗi lầm.
- **hào từ 38 六五** (`viet`) — thuật ngữ: 悔亡
  - Hán: 悔亡，厥宗噬膚，往何咎。
  - Cũ: Hối tan — người cùng tông cắn vào lớp da mềm (việc dễ dàng); cứ tiến thì còn lỗi gì.
  - Mới: Hối tiếc tan — người cùng tông cắn vào lớp da mềm (việc dễ dàng); cứ tiến thì còn lỗi gì.
- **hào từ 40 初六** (`viet`) — thuật ngữ: 无咎
  - Hán: 无咎。
  - Cũ: Không lỗi.
  - Mới: Không có lỗi lầm.
- **hào từ 41 九二** (`viet`) — thuật ngữ: 利貞
  - Hán: 利貞，征凶，弗損益之。
  - Cũ: Lợi giữ chính bền, tiến lên thì hung — không tổn giảm mình mà vẫn làm lợi cho bậc trên.
  - Mới: Lợi ở chỗ giữ chính bền, tiến lên thì hung — không tổn giảm mình mà vẫn làm lợi cho bậc trên.
- **hào từ 41 上九** (`viet`) — thuật ngữ: 利有攸往
  - Hán: 弗損益之，无咎，貞吉，利有攸往，得臣无家。
  - Cũ: Không tổn giảm mình mà vẫn làm lợi cho người — không có lỗi lầm; giữ chính bền thì cát, lợi có việc đi; được bề tôi mà không còn giới hạn trong một nhà.
  - Mới: Không tổn giảm mình mà vẫn làm lợi cho người — không có lỗi lầm; giữ chính bền thì cát, lợi có chỗ đi; được bề tôi mà không còn giới hạn trong một nhà.
- **hào từ 42 六三** (`viet`) — thuật ngữ: 中行
  - Hán: 益之用凶事，无咎。有孚中行，告公用圭。
  - Cũ: Được lợi nhờ việc hung (tai họa, việc không may) — không có lỗi lầm. Có lòng tin, hành động giữ giữa, dùng ngọc khuê trình với bậc công.
  - Mới: Được lợi nhờ việc hung (tai họa, việc không may) — không có lỗi lầm. Có lòng tin, giữ giữa mà hành, dùng ngọc khuê trình với bậc công.
- **hào từ 42 六四** (`viet`) — thuật ngữ: 中行
  - Hán: 中行，告公從。利用為依遷國。
  - Cũ: Hành động giữ giữa, bày với bậc công thì được theo — lợi việc dời nước đến chỗ nương tựa.
  - Mới: Giữ giữa mà hành, bày với bậc công thì được theo — lợi việc dời nước đến chỗ nương tựa.
- **hào từ 43 九四** (`viet`) — thuật ngữ: 悔亡
  - Hán: 臀无膚，其行次且。牽羊悔亡，聞言不信。
  - Cũ: Mông không còn da, bước đi chần chừ — dắt dê thì hối tan; nghe lời mà không tin.
  - Mới: Mông không còn da, bước đi chần chừ — dắt dê thì hối tiếc tan; nghe lời mà không tin.

### `hao-tu-5.json` (18 dòng)

- **hào từ 44 初六** (`viet`) — thuật ngữ: 有攸往
  - Hán: 系于金柅，貞吉，有攸往，見凶，羸豕，孚，蹢躅。
  - Cũ: Buộc vào chốt kim loại (thứ chặn bánh xe) — giữ chính bền thì cát; cứ tiến đi thì thấy hung, như lợn gầy bồn chồn nhảy nhót.
  - Mới: Buộc vào chốt kim loại (thứ chặn bánh xe) — giữ chính bền thì cát; có chỗ đi thì thấy hung, như lợn gầy bồn chồn nhảy nhót.
- **hào từ 44 九二** (`viet`) — thuật ngữ: 无咎
  - Hán: 包有魚，无咎，不利賓。
  - Cũ: Trong bao có cá — không lỗi; bất lợi cho khách.
  - Mới: Trong bao có cá — không có lỗi lầm; bất lợi cho khách.
- **hào từ 44 上九** (`viet`) — thuật ngữ: 吝
  - Hán: 姤其角，吝，无咎。
  - Cũ: Chỉ gặp nhau ở đầu sừng — hẹp hòi, nhưng không có lỗi lầm.
  - Mới: Chỉ gặp nhau ở đầu sừng — lúng túng, nhưng không có lỗi lầm.
- **hào từ 45 九五** (`viet`) — thuật ngữ: 悔亡 + 元永貞
  - Hán: 萃有位，无咎。匪孚，元永貞，悔亡。
  - Cũ: Trong cuộc tụ họp mà nắm giữ ngôi vị — không có lỗi lầm; nhưng chưa được mọi người tin tưởng, hãy giữ đức lớn mà bền chính, thì hối tiếc tan mất.
  - Mới: Trong cuộc tụ họp mà nắm giữ ngôi vị — không có lỗi lầm; nhưng chưa được mọi người tin tưởng, hãy giữ đức lớn, lâu dài, chính bền, thì hối tiếc tan.
- **hào từ 47 九二** (`viet`) — thuật ngữ: 征凶
  - Hán: 困于酒食，朱紱方來，利用亨祀，征凶，无咎。
  - Cũ: Khốn vì rượu thịt (quá no đầy), người đeo khăn che gối đỏ đang tới — lợi cho việc cúng tế; tiến thì hung, nhưng về nghĩa thì không có lỗi lầm.
  - Mới: Khốn vì rượu thịt (quá no đầy), người đeo khăn che gối đỏ đang tới — lợi cho việc cúng tế; tiến lên thì hung, nhưng về nghĩa thì không có lỗi lầm.
- **hào từ 47 上六** (`viet`) — thuật ngữ: 有悔
  - Hán: 困于葛藟，于臲卼，曰動悔。有悔，征吉。
  - Cũ: Khốn vì dây leo quấn quít, lung lay không yên — (nghĩ rằng) động là hối; nhưng đã biết hối thì tiến lên lại cát.
  - Mới: Khốn vì dây leo quấn quít, lung lay không yên — (nghĩ rằng) động là có hối tiếc; nhưng đã biết hối thì tiến lên lại cát.
- **hào từ 48 六四** (`viet`) — thuật ngữ: 无咎
  - Hán: 井甃，无咎。
  - Cũ: Giếng ốp gạch — không lỗi.
  - Mới: Giếng ốp gạch — không có lỗi lầm.
- **hào từ 49 九三** (`viet`) — thuật ngữ: 征凶
  - Hán: 征凶，貞厲，革言三就，有孚。
  - Cũ: Tiến thì hung; dù giữ chính bền cũng nguy — nhưng khi lời đổi thay đã ba lần bàn bạc thì có lòng tin.
  - Mới: Tiến lên thì hung; dù giữ chính bền cũng nguy — nhưng khi lời đổi thay đã ba lần bàn bạc thì có lòng tin.
- **hào từ 49 九四** (`viet`) — thuật ngữ: 悔亡
  - Hán: 悔亡，有孚改命，吉。
  - Cũ: Hối tiếc tan mất — có lòng tin mà đổi mệnh thì cát.
  - Mới: Hối tiếc tan — có lòng tin mà đổi mệnh thì cát.
- **hào từ 49 九五** (`viet`) — thuật ngữ: 有孚
  - Hán: 大人虎變，未占有孚。
  - Cũ: Đại nhân hổ biến — chưa bói mà đã có tín.
  - Mới: Đại nhân hổ biến — chưa bói mà đã có lòng tin.
- **hào từ 49 上六** (`viet`) — thuật ngữ: 征凶
  - Hán: 君子豹變，小人革面，征凶，居貞吉。
  - Cũ: Quân tử báo biến, tiểu nhân đổi mặt — tiến thì hung, ở yên giữ chính bền thì cát.
  - Mới: Quân tử báo biến, tiểu nhân đổi mặt — tiến lên thì hung, ở yên giữ chính bền thì cát.
- **hào từ 50 六五** (`viet`) — thuật ngữ: 利貞
  - Hán: 鼎黃耳金鉉，利貞。
  - Cũ: Đỉnh có tai vàng, thanh xách bằng kim loại — lợi giữ chính bền.
  - Mới: Đỉnh có tai vàng, thanh xách bằng kim loại — lợi ở chỗ giữ chính bền.
- **hào từ 51 上六** (`viet`) — thuật ngữ: 征凶
  - Hán: 震索索，視矍矍，征凶。震不于其躬，于其鄰，无咎。婚媾有言。
  - Cũ: Sấm tới run rẩy, nhìn quanh ngơ ngác — tiến thì hung; sấm chưa đến thân mình mà đến láng giềng, không có lỗi lầm; người kết thân còn lời qua tiếng lại.
  - Mới: Sấm tới run rẩy, nhìn quanh ngơ ngác — tiến lên thì hung; sấm chưa đến thân mình mà đến láng giềng, không có lỗi lầm; người kết thân còn lời qua tiếng lại.
- **hào từ 52 初六** (`viet`) — thuật ngữ: 利永貞
  - Hán: 艮其趾，无咎，利永貞。
  - Cũ: Dừng lại ở ngón chân — không có lỗi lầm, lợi giữ chính bền lâu dài.
  - Mới: Dừng lại ở ngón chân — không có lỗi lầm, lợi ở chỗ giữ chính bền lâu dài.
- **hào từ 52 六二** (`viet`) — thuật ngữ: 艮
  - Hán: 艮其腓，不拯其隨，其心不快。
  - Cũ: Dừng ở bắp chân, không nhấc nổi phần theo sau — lòng không vui.
  - Mới: Dừng lại ở bắp chân, không nhấc nổi phần theo sau — lòng không vui.
- **hào từ 52 九三** (`viet`) — thuật ngữ: 艮
  - Hán: 艮其限，裂其夤，厲閽心。
  - Cũ: Dừng ở eo, rách dọc thớ thịt lưng — nguy đến mức thiêu đốt cả lòng (dị bản chép 'huân').
  - Mới: Dừng lại ở eo, rách dọc thớ thịt lưng — nguy đến mức thiêu đốt cả lòng (dị bản chép 'huân').
- **hào từ 52 六五** (`viet`) — thuật ngữ: 悔亡 + 艮
  - Hán: 艮其輔，言有孚，悔亡。
  - Cũ: Dừng ở má — lời nói có lòng tin, hối tiếc tan mất.
  - Mới: Dừng lại ở má — lời nói có lòng tin, hối tiếc tan.
- **hào từ 53 初六** (`viet`) — thuật ngữ: 无咎
  - Hán: 鴻漸于干，小子厲，有言，无咎。
  - Cũ: Hồng tiến ven bờ — đứa nhỏ nguy, có lời cà kheo, không lỗi.
  - Mới: Hồng tiến ven bờ — đứa nhỏ nguy, có lời cà kheo, không có lỗi lầm.

### `hao-tu-6.json` (6 dòng)

- **hào từ 56 九三** (`viet`) — thuật ngữ: 貞厲
  - Hán: 旅焚其次，喪其僮僕，貞厲。
  - Cũ: Quán trọ của lữ khách bị cháy, mất đầy tớ — dù chính bền cũng nguy.
  - Mới: Quán trọ của lữ khách bị cháy, mất đầy tớ — dù giữ chính bền cũng nguy.
- **hào từ 57 上九** (`viet`) — thuật ngữ: 貞凶
  - Hán: 巽在牀下，喪其資斧，貞凶。
  - Cũ: Tốn ở dưới giường, mất của cải và rìu — dù chính bền cũng hung.
  - Mới: Tốn ở dưới giường, mất của cải và rìu — dù giữ chính bền cũng hung.
- **hào từ 58 九四** (`viet`) — thuật ngữ: 有喜
  - Hán: 商兌，未寧，介疾有喜。
  - Cũ: Bàn tính về sự Đoài, chưa yên — dứt được mầm bệnh thì có tin vui.
  - Mới: Bàn tính về sự Đoài, chưa yên — dứt được mầm bệnh thì có niềm vui.
- **hào từ 60 六三** (`viet`) — thuật ngữ: 无咎 — *dịch tự do → chuẩn, ý cũ giữ trong ngoặc*
  - Hán: 不節若，則嗟若，无咎。
  - Cũ: Không biết tiết chế thì than khóc — chẳng trách ai được.
  - Mới: Không biết tiết chế thì than khóc — không có lỗi lầm (chẳng trách ai được).
- **hào từ 60 上六** (`viet`) — thuật ngữ: 悔亡 + 貞凶
  - Hán: 苦節，貞凶，悔亡。
  - Cũ: Tiết chế đến mức khổ — cứ giữ bền thì hung; hối tiếc dù có rồi cũng tan.
  - Mới: Tiết chế đến mức khổ — cứ giữ chính bền thì hung; hối tiếc tan.
- **hào từ 61 上九** (`viet`) — thuật ngữ: 貞凶
  - Hán: 翰音登于天，貞凶。
  - Cũ: Tiếng gà bay lên trời — dù chính bền cũng hung.
  - Mới: Tiếng gà bay lên trời — dù giữ chính bền cũng hung.

### `que-tu-1.json` (6 dòng)

- **quẻ từ 22** (`queTuViet`) — thuật ngữ: 小利有攸往
  - Hán: 賁：亨。小利有攸往。
  - Cũ: Bí: hanh thông, có lợi nhỏ cho việc tiến hành.
  - Mới: Bí: hanh thông, có lợi nhỏ cho việc đi.
- **quẻ từ 23** (`queTuViet`) — thuật ngữ: 不利有攸往
  - Hán: 剝：不利。有攸往。
  - Cũ: Bác: bất lợi cho việc tiến hành.
  - Mới: Bác: bất lợi cho việc đi.
- **quẻ từ 24** (`queTuViet`) — thuật ngữ: 利有攸往
  - Hán: 復：亨。出入无疾，朋來无咎。反復其道，七日來復，利有攸往。
  - Cũ: Phục: hanh thông. Ra vào không bị bệnh, bạn bè đến thì không có lỗi lầm; trở đi trở lại theo đạo ấy, sau bảy ngày lại trở về — lợi cho việc tiến hành.
  - Mới: Phục: hanh thông. Ra vào không bị bệnh, bạn bè đến thì không có lỗi lầm; trở đi trở lại theo đạo ấy, sau bảy ngày lại trở về — lợi có chỗ đi.
- **quẻ từ 25** (`queTuViet`) — thuật ngữ: 不利有攸往
  - Hán: 无妄：元亨。利貞。其匪正有眚，不利有攸往。
  - Cũ: Vô Vọng: Nguyên hanh thông, lợi ở chỗ giữ chính bền. Nếu chẳng giữ chính thì có tai họa, bất lợi cho việc tiến hành.
  - Mới: Vô Vọng: Nguyên hanh thông, lợi ở chỗ giữ chính bền. Nếu chẳng giữ chính thì có tai họa, bất lợi cho việc đi.
- **quẻ từ 28** (`queTuViet`) — thuật ngữ: 利有攸往
  - Hán: 大過：棟橈，利有攸往，亨。
  - Cũ: Đại Quá: xà nhà cong — lợi cho việc tiến hành, hanh thông.
  - Mới: Đại Quá: xà nhà cong — lợi có chỗ đi, hanh thông.
- **quẻ từ 32** (`queTuViet`) — thuật ngữ: 利有攸往
  - Hán: 恆：亨，无咎。利貞，利有攸往。
  - Cũ: Hằng: hanh thông, không có lỗi lầm. Lợi ở chỗ giữ chính bền, lợi cho việc tiến hành.
  - Mới: Hằng: hanh thông, không có lỗi lầm. Lợi ở chỗ giữ chính bền, lợi có chỗ đi.

### `que-tu-2.json` (4 dòng)

- **quẻ từ 36** (`queTuViet`) — thuật ngữ: 利艱貞 (艱)
  - Hán: 明夷：利艱貞。
  - Cũ: Minh Di: lợi ở chỗ giữ chính bền trong gian nan.
  - Mới: Minh Di: lợi ở chỗ giữ chính bền trong gian khó.
- **quẻ từ 52** (`queTuViet`) — thuật ngữ: 艮
  - Hán: 艮：艮其背，不獲其身，行其庭，不見其人，无咎。
  - Cũ: Cấn: dừng lại nơi lưng, không thấy thân mình; đi trong sân, không thấy người — không có lỗi lầm.
  - Mới: Cấn: dừng lại ở lưng, không thấy thân mình; đi trong sân, không thấy người — không có lỗi lầm.
- **quẻ từ 54** (`queTuViet`) — thuật ngữ: 无攸利
  - Hán: 歸妹：征凶，无攸利。
  - Cũ: Quy Muội: tiến lên thì hung, không có lợi gì.
  - Mới: Quy Muội: tiến lên thì hung, chẳng có lợi gì.
- **quẻ từ 64** (`queTuViet`) — thuật ngữ: 无攸利
  - Hán: 未濟：亨。小狐汔濟，濡其尾，无攸利。
  - Cũ: Vị Tế: hanh thông. Cáo nhỏ gần qua được sông thì ướt đuôi — không có lợi gì.
  - Mới: Vị Tế: hanh thông. Cáo nhỏ gần qua được sông thì ướt đuôi — chẳng có lợi gì.

### `thap-duc-1.json` (18 dòng)

- **thoan-1-1** (`viet`) — thuật ngữ: 利貞
  - Hán: 時乘六龍以御天，乾道變化，各正性命，保合大和，乃利貞。
  - Cũ: Tùy thời mà cưỡi sáu con rồng (sáu hào dương) để điều khiển trời; đạo Càn biến hóa, khiến mỗi loài được đúng tính mạng của mình, giữ gìn sự hòa hợp lớn (Thái Hòa), thì được lợi và chính bền.
  - Mới: Tùy thời mà cưỡi sáu con rồng (sáu hào dương) để điều khiển trời; đạo Càn biến hóa, khiến mỗi loài được đúng tính mạng của mình, giữ gìn sự hòa hợp lớn (Thái Hòa), thì lợi ở chỗ giữ chính bền.
- **thoan-2-0** (`viet`) — thuật ngữ: 利貞
  - Hán: 至哉坤元，萬物資生，乃順承天。坤厚載物，德合无疆；含弘光大，品物咸亨。牝馬地類，行地无疆，柔順利貞。
  - Cũ: Chí thay khí nguyên của Khôn: muôn vật nhờ đó mà sinh thành, và vâng thuận tiếp lấy trời. Khôn dày mà chở muôn vật, đức hợp với cái không bờ; chứa đựng rộng rãi và sáng lớn, muôn loài vật đều hanh thông. Ngựa cái là loài thuộc về đất, đi trên đất không có giới hạn, đức nhu thuận thì lợi và chính bền.
  - Mới: Chí thay khí nguyên của Khôn: muôn vật nhờ đó mà sinh thành, và vâng thuận tiếp lấy trời. Khôn dày mà chở muôn vật, đức hợp với cái không bờ; chứa đựng rộng rãi và sáng lớn, muôn loài vật đều hanh thông. Ngựa cái là loài thuộc về đất, đi trên đất không có giới hạn, đức nhu thuận thì lợi ở chỗ giữ chính bền.
- **thoan-3-0** (`viet`) — thuật ngữ: 大亨
  - Hán: 屯，剛柔始交而難生，動乎險中，大亨貞。雷雨之動滿盈，天造草昧，宜建侯而不寧。
  - Cũ: Truân là lúc cương với nhu mới giao nhau mà khó khăn đã sinh ra, động trong chỗ nguy hiểm, nên phải rất hanh thông và chính bền. Sấm mưa vận động đầy tràn; trời mới tạo dựng muôn vật lúc còn mờ mịt hỗn độn, nên lập chư hầu, song chưa thể gọi là yên ổn.
  - Mới: Truân là lúc cương với nhu mới giao nhau mà khó khăn đã sinh ra, động trong chỗ nguy hiểm, nên phải đại hanh thông và chính bền. Sấm mưa vận động đầy tràn; trời mới tạo dựng muôn vật lúc còn mờ mịt hỗn độn, nên lập chư hầu, song chưa thể gọi là yên ổn.
- **thoan-8-0** (`viet`) — thuật ngữ: 无咎 + 元永貞
  - Hán: 比，吉也。比，輔也，下順從也。原筮，元永貞，无咎，以剛中也。不寧方來，上下應也。後夫凶，其道窮也。
  - Cũ: Tỷ là được cát. Tỷ là phụ tá, là bậc dưới thuận theo. Bói lại từ đầu, nguyên vĩnh chính bền, không có lỗi, là nhờ cương mà giữ giữa. Những nơi chưa được yên mới kéo đến, là vì bậc trên với bậc dưới ứng nhau. Kẻ đến sau thì hung, vì đạo của họ đã cùng đường.
  - Mới: Tỷ là được cát. Tỷ là phụ tá, là bậc dưới thuận theo. Bói lại từ đầu, nguyên (lớn), lâu dài, chính bền thì không có lỗi lầm, là nhờ cương mà giữ giữa. Những nơi chưa được yên mới kéo đến, là vì bậc trên với bậc dưới ứng nhau. Kẻ đến sau thì hung, vì đạo của họ đã cùng đường.
- **thoan-10-0** (`viet`) — thuật ngữ: 利貞
  - Hán: 履，柔履剛也。說而應乎乾，是以履虎尾，不咥人，亨，利貞。剛中正，履帝位而不疚，光明也。
  - Cũ: Lý là cái nhu đi trên cái cương. Vui vẻ mà ứng với Càn, cho nên đạp lên đuôi hổ mà hổ không cắn, hanh thông, lợi giữ chính bền. Cương mà giữ giữa, ngay chính, bước lên ngôi vua mà không có gì hổ thẹn, ấy là quang minh.
  - Mới: Lý là cái nhu đi trên cái cương. Vui vẻ mà ứng với Càn, cho nên đạp lên đuôi hổ mà hổ không cắn, hanh thông, lợi ở chỗ giữ chính bền. Cương mà giữ giữa, ngay chính, bước lên ngôi vua mà không có gì hổ thẹn, ấy là quang minh.
- **thoan-14-0** (`viet`) — thuật ngữ: 元亨
  - Hán: 大有，柔得尊位，大中而上下應之，曰大有。其德剛健而文明，應乎天而時行，是以元亨。
  - Cũ: Đại Hữu là hào nhu được ngôi tôn, giữ được cái giữa rộng lớn mà bậc trên lẫn bậc dưới đều ứng theo, nên gọi là Đại Hữu. Đức của quẻ cương kiện mà văn minh, ứng với trời mà hành động đúng thời, cho nên khởi đầu lớn và hanh thông.
  - Mới: Đại Hữu là hào nhu được ngôi tôn, giữ được cái giữa rộng lớn mà bậc trên lẫn bậc dưới đều ứng theo, nên gọi là Đại Hữu. Đức của quẻ cương kiện mà văn minh, ứng với trời mà hành động đúng thời, cho nên nguyên hanh thông.
- **thoan-17-0** (`viet`) — thuật ngữ: 无咎 + 大亨
  - Hán: 隨，剛來而下柔，動而說，隨。大亨貞，无咎，而天下隨時，隨時之義大矣哉！
  - Cũ: Tùy là hào cương đến mà ở dưới hào nhu, động mà vui vẻ, ấy là Tùy. Rất hanh thông, chính bền, không có lỗi, thì thiên hạ theo (mình) theo thời; cái nghĩa của sự tùy thời lớn thay!
  - Mới: Tùy là hào cương đến mà ở dưới hào nhu, động mà vui vẻ, ấy là Tùy. Đại hanh thông, chính bền, không có lỗi lầm, thì thiên hạ theo (mình) theo thời; cái nghĩa của sự tùy thời lớn thay!
- **thoan-18-0** (`viet`) — thuật ngữ: 元亨
  - Hán: 蠱，剛上而柔下，巽而止，蠱。蠱，元亨，而天下治也。利涉大川，往有事也。先甲三日，後甲三日，終則有始，天行也。
  - Cũ: Cổ là cương ở trên mà nhu ở dưới, thuận mà dừng lại, ấy là Cổ. Cổ khởi đầu lớn và hanh thông, là để thiên hạ được an trị. Lợi vượt sông lớn, vì đi đến là có việc phải làm. Ba ngày trước ngày Giáp, ba ngày sau ngày Giáp, là có kết thúc rồi lại có bắt đầu, ấy là phép vận hành của trời.
  - Mới: Cổ là cương ở trên mà nhu ở dưới, thuận mà dừng lại, ấy là Cổ. Cổ nguyên hanh thông, là để thiên hạ được an trị. Lợi vượt sông lớn, vì đi đến là có việc phải làm. Ba ngày trước ngày Giáp, ba ngày sau ngày Giáp, là có kết thúc rồi lại có bắt đầu, ấy là phép vận hành của trời.
- **thoan-19-0** (`viet`) — thuật ngữ: 大亨
  - Hán: 臨，剛浸而長。說而順，剛中而應，大亨以正，天之道也。至于八月有凶，消不久也。
  - Cũ: Lâm là (hai hào) cương dần dần lớn lên. Vui vẻ mà thuận theo, cương mà giữ giữa lại có ứng, rất hanh thông nhờ sự ngay chính, ấy là đạo trời. Đến tháng Tám thì có hung, vì (thế dương) sẽ tiêu, không được lâu.
  - Mới: Lâm là (hai hào) cương dần dần lớn lên. Vui vẻ mà thuận theo, cương mà giữ giữa lại có ứng, đại hanh thông nhờ sự ngay chính, ấy là đạo trời. Đến tháng Tám thì có hung, vì (thế dương) sẽ tiêu, không được lâu.
- **thoan-23-0** (`viet`) — thuật ngữ: 象
  - Hán: 剝，剝也，柔變剛也。不利有攸往，小人長也。順而止之，觀象也。君子尚消息盈虛，天行也。
  - Cũ: Bác là bào mòn, là hào nhu làm đổi thay hào cương. Bất lợi cho việc đi, vì thế tiểu nhân đang lớn mạnh. Thuận theo mà dừng lại, là (biết) xem xét hình thế. Quân tử coi trọng sự tiêu trưởng đầy vơi, ấy là phép vận hành của trời.
  - Mới: Bác là bào mòn, là hào nhu làm đổi thay hào cương. Bất lợi cho việc đi, vì thế tiểu nhân đang lớn mạnh. Thuận theo mà dừng lại, là (biết) quan sát tượng. Quân tử coi trọng sự tiêu trưởng đầy vơi, ấy là phép vận hành của trời.
- **thoan-24-0** (`viet`) — thuật ngữ: 无咎 + 利有攸往
  - Hán: 復亨；剛反，動而以順行，是以出入无疾，朋來无咎。反復其道，七日來復，天行也。利有攸往，剛長也。復其見天地之心乎？
  - Cũ: Phục hanh thông; hào cương trở về, động mà đi theo lối thuận, cho nên ra vào không gặp điều hại, bạn đến không có lỗi. Quay đi quay lại theo đạo của mình, bảy ngày thì trở về, ấy là phép vận hành của trời. Lợi cho việc đi, vì thế cương đang lớn lên. Ở quẻ Phục, hẳn thấy được tấm lòng của trời đất chăng?
  - Mới: Phục hanh thông; hào cương trở về, động mà đi theo lối thuận, cho nên ra vào không gặp điều hại, bạn đến không có lỗi lầm. Quay đi quay lại theo đạo của mình, bảy ngày thì trở về, ấy là phép vận hành của trời. Lợi có chỗ đi, vì thế cương đang lớn lên. Ở quẻ Phục, hẳn thấy được tấm lòng của trời đất chăng?
- **thoan-25-0** (`viet`) — thuật ngữ: 眚 + 大亨
  - Hán: 无妄，剛自外來，而為主於內。動而健，剛中而應，大亨以正，天之命也。其匪正有眚，不利有攸往。无妄之往，何之矣？天命不佑，行矣哉？
  - Cũ: Vô Vọng là hào cương từ ngoài đến mà làm chủ ở phần trong. Động mà cương kiện, cương giữ giữa lại có ứng, rất hanh thông nhờ sự ngay chính, ấy là mệnh trời. Nếu chẳng ngay chính thì có lỗi lầm, bất lợi cho việc đi. Ở thời Vô Vọng mà (bất chính) cứ đi, thì còn đi đến đâu được? Trời không phù hộ, thì còn đi được sao?
  - Mới: Vô Vọng là hào cương từ ngoài đến mà làm chủ ở phần trong. Động mà cương kiện, cương giữ giữa lại có ứng, đại hanh thông nhờ sự ngay chính, ấy là mệnh trời. Nếu chẳng ngay chính thì có tai họa, bất lợi cho việc đi. Ở thời Vô Vọng mà (bất chính) cứ đi, thì còn đi đến đâu được? Trời không phù hộ, thì còn đi được sao?
- **thoan-28-0** (`viet`) — thuật ngữ: 利有攸往
  - Hán: 大過，大者過也。棟橈，本末弱也。剛過而中，巽而說行，利有攸往，乃亨。大過之時大矣哉！
  - Cũ: Đại Quá là cái lớn quá mức. Xà nhà cong, là vì gốc và ngọn đều yếu. Hào cương tuy quá mà vẫn giữ giữa, thuận mà vui vẻ mà đi, lợi cho việc đi, vậy mới hanh thông. Cái thời của Đại Quá lớn thay!
  - Mới: Đại Quá là cái lớn quá mức. Xà nhà cong, là vì gốc và ngọn đều yếu. Hào cương tuy quá mà vẫn giữ giữa, thuận mà vui vẻ mà đi, lợi có chỗ đi, vậy mới hanh thông. Cái thời của Đại Quá lớn thay!
- **thoan-31-0** (`viet`) — thuật ngữ: 取女
  - Hán: 咸，感也。柔上而剛下，二氣感應以相與，止而說，男下女，是以亨利貞，取女吉也。天地感而萬物化生，聖人感人心而天下和平；觀其所感，而天地萬物之情可見矣！
  - Cũ: Hàm là cảm. Nhu ở trên mà cương ở dưới, hai khí cảm ứng mà giao với nhau; dừng lại mà vui vẻ, nam hạ mình với nữ, cho nên hanh thông, lợi, chính bền, lấy nữ thì cát. Trời đất cảm nhau mà muôn vật hóa sinh, thánh nhân cảm được lòng người mà thiên hạ hòa bình; xem chỗ cảm của họ, thì tình thực của trời đất muôn vật thấy rõ!
  - Mới: Hàm là cảm. Nhu ở trên mà cương ở dưới, hai khí cảm ứng mà giao với nhau; dừng lại mà vui vẻ, nam hạ mình với nữ, cho nên hanh thông, lợi, chính bền, cưới vợ thì cát. Trời đất cảm nhau mà muôn vật hóa sinh, thánh nhân cảm được lòng người mà thiên hạ hòa bình; xem chỗ cảm của họ, thì tình thực của trời đất muôn vật thấy rõ!
- **thoan-32-0** (`viet`) — thuật ngữ: 无咎 + 利貞 + 利有攸往
  - Hán: 恆，久也。剛上而柔下，雷風相與，巽而動，剛柔皆應，恆。恆亨无咎，利貞；久于其道也，天地之道，恆久而不已也。利有攸往，終則有始也。日月得天，而能久照，四時變化，而能久成，聖人久于其道，而天下化成；觀其所恆，而天地萬物之情可見矣！
  - Cũ: Hằng là lâu dài. Cương ở trên mà nhu ở dưới, sấm với gió đi cùng nhau, thuận mà động, cương với nhu đều ứng với nhau, ấy là Hằng. Hằng hanh thông, không có lỗi, lợi giữ chính bền; là vì bền lâu ở cái đạo của mình; đạo của trời đất là hằng lâu mà không ngớt. Lợi cho việc đi, là vì có kết thúc thì lại có bắt đầu. Mặt trời mặt trăng theo phép trời mà soi sáng mãi, bốn mùa biến hóa mà thành tạo bền lâu, thánh nhân bền lâu ở đạo của mình mà thiên hạ được cảm hóa nên; xem chỗ bền lâu của họ, thì tình thực của trời đất muôn vật thấy rõ!
  - Mới: Hằng là lâu dài. Cương ở trên mà nhu ở dưới, sấm với gió đi cùng nhau, thuận mà động, cương với nhu đều ứng với nhau, ấy là Hằng. Hằng hanh thông, không có lỗi lầm, lợi ở chỗ giữ chính bền; là vì bền lâu ở cái đạo của mình; đạo của trời đất là hằng lâu mà không ngớt. Lợi có chỗ đi, là vì có kết thúc thì lại có bắt đầu. Mặt trời mặt trăng theo phép trời mà soi sáng mãi, bốn mùa biến hóa mà thành tạo bền lâu, thánh nhân bền lâu ở đạo của mình mà thiên hạ được cảm hóa nên; xem chỗ bền lâu của họ, thì tình thực của trời đất muôn vật thấy rõ!
- **thoan-33-0** (`viet`) — thuật ngữ: 小利貞
  - Hán: 遯亨，遯而亨也。剛當位而應，與時行也。小利貞，浸而長也。遯之時義大矣哉！
  - Cũ: Độn hanh thông, là vì lùi vào ẩn mà hanh thông. Hào cương đúng vị mà có ứng, là đi cùng với thời thế. Chỉ có lợi nhỏ cho việc giữ chính bền, vì (thế âm) đang dần dần lớn lên. Cái nghĩa đúng thời của Độn lớn thay!
  - Mới: Độn hanh thông, là vì lùi vào ẩn mà hanh thông. Hào cương đúng vị mà có ứng, là đi cùng với thời thế. Chỉ có lợi nhỏ ở chỗ giữ chính bền, vì (thế âm) đang dần dần lớn lên. Cái nghĩa đúng thời của Độn lớn thay!
- **thoan-34-0** (`viet`) — thuật ngữ: 利貞
  - Hán: 大壯，大者壯也。剛以動，故壯。大壯利貞；大者正也。正大而天地之情可見矣！
  - Cũ: Đại Tráng là cái lớn thì mạnh. Vì cương mà động, nên mạnh. Đại Tráng lợi giữ chính bền, là để cái lớn được ngay chính. Ngay chính mà rộng lớn, thì tình thực của trời đất thấy rõ!
  - Mới: Đại Tráng là cái lớn thì mạnh. Vì cương mà động, nên mạnh. Đại Tráng lợi ở chỗ giữ chính bền, là để cái lớn được ngay chính. Ngay chính mà rộng lớn, thì tình thực của trời đất thấy rõ!
- **thoan-36-0** (`viet`) — thuật ngữ: 利艱貞
  - Hán: 明入地中，明夷。內文明而外柔順，以蒙大難，文王以之。利艱貞，晦其明也，內難而能正其志，箕子以之。
  - Cũ: Ánh sáng lặn vào trong đất, ấy là Minh Di. Trong văn minh mà ngoài nhu thuận, mà gánh lấy đại nạn, vua Văn đã ở theo đạo này. Lợi giữ chính bền trong gian khó, là che khuất ánh sáng của mình; ở trong nạn mà vẫn giữ chí cho ngay chính, Cơ Tử đã ở theo đạo này.
  - Mới: Ánh sáng lặn vào trong đất, ấy là Minh Di. Trong văn minh mà ngoài nhu thuận, mà gánh lấy đại nạn, vua Văn đã ở theo đạo này. Lợi ở chỗ giữ chính bền trong gian khó, là che khuất ánh sáng của mình; ở trong nạn mà vẫn giữ chí cho ngay chính, Cơ Tử đã ở theo đạo này.

### `thap-duc-2.json` (16 dòng)

- **thoan-41-0** (`viet`) — thuật ngữ: 利有攸往
  - Hán: 損，損下益上，其道上行。損而有孚，元吉，无咎，可貞，利有攸往。曷之用？二簋可用享；二簋應有時。損剛益柔有時，損益盈虛，與時偕行。
  - Cũ: Tổn là bớt ở dưới để thêm cho trên, đạo của nó đi lên. Bớt đi mà có lòng tin thì đại cát, không có lỗi lầm, giữ được chính bền, lợi có chỗ đi đến. Dùng gì để dâng lễ? “Hai đĩa (lễ mọn) cũng dùng để dâng cúng được”; “hai đĩa ấy cũng phải dùng đúng lúc (khi nên tiết giảm)”. Bớt cương để thêm nhu cũng có đúng lúc, bớt thêm đầy vơi, đều cùng đi với thời.
  - Mới: Tổn là bớt ở dưới để thêm cho trên, đạo của nó đi lên. Bớt đi mà có lòng tin thì đại cát, không có lỗi lầm, giữ được chính bền, lợi có chỗ đi. Dùng gì để dâng lễ? “Hai đĩa (lễ mọn) cũng dùng để dâng cúng được”; “hai đĩa ấy cũng phải dùng đúng lúc (khi nên tiết giảm)”. Bớt cương để thêm nhu cũng có đúng lúc, bớt thêm đầy vơi, đều cùng đi với thời.
- **thoan-42-0** (`viet`) — thuật ngữ: 利有攸往
  - Hán: 益，損上益下，民說无疆，自上下下，其道大光。利有攸往，中正有慶。利涉大川，木道乃行。益動而巽，日進无疆。天施地生，其益无方。凡益之道，與時偕行。
  - Cũ: Ích là bớt ở trên để thêm cho dưới, dân vui không giới hạn, mà từ bậc trên hạ mình xuống bậc dưới, thì đạo của nó lớn lao rực rỡ. “Lợi có chỗ đi đến” — nhờ giữ giữa ngay chính nên có điềm mừng. “Lợi vượt sông lớn” — nhờ đạo gỗ (cưỡi gỗ nổi, tức thuyền) mới đi được. Ích là động mà thuận theo, ngày nào cũng tiến không giới hạn. Trời ban xuống, đất sinh ra, sự ích của nó không phân biệt nơi đâu. Hễ là đạo của Ích thì cùng đi với thời.
  - Mới: Ích là bớt ở trên để thêm cho dưới, dân vui không giới hạn, mà từ bậc trên hạ mình xuống bậc dưới, thì đạo của nó lớn lao rực rỡ. “Lợi có chỗ đi” — nhờ giữ giữa ngay chính nên có điềm mừng. “Lợi vượt sông lớn” — nhờ đạo gỗ (cưỡi gỗ nổi, tức thuyền) mới đi được. Ích là động mà thuận theo, ngày nào cũng tiến không giới hạn. Trời ban xuống, đất sinh ra, sự ích của nó không phân biệt nơi đâu. Hễ là đạo của Ích thì cùng đi với thời.
- **thoan-43-0** (`viet`) — thuật ngữ: 利有攸往
  - Hán: 夬，決也，剛決柔也。健而說，決而和，揚于王庭，柔乘五剛也。孚號有厲，其危乃光也。告自邑，不利即戎，所尚乃窮也。利有攸往，剛長乃終也。
  - Cũ: Quải là quyết đoán, là hào cương quyết liệt đối với hào nhu. Kiên kiện mà vui vẻ, quyết đoán mà hòa hợp, “tuyên dương nơi triều đình vua” — là vì hào nhu cưỡi lên năm hào cương. “Có lòng tin mà hô kêu, tuy có nguy” — chính chỗ nguy mới làm cho lẽ phải sáng rõ. “Báo cho trong ấp mình, bất lợi vội dùng đến vũ lực” — vì lối mình còn chuộng chính là đường cùng. “Lợi có chỗ đi đến” — cương càng thêm trưởng thì đạo Quải mới trọn.
  - Mới: Quải là quyết đoán, là hào cương quyết liệt đối với hào nhu. Kiên kiện mà vui vẻ, quyết đoán mà hòa hợp, “tuyên dương nơi triều đình vua” — là vì hào nhu cưỡi lên năm hào cương. “Có lòng tin mà hô kêu, tuy có nguy” — chính chỗ nguy mới làm cho lẽ phải sáng rõ. “Báo cho trong ấp mình, bất lợi vội dùng đến vũ lực” — vì lối mình còn chuộng chính là đường cùng. “Lợi có chỗ đi” — cương càng thêm trưởng thì đạo Quải mới trọn.
- **thoan-44-0** (`viet`) — thuật ngữ: 勿用取女
  - Hán: 姤，遇也，柔遇剛也。勿用取女，不可與長也。天地相遇，品物咸章也。剛遇中正，天下大行也。姤之時義大矣哉！
  - Cũ: Cấu là gặp, là hào nhu gặp (năm) hào cương. “Chớ nên lấy người con gái ấy” — vì không thể cùng nó cho lâu dài được. Trời đất gặp nhau thì muôn loài vật đều hiển hiện. Hào cương gặp được chỗ giữa ngay chính, thì (đạo ấy) được thi hành rộng khắp thiên hạ. Ý nghĩa đúng thời của Cấu lớn thay!
  - Mới: Cấu là gặp, là hào nhu gặp (năm) hào cương. “Chớ cưới người con gái ấy” — vì không thể cùng nó cho lâu dài được. Trời đất gặp nhau thì muôn loài vật đều hiển hiện. Hào cương gặp được chỗ giữa ngay chính, thì (đạo ấy) được thi hành rộng khắp thiên hạ. Ý nghĩa đúng thời của Cấu lớn thay!
- **thoan-45-0** (`viet`) — thuật ngữ: 利有攸往 + 王假有廟
  - Hán: 萃，聚也；順以說，剛中而應，故聚也。王假有廟，致孝享也。利見大人亨，聚以正也。用大牲吉，利有攸往，順天命也。觀其所聚，而天地萬物之情可見矣。
  - Cũ: Tụy là tụ họp; thuận theo mà vui vẻ, cương giữ giữa mà có ứng, cho nên mới tụ họp. “Vua đến nơi miếu” — là để trọn đạo hiếu trong lễ dâng cúng. “Lợi gặp đại nhân, hanh thông” — vì tụ họp bằng đạo ngay chính. “Dùng con vật tế lớn thì cát, lợi có chỗ đi đến” — là thuận theo mệnh trời. Nhìn vào cái mà người ta tụ họp, thì tình thực của trời đất và muôn vật có thể thấy được.
  - Mới: Tụy là tụ họp; thuận theo mà vui vẻ, cương giữ giữa mà có ứng, cho nên mới tụ họp. “Vua đến miếu thờ” — là để trọn đạo hiếu trong lễ dâng cúng. “Lợi gặp đại nhân, hanh thông” — vì tụ họp bằng đạo ngay chính. “Dùng con vật tế lớn thì cát, lợi có chỗ đi” — là thuận theo mệnh trời. Nhìn vào cái mà người ta tụ họp, thì tình thực của trời đất và muôn vật có thể thấy được.
- **thoan-49-0** (`viet`) — thuật ngữ: 悔亡
  - Hán: 革，水火相息，二女同居，其志不相得，曰革。已日乃孚；革而信也。文明以說，大亨以正，革而當，其悔乃亡。天地革而四時成，湯武革命，順乎天而應乎人，革之時義大矣哉！
  - Cũ: Cách là nước với lửa dập tắt lẫn nhau, hai người con gái ở cùng nhau mà chí hướng không hợp, nên gọi là Cách. “Qua ngày đã định (thời đã chín) mới có lòng tin”; là đổi thay mà người ta tin. Văn minh mà vui vẻ, đại hanh thông nhờ ngay chính, đổi thay mà hợp lẽ thì hối tiếc tan mất. Trời đất đổi thay mà bốn mùa thành, Thang, Võ đổi mệnh trời (cách mệnh), thuận với trời mà ứng với người — ý nghĩa đúng thời của Cách lớn thay!
  - Mới: Cách là nước với lửa dập tắt lẫn nhau, hai người con gái ở cùng nhau mà chí hướng không hợp, nên gọi là Cách. “Qua ngày đã định (thời đã chín) mới có lòng tin”; là đổi thay mà người ta tin. Văn minh mà vui vẻ, đại hanh thông nhờ ngay chính, đổi thay mà hợp lẽ thì hối tiếc tan. Trời đất đổi thay mà bốn mùa thành, Thang, Võ đổi mệnh trời (cách mệnh), thuận với trời mà ứng với người — ý nghĩa đúng thời của Cách lớn thay!
- **thoan-54-0** (`viet`) — thuật ngữ: 无攸利 + 位不當也
  - Hán: 歸妹，天地之大義也。天地不交，而萬物不興，歸妹人之終始也。說以動，所歸妹也。征凶，位不當也。无攸利，柔乘剛也。
  - Cũ: Quy Muội là đại nghĩa của trời đất. Trời đất không giao hòa thì muôn vật không sinh sôi, Quy Muội là chỗ tận và chỗ khởi của đời người. Vui vẻ mà cử động — đó là (nguyên nhân đưa đến) Quy Muội. “Tiến lên thì hung” — vì vị trí không đúng. “Không có lợi gì” — vì hào nhu cưỡi lên hào cương.
  - Mới: Quy Muội là đại nghĩa của trời đất. Trời đất không giao hòa thì muôn vật không sinh sôi, Quy Muội là chỗ tận và chỗ khởi của đời người. Vui vẻ mà cử động — đó là (nguyên nhân đưa đến) Quy Muội. “Tiến lên thì hung” — vì vị trí không phù hợp. “Chẳng có lợi gì” — vì hào nhu cưỡi lên hào cương.
- **thoan-55-0** (`viet`) — thuật ngữ: 王假之
  - Hán: 豐，大也。明以動，故豐。王假之，尚大也。勿憂宜日中，宜照天下也。日中則昃，月盈則食，天地盈虛，與時消息，而況于人乎？況于鬼神乎？
  - Cũ: Phong là to lớn. Sáng suốt mà hành động, nên mới to lớn. “Vua đạt tới (cảnh ấy)” — vì vua tôn sùng cái lớn. “Đừng lo, hợp lúc mặt trời đứng giữa trời” — là hợp để rọi sáng thiên hạ. Mặt trời đến giữa trời thì xế tây, trăng đầy thì khuyết, trời đất đầy lên vơi đi, cùng với thời mà tiêu sinh — huống chi là người? Huống chi là quỷ thần?
  - Mới: Phong là to lớn. Sáng suốt mà hành động, nên mới to lớn. “Vua đạt đến (cảnh ấy)” — vì vua tôn sùng cái lớn. “Đừng lo, hợp lúc mặt trời đứng giữa trời” — là hợp để rọi sáng thiên hạ. Mặt trời đến giữa trời thì xế tây, trăng đầy thì khuyết, trời đất đầy lên vơi đi, cùng với thời mà tiêu sinh — huống chi là người? Huống chi là quỷ thần?
- **thoan-57-0** (`viet`) — thuật ngữ: 利有攸往
  - Hán: 重巽以申命，剛巽乎中正而志行。柔皆順乎剛，是以小亨，利有攸往，利見大人。
  - Cũ: Tốn chồng Tốn (hai quái Tốn) để truyền đạt mệnh lệnh, hào cương thuận theo chỗ giữa ngay chính thì chí hướng được thi hành. Hào nhu đều thuận theo hào cương, cho nên “nhỏ hanh thông, lợi có chỗ đi đến, lợi gặp đại nhân”.
  - Mới: Tốn chồng Tốn (hai quái Tốn) để truyền đạt mệnh lệnh, hào cương thuận theo chỗ giữa ngay chính thì chí hướng được thi hành. Hào nhu đều thuận theo hào cương, cho nên “nhỏ hanh thông, lợi có chỗ đi, lợi gặp đại nhân”.
- **thoan-58-0** (`viet`) — thuật ngữ: 利貞
  - Hán: 兌，說也。剛中而柔外，說以利貞，是以順乎天，而應乎人。說以先民，民忘其勞；說以犯難，民忘其死；說之大，民勸矣哉！
  - Cũ: Đoài là vui vẻ. Cương giữ giữa mà nhu ở ngoài, vui vẻ mà lợi chính bền, nhờ vậy thuận với trời mà ứng với người. Lấy niềm vui mà đi trước dẫn dắt dân, dân quên cả nhọc nhằn; lấy niềm vui mà đưa dân vào chỗ gian nan, dân quên cả cái chết; cái lớn của niềm vui — nó khiến dân hăng hái thay!
  - Mới: Đoài là vui vẻ. Cương giữ giữa mà nhu ở ngoài, vui vẻ mà lợi ở chỗ giữ chính bền, nhờ vậy thuận với trời mà ứng với người. Lấy niềm vui mà đi trước dẫn dắt dân, dân quên cả nhọc nhằn; lấy niềm vui mà đưa dân vào chỗ gian nan, dân quên cả cái chết; cái lớn của niềm vui — nó khiến dân hăng hái thay!
- **thoan-59-0** (`viet`) — thuật ngữ: 王假有廟
  - Hán: 渙，亨。剛來而不窮，柔得位乎外而上同。王假有廟，王乃在中也。利涉大川，乘木有功也。
  - Cũ: Hoán hanh thông. Hào cương đến mà không cùng đường, hào nhu được đúng vị ở quái ngoài mà cùng hợp với bậc trên. “Vua đến nơi miếu” — là vì vua ở ngay giữa (trong thế hiểm nạn đã tan, lòng người hướng về vua). “Lợi vượt sông lớn” — vì cưỡi gỗ (thuyền) nên có công.
  - Mới: Hoán hanh thông. Hào cương đến mà không cùng đường, hào nhu được đúng vị ở quái ngoài mà cùng hợp với bậc trên. “Vua đến miếu thờ” — là vì vua ở ngay giữa (trong thế hiểm nạn đã tan, lòng người hướng về vua). “Lợi vượt sông lớn” — vì cưỡi gỗ (thuyền) nên có công.
- **thoan-60-0** (`viet`) — thuật ngữ: 不可貞
  - Hán: 節，亨，剛柔分，而剛得中。苦節不可貞，其道窮也。說以行險，當位以節，中正以通。天地節而四時成，節以制度，不傷財，不害民。
  - Cũ: Tiết hanh thông, cương nhu phân minh, mà cương giữ được giữa. “Tiết chế quá mức thành khổ thì không thể giữ bền” — vì đạo đã cùng đường. Vui vẻ mà đi vào chỗ hiểm, đúng vị mà tiết chế, giữ giữa ngay chính để thông suốt. Trời đất giữ tiết độ mà bốn mùa thành, lấy chế độ phép tắc mà tiết chế, thì không hao tổn của cải, không làm hại dân.
  - Mới: Tiết hanh thông, cương nhu phân minh, mà cương giữ được giữa. “Tiết chế quá mức thành khổ thì không thể giữ chính bền” — vì đạo đã cùng đường. Vui vẻ mà đi vào chỗ hiểm, đúng vị mà tiết chế, giữ giữa ngay chính để thông suốt. Trời đất giữ tiết độ mà bốn mùa thành, lấy chế độ phép tắc mà tiết chế, thì không hao tổn của cải, không làm hại dân.
- **thoan-61-0** (`viet`) — thuật ngữ: 利貞
  - Hán: 中孚，柔在內而剛得中。說而巽，孚，乃化邦也。豚魚吉，信及豚魚也。利涉大川，乘木舟虛也。中孚以利貞，乃應乎天也。
  - Cũ: Trung Phu là hào nhu ở trong mà hào cương giữ được giữa. Vui vẻ mà thuận theo, có lòng tin, thì mới giáo hóa được quốc gia. “Heo cá thì cát” — là vì lòng tín lan tới cả heo và cá (những loài mờ tối nhất). “Lợi vượt sông lớn” — là như cưỡi gỗ (thuyền) mà thuyền rỗng, nhẹ. Trung Phu mà lợi giữ chính bền — là ứng với trời.
  - Mới: Trung Phu là hào nhu ở trong mà hào cương giữ được giữa. Vui vẻ mà thuận theo, có lòng tin, thì mới giáo hóa được quốc gia. “Heo cá thì cát” — là vì lòng tín lan tới cả heo và cá (những loài mờ tối nhất). “Lợi vượt sông lớn” — là như cưỡi gỗ (thuyền) mà thuyền rỗng, nhẹ. Trung Phu mà lợi ở chỗ giữ chính bền — là ứng với trời.
- **thoan-62-0** (`viet`) — thuật ngữ: 利貞
  - Hán: 小過，小者過而亨也。過以利貞，與時行也。柔得中，是以小事吉也。剛失位而不中，是以不可大事也。有飛鳥之象焉，有飛鳥遺之音，不宜上宜下，大吉；上逆而下順也。
  - Cũ: Tiểu Quá là cái nhỏ vượt (quá mức) mà hanh thông. Vượt mà vẫn lợi chính bền — là cùng đi với thời. Hào nhu giữ được giữa, nên “việc nhỏ thì cát”. Hào cương mất vị trí mà không giữ giữa, nên “không thể làm việc lớn”. Ở đây có tượng chim bay: “chim bay để lại tiếng kêu, không hợp bay lên mà hợp bay xuống — đại cát”; vì bay lên là nghịch, bay xuống là thuận.
  - Mới: Tiểu Quá là cái nhỏ vượt (quá mức) mà hanh thông. Vượt mà vẫn lợi ở chỗ giữ chính bền — là cùng đi với thời. Hào nhu giữ được giữa, nên “việc nhỏ thì cát”. Hào cương mất vị trí mà không giữ giữa, nên “không thể làm việc lớn”. Ở đây có tượng chim bay: “chim bay để lại tiếng kêu, không hợp bay lên mà hợp bay xuống — đại cát”; vì bay lên là nghịch, bay xuống là thuận.
- **thoan-63-0** (`viet`) — thuật ngữ: 利貞
  - Hán: 既濟，亨，小者亨也。利貞，剛柔正而位當也。初吉，柔得中也。終止則亂，其道窮也。
  - Cũ: Ký Tế hanh thông, là (đến) cái nhỏ cũng hanh thông. “Lợi chính bền” — vì cương nhu đều ngay chính mà vị trí đều đúng. “Đầu thì cát” — vì hào nhu giữ được giữa. “Cuối cùng mà dừng lại thì loạn” — vì đạo đã cùng đường.
  - Mới: Ký Tế hanh thông, là (đến) cái nhỏ cũng hanh thông. “Lợi ở chỗ giữ chính bền” — vì cương nhu đều ngay chính mà vị trí đều đúng. “Đầu thì cát” — vì hào nhu giữ được giữa. “Cuối cùng mà dừng lại thì loạn” — vì đạo đã cùng đường.
- **thoan-64-0** (`viet`) — thuật ngữ: 无攸利
  - Hán: 未濟，亨；柔得中也。小狐汔濟，未出中也。濡其尾，无攸利；不續終也。雖不當位，剛柔應也。
  - Cũ: “Vị Tế hanh thông”; vì hào nhu giữ được giữa. “Cáo nhỏ gần qua sông” — là chưa ra khỏi giữa dòng nước. “Ướt đuôi, không có lợi gì”; là không tiếp tục được đến cuối. Tuy các hào không đúng vị trí, nhưng cương nhu vẫn ứng với nhau.
  - Mới: “Vị Tế hanh thông”; vì hào nhu giữ được giữa. “Cáo nhỏ gần qua sông” — là chưa ra khỏi giữa dòng nước. “Ướt đuôi, chẳng có lợi gì”; là không tiếp tục được đến cuối. Tuy các hào không đúng vị trí, nhưng cương nhu vẫn ứng với nhau.

### `thap-duc-3.json` (1 dòng)

- **vanngon-1-0** (`viet`) — thuật ngữ: 亨 + 亨
  - Hán: 元者，善之長也。亨者，嘉之會也。利者，義之和也。貞者，事之幹也。君子體仁足以長人，嘉會足以合禮，利物足以和義，貞固足以幹事。君子行此四德者，故曰：「乾，元、亨、利、貞。」
  - Cũ: Nguyên là điều thiện đứng đầu. Hằng là chỗ hội tụ của điều tốt đẹp. Lợi là sự hòa hợp của nghĩa. Chính là gốc rễ của mọi việc. Quân tử lấy nhân làm thể thì đủ để đứng đầu người khác, hội tụ điều tốt đẹp thì đủ để hợp với lễ, lợi cho muôn vật thì đủ để hòa hợp với nghĩa, giữ chính bền thì đủ để làm gốc rễ cho mọi việc. Quân tử hành bốn đức này, nên mới nói: "Càn: Nguyên, Hằng, Lợi, Chính" (khởi đầu lớn, hanh thông, thuận lợi, chính bền).
  - Mới: Nguyên là điều thiện đứng đầu. Hanh là chỗ hội tụ của điều tốt đẹp. Lợi là sự hòa hợp của nghĩa. Chính là gốc rễ của mọi việc. Quân tử lấy nhân làm thể thì đủ để đứng đầu người khác, hội tụ điều tốt đẹp thì đủ để hợp với lễ, lợi cho muôn vật thì đủ để hòa hợp với nghĩa, giữ chính bền thì đủ để làm gốc rễ cho mọi việc. Quân tử hành bốn đức này, nên mới nói: "Càn: Nguyên, Hanh, Lợi, Chính" (khởi đầu lớn, hanh thông, thuận lợi, chính bền).

### `thap-duc-4.json` (2 dòng)

- **truyen-heTuThuong-1-0** (`viet`) — thuật ngữ: 悔吝
  - Hán: 聖人設卦觀象，繫辭焉而明吉凶；剛柔相推而生變化。是故吉凶者，失得之象也。悔吝者，憂虞之象也。變化者，進退之象也。剛柔者，晝夜之象也。六爻之動，三極之道也。是故君子所居而安者，易之序也。所樂而玩者，爻之辭也。是故君子居則觀其象而玩其辭，動則觀其變而玩其占；是以自天祐之，吉无不利。
  - Cũ: Thánh nhân đặt ra các quẻ để quan sát tượng, gắn lời (hệ từ) vào đó mà làm rõ cát hung; cương với nhu đẩy chuyển lẫn nhau mà sinh ra biến hóa. Vì thế, cát hung là tượng của được mất. Hối tiếc và hẹp hòi là tượng của lo âu nghi ngại. Biến hóa là tượng của tiến lui. Cương nhu là tượng của ngày đêm. Sự động của sáu hào là đạo của ba cực (trời, đất, người). Vì thế, chỗ quân tử ở mà được yên là thứ tự vị trí của Dịch. Điều quân tử lấy làm vui mà nghiền ngẫm là lời của hào. Vì thế, quân tử khi ở yên thì quan sát tượng mà nghiền ngẫm lời, khi hành động thì quan sát sự biến mà nghiền ngẫm điềm chiêm; nhờ vậy mà "trời phù trợ — cát, không gì bất lợi".
  - Mới: Thánh nhân đặt ra các quẻ để quan sát tượng, gắn lời (hệ từ) vào đó mà làm rõ cát hung; cương với nhu đẩy chuyển lẫn nhau mà sinh ra biến hóa. Vì thế, cát hung là tượng của được mất. Hối tiếc và lúng túng là tượng của lo âu nghi ngại. Biến hóa là tượng của tiến lui. Cương nhu là tượng của ngày đêm. Sự động của sáu hào là đạo của ba cực (trời, đất, người). Vì thế, chỗ quân tử ở mà được yên là thứ tự vị trí của Dịch. Điều quân tử lấy làm vui mà nghiền ngẫm là lời của hào. Vì thế, quân tử khi ở yên thì quan sát tượng mà nghiền ngẫm lời, khi hành động thì quan sát sự biến mà nghiền ngẫm điềm chiêm; nhờ vậy mà "trời phù trợ — cát, không gì bất lợi".
- **truyen-heTuThuong-2-0** (`viet`) — thuật ngữ: 无咎 + 悔吝 + 悔吝
  - Hán: 彖者，言乎象者也。爻者，言乎變者也。吉凶者，言乎其失得也。悔吝者，言乎其小疵也。无咎者，善補過也。是故列貴賤者存乎位，齊小大者存乎卦，辯吉凶者存乎辭，憂悔吝者存乎介，震无咎者存乎悔。是故卦有小大，辭有險易，辭也者，各指其所之。
  - Cũ: Thoán là lời nói về cái tượng của quẻ. Hào là lời nói về cái biến. Cát hung là lời nói về được mất. Hối tiếc và hẹp hòi là lời nói về tì vết nhỏ. Không có lỗi lầm là biết bù đắp cái sai cho tốt. Vì thế, sự bày ra quý tiện nằm ở vị trí, sự phân định nhỏ lớn nằm ở quẻ, sự biện rõ cát hung nằm ở lời, sự lo trước hối tiếc hẹp hòi nằm ở điểm manh nha, sự động mà không lỗi nằm ở chỗ biết hối cải. Vì thế, quẻ có nhỏ có lớn, lời có hiểm trở có dễ dàng; lời nói, mỗi câu chỉ rõ nơi mình sẽ đi tới.
  - Mới: Thoán là lời nói về cái tượng của quẻ. Hào là lời nói về cái biến. Cát hung là lời nói về được mất. Hối tiếc và lúng túng là lời nói về tì vết nhỏ. Không có lỗi lầm là biết bù đắp cái sai cho tốt. Vì thế, sự bày ra quý tiện nằm ở vị trí, sự phân định nhỏ lớn nằm ở quẻ, sự biện rõ cát hung nằm ở lời, sự lo trước hối tiếc lúng túng nằm ở điểm manh nha, sự động mà không có lỗi lầm nằm ở chỗ biết hối cải. Vì thế, quẻ có nhỏ có lớn, lời có hiểm trở có dễ dàng; lời nói, mỗi câu chỉ rõ nơi mình sẽ đi tới.

### `tieu-tuong-1.json` (8 dòng)

- **tiểu tượng 1 九四** (`tieuTuongViet`) — thuật ngữ: 无咎
  - Hán: 或躍在淵，進无咎也。
  - Cũ: Phóng lên vực — tiến không lỗi.
  - Mới: Phóng lên vực — tiến thì không có lỗi lầm.
- **tiểu tượng 1 上九** (`tieuTuongViet`) — thuật ngữ: 有悔 — *thiếu dịch 有悔*
  - Hán: 亢龍有悔，盈不可久也。
  - Cũ: Bay quá đỉnh — đầy tràn không giữ lâu được.
  - Mới: Bay quá đỉnh, có hối tiếc — đầy tràn không giữ lâu được.
- **tiểu tượng 2 六三** (`tieuTuongViet`) — thuật ngữ: 貞 — *thiếu dịch 可貞*
  - Hán: 含章可貞，以時發也。或從王事，知光大也。
  - Cũ: Giữ đẹp ẩn — phát đúng thời; làm việc vương triều — trí tỏa rộng.
  - Mới: Giữ đẹp ẩn, có thể giữ chính bền — phát đúng thời; làm việc vương triều — trí tỏa rộng.
- **tiểu tượng 2 六四** (`tieuTuongViet`) — thuật ngữ: 无咎 — *thiếu dịch 无咎*
  - Hán: 括囊无咎，慎不害也。
  - Cũ: Buộc chặt bao — cẩn thận khỏi hại.
  - Mới: Buộc chặt bao — không có lỗi lầm, là vì cẩn thận nên khỏi hại.
- **tiểu tượng 7 六四** (`tieuTuongViet`) — thuật ngữ: 无咎
  - Hán: 左次无咎，未失常也。
  - Cũ: Quân lui về cánh trái để trú — không lỗi, vì chưa rời phép thường của dùng binh.
  - Mới: Quân lui về cánh trái để trú — không có lỗi lầm, vì chưa rời phép thường của dùng binh.
- **tiểu tượng 7 六五** (`tieuTuongViet`) — thuật ngữ: 中行
  - Hán: 長子帥師，以中行也。弟子輿尸，使不當也。
  - Cũ: Con trưởng thống lĩnh quân — là vì hành động hợp đạo giữa. Con thứ chở xác về — là vì sai phó không đúng người.
  - Mới: Con trưởng thống lĩnh quân — là vì giữ giữa mà hành. Con thứ chở xác về — là vì sai phó không đúng người.
- **tiểu tượng 10 六三** (`tieuTuongViet`) — thuật ngữ: 位不當也
  - Hán: 眇能視，不足以有明也。跛能履，不足以與行也。咥人之凶，位不當也。武人為于大君，志剛也。
  - Cũ: Mù một mắt mà cho là thấy — chẳng đủ gọi là sáng. Què mà cho là đi được — chẳng đủ để cùng người tiến bước. Bị hổ cắn mà hung — là vì vị trí không thích hợp. Kẻ võ biền mà làm việc của đại quân — là vì chí khí cương cường.
  - Mới: Mù một mắt mà cho là thấy — chẳng đủ gọi là sáng. Què mà cho là đi được — chẳng đủ để cùng người tiến bước. Bị hổ cắn mà hung — là vì vị trí không phù hợp. Kẻ võ biền mà làm việc của đại quân — là vì chí khí cương cường.
- **tiểu tượng 10 九五** (`tieuTuongViet`) — thuật ngữ: 貞厲
  - Hán: 夬履貞厲，位正當也。
  - Cũ: Bước đi quá quyết liệt, chính bền trong nguy — chính vì ngồi ở ngôi vị chính đáng (bậc tôn mà cương quá thì nguy).
  - Mới: Bước đi quá quyết liệt, giữ chính bền trong nguy — chính vì ngồi ở ngôi vị chính đáng (bậc tôn mà cương quá thì nguy).

### `tieu-tuong-2.json` (7 dòng)

- **tiểu tượng 13 六二** (`tieuTuongViet`) — thuật ngữ: 吝
  - Hán: 同人于宗，吝道也。
  - Cũ: Kết người đồng chí chỉ trong dòng họ — đó là đạo hẹp hòi, lúng túng.
  - Mới: Kết người đồng chí chỉ trong dòng họ — đó là đạo lúng túng.
- **tiểu tượng 14 九四** (`tieuTuongViet`) — thuật ngữ: 无咎
  - Hán: 匪其彭，无咎；明辨晰也。
  - Cũ: Không khoe — không lỗi; phân biệt sáng suốt.
  - Mới: Không khoe — không có lỗi lầm; phân biệt sáng suốt.
- **tiểu tượng 15 六四** (`tieuTuongViet`) — thuật ngữ: 无不利
  - Hán: 无不利撝謙；不違則也。
  - Cũ: Chẳng gì bất lợi — khiêm nhường phát ra khắp nơi; là vì không trái chuẩn tắc.
  - Mới: Không gì bất lợi — khiêm nhường phát ra khắp nơi; là vì không trái chuẩn tắc.
- **tiểu tượng 19 九二** (`tieuTuongViet`) — thuật ngữ: 无不利
  - Hán: 咸臨，吉无不利；未順命也。
  - Cũ: Cảm hóa mà cai trị — cát, chẳng gì bất lợi; là vì không một mực thuận theo mệnh lệnh (bề trên), vẫn giữ được đức cương của mình.
  - Mới: Cảm hóa mà cai trị — cát, không gì bất lợi; là vì không một mực thuận theo mệnh lệnh (bề trên), vẫn giữ được đức cương của mình.
- **tiểu tượng 21 九四** (`tieuTuongViet`) — thuật ngữ: 利艱貞
  - Hán: 利艱貞吉，未光也。
  - Cũ: Lợi giữ chính bền trong gian khó thì cát — là vì (công việc) chưa được sáng rộng, còn nhiều trở ngại.
  - Mới: Lợi ở chỗ giữ chính bền trong gian khó thì cát — là vì (công việc) chưa được sáng rộng, còn nhiều trở ngại.
- **tiểu tượng 21 六五** (`tieuTuongViet`) — thuật ngữ: 貞厲
  - Hán: 貞厲无咎，得當也。
  - Cũ: Chính bền dù nguy mà không có lỗi lầm — là vì được đúng vị (xứng đáng).
  - Mới: Giữ chính bền dù nguy mà không có lỗi lầm — là vì được đúng vị (xứng đáng).
- **tiểu tượng 22 六五** (`tieuTuongViet`) — thuật ngữ: 有喜
  - Hán: 六五之吉，有喜也。
  - Cũ: Lục ngũ được cát — là có điềm mừng.
  - Mới: Lục ngũ được cát — là có niềm vui.

### `tieu-tuong-3.json` (6 dòng)

- **tiểu tượng 24 六四** (`tieuTuongViet`) — thuật ngữ: 中行
  - Hán: 中行獨復，以從道也。
  - Cũ: Đi giữa đường mà một mình quay về — là để theo đúng đạo.
  - Mới: Giữ giữa mà hành, một mình quay về — là để theo đúng đạo.
- **tiểu tượng 26 九三** (`tieuTuongViet`) — thuật ngữ: 利有攸往
  - Hán: 利有攸往，上合志也。
  - Cũ: Lợi việc đi xa — là vì hợp chí với bậc trên.
  - Mới: Lợi có chỗ đi — là vì hợp chí với bậc trên.
- **tiểu tượng 27 六三** (`tieuTuongViet`) — thuật ngữ: 勿用
  - Hán: 十年勿用，道大悖也。
  - Cũ: Mười năm không dùng — là vì trái đạo quá lớn.
  - Mới: Mười năm chớ dùng — là vì trái đạo quá lớn.
- **tiểu tượng 29 六四** (`tieuTuongViet`) — thuật ngữ: 剛柔
  - Hán: 樽酒簋貳，剛柔济也。
  - Cũ: Rượu một vò, cơm hai bát — là vì cứng gặp mà thân với mềm (kẻ dưới kết được với bậc trên).
  - Mới: Rượu một vò, cơm hai bát — là vì cương gặp mà thân với nhu (kẻ dưới kết được với bậc trên).
- **tiểu tượng 31 九四** (`tieuTuongViet`) — thuật ngữ: 貞
  - Hán: 貞吉悔亡，未感害也。憧憧往來，未光大也。
  - Cũ: Chính bền thì cát, hối tiếc tan — là vì cái cảm chưa gây hại (nên kịp giữ chính được). Lòng xao xuyến tới lui — là vì sự cảm thông chưa rộng lớn.
  - Mới: Chính bền thì cát, hối tiếc tan — là vì cái cảm chưa gây hại (nên kịp giữ chính bền được). Lòng xao xuyến tới lui — là vì sự cảm thông chưa rộng lớn.
- **tiểu tượng 33 上九** (`tieuTuongViet`) — thuật ngữ: 无不利
  - Hán: 肥遯，无不利；无所疑也。
  - Cũ: Lùi nhẹ nhàng đầy đủ, chẳng gì bất lợi — là vì lòng không còn do dự, vướng bận.
  - Mới: Lùi nhẹ nhàng đầy đủ, không gì bất lợi — là vì lòng không còn do dự, vướng bận.

### `tieu-tuong-4.json` (3 dòng)

- **tiểu tượng 35 九四** (`tieuTuongViet`) — thuật ngữ: 貞厲
  - Hán: 鼫鼠貞厲，位不當也。
  - Cũ: Tiến kiểu chuột chũi, dù chính bền cũng nguy — là vì vị trí không phù hợp (không có tài thực, lại chiếm chỗ cao).
  - Mới: Tiến kiểu chuột chũi, dù giữ chính bền cũng nguy — là vì vị trí không phù hợp (không có tài thực, lại chiếm chỗ cao).
- **tiểu tượng 41 九二** (`tieuTuongViet`) — thuật ngữ: 利貞
  - Hán: 九二利貞，中以為志也。
  - Cũ: Cửu nhị lợi giữ chính bền — là vì lấy đạo giữa làm chí hướng.
  - Mới: Cửu nhị lợi ở chỗ giữ chính bền — là vì lấy đạo giữa làm chí hướng.
- **tiểu tượng 43 九五** (`tieuTuongViet`) — thuật ngữ: 中行
  - Hán: 中行无咎，中未光也。
  - Cũ: Đi giữa đường thì không có lỗi lầm — là vì đạo giữ giữa chưa được sáng rộng (chưa trọn vẹn).
  - Mới: Giữ giữa mà hành thì không có lỗi lầm — là vì đạo giữ giữa chưa được sáng rộng (chưa trọn vẹn).

### `tieu-tuong-5.json` (9 dòng)

- **tiểu tượng 44 上九** (`tieuTuongViet`) — thuật ngữ: 吝
  - Hán: 姤其角，上窮吝也。
  - Cũ: Chỉ gặp nhau ở đầu sừng — là vì đã ở bậc trên cùng, cùng đường, nên hẹp hòi.
  - Mới: Chỉ gặp nhau ở đầu sừng — là vì đã ở bậc trên cùng, cùng đường, nên lúng túng.
- **tiểu tượng 46 九二** (`tieuTuongViet`) — thuật ngữ: 有喜
  - Hán: 九二之孚，有喜也。
  - Cũ: Sự chân thành của cửu nhị — là có điềm mừng (tiến lên được vua tin dùng, dâng lễ mỏng thần linh cũng hưởng).
  - Mới: Sự chân thành của cửu nhị — là có niềm vui (tiến lên được vua tin dùng, dâng lễ mỏng thần linh cũng hưởng).
- **tiểu tượng 47 上六** (`tieuTuongViet`) — thuật ngữ: 有悔
  - Hán: 困于葛藟，未當也。動悔，有悔，吉行也。
  - Cũ: Khốn vì dây leo quấn quít — là vì chỗ ở không đúng (khốn đến cùng mà lại cưỡi lên hào cương). Động đậy là hối, nhưng đã biết hối mà tiến — thì tiến là cát.
  - Mới: Khốn vì dây leo quấn quít — là vì chỗ ở không đúng (khốn đến cùng mà lại cưỡi lên hào cương). Động đậy là có hối tiếc, nhưng đã biết hối mà tiến — thì tiến là cát.
- **tiểu tượng 50 上九** (`tieuTuongViet`) — thuật ngữ: 鉉
  - Hán: 玉鉉在上，剛柔節也。
  - Cũ: Cây quẳng ngọc ở bậc trên — là vì cương và nhu vừa đúng tiết độ (cứng mà ôn hòa, không lên quá).
  - Mới: Thanh xách bằng ngọc ở bậc trên — là vì cương và nhu vừa đúng tiết độ (cứng mà ôn hòa, không lên quá).
- **tiểu tượng 52 初六** (`tieuTuongViet`) — thuật ngữ: 艮
  - Hán: 艮其趾，未失正也。
  - Cũ: Ghim ở ngón chân — là vì chưa sai lệch lẽ phải (biết dừng ngay từ bước đầu).
  - Mới: Dừng lại ở ngón chân — là vì chưa sai lệch lẽ phải (biết dừng ngay từ bước đầu).
- **tiểu tượng 52 九三** (`tieuTuongViet`) — thuật ngữ: 艮
  - Hán: 艮其限，危薰心也。
  - Cũ: Ghim ở hông — là nỗi nguy thiêu đốt cả tâm can.
  - Mới: Dừng lại ở eo — là nỗi nguy thiêu đốt cả tâm can.
- **tiểu tượng 52 六四** (`tieuTuongViet`) — thuật ngữ: 艮
  - Hán: 艮其身，止諸躬也。
  - Cũ: Ghim ở thân — là dừng lại ngay chính thân mình.
  - Mới: Dừng lại ở thân — là dừng lại ngay chính thân mình.
- **tiểu tượng 52 六五** (`tieuTuongViet`) — thuật ngữ: 艮
  - Hán: 艮其輔，以中正也。
  - Cũ: Ghim ở má — là nhờ giữ giữa mà ngay chính.
  - Mới: Dừng lại ở má — là nhờ giữ giữa mà ngay chính.
- **tiểu tượng 52 上九** (`tieuTuongViet`) — thuật ngữ: 艮 + 敦
  - Hán: 敦艮之吉，以厚終也。
  - Cũ: Ghim dày dặn mà được cát — là vì lấy đức dày dặn mà giữ đến tận cùng.
  - Mới: Dừng lại đôn hậu mà được cát — là vì lấy đức đôn hậu mà giữ đến tận cùng.

### `tieu-tuong-6.json` (7 dòng)

- **tiểu tượng 54 九二** (`tieuTuongViet`) — thuật ngữ: 利幽人之貞
  - Hán: 利幽人之貞，未變常也。
  - Cũ: Lợi giữ chính bền như kẻ ẩn dật — là vì (dù cảnh ngộ chẳng toàn vẹn) vẫn chưa đổi lẽ thường.
  - Mới: Lợi ở chỗ giữ chính bền như kẻ ẩn dật — là vì (dù cảnh ngộ chẳng toàn vẹn) vẫn chưa đổi lẽ thường.
- **tiểu tượng 57 初六** (`tieuTuongViet`) — thuật ngữ: 利武人之貞
  - Hán: 進退，志疑也。利武人之貞，志治也。
  - Cũ: Tiến lui chần chừ — là vì chí còn do dự. Lợi giữ chính bền của người võ — là để tâm chí được định, dứt khoát (hết do dự).
  - Mới: Tiến lui chần chừ — là vì chí còn do dự. Lợi ở chỗ giữ chính bền của người võ — là để tâm chí được định, dứt khoát (hết do dự).
- **tiểu tượng 57 九三** (`tieuTuongViet`) — thuật ngữ: 吝
  - Hán: 頻巽之吝，志窮也。
  - Cũ: Phải Tốn (thuận theo) mà cau có, lần này lần khác — nên hẹp hòi, là vì chí đã cùng đường, không còn lối nào khác.
  - Mới: Phải Tốn (thuận theo) mà cau có, lần này lần khác — nên lúng túng, là vì chí đã cùng đường, không còn lối nào khác.
- **tiểu tượng 59 九五** (`tieuTuongViet`) — thuật ngữ: 无咎
  - Hán: 王居无咎，正位也。
  - Cũ: Tan cả kho của vua (mà không lỗi) — là vì vua ngồi đúng ngôi chính (việc ấy chỉ vua mới làm được).
  - Mới: Tan cả kho của vua (mà không có lỗi lầm) — là vì vua ngồi đúng ngôi chính (việc ấy chỉ vua mới làm được).
- **tiểu tượng 60 上六** (`tieuTuongViet`) — thuật ngữ: 貞凶
  - Hán: 苦節貞凶，其道窮也。
  - Cũ: Tiết chế quá khổ, cứ giữ mãi thì hung — là vì đạo đã cùng đường.
  - Mới: Tiết chế quá khổ, cứ giữ chính bền thì hung — là vì đạo đã cùng đường.
- **tiểu tượng 63 初九** (`tieuTuongViet`) — thuật ngữ: 无咎
  - Hán: 曳其輪，義无咎也。
  - Cũ: Kéo bánh xe — nghĩa không lỗi.
  - Mới: Kéo bánh xe — xét về nghĩa thì không có lỗi lầm.
- **tiểu tượng 64 六三** (`tieuTuongViet`) — thuật ngữ: 征凶
  - Hán: 未濟征凶，位不當也。
  - Cũ: Chưa qua mà cứ tiến thì hung — là vì vị trí không phù hợp.
  - Mới: Chưa qua mà cứ tiến lên thì hung — là vì vị trí không phù hợp.

## Kết quả kiểm tra sau khi sửa (`python3 -I kiem_tra.py`)

- 21/21 file JSON hợp lệ; tổng 1144 mục, số mục mỗi file bất biến.
- 3804 trường không phải tiếng Việt bất biến (so từng trường với bản trước khi sửa); chỉ 164 trường tiếng Việt thay đổi, đúng như danh sách trên.
- Nguyên văn mỗi file (thụt lề, xuống dòng, dòng trống, newline cuối) chỉ khác đúng ở các chuỗi đã sửa (kiểm bằng cách thay ngược chuỗi mới → cũ rồi so byte-for-byte với bản gốc).
- Quy ước cát/hung: 263 dòng có 吉 đều chứa 'cát', 104 dòng có 凶 đều chứa 'hung' (từ đứng độc lập) — 100%; ngoại lệ duy nhất 吉人 'người lành' (Hệ Từ hạ, `truyen-heTuHa-8-2`, không đụng). Các chuỗi test khóa khác (quẻ 63 'Đầu cát, cuối cùng loạn'; 12 dòng sửa ngày 27/12/2026) còn nguyên.

Số dòng còn dùng cách dịch lệch chuẩn, theo từng thuật ngữ (trước → sau khi sửa):

| Thuật ngữ | Số dòng | Lệch trước | Còn lệch | Phụ (chấp nhận) | Nhiều nghĩa (giữ) |
|---|---|---|---|---|---|
| 吉 | 263 | 0 | 0 | 0 | 1 |
| 凶 | 104 | 0 | 0 | 0 | 0 |
| 元吉 | 26 | 0 | 0 | 0 | 0 |
| 大吉 | 9 | 0 | 0 | 0 | 0 |
| 終吉 | 11 | 6 | 0 | 0 | 0 |
| 初吉終亂 | 1 | 0 | 0 | 0 | 0 |
| 征凶 | 14 | 6 | 0 | 0 | 0 |
| 貞凶 | 9 | 7 | 0 | 0 | 0 |
| 貞厲 | 11 | 6 | 0 | 0 | 0 |
| 貞吝 | 4 | 1 | 0 | 0 | 0 |
| 利貞 (và 利X貞) | 35 | 14 | 0 | 1 | 1 |
| 貞 | 161 | 10 | 0 | 0 | 9 |
| 艱 | 9 | 2 | 0 | 0 | 0 |
| 元永貞 | 3 | 2 | 0 | 1 | 0 |
| 无咎 | 136 | 24 | 0 | 0 | 0 |
| 悔亡 | 24 | 9 | 0 | 0 | 0 |
| 有悔 | 12 | 5 | 0 | 1 | 0 |
| 无悔 | 7 | 2 | 0 | 0 | 0 |
| 悔吝 | 5 | 2 | 0 | 0 | 0 |
| 吝 | 30 | 7 | 0 | 0 | 1 |
| 厲 | 42 | 0 | 0 | 0 | 0 |
| 亨 | 83 | 0 | 0 | 0 | 6 |
| 元亨 | 12 | 2 | 0 | 0 | 1 |
| 大亨 | 6 | 4 | 0 | 0 | 1 |
| 利有攸往 | 20 | 10 | 0 | 0 | 0 |
| 不利有攸往 | 3 | 1 | 0 | 0 | 0 |
| 小利有攸往 | 2 | 1 | 0 | 0 | 0 |
| 勿用有攸往 | 2 | 1 | 0 | 0 | 0 |
| 有攸往 | 34 | 12 | 0 | 6 | 0 |
| 无攸利 | 12 | 6 | 0 | 0 | 0 |
| 利涉大川 | 18 | 0 | 0 | 0 | 0 |
| 利見大人 | 15 | 0 | 0 | 0 | 0 |
| 有孚 | 33 | 2 | 0 | 0 | 1 |
| 无不利 | 22 | 3 | 0 | 3 | 0 |
| 有喜 | 6 | 4 | 0 | 0 | 0 |
| 有慶 | 12 | 0 | 0 | 1 | 0 |
| 中行 | 9 | 6 | 0 | 2 | 0 |
| 王假有廟 | 4 | 2 | 0 | 0 | 0 |
| 王假之 | 2 | 1 | 0 | 0 | 0 |
| 王假有家 | 2 | 0 | 0 | 0 | 0 |
| 取女 | 6 | 2 | 0 | 0 | 0 |
| 婚媾 | 6 | 1 | 0 | 1 | 0 |
| 眚 | 8 | 1 | 0 | 1 | 0 |
| 艮 (động từ) | 12 | 9 | 0 | 2 | 1 |
| 敦 | 7 | 1 | 0 | 1 | 0 |
| 位不當也 | 17 | 2 | 0 | 0 | 0 |
| 象 | 19 | 1 | 0 | 0 | 0 |
| 剛柔 | 18 | 1 | 0 | 0 | 0 |
| 鉉 | 3 | 1 | 0 | 0 | 0 |
| 建侯 | 5 | 0 | 0 | 0 | 0 |
| 大人 | 28 | 0 | 0 | 0 | 0 |
| 小人 | 27 | 0 | 0 | 0 | 0 |
| 君子 | 113 | 0 | 0 | 0 | 0 |
| 吉凶 | 13 | 0 | 0 | 0 | 0 |
| 聖人 | 26 | 0 | 0 | 0 | 0 |
| 先王 | 7 | 0 | 0 | 0 | 0 |
| 神明 | 4 | 0 | 0 | 0 | 0 |
| 八卦 | 7 | 0 | 0 | 0 | 0 |
| 陰陽 | 5 | 0 | 0 | 0 | 0 |
| 鬼神 | 5 | 0 | 0 | 0 | 0 |
| 四時 | 9 | 0 | 0 | 0 | 0 |

Tổng số dòng lệch chuẩn: **177 → 0**.
