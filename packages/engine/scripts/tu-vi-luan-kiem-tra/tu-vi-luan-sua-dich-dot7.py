#!/usr/bin/env python3
"""Đợt 7 — sửa bản dịch sau khi phiên chính đọc đối chiếu nguyên văn.
Mỗi sửa: assert chuỗi cũ xuất hiện ĐÚNG số lần ghi (mặc định 1) và ghi `dichGhiChu`. Chạy idempotent (đã sửa thì bỏ qua).
Thứ tự: gộp đợt dịch (tu-vi-luan-gop-dich-dot7.py) → SUA này → --sinh."""
import json
import sys
# Đường dẫn gốc — script nằm ở packages/engine/scripts/tu-vi-luan-kiem-tra/, chạy từ mọi thư mục (python3 -I <script>)
import os as _os
GOC = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', '..', '..'))
DAY = _os.path.dirname(_os.path.abspath(__file__))

F = GOC + '/docs/tham-khao/tu-vi-luan-co-thu-dot7.json'
GHI = '[sửa phiên chính sau khi đọc đối chiếu nguyên văn]'

# Sửa theo id: id → [(chuỗi cũ, chuỗi mới, lý do)] — chuỗi cũ phải xuất hiện đúng 1 lần
SUA = {
    # ---- lưu niên (卷三 论太岁小限) ----
    'tn_午_2': [('Tham Lang ở cung Bính Ngọ: người', 'Tham Lang ở [nguyên văn: 丙午 — nghi chỉ cung Ngọ]: người', 'nguyên văn nén chữ, không chắc "Bính Ngọ"')],
    'tn_酉_3': [('Khẩu thiệt thị phi, quan phi kiện tụng', 'Khẩu thiệt, quan phi', '口舌官非 = khẩu thiệt, quan phi — không thêm "thị phi, kiện tụng"')],
    'tn_戌_3': [('Thiên Tướng là các hung tú', 'Thiên Tướng, sao Hóa Kỵ', '忌宿 = sao Hóa Kỵ, không phải "các hung tú"')],
    # ---- Mệnh theo chi (卷一 得地合格诀) ----
    'dd_子': [('Thiên Cơ, Thiên Lương củng chiếu thì phúc thịnh vượng', 'Thiên Cơ, Thiên Lương, Thiên Tướng củng chiếu thì phúc thịnh vượng', '机梁相拱: 相 = Thiên Tướng (hoặc "củng chiếu lẫn nhau") — dịch bỏ chữ 相')],
    'dc_02': [('Thất Sát, Thiên Đồng, Thiên Lương và Văn Xương thì thanh quý', 'Thất Sát, Thiên Đồng, Thiên Lương và sao Văn (Xương/Khúc) thì thanh quý', 'chữ 文 không xác định là Văn Xương hay Văn Khúc'),
              ('Vũ Khúc giữ cung Mão thì phúc đầy dày', 'Vũ Khúc cầm cung Mão thì phúc đầy dày', '守 = cầm cung (thống nhất thuật ngữ)')],
    'dc_04': [('Mão, Thìn, Tỵ, Ngọ có Thái Dương củng chiếu chính diện', 'Mão, Thìn, Tỵ, Ngọ có Thái Dương chiếu sáng chính diện', '阳正照 = Thái Dương chiếu sáng chính diện')],
    'dc_06': [('Liêm Trinh ngồi chính cung, gặp', 'Liêm Trinh ở trung cung [nguyên văn: 中宫], gặp', '中宫 không nhất thiết là "chính cung"'),
              ('Càng thêm hóa cát thì phúc càng hưng vượng', 'Càng thêm hóa cát thì họa lại càng hưng [nghi nguyên văn 祸 là lỗi in của 福: phúc càng hưng]', 'dịch theo nguyên văn 祸, ghi nghi lỗi in trong ngoặc')],
    'dc_08': [('Thái Âm ở Dần thì người sinh sáu năm Đinh vẻ vang', 'Sinh tháng Dần thì người sinh sáu năm Đinh vẻ vang', '寅月 = tháng Dần (tháng sinh), không phải "Thái Âm ở Dần"')],
    'dp_02': [('Ở Dậu gặp Thiên Cơ, Cự Môn thì Mặt Trời mất tinh anh', 'Ở Dậu gặp Thiên Cơ, Cự Môn, Thái Dương thì chẳng tinh anh', '机巨日 = ba sao; "日无精" nói chung các sao ấy')],
    'dp_04': [('Đó là mệnh hình thương tà ác, khỏi phải bàn', 'Đó là mệnh gặp hình phạt, tà ác, khỏi cần bàn', '刑邪 = hình phạt và tà ác')],
    # ---- cách cục (卷一 定富局/定贵局/定贫贱局/定杂局) ----
    'kc_phu_03': [('Vũ Khúc và Lộc Tồn đến giáp hai bên là như vậy', 'Vũ Khúc và Lộc [Lộc Tồn hoặc Hóa Lộc] đến giáp hai bên là như vậy', '禄 không xác định Lộc Tồn hay Hóa Lộc')],
    'kc_phu_04': [('Chớ ngồi cung Không Vong', 'Chớ tọa cung Không Vong', '坐 = tọa'),
                  ('Thiên Lương và Thiên Tướng củng chiếu là như vậy', 'Thiên Lương và Thiên Tướng củng, xung chiếu là như vậy', '拱冲 = củng và xung chiếu')],
    'kc_quy_01': [('không ngồi cung Không Vong', 'không tọa cung Không Vong', '坐 = tọa')],
    'kc_quy_06': [('Mắc hội thêm Thiên Tướng', 'Hội thêm Thiên Tướng', '会 = hội, không phải "mắc"')],
    'kc_quy_07': [('Lộc Tồn cầm cung Mệnh, Thiên Lương và Thiên Tướng đến giáp', 'Lộc [Lộc Tồn hoặc Hóa Lộc] cầm cung Mệnh, Thiên Lương và Thiên Tướng đến giáp', '禄 không xác định Lộc Tồn hay Hóa Lộc')],
    'kc_quy_23': [('Kình Nhẫn nhập miếu', 'Kình Dương nhập miếu', '羊刃 = Kình Dương; 刃 không đọc là "nhẫn"')],
    'kc_ban_01': [('Mệnh ngồi cung Không Vong', 'Mệnh tọa cung Không Vong', '坐 = tọa')],
    'kc_ban_02': [('Lộc ngồi cung Không Vong', 'Lộc tọa cung Không Vong', '坐 = tọa')],
    'kc_ban_08': [('Hóa Lộc ngồi cung Mệnh', 'Hóa Lộc tọa cung Mệnh', '坐 = tọa')],
    'kc_tap_03': [('hạn gặp Thất Sát, Lộc Tồn, Thiên Mã rơi vào Không Vong', 'hạn gặp Thất Sát, Lộc [Lộc Tồn hoặc Hóa Lộc], Thiên Mã rơi vào Không Vong', '禄 không xác định Lộc Tồn hay Hóa Lộc')],
    # ---- 骨髓赋 / 女命骨髓赋 (卷一) ----
    'tk_cot_01': [('Sao trình của Thái Cực', 'Sao Thái Cực vận chuyển', '缠 = vận chuyển (không phải "trình")')],
    'tk_cot_06': [('Như ngọc đẹp có vết son', 'Như ngọc đẹp có vết nguỵt', '瑕玷 = vết nguỵt, vết đen')],
    'tk_cot_18': [('sao Lộc chủ trình ở đất yếu', 'sao Lộc chủ lại ở đất yếu', '躔 = ở, vằn tới — thống nhất cách dịch')],
    'tk_cot_23': [('danh tiếng tướng quốc', 'danh vị tướng, tể', '将相 = tướng và tể tướng')],
    'tk_cot_30': [('đoán chắc là khí phách công hầu', 'đoán chắc là người đủ tài làm công, hầu', '器 = tài để làm (công hầu)')],
    'tk_cot_31': [('thì phiêu bạt khó nghi ngờ', 'thì chắc chắn phiêu bạt', '无疑 = chắc chắn')],
    'tk_cot_72': [('Cự Môn, Thất Sát, Kình Dương thì tính tất cứng cỏi', 'Cự Môn, Phá Quân, Kình Dương thì tính tất cứng cỏi', '巨破 = Cự Môn và Phá Quân, không phải Thất Sát')],
    'tk_cot_78': [('Cự Môn, sao Kỵ đều bất cát', 'Cự Môn, Hóa Kỵ đều bất cát', '忌星 = sao Hóa Kỵ — dùng tên engine')],
    'tk_cot_80': [('tai ương và bệnh tật hai mặt cùng công', 'tai ương và bệnh tật cùng tấn công', '两相攻 = hai đằng cùng tấn công')],
    'tk_nu_01': [('Tất nên con quý và chồng hiền', 'Tất được con quý và chồng hiền', '必当 = tất được')],
    'tk_nu_13': [('hưởng ân quang vinh', 'hưởng ân quang', '受恩光 — không thêm chữ "vinh"')],
    # ---- 论…格 / 论人… / 十等论 (卷一) ----
    'cg_03': [('Luận về cách Tả Phụ, Hữu Bật về chầu triều đình.', 'Luận về cách Tả Phụ, Hữu Bật chầu triều đình.', 'diễn đạt')],
    'cg_02_t': [('Ngoài hội sao Quyền lại thêm cát diệu', 'Hội tụ sao Quyền lại thêm cát diệu', '迎合权星 = hội hợp sao Quyền, không phải "ngoài"')],
    'cg_01_t': [('Phúc đức hợp đất lành', 'Phúc đức hợp đất cát (đất lành)', '吉 → cát theo quy ước của dự án')],
    'td_06': [('mang sát, tụ hợp,', 'mang sát, thượng cát tụ hợp,', '吉 → cát theo quy ước; nguyên văn 带杀上吉 tối nghĩa')],
    'ln_08_1': [('Chẳng làm điều tà vĩ', 'Chẳng làm điều tà vạy', '邪僻 = tà vạy')],
    'ln_10_1': [('Này: năm Dần, tháng Thân', 'Và: năm Dần, tháng Thân', '及 = và (trường hợp khác)')],
    'ln_10_3': [('Mệnh ngồi đất Không', 'Mệnh tọa đất Không [Không Vong]', '空乡 = vùng Không Vong')],
    'ln_13_1': [('Địa Kiếp, Địa Không, các sao Kỵ', 'Địa Kiếp, Địa Không, sao Hóa Kỵ', '忌宿 = sao Hóa Kỵ — dùng tên engine')],
    # ---- 论诸星同垣 (卷三) ----
    'ty_天府庙子丑未寅辰戌旺午酉地卯巳申亥无陷_01': [('Giáp, kỷ người đeo ấn vàng nơi lưng', 'Người sinh năm Giáp, Kỷ đeo ấn vàng nơi lưng', '甲己人 = người sinh năm Giáp, Kỷ — đợt dịch đảo trật tự từ và viết thường "kỷ"')],
    'ty_天府庙子丑未寅辰戌旺午酉地卯巳申亥无陷_02': [('Giáp, kỷ người quý bậc nhất phẩm', 'Người sinh năm Giáp, Kỷ quý bậc nhất phẩm', '甲人 = người sinh năm Giáp; đợt dịch chép thành "Giáp, kỷ người"')],
    'ty_太阳庙卯旺寅辰巳午陷子_04': [('Giáp người tuổi Canh, Tân, Đinh, Kỷ', 'Người sinh năm Canh, Tân, Đinh, Kỷ', 'đợt dịch chèn thừa chữ "Giáp" trước danh sách can (nguyên văn không có 甲)')],
    'ty_太阴庙亥子丑旺寅酉戌陷卯辰巳_01': [('Giáp người tuổi Bính, Đinh', 'Người sinh năm Bính, Đinh', 'đợt dịch chèn thừa chữ "Giáp" (nguyên văn 丙丁 không có 甲)')],
    'ty_太阳太阴拱照_07': [('Không Quyền thì Phú', 'Không quyền thì giàu', '不权则富 nói về quyền thế và giàu sang, không phải tên Hóa Quyền')],
    'ty_文曲庙巳酉丑地申子辰陷寅午戌_03': [('cùng Tham Lang, Ngọ, Sửu,', 'cùng Tham Lang ở Ngọ, Sửu,', '午丑 là địa chi của cung hạn'),
                                             ('Trong hạn đề phòng nỗi lo đuối nước', 'Vào hạn đề phòng nỗi lo chết đuối', '溺水 = chết đuối')],
    'ty_文昌文曲_07': [('người sinh năm Kỷ Tân Nhâm', 'người sinh năm Kỷ, Tân, Nhâm', 'thêm dấu phẩy giữa các can')],
    'ty_武曲庙辰戌丑未旺子午平巳亥无失陷_10': [('thêm sát và Kỵ', 'thêm sát tinh và Hóa Kỵ', '忌 = Hóa Kỵ — dùng tên engine')],
    'ty_贪狠庙辰戌丑未旺子午陷巳亥_01': [('gặp Linh Tinh, Hỏa Tinh cung tứ mộ', 'gặp Linh Tinh, Hỏa Tinh ở cung tứ mộ', 'thiếu chữ "ở"')],
    'ty_廉贞庙寅申利辰戌丑未陷巳亥_02': [('Tý lại công môn', 'tiểu lại công môn', 'lỗi gõ: 小吏 = tiểu lại')],
    'ty_巨门庙寅申卯酉旺子午巳亥陷辰戌_09': [('người Ất Tân Kỷ Bính', 'người sinh năm Ất, Tân, Kỷ, Bính', 'thêm "người sinh năm" và dấu phẩy'),
                                              ('Vì Lộc Giáp đến cung Dần, Mão có Kình Dương phá cách đấy thôi', 'Vì Lộc Tồn của người tuổi Giáp ở cung Dần, Mão có Kình Dương phá cách đấy thôi', '甲禄 = Lộc Tồn của người sinh năm Giáp (tại Dần); "Lộc Giáp" mơ hồ')],
    'ty_破军庙子午旺辰戌丑未陷卯酉_01': [('Quan phiên trong sạch hiển đạt tới Tam Công', 'Quan vị thanh hiển, đến Tam Công', '官资清显 = quan vị thanh hiển; "quan phiên" không phải từ'),
                                           ('người Đinh, Tỵ kém hơn; người Bính, Tuất chủ khốn', 'người Đinh, Tỵ [nguyên văn 丁巳 — nghi in sai 丁己] kém hơn; người Bính, Tuất [nguyên văn 丙戌 — nghi in sai 丙戊] chủ khốn', 'dịch đúng nguyên văn và ghi nghi lỗi in trong ngoặc')],
    'ty_擎羊庙辰戌丑未陷子午卯酉_09': [('cũng có hung của tai họa ương ma', 'cũng có hung họa tai ương', '灾殃之凶 = hung họa tai ương; 凶 → hung; bỏ chữ thêm "ương ma"')],
    'ty_擎羊庙辰戌丑未陷子午卯酉_14': [('chủ khi sinh ra đã bị hư tướng (sẹo, tật)', 'chủ người sinh ra bị phá tướng', 'bỏ chú thích thêm "(sẹo, tật)" không có trong nguyên văn')],
    'ty_天马_02': [('Còn đáng được phong tán', 'Còn đáng được phong tặng', '封赠 = phong tặng')],
    'ty_科权禄_07': [('Mạ giống tốt mà chẳng trổ đơm hoa', 'Mầm tốt mà chẳng trổ bông', '苗而不秀 = mầm mà không trổ bông; "Mạ giống" là lỗi gõ')],
}

