#!/usr/bin/env python3
"""Đợt 10 — PHONG THỦY NĂM (年神方位 theo năm): Thái Tuế · Tuế Phá · Tam Sát (劫煞/災煞/歲煞) · 伏兵大禍 ·
歲德/歲德合 · 喜神/福神/財神方位 (theo can năm) · 九星 theo năm (年紫白入中) · 命卦 theo năm sinh.

Nguồn (bản thảo đã lưu trong docs/tham-khao/raw/):
  · 《欽定協紀辨方書》 (zh.wikisource, raw/phong-thuy-co-thu/zh.wikisource.org/):
      卷02 dòng 209 — 九曜/九星名義 (貪狼為一白屬水 … 右弼為九紫屬火) — tên + ngũ hành 9 sao;
      卷03 dòng 76 (歲德) · 91 (歲德合) · 141–142 (太歲 百神之統/不可向) · 154 (歲破 = 太歲所衝之辰, 子年在午順行)
      · 406 (劫煞) · 419 (災煞 = 劫煞前一辰) · 429 (歲煞 + 考原: 申子辰 tam sát ở Nam 巳午未) · 451 (伏兵大禍);
      卷09 立成 (tiêu đề 年神從嵗干起者 / 年神隨歲支順行者 — bảng gốc để trống trong raw, chỉ ràng buộc trật tự);
      卷34 dòng 59 — 太歳可坐不可向三煞可向不可坐.
  · 《玉匣記》 (yu-xia-ji.wiki.txt) dòng 2599–2627: 喜神方位歌 · 福神方位歌 · 財神方位歌.
  · Nguồn hiện đại (đều ghi rõ METHOD-HEURISTIC): zh.wikipedia 九宮飛星圖 (revid 94009983) + www.163.com
    流年紫白星起例 (đối chéo quy tắc 年紫白入中); www.fushantang.com 命卦速查表 (công thức + bảng 1924–2013);
    www.yixiansheng.com (nguồn chéo 東四命/西四命).
Cắt MÁY từ bản thảo (mỗi trích đọc đúng số dòng, kèm assert) → in data/phong-thuy/phong-thuy-nam.json.
KHÔNG bao giờ sửa tay file data. Chuỗi Hán trong data là TRÍCH NGUYÊN VĂN (giữ cả biến thể chữ của nguồn).

Chạy:  python3 -I packages/engine/scripts/phong-thuy-nam.py
"""
import hashlib
import json
import os
import re

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
RAW_CT = os.path.join(GOC, 'docs', 'tham-khao', 'raw', 'phong-thuy-co-thu', 'zh.wikisource.org')
RAW_VN = os.path.join(GOC, 'docs', 'tham-khao', 'raw', 'phong-thuy-vn')
F_J02 = os.path.join(RAW_CT, 'quyen-02.wiki.txt')
F_J03 = os.path.join(RAW_CT, 'quyen-03.wiki.txt')
F_J09 = os.path.join(RAW_CT, 'quyen-09.wiki.txt')
F_J34 = os.path.join(RAW_CT, 'quyen-34.wiki.txt')
F_YXJ = os.path.join(RAW_CT, 'yu-xia-ji.wiki.txt')
F_WIKI = os.path.join(RAW_VN, 'zh.wikipedia.org', 'cuu-tinh.wiki.txt')
F_163 = os.path.join(RAW_VN, 'www.163.com', 'cuu-tinh-pai-fa.html')
F_MQ = os.path.join(RAW_VN, 'www.fushantang.com', 'menh-que-tra-qua-nam.html.big5.txt')
F_MQ2 = os.path.join(RAW_VN, 'www.yixiansheng.com', 'cong-thuc-men-que.html')
F_RA = os.path.join(GOC, 'packages', 'engine', 'data', 'phong-thuy', 'phong-thuy-nam.json')

METHOD = 'CUT-MAY-FROM-RAW'        # hằng cắt máy từ raw — không ô dữ liệu nào gõ tay
HEURISTIC = 'METHOD-HEURISTIC'     # quy tắc 古書 không chép, lấy từ nguồn hiện đại (ghi rõ ở mục dùng)

CAN = '甲乙丙丁戊己庚辛壬癸'
CHI = '子丑寅卯辰巳午未申酉戌亥'


def sha256(duong):
    return hashlib.sha256(open(duong, 'rb').read()).hexdigest()


def dong(duong, so):
    """Dòng 1-based của bản thảo (bỏ ký tự khoảng trắng / \u3000 ở hai đầu)."""
    return open(duong, encoding='utf-8').read().split('\n')[so - 1].strip().lstrip('\u3000').strip()


TRICH = []   # sổ trích: mỗi ô cắt máy ghi (nhãn nguồn, dòng, trích) — tự kiểm cuối bài assert lại toàn bộ
FILE_NHAN = {'協紀卷02': F_J02, '協紀卷03': F_J03, '協紀卷09': F_J09, '協紀卷34': F_J34, '玉匣記': F_YXJ,
             'wiki九宮': F_WIKI, '163九星': F_163, '福山堂': F_MQ, '易先生': F_MQ2}


def cat(nhan, duong, so, trich):
    """Cắt máy: assert trích là chuỗi con của dòng `so` trong file nguồn, ghi sổ, trả về trích."""
    assert trich in dong(duong, so), (nhan, so, trich)
    TRICH.append({'file': nhan, 'dong': so, 'trich': trich})
    return trich


def cau(nhan, duong, so, trich):
    """Trích ghi vào `cau` của data (cắt qua `cat`)."""
    return {'file': os.path.basename(duong), 'dong': so, 'trich': cat(nhan, duong, so, trich)}


