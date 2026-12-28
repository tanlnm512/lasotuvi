#!/usr/bin/env python3
# ĐỢT 9 (R1): bản sao của docs/tham-khao/raw/_cong-cu-dot4b/extract.py với MỘT sửa ở pick_decode (charset khai báo đúng nhưng lẫn
# vài byte hỏng → giải mã bằng chính charset đó với errors='replace' TRƯỚC khi thử bảng khác; tránh rơi sang gb18030 làm hỏng chữ Big5
# của fushantang.com). Phần __main__ ghi thêm một dòng vào ../_fetch-log.txt cho mỗi file .txt. Luôn chạy: python3 -I -B extract.py <html> …
# Trích thân bài từ file .html đã lưu → <slug>.txt (định dạng thư viện raw/tu-vi-giao-trinh).
# Chạy: python3 -I extract.py <html_path> [<html_path> ...]
#   .txt gồm: TIÊU ĐỀ / TÁC GIẢ (meta) / ĐĂNG (meta) / CANONICAL / Nguồn HTML / ==== / thân bài
#   ảnh → [HÌNH ẢNH: url]; bảng dữ liệu → [TABLE] + | ô | ô | + [/TABLE]; bảng trình bày (layout) → văn bản thường.
import sys, os, re, html
from html.parser import HTMLParser

VOID = {'br', 'img', 'input', 'meta', 'link', 'hr', 'area', 'base', 'col', 'embed', 'param', 'source', 'track', 'wbr'}
SKIP = {'script', 'style', 'noscript', 'nav', 'header', 'footer', 'aside', 'form', 'iframe', 'svg', 'button', 'select', 'textarea', 'canvas', 'video', 'audio', 'template', 'map'}
BLOCK = {'p', 'div', 'li', 'ul', 'ol', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'h7', 'blockquote', 'pre', 'dd', 'dt', 'dl', 'article', 'section', 'figure', 'figcaption', 'center', 'address', 'main', 'body', 'html', 'tbody', 'thead', 'tfoot', 'caption'}
CONTENT_HINT = re.compile(r'(entry-content|post-content|article-content|article__content|td-post-content|content-detail|main-content|post__content|post-body|entrybody|articleBody|ndlContent|page-content|single-content|news-content|detail-content|fck_detail|noidung|bao-content|sapo-content|field--name-body|node__content|itemcontent|content_text|post-entry|entry-clearing|blogpost|text-.?content|content.?wrap)', re.I)


