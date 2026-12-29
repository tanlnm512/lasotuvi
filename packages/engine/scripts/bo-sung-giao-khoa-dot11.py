#!/usr/bin/env python3
"""Đợt 11 — LỚP GIÁO KHOA Tử Vi (ý nghĩa 12 cung + Thân, nguyên tắc Hán đối chiếu, xếp hạng sao): cắt máy, chỉ BỔ NGỮ CẢNH.

Nguồn (bản thảo đã lưu trong docs/tham-khao/raw/):
  · tuvisaigon.vn "Ý nghĩa 12 cung nhân bàn mà người học tử vi cần phải biết" (Minh Tuệ 2018 —
    raw/tu-vi-giao-trinh/tuvisaigon.vn/y-nghia-12-cung-….txt) — NGUỒN CHÍNH cho `theoCung`: mỗi cung một đoạn,
    cắt NGUYÊN VĂN câu tiếng Việt (mỗi cung ≥ 2 câu).
  · 《紫微斗數全書》 卷二 (zh.wikisource, revid 1963110 — raw/nguon-dot9/zh.wikisource.org/zi-wei-dou-shu-quan-shu-juan-2.wiki.txt)
    NGUỒN ĐỐI CHIẾU: mỗi chương cung (===一 命宫=== dòng 568 … ===十二父母=== dòng 1625) kết bằng dòng 斗君 — nguyên tắc
    Đẩu quân đi ngang cung đó → `nguyenTacHai` + `dich` do người dịch. Cung Thân không có chương riêng → cắt两句
    安身命例 (dòng 7–8: quy tắc an Mệnh/Thân theo tháng–giờ sinh).
  · xepHangSao: bảng 庙/旺/得地/利益/平和/不得地/落陷 cuối 安身命例 (卷二 dòng 517 — 7 mức, engine dùng đầy đủ ở
    data/tu-vi/do-sang.json) + 卷一 諸星問答論 (raw/tu-vi-co-thu/zi-wei-dou-shu-quan-shu-juan-1.wiki.txt, revid 13706661):
    廟旺/陷 quyết định sao có lực (dòng 262), vai trò chính tinh/cát/sát (紫微 帝座·主宰 dòng 217, 天機 善星 dòng 251,
    七殺 上將·惡曜 dòng 342). Giáo trình tuvisaigon.vn không chép độ sáng/xếp hạng sao.

Cắt MÁY từ bản thảo (mỗi trích assert đúng dòng + sha256) → in data/tu-vi/giao-khoa.json. KHÔNG bao giờ sửa tay file data.

Chạy:  python3 -I packages/engine/scripts/bo-sung-giao-khoa-dot11.py
"""
import hashlib
import json
import os

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
RAW = os.path.join(GOC, 'docs', 'tham-khao', 'raw')
F_GT = os.path.join(RAW, 'tu-vi-giao-trinh', 'tuvisaigon.vn', 'y-nghia-12-cung-nhan-ban-ma-nguoi-hoc-tu-vi-can-phai-biet.txt')
F_QS2 = os.path.join(RAW, 'nguon-dot9', 'zh.wikisource.org', 'zi-wei-dou-shu-quan-shu-juan-2.wiki.txt')
F_QS1 = os.path.join(RAW, 'tu-vi-co-thu', 'zi-wei-dou-shu-quan-shu-juan-1.wiki.txt')
F_RA = os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'giao-khoa.json')


def sha256(duong):
    return hashlib.sha256(open(duong, 'rb').read()).hexdigest()


def dong(duong, so):
    """Dòng 1-based của bản thảo (bỏ ký tự khoảng trắng toàn chiều ở hai đầu)."""
    return open(duong, encoding='utf-8').read().split('\n')[so - 1].strip().lstrip('\u3000').strip()


