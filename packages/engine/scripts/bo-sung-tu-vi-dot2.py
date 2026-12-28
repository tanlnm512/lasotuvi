#!/usr/bin/env python3
"""
BỔ SUNG DATA TỬ VI — ĐỢT 2 (27/12/2026): ghép nguồn văn bản đã đối chiếu ở docs/tham-khao/tu-vi-nguon-dot2.json
(bản ghi của bước nghiên cứu: 85 đoạn trích nguyên văn cắt máy từ file raw + bảng so với iztro) vào
packages/engine/data/tu-vi/. Mọi khẩu quyết/bảng trong data được CHÉP BẰNG CHƯƠNG TRÌNH từ file nghiên cứu,
không gõ tay; script dừng ngay khi hai nguồn bất đồng ở ô mà engine chọn.

Việc làm:
  (1) sao-tap-quy.json — điền khoQuyet/nguonGiaoTrinh/ghiChu cho 7 sao còn "chỉ có iztro" (Phi Liêm, Thiên Đức,
      Nguyệt Đức, Niên Giải, Thiên Vu, Thiên Nguyệt, Âm Sát) + thêm sao Lưu Hà (流霞).
  (2) sao-vong-12-cung.json — điền nguồn cho vòng Tướng Tinh + 12 sao của vòng.
  (3) file mới: menh-than-chu.json, do-sang.json, tieu-han-luu-dieu.json.
Chạy: python3 -I packages/engine/scripts/bo-sung-tu-vi-dot2.py
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
F_NG = os.path.join(ROOT, 'docs', 'tham-khao', 'tu-vi-nguon-dot2.json')
TV = os.path.join(ROOT, 'packages', 'engine', 'data', 'tu-vi')
NG = json.load(open(F_NG, encoding='utf-8'))
MT = NG['mucTieu']
CAN = ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý']
CHI = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']
COMMIT = '1a7f2a9e37b0eef91d4928e37aa3c768102a6f39'
NGAY = '27/12/2026 10:39–11:00 GMT+7'


def doc(ten):
    raw = open(os.path.join(TV, ten), encoding='utf-8').read()
    d = json.loads(raw)
    assert raw == json.dumps(d, ensure_ascii=False, indent=2) + '\n', f'{ten}: không đúng định dạng json.dumps(indent=2)+\\n'
    return d


def ghi(ten, d):
    open(os.path.join(TV, ten), 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    print(f'  ghi {ten}')


def muc(tien_to):
    for k, v in MT.items():
        if k.startswith(tien_to):
            return v
    raise SystemExit(f'LỖI: không có mục tiêu bắt đầu bằng "{tien_to}"')


def cac_nguon(m, tien_to):
    """Các nguồn của mục tiêu m có tên CHỨA chuỗi `tien_to` (giữ thứ tự trong file nghiên cứu)."""
    return [n for n in m['nguon'] if tien_to in n['ten']]


def trich(m, tien_to, so=0):
    ds = cac_nguon(m, tien_to)
    if len(ds) <= so:
        raise SystemExit(f'LỖI: không có nguồn thứ {so} có tên chứa "{tien_to}"')
    t = (ds[so].get('trich') or '').strip()
    if not t:
        raise SystemExit(f'LỖI: nguồn "{ds[so]["ten"][:60]}" không có đoạn trích')
    return t


def nguon(m, tien_to, so=0):
    n = cac_nguon(m, tien_to)[so]
    thu_muc = 'tu-vi-co-thu' if n['loai'] == 'cổ thư' else 'tu-vi-giao-trinh'
    return f"{n['loai']} — \"{n['ten']}\" ({n['url']}), truy cập {NGAY}; bản lưu: docs/tham-khao/raw/{thu_muc}/"


def cac_nguon_chuoi(m, tien_to):
    return '\n'.join(nguon(m, tien_to, i) for i in range(len(cac_nguon(m, tien_to))))


def mot_dong(s):
    return ' '.join(s.split())


def gop(*phan):
    return ' ‖ '.join(x for x in phan if x)


# ══════════════════════════ (1) sao-tap-quy.json ══════════════════════════
print('(1) sao-tap-quy.json')
TQ = doc('sao-tap-quy.json')


def sao(ten):
    return next(s for s in TQ['sao'] if s['ten'] == ten)


# ── Phi Liêm (蜚廉) ──
m = muc('7a.')
s = sao('Phi Liêm')
s['khoQuyet'] = gop('ncc.com.tw 安星訣: ' + mot_dong(trich(m, 'ncc.com.tw')),
                    'hocvienlyso Chương 4 (26): ' + mot_dong(trich(m, 'hocvienlyso.org — Chương 4 (26)', 0)),
                    'hocvienlyso Chương 4 (26) diễn nghĩa: ' + mot_dong(trich(m, 'hocvienlyso.org — Chương 4 (26)', 1)))
s['nguonGiaoTrinh'] = gop(cac_nguon_chuoi(m, 'ncc.com.tw'), cac_nguon_chuoi(m, '福山堂'), cac_nguon_chuoi(m, 'hocvienlyso.org — Chương 4 (26)')).replace(' ‖ ', '\n')
s['ghiChu'] = (f"Đợt 2 (27/12/2026): có nguồn văn bản. {m['lechVoiIztro']} {m['ghiChu']} "
               'Trùng tên tiếng Việt với sao 飞廉 của vòng Bác Sĩ (khác chữ Hán).')
for c in CHI:
    assert all(v[c][k] == s['ma'][c] for k in ('ncc', 'fushantang', 'hocvienlyso_Chương4', 'iztro') for v in [m['ma']]), c

def sao_bm(ten):
    """Sao bản mệnh theo tên (phụ tinh hoặc tạp quỹ)."""
    for f in ('sao-phu-tinh.json', 'sao-tap-quy.json'):
        for x in doc(f)['sao']:
            if x['ten'] == ten:
                return x
    raise SystemExit(f'LỖI: không có sao bản mệnh tên {ten}')


def bang_bm(s):
    """Bảng {khóa → chi} của một sao bản mệnh: `ma` → dùng thẳng; `maNhomChi` → mở rộng từng chi; `khoi` + `chieu` → đếm thuận/nghịch từ chi Tý."""
    if 'ma' in s:
        return dict(s['ma'])
    if 'maNhomChi' in s:
        return {c: v for nhom, v in s['maNhomChi'].items() for c in nhom.split(' ')}
    if s['anTheo'] == 'theo sao khác':  # vd Thiên Hỷ = Hồng Loan + 6 cung
        goc = bang_bm(sao_bm(s['khoiTu']))
        return {k: CHI[(CHI.index(v) + s['cach']) % 12] for k, v in goc.items()}
    k = CHI.index(s['khoi'])
    return {c: CHI[(k + i if s['chieu'] == 'thuận' else k - i) % 12] for i, c in enumerate(CHI)}


# ── Thiên Đức / Nguyệt Đức / Niên Giải ──
m = muc('7b.')
CO_THU_TD = trich(m, '紫微斗數全書 卷二')
CAC_NGUON_TD = gop(nguon(m, '紫微斗數全書 卷二'), cac_nguon_chuoi(m, 'Toàn Tập'), cac_nguon_chuoi(m, 'hocvienlyso.org — Cách An Sao'), cac_nguon_chuoi(m, 'hocvienlyso.org — Chương 4 (27)')).replace(' ‖ ', '\n')

s = sao('Thiên Đức')
s['khoQuyet'] = gop('《紫微斗數全書》卷二 安天德月德解神诀: ' + mot_dong(CO_THU_TD),
                    'Toàn Tập (QNB) §56: ' + mot_dong(trich(m, 'Toàn Tập', 0)),
                    'hocvienlyso Chương 4 (27): ' + mot_dong(trich(m, 'hocvienlyso.org — Chương 4 (27)', 0)))
s['nguonGiaoTrinh'] = CAC_NGUON_TD
s['ghiChu'] = ('Đợt 2 (27/12/2026): có cổ thư + giáo trình. Thiên Đức khởi Dậu thuận đến chi năm — cổ thư Wikisource, Toàn Tập §56, bảng hocvienlyso, Chương 4 (27) '
               'khớp bảng engine 12/12 (iztro cũng 12/12).')

s = sao('Nguyệt Đức')
s['khoQuyet'] = gop('Toàn Tập (QNB) §56: ' + mot_dong(trich(m, 'Toàn Tập', 1)),
                    'hocvienlyso Chương 4 (26): "Long Đức khởi Dương Nguyệt khởi Tị" — ' + mot_dong(trich(muc('7a.'), 'hocvienlyso.org — Chương 4 (26)', 0)),
                    'CỔ THƯ KHÁC (engine KHÔNG theo): 《紫微斗數全書》卷二 安天德月德解神诀 — ' + mot_dong(CO_THU_TD))
s['nguonGiaoTrinh'] = CAC_NGUON_TD + '\n' + cac_nguon_chuoi(muc('7a.'), 'hocvienlyso.org — Chương 4 (26)')
s['ghiChu'] = ('Đợt 2 (27/12/2026): có nguồn văn bản. Engine dùng bảng khởi Tỵ (Toàn Tập §56, bảng hocvienlyso Cách An Sao, Chương 4 (26) "Nguyệt khởi Tị", iztro — 12/12). '
               'Cổ thư Wikisource 全書 viết 「月德星从子上起子」 (khởi Tý) → lệch 5 cung so với mọi nguồn khác (0/12) — ghi lại, không theo.')

s = sao('Niên Giải')
s['khoQuyet'] = gop('《紫微斗數全書》卷二 安天德月德解神诀: ' + mot_dong(CO_THU_TD),
                    'hocvienlyso Chương 4 (27): ' + mot_dong(trich(m, 'hocvienlyso.org — Chương 4 (27)', 0)),
                    'Toàn Tập (QNB) §56: ' + mot_dong(trich(m, 'Toàn Tập', 2)))
s['nguonGiaoTrinh'] = CAC_NGUON_TD
s['ghiChu'] = ('Đợt 2 (27/12/2026): có cổ thư + giáo trình. Giải Thần (Niên Giải) khởi Tuất nghịch đến chi năm — cổ thư Wikisource, Toàn Tập §56, bảng hocvienlyso, Chương 4 (27) '
               'khớp bảng engine 12/12 (iztro cũng 12/12).')
for c in CHI:
    td = m['ma'][c]
    bang_td, bang_nd, bang_ng = bang_bm(sao('Thiên Đức')), bang_bm(sao('Nguyệt Đức')), bang_bm(sao('Niên Giải'))
    assert all(td['Thiên Đức'][k] == bang_td[c] for k in ('coThu_Wikisource', 'toanTap_QNB_§56', 'hocvienlyso_CáchAnSao', 'iztro')), c
    assert all(td['Nguyệt Đức'][k] == bang_nd[c] for k in ('toanTap_QNB_§56', 'hocvienlyso_CáchAnSao', 'iztro')), c
    assert td['Nguyệt Đức']['coThu_Wikisource'] != bang_nd[c], c  # cổ thư khởi Tý — lệch 5 cung, đã ghi chú
    assert all(td['Niên Giải (Giải Thần)'][k] == bang_ng[c] for k in ('coThu_Wikisource', 'toanTap_QNB_§56_GiảiThần', 'hocvienlyso_CáchAnSao_GiảiThần', 'iztro')), c

# ── Thiên Vu / Thiên Nguyệt / Âm Sát ──
m = muc('7c.')
CAC_NGUON_TV = gop(cac_nguon_chuoi(m, 'ncc.com.tw'), cac_nguon_chuoi(m, '福山堂'), cac_nguon_chuoi(m, 'hocvienlyso.org — Chương 4 (32)')).replace(' ‖ ', '\n')
for ten, idx, nhan in (('Thiên Vu', 0, '安天巫'), ('Thiên Nguyệt', 1, '安天月'), ('Âm Sát', 2, '安陰煞')):
    s = sao(ten)
    s['khoQuyet'] = gop(f'ncc.com.tw {nhan}: ' + mot_dong(trich(m, 'ncc.com.tw', idx)),
                        f'福山堂 {nhan}: ' + mot_dong(trich(m, '福山堂', idx)),
                        f'hocvienlyso Chương 4 ({32 + idx}): ' + mot_dong(trich(m, 'hocvienlyso.org — Chương 4 (32)', idx)))
    s['nguonGiaoTrinh'] = CAC_NGUON_TV
    s['ghiChu'] = (f"Đợt 2 (27/12/2026): có nguồn văn bản (khẩu quyết + diễn nghĩa). Cả 3 sao của nhóm KHÔNG có trong cổ thư Wikisource 全書 — chỉ có ở các trang thu thập khẩu quyết "
                   f"(ncc.com.tw, 福山堂) và bản dịch Việt (hocvienlyso Chương 4). {m['lechVoiIztro']}")
    for thang in range(1, 13):
        k = str(thang)
        assert m['ma'][k][ten]['ncc'] == s['ma'][k] == m['ma'][k][ten]['iztro'], (ten, k)

# ── Lưu Hà (流霞) — sao mới ──
m = muc('Lưu Hà')
LH = {can: m['ma'][can]['TửViTânBiên (lethuc.com)'] for can in CAN}
LH_KHAC = {can: m['ma'][can]['MệnhLýSáchẨn (lethuc.com)'] for can in CAN}
for can in CAN:
    assert LH[can] == m['ma'][can]['hocvienlyso_CáchAnSao_bảng'] == m['ma'][can]['ToànTập_QNB_§58_quyết'] or can in ('Đinh', 'Canh'), can
    assert LH_KHAC[can] == m['ma'][can]['ToànTập_QNB_§58_quyết'], can
assert m['ma']['Đinh']['Bài10_MinhTuệ (ví dụ)'] == LH['Đinh'] == 'Thìn'
# script chạy lại được: bỏ bản ghi Lưu Hà của lần chạy trước (nếu có) rồi ghi lại từ đầu
TQ['sao'] = [x for x in TQ['sao'] if x['ten'] != 'Lưu Hà']
TQ['sao'].append({
    'ten': 'Lưu Hà',
    'tenHan': '流霞',
    'nhom': 'tạp quỹ',
    'anTheo': 'can năm',
    'khoQuyet': gop('Toàn Tập (QNB) §58: ' + mot_dong(trich(m, 'Toàn Tập (QNB)', 0)),
                    'hocvienlyso Chương 38: ' + mot_dong(trich(m, 'hocvienlyso.org — Chương 38')),
                    'Thí dụ Minh Tuệ Bài 10: ' + mot_dong(trich(m, 'Minh Tuệ — Bài 10'))),
    'nguonGiaoTrinh': gop(cac_nguon_chuoi(m, 'Lê Thực'), cac_nguon_chuoi(m, 'hocvienlyso.org — Cách An Sao'), cac_nguon_chuoi(m, 'Toàn Tập (QNB)'),
                          cac_nguon_chuoi(m, 'Minh Tuệ — Bài 10'), cac_nguon_chuoi(m, 'hocvienlyso.org — Chương 38')).replace(' ‖ ', '\n'),
    'nguonIztro': None,
    'ghiChu': ('Đợt 2 (27/12/2026) — sao mới. An theo CAN NĂM SINH (bản mệnh), không phải lưu diệu. Hai biến thể chỉ khác nhau ở Đinh và Canh: '
               '(A) Toàn Tập §58 + cột "Mệnh Lý Sách Ẩn" của lethuc.com: Đinh→Thân, Canh→Thìn; '
               '(B) cột "Tử Vi đẩu số tân biên" của lethuc.com + bảng hocvienlyso "Cách An Sao": Đinh→Thìn, Canh→Thân. '
               'Engine theo (B) vì có thí dụ kiểm được (Bài 10 Minh Tuệ: "Sinh năm Đinh Mão, an Lưu Hà ở cung Thìn"); bảng biến thể (A) ghi ở trường bienThe. '
               '8 can còn lại giống nhau ở mọi nguồn; Chương 38 thí dụ Giáp→Dậu khớp cả hai. Chữ Hà = 霞 (ráng trời), không phải 河 (sông). iztro không có sao này.'),
    'ma': LH,
    'bienThe': {'Toàn Tập (QNB) §58 / Mệnh Lý Sách Ẩn (engine không theo)': {c: LH_KHAC[c] for c in CAN}},
})
ghi('sao-tap-quy.json', TQ)

# ══════════════════════════ (2) vòng Tướng Tinh ══════════════════════════
print('(2) sao-vong-12-cung.json')
VG = doc('sao-vong-12-cung.json')
m = muc('7d.')
v = next(x for x in VG['vong'] if x['ten'] == 'Tướng Tinh')
KQ_VONG = gop('ncc.com.tw 安星訣: ' + mot_dong(trich(m, 'ncc.com.tw')),
              '108s.tw: ' + mot_dong(trich(m, '星林學苑')),
              'hocvienlyso Chương 4 (42): ' + mot_dong(trich(m, 'hocvienlyso.org — Chương 4 (42)')))
Nguon_VONG = gop(cac_nguon_chuoi(m, 'ncc.com.tw'), cac_nguon_chuoi(m, '星林學苑'), cac_nguon_chuoi(m, 'hokming.com'), cac_nguon_chuoi(m, 'hocvienlyso.org — Chương 4 (42)')).replace(' ‖ ', '\n')
GHI_VONG = ('Đợt 2 (27/12/2026): có nguồn văn bản. KHÔNG có khẩu quyết 將前 trong cổ thư Wikisource (全書 và 全集). Khẩu quyết ncc.com.tw + 108s.tw + diễn nghĩa Chương 4 (42) '
            'khớp iztro 144/144 ô, thứ tự 12 sao 12/12. Bảng §57 của Toàn Tập là danh sách thần sát khác hệ tên/vị trí '
            '(Thiên Sát↔Tai Sát, Địa Sát↔Thiên Sát, Nguyệt Sát↔Hàm Trì, Vong Thần↔Nguyệt Sát, Phan An↔Tướng Tinh) — không dùng để an vòng này.')
v['khoQuyet'] = KQ_VONG
v['nguonGiaoTrinh'] = Nguon_VONG
v['ghiChu'] = GHI_VONG
thu_tu = m['ma']['thuTuThuan']['ncc']
assert thu_tu == m['ma']['thuTuThuan']['iztro'] == [x['ten'] for x in sorted(v['sao'], key=lambda x: x['thuTu'])]
for c in CHI:
    assert all(m['ma']['TướngTinh_khoiTheoChiNam'][c][k] == v['maNhomChi'][next(k for k in v['maNhomChi'] if c in k.split(' '))] for k in ('ncc', '108s.tw', 'iztro')), c
for s_ in v['sao']:
    s_['khoQuyet'] = KQ_VONG
    s_['nguonGiaoTrinh'] = Nguon_VONG
    s_['ghiChu'] = GHI_VONG + ' Tên trùng với sao bản mệnh (Hoa Cái, Hàm Trì, Kiếp Sát) nên engine gọi kèm tên vòng.'
ghi('sao-vong-12-cung.json', VG)

# ══════════════════════════ (3a) menh-than-chu.json ══════════════════════════
print('(3a) menh-than-chu.json')
m = muc('Mệnh chủ')
mc = m['ma']['menhChu']
K_THEO_CUNG = next(k for k in mc if k.startswith('theoChiCungMenh'))
K_THEO_NAM = next(k for k in mc if k.startswith('theoChiNamSinh'))
MENH_CHU = {c: mc[K_THEO_CUNG][c]['coThu_Wikisource'] for c in CHI}
for c in CHI:
    assert set(v2[c][k2] for v2, k2 in ((mc[K_THEO_CUNG], None),) for k2 in v2[c]) == {MENH_CHU[c]}, c  # mọi nguồn cùng một ánh xạ
    assert set(mc[K_THEO_NAM][c].values()) == {MENH_CHU[c]}, c
tc = m['ma']['thanChu_theoChiNamSinh']
THAN_CHU = {c: tc[c]['coThu_Wikisource'] for c in CHI}
IZTRO_THAN_CHU = {c: tc[c]['iztro'] for c in CHI}
for c in CHI:
    assert tc[c]['toanTap_QNB'] == THAN_CHU[c] and tc[c]['ncc'] in (THAN_CHU[c], 'Linh Hỏa'), c
    if c not in ('Tý', 'Ngọ'):
        assert IZTRO_THAN_CHU[c] == THAN_CHU[c], c
MENH_THAN_CHU = {
    'source': ('Mệnh chủ (命主) / Thân chủ (身主) — cổ thư 《紫微斗數全書》卷二 安命主 / 安身主 (https://zh.wikisource.org/wiki/紫微斗數全書/卷二, revid 1963110); '
               'Toàn Tập (bản dịch QNB) §29–§30 (https://tuvisaigon.vn/hop-tinh-thap-bat-phi-tinh-sach-thien-tu-vi-dau-toan-tap-phan-1.html); '
               'hocvienlyso.org Chương 4 (38)(39) (https://hocvienlyso.org/chuong-4-an-sao-la-so-tu-vi-phan-2.html), "BÀN VỀ MỆNH CHỦ – THÂN CHỦ" '
               '(https://hocvienlyso.org/ban-ve-menh-chu-than-chu-trong-tu-vi-dau-so.html); 福山堂 (http://www.fushantang.com/1012/c/1012d/j4017.html); '
               f'ncc.com.tw 安星訣 (https://www.ncc.com.tw/fate/paleo/gv/gv_15.htm). Đối chiếu iztro 2.7.1 @{COMMIT} (src/data/earthlyBranches.ts soul/body) — '
               'bảng sinh bởi packages/engine/scripts/bo-sung-tu-vi-dot2.py từ docs/tham-khao/tu-vi-nguon-dot2.json'),
    'khoQuyet': gop('《紫微斗數全書》卷二: ' + mot_dong(trich(m, '紫微斗數全書 卷二', 0)),
                    '《紫微斗數全書》卷二: ' + mot_dong(trich(m, '紫微斗數全書 卷二', 1)),
                    'Toàn Tập (QNB): ' + mot_dong(trich(m, 'Thập Bát Phi Tinh', 0)),
                    'Toàn Tập (QNB): ' + mot_dong(trich(m, 'Thập Bát Phi Tinh', 1)),
                    'ncc.com.tw: ' + mot_dong(trich(m, 'ncc.com.tw', 0)),
                    'ncc.com.tw: ' + mot_dong(trich(m, 'ncc.com.tw', 1))),
    'nguon': cac_nguon_chuoi(m, '紫微斗數全書 卷二').split('\n') + cac_nguon_chuoi(m, 'Thập Bát Phi Tinh').split('\n') + [nguon(m, 'hocvienlyso.org — Chương 4', 0), nguon(m, 'hocvienlyso.org — Chương 4', 1)]
              + cac_nguon_chuoi(m, 'hocvienlyso.org — BÀN VỀ').split('\n') + cac_nguon_chuoi(m, 'Minh Tuệ').split('\n') + cac_nguon_chuoi(m, '福山堂').split('\n')
              + [nguon(m, 'ncc.com.tw', 0), nguon(m, 'ncc.com.tw', 1)],
    'menhChu': MENH_CHU,
    'thanChu': THAN_CHU,
    'cachLay': {
        'menhChuMacDinh': 'chi năm sinh',
        'menhChuTheo': {
            'chi năm sinh': "Toàn Tập (QNB) §29 「Phàm mệnh đều lấy Chi năm sinh làm chủ」, hocvienlyso Chương 4 (38), ncc.com.tw 安命訣 (年支), Minh Tuệ; iztro khi algorithm='zhongzhou'",
            'chi cung Mệnh': "cổ thư 《紫微斗數全書》卷二 安命主 「假如午宫安命寻破军星在何宫即命主也」, hocvienlyso BÀN VỀ MỆNH CHỦ, 福山堂; iztro mặc định",
        },
        'thanChu': "chi năm sinh — mọi nguồn (cổ thư 《紫微斗數全書》卷二 安身主 「子午人火玲星…」; Toàn Tập §30 「Cũng lấy Chi năm sinh làm chủ」)",
    },
    'thanChuIztro': IZTRO_THAN_CHU,
    'ghiChu': ('Bảng 12 chi → sao của Mệnh chủ và Thân chủ giống nhau ở mọi nguồn (12/12); chỉ khác CHI DÙNG ĐỂ TRA của Mệnh chủ (cung Mệnh theo cổ thư Toàn Thư ↔ chi năm sinh theo '
               'Toàn Tập QNB, Minh Tuệ, Chương 4, ncc). Engine mặc định lấy Mệnh chủ theo CHI NĂM SINH (truyền thống Việt = Toàn Tập QNB), đổi được bằng tùy chọn menhChuTheo. '
               'Thân chủ tuổi Tý/Ngọ: cổ thư và Toàn Tập ghi 「火玲星」/「Linh Hỏa」 (= Hỏa Tinh + Linh Tinh) → engine ghi "Hỏa Linh"; hocvienlyso BÀN VỀ: Tý→Hỏa Tinh, Ngọ→Linh Tinh; '
               'Chương 4: Tý→Linh Tinh, Ngọ→Hỏa Tinh; 福山堂 và iztro: cả hai → Hỏa Tinh (xem thanChuIztro).'),
}
ghi('menh-than-chu.json', MENH_THAN_CHU)

# ══════════════════════════ (3b) do-sang.json ══════════════════════════
print('(3b) do-sang.json')
m = muc('Độ sáng')
ds = m['ma']
MUC = {
    'miao': {'ten': 'Miếu', 'tenHan': '庙'},
    'wang': {'ten': 'Vượng', 'tenHan': '旺'},
    'de': {'ten': 'Đắc', 'tenDayDu': 'Đắc địa', 'tenHan': '得地'},
    'li': {'ten': 'Lợi', 'tenHan': '利益'},
    'ping': {'ten': 'Bình', 'tenDayDu': 'Bình hòa', 'tenHan': '平和'},
    'bu': {'ten': 'Bất', 'tenDayDu': 'Bất đắc địa', 'tenHan': '不得地'},
    'xian': {'ten': 'Hãm', 'tenDayDu': 'Lạc hãm', 'tenHan': '落陷'},
}
for k, v in ds['muc'].items():
    assert v in MUC and MUC[v]['tenHan'] in k, k
THEO_SAO = {sao_: {c: x['coThu'] for c, x in bang.items() if x['coThu'] is not None} for sao_, bang in ds['theoSao'].items()}
so_o = sum(len(b) for b in THEO_SAO.values())
# 18 sao × 12 chi + Kình/Đà mỗi sao 8 chi (không an được ở Tý Sửu Mão Dậu của Lộc Tồn) = 232 ô cổ thư có liệt kê; mọi ô khớp iztro
assert so_o == 232 and len(THEO_SAO) == 20 and len(THEO_SAO['Kình Dương']) == len(THEO_SAO['Đà La']) == 8, so_o
assert all(ds['theoSao'][sao_][c]['khop'] for sao_ in THEO_SAO for c in THEO_SAO[sao_]), 'có ô cổ thư ≠ iztro'
# Lộc Tồn: cổ thư liệt kê ở 8 chi (iztro không có bảng) — lấy từ bangCoThu, ô nào chứa chữ 禄
LOC_TON = {c: next(k for k, chuoi in ds['bangCoThu'][c].items() if chuoi and '禄' in chuoi) for c in CHI if any(chuoi and '禄' in chuoi for chuoi in ds['bangCoThu'][c].values())}
# 8 chi này phải đúng là tập chi mà bảng Lộc Tồn bản mệnh của engine cho phép (Lộc Tồn không bao giờ an ở Sửu Thìn Mùi Tuất)
CHI_LOC_TON = {c for can in CAN for c in [bang_bm(next(x for x in doc('sao-phu-tinh.json')['sao'] if x['ten'] == 'Lộc Tồn'))[can]]}
assert len(LOC_TON) == 8 and set(LOC_TON) == CHI_LOC_TON == set(CHI) - {'Sửu', 'Thìn', 'Mùi', 'Tuất'}, (LOC_TON, CHI_LOC_TON)
THEO_SAO['Lộc Tồn'] = LOC_TON
DO_SANG = {
    'source': ('Độ sáng sao (miếu/vượng/đắc/lợi/bình/bất/hãm) — bảng 庙/旺/得地/利益/平和/不得地/落陷 cuối 安身命例, 《紫微斗數全書》卷二 '
               '(https://zh.wikisource.org/wiki/紫微斗數全書/卷二, revid 1963110); định nghĩa các mức: Minh Tuệ bài 17 (https://tuvisaigon.vn/tu-hoc-tu-vi-bai-17-khai-niem-co-ban-ve-tinh-dieu.html). '
               f'Đối chiếu iztro 2.7.1 @{COMMIT} (src/data/stars.ts STARS_INFO.brightness): 232/232 ô khớp; cổ thư có thêm Lộc Tồn ở 8 chi (iztro không có). '
               'Bảng sinh bởi packages/engine/scripts/bo-sung-tu-vi-dot2.py từ docs/tham-khao/tu-vi-nguon-dot2.json'),
    'khoQuyet': 'Bảng 庙/旺/得地/利益/平和/不得地/落陷 theo 12 chi (nguyên văn cắt máy, xem bangNguyenVan) — ' + mot_dong(ds['cachDoc']),
    'nguon': cac_nguon_chuoi(m, '紫微斗數全書 卷二').split('\n') + cac_nguon_chuoi(m, 'Minh Tuệ').split('\n'),
    'muc': MUC,
    'theoSao': THEO_SAO,
    'bangCoThu': ds['bangCoThu'],
    'bangNguyenVan': trich(m, '紫微斗數全書 卷二'),
    'ghiChu': ('Tên mức tiếng Việt theo iztro vi-VN (Miếu/Vượng/Đắc/Lợi/Bình/Bất/Hãm) = 得地/利益/平和/不得地 của cổ thư = Đắc địa / Bình hòa của Minh Tuệ bài 17. '
               'Bảng cổ thư KHÔNG có mức cho Lộc Tồn ở Sửu, Thìn, Mùi, Tuất (4 chi mà Lộc Tồn không bao giờ an) và cho Kình/Đà ở 4 chi mỗi sao — không có ô trống nào khác. '
               '(Ghi chú của file nghiên cứu ghi nhầm 4 chi của Lộc Tồn là Tý Sửu Mão Dậu; bảng lập từ nguyên văn cho đúng tập chi của bảng Lộc Tồn bản mệnh.) '
               + m['lechVoiIztro']),
}
ghi('do-sang.json', DO_SANG)

# ══════════════════════════ (3c) tieu-han-luu-dieu.json ══════════════════════════
print('(3c) tieu-han-luu-dieu.json')
m = muc('Tiểu hạn')
th = m['ma']
CUNG_KHOI = {c: th['cungKhoi1Tuoi_theoChiNam'][c]['coThu_Wikisource'] for c in CHI}
for c in CHI:
    assert set(th['cungKhoi1Tuoi_theoChiNam'][c].values()) == {CUNG_KHOI[c]}, c
assert th['chieu']['nam'] == 'thuận' and th['chieu']['nữ'] == 'nghịch'

m = muc('Lưu diệu')
ld = m['ma']


def lay(k, con):
    """Bảng {chi/can → chi} của một lưu diệu từ file nghiên cứu, đòi mọi nguồn ghi cùng một giá trị."""
    bang = {}
    for khoa, v in ld[k].items():
        theo_nguon = v if con is None else v[con]  # con=None: bảng phẳng {nguồn → chi}
        gt = {x for x in theo_nguon.values() if x is not None}
        assert len(gt) == 1, (k, con, khoa, gt)
        bang[khoa] = gt.pop()
    assert len(bang) == (10 if next(iter(bang)) in CAN else 12), (k, con, len(bang))
    return bang




LUU_LOC = lay('LưuLộc_Kình_Đà_theoCanNăm', 'Lưu Lộc')
LUU_MA = lay('LưuMã_theoChiNăm', None)
LUU_XUONG = {can: ld['LưuXương_LưuKhúc_theoCanNăm'][can]['hocvienlyso_Chương4_bảng']['Lưu Xương'] for can in CAN}
LUU_KHUC = {can: ld['LưuXương_LưuKhúc_theoCanNăm'][can]['hocvienlyso_Chương4_bảng']['Lưu Khúc'] for can in CAN}
LUU_LOAN = {c: ld['LưuLoan_LưuHỷ_theoChiNăm'][c]['toanTap_QNB_§56']['Hồng Loan'] for c in CHI}
LUU_HY = {c: ld['LưuLoan_LưuHỷ_theoChiNăm'][c]['toanTap_QNB_§56']['Thiên Hỉ'] for c in CHI}
LUU_GIAI = {c: ld['NiênGiải_theoChiNăm'][c]['toanTap_QNB_§56_GiảiThần'] for c in CHI}
for c in CHI:
    assert ld['LưuLoan_LưuHỷ_theoChiNăm'][c]['iztro'] == {'Lưu Loan': LUU_LOAN[c], 'Lưu Hỷ': LUU_HY[c]}, c
    assert ld['NiênGiải_theoChiNăm'][c]['iztro'] == LUU_GIAI[c] and ld['LưuMã_theoChiNăm'][c]['iztro'] == LUU_MA[c] and ld['LưuMã_theoChiNăm'][c]['toanTap_QNB_§57_DịchMã'] == LUU_MA[c], c
for can in CAN:
    v = ld['LưuLộc_Kình_Đà_theoCanNăm'][can]
    assert v['Lưu Lộc']['iztro'] == v['Lưu Lộc']['hocvienlyso_Chương39'] == LUU_LOC[can], can
    assert v['Lưu Kình (Lộc+1)']['iztro'] == CHI[(CHI.index(LUU_LOC[can]) + 1) % 12], can  # Kình = Lộc + 1 cung
    assert v['Lưu Đà (Lộc−1)']['iztro'] == CHI[(CHI.index(LUU_LOC[can]) - 1) % 12], can  # Đà = Lộc − 1 cung
    assert ld['LưuXương_LưuKhúc_theoCanNăm'][can]['iztro'] == {'Lưu Xương': LUU_XUONG[can], 'Lưu Khúc': LUU_KHUC[can]}, can
# các lưu diệu "an giống nguyên cục" phải trùng bảng sao bản mệnh đang có
assert LUU_LOC == bang_bm(sao_bm('Lộc Tồn')) and LUU_MA == bang_bm(sao_bm('Thiên Mã')) and LUU_LOAN == bang_bm(sao_bm('Hồng Loan')) and LUU_HY == bang_bm(sao_bm('Thiên Hỷ')) and LUU_GIAI == bang_bm(sao_bm('Niên Giải')), 'bảng lưu diệu ≠ bảng sao bản mệnh'
VD = ld['viDu_Wikisource_KỷSửu']
assert VD['can'] == 'Kỷ' and VD['Lưu Lộc'] == LUU_LOC['Kỷ'] and VD['Lưu Kình'] == CHI[(CHI.index(LUU_LOC['Kỷ']) + 1) % 12] and VD['Lưu Đà'] == CHI[(CHI.index(LUU_LOC['Kỷ']) - 1) % 12]

CHUONG4_45 = mot_dong(trich(m, 'hocvienlyso.org — Chương 4 (44)', 2))
NCC_LUU = mot_dong(trich(m, 'ncc.com.tw'))
DIEN_GIONG = f"{nguon(m, 'hocvienlyso.org — Chương 4 (44)', 2)} — câu: «{CHUONG4_45}»; {nguon(m, 'ncc.com.tw')} — câu: «{NCC_LUU}»"
TIEU_HAN_LUU_DIEU = {
    'source': (f'Tiểu hạn (小限): 《紫微斗數全書》卷二 安小限诀 / 安童限诀 (https://zh.wikisource.org/wiki/紫微斗數全書/卷二, revid 1963110); Toàn Tập (QNB) §50–§51 '
               '(https://tuvisaigon.vn/hop-tinh-thap-bat-phi-tinh-sach-thien-tu-vi-dau-toan-tap-phan-1.html); ncc.com.tw 起小限訣 (https://www.ncc.com.tw/fate/paleo/gv/gv_15.htm); '
               'hocvienlyso.org Chương 8 (https://hocvienlyso.org/chuong-8-luu-nien-tieu-han.html). Lưu diệu của năm: hocvienlyso.org Chương 39, Chương 4 (44)(45) '
               '(https://hocvienlyso.org/chuong-39-nhan-dinh-anh-huong-cua-nhung-sao-luu-dong.html); Toàn Tập §53 §56 §57; 《紫微斗數全書》卷二 安流禄流羊流陀诀. '
               f'Đối chiếu iztro 2.7.1 @{COMMIT} (src/utils/index.ts getAgeIndex; src/astro/palace.ts getHoroscope; horoscope().age / yearly.yearlyDecStar). '
               'Bảng sinh bởi packages/engine/scripts/bo-sung-tu-vi-dot2.py từ docs/tham-khao/tu-vi-nguon-dot2.json'),
    'tieuHan': {
        'khoQuyet': gop('《紫微斗數全書》卷二 安小限诀: ' + mot_dong(trich(muc('Tiểu hạn'), '紫微斗數全書 卷二', 0)),
                        '《紫微斗數全書》卷二 安童限诀: ' + mot_dong(trich(muc('Tiểu hạn'), '紫微斗數全書 卷二', 1)),
                        'Toàn Tập (QNB) §50: ' + mot_dong(trich(muc('Tiểu hạn'), 'Toàn Tập (bản dịch QNB)', 0)),
                        'Toàn Tập (QNB) §51: ' + mot_dong(trich(muc('Tiểu hạn'), 'Toàn Tập (bản dịch QNB)', 1)),
                        'ncc.com.tw 起小限訣: ' + mot_dong(trich(muc('Tiểu hạn'), 'ncc.com.tw'))),
        'nguon': cac_nguon_chuoi(muc('Tiểu hạn'), '紫微斗數全書 卷二').split('\n') + cac_nguon_chuoi(muc('Tiểu hạn'), 'Toàn Tập (bản dịch QNB)').split('\n')
                 + cac_nguon_chuoi(muc('Tiểu hạn'), 'ncc.com.tw').split('\n') + cac_nguon_chuoi(muc('Tiểu hạn'), 'hocvienlyso.org — Chương 8').split('\n') + cac_nguon_chuoi(muc('Tiểu hạn'), 'Minh Tuệ').split('\n')
                 + cac_nguon_chuoi(muc('Tiểu hạn'), 'hocvienlyso.org — Ghi chú').split('\n'),
        'cungKhoiTheoChiNam': CUNG_KHOI,
        'chieu': {'nam': 'thuận', 'nu': 'nghịch'},
        'tuoiKhoi': 1,
        'chuKyNam': 12,
        'dongHanTuoiNho': {k: v for k, v in th['dongHan_1_6_tuoi'].items() if k != 'nguon'},
        'ghiChu': ('Cung khởi 1 tuổi theo nhóm chi NĂM SINH (4 nguồn khớp 12/12): Dần Ngọ Tuất → Thìn, Thân Tý Thìn → Tuất, Tỵ Dậu Sửu → Mùi, Hợi Mão Mùi → Sửu; '
                   'nam đi thuận, nữ đi nghịch (không kể âm dương năm), mỗi năm một cung, chu kỳ 12 năm; tuổi là TUỔI MỤ (Chương 8 và ví dụ Minh Tuệ). '
                   + muc('Tiểu hạn')['lechVoiIztro'] + ' «Đồng hạn 1–6 tuổi» (安童限诀 / §51: 1 Mệnh, 2 Tài Bạch, 3 Tật Ách, 4 Phu Thê, 5 Phúc Đức, 6 Quan Lộc — '
                   + 'là cách xem hạn cho trẻ chưa vào đại hạn, không phải vị trí tiểu hạn; engine chỉ ghi lại để tham khảo.'),
    },
    'luuDieu': {
        'khoQuyet': gop('hocvienlyso Chương 39: ' + mot_dong(trich(m, 'hocvienlyso.org — Chương 39', 1)),
                        'hocvienlyso Chương 39 (bảng Lưu Lộc Tồn): ' + mot_dong(trich(m, 'hocvienlyso.org — Chương 39', 3)),
                        'hocvienlyso Chương 39 (bảng Lưu Thiên Mã): ' + mot_dong(trich(m, 'hocvienlyso.org — Chương 39', 5)),
                        'hocvienlyso Chương 4 (44): ' + mot_dong(trich(m, 'hocvienlyso.org — Chương 4 (44)', 0)),
                        'hocvienlyso Chương 4 (44) bảng: ' + mot_dong(trich(m, 'hocvienlyso.org — Chương 4 (44)', 1)),
                        'hocvienlyso Chương 4 (45): ' + CHUONG4_45,
                        'Toàn Tập (QNB) §53: ' + mot_dong(trich(m, 'Toàn Tập (QNB)', 0)),
                        'Toàn Tập (QNB) §56: ' + mot_dong(trich(m, 'Toàn Tập (QNB)', 1)) + ' ‖ ' + mot_dong(trich(m, 'Toàn Tập (QNB)', 2)) + ' ‖ ' + mot_dong(trich(m, 'Toàn Tập (QNB)', 3)),
                        'Toàn Tập (QNB) §57 Dịch Mã: ' + mot_dong(trich(m, 'Toàn Tập (QNB)', 4)),
                        '《紫微斗數全書》卷二: ' + mot_dong(trich(m, '紫微斗數全書 卷二')),
                        'ncc.com.tw 流昌流曲: ' + NCC_LUU),
        'nguon': cac_nguon_chuoi(m, 'hocvienlyso.org — Chương 39').split('\n') + cac_nguon_chuoi(m, 'hocvienlyso.org — Chương 4 (44)').split('\n')
                 + cac_nguon_chuoi(m, 'Toàn Tập (QNB)').split('\n') + cac_nguon_chuoi(m, '紫微斗數全書 卷二').split('\n') + cac_nguon_chuoi(m, 'ncc.com.tw').split('\n'),
        'danhSach': [
            {'ten': 'Lưu Khôi', 'tenHan': '流魁', 'anTheo': 'can năm', 'ma': bang_bm(sao_bm('Thiên Khôi')), 'giongSaoBanMenh': 'Thiên Khôi', 'nguon': DIEN_GIONG},
            {'ten': 'Lưu Việt', 'tenHan': '流鉞', 'anTheo': 'can năm', 'ma': bang_bm(sao_bm('Thiên Việt')), 'giongSaoBanMenh': 'Thiên Việt', 'nguon': DIEN_GIONG},
            {'ten': 'Lưu Lộc', 'tenHan': '流祿', 'anTheo': 'can năm', 'ma': LUU_LOC, 'giongSaoBanMenh': 'Lộc Tồn', 'nguon': nguon(m, 'hocvienlyso.org — Chương 39', 1) + '\n' + cac_nguon_chuoi(m, '紫微斗數全書 卷二')},
            {'ten': 'Lưu Kình', 'tenHan': '流羊', 'anTheo': 'theo sao khác', 'khoiTu': 'Lưu Lộc', 'cach': 1, 'nguon': 'Kình = Lộc + 1 cung (Chương 39; cổ thư ví dụ 己丑: 流禄在午、流羊在未、流陀在巳) — ' + nguon(m, 'hocvienlyso.org — Chương 39', 1) + '\n' + cac_nguon_chuoi(m, '紫微斗數全書 卷二')},
            {'ten': 'Lưu Đà', 'tenHan': '流陀', 'anTheo': 'theo sao khác', 'khoiTu': 'Lưu Lộc', 'cach': -1, 'nguon': 'Đà = Lộc − 1 cung (Chương 39; cổ thư ví dụ 己丑) — ' + nguon(m, 'hocvienlyso.org — Chương 39', 1) + '\n' + cac_nguon_chuoi(m, '紫微斗數全書 卷二')},
            {'ten': 'Lưu Xương', 'tenHan': '流昌', 'anTheo': 'can năm', 'ma': LUU_XUONG, 'nguon': nguon(m, 'hocvienlyso.org — Chương 4 (44)', 0) + '\n' + nguon(m, 'hocvienlyso.org — Chương 4 (44)', 1) + '\n' + nguon(m, 'Toàn Tập (QNB)', 0) + '\n' + cac_nguon_chuoi(m, 'ncc.com.tw')},
            {'ten': 'Lưu Khúc', 'tenHan': '流曲', 'anTheo': 'can năm', 'ma': LUU_KHUC, 'nguon': nguon(m, 'hocvienlyso.org — Chương 4 (44)', 0) + '\n' + nguon(m, 'hocvienlyso.org — Chương 4 (44)', 1) + '\n' + cac_nguon_chuoi(m, 'ncc.com.tw')},
            {'ten': 'Lưu Mã', 'tenHan': '流馬', 'anTheo': 'chi năm', 'ma': LUU_MA, 'giongSaoBanMenh': 'Thiên Mã', 'nguon': nguon(m, 'hocvienlyso.org — Chương 39', 4) + '\n' + nguon(m, 'hocvienlyso.org — Chương 39', 5) + '\n' + nguon(m, 'Toàn Tập (QNB)', 4)},
            {'ten': 'Lưu Loan', 'tenHan': '流鸞', 'anTheo': 'chi năm', 'ma': LUU_LOAN, 'giongSaoBanMenh': 'Hồng Loan', 'nguon': nguon(m, 'Toàn Tập (QNB)', 1)},
            {'ten': 'Lưu Hỷ', 'tenHan': '流喜', 'anTheo': 'chi năm', 'ma': LUU_HY, 'giongSaoBanMenh': 'Thiên Hỷ', 'nguon': nguon(m, 'Toàn Tập (QNB)', 2)},
            {'ten': 'Lưu Niên Giải', 'tenHan': '流年解', 'anTheo': 'chi năm', 'ma': LUU_GIAI, 'giongSaoBanMenh': 'Niên Giải', 'nguon': nguon(m, 'Toàn Tập (QNB)', 3)},
        ],
        'ghiChu': ('Lưu diệu = sao lưu động của năm xem hạn, an theo CAN/CHI NĂM LƯU NIÊN bằng đúng bảng của sao bản mệnh (Chương 4 (45): "các lưu diệu như Thiên Khôi, Thiên Việt, Kình Dương, Đà La, Lộc Tồn … an giống như phương pháp an sao ở nguyên cục"; '
                   'ncc: «流曜：魁鉞祿羊陀昌曲四化加流馬 和天盤一樣»). KHÔNG có bảng riêng cho Lưu Khôi/Lưu Việt (chỉ có câu tổng quát) và Lưu Kình/Lưu Đà (quy tắc Lộc ± 1). '
                   'Truyền thống Việt (Chương 39) còn dùng Lưu Khốc/Hư/Tang/Hổ/Tuần/Triệt — không có bảng riêng, không nạp. ' + m['lechVoiIztro']),
    },
}
ghi('tieu-han-luu-dieu.json', TIEU_HAN_LUU_DIEU)
print('XONG')
