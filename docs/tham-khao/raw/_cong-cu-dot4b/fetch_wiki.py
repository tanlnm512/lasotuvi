#!/usr/bin/env python3
# ĐỢT 4b — Tải wikitext từ zh.wikisource.org qua MediaWiki API:
#   action=query&prop=revisions&rvprop=ids|timestamp|user|size|comment|content&rvslots=main
# theo TIÊU ĐỀ ("slug=<title>") hoặc theo REVID ("slug=revid:<số>" → tham số revids=).
# Chính sách brief 4b: nghỉ ≥ 6 giây giữa hai lần gọi; 403/429 → chờ 60 giây, thử lại TỐI ĐA 2 lần;
# vẫn lỗi → GHI LẠI vào _fetch-log.txt và chuyển mục (không dừng cả site, không thử vượt giới hạn).
# Chạy: python3 -I -B fetch_wiki.py <out_dir> "<slug>=<title>" ["<slug2>=revid:123" ...]
import sys, json, time, hashlib, subprocess, datetime, os, urllib.parse, re

OUT = sys.argv[1]
items = [a.split('=', 1) for a in sys.argv[2:]]
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
API = 'https://zh.wikisource.org/w/api.php'
SLEEP = int(os.environ.get('WS_SLEEP', '6'))
os.makedirs(OUT, exist_ok=True)
log_path = os.path.join(OUT, '_fetch-log.txt')
if not os.path.exists(log_path):
    with open(log_path, 'w', encoding='utf-8') as f:
        f.write('url\ttitle\tpageid\trevid\trev_timestamp\trev_user\trev_size\tfile\thttp\tbytes\tsha256\twiki\twiki_chars\tngay_tai\n')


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
    return (code if code is not None else (0 if p.returncode == 0 else p.returncode)), body, ts, p.stderr.decode('utf-8', 'replace')[:200]


for n, (slug, spec) in enumerate(items):
    if n:
        time.sleep(SLEEP)
    if not re.fullmatch(r'[a-z0-9\-]+', slug):
        print('slug không hợp lệ:', slug); continue
    base = {'action': 'query', 'prop': 'revisions', 'rvprop': 'ids|timestamp|user|size|comment|content',
            'rvslots': 'main', 'format': 'json', 'formatversion': '2'}
    if spec.startswith('revid:'):
        base['revids'] = spec[len('revid:'):]
    else:
        base['titles'] = spec
    url = API + '?' + urllib.parse.urlencode(base)
    status, raw, ts, err = None, None, None, None
    for attempt in range(3):            # 1 lần đầu + tối đa 2 lần thử lại
        status, raw, ts, err = curl(url)
        if status in (403, 429) and attempt < 2:
            print(slug, 'HTTP', status, '→ chờ 60s rồi thử lại', f'({attempt + 1}/2)', flush=True)
            log(f'url={url}\ttitle={spec}\t\t\t\t\t\t{slug}.api.json\t{status}\t{len(raw)}\t\t\t\tRETRY sau 60s\t{ts}')
            time.sleep(60)
            continue
        break
    if status in (403, 429):
        print(slug, 'HTTP', status, '— GHI LẠI: vẫn 403/429 sau 2 lần thử lại; CHUYỂN MỤC.', err or '')
        log(f'url={url}\ttitle={spec}\t\t\t\t\t\t{slug}.api.json\t{status}\t{len(raw)}\t\t\t\tERROR DỪNG 403/429 (sau 2 lần thử lại)\t{ts}')
        continue
    if status != 200:
        print(slug, 'HTTP', status, err or '')
        log(f'url={url}\ttitle={spec}\t\t\t\t\t\t{slug}.api.json\t{status}\t{len(raw)}\t\t\t\tERROR\t{ts}')
        continue
    json_path = os.path.join(OUT, slug + '.api.json')
    with open(json_path, 'wb') as f:
        f.write(raw)
    sha = hashlib.sha256(raw).hexdigest()
    try:
        d = json.loads(raw.decode('utf-8'))
        page = d['query']['pages'][0]
        if 'missing' in page or 'invalid' in page or not page.get('revisions'):
            print(slug, status, 'TRANG KHÔNG CÓ / không có revision:', page.get('title'), page.get('invalidreason', ''))
            log(f'url={url}\ttitle={page.get("title", spec)}\t\t\t\t\t\t{slug}.api.json\t{status}\t{len(raw)}\t{sha}\t\t\tMISSING\t{ts}')
            continue
        rev = page['revisions'][0]
        text = rev['slots']['main']['content']
        wiki_path = os.path.join(OUT, slug + '.wiki.txt')
        with open(wiki_path, 'w', encoding='utf-8') as f:
            f.write(text)
        print(slug, status, page['title'], 'revid', rev['revid'], rev['timestamp'], rev['user'], 'chars', len(text))
        log(f'url={url}\ttitle={page["title"]}\tpageid={page["pageid"]}\trevid={rev["revid"]}\trev_timestamp={rev["timestamp"]}\trev_user={rev["user"]}\trev_size={rev.get("size","")}\tfile={slug}.api.json\thttp={status}\tbytes={len(raw)}\tsha256={sha}\twiki={slug}.wiki.txt\twiki_chars={len(text)}\tngay_tai={ts}')
    except Exception as e:
        print(slug, 'PARSE ERROR', e, raw[:300])
        log(f'url={url}\ttitle={spec}\t\t\t\t\t\t{slug}.api.json\thttp={status}\tbytes={len(raw)}\tsha256={sha}\t\t\tPARSE_ERROR {e!r}\tngay_tai={ts}')
