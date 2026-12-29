#!/usr/bin/env python3
"""Đợt 11 (W2) — cắt 6 chương LUẬN HẠN 卷三 của 《紫微斗數全書》 → data/tu-vi/luan-han-quan-3.json.

Sách (docs/tham-khao/raw/nguon-dot9/zh.wikisource.org/zi-wei-dou-shu-quan-shu-juan-3.wiki.txt,
revid 2268626, truy cập 28/12/2026 — nguồn đã lưu từ đợt 9): 6 chương đích, số dòng đã kiểm bằng sed:
  106 论大限十年祸福何如 · 109 论二限太岁吉凶 · 112 论行限分南北斗 · 117 论流年太岁吉凶星杀 ·
  130 论大小限星辰过十二宫遇十二支所忌诀 (đến 143) · 143 论立命行限宫歌 (đến 295).
Mỗi chương cắt NGUYÊN VĂN thành đoạn (nối dòng liền — style tu-vi-dot9-cat-con-lai.py): văn xuôi gom câu
đến ~400 chữ, mỗi câu thơ một đoạn (dòng thơ kèm chú của bản thảo giữ cả chú, bỏ thẻ <poem>). Mỗi đoạn có
dich THAM KHẢO của flash (吉→cát 凶→hung, nhúng sẵn trong DICH bên dưới) và tone suy MÁY từ chữ trong chính
đoạn (quy tắc ghi trong quyUoc của data).
Phần này chỉ để HIỂN THỊ THAM KHẢO trong khối lưu niên (module src/tu-vi/luan-han-quan-3.ts) — KHÔNG đánh giá.

Chạy:  python3 -I packages/engine/scripts/tu-vi-dot11-luan-han.py
"""
import hashlib
import json
import os
import re

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
F_RAW = os.path.join(GOC, 'docs', 'tham-khao', 'raw', 'nguon-dot9', 'zh.wikisource.org', 'zi-wei-dou-shu-quan-shu-juan-3.wiki.txt')
F_RA = os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'luan-han-quan-3.json')
REVID = '2268626'
PAGEID = '342318'
URL = 'https://zh.wikisource.org/wiki/紫微斗數全書/卷三'
RAW_KHOI = 'raw/nguon-dot9/zh.wikisource.org/zi-wei-dou-shu-quan-shu-juan-3.wiki.txt'
GIOI_HAN = 400  # chữ tối đa một đoạn (~)

# (tên chương nguyên văn, dòng TIÊU ĐỀ, dòng tiêu đề kế — body = tiêu đề+1 .. dòng nầy −1, slug trong id)
CAC_CHUONG = [
    ('论大限十年祸福何如', 106, 109, 'dai-han'),
    ('论二限太岁吉凶', 109, 112, 'nhi-han'),
    ('论行限分南北斗', 112, 117, 'nam-bac-dau'),
    ('论流年太岁吉凶星杀', 117, 120, 'luu-nien'),
    ('论大小限星辰过十二宫遇十二支所忌诀', 130, 143, 'nhi-cung-ky'),
    ('论立命行限宫歌', 143, 295, 'cung-ca'),
]

