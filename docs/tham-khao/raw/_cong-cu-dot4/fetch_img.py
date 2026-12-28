#!/usr/bin/env python3
# Tải ẢNH / tệp nhị phân bằng curl (UA trình duyệt, -L) → <out_dir>/<slug>.<ext theo content-type>
# Ghi _fetch-log.txt (url, file, http, bytes, sha256, content-type, last-modified, ngay_tai GMT+7).
# Ngủ 2,5 giây giữa hai lần tải; 403/429 → ghi lại và dừng site đó (các url cùng host phía sau bị bỏ qua).
# Chạy: python3 -I -B fetch_img.py <out_dir> <slug> <url> [<slug2> <url2> ...]
import sys, os, re, time, hashlib, subprocess, datetime

UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
EXT = {'image/png': 'png', 'image/jpeg': 'jpg', 'image/jpg': 'jpg', 'image/gif': 'gif', 'image/webp': 'webp',
       'image/svg+xml': 'svg', 'application/pdf': 'pdf', 'image/bmp': 'bmp', 'image/avif': 'avif',
       'application/json': 'json', 'text/html': 'html', 'text/plain': 'txt'}


def main():
    out_dir = sys.argv[1]
    args = sys.argv[2:]
    pairs = list(zip(args[0::2], args[1::2]))
    os.makedirs(out_dir, exist_ok=True)
    log_path = os.path.join(out_dir, '_fetch-log.txt')
    if not os.path.exists(log_path):
        with open(log_path, 'w', encoding='utf-8') as f:
            f.write('url\tfile\thttp\tbytes\tsha256\tcontent-type\tlast-modified\tngay_tai\n')
    blocked = None
    for n, (slug, url) in enumerate(pairs):
        if n:
            time.sleep(2.5)
        if not re.fullmatch(r'[a-z0-9\-]+', slug):
            print('slug không hợp lệ:', slug); continue
        host = re.sub(r'^https?://', '', url).split('/')[0]
        if blocked and host.endswith(blocked):
            print(f'{slug}: BỎ QUA (site {blocked} đã trả 403/429 — dừng theo brief)'); continue
        tmp = os.path.join(out_dir, slug + '.__part__')
        hdr_path = tmp + '.__headers__'
        p = subprocess.run(['curl', '-sS', '-L', '--compressed', '-A', UA,
                            '-H', 'Accept: image/avif,image/webp,image/apng,image/*,*/*;q=0.8',
                            '-H', 'Accept-Language: vi,en;q=0.8,zh-TW;q=0.7',
                            '-D', hdr_path, '-o', tmp, '--max-time', '180',
                            '-w', '%{http_code}\t%{url_effective}\t%{content_type}', url], capture_output=True)
        parts = (p.stdout.decode('utf-8', 'replace').split('\t') + ['', '', ''])[:3]
        code_s, eff, ctype = parts
        code = int(code_s) if code_s.isdigit() else 0
        ctype = ctype.split(';')[0].strip().lower()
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
                f.write(f'{url}\t{slug}\t{code}\t\t\t{ctype}\t\t{ts}\tERROR DỪNG 403/429\n')
            try: os.remove(tmp)
            except OSError: pass
            blocked = host
            continue
        if code != 200:
            print(f'{slug}: HTTP {code} effective={eff[:100]}')
            with open(log_path, 'a', encoding='utf-8') as f:
                f.write(f'{url}\t{slug}\t{code}\t\t\t{ctype}\t\t{ts}\tERROR\n')
            try: os.remove(tmp)
            except OSError: pass
            continue
        raw = open(tmp, 'rb').read()
        ext = EXT.get(ctype) or (url.rsplit('.', 1)[-1].lower()[:5] if '.' in url.rsplit('/', 1)[-1] else 'bin')
        out = os.path.join(out_dir, slug + '.' + ext)
        os.replace(tmp, out)
        sha = hashlib.sha256(raw).hexdigest()
        with open(log_path, 'a', encoding='utf-8') as f:
            f.write(f'{url}\t{os.path.basename(out)}\t{code}\t{len(raw)}\t{sha}\t{ctype}\t{hdrs.get("last-modified","")}\t{ts}\n')
        print(f'{slug}: HTTP {code} · {len(raw)} byte · {ctype} · last-modified={hdrs.get("last-modified","-")} · effective={eff[:100]}')


if __name__ == '__main__':
    main()