# ════════════ 協紀辨方書 卷03 — 年神 theo CHI năm (Thái Tuế / Tuế Phá) ════════════
thaiTue = {
    'moTa': 'Thái Tuế (太歲) — thần của năm, đóng tại cung CHI của năm (âm lịch); là 百神之統 (「年中天子」), '
            'kỵ HƯỚNG (不可向) mà chỉ có thể ngồi (可坐 — 卷34: 太歳可坐不可向).',
    'cau': [cau('協紀卷03', F_J03, 141, '神樞經曰太歲人君之象率領諸神統正方位斡運時序總成歲功'),
            cau('協紀卷03', F_J03, 141, '營造宫闕開拓封疆不可向之'),
            cau('協紀卷03', F_J03, 142, '太歲為百神之統俗謂之年中天子'),
            cau('協紀卷03', F_J03, 142, '太歲君象其方固上吉之方而非下民之所敢用'),
            cau('協紀卷34', F_J34, 59, '太歳可坐不可向三煞可向不可坐')],
    'quyTac': 'chi năm xem',
}
assert dong(F_J34, 59).startswith('太歳可坐不可向'), '卷34/59 phải mở đầu bằng 太歳可坐不可向'
tuoiPha = {
    'moTa': 'Tuế Phá (歲破) — chi ĐỐI DIỆN chi Thái Tuế trên vòng 12 chi (đại xung); kỵ興造移徙嫁娶逺行, '
            'riêng 戰伐向之吉 (向歲破 = 坐太歲).',
    'cau': [cau('協紀卷03', F_J03, 154, '廣聖厯曰歲破者太歲所衝之辰也'),
            cau('協紀卷03', F_J03, 154, '明時總要曰歲破者子年在午順行十二辰是也'),
            cau('協紀卷03', F_J03, 142, '抵太歲名曰歲下負太歲名曰歲破')],
    'quyTac': 'chi đối diện chi Thái Tuế',
}

# ════════════ 協紀辨方書 卷03 — 三煞 (劫煞 · 災煞 · 歲煞) — 4 nhóm tam hợp ════════════
def sau(c):
    """Chi đứng liền sau (災煞 = 劫煞前一辰 theo trật tự vòng 12 chi)."""
    return CHI[(CHI.index(c) + 1) % 12]


BIEN_THE_CHI = {'卯': '夘', '巳': '已'}     # biến thể chữ của nguồn (giữ nguyên trong trích, ô bảng dùng chữ chuẩn)


def co(chu, trich):
    return chu in trich or BIEN_THE_CHI.get(chu, chu) in trich


trich_406 = cat('協紀卷03', F_J03, 406, '李鼎祚曰寅午戌歲在亥亥夘未歲在申申子辰歲在巳巳酉丑歲在寅是也')
trich_419 = cat('協紀卷03', F_J03, 419, dong(F_J03, 419))     # nguyên văn cả dòng (hai nhóm 災煞 sách chép 餘倣此)
trich_429 = cat('協紀卷03', F_J03, 429, '李鼎祚曰寅午戌煞在丑巳酉丑煞在辰申子辰煞在未亥夘未煞在戌')
trich_429_ko = cat('協紀卷03', F_J03, 429, '如申子辰合水局水旺於北方南方其衝也故三煞在南方巳午未餘倣此')
# bảng: (nhóm, âm/dương, ngũ hành nhóm, trích 劫煞 trong dòng 406, trích 歲煞 trong dòng 429, hướng, nguồn hướng)
TAM_SAT = [('寅午戌', 'dương', 'Hỏa', '寅午戌歲在亥', '寅午戌煞在丑', 'Bắc', 'hướng Bắc (亥子丑 tự vậy — đối diện nhóm Hỏa)'),
           ('申子辰', 'dương', 'Thủy', '申子辰歲在巳', '申子辰煞在未', 'Nam', '考原 (dòng 429): 故三煞在南方巳午未'),
           ('巳酉丑', 'âm', 'Kim', '巳酉丑歲在寅', '巳酉丑煞在辰', 'Đông', 'suy theo phép 考原 (餘倣此) — đối diện nhóm Kim'),
           ('亥卯未', 'âm', 'Mộc', '亥夘未歲在申', '亥夘未煞在戌', 'Tây', 'suy theo phép 考原 (餘倣此) — đối diện nhóm Mộc')]
bang_tam_sat = {}
for nhom, ad, hanh, trich_kiet, trich_tue, huong, nguon_huong in TAM_SAT:
    kiet = cat('協紀卷03', F_J03, 406, trich_kiet)[-1]                    # 劫煞 = chi cuối của trích dòng 406
    tue = cat('協紀卷03', F_J03, 429, trich_tue)[-1]                       # 歲煞 = chi cuối của trích dòng 429
    tai = sau(kiet)                                                        # 災煞 = 劫煞前一辰 (dòng 419)
    assert co(kiet, trich_406) and co(tue, trich_429) and co(tai, trich_419), (nhom, kiet, tai, tue)   # mỗi ô có chữ Hán trong trích nhóm mình (chấp nhận biến thể chữ)
    huong_chi = kiet + tai + tue
    assert tue == sau(tai), (nhom, huong_chi)                              # 3 chi liên tiếp theo vòng 12 chi
    assert (CHI.index(nhom[1]) + 6) % 12 == CHI.index(tai), (nhom, huong_chi)   # tam sát đối diện chi giữa của nhóm (hướng = phía đối diện)
    if huong == 'Nam':                                                     # nhóm duy nhất câu nguồn nêu đích danh
        assert '巳午未' in trich_429_ko and huong_chi == '巳午未', huong_chi
    bang_tam_sat[nhom] = {'dong': ad, 'nguHanh': hanh,
                          'vi': {'kietSat': kiet, 'taiSat': tai, 'tueSat': tue, 'huong': f'{huong}({huong_chi})'},
                          'nguonHuong': nguon_huong}
tamSat = {
    'moTa': '三煞 = 劫煞 + 災煞 + 歲煞 — 3 chi liên tiếp của nhóm tam hợp NGƯỢC chi năm; hướng này kỵ nhất, '
            '不可向也不可坐 (ngược với 太歳可坐不可向 — 卷34/59).',
    'bang': bang_tam_sat,
    'cau': [cau('協紀卷03', F_J03, 406, '神樞經曰劫煞者歲之隂氣也'),
            cau('協紀卷03', F_J03, 406, '李鼎祚曰寅午戌歲在亥亥夘未歲在申申子辰歲在巳巳酉丑歲在寅是也'),
            cau('協紀卷03', F_J03, 419, '神樞經曰災煞者五行隂氣之位也'),
            cau('協紀卷03', F_J03, 419, '常居劫煞前一辰'),
            cau('協紀卷03', F_J03, 419, '申子辰年合水局水絶於已故劫煞在巳胎於午又水與午火相尅故災煞在午也'),
            cau('協紀卷03', F_J03, 419, '巳酉丑年合金局金絶於寅故劫煞在寅胎於夘又金與夘木相尅故災煞在夘也'),
            cau('協紀卷03', F_J03, 429, '李鼎祚曰寅午戌煞在丑巳酉丑煞在辰申子辰煞在未亥夘未煞在戌'),
            cau('協紀卷03', F_J03, 429, '如申子辰合水局水旺於北方南方其衝也故三煞在南方巳午未餘倣此'),
            cau('協紀卷34', F_J34, 59, '太歳可坐不可向三煞可向不可坐')],
    'ghiChu': 'hướng = phía ĐỐI DIỆN nhóm chi (考原 dòng 429: 申子辰 hợp thủy cục, thủy vượng Bắc → tam sát Nam 巳午未 — '
              'câu nguồn dứt 餘倣此 nên 3 nhóm còn lại suy cùng phép, ghi rõ ở nguonHuong từng nhóm); '
              'nguồn chép 夘 (biến thể của 卯) và 已 (biến thể của 巳 ở câu 水絶於已) — giữ nguyên văn trích.',
}

