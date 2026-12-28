#!/usr/bin/env python3
# [đợt 6 — công cụ kiểm của phiên chính, đã dùng để kiểm 550 bản dịch] Bảng sửa bản dịch sau khi phiên chính đọc đối chiếu (mỗi sửa assert chuỗi cũ xuất hiện đúng 1 lần, ghi dichGhiChu; chạy lại vô hại). Chạy SAU khi gộp, TRƯỚC khi --sinh.
# (đường dẫn cứng theo máy lập bảng; chạy với python3 -I)
"""Sửa bản dịch sau khi phiên chính đọc đối chiếu — mỗi sửa có assert chuỗi cũ xuất hiện đúng 1 lần và ghi `dichGhiChu`.
Chạy SAU khi gộp đợt dịch (tu-vi-luan-gop-dich.py), TRƯỚC khi sinh data (--sinh)."""
import json
import sys

F = '/Users/tanle/Projects/tu-binh/docs/tham-khao/tu-vi-luan-co-thu-dot6.json'
GHI = '[sửa phiên chính sau khi đọc đối chiếu nguyên văn]'

# id → [(chuỗi cũ trong dich, chuỗi mới, lý do)]
SUA = {
    'm_van_天梁': [('hóa Ân của Nam Đẩu', 'hóa Ấm của Nam Đẩu', '蔭 là "ấm" (Thiên Lương hóa Ấm), không phải "ân"')],
    'm_van_破军': [('thích đánh bạc, bắn chim, săn bắt', 'thích bắt chim, săn thú', '博禽捕猎 = bắt chim, săn thú; 博 ở đây không phải cờ bạc')],
    'h_24_化权': [('Tiểu hạn gặp thì không có gì là không lành', 'Tiểu hạn gặp thì không có gì không cát', '无有不吉 — 吉 dịch là cát theo quy ước')],
    'l_that_sat_trung_phung': [('Lưu Dương, Lưu Đà', 'Lưu Kình, Lưu Đà', '流羊/流陀 = sao Lưu Kình, Lưu Đà theo tên engine')],
    'm_nu_贪狼': [('nhiều điều tốt lành', 'nhiều cát lợi', '吉利 — 吉 dịch là cát theo quy ước')],
    'm_han_天梁': [('Việc làm mưu cầu càng hanh thông', 'Việc làm mưu cầu càng cát hanh thông', '吉昌 — 吉 dịch là cát theo quy ước')],
    'm_van_七杀': [('Gặp ác diệu nơi đất sinh của sao', 'Gặp hung diệu nơi đất sinh của sao', '凶曜 — 凶 dịch là hung theo quy ước')],
    'h_28_陀罗': [('hình khắc, chiêu họa', 'hình khắc, rước hung họa', '招凶 — 凶 dịch là hung theo quy ước')],
    'h_09_贪狼': [('Địa Không (Không Vong)', 'Không Vong [tuần không, đất trống]', '空亡 là khái niệm không vong, không hẳn là sao Địa Không')],
    'm_van_陀罗': [('nhà sư, đạo sĩ thì lành,', 'nhà sư, đạo sĩ thì cát lợi,', '吉利 — 吉 dịch là cát theo quy ước')],
    'h_21_禄存_2': [('đây là sao dẫn tới điều lành', 'đây là sao đưa tới điều cát', '迪吉星 — 吉 dịch là cát theo quy ước')],
    'h_11_天相_1': [('cũng coi là lành', 'cũng coi là cát lợi', '也作吉利 — 吉 dịch là cát theo quy ước')],
    'h_03_太阳_1': [('tổn thương vợ, chẳng lành', 'tổn thương vợ, bất cát', '傷妻不吉 — 不吉 = bất cát theo quy ước'),
                   ('Nữ mệnh gặp chẳng lành', 'Nữ mệnh gặp thì bất cát', '女命逢之不吉 — 不吉 = bất cát theo quy ước')],
    'h_07_天府': [('bốn phương chẳng thiếu thiếu gì', 'bốn phương chẳng thiếu gì', 'chữ "thiếu" viết lặp')],
    'h_16_文曲': [('nhất định thuộc chín tầng lớp thuật sĩ', 'nhất định là thuật sĩ bạn hạ (chín dòng)', '九流術士 = thuật sĩ hạng chín dòng'),
                  ('chức đến hầu, bá', 'chức đến hầu bá', '侯伯 = hầu bá, không tách dấu phẩy')],
    'm_han_铃星': [('Giữ đắc hai hạn (đại hạn, tiểu hạn) tất sinh điên cuồng', 'Tọa thủ hoặc lâm vào hai hạn (đại hạn, tiểu hạn) thì tất điên cuồng', '守临 = tọa thủ hoặc lâm vào, không phải "giữ đắc"')],
    'm_han_地劫': [('sát tinh đắc đến', 'sát tinh lâm đến', '临 = lâm đến')],
    'm_han_天空_2': [('Địa Kiếp, Địa Không đắc đến', 'Địa Kiếp, Địa Không lâm đến', '临 = lâm đến')],
    'm_van_天伤': [('giữ đắc hai hạn (đại hạn, tiểu hạn) gặp Thái Tuế', 'tọa thủ hoặc lâm vào hai hạn (đại hạn, tiểu hạn) gặp Thái Tuế', '守临 = tọa thủ hoặc lâm vào')],
    'm_van_天使': [('Thái Tuế cùng đắc đến', 'Thái Tuế cùng lâm đến', '俱临 = cùng lâm đến')],
    'm_han_天使': [('Thiên Sứ đắc đến hạn', 'Thiên Sứ lâm đến hạn', '限临 = lâm đến hạn')],
    'm_van_天马': [('Hóa Lộc chiếu đắc', 'Hóa Lộc chiếu đến', '照临 = chiếu đến')],
    'm_han_天马': [('Thiên Mã đắc đến hạn', 'Thiên Mã lâm đến hạn', '临限 = lâm đến hạn')],
    'm_van_化禄': [('sao ác đắc đến', 'sao ác lâm đến', '来临 = lâm đến')],
    'm_nu_化权': [('Thêm cát chiếu đắc', 'Thêm cát chiếu đến', '加临 = thêm chiếu đến')],
    'm_han_化权': [('Tham Lang đắc đến', 'Tham Lang lâm đến', '临 = lâm đến')],
    'm_van_化忌': [('cùng Thái Tuế giao đắc', 'cùng Thái Tuế cùng đến', '交临 = cùng lâm đến'),
                  ('khẩu thiện cũng không sao', 'khẩu thiệt cũng không sao', '口舌 = khẩu thiệt')],
    'm_han_陀罗': [('Giáp Thân cung, giáp cung Mệnh có Đà La, Kình Dương', 'Bị Đà La, Kình Dương kẹp hai bên Thân cung, cung Mệnh', '夹身夹命 = bị kẹp ở Thân cung, cung Mệnh'),
                  ('Át khiến một giấc mộng vào Nam Kha', 'Ắt có một giấc mộng vào Nam Kha', '须教 = ắt khiến')],
    'm_nu_破军': [('khắc hại người chồng lành chẳng phải một lần', 'khắc hại chồng chẳng phải một lần', '良人 = chồng'),
                  ('bắt phải khóc than bi thương qua sớm hôm', 'ắt phải khóc than bi thương qua sớm hôm', '须教 = ắt khiến')],
    'm_han_文昌': [('Sao Văn Xương trong thanh bậc nhất', 'Sao Văn Xương thanh cao bậc nhất', 'ngắt câu: 最为清 / 斗数之中第二星')],
    'm_nam_文曲': [('trượng phu đắc đây chịu ấn chương vàng', 'trượng phu được nó thì nhận ấn vàng', 'đắc = được')],
    'm_nam_左辅': [('có thể hàng phúc', 'có thể giáng phúc', '降福 = giáng phúc')],
    'm_van_右弼': [('cũng hàng phúc', 'cũng giáng phúc', '降福 = giáng phúc')],
    'm_van_禄存': [('cũng hàng phúc tiêu tai', 'cũng giáng phúc tiêu tai', '降福 = giáng phúc'),
                  ('Người ấy trưởng thành, cần mẫn giữ mình, tâm từ bi', 'Người già dặn, chín chắn, tâm từ bi', '老成持重 = già dặn chín chắn'),
    ],
    'm_han_禄存': [('hạn đổ, năm ấy vào cõi mộ (qua đời)', 'hạn sụp đổ, năm ấy vào mồ (qua đời)', 'diễn đạt')],
    'm_menh_han_魁钺': [('người thường đắc đây đủ tiền của, quan lại gặp đây được thăng chức cao', 'người thường được nó đủ tiền của, quan lại gặp nó được thăng chức cao', 'đắc = được')],
    'm_nam_右弼': [('Hữu Bật là sao tể tướng trên trời', 'Hữu Bật là sao Thượng Tể của Thiên Cơ', '天机上宰星 = sao Thượng Tể của Thiên Cơ')],
    'm_van_天马': [('cực kỵ Trách Lộ Không Vong', 'cực kỵ Tiết Lộ Không Vong', '截路 = Tiết Lộ (thống nhất thuật ngữ với bản dịch cung Phu Thê)')],
    'm_van_化科': [('chỉ ghét Trách Lộ Không Vong', 'chỉ ghét Tiết Lộ Không Vong', '截路 = Tiết Lộ')],
    'h_01_紫微_1': [('Thiên Tướng mà Lộc Tồn, Thiên Mã giao tráng', 'Thiên Tướng mà Lộc Tồn, Thiên Mã giao trì', '交馳 = giao trì; lỗi gõ'),
                   ('tất định làm lại nhỏ (viên chức hèn)', 'tất định làm kẻ lại nhỏ (viên chức hèn)', '胥吏 = kẻ lại nhỏ; diễn đạt'),
                   ('chủ bàn là tôi không trung', 'chủ luận là tôi không trung', '之論 = luận; lỗi gõ')],
    'h_03_太阳_1': [('Họp Linh Tinh, Thiên Hình, Hóa Kỵ vào hạn', 'Hội Linh Tinh, Thiên Hình, Hóa Kỵ vào hạn', '與…集限 = hội; lỗi gõ')],
    'h_12_天梁_1': [('hóa khí là Âm (che chở)', 'hóa khí là Ấm (che chở)', '蔭 = ấm, thống nhất với m_van_天梁'),
                   ('âm phù cho thân', 'ấm phủ cho thân', '蔭於身'),
                   ('hóa khí là Âm, là Thọ', 'hóa khí là Ấm, là Thọ', '蔭 = ấm')],
    'h_12_天梁_2': [('hóa Âm, danh là Diên Thọ', 'hóa Ấm, danh là Diên Thọ', '化蔭 = hóa Ấm')],
    'h_15_文昌_2': [('Thái Dương âm phù, phúc tụ', 'Thái Dương ấm phủ, phúc tụ', '蔭 = ấm')],
    'h_13_七杀_1': [('ở Địa Không (Không Vong), phạm Thiên Hình', 'ở Không Vong, phạm Thiên Hình', '空亡 là khái niệm không vong, không hẳn là sao Địa Không')],
    'h_17_文昌_文曲_2': [('mà thuộc chín tầng lớp thạo thuật số', 'mà là kẻ làm nghề thuật số bạn hạ (chín dòng)', '九流工數術 = nghề thuật số hạng chín dòng')],
}


def main():
    r = json.load(open(F, encoding='utf-8'))
    bo = {x['id']: x for x in r['doan']}
    n = 0
    for id_, ds in SUA.items():
        x = bo[id_]
        for cu, moi, ly_do in ds:
            # gộp lại đợt dịch sẽ ghi đè dich từ file đợt → mỗi lần chạy vẫn áp dụng nếu chuỗi cũ còn trong dich
            lan = x['dich'].count(cu)
            if lan == 0 and f'"{cu}" →' in x.get('dichGhiChu', ''):
                n += 1  # đã sửa từ lần chạy trước
                continue
            assert lan == 1, (id_, cu, lan)
            x['dich'] = x['dich'].replace(cu, moi)
            if f'"{cu}" →' not in x.get('dichGhiChu', ''):
                x['dichGhiChu'] = (x.get('dichGhiChu', '') + ('; ' if x.get('dichGhiChu') else '') + f'{GHI} "{cu}" → "{moi}" ({ly_do})')
            n += 1
    json.dump(r, open(F, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    open(F, 'a', encoding='utf-8').write('\n')
    print(f'đã sửa {n} chỗ')
    return 0


if __name__ == '__main__':
    sys.exit(main())
