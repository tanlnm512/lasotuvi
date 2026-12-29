#!/usr/bin/env python3
"""Đợt 12 — 太乙金井局陰陽玄妙論 — cắt máy 12 ĐỒ bảng hình (18 飛星 theo 12 chi GIỜ sinh) → data JSON THAM KHẢO.
Đợt 12b — thêm BỘ 2: 12 đồ bảng hình theo 12 CHI TRẦN (năm chi) của cùng mục → khóa "theoChiTran".

Nguồn (đã có trong docs/tham-khao/raw/):
  · 《紫微斗數》續道藏本 (zh.wikisource, pageid 254072, revid 11135824 — raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt):
    mục 太乙金井局陰陽玄妙論 — 骨肉三局賦 chép "所有諸星條款，時辰刻數，鬧時於後" rồi công bố
    · BỘ 1 (đợt 12, dòng 1483–1623): 12 bảng theo 12 chi GIỜ: 卯 (bị dồn thành 1 dòng, mỗi sao kèm chú ngũ hành
      木土水金火) + 辰巳午未申 (時陽) + 酉戌亥子丑寅 (時陰), mỗi bảng 18 ô xếp 7+7+4.
    · BỘ 2 (đợt 12b, dòng 1627–1743): 12 bảng theo 12 CHI TRẦN không chữ 時: 酉屬陰 戌陰 亥陰 子陰 丑陰 寅陰
      卯陽 辰陽 巳陽 午陽 未陽 申陽, mỗi bảng 18 ô (7+7+4; riêng 丑 chỉ 15 ô 7+7+1).
  · 《紫微斗數》涵芬樓影印本 (Kanripo KR5h0055, có đánh dấu trang pb — raw/nguon-dot9/raw.githubusercontent.com/KR5h0055_000.txt):
    cùng mục (bộ 1 dòng 1168–1274, bộ 2 dòng 1291–1342) — đối chiếu từng bảng, từng ô.

Bảng hình ĐÃ BỊ LÀM PHẲNG thành dòng chữ bởi bản chép: cutter GIỮ NGUYÊN các dòng làm phẳng (giữ đúng ký tự, kể cả
chữ lạ 祥/得/猩/纖/綠 và chú ngũ hành), KHÔNG dựng lại lưới ô, KHÔNG suy ra cung nào chứa sao nào, KHÔNG dịch
(dich bỏ theo hợp đồng) — chỉ hiển thị tham khảo: ghiChu 'bảng hình — tham khảo, không tính'; module hiển thị
src/tu-vi/thai-vat-kim-tinh.ts KHÔNG nối API/web (phiên chính làm).

Chạy:  python3 -I packages/engine/scripts/tu-vi-dot12-kim-tinh.py
"""
import hashlib
import json
import os
import re

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
RAW = os.path.join(GOC, 'docs', 'tham-khao', 'raw')
F_DT = os.path.join(RAW, 'tu-vi-co-thu', 'zi-wei-dou-shu.wiki.txt')                                # bản Đạo Tạng (wikisource) — bản CẮT
F_KR = os.path.join(RAW, 'nguon-dot9', 'raw.githubusercontent.com', 'KR5h0055_000.txt')            # bản 涵芬樓 (Kanripo) — bản ĐỐI CHIẾU
F_RA = os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'thai-vat-kim-tinh.json')