# ════════════ 協紀辨方書 卷03 — 伏兵大禍 ════════════
trich_451 = cat('協紀卷03', F_J03, 451, '黎幹曰寅午戌歲伏兵在壬大禍在癸亥夘未歲伏兵在庚大禍在辛申子辰歲伏兵在丙大禍在丁巳酉丑歲伏兵在甲大禍在乙是也')
trich_451_ko = cat('協紀卷03', F_J03, 451, '如申子辰年三煞在巳午未伏兵大禍則在丙丁是也')
PB_DH = [('寅午戌', '寅午戌歲伏兵在壬大禍在癸', '壬', '癸'), ('申子辰', '申子辰歲伏兵在丙大禍在丁', '丙', '丁'),
         ('巳酉丑', '巳酉丑歲伏兵在甲大禍在乙', '甲', '乙'), ('亥卯未', '亥夘未歲伏兵在庚大禍在辛', '庚', '辛')]
bang_pb = {}
for nhom, trich, pb, dh in PB_DH:
    cat('協紀卷03', F_J03, 451, trich)
    assert pb in trich and dh in trich, (nhom, trich)
    bang_pb[nhom] = {'phuBinh': pb, 'daiHoa': dh}
phuBinhDaiHoa = {
    'moTa': '伏兵 (can DƯƠNG của ngũ hành nhóm xung với chi năm) + 大禍 (can ÂM) — 夾處於三煞之間 (考原 dòng 451).',
    'bang': bang_pb,
    'cau': [cau('協紀卷03', F_J03, 451, '厯例曰伏兵大禍者歲之五兵也'),
            {'file': 'quyen-03.wiki.txt', 'dong': 451, 'trich': trich_451},
            {'file': 'quyen-03.wiki.txt', 'dong': 451, 'trich': trich_451_ko}],
}

# ════════════ 協紀辨方書 卷03 — 歲德 / 歲德合 (theo CAN năm) ════════════
trich_76 = cat('協紀卷03', F_J03, 76, '廣聖厯曰甲德在甲乙德在庚丙德在丙丁德在壬戊德在戊己德在甲庚德在庚辛德在丙壬德在壬癸德在戊')
TUC_DUC = {'甲': '甲', '乙': '庚', '丙': '丙', '丁': '壬', '戊': '戊', '己': '甲', '庚': '庚', '辛': '丙', '壬': '壬', '癸': '戊'}
for can, ket_qua in TUC_DUC.items():
    assert f'{can}德在{ket_qua}' in trich_76, (can, ket_qua)
tucDuc = {
    'moTa': '歲德 — đức thần của năm theo can; 五陽干當位自得 (can dương tự tại), 五隂干取其合 (can âm lấy can hợp).',
    'bang': TUC_DUC,
    'cau': [{'file': 'quyen-03.wiki.txt', 'dong': 76, 'trich': trich_76}],
    'quyTac': 'can năm xem',
}
trich_91 = cat('協紀卷03', F_J03, 91, '甲年在己乙年在乙丙年在辛丁年在丁戊年在癸巳年在己庚年在乙辛年在辛壬年在丁癸年在癸')
TUC_DUC_HOP = {'甲': '己', '乙': '乙', '丙': '辛', '丁': '丁', '戊': '癸', '己': '己', '庚': '乙', '辛': '辛', '壬': '丁', '癸': '癸'}
for can, ket_qua in TUC_DUC_HOP.items():
    if can == '己':
        assert '巳年在己' in trich_91          # LỖI CHỮ của nguồn: 巳 phải là 己 (歲德己 hợp vẫn là 己 — khớp bảng hợp đồng)
    else:
        assert f'{can}年在{ket_qua}' in trich_91, (can, ket_qua)
tucDucHop = {
    'moTa': '歲德合 — can hợp (五合) của 歲德; nguồn chép 歲德屬陽歲德合屬隂.',
    'bang': TUC_DUC_HOP,
    'cau': [{'file': 'quyen-03.wiki.txt', 'dong': 91, 'trich': trich_91}],
    'quyTac': 'can năm xem',
    'ghiChu': 'nguồn chép 「巳年在己」 là LỖI CHỮ của trang (phải là 己年在己 — khớp bảng đối chiếu hợp đồng: 己→己); giữ nguyên văn trích.',
}

# ════════════ 協紀辨方書 卷09 立成 + huong12Chi ════════════
assert dong(F_J09, 8) == '立成' and dong(F_J09, 16) == '{{SK anchor|年神從嵗干起者}}' and dong(F_J09, 36) == '{{SK anchor|年神隨歲支順行者}}', \
    '卷09: bảng 立成 trong raw để TRỐNG (ảnh chưa transcribe) — chỉ cắt được các tiêu đề nhóm 年神'
cat('協紀卷09', F_J09, 8, '立成')
cat('協紀卷09', F_J09, 16, '年神從嵗干起者')
cat('協紀卷09', F_J09, 36, '年神隨歲支順行者')
huong12Chi = {}
for tv, han, nhan in [('Tý', '子', '正北'), ('Sửu', '丑', '北偏東'), ('Dần', '寅', '東偏北'), ('Mão', '卯', '正東'),
                      ('Thìn', '辰', '東南偏東'), ('Tị', '巳', '南偏東'), ('Ngọ', '午', '正南'), ('Mùi', '未', '南偏西'),
                      ('Thân', '申', '西偏南'), ('Dậu', '酉', '正西'), ('Tuất', '戌', '西偏北'), ('Hợi', '亥', '北偏西')]:
    huong12Chi[tv] = f'{han}({nhan})'
assert ''.join(v[0] for v in huong12Chi.values()) == CHI, 'huong12Chi phải đủ 12 chi đúng trật tự'

