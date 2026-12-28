#!/usr/bin/env python3
"""Cắt máy cổ thư cho LUẬN GIẢI TỬ VI (đợt 6) — phiên chính GLM-5.4, 28/12/2026.

Nguồn: 《紫微斗數全書》 (zh.wikisource, wikitext qua API) đã tải trong docs/tham-khao/raw/tu-vi-co-thu/
  卷一 諸星問答論 (hỏi–đáp từng sao) · 卷二 一 命宫 (văn + thơ theo nhóm chi +诀 nam/nữ/入限) và 11 cung còn lại
  (mỗi sao một dòng) · 卷三 论大限/流年/羊陀迭并/七杀重逢/所忌诀.

Ra: docs/tham-khao/tu-vi-luan-co-thu-dot6.json (mọi đoạn: id, nhóm, sao, cung, raw, dòng, sha256, trich, dich rỗng)
    docs/tham-khao/tu-vi-luan-dich-dot6-<k>.json (đợt dịch cho flash: id, ten, trich, dich rỗng) — chỉ khi chưa có
Mọi trich phải là chuỗi con (bỏ khoảng trắng) của đúng bản thảo, đúng số dòng — nếu không thì thoát khác 0.
Data JSON của engine do bước sau sinh (bo-sung-tu-vi-luan.py --sinh), KHÔNG bao giờ sửa tay.
"""
import hashlib
import json
import os
import re
import sys

GOC = '/Users/tanle/Projects/tu-binh'
TK = os.path.join(GOC, 'docs', 'tham-khao')
RAW = 'raw/tu-vi-co-thu/'
F_OUT = os.path.join(TK, 'tu-vi-luan-co-thu-dot6.json')
NGAY = '28/12/2026'
TRUY_CAP = '27/12/2026'

# key → (tên, bản thảo, url)
NGUON = {
    'q1': ('《紫微斗數全書》卷一', RAW + 'zi-wei-dou-shu-quan-shu-juan-1.wiki.txt', 'https://zh.wikisource.org/wiki/紫微斗數全書/卷一'),
    'q2': ('《紫微斗數全書》卷二', RAW + 'zi-wei-dou-shu-quan-shu-juan-2.wiki.txt', 'https://zh.wikisource.org/wiki/紫微斗數全書/卷二'),
    'q3': ('《紫微斗數全書》卷三', RAW + 'zi-wei-dou-shu-quan-shu-juan-3.wiki.txt', 'https://zh.wikisource.org/wiki/紫微斗數全書/卷三'),
}

KHONG_TRANG = re.compile(r'\s+')
KY_TU_TRANG = re.compile(r'\s')
DIA_CHI = '子丑寅卯辰巳午未申酉戌亥'


def chuan(s):
    """Bỏ mọi khoảng trắng — cùng cách so của ra-soat-nguon.py."""
    return KHONG_TRANG.sub('', s)


def revid_cua(wiki_file):
    """revid lấy từ _fetch-log.txt (cột wiki=…) của chính lần tải."""
    with open(os.path.join(TK, RAW, '_fetch-log.txt'), encoding='utf-8') as f:
        for dong in f:
            m = re.search(r'revid=(\d+)', dong)
            w = re.search(r'wiki=(\S+)', dong)
            if m and w and w.group(1) == os.path.basename(wiki_file):
                return m.group(1)
    raise SystemExit(f'KHÔNG thấy revid của {wiki_file} trong _fetch-log.txt')


class BaiThao:
    """Bản thảo thô + bản đã bỏ khoảng trắng + mảng offset để suy ra số dòng."""

    def __init__(self, key):
        self.key = key
        self.ten, self.raw, self.url = NGUON[key]
        self.duong = os.path.join(TK, self.raw)
        self.van_ban = open(self.duong, encoding='utf-8').read()
        self.sha = hashlib.sha256(open(self.duong, 'rb').read()).hexdigest()
        self.revid = revid_cua(self.raw)
        self.dong = self.van_ban.split('\n')
        self.chuan, self.offset_goc = [], []
        for i, ky_tu in enumerate(self.van_ban):
            if not KY_TU_TRANG.match(ky_tu):
                self.chuan.append(ky_tu)
                self.offset_goc.append(i)
        self.chuan = ''.join(self.chuan)
        # số ký tự \n đứng trước từng offset của bản chuẩn (tính tăng dần — tránh vòng lặp bậc hai)
        self.so_xuong = []
        so = 0
        for i, ky_tu in enumerate(self.van_ban):
            if not KY_TU_TRANG.match(ky_tu):
                self.so_xuong.append(so)
            if ky_tu == '\n':
                so += 1

    def dong_cua_offset(self, vi_tri_chuan):
        """Số dòng (1-based) của vị trí trong bản đã bỏ khoảng trắng."""
        return self.so_xuong[vi_tri_chuan] + 1

    def xac_nhan(self, trich, dong_goi_y):
        """Kiểm trich (bỏ khoảng trắng) có mặt trong bản thảo ở đúng dòng gợi_y. Trả (dòng, số lần xuất hiện)."""
        c = chuan(trich)
        cac = []
        vi_tri = self.chuan.find(c)
        while vi_tri >= 0:
            cac.append(vi_tri)
            vi_tri = self.chuan.find(c, vi_tri + 1)
        if not cac:
            raise SystemExit(f'[{self.key}] KHÔNG khớp bản thảo: {trich[:40]}…')
        dung = [v for v in cac if self.dong_cua_offset(v) == dong_goi_y]
        if not dung:
            raise SystemExit(f'[{self.key}] dòng sai: ghi {dong_goi_y}, bản thảo có ở dòng '
                             f'{[self.dong_cua_offset(v) for v in cac]}: {trich[:40]}…')
        return self.dong_cua_offset(dung[0]), len(cac)

    def nguon(self):
        return f'{self.ten} — {self.url}, revid {self.revid} (bản thảo: {self.raw}, truy cập {TRUY_CAP})'