# (chi Hán, chi Việt, (dòng nhãn DT, nhãn DT), các dòng nội dung DT, dòng nhãn KR, các dòng nội dung KR)
# đồ 卯: nhãn "卯傳屬陽" nằm cuối dòng văn 1501 (bản KR chép riêng dòng 1223 "卯㬍(屬/陽)"), nội dung dồn 1 dòng 1503.
BANG = [
    ('卯', 'Mão',  (1501, '卯傳屬陽'), [1503],           1223, [1224, 1225, 1226]),
    ('辰', 'Thìn', (1507, '辰時陽'), [1509, 1511, 1513], 1227, [1228, 1229, 1230]),
    ('巳', 'Tỵ',   (1517, '巳時陽'), [1519, 1521, 1523], 1231, [1233, 1234, 1235]),
    ('午', 'Ngọ',  (1527, '午時陽'), [1529, 1531, 1533], 1236, [1237, 1238, 1239]),
    ('未', 'Mùi',  (1537, '未時陽'), [1539, 1541, 1543], 1240, [1241, 1242, 1244]),
    ('申', 'Thân', (1547, '申時陽'), [1549, 1551, 1553], 1245, [1246, 1247, 1248]),
    ('酉', 'Dậu',  (1557, '酉時屬陰'), [1559, 1561, 1563], 1249, [1250, 1251, 1252]),
    ('戌', 'Tuất', (1567, '戌時陰'), [1569, 1571, 1573], 1253, [1255, 1256, 1257]),
    ('亥', 'Hợi',  (1577, '亥時陰'), [1579, 1581, 1583], 1258, [1259, 1260, 1261]),
    ('子', 'Tý',   (1587, '子時陰'), [1589, 1591, 1593], 1262, [1263, 1264, 1266]),
    ('丑', 'Sửu',  (1597, '丑時陰'), [1599, 1601, 1603], 1267, [1268, 1269, 1270]),
    ('寅', 'Dần',  (1607, '寅時陰'), [1609, 1611, 1613], 1271, [1272, 1273, 1274]),
]
NHAN_KR = {'卯': '卯㬍(屬/陽)', '辰': '辰峕陽', '巳': '巳峕陽', '午': '午峕(陽)', '未': '未峕(陽)', '申': '申峕(陽)',
           '酉': '酉音(屬/隂)', '戌': '峕(隂)', '亥': '亥峕(阴)', '子': '子峕(阴)', '丑': '丑峕(隂)', '寅': '寅峕(隂)'}
SO_SAO = 18                                                                          # mỗi đồ 18 飛星 (đồ 卯: 36 ký tự = sao + chú ngũ hành)
CHU_ANH_OK = set('紫文福祥印壽杖庫姚貴紅異毛虛貫刑刃哭祿綠得猩纖木土水金火　')            # bảng chỉ chứa tên sao + chú ngũ hành — sai 即 cắt nhầm dòng
LECH_HAI_BAN = {('未', 8, '綠', '祿'), ('子', 2, '猩', '□')}                          # lệch chữ giữa hai bản SAU chuẩn hoá 禄→祿 (còn lại phải trùng)

# ─── Đợt 12b: BỘ 2 — 12 đồ bảng hình theo CHI TRẦN (năm chi), không chữ 時: 酉屬陰…申陽, dòng DT 1627–1743 / KR 1291–1342 ───
# (chi Hán, chi Việt, (dòng nhãn DT, nhãn DT), các dòng nội dung DT, dòng nhãn KR, các dòng nội dung KR)
# Data xếp theo THỨ TỰ CHI TRẦN 子→亥. KR 午: nhãn 1329 rồi dòng trống 1330 + pb 1331, nội dung 1332–1334. KR 丑 chỉ 2 dòng nội dung.
BANG_CT = [
    ('子', 'Tý',   (1657, '子陰'), [1659, 1661, 1663], 1304, [1305, 1306, 1307]),
    ('丑', 'Sửu',  (1667, '丑陰'), [1669, 1671, 1673], 1308, [1310, 1311]),
    ('寅', 'Dần',  (1677, '寅陰'), [1679, 1681, 1683], 1312, [1313, 1314, 1315]),
    ('卯', 'Mão',  (1687, '卯陽'), [1689, 1691, 1693], 1316, [1317, 1318, 1319]),
    ('辰', 'Thìn', (1697, '辰陽'), [1699, 1701, 1703], 1321, [1322, 1323, 1324]),
    ('巳', 'Tỵ',   (1707, '巳陽'), [1709, 1711, 1713], 1325, [1326, 1327, 1328]),
    ('午', 'Ngọ',  (1717, '午陽'), [1719, 1721, 1723], 1329, [1332, 1333, 1334]),
    ('未', 'Mùi',  (1727, '未陽'), [1729, 1731, 1733], 1335, [1336, 1337, 1338]),
    ('申', 'Thân', (1737, '申陽'), [1739, 1741, 1743], 1339, [1340, 1341, 1342]),
    ('酉', 'Dậu',  (1627, '酉屬陰'), [1629, 1631, 1633], 1291, [1292, 1293, 1294]),
    ('戌', 'Tuất', (1637, '戌陰'), [1639, 1641, 1643], 1295, [1296, 1297, 1299]),
    ('亥', 'Hợi',  (1647, '亥陰'), [1649, 1651, 1653], 1300, [1301, 1302, 1303]),
]
NHAN_KR_CT = {'子': '子(隂)', '丑': '丑(隂)', '寅': '寅(隂)', '卯': '卯(陽)', '辰': '辰(陽)', '巳': '巳(陽)',
              '午': '午(陽)', '未': '未(陽)', '申': '申(陽)', '酉': '酉(屬/隂)', '戌': '戌(隂)', '亥': '亥(隂)'}