# ════════════ 玉匣記 — 喜神 / 福神 / 財神方位歌 (theo CAN năm) ════════════
cat('玉匣記', F_YXJ, 2599, '喜神方位歌')
cat('玉匣記', F_YXJ, 2617, '福神方位歌')
cat('玉匣記', F_YXJ, 2622, '財神方位歌')
trich_2604 = cat('玉匣記', F_YXJ, 2604, '甲己在艮乙庚乾， 丙辛坤位喜神安，')
trich_2608 = cat('玉匣記', F_YXJ, 2608, '丁壬只在離宮坐， 戊癸遊來在巽間。')
HY = [('甲己在艮', 2604, '甲己', '艮(Đông Bắc)'), ('乙庚乾', 2604, '乙庚', '乾(Tây Bắc)'), ('丙辛坤', 2604, '丙辛', '坤(Tây Nam)'),
      ('丁壬只在離宮坐', 2608, '丁壬', '離(Nam)'), ('戊癸遊來在巽間', 2608, '戊癸', '巽(Đông Nam)')]
bang_hy = {}
for trich, so_dong, cans, gia_tri in HY:
    cat('玉匣記', F_YXJ, so_dong, trich)
    for can in cans:
        bang_hy[can] = gia_tri
assert ''.join(sorted(bang_hy, key=CAN.index)) == CAN and len(bang_hy) == 10
hyThan = {
    'moTa': '喜神方位 theo can NĂM',
    'bang': bang_hy,
    'cau': [{'file': 'yu-xia-ji.wiki.txt', 'dong': 2604, 'trich': trich_2604},
            {'file': 'yu-xia-ji.wiki.txt', 'dong': 2608, 'trich': trich_2608}],
}
trich_2618 = cat('玉匣記', F_YXJ, 2618, '甲乙東南是福神，丙丁正東是堪宜，')
trich_2620 = cat('玉匣記', F_YXJ, 2620, '戊北己南庚辛坤，壬在乾方癸在西。')
PHUC = [('甲乙東南是福神', 2618, '甲乙', '東南(Đông Nam)'), ('丙丁正東是堪宜', 2618, '丙丁', '正東(Đông)'),
        ('戊北', 2620, '戊', '北(Bắc)'), ('己南', 2620, '己', '南(Nam)'),
        ('庚辛坤', 2620, '庚辛', '坤(Tây Nam)'), ('壬在乾方', 2620, '壬', '乾(Tây Bắc)'), ('癸在西', 2620, '癸', '西(Tây)')]
bang_phuc = {}
for trich, so_dong, cans, gia_tri in PHUC:
    cat('玉匣記', F_YXJ, so_dong, trich)
    for can in cans:
        bang_phuc[can] = gia_tri
assert ''.join(sorted(bang_phuc, key=CAN.index)) == CAN and len(bang_phuc) == 10
phucThan = {
    'moTa': '福神方位 theo can NĂM',
    'bang': bang_phuc,
    'cau': [{'file': 'yu-xia-ji.wiki.txt', 'dong': 2618, 'trich': trich_2618},
            {'file': 'yu-xia-ji.wiki.txt', 'dong': 2620, 'trich': trich_2620}],
}
trich_2623 = cat('玉匣記', F_YXJ, 2623, '甲乙東北是財神，丙丁向在西南尋，')
trich_2625 = cat('玉匣記', F_YXJ, 2625, '戊己正北坐方位，庚辛正東去安身，')
trich_2627 = cat('玉匣記', F_YXJ, 2627, '壬癸原來正南坐，便是財神方位真。')
TAI = [('甲乙東北是財神', 2623, '甲乙', '東北(Đông Bắc)'), ('丙丁向在西南尋', 2623, '丙丁', '西南(Tây Nam)'),
       ('戊己正北坐方位', 2625, '戊己', '正北(Bắc)'), ('庚辛正東去安身', 2625, '庚辛', '正東(Đông)'),
       ('壬癸原來正南坐', 2627, '壬癸', '正南(Nam)')]
bang_tai = {}
for trich, so_dong, cans, gia_tri in TAI:
    cat('玉匣記', F_YXJ, so_dong, trich)
    for can in cans:
        bang_tai[can] = gia_tri
assert ''.join(sorted(bang_tai, key=CAN.index)) == CAN and len(bang_tai) == 10
taiThan = {
    'moTa': '財神方位 theo can NĂM',
    'bang': bang_tai,
    'cau': [{'file': 'yu-xia-ji.wiki.txt', 'dong': 2623, 'trich': trich_2623},
            {'file': 'yu-xia-ji.wiki.txt', 'dong': 2625, 'trich': trich_2625},
            {'file': 'yu-xia-ji.wiki.txt', 'dong': 2627, 'trich': trich_2627}],
    'bienThe': '玉匣記 mục chọn NGÀY (can ngày); áp cho can NĂM theo lệ thông thư hiện đại — ghi rõ',
}

# ════════════ 協紀辨方書 卷02 dòng 209 — 九星 tên + ngũ hành ════════════
trich_209_vi_tri = cat('協紀卷02', F_J02, 209, '其法以貪狼巨門禄存文曲廉貞武曲破軍左輔右弼為序')
SAO = [(1, 'Nhất Bạch', '一白', '貪狼', 'Thủy', '貪狼為一白屬水', ''),
       (2, 'Nhị Hắc', '二黑', '巨門', 'Thổ', '巨門為二黑屬土', ''),
       (3, 'Tam Bích', '三碧', '禄存', 'Mộc', '禄存為三碧文曲為四緑屬木', '屬木 chỉ viết một lần cho 3碧/4綠'),
       (4, 'Tứ Lục', '四緑', '文曲', 'Mộc', '文曲為四緑屬木', ''),
       (5, 'Ngũ Hoàng', '五黄', '廉貞', 'Thổ', '廉貞為五黄屬土', ''),
       (6, 'Lục Bạch', '六白', '武曲', 'Kim', '武曲為六白破軍為七赤屬金', '屬金 chỉ viết một lần cho 6白/7赤'),
       (7, 'Thất Xích', '七赤', '破軍', 'Kim', '破軍為七赤屬金', ''),
       (8, 'Bát Bạch', '八白', '左輔', 'Thổ', '左輔為八白屬土', ''),
       (9, 'Cửu Tử', '九紫', '右弼', 'Hỏa', '右弼為九紫屬火', '')]
HANH_CHU = {'Thủy': '水', 'Thổ': '土', 'Mộc': '木', 'Kim': '金', 'Hỏa': '火'}
SO_HAN = '一二三四五六七八九'
assert re.search(''.join(x[3] for x in SAO), trich_209_vi_tri), 'trật tự 9 sao phải khớp câu 為序'
sao = {}
for so, ten, ten_han, ten_sao, hanh, trich, ghi_chu in SAO:
    trich_d = cat('協紀卷02', F_J02, 209, trich)
    assert f'{ten_sao}為{ten_han}' in trich_d and HANH_CHU[hanh] in trich_d, (so, trich)   # tên + hành đều nằm trong trích
    o = {'ten': ten, 'tenHan': ten_han, 'tenSao': ten_sao, 'nguHanh': hanh,
         'cau': [{'file': 'quyen-02.wiki.txt', 'dong': 209, 'trich': trich_d}]}
    if ghi_chu:
        o['ghiChu'] = ghi_chu
    sao[str(so)] = o
