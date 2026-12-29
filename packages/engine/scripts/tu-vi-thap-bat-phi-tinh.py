#!/usr/bin/env python3
"""Đợt 9 — LÁ SỐ 十八飛星 (Thập Bát Phi Tinh, dòng 照膽經 của 《紫微斗數》續道藏本) — cắt máy nguyên văn các câu 例 → data JSON.

Nguồn (bản thảo đã lưu trong docs/tham-khao/raw/):
  · 《紫微斗數》續道藏本 (zh.wikisource, pageid 254072, revid 11135824 — raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt):
    mục 照膽經四言十八飛星直指序 (dòng 191–331): 十二宮分 · 四星分宮 · 歌 · 起紫微/杖/刑/哭例 · 安命/身例 · 大限/小運例 · 十干陰陽 ·
    三台/八座/龍池/鳳閣 · 九吉/凶星入廟例.
  · 《紫微斗數》明刊本 (ctcwri.org CH0856 卷一 — raw/nguon-dot9/ctcwri.org/CH0856-1-ziwei-doushu-juan1.big5.txt, đã chuyển UTF-8):
    cùng mục (dòng 209–279 — bản in có đủ câu 安身例 mà bản Đạo Tạng đứt), 12 cung đánh số 一…十二 (dòng 381–756),
    bảng 廟地 mỗi sao (dòng 850–1214: 屬/象/chi 廟) + bảng 廟旺 tóm tắt (dòng 1293–1335) + thơ 天虛 (830) / 天姚 (1234).

Cắt MÁY (mỗi dòng đọc đúng số dòng, kèm assert, hai bản đối chiếu chéo) → in packages/engine/data/tu-vi/thap-bat-phi-tinh.json.
KHÔNG bao giờ sửa tay file data. Biến thể hai bản / lỗi chữ bản in ghi đủ vào bienThe.

Chạy:  python3 -I packages/engine/scripts/tu-vi-thap-bat-phi-tinh.py
"""
import hashlib
import json
import os

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
RAW = os.path.join(GOC, 'docs', 'tham-khao', 'raw')
F_DT = os.path.join(RAW, 'tu-vi-co-thu', 'zi-wei-dou-shu.wiki.txt')                                  # bản Đạo Tạng (wikisource)
F_IN = os.path.join(RAW, 'nguon-dot9', 'ctcwri.org', 'CH0856-1-ziwei-doushu-juan1.big5.txt')        # bản in (đã UTF-8)
F_RA = os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'thap-bat-phi-tinh.json')

