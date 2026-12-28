#!/usr/bin/env python3
"""TỬ VI — nạp kết quả nghiên cứu đợt 4 + 4b (27/12/2026) vào packages/engine/data/tu-vi/:
  docs/tham-khao/tu-binh-tu-vi-nguon-dot4.json — C1 lưu niên Văn Tinh, C2 nguồn chữ Thiên Quan / Thiên Phúc / Thiên Trù;
  docs/tham-khao/tu-binh-nguon-dot4b.json — C3 lưu tháng, C4 Lưu Khôi / Lưu Việt.
Idempotent (chạy lại cho cùng kết quả). Mọi trích dẫn là chuỗi `trich` của file nghiên cứu và được KIỂM LẠI ở đây:
nằm nguyên vẹn trong bản thảo, đúng số dòng (±3), sha256 khớp; bảng của nguồn lập lại từ NGUYÊN VĂN rồi so từng Ô với bảng engine.
Phần ghi vào dau-quan-luu-thang.json có dấu "[đợt 4b]" để bo-sung-tu-vi-dot3.py (dựng lại file) giữ lại.
Chạy: python3 -I packages/engine/scripts/bo-sung-tu-vi-dot4.py
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
TK = os.path.join(ROOT, 'docs', 'tham-khao')
TV = os.path.join(ROOT, 'packages', 'engine', 'data', 'tu-vi')
CAN = ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý']
CHI = ['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']
H_STEMS = '甲乙丙丁戊己庚辛壬癸'
H_CHIS = '子丑寅卯辰巳午未申酉戌亥'
HAN_CAN = dict(zip(H_STEMS, CAN))
HAN_CHI = dict(zip(H_CHIS, CHI))
HAN_CHI['戍'] = 'Tuất'  # bản ab.newdu chép 戍 thay 戌
THU_VAT = {'羊': 'Mùi', '雞': 'Dậu', '鸡': 'Dậu', '龍': 'Thìn', '龙': 'Thìn', '猴': 'Thân', '蛇': 'Tỵ', '鼠': 'Tý', '虎': 'Dần',
           '豬': 'Hợi', '猪': 'Hợi', '兔': 'Mão', '馬': 'Ngọ', '马': 'Ngọ', '犬': 'Tuất', '牛': 'Sửu'}
DAT4 = 'Đợt 4 (27/12/2026)'

NC = {}
for _f in ('tu-binh-tu-vi-nguon-dot4.json', 'tu-binh-nguon-dot4b.json'):
    NC.update(json.load(open(os.path.join(TK, _f), encoding='utf-8'))['mucTieu'])


def doc(ten):
    raw = open(os.path.join(TV, ten), encoding='utf-8').read()
    d = json.loads(raw)
    assert raw == json.dumps(d, ensure_ascii=False, indent=2) + '\n', f'{ten}: không đúng định dạng json.dumps(indent=2)+\\n'
    return d


def ghi(ten, d):
    open(os.path.join(TV, ten), 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
    print(f'  ghi {ten}')


def them_chu(s, chuoi, dau_cach='\n\n'):
    """Chèn thêm câu (idempotent)."""
    if chuoi in s:
        return s
    return (s + dau_cach + chuoi) if s else chuoi


def _noi(s):
    return re.sub(r'\s+', '', s)


def nguon(muc, chuoi, so=0, raw_chua=None):
    """(dẫn nguồn, trich) của mục nguon thứ `so` trong mục `muc` có trích chứa `chuoi` — có kiểm lại bản thảo."""
    ds = [n for n in (NC[muc].get('nguon') or []) if isinstance(n.get('trich'), str) and chuoi in n['trich'] and (raw_chua is None or raw_chua in n['raw'])]
    if len(ds) <= so:
        sys.exit(f'LỖI đợt 4 {muc}: không có nguồn thứ {so} nào có trích chứa "{chuoi[:30]}"')
    n = ds[so]
    raw = open(os.path.join(TK, n['raw']), 'rb').read()
    van = raw.decode('utf-8', errors='replace')
    if n['trich'] not in van:
        sys.exit(f'LỖI đợt 4 {muc}: trích không nằm nguyên vẹn trong {n["raw"]}')
    dau = next((_noi(l)[:14] for l in n['trich'].split('\n') if len(_noi(l)) >= 6), _noi(n['trich'])[:14])
    ghi_d = int(re.match(r'\d+', str(n['dong'])).group(0))
    if not any(abs(i + 1 - ghi_d) <= 3 for i, l in enumerate(van.split('\n')) if dau in _noi(l)):
        sys.exit(f'LỖI đợt 4 {muc}: trích không thấy ở dòng {ghi_d} (±3) của {n["raw"]}')
    if not hashlib.sha256(raw).hexdigest().startswith(n['sha256'][:16]):
        sys.exit(f'LỖI đợt 4 {muc}: sha256 ≠ số ghi trong file nghiên cứu ({n["raw"]})')
    return (f'{n["ten"]} ({n["url"]}; bản lưu: docs/tham-khao/{n["raw"]}, dòng {n["dong"]}; sha256 {n["sha256"][:12]}; truy cập 27/12/2026). '
            f'Trích: 「{n["trich"]}」'), n['trich']


def doi_chieu(ten, cua_nguon, cua_engine):
    """Bảng lập từ nguyên văn phải bằng bảng engine từng ô."""
    lech = {k: (cua_engine.get(k), cua_nguon.get(k)) for k in set(cua_nguon) | set(cua_engine) if cua_nguon.get(k) != cua_engine.get(k)}
    if lech or len(cua_nguon) != len(cua_engine):
        sys.exit(f'LỖI đợt 4 {ten}: bảng lập từ nguyên văn ≠ bảng engine — {lech}')


def doc_koujue(trich):
    """口诀 dạng "can + con vật": mỗi can (nhóm can đứng liền nhau dùng chung con vật kế tiếp) → danh sách con vật theo sau,
    cho tới khi gặp can khác. VD 「甲喜羊雞乙龍猴」 → {Giáp: [Mùi, Dậu], Ất: [Thìn, Thân]}."""
    i0 = min(trich.index(c) for c in H_STEMS if c in trich)
    ph = re.split(f'([{H_STEMS}])', trich[i0:])
    kq, nhom = {}, []
    for i in range(1, len(ph) - 1, 2):
        nhom.append(ph[i])
        thu = [THU_VAT[c] for c in ph[i + 1] if c in THU_VAT]
        if thu:
            for c in nhom:
                kq[HAN_CAN[c]] = thu
            nhom = []
    return kq


def dong_bang(chuoi, n_o):
    """Dòng bảng dạng "| Tên |  | v1 | … |" → {can: ô} đúng `n_o` ô."""
    o = [x.strip() for x in chuoi.strip().strip('|').split('|')]
    if len(o) != n_o + 2 or o[1] != '':
        sys.exit(f'LỖI đợt 4: dòng bảng không đúng dạng ({len(o)} ô): {chuoi[:60]}')
    return dict(zip(CAN, o[2:]))


def vers(kq):
    """Phần thơ của口诀 (từ can đầu tiên tới hết) — vẫn là chuỗi con nguyên văn của bản thảo."""
    return kq[kq.index('甲'):].rstrip('」 \u3000')


# ═════════════════════ (1) sao-tap-quy.json ═════════════════════
print('(1) sao-tap-quy.json')
TQ = doc('sao-tap-quy.json')
S_ = {x['ten']: x for x in TQ['sao']}

# ── Thiên Quan / Thiên Phúc:口诀 安天官天福貴人訣 (ncc.com.tw, 福山堂) — con vật ĐẦU của mỗi can = 天官, con vật THỨ HAI = 天福 ──
dan_qpncc, kq_qpncc = nguon('C2', '甲喜羊雞乙龍猴', raw_chua='ncc.com.tw')
dan_qpfs, kq_qpfs = nguon('C2', '甲喜羊雞乙龍猴', raw_chua='fushantang')
for nhan, kq in (('ncc.com.tw', kq_qpncc), ('福山堂', kq_qpfs)):
    b = doc_koujue(kq)
    if sorted(b) != sorted(CAN):
        sys.exit(f'LỖI đợt 4 安天官天福貴人訣 ({nhan}): đọc được {len(b)} can: {b}')
    doi_chieu(f'Thiên Quan (口诀 {nhan})', {c: v[0] for c, v in b.items()}, S_['Thiên Quan']['ma'])
    doi_chieu(f'Thiên Phúc (口诀 {nhan})', {c: (v[1] if len(v) > 1 else v[0]) for c, v in b.items()}, S_['Thiên Phúc']['ma'])
dan_tq_ab, kq_tq_ab = nguon('C2', '安天官星：甲年在未')
dan_tp_ab, kq_tp_ab = nguon('C2', '安天福星：甲年在酉')


def bang_nien(kq):
    b = {HAN_CAN[a]: HAN_CHI[c] for a, c in re.findall(f'([{H_STEMS}])年在([{H_CHIS}戍])', kq)}
    if sorted(b) != sorted(CAN):
        sys.exit(f'LỖI đợt 4: không đọc đủ 10 can từ 「…年在…」: {b}')
    return b


doi_chieu('Thiên Quan (ab.newdu)', bang_nien(kq_tq_ab), S_['Thiên Quan']['ma'])
doi_chieu('Thiên Phúc (ab.newdu)', bang_nien(kq_tp_ab), S_['Thiên Phúc']['ma'])
dan_tp_q, kq_tp_q = nguon('C2', '| Thiên Quan |', raw_chua='thangpham')
dan_tp_p, kq_tp_p = nguon('C2', '| Thiên Phúc |', raw_chua='thangpham')
doi_chieu('Thiên Quan (thangpham)', dong_bang(kq_tp_q, 10), S_['Thiên Quan']['ma'])
doi_chieu('Thiên Phúc (thangpham)', dong_bang(kq_tp_p, 10), S_['Thiên Phúc']['ma'])
# 福山堂 論命理神煞 — bảng đối chiếu TỨ TRỤ 以年幹為主 (dòng 03 文昌, 07 天廚, 12 天福, 13 天官)
dan_tt, kq_tt = nguon('C2', '神煞查法對照表-以年幹為主')


def dong_fushantang(ma_so, ten_han):
    dong = next(l for l in kq_tt.split('\n') if l.startswith(ma_so + ' ' + ten_han))
    o = dong.split()
    if o[:2] != [ma_so, ten_han] or len(o) < 12:
        sys.exit(f'LỖI đợt 4: dòng 福山堂 "{dong}" không đúng dạng')
    return dict(zip(CAN, (HAN_CHI[c] for c in o[2:12])))


doi_chieu('Thiên Quan (福山堂 tứ trụ)', dong_fushantang('13', '天官'), S_['Thiên Quan']['ma'])
doi_chieu('Thiên Phúc (福山堂 tứ trụ)', dong_fushantang('12', '天福'), S_['Thiên Phúc']['ma'])

e = S_['Thiên Quan']
e['khoQuyet'] = them_chu(e['khoQuyet'],
                         f'{DAT4} — nguồn chữ. ncc.com.tw 紫微教學 安星訣 (安天官天福貴人訣 — con vật ĐẦU của mỗi can là 天官):\n{vers(kq_qpncc)}\n'
                         f'‖ 福山堂 安星訣 (cùng口诀, chép 「遊」):\n{vers(kq_qpfs)}\n'
                         f'‖ 国学典籍网 ab.newdu.com 《紫微斗数精成》 (「以下天干均为出生年的天干」):\n{kq_tq_ab}')
e['nguonGiaoTrinh'] = them_chu(e['nguonGiaoTrinh'], '\n'.join([dan_qpncc, dan_qpfs, dan_tq_ab, dan_tt]), dau_cach='\n')
e['ghiChu'] = them_chu(e['ghiChu'],
                       f'{DAT4}: bảng ảnh gốc (Bài 10) đã chết nhưng nay có nguồn CHỮ —口诀 安天官天福貴人訣 (ncc.com.tw, 福山堂;口诀 ghép 2 sao, thứ tự con vật xác nhận bằng đối chiếu với '
                       'ab.newdu) khớp 10/10; bảng ab.newdu 「安天官星：甲年在未…癸年在午」 khớp 10/10; bảng thần sát tứ trụ 以年幹為主 của 福山堂 (dòng 13 天官) khớp 10/10; '
                       'thangpham.free.fr và aihuyenhoc.com (bảng + bài vè) khớp. Cổ thư Tử Vi đã tải KHÔNG có bảng an 天官 (grep 天官 = 0 hit).', dau_cach=' ')
e = S_['Thiên Phúc']
e['khoQuyet'] = them_chu(e['khoQuyet'],
                         f'{DAT4} — nguồn chữ. ncc.com.tw 紫微教學 安星訣 (安天官天福貴人訣 — con vật THỨ HAI của mỗi can là 天福; 戊 chỉ nêu 玉兔 → cả hai sao đều Mão):\n{vers(kq_qpncc)}\n'
                         f'‖ 福山堂 安星訣 (cùng口诀, chép 「遊」):\n{vers(kq_qpfs)}\n'
                         f'‖ 国学典籍网 ab.newdu.com 《紫微斗数精成》 (「以下天干均为出生年的天干」):\n{kq_tp_ab}')
e['nguonGiaoTrinh'] = them_chu(e['nguonGiaoTrinh'], '\n'.join([dan_qpncc, dan_qpfs, dan_tp_ab, dan_tt]), dau_cach='\n')
e['ghiChu'] = them_chu(e['ghiChu'],
                       f'{DAT4}: bảng ảnh gốc (Bài 10) đã chết nhưng nay có nguồn CHỮ —口诀 安天官天福貴人訣 (ncc.com.tw, 福山堂) khớp 10/10; bảng ab.newdu 「安天福星：甲年在酉…癸年在巳」 khớp 10/10; '
                       'bảng thần sát tứ trụ 以年幹為主 của 福山堂 (dòng 12 天福) khớp 10/10; thangpham.free.fr và aihuyenhoc.com (bảng + bài vè) khớp. Cổ thư Tử Vi đã tải có 22 chỗ 天福 nhưng chỉ là câu mô tả sao, không có bảng an.', dau_cach=' ')

# ── Thiên Trù:口诀 安天廚訣 (ncc.com.tw, 福山堂) — khớp 10/10; biến thể thangpham Quý → Tuất ──
dan_ttn, kq_ttn = nguon('C2', '甲丁食蛇口', raw_chua='ncc.com.tw')
dan_ttf, kq_ttf = nguon('C2', '甲丁食蛇口', raw_chua='fushantang')
for nhan, kq in (('ncc.com.tw', kq_ttn), ('福山堂', kq_ttf)):
    b = doc_koujue(kq)
    if sorted(b) != sorted(CAN) or any(len(v) != 1 for v in b.values()):
        sys.exit(f'LỖI đợt 4 安天廚訣 ({nhan}): {b}')
    doi_chieu(f'Thiên Trù (口诀 {nhan})', {c: v[0] for c, v in b.items()}, S_['Thiên Trù']['ma'])
doi_chieu('Thiên Trù (福山堂 tứ trụ)', dong_fushantang('07', '天廚'), S_['Thiên Trù']['ma'])
dan_tp_t, kq_tp_t = nguon('C2', '| Thiên Trù |', raw_chua='thangpham')
_b = dong_bang(kq_tp_t, 10)
if {c: (v, _b[c]) for c, v in S_['Thiên Trù']['ma'].items() if _b[c] != v} != {'Quý': ('Hợi', 'Tuất')}:
    sys.exit(f'LỖI đợt 4 Thiên Trù: bảng thangpham lệch ngoài ô Quý: {_b}')
e = S_['Thiên Trù']
e['khoQuyet'] = them_chu(e['khoQuyet'],
                         f'{DAT4} — nguồn chữ. ncc.com.tw 紫微教學 安星訣 (安天廚訣):\n{vers(kq_ttn)}\n'
                         f'‖ 福山堂 安星訣 (安天廚):\n{vers(kq_ttf)}')
e['nguonGiaoTrinh'] = them_chu(e['nguonGiaoTrinh'], '\n'.join([dan_ttn, dan_ttf, dan_tt, dan_tp_t]), dau_cach='\n')
e['ghiChu'] = them_chu(e['ghiChu'],
                       f'{DAT4}: nay có nguồn CHỮ — 安天廚訣 (ncc.com.tw, 福山堂) lập lại từ nguyên văn khớp bảng 10/10; bảng thần sát tứ trụ 以年幹為主 của 福山堂 (dòng 07 天廚) khớp 10/10. '
                       'BIẾN THỂ Quý → Tuất: thangpham.free.fr ghi Tuất (9 can còn lại khớp); sơ đồ Tử Vi Giảng Minh Tập 1 tr.27 (ảnh — đọc bằng mắt: Quý ở cung Tuất, Nhâm ở cung Dậu; '
                       'bố cục 12 cung đối chiếu bằng sơ đồ Thiên Khôi cùng trang) cũng ghi Tuất. Engine theo口诀: Quý → Hợi.', dau_cach=' ')

# ── Lưu Niên Văn Tinh (sao theo can năm — Tử Vi Giảng Minh, Vũ Tiến Phúc): "Hàng Can ở đâu, Lưu Niên Văn Tinh ở đấy" ──
dan_vt0, kq_vt0 = nguon('C1', 'Hàng Can ở đâu, Lưu Niên Văn Tinh ở đấy')
dan_vt1, kq_vt1 = nguon('C1', 'chỉ sai lệch 2 cung còn theo đúng thứ tự')
dan_vt2, kq_vt2 = nguon('C1', 'Như người tuổi Giáp, Lưu Niên Văn Tinh ở Tỵ')
dan_vt3, kq_vt3 = nguon('C1', 'Các tuổi được hưởng Lưu Niên Văn Tinh là')
dan_vt_tp, kq_vt_tp = nguon('C1', '| Văn Tinh |', raw_chua='thangpham')
dan_vt_hv, kq_vt_hv = nguon('C1', 'An theo can: Lộc Tồn, Kình, Đà, Lưu Niên Văn Tinh')
_C = '|'.join(CAN)
_X = '|'.join(CHI)
gm = {}
m = re.search(rf'tuổi ({_C}), Lưu Niên Văn Tinh ở ({_X})', kq_vt2)
gm[m.group(1)] = m.group(2)
for can, ds_chi, chi in re.findall(rf'({_C}) \(([^)]*)\): Lưu Niên Văn Tinh ở ({_X})', kq_vt3):
    if chi not in [x.strip() for x in ds_chi.split(',')]:
        sys.exit(f'LỖI đợt 4 Văn Tinh: câu 「{can} ({ds_chi})… ở {chi}」 tự mâu thuẫn')
    gm[can] = chi
if sorted(gm) != sorted(['Giáp', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Nhâm', 'Quý']):
    sys.exit(f'LỖI đợt 4 Văn Tinh: chữ của Tử Vi Giảng Minh chỉ cho {sorted(gm)}')
tp = dong_bang(kq_vt_tp, 10)
if {c: (tp[c], gm[c]) for c in gm if tp[c] != gm[c]} != {'Nhâm': ('Dậu', 'Dần')}:
    sys.exit(f'LỖI đợt 4 Văn Tinh: bảng thangpham lệch chữ Tử Vi Giảng Minh ngoài ô Nhâm: {tp}')
BANG_VT = dict(tp, Nhâm=gm['Nhâm'])  # Nhâm theo chữ của sách (thangpham ghi Dậu)
if 'Lưu Niên Văn Tinh' in S_:
    TQ['sao'] = [x for x in TQ['sao'] if x['ten'] != 'Lưu Niên Văn Tinh']
TQ['sao'].append({
    'ten': 'Lưu Niên Văn Tinh',
    'nhom': 'tạp quỹ',
    'anTheo': 'can năm',
    'khoQuyet': (
        f'Tử Vi Giảng Minh Tập 1 (tr.27 in, PDF tr.28) — dòng chữ trên sơ đồ: {kq_vt0.strip()}\n'
        f'Tử Vi Giảng Minh Tập 2 (tr.94 in, PDF tr.39): {kq_vt1.strip()}\n'
        f'(câu thí dụ): {kq_vt2.strip()}\n'
        f'(các tuổi được hưởng): {kq_vt3.strip()}\n'
        f'thangpham.free.fr — bảng "An Sao Theo Thiên Can Tuổi": {kq_vt_tp.strip()}\n'
        f'hocvienlyso.org — An Các Bộ Lưu Phi Tinh: {kq_vt_hv.strip()}'
    ),
    'nguonGiaoTrinh': '\n'.join([
        f'sách Việt — {dan_vt0}',
        f'sách Việt — {dan_vt1}',
        f'sách Việt — {dan_vt2}',
        f'sách Việt — {dan_vt3}',
        'ảnh — sơ đồ LƯU NIÊN VĂN TINH, Tử Vi Giảng Minh (Thiên Phúc Vũ Tiến Phúc, Tủ sách Tử Vi Lý Số) Tập 1 tr.27 in (PDF tr.28), render pdftoppm 110 dpi '
        '(http://tuvilyso.net/forum/upload/files/soida/2004-08-02_225045_Tu_Vi_Giang_Minh_-_Tap1.pdf; bản lưu: docs/tham-khao/raw/nguon-dot4/tuvilyso.net/render-tap1-pdfp28-28.png; '
        'sha256 942d64e6a13a) — đọc bằng mắt, có thể sai',
        'ảnh — sơ đồ LƯU NIÊN VĂN TINH và Lộc Tồn, Tử Vi Giảng Minh Tập 2 tr.94 in (PDF tr.39) '
        '(http://tuvilyso.net/forum/upload/files/soida/2004-08-02_230502_Tu_Vi_Giang_Minh_-_Tap2.pdf; bản lưu: docs/tham-khao/raw/nguon-dot4/tuvilyso.net/render-tap2-pdfp39-039.png; '
        'sha256 01ee1ddc6c68) — đọc bằng mắt, có thể sai',
        f'trang Việt — {dan_vt_tp}',
        dan_vt_hv,
    ]),
    'nguonIztro': None,
    'ghiChu': (
        'Sao của trường phái Việt (Tử Vi Giảng Minh — Vũ Tiến Phúc; hocvienlyso xếp vào nhóm "an theo can"), KHÔNG có trong iztro. Dù mang tên "Lưu Niên", sách an theo HÀNG CAN TUỔI (can năm sinh) '
        'như Lộc Tồn: 「Lưu Niên Văn Tinh an theo hàng Can, chỉ sai lệch 2 cung còn theo đúng thứ tự như Lộc Tồn」. Bảng: 7 can có chữ trong sách (Giáp Tỵ, Bính Thân, Đinh Dậu, Mậu Thân, Kỷ Dậu, Nhâm Dần, Quý Mão) '
        '+ sơ đồ Tập 2 tr.94 (đọc bằng mắt: Ất Ngọ, Canh Hợi, Tân Tý; cùng sơ đồ tách "4 tuổi hưởng Lộc Tồn" / "6 tuổi hưởng Lưu Niên Văn Tinh"). '
        'LỆCH: thangpham.free.fr ghi Nhâm → Dậu (9 can còn lại khớp sách); engine theo chữ của sách: Nhâm → Dần (「Nhâm (Dần, Ngọ, Tuất): Lưu Niên Văn Tinh ở Dần」). '
        'lyso.vn trích lại nguyên đoạn sách (không độc lập). Bảng ảnh gốc của giáo trình Bài 10 (hocvienlyso.org) đã chết, Wayback không lấy được.'
    ),
    'viDu': ['Tử Vi Giảng Minh Tập 2 tr.94: người tuổi Giáp → Lưu Niên Văn Tinh ở Tỵ; tuổi Bính → ở Thân'],
    'ma': BANG_VT,
})
TQ['source'] = them_chu(TQ['source'],
                        f'{DAT4}: thêm sao Lưu Niên Văn Tinh (Tử Vi Giảng Minh — nguồn Việt, không có trong iztro) và nguồn chữ cho Thiên Quan / Thiên Phúc / Thiên Trù — '
                        'sinh bởi packages/engine/scripts/bo-sung-tu-vi-dot4.py.', dau_cach=' ')
ghi('sao-tap-quy.json', TQ)

# ═════════════════════ (2) dau-quan-luu-thang.json — lưu tháng: tháng Giêng ở cung ĐẤU QUÂN (4 nguồn chữ) ═════════════════════
print('(2) dau-quan-luu-thang.json')
DQ = doc('dau-quan-luu-thang.json')
LUU_THANG_4B = [nguon('C3', 'Đấu quân tức là tháng giêng lưu Nguyệt')[0],
                nguon('C3', '斗君即是流月的正月', 0)[0],
                nguon('C3', '亦即该流年的正月')[0],
                nguon('C3', '斗君即是流月的正月', 1)[0]]
if len({x.split(' (http')[0] for x in LUU_THANG_4B}) != 4:
    sys.exit(f'LỖI đợt 4b: lưu tháng không lấy được 4 nguồn khác nhau: {LUU_THANG_4B}')
DQ['luuThang']['nguonThem'] = [x for x in DQ['luuThang']['nguonThem'] if '[đợt 4b]' not in x] + [f'{x} [đợt 4b]' for x in LUU_THANG_4B]
DQ['luuThang']['ghiChu'] = DQ['luuThang']['ghiChu'].split(' [đợt 4b]')[0].rstrip() + (
    ' [đợt 4b] 4 nguồn chữ (hocvienlyso.org "Lưu Nguyệt, lưu Nhật, lưu thời" — dịch 《紫微斗数精成》; bản gốc tiếng Trung trên 99986luck.com và 国学典籍网 ab.newdu.com; chinazwds.com) '
    'đều nói 「Đấu quân tức là tháng giêng lưu Nguyệt」 / 「斗君即是流月的正月…以斗君宫起正月，其余各流月顺盘而布，一月一宫」 — tháng Giêng ở cung ĐẤU QUÂN của năm xem, '
    'các tháng sau đi thuận, mỗi cung một tháng (= cách engine dùng mặc định). KHÔNG tìm thấy nguồn chữ nào nói tháng Giêng ở cung Dần cố định.')
DQ['luuNhatLuuThoi']['ghiChu'] = DQ['luuNhatLuuThoi']['ghiChu'].split(' [đợt 4b]')[0].rstrip() + ' [đợt 4b] Tìm lại: vẫn KHÔNG có nguồn chữ cho phép khởi tháng Giêng ở cung Dần — xem luuThang.ghiChu.'
DQ['source'] = them_chu(DQ['source'], f'{DAT4}b: nguồn chữ thứ 2–4 cho lưu tháng (tháng Giêng ở cung Đấu quân) — nạp từ docs/tham-khao/tu-binh-nguon-dot4b.json (mục C3).', dau_cach=' ')
ghi('dau-quan-luu-thang.json', DQ)

# ═════════════════════ (3) tieu-han-luu-dieu.json — Lưu Khôi / Lưu Việt: "an như nguyên cục" theo can của hạn/niên ═════════════════════
print('(3) tieu-han-luu-dieu.json')
TH = doc('tieu-han-luu-dieu.json')
LD = {x['ten']: x for x in TH['luuDieu']['danhSach']}
KV_4B = [nguon('C4', 'lưu khôi, lưu việt, lưu lộc, lưu dương, lưu đà')[0],
         nguon('C4', '流魁、流钺、流禄、流羊、流陀')[0],
         nguon('C4', 'các lưu diệu như “Thiên Khôi, Thiên Việt')[0],
         nguon('C4', 'Sao lưu chủ yếu là lấy thiên can địa chi của lưu niên')[0],
         nguon('C4', '安天魁天钺诀：甲戊庚丑未')[0]]
dan_kv_bd, kq_kv_bd = nguon('C4', '安天魁天钺诀：甲戊庚丑未')
# bảng BẢN MỆNH trong口诀 (前一地支为天魁所在宫，后一地支为天钺所在宫) so với bảng Lưu Khôi / Lưu Việt của engine
khoi_bd, viet_bd = {}, {}
for nhom, dv in re.findall(f'([{H_STEMS}]{{1,3}})逢?([{H_CHIS}]{{2}})', kq_kv_bd.split('此是贵人方')[0]):
    for c in nhom:
        khoi_bd[HAN_CAN[c]], viet_bd[HAN_CAN[c]] = HAN_CHI[dv[0]], HAN_CHI[dv[1]]
if sorted(khoi_bd) != sorted(CAN):
    sys.exit(f'LỖI đợt 4b:口诀 安天魁天钺诀 không đọc đủ 10 can: {khoi_bd}')
doi_chieu('Lưu Khôi (bảng bản mệnh 安天魁天钺诀)', khoi_bd, LD['Lưu Khôi']['ma'])
doi_chieu('Lưu Việt (bảng bản mệnh 安天魁天钺诀)', viet_bd, LD['Lưu Việt']['ma'])
for ten in ('Lưu Khôi', 'Lưu Việt'):
    LD[ten]['nguon'] = LD[ten]['nguon'].split(' [đợt 4b]')[0].rstrip('; ') + '; [đợt 4b] ' + '; '.join(KV_4B)
TH['luuDieu']['ghiChu'] = TH['luuDieu']['ghiChu'].split(' [đợt 4b]')[0].rstrip() + (
    ' [đợt 4b] Lưu Khôi / Lưu Việt: KHÔNG có bảng riêng và cổ thư Tử Vi đã tải không có 流魁/流鉞 (0/35 file); 4 trang chữ nói phép "an như nguyên cục" theo THIÊN CAN của đại hạn / lưu niên: '
    'hocvienlyso.org "Lưu Nguyệt, lưu Nhật, lưu thời" (「lưu khôi, lưu việt… đều theo đại nạn, lưu niên… Thiên can làm chuẩn để an giống như an nguyên Mệnh Bàn」), bản gốc tiếng Trung 99986luck.com '
    '(「流魁、流钺…均可依大限、流年…的天干为准来推查，查法和原命盘推查方法一样」), hocvienlyso.org Chương 4 (45) và trang "Lưu tinh". Bảng bản mệnh 安天魁天钺诀 (国学典籍网 ab.newdu.com) khớp 10/10 can với bảng Lưu Khôi / Lưu Việt của engine.')
TH['source'] = them_chu(TH['source'], f'{DAT4}b: nguồn chữ xác nhận Lưu Khôi / Lưu Việt an như bản mệnh theo can năm — nạp từ docs/tham-khao/tu-binh-nguon-dot4b.json (mục C4).', dau_cach=' ')
ghi('tieu-han-luu-dieu.json', TH)

print(f'XONG đợt 4 + 4b: Thiên Quan / Thiên Phúc / Thiên Trù có nguồn chữ (口诀 + bảng, khớp 10/10); thêm sao Lưu Niên Văn Tinh ({len(TQ["sao"])} sao tạp quỹ); '
      f'lưu tháng +{len(LUU_THANG_4B)} nguồn; Lưu Khôi / Lưu Việt +{len(KV_4B)} nguồn')
