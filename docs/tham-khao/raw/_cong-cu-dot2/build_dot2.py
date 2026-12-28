#!/usr/bin/env python3
# Dựng file docs/tham-khao/tu-vi-nguon-dot2.json: mọi `trich` là chuỗi con NGUYÊN VĂN cắt bằng chương trình từ file raw đã lưu;
# mọi bảng `ma` được parse bằng chương trình từ các trích đó rồi so từng ô với bảng iztro (iztro_tables.json, parse từ mã iztro).
import sys, re, json, os, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(tempfile.gettempdir(), 'tu-binh-dot2')   # thư mục trung gian (JSON), tự tạo
os.makedirs(WORK, exist_ok=True)
sys.path.insert(0, HERE)
from dot2_lib import *

IZ = json.load(open(WORK + '/iztro_tables.json'))
BRI = json.load(open(WORK + '/brightness_compare.json'))
J2 = read('raw/tu-vi-co-thu/zi-wei-dou-shu-quan-shu-juan-2.wiki.txt')
TT1 = read('raw/tu-vi-giao-trinh/tuvisaigon.vn/hop-tinh-thap-bat-phi-tinh-sach-thien-tu-vi-dau-toan-tap-phan-1.txt')
B10 = read('raw/tu-vi-giao-trinh/tuvisaigon.vn/tu-hoc-tu-vi-dau-bai-10-cac-sao-hang-can.txt')
MC = read('raw/tu-vi-giao-trinh/tuvisaigon.vn/cach-menh-chu-trong-tu-vi-dau.txt')
KNTH = read('raw/tu-vi-giao-trinh/tuvisaigon.vn/kinh-nghiem-luan-doan-tieu-han.txt')
B17 = read('raw/tu-vi-giao-trinh/tuvisaigon.vn/tu-hoc-tu-vi-bai-17-khai-niem-co-ban-ve-tinh-dieu.txt')
HV = {s: read(f'raw/tu-vi-giao-trinh/hocvienlyso.org/{s}.txt') for s in [
    'ban-ve-menh-chu-than-chu-trong-tu-vi-dau-so', 'chuong-4-an-sao-la-so-tu-vi-phan-2', 'chuong-8-luu-nien-tieu-han', 'chuong-39-nhan-dinh-anh-huong-cua-nhung-sao-luu-dong',
    'chuong-38-luan-ve-sao-luu-ha-thien-tru', 'cach-an-sao-lap-thanh-la-so-tu-vi-tren-giay', 'ghi-chu-ve-phep-dinh-tieu-han-trong-tu-vi-dau-so',
    'chuong-3-an-sao-la-so-tu-vi-phan-1', 'chuong-6-dai-han', 'chuong-7-luu-dai-han', 'chuong-31-lam-sao-de-suy-doan-van-luu-nien', 'cach-xem-dai-han-tieu-han-trong-tu-vi',
    'luu-tinh', 'luu-nien', 'luan-tieu-han', 'agape-them-phan-coi-tieu-han', 'chuong-9-luu-nguyet-han', 'luan-ve-luu-ha-thien-tru']}
NCC = read('raw/tu-vi-giao-trinh/ncc.com.tw/gv-15-an-tinh-quyet.txt')
FST = read('raw/tu-vi-giao-trinh/fushantang.com/1012c-j3084-an-tinh-quyet.txt')
FSB = read('raw/tu-vi-giao-trinh/fushantang.com/1012d-j4017-luu-nien-van-xuong-van-khuc.txt')
HOK = read('raw/tu-vi-giao-trinh/hokming.com/zi-wei-1-tong-quyet-chu-giai.txt')
S101 = read('raw/tu-vi-giao-trinh/108s.tw/article-info-101-an-tuong-truoc-12-sao.txt')
S100 = read('raw/tu-vi-giao-trinh/108s.tw/article-info-100-an-tuoi-truoc-12-sao.txt')
ZWC = read('raw/tu-vi-giao-trinh/ziweicn.com/ziweirumen-ziweijichu-3142-an-tinh-quyet.txt')
LTC = read('raw/tu-vi-giao-trinh/lethuc.com/sao-luu-ha.txt')
U_HV = lambda s: f'https://hocvienlyso.org/{s}.html'
R_HV = lambda s: f'raw/tu-vi-giao-trinh/hocvienlyso.org/{s}.txt'

mucTieu = {}


def HB(s):
    """Chuẩn hóa biến thể chữ Hán để PARSE (戍→戌, 醜→丑); trich lưu giữ nguyên văn."""
    return s.replace('戍', '戌').replace('醜', '丑')


def han_br_token(s):
    s = s.replace('戍', '戌')
    return [BR_HAN[c] for c in s]


# =====================================================================================================
# 1. MỆNH CHỦ / THÂN CHỦ
# -----------------------------------------------------------------------------------------------------
tr_ws_mc = cut(J2, '安命主\n', '即命主也，左辅随丑至午，右弼随亥至午。')
tr_ws_tc = cut(J2, '安身主\n', '巳亥人天机星。')
ws_soul = {}
for m in re.finditer(r'(贪狼|巨门|禄存|文曲|廉真|武曲|破军)([子丑寅卯辰巳午未申酉戌亥]+)宫', tr_ws_mc):
    for b in m.group(2): ws_soul[BR_HAN[b]] = STAR_HAN[m.group(1)]
assert len(ws_soul) == 12, ws_soul
ws_body = {}
for m in re.finditer(r'([子丑寅卯辰巳午未申酉戌亥]{2})人(火玲星|天相星|天梁星|天同星|文昌星|天机星)', tr_ws_tc):
    for b in m.group(1): ws_body[BR_HAN[b]] = STAR_HAN[m.group(2).rstrip('星')]
assert len(ws_body) == 12, ws_body

# Toàn Tập (QNB) §29, §30
tr_tt_mc = cut(TT1, '29. Định Mệnh chủ quyết', 'Ngoài ra cứ phỏng theo đó.')
tt_soul = {'Tý': 'Tham Lang', 'Sửu': 'Cự Môn', 'Hợi': 'Cự Môn', 'Dần': 'Lộc Tồn', 'Tuất': 'Lộc Tồn', 'Mão': 'Văn Khúc', 'Dậu': 'Văn Khúc', 'Tỵ': 'Vũ Khúc', 'Mùi': 'Vũ Khúc',
           'Thìn': 'Liêm Trinh', 'Thân': 'Liêm Trinh', 'Ngọ': 'Phá Quân'}
assert 'Tý thuộc Tham Lang Sửu Hợi Môn' in tr_tt_mc and 'Dần Tuất sinh nhân thuộc Lộc Tồn' in tr_tt_mc and 'Mão Dậu thuộc Văn, Tị Mùi Vũ' in tr_tt_mc and 'Thìn Thân Liêm túc, Ngọ Phá Quân' in tr_tt_mc
tr_tt_tc = cut(TT1, '30. Định Thân chủ quyết', 'Thìn Tuất thì lấy Văn Xương.')
tt_body = {'Tý': 'Hỏa Linh', 'Ngọ': 'Hỏa Linh', 'Sửu': 'Thiên Tướng', 'Mùi': 'Thiên Tướng', 'Dần': 'Thiên Lương', 'Thân': 'Thiên Lương', 'Mão': 'Thiên Đồng', 'Dậu': 'Thiên Đồng',
           'Tỵ': 'Thiên Cơ', 'Hợi': 'Thiên Cơ', 'Thìn': 'Văn Xương', 'Tuất': 'Văn Xương'}
assert 'Tý Ngọ sinh nhân Linh Hỏa túc' in tr_tt_tc and 'sinh năm Thìn Tuất thì lấy Văn Xương' in tr_tt_tc

# Minh Tuệ "Cách an Mệnh chủ": 2 ví dụ
tr_mt = cut(MC, 'Theo bảng trên ví dụ: người sinh năm Tý', 'có mệnh chủ là Văn Khúc.')
mt = {}
for m in re.finditer(r'người sinh năm (Tý|Dậu)[^\n]*?(Tham Lang|Văn Khúc)', tr_mt):
    mt[vi(m.group(1))] = m.group(2)
assert mt == {'Tý': 'Tham Lang', 'Dậu': 'Văn Khúc'}, mt

# hocvienlyso "BÀN VỀ MỆNH CHỦ – THÂN CHỦ" (Nguyễn Trọng Tuệ)
H = HV['ban-ve-menh-chu-than-chu-trong-tu-vi-dau-so']
tr_hv_ban = cut(H, '+ Mệnh Chủ: Phép khởi an Mệnh chủ', 'Sinh năm Hợi => Thân chủ là sao Thiên cơ')
hv_soul = {vi(m.group(1)): vi(m.group(2)) for m in re.finditer(r'Mệnh an tại (\S+) => Mệnh chủ là sao ([^\n]+)', tr_hv_ban)}
hv_body = {vi(m.group(1)): vi(m.group(2)) for m in re.finditer(r'Sinh năm (\S+) => Thân chủ là sao ([^\n]+)', tr_hv_ban)}
assert len(hv_soul) == 12 and len(hv_body) == 12, (hv_soul, hv_body)

# hocvienlyso Chương 4 (38)(39) + bảng
C4 = HV['chuong-4-an-sao-la-so-tu-vi-phan-2']
tr_c4_mc = cut(C4, '(38) An Mệnh Chủ', 'Mão Dậu thuộc Văn, Tị Mùi thuộc Vũ; Thìn Thân là Liêm, Ngọ là Phá Quân')
tr_c4_tc, rows = table_after(C4, '(39) An Thân Chủ')
c4_soul = {}; c4_body = {}
for r in rows[1:]:
    if len(r) == 3 and vi(r[0]) in BR:
        c4_soul[vi(r[0])] = vi(r[1]); c4_body[vi(r[0])] = vi(r[2])
assert len(c4_soul) == 12 and len(c4_body) == 12, (c4_soul, c4_body)
tr_c4_tcverse = cut(C4, '(39) An Thân Chủ', 'Thìn Tuất là Xương.')

# fushantang j4017
tr_fs = cut(FSB, '命主：\n', '在丑＝天相。寅＝天梁。卯＝天同。辰＝文昌。巳＝天机。午＝火星。未＝天相。申＝天梁。酉＝天同。戌＝文昌。亥＝天机。')
tr_fs_body = cut(FSB, '身主：\n', '在丑＝天相。寅＝天梁。卯＝天同。辰＝文昌。巳＝天机。午＝火星。未＝天相。申＝天梁。酉＝天同。戌＝文昌。亥＝天机。')
fs_soul = {}
m0 = re.search(r'其命宫在(子)则命主为(贪狼)', tr_fs); fs_soul[BR_HAN[m0.group(1)]] = STAR_HAN[m0.group(2)]
for m in re.finditer(r'([子丑寅卯辰巳午未申酉戌亥])＝(巨门|存禄|文曲|廉贞|武曲|破军)', tr_fs): fs_soul[BR_HAN[m.group(1)]] = STAR_HAN[m.group(2)]
fs_body = {}
m0 = re.search(r'其生年支在(子)则身主为(火星)', tr_fs); fs_body[BR_HAN[m0.group(1)]] = STAR_HAN[m0.group(2)]
for m in re.finditer(r'([子丑寅卯辰巳午未申酉戌亥])＝(天相|天梁|天同|文昌|天机|火星)', tr_fs_body): fs_body[BR_HAN[m.group(1)]] = STAR_HAN[m.group(2)]
assert len(fs_soul) == 12 and len(fs_body) == 12, (fs_soul, fs_body)

# ncc.com.tw 安命主：年支 / 安身主：年支
tr_ncc_mc = cut(NCC, '安命主：年支\n', '辰申廉宿午破軍」')
tr_ncc_tc = cut(NCC, '安身主：年支\n', '巳亥天機辰戌昌」')
ncc_soul = {}
for m in re.finditer(r'(子屬貪狼丑亥門|寅戌生人屬祿存|卯酉屬文巳未武|辰申廉宿午破軍)', tr_ncc_mc):
    s = m.group(1)
    if s.startswith('子屬貪狼丑亥門'): ncc_soul.update({'Tý': 'Tham Lang', 'Sửu': 'Cự Môn', 'Hợi': 'Cự Môn'})
    elif s.startswith('寅戌生人屬祿存'): ncc_soul.update({'Dần': 'Lộc Tồn', 'Tuất': 'Lộc Tồn'})
    elif s.startswith('卯酉屬文巳未武'): ncc_soul.update({'Mão': 'Văn Khúc', 'Dậu': 'Văn Khúc', 'Tỵ': 'Vũ Khúc', 'Mùi': 'Vũ Khúc'})
    else: ncc_soul.update({'Thìn': 'Liêm Trinh', 'Thân': 'Liêm Trinh', 'Ngọ': 'Phá Quân'})
ncc_body = {}
for m in re.finditer(r'(子午安身鈴火宿|丑未天相寅申梁|卯酉天同身主是|巳亥天機辰戌昌)', tr_ncc_tc):
    s = m.group(1)
    if s.startswith('子午安身鈴火宿'): ncc_body.update({'Tý': 'Linh Hỏa', 'Ngọ': 'Linh Hỏa'})
    elif s.startswith('丑未天相寅申梁'): ncc_body.update({'Sửu': 'Thiên Tướng', 'Mùi': 'Thiên Tướng', 'Dần': 'Thiên Lương', 'Thân': 'Thiên Lương'})
    elif s.startswith('卯酉天同'): ncc_body.update({'Mão': 'Thiên Đồng', 'Dậu': 'Thiên Đồng'})
    else: ncc_body.update({'Tỵ': 'Thiên Cơ', 'Hợi': 'Thiên Cơ', 'Thìn': 'Văn Xương', 'Tuất': 'Văn Xương'})
assert len(ncc_soul) == 12 and len(ncc_body) == 12

