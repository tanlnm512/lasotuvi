#!/usr/bin/env python3
"""
BỔ SUNG DATA TỬ VI — ĐỢT 3 (27/12/2026): nạp các quy tắc CÓ NGUỒN VĂN BẢN mà đợt 2 chưa làm.

Mọi khẩu quyết/bảng trong data được CHÉP BẰNG CHƯƠNG TRÌNH từ file raw (không gõ tay); script dừng ngay khi
dòng raw không đúng chỗ hoặc khi hai nguồn bất đồng ở ô mà engine chọn.

Việc làm:
  (1) file mới dau-quan-luu-thang.json — Đấu quân + lưu tháng (12 tháng của năm lưu niên):
      cổ thư 《紫微斗數全書》卷二 安斗君诀 (zh.wikisource) + giáo trình Bài 15 + 3 biến thể ở Chương 9 (hocvienlyso).
  (2) sao-tap-quy.json — thêm 2 sao TÙY CHỌN Triệt Lộ (截路) + Không Vong (空亡) theo 安截路空亡诀 (cổ thư);
      bổ sung nguyên văn cổ thư 安旬中空亡诀 cho Tuần Không (旬空) và 安斗君诀 cho Đẩu Quân.
  (3) sao-vong-12-cung.json — bổ sung nguyên văn cổ thư 安丧门白虎吊客官府四飞星诀 cho 4 sao của vòng Thái Tuế.
  (4) tieu-han-luu-dieu.json — thêm khóa luuTinhViet: Lưu Thiên Khốc, Lưu Thiên Hư (Chương 39), Lưu Tuần, Lưu Triệt
      (Phong Nguyên) + mục xacNhan: bảng Chương 39 so máy với các lưu diệu/vòng Thái Tuế engine đã có.
  (5) nạp kết quả nghiên cứu đợt 3 (docs/tham-khao/tu-vi-nguon-dot3.json): lưu đại hạn → dai-han-luu-nien.json;
      lưu tinh nguồn thứ hai → tieu-han-luu-dieu.json; tháng nhuận (2 cách; cách thứ ba do bo-sung-thang-nhuan-dot3.py ghi) + lưu nhật/lưu thời → dau-quan-luu-thang.json.
Chạy lại được (idempotent): python3 -I packages/engine/scripts/bo-sung-tu-vi-dot3.py
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
RAW = os.path.join(ROOT, 'docs', 'tham-khao', 'raw')
TV = os.path.join(ROOT, 'packages', 'engine', 'data', 'tu-vi')
CAN = ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý']
CHI = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']
HAN_CAN = dict(zip(['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸'], CAN))
HAN_CHI = dict(zip(['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥'], CHI))
COMMIT = '1a7f2a9e37b0eef91d4928e37aa3c768102a6f39'
NGAY_DOT3 = '27/12/2026'

F_CT = 'zi-wei-dou-shu-quan-shu-juan-2.wiki.txt'
URL_CT = 'https://zh.wikisource.org/wiki/紫微斗數全書/卷二'
REVID_CT = 1963110


def doc(ten):
    raw = open(os.path.join(TV, ten), encoding='utf-8').read()
    d = json.loads(raw)
    assert raw == json.dumps(d, ensure_ascii=False, indent=2) + '\n', f'{ten}: không đúng định dạng json.dumps(indent=2)+\\n'
    return d


def ghi(ten, d):
    open(os.path.join(TV, ten), 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    print(f'  ghi {ten}')


def dong_raw(*phan, bat_dau, contains=None, dong=None):
    """Một dòng raw (1-based) — tìm theo số dòng HOẶC theo tiền tố duy nhất; trả (số dòng, chuỗi đã strip)."""
    L = open(os.path.join(RAW, *phan), encoding='utf-8').read().splitlines()
    if dong is not None:
        x = L[dong - 1].strip()
        if x.startswith("'''") and x.endswith("'''") and len(x) > 6:  # tiêu đề in đậm của wikitext
            x = x[3:-3].strip()
        assert x.startswith(bat_dau), f'{phan[-1]} dòng {dong} không bắt đầu bằng "{bat_dau}": {x[:50]}'
        assert contains is None or contains in x, (phan[-1], dong, x[:60])
        return dong, x
    kq = []
    for i, l in enumerate(L):
        x = l.strip()
        if x.startswith("'''") and x.endswith("'''") and len(x) > 6:
            x = x[3:-3].strip()
        if x.startswith(bat_dau):
            kq.append((i + 1, x))
    assert len(kq) == 1, f'{phan[-1]}: tiền tố "{bat_dau}" khớp {len(kq)} dòng'
    assert contains is None or contains in kq[0][1], (phan[-1], kq[0])
    return kq[0]


def cot(revid=None):
    return f'cổ thư — 《紫微斗數全書》卷二 ({URL_CT}{", revid " + str(revid) if revid else ""}), truy cập 2026-12-27; bản lưu: docs/tham-khao/raw/tu-vi-co-thu/{F_CT}'


def khoi_dong(*phan, dong, bat_dau, ket_thuc_dong=None):
    """Một khối dòng raw liên tiếp (đã strip, bỏ dòng trống), kiểm dòng đầu."""
    L = open(os.path.join(RAW, *phan), encoding='utf-8').read().splitlines()
    assert L[dong - 1].strip().startswith(bat_dau), (phan[-1], dong, L[dong - 1][:50])
    cuoi = ket_thuc_dong or dong
    return ' '.join(l.strip() for l in L[dong - 1:cuoi] if l.strip())


def gop(*phan):
    return ' ‖ '.join(x for x in phan if x)


def _dot4b_tail(s):
    """Phần cuối chuỗi kể từ dấu "[đợt 4b]" (do bo-sung-tu-vi-dot4.py thêm) — giữ nguyên khi dựng lại file."""
    i = (s or '').find('[đợt 4b]')
    return s[i:] if i != -1 else ''


def them_chu(s, chuoi, dau_cach='\n\n'):
    """Chèn thêm câu vào khoQuyet (idempotent)."""
    if chuoi in s:
        return s
    return (s + dau_cach + chuoi) if s else chuoi


def bang_bang(s):
    """[TABLE] … [/TABLE] đầu tiên trong chuỗi → list các dòng ô."""
    m = re.search(r'\[TABLE\](.*?)\[/TABLE\]', s, re.S)
    assert m, 'không có [TABLE]'
    return [[o.strip() for o in l.strip().strip('|').split('|')] for l in m.group(1).splitlines() if l.strip().startswith('|')]


# Cách tháng nhuận thứ ba ("thang-sau" — 《紫微斗数精成》 cho mệnh bàn) do bo-sung-thang-nhuan-dot3.py ghi vào dau-quan-luu-thang.json:
# mục (1) dưới đây dựng lại file từ đầu nên phải chụp lại trước, rồi gắn lại ở mục (5c).
CACH_BA, GHI_CHU_BA = [], ''
GAN_4B, GC_4B, GC_LNT_4B = [], '', ''  # phần lưu tháng / lưu nhật do bo-sung-tu-vi-dot4.py ghi (đánh dấu "[đợt 4b]") — cũng phải giữ lại khi dựng lại file
_f_dq = os.path.join(TV, 'dau-quan-luu-thang.json')
if os.path.isfile(_f_dq):
    _dq_cu = json.load(open(_f_dq, encoding='utf-8'))
    _tn_cu = _dq_cu.get('thangNhuan') or {}
    CACH_BA = [c for c in _tn_cu.get('cacCach', []) if c.get('cheDoEngine') == 'thang-sau']
    GHI_CHU_BA = _tn_cu.get('ghiChu', '')
    GAN_4B = [x for x in (_dq_cu.get('luuThang') or {}).get('nguonThem', []) if '[đợt 4b]' in x]
    GC_4B = _dot4b_tail((_dq_cu.get('luuThang') or {}).get('ghiChu', ''))
    GC_LNT_4B = _dot4b_tail((_dq_cu.get('luuNhatLuuThoi') or {}).get('ghiChu', ''))

# ═════════════════════ (1) dau-quan-luu-thang.json ═════════════════════
print('(1) dau-quan-luu-thang.json')
d_tieu_de, s_tieu_de = dong_raw('tu-vi-co-thu', F_CT, dong=145, bat_dau='安斗君诀')
d_dang, s_dang = dong_raw('tu-vi-co-thu', F_CT, dong=147, bat_dau='于流年太岁宫起正月逆至本生月')
d_tho, s_tho = dong_raw('tu-vi-co-thu', F_CT, dong=149, bat_dau='大岁宫中便起正')
d_ghi, s_ghi = dong_raw('tu-vi-co-thu', F_CT, dong=1317, bat_dau='斗君，正月初一日管事')
s_ghi2 = dong_raw('tu-vi-co-thu', F_CT, dong=1318, bat_dau='若斗君正月初一日值在某宫过度')[1]

HV = 'tu-vi-giao-trinh', 'hocvienlyso.org'
URL_C9 = 'https://hocvienlyso.org/chuong-9-luu-nguyet-han.html'
c9 = lambda bat_dau: dong_raw(*HV, 'chuong-9-luu-nguyet-han.txt', bat_dau=bat_dau)
d_mo, s_mo = c9('Sau khi tính lưu niên tiểu hạn')
d_c1, s_c1 = c9('– Bắt đầu từ cung đã ghi được lưu niên tiểu hạn kể là tháng Giêng, đếm theo chiều nghịch')
d_c2, s_c2 = c9('– Bắt đầu từ cung đã ghi lưu niên tiểu hạn kể là tháng Giêng, đếm theo chiều thuận')
d_c3, s_c3 = c9('– Bắt đầu từ cung đã ghi lưu niên tiểu hạn kể là tháng Giêng, rồi chuyển')
d_kh, s_kh = c9('Trên đây là khởi lưu nguyệt hạn')
d_dan9, s_dan9 = c9('(Dẫn theo trang huyenhocvadoisong.com)')
NGUON_C9 = f'giáo trình Việt — hocvienlyso.org "Chương 9: Lưu Nguyệt Hạn" ({URL_C9}; dẫn theo trang huyenhocvadoisong.com), tải 2026-12-27 10:59 +0700; bản lưu: docs/tham-khao/raw/tu-vi-giao-trinh/hocvienlyso.org/chuong-9-luu-nguyet-han.txt'

d_ln, s_ln = dong_raw(*HV, 'luu-nien.txt', bat_dau='Đẩu quân phải dùng để suy đoán Lưu Nguyệt')
NGUON_LN = 'giáo trình Việt — hocvienlyso.org "Lưu niên" (https://hocvienlyso.org/luu-nien.html), tải 2026-12-27 10:59 +0700; bản lưu: docs/tham-khao/raw/tu-vi-giao-trinh/hocvienlyso.org/luu-nien.txt'

# iztro: lưu tháng
IZ_FA = 'iztro', 'src', 'astro', 'FunctionalAstrolabe.ts'
URL_IZ = f'https://github.com/SylarLong/iztro/blob/{COMMIT}/src/astro/FunctionalAstrolabe.ts'
L_iz = open(os.path.join(RAW, *IZ_FA), encoding='utf-8').read().splitlines()
assert L_iz[137].strip().startswith('// 获取流月索引'), L_iz[137]
assert 'monthlyIndex = fixIndex(' in L_iz[142], L_iz[142]
assert L_iz[147].strip() == ');', L_iz[147]
# trích NGUYÊN VĂN (giữ nguyên thụt lề) dòng 138–148: chú thích + công thức lưu tháng
iz_code = '\n'.join(L_iz[137:148])

# giáo trình Bài 15 (thẻ khoQuyet của sao Đẩu Quân đã chép nguyên văn ở đợt 1)
TQ = doc('sao-tap-quy.json')
dq = next(s for s in TQ['sao'] if s['ten'] == 'Đẩu Quân')
kq_bai15 = dq['khoQuyet'].split('\n\nKèm quyết cổ thư')[0].strip()
nguon_bai15 = dq['nguonGiaoTrinh'].split('\n')[0]

DAU_QUAN = {
    'source': (
        'Đấu quân (斗君) và lưu tháng (流月) của năm lưu niên. Mặc định theo cổ thư 《紫微斗數全書》卷二 安斗君诀 (zh.wikisource '
        f'{URL_CT}, revid {REVID_CT}; bản lưu docs/tham-khao/raw/tu-vi-co-thu/{F_CT}, dòng {d_tieu_de}–{d_tho}) — trùng giáo trình Minh Tuệ Bài 15 và口诀 bản dịch Toàn Tập §52; '
        'đối chiếu iztro 2.7.1 @' + COMMIT + ' (src/astro/FunctionalAstrolabe.ts L138–148). Biến thể: Chương 9 "Lưu Nguyệt Hạn" (hocvienlyso.org, dẫn theo huyenhocvadoisong.com) '
        f'nêu 3 cách khởi tháng Giêng từ cung TIỂU HẠN của năm (bản lưu docs/tham-khao/raw/tu-vi-giao-trinh/hocvienlyso.org/chuong-9-luu-nguyet-han.txt, dòng {d_c1}–{d_kh}). '
        'File này sinh bởi packages/engine/scripts/bo-sung-tu-vi-dot3.py — mọi khẩu quyết cắt bằng chương trình từ file raw, không gõ tay.'
    ),
    'kieuLuuThang': {
        'dau-quan': 'Mặc định — cổ thư + Bài 15 + iztro: tháng Giêng tại cung Đấu quân của năm xem (từ cung có chi năm xem kể tháng Giêng, nghịch đến tháng sinh, tại đó kể giờ Tý thuận đến giờ sinh); các tháng sau đi thuận, mỗi cung một tháng.',
        'tieu-han-nguoc': f'Chương 9 cách 1 ("thường người ta hay dùng cách thứ nhất" theo tác giả): từ cung tiểu hạn của năm xem kể tháng Giêng, NGHỊCH đến tháng sinh, tại đó kể giờ Tý THUẬN đến giờ sinh; sau đi thuận.',
        'tieu-han-thuan': 'Chương 9 cách 2: từ cung tiểu hạn của năm xem kể tháng Giêng, THUẬN đến tháng sinh, tại đó kể giờ Tý THUẬN đến giờ sinh; sau đi thuận.',
        'tieu-han': 'Chương 9 cách 3: từ cung tiểu hạn của năm xem kể tháng Giêng, rồi đi thuận, mỗi cung một tháng.',
        'macDinh': 'dau-quan',
    },
    'dauQuan': {
        'khoQuyet': gop(s_tieu_de, s_dang, s_tho),
        'khoQuyetDong': {'tieuDe': d_tieu_de, 'dang': d_dang, 'tho': d_tho},
        'khoQuyetGiaoTrinh': kq_bai15,
        'cachTinh': 'Đấu quân của năm xem: từ cung có chi NĂM XEM kể là tháng Giêng, đếm NGHỊCH (mỗi cung một tháng) đến tháng sinh; tại cung đó kể là giờ Tý, đếm THUẬN đến giờ sinh.',
        'congThuc': 'chỉ số cung (Tý = 0) của Đấu quân = [chỉ số chi năm xem − (tháng sinh hiệu dụng − 1) + chỉ số giờ sinh (giờ Tý = 0)] mod 12. Tháng sinh hiệu dụng theo quy ước tháng nhuận đang chọn của lá số.',
        'luuThang': 'Tháng k (1..12) của năm xem nằm tại cung Đấu quân + (k − 1) cung tính theo chiều thuận; mỗi cung một tháng.',
        'nguon': [cot(REVID_CT) + f' — dòng {d_tieu_de}, {d_dang}, {d_tho}', nguon_bai15,
                  f"giáo trình Việt — cổ thư Toàn Tập (bản dịch QNB) §52 \"An lưu niên Đẩu Quân pháp\" (https://tuvisaigon.vn/hop-tinh-thap-bat-phi-tinh-sach-thien-tu-vi-dau-toan-tap-phan-1.html), truy cập 27/12/2026 00:11–00:41 GMT+7; bản lưu: docs/tham-khao/raw/tu-vi-giao-trinh/",
                  f'iztro 2.7.1 @{COMMIT} · src/astro/FunctionalAstrolabe.ts L138–148 ({URL_IZ}) — KHÔNG phải nguồn quy tắc, chỉ để đối chiếu'],
        'ghiChuCoThu': gop(s_ghi, s_ghi2) + f' (dòng {d_ghi}–{d_ghi + 1})',
        'iztro': {
            'moTa': 'iztro tính lưu tháng cùng phép: 流年地支逆数到生月所在宫位，再从该宫位顺数到生时，为正月所在宫位，之后每月一宫 (chú thích trong mã nguồn; nguyên văn ở trichCode).',
            'trichCode': iz_code,
            'nguon': f'iztro 2.7.1 @{COMMIT} · src/astro/FunctionalAstrolabe.ts L138–148 ({URL_IZ})',
        },
        'lechVoiIztro': (
            'Cùng một phép. iztro cộng thêm 1 tháng cho người sinh tháng nhuận sau ngày 15 và cho NGÀY XEM rơi vào tháng nhuận sau ngày 15 (không xét tùy chọn tháng nhuận); '
            'engine dùng tháng sinh hiệu dụng theo quy ước tháng nhuận của lá số và trả 12 tháng theo SỐ THÁNG. Test đối chiếu trên lá không sinh tháng nhuận và ngày xem ngày 10 tháng thường.'
        ),
    },
    'luuThang': {
        'soThang': 12,
        'chieu': 'thuận',
        'ghiChu': (
            'Cổ thư chỉ nói Đấu quân "正月初一日管事…依月限断之" — tháng Giêng tại cung Đấu quân, các tháng sau mỗi cung một tháng theo chiều thuận (cách hiểu chung của Bài 15, iztro và Chương 9). '
            'Tháng nhuận của năm xem: engine trả 12 tháng theo số tháng (tháng nhuận n xem như tháng n) trừ khi chọn chế độ "nửa tháng". '
            'Lưu nhật / lưu thời: Chương 9 và cổ thư ở đây không nêu phép tính → không làm.'
            + (' ' + GC_4B if GC_4B else '')
        ),
        'nguonThem': [
            f'{NGUON_LN} — dòng {d_ln}: 「{s_ln}」',
            f'{NGUON_C9} — dòng {d_mo}: 「{s_mo}」',
        ] + GAN_4B,
        'bienThe': [
            {'kieu': 'tieu-han-nguoc', 'ten': 'Chương 9 — cách 1', 'khoQuyet': s_c1, 'nguon': f'{NGUON_C9} — dòng {d_c1}',
             'congThuc': 'tháng Giêng tại [chỉ số chi tiểu hạn của năm xem − (tháng sinh − 1) + giờ sinh] mod 12; cần tiểu hạn (năm xem ≥ năm sinh)'},
            {'kieu': 'tieu-han-thuan', 'ten': 'Chương 9 — cách 2', 'khoQuyet': s_c2, 'nguon': f'{NGUON_C9} — dòng {d_c2}',
             'congThuc': 'tháng Giêng tại [chỉ số chi tiểu hạn của năm xem + (tháng sinh − 1) + giờ sinh] mod 12; cần tiểu hạn'},
            {'kieu': 'tieu-han', 'ten': 'Chương 9 — cách 3', 'khoQuyet': s_c3, 'nguon': f'{NGUON_C9} — dòng {d_c3}',
             'congThuc': 'tháng Giêng tại chính cung tiểu hạn của năm xem; cần tiểu hạn'},
        ],
        'loiCuaTacGia': f'「{s_kh}」 ({NGUON_C9} — dòng {d_kh}, {d_dan9})',
    },
}
ghi('dau-quan-luu-thang.json', DAU_QUAN)

# ═════════════════════ (2) sao-tap-quy.json ═════════════════════
print('(2) sao-tap-quy.json')
d_jl, s_jl = dong_raw('tu-vi-co-thu', F_CT, dong=164, bat_dau='安截路空亡诀 论本生年')
d_jl2, s_jl2 = dong_raw('tu-vi-co-thu', F_CT, dong=166, bat_dau='甲己申酉宫')
d_tk, s_tk = dong_raw('tu-vi-co-thu', F_CT, dong=168, bat_dau='安旬中空亡诀 论本生年')
s_tk2 = khoi_dong('tu-vi-co-thu', F_CT, dong=170, bat_dau='甲子旬中空戌亥', ket_thuc_dong=171)

# 安截路空亡诀 → bảng 10 can: (chi 截路, chi 空亡)
cac_nhom = re.findall(r'([甲乙丙丁戊己庚辛壬癸][甲乙丙丁戊己庚辛壬癸])([子丑寅卯辰巳午未申酉戌亥][子丑寅卯辰巳午未申酉戌亥])宫', s_jl2)
assert len(cac_nhom) == 5, cac_nhom
BANG_JL, BANG_KV = {}, {}
for nhom_can, nhom_chi in cac_nhom:
    for c in nhom_can:
        BANG_JL[HAN_CAN[c]] = HAN_CHI[nhom_chi[0]]
        BANG_KV[HAN_CAN[c]] = HAN_CHI[nhom_chi[1]]
assert sorted(BANG_JL) == sorted(CAN) and sorted(BANG_KV) == sorted(CAN)

# đối chiếu với iztro (mặc định): jielu / kongwang theo can năm
IZ_LOC = 'iztro', 'src', 'star', 'location.ts'
URL_LOC = f'https://github.com/SylarLong/iztro/blob/{COMMIT}/src/star/location.ts'
L_loc = open(os.path.join(RAW, *IZ_LOC), encoding='utf-8').read().splitlines()
assert '安截路空亡（截空）' in L_loc[618], L_loc[618]
assert "['shen', 'woo', 'chen', 'yin', 'zi']" in L_loc[686], L_loc[686]
assert "['you', 'wei', 'si', 'mao', 'chou']" in L_loc[691], L_loc[691]
iz_mo_ta_jl = ' '.join(l.strip().lstrip('*').strip() for l in L_loc[618:622])
IZ_P = {'shen': 'Thân', 'woo': 'Ngọ', 'chen': 'Thìn', 'yin': 'Dần', 'zi': 'Tý', 'you': 'Dậu', 'wei': 'Mùi', 'si': 'Tỵ', 'mao': 'Mão', 'chou': 'Sửu'}
iz_jielu = [IZ_P[x] for x in ['shen', 'woo', 'chen', 'yin', 'zi']]
iz_kongwang = [IZ_P[x] for x in ['you', 'wei', 'si', 'mao', 'chou']]
for i, nhom in enumerate([['Giáp', 'Kỷ'], ['Ất', 'Canh'], ['Bính', 'Tân'], ['Đinh', 'Nhâm'], ['Mậu', 'Quý']]):
    for c in nhom:
        assert BANG_JL[c] == iz_jielu[i] and BANG_KV[c] == iz_kongwang[i], (c, BANG_JL[c], iz_jielu[i])

# 安旬中空亡诀 → {tuần: 2 chi} và so với công thức Tuần Không của engine (2 cung sau can Quý kể từ chi năm)
def tuan_khong_engine(can, chi):
    i_chi = CHI.index(chi)
    i_quy = i_chi + (CAN.index('Quý') - CAN.index(can))
    return [CHI[(i_quy + 1) % 12], CHI[(i_quy + 2) % 12]]
TUAN_THEO_CHU = {}
for nhom_tuan, a, b in re.findall(r'(甲[子寅辰午申戌])旬中空([子丑寅卯辰巳午未申酉戌亥])([子丑寅卯辰巳午未申酉戌亥])', s_tk2):
    TUAN_THEO_CHU[HAN_CHI[nhom_tuan[1]]] = [HAN_CHI[a], HAN_CHI[b]]
assert len(TUAN_THEO_CHU) == 6, TUAN_THEO_CHU
for chi_dau, (a, b) in TUAN_THEO_CHU.items():
    can_dau = 'Giáp'
    assert tuan_khong_engine(can_dau, chi_dau) == [a, b], (chi_dau, a, b)

NGUON_JL = cot(REVID_CT) + f' — dòng {d_jl}, {d_jl2}'
NGUON_TK = cot(REVID_CT) + f' — dòng {d_tk}, {s_tk2}'
NGUON_IZ_LOC = f'iztro 2.7.1 @{COMMIT} · src/star/location.ts · getYearlyStarIndex (L619–622口诀, L685–694 bảng; L695–705 旬空) ({URL_LOC})'
for ten, ten_han, bang, chi_iz, vai in (
    ('Triệt Lộ', '截路', BANG_JL, 'jielu (L685–689)', 'chi ĐẦU của cặp'),
    ('Không Vong', '空亡', BANG_KV, 'kongwang (L690–694)', 'chi THỨ HAI của cặp'),
):
    s = next((x for x in TQ['sao'] if x['ten'] == ten), None)
    if s is None:
        s = {'ten': ten, 'tenHan': ten_han, 'nhom': 'tạp quỹ', 'anTheo': 'can năm', 'canTuyChinh': 'trietLoKongVong'}
        TQ['sao'].append(s)
        print(f'  thêm sao {ten}')
    s['tenHan'] = ten_han
    s['canTuyChinh'] = 'trietLoKongVong'
    s['ma'] = bang
    s['khoQuyet'] = them_chu(s.get('khoQuyet') or '', f'{s_jl} — {s_jl2} (口诀 cổ thư, nguyên văn; {ten} = {vai} của cặp)')
    s['congThuc'] = f'Theo CAN NĂM SINH tra bảng cổ thư: {ten} ở {vai} của mỗi cặp chi (甲己申酉宫，乙庚午未宫，丙辛辰巳宫，丁壬寅卯宫，戊癸子丑宫).'
    s['nguonGiaoTrinh'] = NGUON_JL
    s['nguonIztro'] = f'{NGUON_IZ_LOC} — iztro mặc định an {ten} đúng bảng này ({chi_iz})'
    s['ghiChu'] = (
        f'Đợt 3 (27/12/2026). Sao TÙY CHỌN: chỉ được an khi tùy chọn `trietLoKongVong = true`. '
        f'Đây là 截路空亡 của cổ thư (安截路空亡诀 "论本生年") tách thành 2 sao, an theo can năm sinh — trùng bảng iztro mặc định (đã so máy 10/10 can). '
        'Engine mặc định KHÔNG an 2 sao này vì đã an sao "Triệt Không" (cùng tên Hán 截路空亡) theo THÁNG như giáo trình Bài 15 (iztro + cổ thư thì tính theo CAN năm) — '
        'hai cách cho vị trí khác nhau, xem ghiChu của Triệt Không. Thuật toán zhongzhou của iztro không có 2 sao này, thay bằng MỘT sao 截空 ở 截路 (năm chi dương) hoặc 空亡 (năm chi âm) — không có nguồn cổ thư riêng, không nạp.'
    )
# Tuần Không: thêm nguyên văn cổ thư 安旬中空亡诀
s = next(x for x in TQ['sao'] if x['ten'] == 'Tuần Không')
s['khoQuyet'] = them_chu(s['khoQuyet'], f'Kèm nguyên văn cổ thư 《紫微斗數全書》卷二 安旬中空亡诀 (zh.wikisource revid {REVID_CT}; bản lưu docs/tham-khao/raw/tu-vi-co-thu/{F_CT}, dòng {d_tk}–{d_tk + 3}): {s_tk} — {s_tk2}')
s['nguonGiaoTrinh'] = them_chu(s['nguonGiaoTrinh'], NGUON_TK + ' — 安旬中空亡诀', dau_cach='\n')
s['ghiChu'] = them_chu(s['ghiChu'], 'Đợt 3 (27/12/2026): cổ thư 安旬中空亡诀 "论本生年" cho đúng 2 cung của mỗi tuần — so máy với công thức engine (2 cung sau can Quý kể từ chi năm): khớp 6/6 tuần; đây là 旬中空亡/旬空 của cổ thư.')
# Đẩu Quân: thêm nguyên văn cổ thư 安斗君诀
dq['khoQuyet'] = them_chu(dq['khoQuyet'], f'Kèm nguyên văn cổ thư 《紫微斗數全書》卷二 安斗君诀 (zh.wikisource revid {REVID_CT}; bản lưu docs/tham-khao/raw/tu-vi-co-thu/{F_CT}, dòng {d_tieu_de}–{d_tho}): {gop(s_tieu_de, s_dang, s_tho)}')
dq['nguonGiaoTrinh'] = them_chu(dq['nguonGiaoTrinh'], cot(REVID_CT) + f' — dòng {d_tieu_de}, {d_dang}, {d_tho}', dau_cach='\n')
dq['ghiChu'] = them_chu(dq['ghiChu'], f'Đợt 3 (27/12/2026): có nguyên văn cổ thư 安斗君诀 ("于流年太岁宫起正月逆至本生月，又从本生月起子顺数至本生时安斗君") — cùng công thức; áp cho chi năm LƯU NIÊN thì được Đấu quân của năm xem và 12 lưu tháng (data/tu-vi/dau-quan-luu-thang.json), khớp iztro horoscope().monthly.')
TQ['source'] = them_chu(TQ['source'], 'Đợt 3 (27/12/2026): thêm 2 sao tùy chọn Triệt Lộ/Không Vong (cổ thư 安截路空亡诀) + nguyên văn cổ thư cho Tuần Không, Đẩu Quân — sinh bởi packages/engine/scripts/bo-sung-tu-vi-dot3.py.', dau_cach=' ')
TQ['note'] = them_chu(TQ['note'], 'canTuyChinh: tên tùy chọn (trường cùng tên trong tuyChinh của buildLaSoTuVi) phải bật thì sao mới được an; mặc định không an.', dau_cach=' ')
ghi('sao-tap-quy.json', TQ)

# ═════════════════════ (3) sao-vong-12-cung.json — vòng Thái Tuế + cổ thư 四飞星诀 ═════════════════════
print('(3) sao-vong-12-cung.json')
d_ps, s_ps = dong_raw('tu-vi-co-thu', F_CT, dong=139, bat_dau='安丧门白虎吊客官府四飞星诀')
d_ps2, s_ps2 = dong_raw('tu-vi-co-thu', F_CT, dong=141, bat_dau='流年太岁前二位是丧门')
d_ps3, s_ps3 = dong_raw('tu-vi-co-thu', F_CT, dong=143, bat_dau='岁君前二是丧门')
VG = doc('sao-vong-12-cung.json')
v_tt = next(v for v in VG['vong'] if v['ten'] == 'Thái Tuế')
thu_tu = {x['ten']: x['thuTu'] for x in v_tt['sao']}
# 对照丧门安白虎 → Bạch Hổ = 丧门 + 6; 吊客对照安官府 → 官府 = 吊客 + 6
assert thu_tu['Tang Môn'] - thu_tu['Thái Tuế'] == 2, thu_tu
assert thu_tu['Điếu Khách'] - thu_tu['Thái Tuế'] == -2 % 12, thu_tu
assert (thu_tu['Bạch Hổ'] - thu_tu['Tang Môn']) % 12 == 6, thu_tu
assert (thu_tu['Quan Phù'] - thu_tu['Điếu Khách']) % 12 == 6, thu_tu
NGUON_PS = cot(REVID_CT) + f' — dòng {d_ps}, {d_ps2}, {d_ps3}'
for ten in ('Tang Môn', 'Bạch Hổ', 'Quan Phù', 'Điếu Khách'):
    x = next(a for a in v_tt['sao'] if a['ten'] == ten)
    x['khoQuyet'] = them_chu(x['khoQuyet'], f'Kèm nguyên văn cổ thư 《紫微斗數全書》卷二 安丧门白虎吊客官府四飞星诀 (zh.wikisource revid {REVID_CT}; bản lưu docs/tham-khao/raw/tu-vi-co-thu/{F_CT}, dòng {d_ps}–{d_ps3}): {gop(s_ps, s_ps2, s_ps3)}')
    x['nguonGiaoTrinh'] = them_chu(x['nguonGiaoTrinh'], NGUON_PS, dau_cach='\n')
    x['ghiChu'] = them_chu(x['ghiChu'], 'Đợt 3 (27/12/2026): cổ thư 四飞星诀 cho đúng vị trí 4 sao này trong vòng (丧门 = Thái Tuế +2, 吊客 = Thái Tuế −2, 白虎 = đối cung 丧门 = +8, 官府 = đối cung 吊客 = +4) — đã so máy với thuTu của vòng.')
VG['source'] = them_chu(VG['source'], 'Đợt 3 (27/12/2026): thêm nguyên văn cổ thư 四飞星诀 cho 4 sao vòng Thái Tuế — sinh bởi packages/engine/scripts/bo-sung-tu-vi-dot3.py.', dau_cach=' ')
ghi('sao-vong-12-cung.json', VG)

# ═════════════════════ (4) tieu-han-luu-dieu.json — lưu tinh truyền thống Việt ═════════════════════
print('(4) tieu-han-luu-dieu.json')
F39 = 'chuong-39-nhan-dinh-anh-huong-cua-nhung-sao-luu-dong.txt'
URL_39 = 'https://hocvienlyso.org/chuong-39-nhan-dinh-anh-huong-cua-nhung-sao-luu-dong.html'
NGUON_39 = f'giáo trình Việt — hocvienlyso.org "Chương 39: Nhận Định Ảnh Hưởng Của Những Sao Lưu Động" ({URL_39}; dẫn theo trang www.huyenhocvadoisong.com), tải 2026-12-27 10:57 +0700; bản lưu: docs/tham-khao/raw/tu-vi-giao-trinh/hocvienlyso.org/{F39}'
c39 = lambda bat_dau: dong_raw(*HV, F39, bat_dau=bat_dau)
d_kd, s_kd = c39('Bắt đầu từ cung Ngọ, kể là năm Tý')
d_td, s_td = c39('Thí dụ: Tiểu hạn năm Mùi, Lưu Thiên Khốc tại cung Hợi')
d_q1, s_q1 = c39('(1) Lưu Thái Tuế, Lưu Tang Môn, Lưu Bạch Hổ')
L39 = open(os.path.join(RAW, *HV, F39), encoding='utf-8').read()
d_tq2 = next(i + 1 for i, l in enumerate(L39.splitlines()) if l.strip().startswith('Lưu Thái Tuế tại cung nào, Lưu Tang Môn sau đó hai cung'))
s_tq2 = khoi_dong(*HV, F39, dong=d_tq2, bat_dau='Lưu Thái Tuế tại cung nào', ket_thuc_dong=d_tq2 + 1)
d_td1, s_td1 = c39('Thí dụ: Tiểu hạn năm Mùi, Lưu Thái Tuế tại cung Mùi')
d_loc, s_loc = c39('Để tìm Lưu Lộc Tồn, phải biết rõ tên của năm xem Hạn')
d_kd2, s_kd2 = c39('Lưu Kình Dường tại cung đằng trước cung có Lưu Lộc Tồn')
d_td2, s_td2 = c39('Thí dụ: Tiểu hạn năm Ất Mùi, Lưu Lộc Tồn tại cung Mão')
d_ma, s_ma = c39('Để tìm Lưu Thiên Mã, phải biết rõ tên của năm xem Hạn')
d_td3, s_td3 = c39('Thí dụ: Tiểu hạn năm Tý, Lưu Thiên Mã tại cung Dần')

# bảng Chương 39 so máy với bảng engine đã có
than39 = L39[L39.index('(1) Lưu Thái Tuế'):L39.index('(Dẫn theo trang')]
bang_loc39 = {r[0]: r[1] for r in bang_bang(than39[than39.index('Để tìm Lưu Lộc Tồn'):than39.index('(4) Lưu Thiên Mã')]) if len(r) == 2 and r[0] != 'Năm Xem Hạn'}  # bỏ dòng tiêu đề cột
bang_ma39 = {r[0]: r[1] for r in bang_bang(than39[than39.index('Để tìm Lưu Thiên Mã'):]) if len(r) == 2 and r[0] != 'Năm Xem Hạn'}
TH = doc('tieu-han-luu-dieu.json')
LD = {x['ten']: x for x in TH['luuDieu']['danhSach']}
loc = LD['Lưu Lộc']['ma']
for k, v in bang_loc39.items():
    for c in [x.strip() for x in re.split('[,–-]', k) if x.strip()]:
        assert loc[c] == v, (c, v, loc[c])
# Kình = cung đằng trước (thuận +1), Đà = đằng sau (−1)
assert LD['Lưu Kình']['khoiTu'] == 'Lưu Lộc' and LD['Lưu Kình']['cach'] == 1 and LD['Lưu Đà']['khoiTu'] == 'Lưu Lộc' and LD['Lưu Đà']['cach'] == -1, 'Kình/Đà'
ma_ld = LD['Lưu Mã']['ma'] if 'ma' in LD['Lưu Mã'] else {c: v for nhom, v in LD['Lưu Mã']['maNhomChi'].items() for c in nhom.split(' ')}
for k, v in bang_ma39.items():
    for c in [x.strip() for x in re.split('[–-]', k) if x.strip()]:
        assert ma_ld[c] == v, (c, v, ma_ld[c])
assert thu_tu['Thái Tuế'] == 0 and thu_tu['Tang Môn'] == 2 and thu_tu['Bạch Hổ'] == 8, thu_tu
assert LD['Lưu Kình']['tenHan'] and '流' in LD['Lưu Kình']['tenHan']

# Phong Nguyên: Lưu Tuần, Lưu Triệt
F_PN = 'cach-xem-dai-han-tieu-han-trong-tu-vi.txt'
URL_PN = 'https://hocvienlyso.org/cach-xem-dai-han-tieu-han-trong-tu-vi.html'
NGUON_PN = f'trang Việt — hocvienlyso.org "Cách xem đại hạn, tiểu hạn, nguyệt hạn, mệnh hạn trong tử vi" (Phong Nguyên) ({URL_PN}), tải 2026-12-27 10:59 +0700; bản lưu: docs/tham-khao/raw/tu-vi-giao-trinh/hocvienlyso.org/{F_PN}'
d_pn, s_pn = dong_raw(*HV, F_PN, bat_dau='Sau hết, ngoài các phi tinh kể trên')
m_pn = re.search(r'tỷ dụ như năm nay (\S+?) (\S+?) thì Tuần ở (\S+?) (\S+?) và Triệt ở (\S+?) (\S+?)\)', s_pn)
assert m_pn, s_pn[:120]
nam_vd, chi_nam_vd, t1, t2, tr1, tr2 = m_pn.groups()
# thí dụ: Tuần = tuần không của can chi năm; Triệt = cặp chi theo can năm (bảng cổ thư 安截路空亡诀)
assert [t1, t2] == tuan_khong_engine(nam_vd, chi_nam_vd), (nam_vd, chi_nam_vd, t1, t2)
assert [tr1, tr2] == [BANG_JL[nam_vd], BANG_KV[nam_vd]], (nam_vd, tr1, tr2)

LUU_TINH = {
    'source': (
        'Lưu tinh truyền thống Việt (các sao lưu động của năm xem hạn — không có trong iztro và cổ thư Toàn Thư, chỉ có ở giáo trình Việt): '
        f'Lưu Thiên Khốc, Lưu Thiên Hư theo Chương 39 (hocvienlyso.org, dẫn theo huyenhocvadoisong.com; bản lưu docs/tham-khao/raw/tu-vi-giao-trinh/hocvienlyso.org/{F39}, dòng {d_kd}, {d_td}); '
        f'Lưu Tuần, Lưu Triệt theo Phong Nguyên (hocvienlyso.org; bản lưu …/{F_PN}, dòng {d_pn}) — bảng Lưu Triệt lấy từ 安截路空亡诀 cổ thư vì nguồn Việt chỉ nêu cách an "như cách thông thường" kèm một thí dụ. '
        'Mục xacNhan: bảng của Chương 39 cho Lưu Lộc Tồn, Lưu Kình Dương, Lưu Đà La, Lưu Thiên Mã, Lưu Thái Tuế, Lưu Tang Môn, Lưu Bạch Hổ đã SO MÁY khớp với các lưu diệu và vòng Thái Tuế engine đã có. '
        'Sinh bởi packages/engine/scripts/bo-sung-tu-vi-dot3.py — khẩu quyết cắt bằng chương trình từ file raw.'
    ),
    'danhSach': [
        {
            'ten': 'Lưu Thiên Khốc', 'tenHan': '天哭', 'anTheo': 'chi năm', 'khoi': 'Ngọ', 'chieu': 'nghịch',
            'khoQuyet': f'{s_kd} — (Lưu Thiên Khốc: đếm NGHỊCH)',
            'nguon': f'{NGUON_39} — dòng {d_kd}',
            'cachTinh': 'Từ cung Ngọ kể là năm Tý, đếm theo chiều NGHỊCH đến cung có tên chi của năm xem (Tý = Ngọ, Sửu = Tỵ, Dần = Thìn, …) — cùng bảng với sao Thiên Khốc bản mệnh (Bài 13), tra theo chi NĂM XEM.',
            'viDu': f'Nguồn: 「{s_td}」',
            'ghiChu': 'iztro không có sao lưu này. Cùng công thức với sao Thiên Khốc bản mệnh của engine (khớp bảng "Cách an sao lá số Tử Vi trên giấy": 天哭 Tý→Ngọ, Sửu→Tỵ, …).',
        },
        {
            'ten': 'Lưu Thiên Hư', 'tenHan': '天虚', 'anTheo': 'chi năm', 'khoi': 'Ngọ', 'chieu': 'thuận',
            'khoQuyet': f'{s_kd} — (Lưu Thiên Hư: đếm THUẬN)',
            'nguon': f'{NGUON_39} — dòng {d_kd}',
            'cachTinh': 'Từ cung Ngọ kể là năm Tý, đếm theo chiều THUẬN đến cung có tên chi của năm xem (Tý = Ngọ, Sửu = Mùi, Dần = Thân, …) — cùng bảng với sao Thiên Hư bản mệnh (Bài 13), tra theo chi NĂM XEM.',
            'viDu': f'Nguồn: 「{s_td}」',
            'ghiChu': 'iztro không có sao lưu này. Cùng công thức với sao Thiên Hư bản mệnh của engine.',
        },
        {
            'ten': 'Lưu Tuần', 'tenHan': '旬空', 'anTheo': 'tuần năm',
            'khoQuyet': s_pn,
            'nguon': f'{NGUON_PN} — dòng {d_pn}',
            'cachTinh': 'An như Tuần Không bản mệnh nhưng theo tuần của CAN CHI NĂM XEM: 2 cung kế tiếp sau can Quý kể từ chi năm xem (旬中空亡 cổ thư 安旬中空亡诀).',
            'viDu': f'Nguồn: năm {nam_vd} {chi_nam_vd} → Tuần ở {t1} {t2}, Triệt ở {tr1} {tr2}',
            'ghiChu': 'Nguồn nói "cách an 2 sao lưu động này cũng như cách thông thường" và nêu 1 thí dụ (đã so máy: khớp công thức Tuần Không). iztro không có sao lưu này.',
        },
        {
            'ten': 'Lưu Triệt', 'tenHan': '截路空亡', 'anTheo': 'can năm', 'ma': {c: f'{BANG_JL[c]} {BANG_KV[c]}' for c in CAN},
            'khoQuyet': f'Việt: {s_pn} ‖ Cổ thư (bảng): {s_jl} {s_jl2}',
            'nguon': f'{NGUON_PN} — dòng {d_pn}',
            'nguonBang': NGUON_JL,
            'cachTinh': 'An như 截路空亡 cổ thư nhưng theo CAN NĂM XEM: 2 cung của cặp chi ứng với can năm xem (甲己申酉宫，乙庚午未宫，丙辛辰巳宫，丁壬寅卯宫，戊癸子丑宫).',
            'viDu': f'Nguồn: năm {nam_vd} {chi_nam_vd} → Triệt ở {tr1} {tr2}',
            'ghiChu': 'Bảng đầy đủ lấy từ 安截路空亡诀 cổ thư (iztro mặc định an đúng bảng này cho bản mệnh); nguồn Việt chỉ nêu cách an "như cách thông thường" + 1 thí dụ (khớp bảng). KHÁC sao Triệt Không mặc định của engine (an theo THÁNG, Bài 15). iztro không có sao lưu này.',
        },
    ],
    'xacNhan': [
        {'kho': 'Lưu Lộc Tồn', 'ketQua': f'Chương 39 bảng theo can năm xem khớp bảng Lưu Lộc của engine {len(bang_loc39)}/8 dòng', 'nguon': f'{NGUON_39} — dòng {d_loc}'},
        {'kho': 'Lưu Kình Dương / Lưu Đà La', 'ketQua': 'Chương 39: Kình ở cung đằng trước Lưu Lộc, Đà ở cung đằng sau = engine (+1 / −1)', 'nguon': f'{NGUON_39} — dòng {d_kd2}, {d_td2}'},
        {'kho': 'Lưu Thiên Mã', 'ketQua': f'Chương 39 bảng theo nhóm chi năm xem khớp bảng Lưu Mã của engine {len(bang_ma39)}/4 dòng', 'nguon': f'{NGUON_39} — dòng {d_ma}, {d_td3}'},
        {'kho': 'Lưu Thái Tuế / Lưu Tang Môn / Lưu Bạch Hổ', 'ketQua': 'Chương 39: Thái Tuế tại chi năm, Tang Môn +2, Bạch Hổ = đối cung Tang Môn (+8) = vòng Thái Tuế lưu niên của engine (thứ tự 0 / 2 / 8) = cổ thư 四飞星诀', 'nguon': f'{NGUON_39} — dòng {d_q1}, {d_tq2}, {d_td1}'},
        {'kho': 'Lưu Xương/Khúc/Khôi/Việt/Mã/Loan/Hỷ/Lộc/Kình/Đà', 'ketQua': 'Trang "Lưu tinh" (Tử vi đẩu số tinh hoa tập thành – Đại Đức Sơn Nhân) kể cùng bộ sao lưu tra theo can chi lưu niên — không có bảng riêng, chỉ xác nhận danh sách', 'nguon': 'giáo trình Việt — hocvienlyso.org "Lưu tinh" (https://hocvienlyso.org/luu-tinh.html), tải 2026-12-27 10:59 +0700; bản lưu: docs/tham-khao/raw/tu-vi-giao-trinh/hocvienlyso.org/luu-tinh.txt'},
    ],
    'khongCoNguon': [
        'Bộ lưu tinh khác của truyền thống Việt (Lưu Tang Hổ ngoài 3 sao trên, lưu thái tuế theo tiểu hạn…) chỉ ở dạng văn luận, không có bảng an riêng.',
        'Lưu nhật, lưu thời: Chương 9 và cổ thư không nêu phép tính.',
    ],
}
TH['luuTinhViet'] = LUU_TINH
TH['source'] = them_chu(TH['source'], 'Đợt 3 (27/12/2026): thêm khóa luuTinhViet (Lưu Thiên Khốc, Lưu Thiên Hư, Lưu Tuần, Lưu Triệt) — sinh bởi packages/engine/scripts/bo-sung-tu-vi-dot3.py.', dau_cach=' ')
ghi('tieu-han-luu-dieu.json', TH)
# ═════════════════════ (5) NẠP KẾT QUẢ NGHIÊN CỨU ĐỢT 3 (docs/tham-khao/tu-vi-nguon-dot3.json) ═════════════════════
# Mỗi trích trong file nghiên cứu là chuỗi con nguyên văn của bản thảo; ở đây cắt lại TỪ BẢN THẢO theo số dòng, kiểm khớp với trích,
# kiểm lại mọi thí dụ bằng công thức, rồi mới ghi vào data.
print('(5) nạp nghiên cứu đợt 3: lưu đại hạn · lưu tinh nguồn thứ hai · tháng nhuận / lưu nhật / lưu thời')
F_NC3 = os.path.join(ROOT, 'docs', 'tham-khao', 'tu-vi-nguon-dot3.json')
NC3 = json.load(open(F_NC3, encoding='utf-8'))['mucTieu']
KHONG_TRANG = lambda s: re.sub(r'\s+', ' ', s).strip()


def nguon_nc3(muc, raw_chua, chuoi):
    """Một nguồn trong mục `muc` của file nghiên cứu: raw chứa `raw_chua`, trích chứa `chuoi` (sau khi bỏ khoảng trắng)."""
    kq = [n for n in NC3[muc]['nguon'] if raw_chua in n['raw'] and KHONG_TRANG(chuoi) in KHONG_TRANG(' '.join(n['trich']) if isinstance(n['trich'], list) else n['trich'])]
    assert len(kq) == 1, f'{muc}/{raw_chua}: cần đúng 1 nguồn chứa "{chuoi}", thấy {len(kq)}'
    return kq[0]


def khoi_tu_nc3(n, bat_dau, ket_thuc_dong=None):
    """Khối nguyên văn của nguồn nghiên cứu `n`: từ chỗ `bat_dau` (tìm trong ±2 dòng quanh số dòng ghi) tới dòng kết (mặc định: số ghi thứ hai);
    các dòng ghép bằng một dấu cách. Kiểm trích của nghiên cứu và khối này khớp nhau (sau khi bỏ khoảng trắng)."""
    phan = tuple(n['raw'].split('/')[1:])
    L = open(os.path.join(RAW, *phan), encoding='utf-8').read().splitlines()
    so = [int(x) for x in re.findall(r'\d+', str(n['dong']))]
    a, b_ = so[0], ket_thuc_dong or (so[1] if len(so) > 1 else so[0])
    vi_tri = None
    for i in range(max(1, a - 2), min(len(L), a + 3) + 1):
        if bat_dau in KHONG_TRANG(L[i - 1]):
            vi_tri = i
            break
    assert vi_tri is not None, f'{phan[-1]}: không thấy "{bat_dau}" gần dòng {a}'
    khoi = KHONG_TRANG(' '.join(L[vi_tri - 1:b_]))
    khoi = khoi[khoi.index(KHONG_TRANG(bat_dau)):]
    trich = KHONG_TRANG(' '.join(n['trich']) if isinstance(n['trich'], list) else n['trich'])
    assert khoi in trich or trich in khoi, f'{n["raw"]}: khối dòng {vi_tri}–{b_} không khớp trích nghiên cứu'
    return khoi


def dan_nguon(n):
    return f"{n['ten']} ({n['url']}; bản lưu: docs/tham-khao/{n['raw']}, dòng {n['dong']}; sha256 {str(n.get('sha256', ''))[:12]}…)"


def vi_tri_luu_dai_han(g, k, duong_am):
    """Công thức kiểm (cùng công thức engine): g = chỉ số chi cung gốc; k = năm thứ k (1..10); duong_am = dương nam / âm nữ."""
    x = (g + 6) % 12
    s = 1 if duong_am else -1
    if k == 1:
        return g
    if k in (2, 4):
        return x
    if k == 3:
        return (x - s) % 12
    return (x + s * (k - 4)) % 12


# ── (5a) dai-han-luu-nien.json — LUU ĐẠI HẠN ──
LDH = NC3['luuDaiHan']
n_tan_bien = nguon_nc3('luuDaiHan', 'lyso.vn/xin-hoi-ve-cach-tinh-dai-han-va-tieu-han-t38768', 'Muốn lưu đại hạn, phải xem số ghi ở cung gốc')
n_vd_sach = nguon_nc3('luuDaiHan', 'lyso.vn/xin-hoi-ve-cach-tinh-dai-han-va-tieu-han-t38768', 'Thí dụ : Dương Nam, Mộc Tam Cục')
n_anh_viet = nguon_nc3('luuDaiHan', 'tuvi.cohoc.net/xet-ve-dai-tieu-han', 'Khởi tính từ cung của Đại Hạn')
n_ch7 = nguon_nc3('luuDaiHan', 'hocvienlyso.org/chuong-7-luu-dai-han.txt', 'Cung đã ghi đại hạn, gọi là cung gốc')
n_hhvn = nguon_nc3('luuDaiHan', 'huyenhocvietnam.vn/cac-buoc-luan-doan-la-so-tu-vi-kinh-dien-nhat', 'Ngoài cách xem các đại vận 10 năm')
n_tieu_van = nguon_nc3('luuDaiHan', 'sonchu.vn/chuong-17-tieu-van', 'Tiểu Vận Của Đại Vận')
n_nghi_van = nguon_nc3('luuDaiHan', 'lyso.vn/ban-ve-luu-dai-han-man-thu', 'Cái gọi là lưu đại hạn')
kq_luu_dai_han = [
    khoi_tu_nc3(n_tan_bien, '"...Muốn lưu đại hạn', 259),
    khoi_tu_nc3(n_vd_sach, '......Thí dụ : Dương Nam', 337),
    khoi_tu_nc3(n_anh_viet, 'Khởi tính từ cung của Đại Hạn', 108),
    khoi_tu_nc3(n_ch7, 'Cung đã ghi đại hạn', 148),
    khoi_tu_nc3(n_hhvn, 'Ngoài cách xem các đại vận 10 năm', 232),
    khoi_tu_nc3(n_tieu_van, 'III. Tiểu Vận Của Đại Vận', 182),
    khoi_tu_nc3(n_nghi_van, 'Cái gọi là lưu đại hạn', 86),
]
# kiểm TRỰC TIẾP từ chữ của nguồn (không qua bảng nghiên cứu): Anh Việt — hai chuỗi tuổi → cung; sách Tân Biên — hai điểm cuối
L_AV = open(os.path.join(RAW, 'tu-vi-dot3', 'tuvi.cohoc.net', 'xet-ve-dai-tieu-han.txt'), encoding='utf-8').read()
def _chi_nguon(t, c):
    return int(t), re.sub(r'\s*[(（].*$', '', c.strip()).replace('Tị', 'Tỵ').rstrip('，,.…')
chuoi_am = dict(_chi_nguon(t, c) for t, c in re.findall(r'(\d+) tuổi tại (?:cung )?(\S+)', L_AV) if 52 <= int(t) <= 57)          # Kỷ Mùi, 52→Thân … 57→Tý (âm nam)
chuoi_duong = dict(_chi_nguon(t, c) for t, c in re.findall(r'(\d+) tuổi (?:lại )?ở ([^,，（]+?)[,，（]', L_AV) if 22 <= int(t) <= 27)  # Canh Dần dương nam, 22→Tuất … 27→Ngọ
assert len(chuoi_am) == 6 and len(chuoi_duong) == 6, (chuoi_am, chuoi_duong)
for t, c in chuoi_am.items():
    assert CHI[vi_tri_luu_dai_han(CHI.index('Thân'), t - 52 + 1, False)] == c, (t, c)
for t, c in chuoi_duong.items():
    assert CHI[vi_tri_luu_dai_han(CHI.index('Tuất'), t - 22 + 1, True)] == c, (t, c)
L_TB = open(os.path.join(RAW, 'tu-vi-dot3', 'lyso.vn', 'xin-hoi-ve-cach-tinh-dai-han-va-tieu-han-t38768.txt'), encoding='utf-8').read()
m1 = re.search(r'trở lại cung xung chiếu là 26,\s*tiến lên 1 cung theo chiều thuận là 27,\s*vậy lưu đại hạn nă 27 tuổi tại cung (\S+)', L_TB)
m2 = re.search(r'lùi xuống 1 cung theo chiều nghịch là 38,\s*vậy lưu đại hạn năm 38 tại cung (\S+)', L_TB)
assert m1 and CHI[vi_tri_luu_dai_han(CHI.index('Thìn'), 27 - 23 + 1, True)].lower() == m1.group(1).lower() and m2 and CHI[vi_tri_luu_dai_han(CHI.index('Dậu'), 38 - 34 + 1, False)].lower() == m2.group(1).lower(), (m1 and m1.group(1), m2 and m2.group(1))
# kiểm lại MỌI thí dụ bằng công thức (bảng nghiên cứu)
THI_DU = []
so_gia_tri = so_khop = 0
# thứ tự 12 cung trên địa bàn là cố định (Mệnh → Huynh Đệ → Phu Thê … đi NGƯỢC chiều chi): khoảng cách (theo chiều TÍN CHI) từ Huynh Đệ
LECH_TEN_CUNG = {'Huynh Đệ': 0, 'Mệnh': 1, 'Phụ Mẫu': 2, 'Phúc': 3, 'Điền': 4, 'Quan': 5, 'Nô': 6, 'Thiên Di': 7, 'Tật Ách': 8, 'Tài Bạch': 9}
for eid, e in LDH['thiDuKiemDuoc']['chiTiet'].items():
    goc = CHI.index(e['goc']) if e['goc'] in CHI else LECH_TEN_CUNG[e['goc']]
    mâu_thuẫn = 'NGUỒN MÂU THUẪN' in e['nguon']
    if 'chiTiet' in e:  # giá trị là TÊN CUNG (tương đối với cung gốc Huynh Đệ): thứ tự cung trên địa bàn là cố định
        assert all(r['k'] == r['tuổi'] - min(x['tuổi'] for x in e['chiTiet']) + min(x['k'] for x in e['chiTiet']) for r in e['chiTiet']), eid  # k = năm thứ k của đại hạn
        tuoi_goc = min(r['tuổi'] - r['k'] for r in e['chiTiet']) + 1  # tuổi mụ của năm thứ nhất
        ket_qua = {str(r['tuổi']): r['nguon'] for r in e['chiTiet']}
        ds_ok = [vi_tri_luu_dai_han(goc, r['k'], e['duongNamAmNu']) == LECH_TEN_CUNG[r['nguon']] for r in e['chiTiet']]
        assert ds_ok == [r['khop'] for r in e['chiTiet']], eid
        loai = 'tên cung (khoảng cách theo chiều TÍN CHI từ cung gốc Huynh Đệ: Mệnh +1, Phụ Mẫu +2, Phúc +3, Điền +4, Quan +5, Nô +6, Thiên Di +7, Tật Ách +8, Tài Bạch +9)'
    else:  # giá trị là CHI
        if mâu_thuẫn:  # bảng "bang" của nguồn mâu thuẫn trong nghiên cứu là bảng TÍNH THEO QUY TẮC — lấy giá trị thật từ chữ của nguồn
            L_SC = open(os.path.join(RAW, 'tu-vi-dot3', 'sonchu.vn', 'chuong-17-tieu-van.txt'), encoding='utf-8').read()
            bang = {t: c for t, c in re.findall(r'(\d+) tuổi thì lưu niên đại hạn ở cung (\S+)', L_SC)}
            assert len(bang) == 5, bang
        else:
            bang = {str(t): c for t, c in e['bang'].items()}
        tuoi_goc = min(int(t) for t in bang) if not mâu_thuẫn else 23  # đại vận 23–32 (ghi trong nguồn)
        ket_qua = bang
        ds_ok = [vi_tri_luu_dai_han(goc, int(t) - tuoi_goc + 1, e['duongNamAmNu']) == CHI.index(c) for t, c in bang.items()]
        if mâu_thuẫn:  # ví dụ đi theo chiều của nhóm DƯƠNG nam / âm nữ (5/5) dù can năm sinh Ất là âm
            assert all(vi_tri_luu_dai_han(goc, int(t) - tuoi_goc + 1, not e['duongNamAmNu']) == CHI.index(c) for t, c in bang.items())
        loai = 'chi'
    so_gia_tri += len(ds_ok)
    so_khop += sum(ds_ok)
    if not mâu_thuẫn:
        assert all(ds_ok), (eid, ds_ok)
    else:
        assert sum(ds_ok) == 3 and len(ds_ok) == 5, (eid, ds_ok)
    THI_DU.append({'id': eid, 'nguon': e['nguon'], 'goc': e['goc'], 'duongNamAmNu': e['duongNamAmNu'], 'tuoiGoc': tuoi_goc, 'khop': f'{sum(ds_ok)}/{len(ds_ok)}',
                   'bang': ket_qua, 'loaiGiaTri': loai, 'trangThai': 'nguồn mâu thuẫn (ví dụ lệch quy tắc)' if mâu_thuẫn else 'khớp'})
    if mâu_thuẫn:
        THI_DU[-1]['ghiChu'] = LDH['thiDuKiemDuoc']['tong']
assert so_khop == so_gia_tri - 2, (so_khop, so_gia_tri)  # chỉ 2 giá trị lệch: 2 tuổi của ví dụ mâu thuẫn E7 (25, 27)
# Ảnh sách gốc (loạn đồ thí dụ 1, 2) — mô tả bằng mắt, không so máy được
ANH = [{'ten': n['ten'], 'url': n['url'], 'raw': 'docs/tham-khao/' + n['raw'], 'sha256': n.get('sha256'), 'moTa': n['trich'], 'nguonTrich': 'ảnh — đọc bằng mắt, có thể sai'}
       for n in LDH['nguon'] if n.get('loai') == 'ảnh']
DH = doc('dai-han-luu-nien.json')
DH['luuDaiHan'] = {
    'ten': 'Lưu đại hạn (Lưu Niên Đại Hạn)', 'han': LDH['han'],
    'hanGhiChu': LDH['hanGhiChu'],
    'trangThai': LDH['trangThai'],
    'congThuc': LDH['pseudoCode'],
    'cachTinh': ('Năm thứ nhất của đại hạn = cung gốc; năm thứ 2 = cung XUNG CHIẾU của cung gốc; năm thứ 3: dương nam / âm nữ LÙI một cung, '
                 'âm nam / dương nữ TIẾN một cung; năm thứ 4 = trở lại cung xung chiếu; năm thứ 5–10 cứ mỗi năm một cung theo chiều thuận '
                 '(dương nam / âm nữ) hoặc nghịch (âm nam / dương nữ), năm thứ 10 về lại cung gốc.'),
    'khoQuyet': kq_luu_dai_han,
    'bang': LDH['bang'],
    'thiDu': THI_DU,
    'anh': ANH,
    'nguon': [{'ten': n['ten'], 'url': n['url'], 'raw': 'docs/tham-khao/' + n['raw'], 'dong': n.get('dong'), 'sha256': n.get('sha256'), 'revid': n.get('revid')} for n in LDH['nguon']],
    'ghiChu': LDH['ghiChu'],
    'ghiChuEngine': 'Truyền thống Việt (Tử Vi Đẩu Số Tân Biên — Vân Đằng Thái Thứ Lang); iztro không có phép này; cổ thư Wikisource đã lưu không có. Xem mucTieu.luuDaiHan.ghiChu.',
}
DH['source'] = them_chu(DH['source'], 'Đợt 3 (27/12/2026): thêm khóa luuDaiHan — lưu đại hạn theo truyền thống Việt (5 nguồn văn bản đồng nhất; 29/29 giá trị của 6 thí dụ khớp công thức; 1 thí dụ mâu thuẫn được ghi lại) — sinh bởi packages/engine/scripts/bo-sung-tu-vi-dot3.py.', dau_cach=' ')
ghi('dai-han-luu-nien.json', DH)

# ── (5b) tieu-han-luu-dieu.json — lưu tinh truyền thống Việt: nguồn thứ hai + cổ thư đối chiếu ──
LTV = NC3['luuTinhViet']
n_laso_q = nguon_nc3('luuTinhViet', 'lasotuvi.com.vn/y-nghia-cac-sao-luu-nien', 'Những sao nào an theo Địa chi năm sinh')
n_laso_th = nguon_nc3('luuTinhViet', 'lasotuvi.com.vn/y-nghia-cac-sao-luu-nien', 'Sao Lưu Tang Môn, Lưu Bạch Hổ')
n_laso_kh = nguon_nc3('luuTinhViet', 'lasotuvi.com.vn/y-nghia-cac-sao-luu-nien', 'Sao Lưu Thiên Hư, Lưu Thiên Khốc')
n_ct_kh = nguon_nc3('luuTinhViet', 'zi-wei-dou-shu-quan-shu-juan-2', '安天哭天虚星诀')
n_ct_tq = nguon_nc3('luuTinhViet', 'zi-wei-dou-shu-quan-shu-juan-2', '安丧门白虎吊客官府四飞星诀')
n_qj_tk = nguon_nc3('luuTinhViet', 'zi-wei-dou-shu.wiki.txt', '起天哭例')
n_ly_can = nguon_nc3('luuTinhViet', 'lyso.vn/xin-cac-bac-chi-giup-em-ve-sao-luu-tuan-triet-t5812', 'Một số ng lưu tuần triệt theo Can')
n_ly_vd = nguon_nc3('luuTinhViet', 'lyso.vn/xin-cac-bac-chi-giup-em-ve-sao-luu-tuan-triet-t5812', 'ví dụ: năm 2010')
n_tp = nguon_nc3('luuTinhViet', 'thangpham.free.fr/an-la-so-tu-vi.txt', 'Triệt Không')
# kiểm công thức lưu tinh theo chi năm xem bằng bảng nghiên cứu (12 chi × 5 sao)
BANG_LT = LDH and LTV['bang'][next(k for k in LTV['bang'] if k.startswith('Lưu Thái Tuế'))]
for chi_nam, gt in BANG_LT.items():
    y = CHI.index(chi_nam)
    assert gt['Lưu Thái Tuế'] == chi_nam and gt['Lưu Tang Môn'] == CHI[(y + 2) % 12] and gt['Lưu Bạch Hổ'] == CHI[(y + 8) % 12], chi_nam
    assert gt['Lưu Thiên Khốc'] == CHI[(6 - y) % 12] and gt['Lưu Thiên Hư'] == CHI[(6 + y) % 12], chi_nam
# thí dụ lasotuvi: 2024 (Thìn) → Tang Môn Ngọ, Bạch Hổ Tý; năm Mão → Thiên Khốc Mão
assert CHI.index('Ngọ') == (CHI.index('Thìn') + 2) % 12 and CHI.index('Tý') == (CHI.index('Thìn') + 8) % 12 and (6 - CHI.index('Mão')) % 12 == CHI.index('Mão')
TH = doc('tieu-han-luu-dieu.json')
xac_nhan_moi = [
    {'kho': 'Lưu Tang Môn / Lưu Bạch Hổ (nguồn thứ hai)', 'ketQua': 'lasotuvi.com.vn: năm 2024 (Thìn) → Lưu Tang Môn Ngọ, Lưu Bạch Hổ Tý = Chương 39 = công thức (chi năm +2 / +8) = cổ thư 四飞星诀', 'nguon': dan_nguon(n_laso_th), 'trich': khoi_tu_nc3(n_laso_th, 'Sao Lưu Tang Môn, Lưu Bạch Hổ', 67)},
    {'kho': 'Lưu Thiên Khốc / Lưu Thiên Hư (nguồn thứ hai)', 'ketQua': 'lasotuvi.com.vn: từ Ngọ kể Tý, Thiên Khốc đếm NGHỊCH, Thiên Hư đếm THUẬN; năm Mão → Thiên Khốc Mão = Chương 39 = cổ thư 安天哭天虚星诀「哭逆巳兮虚顺未」(phép nguyên mệnh, cùng hướng)', 'nguon': dan_nguon(n_laso_kh), 'trich': khoi_tu_nc3(n_laso_kh, 'Sao Lưu Thiên Hư, Lưu Thiên Khốc', 83) + ' ‖ ' + khoi_tu_nc3(n_ct_kh, "'''安天哭天虚星诀'''", 116)},
    {'kho': 'Lưu Bạch Hổ (cổ thư)', 'ketQua': '《紫微斗數全書》卷二 安丧门白虎吊客官府四飞星诀: 「流年太岁前二位是丧门…丧门对照安白虎」 — nói về TRỌNG NĂM LƯU NIÊN, khớp +2 / +8; 《紫微斗數》(全集) 順排流年例 đếm 太歲 = 1 … 白虎 = 9 (tức +8)', 'nguon': dan_nguon(n_ct_tq), 'trich': khoi_tu_nc3(n_ct_tq, "'''安丧门白虎吊客官府四飞星诀'''", 143)},
    {'kho': 'Dị bản 天哭 của 《紫微斗數》(全集)', 'ketQua': '起天哭例「與本人生年生年相合，安哭。子與丑合，如子年生人，丑上安哭」 — phép KHÁC (lục hợp với chi năm), chỉ ở bản 全集; engine không theo', 'nguon': dan_nguon(n_qj_tk), 'trich': khoi_tu_nc3(n_qj_tk, '起天哭例', 243)},
    {'kho': 'Lưu Tuần / Lưu Triệt — hai cách', 'ketQua': 'Triệt theo CAN năm xem (Phong Nguyên; cổ thư 安截路空亡诀; thangpham bảng Triệt Không theo can tuổi; bài lyso) vs. giáo trình Bài 15 an theo THÁNG (đã ghi ở ghiChu Lưu Triệt). Bài lyso 2010 (Canh Dần) ghi "Lưu Tuần ở Thân-Dậu, Lưu Triệt ở Ngọ-Mùi" — lệch bảng 旬中空亡 (Canh Dần thuộc tuần Giáp Thân → Ngọ-Mùi): giá trị KHÔNG khớp duy nhất (1/19); bài khác cùng chủ đề ghi Canh Dần "tuần triệt đồng cung ở ngọ mùi" — khớp 截路空亡, không khớp 旬中空亡.', 'nguon': dan_nguon(n_ly_vd), 'trich': khoi_tu_nc3(n_ly_vd, 'ví dụ: năm 2010', 223) + ' ‖ ' + khoi_tu_nc3(n_ly_can, 'Một số ng lưu tuần triệt theo Can', 181) + ' ‖ ' + khoi_tu_nc3(n_tp, '| Triệt Không |', 822)},
]
TH['luuTinhViet']['xacNhan'] = [x for x in TH['luuTinhViet']['xacNhan'] if not any(k in x['kho'] for k in ('nguồn thứ hai', '(cổ thư)', 'Dị bản', 'hai cách'))] + xac_nhan_moi
TH['luuTinhViet']['xacNhan'].append({'kho': 'Bảng 12 chi năm xem × 5 lưu tinh', 'ketQua': 'Bảng trong nghiên cứu đợt 3 (docs/tham-khao/tu-vi-nguon-dot3.json → mucTieu.luuTinhViet.bang) khớp công thức 12/12 chi: Thái Tuế = y, Tang Môn = y+2, Bạch Hổ = y+8, Thiên Khốc = 6−y, Thiên Hư = 6+y.', 'nguon': dan_nguon(n_laso_q)})
TH['luuTinhViet']['khongCoNguon'] = [
    'Cổ thư chỉ có phép cho NGUYÊN MỆNH (论本生年); tiền tố "Lưu" là cách gọi của giáo trình Việt. Từ khóa 流曜/流空/流截/流年天空 không gặp trong 2 wikitext đã lưu.',
    'Lưu Bạch Hổ: ngoài Chương 39 + lasotuvi còn tuvihiendai.vn ("luôn xung chiếu với Lưu Tang Môn") và 2 bài lyso (Canh Tý → Thân; Canh Dần → Tuất). Lưu Thiên Hư: không có thí dụ lưu ở nguồn nào khác lasotuvi.',
    'Lưu Tuần: 1 bài đăng lệch (lyso t5812: Canh Dần ghi Tuần ở Thân-Dậu) — xem xacNhan.',
    'Lưu nhật / lưu thời: xem dau-quan-luu-thang.json → luuNhatLuuThoi.',
]
TH['luuTinhViet']['ghiChuDot3'] = LTV['ghiChu']
TH['source'] = them_chu(TH['source'], 'Đợt 3 (bổ sung): nguồn thứ hai cho lưu tinh Việt (lasotuvi.com.vn, cổ thư 卷二 安天哭天虚星诀 / 四飞星诀) — nạp từ docs/tham-khao/tu-vi-nguon-dot3.json.', dau_cach=' ')
ghi('tieu-han-luu-dieu.json', TH)

# ── (5c) dau-quan-luu-thang.json — tháng nhuận (2 cách) + lưu nhật / lưu thời ──
DQ = NC3['dauQuanBienThe']
n_tnh = nguon_nc3('dauQuanBienThe', 'ab.newdu.com/ziwei-pai-pan-fang-fa', '闰月的处理')
n_tnh2 = nguon_nc3('dauQuanBienThe', 'ziweicn.com/ziweidoushujingcheng-006', '闰月的处理')
n_lnt = nguon_nc3('dauQuanBienThe', 'lichngaytot.com/cac-buoc-lap-la-so-tu-vi', 'tháng nhuận')
n_ld = nguon_nc3('dauQuanBienThe', 'ab.newdu.com/ziwei-pai-pan-fang-fa', '定流日')
n_c10 = nguon_nc3('dauQuanBienThe', 'hocvienlyso.org/chuong-10-luu-nhat-han', 'Bắt đầu kể ngay cung đó là mồng một')
n_lnt2 = nguon_nc3('dauQuanBienThe', 'hocvienlyso.org/luu-nguyet-luu-nhat-luu-thoi', 'Quy tắc an Đấu quân')
n_thoi_han = nguon_nc3('dauQuanBienThe', 'lichngaytot.com/cac-buoc-lap-la-so-tu-vi', 'Cách tính Thời hạn')
# thí dụ kiểm được: lichngaytot (tháng 5, giờ Dần, tiểu hạn Tý → tháng 1 ở Tuất) và phi tinh mạn đàm 10 (lưu niên mệnh Dậu, tháng 9, giờ Hợi → Tý)
for e in DQ['thiDuKiemDuoc']['chiTiet']:
    assert e['khop'] and e['cacThang'][next(iter(e['cacThang']))] == e['nguon'], e
THANG_NHUAN = {
    'cacCach': [
        {'ten': 'Chia đôi tháng nhuận (上半月归上月，下半月归下月)', 'moTa': '《紫微斗数精成》: khi tính 斗君流月 gặp tháng nhuận thì chia đôi — mùng 1 (giờ Tý) → 15 (giờ Hợi) tính là tháng trước; 16 → 30 tính là tháng sau.', 'nguon': dan_nguon(n_tnh), 'trich': khoi_tu_nc3(n_tnh, '６、闰月的处理', 42) + ' ‖ (bản khác) ' + khoi_tu_nc3(n_tnh2, '６、闰月的处理', 31), 'cheDoEngine': 'nửa tháng (thangNhuan.cheDo "nửa tháng": sinh sau ngày 15 → tháng sinh +1)'},
        {'ten': 'Coi tháng nhuận là MỘT tháng', 'moTa': 'lichngaytot.com: "tháng nhuận … vẫn coi là 1 tháng, không phân biệt tháng trước hay tháng sau".', 'nguon': dan_nguon(n_lnt), 'trich': khoi_tu_nc3(n_lnt, 'Lưu ý: Trong lá số', 89), 'cheDoEngine': 'theo số tháng (mặc định)'},
    ],
    'ghiChu': 'Hai cách KHÁC NHAU — engine mặc định "theo số tháng" (khớp iztro fixLeap=false) và tùy chọn "nửa tháng" (khớp iztro fixLeap=true); xem thang-nhuan.json.',
}
DQ3 = doc('dau-quan-luu-thang.json')
if CACH_BA:  # cách thứ ba ("thang-sau") do bo-sung-thang-nhuan-dot3.py ghi — đã chụp lại ở đầu script, giữ nguyên khi dựng lại file
    THANG_NHUAN['cacCach'] += CACH_BA
    THANG_NHUAN['ghiChu'] = GHI_CHU_BA or THANG_NHUAN['ghiChu']
DQ3['thangNhuan'] = THANG_NHUAN
DQ3['luuNhatLuuThoi'] = {
    'luuNhat': {'ten': 'Lưu nhật (流日)', 'cachTinh': 'Lấy cung của LƯU THÁNG cần xem kể là mùng 1, rồi thuận chiều, mỗi cung một ngày (mùng 2 cung kế, …); qua 12 ngày lặp lại.', 'nguon': dan_nguon(n_c10) + ' ‖ ' + dan_nguon(n_ld), 'trich': khoi_tu_nc3(n_c10, 'Sau khi đã biết lưu nguyệt hạn', 142) + ' ‖ ' + khoi_tu_nc3(n_ld, '下面介绍推算流月流日流时', 192)},
    'luuThoi': {'ten': 'Lưu thời (流时)', 'cachTinh': 'Lấy cung của LƯU NGÀY kể là giờ Tý, thuận chiều mỗi cung một giờ (giờ Sửu cung kế, …).', 'nguon': dan_nguon(n_ld) + ' ‖ ' + dan_nguon(n_thoi_han), 'trich': khoi_tu_nc3(n_ld, '下面介绍推算流月流日流时', 192) + ' ‖ ' + khoi_tu_nc3(n_thoi_han, '4. Cách tính Thời hạn', 704)},
    'thiDuKiemDuoc': DQ['thiDuKiemDuoc'],
    'nguonDauQuanThem': [dan_nguon(n) for n in (n_lnt2, nguon_nc3('dauQuanBienThe', 'hocvienlyso.org/can-cung-luu-nguyet-luu-nhat', 'Do lưu niên cung mệnh khởi nghịch'))],
    'ghiChu': DQ['ghiChu'] + ' Phép khởi tháng Giêng từ cung DẦN: KHÔNG tìm thấy nguồn chữ (chỉ 2 bài Facebook không tải được) — không nạp.' + (' ' + GC_LNT_4B if GC_LNT_4B else ''),
}
DQ3['source'] = them_chu(DQ3['source'], 'Đợt 3 (bổ sung): nguồn tháng nhuận (2 cách) và lưu nhật / lưu thời — nạp từ docs/tham-khao/tu-vi-nguon-dot3.json.', dau_cach=' ')
ghi('dau-quan-luu-thang.json', DQ3)
print(f'XONG (5): lưu đại hạn {len(kq_luu_dai_han)} khối nguyên văn · thí dụ {sum(t["khop"] == str(len(t["bang"])) + "/" + str(len(t["bang"])) for t in THI_DU)}/{len(THI_DU)} khớp công thức ({so_khop}/{so_gia_tri} giá trị; 2 giá trị lệch thuộc nguồn mâu thuẫn E7) · lưu tinh {len(xac_nhan_moi)} xác nhận mới · tháng nhuận 2 cách · lưu nhật/lưu thời')

print(f'XONG đợt 3: đấu quan dòng {d_tieu_de}–{d_tho}; 截路空亡 dòng {d_jl}, {d_jl2}; 旬中空亡 dòng {d_tk}–{d_tk + 3}; tứ phi tinh dòng {d_ps}–{d_ps3}; lưu tinh {len(LUU_TINH["danhSach"])} sao')
