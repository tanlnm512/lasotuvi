#!/usr/bin/env python3
# Tải trang bằng curl (UA trình duyệt) → <out_dir>/<slug>.html và ghi _fetch-log.txt (url, file, http, bytes, sha256, last-modified, ngay_tai).
# KHÔNG trích văn bản ở đây; chạy extract.py sau. Ngủ 2.5 giây giữa hai lần tải; 403/429 → dừng site.
# Chạy: python3 -I fetch_page.py <out_dir> <slug> <url> [<slug2> <url2> ...]
import sys, os, re, time, hashlib, subprocess, datetime

UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'


def main():
    out_dir = sys.argv[1]
    args = sys.argv[2:]
    pairs = list(zip(args[0::2], args[1::2]))
    os.makedirs(out_dir, exist_ok=True)
    log_path = os.path.join(out_dir, '_fetch-log.txt')
    if not os.path.exists(log_path):
        with open(log_path, 'w', encoding='utf-8') as f:
            f.write('url\tfile\thttp\tbytes\tsha256\tlast-modified\tngay_tai\n')
    blocked = None
    for n, (slug, url) in enumerate(pairs):
        if n:
            time.sleep(2.5)
        if not re.fullmatch(r'[a-z0-9\-]+', slug):
            print('slug không hợp lệ:', slug); continue
        host = re.sub(r'^https?://', '', url).split('/')[0]
        if blocked and host.endswith(blocked):
            print(f'{slug}: BỎ QUA (site {blocked} đã trả 403/429 — dừng theo brief)'); continue
        out_html = os.path.join(out_dir, slug + '.html')
        hdr_path = out_html + '.__headers__'
        p = subprocess.run(['curl', '-sS', '-L', '--compressed', '-A', UA,
                            '-H', 'Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                            '-H', 'Accept-Language: vi,en;q=0.8,zh-TW;q=0.7',
                            '-D', hdr_path, '-o', out_html, '--max-time', '120',
                            '-w', '%{http_code}\t%{url_effective}\t%{content_type}', url], capture_output=True)
        parts = (p.stdout.decode('utf-8', 'replace').split('\t') + ['', '', ''])[:3]
        code_s, eff, ctype = parts
        code = int(code_s) if code_s.isdigit() else 0
        hdrs = {}
        try:
            for line in open(hdr_path, encoding='utf-8', errors='replace'):
                if ':' in line and not line.startswith('HTTP/'):
                    k, v = line.split(':', 1); hdrs[k.strip().lower()] = v.strip()
        except FileNotFoundError:
            pass
        try: os.remove(hdr_path)
        except OSError:
            pass
        ts = datetime.datetime.now().astimezone().strftime('%Y-%m-%d %H:%M %z')
        if code in (403, 429):
            print(f'{slug}: HTTP {code} — DỪNG site {host}')
            with open(log_path, 'a', encoding='utf-8') as f:
                f.write(f'{url}\t{slug}.html\t{code}\t\t\t\t{ts}\tERROR DỪNG 403/429\n')
            try: os.remove(out_html)
            except OSError: pass
            blocked = host
            continue
        if code != 200:
            print(f'{slug}: HTTP {code} {p.stderr.decode("utf-8","replace")[:120]} effective={eff[:100]}')
            with open(log_path, 'a', encoding='utf-8') as f:
                f.write(f'{url}\t{slug}.html\t{code}\t\t\t\t{ts}\tERROR\n')
            try: os.remove(out_html)
            except OSError: pass
            continue
        raw = open(out_html, 'rb').read()
        sha = hashlib.sha256(raw).hexdigest()
        with open(log_path, 'a', encoding='utf-8') as f:
            f.write(f'{url}\t{slug}.html\t{code}\t{len(raw)}\t{sha}\t{hdrs.get("last-modified","")}\t{ts}\n')
        print(f'{slug}: HTTP {code} · {len(raw)} byte · ctype={ctype[:40]} · last-modified={hdrs.get("last-modified","-")} · effective={eff[:90]}')


if __name__ == '__main__':
    main()