class BoDoan:
    """Gom đoạn + kiểm + ghi file."""

    def __init__(self):
        self.bt = {}
        self.ds = []
        self.da_id = set()

    def them(self, nguon, id_, nhom, trich, dong, **truong):
        bt = self.bt.setdefault(nguon, BaiThao(nguon))
        trich = '\n'.join(x.strip() for x in trich.strip().split('\n') if x.strip())
        assert trich, id_
        dong_thuc, so_lan = bt.xac_nhan(trich, dong)
        assert id_ not in self.da_id, f'trùng id {id_}'
        self.da_id.add(id_)
        if so_lan > 1:
            truong['trungLap'] = so_lan
        self.ds.append({
            'id': id_, 'nhom': nhom, 'nguon': nguon, 'raw': bt.raw, 'sha256': bt.sha,
            'nguonTrich': bt.nguon(), 'dong': dong_thuc, 'trich': trich, 'dich': '', **truong,
        })
        return dong_thuc


# ═══════════════════ 卷二 · 一 命宫 ═══════════════════
# (dòng bắt đầu, khoá sao theo chữ nguyên văn) — đã rà từng dòng 28/12/2026 (awk in các dòng không thơ)
MENH_BAT = [
    (570, '紫微'), (600, '天机'), (628, '太阳'), (660, '武曲'), (690, '天同'), (718, '廉贞'), (752, '天府'),
    (780, '太阴'), (811, '贪狼'), (840, '巨门'), (871, '天相'), (901, '天梁'), (926, '七杀'), (956, '破军'),
    (987, '文昌'), (1011, '文曲'), (1037, '左辅'), (1057, '右弼'), (1072, '禄存'), (1093, '魁钺'), (1102, '擎羊'),
    (1127, '陀罗'), (1151, '火星'), (1162, '铃星'), (1187, '地劫'), (1199, '天空'), (1218, '天伤'), (1221, '天使'),
    (1228, '天马'), (1236, '化禄'), (1249, '化权'), (1267, '化科'), (1286, '化忌'), (1310, '岁君'), (1317, '斗君'),
]
MENH_KET = 1320  # dòng "===二兄弟==="
TIEU_DE_TUYET = re.compile(r'[诀訣][：:]$')
DAU_CAU_KET = '。！？；'  # dòng trước kết thúc bằng dấu này thì dòng sau KHÔNG phải phần nối dài
CUNG_QUAN_SO = {  # tên cung nguyên văn → tên cung của engine
    '命宫': 'Mệnh', '兄弟': 'Huynh Đệ', '妻妾': 'Phu Thê', '子女': 'Tử Tức', '财帛': 'Tài Bạch', '疾厄': 'Tật Ách',
    '迁移': 'Thiên Di', '奴仆': 'Nô Bộc', '官禄': 'Quan Lộc', '田宅': 'Điền Trạch', '福德': 'Phúc Đức', '父母': 'Phụ Mẫu',
}
# (đầu dòng, [khoá sao]) — khớp mẫu DÀI NHẤT trước; "羊玲" là chữ của bản in (tức 羊铃)
SAO_THEO_DOAI = [
    ('文昌文曲', ['文昌', '文曲']), ('左辅右弼', ['左辅', '右弼']), ('天魁天钺', ['魁钺']), ('火星铃星', ['火星', '铃星']),
    ('羊陀', ['擎羊', '陀罗']), ('羊玲', ['擎羊', '铃星']), ('羊铃', ['擎羊', '铃星']), ('魁钺', ['魁钺']),
    ('昌曲', ['文昌', '文曲']), ('辅弼', ['左辅', '右弼']),
    ('紫微', ['紫微']), ('天机', ['天机']), ('太阳', ['太阳']), ('武曲', ['武曲']), ('天同', ['天同']), ('廉贞', ['廉贞']),
    ('天府', ['天府']), ('太阴', ['太阴']), ('贪狼', ['贪狼']), ('巨门', ['巨门']), ('天相', ['天相']), ('天梁', ['天梁']),
    ('七杀', ['七杀']), ('破军', ['破军']), ('文昌', ['文昌']), ('文曲', ['文曲']), ('左辅', ['左辅']), ('右弼', ['右弼']),
    ('禄存', ['禄存']), ('擎羊', ['擎羊']), ('陀罗', ['陀罗']), ('火星', ['火星']), ('铃星', ['铃星']), ('地劫', ['地劫']),
    ('天空', ['天空']), ('天马', ['天马']), ('斗君', ['斗君']), ('岁君', ['岁君']),
    ('天刑', ['天刑']), ('天姚', ['天姚']), ('天哭天虚', ['天哭', '天虚']), ('天伤天使', ['天伤', '天使']),
    ('化禄', ['化禄']), ('化权', ['化权']), ('化科', ['化科']), ('化忌', ['化忌']),
]
SAO_THEO_DOAI.sort(key=lambda x: -len(x[0]))
# Tiêu đề hỏi–đáp nói về NHÓM sao mà tên viết tắt: gán đủ khoá của cả nhóm (bài "羊陀火铃四星总论" là của cả bốn sao).
# Chỉ dùng để lấy `sao`; id đoạn vẫn lấy theo SAO_THEO_DOAI (khoá đầu khớp) để id không đổi giữa các lần cắt.
SAO_NHOM_HOI_DAP = [
    ('天空地劫', ['地劫', '天空']),
    ('羊陀火铃', ['擎羊', '陀罗', '火星', '铃星']),
]
# Khối thơ không có tiêu đề mà không phải dòng nhóm chi → gán tay (đã đọc nguyên văn)
LOAI_DE_CHI = {('岁君', 'khac'): 'han'}