trich_wiki_hanh = cat('wiki九宮', F_WIKI, 23, '如一水，二土，三木，四木，五土，六金，七金，八土，九火')   # đối chiếu ngũ hành
for so, ten, ten_han, ten_sao, hanh, trich, ghi_chu in SAO:
    assert f'{SO_HAN[so - 1]}{HANH_CHU[hanh]}' in trich_wiki_hanh, (so, hanh)   # wiki khớp hành của 卷02 cho cả 9 sao

# ════════════ quy tắc 年紫白入中 (nguồn hiện đại — METHOD-HEURISTIC) ════════════
cat('wiki九宮', F_WIKI, 5, '九宮者，二四為肩，六八為足，左三右七，戴九履一，五居中央')
trich_wiki_so = cat('wiki九宮', F_WIKI, 5, '九宮飛星是依九宮數序所飛移，又稱順飛')
trich_wiki_ru = cat('wiki九宮', F_WIKI, 5, '按上元甲子中宮起一白，中元甲子起四綠，下元甲子起七赤，三元一百八十年而一周，葢一百八十者以宮數九與花甲六十俱可以度盡也')
trich_wiki_nam = cat('wiki九宮', F_WIKI, 24, '依座向或流年按九宮順序填入')
trich_163_ge = cat('163九星', F_163, 642, '年上吉星论甲子，逐年星逆中宫取，上中下作三元汇，一上四中七下使。')
cat('163九星', F_163, 642, '上元从坎宫起甲子，中元从巽宫起甲子，下元从兑宫起甲子')
trich_163_ru = cat('163九星', F_163, 642, '六十甲子的顺序依宫逆行找出该年的紫白星，然后把该星入中顺行排山掌就可以找出八卦方位的紫白星')
cat('163九星', F_163, 642, '下元从兑宫起甲子，即是甲子年为7、乙丑年为6、丙寅年为5、丁卯年为4、戊辰年3……癸未年为6、甲申年为5。')
trich_163_lo = cat('163九星', F_163, 642, '顺逆飞排列顺序，按洛书由中一乾一兑一良一离一坎一坤一震一中排列。')
# hợp đồng: assert câu trích quy tắc chứa cả 一白 lẫn 入中 — CHÚ Ý: file wiki KHÔNG có chữ 入中 (đã grep toàn file);
# câu 星曆考原 trong wiki chép 中宮起一白 (= nhập trung 一白) và chữ 入中 nằm ở câu 163.com — assert trên TỔNG HỢP các trích quy tắc:
assert '一白' in trich_wiki_ru and '入中' in trich_163_ru, ('一白', '入中')
assert '中宮起一白' in trich_wiki_ru, trich_wiki_ru
assert '中一乾一兑一良一离一坎一坤一震' in trich_163_lo, trich_163_lo   # 8 cung đầu đường bay Lạc thư (良 lỗi chữ của 艮; bước 9 巽 nguồn chép lặp 中)
CUNG_SO = {'中': 5, '乾': 6, '兌': 7, '艮': 8, '離': 9, '坎': 1, '坤': 2, '震': 3, '巽': 4}   # số Lạc thư của 9 cung
loBay = [5, 6, 7, 8, 9, 1, 2, 3, 4]
assert loBay == [CUNG_SO[c] for c in '中乾兌艮離坎坤震巽'], loBay   # đường bay = trật tự số Lạc thư (中→乾→兌→艮→離→坎→坤→震→巽)
quyTacNam = {
    'cau': [{'file': 'cuu-tinh.wiki.txt', 'dong': 5, 'trich': trich_wiki_ru},
            {'file': 'cuu-tinh.wiki.txt', 'dong': 5, 'trich': trich_wiki_so},
            {'file': 'cuu-tinh.wiki.txt', 'dong': 24, 'trich': trich_wiki_nam},
            {'file': 'cuu-tinh-pai-fa.html', 'dong': 642, 'trich': trich_163_ge},
            {'file': 'cuu-tinh-pai-fa.html', 'dong': 642, 'trich': trich_163_ru},
            {'file': 'cuu-tinh-pai-fa.html', 'dong': 642, 'trich': trich_163_lo}],
    'ngonNgu': 'Giáp Tý năm Nhất Bạch nhập trung, mỗi năm sau lùi 1 sao (乙丑 Cửu Tử, 丙寅 Bát Bạch…); '
               'nhập trung rồi 順飛 theo Lạc thư (中→乾→兌→艮→離→坎→坤→震→巽)',
    'methodFlag': HEURISTIC,
    'ghiChu': '協紀辨方書 không có quy tắc nhập trung năm; quy tắc từ 2 nguồn hiện đại (zh.wikipedia + 163.com) đối chéo khớp nhau. '
              'Lưu ý cắt máy: file wiki KHÔNG có chữ 入中 (grep toàn file) — câu 星曆考原 chép 「按上元甲子中宮起一白，中元甲子起四綠，下元甲子起七赤」 '
              '(= nhập trung theo nguyên) và chữ 入中 nằm ở câu 163.com; hai câu đối chéo khớp (163.com: 下元 甲子年为7 = 七赤, 乙丑年为6 = 六白…). '
              'Đường bay Lạc thư: câu 163.com chép 「中一乾一兑一良一离一坎一坤一震一中」 — 良 là lỗi chữ của 艮 và bước 9 (巽) nguồn chép lặp 中; '
              'trật tự khớp trật tự số Lạc thư 5→6→7→8→9→1→2→3→4 (wiki dòng 5: 依九宮數序所飛移) nên loBay ghi theo đó.',
}

