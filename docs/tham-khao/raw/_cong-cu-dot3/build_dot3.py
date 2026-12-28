#!/usr/bin/env python3
# Dựng docs/tham-khao/tu-vi-nguon-dot3.json (đợt 3, 27/12/2026). MỌI `trich` là chuỗi con NGUYÊN VĂN cắt bằng chương trình
# từ file raw (dòng a..b, hoặc từ chuỗi neo đầu → neo cuối); script assert trước khi ghi. Không gõ tay trích dẫn.
# Chạy: python3 -I -B build_dot3.py   (ghi ra <tempdir>/tu-binh-dot3/tu-vi-nguon-dot3.json rồi so với file đã ghi bằng cmp)
import json, os, hashlib, sys, datetime, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import luu_dai_han_rule as R

ROOT = '/Users/tanle/Projects/tu-binh/docs/tham-khao/'
NGAY = '2026-12-27'
BR = R.BR
ST = ['Giáp', 'Ất', 'Bính', 'Đinh', 'Mậu', 'Kỷ', 'Canh', 'Tân', 'Nhâm', 'Quý']
_cache = {}


def text(rel):
    if rel not in _cache:
        _cache[rel] = open(ROOT + rel, encoding='utf-8').read()
    return _cache[rel]


def sha(rel):
    return hashlib.sha256(open(ROOT + rel, 'rb').read()).hexdigest()


def lines_of(rel, trich):
    t = text(rel)
    assert trich in t, f'KHÔNG phải chuỗi con: {rel} :: {trich[:60]!r}'
    return t[:t.index(trich)].count('\n') + 1, t[:t.index(trich) + len(trich) - (1 if trich.endswith('\n') else 0)].count('\n') + 1


def L(rel, a, b):
    """Chuỗi con nguyên văn = các dòng a..b (1-based, kể cả đầu cuối) của file raw."""
    ls = text(rel).split('\n')
    s = '\n'.join(ls[a - 1:b])
    assert s in text(rel), (rel, a, b)
    return s


def CUT(rel, start, end):
    """Chuỗi con nguyên văn từ chuỗi neo `start` đến hết chuỗi neo `end` (lần đầu tìm thấy)."""
    t = text(rel)
    i = t.find(start); assert i >= 0, (rel, start[:50])
    j = t.find(end, i); assert j >= 0, (rel, end[:50])
    s = t[i:j + len(end)]
    assert s in t
    return s


def nguon(loai, ten, url, rel, trich, **kw):
    """trich: MỘT chuỗi con liên tục, hoặc LIST các chuỗi con liên tục → sinh nhiều mục (đoạn i/n)."""
    segs = trich if isinstance(trich, list) else [trich]
    n = len(segs); out = []
    for i, sg in enumerate(segs):
        a, b = lines_of(rel, sg)
        d = {'loai': loai, 'ten': ten + (f' (đoạn {i + 1}/{n})' if n > 1 else ''), 'url': url, 'raw': rel,
             'dong': f'{a}' if a == b else f'{a}–{b}', 'sha256': sha(rel), 'truyCap': NGAY, 'trich': sg}
        d.update(kw); out.append(d)
    return out


def flat(lst):
    out = []
    for x in lst:
        out.extend(x if isinstance(x, list) else [x])
    return out


# ------------------------------------------------------------------ đường dẫn raw
D2 = 'raw/tu-vi-giao-trinh/'
D3 = 'raw/tu-vi-dot3/'
CT = 'raw/tu-vi-co-thu/'
J2 = CT + 'zi-wei-dou-shu-quan-shu-juan-2.wiki.txt'
QS = CT + 'zi-wei-dou-shu.wiki.txt'
URL_J2 = 'https://zh.wikisource.org/wiki/紫微斗數全書/卷二'
URL_QS = 'https://zh.wikisource.org/wiki/紫微斗數'
REV_J2, REV_QS = 1963110, 11135824
REVID_J2, REVID_QS = '2020-09-04T14:06:27Z', '2026-10-19T19:11:52Z'

# ================================================================== 1. LƯU ĐẠI HẠN
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    kq_rule = R.main()
tdkd = {k: {'nguon': v['nguon'], 'goc': v['goc'], 'duongNamAmNu': v['duongNamAmNu'], 'khop': v['khop'],
            ('bang' if 'bang' in v else 'chiTiet'): (v.get('bang') or v.get('chiTiet'))} for k, v in kq_rule.items()}