def loai_khoi_menh(tieu_de, than):
    if TIEU_DE_TUYET.search(tieu_de):
        if '男命' in tieu_de:
            return 'nam'
        if '女命' in tieu_de:
            return 'nu'
        if '命限' in tieu_de or '命身限' in tieu_de:
            return 'menh_han'
        if '限' in tieu_de:
            return 'han'
        if '入命' in tieu_de:
            return 'menh'
        return 'khac'
    if than and sum(1 for x in than if x[0] in DIA_CHI) * 2 >= len(than):
        return 'chi'
    return 'khac'


def chi_trong_dau(dong):
    """Các địa chi đứng trước dấu phẩy đầu tiên (vd '子午宫旺地，…' → 子午; '子宫陷午宫旺，…' → 子午)."""
    dau = re.split('[，,]', dong)[0]
    kq = []
    for ky in dau:
        if ky in DIA_CHI and ky not in kq:
            kq.append(ky)
    return kq


def cat_menh(bo, bt2):
    """卷二 · 一 命宫: mỗi sao 1 đoạn văn + các khối thơ (nhóm chi / nam / nữ / vào hạn / vào mệnh)."""
    L = bt2.dong
    assert L[MENH_BAT[0][0] - 3].startswith('===一 命宫==='), L[MENH_BAT[0][0] - 3]  # dòng 568
    assert L[MENH_KET - 1].startswith('===二兄弟==='), L[MENH_KET - 1]
    for (a, ten), (b, _) in zip(MENH_BAT, MENH_BAT[1:] + [(MENH_KET, None)]):
        assert L[a - 1].startswith(ten), (a, ten, L[a - 1][:12])
        khoi = L[a - 1:b - 1]
        i_van = next((i for i, s in enumerate(khoi) if s.strip() == '<poem>'), len(khoi))
        van = [s.strip() for s in khoi[:i_van] if s.strip()]
        tieu_de_dau = ''
        if len(van) > 1 and TIEU_DE_TUYET.search(van[-1]):
            tieu_de_dau = van.pop()  # dòng "X入男命吉凶诀：" là tiêu đề khối thơ đầu, không phải phần văn
        assert van, ten
        bo.them('q2', f'm_van_{ten}', 'M.van', '\n'.join(van), a, sao=ten)
        dem = {}
        tieu_de = tieu_de_dau
        i = i_van
        while i < len(khoi):
            s = khoi[i].strip()
            if s == '<poem>':
                j = i + 1
                than, dong_than = [], []
                while khoi[j].strip() != '</poem>':
                    if khoi[j].strip():
                        than.append(khoi[j].strip())
                        dong_than.append(a + j)
                    j += 1
                loai = loai_khoi_menh(tieu_de, than)
                ghi = ''
                if loai == 'khac' and (ten, 'khac') in LOAI_DE_CHI:
                    loai = LOAI_DE_CHI[(ten, 'khac')]
                    ghi = f'khối thơ không có tiêu đề riêng; gán loại "{loai}" sau khi đọc nguyên văn'
                elif loai == 'nam' and 'nam' in dem:
                    loai, ghi = 'han', 'bản in đề lần hai "入男命吉凶诀" — theo thứ tự khối (sau nữ mệnh) đây là诀 vào hạn, xem nguyên văn'
                dem[loai] = dem.get(loai, 0) + 1
                if loai == 'chi':
                    for k, (x, d) in enumerate(zip(than, dong_than), 1):
                        nhom = chi_trong_dau(x)
                        assert nhom, (ten, x)
                        bo.them('q2', f'm_chi_{ten}_{k}', 'M.chi', x, d, sao=ten, chiNhom=nhom, tenKhoi=tieu_de)
                else:
                    id_ = f'm_{loai}_{ten}' + (f'_{dem[loai]}' if dem[loai] > 1 else '')
                    # bản in gộp "天伤天使入限吉凶诀" vào mục Thiên Sứ → gán cho cả hai sao
                    khoa_sao = ['天伤', '天使'] if (ten, loai) == ('天使', 'han') else ten
                    if khoa_sao != ten:
                        ghi = (ghi + '; ' if ghi else '') + 'bản in đặt bài này trong mục 天使 nhưng đề nói cả 天伤天使 → gán cho cả hai sao'
                    bo.them('q2', id_, f'M.{loai}', '\n'.join(than), dong_than[0], sao=khoa_sao, tenKhoi=tieu_de, **({'ghiChu': ghi} if ghi else {}))
                i = j
                tieu_de = ''
            else:
                if s:
                    tieu_de = s
                i += 1


def sao_cua_dong(dong):
    """Khoá sao ở đầu dòng (khớp mẫu dài nhất); None nếu dòng không bắt đầu bằng tên sao."""
    for mau, khoa in SAO_THEO_DOAI:
        if dong.startswith(mau):
            return khoa
    return None


