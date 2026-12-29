#!/usr/bin/env python3
"""Đợt 12 — 太乙金井局陰陽玄妙論 — cắt máy 12 ĐỒ bảng hình (18 飛星 theo 12 chi GIỜ sinh) → data JSON THAM KHẢO.

Nguồn (đã có trong docs/tham-khao/raw/):
  · 《紫微斗數》續道藏本 (zh.wikisource, pageid 254072, revid 11135824 — raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt):
    mục 太乙金井局陰陽玄妙論 (dòng 1483–1623) — 骨肉三局賦 chép "所有諸星條款，時辰刻數，鬧時於後" rồi công bố
    12 bảng theo 12 chi GIỜ: 卯 (bị dồn thành 1 dòng, mỗi sao kèm chú ngũ hành 木土水金火) + 辰巳午未申 (時陽)
    + 酉戌亥子丑寅 (時陰), mỗi bảng 18 ô xếp 7+7+4.
  · 《紫微斗數》涵芬樓影印本 (Kanripo KR5h0055, có đánh dấu trang pb — raw/nguon-dot9/raw.githubusercontent.com/KR5h0055_000.txt):
    cùng mục (dòng 1168–1274) — đối chiếu từng bảng, từng ô.

Bảng hình ĐÃ BỊ LÀM PHẲNG thành dòng chữ bởi bản chép: cutter GIỮ NGUYÊN các dòng làm phẳng (giữ đúng ký tự, kể cả
chữ lạ 祥/得/猩/纖/綠 và chú ngũ hành), KHÔNG dựng lại lưới ô, KHÔNG suy ra cung nào chứa sao nào, KHÔNG dịch
(dich bỏ theo hợp đồng) — chỉ hiển thị tham khảo: ghiChu 'bảng hình — tham khảo, không tính'; module hiển thị
src/tu-vi/thai-vat-kim-tinh.ts KHÔNG nối API/web (phiên chính làm).

Chạy:  python3 -I packages/engine/scripts/tu-vi-dot12-kim-tinh.py
"""
import hashlib
import json
import os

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


def sha256(duong):
    return hashlib.sha256(open(duong, 'rb').read()).hexdigest()


def dong(duong, so):
    """Dòng 1-based (bỏ khoảng trắng hai đầu)."""
    return open(duong, encoding='utf-8').read().split('\n')[so - 1].strip()


def chuan_hoa(s):
    """Chuẩn hoá biến thể chữ giữa hai bản để so nội dung bảng: bỏ khoảng trắng/nhãn ngoặc chú KR, quy 禄→祿, 阴隂→陰, 峕→時."""
    s = ''.join({'禄': '祿', '阴': '陰', '隂': '陰', '峕': '時'}.get(c, c) for c in s)
    return ''.join(c for c in s if c not in ' \t\n　()¶')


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

dong_dt_tat_ca = [1483, 1499] + [b[2][0] for b in BANG] + [so for b in BANG for so in b[3]]
dong_kr_tat_ca = [1168] + [b[4] for b in BANG] + [so for b in BANG for so in b[5]]

data = {
    'source': '太乙金井局陰陽玄妙論 — 12 đồ bảng hình 18 飛星 theo 12 chi GIỜ sinh (骨肉三局賦 công bố "所有諸星條款，時辰刻數，鬧時於後") của '
              '《紫微斗數》續道藏本 (https://zh.wikisource.org/wiki/紫微斗數 pageid 254072 revid 11135824; bản lưu raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt, '
              'mục dòng 1483–1623: bảng đã bị làm phẳng thành dòng chữ), đối chiếu từng bảng với 《紫微斗數》涵芬樓影印本 (Kanripo KR5h0055, '
              'https://raw.githubusercontent.com/kanripo/KR5h0055/master/KR5h0055_000.txt; bản lưu raw/nguon-dot9/raw.githubusercontent.com/KR5h0055_000.txt, '
              'mục dòng 1168–1274). Đợt 12, 29/12/2026 — BẢNG HÌNH THAM KHẢO HIỂN THỊ: không nối API/web, không tính.',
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
        '12 đồ = 12 bảng theo 12 chi GIỜ sinh ( 卯辰巳午未申時陽 — 酉戌亥子丑寅時陰, theo thứ tự sách); id kt_<chi Hán>, trường chi là tên Việt chuẩn của repo.',
        'Bảng hình đã bị bản chép làm phẳng thành dòng chữ (đồ 卯 dồn thành 1 dòng kèm chú ngũ hành 木土水金火 sau mỗi sao): cutter giữ NGUYÊN các dòng làm phẳng, '
        'KHÔNG dựng lại lưới ô, KHÔNG suy ra cung nào chứa sao nào, KHÔNG dịch (không có trường dich) — chỉ hiển thị tham khảo, không tính.',
        'Đối chiếu hai bản (chuẩn hoá 禄→祿, 阴隂→陰, 峕→時, bỏ ngoặc chú KR): 10/12 bảng trùng chữ; lệch đã biết: 未 ô 9 wikisource chép 綠 (KR chép 祿), '
        '子 ô 3 wikisource chép 猩 (KR để ô chữ hỏng □). Nhãn bảng KR chép 峕 thay 時, đồ 酉 chép 酉音 (音 = lỗi của 時), đồ 卯 chép 卯㬍 thay 卯傳, '
        'nhãn đồ 戌 rụng chữ chi ("峕(隂)") — giữ nguyên từng bản, không hiệu đính.',
        'Cùng mục còn có MỘT BỘ BẢNG THỨ HAI 12 đồ theo chi trần không chữ 時 (酉屬陰…申陽, dòng 1627–1743 wikisource / 1291–1342 KR, cùng xoay vòng 18 sao, '
        'bản KR mỗi hàng xếp 8+8+2) — đợt 12 chỉ cắt 12 đồ theo chi GIỜ của 骨肉三局賦, bộ thứ hai CHƯA cắt.',
        'Mỗi đồ đúng 18 ô (7+7+4; đồ 卯 36 ký tự = 18 sao × sao + chú): chữ lạ trong bảng (祥/得/猩/纖/綠…) là của bản chép — giữ nguyên ký tự, không sửa.',
    ],
    'do': cac_do,
    'bangNguyenVan': '\n'.join(nguyen_van),
}
json.dump(data, open(F_RA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(F_RA, 'a', encoding='utf-8').write('\n')
print(f"ghi {os.path.relpath(F_RA, GOC)}: {len(cac_do)} đồ · 2 bản (wikisource {len(dong_dt_tat_ca)} dòng, kanripo {len(dong_kr_tat_ca)} dòng) · "
      f"{len(nguyen_van)} dòng nguyên văn · lệch hai bản đã ghi: {sorted(LECH_HAI_BAN)}")
