#!/usr/bin/env python3
# Đợt 9 R2: tải trang bằng curl (UA trình duyệt) → <raw_root>/<host>/<slug>.html ; ghi 1 dòng TAB vào <raw_root>/_fetch-log-r2.txt
#   url=<url>\tfile=<relative so với docs/tham-khao>\thttp=<mã>\tsha256=<sha256>\tngay_tai=2026-12-28
# Nghỉ >= 2,5 giây giữa hai lần tải. HTTP 403/429 → ghi log, KHÔNG lưu html, và dừng host đó trong lần chạy này.
# Chạy: python3 -I -B fetch.py <raw_root> <docs/tham-khao dir> <slug>=<url> [<slug>=<url> ...]
import sys, os, re, time, hashlib, subprocess, datetime
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
def main():
    raw_root, tk_dir = sys.argv[1], sys.argv[2]
    pairs = [a.split('=', 1) for a in sys.argv[3:]]
    log_path = os.path.join(raw_root, '_fetch-log-r2.txt')
    blocked = set()
    if os.path.exists(log_path):
        for l in open(log_path, encoding='utf-8'):
            if l.rstrip().endswith('ERROR DỪNG 403/429'):
                m = re.search(r'url=https?://([^/]+)/', l)
                if m: blocked.add(m.group(1))
    ngay = datetime.date.today().isoformat()
    for n, (slug, url) in enumerate(pairs):
        if n: time.sleep(2.5)
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9\-\._]*', slug):
            print('slug không hợp lệ:', slug); continue
        host = re.sub(r'^https?://', '', url).split('/')[0]
        if any(host == b or host.endswith('.' + b) for b in blocked):
            print(f'{slug}: BỎ QUA (host {host} đã 403/429)'); continue
        out_dir = os.path.join(raw_root, host); os.makedirs(out_dir, exist_ok=True)
        out_html = os.path.join(out_dir, slug if re.search(r'\.(txt|json|xml|html?|htm|md|org|ts|js|epub|jpe?g|png|pdf)$', slug) else slug + '.html')
        hdr_path = out_html + '.__headers__'
        p = subprocess.run(['curl', '-sS', '-L', '--compressed', '-A', UA,
                            '-H', 'Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                            '-H', 'Accept-Language: vi,en;q=0.8,zh-TW;q=0.7,zh;q=0.6',
                            '-D', hdr_path, '-o', out_html, '--max-time', '90', '--connect-timeout', '20',
                            '-w', '%{http_code}\t%{url_effective}\t%{content_type}', url], capture_output=True)
        parts = (p.stdout.decode('utf-8', 'replace').split('\t') + ['', '', ''])[:3]
        code_s, eff, ctype = parts
        code = int(code_s) if code_s.isdigit() else 0
        rel = os.path.relpath(out_html, tk_dir)
        try: os.remove(hdr_path)
        except OSError: pass
        if code in (403, 429):
            print(f'{slug}: HTTP {code} — DỪNG host {host}')
            try: os.remove(out_html)
            except OSError: pass
            blocked.add(host)
            with open(log_path, 'a', encoding='utf-8') as f:
                f.write(f'url={url}\tfile={rel}\thttp={code}\tsha256=\tngay_tai={ngay}\tERROR DỪNG 403/429\n')
            continue
        if code != 200:
            print(f'{slug}: HTTP {code} {p.stderr.decode("utf-8","replace")[:150]} effective={eff[:100]}')
            try:
                if os.path.getsize(out_html) < 400: os.remove(out_html)
            except OSError: pass
            with open(log_path, 'a', encoding='utf-8') as f:
                f.write(f'url={url}\tfile={rel}\thttp={code}\tsha256=\tngay_tai={ngay}\tERROR\n')
            continue
        raw = open(out_html, 'rb').read()
        sha = hashlib.sha256(raw).hexdigest()
        with open(log_path, 'a', encoding='utf-8') as f:
            f.write(f'url={url}\tfile={rel}\thttp={code}\tsha256={sha}\tngay_tai={ngay}\n')
        print(f'{slug}: HTTP {code} · {len(raw)} byte · ctype={ctype[:40]} · effective={eff[:110]}')
if __name__ == '__main__':
    main()