# bản dịch THAM KHẢO của flash — keyed đúng id đoạn; thiếu/lệch id thì assert chặn (không ghi data)
DICH = {
    # ── 论大限十年祸福何如 ──
    'lh_dai-han_001': 'Nếu cung và các sao giăng đều cát, miếu vượng đắc địa, không có Kình Dương, Đà La, Hỏa Tinh, Linh Tinh, Không Vong, Địa Kiếp, chủ mười năm yên ổn, người và của đều lành đủ. Nếu trong hạn có Kình Dương, Đà La, Hỏa Tinh, Linh Tinh, Không Vong, Địa Kiếp và sao Kỵ đồng hành thì thành bại chẳng nhất định. Nếu cung sao giăng ở đất hãm, gặp Kình Dương, Đà La, Hỏa Tinh, Linh Tinh, Không Vong, Địa Kiếp, sao Kỵ, lại thêm lưu niên ác sát hội tụ, cùng tiểu hạn tuần đến gặp ác sát hung, thì quan tai, tử vong lập tức thấy. Đại hạn sắp ra khỏi: nhiều sao cát thì không tai họa hối hận; ít sao cát thì nhiều tai họa, tổn người, phá của, bất lợi. Hạn hành đến các cung Dần, Thân, Tỵ, Hợi, Tý, Ngọ, gặp sao cát Tử Vi, Thiên Phủ, Thiên Đồng, Thái Dương, Thái Âm, Văn Xương, Văn Khúc, Lộc Tồn cùng sao chủ Lộc, chủ người của hưng vượng, có thêm con thêm người trong nhà. Hạn đi đến Thìn, Tuất, Sửu, Mùi, Mão, Dậu, gặp ác sát Liêm Trinh, Thiên Sứ, Kình Đà, Hỏa Linh, Không Kiếp, sao Kỵ, chủ mê sàng rượu chè sắc dục, nghèo túng, sống chết bất định. Gặp Tả Phụ, Hữu Bật, Văn Xương, Văn Khúc: quan lại thăng quan thêm chức, kẻ sĩ dân sinh con phát tài, đàn bà có chuyện vui, nhà sư đạo sĩ cũng lợi, thương nhân được lời. Nói chung đại hạn, tiểu hạn và Thái tuế: sợ đi vào đất bị Thiên Thương, Thiên Sứ kẹp; sợ đi vào đất Thiên Không, Địa Kiếp; sợ đi vào đất Kình Dương, Đà La, cùng chỗ Kình Đà xung chiếu; sợ lấn qua hạn hung, sợ gặp hạn hung, lại sợ Thiên Thương, Thiên Sứ, Kiếp Không, Kình Đà cùng nhau kẹp lấy hạn Thái tuế. Như Thiên Thương ở Tý, Thiên Sứ ở Dần, hạn Thái tuế ở cung Sửu, ấy là cùng kẹp. Kình Đà thủ Mệnh còn chẳng có ích gì, huống chi kẹp hạn; nếu thoát được thì phải xem sao trường thọ: Tử Vi, Thiên Đồng, Thiên Lương, Tham Lang tọa Mệnh thì có thể giải. Lại phải xem tháng gặp ác sát, ngày gặp ác sát, cộng hưởng cả năm thứ đại hạn, tiểu hạn, năm, tháng, ngày, giờ, tường xét cát hung mà suy đoán.',
    'lh_dai-han_002': 'Thái tuế hành đến Tấu Thư, Tướng Quân, Trực Phù, Thiên Sứ, Thiên Thương, Kình Đà, Hỏa Linh, Không Kiếp và sao Kỵ: gặp một hai vị, chủ người ly tán, của tan, điềm bệnh tật khóc lóc. Nếu hạn Thái tuế phạm nặng, tháng ngày gặp một hai vị ấy, lại gặp sao Kỵ hội hợp: quan lại bị giáng chức đày đi, người thường gặp tai vạ bất ngờ, đàn bà tổn thai, người bệnh tử vong. Nếu ác sát ở đất bất đắc địa thì như gió mưa dữ dội thoáng qua. Nếu hạn Thái tuế đến mà không có sao cát, Mệnh không có cứu giải, năm ấy khó qua, ắt phải chết.',
    # ── 论二限太岁吉凶 ──
    'lh_nhi-han_001': 'Phải tường xét: đại hạn một mình thủ thì cát hung ra sao, tiểu hạn một mình thủ thì cát hung ra sao, Thái tuế một mình thủ thì cát hung ra sao. Nếu hạn và Thái tuế đều hung thì hung. Lại xem đại hạn gặp tiểu hạn thì cát hung ra sao, đại hạn gặp Thái tuế thì cát hung ra sao, tiểu hạn gặp Thái tuế thì cát hung ra sao — họa phúc định ở chỗ ấy. Lại xem Thái tuế xung đại hạn, tiểu hạn, Thái tuế xung Kình Đà, Thất Sát, rồi sau mới đoán được cát hung.',
    # ── 论行限分南北斗 ──
    'lh_nam-bac-dau_001': 'Dương nam, âm nữ thì Nam Đẩu làm phúc; âm nam, dương nữ thì Bắc Đẩu làm phúc.',
    'lh_nam-bac-dau_002': 'Cát hung của các sao Bắc Đẩu: đại hạn đoán ứng vào năm năm đầu, tiểu hạn đoán ứng vào nửa năm đầu.',
    'lh_nam-bac-dau_003': 'Cát hung của các sao Nam Đẩu: đại hạn đoán ứng vào năm năm sau, tiểu hạn đoán ứng vào nửa năm sau.',
    # ── 论流年太岁吉凶星杀 ──
    'lh_luu-nien_001': 'Nói chung xét Thái tuế: xem tam phương đối chiếu, các sao giăng cát hung ra sao để định họa phúc; Thái tuế hành ở cung Mệnh thì họa phúc càng gấp gáp. Như Mệnh ở cung Tý mà Thái tuế đến Tý, lại người tuổi Quý: gặp cát thì cát, gặp hung thì hung.',
    # ── 论大小限星辰过十二宫遇十二支所忌诀 ── (mỗi câu thơ kèm chú của bản thảo thành một đoạn)
    'lh_nhi-cung-ky_001': 'Người có Mệnh Tý kiêng Dần, Thân — Chú: giả như người sinh năm Tý hết sức kiêng hạn Thái tuế năm Dần, Thân, tai họa nặng nhất, cùng kiêng hạn Thái tuế Tý, Ngọ xung nhau.',
    'lh_nhi-cung-ky_002': 'Người sinh Sửu, Ngọ ghét Sửu, Ngọ — Chú: giả như người sinh năm Sửu kiêng hạn Thái tuế Ngọ, Sửu; người sinh Ngọ cũng kiêng hạn Thái tuế Sửu, Ngọ; cùng kiêng sao Thất Sát, tai họa nặng vô cùng.',
    'lh_nhi-cung-ky_003': 'Người Dần, Mão phòng Tỵ, Hợi — Chú: giả như người Dần, Mão kiêng hạn Thái tuế Tỵ, Hợi, cùng kiêng Mão, Dậu và Dần, Thân xung nhau.',
    'lh_nhi-cung-ky_004': 'Rồng, rắn hết sức kiêng chính mình tới — Chú: giả như người sinh Tỵ kiêng gặp năm Tỵ và kiêng hạn đi đến Tỵ; người sinh Thìn kiêng năm Thìn, lại kiêng hạn đến Thìn, là Thiên La; lại kiêng đi đến Tuất, là Địa Võng; hạn gặp vậy thì tai họa, bệnh tật, hiểm nguy, quan phi, phá của, lo âu nối liền.',
    'lh_nhi-cung-ky_005': 'Người Thân gặp Linh, Hỏa tai ương nặng — Chú: giả như người sinh Thân kiêng gặp hai sao Hỏa Tinh, Linh Tinh, ắt chủ tai họa nặng vô cùng, cùng kiêng năm Dần xung.',
    'lh_nhi-cung-ky_006': 'Người Mùi gặp Hợi, Dậu, bệnh ở tứ mộ đầy dẫy — Chú: giả như người sinh Mùi kiêng gặp hạn Thái tuế Dậu, Tuất, lại kiêng thấy Kình Dương ở bốn cung tứ mộ.',
    'lh_nhi-cung-ky_007': 'Người Tuất, Hợi, Kình Đà phải tránh kiêng — Chú: giả như người sinh Tuất, Hợi kiêng gặp Kình Đà thì tai họa nặng; người sinh Tuất lại hạn đi đến cung Tuất là Địa Võng, lại kiêng hạn Thái tuế đi đến cung Thìn là Thiên La, gọi là Thìn Tuất xung nhau, chẳng lành.',
    'lh_nhi-cung-ky_008': 'Người Dậu, Đà La với Thân nhận cũng chẳng thân — Chú: giả như người sinh Dậu cũng kiêng Kình, Đà và hạn Thái tuế, kiêng hạn đi đến cung Mão, cùng năm Mão Thái tuế xung.',
    'lh_nhi-cung-ky_009': 'Người sinh Hợi, Tuất chớ gặp Tỵ; Thìn, Tuất hết sức kiêng vào Thiên La, Địa Võng; trước hãy liệu sẵn áo quan hậu sự, để kẻ sống khỏi phải hát khúc đưa em.',
    # ── 论立命行限宫歌 ──
    'lh_cung-ca_001': 'Người mệnh Kim gặp Khảm thì mệnh ắt tổn thương; mệnh Mộc rơi vào Ly có tai ương; mệnh Thủy gặp cung Cấn ắt khó khăn trì trệ; mệnh Hỏa đến Đoài, họa khó mà giấu; mệnh Thổ xuống Đông Nam gặp Chấn, Tốn, phải phòng mủ máu và kinh hoàng; dẫu có sao cát đến chiếu, cũng khó tránh quan tai ồn ào một trận.',
    'lh_cung-ca_002': 'Luận Thái tuế, tiểu hạn và các sao miếu hãm gặp trong mười hai cung, cát hung — y theo đó mà phán đoán tai ương năm hành của người, ứng nghiệm như thần.',
    'lh_cung-ca_003': 'Năm Tý, Thái tuế cùng tiểu hạn đến cung Tý nhập miếu, hóa cát.',
    'lh_cung-ca_004': 'Thất Sát, Phá Quân ở cung Tý thủ hạn Thái tuế: người Quý, Canh, Kỷ phát phúc; Cự Môn, Thiên Cơ: người Ất, Quý phát phúc; Thiên Phủ, Thiên Tương, Thiên Lương: người Đinh, Kỷ, Canh của của vượng, việc như ý; lại Thiên Đồng: người Bính, Đinh tài quan song mỹ.',
    'lh_cung-ca_005': 'Năm Tý, Thái tuế cùng tiểu hạn đến cung Tý không nhập miếu, hóa hung.',
    'lh_cung-ca_006': 'Tử Vi ở cung Tý thủ Mệnh và hạn Thái tuế: người Bính, Mậu hối hận băn khoăn, phá của, tai ương.',
    'lh_cung-ca_007': 'Sao cát hung mà Thái tuế năm Tý gặp.',
    'lh_cung-ca_008': 'Lộc Tồn, Thiên Cơ, Thiên Đồng, Thái Âm, Văn Xương, Văn Khúc, Tả Phụ, Hữu Bật, Phá Quân, Thiên Tương, Liêm Trinh, Vũ Khúc, Thiên Phủ, Cự Môn, Thất Sát: có thể đoán năm ấy người và của cùng đẹp, việc việc theo ý. Nếu gặp Tham Lang, Tử Vi, Thiên Lương, sao Kỵ, Thái Dương, Kình Dương: đoán người và của hao tán, có tang sự, bản thân tai họa chẳng yên, còn phải giảm nửa mà luận.',
    'lh_cung-ca_009': 'Năm Sửu, Thái tuế cùng tiểu hạn đến cung Sửu nhập miếu, hóa cát.',
    'lh_cung-ca_010': 'Thiên Cơ ở Sửu thủ Mệnh: người Bính, Tân phát vượng; Thiên Tương: người Mậu phát vượng; Thái Âm, Vũ Khúc: người Bính, Mậu phát vượng; Thiên Phủ, Liêm Trinh: người Mậu phát vượng; Thiên Lương: người Bính, Mậu, Tân phát vượng.',
    'lh_cung-ca_011': 'Năm Sửu, Thái tuế cùng tiểu hạn đến cung Sửu không nhập miếu, hóa hung.',
    'lh_cung-ca_012': 'Thái Âm ở cung Sửu thủ Mệnh: người Mậu hối hận băn khoăn; Thái Dương: người Giáp, Ất hối hận băn khoăn; Thiên Cơ: người Bính, Tân, Quý hối hận băn khoăn; Thiên Đồng, Liêm Trinh: người Đinh, Canh dính quan phi.',
    'lh_cung-ca_013': 'Sao cát hung mà Thái tuế năm Sửu gặp.',
    'lh_cung-ca_014': 'Tử Vi, Thiên Tương, Thiên Lương, Thái Âm, Thiên Phủ, Lộc Tồn, Liêm Trinh, Phá Quân, Văn Xương, Văn Khúc, Thiên Cơ, Tả Phụ, Hữu Bật: có thể đoán năm ấy việc việc theo ý. Nếu gặp Thiên Đồng, Cự Môn, Vũ Khúc, Tham Lang, sao Kỵ, Thái Dương, Kình Dương: đoán năm ấy người và của hao tán, quan tai, khẩu thiệp, tang sự, bản thân gặp họa, còn phải giảm nửa mà luận.',
    'lh_cung-ca_015': 'Năm Dần, Thái tuế cùng tiểu hạn đến cung Dần nhập miếu, hóa cát.',
    'lh_cung-ca_016': 'Tử Vi, Thái Dương, Vũ Khúc, Thiên Lương, Thất Sát: người Giáp, Canh, Đinh, Kỷ tài quan song mỹ.',
    'lh_cung-ca_017': 'Năm Dần, Thái tuế cùng tiểu hạn đến cung Dần không nhập miếu, hóa hung.',
    'lh_cung-ca_018': 'Liêm Trinh, Tham Lang, Phá Quân ở Dần: người Bính, Mậu dính quan phi; người sinh Giáp, Tý chẳng thích hạn Thái tuế Dần, Thân.',
    'lh_cung-ca_019': 'Sao cát hung mà Thái tuế năm Dần gặp.',
    'lh_cung-ca_020': 'Tử Vi, Thiên Phủ, Thiên Cơ, Thái Âm, Vũ Khúc, Thất Sát, Thiên Đồng, Thiên Tương, Thái Dương, Cự Môn, Thiên Lương: đoán năm ấy người và của thêm lợi, việc làm theo ý. Nếu gặp Tham Lang, Đà La, sao Kỵ: đoán năm ấy người và của vỡ tán, quan phi, tang sự, bản thân thấy tai, còn phải giảm nửa mà luận.',
    'lh_cung-ca_021': 'Năm Mão, Thái tuế cùng tiểu hạn đến cung Mão nhập miếu, hóa cát.',
    'lh_cung-ca_022': 'Tử Vi, Thiên Cơ, Thái Dương, Thiên Tương, Thiên Phủ, Thiên Đồng, Vũ Khúc ở Mệnh: người Ất, Tân phát vượng.',
    'lh_cung-ca_023': 'Năm Mão, Thái tuế cùng tiểu hạn đến cung Mão không nhập miếu, hóa hung.',
    'lh_cung-ca_024': 'Liêm Trinh: người Giáp, Bính bị bất ngờ phá của; Thái Âm: người Giáp, Ất của phá, có tai họa; người Canh cũng chẳng nên, chủ tai họa.',
    'lh_cung-ca_025': 'Sao cát hung mà Thái tuế năm Mão gặp.',
    'lh_cung-ca_026': 'Thái Âm, Thiên Lương, Tử Vi, Thiên Cơ, Thiên Đồng, Thiên Phủ, Tham Lang, Cự Môn, Thất Sát: đoán ngay năm ấy người và của hưng vượng, chuyện hôn nhân vui mừng nhiều nhiều, mọi việc vừa lòng. Nếu gặp Liêm Trinh, Phá Quân, Thái Âm, Thiên Tương, Kình Dương, sao Kỵ: năm ấy phá của, quan tai, khẩu thiệp, bản thân gặp họa, còn phải giảm nửa mà luận.',
    'lh_cung-ca_027': 'Năm Thìn, Thái tuế cùng tiểu hạn đến cung Thìn nhập miếu, hóa cát.',
    'lh_cung-ca_028': 'Tử Vi, Tham Lang, Thất Sát ở cung Thìn thủ Mệnh, hạn: người Quý, Giáp tài quan lộc vượng; Thiên Cơ, Thái Dương: người Đinh, Canh, Quý của lộc phát vượng; Thiên Đồng: người Mậu, Canh, Quý suôn sẻ; Cự Môn: người Bính, Tân vừa ý.',
    'lh_cung-ca_029': 'Năm Thìn, Thái tuế cùng tiểu hạn đến cung Thìn không nhập miếu, hóa hung.',
    'lh_cung-ca_030': 'Tham Lang, Vũ Khúc ở Thìn: người Nhâm, Quý tai họa; Thiên Đồng, Cự Môn: người Đinh, Canh tai họa; Liêm Trinh: người Nhâm, Quý chủ tai họa nặng vô cùng; Thái Âm, Thái Dương, Thiên Cơ: người Giáp, Ất, Mậu, Kỷ tai họa.',
    'lh_cung-ca_031': 'Sao cát hung mà Thái tuế năm Thìn gặp.',
    'lh_cung-ca_032': 'Thái Dương, Thiên Cơ, Thiên Lương, Thất Sát, Tham Lang, Văn Xương, Tả Phụ, Hữu Bật: đoán năm ấy của lộc tiến lớn, gia đạo càng hưng long, thêm con thêm người, chuyện hôn nhân vui mừng nhiều nhiều. Nếu gặp Tử Vi, Thiên Đồng, Liêm Trinh, Thiên Phủ, Thái Âm, Cự Môn, Thiên Tương, Phá Quân, sao Kỵ: đoán năm ấy phá của, tang sự, quan tai, khẩu thiệp.',
    'lh_cung-ca_033': 'Năm Tỵ, Thái tuế cùng tiểu hạn đến cung Tỵ nhập miếu, hóa cát.',
    'lh_cung-ca_034': 'Tử Vi, Thiên Phủ, Thiên Đồng, Cự Môn, Thiên Tương, Thiên Lương, Phá Quân: người Bính, Mậu, Tân phát phúc; Thái Âm, Thiên Cơ: người Đinh, Nhâm, Tân, Bính phá của; Tham Lang: người Giáp, Mậu bình thường.',
    'lh_cung-ca_035': 'Năm Tỵ, Thái tuế cùng tiểu hạn đến cung Tỵ không nhập miếu, hóa hung.',
    'lh_cung-ca_036': 'Cự Môn, Tham Lang: người Quý, Bính khẩu thiệp, tai họa; Thái Âm, Phá Quân: tai họa muôn vàn.',
    'lh_cung-ca_037': 'Sao cát hung mà Thái tuế năm Tỵ gặp.',
    'lh_cung-ca_038': 'Tử Vi, Thái Dương, Thiên Đồng, Thiên Phủ, Thiên Lương, Lộc Tồn: đoán năm ấy người và của vừa ý, chuyện vui nhiều nhiều. Nếu gặp Vũ Khúc, Liêm Trinh, Thái Âm, Tham Lang, Cự Môn, Thiên Tương, Phá Quân, sao Kỵ: đoán năm ấy người và của tổn hao, quan tai, khẩu thiệp, bản thân bệnh tật, còn phải giảm nửa mà luận.',
    'lh_cung-ca_039': 'Năm Ngọ, Thái tuế cùng tiểu hạn đến cung Ngọ nhập miếu, hóa cát.',
    'lh_cung-ca_040': 'Tử Vi, Thái Dương, Vũ Khúc, Thiên Đồng, Thiên Lương, Liêm Trinh, Thất Sát, Phá Quân: người Đinh, Kỷ, Giáp, Quý tiến của, vừa lòng.',
    'lh_cung-ca_041': 'Năm Ngọ, Thái tuế cùng tiểu hạn đến cung Ngọ không nhập miếu, hóa hung.',
    'lh_cung-ca_042': 'Tham Lang ở Ngọ: người Nhâm, Quý phá của, quan tai, khẩu thiệp.',
    'lh_cung-ca_043': 'Sao cát hung mà Thái tuế năm Ngọ gặp.',
    'lh_cung-ca_044': 'Tử Vi, Thiên Phủ, Thiên Cơ, Thái Dương, Vũ Khúc, Liêm Trinh, Thiên Tương, Cự Môn, Thiên Lương, Phá Quân, Lộc Tồn: đoán năm ấy người và của hưng vượng, chuyện hôn nhân vui mừng nhiều nhiều. Nếu gặp Thái Âm, Tham Lang, Thiên Đồng, Kình Đà, sao Kỵ: đoán năm ấy người và của phá bại, quan tai, khẩu thiệp, tang sự; bản thân có thể tránh khỏi tai ương.',
    'lh_cung-ca_045': 'Năm Mùi, Thái tuế cùng tiểu hạn đến cung Mùi nhập miếu, hóa cát.',
    'lh_cung-ca_046': 'Tử Vi, Thiên Cơ, Thiên Phủ, Thiên Tương, Thiên Lương: người Nhâm, Ất phát phúc; Thái Âm: người Canh, Nhâm phát phúc sinh tài.',
    'lh_cung-ca_047': 'Năm Mùi, Thái tuế cùng tiểu hạn đến cung Mùi không nhập miếu, hóa hung.',
    'lh_cung-ca_048': 'Thái Dương: người Giáp, Ất nhiều tai họa; Thiên Đồng: người Đinh, Canh nhiều tai; Vũ Khúc: người Nhâm, Quý sinh tai, dính quan phi, họa bất ngờ.',
    'lh_cung-ca_049': 'Sao cát hung mà Thái tuế năm Mùi gặp.',
    'lh_cung-ca_050': 'Tử Vi, Thiên Phủ, Liêm Trinh, Thiên Cơ, Phá Quân, Thiên Tương: đoán năm ấy người và của tăng thêm, việc làm như ý, vui vì chuyện hôn nhân, sinh đẻ. Nếu gặp Thái Âm, Thái Dương, Vũ Khúc, Thiên Đồng, Tham Lang, Cự Môn, Kình Đà, sao Kỵ: đoán năm ấy người và của hao tán, tang sự, quan tai, đàn bà con nhỏ chẳng yên, bản thân khó tránh tai ương.',
    'lh_cung-ca_051': 'Năm Thân, Thái tuế cùng tiểu hạn đến cung Thân nhập miếu, hóa cát.',
    'lh_cung-ca_052': 'Liêm Trinh, Phá Quân, Tử Vi: người Giáp, Canh, Quý phát phúc; Cự Môn: người Giáp, Canh, Quý phát phúc; Thiên Cơ: người Đinh, Giáp, Quý phát phúc; người Canh cũng phát tài phát phúc.',
    'lh_cung-ca_053': 'Năm Thân, Thái tuế cùng tiểu hạn đến cung Thân không nhập miếu, hóa hung.',
    'lh_cung-ca_054': 'Thiên Cơ: người Ất, Mậu tai họa; Cự Môn: người Đinh chẳng nên; Liêm Trinh: người Bính, Nhâm có tai; Thiên Đồng: người Giáp, Canh tai ương; Tham Lang: người Quý, Bính có tai ương.',
    'lh_cung-ca_055': 'Sao cát hung mà Thái tuế năm Thân gặp.',
    'lh_cung-ca_056': 'Tử Vi, Thái Dương, Liêm Trinh, Thiên Phủ, Cự Môn, Thất Sát, Văn Xương, Vũ Khúc, Lộc Tồn: đoán năm ấy người và của được lợi, chuyện vui nhiều nhiều. Nếu gặp Thiên Cơ, Thiên Đồng, Thiên Lương, Thiên Tương, Thái Âm, Phá Quân, sao Kỵ: đoán năm ấy người và của tán thất, quan phi, tang sự, bản thân tai bệnh.',
    'lh_cung-ca_057': 'Năm Dậu, Thái tuế cùng tiểu hạn đến cung Dậu nhập miếu, hóa cát.',
    'lh_cung-ca_058': 'Tử Vi, Thiên Cơ, Thái Âm ở cung Dậu thủ Mệnh: người Bính, Mậu, Ất, Tân tiến của, gặp lành.',
    'lh_cung-ca_059': 'Năm Dậu, Thái tuế cùng tiểu hạn đến cung Dậu không nhập miếu, hóa hung.',
    'lh_cung-ca_060': 'Thái Dương, Thiên Đồng: người Giáp, Ất chẳng nên; Vũ Khúc: người Canh, Nhâm chẳng nên; Thiên Tương: người Giáp, Canh chẳng nên; Liêm Trinh: người Giáp, Canh, Bính, Tân chẳng nên; Thiên Phủ: người Giáp, Canh, Nhâm chẳng nên.',
    'lh_cung-ca_061': 'Sao cát hung mà Thái tuế năm Dậu gặp.',
    'lh_cung-ca_062': 'Lộc Tồn, Thái Âm, Tử Vi, Thiên Phủ, Văn Xương, Văn Khúc, Tả Phụ, Hữu Bật: đoán năm ấy người và của hưng vượng, việc làm theo ý. Nếu gặp Thiên Cơ, Cự Môn, Vũ Khúc, Liêm Trinh, Kình Dương, Đà La, sao Kỵ: đoán năm ấy người ly, của tan, khẩu thiệp, quan phi.',
    'lh_cung-ca_063': 'Năm Tuất, Thái tuế cùng tiểu hạn đến cung Tuất nhập miếu, hóa cát.',
    'lh_cung-ca_064': 'Tử Vi: người Nhâm, Giáp, Đinh, Kỷ tiến của; Thái Âm: người Đinh, Kỷ cát tường; Vũ Khúc: người Đinh, Kỷ, Giáp, Canh cát tường; Thiên Cơ: người Giáp, Ất, Đinh, Kỷ phát phúc; Cự Môn: người Kỷ, Tân, Quý phát phúc; Thiên Đồng, Liêm Trinh, Phá Quân, Thất Sát: người Đinh, Kỷ, Giáp phát tài.',
    'lh_cung-ca_065': 'Năm Tuất, Thái tuế cùng tiểu hạn đến cung Tuất không nhập miếu, hóa hung.',
    'lh_cung-ca_066': 'Tham Lang: người Quý chẳng nên; Thiên Đồng: người Canh chẳng nên; Thiên Cơ: người Mậu chẳng nên; Cự Môn: người Đinh chẳng nên; Thái Dương: người Giáp chẳng nên; Liêm Trinh: người Bính chẳng nên; Vũ Khúc: người Nhâm chẳng nên.',
    'lh_cung-ca_067': 'Sao cát hung mà Thái tuế năm Tuất gặp.',
    'lh_cung-ca_068': 'Thiên Cơ, Thái Âm, Thiên Lương, Thiên Phủ, Vũ Khúc, Thất Sát, Tham Lang, Tả Phụ, Hữu Bật, Thiên Đồng: đoán năm ấy người và của được lợi, việc làm theo ý, gia đạo hưng long. Nếu gặp Cự Môn, Thái Dương, Phá Quân, Tử Vi, Thiên Tương, sao Kỵ: đoán năm ấy người và của suy hao, tang sự, quan tai, bản thân thấy bệnh, còn phải giảm nửa mà luận.',
    'lh_cung-ca_069': 'Năm Hợi, Thái tuế cùng tiểu hạn đến cung Hợi nhập miếu, hóa cát.',
    'lh_cung-ca_070': 'Tử Vi, Thiên Đồng, Cự Môn, Thiên Lương: người Nhâm, Quý, Mậu cát tường; Thiên Cơ: người Nhâm cát lành; Thiên Tương: người Đinh, Kỷ cùng người Bính, Mậu phát phúc; Thái Âm: người Mậu, Kỷ tài quan song mỹ.',
    'lh_cung-ca_071': 'Năm Hợi, Thái tuế cùng tiểu hạn đến cung Hợi không nhập miếu, hóa hung.',
    'lh_cung-ca_072': 'Liêm Trinh: người Bính, Nhâm, Quý chẳng nên; Vũ Khúc: người Nhâm, Bính chẳng nên; Thái Dương: người Giáp chẳng nên.',
    'lh_cung-ca_073': 'Sao cát hung mà Thái tuế năm Hợi gặp.',
    'lh_cung-ca_074': 'Thiên Đồng, Thái Âm, Thiên Lương, Tử Vi, Thiên Phủ, Văn Xương, Văn Khúc, Lộc Tồn: đoán năm ấy người và của tiến lợi, không khí vui nhiều nhiều, việc mưu cầu đều vừa lòng. Nếu gặp Liêm Trinh, Phá Quân, Thất Sát: đoán năm ấy người và của hao tán, con nhỏ chết, bản thân tai họa.',
}

