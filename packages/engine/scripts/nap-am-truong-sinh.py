#!/usr/bin/env python3
"""Đợt 9 — vòng 12 giai đoạn (长生 … 养) theo NGŨ HÀNH NẠP ÂM CỦA NĂM SINH, dùng cho các câu 纳音 của 《紫微斗數全書》 卷三
("纳音墓库看何宫 如水生人墓辰…", "生逢败地…水土长生见甲申…安命在酉败地", "绝处逢生…水土绝在巳安命在巳为绝地").

Nguồn (bản thảo đã lưu trong docs/tham-khao/raw/, xem _fetch-log.txt của từng thư mục):
  · 《張果星宗》 (zh.wikisource, revid 1378614) — mục 五行長生例、以生年纳音所取: bảng ĐỦ 12 giai đoạn × 5 hành, chữ Thủy và Thổ chung một dòng.
  · 《神峰通考》 (zh.wikisource, revid 1378606) — thứ tự 12 giai đoạn + 四生 / 四败 / 四官 / 四库 / 四绝 của 5 hành (đối chiếu chéo).

Cắt MÁY từ bản thảo (mỗi dòng đọc đúng số dòng, kèm assert) → in data/tu-vi/nap-am-truong-sinh.json. KHÔNG bao giờ sửa tay file data.
Biến thể có nguồn khác (đối chiếu đợt 9, docs/tham-khao/tu-vi-nguon-dot9-r2.json): theo 10 THIÊN CAN thì 戊 sinh ở 寅 (火土同宮) — 《三命通會》;
đó là vòng của Tử Bình (data/rules/truong-sinh.json), KHÔNG dùng cho nạp âm: mọi nguồn nạp âm đều lấy theo ngũ hành, Thổ theo Thủy (水土同宮).

Chạy:  python3 -I packages/engine/scripts/nap-am-truong-sinh.py
"""
import hashlib
import json
import os

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
RAW = os.path.join(GOC, 'docs', 'tham-khao', 'raw')
F_TRUONG_QUA = os.path.join(RAW, 'than-sat-dot3', '01-truong-qua-tinh-to.wiki.txt')
F_THAN_PHONG = os.path.join(RAW, 'than-sat-co-thu-web', '01-than-phong-thong-khao.wiki.txt')
F_RA = os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'nap-am-truong-sinh.json')