iz_soul = IZ['menhChuThanChu']['soul']; iz_body = IZ['menhChuThanChu']['body']
# đối chiếu nội bộ: bảng mapping soul của iztro (12 chi) so với từng nguồn (bảng mapping, không xét "theo chi gì")
cmp = {}
def body_cmp(src):
    """So Thân chủ: 'Hỏa Linh'/'Linh Hỏa' của cổ thư được tính là khớp bộ phận với 'Hỏa Tinh' của iztro (iztro chỉ lấy Hỏa Tinh)."""
    k = 0; le = []
    for b in BR:
        v = src[b]; z = iz_body[b]
        if v == z: k += 1
        elif v in ('Hỏa Linh', 'Linh Hỏa') and z == 'Hỏa Tinh': k += 1; le.append({'chi': b, 'nguon': v, 'iztro': z, 'ghiChu': 'cổ thư gộp Hỏa Linh; iztro chỉ lấy Hỏa Tinh'})
        else: le.append({'chi': b, 'nguon': v, 'iztro': z})
    return k, le
cmp['ToànTậpQNB'] = (so_sanh(tt_soul, iz_soul), body_cmp(tt_body))
cmp['Wikisource全書'] = (so_sanh(ws_soul, iz_soul), body_cmp(ws_body))
cmp['hocvienlyso_BÀNVỀ'] = (so_sanh(hv_soul, iz_soul), body_cmp(hv_body))
cmp['hocvienlyso_Chương4_bảng'] = (so_sanh(c4_soul, iz_soul), body_cmp(c4_body))
cmp['fushantang_j4017'] = (so_sanh(fs_soul, iz_soul), body_cmp(fs_body))
cmp['ncc'] = (so_sanh(ncc_soul, iz_soul), body_cmp(ncc_body))
def _s(x): return f'{x[0]}/{x[1]}' + (f' (lệch: {x[2]})' if x[2] else '')
mucTieu['Mệnh chủ / Thân chủ (命主/身主)'] = {
    'trangThai': 'có bảng rõ',
    'iztro': {'moTa': IZ['menhChuThanChu']['file'] + ' — ' + IZ['menhChuThanChu']['cachDung'], 'trichCode': IZ['menhChuThanChu']['trichAstro'],
              'bang': {'menhChu_theoChi': iz_soul, 'thanChu_theoChiNam': iz_body}},
    'ma': {
        'menhChu': {
            'theoChiCungMenh (iztro mặc định, cổ thư Toàn Thư, hocvienlyso BÀN VỀ, fushantang)': {b: {'coThu_Wikisource': ws_soul[b], 'hocvienlyso_BÀNVỀ': hv_soul[b], 'fushantang': fs_soul[b], 'iztro': iz_soul[b]} for b in BR},
            'theoChiNamSinh (iztro zhongzhou, Toàn Tập QNB, Minh Tuệ, hocvienlyso Chương 4, ncc)': {b: {'toanTap_QNB': tt_soul[b], 'hocvienlyso_Chương4': c4_soul[b], 'ncc': ncc_soul[b], 'iztro(zhongzhou)': iz_soul[b]} for b in BR},
            'viDu_MinhTue': mt,
        },
        'thanChu_theoChiNamSinh': {b: {'coThu_Wikisource': ws_body[b], 'toanTap_QNB': tt_body[b], 'hocvienlyso_BÀNVỀ': hv_body[b], 'hocvienlyso_Chương4': c4_body[b], 'fushantang': fs_body[b], 'ncc': ncc_body[b], 'iztro': iz_body[b]} for b in BR},
    },
    'nguon': [
        nguon('cổ thư', 'https://zh.wikisource.org/wiki/紫微斗數全書/卷二', '紫微斗數全書 卷二 · 安命主 / 安身主 (Wikisource, revid 1963110)', 'raw/tu-vi-co-thu/zi-wei-dou-shu-quan-shu-juan-2.wiki.txt', tr_ws_mc + SEP + tr_ws_tc,
              'Mệnh chủ lấy theo chi CUNG MỆNH ("假如午宫安命寻破军星在何宫即命主也"); Thân chủ theo chi năm sinh.'),
        nguon('giáo trình', 'https://tuvisaigon.vn/hop-tinh-thap-bat-phi-tinh-sach-thien-tu-vi-dau-toan-tap-phan-1.html', 'Hợp tịnh Thập Bát Phi Tinh sách thiên Tử Vi Đẩu Số toàn tập (phần 1) — bản dịch QNB, §29–§30', 'raw/tu-vi-giao-trinh/tuvisaigon.vn/hop-tinh-thap-bat-phi-tinh-sach-thien-tu-vi-dau-toan-tap-phan-1.txt', tr_tt_mc + SEP + tr_tt_tc,
              'Bản dịch ghi Mệnh chủ "lấy Chi năm sinh làm chủ" (khác cổ thư Wikisource). Thân chủ Tý/Ngọ = "Linh Hỏa".'),
        nguon('giáo trình', 'https://tuvisaigon.vn/cach-menh-chu-trong-tu-vi-dau.html', 'Minh Tuệ — Cách an Mệnh chủ trong tử vi đẩu số (bảng chỉ còn trong ảnh đã chết; giữ 2 ví dụ chữ)', 'raw/tu-vi-giao-trinh/tuvisaigon.vn/cach-menh-chu-trong-tu-vi-dau.txt', tr_mt, 'An theo chi của năm sinh.'),
        nguon('trang web', U_HV('ban-ve-menh-chu-than-chu-trong-tu-vi-dau-so'), 'hocvienlyso.org — BÀN VỀ MỆNH CHỦ – THÂN CHỦ TRONG TỬ VI ĐẨU SỐ (Nguyễn Trọng Tuệ, 2022-08-19)', R_HV('ban-ve-menh-chu-than-chu-trong-tu-vi-dau-so'), tr_hv_ban, 'Mệnh chủ theo chi cung Mệnh; Thân chủ theo chi năm sinh.'),
        nguon('trang web', U_HV('chuong-4-an-sao-la-so-tu-vi-phan-2'), 'hocvienlyso.org — Chương 4: An Sao Lá Số Tử Vi (Phần 2), mục (38)(39) + bảng (dẫn theo huyenhocvadoisong.com)', R_HV('chuong-4-an-sao-la-so-tu-vi-phan-2'), tr_c4_mc + SEP + tr_c4_tc, 'Cả hai mục ghi "theo chi của năm sinh".'),
        nguon('trang web', 'http://www.fushantang.com/1012/c/1012d/j4017.html', '福山堂 — 紫微斗数基本功 (命主 theo cung Mệnh / 身主 theo chi năm)', 'raw/tu-vi-giao-trinh/fushantang.com/1012d-j4017-luu-nien-van-xuong-van-khuc.txt', tr_fs + SEP + tr_fs_body),
        nguon('trang web', 'https://www.ncc.com.tw/fate/paleo/gv/gv_15.htm', 'ncc.com.tw — 紫微教學「安星訣」: 安命主：年支 / 安身主：年支', 'raw/tu-vi-giao-trinh/ncc.com.tw/gv-15-an-tinh-quyet.txt', tr_ncc_mc + SEP + tr_ncc_tc),
    ],
    'lechVoiIztro': 'BẢNG ÁNH XẠ (nếu bỏ qua việc lấy theo chi nào): ' + '; '.join(f'{k}: Mệnh chủ {_s(v[0])}, Thân chủ {v[1][0]}/12' for k, v in cmp.items()) +
                      '. ĐIỂM LỆCH THỰC SỰ: (1) CÁCH LẤY MỆNH CHỦ — iztro mặc định lấy theo chi CUNG MỆNH (khớp Wikisource 全書, hocvienlyso BÀN VỀ, fushantang); Toàn Tập QNB §29, Minh Tuệ, hocvienlyso Chương 4, ncc, và ví dụ Vương Đình Chi (hocvienlyso "Ghi chú về phép định Tiểu hạn") lấy theo chi NĂM SINH = iztro chỉ khi algorithm="zhongzhou". Hai cách cho kết quả khác nhau trừ khi cung Mệnh trùng chi năm. (2) Thân chủ Tý/Ngọ: Wikisource/Toàn Tập/ncc ghi "火玲星/Linh Hỏa" (Hỏa Linh), hocvienlyso BÀN VỀ: Tý→Hỏa Tinh, Ngọ→Linh Tinh; Chương 4: Tý→Linh Tinh, Ngọ→Hỏa Tinh; fushantang và iztro: cả hai → Hỏa Tinh.',
    'soSanh': {k: {'menhChu': {'khop': v[0][0], 'tong': v[0][1], 'lech': v[0][2]}, 'thanChu': {'khop': v[1][0], 'tong': 12, 'lech': v[1][1]}} for k, v in cmp.items()},
    'ghiChu': 'Engine chưa có Mệnh chủ/Thân chủ. Muốn dùng cách theo chi năm sinh thì chọn bảng theoChiNamSinh; muốn theo cổ thư Toàn Thư thì theoChiCungMenh. Bảng Mệnh chủ của mọi nguồn đều là CÙNG một ánh xạ 12 chi → 7 sao, chỉ khác chi dùng để tra.',
}

# =====================================================================================================
# 2. ĐỘ SÁNG
# -----------------------------------------------------------------------------------------------------
tr_bri = cut(J2, '|   |庙       |旺       |得地     |利益     |平和     |不得地   |落陷     |', '|亥 |         |         |         |         |         |         |陀       |')
assert '机府月相' in tr_bri and '日廉贪梁' in tr_bri
iz_bang = {s: v for s, v in IZ['doSang']['bang'].items()}
KEY2VI = {'ziweiMaj': 'Tử Vi', 'tianjiMaj': 'Thiên Cơ', 'taiyangMaj': 'Thái Dương', 'wuquMaj': 'Vũ Khúc', 'tiantongMaj': 'Thiên Đồng', 'lianzhenMaj': 'Liêm Trinh', 'tianfuMaj': 'Thiên Phủ', 'taiyinMaj': 'Thái Âm',
          'tanlangMaj': 'Tham Lang', 'jumenMaj': 'Cự Môn', 'tianxiangMaj': 'Thiên Tướng', 'tianliangMaj': 'Thiên Lương', 'qishaMaj': 'Thất Sát', 'pojunMaj': 'Phá Quân', 'wenchangMin': 'Văn Xương', 'wenquMin': 'Văn Khúc',
          'huoxingMin': 'Hỏa Tinh', 'lingxingMin': 'Linh Tinh', 'qingyangMin': 'Kình Dương', 'tuoluoMin': 'Đà La', 'lucunMin': 'Lộc Tồn'}
CMP_VI = {chi: {KEY2VI[k]: v for k, v in row.items()} for chi, row in BRI['compare'].items()}   # compare dùng khóa iztro → đổi sang tên tiếng Việt
# kiểm tra lại cơ học: bảng cổ thư đã parse vs iztro
st = BRI['thongKe']
mucTieu['Độ sáng sao (亮度: miếu/vượng/đắc/lợi/bình/bất/hãm)'] = {
    'trangThai': 'có bảng rõ',
    'iztro': {'moTa': IZ['doSang']['file'] + ' — STARS_INFO.brightness là mảng 12 phần tử theo chi từ Dần; 7 mức miao/wang/de/li/ping/bu/xian (vi-VN: Miếu/Vượng/Đắc/Lợi/Bình/Bất/Hãm); chuỗi rỗng = sao không thể an ở chi đó (Kình/Đà).', 'bang': iz_bang},
    'ma': {
        'cachDoc': 'Bảng cổ thư liệt kê SAO theo 7 mức cho từng chi. `bangCoThu[chi][mức]` = chuỗi chữ Hán của các sao; `theoSao[sao][chi]` = mức của sao tại chi (đã đối chiếu iztro).',
        'muc': {'庙 (miếu)': 'miao', '旺 (vượng)': 'wang', '得地 (đắc địa)': 'de', '利益 (lợi)': 'li', '平和 (bình hòa)': 'ping', '不得地 (bất đắc địa)': 'bu', '落陷 (lạc hãm)': 'xian'},
        'bangCoThu': {chi: {lv: (BRI['ancient'][chi][lv] or None) for lv in ['miao', 'wang', 'de', 'li', 'ping', 'bu', 'xian']} for chi in BR},
        'theoSao': {sao: {chi: {'coThu': CMP_VI[chi].get(sao, {}).get('coThu'), 'iztro': CMP_VI[chi].get(sao, {}).get('iztro'), 'khop': CMP_VI[chi].get(sao, {}).get('khop')} for chi in BR} for sao in iz_bang},
        'theoSao_gon': {sao: {chi: (CMP_VI[chi][sao]['coThu'] if CMP_VI[chi].get(sao, {}).get('coThu') else None) for chi in BR} for sao in iz_bang},
        'luuY': 'thêm Lộc Tồn (iztro không có): ' + '; '.join(f"{chi}: {CMP_VI[chi]['Lộc Tồn']['coThu']}" for chi in BR if 'Lộc Tồn' in CMP_VI[chi]),
    },
    'nguon': [
        nguon('cổ thư', 'https://zh.wikisource.org/wiki/紫微斗數全書/卷二', '紫微斗數全書 卷二 — bảng 庙/旺/得地/利益/平和/不得地/落陷 theo 12 chi (cuối 安身命例; Wikisource, revid 1963110)', 'raw/tu-vi-co-thu/zi-wei-dou-shu-quan-shu-juan-2.wiki.txt', tr_bri),
        nguon('giáo trình', 'https://tuvisaigon.vn/tu-hoc-tu-vi-bai-17-khai-niem-co-ban-ve-tinh-dieu.html', 'Minh Tuệ — Tự học tử vi bài 17: KHÁI NIỆM CƠ BẢN VỀ TINH DIỆU (định nghĩa các mức)', 'raw/tu-vi-giao-trinh/tuvisaigon.vn/tu-hoc-tu-vi-bai-17-khai-niem-co-ban-ve-tinh-dieu.txt', cut(B17, 'Sự Miếu – Vượng – Đắc – Hãm của tinh diệu:', '– Hãm địa: là vị trí bất lợi cho sao đấy (Hung).'), 'Chỉ định nghĩa 5 mức (Miếu, Vượng, Đắc địa, Bình hòa, Hãm địa), không có bảng.'),
    ],
    'lechVoiIztro': f"So từng ô (20 sao iztro × 12 chi, chỉ tính ô mà cổ thư liệt kê sao tại chi đó): {st['oKhớp']}/{st['oKhớp'] + st['oLệch']} ô khớp, {st['oLệch']} ô lệch; ô iztro có giá trị mà cổ thư không liệt kê: {st['oIztroCóMàCổThưKhôngLiệtKê']}; ô cổ thư có mà iztro không có bảng: {st['oCổThưCóMàIztroKhôngCóBảng']} (Lộc Tồn ở 8 chi). Bảng STARS_INFO của iztro 2.7.1 TRÙNG KHỚP HOÀN TOÀN với bảng cổ thư.",
    'ghiChu': 'Bảng cổ thư dùng tên mức 得地/利益/平和/不得地 = iztro de/li/ping/bu = vi-VN Đắc/Lợi/Bình/Bất (bài 17 của Minh Tuệ gọi "Đắc địa", "Bình hòa", "Hãm địa"). Bảng cổ thư KHÔNG có mức cho Lộc Tồn ở Tý, Sửu, Mão, Dậu (Lộc Tồn không thể an ở 4 chi này).',
}
# kiểm tra cơ học lần 2 trong script: mỗi ô theoSao phải khớp ancient level
for chi in BR:
    for lv, s in BRI['ancient'][chi].items():
        for ch in s:
            sao = {'紫': 'Tử Vi', '机': 'Thiên Cơ', '日': 'Thái Dương', '武': 'Vũ Khúc', '同': 'Thiên Đồng', '廉': 'Liêm Trinh', '府': 'Thiên Phủ', '月': 'Thái Âm', '贪': 'Tham Lang', '巨': 'Cự Môn', '相': 'Thiên Tướng', '梁': 'Thiên Lương', '杀': 'Thất Sát', '破': 'Phá Quân', '昌': 'Văn Xương', '曲': 'Văn Khúc', '火': 'Hỏa Tinh', '铃': 'Linh Tinh', '羊': 'Kình Dương', '陀': 'Đà La', '禄': 'Lộc Tồn'}[ch]
            if sao == 'Lộc Tồn': continue
            assert mucTieu['Độ sáng sao (亮度: miếu/vượng/đắc/lợi/bình/bất/hãm)']['ma']['theoSao_gon'][sao][chi] == lv, (chi, sao, lv)
            assert CMP_VI[chi][sao]['khop'] is True, (chi, sao, lv, CMP_VI[chi][sao])

