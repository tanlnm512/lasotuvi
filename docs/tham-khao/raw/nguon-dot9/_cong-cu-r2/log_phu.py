#!/usr/bin/env python3
"""Đợt 9 R2: bổ sung dòng log cho (1) các file .txt/.big5.txt chuyển từ HTML đã tải, (2) 16 ảnh trang cắt từ 2 PDF scan NLC (Commons, public domain).
Không viết lại các dòng đã có. Chạy: python3 -I -B log_phu.py <raw_root> <tk_dir>"""
import sys, os, hashlib
raw_root, tk_dir = sys.argv[1], sys.argv[2]
NGAY = '2026-12-28'
log = os.path.join(raw_root, '_fetch-log-r2.txt')
def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()
out = []
# (1) .txt chuyển từ html: tìm trong log dòng http=200 có file=.html; nếu file .txt/.big5.txt tương ứng tồn tại mà chưa có dòng thì thêm
html_lines = [l for l in open(log, encoding='utf-8').read().split('\n') if l.startswith('url=') and '\thttp=200\t' in l and '\tfile=' in l and l.split('\tfile=')[1].split('\t')[0].endswith('.html')]
co = set(l.split('\tfile=')[1].split('\t')[0] for l in open(log, encoding='utf-8').read().split('\n') if l.startswith('url='))
for l in html_lines:
    url = l.split('\t')[0][4:]; rel = l.split('\tfile=')[1].split('\t')[0]
    html = os.path.join(tk_dir, rel)
    base = rel[:-5]
    for ext in ('.txt', '.big5.txt'):
        t = os.path.join(tk_dir, base + ext)
        if os.path.isfile(t) and (base + ext) not in co:
            out.append(f'url={url}\tfile={base + ext}\thttp=200\tsha256={sha(t)}\tngay_tai={NGAY}\ttego={os.path.basename(rel)} (chuyển chữ bằng extract.py/extract_as.py)')
# (2) ảnh scan
pdf = {'167': ('https://upload.wikimedia.org/wikipedia/commons/4/46/NLC892-411999007380-139580_%E7%BA%8C%E9%81%93%E8%97%8F_%E7%AC%AC167%E5%86%8A.pdf', 'ae39779b9da3403d10b4548c80d819af9d0b12d1d69bba89b0a120b82fc50760'),
       '168': ('https://upload.wikimedia.org/wikipedia/commons/4/41/NLC892-411999007380-139581_%E7%BA%8C%E9%81%93%E8%97%8F_%E7%AC%AC168%E5%86%8A.pdf', '620b91ec07d670a4eec28e7848a2f58a4d921f08dc192060cfb01e0a9a5986c4')}
img_dir = os.path.join(raw_root, 'upload.wikimedia.org')
for f in sorted(os.listdir(img_dir)):
    if not f.endswith('.jpg'): continue
    rel = 'raw/nguon-dot9/upload.wikimedia.org/' + f
    if rel in co: continue
    ce = f.split('-p')[1].split('-')[0]; n = int(ce)
    url, psha = pdf[f.split('-p')[0].split('-')[-1]]
    out.append(f'url={url}#page={n}\tfile={rel}\thttp=200\tsha256={sha(os.path.join(img_dir, f))}\tngay_tai={NGAY}\tgoc=PDF Commons sha256={psha} (KHÔNG lưu PDF 22,7/13,3 MB trong repo)\tlenh=pdftoppm -r 200 -gray -jpeg -jpegopt quality=82 -f {n} -l {n} -x 0 -y 520 -W 1790 -H 1860')
with open(log, 'a', encoding='utf-8') as fh:
    for l in out: fh.write(l + '\n')
print(len(out), 'dòng bổ sung')
for l in out: print(' ', l[:170])
