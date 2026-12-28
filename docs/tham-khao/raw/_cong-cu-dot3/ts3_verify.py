#!/usr/bin/env python3
# ĐỢT 3 — kiểm tra ĐỘC LẬP file docs/tham-khao/tu-binh-nguon-dot3.json (không dùng code của ts3_build.py):
#  (1) mỗi chuỗi trong `nguon[].trich` là chuỗi con NGUYÊN VĂN của file `tapTinRaw`; sha256 của file khớp; `dong` khớp;
#  (2) mỗi mảng `trich` của một mục có đúng số phần tử = số mục `nguon` và trùng từng phần tử;
#  (3) mỗi nguồn Wikisource có revid; mỗi nguồn web có http 200 + sha256Html khớp file html;
#  (4) mọi cụm Hán (≥2 chữ) ngoài trích dẫn (trừ url, tên sách trong nguon.ten, daThu/tuKhoaDaTra/nguonDanhSach/lienQuan) có trong ít nhất 1 file raw.
# Chạy: python3 -I -B ts3_verify.py
import json, hashlib, re, os, sys
ROOT = '/Users/tanle/Projects/tu-binh/docs/tham-khao/'
d = json.load(open(ROOT + 'tu-binh-nguon-dot3.json', encoding='utf-8'))
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
corpus = {}
def raw(rel):
    if rel not in corpus:
        corpus[rel] = open(ROOT + rel, encoding='utf-8').read()
    return corpus[rel]
n = ok = 0; err = []
def check_nguon(lst, where):
    global n, ok
    for g in lst:
        n += 1
        rel = g.get('tapTinRaw')
        try:
            t = raw(rel)
        except Exception as e:
            err.append((where, 'không mở được raw', rel)); continue
        if g['trich'] in t and sha(ROOT + rel) == g['sha256']:
            i = t.find(g['trich']); a = t.count('\n', 0, i) + 1; b = t.count('\n', 0, i + len(g['trich']) - 1) + 1
            dong = str(a) if a == b else f'{a}-{b}'
            if dong == g['dong']: ok += 1
            else: err.append((where, 'dong lệch', dong, g['dong']))
        else:
            err.append((where, 'trich không có trong raw hoặc sha256 lệch', rel))
        if 'tapTinHtml' in g and not (os.path.exists(ROOT + g['tapTinHtml']) and sha(ROOT + g['tapTinHtml']) == g['sha256Html'] and str(g.get('http')) == '200'):
            err.append((where, 'html/sha256Html/http lệch', g.get('tapTinHtml')))
        if rel and '.wiki.txt' in rel and not g.get('revid'):
            err.append((where, 'thiếu revid', rel))
def walk(x, path=''):
    if isinstance(x, dict):
        if isinstance(x.get('nguon'), list):
            check_nguon(x['nguon'], path)
            tr = x.get('trich')
            if isinstance(tr, list) and [g['trich'] for g in x['nguon']] != tr:
                err.append((path, 'trich ≠ danh sách nguon[].trich'))
        if 'nguonBangHop' in x: check_nguon(x['nguonBangHop'], path + '/nguonBangHop')
        for k, v in x.items(): walk(v, path + '/' + k)
    elif isinstance(x, list):
        for i, v in enumerate(x): walk(v, f'{path}[{i}]')
walk(d['mucTieu'])
HAN = re.compile(r'[\u3400-\u9FFF\u3040-\u30FF]{2,}')
def walk2(x, path=''):
    if isinstance(x, str): yield path, x
    elif isinstance(x, dict):
        for k, v in x.items(): yield from walk2(v, path + '/' + k)
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from walk2(v, f'{path}[{i}]')
bad = []
for path, s in walk2(d):
    if path.endswith('/url') or ('/nguon/' in path and path.endswith('/ten')) or path == '/nguonDanhSach' or '/daThu' in path or '/tuKhoaDaTra' in path or 'lienQuan' in path or (path.startswith('/giaoTrinhTaiThem[') and path.endswith('/ten')):
        continue
    for run in HAN.findall(s):
        if not any(run in t for t in corpus.values()): bad.append((path[:60], run))
print(f'(1) nguon: {ok}/{n} chuỗi trich là chuỗi con raw + sha256 + dong khớp; lỗi: {len(err)}')
for e in err[:20]: print('   ', e)
print(f'(4) Hán (≥2 chữ) ngoài trích dẫn không có trong raw: {len(bad)}')
for b in bad[:30]: print('   ', b)
sat = d['mucTieu']['thanSatConThieu']; mo = d['mucTieu']['moNeo']
print('số mục: thanCung', len(d['mucTieu']['thanCung']['ungVien']), '· thaiTuc', len(d['mucTieu']['thaiTuc']['ungVien']), '· thanSatConThieu', len(sat), '· moNeo', len(mo), '· giaoTrinhTaiThem', len(d['giaoTrinhTaiThem']))
print('sat thiếu revid ở nguồn wikisource:', [s['id'] for s in sat if any('.wiki.txt' in (g.get('tapTinRaw') or '') and not g.get('revid') for g in s['nguon'])])
sys.exit(1 if (err or bad) else 0)