# =====================================================================================================
# 3. TIỂU HẠN
# -----------------------------------------------------------------------------------------------------
tr_ws_th = cut(J2, '安小限诀 不论阴阳男俱顺数不论阴阳女俱逆数', '亥卯未人起丑宫。 ')
tr_ws_td = cut(J2, '安童限诀\n', '十五命宫看端的。')
ws_start = {}
for m in re.finditer(r'([寅午戌申子辰巳酉丑亥卯未]{3})人[起自]([子丑寅卯辰巳午未申酉戌亥])宫', tr_ws_th):
    for b in m.group(1): ws_start[BR_HAN[b]] = BR_HAN[m.group(2)]
assert len(ws_start) == 12, ws_start
tr_tt_th = cut(TT1, '50. Định Tiểu Hạn quyết', 'Ngoài ra cứ phỏng theo đó.')
tr_tt_td = cut(TT1, '51. Định Tiểu Nhi Đồng Hạn quyết', 'cùng đoán.')
tt_start = {'Dần': 'Thìn', 'Ngọ': 'Thìn', 'Tuất': 'Thìn', 'Thân': 'Tuất', 'Tý': 'Tuất', 'Thìn': 'Tuất', 'Tỵ': 'Mùi', 'Dậu': 'Mùi', 'Sửu': 'Mùi', 'Hợi': 'Sửu', 'Mão': 'Sửu', 'Mùi': 'Sửu'}
assert 'Dần Ngọ Tuất nhân Thìn thượng khởi' in tr_tt_th and 'Thân Tý Thần nhân Tuất thượng thôi' in tr_tt_th
tr_ncc_th = cut(NCC, '小限一年一度逢', '亥卯未人起丑宮.')
ncc_start = {'Dần': 'Thìn', 'Ngọ': 'Thìn', 'Tuất': 'Thìn', 'Thân': 'Tuất', 'Tý': 'Tuất', 'Thìn': 'Tuất', 'Tỵ': 'Mùi', 'Dậu': 'Mùi', 'Sửu': 'Mùi', 'Hợi': 'Sửu', 'Mão': 'Sửu', 'Mùi': 'Sửu'}
assert '寅午戍人辰上起' in tr_ncc_th and '申子辰人自戍宮' in tr_ncc_th
C8 = HV['chuong-8-luu-nien-tieu-han']
tr_c8, rows8 = table_after(C8, 'Chương 8: Lưu Niên Tiểu Hạn')
c8_start = {}
for r in rows8[1:]:
    for grp, pal in ((r[0], r[1]), (r[2], r[3])):
        for b in re.split(r'[,.]\s*', grp):
            b = vi(b)
            if b in BR: c8_start[b] = vi(pal)
assert len(c8_start) == 12, c8_start
tr_c8_dir = cut(C8, 'Muốn tính lưu niên tiểu hạn, trước hết phải khởi lưu niên', 'Coi bảng dưới đây:')
tr_c8_vd = cut(C8, 'Thí dụ: Con trai sinh năm Tý', 'đoạn lần lượt ghi vào bên những cung liên tiếp thứ tự 12 Chi.')
iz_th = IZ['tieuHan']['cungKhoiTheoChiNăm']
# ví dụ Minh Tuệ: năm Mão, nam Dần / nam Hợi / nữ Sửu → tiểu hạn ở cung Tỵ ; Lưu Thiên Mã ở Tỵ
tr_mt_th = cut(KNTH, 'Thực tế, ví dụ chẳng hạn như năm nay là năm Ất Mão , Lưu Thiên Mã ở cung Tỵ', 'ta vẫn thấy ý nghĩa của sao Thiên Mã phần nào.')
# kiểm tra bằng quy tắc iztro: tuổi mụ = (Mão − chi năm sinh) mod 12 + 1 ; cung = khởi + (tuổi−1) theo chiều nam thuận/nữ nghịch
def iz_tieu_han(chi_nam, gt, chi_nam_xem):
    tuoi = (BR.index(chi_nam_xem) - BR.index(chi_nam)) % 12 + 1
    d = 1 if gt == 'nam' else -1
    return BR[(BR.index(iz_th[chi_nam]) + d * (tuoi - 1)) % 12], tuoi
vd = {}
for chi, gt in (('Dần', 'nam'), ('Hợi', 'nam'), ('Sửu', 'nữ')):
    pal, tuoi = iz_tieu_han(chi, 'nam' if gt == 'nam' else 'nữ', 'Mão')
    vd[f'{gt} {chi}'] = {'tuoiMụ_nămMão': tuoi, 'cung_theoQuyTacIztro': pal, 'MinhTue': 'Tỵ', 'khop': pal == 'Tỵ'}
mucTieu['Tiểu hạn (小限)'] = {
    'trangThai': 'có bảng rõ',
    'iztro': {'moTa': IZ['tieuHan']['file'] + ' — ' + IZ['tieuHan']['chieu'] + '; ' + IZ['tieuHan']['tuoiTaiCungLechI'], 'trichCode': IZ['tieuHan']['trichCode'], 'bang': {'cungKhoi1Tuoi_theoChiNam': iz_th}},
    'ma': {
        'cungKhoi1Tuoi_theoChiNam': {b: {'coThu_Wikisource': ws_start[b], 'toanTap_QNB': tt_start[b], 'ncc': ncc_start[b], 'hocvienlyso_Chương8': c8_start[b], 'iztro': iz_th[b]} for b in BR},
        'chieu': {'nam': 'thuận', 'nữ': 'nghịch', 'nguon': 'cổ thư Wikisource "男俱顺数…女俱逆数"; Toàn Tập §50 "nam thì đi thuận nữ đi nghịch"; ncc "男順女逆不相同"; Chương 8 "Nam khởi lưu theo chiều thuận, Nữ khởi lưu theo chiều nghịch"'},
        'chuKy': {'iztro': '12 năm (age = 12*j + i + 1)', 'coThu': 'chỉ ghi "mỗi năm một cung" / "一年一度逢"; Chương 8 ghi đủ 12 chi năm vào 12 cung ⇒ chu kỳ 12 năm'},
        'dongHan_1_6_tuoi': {'1': 'Mệnh', '2': 'Tài Bạch', '3': 'Tật Ách', '4': 'Phu Thê', '5': 'Phúc Đức', '6': 'Quan Lộc', 'nguon': 'Wikisource 安童限诀 / Toàn Tập §51 / iztro FunctionalAstrolabe.ts L113–116 (palaces [命宫,财帛,疾厄,夫妻,福德,官禄])'},
        'viDu_MinhTue_namMao': vd,
    },
    'nguon': [
        nguon('cổ thư', 'https://zh.wikisource.org/wiki/紫微斗數全書/卷二', '紫微斗數全書 卷二 — 安小限诀 / 安童限诀 (Wikisource, revid 1963110)', 'raw/tu-vi-co-thu/zi-wei-dou-shu-quan-shu-juan-2.wiki.txt', tr_ws_th + SEP + tr_ws_td),
        nguon('giáo trình', 'https://tuvisaigon.vn/hop-tinh-thap-bat-phi-tinh-sach-thien-tu-vi-dau-toan-tap-phan-1.html', 'Toàn Tập (bản dịch QNB) §50 Định Tiểu Hạn quyết, §51 Định Tiểu Nhi Đồng Hạn quyết', 'raw/tu-vi-giao-trinh/tuvisaigon.vn/hop-tinh-thap-bat-phi-tinh-sach-thien-tu-vi-dau-toan-tap-phan-1.txt', tr_tt_th + SEP + tr_tt_td),
        nguon('trang web', 'https://www.ncc.com.tw/fate/paleo/gv/gv_15.htm', 'ncc.com.tw — 紫微教學「安星訣」: 起小限訣', 'raw/tu-vi-giao-trinh/ncc.com.tw/gv-15-an-tinh-quyet.txt', tr_ncc_th),
        nguon('trang web', U_HV('chuong-8-luu-nien-tieu-han'), 'hocvienlyso.org — Chương 8: Lưu Niên Tiểu Hạn (Dương Lương, 2022-08-19; dẫn huyenhocvadoisong.com)', R_HV('chuong-8-luu-nien-tieu-han'), tr_c8_dir + SEP + tr_c8 + SEP + tr_c8_vd, 'Bảng chữ; 2 ảnh minh hoạ trong bài đã chết (cdn.shortpixel.ai).'),
        nguon('giáo trình', 'https://tuvisaigon.vn/kinh-nghiem-luan-doan-tieu-han.html', 'Minh Tuệ — Kinh nghiệm luận đoán tiểu hạn (2017-11-15): ví dụ tiểu hạn năm Mão + Lưu Thiên Mã', 'raw/tu-vi-giao-trinh/tuvisaigon.vn/kinh-nghiem-luan-doan-tieu-han.txt', tr_mt_th, 'Bài về LUẬN ĐOẠN tiểu hạn; chỉ dùng làm ví dụ kiểm tra quy tắc an.'),
        nguon('trang web', U_HV('ghi-chu-ve-phep-dinh-tieu-han-trong-tu-vi-dau-so'), 'hocvienlyso.org — Ghi chú về phép định Tiểu hạn (Vương Đình Chi/Trung Châu; dẫn phongthuythuatso.vn): ví dụ hạn 1–4 tuổi', R_HV('ghi-chu-ve-phep-dinh-tieu-han-trong-tu-vi-dau-so'), cut(HV['ghi-chu-ve-phep-dinh-tieu-han-trong-tu-vi-dau-so'], '– Một tuổi chưa vào hạn cung Dậu', '– Hạn 3 tuổi ở cung Tai ách tại Thìn'), 'Phái Trung Châu không dùng tiểu hạn; ví dụ chỉ kiểm tra đồng hạn 1–3 tuổi (Mệnh, Tài, Tật).'),
    ],
    'lechVoiIztro': f"Cung khởi theo chi năm: Wikisource {so_sanh(ws_start, iz_th)[0]}/12, Toàn Tập {so_sanh(tt_start, iz_th)[0]}/12, ncc {so_sanh(ncc_start, iz_th)[0]}/12, Chương 8 {so_sanh(c8_start, iz_th)[0]}/12 — trùng khớp hoàn toàn (4 nhóm × 3 chi). Chiều nam thuận/nữ nghịch: khớp ở cả 4 nguồn. Tuổi mụ 1 tại cung khởi: cổ thư/Toàn Tập nói rõ (\"khởi 1 tuổi\"). Chu kỳ 12 năm: chỉ Chương 8 mô tả tường minh (12 chi năm → 12 cung). Ví dụ Minh Tuệ (năm Mão): nam Dần ({vd['nam Dần']['tuoiMụ_nămMão']} tuổi), nam Hợi ({vd['nam Hợi']['tuoiMụ_nămMão']} tuổi), nữ Sửu ({vd['nữ Sửu']['tuoiMụ_nămMão']} tuổi) đều ở Tỵ — quy tắc iztro cho Tỵ ở cả 3 trường hợp (3/3). Đồng hạn 1–6 tuổi (Mệnh, Tài, Tật, Thê, Phúc, Quan) khớp iztro 6/6.",
    'ghiChu': 'Các nguồn cổ thư không mô tả tuổi mụ hay tuổi tuế; Chương 8 và ví dụ Minh Tuệ dùng tuổi mụ (năm sinh tính 1 tuổi).',
}

# =====================================================================================================
# 4. LƯU DIỆU CỦA NĂM
# -----------------------------------------------------------------------------------------------------
C39 = HV['chuong-39-nhan-dinh-anh-huong-cua-nhung-sao-luu-dong']
tr_c39_lu, r39 = table_after(C39, '(3) Lưu Lộc Tồn, Lưu Kình Dương, Lưu Đà La')
c39_lu = {}
for r in r39[1:]:
    for s in re.split(r'[,.]\s*', r[0]):
        c39_lu[vi(s)] = vi(r[1])