# ─── Tên 12 cung đúng thứ tự engine dùng (data/tu-vi/tu-vi.json anMenhThan.thuTu12Cung.tuMenh — THU_TU_12_CUNG của src/tu-vi/data.ts) ───
CUNG_12 = ['Mệnh', 'Phụ Mẫu', 'Phúc Đức', 'Điền Trạch', 'Quan Lộc', 'Nô Bộc', 'Thiên Di', 'Tật Ách', 'Tài Bạch', 'Tử Tức', 'Phu Thê', 'Huynh Đệ']
assert len(set(CUNG_12)) == 12

# ─── yNghia: câu cắt NGUYÊN VĂN từ giáo trình (dòng, [câu…]) — mỗi cung ≥ 2 câu ───
Y_NGHIA = {
    'Mệnh': (19, ['Là bản mệnh của con người, xem cung này để biết sang – hèn, thọ- yểu của một đời người từ khi sinh ra đến lúc về với cát bụi.',
                  'Đây là cung đại biểu nhất, mạnh nhất, chi phối toàn bộ cuộc đời.',
                  'Và bản thân nó cũng bị chi phối bởi tất cả các cung còn lại']),
    'Phụ Mẫu': (63, ['Thể hiện tình trạng mối quan hệ của cha mẹ đối với đương số, dù chính thức hay không chính thức.',
                     'Ngoài ra còn thể hiện một chút về cái sự thọ – yểu, sang – hèn, hình dang – tính tình của cha mẹ đương số.']),
    'Phúc Đức': (59, ['Thể hiện mối quan hệ của đương số với dòng tộc, tổ tiên, đặc biết thể hiện tình trạng âm phần (mồ mả) của cha ông tổ tiên.',
                      'Cung này là một cung rất đặc biệt, nó có tác dụng mạnh và rộng khắp, chi phối tất cả các cung trong lá số.',
                      'Bất luận là xem vấn đề gì đều phải xem xét cung Phúc Đức.']),
    'Điền Trạch': (55, ['Thể hiện tính trạng nhà cửa, đất đai ruộng vườn của đương số, nó có quan hệ mật thiết với cung Tài Bạch trong luận đoán.',
                        'Ngoài ra nó còn thể hiện quá trình tạo dựng điền sản cơ nghiệp, bất động sản trong suốt cuộc đời của đương số.',
                        'Luận đoán cung Điền Trạch không thể tách rời trong khi luận Hạn.']),
    'Quan Lộc': (51, ['Thể hiện tình trạng công danh, công việc, sự nghiệp, diễn biến thăng trầm trên đường hành sự của một đời người.',
                      'Nó là cung nằm trong quan hệ tam hợp chiếu với cung Mệnh nên đóng vai trò rất quan trọng trong giải đoán.']),
    'Nô Bộc': (47, ['Thể hiện mối quan hệ của tất cả các mối quan hệ giao tiếp với đương số trừ lục thân.',
                    'Nói chung, nó thể hiện tính trạng mối quan hệ xấu tốt của các mối quan hệ xã hội với đương số.']),
    'Thiên Di': (43, ['Thể hiện sự đi lại, xuất ngoại của đương số.',
                      'Nhưng đặc biệt vì nó có chính chiếu với cung Mệnh, cho nên nó có ảnh hưởng trực tiếp với cung mệnh, nó thể hiện cái môi trường hoạt động của đương số.']),
    'Tật Ách': (39, ['Thể hiện sự an nguy một đời người, sức khỏe, tai nạn, hung hiểm, tai ách, mất mát, đau thương…',
                     'Nói chung, là tất cả những vận hạn tốt xấu.',
                     'Cung này rất có quan hệ mật thiết với việc luận đoán vận Hạn.',
                     'Khi luận đoán vận hạn cần phải kết hợp chặt chẽ với cung Tật Ách để phán đoán.']),
    'Tài Bạch': (35, ['Thể hiện tình trạng về tài sản của đương số, cũng như cách thức tạo dựng tài sản của đương số và diễn biến tình trạng tài sản của đương số.',
                      'Cung Tài và Điền luôn song hành trong giải đoán, nên chú ý điều này.',
                      'Cung Tài là cung Tam Hợp với Mệnh cung, nên rất quan hệ trong quá trình luận đoán, cần được xem xét kỹ.']),
    'Tử Tức': (31, ['Thể hiện tình trạng về mối quan hệ giữa đương số và Con,kể cả chính thức hay không cùng huyết thống (con nuôi,con dị bào, con “lạc lòng”…)',
                    'ngoài ra còn thể hiện về tình trạng sinh nở nuôi dạy con cái,số con,và một đôi chút tương lai hình dáng,tính cách, cuộc đời của con cái trong đó.']),
    'Phu Thê': (27, ['Thể hiện tình trạng quan hệ vợ chồng của đương số, quan hệ chính thức hay không chính thức.',
                     'Đây cũng là nói đến mối quan hệ của người phối ngẫu, nhưng cũng là nơi thể hiện mối quan hệ nam nữ, thể hiện tình cảm nam nữ, thể hiện một phần dục vọng, ham muốn, tính trạng hôn nhân (sinh hoạt phòng the ) và một phần bóng dáng, tính tình cũng như cuộc đời của người phối ngẫu.']),
    'Huynh Đệ': (23, ['Thể hiện tình trạng mối quan hệ giữa đương số và anh chị em trong gia đình, kể cả không cùng huyết thống (cùng cha khác mẹ, anh chị em nuôi, kết nghĩa . . .)',
                      'và đôi khi trên một phương diện nào đó, nó thể hiện một chút về hình dáng, tính tình, cuộc sống của người huynh đệ ấy.',
                      'Tức là chỉ xem xét trên khía cạnh mối quan hệ tốt-xấu hòa hợp hay không, có trợ giúp được cho nhau hay không.']),
    'Thân': (67, ['Đây là một cung đặc biệt, nó không đóng cố định, tùy theo giờ sinh mà di chuyển trên sáu cung: Mênh – Phúc – Quan – Di – Tài – Phu Thê.',
                  'Cung Thân có phần quan trọng không kém cung Mệnh.',
                  'Nếu coi Mệnh là Thể, thì cung Thân là Dụng.',
                  'Khi con người mới sinh ra, khí Tiên Thiên còn mạnh thì cái chi phối của cung Thân chưa đáng kể, đến khi ta lớn dần lên, khí Tiên Thiên dần yếu đi, khí Hậu Thiên lớn mạnh lên thì cái sự chi phối cung thân này càng mạnh mẽ.',
                  'Tuy nhiên, cái lý vẫn không tách rời cung mệnh.',
                  'Dù trước hay sau cái tuổi 30 thì vẫn phải xem xét kỹ lưỡng cả hai cung Mệnh và Thân, chỉ khác là sự cân nhắc, gia giảm của người luận đoán mà thôi.']),
}
assert set(Y_NGHIA) == set(CUNG_12) | {'Thân'}, sorted(set(Y_NGHIA) ^ (set(CUNG_12) | {'Thân'}))

