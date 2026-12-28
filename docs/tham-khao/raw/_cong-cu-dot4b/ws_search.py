#!/usr/bin/env python3
# ĐỢT 4b — Tìm kiếm toàn văn trên zh.wikisource.org bằng MediaWiki API (action=query&list=search).
# CHỈ dùng để lấy tên trang/mở đầu, KHÔNG dùng làm nguồn.
# Chính sách brief 4b: nghỉ ≥ 6 giây giữa hai lần gọi; gặp 403/429 → chờ 60 giây, thử lại TỐI ĐA 2 lần;
# vẫn 403/429 → GHI LẠI (in ra màn hình + _ws_search-log.txt) và CHUYỂN truy vấn kế tiếp. KHÔNG thử vượt giới hạn.
# Chạy: python3 -I -B ws_search.py [--limit N] [--ns 0] [--sleep 6] "<truy vấn 1>" "<truy vấn 2>" ...
#   "--intitle <từ>" ở đầu truy vấn → chỉ tìm trong tên trang.
import sys, json, time, subprocess, datetime, os, urllib.parse
try:
    sys.stdout.reconfigure(line_buffering=True)
except Exception:
    pass

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_ws_search-log.txt')
args = sys.argv[1:]
limit, ns, SLEEP = 20, None, 6
qs = []
i = 0
while i < len(args):
    a = args[i]
    if a == '--limit':
        limit = int(args[i + 1]); i += 2; continue
    if a == '--ns':
        ns = args[i + 1]; i += 2; continue
    if a == '--sleep':
        SLEEP = int(args[i + 1]); i += 2; continue
    qs.append(a); i += 1

UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
API = 'https://zh.wikisource.org/w/api.php'


def log(s):
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(datetime.datetime.now().astimezone().strftime('%Y-%m-%d %H:%M %z') + '\t' + s + '\n')


def curl(url):
    p = subprocess.run(['curl', '-sS', '-L', '--compressed', '-A', UA, '-H', 'Accept: application/json',
                        '-H', 'Accept-Language: zh-TW,zh;q=0.9', '--max-time', '60',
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
    return (code if code is not None else (0 if p.returncode == 0 else p.returncode)), body, p.stderr.decode('utf-8', 'replace')[:200]


blocked_count = 0
for n, q in enumerate(qs):
    if n:
        time.sleep(SLEEP)
    intitle = q.startswith('--intitle ')
    if q == '--intitle':
        continue
    if intitle:
        q = q[len('--intitle '):]
    params = {'action': 'query', 'list': 'search', 'srsearch': q, 'srlimit': str(limit),
              'srprop': 'snippet|titlesnippet|size|wordcount', 'format': 'json', 'formatversion': '2',
              'srnamespace': ns or '0'}
    if intitle:
        params['srsearch'] = 'intitle:' + q
    url = API + '?' + urllib.parse.urlencode(params)
    code, raw, err = None, None, None
    for attempt in range(3):            # 1 lần đầu + tối đa 2 lần thử lại
        code, raw, err = curl(url)
        if code in (403, 429) and attempt < 2:
            print(f'  HTTP {code} → chờ 60s rồi thử lại ({attempt + 1}/2)', flush=True)
            log(f'RETRY\thttp={code}\tq={q}\tlan_thu={attempt + 1}')
            time.sleep(60)
            continue
        break
    print('=' * 100)
    if code in (403, 429):
        blocked_count += 1
        print(f'TRUY VẤN: {q} | HTTP {code} — GHI LẠI: vẫn 403/429 sau 2 lần thử lại, CHUYỂN MỤC')
        log(f'DUNG-TRUY-VAN\thttp={code}\tq={q}')
        continue
    print('TRUY VẤN:', q, '| HTTP', code)
    log(f'OK\thttp={code}\tq={q}')
    if code != 200:
        print('  LỖI', err); continue
    try:
        d = json.loads(raw.decode('utf-8'))
    except Exception as e:
        print('  PARSE ERROR', e, raw[:200]); continue
    sr = d.get('query', {}).get('search', [])
    print(f'  tổng: {d.get("query", {}).get("searchinfo", {}).get("totalhits", "?")} · hiển thị {len(sr)}')
    for s in sr:
        snip = s.get('snippet', '').replace('<span class="searchmatch">', '【').replace('</span>', '】')
        print(f"  - {s['title']}  (pageid {s['pageid']}, {s.get('wordcount','?')} từ)\n      …{snip}…")
print(f'--- hết; số truy vấn bị dừng do 403/429: {blocked_count}')
