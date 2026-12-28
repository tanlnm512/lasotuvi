#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# KIỂM LẠI ĐỘT 4 — kiểm tra độc lập file kết quả tu-binh-tu-vi-nguon-dot4.json (27/12/2026)
# Python 3 chuẩn, chỉ ĐỌC. Với MỌI mục nguồn (dict có raw/sha256/loai) trong mucTieu + giaoTrinhTaiThem:
#   1. file raw tồn tại (đường dẫn tính từ docs/tham-khao/), sha256 khớp;
#   2. trich (chuỗi) PHẢI là chuỗi con NGUYÊN VĂN của file raw, và `dong` (1-based) khớp dòng đầu–cuối tính lại;
#   3. trich = null chỉ được phép khi: loai "ảnh" (nguonTrich "ảnh — đọc bằng mắt, có thể sai", raw là ảnh) hoặc có trichBangHtml
#      (chuỗi chữ của bảng HTML sau khi bỏ thẻ/khoảng trắng — kiểm lại từ chính file HTML) hoặc là mục D/giaoTrinh (không cắt trích, phải có nguonTrich);
#   4. trich ở CẤP MỤC (list) phải nằm trong trich của một mục nguồn của mục đó.
# Cấu trúc: mỗi mục A1…D đủ khóa trangThai, trich, nguon, bang, soVoiNguonDau, daThu, ghiChu; "không tìm thấy" → daThu không rỗng.
# Chạy: python3 -I -B verify_dot4.py [<file.json>]   (mặc định: docs/tham-khao/tu-binh-tu-vi-nguon-dot4.json)  → exit 1 nếu có lỗi.
import sys, os, re, json, hashlib, html as html_lib

HERE = os.path.dirname(os.path.abspath(__file__))
TK = os.path.normpath(os.path.join(HERE, '..', '..'))          # docs/tham-khao
DEFAULT = os.path.join(TK, 'tu-binh-tu-vi-nguon-dot4.json')
REQ = ['loai', 'ten', 'url', 'raw', 'dong', 'sha256', 'ngayTai', 'trich']
MU_REQ = ['ten', 'trangThai', 'trich', 'nguon', 'bang', 'soVoiNguonDau', 'daThu', 'ghiChu']
TT_OK = ('có nguồn thứ hai — khớp', 'có nguồn thứ hai — LỆCH', 'không tìm thấy', 'chưa hoàn tất', 'đã quét')
IMG_EXT = ('.png', '.jpg', '.jpeg', '.gif', '.webp')
_cache = {}
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
def text(p):
    if p not in _cache: _cache[p] = open(p, encoding='utf-8').read()
    return _cache[p]
def line_of(t, idx): return t.count('\n', 0, idx) + 1
def flat_html(s):
    s = re.sub(r'(?is)<(script|style)\b.*?</\1>', '', s)
    return re.sub(r'\s+', '', html_lib.unescape(re.sub(r'(?s)<[^>]+>', '', s)))

class V:
    def __init__(self): self.err = []; self.st = {}
    def up(self, k, n=1): self.st[k] = self.st.get(k, 0) + n
    def bad(self, path, msg): self.err.append(f'{path}: {msg}')