# ─── nguyenTacHai: nguyên văn Hán cắt từ chương cung tương ứng của 卷二 + dich — (dòng, Hán, dịch) ───
# 12 cung: dòng 斗君 kết mỗi chương cung (Mệnh: chương 一 命宫 kết dòng 1317–1318); Thân: không có chương cung → 安身命例 dòng 7–8.
NGUYEN_TAC_HAI = {
    'Mệnh': [(1317, '斗君，正月初一日管事，遇吉断吉，遇凶断凶，如太岁二限美，',
              'Đẩu quân nắm việc từ ngày mùng Một tháng Giêng: gặp cát đoán cát, gặp hung đoán hung, cùng xem với Thái tuế và hai hạn đẹp thế nào.'),
             (1318, '若斗君正月初一日值在某宫过度，逢凶杀也主其年有得失灾病官非，依月限断之。',
              'Nếu Đẩu quân ngày mùng Một tháng Giêng ngang qua cung nào, gặp hung sát cũng chủ năm ấy có được – mất, bệnh tật, quan phi — cứ theo tháng hạn mà đoán.')],
    'Phụ Mẫu': [(1658, '斗君过度逢吉父母吉利无灾伤，得安逸内外有喜。遇凶则父母不利。',
                 'Đẩu quân đi ngang qua gặp cát sao thì cha mẹ lành, không có tai họa thương tổn, được nhàn hạ, trong ngoài có điều vui. Gặp hung thì cha mẹ bất lợi.')],
    'Phúc Đức': [(1622, '斗君遇吉其年安静，逢杀不宁。',
                  'Đẩu quân gặp cát thì năm ấy yên ổn, gặp sát thì không yên.'),
                 (1623, '岁君大小限过，逢吉则享福，逢凶则劳力辛苦。',
                  'Tuế quân cùng đại hạn, tiểu hạn đi qua: gặp cát thì hưởng phúc, gặp hung thì nhọc nhằn khổ sở.')],
    'Điền Trạch': [(1593, '斗君过度遇吉星其年田产倍进，逢凶杀忌耗退败。',
                    'Đẩu quân đi ngang qua gặp cát sao thì năm ấy ruộng đất nhà cửa tăng gấp; gặp hung sát, Hóa Kỵ, Hao thì suy bại.')],
    'Quan Lộc': [(1547, '斗君遇吉其年月财官旺，逢凶忌财官不显达，有劳禄奔波。',
                 'Đẩu quân gặp cát thì năm, tháng ấy tài quan thịnh vượng; gặp hung, Hóa Kỵ thì tài quan không hiển đạt, chỉ có nhọc nhằn bôn ba.')],
    'Nô Bộc': [(1517, '斗君过度逢吉星则奴仆归顺。逢凶忌耗杀或恨主而走，或凶奴仆而招是非。',
               'Đẩu quân đi ngang qua gặp cát sao thì người dưới quyền quy thuận; gặp hung Kỵ Hao sát thì hoặc kẻ hận chủ bỏ đi, hoặc tôi tớ ác gây ra điều phiền phức.')],
    'Thiên Di': [(1490, '斗君过度遇吉动中吉，遇凶杀动中有口舌。',
                 'Đẩu quân đi ngang qua: gặp cát thì trong sự di chuyển có cát; gặp hung sát thì trong sự di chuyển có miệng tiếng.')],
    'Tật Ách': [(1463, '斗君遇吉身心安宁其年无灾。遇凶杀本生人有畏忌其年多灾。',
                 'Đẩu quân gặp cát thì thân tâm an lành, năm ấy không bệnh; gặp hung sát thì bản thân hay lo sợ, năm ấy nhiều tai ương.')],
    'Tài Bạch': [(1437, '斗君遇吉其月发财。遇凶恶空劫耗忌星其月损财，招口舌官非为财而逃。',
                 'Đẩu quân gặp cát thì tháng ấy phát tài; gặp hung ác, Không Kiếp, Hao, Kỵ thì tháng ấy hao tài, mang miệng tiếng quan phi vì tiền mà bỏ trốn.')],
    'Tử Tức': [(1405, '斗君在子女宫过度，逢吉子女昌盛，逢凶刑克或子破家。',
               'Đẩu quân ngang qua cung Tử Tức: gặp cát thì con cái thịnh vượng; gặp hung thì hình khắc hoặc con phá tán gia.')],
    'Phu Thê': [(1369, '斗君过度在妻宫逢吉星妻妾美无灾克，逢恶星妻妾有灾厄，又看人本命妻宫若克妻者的主其年刑伤妻妾，若不克者可断其年有灾。',
                'Đẩu quân ngang qua cung Thê (Phu Thê): gặp cát sao thì vợ chồng đẹp mà không có tai họa xung khắc; gặp ác sao thì vợ chồng có tai ương; lại xem cung thê của lá số gốc — nếu có khắc vợ thì chủ năm ấy hình thương vợ (chồng), nếu không khắc thì có thể đoán năm ấy chỉ có tai ương.')],
    'Huynh Đệ': [(1343, '斗君逢在兄弟宫过度，逢吉星兄弟一年和睦，逢凶杀有刑者不见刑主有兄弟争斗。',
                 'Đẩu quân ngang qua cung Huynh Đệ: gặp cát sao thì anh em một năm hòa thuận; gặp hung sát có hình (xung khắc) thì không thấy chủ hình mà có anh em tranh đấu.')],
    'Thân': [(7, '大抵人命俱从寅上起正月，顺数至本生月止，又自人生月起子时逆至本生时安命，顺至本生时安身。',
             'Nói chung mệnh đều lấy cung Dần khởi tháng Giêng, đếm thuận đến tháng sinh dừng; lại từ tháng sinh khởi Tý đếm ngược đến giờ sinh để an Mệnh, đếm thuận đến giờ sinh để an Thân.'),
             (8, '假如正月生子时就在寅宫安身命，丑时逆转丑安命，顺去卯安身，寅时逆转子安命，顺至辰安身，',
              'Ví dụ sinh tháng Giêng giờ Tý thì an cả Mệnh lẫn Thân ở cung Dần; giờ Sửu quay ngược an Mệnh ở Sửu, đếm thuận an Thân ở Mão; giờ Dần quay ngược an Mệnh ở Tý, đếm thuận an Thân ở Thìn.')],
}
assert set(NGUYEN_TAC_HAI) == set(CUNG_12) | {'Thân'}