# Sửa "cùng loại" trên mọi đoạn thoả điều kiện: (hàm chọn đoạn, chuỗi cũ, chuỗi mới, lý do, số lần mong muốn hoặc None = tuỳ ý)
SUA_THEO_DIEU_KIEN = [
    (lambda x: '孝服' in x['trich'] and 'tang phục' not in x['dich'], 'mặc tang phục', 'tang phục', '孝服 = tang phục (có tang sự)', None),
    (lambda x: '孝服' in x['trich'] and 'tang phục' not in x['dich'], 'Mặc phục', 'Tang phục', '孝服 = tang phục (có tang sự)', None),
    (lambda x: '孝服' in x['trich'] and 'tang phục' not in x['dich'], 'mặc phục', 'tang phục', '孝服 = tang phục (có tang sự)', None),
    (lambda x: '灾晦' in x['trich'] and '灾殃' not in x['trich'], 'tai ương', 'tai uế', '灾晦 = tai uế (khác 灾殃 = tai ương)', None),
    (lambda x: '减半论之' in x['trich'], 'Trừ nửa mà luận', 'luận giảm một nửa', 'thống nhất cách dịch 减半论之', None),
    (lambda x: '忌宿' in x['trich'] and 'sao Hóa Kỵ' not in x['dich'], 'là các hung tú', 'sao Hóa Kỵ', '忌宿 = sao Hóa Kỵ', None),
]


