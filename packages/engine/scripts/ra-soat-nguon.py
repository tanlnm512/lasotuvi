#!/usr/bin/env python3
"""
RÀ SOÁT + THỐNG KÊ NGUỒN của toàn bộ data engine (27/12/2026) — chạy lại được, KHÔNG sửa data.

Mỗi đoạn trích (trong data và trong file nghiên cứu) được so với ĐÚNG bản thảo đã tải về trong docs/tham-khao/raw/
theo 4 mức, dần nới lỏng:
  'nguyên vẹn'  — là chuỗi con của bản thảo sau khi bỏ khoảng trắng (bỏ markup wikitext, hợp nhất hoa/thường)
  'theo câu'    — đoạn là GHÉP nhiều câu không liền kề trong bản thảo (mỗi câu đều có mặt)
  'bỏ dấu câu'  — chỉ khớp khi bỏ thêm dấu câu
  'phủ x%'      — ≥90% các cụm 8 ký tự có mặt trong bản thảo (soát tay)
  'KHÔNG khớp'  — không đạt mức nào → tính là LỖI

Các bước:
  A. Cổ thư thần sát (than-sat-co-thu.json + coThuTuWeb): vanBan, câu口诀, số dòng ghi.
  B. Nguồn Việt thần sát (than-sat-vn-nghien-cuu.json): mỗi trích có ghi raw.
  C. Data thần sát (data/rules/than-sat.json): mọi đoạn 「…」 trong nguon.coThu phải nằm trong kho cổ thư.
  D. Tử Vi: mọi đoạn khẩu quyết của sao/vòng/bảng so với kho giáo trình + cổ thư + đợt 3.
  E. Nghiên cứu Tử Vi / Tử Bình (tu-vi-nguon-dot2.json, tu-vi-nguon-dot3.json, tu-binh-nguon-dot3.json): trích so với raw.
  F. Dẫn chiếu iztro trong data Tử Vi: file + số dòng có thật trong bản lưu iztro.
  G. Kinh Dịch: chạy lay-thap-duc.ts (không cờ) và ghi mã thoát.
  H. Gom mọi URL được dẫn trong data + nghiên cứu + SOURCES.md; --kiem-url: kiểm còn sống (có cache).
  I. Ghi thống kê markdown ra docs/tham-khao/thong-ke-nguon.md.

Chạy: python3 -I packages/engine/scripts/ra-soat-nguon.py [--kiem-url] [--khong-kinh-dich] [--khong-url]
Thoát mã 1 khi có LỖI (thiếu file raw, đoạn KHÔNG khớp, số dòng sai, dẫn chiếu iztro sai, chữ Hán Kinh Dịch lệch nguồn).
"""
import difflib
import glob
import copy
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, OrderedDict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
TK = os.path.join(ROOT, 'docs', 'tham-khao')
RAW = os.path.join(TK, 'raw')
DATA = os.path.join(ROOT, 'packages', 'engine', 'data')
NGAY = '28/12/2026'
KIEM_URL = '--kiem-url' in sys.argv
KHONG_KINH_DICH = '--khong-kinh-dich' in sys.argv
KHONG_URL = '--khong-url' in sys.argv

loi = []       # lỗi thật
ghi_chu = []   # chỗ khớp ở mức thấp hơn "nguyên vẹn" — để soát, không phải lỗi
_bo_dem = {}


def dem(nhom, *khoa, n=1):
    # chấp nhận cả dem(nhom, 'a', 'b') lẫn dem(nhom, ('a', 'b'))
    if len(khoa) == 1 and isinstance(khoa[0], tuple):
        khoa = khoa[0]
    _bo_dem.setdefault(nhom, Counter())[khoa] += n


def bang_tk(nhom):
    out = []
    for k, v in _bo_dem.get(nhom, {}).items():
        nhan = list(k)
        while len(nhan) > 1 and isinstance(nhan[0], tuple):  # phóng sự: khóa lồng nhau
            nhan = list(nhan[0]) + nhan[1:]
        out.append(f'{" ".join(map(str, nhan))}: {v}')
    return ' · '.join(out)


ANH = ('.png', '.jpg', '.jpeg', '.webp', '.gif', '.pdf')


def doc_file(d):
    """Đọc file raw. Ảnh/binary → '' : trích từ ảnh không so máy được (ghi nhận riêng)."""
    if os.path.splitext(d)[1].lower() in ANH:
        return ''
    return open(d, encoding='utf-8', errors='replace').read()


def json_mo(*phan):
    return json.load(open(os.path.join(ROOT, *phan), encoding='utf-8'))


def don_wiki(s):
    """Đưa markup Wikisource và cách hiển thị tương ứng trong data về CÙNG một ký hiệu trước khi so:
    chú nhỏ chữ {{SK notes|X}} ↔ "(小字注：X)"; chữ thiếu {{SKchar|N}} ↔ "〔缺字#N〕"."""
    s = re.sub(r'〔缺字#(\d+)〕', r'⟨缺字\1⟩', s)
    s = re.sub(r'\(小字注[：:]([^()]*)\)', r'⟨注\1⟩', s)
    s = re.sub(r'\{\{SKchar\|(\d+)\}\}', r'⟨缺字\1⟩', s, flags=re.I)
    s = re.sub(r'\{\{SK\s*notes\|((?:[^{}]|\{\{SKchar\|\d+\}\})*)\}\}', lambda m: '⟨注' + re.sub(r'\{\{SKchar\|(\d+)\}\}', r'⟨缺字\1⟩', m.group(1)) + '⟩', s, flags=re.I)
    return s


def chuan(s):
    """NFC + casefold, bỏ markup wikitext cơ bản, bỏ TOÀN BỘ khoảng trắng (kể cả \\u3000)."""
    s = unicodedata.normalize('NFC', don_wiki(s)).casefold()
    s = re.sub(r"'''|''|<poem>|</poem>|<br\s*/?>", '', s)
    s = re.sub(r'\{\{SK\s*(?:anchor|notes2?|qs\s*header|qs\s*footer|list)\|?', '', s, flags=re.I)
    s = re.sub(r'\{\{SKchar\|\d+\|([^}|]*)\|?', r'\1', s, flags=re.I)
    s = s.replace('{{', '').replace('}}', '')
    return re.sub(r'[\s\u3000\u00a0]+', '', s)


def gon(s):
    """Chặt hơn: bỏ cả dấu câu — chỉ giữ chữ và số."""
    return re.sub(r'[^\w\u3400-\u9fff]', '', chuan(s), flags=re.UNICODE)


TACH_CAU = re.compile(r'[。！？；.!?\n…]|[（(]小字注[：:]')


