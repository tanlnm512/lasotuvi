#!/usr/bin/env python3
# Đợt 9 — tìm kiếm trên zh.wikisource.org (MediaWiki API list=search) để biết cổ thư nào còn chứa chuỗi cần tra.
# Chạy:  python3 -I -B ws_search.py [--limit 15] "<truy vấn 1>" ["<truy vấn 2>" …]
# Nghỉ 2,2 giây giữa hai lần gọi; 403/429 → dừng. Chỉ IN kết quả (tiêu đề · snippet · pageid); không lưu file.
# Truy vấn dùng cú pháp CirrusSearch: "…" = đúng cụm; có thể thêm insource:/…/.
import json
import os
import subprocess
import sys
import time
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _log  # noqa: E402

API = 'https://zh.wikisource.org/w/api.php'
UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) '
      'Chrome/124.0 Safari/537.36')


def goi(url):
    p = subprocess.run(['curl', '-sS', '-L', '--compressed', '-A', UA, '-H', 'Accept: application/json',
                        '--max-time', '60', '-w', '\n__HTTP__%{http_code}', url], capture_output=True)
    body = p.stdout
    code = 0
    mk = b'\n__HTTP__'
    if mk in body:
        body, _, c = body.rpartition(mk)
        try:
            code = int(c.strip())
        except ValueError:
            pass
    return code, body


def main():
    a = sys.argv[1:]
    limit = 15
    if a and a[0] == '--limit':
        limit = int(a[1])
        a = a[2:]
    host_dir = 'zh.wikisource.org'
    out_dir = os.path.join(_log.NGUON9, host_dir)
    os.makedirs(out_dir, exist_ok=True)
    for i, q in enumerate(a):
        if i:
            time.sleep(2.2)
        url = API + '?' + urllib.parse.urlencode({'action': 'query', 'list': 'search', 'srsearch': q,
                                                  'srlimit': str(limit), 'format': 'json', 'formatversion': '2'})
        code, body = goi(url)
        print(f'### {q} · HTTP {code}')
        if code != 200:
            _log.ghi_that_bai(url, code, f'ws_search {q}')
            print('  DỪNG' if code in (403, 429) else '  lỗi')
            if code in (403, 429):
                return
            continue
        try:
            d = json.loads(body.decode('utf-8'))
        except Exception as e:
            print('  PARSE ERROR', e, body[:200])
            continue
        for r in d.get('query', {}).get('search', []):
            snip = (r.get('snippet') or '').replace('<span class="searchmatch">', '【').replace('</span>', '】')
            print(f"  - {r['title']} · pageid={r['pageid']} · {snip[:160]}")
        with open(os.path.join(out_dir, '_ws-search-results-2026-12-28.txt'), 'a', encoding='utf-8') as f:
            f.write(f'### {q}\nurl={url}\n')
            for r in d.get('query', {}).get('search', []):
                f.write(f"- {r['title']} · pageid={r['pageid']} · {(r.get('snippet') or '')[:200]}\n")
            f.write('\n')


if __name__ == '__main__':
    main()