CHI_VI = list('子丑寅卯辰巳午未申酉戌亥')
CHI_VIET = dict(zip(CHI_VI, ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']))
HANH_VIET = {'木': 'Mộc', '火': 'Hỏa', '土': 'Thổ', '水': 'Thủy', '金': 'Kim'}
GIAI_DOAN_HAN = ['长生', '沐浴', '冠带', '临官', '帝旺', '衰', '病', '死', '墓', '绝', '胎', '养']
GIAI_DOAN_VIET = json.load(open(os.path.join(GOC, 'packages', 'engine', 'data', 'rules', 'truong-sinh.json'), encoding='utf-8'))['hanViet']
assert [GIAI_DOAN_VIET[g] for g in GIAI_DOAN_HAN] == ['Trường Sinh', 'Mộc Dục', 'Quan Đới', 'Lâm Quan', 'Đế Vượng', 'Suy', 'Bệnh', 'Tử', 'Mộ', 'Tuyệt', 'Thai', 'Dưỡng']


def sha256(duong):
    return hashlib.sha256(open(duong, 'rb').read()).hexdigest()


def dong(duong, so):
    """Dòng 1-based của bản thảo (bỏ ký tự khoảng trắng toàn chiều ở hai đầu)."""
    return open(duong, encoding='utf-8').read().split('\n')[so - 1].strip().lstrip('\u3000').strip()


# ─── 《張果星宗》 五行長生例 ───
D_TIEU_DE, D_GIAI_DOAN, D_BON_HANG, D_CHU_THICH = 881, 882, range(883, 887), range(887, 892)
assert dong(F_TRUONG_QUA, D_TIEU_DE) == '五行长生例、以生年纳音所取', dong(F_TRUONG_QUA, D_TIEU_DE)
tat_ca_giai_doan = dong(F_TRUONG_QUA, D_GIAI_DOAN).replace('\u3000', '')
assert len(tat_ca_giai_doan) == 12, tat_ca_giai_doan          # 生败冠官旺衰病死墓绝胎养 — mỗi giai đoạn MỘT chữ
theo_hanh = {}
nguyen_van = [dong(F_TRUONG_QUA, D_TIEU_DE), '\t' + dong(F_TRUONG_QUA, D_GIAI_DOAN)]
for so in D_BON_HANG:
    d = dong(F_TRUONG_QUA, so)
    han, chi = d.split('：')
    chi = chi.strip().rstrip('。')
    assert len(chi) == 12 and all(c in CHI_VI for c in chi), d
    cac_hanh = [HANH_VIET[c] for c in han]
    assert cac_hanh in (['Mộc'], ['Hỏa'], ['Thổ', 'Thủy'], ['Kim']), han
    for h in cac_hanh:
        theo_hanh[h] = [CHI_VIET[c] for c in chi]
    nguyen_van.append(d)
for so in D_CHU_THICH:
    nguyen_van.append(dong(F_TRUONG_QUA, so))
# sách tự chú 5 chữ tắt đầu của dòng tiêu đề (dòng 887–891, theo đúng thứ tự ô 0–4): 生即长生，败即沐浴，冠即冠带，官即临官，帝即帝旺
# → xác nhận cột tiêu đề 就是 12 giai đoạn chuẩn; ô 1 sách gọi là 败 (沐浴), ô 4 tiêu đề viết 旺 (帝旺)
for lech, (viet_tat, giai_doan) in enumerate([('生即长生', '长生'), ('败即沐浴', '沐浴'), ('冠即冠带', '冠带'), ('官即临官', '临官'), ('帝即帝旺', '帝旺')]):
    assert dong(F_TRUONG_QUA, D_CHU_THICH.start + lech) in (viet_tat + '，', viet_tat + '。'), dong(F_TRUONG_QUA, D_CHU_THICH.start + lech)
    assert GIAI_DOAN_HAN[lech] == giai_doan == viet_tat[2:], (lech, giai_doan)
    assert tat_ca_giai_doan[lech] == viet_tat[0] or tat_ca_giai_doan[lech] in giai_doan, (lech, tat_ca_giai_doan[lech])
assert set(theo_hanh) == set(HANH_VIET.values()), theo_hanh
assert theo_hanh['Thổ'] == theo_hanh['Thủy']            # 土水 cùng một dòng của sách

# ─── 《神峰通考》: thứ tự 12 giai đoạn + 四生/四败/四官/四库/四绝 — đối chiếu chéo từng vị trí ───
D_THU_TU, D_TU = 2345, {'长生': 2347, '沐浴': 2349, '临官': 2351, '墓': 2353, '绝': 2355}
TU_KHOA = {'长生': '生', '沐浴': '败', '临官': '官', '墓': '库', '绝': '绝'}      # 火生在寅 · 水土败在酉 · 水土临官在亥 · 火库居戌 · 火绝在亥
assert dong(F_THAN_PHONG, D_THU_TU) == '，'.join(GIAI_DOAN_HAN) + '。'
so_kiem = 0
for giai_doan, so in D_TU.items():
    d = dong(F_THAN_PHONG, so)
    da_thay = set()
    for me in d.split(' ', 1)[1].rstrip('。').split('，'):
        ds_hanh, phan_sau = (['Thủy', 'Thổ'], me[2:]) if me.startswith('水土') else ([HANH_VIET[me[0]]], me[1:])
        assert TU_KHOA[giai_doan] in phan_sau, (me, giai_doan)
        for h in ds_hanh:
            assert theo_hanh[h][GIAI_DOAN_HAN.index(giai_doan)] == CHI_VIET[phan_sau[-1]], (giai_doan, h, me, theo_hanh[h])
            da_thay.add(h)
            so_kiem += 1
    assert da_thay == set(HANH_VIET.values()), (giai_doan, da_thay)
assert so_kiem == 25

data = {
    'source': 'Vòng 12 giai đoạn theo NGŨ HÀNH NẠP ÂM của năm sinh — 《張果星宗》 mục 五行長生例、以生年纳音所取 (https://zh.wikisource.org/wiki/張果星宗, revid 1378614; bản lưu raw/than-sat-dot3/01-truong-qua-tinh-to.wiki.txt, dòng 881–891); '
              'đối chiếu chéo 《神峰通考》 (https://zh.wikisource.org/wiki/神峰通考, revid 1378606; raw/than-sat-co-thu-web/01-than-phong-thong-khao.wiki.txt, dòng 2345–2355: thứ tự 12 giai đoạn + 四生/四败/四官/四库/四绝). Đợt 9, 28/12/2026.',
    'methodFlag': 'CUT-MAY-FROM-RAW',
    'khoQuyet': '五行长生例、以生年纳音所取 — lấy ngũ hành NẠP ÂM CỦA NĂM SINH tra bảng: hành nào sinh ở chi nào rồi đi THUẬN 12 cung theo thứ tự 长生, 沐浴(败), 冠带, 临官(官), 帝旺, 衰, 病, 死, 墓(库), 绝, 胎, 养. Chữ Thủy và Thổ chung một dòng của sách (水土同宮: 长生 ở Thân, 败 ở Dậu, 墓 ở Thìn, 绝 ở Tỵ).',
    'nguon': {
        'truongQua': {'ten': '《張果星宗》 五行長生例', 'raw': 'raw/than-sat-dot3/01-truong-qua-tinh-to.wiki.txt', 'url': 'https://zh.wikisource.org/wiki/張果星宗', 'revid': '1378614', 'dòng': [D_TIEU_DE, D_GIAI_DOAN, *D_BON_HANG, *D_CHU_THICH], 'sha256': sha256(F_TRUONG_QUA)},
        'thanPhong': {'ten': '《神峰通考》 四生/四败/四官/四库/四绝', 'raw': 'raw/than-sat-co-thu-web/01-than-phong-thong-khao.wiki.txt', 'url': 'https://zh.wikisource.org/wiki/神峰通考', 'revid': '1378606', 'dòng': [D_THU_TU, *D_TU.values()], 'sha256': sha256(F_THAN_PHONG)},
    },
    'giaiDoan': [{'han': g, 'viet': GIAI_DOAN_VIET[g]} for g in GIAI_DOAN_HAN],
    'theoNguHanh': theo_hanh,        # {hành: [12 chi theo thứ tự 12 giai đoạn]}
    'bangNguyenVan': '\n'.join(nguyen_van),
    'bienThe': [
        'Theo 10 THIÊN CAN (Tử Bình) thì 戊 sinh ở 寅 — 火土同宮 (《三命通會》; xem docs/tham-khao/tu-vi-nguon-dot9-r2.json mục napAm, trích "阳火者，丙火也，丙生于寅…即戊土也，赖丙火而生焉"). Engine dùng vòng ấy cho Tử Bình (data/rules/truong-sinh.json). '
        'Với NẠP ÂM (các câu 纳音 của 《全書》) thì lấy theo NGŨ HÀNH, Thổ theo Thủy — 《張果星宗》 ghi rõ "以生年纳音所取",《神峰通考》 xếp "水土" chung; chính 《全書》 卷一 lấy ví dụ "巳為水土所絕之地".',
    ],
}
json.dump(data, open(F_RA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(F_RA, 'a', encoding='utf-8').write('\n')
print(f'ghi {os.path.relpath(F_RA, GOC)}: 5 hành × 12 giai đoạn · đối chiếu 神峰通考 khớp 5×5 = 25 vị trí')
