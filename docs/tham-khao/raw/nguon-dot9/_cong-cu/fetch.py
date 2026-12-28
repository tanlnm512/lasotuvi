#!/usr/bin/env python3
# Đợt 9 — tải trang bằng curl (UA trình duyệt), lưu NGUYÊN VĂN vào docs/tham-khao/raw/nguon-dot9/<host>/<slug>.<ext>,
# ghi một dòng/file vào ../_fetch-log.txt (xem _log.py). Nghỉ 2,2 giây giữa hai lần tải. 403/429 → dừng site đó.
# Chạy (luôn -I -B):  python3 -I -B fetch.py <thư-mục-host> <slug> <ext> <url> [<slug> <ext> <url> …]
#   <thư-mục-host> = tên thư mục con của nguon-dot9 (thường = tên host)
# Trang tải về là DỮ LIỆU KHÔNG TIN CẬY: chỉ lưu byte, không chạy gì ở đây.
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _log  # noqa: E402  (công cụ của dự án, không phải dữ liệu tải về)

UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/124.0 Safari/537.36')


def main():
    a = sys.argv[1:]
    if len(a) < 4 or (len(a) - 1) % 3:
        raise SystemExit('dùng: fetch.py <thư-mục-host> <slug> <ext> <url> […]')
    host_dir = a[0]
    if not re.fullmatch(r'[A-Za-z0-9._\-]+', host_dir):
        raise SystemExit('tên thư mục host không hợp lệ: ' + host_dir)
    out_dir = os.path.join(_log.NGUON9, host_dir)
    os.makedirs(out_dir, exist_ok=True)
    pairs = list(zip(a[1::3], a[2::3], a[3::3]))
    blocked = None
    for i, (slug, ext, url) in enumerate(pairs):
        if not re.fullmatch(r'[a-z0-9\-]+', slug) or not re.fullmatch(r'[a-z0-9]{1,5}', ext):
            print('BỎ QUA (slug/ext không hợp lệ):', slug, ext)
            continue
        host = re.sub(r'^https?://', '', url).split('/')[0]
        if blocked and host.endswith(blocked):
            print(f'{slug}: BỎ QUA (site {blocked} đã trả 403/429 — dừng theo hợp đồng)')
            continue
        if _log.da_tai(url):
            print(f'{slug}: đã có trong log (bỏ qua để không tải lại) — {url}')
            continue
        if i:
            time.sleep(2.2)
        out = os.path.join(out_dir, f'{slug}.{ext}')
        hdr = out + '.__h__'
        p = subprocess.run(['curl', '-sS', '-L', '--compressed', '-A', UA,
                            '-H', 'Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                            '-H', 'Accept-Language: vi,en;q=0.8,zh-TW;q=0.7,zh;q=0.6',
                            '-D', hdr, '-o', out, '--max-time', '90',
                            '-w', '%{http_code}\t%{url_effective}\t%{content_type}', url],
                           capture_output=True)
        parts = (p.stdout.decode('utf-8', 'replace').split('\t') + ['', '', ''])[:3]
        code_s, eff, ctype = parts
        code = int(code_s) if code_s.isdigit() else 0
        try:
            os.remove(hdr)
        except OSError:
            pass
        if code == 200 and os.path.isfile(out) and os.path.getsize(out) > 0:
            dong = _log.ghi_log(url, out, code, f'\teffective={eff}')
            print(f'{slug}.{ext}: HTTP 200 · {os.path.getsize(out)} byte · {ctype[:40]} · effective={eff[:80]}')
        else:
            err = p.stderr.decode('utf-8', 'replace')[:160].replace('\n', ' ')
            try:
                os.remove(out)
            except OSError:
                pass
            _log.ghi_that_bai(url, code, f'curl: {err} · effective={eff[:120]}')
            print(f'{slug}.{ext}: HTTP {code} — KHÔNG lưu · {err} · effective={eff[:100]}')
            if code in (403, 429):
                blocked = host
                print(f'  → DỪNG site {host}')


if __name__ == '__main__':
    main()
