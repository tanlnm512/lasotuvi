#!/usr/bin/env python3
# dot4: extract.py với MÃ GIẢI ÉP (dùng khi trang khai charset sai, ví dụ fushantang.com khai gb2312 nhưng byte là Big5).
# Chạy: python3 -I -B extract_as.py <mã_giải> <html_path> [<html_path> ...]
#   → ghi <slug>.<mã>.txt (cùng định dạng 6 dòng meta + thân bài như extract.py); KHÔNG đè file .txt do extract.py tạo.
# Dùng lại toàn bộ bộ phân tích của extract.py (chỉ thay bước giải mã).
import sys, os, re, importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('extract_dot4', os.path.join(HERE, 'extract.py'))
extract_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(extract_mod)


def extract_forced(html_path, enc):
    raw = open(html_path, 'rb').read()
    text = raw.decode(enc, 'replace')
    tb = extract_mod.TreeBuilder()
    try:
        tb.feed(text); tb.close()
    except Exception as e:
        sys.stderr.write(f'parse warn {html_path}: {e!r}\n')
    title = extract_mod.norm(' '.join(''.join(tb.title_text).split()))
    meta = tb.meta
    canonical = tb.canonical or meta.get('og:url') or ''
    base = meta.get('base') or canonical or ''
    r = extract_mod.Renderer(base)
    body = next((n for n in tb.root.iter() if n.tag == 'body'), tb.root)
    lines = [l for l in r.blocks(body) if l]
    out = [f'TIÊU ĐỀ: {title}', f'TÁC GIẢ (meta): {meta.get("author") or ""}',
           f'ĐĂNG (meta): {meta.get("article:published_time") or meta.get("date") or ""}', f'CANONICAL: {canonical}',
           f'Nguồn HTML: {os.path.basename(html_path)} (giải mã ép: {enc})', '=' * 80]
    while lines and lines[0] == title:
        lines.pop(0)
    txt = '\n'.join(out[:6]) + '\n' + '\n\n'.join(lines) + '\n'
    txt_path = os.path.splitext(html_path)[0] + f'.{enc}.txt'
    with open(txt_path, 'w', encoding='utf-8') as f:
        f.write(txt)
    return dict(title=title, enc=enc, lines=len(lines), tables=sum(1 for l in lines if l.startswith('[TABLE]')), chars=len(txt))


if __name__ == '__main__':
    enc = sys.argv[1]
    for p in sys.argv[2:]:
        try:
            print(os.path.basename(p), '→', extract_forced(p, enc))
        except Exception as e:
            print('ERROR', p, repr(e))