ldh_nguon = flat([
    nguon('giáo trình Việt', 'Học viện Lý số — "Chương 7: Lưu Đại Hạn" (Dương Lương đăng 19/8/2022, dẫn theo huyenhocvadoisong.com) — quy tắc + thí dụ 1 (văn bản NHIỄU: "…là 26. Vậy … 27 tuổi", ảnh mất)',
          'https://hocvienlyso.org/chuong-7-luu-dai-han.html', D2 + 'hocvienlyso.org/chuong-7-luu-dai-han.txt', L(D2 + 'hocvienlyso.org/chuong-7-luu-dai-han.txt', 142, 148)),
    nguon('giáo trình Việt', 'Cùng trang — thí dụ 2 (văn bản NHIỄU: lặp "trở lại cung xung chiếu là 35, tiến lên một cung là 36")',
          'https://hocvienlyso.org/chuong-7-luu-dai-han.html', D2 + 'hocvienlyso.org/chuong-7-luu-dai-han.txt', L(D2 + 'hocvienlyso.org/chuong-7-luu-dai-han.txt', 152, 156)),
    nguon('trang web', 'Học quán Sơn Chu — bản sao y hệt Chương 7 (đăng 18/06/2026, cùng đoạn nhiễu; ảnh vẫn trỏ sang huyenhocvadoisong.com đã chết)',
          'https://sonchu.vn/nghien-cuu/chuong-7-luu-dai-han', D3 + 'sonchu.vn/chuong-7-luu-dai-han.txt', L(D3 + 'sonchu.vn/chuong-7-luu-dai-han.txt', 20, 34)),
    nguon('trang web', 'Diễn đàn Lý Số Việt Nam, chủ đề "Xin hỏi về cách tính đại hạn và tiểu hạn" (04/11/2012) — bài trích sách "Tử Vi Đẩu Số Tân Biên" (Vân Đằng Thái Thứ Lang): quy tắc, văn bản SẠCH',
          'https://lyso.vn/xem-tu-vi/xin-hoi-ve-cach-tinh-dai-han-va-tieu-han-t38768/', D3 + 'lyso.vn/xin-hoi-ve-cach-tinh-dai-han-va-tieu-han-t38768.txt',
          L(D3 + 'lyso.vn/xin-hoi-ve-cach-tinh-dai-han-va-tieu-han-t38768.txt', 257, 259)),
    nguon('trang web', 'Cùng chủ đề — bài leelollipop 22:34 04/11/2012 chép HAI THÍ DỤ của sách (văn bản sạch: "…là 26, tiến lên 1 cung theo chiều thuận là 27") kèm 2 ảnh loạn đồ (link photobucket, đã tải được — xem mục `anh`)',
          'https://lyso.vn/xem-tu-vi/xin-hoi-ve-cach-tinh-dai-han-va-tieu-han-t38768/', D3 + 'lyso.vn/xin-hoi-ve-cach-tinh-dai-han-va-tieu-han-t38768.txt',
          CUT(D3 + 'lyso.vn/xin-hoi-ve-cach-tinh-dai-han-va-tieu-han-t38768.txt', '......Thí dụ : Dương Nam, Mộc Tam Cục', 'vậy lưu đại hạn năm 38 tại cung dần')),
    nguon('trang web', 'Cùng chủ đề — ví dụ áp dụng của thành viên tungbachtk (âm nam, đại hạn 13–22 tại Huynh Đệ) và leelollipop (dương nam)',
          'https://lyso.vn/xem-tu-vi/xin-hoi-ve-cach-tinh-dai-han-va-tieu-han-t38768/', D3 + 'lyso.vn/xin-hoi-ve-cach-tinh-dai-han-va-tieu-han-t38768.txt',
          [L(D3 + 'lyso.vn/xin-hoi-ve-cach-tinh-dai-han-va-tieu-han-t38768.txt', 82, 82),
           L(D3 + 'lyso.vn/xin-hoi-ve-cach-tinh-dai-han-va-tieu-han-t38768.txt', 199, 200),
           L(D3 + 'lyso.vn/xin-hoi-ve-cach-tinh-dai-han-va-tieu-han-t38768.txt', 380, 380)]),
    nguon('trang web', 'Tử Vi Cổ Học (tuvi.cohoc.net) — "Xét về đại tiểu hạn: những cách tính đại hạn; đại hạn lưu niên là gì và các lưu tinh là gì?" (Anh Việt, theo Tạp chí Khoa Học Huyền Bí) — quy tắc RÕ + 2 thí dụ ghi tên cung',
          'https://tuvi.cohoc.net/xet-ve-dai-tieu-han-nhung-cach-tinh-dai-han-dai-han-luu-nien-la-gi-va-cac-luu-tinh-la-gi-nid-122.html',
          D3 + 'tuvi.cohoc.net/xet-ve-dai-tieu-han.txt', L(D3 + 'tuvi.cohoc.net/xet-ve-dai-tieu-han.txt', 89, 108),
          ghiChu='Site chống bot (bài nid-1248, 253, 546, 59, 5, 1209, 1165, 73, 398, 152 bị chuyển đến 404.html?ref=ip-spam — dừng site, xem _fetch-log.txt).'),
    nguon('trang web', 'Huyền Học Việt Nam — "Các bước luận đoán lá số Tử Vi kinh điển nhất" §8.4 (bản gốc đăng tuvihiendai.vn 09/09/2022) — quy tắc RÕ; bảng thí dụ "Dương Nam / Thủy Nhị Cục 22–31" đã MẤT trong cả hai bản',
          'https://www.huyenhocvietnam.vn/nd/14230/cac-buoc-luan-doan-la-so-tu-vi-kinh-dien-nhat.html', D3 + 'huyenhocvietnam.vn/cac-buoc-luan-doan-la-so-tu-vi-kinh-dien-nhat.txt',
          L(D3 + 'huyenhocvietnam.vn/cac-buoc-luan-doan-la-so-tu-vi-kinh-dien-nhat.txt', 224, 232)),
    nguon('trang web', 'Tử Vi Hiện Đại (bản gốc của bài trên) — cùng đoạn §8.4',
          'https://tuvihiendai.vn/tong-hop-cac-buoc-luan-doan-la-so-tu-vi-kinh-dien-nhat/', D3 + 'tuvihiendai.vn/tong-hop-cac-buoc-luan-doan-la-so-tu-vi-kinh-dien-nhat.txt',
          L(D3 + 'tuvihiendai.vn/tong-hop-cac-buoc-luan-doan-la-so-tu-vi-kinh-dien-nhat.txt', 311, 319)),
    nguon('trang web', 'Học quán Sơn Chu — "Chương 17: Tiểu Vận" (bản sao huyenhocvadoisong.com): "Tiểu Vận Đại Vận được Nam Phái gọi là Lưu Niên Đại Hạn" — quy tắc giống hệt Anh Việt; NHƯNG ví dụ Ất Hợi 1995 của bài LỆCH quy tắc (xem thiDuKiemDuoc.nguonMauThuan)',
          'https://sonchu.vn/nghien-cuu/chuong-17-tieu-van', D3 + 'sonchu.vn/chuong-17-tieu-van.txt',
          [CUT(D3 + 'sonchu.vn/chuong-17-tieu-van.txt', 'III. Tiểu Vận Của Đại Vận', 'Cứ thế mà tính đi.'),
           CUT(D3 + 'sonchu.vn/chuong-17-tieu-van.txt', 'Ví dụ: – Lá Số Tử Vi trên sẽ được tính Lưu Niên Đại Hạn như sau:', '27 tuổi thì lưu niên đại hạn ở cung Mão ( Tử Tức )')],
          ghiChu='Lá số trong bài là ảnh (huyenhocvadoisong.com/wp-content/plugins/2019/10/chuong-17-tieu-van*.png — domain đã chết) nên không biết giới tính/Mệnh; nhưng Ất Hợi là năm Âm → theo chính quy tắc của bài thuộc nhóm "Dương Nữ, Âm Nam". Bản cùng bài trên tuvi.cohoc.net (nid-3770) bị chống bot.'),
    nguon('trang web', 'Diễn đàn Lý Số Việt Nam — "Bàn về lưu đại hạn, có phải là một dạng man thư rõ ràng?" (2022): bài mở nghi vấn (năm thứ 2 và thứ 4 trùng cung) và bài trích Long Đức nói cách dùng/bỏ phép này',
          'https://lyso.vn/xem-tu-vi/ban-ve-luu-dai-han-co-phai-la-mot-dang-man-thu-ro-rang-t121291/', D3 + 'lyso.vn/ban-ve-luu-dai-han-man-thu-t121291.txt',
          [L(D3 + 'lyso.vn/ban-ve-luu-dai-han-man-thu-t121291.txt', 84, 86), CUT(D3 + 'lyso.vn/ban-ve-luu-dai-han-man-thu-t121291.txt', 'Lưu Niên Đại Vận thời trước', 'họ không dùng đến Lưu Niên Đại Vận).')]),
    nguon('giáo trình Việt', 'Học viện Lý số — "Luận tiểu hạn" (Phong Nguyên, dẫn theo hoc-tuvi.blogspot.com) — chỉ nói cách DÙNG lưu đại hạn, không nêu cách an',
          'https://hocvienlyso.org/luan-tieu-han.html', D2 + 'hocvienlyso.org/luan-tieu-han.txt', L(D2 + 'hocvienlyso.org/luan-tieu-han.txt', 117, 119)),
    nguon('giáo trình Việt', 'Học viện Lý số — "Giai đoạn về đại tiểu hạn" (Theo Tạp chí Khoa Học Huyền Bí) — ghi phép lưu đại hạn nằm trong cuốn TVĐSTB (Tân Biên)',
          'https://hocvienlyso.org/giai-doan-ve-dai-tieu-han.html', D2 + 'hocvienlyso.org/giai-doan-ve-dai-tieu-han.txt',
          CUT(D2 + 'hocvienlyso.org/giai-doan-ve-dai-tieu-han.txt', 'Về vấn đề lưu đại hạn, Địa bàn', 'có ghi rõ rồi')),
    {'loai': 'ảnh', 'ten': 'Ảnh loạn đồ thí dụ 1 (Dương nam, Mộc tam cục, 27 tuổi) — ảnh gốc sách chèn trong bài lyso.vn (link i223.photobucket.com/…/1-3.jpg, có watermark Groupsy)',
     'url': 'http://i223.photobucket.com/albums/dd186/kamj_kut3/1-3.jpg', 'raw': D3 + 'photobucket-lyso/kamj-kut3-1-3.webp',
     'sha256': sha(D3 + 'photobucket-lyso/kamj-kut3-1-3.webp'), 'truyCap': NGAY, 'nguonTrich': 'ảnh — đọc bằng mắt, có thể sai',
     'trich': 'Cung gốc của đại hạn từ 23 tuổi đến 32 tuổi · Dương nam / Mộc tam Cục · Mệnh 3 · 13 · 23 · 33 · 43 · 53 · 24 · 25 · 26 · 27 (ảnh 582×251, webp)',
     'moTa': 'Lưới 4×4 (ô giữa 2×2 ghi "Dương nam / Mộc tam Cục"). Cột trái, từ dưới lên: [Mệnh 3] (ô dưới cùng), [13], [23]; hàng trên: [33] [43] [53] (ô thứ 4 bị cắt). Cột phải, từ trên xuống: [25], [24  26] (chung một ô), [27] (ô dưới cùng). Mũi tên: 23 → 24 (mũi tên dài từ nhãn "Mộc tam Cục" sang ô 24); 24 → 25 (lên); 25 → 26 (xuống phải); 26 → 27 (xuống). Chú thích bên trái: "Cung gốc của đại hạn từ 23 tuổi đến 32 tuổi". Ảnh KHÔNG ghi tên chi; đối chiếu với câu "27 tuổi ở cung Hợi" trong văn bản thì ô 27 = Hợi, ô 24/26 = Tuất (xung chiếu), ô 25 = Dậu, ô 23 = Thìn (cung gốc), suy ra Mệnh 3 ở Dần, 13 ở Mão, 33 Tỵ, 43 Ngọ, 53 Mùi.'},
    {'loai': 'ảnh', 'ten': 'Ảnh loạn đồ thí dụ 2 (Âm nam, Kim tứ cục, 38 tuổi) — ảnh gốc sách chèn trong bài lyso.vn (link …/2-3.jpg)',
     'url': 'http://i223.photobucket.com/albums/dd186/kamj_kut3/2-3.jpg', 'raw': D3 + 'photobucket-lyso/kamj-kut3-2-3.webp',
     'sha256': sha(D3 + 'photobucket-lyso/kamj-kut3-2-3.webp'), 'truyCap': NGAY, 'nguonTrich': 'ảnh — đọc bằng mắt, có thể sai',
     'trich': 'Âm nam / Kim tứ Cục · 34 · 35 · 36 · 37 · 38 · Mệnh 4 · 14 · 24 · 44 · 54 · "Cung gốc của đại hạn từ 34 tuổi đến 43 tuổi" (ảnh 576×261, webp)',
     'moTa': 'Lưới 4×4 (ô giữa 2×2 ghi "Âm nam / Kim tứ Cục"). Cột trái, từ trên xuống: [36], [37  35] (chung một ô), [38]. Cột phải, từ trên xuống: ô hàng trên (bị watermark che), [34] (chìm dưới watermark, đọc được "3."), [24], ô dưới cùng [14]. Hàng trên: [ ] [ ] [54] [44]. Hàng dưới: [38] [ ] [Mệnh 4] [14]. Mũi tên: từ nhãn "Kim tứ Cục" → ô 35; 35 → 36 (lên); 36 → 37 (xuống); 37 → 38 (xuống). Vùng tô vàng bên phải: "Cung gốc của đại hạn từ 34 tuổi đến 43 tuổi" (do người đăng thêm). Ảnh KHÔNG ghi tên chi; đối chiếu với câu "38 tuổi ở cung Dần" và Kim tứ cục (Mệnh 4) thì: Mệnh 4 ở Tý, 14 ở Hợi, 24 ở Tuất, 34 ở Dậu (cung gốc, xung chiếu với 35 = Mão), 36 = Thìn, 37 = Mão, 38 = Dần, 44 = Thân, 54 = Mùi.'},
])

ldh_bang_cong_thuc = {
    'kyHieu': 'G = chi cung gốc đại hạn; X = chi cung xung chiếu của G (G + 6, mod 12); s = +1 nếu Dương nam/Âm nữ, s = −1 nếu Âm nam/Dương nữ; k = năm thứ k của đại hạn (k = 1 là năm đầu, tuổi mụ = tuổi bắt đầu + k − 1)',
    'duongNamAmNu (s=+1)': {str(k): BR[(0 + {'1': 0, '2': 6, '3': 5, '4': 6}.get(str(k), 6 + (k - 4))) % 12] for k in range(1, 11)},
    'amNamDuongNu (s=−1)': {str(k): BR[(0 + {'1': 0, '2': 6, '3': 7, '4': 6}.get(str(k), 6 - (k - 4))) % 12] for k in range(1, 11)},
    'ghiChu': 'Hai dòng là vị trí TƯƠNG ĐỐI tính từ G = Tý (Tý = G, Ngọ = X). Dòng trên: k=3 lùi 1 cung (X−1), k=5..9 thuận (X+1..X+5), k=10 về G. Dòng dưới: k=3 tiến 1 cung (X+1), k=5..9 nghịch (X−1..X−5), k=10 về G.'
}