BIEN_CT = {'dt': (1627, 1743), 'kr': (1291, 1342)}                                   # biên bộ 2 — quyUoc đợt 12 đã ghi trước
SO_O_CT = {chi: (15 if chi == '丑' else 18) for chi in NHAN_KR_CT}                    # 丑: cả hai bản đều chép 15 ô
HANG_KR_CT = {'丑': [8, 7]}                                                          # KR còn lại xếp 8+8+2 ô mỗi hàng
LECH_HAI_BAN_CT = {('卯', 14, '毛', '異'), ('卯', 15, '虛', '毛'),                    # lệch chữ bộ 2 (ô index 0-based như bộ 1):
                   ('卯', 16, '貫', '虛'), ('卯', 17, '刑', '貫')}                     # 卯 ô 15–18 DT chép 毛虛貫刑 / KR chép 異毛虛貫
TRUNG_BO1 = {('戌', '丑'), ('子', '午'), ('寅', '申'), ('辰', '戌'), ('巳', '亥'), ('未', '丑')}   # bộ2 = bộ1 sau chuẩn hoá (tự tính rồi assert)
GHI_CHU_CT = 'bảng hình theo chi trần — tham khảo, không tính'
GHI_CHU_TRUNG = 'trùng nội dung bộ 1 sau chuẩn hóa'
MA_NHAN_DT_CT = re.compile(r'^([子丑寅卯辰巳午未申酉戌亥])屬?([陰陽])$')                # nhãn bộ 2: 酉屬陰 / <chi>陰|陽 (bộ 1 có chữ 時/傳 — không khớp)
MA_NHAN_KR_CT = re.compile(r'^([子丑寅卯辰巳午未申酉戌亥])\((屬/)?[陰隂陽]\)¶$')


def sha256(duong):
    return hashlib.sha256(open(duong, 'rb').read()).hexdigest()


def dong(duong, so):
    """Dòng 1-based (bỏ khoảng trắng hai đầu)."""
    return open(duong, encoding='utf-8').read().split('\n')[so - 1].strip()


def chuan_hoa(s):
    """Chuẩn hoá biến thể chữ giữa hai bản để so nội dung bảng: bỏ khoảng trắng/nhãn ngoặc chú KR, quy 禄→祿, 阴隂→陰, 峕→時."""
    s = ''.join({'禄': '祿', '阴': '陰', '隂': '陰', '峕': '時'}.get(c, c) for c in s)
    return ''.join(c for c in s if c not in ' \t\n　()¶')


def bo_chu(s):
    """Bỏ chú ngũ hành 木土水金火 (chỉ đồ 卯 bộ 1 có) — dùng khi so trùng nội dung bộ 2 với bộ 1."""
    return ''.join(c for c in s if c not in '木土水金火')