assert len(c39_lu) == 10, c39_lu
tr_c39_lu_txt = cut(C39, '(3) Lưu Lộc Tồn, Lưu Kình Dương, Lưu Đà La', 'Lưu Kình Dương tại cung Thìn, Lưu Đà La tại cung Dần.')
tr_c39_ma, r39m = table_after(C39, '(4) Lưu Thiên Mã')
c39_ma = {}
for r in r39m[1:]:
    for s in re.split(r'[–-]\s*', r[0]):
        c39_ma[vi(s)] = vi(r[1])
assert len(c39_ma) == 12, c39_ma
tr_c39_tt = cut(C39, 'Khi luận đoán vận hạn không những phải xem gốc đại hạn', 'Mỗi sao lưu động cũng có tính chất như mỗi sao cố định.')
tr_c39_ma_txt = cut(C39, '(4) Lưu Thiên Mã', 'thường có sự di chuyển hay thay đổi có liên quan đến cha mẹ, như đổi chỗ ở, đổi nghề nghiệp hay đi xa.')
tr_c39_tt13 = cut(C39, '(1) Lưu Thái Tuế, Lưu Tang Môn, Lưu Bạch Hổ', 'Lưu Thiên Hư tại cung Sửu.')
# Chương 4 (44) bảng Lưu Xương/Lưu Khúc + (45) Lưu Diệu
tr_c44, r44 = table_after(C4, '(44) An Lưu Văn Xương, Lưu Văn Khúc')
c4_lchang = {}; c4_lqu = {}
for r in r44[1:]:
    if len(r) == 3: c4_lchang[vi(r[0])] = vi(r[1]); c4_lqu[vi(r[0])] = vi(r[2])
assert len(c4_lchang) == 10, c4_lchang
tr_c44_verse = cut(C4, '(44) An Lưu Văn Xương, Lưu Văn Khúc', 'đây là bí truyền của phái Trung Châu Vương Đình Chi.')
tr_c45 = cut(C4, '(45) Lưu Diệu\n', 'đều an giống như phương pháp an sao ở nguyên cục.')
# Toàn Tập §53, §56 (Hồng Loan, Thiên Hỉ, Giải Thần, Thiên Đức, Nguyệt Đức), §57 (Dịch Mã, Phi liêm, Thiên Không)
tr_tt53 = cut(TT1, '53. Định Lưu niên Văn Xương tinh quyết', 'Ngoài ra cứ phỏng theo đó.')
def tt56(label):
    t = TT1; i = t.find(label + ':'); assert i >= 0, label
    j = t.find('\n', i); row = t[j:t.find('\n', j + 2) if t[j + 1:j + 2] == '\n' else len(t)]
    # dòng kế tiếp không rỗng
    lines = t[i:].split('\n')
    k = 1
    while not lines[k].strip(): k += 1
    toks = [x for x in re.split(r'[…\.]+', lines[k]) if x.strip()]
    trich = '\n'.join(lines[:k + 1])
    vals = [vi(x) for x in toks]
    return trich, dict(zip(BR, vals))
tr56_td, tt56_td = tt56('Thiên Đức chủ cát'); tr56_nd, tt56_nd = tt56('Nguyệt Đức chủ cát'); tr56_gt, tt56_gt = tt56('Giải Thần giải ách')
tr56_hl, tt56_hl = tt56('Hồng Loan chủ hỉ'); tr56_th, tt56_th = tt56('Thiên Hỉ chủ khánh')
for n, x in (('td', tt56_td), ('nd', tt56_nd), ('gt', tt56_gt), ('hl', tt56_hl), ('th', tt56_th)): assert len(x) == 12, (n, x)
def tt57(label):
    t = TT1; i = t.find(label + ':'); assert i >= 0, label
    j = t.find('\n', i); trich = t[i:j]
    return trich, t[i:j]
tr57_ma, s57ma = tt57('Dịch Mã viễn hành'); ma57 = by_group(['Dần', 'Hợi', 'Thân', 'Tỵ'])
tr57_pl, s57pl = tt57('Phi liêm hung ác'); ma57pl = by_step('Dần', 'thuận', {'Sửu': 'Mão', 'Hợi': 'Sửu'})   # "năm Tý tại Dần, năm Sửu tại Mão, lần lượt đi thuận, năm Hợi tại Sửu"
tr57_tk, s57tk = tt57('Thiên Không chủ hư hoa'); ma57tk = by_step('Sửu', 'thuận', {'Sửu': 'Dần', 'Hợi': 'Tý'})
iz_l = IZ['luuDieu']
iz_lu = iz_l['nam']['Lưu Lộc']; iz_lk = iz_l['nam']['Lưu Kình']; iz_ld = iz_l['nam']['Lưu Đà']; iz_ma = iz_l['chi']['Lưu Mã']; iz_lchang = iz_l['nam']['Lưu Xương']; iz_lqu = iz_l['nam']['Lưu Khúc']
iz_luan = iz_l['chi']['Lưu Loan']; iz_xi = iz_l['chi']['Lưu Hỷ']; iz_nj = iz_l['chi']['Niên Giải (chỉ scope yearly)']
# Wikisource ví dụ 己丑: 流祿午 流羊未 流陀巳
tr_ws_ll = cut(J2, '安流禄流羊流陀诀 论流年太岁', '小限擎羊。')
ws_ex = {'can': 'Kỷ', 'Lưu Lộc': 'Ngọ', 'Lưu Kình': 'Mùi', 'Lưu Đà': 'Tỵ'}
# ncc 流昌流曲 + 流曜
tr_ncc_lc = cut(NCC, '流昌流曲：\n', '流馬是以大限地支')
# Minh Tuệ ví dụ Lưu Thiên Mã Ất Mão → Tỵ
mucTieu['Lưu diệu của năm (流祿/流羊/流陀/流馬/流鸞/流喜/流昌/流曲…)'] = {
    'trangThai': 'có một phần',
    'iztro': {'moTa': IZ['luuDieu']['file'] + ' — getHoroscopeStar(stem, branch, scope): dùng ĐÚNG các hàm an bản mệnh với can/chi của kỳ (yearly = can chi năm lưu niên): Khôi-Việt theo can, Xương-Khúc theo can (getChangQuIndexByHeavenlyStem), Lộc-Dương-Đà-Mã theo can+chi, Loan-Hỷ theo chi; riêng scope yearly thêm Niên Giải theo chi. Tên vi-VN: Lưu Khôi, Lưu Việt, Lưu Xương, Lưu Khúc, Lưu Lộc, Lưu Dương (Kình), Lưu Đà, Lưu Mã, Lưu Loan, Lưu Hỷ, Niên Giải.',
              'trichCode': iz_l['trichCode'], 'bang': iz_l['nam'] | iz_l['chi']},
    'ma': {
        'LưuLộc_Kình_Đà_theoCanNăm': {s: {'Lưu Lộc': {'hocvienlyso_Chương39': c39_lu[s], 'iztro': iz_lu[s]}, 'Lưu Kình (Lộc+1)': {'iztro': iz_lk[s]}, 'Lưu Đà (Lộc−1)': {'iztro': iz_ld[s]}} for s in ST},
        'LưuMã_theoChiNăm': {b: {'hocvienlyso_Chương39': c39_ma[b], 'toanTap_QNB_§57_DịchMã': ma57[b], 'iztro': iz_ma[b]} for b in BR},
        'LưuXương_LưuKhúc_theoCanNăm': {s: {'hocvienlyso_Chương4_bảng': {'Lưu Xương': c4_lchang[s], 'Lưu Khúc': c4_lqu[s]}, 'iztro': {'Lưu Xương': iz_lchang[s], 'Lưu Khúc': iz_lqu[s]}} for s in ST},
        'LưuLoan_LưuHỷ_theoChiNăm': {b: {'toanTap_QNB_§56': {'Hồng Loan': tt56_hl[b], 'Thiên Hỉ': tt56_th[b]}, 'iztro': {'Lưu Loan': iz_luan[b], 'Lưu Hỷ': iz_xi[b]}} for b in BR},
        'NiênGiải_theoChiNăm': {b: {'toanTap_QNB_§56_GiảiThần': tt56_gt[b], 'iztro': iz_nj[b]} for b in BR},
        'viDu_Wikisource_KỷSửu': ws_ex | {'iztro': {'Lưu Lộc': iz_lu['Kỷ'], 'Lưu Kình': iz_lk['Kỷ'], 'Lưu Đà': iz_ld['Kỷ']}},
        'LưuPhiLiêm_§57 (tham khảo)': {b: {'toanTap_QNB_§57_PhiLiêm': ma57pl[b]} for b in BR},
    },
    'nguon': [
        nguon('trang web', U_HV('chuong-39-nhan-dinh-anh-huong-cua-nhung-sao-luu-dong'), 'hocvienlyso.org — Chương 39: Nhận Định Ảnh Hưởng Của Những Sao Lưu Động (dẫn huyenhocvadoisong.com): 2 BẢNG Lưu Lộc Tồn / Lưu Thiên Mã', R_HV('chuong-39-nhan-dinh-anh-huong-cua-nhung-sao-luu-dong'), tr_c39_tt + SEP + tr_c39_lu_txt + SEP + tr_c39_lu + SEP + tr_c39_ma_txt + SEP + tr_c39_ma + SEP + tr_c39_tt13),
        nguon('trang web', U_HV('chuong-4-an-sao-la-so-tu-vi-phan-2'), 'hocvienlyso.org — Chương 4 (44) An Lưu Văn Xương, Lưu Văn Khúc (bảng) + (45) Lưu Diệu', R_HV('chuong-4-an-sao-la-so-tu-vi-phan-2'), tr_c44_verse + SEP + tr_c44 + SEP + tr_c45),
        nguon('giáo trình', 'https://tuvisaigon.vn/hop-tinh-thap-bat-phi-tinh-sach-thien-tu-vi-dau-toan-tap-phan-1.html', 'Toàn Tập (QNB) §53 Định Lưu niên Văn Xương; §56 bảng Hồng Loan/Thiên Hỉ/Giải Thần; §57 Dịch Mã, Phi liêm, Thiên Không', 'raw/tu-vi-giao-trinh/tuvisaigon.vn/hop-tinh-thap-bat-phi-tinh-sach-thien-tu-vi-dau-toan-tap-phan-1.txt', tr_tt53 + SEP + tr56_hl + SEP + tr56_th + SEP + tr56_gt + SEP + tr57_ma + SEP + tr57_pl),
        nguon('cổ thư', 'https://zh.wikisource.org/wiki/紫微斗數全書/卷二', '紫微斗數全書 卷二 — 安流禄流羊流陀诀 论流年太岁 (chỉ 1 ví dụ 己丑)', 'raw/tu-vi-co-thu/zi-wei-dou-shu-quan-shu-juan-2.wiki.txt', tr_ws_ll),
        nguon('trang web', 'https://www.ncc.com.tw/fate/paleo/gv/gv_15.htm', 'ncc.com.tw — 安星訣: 流昌流曲訣 + ghi chú 流曜', 'raw/tu-vi-giao-trinh/ncc.com.tw/gv-15-an-tinh-quyet.txt', tr_ncc_lc),
    ],
    'lechVoiIztro': f"Lưu Lộc (10 can; bảng Chương 39 gộp Bính–Mậu, Đinh–Kỷ): {so_sanh(c39_lu, {s: iz_lu[s] for s in c39_lu})[0]}/{len(c39_lu)}; quy tắc Kình=Lộc+1, Đà=Lộc−1: Chương 39 và Wikisource ghi y hệt. Ví dụ Wikisource Kỷ Sửu: Lộc Ngọ/Kình Mùi/Đà Tỵ = iztro (3/3). Lưu Mã: Chương 39 bảng {so_sanh(c39_ma, iz_ma)[0]}/12, Toàn Tập §57 {so_sanh(ma57, iz_ma)[0]}/12. Lưu Xương/Lưu Khúc: Chương 4 bảng {so_sanh(c4_lchang, iz_lchang)[0]}/10 và {so_sanh(c4_lqu, iz_lqu)[0]}/10; Toàn Tập §53 ví dụ Giáp→Tỵ, Ất→Ngọ khớp Lưu Xương (2/2). Lưu Loan/Hỷ: Toàn Tập §56 {so_sanh(tt56_hl, iz_luan)[0]}/12, {so_sanh(tt56_th, iz_xi)[0]}/12. Niên Giải: Toàn Tập §56 {so_sanh(tt56_gt, iz_nj)[0]}/12. KHÔNG tìm được bảng riêng cho Lưu Khôi/Lưu Việt (chỉ có câu tổng quát 'an giống nguyên cục' — Chương 4 (45), ncc '流曜…和天盤一樣').",
    'ghiChu': "Truyền thống Việt (Chương 39, Minh Tuệ \"Kinh nghiệm luận đoán tiểu hạn\") dùng bộ lưu tinh: Lộc Tồn, Kình Đà, Thái Tuế, Thiên Mã, Khốc Hư, Tang Hổ, Khôi Việt (+ Lưu Tuần/Triệt) — trùng tập sao của iztro trừ iztro không có lưu Khốc/Hư/Tang/Hổ/Tuần/Triệt và có thêm Loan/Hỷ/Niên Giải. Toàn Tập §57 \"Phi liêm\" (Dần+idx) KHÁC iztro feilian bản mệnh (6/12) — không nên dùng làm nguồn an Phi Liêm bản mệnh.",
}

# =====================================================================================================
# 5. LƯU HÀ
# -----------------------------------------------------------------------------------------------------
tr_ltc, rl = table_after(LTC, 'An sao Lưu Hà\n')
ltc_a = {}; ltc_b = {}
for r in rl[1:]:
    if len(r) == 3: ltc_a[vi(r[0])] = vi(r[1]); ltc_b[vi(r[0])] = vi(r[2])
assert len(ltc_a) == 10 and len(ltc_b) == 10, (ltc_a, ltc_b)
tr_ltc_txt = cut(LTC, 'An sao Lưu Hà\n', '[/TABLE]')
tr_ltc_note = cut(LTC, 'Một chút khác biệt trong tử vi Việt', '=> can Đinh cũng đổi.')
AN = HV['cach-an-sao-lap-thanh-la-so-tu-vi-tren-giay']
tr_an_can, ra = table_after(AN, '6.')  # bảng hàng can (tìm bảng có dòng Lưu Hà)
blk = None
for m in re.finditer(r'\[TABLE\]\n(.*?)\n\[/TABLE\]', AN, re.S):
    if '| Lưu Hà |' in m.group(1): blk = m.group(0); rows_a = [[re.sub(r'\s*⏎\s*', ' ', c).strip() for c in ln.strip('|').split('|')] for ln in m.group(1).split('\n') if ln.strip().startswith('|')]