# tone suy MÁY từ chữ trong chính đoạn (quy tắc ghi trong quyUoc; chỉ để sắp màu hiển thị, không phải phán đoán)
CHU_CAT = ('吉', '福')
CHU_HUNG = ('凶', '祸', '杀', '死', '亡')


def sha256(duong):
    return hashlib.sha256(open(duong, 'rb').read()).hexdigest()


def nen(s):
    return re.sub(r'\s+', '', s)


def suy_tone(chu):
    cat = any(c in chu for c in CHU_CAT)
    hung = any(c in chu for c in CHU_HUNG)
    if cat and not hung:
        return 'cat'
    if hung and not cat:
        return 'hung'
    return 'trung'  # có cả hai hoặc không rõ chữ nào


def tach_doan(trich):
    """Văn xuôi dài hơn giới hạn: gom câu (kết thúc 。！？) đến ~GIOI_HAN chữ rồi sang đoạn kế."""
    if len(trich) <= GIOI_HAN or not re.search(r'[。！？]$', trich):
        return [trich]
    phan, cur, dem = [], '', 0
    for cau in re.findall(r'[^。！？]+[。！？]', trich):
        if cur and dem + len(cau) > GIOI_HAN:
            phan.append(cur)
            cur, dem = '', 0
        cur += cau
        dem += len(cau)
    if cur:
        phan.append(cur)
    return phan