# ════════════ 命卦 theo năm sinh (nguồn hiện đại — METHOD-HEURISTIC) ════════════
trich_ct_nam = cat('福山堂', F_MQ, 132, '男命：（100 - 出生年）÷9 求餘數；')
trich_ct_nu = cat('福山堂', F_MQ, 134, '女命：（出生年 - 4）\xa0\xa0\xa0 ÷9 求餘數。')
trich_vi_du = cat('福山堂', F_MQ, 140, '男子： （100 - 54）÷9 餘數為1，1屬坎，故該年出生的男子屬坎東四命；')
trich_du5_nam = cat('福山堂', F_MQ, 142, '五黃無卦，男命寄坤西四命。')
trich_loi_chu = cat('福山堂', F_MQ, 144, '女子： （\xa0 54 -\xa0\xa0 4）÷5 餘數為5，5屬艮，故該年出生的女子屬艮西四命。')   # ÷5 là lỗi chữ của trang (dòng 134 ghi ÷9)
trich_du5_nu = cat('福山堂', F_MQ, 146, '五黃無卦，女命寄艮西四命。')
trich_dt = cat('福山堂', F_MQ, 148, '1、3、4、9 \u3000 屬東四命。')
trich_tt = cat('福山堂', F_MQ, 150, '2、5、6、7、8屬西四命。')
cat('易先生', F_MQ2, 415, '八宅风水分为“东四命”和“西四命”，对应的男女看出生年，从而算出你的八宅卦命，这是有固定公式的，具体公式计算方法如下：')
cat('易先生', F_MQ2, 427, '查自己是东四命还是西四命的方法')

MQ_DONG = open(F_MQ, encoding='utf-8').read().split('\n')
bang_mq = {}
for idx in range(190, 1060):                        # bảng 3 cột × 30 hàng, mỗi mục 4 dòng: năm / 花甲 / 男命 / 女命
    s = MQ_DONG[idx - 1].strip()
    if re.fullmatch(r'\d{4}', s):
        vi_tri = []
        j = idx
        while len(vi_tri) < 3:
            j += 1
            t = MQ_DONG[j - 1].strip()
            if t:
                vi_tri.append((j, t))
        (dong_hg, hg), (dong_nam, nam), (dong_nu, nu) = vi_tri
        assert 1924 <= int(s) <= 2013 and s not in bang_mq, s
        assert re.fullmatch(r'[甲乙丙丁戊己庚辛壬癸已][子丑寅卯辰巳午未申酉戌亥醜]', hg), (s, hg)     # 已 thay 己, 醜 thay 丑 trong nguồn — giữ nguyên
        assert nam[0] in '坎坤震巽乾兌艮離' and nam[1] in '木火土金水' and nu[0] in '坎坤震巽乾兌艮離' and nu[1] in '木火土金水', (s, nam, nu)
        cat('福山堂', F_MQ, idx, s)
        cat('福山堂', F_MQ, dong_hg, hg)
        cat('福山堂', F_MQ, dong_nam, nam)
        cat('福山堂', F_MQ, dong_nu, nu)
        bang_mq[s] = {'hoaGia': hg, 'nam': nam[0], 'nu': nu[0]}
assert len(bang_mq) == 90, len(bang_mq)

QUE_SO = {'坎': 1, '坤': 2, '震': 3, '巽': 4, '乾': 6, '兌': 7, '艮': 8, '離': 9}


def que_formula(nam_am, gioi_tinh):
    """Công thức 命卦 của chính nguồn: dư 0 tính là 9; dư 5 → nam寄坤 / nữ寄艮."""
    yy = nam_am % 100
    r = ((100 - yy) if gioi_tinh == 'nam' else (yy - 4)) % 9 or 9
    if r == 5:
        return '坤' if gioi_tinh == 'nam' else '艮'
    return [q for q, n in QUE_SO.items() if n == r][0]


lech = [y for y in range(1924, 2014) if (bang_mq[str(y)]['nam'] != que_formula(y, 'nam')
                                         or bang_mq[str(y)]['nu'] != que_formula(y, 'nu'))]
assert lech == list(range(2000, 2014)), lech       # 1924–1999 bảng khớp công thức của chính nguồn; 2000–2013 bảng LỆCH
khop_cua = {}                                       # mỗi ô lệch trùng đúng công thức của một năm TRƯỚC (chu kỳ 9 năm của công thức)
for y in lech:
    cac_d = [y - d for d in range(1, 31) if y - d >= 1924
             and (bang_mq[str(y)]['nam'], bang_mq[str(y)]['nu']) == (que_formula(y - d, 'nam'), que_formula(y - d, 'nu'))]
    assert cac_d, y
    khop_cua[str(y)] = max(cac_d)   # năm gần nhất trước đó mà ô này trùng công thức (đúng nghĩa bảng lặp lại)
menhQue = {
    'methodFlag': HEURISTIC,
    'congThuc': {'nam': '(100 − 2 số cuối năm âm lịch) ÷ 9 lấy dư',
                 'nu': '(2 số cuối năm âm lịch − 4) ÷ 9 lấy dư',
                 'du5': 'nam寄坤 nữ寄艮',
                 'du0': 'dư 0 tính là 9 (vd. 1928 nam: (100−28)÷9 dư 0 → 9 = 離 — khớp bảng)',
                 'cau': [{'file': 'menh-que-tra-qua-nam.html.big5.txt', 'dong': 132, 'trich': trich_ct_nam},
                         {'file': 'menh-que-tra-qua-nam.html.big5.txt', 'dong': 134, 'trich': trich_ct_nu},
                         {'file': 'menh-que-tra-qua-nam.html.big5.txt', 'dong': 140, 'trich': trich_vi_du},
                         {'file': 'menh-que-tra-qua-nam.html.big5.txt', 'dong': 142, 'trich': trich_du5_nam},
                         {'file': 'menh-que-tra-qua-nam.html.big5.txt', 'dong': 146, 'trich': trich_du5_nu}],
                 'loiChu': {'cau': {'file': 'menh-que-tra-qua-nam.html.big5.txt', 'dong': 144, 'trich': trich_loi_chu},
                            'ghiChu': 'mẫu câu ví dụ trong nguồn ghi (54-4)÷5 là LỖI CHỮ của trang — công thức khai trên cùng (dòng 134) ghi ÷9'}},
    'dongTuMenh': [1, 3, 4, 9],
    'tayTuMenh': [2, 5, 6, 7, 8],
    'cauDongTay': [{'file': 'menh-que-tra-qua-nam.html.big5.txt', 'dong': 148, 'trich': trich_dt},
                   {'file': 'menh-que-tra-qua-nam.html.big5.txt', 'dong': 150, 'trich': trich_tt}],
    'bang1924_2013': bang_mq,
    'ghiChu': 'vd. mẫu câu trong nguồn ghi (54-4)÷5 là LỖI CHỮ của trang (công thức khai trên cùng ghi ÷9) — ghi biến thể; '
              'bảng nguồn viết 已 thay 己 (1929/1939/1949/1959/1969/1979/1989/1999) và 醜 thay 丑 trong hoaGia — giữ nguyên văn cắt, '
              'engine chuẩn hoá (已→己, 醜→丑) khi tra; 1–9 ứng 卦: 1坎 2坤 3震 4巽 6乾 7兌 8艮 9離.',
    'bienThe': 'ranh giới năm: bảng theo năm HOA GIÁP (âm lịch); engine áp theo năm âm lịch của lá số',
    'canhBao': {'ghiChu': '2000–2013 (14 năm cuối bảng) các ô LỆCH công thức của chính nguồn: mỗi ô trùng đúng công thức của một năm '
                          'trước đó (trường `khopCongThucCua`, ví dụ hàng 2000–2008 lặp hàng 1991–1999) — cắt NGUYÊN theo bảng như hợp đồng, '
                          'kèm giá trị suy theo công thức (`congThucTra`) để engine chọn',
                'nam': lech,
                'khopCongThucCua': khop_cua,
                'congThucTra': {str(y): {'nam': que_formula(y, 'nam'), 'nu': que_formula(y, 'nu')} for y in lech}},
}