class Kho:
    """Kho bản thảo đã tải; so một đoạn trích theo 4 mức → (mức, chi tiết)."""

    def __init__(self, cac_duong):
        self.duong = sorted(set(cac_duong))
        self._c = None
        self._g = None

    @property
    def n(self):
        return sum(1 for d in self.duong if os.path.isfile(d))

    def _doc(self):
        if self._c is None:
            self._c = [chuan(doc_file(d)) for d in self.duong if os.path.isfile(d)]
        return self._c

    def _doc_gon(self):
        if self._g is None:
            self._g = [gon(doc_file(d)) for d in self.duong if os.path.isfile(d)]
        return self._g

    def phu(self, g):
        """Tỷ lệ 8-gram (bỏ dấu câu) của g có mặt trong kho; chỉ quét các file chứa ít nhất một 8-gram mẫu."""
        if len(g) < 8:
            return 0.0
        mau = {g[i:i + 8] for i in range(0, len(g) - 7, max(8, (len(g) - 7) // 12 + 1))}
        ung_vien = [r for r in self._doc_gon() if any(m in r for m in mau)]
        if not ung_vien:
            return 0.0
        tong = sum(1 for i in range(0, len(g) - 7) if any(g[i:i + 8] in r for r in ung_vien))
        return tong / (len(g) - 7)

    def khop(self, van_ban, toi_thieu=10):
        c = chuan(van_ban)
        if len(c) < toi_thieu:
            if len(c) >= 4 and any(c in r for r in self._doc()):
                return 'nguyên vẹn (ngắn)', ''
            return 'ngắn', c
        if any(c in r for r in self._doc()):
            return 'nguyên vẹn', ''
        cac_cau = [x for x in TACH_CAU.split(van_ban) if len(chuan(x)) >= toi_thieu]
        thieu = [x for x in cac_cau if not any(chuan(x) in r for r in self._doc())]
        if cac_cau and not thieu:
            return 'theo câu', f'{len(cac_cau)} câu ghép'
        if any(gon(van_ban) in r for r in self._doc_gon()):
            return 'bỏ dấu câu', ' / '.join(gop(x)[:60] for x in thieu[:2])
        g = gon(van_ban)
        phu = self.phu(g) if len(g) >= 8 else 0.0
        chi_tiet = (f'phủ {phu:.0%} — ' if phu else '') + ' / '.join(gop(x)[:90] for x in thieu[:3])
        if phu >= 0.9:
            return f'phủ {phu:.0%}', chi_tiet
        return 'KHÔNG khớp', chi_tiet

    def khac_biet(self, van_ban, toi_da=4):
        """So đoạn trích với cửa sổ khớp nhất trong kho → 'tên file: DATA【…】↔RAW【…】' (để soát từng chỗ lệch).
        Bỏ qua khác biệt chỉ ở ĐẦU/CUỐI đoạn (trích cắt ngắn hoặc nối đoạn)."""
        g = gon(van_ban)
        if len(g) < 8:
            return ''
        tot = (0.0, None, None)
        for d, r in zip([x for x in self.duong if os.path.isfile(x)], self._doc_gon()):
            mau = [g[i:i + 8] for i in range(0, len(g) - 7, max(4, (len(g) - 7) // 16 + 1))]
            dm = sum(1 for m in mau if m in r) / len(mau)
            if dm > tot[0]:
                tot = (dm, d, r)
        if tot[1] is None:
            return ''
        _, d, r = tot
        cua_tot, ph_tot = '', 0.0
        for dau in {g[:12], g[len(g) // 2: len(g) // 2 + 12]}:
            i = r.find(dau)
            while i != -1:
                for cua in (r[max(0, i - 20): i + int(len(g) * 1.6)], r[max(0, i - int(len(g) * 1.2)): i + len(g) + 20]):
                    p_ = sum(1 for k in range(0, len(g) - 7, 2) if g[k:k + 8] in cua) / max(1, (len(g) - 7) // 2)
                    if p_ > ph_tot:
                        cua_tot, ph_tot = cua, p_
                i = r.find(dau, i + 1)
        sm = difflib.SequenceMatcher(None, g, cua_tot, autojunk=False)
        le = []
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == 'equal':
                continue
            if i1 == 0 and i2 == 0 or i1 == len(g) and i2 == len(g):
                continue  # lệch chỉ ở mép đầu/cuối (cắt ngắn, nối đoạn)
            if len(cua_tot[j1:j2]) > 80:
                continue  # đoạn giải thích dài bị bỏ qua khi ghép trích
            le.append(f'DATA【{g[max(0, i1 - 4):i2 + 4]}】↔RAW【{cua_tot[max(0, j1 - 4):j2 + 4]}】')
        return f'{os.path.basename(d)}: ' + ' ; '.join(le[:toi_da]) if le else f'{os.path.basename(d)}: (chỉ khác ở mép/đoạn giải thích bị lược)'


def gop(s):
    return ' '.join((s or '').split())


def trich_url(s):
    """Mọi URL trong một chuỗi — dừng ở khoảng trắng, backslash (ký tự escape \\t của JSON), dấu đóng, dấu ba chấm.
    Cho phép cặp ngoặc đơn cân bằng trong đường dẫn (tên trang Wikisource kiểu `三命通會_(四庫全書本)/卷12`)."""
    return set(m.group(0) for m in re.finditer(r'https?://[^\s"\'<>()\]，。；、\\…]+(?:\([^()\s]*\)[^\s"\'<>()\]，。；、\\…]*)*', s or ''))


MA_CHAN = '200 (trang chặn)'


def la_trang_chan(url_cuoi):
    """Trang trả 200 nhưng URL đích cho biết đây là trang chặn / trang 404 mềm (vd tuvi.cohoc.net → 404.html?ref=ip-spam)."""
    return bool(re.search(r'404\.html|[?&]ref=ip-spam|captcha|access-denied|/blocked', url_cuoi or '', re.I))


def ghi_chu_url(kt, u=''):
    """Diễn giải ngắn một trạng thái URL (chỉ dựa trên mã/lỗi/chuỗi đích)."""
    ma, cuoi = kt.get('ma'), kt.get('cuoi', '')
    if ma == MA_CHAN:
        return 'trang trả 200 nhưng đẩy sang trang chặn/404 mềm — nội dung chỉ còn ở bản thảo đã tải trước đó'
    if ma == 404:
        return 'đã chết (404)' + (' — ảnh bảng gốc; Wayback cũng không lấy được' if '/uploads/' in u else '')
    if ma == 429:
        return 'bị giới hạn tạm khi kiểm lại (429) — không phải chết; bản thảo đã tải trước đó có ghi revid/sha256'
    if ma == 403:
        return 'chống bot (403) — bản thảo đã tải trước đó'
    if ma == 0:
        loi = kt.get('loi', '')
        return 'timeout' if 'timed out' in loi else 'không kết nối được (' + (loi[:60] or 'lỗi mạng') + ')'
    if ma == 400:
        return 'URL sai dạng (bị cắt ở dấu phẩy khi chép từ nguồn)'
    return ''


# ═════════════════════ A. Cổ thư thần sát ═════════════════════
print('A. Cổ thư thần sát')
ct = json_mo('docs', 'tham-khao', 'than-sat-co-thu.json')
vn = json_mo('docs', 'tham-khao', 'than-sat-vn-nghien-cuu.json')
CO_THU = []  # (tên, url, revid, file raw, ký tự)
KHO_CT = Kho(glob.glob(os.path.join(RAW, 'than-sat-co-thu', '*.wiki.txt')) + glob.glob(os.path.join(RAW, 'than-sat-co-thu-web', '*'))
             + glob.glob(os.path.join(RAW, 'than-sat-dot3', '*.wiki.txt')) + glob.glob(os.path.join(RAW, 'tu-vi-co-thu', '*.wiki.txt'))  # cổ thư Tử Vi (Thiên Khôi/Thiên Việt dẫn 安天魁天钺诀)
             + [f for f in glob.glob(os.path.join(RAW, 'nguon-dot4', '**', '*.txt'), recursive=True) + glob.glob(os.path.join(RAW, 'nguon-dot4b', '**', '*.txt'), recursive=True)])  # cổ thư + trang hiện đại tải ở đợt 4/4b


def cac_dong(duong):
    """Dòng 1-based theo ký tự xuống dòng `\\n` — cùng cách đếm với `grep -n` và các script nạp.
    KHÔNG dùng splitlines(): nó còn tách theo ký tự sang trang (\\f) của pdftotext, làm lệch số dòng."""
    return doc_file(duong).split('\n')


def dong_gan_nhat(van_ban, duong, dong_ghi):
    """(Khoảng cách số dòng, dòng thực tế) giữa dòng ghi và dòng GẦN NHẤT trong các dòng chứa đoạn mở đầu (14 ký tự) của trích.
    Trả (None, None) nếu không thấy."""
    dau = chuan(van_ban)[:14]
    if not dau:
        return None, None
    ds = [i + 1 for i, l in enumerate(cac_dong(duong)) if dau in chuan(l)]
    if not ds:
        return None, None
    x = min(ds, key=lambda v: abs(v - dong_ghi))
    return abs(x - dong_ghi), x


def kiem_doan(nhom, ten, van_ban, duong, dong, url, revid):
    """Một đoạn trích cổ thư: khớp file raw đã ghi (mức do Kho trả về); số dòng ghi phải đúng chỗ (±3 dòng)."""
    if not os.path.isfile(duong):
        loi.append((nhom, ten, f'thiếu file raw {os.path.relpath(duong, TK)}'))
        dem(nhom, ('đoạn', 'THIẾU RAW'))
        return False
    k = Kho([duong]).khop(van_ban)
    dem(nhom, ('đoạn', k[0]))
    if k[0] == 'KHÔNG khớp':
        loi.append((nhom, ten, f'vanBan KHÔNG khớp {os.path.basename(duong)}: {k[1]}'))
    elif k[0] not in ('nguyên vẹn', 'nguyên vẹn (ngắn)'):
        ghi_chu.append((nhom, ten, f'khớp ở mức "{k[0]}" ({os.path.basename(duong)})' + (f': {k[1]}' if k[1] else '')))
    m_dong = re.match(r'^(\d+)', str(dong))
    if m_dong:
        cach, dong_thuc = dong_gan_nhat(van_ban, duong, int(m_dong.group(1)))
        if cach is not None and cach > 3:
            loi.append((nhom, ten, f'số dòng lệch {cach}: ghi {dong}, thực tế {dong_thuc} ({os.path.basename(duong)})'))
            dem(nhom, ('số dòng', 'SAI'))
    CO_THU.append((ten, url, revid, os.path.basename(duong), len(chuan(van_ban))))
    return True


def kiem_khau_quyet(nhom, ten, ds, tap_tin):
    for q in ds or []:
        dem(nhom, ('câu口诀',))
        k = KHO_CT.khop(q, 6)
        if k[0] == 'KHÔNG khớp':
            loi.append((nhom, ten, f'câu口诀 KHÔNG khớp raw: {k[1]} ({os.path.basename(tap_tin)})'))
            dem(nhom, ('câu口诀', 'KHÔNG khớp'))


for c in ct['chuong']:
    if kiem_doan('A1 cổ thư thần sát', c['id'], c['vanBan'], os.path.join(RAW, 'than-sat-co-thu', os.path.basename(c['tapTin'])), c['dong'], c['url'], c['revid']):
        kiem_khau_quyet('A1 cổ thư thần sát', c['id'], c.get('khoQuyet'), c['tapTin'])
    for p_ in c.get('nguonPhu') or []:
        ten_p = f"{c['id']} (phụ: {p_.get('tenTrang')})"
        if kiem_doan('A1 cổ thư thần sát', ten_p, p_['vanBan'], os.path.join(RAW, 'than-sat-co-thu', os.path.basename(p_['tapTin'])), p_['dong'], p_['url'], p_['revid']):
            kiem_khau_quyet('A1 cổ thư thần sát', ten_p, p_.get('khoQuyet'), p_['tapTin'])
dem('A1 cổ thư thần sát', ('chương',), n=len(ct['chuong']))
for w in vn.get('coThuTuWeb') or []:
    if not w.get('vanBan') or w.get('trangThai') == 'không tìm thấy':
        dem('A2 cổ thư web', ('mục ghi nhận "không tìm thấy"',))
        continue
    duong = os.path.join(TK, w['tapTinRaw']) if str(w['tapTinRaw']).startswith('raw/') else os.path.join(RAW, w['tapTinRaw'])
    if kiem_doan('A2 cổ thư web', w['id'], w['vanBan'], duong, w.get('dong'), w['url'], w.get('revid')):
        kiem_khau_quyet('A2 cổ thư web', w['id'], w.get('khoQuyet'), w['tapTinRaw'])
dem('A2 cổ thư web', ('mục',), n=len(vn.get('coThuTuWeb') or []))

# ═════════════════════ B. Nguồn Việt thần sát ═════════════════════
print('B. Nguồn Việt thần sát')
theo_site = OrderedDict()
nguon_vn = 0
tap_tin_vn = set()


def kiem_nguon_viet(nhom, muc, n):
    host = urllib.parse.urlparse(n['url']).netloc.replace('www.', '')
    s = theo_site.setdefault(host, {'nguon': 0, 'trich': 0, 'muc': Counter()})
    s['nguon'] += 1
    if n.get('trich') and n.get('raw'):
        s['trich'] += 1
        dem(nhom, ('trích',))
        duong = os.path.join(TK, n['raw'])
        if not os.path.isfile(duong):
            loi.append((nhom, muc, f"thiếu file raw {n['raw']}"))
            dem(nhom, ('trích', 'THIẾU RAW'))
            return
        tap_tin_vn.add(duong)
        k = Kho([duong]).khop(n['trich'])
        dem(nhom, ('trích', k[0]))
        s['muc'][k[0]] += 1
        if k[0] == 'KHÔNG khớp':
            loi.append((nhom, muc, f"trích KHÔNG khớp {os.path.basename(duong)}: {k[1]}"))
        elif k[0] not in ('nguyên vẹn', 'nguyên vẹn (ngắn)'):
            ghi_chu.append((nhom, muc, f'trích khớp ở mức "{k[0]}" ({os.path.basename(duong)})'))


for nhom_id, muc in list(vn['thanSat'].items()) + list(vn['themNgoaiDanhSach'].items()):
    for n in muc.get('nguon') or []:
        nguon_vn += 1
        kiem_nguon_viet('B nguồn Việt thần sát', muc.get('ten', nhom_id), n)
dem('B nguồn Việt thần sát', ('nguồn',), n=nguon_vn)
dem('B nguồn Việt thần sát', ('file raw dùng',), n=len(tap_tin_vn))

# ═════════════════════ C. Data thần sát: 「…」 trong coThu ═════════════════════
print('C. Data thần sát')
ts = json_mo('packages', 'engine', 'data', 'rules', 'than-sat.json')
ds = ts['thanSat']
cap = Counter()
for k, x in ds.items():
    cap[x['nguon']['capDo']] += 1
    # 「…」 cho phép MỘT cấp lồng nhau (trích nguyên văn có thể chứa 「」 của chính cổ thư, vd 「…號「唐符」…」)
    for q in re.findall(r'「((?:[^」]|「[^」]*」){6,})」', x['nguon'].get('coThu') or ''):
        dem('C data thần sát', ('「…」',))
        kq = KHO_CT.khop(q)
        if kq[0] == 'KHÔNG khớp':
            dem('C data thần sát', ('「…」', 'KHÔNG khớp'))
            loi.append(('C data thần sát', x['ten'], f'đoạn 「…」 KHÔNG nằm trong kho cổ thư: {kq[1]}'))
dem('C data thần sát', ('sát',), n=len(ds))
dem('C data thần sát', ('nguồn Việt dẫn',), n=sum(len(x['nguon'].get('viet') or []) for x in ds.values()))

# ═════════════════════ D. Tử Vi: khẩu quyết so với bản thảo ═════════════════════
print('D. Tử Vi — khẩu quyết so với bản thảo')
duong_tv = []
for thu_muc in ('tu-vi-giao-trinh', 'tu-vi-co-thu', 'tu-vi-dot3', 'nguon-dot4', 'nguon-dot4b'):  # bản thảo Tử Vi + bản tải ở đợt 4/4b (Tử Vi Giảng Minh, thangpham…)
    for f in glob.glob(os.path.join(RAW, thu_muc, '**', '*'), recursive=True):
        if f.endswith('.txt') and os.path.isfile(f) and not os.path.basename(f).startswith('_'):
            duong_tv.append(f)
KHO_TV = Kho(duong_tv)
dem('D Tử Vi', ('file trong kho',), n=KHO_TV.n)


def cac_doan(s):
    """Tách chuỗi khoQuyet thành các đoạn phải so: theo '‖', xuống dòng, ' / ' (người lập bảng nối 2 đoạn rời), '(… ' (đoạn riêng tắt)."""
    for phan in re.split(r'\s*‖\s*|\n+|\s/\s+(?=\S)|\(\.\.\.?\s*(?=\S)|（…\s*', s or ''):
        p = gop(phan)
        if len(chuan(p)) >= 12:
            yield p


def tach_nhan(p):
    """Các ứng viên sau khi BỎ NHÃN nguồn đứng trước trích dẫn (khoQuyet trong data Tử Vi thường có dạng
    "ncc.com.tw 安星訣: <trích>" hoặc "Kèm quyết cổ thư (…): 20. — <trích>"). Trả [đoạn gốc, các ứng viên…]."""
    uc = [p]
    for sep in (': ', '：', ' — ', ':'):
        i = p.find(sep)
        if i != -1:
            uc.append(p[i + len(sep):])
            j = p.find(sep, i + len(sep))
            if j != -1:
                uc.append(p[j + len(sep):])
    uc += re.findall(r'「([^」]+)」', p) + re.findall(r'[“"]([^”"]{8,})[”"]', p)
    uc.append(re.sub(r'\s*[(（]\s*(bảng|xem bảng|ảnh)\b[^()（）]*[)）]\s*$', '', p))  # bỏ chú thích "(bảng dạng ảnh …)" người lập bảng dán sau trích dẫn
    return [re.sub(r'^\d{1,2}\.\s*[—–-]\s*', '', u).strip() for u in uc]


def hang(muc):
    """Thứ tự mức khớp để chọn ứng viên tốt nhất."""
    if muc == 'nguyên vẹn':
        return 6
    if muc == 'theo câu':
        return 5
    if muc == 'bỏ dấu câu':
        return 4
    if muc.startswith('phủ'):
        return 1 + int(re.sub(r'\D', '', muc) or 0) / 100
    return 0.5 if muc == 'KHÔNG khớp' else 0


so_muc_tv = Counter()
for f in sorted(glob.glob(os.path.join(DATA, 'tu-vi', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    ten_f = os.path.basename(f)
    so_muc_tv['mục'] += len(d.get('sao', [])) + len(d.get('chinhTinh', [])) + sum(len(v.get('sao', [])) for v in d.get('vong', []))

    def duyet(obj, ten):
        if isinstance(obj, dict):
            t = obj.get('ten') if isinstance(obj.get('ten'), str) else ten
            for k, v in obj.items():
                if k.startswith('khoQuyet') and isinstance(v, str):
                    so_muc_tv['mục có khẩu quyết' if v else 'mục không khẩu quyết'] += 1
                    for p in cac_doan(v):
                        kq = KHO_TV.khop(p)
                        if kq[0] == 'nguyên vẹn':
                            dem('D Tử Vi', ('đoạn', 'nguyên vẹn'))
                            continue
                        tot, u_tot = kq, p
                        for u in tach_nhan(p)[1:]:
                            if len(chuan(u)) >= 12:
                                k2 = KHO_TV.khop(u)
                                if hang(k2[0]) > hang(tot[0]):
                                    tot, u_tot = k2, u
                        if tot[0] == 'nguyên vẹn':
                            dem('D Tử Vi', ('đoạn', 'nguyên vẹn (sau khi bỏ nhãn nguồn)'))
                        elif tot[0] == 'KHÔNG khớp':
                            m_phu = re.match(r'phủ (\d+)%', tot[1])
                            phu = int(m_phu.group(1)) / 100 if m_phu else 0.0
                            if phu >= 0.5:
                                dem('D Tử Vi', ('đoạn', 'TRÍCH DẪN LỆCH bản thảo (soát tay)'))
                                ghi_chu.append(('D Tử Vi', f'{ten_f}: {t}', f'TRÍCH DẪN LỆCH bản thảo đã tải ({tot[1].split(" — ")[0]}): {gop(u_tot)[:170]}'))
                            else:
                                dem('D Tử Vi', ('đoạn', 'chú thích / lời diễn giải của người lập bảng'))
                        else:
                            dem('D Tử Vi', ('đoạn', tot[0]))
                            le = KHO_TV.khac_biet(u_tot) if not tot[0].startswith('theo câu') else ''
                            ghi_chu.append(('D Tử Vi', f'{ten_f}: {t}', f'khớp ở mức "{tot[0]}" ({os.path.basename(ten_f)}): {gop(u_tot)[:90]}' + (f' — {tot[1]}' if tot[1] and not le else '') + (f' — LỆCH: {le}' if le else '')))
                elif isinstance(v, (dict, list)):
                    duyet(v, t)
        elif isinstance(obj, list):
            for x in obj:
                duyet(x, ten)
    duyet(d, '')
for k, v in so_muc_tv.items():
    dem('D Tử Vi', (k,), n=v)

# ═════════════════════ E. Nghiên cứu (Tử Vi, Tử Bình) ═════════════════════
print('E. Nghiên cứu')


def kiem_nghien_cuu(ten_f):
    tv = json_mo('docs', 'tham-khao', ten_f)
    nhom = 'E ' + ten_f
    kho_e = Kho([d for d in duong_tv] + glob.glob(os.path.join(RAW, 'than-sat-dot3', '*')) + glob.glob(os.path.join(RAW, 'than-sat-co-thu-web', '*'))
                + [f for f in glob.glob(os.path.join(RAW, 'nguon-dot4', '**', '*'), recursive=True) + glob.glob(os.path.join(RAW, 'nguon-dot4b', '**', '*'), recursive=True)
                   if f.endswith('.txt')])  # bản thảo đợt 4 + 4b

    def duyet_nguon(obj, ten):
        if isinstance(obj, dict):
            duong_raw = obj.get('raw') or obj.get('tapTinRaw')
            if isinstance(obj.get('trich'), (str, list)) and isinstance(duong_raw, str):
                cac_trich = obj['trich'] if isinstance(obj['trich'], list) else [obj['trich']]
                dem(nhom, ('trích',), n=len(cac_trich))
                duong = os.path.join(TK, duong_raw)
                if not os.path.isfile(duong):
                    loi.append((nhom, ten, f"thiếu file raw {duong_raw}"))
                    dem(nhom, ('trích', 'THIẾU RAW'), n=len(cac_trich))
                else:
                    L = cac_dong(duong)
                    la_anh = os.path.splitext(duong)[1].lower() in ANH
                    if la_anh:
                        dem(nhom, ('trích', 'ảnh — không so máy được'), n=len(cac_trich))
                    for t in cac_trich:
                        if la_anh:
                            continue
                        kq = Kho([duong]).khop(t)
                        dem(nhom, ('trích', kq[0]))
                        if kq[0] == 'KHÔNG khớp':
                            loi.append((nhom, ten, f"trích KHÔNG khớp {duong_raw}: {kq[1]}"))
                        elif kq[0] not in ('nguyên vẹn', 'nguyên vẹn (ngắn)'):
                            ghi_chu.append((nhom, ten, f'trích khớp ở mức "{kq[0]}": {kq[1]}'))
                        m_dong = re.match(r'^(\d+)', str(obj.get('dong') or ''))
                        if m_dong and not la_anh:
                            cach, dong_thuc = dong_gan_nhat(t, duong, int(m_dong.group(1)))
                            if cach is not None and cach > 3:
                                loi.append((nhom, ten, f'số dòng lệch {cach}: ghi {obj.get("dong")}, thực tế {dong_thuc} ({duong_raw})'))
                                dem(nhom, ('số dòng', 'SAI'))
            for v in obj.values():
                if isinstance(v, (dict, list)):
                    duyet_nguon(v, ten or str(obj.get('ten') or obj.get('id') or ''))
        elif isinstance(obj, list):
            for x in obj:
                duyet_nguon(x, ten)
    duyet_nguon(tv.get('mucTieu', {}), '')
    return nhom


cac_nhom_e = [kiem_nghien_cuu(t) for t in ('tu-vi-nguon-dot2.json', 'tu-vi-nguon-dot3.json', 'tu-binh-nguon-dot3.json', 'tu-binh-tu-vi-nguon-dot4.json', 'tu-binh-nguon-dot4b.json') if os.path.isfile(os.path.join(TK, t))]

# ═════════════════════ F. Dẫn chiếu iztro ═════════════════════
print('F. Dẫn chiếu iztro')
IZ_RE = re.compile(r'(src/[\w/.-]+\.ts)\s*·\s*(\w+)\s*(?:\(L(\d+)(?:[–-](\d+))?\))?')
for f in sorted(glob.glob(os.path.join(DATA, 'tu-vi', '*.json'))):
    s = open(f, encoding='utf-8').read()
    if 'github.com/SylarLong/iztro' not in s:
        dem('F iztro', ('file không dẫn iztro',))
        continue
    dem('F iztro', ('file có dẫn iztro',))
    for m in IZ_RE.finditer(s):
        dem('F iztro', ('dẫn chiếu',))
        duong = os.path.join(RAW, 'iztro', m.group(1))
        if not os.path.isfile(duong):
            loi.append(('F iztro', os.path.basename(f), f'file iztro không có trong bản lưu: {m.group(1)}'))
            dem('F iztro', ('dẫn chiếu', 'SAI'))
            continue
        cuoi = int(m.group(4) or m.group(3) or 0)
        if cuoi > len(cac_dong(duong)):
            loi.append(('F iztro', os.path.basename(f), f'L{m.group(3)}–{m.group(4)} vượt số dòng của {m.group(1)}'))
            dem('F iztro', ('dẫn chiếu', 'SAI số dòng'))

# ═════════════════════ G. Kinh Dịch ═════════════════════
print('G. Kinh Dịch')
ket_qua_kd = 'bỏ qua (--khong-kinh-dich)'
if not KHONG_KINH_DICH:
    kq = subprocess.run(['npx', 'tsx', 'packages/engine/scripts/lay-thap-duc.ts'], cwd=ROOT, capture_output=True, text=True)
    ket_qua_kd = f'exit {kq.returncode}' + ('' if kq.returncode == 0 else f' — {kq.stdout[-300:]} {kq.stderr[-300:]}')
    if kq.returncode != 0:
        loi.append(('G Kinh Dịch', 'lay-thap-duc.ts', ket_qua_kd))

# ═════════════════════ H. URL ═════════════════════
print('H. URL')
url_dung = Counter()
url_nhom = {}
if not KHONG_URL:
    for f in sorted(glob.glob(os.path.join(DATA, '**', '*.json'), recursive=True)):
        nhom_u = 'data/' + os.path.relpath(os.path.dirname(f), DATA)
        for u in trich_url(json.dumps(json.load(open(f, encoding='utf-8')), ensure_ascii=False)):
            u = u.rstrip('.,;')
            url_dung[u] += 1
            url_nhom.setdefault(u, set()).add(nhom_u)
    for f in ('than-sat-co-thu.json', 'than-sat-vn-nghien-cuu.json', 'tu-vi-nguon-dot2.json', 'tu-vi-nguon-dot3.json', 'tu-binh-nguon-dot3.json', 'tu-binh-tu-vi-nguon-dot4.json'):
        if os.path.isfile(os.path.join(TK, f)):
            for u in trich_url(open(os.path.join(TK, f), encoding='utf-8').read()):
                u = u.rstrip('.,;')
                url_dung[u] += 1
                url_nhom.setdefault(u, set()).add('nghiên cứu/' + f)
    for u in trich_url(open(os.path.join(ROOT, 'SOURCES.md'), encoding='utf-8').read()):
        url_dung.setdefault(u.rstrip('.,;'), 0)
        url_nhom.setdefault(u.rstrip('.,;'), set()).add('SOURCES.md')
dem('H URL', ('URL khác nhau',), n=len(url_dung))
trang_thai_url = {}
f_cache = os.path.join(TK, 'ra-soat-nguon-url.json')
if url_dung and os.path.isfile(f_cache):
    trang_thai_url = json.load(open(f_cache, encoding='utf-8'))  # dùng ngay cả khi không --kiem-url để báo cáo vẫn ghi trạng thái đã biết
    for kt in trang_thai_url.values():
        if kt.get('ma') == 200 and la_trang_chan(kt.get('cuoi', '')):
            kt['ma'] = MA_CHAN
if KIEM_URL and url_dung:
    ua = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
    nghi_them = {}  # host vừa trả 429 → các lần sau trên host đó nghỉ lâu hơn (tránh bị giới hạn tiếp)
    for i, u in enumerate(sorted(url_dung)):
        if trang_thai_url.get(u, {}).get('ma') not in (None, 0, 429):  # 0 = lỗi mạng tạm; 429 = bị chặn tạm → thử lại
            continue
        kt = {'ngay': NGAY}
        host_u = urllib.parse.urlsplit(u).netloc
        time.sleep(nghi_them.get(host_u, 0))
        try:
            # URL có chữ không phải ASCII (tên trang Wikisource chữ Hán) phải mã hóa phần đường dẫn
            phan = urllib.parse.urlsplit(u)
            u_ma = urllib.parse.urlunsplit((phan.scheme, phan.netloc, urllib.parse.quote(phan.path, safe='/~:@!$&\'*+,;=()'), urllib.parse.quote(phan.query, safe='=&%:+,./~@!$\'()*;?[]'), ''))
            req = urllib.request.Request(u_ma, headers={'User-Agent': ua, 'Accept-Language': 'vi,en;q=0.7'}, method='GET')
            with urllib.request.urlopen(req, timeout=25) as r:
                kt.update({'ma': r.status, 'cuoi': r.geturl() if r.geturl() != u else ''})
        except urllib.error.HTTPError as e:
            kt['ma'] = e.code
        except Exception as e:  # timeout, DNS, SSL…
            kt.update({'ma': 0, 'loi': str(e)[:80]})
        if kt.get('ma') == 200 and la_trang_chan(kt.get('cuoi', '')):
            kt['ma'] = MA_CHAN  # 200 nhưng bị đưa sang trang chặn/trang 404 mềm → không tính là "sống"
        if kt.get('ma') == 429:
            nghi_them[host_u] = 15
        trang_thai_url[u] = kt
        if i % 10 == 9:
            json.dump(trang_thai_url, open(f_cache, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        time.sleep(4)
    json.dump(trang_thai_url, open(f_cache, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ═════════════════════ H2. sha256 của bản thảo ═════════════════════
print('H2. sha256 bản thảo')
_da_sha = {}


def kiem_sha(duong_tk, sha_ghi, ten):
    """sha256 ghi trong data/nghiên cứu phải là tiền tố của sha256 thật của file bản thảo (đường dẫn tính từ docs/tham-khao/)."""
    duong_tk = str(duong_tk).strip().replace('docs/tham-khao/', '')
    g = re.sub(r'[^0-9a-f]', '', str(sha_ghi).lower())
    if len(g) < 8:
        dem('H2 sha256', ('KHÔNG đọc được',))
        loi.append(('H2 sha256', ten, f'giá trị sha256 không đọc được: {sha_ghi!r} ({duong_tk})'))
        return
    if duong_tk not in _da_sha:
        p_ = os.path.join(TK, duong_tk)
        _da_sha[duong_tk] = hashlib.sha256(open(p_, 'rb').read()).hexdigest() if os.path.isfile(p_) else None
    thuc = _da_sha[duong_tk]
    if thuc is None:
        dem('H2 sha256', ('THIẾU RAW',))
        loi.append(('H2 sha256', ten, f'thiếu file bản thảo {duong_tk}'))
    elif thuc.startswith(g):
        dem('H2 sha256', ('khớp',))
    else:
        dem('H2 sha256', ('SAI',))
        loi.append(('H2 sha256', ten, f'{duong_tk}: ghi {g[:16]}…, thực tế {thuc[:16]}…'))


def duyet_sha(obj, ten):
    """Mọi đối tượng {raw | tapTinRaw, sha256} trong file nghiên cứu."""
    if isinstance(obj, dict):
        duong_raw = obj.get('raw') or obj.get('tapTinRaw')
        if isinstance(duong_raw, str) and isinstance(obj.get('sha256'), str):
            kiem_sha(duong_raw, obj['sha256'], ten)
        for v in obj.values():
            if isinstance(v, (dict, list)):
                duyet_sha(v, ten or str(obj.get('ten') or obj.get('id') or ''))
    elif isinstance(obj, list):
        for x in obj:
            duyet_sha(x, ten)


for f in sorted(glob.glob(os.path.join(TK, '*.json'))):
    duyet_sha(json.load(open(f, encoding='utf-8')), os.path.basename(f))
SHA_TRONG_CHUOI = re.compile(r'(?:bản lưu|bản thảo): (?:docs/tham-khao/)?([^;()]+?)(?:, dòng [^;]*)?;\s+sha256 ([0-9a-f]{8,64})')
for f in sorted(glob.glob(os.path.join(DATA, '**', '*.json'), recursive=True)):
    for m in SHA_TRONG_CHUOI.finditer(open(f, encoding='utf-8').read()):
        kiem_sha(m.group(1), m.group(2), os.path.basename(f))
dem('H2 sha256', ('file bản thảo đã kiểm',), n=sum(1 for v in _da_sha.values() if v))

# ═════════════════════ J. Luận vận/năm (đợt 5) — trích dẫn trong file nghiên cứu + data ═════════════════════
print('J. Luận vận/năm')
NHOM_J = 'J luận vận/năm'
_CHUAN_CACHE = {}


def _chuan_offset(duong):
    """(chuỗi đã bỏ khoảng trắng, mảng offset gốc của từng ký tự) của một bản thảo — tính một lần."""
    if duong not in _CHUAN_CACHE:
        van_ban = doc_file(duong)
        chu, off = [], []
        for i, ky_tu in enumerate(van_ban):
            if not KY_TU_TRANG_J.match(ky_tu):
                chu.append(ky_tu)
                off.append(i)
        _CHUAN_CACHE[duong] = (''.join(chu), off, van_ban)
    return _CHUAN_CACHE[duong]


def _dong_cua_trich(duong, trich, dong_ghi):
    """Số dòng (đếm theo ký tự \\n) nơi BẮT ĐẦU một trích dẫn trong bản thảo, hoặc None nếu không thấy."""
    chu, off, van_ban = _chuan_offset(duong)
    t = chuan(trich)
    vi_tri = [m.start() for m in re.finditer(re.escape(t), chu)]
    if not vi_tri:
        return None
    dong = [van_ban.count('\n', 0, off[v]) + 1 for v in vi_tri]
    return min(dong, key=lambda x: abs(x - dong_ghi))


KY_TU_TRANG_J = re.compile(r'\s')
F_VN_CT = os.path.join(TK, 'tu-binh-van-nam-co-thu-dot5.json')
F_VN_DL = os.path.join(DATA, 'rules', 'van-nam-luan.json')
if os.path.isfile(F_VN_CT):
    for d in json.load(open(F_VN_CT, encoding='utf-8')).get('doanCoThu', []):
        duong = os.path.join(TK, d['raw'])
        if not os.path.isfile(duong):
            loi.append((NHOM_J, d['id'], f"thiếu file raw {d['raw']}"))
            continue
        kq_ = Kho([duong]).khop(d['trich'])
        dem(NHOM_J, ('nghiên cứu trích', kq_[0]))
        if kq_[0] not in ('nguyên vẹn', 'nguyên vẹn (ngắn)'):
            loi.append((NHOM_J, d['id'], f"trích khớp ở mức \"{kq_[0]}\": {kq_[1]}"))
        # trích của đợt 5 bắt đầu GIỮA dòng (bản thảo Wikisource xuống dòng giữa chừng) → soi trên chuỗi đã bỏ khoảng trắng
        # rồi suy ngược về số dòng bằng offset gốc (cùng cách cắt của bo-sung-van-nam-luan.py); nhiều lần xuất hiện → lấy bản gần số ghi
        dong_thuc = _dong_cua_trich(duong, d['trich'], int(d['dong']))
        cach = abs(dong_thuc - int(d['dong'])) if dong_thuc else None
        if cach is None or cach > 3:
            loi.append((NHOM_J, d['id'], f'số dòng lệch {cach}: ghi {d["dong"]}, thực tế {dong_thuc}'))
            dem(NHOM_J, ('số dòng', 'SAI'))
        else:
            dem(NHOM_J, ('số dòng', 'khớp'))
        dem(NHOM_J, ('nghiên cứu dịch', 'có' if str(d.get('dich', '')).strip() else 'CHƯA'))
        if not str(d.get('dich', '')).strip():
            loi.append((NHOM_J, d['id'], 'chưa có bản dịch `dich`'))
if os.path.isfile(F_VN_DL):
    du_lieu = json.load(open(F_VN_DL, encoding='utf-8'))
    kho_ct = Kho(glob.glob(os.path.join(RAW, 'than-sat-co-thu', '*.wiki.txt')) + glob.glob(os.path.join(RAW, 'than-sat-co-thu-web', '*')))
    for id_, c in du_lieu.get('coThu', {}).items():
        kq_ = kho_ct.khop(c['trich'])
        dem(NHOM_J, ('data trích', kq_[0]))
        if kq_[0] not in ('nguyên vẹn', 'nguyên vẹn (ngắn)'):
            loi.append((NHOM_J, f'data coThu {id_}', f"trích khớp ở mức \"{kq_[0]}\": {kq_[1]}"))
    # câu luật của từng khoá: không rỗng, không còn {…}, tham số {…} nằm trong params, quy tắc heuristic phải nhắc heuristic
    for q in du_lieu.get('quyTac', []):
        dem(NHOM_J, ('data quy tắc',))
        for k, v in q.get('khoa', {}).items():
            dem(NHOM_J, ('data khoá',))
            cau = str(v.get('vanBan', ''))
            thua = set(re.findall(r'\{([a-zA-Z0-9]+)\}', cau)) - set(q.get('params', []))
            if not cau.strip() or thua or re.search(r'[{}]', re.sub(r'\{[a-zA-Z0-9]+\}', '', cau)):
                loi.append((NHOM_J, f'data {q.get("id")}/{k}', f'vanBan rỗng hoặc tham số lạ {sorted(thua)}'))
                dem(NHOM_J, ('data khoá', 'SAI'))
            if q.get('loai') == 'heuristic' and 'heuristic' not in cau.lower():
                loi.append((NHOM_J, f'data {q.get("id")}/{k}', 'quy tắc heuristic mà câu không nhắc heuristic'))
    dem(NHOM_J, ('data khoá', 'trong',), n=0)  # giữ thứ tự cột ổn định
else:
    dem(NHOM_J, ('data', 'THIẾU file'))

# ═════════════════════ K. Luận Tử Vi (đợt 6) — trích dẫn trong file nghiên cứu + data ═════════════════════
print('K. Luận Tử Vi')
NHOM_K = 'K luận Tử Vi'
F_TV_CT = os.path.join(TK, 'tu-vi-luan-co-thu-dot6.json')
F_TV_DL = os.path.join(DATA, 'tu-vi', 'luan-giai.json')
_nghiem_cuu_tv = {}
if os.path.isfile(F_TV_CT):
    _kho_tv = Kho(glob.glob(os.path.join(RAW, 'tu-vi-co-thu', '*.wiki.txt')))
    for d in json.load(open(F_TV_CT, encoding='utf-8')).get('doan', []):
        _nghiem_cuu_tv[d['id']] = d
        duong = os.path.join(TK, d['raw'])
        if not os.path.isfile(duong):
            loi.append((NHOM_K, d['id'], f"thiếu file raw {d['raw']}"))
            continue
        kq_ = Kho([duong]).khop(d['trich'])
        dem(NHOM_K, ('nghiên cứu trích', kq_[0]))
        if kq_[0] not in ('nguyên vẹn', 'nguyên vẹn (ngắn)'):
            loi.append((NHOM_K, d['id'], f"trích khớp ở mức \"{kq_[0]}\": {kq_[1]}"))
        # trích của đợt 6 cắt theo dòng thơ/nguyên văn (có thể bắt đầu giữa dòng) → soi trên chuỗi đã bỏ khoảng trắng, suy số dòng bằng offset
        dong_thuc = _dong_cua_trich(duong, d['trich'], int(d['dong']))
        cach = abs(dong_thuc - int(d['dong'])) if dong_thuc else None
        if cach is None or cach > 0:
            loi.append((NHOM_K, d['id'], f'số dòng lệch {cach}: ghi {d["dong"]}, thực tế {dong_thuc}'))
            dem(NHOM_K, ('số dòng', 'SAI'))
        else:
            dem(NHOM_K, ('số dòng', 'khớp'))
        dem(NHOM_K, ('nghiên cứu dịch', 'có' if str(d.get('dich', '')).strip() else 'CHƯA'))
        if not str(d.get('dich', '')).strip():
            loi.append((NHOM_K, d['id'], 'chưa có bản dịch `dich`'))
    dem(NHOM_K, ('theo nhóm',), n=0)  # giữ cột ổn định
    for nhom_ in sorted({d['nhom'] for d in _nghiem_cuu_tv.values()}):
        dem(NHOM_K, ('nhóm ' + nhom_,), n=sum(1 for d in _nghiem_cuu_tv.values() if d['nhom'] == nhom_))
if os.path.isfile(F_TV_DL):
    du_lieu = json.load(open(F_TV_DL, encoding='utf-8'))
    if not _nghiem_cuu_tv:
        _kho_tv = Kho(glob.glob(os.path.join(RAW, 'tu-vi-co-thu', '*.wiki.txt')))
    for id_, c in du_lieu.get('doan', {}).items():
        kq_ = _kho_tv.khop(c['trich'])
        dem(NHOM_K, ('data trích', kq_[0]))
        if kq_[0] not in ('nguyên vẹn', 'nguyên vẹn (ngắn)'):
            loi.append((NHOM_K, f'data {id_}', f"trích khớp ở mức \"{kq_[0]}\": {kq_[1]}"))
        goc = _nghiem_cuu_tv.get(id_)
        if goc is None:
            loi.append((NHOM_K, f'data {id_}', 'không có trong file nghiên cứu'))
        elif chuan(goc['trich']) != chuan(c['trich']):
            loi.append((NHOM_K, f'data {id_}', 'trich khác với file nghiên cứu'))
        kiem_sha(c.get('raw'), c.get('sha256'), f'data luan-giai {id_}')
        # mọi tham số {…} của mẫu chủ đề đều là tên engine biết điền
    for mau, chu in du_lieu.get('mauChuDe', {}).items():
        thua = set(re.findall(r'\{([a-zA-Z0-9]+)\}', chu)) - {'sao', 'saoHan', 'chi', 'nhomChi', 'gioi', 'cauHoi', 'cung', 'so', 'tuoi', 'nam', 'canChi', 'tenMuc'}
        if thua:
            loi.append((NHOM_K, f'mauChuDe {mau}', f'tham số lạ {sorted(thua)}'))
    for k, ten in du_lieu.get('anhXaSao', {}).items():
        if not isinstance(ten, list):
            loi.append((NHOM_K, f'anhXaSao {k}', 'không phải danh sách'))
    # 岁君 / 斗君 không phải sao an trong lá số — engine chỉ được ghép chúng qua nhánh riêng (quy ước in trong data)
    for k in ('岁君', '斗君'):
        if du_lieu.get('anhXaSao', {}).get(k) != []:
            loi.append((NHOM_K, f'anhXaSao {k}', 'phải là danh sách rỗng (không phải sao của lá số)'))
    if not any(('斗君' in q and 'MỒNG MỘT THÁNG GIÊNG' in q) for q in du_lieu.get('quyUoc', [])):
        loi.append((NHOM_K, 'quyUoc', 'thiếu dòng giải thích vì sao không ghép các câu 斗君 vào cung'))
    # bảng ánh xạ hóa: mỗi giá trị hoa → khoá Hán, tên engine phải đúng là "Hóa <hoa>"
    for hoa, khoa in du_lieu.get('anhXaHoa', {}).items():
        if du_lieu.get('anhXaSao', {}).get(khoa) != ['Hóa ' + hoa]:
            loi.append((NHOM_K, f'anhXaHoa {hoa}', f'khoá {khoa} không khớp anhXaSao'))
        else:
            dem(NHOM_K, ('ánh xạ hóa', 'khớp'))
    # tiêu đề tiếng Việt của đoạn hỏi–đáp / luận hạn: khớp file do flash dịch, không chữ Hán
    f_ten_viet = os.path.join(TK, 'tu-vi-luan-ten-viet-dot6.json')
    ten_viet = {x['id']: x['tenViet'] for x in json.load(open(f_ten_viet, encoding='utf-8'))} if os.path.isfile(f_ten_viet) else {}
    for id_, c in du_lieu.get('doan', {}).items():
        can = c.get('nhom') in ('H', 'L', 'L.anSao', 'L.kyCat') or id_ in ('m_van_岁君', 'm_van_斗君')
        tv = c.get('tenViet')
        if can:
            if not tv:
                loi.append((NHOM_K, f'data {id_}', 'thiếu tenViet'))
            elif ten_viet.get(id_) != tv:
                loi.append((NHOM_K, f'data {id_}', 'tenViet khác file tu-vi-luan-ten-viet-dot6.json'))
            elif re.search(r'[\u4e00-\u9fff]', tv):
                loi.append((NHOM_K, f'data {id_}', 'tenViet còn chữ Hán'))
            else:
                dem(NHOM_K, ('tiêu đề tiếng Việt', 'khớp'))
        elif tv:
            loi.append((NHOM_K, f'data {id_}', 'có tenViet ngoài nhóm H/L'))
        if not str(c.get('dich', '')).strip():
            loi.append((NHOM_K, f'data {id_}', 'bản dịch rỗng'))
        elif re.search(r'[\u4e00-\u9fff]', re.sub(r'\[[^\]]*\]', '', c['dich'])):
            loi.append((NHOM_K, f'data {id_}', 'bản dịch còn chữ Hán ngoài ngoặc vuông'))
        else:
            dem(NHOM_K, ('bản dịch', 'có, không chữ Hán'))
    dem(NHOM_K, ('data', 'provisional' if du_lieu.get('provisional') else 'chính thức'))
    if du_lieu.get('provisional'):
        loi.append((NHOM_K, 'data', 'còn là bản tạm thời (provisional)'))
else:
    dem(NHOM_K, ('data', 'THIẾU file'))

# ═════════════════════ K2. Luận Tử Vi bổ sung (đợt 7) — file nghiên cứu + data + đáp án oracle ═════════════════════
print('K2. Luận Tử Vi đợt 7')
NHOM_K2 = 'K2 luận Tử Vi đợt 7'
ENGINE = os.path.join(ROOT, 'packages', 'engine')
F_TV7_CT = os.path.join(TK, 'tu-vi-luan-co-thu-dot7.json')
F_TV7_DL = os.path.join(DATA, 'tu-vi', 'luan-giai-dot7.json')
F_TV7_TEN = os.path.join(TK, 'tu-vi-luan-ten-viet-dot7.json')
TEN_CUNG_TV = ['Mệnh', 'Phụ Mẫu', 'Phúc Đức', 'Điền Trạch', 'Quan Lộc', 'Nô Bộc', 'Thiên Di', 'Tật Ách', 'Tài Bạch', 'Tử Tức', 'Phu Thê', 'Huynh Đệ']
LOAI_DK = {'trong', 'donThu', 'giap', 'tup', 'doi', 'chi', 'doSang', 'laThan'}   # loại điều kiện cách cục từ đợt 7
LOAI_DK_CACH = LOAI_DK | {'motNhom', 'loaiSao', 'khong', 'tatCa', 'batKy', 'can', 'chiNamSinh', 'chiGioSinh', 'khongVong', 'ngayDem', 'vongNapAm', 'lucHop', 'laCung',
                         'saoSinhNapAm', 'saoGiaiDoan', 'saoChiVi', 'gioiTinh', 'chiVi', 'vong', 'taiCung', 'taiLoai'}   # đợt 9: cách dùng đúng bộ predicate của bảng luật (trừ luật lưu)
LUU_CANH_K2 = {'luuVong', 'luuDieu', 'luuHoa', 'laLuuCung', 'hanTaiGoc', 'tieuHanTaiGoc'}
HAN = re.compile(r'[\u4e00-\u9fff]')
_HA_VE = re.compile(r'[，。；！？\n]')
_VT_VE = re.compile(r'[,\.!?;\n]')
_nc7 = {}
if os.path.isfile(F_TV7_CT):
    for d in json.load(open(F_TV7_CT, encoding='utf-8')).get('doan', []):
        _nc7[d['id']] = d
        duong = os.path.join(TK, d['raw'])
        if not os.path.isfile(duong):
            loi.append((NHOM_K2, d['id'], f"thiếu file raw {d['raw']}"))
            continue
        kq_ = Kho([duong]).khop(d['trich'])
        dem(NHOM_K2, ('nghiên cứu trích', kq_[0]))
        tieu_de = (d.get('phanTich') or {}).get('loai') == 'tieuDe'  # dòng tiêu đề mục 2 chữ (伤使) chỉ khớp ở mức "ngắn"
        if kq_[0] not in ('nguyên vẹn', 'nguyên vẹn (ngắn)') and not (tieu_de and kq_[0] == 'ngắn'):
            loi.append((NHOM_K2, d['id'], f"trích khớp ở mức \"{kq_[0]}\": {kq_[1]}"))
        # đợt 7 cắt theo NGUYÊN DÒNG bản thảo: trích (bỏ khoảng trắng) phải nằm gọn trong các dòng dong…dong+số dòng-1 của file
        dong_file = doc_file(duong).split('\n')
        tu = int(d['dong']) - 1
        den = tu + d['trich'].count('\n') + 1
        gon = ''.join(re.sub(r'\s', '', x) for x in dong_file[tu:den])
        if re.sub(r'\s', '', d['trich']) and re.sub(r'\s', '', d['trich']) in gon:
            dem(NHOM_K2, ('số dòng', 'khớp'))
        else:
            dem(NHOM_K2, ('số dòng', 'SAI'))
            loi.append((NHOM_K2, d['id'], f'trích không nằm ở dòng {d["dong"]}–{den} của bản thảo'))
        kiem_sha(d.get('raw'), d.get('sha256'), f'nghiên cứu dot7 {d["id"]}')
        if str(d.get('dich', '')).strip():
            dem(NHOM_K2, ('nghiên cứu dịch', 'có'))
        else:
            dem(NHOM_K2, ('nghiên cứu dịch', 'CHƯA'))
            loi.append((NHOM_K2, d['id'], 'chưa có bản dịch `dich`'))
        # 吉 → cát, 凶 → hung theo TỪNG VẾ: số vế hai ngôn ngữ bằng nhau thì từng vế phải tương ứng; không bằng thì chỉ báo để đọc tay
        ha = [x for x in _HA_VE.split(d['trich']) if x.strip()]
        vt = [x for x in _VT_VE.split(str(d.get('dich', ''))) if x.strip()]
        ha_kf = [x for x in ha if '吉' in x or '凶' in x]
        if ha_kf:
            dem(NHOM_K2, ('vế 吉/凶',), n=len(ha_kf))
            if len(ha) == len(vt):
                for h, v in zip(ha, vt):
                    if ('吉' in h or '凶' in h) and not re.search(r'cát|hung', v):
                        dem(NHOM_K2, ('cát/hung theo vế', 'SAI'))
                        loi.append((NHOM_K2, d['id'], f'vế "{h.strip()[:40]}" có 吉/凶 nhưng dịch không có cát/hung: "{v.strip()[:60]}"'))
                if all((not ('吉' in h or '凶' in h)) or re.search(r'cát|hung', v) for h, v in zip(ha, vt)):
                    dem(NHOM_K2, ('cát/hung theo vế', 'khớp'))
            elif len([x for x in vt if re.search(r'cát|hung', x)]) < len(ha_kf):
                dem(NHOM_K2, ('cát/hung theo vế', 'số vế lệch — đọc tay'))
                ghi_chu.append((NHOM_K2, d['id'], f'số vế Hán {len(ha)} ≠ Việt {len(vt)}; 吉/凶 {len(ha_kf)} vế'))
    dem(NHOM_K2, ('theo nhóm',), n=0)
    for nhom_ in sorted({d['nhom'] for d in _nc7.values()}):
        dem(NHOM_K2, ('nhóm ' + nhom_,), n=sum(1 for d in _nc7.values() if d['nhom'] == nhom_))
    dem(NHOM_K2, ('file dịch theo lô',), n=len(glob.glob(os.path.join(TK, 'tu-vi-luan-dich-dot7-*.json'))))
else:
    loi.append((NHOM_K2, 'nghiên cứu', f'THIẾU file {os.path.basename(F_TV7_CT)}'))
if os.path.isfile(F_TV7_DL):
    dl7 = json.load(open(F_TV7_DL, encoding='utf-8'))
    _kho_tv7 = Kho(glob.glob(os.path.join(RAW, 'tu-vi-co-thu', '*.wiki.txt')))
    ten_viet7 = json.load(open(F_TV7_TEN, encoding='utf-8')) if os.path.isfile(F_TV7_TEN) else {}
    for id_, c in dl7.get('doan', {}).items():
        kq_ = _kho_tv7.khop(c['trich'])
        dem(NHOM_K2, ('data trích', kq_[0]))
        if kq_[0] not in ('nguyên vẹn', 'nguyên vẹn (ngắn)') and not (c['phanTich'].get('loai') == 'tieuDe' and kq_[0] == 'ngắn'):
            loi.append((NHOM_K2, f'data {id_}', f"trích khớp ở mức \"{kq_[0]}\": {kq_[1]}"))
        goc = _nc7.get(id_)
        if goc is None:
            loi.append((NHOM_K2, f'data {id_}', 'không có trong file nghiên cứu'))
        else:
            for truong in ('trich', 'dich', 'dong'):
                if goc.get(truong) != c.get(truong):
                    loi.append((NHOM_K2, f'data {id_}', f'{truong} khác file nghiên cứu'))
        kiem_sha(c.get('raw'), c.get('sha256'), f'data luan-giai-dot7 {id_}')
        if not isinstance(c.get('phanTich'), dict) or not c['phanTich']:
            loi.append((NHOM_K2, f'data {id_}', 'thiếu phanTich'))
        if not str(c.get('tenMucViet', '')).strip() or HAN.search(c.get('tenMucViet', '')):
            loi.append((NHOM_K2, f'data {id_}', 'tenMucViet thiếu hoặc còn chữ Hán'))
        id_co_ten = id_.startswith(('kc_', 'cg_', 'td_', 'gc_'))
        if id_co_ten and not str(c.get('tenViet', '')).strip():
            loi.append((NHOM_K2, f'data {id_}', 'thiếu tenViet'))
        if c.get('tenViet'):
            if HAN.search(c['tenViet']):
                loi.append((NHOM_K2, f'data {id_}', 'tenViet còn chữ Hán'))
            elif ten_viet7 and id_ in ten_viet7.get('id', {}) and ten_viet7['id'][id_] != c['tenViet']:
                loi.append((NHOM_K2, f'data {id_}', 'tenViet khác file tu-vi-luan-ten-viet-dot7.json'))
        if c.get('tenKhoi') and (HAN.search(c.get('tenKhoiViet', '')) or ten_viet7.get('khoi', {}).get(c['tenKhoi']) != c.get('tenKhoiViet')):
            loi.append((NHOM_K2, f'data {id_}', 'tenKhoiViet không khớp file tiêu đề hoặc còn chữ Hán'))
        if not str(c.get('dich', '')).strip():
            loi.append((NHOM_K2, f'data {id_}', 'bản dịch rỗng'))
        elif HAN.search(re.sub(r'\[[^\]]*\]', '', c['dich'])):
            loi.append((NHOM_K2, f'data {id_}', 'bản dịch còn chữ Hán ngoài ngoặc vuông'))
    for mau, chu in dl7.get('mauChuDe', {}).items():
        thua = set(re.findall(r'\{([a-zA-Z0-9]+)\}', chu)) - {'sao', 'chi', 'cung', 'muc', 'nam', 'canChi', 'tuoi', 'khoi', 'tenViet', 'ten', 'dinhNghiaViet', 'gioi', 'tuoiBatDau', 'tuoiKetThuc'}
        if thua:
            loi.append((NHOM_K2, f'mauChuDe {mau}', f'tham số lạ {sorted(thua)}'))
    # bảng cách cục: mỗi cách có tenViet; điều kiện chỉ dùng loại engine biết (đệ quy cả tatCa/batKy/khong và biến thể); tên cung hợp lệ — đợt 9: 47 dò được / 1 không dò
    dem(NHOM_K2, ('cách cục', 'dò được'), n=sum(1 for r in dl7.get('cachRule', {}).values() if r.get('dk')))
    dem(NHOM_K2, ('cách cục', 'không dò'), n=sum(1 for r in dl7.get('cachRule', {}).values() if r.get('khongDo')))
    for id_, r in dl7.get('cachRule', {}).items():
        if id_ not in dl7.get('doan', {}):
            loi.append((NHOM_K2, f'cachRule {id_}', 'không có đoạn tương ứng'))
        if bool(r.get('dk')) == bool(r.get('khongDo')):
            loi.append((NHOM_K2, f'cachRule {id_}', 'phải có đúng một trong dk / khongDo'))
        if r.get('dk'):
            if not str(r.get('tenViet', '')).strip():
                loi.append((NHOM_K2, f'cachRule {id_}', 'thiếu tenViet'))
            def _kiem_dk_cach(d_, trong_bt=False):
                if d_.get('k') not in LOAI_DK_CACH:
                    loi.append((NHOM_K2, f'cachRule {id_}', f'loại điều kiện lạ {d_.get("k")}'))
                if d_.get('k') in LUU_CANH_K2:
                    loi.append((NHOM_K2, f'cachRule {id_}', f'cách cục của lá số không dùng điều kiện lưu niên {d_.get("k")}'))
                for x_ in d_.get('ds', []):
                    _kiem_dk_cach(x_, trong_bt)
            for d_ in r['dk']:
                _kiem_dk_cach(d_)
            for y_ in r.get('bt', []) or []:
                for d_ in y_.get('dk', []):
                    _kiem_dk_cach(d_, True)
            for ten_ in r.get('cung', []):
                if ten_ not in TEN_CUNG_TV + ['Thân']:
                    loi.append((NHOM_K2, f'cachRule {id_}', f'tên cung lạ {ten_}'))
    if sorted(dl7.get('anhXaChi', {})) != sorted(['Tý', 'Sửu', 'Dần', 'Mão', 'Thìn', 'Tỵ', 'Ngọ', 'Mùi', 'Thân', 'Dậu', 'Tuất', 'Hợi']):
        loi.append((NHOM_K2, 'anhXaChi', 'thiếu/thừa địa chi'))
    if len(dl7.get('anhXaCan', {})) != 10:
        loi.append((NHOM_K2, 'anhXaCan', 'phải đủ 10 can'))
    for k_, neo in dl7.get('khoiNeo', {}).items():
        if not any(c.get('tenKhoi') == k_ for c in dl7.get('doan', {}).values()):
            loi.append((NHOM_K2, f'khoiNeo {k_}', 'không có đoạn nào của mục này'))
    dem(NHOM_K2, ('data', 'provisional' if dl7.get('provisional') else 'chính thức'))
    if dl7.get('provisional'):
        loi.append((NHOM_K2, 'data', 'còn là bản tạm thời (provisional)'))
    dem(NHOM_K2, ('quy ước',), n=len(dl7.get('quyUoc', [])))
    # đáp án oracle (tests/fixtures/luan-giai-dot7/*.oracle.json) phải ghi trên đúng data hiện tại
    _sha_dl7 = hashlib.sha256(open(F_TV7_DL, 'rb').read()).hexdigest()
    for f_ in sorted(glob.glob(os.path.join(ENGINE, 'tests', 'fixtures', 'luan-giai-dot7', '*.oracle.json'))):
        g_ = json.load(open(f_, encoding='utf-8'))
        dem(NHOM_K2, ('đáp án oracle', 'hiện tại' if g_.get('sha256Data') == _sha_dl7 else 'LỖI THỜI'))
        if g_.get('sha256Data') != _sha_dl7:
            loi.append((NHOM_K2, os.path.basename(f_), 'đáp án oracle cũ hơn data — chạy scripts/tu-vi-luan-dot7-snapshot.py'))
else:
    loi.append((NHOM_K2, 'data', f'THIẾU file {os.path.basename(F_TV7_DL)}'))
for f_ in ['bo-sung-tu-vi-luan-dot7.py', 'tu-vi-luan-dot7-phan-tich.py', 'tu-vi-luan-dot7-sinh.py', 'tu-vi-luan-dot7-oracle.py', 'tu-vi-luan-dot7-snapshot.py']:
    if not os.path.isfile(os.path.join(ENGINE, 'scripts', f_)):
        loi.append((NHOM_K2, 'script', f'thiếu scripts/{f_}'))
dem(NHOM_K2, ('script generator/oracle',), n=5)


# ═════════════════════ K3. Luận Tử Vi đợt 8 — bảng luật điều kiện + cách của hạn + sách thứ hai (Đạo Tạng) ═════════════════════
print('K3. Luận Tử Vi đợt 8')
NHOM_K3 = 'K3 luận Tử Vi đợt 8'
F_TV8_CT = os.path.join(TK, 'tu-vi-luan-co-thu-dot8dao.json')
F_TV8_DL = os.path.join(DATA, 'tu-vi', 'luan-giai-dot8-dao.json')
LOAI_DK_LUAT = {'trong', 'tup', 'doi', 'ke', 'donThu', 'giap', 'chi', 'doSang', 'laThan', 'motNhom', 'loaiSao', 'khong', 'tatCa', 'batKy', 'can',
                'chiNamSinh', 'chiGioSinh', 'khongVong', 'ngayDem', 'vongNapAm', 'lucHop', 'laCung', 'saoSinhNapAm', 'saoGiaiDoan', 'saoChiVi', 'gioiTinh', 'chiVi', 'vong', 'taiCung', 'taiLoai', 'luuVong', 'luuDieu', 'luuHoa', 'laLuuCung', 'hanTaiGoc', 'tieuHanTaiGoc', 'hanSauTuoi'}
LUU_CANH = {'luuVong', 'luuDieu', 'luuHoa', 'laLuuCung', 'hanTaiGoc', 'tieuHanTaiGoc'}   # điều kiện bắt buộc có ngữ cảnh năm lưu
LOAI_SAO_K3 = {'cat': 15, 'sat4': 4, 'sat6': 6, 'hoaKy': 1, 'hung': 7, 'hoaCat': 3, 'chinhTinh': 0, 'catPhu': 9}   # catPhu (đợt 9) = cát tinh phò tá
CAN_TV = ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý']
LOAI_NHANH_DOT9 = {'khongVong': {'triet', 'tuan', 'caHai'}, 'ngayDem': {'ngay', 'dem'}}                     # giá trị `loai` của predicate đợt 9
# 12 giai đoạn + 5 hành của vòng nạp âm theo NGŨ HÀNH NẠP ÂM năm sinh (data/tu-vi/nap-am-truong-sinh.json, generator nap-am-truong-sinh.py)
_NA_TS = json.load(open(os.path.join(DATA, 'tu-vi', 'nap-am-truong-sinh.json'), encoding='utf-8'))
GIAI_DOAN_NAP_AM = [g['viet'] for g in _NA_TS['giaiDoan']]
_NH_SAO = json.load(open(os.path.join(DATA, 'tu-vi', 'ngu-hanh-sao.json'), encoding='utf-8'))['theoSao']


def _nap_k3(name, file_name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(name, os.path.join(ENGINE, 'scripts', file_name))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


if os.path.isfile(F_TV7_DL):
    dl8 = json.load(open(F_TV7_DL, encoding='utf-8'))
    # 1) bảng luật: chạy lại bộ kiểm phủ trên data hiện tại và so với luat đã lưu → data không cũ hơn bảng
    try:
        luat_mod = _nap_k3('k3_luat', 'tu-vi-luan-dot7-tohop-luat.py')
        bang_mod = _nap_k3('k3_bang', 'tu-vi-luan-dot7-tohop-bang.py')
        ban_sao = [copy.deepcopy(c) | {'id': i_} for i_, c in dl8['doan'].items()]
        dem_k3 = luat_mod.ap_dung(ban_sao, bang_mod.LUAT)
        for k_, v_ in dem_k3.items():
            dem(NHOM_K3, ('bảng luật', k_), n=v_)
        lech_luat = [b['id'] for b in ban_sao if (b['phanTich'].get('luat') or {}) != ((dl8['doan'][b['id']]['phanTich']).get('luat') or {})]
        if lech_luat:
            loi.append((NHOM_K3, 'luat', f'{len(lech_luat)} đoạn có luat khác bảng luật hiện tại — chạy lại bo-sung-tu-vi-luan-dot7.py --sinh: {lech_luat[:5]}'))
        dem(NHOM_K3, ('bảng luật', 'khớp data'), n=len(ban_sao) - len(lech_luat))
    except AssertionError as e_:
        loi.append((NHOM_K3, 'bảng luật', f'bộ kiểm phủ báo lỗi: {str(e_)[:200]}'))
    # 2) từng đoạn 论诸星同垣: đơn giản / có luật / không dò; luật chỉ dùng tên sao, chi, can, cung, loại điều kiện engine biết
    ten_sao_dl8 = {t for ds_ in dl8.get('anhXaSao', {}).values() for t in ds_} | {'Hóa Lộc', 'Hóa Quyền', 'Hóa Khoa', 'Hóa Kỵ'}
    chi_dl8 = set(dl8.get('anhXaChi', {}))
    thieu_luat = [i_ for i_, c in dl8['doan'].items() if c['nhom'] == 'G.toHop' and c['phanTich'].get('loai') == 'cau'
                  and not c['phanTich'].get('luat') and not c['phanTich'].get('donGian')]
    if thieu_luat:
        loi.append((NHOM_K3, 'luat', f'{len(thieu_luat)} câu có điều kiện chưa có luật: {thieu_luat[:5]}'))

    def _duyet_dk(d_, id_, ngu=None):
        if d_.get('k') not in LOAI_DK_LUAT:
            loi.append((NHOM_K3, f'luat {id_}', f'loại điều kiện lạ {d_.get("k")}'))
        if d_.get('k') in LUU_CANH and ngu != 'luu':
            # điều kiện cần ngữ cảnh năm lưu mà luật không phải luật lưu → khi thiếu ngữ cảnh sẽ bị coi là sai oan
            loi.append((NHOM_K3, f'luat {id_}', f'điều kiện {d_.get("k")} cần ngữ cảnh năm nhưng nguCanh = {ngu}'))
        for nhom_ in (d_.get('sao') or []):
            for t_ in (nhom_ if isinstance(nhom_, list) else [nhom_]):
                if t_ not in ten_sao_dl8:
                    loi.append((NHOM_K3, f'luat {id_}', f'tên sao lạ {t_}'))
        if d_.get('k') == 'saoChiVi':
            if d_.get('vi', 'trong') not in ('trong', 'tup', 'doi', 'ke'):
                loi.append((NHOM_K3, f'luat {id_}', f"vi lạ của saoChiVi: {d_.get('vi')}"))
            if d_.get('khongVong') not in (None, 'triet', 'tuan', 'caHai'):
                loi.append((NHOM_K3, f'luat {id_}', f"khongVong lạ của saoChiVi: {d_.get('khongVong')}"))
        if d_.get('k') in LOAI_NHANH_DOT9 and d_.get('loai') not in LOAI_NHANH_DOT9[d_['k']]:
            loi.append((NHOM_K3, f'luat {id_}', f"giá trị loai lạ của {d_['k']}: {d_.get('loai')}"))
        if d_.get('k') == 'saoGiaiDoan' and d_.get('giaiDoan') not in GIAI_DOAN_NAP_AM:
            loi.append((NHOM_K3, f'luat {id_}', f"giai đoạn lạ {d_.get('giaiDoan')} (phải thuộc 12 giai đoạn của vòng nạp âm)"))
        if d_.get('k') == 'saoGiaiDoan':
            for t_ in d_.get('sao') or []:
                if t_ not in _NH_SAO:
                    loi.append((NHOM_K3, f'luat {id_}', f'sao {t_} không có ngũ hành trong bảng sách (ngu-hanh-sao.json)'))
        for x_ in (d_.get('cung') or []) if d_.get('k') == 'laCung' else (([d_['cung']] if isinstance(d_.get('cung'), str) else [])):
            if x_ not in TEN_CUNG_TV + ['Thân']:
                loi.append((NHOM_K3, f'luat {id_}', f'tên cung lạ {x_}'))
        for x_ in (d_.get('chi') or []):
            if x_ not in chi_dl8:
                loi.append((NHOM_K3, f'luat {id_}', f'địa chi lạ {x_}'))
        for x_ in (d_.get('ten') or []) if isinstance(d_.get('ten'), list) else ([]):
            if d_.get('k') == 'vongNapAm' and x_ not in GIAI_DOAN_NAP_AM:
                loi.append((NHOM_K3, f'luat {id_}', f'giai đoạn lạ {x_} của vongNapAm'))
        for x_ in (d_.get('can') or []):
            if x_ not in CAN_TV:
                loi.append((NHOM_K3, f'luat {id_}', f'thiên can lạ {x_}'))
        for x_ in d_.get('ds', []):
            _duyet_dk(x_, id_, ngu)
    for id_, c in dl8['doan'].items():
        L_ = c['phanTich'].get('luat')
        if c['nhom'] != 'G.toHop' or not L_:
            continue
        ngu_ = L_.get('nguCanh')
        if L_.get('nd'):
            dem(NHOM_K3, ('câu', 'không dò'), n=1)
            if not str(L_['nd']).strip():
                loi.append((NHOM_K3, f'luat {id_}', 'không dò nhưng thiếu lý do'))
            continue
        dem(NHOM_K3, ('câu', 'có luật ' + (L_.get('nguCanh') or 'cung')), n=1)
        for ten_ in L_.get('cung') or []:
            if ten_ not in TEN_CUNG_TV + ['Thân', 'MỌI']:
                loi.append((NHOM_K3, f'luat {id_}', f'tên cung lạ {ten_}'))
        if not L_.get('cung'):
            loi.append((NHOM_K3, f'luat {id_}', 'thiếu cung'))
        for d_ in L_.get('dk', []):
            _duyet_dk(d_, id_, ngu_)
        for y_ in L_.get('bt', []):
            for d_ in y_.get('dk', []):
                _duyet_dk(d_, id_, ngu_)
        for v_ in L_.get('vong', []):
            for d_ in v_.get('dk', []):
                _duyet_dk(d_, id_, ngu_)
    for loai_, n_ in (dl8.get('loaiSao') or {}).items():
        dem(NHOM_K3, ('loại sao', loai_), n=len(n_))
        if LOAI_SAO_K3.get(loai_) != len(n_):
            loi.append((NHOM_K3, f'loaiSao {loai_}', f'số sao {len(n_)} ≠ {LOAI_SAO_K3.get(loai_)}'))
        for t_ in n_:
            if t_ not in ten_sao_dl8:
                loi.append((NHOM_K3, f'loaiSao {loai_}', f'tên sao lạ {t_}'))
    # 2b) cách cục của lá số (cachRule): đợt 9 dùng đúng các loại điều kiện của bảng luật — kiểm như luật
    for id_, r in (dl8.get('cachRule') or {}).items():
        if id_ not in dl8['doan']:
            loi.append((NHOM_K3, f'cachRule {id_}', 'không có đoạn tương ứng'))
        if bool(r.get('dk')) == bool(r.get('khongDo')):
            loi.append((NHOM_K3, f'cachRule {id_}', 'phải có đúng một trong dk / khongDo'))
        for d_ in r.get('dk', []):
            _duyet_dk(d_, id_)
        for y_ in r.get('bt', []) or []:
            for d_ in y_.get('dk', []):
                _duyet_dk(d_, id_)
        if r.get('dk'):
            dem(NHOM_K3, ('cách cục', 'dò được'), n=1)
        for ten_ in r.get('cung') or []:
            if ten_ not in TEN_CUNG_TV + ['Thân']:
                loi.append((NHOM_K3, f'cachRule {id_}', f'tên cung lạ {ten_}'))
    # 3) cách của hạn: 8 cách định杂局; cách cục của lá số không còn kc_tap
    c_han = dl8.get('cachHanRule') or {}
    dem(NHOM_K3, ('cách của hạn', 'dò được'), n=sum(1 for r in c_han.values() if r.get('dk')))
    dem(NHOM_K3, ('cách của hạn', 'không dò'), n=sum(1 for r in c_han.values() if r.get('khongDo')))
    if sorted(c_han) != [f'kc_tap_{i:02d}' for i in range(1, 9)]:
        loi.append((NHOM_K3, 'cachHanRule', 'phải đủ đúng 8 cách kc_tap_01…08'))
    for id_, r in c_han.items():
        if id_ not in dl8['doan']:
            loi.append((NHOM_K3, f'cachHanRule {id_}', 'không có đoạn tương ứng'))
        if bool(r.get('dk')) == bool(r.get('khongDo')):
            loi.append((NHOM_K3, f'cachHanRule {id_}', 'phải có đúng một trong dk / khongDo'))
        for d_ in r.get('dk', []):
            _duyet_dk(d_, id_)
    if any(i_.startswith('kc_tap_') for i_ in dl8.get('cachRule', {})):
        loi.append((NHOM_K3, 'cachRule', 'cách định杂局 không được nằm trong cachRule của lá số'))
    for mau_ in ('cachHan',):
        if mau_ not in dl8.get('mauChuDe', {}):
            loi.append((NHOM_K3, 'mauChuDe', f'thiếu mẫu {mau_}'))
    # 4) đáp án oracle đợt 8 (11 mẫu) ghi trên đúng data hiện tại
    dem(NHOM_K3, ('đáp án oracle',), n=len(glob.glob(os.path.join(ENGINE, 'tests', 'fixtures', 'luan-giai-dot7', '*.oracle.json'))))
    # phép "giáp" nhóm đối xứng phải được thử cả hai chiều (đợt 8 sửa sau khi đọc lại oracle: 魁钺夹命 từng không bao giờ khớp)
    if not any(b['id'] == 'ty_魁钺_01' for f_ in glob.glob(os.path.join(ENGINE, 'tests', 'fixtures', 'luan-giai-dot7', '*.oracle.json'))
               for ds_ in json.load(open(f_, encoding='utf-8'))['ketQua'].get('toHopLuat', {}).values() for b in ds_):
        loi.append((NHOM_K3, 'giáp', 'không lá mẫu nào khớp 魁钺夹命 (nhóm giáp đối xứng) — thiếu lá phủ phép giáp hai chiều'))
    if sum(1 for k_ in dl8['doan'] if (dl8['doan'][k_]['phanTich'].get('luat') or {}).get('vong')) < 1:
        loi.append((NHOM_K3, 'luat', 'phải có ít nhất một câu nhiều vế (vong)'))
# 5) sách thứ hai: 《紫微斗數》續道藏本 — file nghiên cứu + data
_nc8 = {}
if os.path.isfile(F_TV8_CT):
    for d in json.load(open(F_TV8_CT, encoding='utf-8')).get('doan', []):
        _nc8[d['id']] = d
        duong = os.path.join(TK, d['raw'])
        if not os.path.isfile(duong):
            loi.append((NHOM_K3, d['id'], f"thiếu file raw {d['raw']}"))
            continue
        kq_ = Kho([duong]).khop(d['trich'])
        dem(NHOM_K3, ('Đạo Tạng trích', kq_[0]))
        if kq_[0] not in ('nguyên vẹn', 'nguyên vẹn (ngắn)'):
            loi.append((NHOM_K3, d['id'], f"trích khớp ở mức \"{kq_[0]}\": {kq_[1]}"))
        dong_file = doc_file(duong).split('\n')
        tu = int(d['dong']) - 1
        gon = re.sub(r'\s', '', dong_file[tu])
        if re.sub(r'\s', '', d['trich']) in gon:
            dem(NHOM_K3, ('Đạo Tạng số dòng', 'khớp'))
        else:
            loi.append((NHOM_K3, d['id'], f'trích không nằm ở dòng {d["dong"]} của bản thảo'))
        kiem_sha(d.get('raw'), d.get('sha256'), f'nghiên cứu dot8dao {d["id"]}')
        if 'revid 11135824' not in str(d.get('nguonTrich', '')):
            loi.append((NHOM_K3, d['id'], 'nguonTrich không ghi revid 11135824 của bản Đạo Tạng'))
        if not str(d.get('dich', '')).strip():
            loi.append((NHOM_K3, d['id'], 'chưa có bản dịch'))
        else:
            dem(NHOM_K3, ('Đạo Tạng dịch', 'có'), n=1)
        if d.get('ghiChu'):
            dem(NHOM_K3, ('Đạo Tạng ghi chú',), n=1)
        ha = [x for x in _HA_VE.split(d['trich']) if x.strip()]
        vt = [x for x in _VT_VE.split(str(d.get('dich', ''))) if x.strip()]
        ha_kf = [x for x in ha if '吉' in x or '凶' in x]
        if ha_kf:
            dem(NHOM_K3, ('vế 吉/凶',), n=len(ha_kf))
            if len(ha) == len(vt) and all((not ('吉' in h or '凶' in h)) or re.search(r'cát|hung', v) for h, v in zip(ha, vt)):
                dem(NHOM_K3, ('cát/hung theo vế', 'khớp'))
            elif len(ha) != len(vt):
                dem(NHOM_K3, ('cát/hung theo vế', 'số vế lệch — đọc tay'))
    for nhom_ in sorted({d['nhom'] for d in _nc8.values()}):
        dem(NHOM_K3, ('Đạo Tạng nhóm', nhom_), n=sum(1 for d in _nc8.values() if d['nhom'] == nhom_))
else:
    loi.append((NHOM_K3, 'nghiên cứu', f'THIẾU file {os.path.basename(F_TV8_CT)}'))
if os.path.isfile(F_TV8_DL):
    dl8b = json.load(open(F_TV8_DL, encoding='utf-8'))
    _kho_dz = Kho([os.path.join(RAW, 'tu-vi-co-thu', 'zi-wei-dou-shu.wiki.txt')])
    _f_nc9 = os.path.join(TK, 'tu-vi-dot9-sach2-con-lai.json')
    _nc9 = {x['id']: x for x in json.load(open(_f_nc9, encoding='utf-8')).get('doan', [])} if os.path.isfile(_f_nc9) else {}
    for id_, c in dl8b.get('doan', {}).items():
        kq_ = _kho_dz.khop(c['trich'])
        dem(NHOM_K3, ('data Đạo Tạng trích', kq_[0]))
        # dz9_: đề mục ngắn (tên mục / nhãn cung) khớp ở mức "ngắn" — đã được kiểm CHÍNH XÁC từng dòng ở khối dz9_ riêng bên dưới
        muc_nhan = ('nguyên vẹn', 'nguyên vẹn (ngắn)', 'ngắn') if id_.startswith('dz9_') else ('nguyên vẹn', 'nguyên vẹn (ngắn)')
        if kq_[0] not in muc_nhan:
            loi.append((NHOM_K3, f'data dot8dao {id_}', f"trích khớp ở mức \"{kq_[0]}\": {kq_[1]}"))
        goc = _nc9.get(id_) if id_.startswith('dz9_') else _nc8.get(id_)
        truong_so = ('trich', 'dich', 'dong', 'ghiChu') if id_.startswith('dz9_') else ('trich', 'dich', 'dong', 'ghiChu')   # tenMucViet của dz9 do generator sinh từ bảng (không có trong file nghiên cứu)
        if goc is None:
            loi.append((NHOM_K3, f'data dot8dao {id_}', 'không có trong file nghiên cứu'))
        else:
            for truong in truong_so:
                if goc.get(truong) != c.get(truong):
                    loi.append((NHOM_K3, f'data dot8dao {id_}', f'{truong} khác file nghiên cứu'))
        if not id_.startswith('dz9_'):
            for truong in ('tenViet', 'tenMucViet'):
                if not str(c.get(truong, '')).strip() or HAN.search(c.get(truong, '')):
                    loi.append((NHOM_K3, f'data dot8dao {id_}', f'{truong} thiếu hoặc còn chữ Hán'))
        if HAN.search(re.sub(r'\[[^\]]*\]', '', str(c.get('dich', '')))):
            loi.append((NHOM_K3, f'data dot8dao {id_}', 'bản dịch còn chữ Hán'))
        if c.get('khac') and c['khac'] not in dl8b.get('phanKhacViet', {}):
            loi.append((NHOM_K3, f'data dot8dao {id_}', 'khac lạ'))
    dem(NHOM_K3, ('data dot8dao đoạn',), n=len(dl8b.get('doan', {})))
    # 43 đoạn cũ (đợt 8) + 1334 đoạn dz9_ (đợt 9: phần còn lại của sách) = 1377
    if len(dl8b.get('doan', {})) != 1377:
        loi.append((NHOM_K3, 'data dot8dao', f'phải đủ 1377 đoạn (43 đợt 8 + 1334 đợt 9), có {len(dl8b.get("doan", {}))}'))
    mau_8b = dl8b.get('mauChuDe', {})
    if '{muc}' not in str(mau_8b.get('sach2', '')):
        loi.append((NHOM_K3, 'data dot8dao', 'mauChuDe.sach2 thiếu tham số {muc}'))
    _ws_ = lambda x_: re.sub(r'[\s\u3000\u00a0]+', '', unicodedata.normalize('NFC', x_))
    _raw_8b = os.path.join(ROOT, 'docs/tham-khao', 'raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt')
    _dong_8b = doc_file(_raw_8b).split('\n') if os.path.isfile(_raw_8b) else []
    _sha_8b_file = hashlib.sha256(open(_raw_8b, 'rb').read()).hexdigest() if os.path.isfile(_raw_8b) else ''
    so_dz9 = 0
    for id_, x_ in dl8b.get('doan', {}).items():
        if not id_.startswith('dz9_'):
            continue
        so_dz9 += 1
        if not x_.get('dich', '').strip():
            loi.append((NHOM_K3, f'data dot8dao {id_}', 'đoạn dz9_ thiếu bản dịch'))
        if HAN.search(re.sub(r'\[[^\]]*\]', '', x_.get('dich', ''))):
            loi.append((NHOM_K3, f'data dot8dao {id_}', 'bản dịch còn chữ Hán ngoài ngoặc vuông'))
        if HAN.search(str(x_.get('tenMucViet', ''))):
            loi.append((NHOM_K3, f'data dot8dao {id_}', 'tenMucViet còn chữ Hán'))
        if x_.get('trich', '').startswith('{{'):
            loi.append((NHOM_K3, f'data dot8dao {id_}', 'bản mẫu Wikisource lọt vào data'))
        cac_dong_ = x_.get('dòng') or []
        if cac_dong_:
            gh_ = _ws_(''.join(_dong_8b[k_ - 1] for k_ in cac_dong_ if 0 < k_ <= len(_dong_8b)))
            if _ws_(x_.get('trich', '')) != gh_:
                loi.append((NHOM_K3, f'data dot8dao {id_}', f'trích không trúng các dòng {cac_dong_[:3]}… của bản thảo'))
        if str(x_.get('sha256')) != _sha_8b_file:
            loi.append((NHOM_K3, f'data dot8dao {id_}', 'sha256 bản thảo ghi trong đoạn lệch file raw thật'))
    dem(NHOM_K3, ('data dot8dao', 'đoạn dz9_ đợt 9'), n=so_dz9)
    if so_dz9 != 1334:
        loi.append((NHOM_K3, 'data dot8dao', f'phải đủ 1334 đoạn dz9_, có {so_dz9}'))
    # ghi chú của lô dịch (nguyên văn khó đọc, cách hiểu tạm) phải đi tới data dưới đúng khóa `ghiChu` — khóa mà bản TS gắn vào kết quả.
    # Đợt 9 từng làm mất 239/258 ghi chú ở bước gộp lô → nghiên cứu rồi đặt nhầm khóa `dichGhiChu`: data và file nghiên cứu
    # cùng thiếu nên phép so từng trường ở trên vẫn im lặng. So từng trường bắt data ≠ nghiên cứu; phép đếm dưới bắt việc về 0.
    so_ghi_9 = sum(1 for x_ in _nc9.values() if str(x_.get('ghiChu', '')).strip())
    dem(NHOM_K3, ('data dot8dao', 'đoạn dz9_ có ghiChu'), n=so_ghi_9)
    if so_dz9 and so_ghi_9 == 0:
        loi.append((NHOM_K3, 'data dot8dao', 'đoạn dz9_ không còn ghi chú nào (ghiChu) — khóa ghi chú bị đổi tên hay bước gộp lô → nghiên cứu làm mất?'))
    for id_, x_ in _nc9.items():
        if 'dichGhiChu' in x_ or (id_ in dl8b.get('doan', {}) and 'dichGhiChu' in dl8b['doan'][id_]):
            loi.append((NHOM_K3, f'data dot8dao {id_}', 'còn khóa dichGhiChu (đặt nhầm tên — ghi chú của dz9_ phải là ghiChu)'))
    if dl8b.get('nguon', {}).get('dz', {}).get('revid') != '11135824':
        loi.append((NHOM_K3, 'data dot8dao nguon', 'revid bản Đạo Tạng phải là 11135824'))
    if dl8b.get('provisional'):
        loi.append((NHOM_K3, 'data dot8dao', 'còn là bản tạm thời'))
    _sha_dl8 = hashlib.sha256(open(F_TV8_DL, 'rb').read()).hexdigest()
    for f_ in sorted(glob.glob(os.path.join(ENGINE, 'tests', 'fixtures', 'luan-giai-dot8-dao', '*.oracle.json'))):
        g_ = json.load(open(f_, encoding='utf-8'))
        dem(NHOM_K3, ('đáp án oracle dot8dao', 'hiện tại' if g_.get('sha256Data') == _sha_dl8 else 'LỖI THỜI'))
        if g_.get('sha256Data') != _sha_dl8:
            loi.append((NHOM_K3, os.path.basename(f_), 'đáp án oracle cũ hơn data — chạy scripts/tu-vi-luan-dot8-dao-snapshot.py'))
else:
    loi.append((NHOM_K3, 'data', f'THIẾU file {os.path.basename(F_TV8_DL)}'))
for f_ in ['tu-vi-luan-dot7-tohop-luat.py', 'tu-vi-luan-dot7-tohop-bang.py', 'bo-sung-tu-vi-luan-dot8-dao.py', 'tu-vi-luan-dot8-dao-oracle.py',
           'tu-vi-luan-dot8-dao-snapshot.py']:
    if not os.path.isfile(os.path.join(ENGINE, 'scripts', f_)):
        loi.append((NHOM_K3, 'script', f'thiếu scripts/{f_}'))
dem(NHOM_K3, ('script generator/oracle',), n=5)

# ═════════════════════ K4. Luận Tử Vi đợt 9 — nghiên cứu R1/R2, data vòng nạp âm + ngũ hành sao, lá mẫu phủ câu luật / cách cục ═════════════════════
print('K4. Luận Tử Vi đợt 9')
NHOM_K4 = 'K4 luận Tử Vi đợt 9'


def _ws(s):
    """NFC + bỏ TOÀN BỘ khoảng trắng (không casefold — chữ Hán phân biệt)."""
    return re.sub(r'[\s\u3000\u00a0]+', '', unicodedata.normalize('NFC', s))


def _duyet_trich(x, duong='$'):
    """Mọi dict {trich, file[, dong]} ở bất kỳ độ sâu nào của một JSON nghiên cứu."""
    if isinstance(x, dict):
        if isinstance(x.get('trich'), str) and isinstance(x.get('file'), str):
            yield duong, x
        for k_, v_ in x.items():
            yield from _duyet_trich(v_, f'{duong}.{k_}')
    elif isinstance(x, list):
        for i_, v_ in enumerate(x):
            yield from _duyet_trich(v_, f'{duong}[{i_}]')


# 1) file nghiên cứu đợt 9: mọi trích dẫn phải nằm nguyên văn trong bản thảo, ở ĐÚNG dòng ghi
for ten_f, sl_toi_thieu in [('tu-vi-cach-cuc-nguon-dot9.json', 150), ('tu-vi-nguon-dot9-r2.json', 40)]:
    f_ = os.path.join(TK, ten_f)
    if not os.path.isfile(f_):
        loi.append((NHOM_K4, ten_f, 'THIẾU file nghiên cứu'))
        continue
    r_ = json.load(open(f_, encoding='utf-8'))
    so_trich, theo_file = 0, Counter()
    for duong, n_ in _duyet_trich(r_):
        so_trich += 1
        # R1 ghi đường dẫn tính từ docs/tham-khao (raw/…), R2 tính từ gốc repo (docs/tham-khao/raw/…) — nhận cả hai
        raw_ = next((x for x in (os.path.join(TK, n_['file']), os.path.join(ROOT, n_['file'])) if os.path.isfile(x)), None)
        if raw_ is None:
            loi.append((NHOM_K4, ten_f, f'{duong}: thiếu file raw {n_["file"]}'))
            continue
        dong_raw = doc_file(raw_).split('\n')
        t_ = _ws(n_['trich'])
        if n_.get('dong') is not None:
            # trích có thể chạy qua nhiều dòng bản thảo: so với văn bản bắt đầu từ dòng ghi (cửa sổ 40 dòng)
            van = _ws('\n'.join(dong_raw[n_['dong'] - 1:n_['dong'] + 39]))
            kq_ = 'nguyên vẹn' if t_ in van else 'nguyên vẹn (ngắn)' if len(t_) < 12 and t_ in van else 'KHÔNG khớp'
        else:
            van = _ws('\n'.join(dong_raw))
            kq_ = 'nguyên vẹn' if t_ in van else 'KHÔNG khớp'
        dem(NHOM_K4, ('nghiên cứu', ten_f.replace('.json', ''), kq_), n=1)
        theo_file[n_['file']] += 1
        if kq_ == 'KHÔNG khớp':
            loi.append((NHOM_K4, ten_f, f'{duong}: trích KHÔNG khớp bản thảo {n_["file"]} dòng {n_.get("dong")} — {n_["trich"][:40]}'))
    dem(NHOM_K4, ('nghiên cứu', ten_f.replace('.json', ''), 'file raw dùng'), n=len(theo_file))
    if so_trich < sl_toi_thieu:
        loi.append((NHOM_K4, ten_f, f'số trích dẫn {so_trich} < {sl_toi_thieu}'))

# 2) data đợt 9 cắt máy: vòng 12 giai đoạn theo nạp âm + ngũ hành từng sao — sha256 bản thảo + từng dòng nguyên văn nằm đúng dòng ghi
for ten_f, sl_dong_toi_thieu in [('nap-am-truong-sinh.json', 8), ('ngu-hanh-sao.json', 40)]:
    f_ = os.path.join(DATA, 'tu-vi', ten_f)
    if not os.path.isfile(f_):
        loi.append((NHOM_K4, f'data {ten_f}', 'THIẾU file data'))
        continue
    d_ = json.load(open(f_, encoding='utf-8'))
    dem(NHOM_K4, ('data', ten_f, 'methodFlag ' + str(d_.get('methodFlag'))), n=1)
    if d_.get('methodFlag') != 'CUT-MAY-FROM-RAW':
        loi.append((NHOM_K4, f'data {ten_f}', 'methodFlag phải là CUT-MAY-FROM-RAW'))
    if 'http' not in str(d_.get('source', '')):
        loi.append((NHOM_K4, f'data {ten_f}', 'source thiếu URL'))
    so_dong = 0
    van_raw = {}
    for k_, n_ in (d_.get('nguon') or {}).items():
        raw_ = os.path.join(ROOT, 'docs', 'tham-khao', n_['raw'])
        if not os.path.isfile(raw_):
            loi.append((NHOM_K4, f'data {ten_f}', f'nguon {k_}: thiếu bản thảo {n_["raw"]}'))
            continue
        dem(NHOM_K4, ('data', ten_f, 'bản thảo đã kiểm sha256'), n=1)
        kiem_sha(n_['raw'], n_.get('sha256'), f'data {ten_f} nguon {k_}')      # ghi vào nhóm H2 (khớp / SAI / THIẾU RAW)
        dong_raw = doc_file(raw_).split('\n')
        for so_ in n_.get('dòng', []):
            if so_ < 1 or so_ > len(dong_raw):
                loi.append((NHOM_K4, f'data {ten_f}', f'nguon {k_}: dòng {so_} ngoài phạm vi bản thảo'))
        van_raw[k_] = (k_, n_.get('dòng', []), dong_raw)
    # bảng nguyên văn: mỗi dòng ghi "số: văn bản" phải trúng ĐÚNG dòng ấy của một bản thảo trong nguon; dòng không có số phải trúng một dòng
    # nào trong danh sách `dòng` của một bản thảo. Dòng nhãn mục do generator đặt (bắt đầu bằng 「《」) bỏ qua.
    for dong_bv in str(d_.get('bangNguyenVan', '')).split('\n'):
        if not dong_bv.strip() or dong_bv.lstrip().startswith('《'):
            continue
        m_ = re.match(r'^(\d+): (.*)$', dong_bv.strip())
        so_yeu_cau, van = (int(m_.group(1)), _ws(m_.group(2))) if m_ else (None, _ws(dong_bv))
        so_dong += 1
        khop = any(so_ == so_yeu_cau or so_yeu_cau is None for _k_, ds_dong_, dr_ in van_raw.values() for so_ in ds_dong_
                   if 0 < so_ <= len(dr_) and (_ws(dr_[so_ - 1]).startswith(van) or van in _ws(dr_[so_ - 1])))
        dem(NHOM_K4, ('data', ten_f, 'dòng nguyên văn', 'khớp' if khop else 'KHÔNG khớp'), n=1)
        if not khop:
            loi.append((NHOM_K4, f'data {ten_f}', f'bangNguyenVan không trúng bản thảo nào ở dòng ghi — {dong_bv[:40]}'))
    if so_dong < sl_dong_toi_thieu:
        loi.append((NHOM_K4, f'data {ten_f}', f'bangNguyenVan chỉ có {so_dong} dòng < {sl_dong_toi_thieu}'))
_na_ = json.load(open(os.path.join(DATA, 'tu-vi', 'nap-am-truong-sinh.json'), encoding='utf-8'))
_nhs_ = json.load(open(os.path.join(DATA, 'tu-vi', 'ngu-hanh-sao.json'), encoding='utf-8'))
dem(NHOM_K4, ('data', 'ngu-hanh-sao.json', 'sao'), n=len(_nhs_.get('theoSao', {})))
dem(NHOM_K4, ('data', 'ngu-hanh-sao.json', 'sao nhiều hành'), n=sum(1 for v_ in _nhs_.get('theoSao', {}).values() if len(v_.get('cacHanh', [])) > 1))
dem(NHOM_K4, ('data', 'nap-am-truong-sinh.json', 'hành'), n=len(_na_.get('theoNguHanh', {})))
for t_ in ('Thất Sát', 'Vũ Khúc', 'Văn Xương'):
    if t_ not in _nhs_.get('theoSao', {}):
        loi.append((NHOM_K4, 'data ngu-hanh-sao.json', f'thiếu ngũ hành của {t_} (câu 杀临绝地 / 绝处逢生 cần)'))

# 2c) data lá số 十八飛星 (thap-bat-phi-tinh.json): hai bản thảo sha256 + từng câu 例 + 18 sao + 12 cung dẫn đúng dòng bản in
F_PT = os.path.join(DATA, 'tu-vi', 'thap-bat-phi-tinh.json')
if os.path.isfile(F_PT):
    pt_ = json.load(open(F_PT, encoding='utf-8'))
    dem(NHOM_K4, ('data', 'thap-bat-phi-tinh.json', 'methodFlag ' + str(pt_.get('methodFlag'))), n=1)
    if pt_.get('methodFlag') != 'CUT-MAY-FROM-RAW':
        loi.append((NHOM_K4, 'data thap-bat-phi-tinh.json', 'methodFlag phải là CUT-MAY-FROM-RAW'))
    if 'http' not in str(pt_.get('source', '')):
        loi.append((NHOM_K4, 'data thap-bat-phi-tinh.json', 'source thiếu URL'))
    pt_raw = {}
    for k_, n_ in (pt_.get('nguon') or {}).items():
        raw_ = os.path.join(ROOT, 'docs', 'tham-khao', n_['raw'])
        if not os.path.isfile(raw_):
            loi.append((NHOM_K4, 'data thap-bat-phi-tinh.json', f'nguon {k_}: thiếu bản thảo {n_["raw"]}'))
            continue
        pt_raw[k_] = doc_file(raw_).split('\n')
        dem(NHOM_K4, ('data', 'thap-bat-phi-tinh.json', 'bản thảo đã kiểm sha256'), n=1)
        kiem_sha(n_['raw'], n_.get('sha256'), f'data thap-bat-phi-tinh.json nguon {k_}')
        for so_ in n_.get('dòng', []):
            if so_ < 1 or so_ > len(pt_raw[k_]):
                loi.append((NHOM_K4, 'data thap-bat-phi-tinh.json', f'nguon {k_}: dòng {so_} ngoài phạm vi'))
    for dong_bv in str(pt_.get('bangNguyenVan', '')).split('\n'):
        m_ = re.match(r'^(DT|IN) (\d+): (.*)$', dong_bv.strip())
        if not m_:
            continue
        ban_ = pt_raw.get('daoTang' if m_.group(1) == 'DT' else 'banIn')
        khop_ = ban_ is not None and 0 < int(m_.group(2)) <= len(ban_) and _ws(ban_[int(m_.group(2)) - 1]).startswith(_ws(m_.group(3))[:12])
        dem(NHOM_K4, ('data', 'thap-bat-phi-tinh.json', 'câu 例 hai bản', 'khớp' if khop_ else 'KHÔNG khớp'), n=1)
        if not khop_:
            loi.append((NHOM_K4, 'data thap-bat-phi-tinh.json', f'câu 例 {m_.group(1)} {m_.group(2)} không trúng bản thảo — {m_.group(3)[:40]}'))
    n_am12 = sum(1 for x_ in pt_.get('sao', []) if x_.get('nhom') == 'am12')
    n_sat4 = sum(1 for x_ in pt_.get('sao', []) if x_.get('nhom') == 'sat4')
    n_ngoai = sum(1 for x_ in pt_.get('sao', []) if x_.get('nhom') == 'ngoai')
    dem(NHOM_K4, ('data', 'thap-bat-phi-tinh.json', '18飛星'), n=1 if n_am12 + n_sat4 + n_ngoai == 18 else 0)
    dem(NHOM_K4, ('data', 'thap-bat-phi-tinh.json', 'sao'), n=len(pt_.get('sao', [])))
    dem(NHOM_K4, ('data', 'thap-bat-phi-tinh.json', 'cung'), n=len(pt_.get('cung', [])))
    if n_am12 != 12 or n_sat4 != 4 or n_ngoai != 2:
        loi.append((NHOM_K4, 'data thap-bat-phi-tinh.json', f'18飛星 phải = 12 am + 4 sat4 + 2 ngoai (thực tế {n_am12}/{n_sat4}/{n_ngoai})'))
    if [x_['ten'] for x_ in pt_.get('cung', [])][:1] != ['Mệnh'] or len(pt_.get('cung', [])) != 12:
        loi.append((NHOM_K4, 'data thap-bat-phi-tinh.json', '12 cung phải bắt đầu Mệnh và đủ 12'))
    for c_ in pt_.get('cung', []):
        m_ = re.match(r'^(IN|DT) (\d+)$', str(c_.get('nguon', '')))
        ban_ = pt_raw.get('banIn' if (m_ and m_.group(1) == 'IN') else 'daoTang') if m_ else None
        if ban_ is None or not _ws(ban_[int(m_.group(2)) - 1]).endswith(_ws(c_.get('tenHan', ''))):
            loi.append((NHOM_K4, 'data thap-bat-phi-tinh.json', f"cung {c_.get('ten')} không trúng tiêu đề bản thảo ({c_.get('nguon')})"))
    # oracle tự kiểm thí dụ trong sách (--kiem thoát 0) + đáp án oracle phủ (fixtures)
    _r_ = subprocess.run([sys.executable, '-I', os.path.join(ENGINE, 'scripts', 'tu-vi-thap-bat-phi-oracle.py'), '--kiem'], capture_output=True, text=True)
    dem(NHOM_K4, ('oracle 十八飛星', 'thí dụ sách', 'khớp' if _r_.returncode == 0 else 'LỖI'))
    if _r_.returncode != 0:
        loi.append((NHOM_K4, 'oracle 十八飛星', f'--kiem thất bại: {_r_.stderr.strip()[-200:]}'))
    _f_pt_ = sorted(glob.glob(os.path.join(ENGINE, 'tests', 'fixtures', 'tu-vi', 'thap-bat-phi', '*.json')))
    dem(NHOM_K4, ('oracle 十八飛星', 'đáp án fixtures'), n=len(_f_pt_))
    if len(_f_pt_) < 20:
        loi.append((NHOM_K4, 'oracle 十八飛星', f'đáp án fixtures chỉ có {len(_f_pt_)} < 20 — chạy scripts/tu-vi-thap-bat-phi-snapshot.py'))
else:
    loi.append((NHOM_K4, 'data', f'THIẾU file {os.path.basename(F_PT)}'))

# 3) lá mẫu phủ: phu-luat.json (câu luật) + phu-cach.json (cách) + đáp án oracle phu-oracle.json phải cùng phiên bản data hiện tại
F_PHU_LUAT = os.path.join(ENGINE, 'tests', 'fixtures', 'luan-giai-dot7', 'phu-luat.json')
F_PHU_CACH = os.path.join(ENGINE, 'tests', 'fixtures', 'luan-giai-dot7', 'phu-cach.json')
F_PHU_ORACLE = os.path.join(ENGINE, 'tests', 'fixtures', 'luan-giai-dot7', 'phu-oracle.json')
if os.path.isfile(F_TV7_DL) and all(os.path.isfile(x) for x in (F_PHU_LUAT, F_PHU_CACH, F_PHU_ORACLE)):
    _sha_dl7b = hashlib.sha256(open(F_TV7_DL, 'rb').read()).hexdigest()
    cau_co_luat = {i_ for i_, c_ in dl8['doan'].items() if c_['nhom'] == 'G.toHop' and (c_['phanTich'].get('luat') or {}).get('dk') and not c_['phanTich']['luat'].get('nd')}
    cach_co_dk = {i_ for i_, r_ in {**dl8.get('cachRule', {}), **dl8.get('cachHanRule', {})}.items() if r_.get('dk')}
    phu_l = json.load(open(F_PHU_LUAT, encoding='utf-8'))['mau']
    phu_c = json.load(open(F_PHU_CACH, encoding='utf-8'))['mau']
    dapo = json.load(open(F_PHU_ORACLE, encoding='utf-8'))
    dem(NHOM_K4, ('đáp án oracle phủ', 'hiện tại' if dapo.get('sha256Data') == _sha_dl7b else 'LỖI THỜI'))
    if dapo.get('sha256Data') != _sha_dl7b:
        loi.append((NHOM_K4, 'phu-oracle.json', 'đáp án oracle cũ hơn data — chạy scripts/tu-vi-luan-dot7-phu-snapshot.py'))
    dem(NHOM_K4, ('lá mẫu phủ', 'câu luật'), n=len(phu_l))
    dem(NHOM_K4, ('lá mẫu phủ', 'cách'), n=len(phu_c))
    dem(NHOM_K4, ('lá mẫu phủ', 'đáp án oracle'), n=len(dapo.get('mau', {})))
    if set(phu_l) != cau_co_luat:
        loi.append((NHOM_K4, 'phu-luat.json', f'lá mẫu phủ câu luật lệch với data: thiếu {sorted(cau_co_luat - set(phu_l))[:4]} thừa {sorted(set(phu_l) - cau_co_luat)[:4]} — chạy scripts/tu-vi-luan-dot7-phu-luat.ts --ghi'))
    if set(phu_c) != cach_co_dk:
        loi.append((NHOM_K4, 'phu-cach.json', f'lá mẫu phủ cách lệch với data: thiếu {sorted(cach_co_dk - set(phu_c))[:4]} thừa {sorted(set(phu_c) - cach_co_dk)[:4]} — chạy scripts/tu-vi-luan-dot7-phu-luat.ts --ghi'))
    if set(dapo.get('mau', {})) != set(phu_l) | set(phu_c):
        loi.append((NHOM_K4, 'phu-oracle.json', 'đáp án oracle không phủ đúng các lá mẫu của phu-luat.json + phu-cach.json — chạy scripts/tu-vi-luan-dot7-phu-snapshot.py'))
    # mỗi câu luật có điều kiện / mỗi cách có điều kiện đều phải có lá mẫu (đợt 9: quét 6.000 lá không còn câu/cách nào không bao giờ khớp)
    dem(NHOM_K4, ('data dot7', 'câu có luật được lá mẫu phủ'), n=len(set(phu_l) & cau_co_luat))
    dem(NHOM_K4, ('data dot7', 'cách có điều kiện được lá mẫu phủ'), n=len(set(phu_c) & cach_co_dk))
else:
    loi.append((NHOM_K4, 'fixtures', 'THIẾU phu-luat.json / phu-cach.json / phu-oracle.json'))
for f_ in ['nap-am-truong-sinh.py', 'tu-vi-ngu-hanh-sao.py', 'tu-vi-luan-dot7-phu-luat.ts', 'tu-vi-luan-dot7-phu-snapshot.py', 'tu-vi-luan-dot7-phu-laso.ts',
           'tu-vi-luan-dot7-phan-tich-luat.ts']:
    if not os.path.isfile(os.path.join(ENGINE, 'scripts', f_)):
        loi.append((NHOM_K4, 'script', f'thiếu scripts/{f_}'))
dem(NHOM_K4, ('script generator/oracle đợt 9',), n=6)

# ═════════════════════ K5. Đợt 10 — phong thủy năm + luận vận tháng + data mệnh quẻ ═════════════════════
print('K5. Đợt 10 — phong thủy năm + vận tháng')
NHOM_K5 = 'K5 đợt 10 phong thủy + vận tháng'


def _noi_dong(dong_raw, dong):
    """Nối các dòng bản thảo theo chuỗi '634-636' hoặc '479' — đặt tên trùng _noi? không, hàm cục bộ của K5."""
    cac = [int(x) for x in str(dong).split('-')] if '-' in str(dong) else [int(dong), int(dong)]
    return _ws(''.join(dong_raw[x - 1] for x in range(cac[0], cac[1] + 1)))


# 1) data/rules/van-thang-luan.json: 25 trích nằm đúng dòng raw + 9 quy tắc + sha256 nguồn
F_VT = os.path.join(DATA, 'rules', 'van-thang-luan.json')
if os.path.isfile(F_VT):
    vt_ = json.load(open(F_VT, encoding='utf-8'))
    dem(NHOM_K5, ('data van-thang-luan', 'methodFlag ' + str(vt_.get('methodFlag'))[:40]), n=1)
    if 'METHOD-HEURISTIC' not in str(vt_.get('methodFlag', '')):
        loi.append((NHOM_K5, 'data van-thang-luan', 'methodFlag phải ghi METHOD-HEURISTIC (quy tắc mượn nguyên văn nói về vận áp cho tháng)'))
    vt_raw = {}
    for f_, sha_ in (vt_.get('nguon') or {}).items():
        raw_ = next((x for x in (os.path.join(TK, f_), os.path.join(ROOT, f_)) if os.path.isfile(x)), None)
        if raw_ is None:
            loi.append((NHOM_K5, 'data van-thang-luan', f'nguon: thiếu file raw {f_}'))
            continue
        dem(NHOM_K5, ('data van-thang-luan', 'nguon sha256 kiểm'), n=1)
        kiem_sha(f_, sha_, 'data van-thang-luan nguon')
        vt_raw[f_] = doc_file(raw_).split('\n')
    so_ct = 0
    for id_, c_ in (vt_.get('coThu') or {}).items():
        so_ct += 1
        dong_raw = vt_raw.get(c_.get('file', ''))
        if dong_raw is None:
            loi.append((NHOM_K5, f'data van-thang-luan coThu {id_}', f"file raw không có trong nguon: {c_.get('file')}"))
            continue
        if _noi_dong(dong_raw, c_.get('dong', 0)).find(_ws(c_.get('trich', ''))) < 0:
            loi.append((NHOM_K5, f'data van-thang-luan coThu {id_}', f"trích không trúng dòng {c_.get('dong')} của {c_.get('file')}"))
        if not str(c_.get('dich', '')).strip():
            loi.append((NHOM_K5, f'data van-thang-luan coThu {id_}', 'thiếu bản dịch'))
    dem(NHOM_K5, ('data van-thang-luan', 'coThu trích đúng dòng'), n=so_ct)
    n_qt = len(vt_.get('quyTac', []))
    dem(NHOM_K5, ('data van-thang-luan', 'quyTac'), n=n_qt)
    if n_qt != 9:
        loi.append((NHOM_K5, 'data van-thang-luan', f'quyTac phải đủ 9, có {n_qt}'))
    if so_ct != 25:
        loi.append((NHOM_K5, 'data van-thang-luan', f'coThu phải đủ 25 trích, có {so_ct}'))
    id_ct = set(vt_.get('coThu', {}))
    for q_ in vt_.get('quyTac', []):
        thieu = [x_ for x_ in q_.get('coThu', []) if x_ not in id_ct]
        if thieu:
            loi.append((NHOM_K5, f"data van-thang-luan quyTac {q_.get('id')}", f'coThu không tồn tại: {thieu}'))
        if q_.get('loai') == 'heuristic' and 'heuristic' not in str(q_.get('vanBan', '')) + str(q_.get('chuDe', '')):
            loi.append((NHOM_K5, f"data van-thang-luan quyTac {q_.get('id')}", 'heuristic phải nhắc chữ heuristic trong câu văn'))
else:
    loi.append((NHOM_K5, 'data', 'THIẾU rules/van-thang-luan.json'))

# 2) data/phong-thuy/phong-thuy-nam.json: mọi trích đúng dòng raw + bảng đủ + mệnh quẻ 90 năm
F_PT10 = os.path.join(DATA, 'phong-thuy', 'phong-thuy-nam.json')
if os.path.isfile(F_PT10):
    p10_ = json.load(open(F_PT10, encoding='utf-8'))
    dem(NHOM_K5, ('data phong-thuy-nam', 'methodFlag ' + str(p10_.get('methodFlag'))[:40]), n=1)
    # data gốc CUT-MAY-FROM-RAW; phần suy từ nguồn hiện đại phải dán METHOD-HEURISTIC ở mục con (quyTacNam / menhQue)
    if 'CUT-MAY-FROM-RAW' not in str(p10_.get('methodFlag', '')):
        loi.append((NHOM_K5, 'data phong-thuy-nam', 'methodFlag gốc phải là CUT-MAY-FROM-RAW'))
    for muc_ in ('quyTacNam', 'menhQue'):
        o_ = (p10_.get('cuuTinhNam', {}).get(muc_) if muc_ == 'quyTacNam' else p10_.get('menhQue')) or {}
        if 'METHOD-HEURISTIC' not in str(o_.get('methodFlag', '')):
            loi.append((NHOM_K5, 'data phong-thuy-nam', f'{muc_} phải dán METHOD-HEURISTIC (nguồn hiện đại)'))
    p10_raw = {}
    p10_ten_file = {}   # tên file trần (trích ghi 'quyen-03.wiki.txt') → đường dẫn đầy đủ của nguon
    for k_, n_ in (p10_.get('nguon') or {}).items():
        f_ = n_.get('file', '')
        raw_ = next((x for x in (os.path.join(TK, f_), os.path.join(ROOT, f_)) if os.path.isfile(x)), None)
        if raw_ is None:
            loi.append((NHOM_K5, 'data phong-thuy-nam', f'nguon {k_}: thiếu file raw {f_}'))
            continue
        p10_raw[f_] = doc_file(raw_).split('\n')
        p10_ten_file[os.path.basename(f_)] = f_
        dem(NHOM_K5, ('data phong-thuy-nam', 'nguon sha256 kiểm'), n=1)
        kiem_sha(f_, n_.get('sha256'), f'data phong-thuy-nam nguon {k_}')
    so_tr = 0
    for duong, n_ in _duyet_trich(p10_):
        f_ = n_['file']
        duong_f = p10_ten_file.get(os.path.basename(f_)) or next((x for x in p10_ten_file.values() if x.endswith(f_)), None)
        dong_raw = p10_raw.get(duong_f) if duong_f else None
        if dong_raw is None:
            continue  # nguồn hiện đại (menhQue*) không cắt theo dòng — đã kiểm sha256 phía trên
        so_tr += 1
        if _noi_dong(dong_raw, n_.get('dong', 0)).find(_ws(n_['trich'])) < 0:
            loi.append((NHOM_K5, 'data phong-thuy-nam', f'{duong}: trích không trúng dòng {n_.get("dong")} của {f_}'))
    dem(NHOM_K5, ('data phong-thuy-nam', 'trích đúng dòng'), n=so_tr)
    hn = p10_.get('huongTheoNam', {})
    if len(hn.get('tamSat', {}).get('bang', {})) != 4:
        loi.append((NHOM_K5, 'data phong-thuy-nam', 'tamSat phải đủ 4 nhóm'))
    for k_ in ('tucDuc', 'tucDucHop'):
        if len(hn.get(k_, {}).get('bang', {})) != 10:
            loi.append((NHOM_K5, 'data phong-thuy-nam', f'{k_} phải đủ 10 can'))
    for k_ in ('taiThan', 'hyThan', 'phucThan'):
        if len(p10_.get('thanTheoCan', {}).get(k_, {}).get('bang', {})) != 10:
            loi.append((NHOM_K5, 'data phong-thuy-nam', f'{k_} phải đủ 10 can'))
    if len(p10_.get('cuuTinhNam', {}).get('sao', {})) != 9:
        loi.append((NHOM_K5, 'data phong-thuy-nam', 'cuuTinh phải đủ 9 sao'))
    bang_mq = p10_.get('menhQue', {}).get('bang1924_2013', {})
    dem(NHOM_K5, ('data phong-thuy-nam', 'mệnh quẻ năm'), n=len(bang_mq))
    if len(bang_mq) != 90:
        loi.append((NHOM_K5, 'data phong-thuy-nam', f'bang1924_2013 phải đủ 90 năm, có {len(bang_mq)}'))
    if not p10_.get('menhQue', {}).get('canhBao'):
        loi.append((NHOM_K5, 'data phong-thuy-nam', 'thiếu menhQue.canhBao (bảng nguồn sai số 2000–2013)'))
else:
    loi.append((NHOM_K5, 'data', 'THIẾU phong-thuy/phong-thuy-nam.json'))

for f_ in ['phong-thuy-nam.py', 'bo-sung-van-thang-luan.py']:
    if not os.path.isfile(os.path.join(ENGINE, 'scripts', f_)):
        loi.append((NHOM_K5, 'script', f'thiếu scripts/{f_}'))
dem(NHOM_K5, ('script generator đợt 10',), n=2)

# ═════════════════════ I. Báo cáo ═════════════════════
CAC_NHOM = ['A1 cổ thư thần sát', 'A2 cổ thư web', 'B nguồn Việt thần sát', 'C data thần sát', 'D Tử Vi', 'F iztro', 'H URL', 'H2 sha256'] + cac_nhom_e + ['J luận vận/năm', 'K luận Tử Vi', 'K2 luận Tử Vi đợt 7', 'K3 luận Tử Vi đợt 8', 'K4 luận Tử Vi đợt 9', 'K5 đợt 10 phong thủy + vận tháng']
M = []
M.append(f'# Thống kê nguồn — sinh bởi `packages/engine/scripts/ra-soat-nguon.py` ngày {NGAY}\n')
M.append('Mọi con số do chương trình đếm từ file data và file nghiên cứu hiện có. Mỗi đoạn trích được so với **đúng bản thảo đã tải về** '
         'trong `docs/tham-khao/raw/` theo 4 mức: **nguyên vẹn** (chuỗi con sau khi bỏ khoảng trắng) → **theo câu** (đoạn ghép từ nhiều câu, '
         'mỗi câu đều có mặt) → **bỏ dấu câu** / **phủ ≥90%** → **KHÔNG khớp** (lỗi). Chạy lại: `python3 -I packages/engine/scripts/ra-soat-nguon.py [--kiem-url] [--khong-kinh-dich] [--khong-url]`.\n')
M.append('## 1. Kết quả kiểm máy theo nhóm\n')
M.append('| Nhóm | Số đếm |')
M.append('|---|---|')
for nhom in CAC_NHOM:
    M.append(f'| {nhom} | {bang_tk(nhom)} |')
M.append(f'| G Kinh Dịch | `lay-thap-duc.ts`: {ket_qua_kd} |')
M.append('')
M.append(f'**LỖI: {len(loi)}** (mục 6) · **chỗ cần soát tay: {len(ghi_chu)}** (mục 7: khớp ở mức thấp hơn, hoặc là lời diễn giải/nhãn của người lập bảng chứ không phải trích dẫn).\n')

M.append('## 2. Thần sát Tử Bình theo mức kiểm chứng\n')
M.append('| Mức kiểm chứng | Số sát | Danh sách |')
M.append('|---|---|---|')
for cap_do, n in cap.most_common():
    M.append(f'| {cap_do} | {n} | {", ".join(x["ten"] for x in ds.values() if x["nguon"]["capDo"] == cap_do)} |')
M.append(f'| **Tổng** | **{len(ds)}** | + vòng 12 Thái Tuế ({len(ts["thaiTue"]["thuTu"])} sao) |')
kieu = Counter(x['quyTac']['kieu'] for x in ds.values())
M.append('\nTheo kiểu quy tắc trong máy thực thi: ' + ' · '.join(f'`{k}` {v}' for k, v in kieu.most_common()) + '.')
loai = Counter(x['loai'] for x in ds.values())
M.append('\nTheo loại: ' + ' · '.join(f'{k} {v}' for k, v in loai.items()) + '.\n')

M.append('## 3. Nguồn cổ thư (Wikisource) đã dùng cho thần sát\n')
M.append('| Trang | revid | Bản thảo | Đoạn | Ký tự |')
M.append('|---|---|---|---|---|')
trang = OrderedDict()
for ten, url, revid, tap_tin, ky_tu in CO_THU:
    t = trang.setdefault((url, revid), {'file': tap_tin, 'n': 0, 'kt': 0})
    t['n'] += 1
    t['kt'] += ky_tu
for (url, revid), t in trang.items():
    M.append(f"| [{urllib.parse.unquote(str(url).rsplit('/', 1)[-1])}]({url}) | {revid} | `{t['file']}` | {t['n']} | {t['kt']:,} |")
M.append(f'\nTổng {len(trang)} trang cổ thư · {len(CO_THU)} đoạn trích · {sum(x[4] for x in CO_THU):,} ký tự nguyên văn (đã so với bản thảo).\n')

M.append('## 4. Nguồn tiếng Việt đã dùng cho thần sát (bằng chứng trong `raw/than-sat-vn/`)\n')
cac_muc = sorted({m for s in theo_site.values() for m in s['muc']})
M.append('| Site | Nguồn | Trích có raw | ' + ' | '.join(cac_muc) + ' |')
M.append('|---|---|---|' + '---|' * len(cac_muc))
for host, s in sorted(theo_site.items(), key=lambda kv: -kv[1]['nguon']):
    M.append(f"| {host} | {s['nguon']} | {s['trich']} | " + ' | '.join(str(s['muc'].get(m, 0)) for m in cac_muc) + ' |')
M.append(f"\nTổng {nguon_vn} nguồn trên {len(theo_site)} site · {len(tap_tin_vn)} trang đã tải làm bằng chứng · {sum(s['trich'] for s in theo_site.values())} đoạn trích đã so.\n")

M.append('## 5. Tử Vi\n')
for f in sorted(glob.glob(os.path.join(DATA, 'tu-vi', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    cac_sao = d.get('sao', []) + d.get('chinhTinh', [])
    for v in d.get('vong', []):
        cac_sao += v.get('sao', [])
    if cac_sao:
        M.append(f"- `{os.path.basename(f)}`: {len(cac_sao)} mục — {sum(1 for x in cac_sao if x.get('khoQuyet'))} có khẩu quyết, "
                 f"{sum(1 for x in cac_sao if x.get('nguonGiaoTrinh'))} có nguồn văn bản, {sum(1 for x in cac_sao if x.get('nguonIztro'))} có dẫn iztro.")
    else:
        M.append(f"- `{os.path.basename(f)}`: {', '.join(k for k in d.keys() if k not in ('source', 'note'))[:160]}.")
M.append(f"\nSố mục: {dict(so_muc_tv)}. Khẩu quyết so với kho {KHO_TV.n} file bản thảo: {bang_tk('D Tử Vi')}.\n")

M.append('## 6. LỖI do chương trình phát hiện\n')
if loi:
    M.append('| Nhóm | Mục | Chi tiết |')
    M.append('|---|---|---|')
    for nhom, ten, ct in loi:
        M.append(f'| {nhom} | {ten} | {gop(ct)[:260].replace("|", "/")} |')
else:
    M.append('Không có.')

M.append('\n## 7. Chỗ cần soát tay (khớp ở mức thấp hơn "nguyên vẹn" hoặc là lời diễn giải)\n')
if ghi_chu:
    M.append('| Nhóm | Mục | Chi tiết |')
    M.append('|---|---|---|')
    for nhom, ten, ct in ghi_chu:
        M.append(f'| {nhom} | {ten} | {gop(ct)[:260].replace("|", "/")} |')
else:
    M.append('Không có.')

M.append('\n## 8. URL được dẫn (data + nghiên cứu + SOURCES.md)\n')
url_theo_host = OrderedDict()
for u in sorted(url_dung):
    url_theo_host.setdefault(urllib.parse.urlparse(u).netloc.replace('www.', ''), []).append(u)
MA_URL = {u: str(trang_thai_url.get(u, {}).get('ma', '?')) for u in url_dung} if trang_thai_url else {}
M.append(f'Tổng {len(url_dung)} URL khác nhau trên {len(url_theo_host)} host. '
         + (('Đã kiểm tra còn sống ' if KIEM_URL else 'Trạng thái lấy từ lần kiểm trước ') + '(`--kiem-url`; cache `docs/tham-khao/ra-soat-nguon-url.json`): ' if MA_URL
            else 'Chưa kiểm tra còn sống (chạy `--kiem-url`). '))
if MA_URL:
    tt = Counter(MA_URL.values())
    M.append(' · '.join(f'{k}: {v}' for k, v in sorted(tt.items(), key=lambda kv: (kv[0] != '200', kv[0]))) + '.')
M.append('\n| Host | Số URL | Các URL (số đứng trước = mã HTTP; `0` = không kết nối được; `?` = chưa kiểm) |')
M.append('|---|---|---|')
for host, ds_u in sorted(url_theo_host.items(), key=lambda kv: -len(kv[1])):
    cot = []
    for u in ds_u:
        ten_u = '<' + u + '>' if len(u) > 100 else u
        cot.append(f"{MA_URL[u]} {ten_u}" if u in MA_URL else f"? {ten_u}")
    M.append(f'| {host} | {len(ds_u)} | {" · ".join(cot)} |')

M.append('\n## 9. URL không trả 200 (xem từng dòng: chết hẳn, bị giới hạn tạm, hay chống bot)\n')
if MA_URL:
    M.append('| Mã | URL | Nơi dẫn | Ghi chú |')
    M.append('|---|---|---|---|')
    for u in sorted(url_dung):
        if MA_URL.get(u) == '200':
            continue
        M.append(f"| {MA_URL.get(u, '?')} | {gop(u)[:150]} | {gop(', '.join(sorted(url_nhom.get(u, []))))[:120]} | {ghi_chu_url(trang_thai_url.get(u, {}), u)} |")
else:
    M.append('Chưa kiểm (chạy `--kiem-url`).')

os.makedirs(TK, exist_ok=True)
open(os.path.join(TK, 'thong-ke-nguon.md'), 'w', encoding='utf-8').write('\n'.join(M) + '\n')
print(f'\nghi docs/tham-khao/thong-ke-nguon.md ({len(M)} dòng)')
for nhom in CAC_NHOM:
    print(f'  {nhom}: {bang_tk(nhom)}')
print(f'  Kinh Dịch: {ket_qua_kd}')
print(f'LỖI: {len(loi)} · cần soát: {len(ghi_chu)}')
for nhom in sorted(set(l[0] for l in loi)):
    print(f'   LỖI {nhom}: {sum(1 for l in loi if l[0] == nhom)}')
for nhom in sorted(set(l[0] for l in ghi_chu)):
    print(f'   soát {nhom}: {sum(1 for l in ghi_chu if l[0] == nhom)}')
sys.exit(1 if loi else 0)