# chương cung tương ứng trong 卷二 (chỉ để ghi rõ nguồn; Mệnh = chương 一 命宫, …, Thân = không có chương riêng)
CHUONG_JUAN2 = {'Mệnh': '一 命宫', 'Huynh Đệ': '二兄弟', 'Phu Thê': '三妻妾', 'Tử Tức': '四子女', 'Tài Bạch': '五财帛', 'Tật Ách': '六疾厄',
                'Thiên Di': '七迁移', 'Nô Bộc': '八奴仆', 'Quan Lộc': '九官禄', 'Điền Trạch': '十田宅', 'Phúc Đức': '十一福德', 'Phụ Mẫu': '十二父母'}
assert dong(F_QS2, 568) == '===' + CHUONG_JUAN2['Mệnh'] + '==='
assert dong(F_QS2, 1320) == '===' + CHUONG_JUAN2['Huynh Đệ'] + '==='
assert dong(F_QS2, 1625) == '===' + CHUONG_JUAN2['Phụ Mẫu'] + '==='

# ─── xepHangSao: bảng 7 mức sáng (卷二 dòng 517) + 廟旺/陷 quyết định lực sao + vai trò chính tinh/cát/sát (卷一 諸星問答論) ───
XEP_HANG_TRICH = [
    ('toanThuJuan2', 517, '|   |庙       |旺       |得地     |利益     |平和     |不得地   |落陷     |',
     'Bảng xếp hạng sao theo cung (chi): các cột là 7 mức sáng 庙 (Miếu), 旺 (Vượng), 得地 (Đắc Địa), 利益 (Lợi Ích), 平和 (Bình Hòa), 不得地 (Bất Đắc Địa), 落陷 (Lạc Hãm) — 4 mức chính Miếu / Vượng / Đắc / Hãm của engine ứng với 庙 / 旺 / 得地 / 落陷.'),
    ('toanThuJuan1', 219, '俱看在廟旺之鄉否，有何吉凶之守照。如廟旺化吉甚妙，陷又化凶甚凶。',
     'Cùng xem xem có ở xứ Miếu/Vượng hay không, có cát hung nào giữ chiếu: ở Miếu/Vượng mà hóa cát thì rất đẹp, ở Hãm lại hóa hung thì rất xấu.'),
    ('toanThuJuan1', 262, '其在廟旺有力，陷地無力。',
     'Sao ở Miếu/Vượng thì có lực, ở Hãm thì vô lực — đây là lý do phải xét mức sáng khi đánh giá sao.'),
    ('toanThuJuan1', 217, '答曰：紫微屬土，乃中天之尊星為帝座，主掌造化樞機，人生主宰。',
     'Chính tinh thủ cung như Tử Vi: là tôn tinh giữa trời, làm Đế tọa, nắm máy Tạo Hóa, là chủ tể của cuộc đời (hạng chính tinh chủ cung).'),
    ('toanThuJuan1', 251, '答曰：天機屬木，南斗第三益算之善星也。',
     'Cát tinh: Thiên Cơ là "thiện tinh" (sao lành) thứ ba của Nam Đấu — sách gọi các sao cát bằng 善星/福星.'),
    ('toanThuJuan1', 342, '乃斗中之上將，實成敗之孤辰。',
     'Sát tinh như Thất Sát: là thượng tướng trong Đấu, thật là cô thần của thành – bại.'),
    ('toanThuJuan1', 342, '乃數中之惡曜，實非善星也。',
     'Thất Sát là ác diệu trong số học, thật không phải sao lành — sách gọi nhóm sát bằng 惡曜/殺星.'),
]