assert blk, 'không thấy bảng Lưu Hà trong cach-an-sao'
hdr = rows_a[0]; lh_row = next(r for r in rows_a if r[0] == 'Lưu Hà'); tc_row = next(r for r in rows_a if r[0] == 'T.Trù')
an_lh = {vi(h): vi(v) for h, v in zip(hdr, lh_row[1:])}; an_tc = {vi(h): vi(v) for h, v in zip(hdr, tc_row[1:])}   # hàng đầu bảng là 10 can (không có ô trống đầu)
assert len(an_lh) == 10, an_lh
tr_tt58 = cut(TT1, '* Lưu Hà sát', 'chữ “Hà” viết 霞 nghĩa là ráng trời, đám mây có màu sắc với màu đỏ là chủ đạo.')
tt58 = {'Giáp': 'Dậu', 'Ất': 'Tuất', 'Bính': 'Mùi', 'Đinh': 'Thân', 'Mậu': 'Tỵ', 'Kỷ': 'Ngọ', 'Canh': 'Thìn', 'Tân': 'Mão', 'Nhâm': 'Hợi', 'Quý': 'Dần'}
assert 'Giáp kê, Ất khuyển, Bính gia dương' in tr_tt58 and 'Nhâm trư, Quý hổ thị Lưu Hà' in tr_tt58
tr_b10_lh = cut(B10, '– An sao Lưu Hà:', 'Sinh năm Đinh Mão, an Lưu Hà ở cung Thìn.')
tr_c38 = cut(HV['chuong-38-luan-ve-sao-luu-ha-thien-tru'], 'Lưu Hà sách Tử Vi Trung Quốc không nhắc đến.', 'tuổi Giáp Lưu Hà ở Dậu, Thiên Trù ở Tỵ)')
mucTieu['Lưu Hà (流霞)'] = {
    'trangThai': 'có bảng rõ',
    'iztro': {'moTa': 'KHÔNG CÓ trong iztro 2.7.1: grep -rniE "流河|流霞|liuhe|liuxia" trên docs/tham-khao/raw/iztro/src → 0 kết quả; star.js vi-VN không có tên này.', 'bang': None},
    'ma': {s: {'MệnhLýSáchẨn (lethuc.com)': ltc_a[s], 'ToànTập_QNB_§58_quyết': tt58[s], 'TửViTânBiên (lethuc.com)': ltc_b[s], 'hocvienlyso_CáchAnSao_bảng': an_lh[s], 'Bài10_MinhTuệ (ví dụ)': ('Thìn' if s == 'Đinh' else None)} for s in ST},
    'nguon': [
        nguon('trang web', 'https://www.lethuc.com/2022/08/sao-luu-ha.html', 'Lê Thực — Sao Lưu Hà (bảng 2 cột: Mệnh Lý Sách Ẩn / Tử Vi đẩu số tân biên)', 'raw/tu-vi-giao-trinh/lethuc.com/sao-luu-ha.txt', tr_ltc_txt + SEP + tr_ltc_note),
        nguon('trang web', U_HV('cach-an-sao-lap-thanh-la-so-tu-vi-tren-giay'), 'hocvienlyso.org — Cách An Sao – Lập Thành Lá Số Tử Vi Trên Giấy: bảng "Những sao an theo hàng Can" (dòng Lưu Hà)', R_HV('cach-an-sao-lap-thanh-la-so-tu-vi-tren-giay'), blk),
        nguon('giáo trình', 'https://tuvisaigon.vn/hop-tinh-thap-bat-phi-tinh-sach-thien-tu-vi-dau-toan-tap-phan-1.html', 'Toàn Tập (QNB) §58 — * Lưu Hà sát (quyết + chú giải chữ 流霞)', 'raw/tu-vi-giao-trinh/tuvisaigon.vn/hop-tinh-thap-bat-phi-tinh-sach-thien-tu-vi-dau-toan-tap-phan-1.txt', tr_tt58),
        nguon('giáo trình', 'https://tuvisaigon.vn/tu-hoc-tu-vi-dau-bai-10-cac-sao-hang-can.html', 'Minh Tuệ — Bài 10: An các sao hàng can (mục Lưu Hà; bảng chỉ còn trong ảnh đã chết)', 'raw/tu-vi-giao-trinh/tuvisaigon.vn/tu-hoc-tu-vi-dau-bai-10-cac-sao-hang-can.txt', tr_b10_lh),
        nguon('trang web', U_HV('chuong-38-luan-ve-sao-luu-ha-thien-tru'), 'hocvienlyso.org — Chương 38: Luận Về Sao Lưu Hà – Thiên Trù (Dương Lương; dẫn blog Trần Nhật Thành)', R_HV('chuong-38-luan-ve-sao-luu-ha-thien-tru'), tr_c38),
    ],
    'lechVoiIztro': 'iztro không có sao này (không có gì để so). GIỮA CÁC NGUỒN: 2 biến thể. Biến thể A (Toàn Tập §58 "Giáp kê, Ất khuyển, Bính gia dương, Đinh thị hầu hương, Mậu thị xà, Kỷ mã, Canh long, Tân trục thỏ, Nhâm trư, Quý hổ") = cột "Mệnh Lý Sách Ẩn" của lethuc.com: ' + f"{so_sanh(tt58, ltc_a)[0]}/10" + ' (Đinh→Thân, Canh→Thìn). Biến thể B (cột "Tử Vi đẩu số tân biên" lethuc.com) = bảng hocvienlyso "Cách An Sao": ' + f"{so_sanh(ltc_b, an_lh)[0]}/10" + ' (Đinh→Thìn, Canh→Thân); ví dụ Bài 10 "Sinh năm Đinh Mão, an Lưu Hà ở cung Thìn" khớp biến thể B. 8 can còn lại giống nhau ở mọi nguồn; ví dụ Chương 38 Giáp→Dậu khớp cả hai.',
    'ghiChu': 'Brief ghi 流河; Toàn Tập §58 và lethuc.com xác nhận chữ đúng là 流霞 (Hà = ráng trời). Lưu Hà là sao an theo CAN NĂM SINH (bản mệnh), không phải lưu diệu. Engine chưa có sao này.',
}

# =====================================================================================================
# 6. LƯU NIÊN VĂN TINH
# -----------------------------------------------------------------------------------------------------
tr_b10_vt = cut(B10, '– An sao Lưu niên Văn Tinh:', 'Cách an Lưu niên Văn tinh trong tử vi')
tr_b10_tc = cut(B10, '– An sao Thiên Trù:', 'Sinh năm Kỷ Hợi, an Thiên Trù ở cung Thân')
mucTieu['Lưu niên Văn Tinh'] = {
    'trangThai': 'không tìm thấy',
    'iztro': {'moTa': 'KHÔNG tìm thấy tên này trong iztro 2.7.1 (grep -rniE "wenxin|文星|wenxing" → 0). iztro chỉ có 流昌 (Lưu Xương) và 流曲 (Lưu Khúc) qua getChangQuIndexByHeavenlyStem (xem mục Lưu diệu).', 'bang': None},
    'ma': None,
    'nguon': [
        nguon('giáo trình', 'https://tuvisaigon.vn/tu-hoc-tu-vi-dau-bai-10-cac-sao-hang-can.html', 'Minh Tuệ — Bài 10: mục "An sao Lưu niên Văn Tinh" (bảng nằm trong ảnh http://hocvienlyso.org/wp-content/uploads/2017/10/an-luu-nien-van-tinh.png — ảnh ĐÃ CHẾT, Wayback không có)', 'raw/tu-vi-giao-trinh/tuvisaigon.vn/tu-hoc-tu-vi-dau-bai-10-cac-sao-hang-can.txt', tr_b10_vt, 'Chỉ có tên sao + cách an "theo hàng Can của năm sinh"; không có ví dụ, không có ô nào.'),
        nguon('giáo trình', 'https://tuvisaigon.vn/hop-tinh-thap-bat-phi-tinh-sach-thien-tu-vi-dau-toan-tap-phan-1.html', 'Toàn Tập (QNB) §53 Định Lưu niên Văn Xương tinh quyết (quyết an Lưu Văn XƯƠNG theo can LƯU NIÊN) — ứng viên gần nhất, CHƯA xác định là cùng một sao', 'raw/tu-vi-giao-trinh/tuvisaigon.vn/hop-tinh-thap-bat-phi-tinh-sach-thien-tu-vi-dau-toan-tap-phan-1.txt', tr_tt53),
    ],
    'lechVoiIztro': 'Không có bảng để so. Khác biệt cẩn lưu ý: Bài 10 an "Lưu niên Văn Tinh" theo hàng Can của NĂM SINH (bản mệnh), còn §53 an Lưu Văn Xương theo can của LƯU NIÊN (đã khớp iztro ở mục Lưu diệu).',
    'ghiChu': 'Không điền bảng. Cần bảng gốc (ảnh hoặc sách "Tử vi diễn nghĩa"/"Tử Vi Đẩu Số Tân Biên") để xác nhận.',
}

# =====================================================================================================
# 7. CÁC MỤC khoQuyet: null
# -----------------------------------------------------------------------------------------------------
# ---- Phi Liêm
tr_ncc_fl = cut(NCC, '安蜚廉\n', '酉戍亥年在亥子丑')
ncc_fl = {}
for m in re.finditer(r'([子丑寅卯辰巳午未申酉戌亥]{3})年在([子丑寅卯辰巳午未申酉戌亥]{3})', HB(tr_ncc_fl)):
    for y, p in zip(m.group(1), m.group(2)): ncc_fl[BR_HAN[y]] = BR_HAN[p]
assert len(ncc_fl) == 12, ncc_fl
tr_fst_fl = cut(FST, '安蜚廉\n', '午未申年在寅卯辰，酉戍亥年在亥子醜。')
fst_fl = {}
for m in re.finditer(r'([子丑寅卯辰巳午未申酉戌亥]{3})年在([子丑寅卯辰巳午未申酉戌亥]{3})', HB(tr_fst_fl)):
    for y, p in zip(m.group(1), m.group(2)): fst_fl[BR_HAN[y]] = BR_HAN[p]
assert len(fst_fl) == 12, fst_fl
tr_c4_fl = cut(C4, 'An sao Phi Liêm, năm Tí khởi từ cung Thân', 'cuối cùng an ở phương bắc ( Hợi Tí Sửu ).')
c4_fl = {}
groups = re.findall(r'\(\s*([^)]+?)\s*\)', tr_c4_fl)
assert len(groups) == 4, groups
for y, p in zip(BR, [vi(x) for g in groups for x in g.split()]): c4_fl[y] = p
assert len(c4_fl) == 12, c4_fl
tr_c4_fl_verse = cut(C4, '(26) An Phi Liêm, Phá Toái', 'Sáu sao đều khởi theo chi của năm sinh.')
iz_fl = IZ['khoQuyetNull']['Phi Liêm']
# ---- Thiên Đức / Nguyệt Đức / Niên Giải
tr_ws_tdn = cut(J2, '安天德月德解神诀\n', '解神从戌上起子，逆数至当生年太岁上是也。')
ws_td = {BR[i]: BR[(BR.index('Dậu') + i) % 12] for i in range(12)}; ws_nd = {BR[i]: BR[(BR.index('Tý') + i) % 12] for i in range(12)}; ws_nj = {BR[i]: BR[(BR.index('Tuất') - i) % 12] for i in range(12)}
assert '天德星从酉上起子，顺数' in tr_ws_tdn and '月德星从子上起子，顺数' in tr_ws_tdn and '解神从戌上起子，逆数' in tr_ws_tdn
tr_c4_tdn = cut(C4, '(27) An Thiên Đức, Niên Giải Thần', 'Đếm đến năm sinh có thể giải hung.')
iz_td = IZ['khoQuyetNull']['Thiên Đức']; iz_nd = IZ['khoQuyetNull']['Nguyệt Đức']; iz_nj2 = IZ['khoQuyetNull']['Niên Giải']
# hocvienlyso "Cách An Sao" bảng hàng chi
blk_chi = None
for m in re.finditer(r'\[TABLE\]\n(.*?)\n\[/TABLE\]', AN, re.S):
    if '| Thiên Đức |' in m.group(1) and '| Nguyệt Đức |' in m.group(1):
        blk_chi = m.group(0); rows_c = [[re.sub(r'\s*⏎\s*', ' ', c).strip() for c in ln.strip('|').split('|')] for ln in m.group(1).split('\n') if ln.strip().startswith('|')]
hdrc = [vi(x) for x in rows_c[0]]
def row_c(name): return {hdrc[i]: vi(r[i + 1]) for i in range(12) for r in [next(x for x in rows_c if x[0] == name)]}   # hàng đầu = 12 chi, không có ô trống đầu
an_td = row_c('Thiên Đức'); an_nd = row_c('Nguyệt Đức'); an_nj = row_c('Giải Thần')
# ---- Thiên Vu / Thiên Nguyệt / Âm Sát
tr_ncc_tw = cut(NCC, '安天巫\n', '四八十二在亥.')
ncc_tw = {}
for item in HB(tr_ncc_tw).split(', '):
    mm = re.search(r'([正一二三四五六七八九十]+)(?:月在|在)([子丑寅卯辰巳午未申酉戌亥])', item)
    if not mm: continue
    for tok in re.findall(r'十一|十二|十|[正二三四五六七八九]', mm.group(1)):
        ncc_tw[str(NUM_HAN[tok])] = BR_HAN[mm.group(2)]
assert len(ncc_tw) == 12, ncc_tw
tr_ncc_ty = cut(NCC, '安天月 (生月)\n', '十馬冬犬臘寅中」')
ncc_ty = {}
for m in re.finditer(r'([一二三四五六七八九十冬臘]+)在?(?:([犬蛇龍虎羊兔豬馬])|([子丑寅卯辰巳午未申酉戌亥]))', tr_ncc_ty):   # câu cuối "臘寅中": tháng 12 tại chi Dần
    ncc_ty[str(NUM_HAN[m.group(1)])] = ANIMAL_HAN[m.group(2)] if m.group(2) else BR_HAN[m.group(3)]