dong = open(F_RAW, encoding='utf-8').read().split('\n')
doan = []
for ten, dong_dau, dong_ket, slug in CAC_CHUONG:
    # số dòng chương đã ghi trong hợp đồng — lệch một chữ cũng chặn
    assert dong[dong_dau - 1] == f'==={ten}===', (dong_dau, dong[dong_dau - 1])
    assert dong[dong_ket - 1].startswith('==='), (dong_ket, dong[dong_ket - 1])
    body_nen = nen(''.join(t for k in range(dong_dau + 1, dong_ket)
                           for t in [dong[k - 1]] if t.strip() not in ('', '<poem>', '</poem>')))
    cua_chuong = []
    i = dong_dau + 1
    while i < dong_ket:
        t = dong[i - 1].strip()
        if not t or t in ('<poem>', '</poem>'):
            i += 1
            continue
        # nối dòng liền của cùng câu: dòng kế không trống và câu hiện chưa kết thúc (như đợt 9)
        trich, dong_dung = t, [i]
        j = i + 1
        while j < dong_ket:
            t2 = dong[j - 1].strip()
            if not t2:
                break
            if re.search(r'[。！？]$', trich) or (len(trich) < 25 and not trich.endswith('，')):
                break
            trich += t2
            dong_dung.append(j)
            j += 1
        for phan in tach_doan(trich):
            cua_chuong.append({'chuHan': phan, 'dong': list(dong_dung)})
        i = j
    assert cua_chuong, ten
    # phủ kín: nối mọi đoạn theo đúng thứ tự == body (đã bỏ thẻ <poem>, chuẩn hoá whitespace) — không thừa không thiếu
    assert nen(''.join(x['chuHan'] for x in cua_chuong)) == body_nen, ten
    for stt, x in enumerate(cua_chuong, 1):
        assert len(x['chuHan']) <= GIOI_HAN, (slug, stt, len(x['chuHan']))
        doan.append({
            'id': f'lh_{slug}_{stt:03d}',
            'chuong': ten,
            'dong': x['dong'],
            'chuHan': x['chuHan'],
            'dich': '',
            'tone': suy_tone(x['chuHan']),
        })