# ─── assert từng trích đúng dòng (chặn sửa tay data) ───
dong_gt = {}
theo_cung = {}
for cung in CUNG_12 + ['Thân']:
    so_gt, cac_cau = Y_NGHIA[cung]
    for cau in cac_cau:
        assert cau in dong(F_GT, so_gt), (cung, so_gt, cau[:60])
    dong_gt[cung] = so_gt
    dong_hai = []
    cac_han, cac_dich = [], []
    for so, han, dich in NGUYEN_TAC_HAI[cung]:
        assert han in dong(F_QS2, so), (cung, so, han[:40])
        cac_han.append(han)
        cac_dich.append(dich)
        dong_hai.append(so)
    assert len(cac_han) >= 1 and len(cac_cau) >= 2, cung
    theo_cung[cung] = {'yNghia': cac_cau, 'nguyenTacHai': cac_han, 'dich': cac_dich}
    theo_cung[cung]['chương'] = CHUONG_JUAN2.get(cung, '(không có chương cung riêng — cắt từ 安身命例: quy tắc an Mệnh/Thân theo tháng–giờ sinh)')

mo_ta, dich_xhs, trich_tu, dong_xhs = [], [], [], []
for nguon, so, han, dich in XEP_HANG_TRICH:
    f = F_QS2 if nguon == 'toanThuJuan2' else F_QS1
    assert han in dong(f, so), (nguon, so, han[:40])
    mo_ta.append(han)
    dich_xhs.append(dich)
    trich_tu.append({'nguon': nguon, 'dòng': so})
    dong_xhs.append({'nguon': nguon, 'dòng': so})