nguyen_van = []
cac_do = []
for chi, chi_viet, (so_nhan, nhan), dong_dt, so_nhan_kr, dong_kr in BANG:
    # ── bản CẮT (wikisource): nhãn + các dòng nội dung ──
    d_nhan = dong(F_DT, so_nhan)
    if chi == '卯':
        assert d_nhan.endswith(nhan), ('nhãn 卯 nằm cuối dòng văn', so_nhan, d_nhan[-20:])
    else:
        assert d_nhan == nhan, ('nhãn DT', so_nhan, d_nhan)
    noi_dung = [dong(F_DT, so) for so in dong_dt]
    for d in noi_dung:
        assert d and set(d) <= CHU_ANH_OK, ('dòng nội dung có ký tự lạ — cắt nhầm?', chi, dong_dt, d)
    if chi == '卯':                                   # dồn 1 dòng: mỗi sao 2 ký tự (sao + chú ngũ hành)
        ky_tu = noi_dung[0].replace('　', '')
        assert len(ky_tu) == 2 * SO_SAO, ('đồ 卯 lệch số ký tự', len(ky_tu))
    else:                                             # các bảng còn lại xếp 7+7+4 ô, mỗi ô 1 chữ
        o = [[c for c in d.split('　') if c] for d in noi_dung]
        assert [len(hang) for hang in o] == [7, 7, 4] and sum(len(hang) for hang in o) == SO_SAO, ('số ô lệch', chi, o)
    chu_han = d_nhan[len(d_nhan) - len(nhan):] + '\n' + '\n'.join(noi_dung)      # nhãn (nguyên văn) + nội dung, giữ đúng ký tự
    dong_toan_bo = [so_nhan] + dong_dt
    # assert hợp đồng: chuHan ⊆ nối đúng các dòng raw đã dẫn
    assert ''.join(chu_han.split('\n')) in ''.join(dong(F_DT, so) for so in dong_toan_bo), ('chuHan không nằm trong dòng đã dẫn', chi)

    # ── bản ĐỐI CHIẾU (Kanripo): nhãn + từng dòng nội dung phải khớp trừ các chỗ lệch đã biết ──
    assert dong(F_KR, so_nhan_kr).rstrip('¶') == NHAN_KR[chi], ('nhãn KR', so_nhan_kr, dong(F_KR, so_nhan_kr))
    a, b = chuan_hoa('\n'.join(noi_dung)), chuan_hoa('\n'.join(dong(F_KR, so) for so in dong_kr))
    assert len(a) == len(b), ('hai bản lệch độ dài bảng', chi, len(a), len(b))
    lech = {(chi, i, x, y) for i, (x, y) in enumerate(zip(a, b)) if x != y}
    assert lech <= LECH_HAI_BAN, ('lệch chữ chưa ghi danh sách', chi, sorted(lech))

    cac_do.append({'id': f'kt_{chi}', 'chi': chi_viet, 'dong': dong_toan_bo, 'chuHan': chu_han, 'ghiChu': 'bảng hình — tham khảo, không tính'})
    nguyen_van.append(f'DT {so_nhan}: {d_nhan}')
    for so, d in zip(dong_dt, noi_dung):
        nguyen_van.append(f'DT {so}: {d}')
    nguyen_van.append(f'KR {so_nhan_kr}: {dong(F_KR, so_nhan_kr)}')
    for so in dong_kr:
        nguyen_van.append(f'KR {so}: {dong(F_KR, so)}')

assert len(cac_do) == 12 and {d['id'] for d in cac_do} == {f'kt_{c}' for c in '卯辰巳午未申酉戌亥子丑寅'}
assert {d['chi'] for d in cac_do} == {'Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi'}