luuDaiHan = {
    'trangThai': 'có quy tắc rõ + thí dụ kiểm được',
    'han': None,
    'hanGhiChu': 'Các nguồn Việt (Chương 7, Anh Việt, Huyền Học Việt Nam, diễn đàn Lý Số) đều không ghi tên chữ Hán của phép này; dùng các từ "lưu đại hạn", "lưu niên đại hạn", "đại hạn lưu niên", "lưu đại vận". Từ khóa gợi ý của brief (大限行年 / 流年大限 / 大限流年 / 小限行年 / 行年宫位) chưa tìm thấy trong cổ thư Wikisource đã lưu (grep 行年 chỉ gặp "依此判断其人行年灾患应如神", unrelated) và chưa thấy ở nguồn tiếng Trung nào.',
    'trich': L(D3 + 'lyso.vn/xin-hoi-ve-cach-tinh-dai-han-va-tieu-han-t38768.txt', 257, 259),
    'nguon': ldh_nguon,
    'ungVien': [{'ten': 'Quy tắc "dích dắc" từ cung xung chiếu — ứng viên DUY NHẤT (5 nguồn văn bản độc lập đồng nhất về quy tắc; chỉ ví dụ của sonchu Chương 17 lệch)',
                 'nguonNoi': ['Chương 7 hocvienlyso.org (+ bản sao sonchu.vn) — dẫn theo huyenhocvadoisong.com', 'lyso.vn t38768 (trích sách Tử Vi Đẩu Số Tân Biên — Vân Đằng Thái Thứ Lang)', 'tuvi.cohoc.net "Xét về đại tiểu hạn" (Anh Việt, Khoa Học Huyền Bí)', 'sonchu.vn Chương 17: Tiểu Vận (quy tắc khớp; ví dụ lệch)', 'Huyền Học Việt Nam / Tử Vi Hiện Đại "Các bước luận đoán lá số Tử Vi kinh điển nhất" §8.4'],
                 'pseudoCode': 'Xem mục pseudoCode; bản mã: raw/_cong-cu-dot3/luu_dai_han_rule.py',
                 'kiem': '29/29 giá trị của 6 thí dụ (E1–E6) khớp; 1 thí dụ (Huyền Học Việt Nam, 22–31 tuổi Dương Nam Thủy Nhị Cục) KHÔNG kiểm được vì bảng đã mất; 1 thí dụ (E7, sonchu Chương 17) lệch 2/5 — nguồn mâu thuẫn'}],
    'pseudoCode': ('function viTriLuuDaiHan(G, k, duongNam_amNu):            # G = chi cung gốc đại hạn; k = 1..10\n'
                   '  X = (G + 6) mod 12                                     # cung xung chiếu của cung gốc\n'
                   '  s = duongNam_amNu ? +1 : -1                             # +1: tiếp tục THUẬN; −1: tiếp tục NGHỊCH\n'
                   '  if k == 1: return G                                      # năm đầu = cung gốc\n'
                   '  if k == 2: return X                                      # năm 2 = cung xung chiếu\n'
                   '  if k == 3: return (X - s) mod 12                         # năm 3: Dương nam/Âm nữ LÙI 1 cung; Âm nam/Dương nữ TIẾN 1 cung\n'
                   '  if k == 4: return X                                      # năm 4 = trở lại cung xung chiếu\n'
                   '  return (X + s * (k - 4)) mod 12                          # năm 5..10: cứ 1 năm đi 1 cung theo chiều thuận (s=+1) / nghịch (s=−1); k=10 → X±6 = G\n'
                   '# Bản mã chạy được (đúng công thức trên): docs/tham-khao/raw/_cong-cu-dot3/luu_dai_han_rule.py'),
    'bang': {'congThuc': ldh_bang_cong_thuc, 'thiDuTinhTheoQuyTac': {k: v['bang'] for k, v in kq_rule.items() if 'bang' in v}},
    'thiDuKiemDuoc': {
        'tong': '29/29 giá trị trong 6 thí dụ nhất quán (E1–E6) khớp pseudoCode; thêm 1 thí dụ E7 (sonchu Chương 17) LỆCH 2/5 — xem nguonMauThuan (chạy luu_dai_han_rule.py)',
        'chiTiet': tdkd,
        'nguonMauThuan': ['E7 — sonchu.vn Chương 17: người sinh 1995 (Ất Hợi), đại vận 23–32 tại Thân; bài ghi 23 Thân, 24 Dần, 25 Sửu, 26 Dần, 27 Mão. pseudoCode cho nhóm Âm nam/Dương nữ (Ất = can âm) cho 25 = Mão (X+1) và 27 = Sửu (X−1): lệch 2/5. Bài này còn ghi năm "2019" cho cả 24 và 25 tuổi, và gọi cung Dần lúc là "Tài Bạch" lúc là "Tật Ách"; ảnh lá số đã mất. Ghi là nguồn mâu thuẫn — KHÔNG chọn thay; 5 nguồn còn lại (sách Tân Biên + ảnh, Anh Việt, Chương 7, Huyền Học Việt Nam, diễn đàn) đồng nhất với pseudoCode.'],
        'thiDuKiemDuoc': [
            'E1 — Dương nam, Mộc tam cục, đại hạn 23–32, 27 tuổi → Hợi (Chương 7 hocvienlyso + bản sạch lyso t38768). Chỉ kiểm được nhờ ảnh sách 1-3 (Mệnh ở Dần ⇒ gốc 23 ở Thìn): k=5 → X+1 = Hợi. KHÔNG kiểm được từ văn bản Chương 7 đơn thuần (số "26" lặp thay cho 27; không cho biết cung gốc).',
            'E2 — Âm nam, Kim tứ cục, đại hạn 34–43, 38 tuổi → Dần (các nguồn trên). Nhờ ảnh 2-3 (Mệnh 4 ở Tý ⇒ gốc 34 ở Dậu): k=5 → X−1 = Dần.',
            'E3 — lyso t38768 (tungbachtk, âm nam, 13–22 tại Huynh Đệ): 14 Nô, 15 Thiên Di, 16 Nô, 17 Quan, 18 Điền, 19 Phúc, 20 Phụ Mẫu, 21 Mệnh, 22 Huynh Đệ → 9/9.',
            'E4 — lyso t38768 (dương nam, 13–22 tại Huynh Đệ): 14 Nô, 15 Quan, 16 Nô, 17 Thiên Di, 18 Tật Ách, 19 Tài Bạch → 6/6.',
            'E5 — tuvi.cohoc.net (Anh Việt): Kỷ Mùi, Thủy nhị cục, âm nam, 52–61 tại Thân: 52 Thân, 53 Dần, 54 Mão, 55 Dần, 56 Sửu, 57 Tý → 6/6.',
            'E6 — tuvi.cohoc.net (Anh Việt): Canh Dần, dương nam, Thủy nhị cục, 22–31 tại Tuất: 22 Tuất, 23 Thìn, 24 Mão, 25 Thìn, 26 Tỵ, 27 Ngọ → 6/6.'
        ],
        'khongKiemDuoc': [
            'Huyền Học Việt Nam / Tử Vi Hiện Đại §8.4: "bảng thí dụ cách tính lưu đại vận của 10 năm đại vận từ 22 đến 31 tuổi của tuổi Dương Nam / Thủy Nhị Cục bên trái dưới đây" — bảng không còn trong cả hai bản (không có bảng nào trong HTML) → không kiểm được.',
            'Chương 7 (hocvienlyso/sonchu) nếu không có ảnh: 2 thí dụ chỉ cho kết quả cuối (Hợi, Dần) mà không cho cung gốc, nên chỉ kiểm được chiều (năm 5 = xung chiếu ± 1) chứ không kiểm được cung.',
            'Bản Chương 7 trên tuvi.cohoc.net (chuong-7-luu-dai-han-nid-4247.html) và "Chương 17: Tiểu Vận" (nid-3770): site chống bot, không tải được.'
        ]
    },
    'ghiChu': ('(1) Văn bản Chương 7 bị nhiễu ở đúng chỗ số tuổi: thí dụ 1 viết "trở lại cung xung chiếu là 26, tiến lên một cung theo chiều thuận là 26. Vậy lưu đại hạn năm 27 tuổi ở cung Hợi" — bản chép trên lyso.vn (2012) là "…là 26, tiến lên 1 cung theo chiều thuận là 27"; thí dụ 2 có thêm câu lặp "trở lại cung xung chiếu là 35, tiến lên một cung là 36" — bản lyso.vn là "chuyển sang cung xung chiếu là 35, tiến lên 1 cung là 36, trở lại cung xung chiếu là 37, lùi xuống 1 cung theo chiều nghịch là 38". Trang gốc huyenhocvadoisong.com: DNS không còn phân giải (curl: Could not resolve host), cdn.shortpixel.ai chuyển ngược về trang gốc; Wayback: API availability trả archived_snapshots rỗng cho 8-1-1024x429.png, còn web.archive.org trả 429 rồi timeout suốt phiên (xem raw/tu-vi-dot3/_wayback/_fetch-log.txt và raw/tu-vi-dot3/huyenhocvadoisong.com/_fetch-log.txt). Ảnh sách gốc lấy được qua link photobucket trong bài lyso.vn (2 ảnh webp 26 KB, có watermark). '
               '(2) Bốn nguồn văn bản độc lập (sách Tân Biên qua lyso; Anh Việt/cohoc; Huyền Học Việt Nam; Chương 7) cùng một phép. (3) Phép này là truyền thống Việt (Vân Đằng Thái Thứ Lang); theo bài trích Long Đức trên lyso, Tử Vi Đài Loan/Hương Kông "gần như bên đấy họ không dùng đến Lưu Niên Đại Vận"; có người nghi vấn vì năm 2 và năm 4 trùng một cung. (4) iztro 2.7.1 không có phép lưu đại hạn (iztro chỉ có đại hạn, lưu niên = cung Thái Tuế, tiểu hạn, lưu tháng bằng 斗君). (5) Chưa tìm thấy nguồn tiếng Trung cho phép này (WebSearch 行年/大限行年/流年大限: chỉ ra đại hạn thuận/nghịch thông thường). ' '(6) Nguồn mâu thuẫn duy nhất: ví dụ trong sonchu.vn Chương 17 (Ất Hợi 1995: 25 = Sửu, 27 = Mão) đi theo chiều của nhóm Dương nam/Âm nữ dù Ất là can âm; bài cũng ghi "Phái Nhất Diệp Tri Thu bên Trung Quốc cũng rất coi trọng cung này" (chưa kiểm chứng được phía Trung Quốc).')
}

# ================================================================== 4. LƯU TINH TRUYỀN THỐNG VIỆT
# quy tắc (theo Chương 39) + kiểm bằng thí dụ
def khoc(idxY): return BR[(6 - idxY) % 12]
def hu(idxY): return BR[(6 + idxY) % 12]
def tangMon(idxY): return BR[(idxY + 2) % 12]
def bachHo(idxY): return BR[(idxY + 2 + 6) % 12]

td_luu = []
def kq(ten, tinh, nguon_):
    ok = tinh == nguon_; td_luu.append({'thiDu': ten, 'quyTac': tinh, 'nguon': nguon_, 'khop': ok}); return ok