def cat_cung(bo, bt2):
    """卷二 · 11 cung sau Mệnh: dòng sao (nối dài nếu dòng trước chưa kết câu), dòng chung, các bài định cách."""
    L = bt2.dong
    dau = [(i, m.group(1)) for i, s in enumerate(L) for m in [re.match(r'^===([一二三四五六七八九十]+[^=]+)===$', s.strip())] if m]
    dau = [(i, re.sub(r'^[一二三四五六七八九十]+', '', ten)) for i, ten in dau]
    for (i, ten), (j, _) in zip(dau, dau[1:] + [(len(L), None)]):
        if ten not in CUNG_QUAN_SO:
            continue
        cung = CUNG_QUAN_SO[ten]
        khoi = L[i + 1:j]
        items = []  # {'loai': 'sao'|'chung', 'khoa': [..], 'dong': [..], 'text': [..]}
        trong = False
        for k, s in enumerate(khoi):
            t = s.strip()
            if t == '<poem>':
                trong = True
                continue
            if t == '</poem>':
                trong = False
                continue
            if not t or t.startswith('{{') or t.startswith('<') or t.startswith("'''"):
                continue
            d = i + 2 + k
            # ngoài <poem> (chỉ có ở cung Quan Lộc: các bài 定公卿…) dòng bắt đầu bằng tên sao vẫn là bài định cách chung
            khoa = sao_cua_dong(t) if trong else None
            if trong and items and items[-1]['loai'] == 'sao' and items[-1]['text'][-1][-1] not in DAU_CAU_KET:
                # bản gốc xuống dòng giữa câu (dòng trước chưa có dấu kết câu); dòng sau thường mở bằng vế "sao-khác同…"
                # → vẫn là phần nối dài của câu sao đầu, kể cả khi bắt đầu bằng tên sao khác
                items[-1]['dong'].append(d)
                items[-1]['text'].append(t)
            elif khoa:
                items.append({'loai': 'sao', 'khoa': khoa, 'dong': [d], 'text': [t]})
            elif trong and not any(x['loai'] == 'sao' for x in items):
                # mở đầu của cung (trong <poem>, chưa gặp dòng sao nào) — gộp liền vào một đoạn chung
                if items and items[-1].get('mo_dau'):
                    items[-1]['dong'].append(d)
                    items[-1]['text'].append(t)
                else:
                    items.append({'loai': 'chung', 'khoa': [], 'dong': [d], 'text': [t], 'mo_dau': True})
            elif not trong and items and items[-1]['loai'] == 'chung' and items[-1].get('tieu_de'):
                # ngoài <poem> (vd các bài 定公卿… của cung Quan Lộc): tiêu đề ngắn + câu thơ đứng sau là một đoạn
                items[-1]['dong'].append(d)
                items[-1]['text'].append(t)
                items[-1]['tieu_de'] = False
            elif not trong and not any(c in t for c in '，。！？：') and len(t) <= 8:
                items.append({'loai': 'chung', 'khoa': [], 'dong': [d], 'text': [t], 'tieu_de': True})
            else:
                items.append({'loai': 'chung', 'khoa': [], 'dong': [d], 'text': [t]})
        dem_chung = 0
        dem_sao = {}
        for x in items:
            if x['loai'] == 'sao':
                dem_sao[tuple(x['khoa'])] = dem_sao.get(tuple(x['khoa']), 0) + 1
                duoi = f'_{dem_sao[tuple(x["khoa"])]}' if dem_sao[tuple(x['khoa'])] > 1 else ''
                bo.them('q2', f'c_{cung}_{"_".join(x["khoa"])}{duoi}', 'C', '\n'.join(x['text']), x['dong'][0], cung=cung, sao=x['khoa'])
            else:
                dem_chung += 1
                bo.them('q2', f'c_{cung}_chung_{dem_chung}', 'C.chung', '\n'.join(x['text']), x['dong'][0], cung=cung, sao=[],
                        **({'ghiChu': 'các dòng mở đầu của cung (cách xem chung, không của một sao)'} if x.get('mo_dau') else {}))


# ═══════════════════ 卷一 · 諸星問答論 ═══════════════════
DAN_NHAP = re.compile(r'[\u4e00-\u9fff，、]{1,10}曰')  # cụm chỉ là lời dẫn vào thơ
HOI_DAU, HOI_KET = 215, 530  # "====問紫微所主若何？====" … trước "===斗数骨髓赋===" (đã rà)
# 卷一 in chữ phồn thể → bảng đổi sang giản thể CHỈ để nhận tên sao trong tiêu đề (trich giữ nguyên văn)
GIAN_THAO = {ord(a): b for a, b in zip('機陽貞陰貪門殺軍輔鉞祿權羅鈴虛傷馬貴鐵', '机阳贞阴贪门杀军辅钺禄权罗铃虚伤马贵铁')}


def cat_hoi_dap(bo, bt1):
    L = bt1.dong
    assert L[HOI_DAU - 1].startswith('====') and '紫微' in L[HOI_DAU - 1], L[HOI_DAU - 1]
    assert L[HOI_KET - 1].startswith('===斗数骨髓赋==='), L[HOI_KET - 1]
    cac_tieu_de = [i for i in range(HOI_DAU - 1, HOI_KET - 1) if L[i].startswith('====')]
    for so, (i, j) in enumerate(zip(cac_tieu_de, cac_tieu_de[1:] + [HOI_KET - 1]), 1):
        ten = L[i].strip().strip('=').strip()
        # 卷一 in chữ phồn thể → so cả dạng chuyển sang giản thể (chỉ để nhận tên sao; trich giữ nguyên văn)
        ten_gian = ten.translate(GIAN_THAO)
        khoa = None
        for mau, k in SAO_THEO_DOAI:
            if mau in ten_gian:
                khoa = k
                break
        sao_all = []
        for mau, k in SAO_THEO_DOAI + SAO_NHOM_HOI_DAP:
            if mau in ten_gian:
                for k2 in k:
                    if k2 not in sao_all:
                        sao_all.append(k2)
        assert khoa and set(khoa) <= set(sao_all) and len(sao_all) <= 4, (ten, khoa, sao_all)
        # dòng đánh dấu wikitext (<poem>, </poem>…) không vào trich; mỗi cụm dòng liền nhau là một đoạn (…, _2, _3)
        cum = []
        for k, s in enumerate(L[i + 1:j]):
            if s.lstrip().startswith('<'):
                cum.append(None)  # dấu ngắt đoạn
                continue
            if s.strip() and not s.startswith('=='):
                cum.append((s.strip(), i + 2 + k))
        nhom = []
        hien = []
        for g in cum:
            if g is None:
                if hien:
                    nhom.append(hien)
                hien = []
            else:
                hien.append(g)
        if hien:
            nhom.append(hien)
        assert nhom and khoa, (ten, len(nhom))
        dan = ''  # lời dẫn vào thơ đứng ngay trước <poem> ("歌曰", "又曰", "玉蟾先生曰") — không thành đoạn riêng
        cac_doan = []
        for g in nhom:
            van = '\n'.join(x for x, _ in g)
            if DAN_NHAP.fullmatch(van) and g is not nhom[-1]:
                dan = (dan + ' / ' if dan else '') + van
                continue
            cac_doan.append((g, van, dan))
            dan = ''
        for r, (g, van, dan_) in enumerate(cac_doan, 1):
            id_ = f'h_{so:02d}_{"_".join(khoa)}' + (f'_{r}' if len(cac_doan) > 1 else '')
            ghi = {'ghiChu': f'nguyên văn ngay trước đoạn này có lời dẫn: {dan_}'} if dan_ else {}
            bo.them('q1', id_, 'H', van, g[0][1], sao=sao_all, tenHoi=ten, **ghi)