# ── assert biên chương bộ 2: nhãn chi trần chỉ tồn tại ĐÚNG 12 dòng trong toàn bản (trước = văn ○, sau = 中局) ──
nhan_dt_ct = {b[2][0]: b[0] for b in BANG_CT}
hit_dt = {(i + 1, MA_NHAN_DT_CT.match(d).group(1)) for i, d in enumerate(open(F_DT, encoding='utf-8').read().split('\n')) if MA_NHAN_DT_CT.match(d)}
assert hit_dt == set(nhan_dt_ct.items()), ('nhãn DT bộ 2 lạc/thiếu', sorted(hit_dt ^ set(nhan_dt_ct.items())))
hit_kr = {(i + 1, MA_NHAN_KR_CT.match(d).group(1)) for i, d in enumerate(open(F_KR, encoding='utf-8').read().split('\n')) if MA_NHAN_KR_CT.match(d)}
nhan_kr_ct = {b[4]: b[0] for b in BANG_CT}
assert hit_kr == set(nhan_kr_ct.items()), ('nhãn KR bộ 2 lạc/thiếu', sorted(hit_kr ^ set(nhan_kr_ct.items())))
assert dong(F_DT, 1623).startswith('○') and dong(F_DT, 1747).startswith('中局'), ('biên DT bộ 2 chặn sai đoạn văn', dong(F_DT, 1623)[:12], dong(F_DT, 1747)[:12])
assert dong(F_KR, 1344).startswith('○中局'), ('biên KR bộ 2 chặn sai đoạn văn', dong(F_KR, 1344)[:12])

# ── nội dung bộ 1 đã chuẩn hoá (bỏ chú ngũ hành) để so trùng với bộ 2 ──
nd_bo1 = {d['id'][3:]: bo_chu(chuan_hoa(d['chuHan'].split('\n', 1)[1])) for d in cac_do}

cac_do_ct = []
nguyen_van_ct = []
trung_thuc = set()
for chi, chi_viet, (so_nhan, nhan), dong_dt, so_nhan_kr, dong_kr in BANG_CT:
    # ── bản CẮT (wikisource): nhãn + các dòng nội dung ──
    d_nhan = dong(F_DT, so_nhan)
    assert d_nhan == nhan, ('nhãn DT bộ 2', so_nhan, d_nhan)
    noi_dung = [dong(F_DT, so) for so in dong_dt]
    for d in noi_dung:
        assert d and set(d) <= CHU_ANH_OK, ('dòng nội dung bộ 2 có ký tự lạ — cắt nhầm?', chi, dong_dt, d)
    do_dai = [len(d.replace('　', '')) for d in noi_dung]
    assert sum(do_dai) == SO_O_CT[chi] and do_dai == ([7, 7, 1] if chi == '丑' else [7, 7, 4]), ('ô DT bộ 2 lệch', chi, do_dai)
    chu_han = nhan + '\n' + '\n'.join(noi_dung)                                        # nhãn (nguyên văn) + nội dung, giữ đúng ký tự
    dong_toan_bo = [so_nhan] + dong_dt
    # assert hợp đồng: chuHan ⊆ nối đúng các dòng raw đã dẫn
    assert ''.join(chu_han.split('\n')) in ''.join(dong(F_DT, so) for so in dong_toan_bo), ('chuHan bộ 2 không nằm trong dòng đã dẫn', chi)

    # ── bản ĐỐI CHIẾU (Kanripo): nhãn + từng dòng nội dung phải khớp trừ chỗ lệch đã biết (卯 ô 15–18) ──
    assert dong(F_KR, so_nhan_kr).rstrip('¶') == NHAN_KR_CT[chi], ('nhãn KR bộ 2', so_nhan_kr, dong(F_KR, so_nhan_kr))
    kr_nd = [dong(F_KR, so).rstrip('¶') for so in dong_kr]
    do_dai_kr = [len(d.replace('　', '').replace(' ', '')) for d in kr_nd]
    assert sum(do_dai_kr) == SO_O_CT[chi] and do_dai_kr == HANG_KR_CT.get(chi, [8, 8, 2]), ('hàng KR bộ 2 lệch', chi, do_dai_kr)
    a, b = chuan_hoa('\n'.join(noi_dung)), chuan_hoa('\n'.join(kr_nd))
    assert len(a) == len(b), ('hai bản bộ 2 lệch độ dài bảng', chi, len(a), len(b))
    lech = {(chi, i, x, y) for i, (x, y) in enumerate(zip(a, b)) if x != y}
    assert lech <= LECH_HAI_BAN_CT, ('lệch chữ bộ 2 chưa ghi danh sách', chi, sorted(lech))

    # ── mức trùng nội dung bộ 1 (sau chuẩn hoá) — chứng minh bằng assert, không bỏ cắt ──
    trung = next((c1 for c1, s1 in nd_bo1.items() if s1 == chuan_hoa('\n'.join(noi_dung))), None)
    trung_thuc.add((chi, trung))
    ghi_chu = GHI_CHU_CT + (f' — {GHI_CHU_TRUNG}' if trung else '')

    cac_do_ct.append({'id': f'kt2_{chi}', 'chiTran': chi_viet, 'dong': dong_toan_bo, 'chuHan': chu_han, 'ghiChu': ghi_chu})
    nguyen_van_ct.append(f'DT {so_nhan}: {d_nhan}')
    for so, d in zip(dong_dt, noi_dung):
        nguyen_van_ct.append(f'DT {so}: {d}')
    nguyen_van_ct.append(f'KR {so_nhan_kr}: {dong(F_KR, so_nhan_kr)}')
    for so in dong_kr:
        nguyen_van_ct.append(f'KR {so}: {dong(F_KR, so)}')