# ════════════ lắp data ════════════
def nguon_wikisource(duong, url, ten, revid, nhan):
    return {'ten': ten, 'file': os.path.relpath(duong, os.path.join(GOC, 'docs', 'tham-khao')), 'url': url,
            'revid': str(revid), 'sha256': sha256(duong),
            'trichDaDung': [{'dong': t['dong'], 'trich': t['trich']} for t in TRICH if t['file'] == nhan]}


DUONG_TL = os.path.join(GOC, 'docs', 'tham-khao')
data = {
    'source': 'Phong thủy năm (年神方位) — 《欽定協紀辨方書》 卷02 (https://zh.wikisource.org/wiki/欽定協紀辨方書_(四庫全書本)/卷02 revid 787335), '
              '卷03 (…/卷03 revid 787338), 卷09 立成 (…/卷09 revid 787349 — bảng để trống trong raw), 卷34 (…/卷34 revid 787382); '
              '《玉匣記》 (https://zh.wikisource.org/wiki/玉匣記 revid 14252043) 民俗吉凶日篇 喜神/福神/財神方位歌 (dòng 2599–2627); '
              'nguồn hiện đại: zh.wikipedia 九宮飛星圖 (revid 94009983) + www.163.com 流年紫白星起例 (quy tắc 年紫白入中), '
              'www.fushantang.com 命卦速查表 (công thức + bảng 1924–2013), www.yixiansheng.com (chéo 東四/西四). Đợt 10, 28/12/2026.',
    'methodFlag': METHOD,
    'quyUoc': ['Mọi chuỗi Hán trong data là trích NGUYÊN VĂN cắt máy từ raw (hằng CUT-MAY-FROM-RAW); generator assert mỗi trích '
               'là chuỗi con của file nguồn tại đúng dòng và ghi sha256 của raw — không ô dữ liệu nào gõ tay.',
               'Thái Tuế / Tuế Phá / Tam Sát / 伏兵大禍 theo CHI năm (âm lịch); 歲德 / 歲德合 / 喜神 / 福神 / 財神 theo CAN năm.',
               'Giá trị hướng ghi dạng Hán(Tiếng Việt), vd. 子(正北) = chính Bắc, 艮(Đông Bắc); giá trị 正北/北 chỉ khác chữ nguồn, không khác hướng.',
               '卷09 立成: bảng 24 sơn để trống trong raw (ảnh chưa transcribe) — chỉ cắt được tiêu đề 年神從嵗干起者 (16) / 年神隨歲支順行者 (36) '
               'làm nguồn ràng buộc trật tự; huong12Chi là ánh xạ chuẩn theo trật tự 12 chi trên vòng 24 sơn (壬子癸丑艮寅甲卯乙辰巽巳丙午丁未坤申庚酉辛戌乾亥).',
               'Tam sát: hướng = phía đối diện nhóm chi tam hợp (考原: 申子辰 hợp thủy cục thủy vượng Bắc → tam sát Nam 巳午未; 3 nhóm còn lại '
               'nguồn dứt 餘倣此 — suy cùng phép, ghi rõ ở nguonHuong từng nhóm).',
               'Quy tắc 年紫白入中 và công thức/bảng 命卦 là nguồn HIỆN ĐẠI → METHOD-HEURISTIC (協紀辨方書 không chép); năm tính theo năm HOA GIÁP (âm lịch).',
               'Biến thể chữ của nguồn giữ nguyên trong trích: 夘=卯 (卷03), 已=巳 (卷03/419), 已=己 + 醜=丑 (bảng 命卦), 良=艮 (163.com), 巳年在己 = 己年在己 (卷03/91).'],
    'note': 'Đợt 10 — W2. Chỉ gồm 年神 theo NĂM (không gồm tháng/ngày/giờ). 九紫 theo năm = 年紫白入中 (METHOD-HEURISTIC); '
            'đường dẫn trích `cau[].file` là tên file trong raw (đủ đường dẫn + sha256 ở `nguon`).',
    'nguon': {
        'xietiJuan02': nguon_wikisource(F_J02, 'https://zh.wikisource.org/wiki/欽定協紀辨方書_(四庫全書本)/卷02', '《欽定協紀辨方書》 卷02 — 九曜/九星名義 (貪狼為一白屬水…右弼為九紫屬火)', 787335, '協紀卷02'),
        'xietiJuan03': nguon_wikisource(F_J03, 'https://zh.wikisource.org/wiki/欽定協紀辨方書_(四庫全書本)/卷03', '《欽定協紀辨方書》 卷03 — 歲德/歲德合/太歲/歲破/劫煞/災煞/歲煞/伏兵大禍', 787338, '協紀卷03'),
        'xietiJuan09': dict(nguon_wikisource(F_J09, 'https://zh.wikisource.org/wiki/欽定協紀辨方書_(四庫全書本)/卷09', '《欽定協紀辨方書》 卷09 — 立成 年神方位 (ràng buộc trật tự)', 787349, '協紀卷09'),
                            ghiChu='ánh xạ chuẩn theo trật tự 12 chi — bảng 24 sơn trong raw để trống (không cắt được), dòng cắt = tiêu đề 年神…'),
        'xietiJuan34': nguon_wikisource(F_J34, 'https://zh.wikisource.org/wiki/欽定協紀辨方書_(四庫全書本)/卷34', '《欽定協紀辨方書》 卷34 — 太歳可坐不可向三煞可向不可坐', 787382, '協紀卷34'),
        'yuxiaji': nguon_wikisource(F_YXJ, 'https://zh.wikisource.org/wiki/玉匣記', '《玉匣記》 民俗吉凶日篇 — 喜神/福神/財神方位歌 (dòng 2599–2627)', 14252043, '玉匣記'),
        'cuuTinhWiki': nguon_wikisource(F_WIKI, 'https://zh.wikipedia.org/wiki/九宮飛星圖', '九宮飛星圖 — Lạc thư + 三元起例 (nguồn hiện đại 1 cho quy tắc năm)', 94009983, 'wiki九宮'),
        'cuuTinh163': {'file': os.path.relpath(F_163, DUONG_TL),
                       'url': 'https://www.163.com/dy/article/EAA8FJNR05486IN8.html', 'sha256': sha256(F_163),
                       'ten': '流年紫白星起例 (nguồn hiện đại 2 — đối chéo quy tắc năm; chữ 入中 nằm ở đây)',
                       'trichDaDung': [{'dong': t['dong'], 'trich': t['trich']} for t in TRICH if t['file'] == '163九星']},
        'menhQue': {'file': os.path.relpath(F_MQ, DUONG_TL),
                    'url': 'http://www.fushantang.com/menh-que-tra-qua-nam.html', 'sha256': sha256(F_MQ),
                    'ten': '命卦速查表 — công thức + bảng 1924–2013 (dòng bảng 199–1049)',
                    'ghiChu': 'nguon hien dai (Big5): tên tệp .big5.txt nhưng nội dung THỰC RA là UTF-8 — script tự dò mã (đọc thẳng utf-8), '
                              'không decode Big5; NBSP (\xa0) trong câu công thức giữ nguyên trong trích.',
                    'trichDaDung': [{'dong': t['dong'], 'trich': t['trich']} for t in TRICH if t['file'] == '福山堂' and t['dong'] < 190]},
        'menhQueCheo': {'file': os.path.relpath(F_MQ2, DUONG_TL),
                        'url': 'https://www.yixiansheng.com/article/5280.html', 'sha256': sha256(F_MQ2),
                        'ten': 'nguồn chéo 2 東四命/西四命 (giản thể 东四命/西四命)',
                        'trichDaDung': [{'dong': t['dong'], 'trich': t['trich']} for t in TRICH if t['file'] == '易先生']},
    },
    'huong12Chi': huong12Chi,
    'huongTheoNam': {
        'thaiTue': thaiTue,
        'tuoiPha': tuoiPha,
        'tamSat': tamSat,
        'phuBinhDaiHoa': phuBinhDaiHoa,
        'tucDuc': tucDuc,
        'tucDucHop': tucDucHop,
    },
    'thanTheoCan': {
        'taiThan': taiThan,
        'hyThan': hyThan,
        'phucThan': phucThan,
    },
    'cuuTinhNam': {
        'sao': sao,
        'quyTacNam': quyTacNam,
        'loBay': loBay,
    },
    'menhQue': menhQue,
}