assert len(ncc_ty) == 12, ncc_ty
tr_ncc_as = cut(NCC, '安陰煞\n', '六十二在辰')
ncc_as = {}
for mm in re.finditer(r'([正一二三四五六七八九十]+)(?:月在|在)([子丑寅卯辰巳午未申酉戌亥])', HB(tr_ncc_as)):
    for tok in re.findall(r'十一|十二|十|[正一二三四五六七八九]', mm.group(1)):
        ncc_as[str(NUM_HAN[tok])] = BR_HAN[mm.group(2)]
assert len(ncc_as) == 12, ncc_as
tr_fst_tw = cut(FST, '安天巫\n', '六十二在辰。')
tr_c4_ty = cut(C4, '(33) An Thiên Nguyệt', 'Mười ngựa, đông chỗ hạp ở Dần.')
c4_ty = {}
# parse verse SV: "Nhất khuyển nhị xà tam tại long" v.v.
verse = cut(tr_c4_ty, 'Nhất khuyển nhị xà tam tại long;', 'Thập mã đông khuyển lạp Dần trung.')
for tok in re.findall(r'(nhất|nhị|tam|tứ|ngũ|lục|thất|bát|cửu|thập)\s+(?:tại\s+)?(khuyển|xà|long|hổ|dương|thố|trư|mã)', verse.lower()):
    c4_ty[str(NUM_SV[tok[0]])] = ANIMAL_SV[tok[1]]
assert 'đông khuyển lạp Dần' in verse
c4_ty['11'] = 'Tuất'; c4_ty['12'] = 'Dần'   # "đông khuyển lạp Dần"
assert len(c4_ty) == 12, c4_ty
tr_c4_as = cut(C4, '(34) An Âm Sát', 'cứ như vậy đi nghịch tuần tự bày bố đủ 12 tháng.')
c4_as = {}
seq = re.search(r'Nguyên Văn:\n\n(\S+) (\S+) (\S+), (\S+) (\S+) (\S+),', tr_c4_as).groups()
for i, p in enumerate(seq): c4_as[str(i + 1)] = vi(p); c4_as[str(i + 7)] = vi(p)
assert len(c4_as) == 12, c4_as
tr_c4_tw = cut(C4, '(32) An Nguyệt Giải, Thiên Vu', 'chia ra an Thiên Vu của 12 tháng.')
iz_tw = IZ['khoQuyetNull']['Thiên Vu']; iz_ty = IZ['khoQuyetNull']['Thiên Nguyệt']; iz_as = IZ['khoQuyetNull']['Âm Sát']
MONTHS = [str(i) for i in range(1, 13)]
mucTieu['7a. Phi Liêm (蜚廉, theo chi năm)'] = {
    'trangThai': 'có bảng rõ',
    'iztro': {'moTa': IZ['khoQuyetNull']['file'] + ' — feilianIndex = mảng 12 phần tử theo chi năm (Tý→Thân…)', 'trichCode': IZ['khoQuyetNull']['trichCode']['feilian'], 'bang': iz_fl},
    'ma': {b: {'ncc': ncc_fl[b], 'fushantang': fst_fl[b], 'hocvienlyso_Chương4': c4_fl[b], 'toanTap_QNB_§57_PhiLiêm (lưu niên, tham khảo)': ma57pl[b], 'iztro': iz_fl[b]} for b in BR},
    'nguon': [
        nguon('trang web', 'https://www.ncc.com.tw/fate/paleo/gv/gv_15.htm', 'ncc.com.tw — 安星訣: 安蜚廉', 'raw/tu-vi-giao-trinh/ncc.com.tw/gv-15-an-tinh-quyet.txt', tr_ncc_fl),
        nguon('trang web', 'http://www.fushantang.com/1012/1012c/j3084.html', '福山堂 — 紫微鬥數教學園地 起例歌訣總括（節錄）: 安蜚廉', 'raw/tu-vi-giao-trinh/fushantang.com/1012c-j3084-an-tinh-quyet.txt', tr_fst_fl),
        nguon('trang web', U_HV('chuong-4-an-sao-la-so-tu-vi-phan-2'), 'hocvienlyso.org — Chương 4 (26) An Phi Liêm… (quyết + dịch nghĩa)', R_HV('chuong-4-an-sao-la-so-tu-vi-phan-2'), tr_c4_fl_verse + SEP + tr_c4_fl),
        nguon('giáo trình', 'https://tuvisaigon.vn/hop-tinh-thap-bat-phi-tinh-sach-thien-tu-vi-dau-toan-tap-phan-1.html', 'Toàn Tập (QNB) §57 — "Phi liêm hung ác" (danh mục lưu niên Thái Tuế)', 'raw/tu-vi-giao-trinh/tuvisaigon.vn/hop-tinh-thap-bat-phi-tinh-sach-thien-tu-vi-dau-toan-tap-phan-1.txt', tr57_pl, 'LỆCH: an Dần+idx (Tý→Dần), chỉ trùng iztro ở 6/12 chi.'),
    ],
    'lechVoiIztro': f"ncc {so_sanh(ncc_fl, iz_fl)[0]}/12, fushantang {so_sanh(fst_fl, iz_fl)[0]}/12, hocvienlyso Chương 4 {so_sanh(c4_fl, iz_fl)[0]}/12 (khớp hoàn toàn: Tý→Thân, Sửu→Dậu, Dần→Tuất, Mão→Tỵ, Thìn→Ngọ, Tỵ→Mùi, Ngọ→Dần, Mùi→Mão, Thân→Thìn, Dậu→Hợi, Tuất→Tý, Hợi→Sửu). Toàn Tập §57 'Phi liêm' {so_sanh(ma57pl, iz_fl)[0]}/12 — đây là dòng trong bảng lưu niên thần sát, khác cách an iztro.",
    'ghiChu': 'Cổ thư Wikisource 全書 chỉ có 蜚廉 trong vòng Bác Sĩ (博士十二神), không có sao 蜚廉 theo chi năm; không tìm thấy trong Wikisource.',
}
mucTieu['7b. Thiên Đức / Nguyệt Đức / Niên Giải (theo chi năm)'] = {
    'trangThai': 'có bảng rõ',
    'iztro': {'moTa': IZ['khoQuyetNull']['file'] + ' — tiandeIndex = Dậu + chỉ số chi năm; yuedeIndex = Tỵ + chỉ số chi năm; Niên Giải (getNianjieIndex) = mảng theo chi năm', 'trichCode': IZ['khoQuyetNull']['trichCode']['tiande_yuede'] + '\n\n' + IZ['khoQuyetNull']['trichCode']['nianjie'], 'bang': {'Thiên Đức': iz_td, 'Nguyệt Đức': iz_nd, 'Niên Giải': iz_nj2}},
    'ma': {b: {'Thiên Đức': {'coThu_Wikisource': ws_td[b], 'toanTap_QNB_§56': tt56_td[b], 'hocvienlyso_CáchAnSao': an_td[b], 'iztro': iz_td[b]},
               'Nguyệt Đức': {'coThu_Wikisource': ws_nd[b], 'toanTap_QNB_§56': tt56_nd[b], 'hocvienlyso_CáchAnSao': an_nd[b], 'hocvienlyso_Chương4 (Dậu→khởi Tỵ)': ('Tỵ' if b == 'Tý' else None), 'iztro': iz_nd[b]},
               'Niên Giải (Giải Thần)': {'coThu_Wikisource': ws_nj[b], 'toanTap_QNB_§56_GiảiThần': tt56_gt[b], 'hocvienlyso_CáchAnSao_GiảiThần': an_nj[b], 'iztro': iz_nj2[b]}} for b in BR},
    'nguon': [
        nguon('cổ thư', 'https://zh.wikisource.org/wiki/紫微斗數全書/卷二', '紫微斗數全書 卷二 — 安天德月德解神诀', 'raw/tu-vi-co-thu/zi-wei-dou-shu-quan-shu-juan-2.wiki.txt', tr_ws_tdn, 'LỆCH: 月德 "从子上起子" (Tý→Tý) khác iztro/Toàn Tập (Tý→Tỵ).'),
        nguon('giáo trình', 'https://tuvisaigon.vn/hop-tinh-thap-bat-phi-tinh-sach-thien-tu-vi-dau-toan-tap-phan-1.html', 'Toàn Tập (QNB) §56 Định lưu niên thái tuế sở trị cát tinh định cục — bảng 12 chi', 'raw/tu-vi-giao-trinh/tuvisaigon.vn/hop-tinh-thap-bat-phi-tinh-sach-thien-tu-vi-dau-toan-tap-phan-1.txt', tr56_td + SEP + tr56_nd + SEP + tr56_gt),
        nguon('trang web', U_HV('cach-an-sao-lap-thanh-la-so-tu-vi-tren-giay'), 'hocvienlyso.org — Cách An Sao: bảng "Những sao an theo hàng Chi năm sinh" (dòng Thiên Đức, Nguyệt Đức, Giải Thần)', R_HV('cach-an-sao-lap-thanh-la-so-tu-vi-tren-giay'), blk_chi),
        nguon('trang web', U_HV('chuong-4-an-sao-la-so-tu-vi-phan-2'), 'hocvienlyso.org — Chương 4 (27) An Thiên Đức, Niên Giải Thần + (26) "Nguyệt Đức khởi ở Tỵ"', R_HV('chuong-4-an-sao-la-so-tu-vi-phan-2'), tr_c4_tdn + SEP + cut(C4, 'An Long Đức, khởi từ năm Tí cung Mùi', 'theo chiều thuận mà an 12 chi của năm sinh.')),
    ],
    'lechVoiIztro': f"Thiên Đức: Wikisource {so_sanh(ws_td, iz_td)[0]}/12, Toàn Tập {so_sanh(tt56_td, iz_td)[0]}/12, hocvienlyso bảng {so_sanh(an_td, iz_td)[0]}/12, Chương 4 'khởi Dậu thuận' — khớp hết. Nguyệt Đức: Toàn Tập {so_sanh(tt56_nd, iz_nd)[0]}/12, hocvienlyso bảng {so_sanh(an_nd, iz_nd)[0]}/12, Chương 4 'khởi Tỵ' — khớp; nhưng cổ thư Wikisource 全書 '月德星从子上起子' chỉ khớp {so_sanh(ws_nd, iz_nd)[0]}/12 (lệch 5 cung: Tý→Tý thay vì Tỵ). Niên Giải: Wikisource {so_sanh(ws_nj, iz_nj2)[0]}/12, Toàn Tập {so_sanh(tt56_gt, iz_nj2)[0]}/12, hocvienlyso {so_sanh(an_nj, iz_nj2)[0]}/12 — khớp hết.",
    'ghiChu': 'Điểm lệch duy nhất giữa các nguồn là NGUYỆT ĐỨC: cổ thư Toàn Thư (Wikisource) khởi từ Tý, còn Toàn Tập QNB / Chương 4 / bảng hocvienlyso / iztro khởi từ Tỵ. Engine đang dùng Tỵ (= iztro).',
}
mucTieu['7c. Thiên Vu / Thiên Nguyệt / Âm Sát (theo tháng)'] = {
    'trangThai': 'có bảng rõ',
    'iztro': {'moTa': IZ['khoQuyetNull']['file'] + ' — getMonthlyStarIndex: tianwu = [Tỵ,Thân,Dần,Hợi][tháng % 4]; tianyue = mảng 12; yinsha = [Dần,Tý,Tuất,Thân,Ngọ,Thìn][tháng % 6] (tháng 0-based)', 'trichCode': IZ['khoQuyetNull']['trichCode']['monthly'], 'bang': {'Thiên Vu': iz_tw, 'Thiên Nguyệt': iz_ty, 'Âm Sát': iz_as}},
    'ma': {m: {'Thiên Vu': {'ncc': ncc_tw[m], 'hocvienlyso_Chương4 (diễn nghĩa mơ hồ, không parse)': None, 'iztro': iz_tw[m]},
               'Thiên Nguyệt': {'ncc': ncc_ty[m], 'hocvienlyso_Chương4': c4_ty[m], 'iztro': iz_ty[m]},
               'Âm Sát': {'ncc': ncc_as[m], 'hocvienlyso_Chương4': c4_as[m], 'iztro': iz_as[m]}} for m in MONTHS},
    'nguon': [
        nguon('trang web', 'https://www.ncc.com.tw/fate/paleo/gv/gv_15.htm', 'ncc.com.tw — 安星訣: 安天巫 / 安天月 / 安陰煞', 'raw/tu-vi-giao-trinh/ncc.com.tw/gv-15-an-tinh-quyet.txt', tr_ncc_tw + SEP + tr_ncc_ty + SEP + tr_ncc_as),
        nguon('trang web', 'http://www.fushantang.com/1012/1012c/j3084.html', '福山堂 — 起例歌訣總括: 安天巫 / 安天月 / 安陰煞', 'raw/tu-vi-giao-trinh/fushantang.com/1012c-j3084-an-tinh-quyet.txt', cut(FST, '安天巫\n', '四八十二在亥。') + SEP + cut(FST, '安天月（生月）\n', '十馬冬犬臘寅中。') + SEP + cut(FST, '安陰煞\n', '六十二在辰。')),
        nguon('trang web', U_HV('chuong-4-an-sao-la-so-tu-vi-phan-2'), 'hocvienlyso.org — Chương 4 (32) An Nguyệt Giải, Thiên Vu; (33) An Thiên Nguyệt; (34) An Âm Sát (quyết + dịch nghĩa tiếng Việt)', R_HV('chuong-4-an-sao-la-so-tu-vi-phan-2'), tr_c4_tw + SEP + tr_c4_ty + SEP + tr_c4_as),
        nguon('trang web', 'https://tuvisaigon.vn/sao-am-sat-trong-tu-vi.html', 'Minh Tuệ — Sao Âm sát trong Tử vi (trích "Tử vi diễn giải"): chỉ tính chất, KHÔNG có cách an', 'raw/tu-vi-giao-trinh/tuvisaigon.vn/sao-am-sat-trong-tu-vi.txt', cut(read('raw/tu-vi-giao-trinh/tuvisaigon.vn/sao-am-sat-trong-tu-vi.txt'), 'Sao Âm sát được dùng trong nhiều môn thuật số.', 'cách áp dụng cũng không thống nhất với nhau.')),
    ],
    'lechVoiIztro': f"Thiên Vu: ncc {so_sanh(ncc_tw, iz_tw)[0]}/12 (tháng 1 Tỵ, 2 Thân, 3 Dần, 4 Hợi, lặp mỗi 4 tháng). Thiên Nguyệt: ncc {so_sanh(ncc_ty, iz_ty)[0]}/12, hocvienlyso Chương 4 {so_sanh(c4_ty, iz_ty)[0]}/12. Âm Sát: ncc {so_sanh(ncc_as, iz_as)[0]}/12, hocvienlyso Chương 4 {so_sanh(c4_as, iz_as)[0]}/12. Chương 4 (32) diễn nghĩa Thiên Vu viết 'khởi từ cung Tị, theo thứ tự bốn cung Dần Thân Tị Hợi' — diễn nghĩa mơ hồ; KHÔNG dùng để so; bảng theo ncc/fushantang (正五九月在巳…).",
    'ghiChu': 'Cả 3 sao KHÔNG có trong cổ thư Wikisource 全書 (grep 天巫/天月/陰煞 → 0 trong 3 quyển) — chỉ có ở các trang thu thập khẩu quyết (ncc, fushantang) và bản dịch Việt (Chương 4). Các câu khẩu quyết trùng khớp với comment trong mã iztro (location.ts L796–806).',
}
# ---- Tướng Tinh ring
tr_ncc_jq = cut(NCC, '安流年將前諸星 (按流年地支起將星)', '月煞亡神次第行')
JQ_ORDER_HAN = ['將星', '攀鞍', '歲驛', '息神', '華蓋', '劫煞', '災煞', '天煞', '指背', '咸池', '月煞', '亡神']
JQ = [STAR_HAN[x] for x in JQ_ORDER_HAN]
ncc_start = {}
for line in [l for l in tr_ncc_jq.split('\n')[1:] if l.strip()]:
  for line in line.split(', '):
    g = re.search(r'(寅午戍|申子辰|巳酉丑|亥卯未)', line)
    if g:
        rest = line.replace(g.group(1), '')
        b = next(c for c in rest if c in '子丑寅卯辰巳午未申酉戌亥')
        for y in g.group(1).replace('戍', '戌'): ncc_start[BR_HAN[y]] = BR_HAN[b]
