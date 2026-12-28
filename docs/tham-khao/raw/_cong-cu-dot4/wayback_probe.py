#!/usr/bin/env python3
# Dò Wayback Machine (archive.org) cho 1 danh sách url: gọi API availability (http 200) + thử tải snapshot mới nhất
# (https://web.archive.org/web/2/<url>). Mỗi phản hồi lưu thành file json/txt trong <out_dir>, ghi _fetch-log.txt.
# Ngủ 2,5 giây giữa hai lần gọi; HTTP 403/429 → ghi lại và DỪNG (không gọi tiếp archive.org trong lượt này).
# Chạy: python3 -I -B wayback_probe.py <out_dir> <slug> <url> [<slug2> <url2> ...]
import sys, os, re, time, hashlib, subprocess, datetime, urllib.parse

UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'


def curl(url, out_path, accept):
    p = subprocess.run(['curl', '-sS', '-L', '--compressed', '-A', UA, '-H', 'Accept: ' + accept,
                        '-o', out_path, '--max-time', '120',
                        '-w', '%{http_code}\t%{url_effective}\t%{content_type}', url], capture_output=True)
    parts = (p.stdout.decode('utf-8', 'replace').split('\t') + ['', '', ''])[:3]
    code = int(parts[0]) if parts[0].isdigit() else 0
    return code, parts[1], parts[2].split(';')[0], p.stderr.decode('utf-8', 'replace')[:200]


def main():
    out_dir = sys.argv[1]
    args = sys.argv[2:]
    pairs = list(zip(args[0::2], args[1::2]))
    os.makedirs(out_dir, exist_ok=True)
    log_path = os.path.join(out_dir, '_fetch-log.txt')
    if not os.path.exists(log_path):
        with open(log_path, 'w', encoding='utf-8') as f:
            f.write('buoc\turl\tfile\thttp\tbytes\tsha256\tcontent-type\teffective\tngay_tai\tghi_chu\n')
    blocked = False
    for n, (slug, url) in enumerate(pairs):
        if blocked:
            print(f'{slug}: BỎ QUA (archive.org đã trả 403/429 — dừng theo brief)'); continue
        if n:
            time.sleep(2.5)
        ts = datetime.datetime.now().astimezone().strftime('%Y-%m-%d %H:%M %z')

        def log(buoc, u, fn, code, raw, ctype, eff, note):
            sha = hashlib.sha256(raw).hexdigest() if raw else ''
            with open(log_path, 'a', encoding='utf-8') as f:
                f.write(f'{buoc}\t{u}\t{fn}\t{code}\t{len(raw) if raw else ""}\t{sha}\t{ctype}\t{eff}\t{ts}\t{note}\n')

        # bước 1: API availability
        api = 'https://archive.org/wayback/available?url=' + urllib.parse.quote(url, safe='')
        jp = os.path.join(out_dir, slug + '.available.json')
        code, eff, ctype, err = curl(api, jp, 'application/json')
        raw = open(jp, 'rb').read() if os.path.exists(jp) else b''
        body = raw.decode('utf-8', 'replace')[:400].replace('\n', ' ')
        log('available', api, os.path.basename(jp), code, raw, ctype, eff, body if code == 200 else err)
        print(f'{slug} [available] HTTP {code} · {body[:220]}' if code == 200 else f'{slug} [available] HTTP {code} {err}')
        if code in (403, 429):
            blocked = True; break
        snap = None
        if code == 200:
            import json
            try:
                snap = json.loads(raw.decode('utf-8')).get('archived_snapshots', {}).get('closest')
            except Exception:
                snap = None
        # bước 2: nếu có snapshot → tải bản lưu; nếu không → vẫn thử web/2/ (để ghi bằng chứng 404)
        time.sleep(2.5)
        tgt = (snap.get('url') if snap and snap.get('available') else 'https://web.archive.org/web/2/' + url)
        ext = 'png' if re.search(r'\.png(\?|$)', url) else 'jpg' if re.search(r'\.(jpg|jpeg)(\?|$)', url) else 'html'
        fp = os.path.join(out_dir, slug + '.snapshot.' + ext)
        code, eff, ctype, err = curl(tgt, fp, '*/*')
        raw = open(fp, 'rb').read() if os.path.exists(fp) else b''
        note = '' if (snap and snap.get('available')) else 'KHÔNG có snapshot (API archived_snapshots rỗng); web/2/ trả ' + str(code)
        if snap and snap.get('available'):
            note = 'snapshot ' + str(snap.get('timestamp'))
        log('snapshot', tgt, os.path.basename(fp) if code == 200 else '', code, raw if code == 200 else b'', ctype, eff, note)
        print(f'{slug} [snapshot] HTTP {code} · {ctype} · {len(raw)} byte · {note} · effective={eff[:110]}')
        if code in (403, 429):
            blocked = True; break
        if code != 200:
            try: os.remove(fp)
            except OSError: pass


if __name__ == '__main__':
    main()
