#!/usr/bin/env python3
"""THAI TỨC / THAI KHÍ / THÂN CUNG TỬ BÌNH — ghép bảng + nguồn vào packages/engine/data/rules/thai-tuc.json.

Nguồn: docs/tham-khao/tu-binh-nguon-dot3.json (nghiên cứu đợt 3, 27/12/2026). Mỗi trích dẫn trong đó là chuỗi con
NGUYÊN VĂN của một bản thảo đã lưu; script này kiểm lại từng câu nằm trong bản thảo (theo số dòng), đối chiếu các ví dụ
trong cổ thư bằng công thức, rồi mới ghi ra file. Không gõ tay bất kỳ chuỗi Hán nào. Chạy: python3 -I packages/engine/scripts/bo-sung-thai-tuc.py
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
TK = os.path.join(ROOT, 'docs', 'tham-khao')
F_D3 = os.path.join(TK, 'tu-binh-nguon-dot3.json')
F_OUT = os.path.join(ROOT, 'packages', 'engine', 'data', 'rules', 'thai-tuc.json')
CAN = ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý']
CHI = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']
HAN_CAN = dict(zip('甲乙丙丁戊己庚辛壬癸', CAN))
HAN_CHI = dict(zip('子丑寅卯辰巳午未申酉戌亥', CHI))

d3 = json.load(open(F_D3, encoding='utf-8'))['mucTieu']


def _noi(s):
    return re.sub(r'[\s\u3000]+', '', s)


def d3_trich(muc, ung_vien, chuoi, raw_chua):
    """(trích, nguồn) của ứng viên `ung_vien` trong mục `muc`: nguồn có tapTinRaw chứa `raw_chua`, trích chứa `chuoi`.
    Kiểm lại: trích phải nằm trong bản thảo, và số dòng ghi phải đúng chỗ (±3)."""
    for u in d3[muc]['ungVien']:
        if u['id'] != ung_vien:
            continue
        for n in u['nguon']:
            if raw_chua not in n['tapTinRaw']:
                continue
            if chuoi not in n['trich']:
                continue
            van = open(os.path.join(TK, n['tapTinRaw']), encoding='utf-8', errors='replace').read()
            if n['trich'] not in van:
                sys.exit(f'LỖI {muc}/{ung_vien}: trích không nằm trong {n["tapTinRaw"]}')
            dau = next((_noi(l)[:14] for l in n['trich'].split('\n') if len(_noi(l)) >= 6), _noi(n['trich'])[:14])  # dòng đầu có chữ của trích
            cac_dong = [i + 1 for i, l in enumerate(van.split('\n')) if dau in _noi(l)]  # cùng đoạn mở đầu có thể lặp ở nhiều dòng
            ghi = int(re.match(r'\d+', str(n['dong'])).group(0))
            if not cac_dong or min(abs(x - ghi) for x in cac_dong) > 3:
                sys.exit(f'LỖI {muc}/{ung_vien}: số dòng lệch — ghi {n["dong"]}, các dòng thấy {cac_dong}')
            return n['trich'], n
    sys.exit(f'LỖI: không tìm thấy "{chuoi}" ở {muc}/{ung_vien}/{raw_chua}')


def d3_nguon(n, ten_sach=None):
    revid = f' revid {n["revid"]}' if n.get('revid') else ''
    dau = f'《{ten_sach}》 — zh.wikisource ' if ten_sach else ''
    return (f'{dau}{n["url"]}{revid} (bản thảo: docs/tham-khao/{n["tapTinRaw"]}, dòng {n["dong"]}; truy cập {n.get("ngayTai", "?")}). '
            f'Trích: 「{n["trich"]}」')


# ══════════════ bảng hợp — cắt từ 《神峰通考》 (bước nghiên cứu đã cắt; ở đây kiểm lại) ══════════════
bc = d3['thaiTuc']['ungVien'][0]
hop_can, hop_chi = {}, {}
for nb in bc['bangHop']['nguonBangHop']:
    van = open(os.path.join(TK, nb['tapTinRaw']), encoding='utf-8').read()
    if nb['trich'] not in van:
        sys.exit('LỖI: bảng hợp không nằm trong bản thảo 神峰通考')
    for m in re.finditer(r'([甲乙丙丁戊己庚辛壬癸])与([甲乙丙丁戊己庚辛壬癸])合', nb['trich']):
        hop_can[HAN_CAN[m.group(1)]] = HAN_CAN[m.group(2)]
        hop_can[HAN_CAN[m.group(2)]] = HAN_CAN[m.group(1)]
    for m in re.finditer(r'([子丑寅卯辰巳午未申酉戌亥])与([子丑寅卯辰巳午未申酉戌亥])合', nb['trich']):
        hop_chi[HAN_CHI[m.group(1)]] = HAN_CHI[m.group(2)]
        hop_chi[HAN_CHI[m.group(2)]] = HAN_CHI[m.group(1)]
if len(hop_can) != 10 or len(hop_chi) != 12:
    sys.exit(f'LỖI: bảng hợp thiếu — can {len(hop_can)}, chi {len(hop_chi)}')


def hop(can, chi):
    return hop_can[can], hop_chi[chi]


# ══════════════ Thai tức (hợp của TRỤ NGÀY) ══════════════
kq1, n1 = d3_trich('thaiTuc', 'thaiTuc_A_nguHanhTinhKy', '入胎日壬寅', 'ngu-hanh-tinh-ky')
kq2, n2 = d3_trich('thaiTuc', 'thaiTuc_A_nguHanhTinhKy', '受胎之日，与所生日为天地合', 'ngu-hanh-tinh-ky')
kq3, n3 = d3_trich('thaiTuc', 'thaiTuc_A_nguHanhTinhKy', '皆以本生日支干相合取之', 'ngu-hanh-tinh-ky')
kq4, n4 = d3_trich('thaiTuc', 'thaiTuc_B_fushantang_web', '即生日干支之合為是', 'fushantang')
kq5, n5 = d3_trich('thaiTuc', 'thaiTuc_C_163_web', '取日主上天干合处，地支合处是也', '163-khi-tuc')
def tu_ban_thao(nguon_goc, chuoi):
    """Cắt từ bản thảo (của `nguon_goc`) đoạn NGUYÊN VĂN ngắn nhất (theo dòng) chứa `chuoi` (sau khi bỏ khoảng trắng) → dẫn nguồn đầy đủ kèm dòng."""
    van = open(os.path.join(TK, nguon_goc['tapTinRaw']), encoding='utf-8', errors='replace').read()
    cac_dong = van.split('\n')
    cac_cua = [(j - i, i, j) for i in range(len(cac_dong)) for j in range(i + 1, min(i + 6, len(cac_dong)) + 1)
               if chuoi in _noi('\n'.join(cac_dong[i:j]))]  # cửa sổ NGẮN nhất chứa chuỗi
    if not cac_cua:
        sys.exit(f'LỖI: không có "{chuoi}" trong {nguon_goc["tapTinRaw"]}')
    _, i, j = min(cac_cua)
    doan = '\n'.join(cac_dong[i:j]).strip()
    revid = f' revid {nguon_goc["revid"]}' if nguon_goc.get('revid') else ''
    ten_sach = '五行精紀' if 'ngu-hanh' in nguon_goc['tapTinRaw'] else None
    return (f'{("《" + ten_sach + "》 — zh.wikisource ") if ten_sach else ""}{nguon_goc["url"]}{revid} '
            f'(bản thảo: docs/tham-khao/{nguon_goc["tapTinRaw"]}, dòng {i + 1}{"" if j == i + 1 else "–" + str(j)}; truy cập {nguon_goc.get("ngayTai", "?")}). Trích: 「{doan}」')


# ví dụ trong cổ thư / nguồn web — mỗi ví dụ cắt nguyên văn từ bản thảo rồi kiểm bằng công thức
VD_THAI_TUC = []
for nhan, ngay, mong_doi, (nguon_goc, chuoi) in (
        ('《五行精紀》「丁亥日…入胎日壬寅」', ('Đinh', 'Hợi'), ('Nhâm', 'Dần'), (n1, '丁亥日、己酉时、胎月丁巳、入胎日壬寅、受气甲辰')),
        ('《五行精紀》「丙戌日生…辛卯受胎，丙辛合，卯戌合」', ('Bính', 'Tuất'), ('Tân', 'Mão'), (n1, '辛卯受胎，丙辛合，卯戌合')),
        ('福山堂「辛巳日生人，息元便是丙申」', ('Tân', 'Tỵ'), ('Bính', 'Thân'), (n4, '辛巳日生人，息元便是丙申')),
        ('网易「甲子日生人…即己丑也」', ('Giáp', 'Tý'), ('Kỷ', 'Sửu'), (n5, '即己丑也'))):
    if hop(*ngay) != mong_doi:
        sys.exit(f'LỖI: công thức hợp({ngay}) = {hop(*ngay)} ≠ ví dụ {mong_doi}')
    VD_THAI_TUC.append({'nguon': nhan, 'truNgay': f'{ngay[0]} {ngay[1]}', 'thaiTuc': f'{mong_doi[0]} {mong_doi[1]}', 'trich': tu_ban_thao(nguon_goc, chuoi)})

# ══════════════ Thai khí / 受氣 (hợp của TRỤ GIỜ) ══════════════
k1, m1 = d3_trich('thaiTuc', 'thaiTuc_A_nguHanhTinhKy', '遁取时之支合干', 'ngu-hanh-tinh-ky')
k2, m2 = d3_trich('thaiTuc', 'thaiTuc_C_163_web', '取时上天干合处，时下地支合处', '163-khi-tuc')
VD_THAI_KHI = []
for nhan, gio, mong_doi, (nguon_goc, chuoi) in (
        ('《五行精紀》「己酉时…受气甲辰」', ('Kỷ', 'Dậu'), ('Giáp', 'Thìn'), (m1, '己酉时、胎月丁巳、入胎日壬寅、受气甲辰')),
        ('《五行精紀》「己亥时，用己合甲、亥合寅，即知是甲寅」', ('Kỷ', 'Hợi'), ('Giáp', 'Dần'), (m1, '用己合甲、亥合寅，即知是甲寅')),
        ('网易「假如丙寅时，取天干丙与辛合，地支寅与亥合，即辛亥」', ('Bính', 'Dần'), ('Tân', 'Hợi'), (m2, '假如丙寅时'))):
    if hop(*gio) != mong_doi:
        sys.exit(f'LỖI: công thức hợp({gio}) = {hop(*gio)} ≠ ví dụ {mong_doi}')
    VD_THAI_KHI.append({'nguon': nhan, 'truGio': f'{gio[0]} {gio[1]}', 'thaiKhi': f'{mong_doi[0]} {mong_doi[1]}', 'trich': tu_ban_thao(nguon_goc, chuoi)})

# ══════════════ Thân cung (nguồn web hiện đại duy nhất; cổ thư tứ trụ KHÔNG có) ══════════════
t1, p1 = d3_trich('thanCung', 'thanCung_C_sohu_web', '身宫口诀记心中', 'sohu')
t2, p2 = d3_trich('thanCung', 'thanCung_C_sohu_web', '例如：某男生于甲辰月', 'sohu')
t3, p3 = d3_trich('thanCung', 'thanCung_A_nguHanhTinhKy', '凡起身宮', 'ngu-hanh-tinh-ky')
t4, p4 = d3_trich('thanCung', 'thanCung_B_tinhHocDaiThanh6', '以太陰數至酉為身宫', 'tinh-hoc-dai-thanh')
# kiểm ví dụ sohu bằng công thức: tháng 3 (Dần = 1) giờ Sửu → Ngọ; can: từ Giáp (can tháng, chi tháng Thìn) đếm thuận tới Ngọ → Bính
_thang, _gio = 3, CHI.index('Sửu')
_cung_thang = (_thang - 1) % 12                       # tháng 1 đặt ở Tý, đi THUẬN tới tháng sinh
_than = (_cung_thang + (_gio - CHI.index('Dậu'))) % 12  # đặt giờ sinh lên cung tháng, đếm NGƯỢC (theo giờ) tới Dậu
_can = CAN[(CAN.index('Giáp') + ((_than - CHI.index('Thìn')) % 12)) % 10]
if (CHI[_than], _can) != ('Ngọ', 'Bính'):
    sys.exit(f'LỖI: công thức Thân cung cho ví dụ sohu = {_can} {CHI[_than]} ≠ 丙午')

# ══════════════ ĐỢT 4 (27/12/2026): nguồn thứ hai cho Thai tức (B1) và Thân cung (B2) — docs/tham-khao/tu-binh-tu-vi-nguon-dot4.json ══════════════
import hashlib

NC4 = json.load(open(os.path.join(TK, 'tu-binh-tu-vi-nguon-dot4.json'), encoding='utf-8'))['mucTieu']


def nc4(muc, chuoi, so=0):
    """Mục nguon của mục `muc` có trich chứa `chuoi` (lần thứ `so`) → chuỗi dẫn nguồn. Kiểm lại: trích nằm nguyên vẹn trong bản thảo,
    đúng số dòng (±3), sha256 khớp."""
    ds = [n for n in NC4[muc]['nguon'] if isinstance(n.get('trich'), str) and chuoi in n['trich']]
    if len(ds) <= so:
        sys.exit(f'LỖI đợt 4 {muc}: không có nguồn có trích chứa "{chuoi[:30]}" (lần {so})')
    n = ds[so]
    raw = open(os.path.join(TK, n['raw']), 'rb').read()
    van = raw.decode('utf-8', errors='replace')
    if n['trich'] not in van:
        sys.exit(f'LỖI đợt 4 {muc}: trích không nằm trong {n["raw"]}')
    dau = next((_noi(l)[:14] for l in n['trich'].split('\n') if len(_noi(l)) >= 6), _noi(n['trich'])[:14])
    ghi = int(re.match(r'\d+', str(n['dong'])).group(0))
    if not any(abs(i + 1 - ghi) <= 3 for i, l in enumerate(van.split('\n')) if dau in _noi(l)):
        sys.exit(f'LỖI đợt 4 {muc}: trích không thấy ở dòng {ghi} (±3) của {n["raw"]}')
    if not hashlib.sha256(raw).hexdigest().startswith(n['sha256'][:16]):
        sys.exit(f'LỖI đợt 4 {muc}: sha256 ≠ số ghi trong file nghiên cứu ({n["raw"]})')
    return (f'{n["ten"]} ({n["url"]}; bản thảo: docs/tham-khao/{n["raw"]}, dòng {n["dong"]}; sha256 {n["sha256"][:12]}; truy cập 27/12/2026). '
            f'Trích: 「{n["trich"]}」')


# B1 — Thai tức: ví dụ ở nguồn Việt/Trung hiện đại, mỗi ví dụ kiểm bằng công thức hợp
VD_THAI_TUC_4 = []
for nhan, ngay, mong_doi, chuoi in (
        ('Lịch ngày TỐT (Việt)「Sinh ngày Giáp Tý, lấy ngũ hợp của can ngày Giáp là Kỷ…ta có tổ hợp can chi Kỷ Sửu là thai tức」', ('Giáp', 'Tý'), ('Kỷ', 'Sửu'), 'lấy ngũ hợp của can ngày Giáp là Kỷ'),
        ('转运盘「甲子日以甲取己、以子取丑，组成己丑」', ('Giáp', 'Tý'), ('Kỷ', 'Sửu'), '甲子日以甲取己、以子取丑'),
        ('惠定观象「日柱甲子，甲合己、子合丑，胎息为己丑」', ('Giáp', 'Tý'), ('Kỷ', 'Sửu'), '日柱甲子，甲合己、子合丑'),
        ('惠定观象「日柱丙寅，丙合辛、寅合亥，胎息为辛亥」', ('Bính', 'Dần'), ('Tân', 'Hợi'), '日柱丙寅，丙合辛、寅合亥'),
        ('惠定观象「日柱戊辰，戊合癸、辰合酉，胎息为癸酉」', ('Mậu', 'Thìn'), ('Quý', 'Dậu'), '日柱戊辰，戊合癸、辰合酉')):
    if hop(*ngay) != mong_doi:
        sys.exit(f'LỖI đợt 4: công thức hợp({ngay}) = {hop(*ngay)} ≠ ví dụ {mong_doi} ({nhan})')
    VD_THAI_TUC_4.append({'nguon': nhan, 'truNgay': f'{ngay[0]} {ngay[1]}', 'thaiTuc': f'{mong_doi[0]} {mong_doi[1]}', 'trich': nc4('B1', chuoi)})
# bảng đối chiếu 60 ngày của Lịch ngày TỐT (bảng dựng bởi bước nghiên cứu từ HTML) so với công thức: chỉ 3 ô ghi Ất thay Kỷ
_b60 = next(v for k, v in NC4['B1']['bang'].items() if k.startswith('lichngaytot'))['bang']
_lech60 = {k: (v, ' '.join(hop(*k.split()))) for k, v in _b60.items() if v != ' '.join(hop(*k.split()))}
_mong60 = {'Giáp Ngọ': 'Ất Mùi', 'Giáp Thìn': 'Ất Dậu', 'Giáp Dần': 'Ất Hợi'}
if len(_b60) != 60 or {k: v[0] for k, v in _lech60.items()} != _mong60 or any(not v[1].startswith('Kỷ') for v in _lech60.values()):
    sys.exit(f'LỖI đợt 4: bảng 60 ngày của Lịch ngày TỐT lệch ngoài dự kiến: {_lech60}')
TT_NGUON_4 = [nc4('B1', 'Điểm mấu chốt trong tính toán Thai Tức là dựa trên trụ ngày sinh'),   # Phong Thủy Tường Minh (Việt) — neo trụ ngày
              nc4('B1', '推胎息之法，以日柱干支相合之天干'),                                   # 新浪 谢咏
              nc4('B1', '息元：以日柱干支为基准，取与日柱干支相合者')]                        # 算准网 (gọi 息元)

# B2 — Thân cung: công thức đầy đủ (chi + can) và 3 thí dụ của 3 nguồn, kiểm bằng công thức


def than_cung(nguyet_can, nguyet_chi, gio_chi):
    """(chi, can) Thân cung theo phép đang nạp: tháng 1 ở Tý thuận tới tháng sinh; giờ sinh đặt lên cung tháng, đếm nghịch tới Dậu;
    can = can tháng ± khoảng cách THÁNG (Dần = 1 … Sửu = 12) tới cung Thân cung."""
    thang = (CHI.index(nguyet_chi) - 2) % 12 + 1
    than = ((thang - 1) + (CHI.index(gio_chi) - CHI.index('Dậu'))) % 12  # chỉ số cung (Tý = 0) của Thân cung
    p = (than - 2) % 12 + 1                                                # số tháng của cung Thân cung (Dần = 1 … Sửu = 12)
    return CHI[than], CAN[(CAN.index(nguyet_can) + (p - thang)) % 10]


VD_THAN_CUNG = []
for nhan, (nc_, c_, g_), mong, chuoi in (
        ('sohu.com「甲辰月（三月）丑时…丙午就是身宫」', ('Giáp', 'Thìn', 'Sửu'), ('Ngọ', 'Bính'), '午上坐丙，则丙为身宫天干'),
        ('网易 163.com「戊戌岁甲子月（十一月）申时…辛酉即为本造的身宫」', ('Giáp', 'Tý', 'Thân'), ('Dậu', 'Tân'), '辛酉即为本造的身宫'),
        ('新浪 朴易天下「坤造：壬子癸卯 壬寅 丙午…身宫：庚戌」', ('Quý', 'Mão', 'Ngọ'), ('Tuất', 'Canh'), '身宫：庚戌')):
    if than_cung(nc_, c_, g_) != mong:
        sys.exit(f'LỖI đợt 4: công thức Thân cung({nc_} {c_}, giờ {g_}) = {than_cung(nc_, c_, g_)} ≠ ví dụ {mong} ({nhan})')
    VD_THAN_CUNG.append({'nguon': nhan, 'truThang': f'{nc_} {c_}', 'chiGio': g_, 'thanCung': f'{mong[1]} {mong[0]}', 'trich': nc4('B2', chuoi)})
# cùng lá 新浪: 命宫 戊申 (năm Nhâm Tý, tháng Quý Mão, giờ Ngọ) — kiểm bằng phép Mệnh cung (Tý = tháng 1, nghịch tới tháng sinh; giờ sinh đặt lên cung tháng, thuận tới giờ Mão; can = can tháng Ngũ Hổ Độn của cung)
_thang_m, _gio_m = 2, CHI.index('Ngọ')
_cung_m = ((1 - _thang_m) + (3 - _gio_m)) % 12
_can_dau_nam = {'Giáp': 'Bính', 'Kỷ': 'Bính', 'Ất': 'Mậu', 'Canh': 'Mậu', 'Bính': 'Canh', 'Tân': 'Canh', 'Đinh': 'Nhâm', 'Nhâm': 'Nhâm', 'Mậu': 'Giáp', 'Quý': 'Giáp'}['Nhâm']
_can_m = CAN[(CAN.index(_can_dau_nam) + ((_cung_m - 2) % 12)) % 10]
if (CHI[_cung_m], _can_m) != ('Thân', 'Mậu'):
    sys.exit(f'LỖI đợt 4: phép Mệnh cung cho lá 新浪 = {_can_m} {CHI[_cung_m]} ≠ 戊申')

out = {
    'source': ('Thai tức / Thai khí / Thân cung Tử Bình — ghép bởi packages/engine/scripts/bo-sung-thai-tuc.py (27/12/2026) từ '
               'docs/tham-khao/tu-binh-nguon-dot3.json (đợt 3); mọi trích dẫn là chuỗi con nguyên văn của bản thảo trong docs/tham-khao/raw/, '
               'mọi ví dụ trong nguồn được kiểm lại bằng công thức trước khi ghi.'),
    'note': ('Thai tức = can NGŨ HỢP + chi LỤC HỢP của TRỤ NGÀY; Thai khí (受氣) = hợp của TRỤ GIỜ — hai phép cùng loại, '
             'cổ thư 《五行精紀》 dùng cả hai với tên 入胎日/受胎日 (ngày) và 受气/胎气 (giờ). Thân cung: chỉ có ở một bài web hiện đại, '
             'cổ thư tứ trụ (《三命通會》《淵海子平》) chỉ có MỆNH CUNG — xem mucKiemChung.'),
    'hop': {'can': hop_can, 'chi': hop_chi,
            'nguon': d3_nguon(bc['bangHop']['nguonBangHop'][0], '神峰通考')},
    'thaiTuc': {
        'ten': 'Thai tức', 'tenHan': '胎息 / 受胎日 / 入胎日 / 息元',
        'congThuc': ('can = ngũ hợp của CAN NGÀY; chi = lục hợp của CHI NGÀY (「受胎之日，与所生日为天地合」; 「取日主上天干合处，地支合处是也」). '
                     'Nếu can/chi hợp KHÔNG có trong tứ trụ thì chỉ là vị trí "hư" (「乃只虚邀为是，不可拘泥」 — nói về 起变, áp dụng tương tự).'),
        'khoQuyet': [d3_nguon(n1, '五行精紀'), d3_nguon(n2, '五行精紀'), d3_nguon(n3, '五行精紀'), d3_nguon(n4), d3_nguon(n5)],
        'viDu': VD_THAI_TUC,
        'mucKiemChung': 'KIỂM-CHÉO (cổ thư 《五行精紀》卷11 + 2 nguồn web; 4 ví dụ trong nguồn khớp công thức 4/4)',
        'ghiChu': ('《五行精紀》 gọi phép theo NGÀY là 入胎日/受胎日 (nơi thụ thai) và dùng nó để tính "thai số" (độ dài thai kỳ → longevity); '
                   'tên "Thai tức" (胎息) trong cổ thư tứ trụ chỉ được NHẮC («先推胎息之由») — cách tính "hợp của ngày" mang tên 息元 (福山堂) / 起息 (网易).'),
    },
    'thaiKhi': {
        'ten': 'Thai khí (受氣)', 'tenHan': '受气 / 胎气 / 起变',
        'congThuc': ('can = ngũ hợp của CAN GIỜ; chi = lục hợp của CHI GIỜ (「且先定其生时，遁取时之支合干，得何支干」; 「取时上天干合处，时下地支合处」). '
                     'Nạp âm của cặp được gọi là "胎气".'),
        'khoQuyet': [d3_nguon(m1, '五行精紀'), d3_nguon(m2)],
        'viDu': VD_THAI_KHI,
        'mucKiemChung': 'KIỂM-CHÉO (cổ thư 《五行精紀》卷11 + 1 nguồn web; 3 ví dụ trong nguồn khớp công thức 3/3)',
        'ghiChu': '《五行精紀》: 「纳音水为胎气，胎气属水，其人形圆肥」 — lấy nạp âm của cặp hợp theo giờ làm "thái khí" của thai.',
    },
    'thanCung': {
        'ten': 'Thân cung', 'tenHan': '身宫',
        'congThuc': ('(1) tháng 1 đặt ở cung Tý, đi THUẬN tới tháng sinh → chi M; (2) đặt giờ sinh lên M, đếm NGƯỢC (theo thứ tự giờ) tới giờ Dậu — chi tại Dậu là Thân cung; '
                     '(3) can: từ CAN THÁNG đếm tới chi Thân cung (「生月天干两头查」 — cung ở SAU chi tháng thì thuận, TRƯỚC thì nghịch).'),
        'khoQuyet': [d3_nguon(p1), d3_nguon(p2)],
        'viDu': [{'nguon': 'sohu.com「甲辰月（三月）丑时…丙午」', 'truThang': 'Giáp Thìn', 'chiGio': 'Sửu', 'thanCung': 'Bính Ngọ', 'trich': d3_nguon(p2)}],
        'mucKiemChung': 'NGUỒN WEB HIỆN ĐẠI DUY NHẤT (sohu.com, không ghi tác giả) — cổ thư tứ trụ KHÔNG có phép Thân cung',
        'ghiChu': ('METHOD-HEURISTIC: phép "tháng thuận + giờ nghịch tới 酉" chỉ tìm thấy ở bài web sohu.com (1 ví dụ, engine khớp); nguồn không cho ví dụ cho can của cung '
                   'khi cung ĐỨNG TRƯỚC chi tháng (đếm nghịch) — phần đó là suy diễn từ 「两头查」. Cổ thư có 2口诀 Thân cung nhưng thuộc hệ THẦN SỐ TINH TÚ, cần vị trí MẶT TRĂNG: '
                   '《五行精紀》卷28 「太陰坐宮處，即身宮也」 (bảng 28 tú → 12 cung không có trong đoạn); 《星學大成》卷6 「以太陰數至酉為身宫」 — hai bản trái nhau về cách, '
                   '《星學大成》 phê cách đầu là 「淺陋」. Trong tứ trụ chỉ MỆNH CUNG có nguồn cổ thư (《三命通會》論坐命宮 — xem menh-cung.json).'),
        'coThuKhacHe': [d3_nguon(p3, '五行精紀'), d3_nguon(p4, '星學大成 (四庫全書本)')],
    },
}
out['source'] += (' Đợt 4 (27/12/2026): thêm nguồn thứ hai từ docs/tham-khao/tu-binh-tu-vi-nguon-dot4.json (mục B1 Thai tức, B2 Thân cung) — '
                  'mỗi trích dẫn được kiểm lại (nằm trong bản thảo, đúng dòng, sha256), mỗi ví dụ kiểm lại bằng công thức.')
out['note'] = (out['note'].replace('Thân cung: chỉ có ở một bài web hiện đại, ', 'Thân cung: chỉ có ở các bài web hiện đại (4 trang Trung, không có nguồn Việt), ')
               + ' Sửa 27/12/2026 (đợt 4): can của Thân cung lấy bằng ĐÚNG khoảng cách tháng tới tháng sinh (cộng/trừ) thay vì gập về bên ngắn — 3 thí dụ của 3 nguồn khớp.')
out['thaiTuc']['khoQuyet'] += TT_NGUON_4
out['thaiTuc']['viDu'] += VD_THAI_TUC_4
out['thaiTuc']['mucKiemChung'] = (f'KIỂM-CHÉO (cổ thư 《五行精紀》卷11 + 6 nguồn web: 2 nguồn đợt 3, 4 nguồn đợt 4 — 1 Việt + 3 Trung; '
                                  f'{len(out["thaiTuc"]["viDu"])} ví dụ trong nguồn khớp công thức {len(out["thaiTuc"]["viDu"])}/{len(out["thaiTuc"]["viDu"])}; '
                                  'bảng đối chiếu 60 ngày của Lịch ngày TỐT khớp công thức 57/60 — 3 ô Giáp Ngọ, Giáp Thìn, Giáp Dần ghi Ất thay Kỷ)')
out['thaiTuc']['ghiChu'] += (' Đợt 4 (27/12/2026): nguồn Việt — Lịch ngày TỐT (phép + ví dụ + bảng đối chiếu 60 ngày), Phong Thủy Tường Minh (neo = trụ ngày: '
                             '「Điểm mấu chốt trong tính toán Thai Tức là dựa trên trụ ngày sinh của lá số Bát Tự」); nguồn Trung hiện đại — 新浪 (谢咏), 算准网 (gọi 息元), 转运盘, 惠定观象 (3 ví dụ) — '
                             'tất cả đồng thuận: can ngũ hợp + chi lục hợp của TRỤ NGÀY.')
out['thanCung'].update({
    'congThuc': ('(1) tháng 1 đặt ở cung Tý, đi THUẬN tới tháng sinh → cung tháng; (2) đặt giờ sinh lên cung tháng, đếm NGƯỢC (theo thứ tự giờ) tới giờ Dậu — chi tại Dậu là Thân cung; '
                 '(3) can: từ CAN THÁNG cộng/trừ ĐÚNG khoảng cách THÁNG (Dần = 1 … Sửu = 12) giữa cung Thân cung và tháng sinh — cung ĐỨNG SAU tháng sinh thì CỘNG, ĐỨNG TRƯỚC thì TRỪ '
                 '(「生月天干两头查，顺推逆推天干停」) — tương đương can tháng Ngũ Hổ Độn của cung đó (163.com: 「生年五子元遁…顺延至酉为辛干」).'),
    'khoQuyet': [d3_nguon(p1), d3_nguon(p2),
                 nc4('B2', '命宫逆推则身宫顺推'),
                 nc4('B2', '身宫起法；身宫同样从子起正月'),
                 nc4('B2', '月建天干两头数，顺推逆推干五行'),
                 nc4('B2', '身宫与“命宫”推排法大体相似，只是有顺推与逆推之不同。命宫的推排法是从子上起正月逆推到本生月，然后将时支落在生月上顺数至“卯”，卯所临的地支即是命宫。而身宫也是从子上起正月，顺推到本生月，再将时支落在生月逆推至“酉”，酉所临的地支即是“身宫”。口诀：身宫口诀记心中，子起正月顺查行。生月支上起生时，逆推至酉知身宫。生月天干两头查，顺逆宫支天干停。', 1)],
    'viDu': VD_THAN_CUNG,
    'mucKiemChung': ('NGUỒN WEB HIỆN ĐẠI (4 trang Trung: sohu.com, 网易 163.com, 新浪 朴易天下, 神机阁 — bản sao của sohu; 3 thí dụ kiểm được khớp công thức 3/3, '
                     'trong đó 1 thí dụ Thân cung ĐỨNG TRƯỚC tháng sinh) — cổ thư tứ trụ KHÔNG có phép Thân cung; nguồn tiếng Việt: KHÔNG tìm thấy'),
    'ghiChu': ('METHOD-HEURISTIC (phần áp dụng): phép "tháng thuận + giờ nghịch tới 酉" chỉ có ở nguồn web hiện đại, không có cổ thư tứ trụ. '
               'Can của cung ĐỨNG TRƯỚC tháng sinh (đếm nghịch): trước đây là suy diễn; đợt 4 (27/12/2026) có thí dụ 163.com 「戊戌岁 甲子月 申时 → 身宫 辛酉」 (can = can tháng − 3) và '
               '新浪 「坤造 壬子 癸卯 壬寅 丙午 → 身宫 庚戌」 (tháng 2 → cung 9: +7) → quy tắc CỘNG/TRỪ đúng khoảng cách tháng; cách gập về bên ngắn (≤ 6 cung) đã sửa. '
               'Cùng lá 新浪: 命宫 戊申 khớp phép Mệnh cung của engine. Nguồn Việt: Chơi Phong Thuỷ chỉ nói MỆNH cung (thí dụ có lỗi chữ 「Mão là Mùi」); thayungkhiem.vn chỉ nhắc tên. '
               'Cổ thư có 2口诀 Thân cung nhưng thuộc hệ THẦN SỐ TINH TÚ, cần vị trí MẶT TRĂNG: 《五行精紀》卷28 「太陰坐宮處，即身宮也」 (bảng 28 tú → 12 cung không có trong đoạn); '
               '《星學大成》卷6 「以太陰數至酉為身宫」 — hai bản trái nhau về cách, 《星學大成》 phê cách đầu là 「淺陋」. Trong tứ trụ chỉ MỆNH CUNG có nguồn cổ thư (《三命通會》論坐命宮 — xem menh-cung.json).'),
})
json.dump(out, open(F_OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(f'Đã ghi {os.path.relpath(F_OUT, ROOT)}: {len(out["thaiTuc"]["viDu"])} ví dụ Thai tức · {len(VD_THAI_KHI)} ví dụ Thai khí · {len(VD_THAN_CUNG)} ví dụ Thân cung — tất cả khớp công thức')