# Chương 39: năm Mùi → Tang Môn Dậu, Bạch Hổ Mão, Khốc Hợi, Hư Sửu
i = BR.index('Mùi'); [kq('Chương 39: năm Mùi → ' + n, f(i), v) for n, f, v in [('Lưu Tang Môn', tangMon, 'Dậu'), ('Lưu Bạch Hổ', bachHo, 'Mão'), ('Lưu Thiên Khốc', khoc, 'Hợi'), ('Lưu Thiên Hư', hu, 'Sửu')]]
# lasotuvi: 2024 (Thìn) → Tang Môn Ngọ, Bạch Hổ Tý ; năm Mão → Khốc Mão, Hư Dậu
i = BR.index('Thìn'); [kq('lasotuvi: năm Thìn → ' + n, f(i), v) for n, f, v in [('Lưu Tang Môn', tangMon, 'Ngọ'), ('Lưu Bạch Hổ', bachHo, 'Tý')]]
i = BR.index('Mão'); [kq('lasotuvi: năm Mão → ' + n, f(i), v) for n, f, v in [('Lưu Thiên Khốc', khoc, 'Mão'), ('Lưu Thiên Hư', hu, 'Dậu')]]
# lyso t111147: Canh Tý → Tang Môn Dần, Bạch Hổ Thân, Khốc Ngọ
i = BR.index('Tý'); [kq('lyso t111147: năm Canh Tý → ' + n, f(i), v) for n, f, v in [('Lưu Tang Môn', tangMon, 'Dần'), ('Lưu Bạch Hổ', bachHo, 'Thân'), ('Lưu Thiên Khốc', khoc, 'Ngọ')]]
# lyso t5812 (crystal_orb): Canh Dần → Lưu Tang Ở Thìn, Lưu Hổ ở Tuất
i = BR.index('Dần'); [kq('lyso t5812 (crystal_orb): năm Canh Dần → ' + n, f(i), v) for n, f, v in [('Lưu Tang Môn', tangMon, 'Thìn'), ('Lưu Bạch Hổ', bachHo, 'Tuất')]]
# cổ thư 卷二 安丧门白虎…四飞星诀: 太岁前二位丧门 → Thái Tuế + 2 ; 丧门对照安白虎 → +2+6 = +8 (so với Thái Tuế)
cothu_ok = all(tangMon(i) == BR[(i + 2) % 12] and bachHo(i) == BR[(i + 8) % 12] for i in range(12))
# Triệt theo can (cổ thư 安截路空亡诀) và Tuần theo tuần (cổ thư 安旬中空亡诀)
TRIET_CO_THU = {'Giáp': 'Thân Dậu', 'Kỷ': 'Thân Dậu', 'Ất': 'Ngọ Mùi', 'Canh': 'Ngọ Mùi', 'Bính': 'Thìn Tỵ', 'Tân': 'Thìn Tỵ', 'Đinh': 'Dần Mão', 'Nhâm': 'Dần Mão', 'Mậu': 'Tý Sửu', 'Quý': 'Tý Sửu'}
TUAN_CO_THU = {'Giáp Tý': 'Tuất Hợi', 'Giáp Tuất': 'Thân Dậu', 'Giáp Thân': 'Ngọ Mùi', 'Giáp Ngọ': 'Thìn Tỵ', 'Giáp Thìn': 'Dần Mão', 'Giáp Dần': 'Tý Sửu'}
# thangpham (bảng chữ) so với cổ thư
tp_triet_line = L(D3 + 'thangpham.free.fr/an-la-so-tu-vi.txt', 822, 822)
tp_cells = [c.strip() for c in tp_triet_line.strip('|').split('|')][2:]
tp_triet = dict(zip(ST, [c.replace('-', ' ') for c in tp_cells]))
triet_khop = {c: tp_triet[c] == TRIET_CO_THU[c] for c in ST}
# kiểm thí dụ Triệt/Tuần lưu: Phong Nguyên "năm Giáp Dần thì Tuần ở Tý Sửu và Triệt ở Thân Dậu"; lyso t5812 "năm CANH DẦN thì tuần triệt đồng cung ở ngọ mùi"
kq('Phong Nguyên: năm Giáp Dần → Lưu Triệt', TRIET_CO_THU['Giáp'], 'Thân Dậu')
kq('Phong Nguyên: năm Giáp Dần → Lưu Tuần', TUAN_CO_THU['Giáp Dần'], 'Tý Sửu')
kq('lyso t5812 (haitvhn): năm Canh Dần → Lưu Triệt', TRIET_CO_THU['Canh'], 'Ngọ Mùi')
kq('lyso t5812 (haitvhn): năm Canh Dần → Lưu Tuần', TUAN_CO_THU['Giáp Thân'], 'Ngọ Mùi')
kq('lyso t5812 (crystal_orb): năm Canh Dần → Lưu Triệt', TRIET_CO_THU['Canh'], 'Ngọ Mùi')
kq('lyso t5812 (crystal_orb): năm Canh Dần → Lưu Tuần (bài ghi "Thân-Dậu")', TUAN_CO_THU['Giáp Thân'], 'Thân Dậu')

bang_luu_tinh = {
    'Lưu Thái Tuế / Lưu Tang Môn / Lưu Bạch Hổ / Lưu Thiên Khốc / Lưu Thiên Hư theo CHI NĂM XEM HẠN': {
        BR[i]: {'Lưu Thái Tuế': BR[i], 'Lưu Tang Môn': tangMon(i), 'Lưu Bạch Hổ': bachHo(i), 'Lưu Thiên Khốc': khoc(i), 'Lưu Thiên Hư': hu(i)} for i in range(12)},
    'Lưu Triệt theo CAN NĂM XEM HẠN (bảng cổ thư 安截路空亡诀 论本生年 — "甲己申酉宫，乙庚午未宫，丙辛辰巳宫，丁壬寅卯宫，戊癸子丑宫")': TRIET_CO_THU,
    'Lưu Tuần theo TUẦN (can-chi) NĂM XEM HẠN (bảng cổ thư 安旬中空亡诀 论本生年)': TUAN_CO_THU,
    'nguonBang': 'Các dòng tính bằng công thức Chương 39 (pseudoCode ở trên), KHÔNG phải bảng in sẵn trong nguồn; đã kiểm bằng mọi thí dụ có trong nguồn (xem thiDuKiemDuoc). Dòng Triệt/Tuần là CHÉP bảng cổ thư (nguyên mệnh), áp dụng cho năm xem theo nguyên tắc "sao lưu động cũng có tính chất và cách an như sao cố định" (lasotuvi, An Các Bộ Lưu Phi Tinh).'
}

ltv_nguon = flat([
    nguon('giáo trình Việt', 'Học viện Lý số — "Chương 39: Nhận Định Ảnh Hưởng Của Những Sao Lưu Động" (dẫn theo huyenhocvadoisong.com) — nguồn gốc đợt 2: (1) Thái Tuế/Tang Môn/Bạch Hổ + thí dụ, (2) Thiên Khốc/Thiên Hư + thí dụ',
          'https://hocvienlyso.org/chuong-39-nhan-dinh-anh-huong-cua-nhung-sao-luu-dong.html', D2 + 'hocvienlyso.org/chuong-39-nhan-dinh-anh-huong-cua-nhung-sao-luu-dong.txt',
          L(D2 + 'hocvienlyso.org/chuong-39-nhan-dinh-anh-huong-cua-nhung-sao-luu-dong.txt', 15, 39)),
    nguon('trang web', 'lasotuvi.com.vn — "Ý nghĩa các sao lưu niên khi giải đoán tiểu hạn năm" (25/02/2025) — nguồn thứ HAI, văn bản rõ, có thí dụ năm 2024 (Thìn) và năm Mão',
          'https://lasotuvi.com.vn/y-nghia-cac-sao-luu-nien-khi-giai-doan-tieu-han-nam.html', D3 + 'lasotuvi.com.vn/y-nghia-cac-sao-luu-nien-khi-giai-doan-tieu-han-nam.txt',
          [L(D3 + 'lasotuvi.com.vn/y-nghia-cac-sao-luu-nien-khi-giai-doan-tieu-han-nam.txt', 17, 17), L(D3 + 'lasotuvi.com.vn/y-nghia-cac-sao-luu-nien-khi-giai-doan-tieu-han-nam.txt', 61, 67), L(D3 + 'lasotuvi.com.vn/y-nghia-cac-sao-luu-nien-khi-giai-doan-tieu-han-nam.txt', 75, 83)]),
    nguon('trang web', 'Diễn đàn Lý Số Việt Nam — "Đang tự nghiên cứu tử vi cần người giảng giải giúp" (2020), bài của Ngày xanh: thí dụ năm Canh Tý (lưu Tang Môn Dần, Bạch Hổ Thân, Thiên Khốc Ngọ)',
          'https://lyso.vn/xem-tu-vi/dang-tu-nghien-cuu-tu-vi-can-nguoi-giang-giai-giup-t111147/', D3 + 'lyso.vn/dang-tu-nghien-cuu-tu-vi-can-nguoi-giang-giai-giup-t111147.txt',
          CUT(D3 + 'lyso.vn/dang-tu-nghien-cuu-tu-vi-can-nguoi-giang-giai-giup-t111147.txt', '1. Tiểu hạn năm nào thì an sao Lưu Thái Tuế', 'quy luật thật giản đơn)')),
    nguon('cổ thư Wikisource', '《紫微斗數全書》卷二 — 安丧门白虎吊客官府四飞星诀 (nói về 流年太岁: 丧门 = Thái Tuế + 2, 白虎 = xung chiếu 丧门)',
          URL_J2, J2, L(J2, 139, 143), revid=REV_J2, revTimestamp=REVID_J2),
    nguon('cổ thư Wikisource', '《紫微斗數全書》卷二 — 安天哭天虚星诀 论本生年支 (天哭 từ Ngọ kể Tý đi NGHỊCH, 天虚 đi THUẬN)',
          URL_J2, J2, L(J2, 114, 116), revid=REV_J2, revTimestamp=REVID_J2),
    nguon('cổ thư Wikisource', '《紫微斗數全書》卷二 — 安截路空亡诀 论本生年 / 安旬中空亡诀 论本生年 (bảng Triệt theo CAN, Tuần theo TUẦN — nguyên mệnh)',
          URL_J2, J2, L(J2, 164, 172), revid=REV_J2, revTimestamp=REVID_J2),
    nguon('cổ thư Wikisource', '《紫微斗數》(bản 全集) — 順排流年例 (九白虎 = vị trí thứ 9 kể từ 太歲) và 起天哭例 (DỊ BIỆT: 天哭 an theo lục hợp với chi năm sinh)',
          URL_QS, QS, [L(QS, 203, 205), L(QS, 241, 243)], revid=REV_QS, revTimestamp=REVID_QS,
          ghiChu='全集 順排流年例: 喪門 thứ 3, 白虎 thứ 9 kể từ 太歲 → cùng khoảng cách với 卷二 (太歲+2, 太歲+8). 全集 起天哭例 là phép KHÁC (Tý năm → Khốc at Sửu) — ghi để biết nguồn mâu thuẫn, không chọn thay.'),
    nguon('giáo trình Việt', 'Học viện Lý số — "Cách xem ĐẠI HẠN, TIỂU HẠN trong Tử Vi" (Phong Nguyên) — Lưu Tuần, Lưu Triệt: "cách an … cũng như cách thông thường", thí dụ năm Giáp Dần',
          'https://hocvienlyso.org/cach-xem-dai-han-tieu-han-trong-tu-vi.html', D2 + 'hocvienlyso.org/cach-xem-dai-han-tieu-han-trong-tu-vi.txt',
          CUT(D2 + 'hocvienlyso.org/cach-xem-dai-han-tieu-han-trong-tu-vi.txt', 'Sau hết, ngoài các phi tinh kể trên, ta còn cần chú trọng đến Lưu Tuần, Triệt', 'đã án ngữ làm mất gần hết cách tốt đẹp đó đi.')),
    nguon('trang web', 'Học viện Lý số — "An Các Bộ Lưu Phi Tinh" (dẫn theo blog Trần Nhật Thành) — nguyên tắc chung + phân loại: Khốc/Hư an theo CHI, Triệt an theo CAN, Tuần an theo CAN CHI (nạp âm)',
          'https://hocvienlyso.org/an-cac-bo-luu-phi-tinh.html', D3 + 'hocvienlyso.org/an-cac-bo-luu-phi-tinh.txt',
          [L(D3 + 'hocvienlyso.org/an-cac-bo-luu-phi-tinh.txt', 11, 21), CUT(D3 + 'hocvienlyso.org/an-cac-bo-luu-phi-tinh.txt', 'Sao Lưu chỉ có giá trị tạm thời', 'không thể bỏ qua như Lưu Triệt, Lưu Song Hao.')],
          ghiChu='Bản sao y hệt: hocvienlyso.org/nguyen-tac-an-sau-luu.html (raw/tu-vi-dot3/hocvienlyso.org/nguyen-tac-an-sau-luu.txt).'),
    nguon('trang web', 'Diễn đàn Lý Số Việt Nam — "Xin các bác chỉ giúp em về sao lưu tuần -triệt!" (2010): 2 cách trả lời cho Lưu Tuần (Canh Dần → "đồng cung ở ngọ mùi" vs "Thân-Dậu"), Lưu Triệt → Ngọ-Mùi; danh sách sao lưu năm Canh Dần của crystal_orb',
          'https://lyso.vn/xem-tu-vi/xin-cac-bac-chi-giup-em-ve-sao-luu-tuan-triet-t5812/', D3 + 'lyso.vn/xin-cac-bac-chi-giup-em-ve-sao-luu-tuan-triet-t5812.txt',
          [CUT(D3 + 'lyso.vn/xin-cac-bac-chi-giup-em-ve-sao-luu-tuan-triet-t5812.txt', 'lưu tuần triệt có người dùng người không', 'đồng cung ở ngọ mùi'),
           CUT(D3 + 'lyso.vn/xin-cac-bac-chi-giup-em-ve-sao-luu-tuan-triet-t5812.txt', 'Một số ng lưu tuần triệt theo Can của năm muốn xem', 'không còn bị tuần triệt nữa'),
           CUT(D3 + 'lyso.vn/xin-cac-bac-chi-giup-em-ve-sao-luu-tuan-triet-t5812.txt', 'ví dụ: năm 2010, tất cả các sao lưu sau đây', 'Lưu Triệt ở Ngọ - Mùi'),
           CUT(D3 + 'lyso.vn/xin-cac-bac-chi-giup-em-ve-sao-luu-tuan-triet-t5812.txt', 'Chỉ có những sao an theo hàng can và chi của năm', 'gặp phải được kể là xấu.')]),
    nguon('trang web', 'Diễn đàn Lý Số Việt Nam — "Lại bàn về Tuần Triệt!" (trang 2): nhắc "kể từ năm 1974-1983 sao lưu Tuần đến đóng tại Thân" (lưu Tuần theo chục năm — cách nói khác, không kèm quy tắc)',
          'https://lyso.vn/tu-vi/lai-ban-ve-tuan-triet-t10712/page10.html', D3 + 'lyso.vn/lai-ban-ve-tuan-triet-t10712-trang-10.txt',
          CUT(D3 + 'lyso.vn/lai-ban-ve-tuan-triet-t10712-trang-10.txt', 'Ví dụ kể từ năm 1974-1983 sao lưu Tuần', 'bộ LIÊM TƯỚNG.')),
    nguon('trang web', 'thangpham.free.fr — "Cách an lá số Tử Vi" (2006): bảng "An Sao Theo Thiên Can Tuổi" có dòng Triệt Không theo CAN (Thân-Dậu cho Giáp/Kỷ …) — bảng CHỮ đối chiếu được với cổ thư (10/10 can)',
          'http://thangpham.free.fr/Html/TuVi/AnLaSoTuVi.htm', D3 + 'thangpham.free.fr/an-la-so-tu-vi.txt',
          [L(D3 + 'thangpham.free.fr/an-la-so-tu-vi.txt', 792, 792), tp_triet_line, L(D3 + 'thangpham.free.fr/an-la-so-tu-vi.txt', 911, 928)]),
    nguon('trang web', 'Tử Vi Hiện Đại — "Ý nghĩa của các bộ sao lưu khi luận giải Tử vi đẩu số" (2023): Lưu Bạch Hổ "luôn xung chiếu với Lưu Tang Môn"',
          'https://tuvihiendai.vn/cac-bo-sao-luu-khi-luan-giai-tu-vi-dau-so/', D3 + 'tuvihiendai.vn/cac-bo-sao-luu-khi-luan-giai-tu-vi-dau-so.txt',
          CUT(D3 + 'tuvihiendai.vn/cac-bo-sao-luu-khi-luan-giai-tu-vi-dau-so.txt', 'Lưu Bạch Hổ : luôn xung chiếu với Lưu Tang Môn', 'tang tóc.')),
])