class Node:
    __slots__ = ('tag', 'attrs', 'children', 'parent')
    def __init__(self, tag, attrs=None, parent=None):
        self.tag = tag; self.attrs = dict(attrs or []); self.children = []; self.parent = parent
    def text(self):
        out = []
        for c in self.children:
            if isinstance(c, str): out.append(c)
            elif c.tag not in SKIP: out.append(c.text())
        return ''.join(out)
    def iter(self):
        yield self
        for c in self.children:
            if isinstance(c, Node):
                yield from c.iter()
    def classes(self):
        return (self.attrs.get('class') or '') + ' ' + (self.attrs.get('id') or '')


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node('#root')
        self.cur = self.root
        self.stack = [self.root]
        self.title_text = []; self.in_title = False
        self.meta = {}; self.canonical = None; self.html_attrs = {}

    def _open(self, tag, attrs):
        # <p> không đóng trước <p>/<div>/<table>... ; <li> trước <li>; <td> trước <td>/<tr>; <tr> trước <tr>
        t = self.cur.tag
        if tag == 'p' and t == 'p': self._close('p')
        elif tag == 'li' and t == 'li': self._close('li')
        elif tag in ('td', 'th') and t in ('td', 'th'): self._close(t)
        elif tag == 'tr' and t in ('td', 'th'): self._close(t)
        elif tag == 'tr' and t == 'tr': self._close('tr')
        elif tag in ('dd', 'dt') and t in ('dd', 'dt'): self._close(t)
        elif tag in ('option',) and t == 'option': self._close('option')
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag in VOID:
            return None
        self.cur = n; self.stack.append(n)
        return n

    def _close(self, tag):
        if tag in SKIP and not any(s.tag == tag for s in self.stack):
            return
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                self.cur = self.stack[-1]
                return
        # thẻ đóng không có mở: bỏ qua

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'html': self.html_attrs = a
        if tag == 'title':
            self.in_title = True; return
        if tag == 'meta':
            name = (a.get('property') or a.get('name') or a.get('itemprop') or '').lower()
            if name and a.get('content') is not None and name not in self.meta:
                self.meta[name] = a.get('content')
            if a.get('charset'): self.meta['charset'] = a.get('charset')
            return
        if tag == 'link':
            if (a.get('rel') or '').lower() == 'canonical' and a.get('href'):
                self.canonical = a.get('href')
            return
        if tag == 'base' and a.get('href') and 'base' not in self.meta:
            self.meta['base'] = a.get('href')
        if tag in ('font', 'span') and 'content' in a and a.get('name'):
            pass
        self._open(tag, attrs)

    def handle_startendtag(self, tag, attrs):
        if tag == 'meta':
            self.handle_starttag(tag, attrs); return
        if tag in VOID:
            self.handle_starttag(tag, attrs); return
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False; return
        if tag in VOID: return
        self._close(tag)

    def handle_data(self, data):
        if self.in_title:
            self.title_text.append(data); return
        self.cur.children.append(data)

    def handle_entityref(self, name):
        self.handle_data(html.unescape(f'&{name};'))

    def handle_charref(self, name):
        self.handle_data(html.unescape(f'&#{name};'))


def norm(s):
    return re.sub(r'[ \t\r\f\v   - ]+', ' ', s).strip()


