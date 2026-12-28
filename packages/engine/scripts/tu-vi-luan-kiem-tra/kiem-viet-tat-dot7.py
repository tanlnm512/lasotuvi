#!/usr/bin/env python3
"""Đợt 7 — quét bản dịch tìm tên sao viết TẮT (Cự, Dương, Kình, Linh, Xương…) thay vì tên đầy đủ (Cự Môn, Thái Dương…).
Dùng sau khi gộp dịch để phiên chính sửa thành tên chuẩn. Chỉ báo, không sửa file."""
import json
import re
import sys
# Đường dẫn gốc — script nằm ở packages/engine/scripts/tu-vi-luan-kiem-tra/, chạy từ mọi thư mục (python3 -I <script>)
import os as _os
GOC = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', '..', '..'))
DAY = _os.path.dirname(_os.path.abspath(__file__))

F = GOC + '/docs/tham-khao/tu-vi-luan-co-thu-dot7.json'
# viết tắt → (các tiền tố hợp lệ tạo tên đầy đủ, các hậu tố hợp lệ tạo tên đầy đủ)
TAT = {
    'Cự': ([], ['Môn']), 'Dương': (['Thái', 'Kình'], []), 'Kình': ([], ['Dương']), 'Linh': ([], ['Tinh']), 'Đà': ([], ['La']),
    'Hỏa': ([], ['Tinh']), 'Cơ': (['Thiên'], []), 'Lương': (['Thiên'], []), 'Tướng': (['Thiên'], []), 'Phủ': (['Thiên'], []),
    'Vũ': ([], ['Khúc']), 'Tham': ([], ['Lang']), 'Phá': ([], ['Quân']), 'Khúc': (['Văn'], []), 'Xương': (['Văn'], []),
    'Việt': (['Thiên'], []), 'Khôi': (['Thiên'], []), 'Tử': ([], ['Vi']), 'Liêm': ([], ['Trinh']), 'Âm': (['Thái'], []),
    'Lộc': ([], ['Tồn']), 'Tinh': (['Hỏa', 'Linh'], []), 'Sát': (['Thất'], []), 'Quân': (['Phá'], []), 'Lang': (['Tham'], []),
    'Trinh': (['Liêm'], []), 'La': (['Đà'], []), 'Môn': (['Cự'], []), 'Vi': (['Tử'], []), 'Danh': ([], []),
}


def main():
    r = json.load(open(F, encoding='utf-8'))
    n = 0
    for x in r['doan']:
        d = re.sub(r'\[[^\]]*\]', '', x['dich'] or '')
        for tat, (tien_to, hau_to) in TAT.items():
            if not tien_to and not hau_to:
                continue
            re_tien = ''.join(f'(?<!{t} )' for t in tien_to)
            re_hau = ''.join(f'(?! ?{h}(?![A-Za-zÀ-ỹĐđ]))' for h in hau_to)
            pat = re.compile(rf'(?<![A-Za-zÀ-ỹĐđ]){re_tien}{tat}{re_hau}(?![A-Za-zÀ-ỹĐđ])')
            for m in pat.finditer(d):
                n += 1
                print(f"{x['id']} | {tat} | …{d[max(0, m.start() - 28):m.end() + 22]}…".replace('\n', '⏎'))
    print('tổng', n)
    return 0


if __name__ == '__main__':
    sys.exit(main())