assert len(cac_do_ct) == 12 and [d['id'] for d in cac_do_ct] == [f'kt2_{b[0]}' for b in BANG_CT]
assert [d['chiTran'] for d in cac_do_ct] == ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']
assert {p for p in trung_thuc if p[1] is not None} == TRUNG_BO1, ('mức trùng bộ 2 với bộ 1 không khớp danh sách đã ghi', sorted(trung_thuc))
assert {p[0] for p in trung_thuc if p[1] is None} == {'酉', '亥', '丑', '卯', '午', '申'}, ('đồ không trùng bộ 1 khác dự tính', sorted(trung_thuc))

# ── phủ kín biên: mọi dòng trong biên phải được cắt hoặc vào boQua kèm lý do (dòng trống / pb của bản in) ──
cat_dt = {so for b in BANG_CT for so in [b[2][0]] + b[3]}
cat_kr = {so for b in BANG_CT for so in [b[4]] + b[5]}
bo_qua = []
d1, d2 = BIEN_CT['dt']
i = d1
while i <= d2:
    if i in cat_dt:
        i += 1
        continue
    j = i
    while j <= d2 and j not in cat_dt:
        j += 1
    doan = list(range(i, j))
    for so in doan:
        assert dong(F_DT, so) == '', ('đoạn chưa cắt trong biên DT không phải dòng trống', so, dong(F_DT, so)[:30])
    ly_do = ('dòng trống ngăn cách với đồ kế tiếp trong biên' if j <= d2 and j in nhan_dt_ct else
             'dòng trống sau dòng nhãn đồ' if i - 1 in nhan_dt_ct else 'dòng trống giữa các hàng ô của bảng')
    bo_qua.append({'ban': 'DT', 'dong': doan, 'lyDo': ly_do})
    i = j
d1, d2 = BIEN_CT['kr']
for so in range(d1, d2 + 1):
    if so in cat_kr:
        continue
    d_kr = dong(F_KR, so)
    if d_kr.startswith('<pb:'):
        bo_qua.append({'ban': 'KR', 'dong': [so], 'lyDo': 'dòng đánh dấu trang <pb:…> của bản in — không phải nội dung bảng'})
    else:
        assert d_kr in ('', '¶'), ('đoạn chưa cắt trong biên KR không phải pb/dòng trống', so, d_kr[:30])
        bo_qua.append({'ban': 'KR', 'dong': [so], 'lyDo': 'dòng trống trong bản in'})