assert len(ncc_start) == 12, ncc_start
order_txt = tr_ncc_jq.replace(' ', '')
assert all(x in order_txt for x in ['攀鞍歲驛並息神', '華蓋劫煞災煞輕', '天煞指背咸池續', '月煞亡神次第行'])
def ring_from(start, order):
    out = {}
    for yb, s in start.items():
        i = BR.index(s)
        for k, name in enumerate(order): out[(yb, name)] = BR[(i + k) % 12]
    return out
ncc_ring = ring_from(ncc_start, JQ)
iz_ring_flat = {(yb, s): IZ['tuongTinhVong']['bang'][yb][s] for yb in BR for s in JQ}
# 108s.tw
tr_108 = cut(S101, '★「生年」安將前十二星，先依據生年地支起將星，對照表如下：', '將星>攀鞍>歲驛>息神>華蓋>劫煞>災煞>天煞>指背>咸池>月煞>亡神。')
s101_start = {}
for m in re.finditer(r'生年地支為(寅、午、戌|申、子、辰|巳、酉、丑|亥、卯、未)，將星定位在([子丑寅卯辰巳午未申酉戌亥])位', tr_108):
    for y in m.group(1).split('、'): s101_start[BR_HAN[y]] = BR_HAN[m.group(2)]
assert len(s101_start) == 12, s101_start
s101_order = [STAR_HAN[x] for x in re.search(r'將星>攀鞍>歲驛>息神>華蓋>劫煞>災煞>天煞>指背>咸池>月煞>亡神', tr_108).group(0).split('>')]
assert s101_order == JQ, s101_order
s101_ring = ring_from(s101_start, s101_order)
# hokming: chỉ thứ tự tên
tr_hok = line_of(HOK, r'流年將前諸星︰將星、攀鞍、歲驛、息神、華蓋、劫煞、災煞、天煞、指背、咸池、月煞、亡神。')
hok_order = [STAR_HAN[x] for x in re.search(r'將星、攀鞍、歲驛、息神、華蓋、劫煞、災煞、天煞、指背、咸池、月煞、亡神', tr_hok).group(0).split('、')]
assert hok_order == JQ
# hocvienlyso Chương 4 (42)
tr_c4_jq = cut(C4, '(42) An Tướng Tiền Chư Tinh', 'Chỉ Bối, Hàm Trì, Nguyệt Sát, Vong Thần.')
c4_order_src = ['Tướng Tinh', 'Phan An', 'Tuế Dịch', 'Tức Thần', 'Hoa Cái', 'Kiếp Sát', 'Tai Sát', 'Thiên Sát', 'Chỉ Bối', 'Hàm Trì', 'Nguyệt Sát', 'Vong Thần']   # tên như trong nguồn
assert all(x in tr_c4_jq for x in c4_order_src), [x for x in c4_order_src if x not in tr_c4_jq]
c4_order = ['Tướng Tinh', 'Bàn An', 'Tuế Dịch', 'Tức Thần', 'Hoa Cái (vòng Tướng Tinh)', 'Kiếp Sát (vòng Tướng Tinh)', 'Tai Sát', 'Thiên Sát', 'Chỉ Bối', 'Hàm Trì (vòng Tướng Tinh)', 'Nguyệt Sát', 'Vong Thần']   # tên engine
# Toàn Tập §54, §57, §58
tr_tt54 = cut(TT1, '54. Định Lưu Sát quyết', 'vòng Tướng Tinh an theo Tam Hợp Cục.')
tt54 = {'Dần Ngọ Tuất': ['Hợi', 'Tý', 'Sửu'], 'Hợi Mão Mùi': ['Thân', 'Dậu', 'Tuất'], 'Thân Tý Thìn': ['Tỵ', 'Ngọ', 'Mùi'], 'Tỵ Dậu Sửu': ['Dần', 'Mão', 'Thìn']}
for g in re.finditer(r'(Dần Ngọ Tuất|Hợi Mão Mùi|Thân Tý Thìn|Tị Dậu Sửu), ?sát tại \w+ phương (\w+) (\w+) (\w+)', tr_tt54):
    assert tt54[g.group(1).replace('Tị', 'Tỵ')] == [vi(g.group(2)), vi(g.group(3)), vi(g.group(4))], g.groups()
tt54_ring = {}
for grp, poss in tt54.items():
    for y in grp.split():
        for name, p in zip(['Kiếp Sát (vòng Tướng Tinh)', 'Tai Sát', 'Thiên Sát'], poss): tt54_ring[(vi(y), name)] = p
def tt57q(label):
    t, s = tt57(label); m = re.search(r'“([^”]+)”', s); toks = re.split(r'\s*[–-]\s*|\s+', m.group(1)); toks = [vi(x) for x in toks if x]
    assert len(toks) == 4, (label, toks)
    return t, by_group(toks)
tr57_ks, tt57_ks = tt57q('Kiếp Sát chủ cướp đường'); tr57_ts, tt57_ts = tt57q('Thiên Sát chủ hung ách'); tr57_ds, tt57_ds = tt57q('Địa Sát chủ hung ách')
tr57_ns, tt57_ns = tt57q('Nguyệt Sát tai nạn một tháng'); tr57_vt, tt57_vt = tt57q('Vong Thần tử vong'); tr57_tq, tt57_tq = tt57q('Tướng Tinh binh nghiệp chính trị')
tr57_pa, tt57_pa = tt57q('Phan An tùy theo xa giá'); tr57_hc, tt57_hc = tt57q('Hoa Cái cao ngạo')
tr_tt58_cb = cut(TT1, '* Chỉ Bối sát', 'Tị Dậu Sửu nhân hựu kiến Tị.')
tt58_cb = {}
for ln in tr_tt58_cb.split('\n'):
    mm = re.match(r'^(Thân Tý Thìn|Hợi Mão Mùi|Dần Ngọ Tuất|Tị Dậu Sửu)\s+\S', ln.strip())
    if mm:
        toks = ln.strip().split()
        if toks[-1].rstrip('.,') in ('thị', 'vị'): toks = toks[:-1]   # "…kiến Thân thị," → vị trí là token đứng trước
        pos = vi(toks[-1])
        for y in mm.group(1).split(): tt58_cb[vi(y)] = pos
assert len(tt58_cb) == 12, tt58_cb
iz_ks = {b: iz_ring_flat[(b, 'Kiếp Sát (vòng Tướng Tinh)')] for b in BR}; iz_ts = {b: iz_ring_flat[(b, 'Thiên Sát')] for b in BR}; iz_ts2 = {b: iz_ring_flat[(b, 'Tai Sát')] for b in BR}
iz_ns = {b: iz_ring_flat[(b, 'Nguyệt Sát')] for b in BR}; iz_ht = {b: iz_ring_flat[(b, 'Hàm Trì (vòng Tướng Tinh)')] for b in BR}; iz_vt = {b: iz_ring_flat[(b, 'Vong Thần')] for b in BR}
iz_tq = {b: iz_ring_flat[(b, 'Tướng Tinh')] for b in BR}; iz_pa = {b: iz_ring_flat[(b, 'Bàn An')] for b in BR}; iz_hc = {b: iz_ring_flat[(b, 'Hoa Cái (vòng Tướng Tinh)')] for b in BR}; iz_cb = {b: iz_ring_flat[(b, 'Chỉ Bối')] for b in BR}
mucTieu['7d. Vòng Tướng Tinh (將前十二星, 12 sao)'] = {
    'trangThai': 'có bảng rõ',
    'iztro': {'moTa': IZ['tuongTinhVong']['file'] + ' — getJiangqian12StartIndex: chi năm theo nhóm tam hợp → cung Tướng Tinh; getYearly12: 12 sao đi thuận từ Tướng Tinh theo thứ tự jq12shen', 'trichCode': IZ['tuongTinhVong']['trichCode'], 'bang': {'thuTu': IZ['tuongTinhVong']['thuTu'], 'khoiTheoChiNam': IZ['tuongTinhVong']['khoiTheoChiNăm'], 'viTri12x12': IZ['tuongTinhVong']['bang']}},
    'ma': {
        'thuTuThuan': {'ncc': JQ, '108s.tw': s101_order, 'hokming': hok_order, 'hocvienlyso_Chương4': c4_order, 'iztro': IZ['tuongTinhVong']['thuTu']},
        'TướngTinh_khoiTheoChiNam': {b: {'ncc': ncc_start[b], '108s.tw': s101_start[b], 'iztro': IZ['tuongTinhVong']['khoiTheoChiNăm'][b]} for b in BR},
        'viTri12x12_nguonTrungQuoc (ncc = 108s.tw = iztro)': IZ['tuongTinhVong']['bang'],
        'ToanTap_QNB_cacSaoTrungKiem': {b: {'§54 Kiếp Sát': tt54_ring.get((b, 'Kiếp Sát (vòng Tướng Tinh)')), '§54 Tai Sát': tt54_ring.get((b, 'Tai Sát')), '§54 Thiên Sát': tt54_ring.get((b, 'Thiên Sát')),
                                           '§57 Kiếp Sát': tt57_ks[b], '§57 Thiên Sát': tt57_ts[b], '§57 Địa Sát': tt57_ds[b], '§57 Nguyệt Sát': tt57_ns[b], '§57 Vong Thần': tt57_vt[b], '§57 Tướng Tinh': tt57_tq[b], '§57 Phan An': tt57_pa[b], '§57 Hoa Cái': tt57_hc[b], '§58 Chỉ Bối': tt58_cb[b],
                                           'iztro Kiếp Sát': iz_ks[b], 'iztro Tai Sát': iz_ts2[b], 'iztro Thiên Sát': iz_ts[b], 'iztro Chỉ Bối': iz_cb[b], 'iztro Hàm Trì': iz_ht[b], 'iztro Nguyệt Sát': iz_ns[b], 'iztro Vong Thần': iz_vt[b], 'iztro Tướng Tinh': iz_tq[b], 'iztro Bàn An': iz_pa[b], 'iztro Hoa Cái': iz_hc[b]} for b in BR},
    },
    'nguon': [
        nguon('trang web', 'https://www.ncc.com.tw/fate/paleo/gv/gv_15.htm', 'ncc.com.tw — 安星訣: 安流年將前諸星 (按流年地支起將星)', 'raw/tu-vi-giao-trinh/ncc.com.tw/gv-15-an-tinh-quyet.txt', tr_ncc_jq),
        nguon('trang web', 'https://www.108s.tw/article/info/101', '星林學苑 108s.tw — 紫微斗數手工排盤，第十五步驟：安將前十二星', 'raw/tu-vi-giao-trinh/108s.tw/article-info-101-an-tuong-truoc-12-sao.txt', tr_108),
        nguon('trang web', 'https://www.hokming.com/zi-wei-1.htm', 'hokming.com — 紫微斗數總訣註解 (chỉ danh sách thứ tự 將前諸星)', 'raw/tu-vi-giao-trinh/hokming.com/zi-wei-1-tong-quyet-chu-giai.txt', tr_hok),
        nguon('trang web', U_HV('chuong-4-an-sao-la-so-tu-vi-phan-2'), 'hocvienlyso.org — Chương 4 (42) An Tướng Tiền Chư Tinh (quyết + dịch nghĩa)', R_HV('chuong-4-an-sao-la-so-tu-vi-phan-2'), tr_c4_jq, '"Tướng Tinh khởi ở cung vượng tam hợp" = cung Đế Vượng của tam hợp (Dần Ngọ Tuất→Ngọ, Thân Tý Thìn→Tý, Tỵ Dậu Sửu→Dậu, Hợi Mão Mùi→Mão).'),
        nguon('giáo trình', 'https://tuvisaigon.vn/hop-tinh-thap-bat-phi-tinh-sach-thien-tu-vi-dau-toan-tap-phan-1.html', 'Toàn Tập (QNB) §54 Định Lưu Sát; §57 các dòng Kiếp Sát/Thiên Sát/Địa Sát/Nguyệt Sát/Vong Thần/Tướng Tinh/Phan An/Hoa Cái; §58 Chỉ Bối sát', 'raw/tu-vi-giao-trinh/tuvisaigon.vn/hop-tinh-thap-bat-phi-tinh-sach-thien-tu-vi-dau-toan-tap-phan-1.txt', tr_tt54 + SEP + tr57_ks + SEP + tr57_ts + SEP + tr57_ds + SEP + tr57_ns + SEP + tr57_vt + SEP + tr57_tq + SEP + tr57_pa + SEP + tr57_hc + SEP + tr_tt58_cb),
    ],
    'lechVoiIztro': f"Thứ tự 12 sao: ncc, 108s.tw, hokming, hocvienlyso Chương 4 đều đúng thứ tự iztro (12/12 tên, cùng chiều thuận). Cung khởi Tướng Tinh theo nhóm chi năm: ncc {so_sanh(ncc_start, IZ['tuongTinhVong']['khoiTheoChiNăm'])[0]}/12, 108s.tw {so_sanh(s101_start, IZ['tuongTinhVong']['khoiTheoChiNăm'])[0]}/12. Bàn 12×12: ncc {sum(1 for k in ncc_ring if ncc_ring[k]==iz_ring_flat[k])}/144 ô, 108s.tw {sum(1 for k in s101_ring if s101_ring[k]==iz_ring_flat[k])}/144 ô khớp iztro. Đối chiếu riêng với Toàn Tập (bảng thần sát lưu niên): §54 Kiếp Sát/Tai Sát/Thiên Sát {sum(1 for k in tt54_ring if tt54_ring[k]==iz_ring_flat[k])}/36 ô khớp; §57 Kiếp Sát {so_sanh(tt57_ks, iz_ks)[0]}/12, Hoa Cái {so_sanh(tt57_hc, iz_hc)[0]}/12, §58 Chỉ Bối {so_sanh(tt58_cb, iz_cb)[0]}/12 khớp. LỆCH TÊN/VỊ TRÍ ở §57: 'Thiên Sát' của Toàn Tập nằm đúng chỗ Tai Sát iztro ({so_sanh(tt57_ts, iz_ts2)[0]}/12; với Thiên Sát iztro {so_sanh(tt57_ts, iz_ts)[0]}/12), 'Địa Sát' = chỗ Thiên Sát iztro ({so_sanh(tt57_ds, iz_ts)[0]}/12), 'Nguyệt Sát' = chỗ Hàm Trì iztro ({so_sanh(tt57_ns, iz_ht)[0]}/12; với Nguyệt Sát iztro {so_sanh(tt57_ns, iz_ns)[0]}/12), 'Vong Thần' = chỗ Nguyệt Sát iztro ({so_sanh(tt57_vt, iz_ns)[0]}/12), 'Phan An' = chỗ Tướng Tinh iztro ({so_sanh(tt57_pa, iz_tq)[0]}/12), 'Tướng Tinh' của Toàn Tập (Hợi/Thân/Tỵ/Dần) {so_sanh(tt57_tq, iz_tq)[0]}/12 (nằm đối xung Kiếp Sát).",
    'ghiChu': 'Không tìm thấy khẩu quyết 將前 trong cổ thư Wikisource (全書 và 全集 đều không có). Vòng Tướng Tinh trong engine hiện lấy từ iztro; nguồn văn bản phù hợp nhất để ghi khoQuyet: quyết ncc/fushantang ("寅午戍年將星午…") hoặc bản dịch Chương 4 ("Tướng Tinh tam hợp khởi vượng địa…"). Bảng §57 của Toàn Tập là danh sách thần sát khác hệ tên — không dùng để an vòng Tướng Tinh.',
}