data = {
    'source': 'Lớp giáo khoa Tử Vi — ý nghĩa 12 cung + Thân (bổ ngữ cảnh, KHÔNG tham gia tính toán). Ý nghĩa từng cung cắt nguyên văn từ giáo trình tuvisaigon.vn '
              '"Ý nghĩa 12 cung nhân bàn mà người học tử vi cần phải biết" (Minh Tuệ, https://tuvisaigon.vn/y-nghia-12-cung-nhan-ban-ma-nguoi-hoc-tu-vi-can-phai-biet.html; '
              'raw/tu-vi-giao-trinh/tuvisaigon.vn/…y-nghia-12-cung….txt). Nguyên tắc Hán từng cung (`nguyenTacHai` + `dich`) cắt từ 《紫微斗數全書》 卷二 '
              '(https://zh.wikisource.org/wiki/紫微斗數全書/卷二 revid 1963110; raw/nguon-dot9/zh.wikisource.org/zi-wei-dou-shu-quan-shu-juan-2.wiki.txt): dòng 斗君 kết mỗi chương cung '
              '===' + ' / ==='.join(CHUONG_JUAN2[c] for c in CUNG_12) + '===; cung Thân không có chương riêng → cắt两句 安身命例 (dòng 7–8, quy tắc an Mệnh/Thân). '
              '`xepHangSao`: bảng 庙/旺/得地/利益/平和/不得地/落陷 cuối 安身命例 của 卷二 (dòng 517) + 《紫微斗數全書》 卷一 諸星問答論 '
              '(https://zh.wikisource.org/wiki/紫微斗數全書/卷一 revid 13706661; raw/tu-vi-co-thu/zi-wei-dou-shu-quan-shu-juan-1.wiki.txt). Đợt 11, 28/12/2026.',
    'methodFlag': 'CUT-MAY-FROM-RAW',
    'quyUoc': ['giáo khoa chỉ BỔ NGỮ CẢNH (hiển thị trước phần luận); không tham gia tính toán'],
    'nguon': {
        'giaoTrinh': {'ten': 'Ý nghĩa 12 cung nhân bàn mà người học tử vi cần phải biết (tuvisaigon.vn, Minh Tuệ)',
                      'file': os.path.relpath(F_GT, GOC), 'url': 'https://tuvisaigon.vn/y-nghia-12-cung-nhan-ban-ma-nguoi-hoc-tu-vi-can-phai-biet.html',
                      'dòng': dong_gt, 'sha256': sha256(F_GT)},
        'toanThuJuan2': {'ten': '《紫微斗數全書》 卷二 — chương 12 cung (dòng 斗君) + 安身命例',
                         'file': os.path.relpath(F_QS2, GOC), 'url': 'https://zh.wikisource.org/wiki/紫微斗數全書/卷二', 'revid': '1963110',
                         'chương': CHUONG_JUAN2, 'dòng': {c: [x[0] for x in NGUYEN_TAC_HAI[c]] for c in CUNG_12 + ['Thân']},
                         'sha256': sha256(F_QS2)},
        'toanThuJuan1': {'ten': '《紫微斗數全書》 卷一 諸星問答論 (đối chiếu cho xepHangSao)',
                         'file': os.path.relpath(F_QS1, GOC), 'url': 'https://zh.wikisource.org/wiki/紫微斗數全書/卷一', 'revid': '13706661',
                         'dòng': [x[1] for x in XEP_HANG_TRICH if x[0] == 'toanThuJuan1'], 'sha256': sha256(F_QS1)},
    },
    'theoCung': theo_cung,
    'xepHangSao': {'moTa': mo_ta, 'dich': dich_xhs, 'tríchTu': trich_tu,
                   'ghiChu': 'Giáo trình tuvisaigon.vn (nguồn chính của theoCung) không chép độ sáng/xếp hạng sao; bảng 7 mức của 《全書》 卷二 安身命例 (dòng 517) khớp data/tu-vi/do-sang.json '
                             '(Miếu/Vượng/Đắc/Lợi/Bình/Bất/Hãm); 4 mức chính Miếu/Vượng/Đắc/Hãm = 庙/旺/得地/落陷. 諸星問答論 (卷一): sao ở 廟旺 có lực, 陷 vô lực (dòng 262); vai trò sao — chính tinh chủ cung '
                             '(紫微 帝座·主宰, dòng 217), cát tinh (天機 善星, dòng 251), sát tinh (七殺 上將·惡曜·非善星, dòng 342). Giáo khoa chỉ bổ ngữ cảnh.'},
}
assert list(data['theoCung']) == CUNG_12 + ['Thân']       # 13 khóa, đúng thứ tự THU_TU_12_CUNG + 'Thân'
assert set(data['xepHangSao']['moTa']) and len(data['xepHangSao']['moTa']) == len(data['xepHangSao']['dich']) == len(data['xepHangSao']['tríchTu'])

json.dump(data, open(F_RA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(F_RA, 'a', encoding='utf-8').write('\n')
print(f"ghi {os.path.relpath(F_RA, GOC)}: 13 khóa theoCung ({len(CUNG_12)} cung + Thân) · {sum(len(v['yNghia']) for v in theo_cung.values())} câu yNghia · "
      f"{sum(len(v['nguyenTacHai']) for v in theo_cung.values())} trích Hán · xepHangSao {len(mo_ta)} trích")