# kiểm trước khi ghi: dịch đủ đúng id, không chữ Hán ngoài ngoặc vuông; chuHan là chuỗi con của nối đúng dòng raw
assert len(doan) == 90 and {x['id'] for x in doan} == set(DICH), sorted(set(DICH) ^ {x['id'] for x in doan})
for x in doan:
    x['dich'] = DICH[x['id']]
    assert x['dich'].strip() and x['chuHan'].strip(), x['id']
    assert not re.search(r'[\u3400-\u9fff]', re.sub(r'\[[^\]]*\]', '', x['dich'])), (x['id'], 'dịch còn chữ Hán ngoài ngoặc vuông')
    assert nen(x['chuHan']) in nen(''.join(dong[k - 1] for k in x['dong'])), (x['id'], 'chuHan lệch dòng raw')
    assert x['tone'] in ('cat', 'hung', 'trung'), x['id']

sha = sha256(F_RAW)
data = {
    'ngayLap': '2026-12-28',
    'methodFlag': 'DICH-THAM-KHAO',
    'ghiChu': 'Đợt 11 W2 — LUẬN HẠN 卷三 《紫微斗數全書》 (6 chương: 论大限十年祸福何如 / 论二限太岁吉凶 / 论行限分南北斗 / '
              '论流年太岁吉凶星杀 / 论大小限星辰过十二宫遇十二支所忌诀 / 论立命行限宫歌), cắt máy từ bản thảo đã lưu đợt 9, '
              'dịch tham khảo + tone suy máy. CHỈ HIỂN THỊ THAM KHẢO trong khối lưu niên (src/tu-vi/luan-han-quan-3.ts) '
              '— KHÔNG đánh giá, không gắn điều kiện lá số.',
    'quyUoc': [
        'chuHan là NGUYÊN VĂN nối các dòng khai báo của bản thảo (bỏ thẻ <poem>/</poem>, chuẩn hoá whitespace khi đối chiếu); cắt máy, không gõ tay.',
        'Đoạn chia theo câu/verse: văn xuôi gom câu đến ~400 chữ; mỗi câu thơ một đoạn — dòng thơ kèm chú trong bản thảo giữ cả chú (đoạn có "Chú:" trong dich).',
        'tone suy MÁY từ chữ trong chính đoạn: có 吉/福 mà không có 凶/祸/杀/死/亡 → "cat"; có 凶/祸/杀/死/亡 mà không có 吉/福 → "hung"; '
        'có cả hai loại hoặc không có chữ nào → "trung". Đây chỉ là suy thô để sắp màu hiển thị, không phải phán đoán cát hung.',
        'dich là DỊCH THAM KHẢO (flash, 吉→cát, 凶→hung); chữ Hán trong dich nếu có thì đặt trong ngoặc vuông […].',
        'KHÔNG đánh giá: data không gắn điều kiện lá số, engine không dùng để tính.',
    ],
    'source': 'Luận hạn 《紫微斗數全書》卷三 (tham khảo, không đánh giá) — 《紫微斗數全書》卷三: ' + URL +
           ', revid ' + REVID + ' (bản thảo: ' + RAW_KHOI + ', cắt máy scripts/tu-vi-dot11-luan-han.py — đợt 11, 28/12/2026).',
    'nguon': {
        'ten': '《紫微斗數全書》卷三',
        'url': URL,
        'pageid': PAGEID,
        'revid': REVID,
        'raw': RAW_KHOI,
        'sha256': sha,
    },
    'doan': doan,
}
json.dump(data, open(F_RA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
theo_chuong = {}
for x in doan:
    theo_chuong[x['chuong']] = theo_chuong.get(x['chuong'], 0) + 1
print(f"ghi {os.path.relpath(F_RA, GOC)}: ĐỦ {len(CAC_CHUONG)} chương · {len(doan)} đoạn · sha256 {sha[:12]}…")
print(' · '.join(f"{ten} {n}" for ten, n in theo_chuong.items()))