# =====================================================================================================
# 8. Trang giáo trình về hạn đã tải thêm (mục 8)
# -----------------------------------------------------------------------------------------------------
hiep = []
for s, title in [('chuong-6-dai-han', 'Chương 6: Đại Hạn'), ('chuong-7-luu-dai-han', 'Chương 7: Lưu Đại Hạn'), ('chuong-8-luu-nien-tieu-han', 'Chương 8: Lưu Niên Tiểu Hạn'), ('chuong-9-luu-nguyet-han', 'Chương 9: Lưu Nguyệt Hạn'),
                 ('chuong-31-lam-sao-de-suy-doan-van-luu-nien', 'Chương 31: Làm Sao Để Suy Đoán Vận Lưu Niên'), ('chuong-39-nhan-dinh-anh-huong-cua-nhung-sao-luu-dong', 'Chương 39: Ảnh Hưởng Của Những Sao Lưu Động'),
                 ('luu-tinh', 'Lưu tinh'), ('luu-nien', 'Lưu niên'), ('cach-xem-dai-han-tieu-han-trong-tu-vi', 'Cách xem ĐẠI HẠN, TIỂU HẠN trong Tử Vi (Phong Nguyên)'), ('luan-tieu-han', 'Luận tiểu hạn'),
                 ('agape-them-phan-coi-tieu-han', 'Agape- Thêm phần coi tiểu hạn'), ('ghi-chu-ve-phep-dinh-tieu-han-trong-tu-vi-dau-so', 'Ghi chú về phép định Tiểu hạn (Vương Đình Chi)'),
                 ('chuong-38-luan-ve-sao-luu-ha-thien-tru', 'Chương 38: Luận Về Sao Lưu Hà – Thiên Trù'), ('ban-ve-menh-chu-than-chu-trong-tu-vi-dau-so', 'BÀN VỀ MỆNH CHỦ – THÂN CHỦ'),
                 ('chuong-3-an-sao-la-so-tu-vi-phan-1', 'Chương 3: An Sao Lá Số Tử Vi (Phần 1)'), ('chuong-4-an-sao-la-so-tu-vi-phan-2', 'Chương 4: An Sao Lá Số Tử Vi (Phần 2)')]:
    hiep.append({'ten': title, 'url': U_HV(s), 'raw': R_HV(s)})
for s, title in [('kinh-nghiem-luan-doan-tieu-han', 'Kinh nghiệm luận đoán tiểu hạn (Minh Tuệ, 2017-11-15)'), ('tu-hoc-tu-vi-bai-17-khai-niem-co-ban-ve-tinh-dieu', 'Tự học tử vi bài 17: KHÁI NIỆM CƠ BẢN VỀ TINH DIỆU (2017-11-26)'),
                ('hoc-tu-vi-phu-tu-vi-thong-tho', 'Học tử vi: Phú Tử Vi Thông Thơ'), ('nhung-thuat-ngu-trong-tu-vi', 'Những thuật ngữ trong Tử vi'), ('sao-am-sat-trong-tu-vi', 'Sao Âm sát trong Tử vi'), ('sao-phi-liem-trich-tu-vi-dien-nghia', 'Sao Phi Liêm – trích Tử vi diễn nghĩa')]:
    hiep.append({'ten': title, 'url': f'https://tuvisaigon.vn/{s}.html', 'raw': f'raw/tu-vi-giao-trinh/tuvisaigon.vn/{s}.txt'})

for _k, _v in mucTieu.items():
    if _v.get('nguon'): _v['nguon'] = flat_nguon(_v['nguon'])

out = {
    'nguonDanhSach': (
        "Đợt 2 (truy cập 2026-12-27 10:39–11:00 GMT+7). Phương pháp: (1) cổ thư — gọi API zh.wikisource.org (action=query&prop=revisions&rvprop=ids|timestamp|user|size|comment|content) lấy wikitext + revid của 紫微斗數全書 卷一/二/三, 紫微斗數全書/全覽, 紫微斗數 (bản 全集); lưu raw/tu-vi-co-thu/<slug>.api.json (phản hồi API nguyên văn) + <slug>.wiki.txt + _fetch-log.txt. "
        "(2) giáo trình — tìm thêm trên tuvisaigon.vn và hocvienlyso.org bằng WordPress REST search (/wp-json/wp/v2/search) và công cụ tìm web; tải bằng curl (UA trình duyệt, -L), nghỉ 2,5 giây giữa hai lần tải; lưu <slug>.html (nguyên văn) + <slug>.txt (5 dòng meta + thân bài; ảnh → [HÌNH ẢNH: url]; bảng → [TABLE] | ô | ô | [/TABLE]) và ghi dòng vào _fetch-log.txt của thư mục site (url, file, http, bytes, sha256, last-modified, ngày tải). "
        "(3) trang web tiếng Trung/tiếng Việt có bảng hoặc khẩu quyết: ncc.com.tw, fushantang.com (2 trang), 108s.tw (2), hokming.com, ziweicn.com, lethuc.com. "
        "Trường `iztro` là đối tượng {moTa, trichCode, bang}: moTa = file:hàm trong docs/tham-khao/raw/iztro/src (2.7.1 @1a7f2a9), bang = bảng CHÉP BẰNG CHƯƠNG TRÌNH từ mã iztro (script iztro_tables.py). "
        "Trường `trich` là chuỗi con NGUYÊN VĂN cắt bằng chương trình từ file raw (.wiki.txt hoặc .txt) — không gõ tay; rỗng = nguồn không có đoạn dùng được. "
        "Script tạo file này và các script parse/so sánh lưu ở docs/tham-khao/raw/_cong-cu-dot2/ (build_dot2.py, dot2_lib.py, iztro_tables.py, cmp_brightness.py, fetch_wiki.py, fetch_page.py, extract.py, verify_dot2.py); chạy lại: python3 -I build_dot2.py rồi python3 -I verify_dot2.py. "
        "Mọi bảng `ma` dùng tên chi/can/sao của ENGINE (Tý, Sửu, Dần, Mão, Thìn, Tỵ, Ngọ, Mùi, Thân, Dậu, Tuất, Hợi; Phi Liêm, Thiên Đức, Nguyệt Đức, Niên Giải, Thiên Vu, Thiên Nguyệt, Âm Sát, Tướng Tinh, Bàn An, Tuế Dịch, Tức Thần, Hoa Cái (vòng Tướng Tinh), Kiếp Sát (vòng Tướng Tinh), Tai Sát, Thiên Sát, Chỉ Bối, Hàm Trì (vòng Tướng Tinh), Nguyệt Sát, Vong Thần); các biến thể chính tả của nguồn (Tí, Tị, Mẹo, Tuât, Dàn, 戍…) được chuẩn hóa khi parse. "
        "Ô không có nguồn → null. iztro CHỈ là đối chiếu, không phải nguồn quy tắc. Site đã dừng: ctext.org (HTTP 403), tuvi.cohoc.net (redirect 404 chống bot)."
    ),
    'mucTieu': mucTieu,
    'giaoTrinhTaiThem': hiep,
    'khongTimThay': [
        {'ten': 'Bảng an "Lưu niên Văn Tinh" (Bài 10, Minh Tuệ)', 'daThu': ['tuvisaigon.vn/wp-json search "văn tinh"', 'hocvienlyso.org/wp-json search "văn tinh", "lưu hà", "an sao"', 'WebSearch tiếng Việt/Trung (流年文星 紫微斗数 安星诀)', 'ảnh hocvienlyso.org/wp-content/uploads/2017/10/an-luu-nien-van-tinh.png (404, Wayback không snapshot — ghi ở MUC-LUC.txt)', 'grep 文星 trong 紫微斗數全書 卷一/二/三 + 紫微斗數 (Wikisource): chỉ là văn xuôi "文星在命主聰明", không có khẩu quyết an']},
        {'ten': 'Khẩu quyết 將前十二星 / 天巫 / 天月 / 陰煞 / 蜚廉(theo chi năm) trong cổ thư Wikisource', 'daThu': ['zh.wikisource.org API search "攀鞍歲驛" (0), "亥卯未將卯上停" (0), "息神" "指背" (0), "天巫" "陰煞" (1, không liên quan)', 'grep trên 5 wikitext đã tải: 天巫/天月/陰煞 = 0; 將前 = 0; 蜚廉 chỉ ở vòng 博士', 'ctext.org wiki.pl?res=979714 → HTTP 403 (dừng site)']},
        {'ten': 'Bảng độ sáng tiếng Việt đầy đủ (14 chính tinh × 12 cung)', 'daThu': ['tuvi.cohoc.net/14-chinh-tinh-nid-3487.html → redirect 404 "ip-spam" (chống bot), dừng site', 'WebSearch "bảng miếu vượng đắc lợi bình hãm" → chỉ Facebook/Scribd/YouTube (không tải được)', 'tuvisaigon.vn WP search "miếu vượng", "đắc địa", "độ sáng" → chỉ bài 17 (định nghĩa mức)'] ,
         'ghiChu': 'Đã có bảng đầy đủ từ cổ thư (Wikisource 全書 卷二) nên mục này không thiếu nguồn.'},
        {'ten': 'Bảng riêng cho Lưu Khôi / Lưu Việt', 'daThu': ['hocvienlyso Chương 4 (45): chỉ câu "an giống như phương pháp an sao ở nguyên cục"', 'ncc: "流曜：魁鉞祿羊陀昌曲四化加流馬 和天盤一樣"', 'WebSearch "lưu khôi lưu việt"']},
        {'ten': 'Bài 11, 12, 16 của bộ "Tự học Tử Vi" (Minh Tuệ)', 'daThu': ['hocvienlyso.org/wp-json search "tự học tử vi", "an sao", "tiểu hạn", "lưu niên", "đại hạn" → có bài 17, 18, 20 nhưng không có 11/12/16', 'tuvisaigon.vn/wp-json search (22 truy vấn) → không có']},
        {'ten': 'Lưu Hà / Văn Tinh trong iztro', 'daThu': ['grep -rniE "流河|流霞|liuhe|liuxia|wenxin|文星" docs/tham-khao/raw/iztro/src → 0', 'iztro/src/i18n/locales/vi-VN/star.js: không có tên']},
    ],
}
json.dump(out, open(WORK + '/tu-vi-nguon-dot2.json', 'w'), ensure_ascii=False, indent=1)
print('OK', {k: v['trangThai'] for k, v in mucTieu.items()})
