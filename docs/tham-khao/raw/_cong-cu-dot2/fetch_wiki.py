#!/usr/bin/env python3
# Tải wikitext từ zh.wikisource.org qua API (action=query&prop=revisions&rvprop=ids|timestamp|user|size|comment|content)
# dùng curl (UA trình duyệt), ngủ 3 giây giữa hai lần gọi, lùi luỹ thừa khi 429/403, ghi _fetch-log.txt.
# Chạy: python3 -I fetch_wiki.py <out_dir> "<slug>=<title raw>" ...
import sys, json, time, hashlib, subprocess, datetime, os, urllib.parse

OUT = sys.argv[1]
items = [a.split('=', 1) for a in sys.argv[2:]]
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
API = 'https://zh.wikisource.org/w/api.php'
log_path = os.path.join(OUT, '_fetch-log.txt')

def log(s):
    with open(log_path, 'a', encoding='utf-8') as f:
        f.write(s + '\n')

def curl(url):
    ts = datetime.datetime.now().astimezone().strftime('%Y-%m-%d %H:%M %z')
    p = subprocess.run(['curl', '-sS', '-L', '--compressed', '-A', UA, '-H', 'Accept: application/json',
                        '-H', 'Accept-Language: zh-TW,zh;q=0.9,vi;q=0.8,en;q=0.7', '--max-time', '90',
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
    return code if code is not None else (0 if p.returncode == 0 else p.returncode), body, ts, p.stderr.decode('utf-8', 'replace')[:200]

for n, (slug, title) in enumerate(items):
    if n:
        time.sleep(3)
    q = urllib.parse.urlencode({
        'action': 'query', 'prop': 'revisions', 'rvprop': 'ids|timestamp|user|size|comment|content',
        'rvslots': 'main', 'format': 'json', 'formatversion': '2', 'titles': title,
    })
    url = API + '?' + q
    status, raw, ts, err = None, None, None, None
    for attempt in range(4):
        status, raw, ts, err = curl(url)
        if status in (403, 429) and attempt < 3:
            wait = 30 * (2 ** attempt)
            print(slug, 'HTTP', status, '→ chờ', wait, 's rồi thử lại', flush=True)
            log(f'url={url}\ttitle={title}\thttp={status}\tbytes={len(raw)}\tngay_tai={ts}\tRETRY sau {wait}s')
            time.sleep(wait)
            continue
        break
    if status in (403, 429):
        print(slug, 'HTTP', status, '— DỪNG site (403/429 không hồi sau lùi luỹ thừa).', err or '')
        log(f'url={url}\ttitle={title}\thttp={status}\tbytes={len(raw)}\tngay_tai={ts}\tERROR DỪNG 403/429')
        sys.exit(2)
    if status != 200:
        print(slug, 'HTTP', status, err or '')
        log(f'url={url}\ttitle={title}\thttp={status}\tbytes={len(raw)}\tngay_tai={ts}\tERROR')
        continue
    json_path = os.path.join(OUT, slug + '.api.json')
    with open(json_path, 'wb') as f:
        f.write(raw)
    sha = hashlib.sha256(raw).hexdigest()
    try:
        d = json.loads(raw.decode('utf-8'))
        page = d['query']['pages'][0]
        rev = page['revisions'][0]
        text = rev['slots']['main']['content']
        wiki_path = os.path.join(OUT, slug + '.wiki.txt')
        with open(wiki_path, 'w', encoding='utf-8') as f:
            f.write(text)
        print(slug, status, page['title'], 'revid', rev['revid'], rev['timestamp'], rev['user'], 'chars', len(text))
        log(f'url={url}\ttitle={page["title"]}\tpageid={page["pageid"]}\trevid={rev["revid"]}\trev_timestamp={rev["timestamp"]}\trev_user={rev["user"]}\trev_size={rev.get("size","")}\tfile={slug}.api.json\thttp={status}\tbytes={len(raw)}\tsha256={sha}\twiki={slug}.wiki.txt\twiki_chars={len(text)}\tngay_tai={ts}')
    except Exception as e:
        print(slug, 'PARSE ERROR', e, raw[:300])
        log(f'url={url}\ttitle={title}\thttp={status}\tbytes={len(raw)}\tsha256={sha}\tngay_tai={ts}\tPARSE_ERROR {e!r}')
