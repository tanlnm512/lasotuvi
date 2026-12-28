#!/usr/bin/env python3
"""Đợt 7 — chuẩn hóa tên sao viết đủ trong bản dịch (áp trong bước gộp, trước bảng SUA).
Các đợt dịch để lại tên viết tắt ("Kình Đà", "Cự, Hỏa, Linh", "Khôi Việt", "Tả Hữu"…) và lỗi đánh máy lặp theo đợt ("nhắt" ← "nhất").
Danh sách thay thế ở đây là DỰA TRÊN quét thật (kiem-viet-tat-dot7.py) — chỉ chứa chuỗi không mơ hồ."""
import re
# Đường dẫn gốc — script nằm ở packages/engine/scripts/tu-vi-luan-kiem-tra/, chạy từ mọi thư mục (python3 -I <script>)
import os as _os
GOC = _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..', '..', '..'))
DAY = _os.path.dirname(_os.path.abspath(__file__))

# (regex, chuỗi thay) — áp lần lượt; \b của Python hiểu chữ Việt không dấu từ nên thêm lookaround thủ công
L = r'(?<![A-Za-zÀ-ỹĐđ])'
R = r'(?![A-Za-zÀ-ỹĐđ])'
DAY_DU = [
    (L + r'Cơ Cự' + R, 'Thiên Cơ, Cự Môn'), (L + r'Cự Cơ' + R, 'Cự Môn, Thiên Cơ'),
    (L + r'Cự, Dương' + R, 'Cự Môn, Thái Dương'), (L + r'Dương, Âm giáp' + R, 'Thái Dương, Thái Âm giáp'),
    # quy tắc DÀI đứng trước quy tắc ngắn để không bị xé cụm
    (L + r'Thất Sát Hỏa Kình Tham' + R, 'Thất Sát, Hỏa Tinh, Kình Dương, Tham Lang'),
    (L + r'Thất Sát Kình Linh' + R, 'Thất Sát, Kình Dương, Linh Tinh'),
    (L + r'Kình Đà' + R, 'Kình Dương, Đà La'),
    (L + r'Kình Linh' + R, 'Kình Dương, Linh Tinh'), (L + r'Hỏa Linh' + R, 'Hỏa Tinh, Linh Tinh'),
    (L + r'Hỏa Kình' + R, 'Hỏa Tinh, Kình Dương'),
    (L + r'Khôi Việt' + R, 'Thiên Khôi, Thiên Việt'),
    (L + r'Xương Khúc' + R, 'Văn Xương, Văn Khúc'), (L + r'Văn Xương Văn Khúc' + R, 'Văn Xương, Văn Khúc'),
    (L + r'Tả Hữu' + R, 'Tả Phụ, Hữu Bật'),
    (L + r'Tham Vũ' + R, 'Tham Lang, Vũ Khúc'), (L + r'Hai sao Khúc' + R, 'Hai sao Văn Xương, Văn Khúc'),
    (L + r'Linh, Xương, Đà, Vũ' + R, 'Linh Tinh, Văn Xương, Đà La, Vũ Khúc'),
    (L + r'Giáp Xương, giáp Khúc' + R, 'giáp Văn Xương, giáp Văn Khúc'), (L + r'Giáp Kình, giáp Đà' + R, 'giáp Kình Dương, giáp Đà La'),
    (L + r'Giáp Lộc' + R, 'giáp Lộc Tồn'), (L + r'Giáp Quyền, giáp Khoa' + R, 'giáp Hóa Quyền, giáp Hóa Khoa'),
    (L + r'Giáp Không, giáp Kiếp' + R, 'giáp Địa Không, giáp Địa Kiếp'),
    (L + r'Tham, Âm, Đồng, Sát' + R, 'Tham Lang, Thái Âm, Thiên Đồng, Thất Sát'),
    (L + r'Tham, Sát, Phá Quân' + R, 'Tham Lang, Thất Sát, Phá Quân'),
    (L + r'Sát, Phá hội' + R, 'Thất Sát, Phá Quân hội'),
    (L + r'Phá, Trinh' + R, 'Phá Quân, Liêm Trinh'), (L + r'Phá, Hỏa' + R, 'Phá Quân, Hỏa Tinh'),
    (L + r'Kình, Sát' + R, 'Kình Dương, Thất Sát'),
    (L + r'Cự, Hỏa, Kình, Đà' + R, 'Cự Môn, Hỏa Tinh, Kình Dương, Đà La'),
    (L + r'Cự, Hỏa, Linh' + R, 'Cự Môn, Hỏa Tinh, Linh Tinh'), (L + r'Cự, Phá' + R, 'Cự Môn, Phá Quân'),
    (L + r'Hỏa, Kỵ, Kình, Đà' + R, 'Hỏa Tinh, Hóa Kỵ, Kình Dương, Đà La'),
    (L + r'Kình, Đà, Hỏa, Linh, Kiếp, Không' + R, 'Kình Dương, Đà La, Hỏa Tinh, Linh Tinh, Địa Kiếp, Địa Không'),
    (L + r'Kình, Hỏa, Kiếp, Không' + R, 'Kình Dương, Hỏa Tinh, Địa Kiếp, Địa Không'),
    (L + r'Kình, Linh, Hỏa' + R, 'Kình Dương, Linh Tinh, Hỏa Tinh'), (L + r'Kình, Linh' + R, 'Kình Dương, Linh Tinh'),
    (L + r'Hỏa, Linh' + R, 'Hỏa Tinh, Linh Tinh'),
    (L + r'Kình với Hỏa' + R, 'Kình Dương với Hỏa Tinh'), (L + r'Hỏa với Linh' + R, 'Hỏa Tinh với Linh Tinh'),
    (L + r'Phá Quân với Hỏa, Linh' + R, 'Phá Quân với Hỏa Tinh, Linh Tinh'),
    (L + r'Hao tinh với Kình, Linh' + R, 'Hao tinh với Kình Dương, Linh Tinh'),
    (L + r'Linh, Phá' + R, 'Linh Tinh, Phá Quân'), (r'thêm sao Hỏa\b', 'thêm Hỏa Tinh'),
    (r'Sao Cự với', 'sao Cự Môn với'), (r'sao Cự cùng', 'sao Cự Môn cùng'),
    (L + r'Sát Kình xung phá' + R, 'sát tinh, Kình Dương xung phá'),
    (r'Kình, Linh ngồi Mệnh', 'Kình Dương, Linh Tinh tọa Mệnh'),
    (r'Hỏa, Linh ngồi chiếu', 'Hỏa Tinh, Linh Tinh tọa chiếu'),
    (r'Kình Đà Hỏa Linh cầm', 'Kình Dương, Đà La, Hỏa Tinh, Linh Tinh cầm'),
    (r'trùng gặp lưu niên Kình\b', 'trùng gặp Lưu Kình lưu niên'),
    (r'\bnhắt\b', 'nhất'),  # lỗi đánh máy lặp trong một đợt dịch (最 → "nhất")
    (r'Kình, Đà, sát tinh', 'Kình Dương, Đà La, sát tinh'),
    (L + r'Khuê Tinh' + R, 'Thiên Khôi'), (L + r'Cơ, Lương' + R, 'Thiên Cơ, Thiên Lương'),
    (r'lưu Kình', 'Lưu Kình'), (r'Cự ở cung', 'Cự Môn ở cung'), (r'Dương ở cung', 'Thái Dương ở cung'),
    (L + r'Kiếp Không' + R, 'Địa Kiếp, Địa Không'), (L + r'Không Kiếp' + R, 'Địa Không, Địa Kiếp'),
    (r'Đà La Hỏa Tinh', 'Đà La, Hỏa Tinh'), (r'Sát với Linh, Hỏa', 'Sát với Linh Tinh, Hỏa Tinh'),
    (r'cùng Kình, Đà,', 'cùng Kình Dương, Đà La,'), (r'có Kình, Đà\b', 'có Kình Dương, Đà La'),
    (r'Kình ở ', 'Kình Dương ở '), (r'Đà ở ', 'Đà La ở '),
    (r'giáp Kỵ', 'giáp Hóa Kỵ'), (r'gặp sao Kỵ', 'gặp sao Hóa Kỵ'),
    (r'Gười ', 'Người '), (r'Thái Thái Dương', 'Thái Dương'), (r'Hiện rượu', 'Hiếu rượu'),
]