assert {so for e in bo_qua if e['ban'] == 'DT' for so in e['dong']} | cat_dt == set(range(BIEN_CT['dt'][0], BIEN_CT['dt'][1] + 1)), ('biên DT chưa phủ kín',)
assert {so for e in bo_qua if e['ban'] == 'KR' for so in e['dong']} | cat_kr == set(range(BIEN_CT['kr'][0], BIEN_CT['kr'][1] + 1)), ('biên KR chưa phủ kín',)
assert all(e['lyDo'] for e in bo_qua) and len(bo_qua) >= 16

dong_dt_tat_ca = [1483, 1499] + [b[2][0] for b in BANG] + [so for b in BANG for so in b[3]] \
    + [b[2][0] for b in BANG_CT] + [so for b in BANG_CT for so in b[3]]
dong_kr_tat_ca = [1168] + [b[4] for b in BANG] + [so for b in BANG for so in b[5]] \
    + [b[4] for b in BANG_CT] + [so for b in BANG_CT for so in b[5]]

data = {
    'source': '太乙金井局陰陽玄妙論 — bảng hình 18 飛星 của 《紫微斗數》續道藏本 (骨肉三局賦 công bố "所有諸星條款，時辰刻數，鬧時於後"): '
              'BỘ 1 — 12 đồ theo 12 chi GIỜ sinh (dòng 1483–1623) và BỘ 2 — 12 đồ theo 12 chi TRẦN không chữ 時 (dòng 1627–1743); '
              'bảng đã bị làm phẳng thành dòng chữ. Đối chiếu từng bảng với 《紫微斗數》涵芬樓影印本 (Kanripo KR5h0055, '
              'https://raw.githubusercontent.com/kanripo/KR5h0055/master/KR5h0055_000.txt; bản lưu raw/nguon-dot9/raw.githubusercontent.com/KR5h0055_000.txt, '
              'bộ 1 dòng 1168–1274, bộ 2 dòng 1291–1342); bản cắt 《紫微斗數》續道藏本 https://zh.wikisource.org/wiki/紫微斗數 pageid 254072 revid 11135824 '
              '(bản lưu raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt). Đợt 12 + 12b, 29/12/2026 — BẢNG HÌNH THAM KHẢO HIỂN THỊ: không nối API/web, không tính.',
    'methodFlag': 'CUT-MAY-FROM-RAW',
    'nguon': {
        'daoTang': {'ten': '《紫微斗數》續道藏本 — 太乙金井局陰陽玄妙論 (wikisource, bản cắt)', 'raw': 'raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt',
                    'url': 'https://zh.wikisource.org/wiki/紫微斗數', 'pageid': '254072', 'revid': '11135824',
                    'dòng': dong_dt_tat_ca, 'sha256': sha256(F_DT)},
        'kanripo': {'ten': '《紫微斗數》涵芬樓影印本 (Kanripo KR5h0055, 正統道藏 — bản đối chiếu)', 'raw': 'raw/nguon-dot9/raw.githubusercontent.com/KR5h0055_000.txt',
                    'url': 'https://raw.githubusercontent.com/kanripo/KR5h0055/master/KR5h0055_000.txt',
                    'dòng': dong_kr_tat_ca, 'sha256': sha256(F_KR)},
    },
    'quyUoc': [
        'BỘ 1 — 12 đồ theo 12 chi GIỜ sinh ( 卯辰巳午未申時陽 — 酉戌亥子丑寅時陰, theo thứ tự sách); id kt_<chi Hán>, trường chi là tên Việt chuẩn của repo.',
        'Bảng hình đã bị bản chép làm phẳng thành dòng chữ (đồ 卯 dồn thành 1 dòng kèm chú ngũ hành 木土水金火 sau mỗi sao): cutter giữ NGUYÊN các dòng làm phẳng, '
        'KHÔNG dựng lại lưới ô, KHÔNG suy ra cung nào chứa sao nào, KHÔNG dịch (không có trường dich) — chỉ hiển thị tham khảo, không tính.',
        'Đối chiếu hai bản (chuẩn hoá 禄→祿, 阴隂→陰, 峕→時, bỏ ngoặc chú KR): 10/12 bảng trùng chữ; lệch đã biết: 未 ô 9 wikisource chép 綠 (KR chép 祿), '
        '子 ô 3 wikisource chép 猩 (KR để ô chữ hỏng □). Nhãn bảng KR chép 峕 thay 時, đồ 酉 chép 酉音 (音 = lỗi của 時), đồ 卯 chép 卯㬍 thay 卯傳, '
        'nhãn đồ 戌 rụng chữ chi ("峕(隂)") — giữ nguyên từng bản, không hiệu đính.',
        'Mỗi đồ bộ 1 đúng 18 ô (7+7+4; đồ 卯 36 ký tự = 18 sao × sao + chú): chữ lạ trong bảng (祥/得/猩/纖/綠…) là của bản chép — giữ nguyên ký tự, không sửa.',
        'BỘ 2 (đợt 12b) — cùng mục còn có 12 đồ theo CHI TRẦN không chữ 時: 酉屬陰 戌陰 亥陰 子陰 丑陰 寅陰 卯陽 辰陽 巳陽 午陽 未陽 申陽 '
        '(dòng 1627–1743 wikisource / 1291–1342 KR, theo thứ tự sách) — đã cắt thành khóa "theoChiTran": 12 mục id kt2_<chi>, trường chiTran là tên Việt chuẩn, '
        'data xếp theo THỨ TỰ CHI TRẦN 子→亥; dòng nhãn KR chép có ngoặc (子(隂)…, 酉(屬/隂)).',
        'Bộ 2: nội dung DT mỗi bảng 7+7+4 ô riêng 丑 chỉ 15 ô (7+7+1) — hai bản đều chép 15; KR mỗi hàng 8+8+2 riêng 丑 8+7; DT dòng 1741 (đồ 申) chép dính '
        '"貫刑" thành một ô; 亥 chép 紅 hai lần thiếu 姚, 申 chép 刑 hai lần thiếu 哭 — cả hai bản đều như nhau, giữ nguyên không hiệu đính. '
        'Mọi đoạn trong biên bộ 2 (DT 1627–1743, KR 1291–1342) đều được cắt hoặc đưa vào "boQua" kèm lý do (dòng trống, dòng pb của bản in).',
        'Đối chiếu hai bản bộ 2 (cùng chuẩn hoá như bộ 1): 11/12 bảng trùng chữ; lệch đã biết: 卯 ô 15–18 wikisource chép 毛虛貫刑 (KR chép 異毛虛貫) — '
        'giữ nguyên từng bản, không hiệu đính.',
        'Trùng nội dung bộ 1 sau chuẩn hoá (bỏ chú ngũ hành, bỏ khoảng trắng, quy 禄→祿): 6/12 — 戌=丑, 未=丑, 子=午, 寅=申, 辰=戌, 巳=亥 (bộ 2 = bộ 1); '
        '6 đồ còn lại (酉 亥 丑 卯 午 申) không trùng bảng nào của bộ 1. Đồ trùng vẫn cắt riêng, ghiChu kèm "trùng nội dung bộ 1 sau chuẩn hóa".',
    ],
    'do': cac_do,
    'theoChiTran': cac_do_ct,
    'boQua': bo_qua,
    'bangNguyenVan': '\n'.join(nguyen_van + nguyen_van_ct),
}
json.dump(data, open(F_RA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(F_RA, 'a', encoding='utf-8').write('\n')
print(f"ghi {os.path.relpath(F_RA, GOC)}: bộ 1 {len(cac_do)} đồ + bộ 2 (chi trần) {len(cac_do_ct)} đồ (trùng bộ 1: {len(TRUNG_BO1)}) · "
      f"2 bản (wikisource {len(dong_dt_tat_ca)} dòng, kanripo {len(dong_kr_tat_ca)} dòng) · {len(nguyen_van + nguyen_van_ct)} dòng nguyên văn · "
      f"boQua {len(bo_qua)} đoạn · lệch hai bản bộ 1: {sorted(LECH_HAI_BAN)}, bộ 2: {sorted(LECH_HAI_BAN_CT)}")