luuTinhViet = {
    'trangThai': 'có nguồn thứ hai — khớp cho Lưu Bạch Hổ, Lưu Thiên Khốc, Lưu Thiên Hư; Lưu Tuần/Lưu Triệt: có nguồn nguyên tắc + thí dụ rời (Tuần: 1 bài đăng lệch)',
    'han': {'Lưu Bạch Hổ': '白虎 (cổ thư 卷二: 安丧门白虎吊客官府四飞星诀 — "流年太岁前二位是丧门…丧门对照安白虎")', 'Lưu Thiên Khốc': '天哭 (卷二: 安天哭天虚星诀)', 'Lưu Thiên Hư': '天虚 (cùng诀)',
            'Lưu Tuần': '旬中空亡 / 旬空 (卷二: 安旬中空亡诀 论本生年)', 'Lưu Triệt': '截路空亡 (卷二: 安截路空亡诀 论本生年)',
            'ghiChu': 'Cổ thư chỉ có phép cho NGUYÊN MỆNH (论本生年 / 论本生年支), không có chữ 流 trước tên các sao này; tiền tố "Lưu" là cách gọi của giáo trình Việt. Từ khóa 流曜/流空/流截/流年天空 không gặp trong 2 wikitext đã lưu.'},
    'trich': L(D2 + 'hocvienlyso.org/chuong-39-nhan-dinh-anh-huong-cua-nhung-sao-luu-dong.txt', 19, 21),
    'nguon': ltv_nguon,
    'pseudoCode': ('# Y = chi của NĂM XEM HẠN (idx: Tý=0 … Hợi=11)\n'
                   'Lưu Thái Tuế   = Y\n'
                   'Lưu Tang Môn   = (Y + 2) mod 12                # "sau đó hai cung theo chiều thuận"\n'
                   'Lưu Bạch Hổ    = (Y + 2 + 6) mod 12 = (Y + 8) mod 12   # xung chiếu của Lưu Tang Môn  (cổ thư: 丧门对照安白虎)\n'
                   'Lưu Thiên Khốc = (6 - Y) mod 12                 # từ Ngọ (6) kể là năm Tý, đếm NGHỊCH Y cung  (cổ thư: 哭逆)\n'
                   'Lưu Thiên Hư   = (6 + Y) mod 12                 # từ Ngọ kể là năm Tý, đếm THUẬN Y cung    (cổ thư: 虚顺)\n'
                   'Lưu Triệt      = bảng 截路空亡 theo CAN của năm xem (Giáp/Kỷ Thân-Dậu; Ất/Canh Ngọ-Mùi; Bính/Tân Thìn-Tỵ; Đinh/Nhâm Dần-Mão; Mậu/Quý Tý-Sửu)\n'
                   'Lưu Tuần       = bảng 旬中空亡 theo TUẦN (can-chi) của năm xem (Giáp Tý→Tuất-Hợi; Giáp Tuất→Thân-Dậu; Giáp Thân→Ngọ-Mùi; Giáp Ngọ→Thìn-Tỵ; Giáp Thìn→Dần-Mão; Giáp Dần→Tý-Sửu)\n'
                   '# (hai dòng cuối theo nguyên tắc "an như sao cố định" của An Các Bộ Lưu Phi Tinh + thí dụ Phong Nguyên "năm Giáp Dần thì Tuần ở Tý Sửu và Triệt ở Thân Dậu")'),
    'bang': bang_luu_tinh,
    'thiDuKiemDuoc': {'tong': f"{sum(1 for x in td_luu if x['khop'])}/{len(td_luu)} giá trị khớp; giá trị KHÔNG khớp duy nhất là bài đăng của crystal_orb (lyso t5812) ghi Lưu Tuần ở Thân-Dậu cho năm Canh Dần (bảng 旬中空亡 cho Ngọ-Mùi); cổ thư 卷二 (喪門/白虎) so công thức: 12/12 chi", 'chiTiet': td_luu, 'thangphamTriétSoCoThu': {c: ('khớp' if v else 'lệch') for c, v in triet_khop.items()}},
    'soVoiChuong39': {
        'Lưu Bạch Hổ': 'khớp — lasotuvi.com.vn ("Lưu Bạch Hổ tại cung xung chiếu cung có Lưu Tang Môn, tức cung Tý" cho năm Thìn), cổ thư 卷二 安丧门白虎…四飞星诀 (流年太岁前二位是丧门…丧门对照安白虎), 全集 順排流年例 (九白虎), tuvihiendai (xung chiếu Lưu Tang Môn), lyso t111147 (Canh Tý → Thân), lyso t5812 (Canh Dần → Tuất).',
        'Lưu Thiên Khốc': 'khớp — lasotuvi.com.vn (từ Ngọ kể Tý, nghịch; năm Mão → Mão), cổ thư 卷二 安天哭天虚星诀 (哭逆 — nhưng là phép NGUYÊN MỆNH), lyso t111147 (Canh Tý → Ngọ). LỆCH ở bản khác: 全集 起天哭例 ("與本人生年相合…子與丑合，如子年生人，丑上安哭") là phép khác, chỉ ở bản 全集.',
        'Lưu Thiên Hư': 'khớp — lasotuvi.com.vn (từ Ngọ kể Tý, thuận; năm Mão → Dậu), cổ thư 卷二 安天哭天虚星诀 (虚顺). Không có thí dụ lưu trong nguồn khác.',
        'Lưu Tuần': 'không có bảng riêng cho "lưu" — chỉ nguyên tắc (An Các Bộ Lưu Phi Tinh: "Tuần" an theo can chi) + thí dụ Phong Nguyên (Giáp Dần → Tý Sửu) + diễn đàn (Canh Dần → Ngọ Mùi theo haitvhn, khớp bảng 旬中空亡; crystal_orb ghi Thân-Dậu — LỆCH). Có ý nói lưu Tuần chuyển 10 năm/lần (lyso t10712: "kể từ năm 1974-1983 sao lưu Tuần") — không kèm quy tắc.',
        'Lưu Triệt': 'khớp về NGUYÊN TẮC (an theo CAN của năm xem) giữa Phong Nguyên (Giáp Dần → Thân Dậu), cổ thư 安截路空亡诀 (甲己申酉宫), thangpham (bảng chữ 10/10 can), diễn đàn (Canh → Ngọ Mùi). LỆCH với cách engine/giáo trình Minh Tuệ Bài 15 đang dùng (Triệt tính theo THÁNG: Giáp/Kỷ → Tuất Hợi): cùng can Giáp cho hai kết quả khác nhau (Thân Dậu vs Tuất Hợi).'
    },
    'ghiChu': ('Nguồn thứ hai tốt nhất là lasotuvi.com.vn (văn bản đầy đủ, thí dụ kiểm được). Site hieunguyen711.wordpress.com có bài "Cách an các sao lưu trong Tử Vi Lý Số!" (2021) cùng phép nhưng trả 403 cho curl (và public-api.wordpress.com bị JS challenge) → dừng, chỉ đọc được qua công cụ web_reader, KHÔNG dùng làm trích dẫn. '
               'Về Lưu Triệt: giữa cổ thư (theo CAN) và giáo trình Bài 15 (theo THÁNG) có hai cách; nguồn Việt nói về "lưu" (Phong Nguyên, Trần Nhật Thành) đi theo cách CAN — ghi cả hai, không chọn thay. Từ khóa tiếng Trung 流年白虎/流年天哭/流年天虚/流年旬空/流年截空: cổ thư Wikisource đã lưu không có mục "lưu" cho các sao này (chỉ có 流年太岁 trong 安丧门白虎…四飞星诀 và các câu luận như "流年白虎灾伤"); WebSearch không ra trang an法 riêng.')
}