CHI_VI = list('子丑寅卯辰巳午未申酉戌亥')
CHI_VIET = dict(zip(CHI_VI, ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']))
CHI_HAN = {v: k for k, v in CHI_VIET.items()}


def sha256(duong):
    return hashlib.sha256(open(duong, 'rb').read()).hexdigest()


def dong(duong, so):
    """Dòng 1-based (bỏ khoảng trắng hai đầu)."""
    return open(duong, encoding='utf-8').read().split('\n')[so - 1].strip()


def doc(duong, so, dau=None, nguon=''):
    d = dong(duong, so)
    if dau is not None:
        assert d.startswith(dau), (nguon, so, d[:80])
    return d


# ═══════════ 1. các câu 例 — cắt bản Đạo Tạng + đối chiếu từng câu với bản in ═══════════
V = [   # (dòng DT, đầu câu DT, dòng IN, đầu câu IN)
    (191, '照膽經四言十八飛星直指序', 207, '照膽經四言十八飛星直指序'),
    (193, '十二宮分', 209, '十二宮分'),
    (195, '紫微，天虛，天貴，天印，天壽恤天，紅鸾，天庫，天貫，文昌，天福，天祿', 211, '紫微，天虛，天貴，天印，天壽卹天，紅鸞，天庫，天貫，文昌，天福，天'),
    (197, '四星分宮', 213, '四星分宮'),
    (199, '天杖，天異，毛頭，天刃，天姚在丑順行，天刑在酉順行，天哭合太歲。', 215, '天杖，天異，毛頭，天刃，天姚在丑順行，天刑在酉順行，天哭合太歲。'),
    (207, '凶十八星於十二宮歌', 223, '凶十八星於十二宮歌'),
    (209, '子行起正逆向行，數至生月便安杖。', 225, '子行起正逆向行，數至生月便安杖。'),
    (211, '異毛刃逆杖後隨，生年合處哭星傍。', 227, '異毛刃逆杖後隨，生年合處哭星傍。'),
    (213, '杖星宮裹起生時，順數卯處安命之。', 229, '杖星宮裹起生時，順數卯處安命之。'),
    (215, '單從杖上起初一，不問陰陽男女逆。', 231, '單從杖上起初一，不問陰陽男女逆。'),
    (217, '兩日之半行一宮，數至生日身宮住。', 233, '兩日之半行一宮，數至生日身宮住。'),
    (219, '又從未上順數子，遇著生年便布紫。', 235, '又從未上順數子，遇著生年便布紫。'),
    (221, '虛貴印壽逆相逐，空鸾庫貫文福祿。', 237, '虛貴印壽逆相逐，空鸞庫貫文福祿。'),
    (223, '刑酉姚丑皆順行，數至生月是其星。', 239, '刑酉姚丑皆順行，數至生月是其星。'),
    (225, '群星依此各排定，禍福從頭論重輕。', 241, '群星依此各排定，禍福從頭論重輕。'),
    (227, '起紫微例', 243, '起紫微例'),
    (229, '凡起紫微、虛、實、印、壽、空、鸾、庫、貫、文、福、祿，並從未上起子，順數至本人生年，安紫逆數，一宮安一星假。如人命寅年生',
     245, '凡起紫微、虛、實、印、壽、空、鸞、庫、貫、文、福、祿，並從未上起子，順數至本人生年，安紫逆數，一宮安一星假。如人命寅年生，從未一起子，順數至酉，起紫逆布虛，貴、印倣此。'),
    (231, '起天杖例', 247, '起天杖例'),
    (233, '凡起天杖、異、毛、刃，並從子上起正月，逆數至本人生月安杖，逆布異、毛、刃。', 249, '凡起天杖、異、毛、刃，並從子上起正月，逆數至本人生月安杖，逆布異、毛、刃。'),
    (235, '假如正月生人，在子上安杖，亥上安異，戌上安毛，酉上安刃。', 251, '假如正月生人，在子上安杖，亥上安異，戌上安毛，酉上安刃。'),
    (237, '起天刑例', 253, '起天刑例'),
    (239, '凡起天刑，從酉上起，正月順數，至本人生月安天刑。', 255, '凡起天刑，從酉上起，正月順數，至本人生月安天刑。'),
    (241, '起天哭例', 257, '起天哭例'),
    (243, '凡起天哭，與本人生年相合，安哭。子與丑合，如子年生人，丑上安哭。', 259, '凡起天哭，與本人生年相合，安哭。子與丑合，如子年生人，丑上安哭。'),
    (245, '安命例', 261, '安命例'),
    (247, '凡從仗星順數，本人生時是印時，則從子上起申，順數至未逢卯，便是命官。', 263, '凡從仗星順數，本人生時是印時，則從子上起申，順數至未逢卯，便是命官。'),
    (249, '安身例', 265, '安身例'),
    (251, '從杖上逆數，一宮兩日半，五日二宮，數至本人生日安身，不分男女皆逆。如遇初三、十三、二十三、初八、十八、二十八，此六日午時',
     267, '從杖上逆數，一宮兩日半，五日二宮，數至本人生日安身，不分男女皆逆。如遇初三、十三、二十三、初八、十八、二十八，此六日午時，不過宮未時過宮。'),
    (253, '起大限例', 269, '起大限例'),
    (255, '陽男陰女，從命宮順數，十年行一宮；陰男陽女，從申宮逆數，十年行一宮。', 271, '陽男陰女，從命宮順數，十年行一宮；陰男陽女，從申宮逆數，十年行一宮。'),
    (257, '起小運例', 273, '起小運例'),
    (259, '陽男陰女，從申宮逆數，一年一宮，陰男陽女，從命宮身，數，一年一宮。', 275, '陽男陰女，從申宮逆數，一年一宮，陰男陽女，從命宮身，數，一年一宮。'),
    (261, '十乾所屬陰陽', 277, '十干所屬陰陽'),
    (263, '甲丙戊庚王屬陰，乙丁己辛癸屬陽。', 279, '甲丙戊庚王屬陰，乙丁己辛癸屬陽。'),
    (297, '三台入座', None, None),
    (301, '三台星，凡男女，肩戌上起，正月順數，至本人生月止；起初一數至本人生日是也。', None, None),
    (303, '八座星，凡男女，自辰上起，正月順數，至本人生月止；起恤一數至本人生日是也。', None, None),
    (309, '龍池，凡男女生於辰上，起子時順數，至本人生時是也。', None, None),
    (311, '鳳閣，凡男女又於戌上，起子時逆數，至本人生時是也。', None, None),
    (325, '九吉星入廟例', None, None),
    (327, '紫、文、紅、貴、福、綠、印、壽、庫', None, None),
    (329, '九凶星入廟例', None, None),
    (331, '刑、異、刃、杖、虛、哭、毛、姚', None, None),
    (201, '順排流年例', 217, '順排流年例'),
    (205, '一太歲，二太陽，三喪門，四太陰，五官符，六死符，七歲破，八龍德，九白虎，十福星，十一吊客，十二病符。',
     221, '一太歲，二太陽，三喪門，四太陰，五官符，六死符，七歲破，八龍德，九白虎，十福星，十一吊客，十二病符。'),
]
nguyen_van = []
for so_dt, dau_dt, so_in, dau_in in V:
    d_dt = doc(F_DT, so_dt, dau_dt, 'DT')
    nguyen_van.append(f'DT {so_dt}: {d_dt}')
    if so_in is not None:
        d_in = doc(F_IN, so_in, dau_in, 'IN')
        nguyen_van.append(f'IN {so_in}: {d_in}')

# ═══════════ 2. bảng 廟地 / 廟旺 của từng sao (bản in) ═══════════
BAT_DE = {   # sao → (dòng, đầu câu, [chi Hán])
    '天貴': (850, '天貴屬土', ['寅', '辰']), '天印': (876, '天印', ['子', '卯', '辰', '亥']), '天壽': (902, '天壽', ['亥', '酉', '戌']),
    '文昌': (926, '文昌', ['寅', '午', '戌']), '貫索': (956, '貫索', ['卯', '巳', '午', '未', '亥']), '天庫': (978, '天庫', ['卯', '巳', '亥', '午']),
    '紅鸞': (1006, '紅鸞', ['辰', '丑', '寅']), '天福': (1026, '天福', ['申', '卯']), '天祿': (1048, '天祿', ['巳', '申']),
    '天杖': (1076, '天杖', ['未', '亥', '子', '申']), '天異': (1106, '天異', ['辰', '丑', '未']), '毛頭': (1134, '毛頭', ['子', '卯', '未', '寅', '戌']),
    '天刃': (1168, '天刃', ['申', '巳', '午', '寅', '酉']), '天刑': (1214, '天刑', ['寅', '午', '酉', '戌']),
}
VUONG = {   # bảng tóm tắt 廟旺 (dòng 1293–1335) + thơ 830 / 1234
    '紫微': [(1293, '紫微喜申子已酉亥，主榮。', ['申', '子', '巳', '酉', '亥'])],
    '天虛': [(830, '天虛丑午位宜來，廟旺相逢不生災。', ['丑', '午']), (1295, '天虛喜五午未酉亥，主榮。辰宮丑午，玉堂為宜。', ['丑', '午'])],
    '天貴': [(1297, '天貴喜寅辰亥卯未。貴在寅辰，亥卯堪居。', ['寅', '辰', '亥', '卯', '未'])],
    '天印': [(1299, '天印喜子卯辰，吉主權貴。', ['子', '卯', '辰'])],
    '天壽': [(1301, '凡天壽星喜亥酉，寅入廟旺。', ['亥', '酉', '寅'])],
    '紅鸞': [(1303, '此紅鸞喜辰丑寅卯亥。', ['辰', '丑', '寅', '卯', '亥'])],
    '天庫': [(1305, '庫貴卯巳午未，庫喜亥位。', ['卯', '巳', '午', '未', '亥'])],
    '貫索': [(1305, '庫貴卯巳午未，庫喜亥位。', ['卯', '巳', '午', '未', '亥'])],
    '文昌': [(1307, '此文昌喜寅午戌', ['寅', '午', '戌']), (1309, '文昌　　文昌之宿，寅午戌佳。', ['寅', '午', '戌'])],
    '天福': [(1311, '此福祿星　　喜寅卯巳午，申居卿相。', ['寅', '卯', '巳', '午', '申'])],
    '天祿': [(1311, '此福祿星　　喜寅卯巳午，申居卿相。', ['寅', '卯', '巳', '午', '申'])],
    '天杖': [(1315, '此杖星　　喜子申亥', ['子', '申', '亥']), (1317, '天杖　　杖在子申，亥未廟旺。', ['子', '申', '亥', '未'])],
    '毛頭': [(1321, '毛星　　毛在子卯，未寅戌中。', ['子', '卯', '未', '寅', '戌'])],
    '天異': [(1323, '此異星喜丑寅辰位，寅戌多財富。', ['丑', '寅', '辰']), (1325, '天異　　異居丑寅，辰未博學。', ['丑', '寅', '辰', '未'])],
    '天刃': [(1327, '天刃　　喜申巳午寅，刃在申巳，午寅著腳。', ['申', '巳', '午', '寅'])],
    '天姚': [(1234, '天姚居戌卯辰遊，更向雙魚一併求。', ['戌', '卯', '辰', '亥'], True), (1329, '天姚　　喜卯辰，戌亥入垣。', ['卯', '辰', '戌', '亥'], False)],
    '天刑': [(1331, '此星　　喜寅酉戌，入局吉。', ['寅', '酉', '戌']), (1333, '天刑　　天刑寅酉，戌上無迎。', ['寅', '酉', '戌'])],
    '天哭': [(1335, '天哭星　　天哭所居，丑申卯午。', ['丑', '申', '卯', '午'])],
}
do_sang = {}
for sao, (so, dau, cac_chi) in BAT_DE.items():
    d = doc(F_IN, so, dau, 'bảng 廟地')
    duoi = d.split('　')[-1]
    duoi = duoi.rstrip('。').replace('同', '')                    # 天刃 "申巳午寅酉同" — chữ 同 = thêm
    assert all(c in CHI_VI for c in duoi), (sao, duoi)
    assert duoi == ''.join(cac_chi), (sao, d, duoi)
    do_sang[sao] = {'batDe': [CHI_VIET[c] for c in duoi], 'nguonBatDe': f'IN {so}', 'thuongVuong': [], 'nguonThuongVuong': []}
    nguyen_van.append(f'IN {so}: {d}')
for sao, cac in VUONG.items():
    for muc in cac:
        so, dau, cac_chi = muc[0], muc[1], muc[2]
        bo_qua_chi = len(muc) > 3 and muc[3]                     # dòng ẩn dụ (雙魚 = 亥) — chỉ kiểm chữ trích, không tìm chi trong câu
        d = doc(F_IN, so, dau, 'bảng 廟旺')
        for c in ([] if bo_qua_chi else cac_chi):
            assert c in d, (sao, so, d)
        if bo_qua_chi:
            assert '雙魚' in d, (sao, so, d)
        do_sang.setdefault(sao, {'batDe': [], 'nguonBatDe': '', 'thuongVuong': [], 'nguonThuongVuong': []})
        do_sang[sao]['thuongVuong'].append({'nguon': f'IN {so}', 'chi': [CHI_VIET[c] for c in cac_chi]})
        nguyen_van.append(f'IN {so}: {d}')
# sao không có bảng 廟 trong bản in (không bịa): 天哭 chỉ có dòng tóm tắt, 天空 / 天貫 không có riêng
assert set(do_sang) == set(BAT_DE) | set(VUONG)
assert '天空' not in do_sang and '天哭' not in BAT_DE

# ═══════════ 3. thứ tự 12 cung (bản in đánh số 一…十二) ═══════════
CUNG = [('一命宮', 381, 'Mệnh'), ('二財帛宮', 435, 'Tài Bạch'), ('三兄弟宮', 505, 'Huynh Đệ'), ('四田宅宮', 565, 'Điền Trạch'),
        ('五男女宮', 579, 'Tử Tức'), ('六奴僕宮', 611, 'Nô Bộc'), ('七妻妾宮', 625, 'Phu Thê'), ('八疾厄宮', 647, 'Tật Ách'),
        ('九遷移宮', 680, 'Thiên Di'), ('十官祿宮', 696, 'Quan Lộc'), ('十一福德宮', 738, 'Phúc Đức'), ('十二相貌宮', 756, 'Tướng Mạo')]
cac_cung = []
for ten_han, so, ten_viet in CUNG:
    d = doc(F_IN, so, ten_han, '12 cung')
    ten_han_cung = ten_han.lstrip('一二三四五六七八九十')            # bỏ số thứ tự (十一/十二 chiếm hai chữ)
    assert ten_han_cung.endswith('宮'), ten_han_cung
    cac_cung.append({'thuTu': len(cac_cung) + 1, 'ten': ten_viet, 'tenHan': ten_han_cung, 'nguon': f'IN {so}'})
    nguyen_van.append(f'IN {so}: {d}')
assert len(cac_cung) == 12 and [c['ten'] for c in cac_cung][0] == 'Mệnh'

# ═══════════ 4. bảng sao + thuật toán an sao (máy đọc được) ═══════════
sao = [
    # ── nhóm 12 (安紫逆數): 紫 an theo chi năm ở 未→順數, 11 sao còn lại 逆布 ──
    {'ten': 'Tử Vi', 'tenHan': '紫微', 'nhom': 'am12', 'stt': 0},
    {'ten': 'Thiên Hư', 'tenHan': '天虛', 'nhom': 'am12', 'stt': 1},
    {'ten': 'Thiên Quý', 'tenHan': '天貴', 'nhom': 'am12', 'stt': 2},
    {'ten': 'Thiên Ấn', 'tenHan': '天印', 'nhom': 'am12', 'stt': 3},
    {'ten': 'Thiên Thọ', 'tenHan': '天壽', 'nhom': 'am12', 'stt': 4},
    {'ten': 'Thiên Không', 'tenHan': '天空', 'nhom': 'am12', 'stt': 5},
    {'ten': 'Hồng Loan', 'tenHan': '紅鸞', 'nhom': 'am12', 'stt': 6},
    {'ten': 'Thiên Khố', 'tenHan': '天庫', 'nhom': 'am12', 'stt': 7},
    {'ten': 'Thiên Quán', 'tenHan': '天貫', 'nhom': 'am12', 'stt': 8},
    {'ten': 'Văn Xương', 'tenHan': '文昌', 'nhom': 'am12', 'stt': 9},
    {'ten': 'Thiên Phúc', 'tenHan': '天福', 'nhom': 'am12', 'stt': 10},
    {'ten': 'Thiên Lộc', 'tenHan': '天祿', 'nhom': 'am12', 'stt': 11},
    # ── nhóm 4 (安杖逆布) + 姚 / 刑 (đủ 18飛星) ──
    {'ten': 'Thiên Trượng', 'tenHan': '天杖', 'nhom': 'sat4', 'stt': 0},
    {'ten': 'Thiên Dị', 'tenHan': '天異', 'nhom': 'sat4', 'stt': 1},
    {'ten': 'Mao Đầu', 'tenHan': '毛頭', 'nhom': 'sat4', 'stt': 2},
    {'ten': 'Thiên Nhẫn', 'tenHan': '天刃', 'nhom': 'sat4', 'stt': 3},
    {'ten': 'Thiên Diêu', 'tenHan': '天姚', 'nhom': 'ngoai', 'stt': 4},
    {'ten': 'Thiên Hình', 'tenHan': '天刑', 'nhom': 'ngoai', 'stt': 5},
    # ── 天哭 ngoài 18 (安 theo lục hợp chi năm) + 4 sao đặt thêm cùng mục ──
    {'ten': 'Thiên Khốc', 'tenHan': '天哭', 'nhom': 'khoc'},
    {'ten': 'Tam Thai', 'tenHan': '三台', 'nhom': 'them'},
    {'ten': 'Bát Tọa', 'tenHan': '八座', 'nhom': 'them'},
    {'ten': 'Long Trì', 'tenHan': '龍池', 'nhom': 'them'},
    {'ten': 'Phượng Các', 'tenHan': '鳳閣', 'nhom': 'them'},
]
assert len([s for s in sao if s['nhom'] in ('am12', 'sat4', 'ngoai')]) == 18          # 十八飛星: 12 + 4 + 姚 + 刑; 天哭 NGOÀI 18
ten_han = {s['tenHan']: s['ten'] for s in sao}
# đổi khoá bảng 廟 sang tên engine (貫索 = 天貫 của bản Đạo Tạng / tên chính trong 起紫微例)
# đổi khoá bảng 廟 sang tên engine (貫索 của bản in = 天貫 trong 起紫微例) — giữ tên trong bảng để test đối chiếu nguyên văn
do_sang = {next(s['ten'] for s in sao if s['tenHan'] in (k, '天貫' if k == '貫索' else k)): {**v, 'tenHanBatDe': k} for k, v in do_sang.items()}

data = {
    'source': 'Lá số 十八飛星 (Thập Bát Phi Tinh) — 《紫微斗數》續道藏本 mục 照膽經四言十八飛星直指序 (https://zh.wikisource.org/wiki/紫微斗數 pageid 254072 revid 11135824; '
              'bản lưu raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt, dòng 191–331), đối chiếu chéo từng câu với 《紫微斗數》明刊本 (http://www.ctcwri.org/CH0856-1.htm, 卷一; '
              'bản lưu raw/nguon-dot9/ctcwri.org/CH0856-1-ziwei-doushu-juan1.big5.txt, dòng 209–279 — hai bản đều có đủ câu 安身例 kèm quy tắc 午/未時 qua cung) '
              '+ bảng 廟地/廟旺 của từng sao và thứ tự 12 cung của bản in (dòng 381–756, 850–1214, 1293–1335). Đợt 9, 28/12/2026.',
    'methodFlag': 'CUT-MAY-FROM-RAW',
    'nguon': {
        'daoTang': {'ten': '《紫微斗數》續道藏本 照膽經四言十八飛星直指序', 'raw': 'raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt',
                    'url': 'https://zh.wikisource.org/wiki/紫微斗數', 'pageid': '254072', 'revid': '11135824',
                    'dòng': [x[0] for x in V], 'sha256': sha256(F_DT)},
        'banIn': {'ten': '《紫微斗數》明刊本 卷一 (ctcwri.org)', 'raw': 'raw/nguon-dot9/ctcwri.org/CH0856-1-ziwei-doushu-juan1.big5.txt',
                  'url': 'http://www.ctcwri.org/CH0856-1.htm',
                  'dòng': sorted({x[2] for x in V if x[2]} | {x[0] for x in BAT_DE.values()} | {x[0] for cac in VUONG.values() for x in cac}
                                 | {x[1] for x in CUNG}),
                  'sha256': sha256(F_IN)},
    },
    'khoQuyet': 'Bảng sao + an sao theo chính văn 例 của sách: (1) nhóm 12 紫微…天祿 — 從未上起子 順數至 chi NĂM SINH an 紫微, 逆布 11 sao còn lại '
                'theo thứ tự 虛貴印壽空鸞庫貫文福祿 (歌 dòng 237/DT 221); (2) 天杖異毛刃 — 從子上起正月 逆數至 THÁNG SINH an 天杖, 逆布 異毛刃; '
                '(3) 天刑 — 從酉起正月 順數至 tháng sinh; 天姚 — 從丑起正月 順數至 tháng sinh (歌 "刑酉姚丑皆順行"); '
                '(4) 天哭 — tại chi LỤC HỢP với chi năm sinh (子年生 → 丑); '
                '(5) Mệnh — 從杖星宮起 GIỜ SINH 順數 đến giờ 卯 → Mệnh (example sách: 杖 ở 子, sinh giờ 申 → Mệnh ở 未); '
                '(6) Thân — 從杖上逆數 MỖI CUNG 2,5 NGÀY đến ngày sinh, KHÔNG phân nam/nữ (ngày 3,8,13,18,23,28 là NGÀY QUA CUNG: giờ 午 chưa qua, từ giờ 未 qua cung); '
                '(7) 大限 — 陽男陰女 從命宮順數 10 năm/cung, 陰男陽女 從申宮逆數 (không ghi tuổi khởi hạn); '
                '(8) 小運 — 陽男陰女 從申宮逆數 1 năm/cung, 陰男陽女 從命宮順數; '
                '(9) phân loại 陰陽 của 10 can THEO SÁCH: 甲丙戊庚壬 屬陰, 乙丁己辛癸 屬陽 (NGƯỢC với cách chia quen thuộc — xem bienThe).',
    'sao': sao,
    'an': {
        'nhom12': {'khoi': '未', 'dem': '子→chi năm sinh', 'chieu': 'thuan', 'trao': 'nghich', 'thuTuTrao': ['天虛', '天貴', '天印', '天壽', '天空', '紅鸞', '天庫', '天貫', '文昌', '天福', '天祿']},
        'sat4': {'khoi': '子', 'dem': 'tháng 1→tháng sinh', 'chieu': 'nghich', 'trao': 'nghich', 'thuTuTrao': ['天異', '毛頭', '天刃']},
        '天刑': {'khoi': '酉', 'dem': 'tháng 1→tháng sinh', 'chieu': 'thuan'},
        '天姚': {'khoi': '丑', 'dem': 'tháng 1→tháng sinh', 'chieu': 'thuan'},
        '天哭': {'an': 'chi LỤC HỢP của chi năm sinh (子→丑 … 巳→申, 午→未)'},
        'menh': {'an': 'tại cung 天杖 起 GIỜ SINH, 順數 đến giờ 卯 → Mệnh'},
        'than': {'an': 'tại cung 天杖 逆數, mỗi cung 2,5 ngày, đến NGÀY SINH; ngày 3/8/13/18/23/28: giờ đến 午 chưa qua cung, từ giờ 未 qua cung'},
        'daiHan': {'cach': '10 năm mỗi cung', 'amNamDuNu': 'Mệnh cung tọa → 順數 (cung kế tiếp theo thứ tự cung)', 'amNamDuongNu': 'cung ở chi 申 → 逆數 (cung trước)', 'tuoiKhoiHan': None},
        'tieuVan': {'cach': '1 năm mỗi cung', 'amNamDuNu': 'cung ở chi 申 → 逆數 (cung trước)', 'amNamDuongNu': 'Mệnh cung tọa → 順數'},
        'canAmDuong': {'am': ['Giáp', 'Bính', 'Mậu', 'Canh', 'Nhâm'], 'duong': ['Ất', 'Đinh', 'Kỷ', 'Tân', 'Quý']},
        'vongThaiTue': ['Thái Tuế', 'Thái Dương', 'Tang Môn', 'Thái Âm', 'Quan Phù', 'Tử Phù', 'Tuế Phá', 'Long Đức', 'Bạch Hổ', 'Phúc Đức', 'Điếu Khách', 'Bệnh Phù'],
        'them': {
            '三台': {'an': 'từ 戌 起 tháng 1 順數 đến tháng sinh, tiếp tục từ cung ấy 起 NGÀY 1 順數 đến ngày sinh'},
            '八座': {'an': 'từ 辰 起 tháng 1 順數 đến tháng sinh, tiếp tục từ cung ấy 起 NGÀY 1 順數 đến ngày sinh'},
            '龍池': {'an': 'từ 辰 起 GIỜ 子 順數 đến giờ sinh'},
            '鳳閣': {'an': 'từ 戌 起 GIỜ 子 逆數 đến giờ sinh'},
        },
    },
    'cung': cac_cung,
    'chieuCung': 'Cung thứ k (0 = Mệnh) đặt tại chi Mệnh TRỪ k (ngược chiều kim đồng hồ) — cùng chiều chạy cung của hệ Tử Vi (卷二 安身命例 "逆至本生时安命"); '
                 'sách không chép tường minh chiều chạy cung của 十二宮 — ghi METHOD-HEURISTIC.',
    'doSang': {k: v for k, v in sorted(do_sang.items())},
    'thongKeNhom': {
        'am12Bat': ['紫微', '文昌', '紅鸞', '天貴', '天福', '天祿', '天印', '天壽', '天庫'],
        'satBat': ['天刑', '天異', '天刃', '天杖', '天虛', '天哭', '毛頭', '天姚'],
        'nguon': 'IN 325–331 (ĐT 325–331): 九吉星入廟例 / 九凶星入廟例 — tiêu đề ghi 九 nhưng mục 凶 chỉ liệt kê 8 sao (hai bản giống nhau).',
    },
    'bangNguyenVan': '\n'.join(nguyen_van),
    'bienThe': [
        '十干所屬陰陽 của sách: 「甲丙戊庚王屬陰，乙丁己辛癸屬陽」 (ĐT 263 = IN 279) — NGƯỢC với cách chia quen thuộc 甲丙戊庚壬 = dương của Tử Bình/Tử Vi. '
        'Engine dùng phân loại CỦA SÁCH cho đại hạn/tiểu vận của lá số này (chữ 王 là lỗi khắc của 壬 ở cả hai bản).',
        'Câu 安身例 hai bản đều có đủ quy tắc sáu ngày qua cung: "如遇初三、十三、二十三、初八、十八、二十八，此六日午時，不過宮未時過宮" (DT 251 = IN 267) — engine cài đúng quy tắc này.',
        '歌 "兩日之半行一宮" + 例 "一宮兩日半": mỗi cung 2,5 ngày; ngày nào là NGÀY QUA CUNG thì sách nêu tường minh 6 ngày 3/8/13/18/23/28 (giờ 午 chưa qua, từ giờ 未 qua cung) '
        '→ engine: t = (ngày âm − 1) + 0,5 nếu giờ sinh từ 未 trở đi (未…子); Thân ở chi (chi 天杖) − floor(t / 2,5).',
        'Bản Đạo Tạng ghi 天貫 (IN 956 ghi sao này là 貫索) — engine đặt tên Thiên Quán, kèm tên 貫索.',
        'Bảng tóm tắt 廟旺 của 天虛 (IN 1295 "喜五午未酉亥") chữ 五 không đọc ra hành/chí nào khớp câu sau "辰宮丑午，玉堂為宜" và thơ IN 830 "天虛丑午位宜來" '
        '→ engine lấy 丑午 (hai chỗ sau khớp nhau); dòng 1295 chép nguyên văn để đối chiếu.',
        '天刑: bảng đầu mục IN 1214 ghi "寅午酉戌", bảng tóm tắt IN 1331 "喜寅酉戌" và IN 1333 "天刑寅酉，戌上無迎" — engine ghi đủ từng danh sách theo dòng, không hợp nhất.',
        '天杖: bảng đầu mục IN 1076 "未亥子申", bảng tóm tắt IN 1315 "喜子申亥" + 1317 "杖在子申，亥未廟旺" — engine ghi đủ.',
        '天庫/貫索 chung một câu tóm tắt (IN 1305 "庫貴卯巳午未，庫喜亥位") — engine chép nguyên cho cả hai sao.',
        'Cung thứ 12 của sách là 相貌宮 (Tướng Mạo) — hệ hiện đại đặt tại cung này là 父母 (Phụ Mẫu); engine giữ đúng tên sách.',
        '起紫微例 chép "安紫逆數，一宮安一星假" — chữ 假 của bản in (IN 245 cùng chữ) là lỗi khắc của 宮; thí dụ kèm câu ("如人命寅年生，從未一起子，順數至酉，起紫逆布虛，貴、印倣此") '
        'chỉ có trong bản in, bản Đạo Tạng đứt sau "如人命寅年生".',
        '起小運例 chép "陰男陽女，從命宮身，數" (ĐT 259 = IN 275) — chữ 身 thừa giữa câu, đọc là "從命宮起數"; engine đọc theo nghĩa này.',
        'Mục 九凶星入廟例 tiêu đề 九 nhưng chỉ liệt kê 8 sao (刑異刃杖虛哭毛姚); không có sao thứ chín để bổ — engine ghi đúng 8.',
        '起大限例 "陰男陰女，從命宮順數…；陰男陽女，從申宮逆數" (DT 255 = IN 271; bản Kanripo KR5h0055 dòng 289–290 cũng chép 「從申宫逆數」 — '
        'grep cả file KHÔNG có 身宫 ở câu này): bản collated 十八飛星策天紫微斗數（精校本） đọc 「阴男、阳女 身宫起，地支逆行」 — 身宫 thay 申宫 '
        '(nguồn: https://www.aizhanxing.com/wiki/eastern/cetian-methods.html, báo cáo hunt đợt 12 nhóm 1); 白话导读 của '
        'https://www.asklingshu.com/classics/books/zw_daozang_xudaozang/zw_daozang_xudaozang__w001__u004 cũng nghi 「申宫」 là 音讹 của 命宫/身宫. '
        'Engine GIỮ theo nguyên văn hai bản chép (陰男陽女 khởi từ cung 申) — chỉ ghi biến thể, KHÔNG đổi logic tính đại hạn.',
    ],
}
json.dump(data, open(F_RA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(F_RA, 'a', encoding='utf-8').write('\n')
print(f"ghi {os.path.relpath(F_RA, GOC)}: {len(sao)} sao · {len(cac_cung)} cung · {sum(1 for v in do_sang.values() if v['batDe'] or v['thuongVuong'])} sao có bảng 廟 · "
      f"{len(V)} câu 例 hai bản đối chiếu · {len(data['bienThe'])} biến thể")