# hai tên sao đủ đứng cạnh nhau không có dấu phẩy (Vũ Khúc Tham Lang) → thêm ", "
TEN_SAO_DAY_DU = (
    'Tham Lang|Vũ Khúc|Liêm Trinh|Cự Môn|Thiên Cơ|Thiên Lương|Thiên Tướng|Thiên Đồng|Thiên Phủ|Thái Âm|Thái Dương|'
    'Văn Xương|Văn Khúc|Tử Vi|Phá Quân|Thất Sát|Kình Dương|Đà La|Hỏa Tinh|Linh Tinh|Lộc Tồn|Thiên Mã|'
    'Thiên Khôi|Thiên Việt|Tả Phụ|Hữu Bật|Địa Không|Địa Kiếp|Hóa Kỵ|Hóa Lộc|Hóa Quyền|Hóa Khoa|Thiên Hình'
)
_RE_TEN = re.compile(rf'({TEN_SAO_DAY_DU}) (?=(?:{TEN_SAO_DAY_DU})(?![A-Za-zÀ-ỹĐđ]))')
_RE_NGOI = re.compile(r'ngồi (Mệnh|cung|chiếu|Thân|đất|vùng|vị)')


def day_du_ten(dich: str) -> str:
    for mau, thay in DAY_DU:
        dich = re.sub(mau, thay, dich)
    for _ in range(3):  # chuỗi 3 tên trở lên cần vài lượt
        moi = _RE_TEN.sub(r'\1, ', dich)
        if moi == dich:
            break
        dich = moi
    return _RE_NGOI.sub(r'tọa \1', dich)
