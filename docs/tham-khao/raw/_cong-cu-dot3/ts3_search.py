#!/usr/bin/env python3
# Tìm kiếm trên zh.wikisource.org bằng MediaWiki API (action=query&list=search) — CHỈ để lấy tên trang/mở đầu, KHÔNG dùng làm nguồn.
# Ngủ 3 giây giữa hai lần gọi; 429/403 → lùi luỹ thừa (30s, 60s, 120s), không hồi thì dừng.
# Chạy: python3 -I -B ts3_search.py [--limit N] [--ns id,id] "<truy vấn 1>" "<truy vấn 2>" ...
#   truy vấn có thể ghi ở đầu "--intitle " để ép chỉ tìm trong tên trang.
import sys, json, time, subprocess, datetime, urllib.parse
try:
    sys.stdout.reconfigure(line_buffering=True)
except Exception:
    pass

args = sys.argv[1:]
limit, ns, SLEEP = 20, None, 4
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
    return code, body, p.stderr.decode('utf-8', 'replace')[:200]


for n, q in enumerate(qs):
    if n:
        time.sleep(SLEEP)
    intitle = q.startswith('--intitle ')
    if q == '--intitle':          # cờ đứng một mình: bỏ qua (truy vấn kế tiếp phải ghi '--intitle <từ>')
        continue
    if intitle:
        q = q[len('--intitle '):]
    # mặc định chỉ tìm trong không gian tên CHÍNH (ns 0) trừ khi ghi --ns; từ must đứng trong ngoặc kép để không bị tách
    params = {'action': 'query', 'list': 'search', 'srsearch': q, 'srlimit': str(limit),
              'srprop': 'snippet|titlesnippet|size|wordcount', 'format': 'json', 'formatversion': '2',
              'srnamespace': ns or '0'}
    if intitle:
        params['srsearch'] = 'intitle:' + q
    url = API + '?' + urllib.parse.urlencode(params)
    for attempt in range(4):
        code, raw, err = curl(url)
        if code in (403, 429) and attempt < 3:
            w = 30 * (2 ** attempt)
            print(f'  HTTP {code} → chờ {w}s', flush=True)
            time.sleep(w)
            continue
        break
    if code in (403, 429):
        print('DỪNG: 403/429 không hồi sau lùi luỹ thừa', err)
        sys.exit(2)
    print('=' * 100)
    print('TRUY VẤN:', q, '| HTTP', code)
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