# ================================================================== 2. LƯU NIÊN VĂN TINH
lvt_nguon = flat([
    nguon('giáo trình Việt', 'Minh Tuệ — Bài 10, mục "An sao Lưu niên Văn Tinh" (bảng chỉ có trong ảnh, ảnh đã chết)',
          'https://tuvisaigon.vn/tu-hoc-tu-vi-dau-bai-10-cac-sao-hang-can.html', D2 + 'tuvisaigon.vn/tu-hoc-tu-vi-dau-bai-10-cac-sao-hang-can.txt',
          L(D2 + 'tuvisaigon.vn/tu-hoc-tu-vi-dau-bai-10-cac-sao-hang-can.txt', 88, 92)),
    nguon('trang web', 'Học viện Lý số — "An Các Bộ Lưu Phi Tinh" (Trần Nhật Thành): xếp "Lưu Niên Văn Tinh" vào nhóm AN THEO CAN (cùng Lộc Tồn, Kình, Đà, Quốc Ấn, Đường Phù, Khôi Việt, Quan Phúc, Lưu Hà, Thiên Trù, Triệt)',
          'https://hocvienlyso.org/an-cac-bo-luu-phi-tinh.html', D3 + 'hocvienlyso.org/an-cac-bo-luu-phi-tinh.txt', L(D3 + 'hocvienlyso.org/an-cac-bo-luu-phi-tinh.txt', 19, 19)),
    nguon('trang web', 'thangpham.free.fr — "Cách an lá số Tử Vi" (2006), bảng "An Sao Theo Thiên Can Tuổi": dòng "Văn Tinh" — ỨNG VIÊN bảng chữ (an theo CAN TUỔI), CHƯA đối chiếu được với ảnh đã mất',
          'http://thangpham.free.fr/Html/TuVi/AnLaSoTuVi.htm', D3 + 'thangpham.free.fr/an-la-so-tu-vi.txt',
          [L(D3 + 'thangpham.free.fr/an-la-so-tu-vi.txt', 792, 792), L(D3 + 'thangpham.free.fr/an-la-so-tu-vi.txt', 810, 810)]),
    nguon('trang web', 'Nhật ký tải (bằng chứng đã thử): ảnh an-luu-nien-van-tinh.png và các biến thể https / -300x184 / -300x183 / -150x92, cùng 2 ảnh chung thư mục → tất cả HTTP 404',
          'https://hocvienlyso.org/wp-content/uploads/2017/10/an-luu-nien-van-tinh.png', D3 + 'hocvienlyso.org/_fetch-log.txt',
          [ln for ln in text(D3 + 'hocvienlyso.org/_fetch-log.txt').split('\n') if 'an-luu-nien-van-tinh' in ln or 'bang-an-tu-hoa-probe' in ln or 'an-sao-luu-ha-probe' in ln]),
    nguon('trang web', 'Nhật ký dò Wayback (bằng chứng đã thử): API availability của archive.org — ảnh huyenhocvadoisong 8-1-1024x429.png trả archived_snapshots rỗng; web.archive.org trả 429; các lần sau archive.org không kết nối được (timeout)',
          'https://archive.org/wayback/available?url=hocvienlyso.org/wp-content/uploads/2017/10/an-luu-nien-van-tinh.png', D3 + '_wayback/_fetch-log.txt',
          [ln for ln in text(D3 + '_wayback/_fetch-log.txt').split('\n')[1:] if ln.strip() and not ln.startswith('#')]),
])
vt_row = L(D3 + 'thangpham.free.fr/an-la-so-tu-vi.txt', 810, 810)
vt_cells = [c.strip() for c in vt_row.strip('|').split('|')][2:]
bang_van_tinh = dict(zip(ST, vt_cells))

luuVanTinh = {
    'trangThai': 'không tìm thấy (ảnh bảng gốc) — có bảng chữ ứng viên',
    'han': None,
    'trich': L(D2 + 'tuvisaigon.vn/tu-hoc-tu-vi-dau-bai-10-cac-sao-hang-can.txt', 88, 92),
    'nguon': lvt_nguon,
    'pseudoCode': None,
    'bang': None,
    'bangUngVien': {'nguon': 'thangpham.free.fr (2006), dòng "Văn Tinh" của bảng "An Sao Theo Thiên Can Tuổi" — an theo CAN TUỔI (bảng cho nguyên mệnh, không phải bảng "lưu")', 'bang': bang_van_tinh,
                    'ghiChu': 'Chưa xác định được đây có phải bảng trong ảnh đã mất hay không. Để ý: 9/10 can trùng vị trí với dòng "Tiểu Hao" của vòng Lộc Tồn ngay dưới (thangpham), riêng Nhâm ghi "Dậu" (Tiểu Hao Nhâm = Dần) — có thể là lỗi của bảng; giữ nguyên dạng nguồn, không sửa.'},
    'thiDuKiemDuoc': None,
    'daThu': [
        'hocvienlyso.org/wp-content/uploads/2017/10/an-luu-nien-van-tinh.png → 404 (http và https); biến thể -300x184.png, -300x183.png, -150x92.png → 404; 2 ảnh cùng thư mục (bang-an-tu-hoa.png, an-sao-luu-ha.png) cũng 404 → cả thư mục uploads/2017/10 không còn.',
        'Tải lại trang hocvienlyso.org/tu-hoc-tu-vi-dau-bai-10-cac-sao-hang-can.html: img vẫn trỏ đúng url đã chết (wp-image-8960, 573×351), không có url ảnh khác trong HTML.',
        'Wayback: archive.org/wayback/available (ảnh huyenhocvadoisong) trả archived_snapshots rỗng; web.archive.org/web/2/ → 429; archive.org sau đó timeout suốt phiên (web_reader cũng lỗi mạng). Không kiểm được ảnh an-luu-nien-van-tinh.png.',
        'tuvisaigon.vn REST search "văn tinh", "lưu tuần", "lưu triệt", "bạch hổ", "thiên khốc", "phi tinh", "sao lưu" → chỉ "Văn Tinh Ám Củng" (cách cục), không có bảng an sao.',
        'hocvienlyso.org REST search "văn tinh" → "Mẫu người Văn Tinh Ám Củng", "Lưu niên vận tình duyên", không có bảng.',
        'tuvihiendai.vn REST search "văn tinh", "an sao lưu", "lưu tinh" → không có bảng Văn Tinh.',
        'WebSearch (tiếng Việt) "lưu niên văn tinh" bảng Giáp Ất Bính → không có trang chữ; chỉ thấy 1 bài Facebook nhóm Tử Vi Lý Số "Lưu Niên Văn Tinh, Quốc Ấn và Đường Phù" (không tải được) — cho thấy có người dùng "Lưu Niên Văn Tinh" như sao lưu an theo CAN của năm.',
        'WebSearch tiếng Trung 流年文星 / 文星 安法 / 流年文昌星 (đợt 2) và grep 文星 trong 紫微斗數全書 卷一/二/三 + 紫微斗數 (全集): chỉ là văn xuôi "文星在命主聰明" (đã ghi ở đợt 2); đợt 3 không tìm thêm được nguồn nào.',
        'Trang "Cách an các sao lưu" của hieunguyen711.wordpress.com: 403 với curl → dừng.'
    ],
    'ghiChu': ('Bài 10 ghi "Tùy theo hàng Can của năm sinh" (nguyên mệnh) nhưng tên sao là "Lưu niên Văn Tinh"; "An Các Bộ Lưu Phi Tinh" xếp nó vào nhóm an theo CAN. Vậy về cách an thì có 1 nguồn chữ cho bảng (thangpham: Giáp Tỵ, Ất Ngọ, Bính Thân, Đinh Dậu, Mậu Thân, Kỷ Dậu, Canh Hợi, Tân Tý, Nhâm Dậu, Quý Mão) nhưng không gọi là "lưu niên" và chưa đối chiếu được với ảnh gốc → không nạp vào engine. ')
}

# ================================================================== 3. ĐẤU QUÂN / LƯU THÁNG — BIẾN THỂ
# kiểm thí dụ lưu tháng: lichngaytot (tháng 5, giờ Dần, tiểu hạn Tý → tháng Giêng ở Tuất) và "Can cung lưu nguyệt" (mệnh lưu niên Dậu, tháng 9, giờ Hợi → Tý)
def dau_quan(idx_nam, thang_sinh, idx_gio_sinh):
    return (idx_nam - (thang_sinh - 1) + idx_gio_sinh) % 12
td_dq = [
    {'thiDu': 'lichngaytot: sinh tháng 5, giờ Dần, cung tiểu hạn năm xem = Tý → tháng Giêng ở Tuất; Hợi = 2, Mão = 6, Mùi = 10, Dậu = 12',
     'quyTac': BR[dau_quan(0, 5, 2)], 'nguon': 'Tuất', 'khop': BR[dau_quan(0, 5, 2)] == 'Tuất',
     'cacThang': {str(k): BR[(dau_quan(0, 5, 2) + k - 1) % 12] for k in range(1, 13)}},
    {'thiDu': 'hocvienlyso "Can cung lưu nguyệt, lưu nhật" (phi tinh mạn đàm 10): lưu niên mệnh ở Dậu, tháng sinh 9, giờ Hợi → Đẩu quân ở Tí (tháng 1), Sửu (tháng 2), Dần (tháng 3), Mão (tháng 4)',
     'quyTac': BR[dau_quan(BR.index('Dậu'), 9, 11)], 'nguon': 'Tý', 'khop': BR[dau_quan(BR.index('Dậu'), 9, 11)] == 'Tý',
     'cacThang': {str(k): BR[(dau_quan(BR.index('Dậu'), 9, 11) + k - 1) % 12] for k in range(1, 13)}},
]
assert all(x['khop'] for x in td_dq)
assert [BR[(dau_quan(0, 5, 2) + k - 1) % 12] for k in (2, 6, 10, 12)] == ['Hợi', 'Mão', 'Mùi', 'Dậu']