# ═══════════════════ 卷三 · luận hạn / luận niên ═══════════════════
LUAN_Q3 = [  # (tên mục nguyên văn, id)
    ('论大限十年祸福何如', 'l_dai_han'), ('论二限太岁吉凶', 'l_nhi_han'), ('论行限分南北斗', 'l_nam_bac_dau'),
    ('论流年太岁吉凶星杀', 'l_luu_nien'), ('论羊陀迭并', 'l_duong_da_diep_binh'), ('论七杀重逢', 'l_that_sat_trung_phung'),
    ('论大小限星辰过十二宫遇十二支所忌诀', 'l_ky_cat'),
]


KY_CAT_CHI_TUOI = [['子'], ['丑', '午'], ['寅', '卯'], ['辰', '巳'], ['申'], ['未'], ['戌', '亥'], ['酉']]  # 8 câu, theo thứ tự nguyên văn
KY_CAT_CHU = [['子'], ['丑', '午'], ['寅', '卯'], ['龙', '蛇'], ['申'], ['未'], ['戌', '亥'], ['酉']]  # chữ ghi ở đầu câu (龙蛇 = Thìn Tỵ)


def cat_luan(bo, bt3):
    L = bt3.dong
    for ten, id_ in LUAN_Q3:
        i = next(k for k, s in enumerate(L) if s.strip() == f'==={ten}===')
        j = next(k for k in range(i + 1, len(L)) if L[k].startswith('===') or L[k].startswith('{{'))
        # dòng đánh dấu wikitext (<poem>, </poem>…) ngắt đoạn: mỗi cụm dòng liền nhau (bỏ dấu) là một đoạn
        cum = []
        for k in range(i + 1, j):
            s = L[k]
            if s.lstrip().startswith('<'):
                cum.append(None)  # dấu ngắt đoạn
                continue
            if s.strip():
                cum.append((s.strip(), k + 1))
        nhom, hien = [], []
        for g in cum:
            if g is None:
                if hien:
                    nhom.append(hien)
                hien = []
            else:
                hien.append(g)
        if hien:
            nhom.append(hien)
        assert nhom, ten
        for so, g in enumerate(nhom, 1):
            id_doan = (id_ + f'_ke_{so}') if id_ == 'l_ky_cat' else (id_ + (f'_{so}' if len(nhom) > 1 else ''))
            if id_ == 'l_ky_cat' and so == 1:
                # 8 câu kỵ诀, mỗi câu gắn với một/nhai địa chi của TUỔI (nguyên văn ghi ở đầu câu: 人生子命 / 丑午生人 / 寅卯之人 /
                # 龙蛇 / 申人 / 未 / 戌亥 / 酉) — tách từng câu để engine tra theo chi tuổi
                assert len(g) == len(KY_CAT_CHI_TUOI), (len(g), len(KY_CAT_CHI_TUOI))
                for k, ((x, d), chi) in enumerate(zip(g, KY_CAT_CHI_TUOI), 1):
                    assert any(c in x[:10] for c in KY_CAT_CHU[k - 1]), (x[:12], chi)
                    bo.them('q3', f'l_ky_cat_{k}', 'L.kyCat', x, d, tenMuc=ten, chiTuoi=chi)
                continue
            bo.them('q3', id_doan, 'L', '\n'.join(x for x, _ in g), g[0][1], tenMuc=ten)


def cat_an_khong(bo, bt2):
    """卷二 · 天空地劫诀 (phép an sao): chứng minh '天空' của 全書 = sao Địa Không của engine (an theo giờ, nghịch từ Hợi)."""
    L = bt2.dong
    assert L[85].startswith("'''天空地劫诀'''") and L[87].startswith('亥上起子顺安劫') and L[89].startswith('如子时生者劫空俱在亥宫'), (L[85], L[87][:8], L[89][:8])
    bo.them('q2', 'l_an_khong', 'L.anSao', '\n'.join([L[87], L[89]]), 88, tenMuc='天空地劫诀 论本生时')