def check_src(o, path, v, muc_trich_ok=None):
    for k in REQ:
        if k not in o: v.bad(path, f'thiếu khóa {k}')
    if o.get('ngayTai') in ('', None): v.bad(path, 'ngayTai rỗng')
    raw = o.get('raw')
    if not isinstance(raw, str) or not raw.startswith('raw/'): v.bad(path, f'raw không đúng dạng raw/…: {raw!r}'); return
    p = os.path.join(TK, raw)
    if not os.path.isfile(p): v.bad(path, f'không có file raw {raw}'); return
    if sha(p) != o.get('sha256'): v.bad(path, f'sha256 LỆCH với file {raw}')
    if isinstance(o.get('rawNguonGoc'), str):
        pg = os.path.join(TK, o['rawNguonGoc'])
        if not os.path.isfile(pg) or sha(pg) != o.get('sha256NguonGoc'): v.bad(path, 'rawNguonGoc/sha256NguonGộc của ảnh không khớp')
    tr = o.get('trich')
    if tr is None:
        nt = o.get('nguonTrich')
        if not nt: v.bad(path, 'trich = null nhưng KHÔNG có nguonTrich giải thích'); return
        if o.get('loai') == 'ảnh':
            if not p.lower().endswith(IMG_EXT): v.bad(path, 'loai ảnh nhưng raw không phải file ảnh')
            if nt != 'ảnh — đọc bằng mắt, có thể sai': v.bad(path, f'nguonTrich ảnh không đúng chuẩn: {nt!r}')
            v.up('ảnh (trich null)'); return
        if 'trichBangHtml' in o:
            if flat_html(open(p, encoding='utf-8', errors='replace').read()).find(re.sub(r'\s+', '', o['trichBangHtml'])) < 0:
                v.bad(path, 'trichBangHtml KHÔNG thấy trong HTML đã bỏ thẻ/khoảng trắng')
            v.up('bảng HTML (trich null, kiểm trichBangHtml)'); return
        if muc_trich_ok: v.up('không cắt trích (ghi nhận)'); return
        v.bad(path, f'trich = null không thuộc loại được phép ({nt[:40]!r})'); return
    if not isinstance(tr, str) or not tr: v.bad(path, 'trich rỗng'); return
    if o.get('nguonTrich'): v.bad(path, 'có trich mà vẫn gắn nguonTrich')
    t = text(p)
    if tr not in t: v.bad(path, f'trich KHÔNG là chuỗi con của {raw}: {tr[:50]!r}'); return
    ia = t.index(tr); a = line_of(t, ia); b = line_of(t, ia + len(tr) - 1)
    n = t.count(tr)
    # chuỗi trích có thể xuất hiện >1 lần (ví dụ cả ở dòng tiêu đề lẫn thân bài): `dong` phải khớp MỘT lần xuất hiện nào đó
    wants, i = set(), ia
    while i >= 0:
        wants.add(str(line_of(t, i)) if '\n' not in tr else f'{line_of(t, i)}–{line_of(t, i + len(tr) - 1)}'); i = t.find(tr, i + 1)
    if str(o.get('dong')) not in wants: v.bad(path, f'dong {o.get("dong")!r} ≠ tính lại {sorted(wants, key=lambda x: int(re.match(r"\d+", x).group()))}')
    v.up('trich chuỗi con raw' + (' (nhiều hơn 1 lần trong file)' if n > 1 else ''))

def walk(o, path, v, muc_trich_ok=False):
    if isinstance(o, dict):
        if 'raw' in o and 'loai' in o and 'trich' in o:
            check_src(o, path, v, muc_trich_ok)
        for k, x in o.items(): walk(x, f'{path}/{k}', v, muc_trich_ok)
    elif isinstance(o, list):
        for i, x in enumerate(o): walk(x, f'{path}[{i}]', v, muc_trich_ok)