dq_nguon = flat([
    nguon('cổ thư Wikisource', '《紫微斗數全書》卷二 — 安斗君诀 即月将星是也 (đã có từ đợt 2; trích lại để đối chiếu)',
          URL_J2, J2, L(J2, 145, 149), revid=REV_J2, revTimestamp=REVID_J2),
    nguon('giáo trình Việt', 'Học viện Lý số — "Chương 9: Lưu Nguyệt Hạn" (đã có từ đợt 2): 3 cách khởi lưu nguyệt từ cung lưu niên tiểu hạn; "thường người ta hay dùng cách thứ nhất"',
          'https://hocvienlyso.org/chuong-9-luu-nguyet-han.html', D2 + 'hocvienlyso.org/chuong-9-luu-nguyet-han.txt', L(D2 + 'hocvienlyso.org/chuong-9-luu-nguyet-han.txt', 142, 150)),
    nguon('trang web', 'lichngaytot.com — "Hướng dẫn các bước lập lá số tử vi" (24/10/2022): cách tính Nguyệt hạn (cách 1 của Chương 9) + THÍ DỤ có đủ dữ kiện; tháng nhuận "vẫn coi là 1 tháng"',
          'https://lichngaytot.com/tu-vi/cac-buoc-lap-la-so-tu-vi-304-217457.html', D3 + 'lichngaytot.com/cac-buoc-lap-la-so-tu-vi.txt',
          [L(D3 + 'lichngaytot.com/cac-buoc-lap-la-so-tu-vi.txt', 693, 700), L(D3 + 'lichngaytot.com/cac-buoc-lap-la-so-tu-vi.txt', 87, 89)]),
    nguon('trang web', 'Diễn đàn Lý Số Việt Nam — "Hỏi về nguyệt hạn" (06/03/2023): liệt kê cách 4 (từ cung Tiểu Vận nghịch tháng thuận giờ) và cách 5 (từ cung Lưu Thái Tuế nghịch tháng thuận giờ); câu trả lời "từ mùng 1/1 chứ, thuần túy theo tháng âm thông thường"',
          'https://lyso.vn/xem-tu-vi/hoi-ve-nguyet-han-t124731/', D3 + 'lyso.vn/hoi-ve-nguyet-han-t124731.txt',
          [L(D3 + 'lyso.vn/hoi-ve-nguyet-han-t124731.txt', 90, 91), L(D3 + 'lyso.vn/hoi-ve-nguyet-han-t124731.txt', 212, 212), L(D3 + 'lyso.vn/hoi-ve-nguyet-han-t124731.txt', 249, 251)]),
    nguon('trang web', '国学典籍网 (ab.newdu.com) — 《紫微斗数精成》第02章 排盘方法步骤 (bản đủ): ⑥ xử lý tháng nhuận (mệnh bàn: nhuận tính như tháng sau; 斗君流月: chia nhuận đôi — 1→15 về tháng trước, 16→30 về tháng sau) + 定斗君及流月 / 定流日 / 定流时',
          'http://ab.newdu.com/book/s199617.html', D3 + 'ab.newdu.com/ziwei-pai-pan-fang-fa-s199617.html'.replace('.html', '.txt'),
          [L(D3 + 'ab.newdu.com/ziwei-pai-pan-fang-fa-s199617.txt', 39, 42), L(D3 + 'ab.newdu.com/ziwei-pai-pan-fang-fa-s199617.txt', 185, 192)]),
    nguon('trang web', 'ziweicn.com — 《紫微斗数精成》第一节 (bản khác): cùng câu ⑥ về tháng nhuận',
          'https://www.ziweicn.com/s/ziweidoushujingcheng/006.html', D3 + 'ziweicn.com/ziweidoushujingcheng-006.txt', L(D3 + 'ziweicn.com/ziweidoushujingcheng-006.txt', 25, 31)),
    nguon('trang web', 'ziweicn.com — "紫微斗数如何起斗君，如何起流月": quy tắc 斗君 (lưu năm), "流年斗君就是流年正月"',
          'https://www.ziweicn.com/ziweirumen/mingcijieshi/3056.html', D3 + 'ziweicn.com/ziweirumen-cach-khi-dau-quan-3056.txt', L(D3 + 'ziweicn.com/ziweirumen-cach-khi-dau-quan-3056.txt', 7, 7)),
    nguon('trang web', 'Học viện Lý số — "Lưu Nguyệt, lưu Nhật, lưu thời" (Thôi diễn, theo 《紫微斗数精成》-like của Đại Đức Sơn Nhân): quy tắc an Đấu quân, lưu Nguyệt, lưu Nhật, lưu Thời',
          'https://hocvienlyso.org/luu-nguyet-luu-nhat-luu-thoi.html', D3 + 'hocvienlyso.org/luu-nguyet-luu-nhat-luu-thoi.txt',
          CUT(D3 + 'hocvienlyso.org/luu-nguyet-luu-nhat-luu-thoi.txt', 'Quy tắc an Đấu quân:', 'mỗi một canh giờ chiếm một cung.')),
    nguon('trang web', 'Học viện Lý số — "Chớ nên coi thường quyền uy của Đẩu Quân" (theo Tử vi nghiệm lý toàn thư – Thiên Lương): Đẩu quân an "lấy Thái Tuế làm đích tính nghịch theo tháng, thuận theo giờ"',
          'https://hocvienlyso.org/cho-nen-coi-thuong-quyen-uy-cua-dau-quan.html', D3 + 'hocvienlyso.org/cho-nen-coi-thuong-quyen-uy-cua-dau-quan.txt',
          CUT(D3 + 'hocvienlyso.org/cho-nen-coi-thuong-quyen-uy-cua-dau-quan.txt', 'Biết rằng khi an vị cho Đẩu quân', 'thuận theo giờ')),
    nguon('trang web', 'Học viện Lý số — "Chương 10: Lưu Nhật Hạn" (dẫn theo huyenhocvadoisong.com): từ cung lưu nguyệt kể là mồng một, thuận, mỗi cung một ngày',
          'https://hocvienlyso.org/chuong-10-luu-nhat-han.html', D3 + 'hocvienlyso.org/chuong-10-luu-nhat-han.txt', L(D3 + 'hocvienlyso.org/chuong-10-luu-nhat-han.txt', 142, 142)),
    nguon('trang web', 'Học viện Lý số — "Can cung lưu nguyệt, lưu nhật" ([Phi tinh mạn đàm 10] 飞星漫谈十): cách Đẩu quân bằng ví dụ (lưu niên mệnh Dậu, tháng 9, giờ Hợi → Tí = tháng 1) + can cung lưu nguyệt/ngày bằng ngũ hổ độn (ghi chú)',
          'https://hocvienlyso.org/can-cung-luu-nguyet-luu-nhat.html', D3 + 'hocvienlyso.org/can-cung-luu-nguyet-luu-nhat.txt',
          CUT(D3 + 'hocvienlyso.org/can-cung-luu-nguyet-luu-nhat.txt', 'Do lưu niên cung mệnh khởi nghịch đếm đến tháng sinh', 'Tháng 4 chính là cung Mão, như vậy suy ra.')),
    nguon('trang web', 'lichngaytot.com — "Thời hạn" (định nghĩa theo ngày: mùng 1 của tháng ở cung tháng đó, thuận đến ngày cần xem)',
          'https://lichngaytot.com/tu-vi/cac-buoc-lap-la-so-tu-vi-304-217457.html', D3 + 'lichngaytot.com/cac-buoc-lap-la-so-tu-vi.txt', L(D3 + 'lichngaytot.com/cac-buoc-lap-la-so-tu-vi.txt', 702, 704)),
])

dauQuanBienThe = {
    'trangThai': 'có nguồn chữ cho (ii) tháng nhuận và (iii) lưu nhật/lưu thời; (i) phép khởi từ DẦN: không tìm thấy nguồn chữ',
    'han': '斗君 / 流月 / 流日 / 流时',
    'trich': L(D3 + 'ab.newdu.com/ziwei-pai-pan-fang-fa-s199617.txt', 39, 42),
    'nguon': dq_nguon,
    'pseudoCode': {
        'dauQuan (cổ thư 安斗君诀)': 'Đẩu quân(năm xem) = [idx(chi năm xem) − (tháng sinh hiệu dụng − 1) + idx(giờ sinh)] mod 12 (Tý = 0; giờ Tý = 0). Tháng k (1..12) ở cung Đẩu quân + (k − 1), mỗi cung một tháng (thuận).',
        'bienTheChuong9': 'Cách 1: thay "chi năm xem" bằng chi của cung TIỂU HẠN năm xem (nghịch tháng, thuận giờ) — "thường người ta hay dùng cách thứ nhất" (Chương 9). Cách 2: từ cung tiểu hạn THUẬN đến tháng sinh rồi thuận đến giờ sinh. Cách 3: từ cung tiểu hạn kể tháng Giêng rồi thuận mỗi cung một tháng.',
        'thangNhuan (ii)': 'A) 《紫微斗数精成》: khi tính 斗君流月 gặp tháng nhuận thì chia đôi — mùng 1 → 15 (giờ Tý đến giờ Hợi) tính là tháng trước, 16 → 30 tính là tháng sau. B) lichngaytot (cho mệnh bàn): "tháng nhuận … vẫn coi là 1 tháng, không phân biệt tháng trước hay tháng sau". C) iztro 2.7.1 (đã ghi ở dau-quan-luu-thang.json): +1 tháng nếu sinh tháng nhuận sau ngày 15 và nếu NGÀY XEM rơi vào tháng nhuận sau ngày 15 (cùng tinh thần A).',
        'luuNhat_luuThoi (iii)': 'Lưu nhật: từ cung lưu tháng kể là mùng 1, thuận, mỗi cung một ngày đến hết tháng (Chương 10; 精成 定流日). Lưu thời: từ cung lưu nhật kể là giờ Tý, thuận, mỗi cung một giờ (精成 定流时; "Lưu Nguyệt, lưu Nhật, lưu thời"). Chỉ GHI CHÚ, không nạp.',
        'khoiDauNamAm (ii)': 'Diễn đàn Lý Số: tháng 1 âm bắt đầu từ mùng 1/1 âm "thuần túy theo tháng âm thông thường" (không theo tiết khí).'
    },
    'bang': None,
    'thiDuKiemDuoc': {'tong': '2/2 thí dụ khớp công thức Đẩu quân (thuận sau đó)', 'chiTiet': td_dq,
                      'ghiChu': 'lichngaytot viết "bắt đầu đếm giờ Tý tại cung Thân theo chiều nghịch đến Sửu tại cung Dậu, Dần tại cung Tuất" nhưng phép đếm thực tế là THUẬN (Thân→Dậu→Tuất): chữ "nghịch" trong câu này là lỗi của nguồn, kết quả (Tuất) khớp công thức.'},
    'daThu': [
        '(i) Phép khởi tháng Giêng từ cung DẦN: WebSearch tiếng Việt ("cung Dần" "tháng Giêng" lưu nguyệt) chỉ gặp 2 bài Facebook (nhóm Tử Vi Lý Số VV; saigontre007) viết "Cụ Thiên Lương thì mỗi năm đều dùng cung Dần làm tháng Giêng khởi đi thuận" — Facebook không tải được bằng curl; hocvienlyso/tuvisaigon/sonchu/lyso không có trang chữ nào nêu phép này. → không tìm thấy nguồn chữ.',
        '(i) WebSearch tiếng Trung 流月 寅宫 正月: chỉ ra phép an MỆNH/THÂN từ cung Dần (không phải lưu tháng) và phép 斗君; không có phép lưu tháng khởi từ Dần.',
        'tuvi.cohoc.net có "Vận hạn nên tính như thế nào?" (Thiên Lương), "Tiểu hạn hành vận và Lưu niên hành vận", "Xem vận hạn theo Trung Châu Phái", "Kinh nghiệm quan trọng về tuần, triệt…": bị chống bot (ip-spam) → không tải được.',
        'huyenhocvietnam.vn/tuvihiendai.vn "Các bước luận đoán": chỉ có §8.5 lưu niên tiểu vận, không nói lưu nguyệt.'
    ],
    'ghiChu': 'Engine đã có 3 cách của Chương 9 trong dau-quan-luu-thang.json (kieuLuuThang). Đợt này bổ sung: nguồn chữ cho tháng nhuận (精成: chia đôi; lichngaytot: coi là 1 tháng — hai cách khác nhau, ghi cả hai), nguồn cho lưu nhật/lưu thời (ghi chú), và thí dụ kiểm được cho cách 1 Chương 9.'
}

