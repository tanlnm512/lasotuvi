#!/usr/bin/env python3
# Đợt 9 — tải wikitext một trang zh.wikisource.org qua API (action=query&prop=revisions&rvprop=ids|timestamp|user|size|content&rvslots=main),
# lưu <slug>.api.json (phản hồi nguyên văn) + <slug>.wiki.txt (nội dung revision, giữ nguyên xuống dòng), mỗi file một dòng log.
# Chạy:  python3 -I -B fetch_wiki.py "<slug>=<title>" ["<slug2>=revid:<số>" …]      → lưu vào ../zh.wikisource.org/
# Nghỉ 2,2 giây giữa hai lần gọi; 403/429 → dừng (không cố vượt).
import hashlib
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
                        '-H', 'Accept-Language: zh-TW,zh;q=0.9', '--max-time', '90',
                        '-w', '\n__HTTP__%{http_code}', url], capture_output=True)
    body = p.stdout
    code = 0
    mk = b'\n__HTTP__'
    if mk in body:
        body, _, c = body.rpartition(mk)
        try:
            code = int(c.strip())
        except ValueError:
            pass
    return code, body, p.stderr.decode('utf-8', 'replace')[:200]


def main():
    items = [x.split('=', 1) for x in sys.argv[1:] if '=' in x]
    out_dir = os.path.join(_log.NGUON9, 'zh.wikisource.org')
    os.makedirs(out_dir, exist_ok=True)
    for n, (slug, spec) in enumerate(items):
        if n:
            time.sleep(2.2)
        base = {'action': 'query', 'prop': 'revisions', 'rvprop': 'ids|timestamp|user|size|comment|content',
                'rvslots': 'main', 'format': 'json', 'formatversion': '2'}
        if spec.startswith('revid:'):
            base['revids'] = spec[len('revid:'):]
        else:
            base['titles'] = spec
        url = API + '?' + urllib.parse.urlencode(base)
        code, body, err = goi(url)
        if code != 200:
            _log.ghi_that_bai(url, code, f'fetch_wiki {slug}: {err}')
            print(slug, 'HTTP', code, err)
            if code in (403, 429):
                print('  → DỪNG site (403/429)')
                return
            continue
        try:
            d = json.loads(body.decode('utf-8'))
            page = d['query']['pages'][0]
            rev = page['revisions'][0]
            text = rev['slots']['main']['content']
        except Exception as e:
            _log.ghi_that_bai(url, code, f'fetch_wiki {slug}: PARSE/trang thiếu {e!r}')
            print(slug, 'HTTP', code, 'TRANG KHÔNG CÓ hoặc lỗi phân tích:', repr(e), body[:200])
            continue
        jp = os.path.join(out_dir, slug + '.api.json')
        with open(jp, 'wb') as f:
            f.write(body)
        _log.ghi_log(url, jp, code, f'\trevid={rev["revid"]}\trev_timestamp={rev["timestamp"]}\tpageid={page["pageid"]}')
        wp = os.path.join(out_dir, slug + '.wiki.txt')
        with open(wp, 'w', encoding='utf-8') as f:
            f.write(text)
        _log.ghi_log(url, wp, code, f'\trevid={rev["revid"]}\trev_timestamp={rev["timestamp"]}\tpageid={page["pageid"]}\ttego=api.json')
        print(slug, 'HTTP 200 ·', page['title'], '· revid', rev['revid'], rev['timestamp'], '· chars', len(text))


if __name__ == '__main__':
    main()