def main():
    r = json.load(open(F, encoding='utf-8'))
    bo = {x['id']: x for x in r['doan']}
    n = 0
    for id_, ds in SUA.items():
        x = bo[id_]
        for cu, moi, ly_do in ds:
            lan = x['dich'].count(cu)
            if lan == 0 and f'"{cu}" →' in x.get('dichGhiChu', ''):
                n += 1  # đã sửa từ lần chạy trước
                continue
            assert lan == 1, (id_, cu, lan)
            x['dich'] = x['dich'].replace(cu, moi)
            ghi_sua(x, cu, moi, ly_do)
            n += 1
    for chon, cu, moi, ly_do, mong in SUA_THEO_DIEU_KIEN:
        for x in r['doan']:
            if not x['dich'] or not chon(x) or f'"{cu}" →' in x.get('dichGhiChu', ''):
                continue
            lan = x['dich'].count(cu)
            if lan == 0:
                continue
            if mong is not None:
                assert lan == mong, (x['id'], cu, lan, mong)
            x['dich'] = x['dich'].replace(cu, moi)
            ghi_sua(x, cu, moi, ly_do)
            n += 1
    json.dump(r, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    open(F, 'a', encoding='utf-8').write('\n')
    print(f'đã sửa {n} chỗ')
    return 0


def ghi_sua(x, cu, moi, ly_do):
    x['dichGhiChu'] = (x.get('dichGhiChu', '') + ('; ' if x.get('dichGhiChu') else '') + f'{GHI} "{cu}" → "{moi}" ({ly_do})')


if __name__ == '__main__':
    sys.exit(main())
