#!/usr/bin/env python3
# dot4: tải trang Wikisource ĐÃ DỰNG (action=parse → html) cho các trang dùng thẻ <pages> (ví dụ 欽定古今圖書集成/…/第NNN卷,
# wikitext chỉ là bản nhép ~400 byte). Lưu <slug>.render.html (html trong JSON) + <slug>.render.json (nguyên văn API, có revid),
# rồi chạy extract.py cho <slug>.render.html. Ngủ 3 giây giữa hai lần gọi; 403/429 → lùi luỹ thừa, không hồi thì DỪNG site.
# Chạy: python3 -I -B fetch_wiki_render.py <out_dir> "<slug>=<tiêu đề>" ...
import sys, os, re, json, time, hashlib, subprocess, datetime, urllib.parse

UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
API = 'https://zh.wikisource.org/w/api.php'


def curl(url):
    ts = datetime.datetime.now().astimezone().strftime('%Y-%m-%d %H:%M %z')
    p = subprocess.run(['curl', '-sS', '-L', '--compressed', '-A', UA, '-H', 'Accept: application/json',
                        '-H', 'Accept-Language: zh-TW,zh;q=0.9', '--max-time', '90',
                        '-w', '\n__HTTP__%{http_code}', url], capture_output=True)
    body = p.stdout
    code = None
    marker = b'\n__HTTP__'
    if marker in body:
        body, _, c = body.rpartition(marker)
        try:
            code = int(c.strip())
        except ValueError:
            pass
    return (code if code is not None else (0 if p.returncode == 0 else p.returncode)), body, ts, p.stderr.decode('utf-8', 'replace')[:200]


def main():
    out_dir = sys.argv[1]
    items = [a.split('=', 1) for a in sys.argv[2:]]
    os.makedirs(out_dir, exist_ok=True)
    log_path = os.path.join(out_dir, '_fetch-log.txt')
    if not os.path.exists(log_path):
        with open(log_path, 'w', encoding='utf-8') as f:
            f.write('url\ttitle\trevid\thttp\tbytes_json\tsha256_json\tfile_json\tfile_html\tsha256_html\tngay_tai\n')
    for n, (slug, title) in enumerate(items):
        if n:
            time.sleep(3)
        if not re.fullmatch(r'[a-z0-9\-]+', slug):
            print('slug không hợp lệ:', slug); continue
        q = urllib.parse.urlencode({'action': 'parse', 'page': title, 'prop': 'text|revid', 'format': 'json',
                                    'formatversion': '2', 'disableeditsection': '1', 'disabletoc': '1'})
        url = API + '?' + q
        for attempt in range(4):
            code, raw, ts, err = curl(url)
            if code in (403, 429) and attempt < 3:
                w = 30 * (2 ** attempt)
                print(slug, 'HTTP', code, '→ chờ', w, 's rồi thử lại', flush=True)
                with open(log_path, 'a', encoding='utf-8') as f:
                    f.write(f'{url}\t{title}\t\t{code}\t\t\t\t\t\t{ts}\tRETRY sau {w}s\n')
                time.sleep(w)
                continue
            break
        if code in (403, 429):
            print(slug, 'HTTP', code, '— DỪNG site zh.wikisource.org (403/429 không hồi sau lùi luỹ thừa).', err or '')
            with open(log_path, 'a', encoding='utf-8') as f:
                f.write(f'{url}\t{title}\t\t{code}\t\t\t\t\t\t{ts}\tERROR DỪNG 403/429\n')
            sys.exit(2)
        if code != 200:
            print(slug, 'HTTP', code, err or '')
            with open(log_path, 'a', encoding='utf-8') as f:
                f.write(f'{url}\t{title}\t\t{code}\t\t\t\t\t\t{ts}\tERROR\n')
            continue
        jp = os.path.join(out_dir, slug + '.render.json')
        with open(jp, 'wb') as f:
            f.write(raw)
        sha_j = hashlib.sha256(raw).hexdigest()
        try:
            d = json.loads(raw.decode('utf-8'))
            html = d['parse']['text']
            if isinstance(html, dict):
                html = html.get('*', '')
            revid = d['parse'].get('revid')
            hp = os.path.join(out_dir, slug + '.render.html')
            hb = html.encode('utf-8')
            with open(hp, 'wb') as f:
                f.write(hb)
            sha_h = hashlib.sha256(hb).hexdigest()
            with open(log_path, 'a', encoding='utf-8') as f:
                f.write(f'{url}\t{title}\t{revid}\t{code}\t{len(raw)}\t{sha_j}\t{slug}.render.json\t{slug}.render.html\t{sha_h}\t{ts}\n')
            print(slug, 'HTTP', code, 'revid', revid, 'title', d['parse'].get('title'), 'json', len(raw), 'byte · html', len(hb), 'byte')
        except Exception as e:
            print(slug, 'PARSE ERROR', e, raw[:300])
            with open(log_path, 'a', encoding='utf-8') as f:
                f.write(f'{url}\t{title}\t\t{code}\t{len(raw)}\t{sha_j}\t{slug}.render.json\t\t\t{ts}\tPARSE_ERROR {e!r}\n')


if __name__ == '__main__':
    main()