# ════════════ TỰ KIỂM BẮT BUỘC (4 mục của hợp đồng) ════════════
# 1) mọi trích assert là chuỗi con của file nguồn TẠI đúng dòng (split('\n'), đọc đúng dòng ghi `dong`)
for t in TRICH:
    ndung = open(FILE_NHAN[t['file']], encoding='utf-8').read().split('\n')[t['dong'] - 1].strip().lstrip('\u3000').strip()
    assert t['trich'] in ndung, t
print(f"1) trích: {len(TRICH)} trích cắt máy đều là chuỗi con của đúng dòng trong file nguồn — OK")

# 2) sha256 mọi file nguồn ghi trong data khớp file thật
so_sha = 0
for k, n in data['nguon'].items():
    if 'sha256' in n:
        assert n['sha256'] == sha256(os.path.join(GOC, 'docs', 'tham-khao', n['file'])), k
        so_sha += 1
print(f"2) sha256: {so_sha} file nguồn ghi trong data khớp file thật trên đĩa — OK")

# 3) đủ bảng
assert len(data['huongTheoNam']['tamSat']['bang']) == 4, 'tamSat đủ 4 nhóm'
assert len(data['huongTheoNam']['phuBinhDaiHoa']['bang']) == 4
assert len(data['huongTheoNam']['tucDuc']['bang']) == 10 and ''.join(data['huongTheoNam']['tucDuc']['bang']) == CAN
assert len(data['huongTheoNam']['tucDucHop']['bang']) == 10 and ''.join(data['huongTheoNam']['tucDucHop']['bang']) == CAN
for k in ('taiThan', 'hyThan', 'phucThan'):
    bang_k = data['thanTheoCan'][k]['bang']
    assert len(bang_k) == 10 and ''.join(sorted(bang_k, key=CAN.index)) == CAN, k
assert len(data['cuuTinhNam']['sao']) == 9 and ''.join(data['cuuTinhNam']['sao']) == '123456789'
assert sorted(map(int, data['menhQue']['bang1924_2013'])) == list(range(1924, 2014)) and len(data['menhQue']['bang1924_2013']) == 90
print('3) bảng: tamSat 4 nhóm · phuBinhDaiHoa 4 nhóm · tucDuc/tucDucHop đủ 10 can · taiThan/hyThan/phucThan đủ 10 can · '
      'cuuTinh đủ 9 sao · menhQue.bang1924_2013 đủ 90 năm (1924–2013) — OK')

# ════════════ ghi file ════════════
os.makedirs(os.path.dirname(F_RA), exist_ok=True)
json.dump(data, open(F_RA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
open(F_RA, 'a', encoding='utf-8').write('\n')

# 4) tổng kết
cac_bang = [len(huong12Chi), len(tamSat['bang']) * 4, len(phuBinhDaiHoa['bang']) * 2, len(tucDuc['bang']), len(tucDucHop['bang']),
            len(bang_tai), len(bang_hy), len(bang_phuc), len(sao) * 4, len(bang_mq) * 3]
so_bang = len(cac_bang)                       # huong12Chi · tamSat · phuBinhDaiHoa · tucDuc · tucDucHop · 3 bảng thần · sao · bảng mệnh quẻ
so_o = sum(cac_bang)
print(f"4) tổng kết: {len(TRICH)} trích · {so_bang} bảng ({so_o} ô) · file đích: {os.path.relpath(F_RA, GOC)}")
print(f"   ghi {os.path.relpath(F_RA, GOC)}: {len(data)} mục gốc · {len(data['nguon'])} nguồn "
      f"· quyTacNam/menhQue = {HEURISTIC} (nguồn hiện đại), còn lại {METHOD}")