class Renderer:
    def __init__(self, base_url=''):
        self.base = base_url
        self.in_pre = False

    def abs(self, src):
        src = src.strip()
        if not src: return src
        if re.match(r'^(https?:)?//', src, re.I) or src.startswith('data:'):
            return src
        try:
            from urllib.parse import urljoin
            return urljoin(self.base, src)
        except Exception:
            return src

    def inline(self, node, out):
        """Gom văn bản inline của node (thẻ block lồng trong inline → ngắt dòng)"""
        for c in node.children:
            if isinstance(c, str):
                out.append(c if self.in_pre else c)
            elif c.tag == 'br':
                out.append('\n')
            elif c.tag == 'img':
                src = c.attrs.get('data-src') or c.attrs.get('data-lazy-src') or c.attrs.get('src') or ''
                out.append(f" [HÌNH ẢNH: {self.abs(src.strip())}] ")   # dot3: KHÔNG cắt ở dấu phẩy (url cdn.shortpixel.ai có dấu phẩy)
            elif c.tag in SKIP:
                continue
            elif c.tag in BLOCK:
                out.append('\n'); self.inline(c, out); out.append('\n')
            elif c.tag == 'table':
                sub = self.table_lines(c)
                out.append('\n' + '\n'.join(sub) + '\n')
            else:
                self.inline(c, out)

    def table_lines(self, tbl):
        rows = []
        for tr in [n for n in tbl.iter() if n.tag == 'tr']:
            # chỉ nhận tr thuộc bảng này (bảng gần nhất là tbl)
            p = tr.parent; near = None
            while p is not None:
                if p.tag == 'table': near = p; break
                p = p.parent
            if near is not tbl: continue
            cells = [c for c in tr.children if isinstance(c, Node) and c.tag in ('td', 'th')]
            if not cells:
                # hàng nằm trong thead/tbody lồng sai
                cells = [c for c in tr.iter() if isinstance(c, Node) and c.tag in ('td', 'th') and c is not tr]
            rows.append(cells)
        rows = [r for r in rows if r]
        if not rows:
            return []
        ncol = max(len(r) for r in rows)
        has_nested = any(isinstance(n, Node) and n.tag == 'table' for r in rows for c in r for n in c.iter())
        has_heading = any(isinstance(n, Node) and n.tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6') for r in rows for c in r for n in c.iter())
        long_cell = any(len(norm(' '.join(self.cell_text(c)))) > 400 for r in rows for c in r)
        is_data = len(rows) >= 2 and ncol >= 2 and not has_nested and not has_heading and not long_cell
        if is_data:
            out = ['[TABLE]']
            for r in rows:
                out.append('| ' + ' | '.join(self.cell_text(c) for c in r) + ' |')
            out.append('[/TABLE]')
            return out
        # bảng trình bày: xuất tuần tự nội dung các ô như văn bản thường
        lines = []
        for r in rows:
            for c in r:
                lines.extend(self.blocks(c))
        return lines

    def cell_text(self, c):
        o = []; self.inline(c, o)
        t = ''.join(o)
        t = re.sub(r'[ \t]*\n[ \t]*', ' ⏎ ', t)
        t = re.sub(r'(\s*⏎\s*)+', ' ⏎ ', t).strip(' ⏎')
        return norm(t)

    def blocks(self, node):
        """Trả về danh sách dòng (văn bản / [HÌNH ẢNH] / bảng) của node"""
        out = []
        buf = []
        def flush():
            if not buf: return
            t = ''.join(buf); buf.clear()
            if self.in_pre:
                t = re.sub(r'\n{3,}', '\n\n', t.strip('\n'))
            else:
                parts = [norm(x) for x in t.split('\n')]
                t = '\n'.join([p for p in parts if p])
            if t: out.append(t)
        for c in node.children:
            if isinstance(c, str):
                buf.append(c)
            elif c.tag in SKIP:
                flush()
            elif c.tag == 'br':
                buf.append('\n')
            elif c.tag == 'img':
                flush()
                src = c.attrs.get('data-src') or c.attrs.get('data-lazy-src') or c.attrs.get('src') or ''
                if not src:
                    src = (c.attrs.get('srcset') or '').split(',')[0].split(' ')[0]   # srcset mới cần cắt
                src = self.abs(src.strip())   # dot3: KHÔNG cắt ở dấu phẩy (url cdn.shortpixel.ai có dấu phẩy)
                alt = norm(c.attrs.get('alt') or '')
                if src:
                    out.append(f'[HÌNH ẢNH: {src}]' + (f' ({alt})' if alt and alt.lower() not in ('image', 'img', 'ảnh', 'hình', 'photo') else ''))
            elif c.tag == 'table':
                flush(); out.extend(self.table_lines(c))
            elif c.tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6'):
                flush(); o = []; self.inline(c, o); t = norm(' '.join(''.join(o).split()))
                if t: out.append(t)
            elif c.tag == 'pre':
                flush(); self.in_pre = True; o = []; self.inline(c, o); buf.extend(o); flush(); self.in_pre = False
            elif c.tag in BLOCK or c.tag == 'tr':
                flush(); out.extend(self.blocks(c))
            elif c.tag == 'li':
                flush(); o = []; self.inline(c, o); t = norm(' '.join(''.join(o).split()))
                if t: out.append('- ' + t)
            else:
                self.inline(c, buf)
        flush()
        return out


def pick_decode(raw, ctype_cs):
    cands = []
    if ctype_cs:
        e = ctype_cs.strip().lower()
        cands.append('gb18030' if e in ('gb2312', 'gbk') else e)
    head = raw[:6000].decode('ascii', errors='ignore')
    m = re.search(r'charset=["\']?([\w\-]+)', head, re.I)
    if m:
        e = m.group(1).lower(); e = 'gb18030' if e in ('gb2312', 'gbk') else e
        cands.append(e)
    try:
        return raw.decode('utf-8'), 'utf-8'
    except UnicodeDecodeError:
        pass
    # Đợt 9: charset khai báo đúng nhưng lẫn vài byte hỏng → dùng chính charset đó với errors='replace' TRƯỚC khi thử
    # bảng khác (trước đây rơi sang gb18030 làm hỏng toàn bộ chữ Big5, ví dụ fushantang.com/4000/03/q1011.html)
    for e in cands:
        try:
            return raw.decode(e, errors='replace'), e + '(replace)'
        except LookupError:
            continue
    for e in ['big5', 'gb18030', 'utf-8']:
        try:
            return raw.decode(e), e
        except LookupError:
            continue
        except UnicodeDecodeError:
            continue
    return raw.decode('utf-8', errors='replace'), 'utf-8(replace)'


def extract(html_path, base_url=''):
    raw = open(html_path, 'rb').read()
    text, enc = pick_decode(raw, None)
    tb = TreeBuilder()
    try:
        tb.feed(text); tb.close()
    except Exception as e:
        sys.stderr.write(f'parse warn {html_path}: {e!r}\n')
    title = norm(' '.join(''.join(tb.title_text).split()))
    meta = tb.meta
    author = meta.get('author') or ''
    published = (meta.get('article:published_time') or meta.get('datepublished') or meta.get('datePublished')
                 or meta.get('publishdate') or meta.get('date') or meta.get('publication_date') or meta.get('dcterms.date')
                 or meta.get('article:modified_time') or '')
    canonical = tb.canonical or meta.get('og:url') or ''
    base = meta.get('base') or canonical or base_url
    r = Renderer(base)
    body = next((n for n in tb.root.iter() if n.tag == 'body'), tb.root)
    cands = [n for n in body.iter() if isinstance(n, Node) and (
        n.tag in ('article', 'main') or CONTENT_HINT.search(n.classes()))]
    root = body
    if cands:
        best = max(cands, key=lambda n: len(n.text()))
        if len(norm(best.text())) >= 0.25 * len(norm(body.text())):
            root = best
    lines = r.blocks(root)
    lines = [l for l in lines if l]
    out = [f'TIÊU ĐỀ: {title}', f'TÁC GIẢ (meta): {author}', f'ĐĂNG (meta): {published}', f'CANONICAL: {canonical}',
           f'Nguồn HTML: {os.path.basename(html_path)}', '=' * 80]
    while lines and (lines[0] == title):
        lines.pop(0)
    out.extend(l if l.endswith('[/TABLE]') or l.startswith('[TABLE]') else l + '' for l in lines)
    txt = '\n'.join(out[:6]) + '\n' + '\n\n'.join(lines) + '\n'   # 6 dòng meta liền nhau (như định dạng cũ), thân bài cách nhau bằng dòng trống
    txt_path = os.path.splitext(html_path)[0] + '.txt'
    with open(txt_path, 'w', encoding='utf-8') as f:
        f.write(txt)
    return dict(title=title, author=author, date=published, enc=enc, lines=len(lines), root=root.tag,
                tables=sum(1 for l in lines if l.startswith('[TABLE]')), imgs=sum(1 for l in lines if '[HÌNH ẢNH' in l), chars=len(txt))


if __name__ == '__main__':
    # Đợt 9: html → .txt rồi ghi một dòng vào ../_fetch-log.txt cho file .txt (url lấy từ dòng log của file .html).
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import _log

    def url_cua(duong_html):
        khoa = '\tfile=' + _log.rel_tk(duong_html) + '\t'
        with open(_log.LOG, encoding='utf-8') as f:
            for l in f:
                if khoa in l:
                    return l.split('\t')[0][len('url='):]
        return None

    for p in sys.argv[1:]:
        try:
            info = extract(p, base_url='')
            txt = os.path.splitext(p)[0] + '.txt'
            u = url_cua(os.path.abspath(p))
            if u:
                _log.ghi_log(u, txt, 200, '\ttego=html')
            print(os.path.basename(p), '→', os.path.basename(txt), info)
        except Exception as e:
            print('ERROR', p, repr(e))