# ═══════════════════ MAIN ═══════════════════
def main():
    bo = BoDoan()
    bt1, bt2, bt3 = BaiThao('q1'), BaiThao('q2'), BaiThao('q3')
    cat_menh(bo, bt2)
    cat_cung(bo, bt2)
    cat_an_khong(bo, bt2)
    cat_hoi_dap(bo, bt1)
    cat_luan(bo, bt3)

    # giữ dich đã có từ lần chạy trước
    dich_cu = {}
    if os.path.exists(F_OUT):
        dich_cu = {x['id']: x for x in json.load(open(F_OUT, encoding='utf-8'))['doan']}

    theo_nhom = {}
    for x in bo.ds:
        theo_nhom[x['nhom']] = theo_nhom.get(x['nhom'], 0) + 1
        if x['id'] in dich_cu:
            x['dich'] = dich_cu[x['id']].get('dich', '')
            # bản dịch + ghi chú của người dịch và của phiên chính đã nằm trong file cũ → giữ nguyên khi cắt lại
            for k in ('ghiChu', 'dichGhiChu'):
                if dich_cu[x['id']].get(k):
                    x[k] = dich_cu[x['id']][k]
    out = {
        'ngayLap': NGAY,
        'nguon': {k: {'ten': v.ten, 'raw': v.raw, 'url': v.url, 'revid': v.revid, 'sha256': v.sha}
                  for k, v in (('q1', bt1), ('q2', bt2), ('q3', bt3))},
        'cungQuanSo': CUNG_QUAN_SO,
        'theoNhom': theo_nhom,
        'doan': bo.ds,
    }
    json.dump(out, open(F_OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    open(F_OUT, 'a', encoding='utf-8').write('\n')
    da_dich = sum(1 for x in bo.ds if x['dich'])
    print(f'ghi {F_OUT}: {len(bo.ds)} đoạn · ' + ' · '.join(f'{k} {v}' for k, v in sorted(theo_nhom.items())) + f' · đã có dịch {da_dich}')
    if '--batch' in sys.argv:
        ghi_batch(bo.ds)
    nguon = {'q1': bt1, 'q2': bt2, 'q3': bt3}
    if '--batch-thieu' in sys.argv:
        # đợt dịch BỔ SUNG: chỉ những đoạn chưa có dịch (vd các cụm được tách lại sau khi chia đợt đầu)
        so = int(sys.argv[sys.argv.index('--batch-thieu') + 1])
        thieu = [x for x in bo.ds if not x['dich']]
        f = os.path.join(TK, f'tu-vi-luan-dich-dot6-{so:02d}.json')
        assert not os.path.exists(f), f'đã có {f}'
        json.dump([{'id': x['id'], 'nhom': x['nhom'], 'sao': x.get('sao'), 'cung': x.get('cung'),
                    'ten': x.get('tenKhoi') or x.get('tenHoi') or x.get('tenMuc') or '', 'trich': x['trich'], 'dich': ''}
                   for x in thieu if x['nhom'] == 'H'], open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        open(f, 'a', encoding='utf-8').write('\n')
        print(f'batch bổ sung {so}: {sum(1 for x in thieu if x["nhom"] == "H")} đoạn H chưa dịch → {f}')
        return 0
    if '--sinh' in sys.argv:
        return sinh_data(bo.ds, nguon, tam_thoi='--tam-thoi' in sys.argv)
    return 0


GIOI_HAN_BATCH = 2600  # số chữ Hán mỗi đợt dịch (flash dịch từng đợt nhỏ để phiên chính kiểm từng phần)


def ghi_batch(ds):
    """Chia đoạn thành các file đợt dịch cho flash; CHỈ ghi file chưa tồn tại (không đè bản flash đã dịch)."""
    cac = []
    hien = []
    for x in ds:
        if hien and sum(len(y['trich']) for y in hien) + len(x['trich']) > GIOI_HAN_BATCH:
            cac.append(hien)
            hien = []
        hien.append(x)
    if hien:
        cac.append(hien)
    da_ghi = da_co = 0
    for so, g in enumerate(cac, 1):
        f = os.path.join(TK, f'tu-vi-luan-dich-dot6-{so:02d}.json')
        if os.path.exists(f):
            da_co += 1
            continue
        json.dump([{'id': x['id'], 'nhom': x['nhom'], 'sao': x.get('sao'), 'cung': x.get('cung'),
                    'ten': x.get('tenKhoi') or x.get('tenHoi') or x.get('tenMuc') or '', 'trich': x['trich'], 'dich': ''}
                   for x in g], open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        open(f, 'a', encoding='utf-8').write('\n')
        da_ghi += 1
    print(f'batch dịch: {len(cac)} đợt · ghi mới {da_ghi} · đã có {da_co} (không đè)')



# ═══════════════════ --sinh: data JSON cho engine ═══════════════════
F_DATA = os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'luan-giai.json')
# khoá sao theo chữ 《全書》 → tên sao của engine (nhiều tên = bài viết gộp cho nhóm sao; [] = không phải sao của lá số)
ANH_XA_SAO = {
    '紫微': ['Tử Vi'], '天机': ['Thiên Cơ'], '太阳': ['Thái Dương'], '武曲': ['Vũ Khúc'], '天同': ['Thiên Đồng'], '廉贞': ['Liêm Trinh'],
    '天府': ['Thiên Phủ'], '太阴': ['Thái Âm'], '贪狼': ['Tham Lang'], '巨门': ['Cự Môn'], '天相': ['Thiên Tướng'], '天梁': ['Thiên Lương'],
    '七杀': ['Thất Sát'], '破军': ['Phá Quân'], '文昌': ['Văn Xương'], '文曲': ['Văn Khúc'], '左辅': ['Tả Phụ'], '右弼': ['Hữu Bật'],
    '禄存': ['Lộc Tồn'], '魁钺': ['Thiên Khôi', 'Thiên Việt'], '擎羊': ['Kình Dương'], '陀罗': ['Đà La'], '火星': ['Hỏa Tinh'],
    '铃星': ['Linh Tinh'], '地劫': ['Địa Kiếp'],
    # 《全書》 gọi sao Địa Không là 天空 (an theo giờ, nghịch từ Hợi — xem đoạn l_an_khong); KHÁC sao Thiên Không (chi năm) của engine
    '天空': ['Địa Không'], '天伤': ['Thiên Thương'], '天使': ['Thiên Sứ'], '天马': ['Thiên Mã'],
    '化禄': ['Hóa Lộc'], '化权': ['Hóa Quyền'], '化科': ['Hóa Khoa'], '化忌': ['Hóa Kỵ'],
    # 岁君 = Thái Tuế LƯU NIÊN, 斗君 = Đẩu Quân ngày mùng 1 tháng Giêng của năm lưu niên (m_van_斗君) — đều không phải sao an trong lá số;
    # 《全書》 không cho phép tính vị trí lưu niên của 斗君 nên engine không ghép 12 câu 斗君 ở 12 cung vào cung nào
    '斗君': [], '岁君': [],
    '天刑': ['Thiên Hình'], '天姚': ['Thiên Diêu'], '天哭': ['Thiên Khốc'], '天虚': ['Thiên Hư'],
}
# giá trị `hoa` của sao engine (thuộc tính hóa của trụ năm sinh) → khoá Hán; các bài 化禄/化权/化科/化忌 gắn với sao đang mang hóa ấy
ANH_XA_HOA = {'Lộc': '化禄', 'Quyền': '化权', 'Khoa': '化科', 'Kỵ': '化忌'}
# tiêu đề tiếng Việt của đoạn hỏi–đáp / luận hạn (flash dịch theo brief T-tuvi-ten-viet, phiên chính đọc đối chiếu) — gắn vào data khi --sinh
F_TEN_VIET = os.path.join(TK, 'tu-vi-luan-ten-viet-dot6.json')
ANH_XA_CHI = {'Tý': '子', 'Sửu': '丑', 'Dần': '寅', 'Mão': '卯', 'Thìn': '辰', 'Tỵ': '巳', 'Ngọ': '午', 'Mùi': '未', 'Thân': '申', 'Dậu': '酉', 'Tuất': '戌', 'Hợi': '亥'}
MAU_CHU_DE = {
    'menhVan': 'Sao {sao} ({saoHan}) ở cung Mệnh ({chi}) — luận chung khi ở Mệnh',
    'menhChi': 'Sao {sao} ({saoHan}) ở Mệnh {chi} — câu theo nhóm địa chi {nhomChi}',
    'menhGioiTinh': '{gioi} mệnh có {sao} ở Mệnh — bài quyết {gioi} mệnh',
    'menhMenh': 'Sao {sao} vào Mệnh — bài quyết vào Mệnh',
    'hoiDap': 'Tính chất sao {sao} — hỏi đáp (卷一 諸星問答論): {cauHoi}',
    'cungSao': 'Sao {sao} ({saoHan}) ở cung {cung} ({chi})',
    'cungChung': 'Cung {cung} ({chi}) — cách xem chung của cung',
    'hanSao': 'Đại hạn {so} ({tuoi} tuổi) đi qua cung {cung} ({chi}): sao {sao} vào hạn — bài quyết vào hạn',
    'hanChung': 'Đại hạn {so} ({tuoi} tuổi) đi qua cung {cung} ({chi}) — cách luận hạn',
    'namSao': 'Lưu niên {nam} ({canChi}, {tuoi} tuổi) tới cung {cung} ({chi}): sao {sao} vào hạn — bài quyết vào hạn',
    'namChung': 'Lưu niên {nam} ({canChi}, {tuoi} tuổi) tới cung {cung} ({chi}) — cách luận lưu niên',
    'anhXa': 'Đối chiếu tên sao 《全書》 ↔ engine — {tenMuc}',
}
QUY_UOC = [
    'Mọi câu luận đều là trích 《紫微斗數全書》 (zh.wikisource, có revid + sha256 bản thảo) kèm bản dịch tham khảo; engine KHÔNG tự viết lời luận nào — chỉ tra đúng câu cổ thư cho đúng sao ở đúng cung. Mở "Nguyên văn" để xem câu gốc và dẫn nguồn.',
    'Cung Mệnh: với mỗi sao đang ở Mệnh lấy (1) đoạn văn luận sao ấy khi ở Mệnh (卷二), (2) câu theo nhóm địa chi của Mệnh (子午/卯酉/寅申/巳亥/辰戌/丑未 hoặc nhóm tam hợp), (3) bài quyết vào Mệnh và bài quyết nam mệnh/nữ mệnh theo giới tính, (4) bài hỏi–đáp tính chất sao (卷一 諸星問答論).',
    'Sao mang hóa (thuộc tính hóa của trụ năm sinh: Hóa Lộc, Hóa Quyền, Hóa Khoa, Hóa Kỵ) được tính thêm như một khoá riêng: lấy các bài 化禄/化权/化科/化忌 của 《全書》 (văn luận, bài quyết nam/nữ mệnh, bài quyết vào hạn, hỏi–đáp) khi ở Mệnh, trong hạn và trong lưu niên.',
    '11 cung còn lại: với mỗi sao đang ở cung lấy đúng dòng "sao X ở cung Y" của 卷二; các dòng không gắn với một sao (cách xem chung của cung, các bài định cách của cung Quan Lộc) liệt kê thành mục riêng.',
    'Đại hạn: với mỗi hạn lấy các bài quyết "vào hạn" của sao đang ngồi ở cung hạn, kèm các đoạn luận hạn chung (卷三 论大限 / 论二限太岁 / 论行限分南北斗).',
    'Lưu niên: Thái Tuế của năm tới cung nào (theo địa chi của năm) thì lấy các bài quyết vào hạn của sao ở cung ấy, bài quyết và câu luận về Thái Tuế lưu niên, đoạn luận lưu niên chung (卷三), các đoạn 羊陀迭并 / 七杀重逢 và câu kỵ theo địa chi TUỔI (卷三 所忌诀).',
    'Tên sao: "天空" trong 《全書》 là sao ĐỊA KHÔNG của engine (an theo giờ, nghịch từ cung Hợi — 天空地劫诀, 卷二), khác với sao Thiên Không (an theo chi năm). "魁钺" = Thiên Khôi + Thiên Việt. 岁君 = Thái Tuế lưu niên.',
    'Đẩu Quân: 12 câu "斗君过度在某宫" của 《全書》 nói về vị trí 斗君 NGÀY MỒNG MỘT THÁNG GIÊNG của năm lưu niên; sách không cho phép tính vị trí ấy theo năm nên engine không ghép các câu này vào cung nào (đã lấy đoạn văn luận chung ở mục "Luận lưu niên chung").',
    '"Đối chiếu vế điều kiện" là bước cơ học: cổ thư viết "X同…", "加羊陀火铃空劫…", "庙 / 陷" — engine nhận diện các tên sao/nhóm sao có trong bảng (kể cả cách viết tắt 羊陀, 火铃, 空劫, 昌曲, 左右, 魁钺, 紫府, 日月, 加羊火…) rồi đánh dấu vế nào khớp với sao và độ sáng thực tế của cung; các từ nói chung (加吉, 加杀, 遇贵, 逢凶…) không đối chiếu tự động. Mang tính tham khảo, không kết luận thay người đọc.',
    'Bản dịch là DỊCH THAM KHẢO (nháp bởi GLM-5.3-Flash, được đối chiếu lại với nguyên văn; chỗ sửa ghi trong ghi chú của đoạn); thơ thất ngôn dịch theo nghĩa từng câu.',
    'Sao không có câu riêng trong 《全書》 (Hồng Loan, Thiên Hỷ, Hàm Trì, Hoa Cái, Cô Thần, Quả Túc, Thiên Khốc/Thiên Hư trong 12 cung, Đẩu Quân, các sao vòng Bác Sĩ/Tướng Tinh/Thái Tuế, Tuần/Triệt, lưu tinh…) không được luận — engine không suy diễn thay cổ thư.',
    'Không kết luận tổng hợp tốt/xấu cho cả cung, cả hạn hay cả năm: chỉ liệt kê dữ kiện và câu cổ thư tương ứng.',
    'Thân cung: 《全書》 không có chương riêng luận Thân cung — chỉ đánh dấu cung nào là Thân; câu của sao ở cung ấy xem như các cung khác (cung Mệnh vẫn lấy trọn phần luận Mệnh).',
]


def sinh_data(ds, nguon, tam_thoi=False):
    doan = {}
    thieu = []
    ten_viet = {}
    if os.path.exists(F_TEN_VIET):
        ten_viet = {x['id']: x['tenViet'] for x in json.load(open(F_TEN_VIET, encoding='utf-8'))}
    for x in ds:
        if not x['dich']:
            thieu.append(x['id'])
        d = {k: x[k] for k in ('nhom', 'sao', 'cung', 'chiNhom', 'chiTuoi', 'nguonTrich', 'dong', 'sha256', 'raw', 'trich', 'dich', 'ghiChu', 'trungLap') if k in x}
        d['sao'] = [d['sao']] if isinstance(d.get('sao'), str) else d.get('sao', [])
        d['ten'] = x.get('tenKhoi') or x.get('tenHoi') or x.get('tenMuc') or ''
        if x['id'] in ten_viet:
            assert ten_viet[x['id']].strip() and not re.search(r'[\u4e00-\u9fff]', ten_viet[x['id']]), (x['id'], ten_viet[x['id']])
            d['tenViet'] = ten_viet[x['id']]
        for k in d['sao']:
            assert k in ANH_XA_SAO, (x['id'], k)
        if d.get('cung'):
            assert d['cung'] in CUNG_QUAN_SO.values(), d['cung']
        doan[x['id']] = d
    for hoa, khoa in ANH_XA_HOA.items():
        assert ANH_XA_SAO[khoa] == ['Hóa ' + hoa], (hoa, khoa, ANH_XA_SAO[khoa])
    if thieu and not tam_thoi:
        raise SystemExit(f'CHƯA dịch đủ {len(thieu)} đoạn: {thieu[:12]} …')
    out = {
        'source': '《紫微斗數全書》 卷一 諸星問答論 · 卷二 一 命宫 + 11 cung (兄弟…父母) · 卷三 论大限/流年/羊陀迭并/七杀重逢/所忌诀 — '
                  + ' · '.join(f"{v.ten} ({v.url}, revid {v.revid}, bản thảo {v.raw}, truy cập {TRUY_CAP})" for v in nguon.values()),
        'methodFlag': 'DICH-THAM-KHAO',
        'provisional': tam_thoi,
        'note': 'Engine (src/engine/luan-giai-tu-vi.ts) chỉ tra bảng: với sao đang ở cung nào, lấy đúng đoạn cổ thư của sao ấy ở cung ấy rồi điền tên sao/cung/tuổi vào mẫu chủ đề. '
                'Mỗi đoạn: trich = nguyên văn cắt bằng chương trình (scripts/bo-sung-tu-vi-luan.py, đã kiểm chuỗi con + số dòng + sha256), dich = bản dịch tham khảo. File nghiên cứu: docs/tham-khao/tu-vi-luan-co-thu-dot6.json.',
        'quyUoc': QUY_UOC,
        'nguon': {k: {'ten': v.ten, 'raw': v.raw, 'url': v.url, 'revid': v.revid, 'sha256': v.sha} for k, v in nguon.items()},
        'anhXaSao': ANH_XA_SAO,
        'anhXaHoa': ANH_XA_HOA,
        'anhXaCung': CUNG_QUAN_SO,
        'anhXaChi': ANH_XA_CHI,
        'mauChuDe': MAU_CHU_DE,
        'doan': doan,
    }
    os.makedirs(os.path.dirname(F_DATA), exist_ok=True)
    json.dump(out, open(F_DATA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(F_DATA, 'a', encoding='utf-8').write('\n')
    print(f'ghi {F_DATA}: {len(doan)} đoạn (tạm thời, thiếu dịch {len(thieu)})' if tam_thoi else f'ghi {F_DATA}: {len(doan)} đoạn, đủ dịch')
    return 0


if __name__ == '__main__':
    sys.exit(main())