def main():
    p = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
    v = V()
    s = open(p, encoding='utf-8').read()
    if re.search(r'": "None"', s): v.bad('JSON', 'có chuỗi "None" (giá trị lỗi chuyển kiểu)')
    d = json.loads(s)
    for k in ('nguonDanhSach', 'mucTieu', 'giaoTrinhTaiThem'):
        if k not in d: v.bad('JSON', f'thiếu khóa {k}')
    muc = d.get('mucTieu', {})
    for k in ('A1', 'A2', 'A3', 'A4', 'A5', 'B1', 'B2', 'C1', 'C2', 'D'):
        if k not in muc: v.bad('mucTieu', f'thiếu mục {k}')
    for k, m in muc.items():
        mp = f'mucTieu/{k}'
        if not isinstance(m, dict): v.bad(mp, 'mục không phải dict'); continue
        for kk in MU_REQ:
            if kk not in m: v.bad(mp, f'thiếu khóa {kk}')
        if not str(m.get('trangThai', '')).startswith(TT_OK): v.bad(mp, f'trangThai không thuộc các giá trị của brief: {m.get("trangThai")!r}')
        if m.get('trangThai') == 'không tìm thấy' and not m.get('daThu'): v.bad(mp, '"không tìm thấy" nhưng daThu rỗng')
        if not isinstance(m.get('nguon'), list) or not m['nguon']: v.bad(mp, 'nguon rỗng')
        # trich cấp mục: mỗi phần tử phải nằm trong trich của một mục nguồn của mục đó
        mtr = m.get('trich')
        if isinstance(mtr, list):
            ngs = [n.get('trich') for n in m.get('nguon', []) if isinstance(n, dict) and isinstance(n.get('trich'), str)]
            raws = [os.path.join(TK, n['raw']) for n in m.get('nguon', []) if isinstance(n, dict) and isinstance(n.get('raw'), str)]
            for i, x in enumerate(mtr):
                if not isinstance(x, str) or not x: v.bad(f'{mp}/trich[{i}]', 'phần tử trich rỗng'); continue
                if not any(x in n for n in ngs):
                    ok = any(os.path.isfile(r) and x in text(r) for r in raws)
                    if not ok: v.bad(f'{mp}/trich[{i}]', 'trich cấp mục KHÔNG nằm trong nguồn nào của mục')
        elif mtr is not None: v.bad(mp, 'trich cấp mục phải là list hoặc null')
        if k == 'D':
            if not isinstance(m.get('bang'), list) or len(m['bang']) != 29: v.bad(mp, 'bang D phải là list 29 sat')
            for r in m.get('bang', []):
                if not r.get('trang') or any(x.get('coKhong') not in ('có', 'không') for x in r['trang']): v.bad(mp, f'{r.get("ten")}: coKhong sai')
                if any(not x.get('url') for x in r['trang']): v.bad(mp, f'{r.get("ten")}: trang thiếu url')
        for n in m.get('nguon', []):
            for kk in ('url',):
                if not n.get(kk): v.bad(mp, f'nguon thiếu {kk}: {n.get("ten")}')
    # mọi mục nguồn trong mucTieu (D: được phép không cắt trích)
    for k, m in muc.items(): walk(m, f'mucTieu/{k}', v, muc_trich_ok=(k == 'D'))
    # danh mục file tải
    for i, g in enumerate(d.get('giaoTrinhTaiThem', [])):
        gp = f'giaoTrinhTaiThem[{i}]'
        for kk in ('ten', 'url', 'raw', 'sha256', 'ngayTai'):
            if kk not in g: v.bad(gp, f'thiếu khóa {kk}')
        raw = g.get('raw')
        if not isinstance(raw, str) or not raw.startswith('raw/'): v.bad(gp, 'raw sai dạng'); continue
        fp = os.path.join(TK, raw)
        if not os.path.isfile(fp): v.bad(gp, f'không có file {raw}'); continue
        if sha(fp) != g.get('sha256'): v.bad(gp, f'sha256 LỆCH {raw}')
        if not g.get('url') and g.get('trangThai', '').find('chuyển đổi') < 0: v.bad(gp, 'thiếu url')
        v.up('giaoTrinhTaiThem')
    for i, x in enumerate(d.get('siteDungHoacKhongTaiDuoc', [])):
        if not x.get('url') or not x.get('http') or not x.get('ngayTai') or not x.get('ghiChu'): v.bad(f'siteDungHoacKhongTaiDuoc[{i}]', 'thiếu url/http/ngayTai/ghiChu')
    print('FILE', p, os.path.getsize(p), 'byte')
    print('THỐNG KÊ:', json.dumps(v.st, ensure_ascii=False))
    print('mucTieu:', {k: (m.get('trangThai') if isinstance(m, dict) else None) for k, m in muc.items()})
    if v.err:
        print(f'LỖI: {len(v.err)}')
        for e in v.err[:80]: print('  -', e)
        sys.exit(1)
    print('OK — không lỗi')

if __name__ == '__main__':
    main()
