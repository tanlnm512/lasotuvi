#!/usr/bin/env python3
# Đợt 9 — dùng chung: ghi một dòng vào ../_fetch-log.txt cho MỖI file đã lưu (đúng mẫu ở hợp đồng):
#   url=<url> TAB file=<đường dẫn relative so với docs/tham-khao> TAB http=<mã> TAB sha256=<sha256> TAB ngay_tai=2026-12-28
# Thư mục này chỉ chứa công cụ của dự án (không chứa dữ liệu tải về).
import hashlib
import os
import sys

# GOC = thư mục gốc repo (tìm lên từ _cong-cu cho tới khi thấy marker AGENTS.md)
GOC = os.path.dirname(os.path.abspath(__file__))
for _h in range(8):
    if os.path.isfile(os.path.join(GOC, 'AGENTS.md')):
        break
    GOC = os.path.dirname(GOC)
TK = os.path.join(GOC, 'docs', 'tham-khao')
NGUON9 = os.path.join(TK, 'raw', 'nguon-dot9')
LOG = os.path.join(NGUON9, '_fetch-log.txt')
THAT_BAI = os.path.join(NGUON9, '_cong-cu', '_that-bai.txt')
NGAY = '2026-12-28'


def sha256_file(duong):
    h = hashlib.sha256()
    with open(duong, 'rb') as f:
        for k in iter(lambda: f.read(1 << 20), b''):
            h.update(k)
    return h.hexdigest()


def rel_tk(duong):
    return os.path.relpath(os.path.abspath(duong), TK).replace(os.sep, '/')


def ghi_log(url, duong, http, them=''):
    """Một dòng cho một file đã lưu. `them` = chuỗi thêm ở cuối (ví dụ ' revid=…')."""
    if not os.path.isfile(duong):
        raise SystemExit(f'ghi_log: không có file {duong}')
    dong = f'url={url}\tfile={rel_tk(duong)}\thttp={http}\tsha256={sha256_file(duong)}\tngay_tai={NGAY}{them}'
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(dong + '\n')
    return dong


def xoa_log(duong):
    """Bỏ mọi dòng log của một file (dùng khi trích lại .txt rồi ghi lại dòng mới). Trả số dòng đã bỏ."""
    if not os.path.isfile(LOG):
        return 0
    khoa = '\tfile=' + rel_tk(duong) + '\t'
    L = [l for l in open(LOG, encoding='utf-8').read().split('\n') if l]
    giu = [l for l in L if khoa not in l]
    with open(LOG, 'w', encoding='utf-8') as f:
        f.write('\n'.join(giu) + ('\n' if giu else ''))
    return len(L) - len(giu)


def ghi_that_bai(url, http, ghi_chu=''):
    with open(THAT_BAI, 'a', encoding='utf-8') as f:
        f.write(f'{url}\thttp={http}\t{ghi_chu}\t{NGAY}\n')


def da_tai(url):
    """True nếu url này đã có dòng thành công (http=200) trong log."""
    if not os.path.isfile(LOG):
        return False
    with open(LOG, encoding='utf-8') as f:
        for l in f:
            if l.startswith(f'url={url}\t') and '\thttp=200\t' in l:
                return True
    return False


if __name__ == '__main__':
    print('GOC =', GOC)
    print('LOG =', LOG, os.path.isfile(LOG))