# ================================================================== tổng hợp
# danh sách giáo trình/trang tải thêm trong đợt 3 (mọi file .txt/.html/.png/.webp hợp lệ trong raw/tu-vi-dot3)
def log_map(d):
    """Đọc _fetch-log.txt của thư mục → {tên file: (url, giờ tải GMT+7)} (bỏ dòng ghi chú #)."""
    m = {}
    p = os.path.join(ROOT, d, '_fetch-log.txt')
    if not os.path.exists(p):
        return m
    ls = [ln for ln in open(p, encoding='utf-8').read().split('\n') if ln.strip() and not ln.startswith('#')]
    if not ls: return m
    hdr = ls[0].split('\t')
    if 'file' not in hdr or 'url' not in hdr: return m
    iu, iff = hdr.index('url'), hdr.index('file')
    it = hdr.index('ngay_tai') if 'ngay_tai' in hdr else None
    for ln in ls[1:]:
        c = ln.split('\t')
        if len(c) > max(iu, iff) and c[iff].strip():
            m[c[iff].strip()] = (c[iu].strip(), c[it].strip() if it is not None and it < len(c) else '')
    return m


giaoTrinhTaiThem = []
for base, dirs, files in os.walk(ROOT + D3):
    lm = log_map(os.path.join(base, '').replace(ROOT, ''))
    for fn in sorted(files):
        rel = os.path.join(base, fn).replace(ROOT, '')
        if fn.startswith('_') or fn.endswith('.html') or fn.endswith('.json'):
            continue
        url, t = lm.get(fn, ('', ''))
        if not url and fn.endswith('.txt'):
            url, t = lm.get(fn[:-4] + '.html', ('', ''))
        e = {'ten': fn, 'url': url, 'raw': rel, 'sha256': sha(rel), 'ngayTai': t or NGAY}
        if fn.startswith('tvh-'):
            e['ghiChu'] = 'Ảnh bìa/trang trí của bài tuvihiendai.vn (6.png: "Cách tốt xấu trong tử vi" — người cưỡi ngựa), KHÔNG phải bảng thí dụ lưu đại vận; tải về để kiểm tra, không dùng làm bằng chứng.'
        if 'nghien-cuu.txt' in fn:
            e['ghiChu'] = 'Tải để tìm bản sao Chương 7/ảnh; không có nội dung dùng được cho mục tiêu (Chương 17 chỉ nói ý nghĩa tiểu vận).'
        giaoTrinhTaiThem.append(e)

doc = {
    'nguonDanhSach': ('Đợt 3 (truy cập 2026-12-27 19:47–20:40 GMT+7). Phương pháp: tìm bằng công cụ tìm web + WordPress REST search (hocvienlyso.org, tuvisaigon.vn, tuvihiendai.vn); tải bằng curl (UA trình duyệt, -L, nghỉ 2,5 giây giữa hai lần tải; 403/429 hoặc chống bot → ghi lại và dừng site), lưu raw/tu-vi-dot3/<domain>/<slug>.html + <slug>.txt (6 dòng meta + thân bài; ảnh → [HÌNH ẢNH: url]; bảng → [TABLE] | ô |) và ghi _fetch-log.txt (url, file, http, bytes, sha256, last-modified, giờ tải GMT+7). Ảnh tải bằng fetch_img.py (ghi content-type, sha256). Cổ thư: dùng lại wikitext Wikisource đã tải ở đợt 2 (raw/tu-vi-co-thu, có revid). Mọi `trich` là chuỗi con NGUYÊN VĂN cắt bằng CHƯƠNG TRÌNH (theo số dòng 1-based hoặc chuỗi neo) từ file raw — script build_dot3.py assert trước khi ghi; verify_dot3.py kiểm lại. Ảnh chỉ MÔ TẢ bằng mắt, đánh dấu nguonTrich "ảnh — đọc bằng mắt, có thể sai". Site đã DỪNG: tuvi.cohoc.net (chống bot ip-spam sau 3 lần tải), hieunguyen711.wordpress.com (403), public-api.wordpress.com (JS challenge), archive.org/web.archive.org (429 rồi timeout suốt phiên — Wayback không dùng được), huyenhocvadoisong.com (DNS chết), cdn.shortpixel.ai (302 về trang gốc đã chết). Quy ước tên: chi Tý, Sửu, Dần, Mão, Thìn, Tỵ, Ngọ, Mùi, Thân, Dậu, Tuất, Hợi; can Giáp…Quý; tên sao tiếng Việt của engine. Chữ Hán giữ nguyên dạng chữ của nguồn (cổ thư Wikisource 全書 卷二 là giản thể, 全集 là phồn thể). Script: docs/tham-khao/raw/_cong-cu-dot3/ (fetch_page.py, fetch_img.py, wayback_probe.py, extract.py, luu_dai_han_rule.py, build_dot3.py, verify_dot3.py).'),
    'mucTieu': {'luuDaiHan': luuDaiHan, 'luuVanTinh': luuVanTinh, 'dauQuanBienThe': dauQuanBienThe, 'luuTinhViet': luuTinhViet},
    'giaoTrinhTaiThem': giaoTrinhTaiThem,
    'khongTimThay': [
        {'ten': '(1a) Trang gốc huyenhocvadoisong.com + ảnh loạn đồ 8-1/9-1 của Chương 7', 'daThu': ['curl https://www.huyenhocvadoisong.com/… → Could not resolve host (4 url ảnh + trang chủ)', 'cdn.shortpixel.ai/client/q_glossy,ret_img,w_1024/<url gốc> → 302 về url gốc đã chết', 'archive.org/wayback/available?url=…8-1-1024x429.png → archived_snapshots rỗng (HTTP 200, 20:03)', 'web.archive.org/web/2/… → 429; CDX API → 429; các lần sau → timeout', 'WebSearch site:huyenhocvadoisong.com → không có trang nào của site này'], 'ghiChu': 'Thay thế: ảnh GỐC SÁCH (Tân Biên) lấy được qua link photobucket trong bài lyso.vn (2 ảnh webp, xem mục luuDaiHan.nguon loại "ảnh").'},
        {'ten': '(2) Bảng an "Lưu niên Văn Tinh" (ảnh Bài 10 Minh Tuệ)', 'daThu': luuVanTinh['daThu']},
        {'ten': '(3i) Phép khởi lưu nguyệt từ cung DẦN (寅宫起正月)', 'daThu': dauQuanBienThe['daThu'][:2]},
        {'ten': '(1a) Ảnh lá số của sonchu.vn Chương 17 (huyenhocvadoisong.com/wp-content/plugins/2019/10/chuong-17-tieu-van*.png)', 'daThu': ['domain huyenhocvadoisong.com không phân giải DNS', 'cdn.shortpixel.ai chuyển về trang gốc', 'Wayback 429/timeout']},
        {'ten': '(1b) Nguồn tiếng Trung cho phép lưu đại hạn (hành năm trong đại hạn)', 'daThu': ['grep 行年/流年大限/大限流年/小限行年 trong 5 wikitext Wikisource đã lưu → không có', 'WebSearch 紫微斗数 "行年" 大限 陽男陰女 退一宮 對宮 → chỉ ra đại hạn thuận/nghịch thông thường', 'WebSearch 紫微斗数 行年 起法 大限宫 对宫 → không có phép nào khởi từ đối cung của đại hạn']},
        {'ten': '(4) Bảng in sẵn cho Lưu Tuần / Lưu Triệt (chỉ có nguyên tắc + thí dụ)', 'daThu': ['hocvienlyso.org, tuvisaigon.vn REST search "lưu tuần", "lưu triệt" → không có bảng', 'lyso.vn các chủ đề t5812, t10712 → chỉ thí dụ rời', 'WebSearch tiếng Trung 流空/流截 → không có (cổ thư chỉ có 安截路空亡诀/安旬中空亡诀 论本生年 — đã dùng)']},
    ]
}
out_dir = os.path.join(tempfile.gettempdir(), 'tu-binh-dot3'); os.makedirs(out_dir, exist_ok=True)
out = os.path.join(out_dir, 'tu-vi-nguon-dot3.json')
with open(out, 'w', encoding='utf-8') as f:
    json.dump(doc, f, ensure_ascii=False, indent=1)
print('ghi', out, '·', len(json.dumps(doc, ensure_ascii=False)), 'ký tự ·', len(giaoTrinhTaiThem), 'file raw đợt 3')
