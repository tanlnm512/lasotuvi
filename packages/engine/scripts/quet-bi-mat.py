#!/usr/bin/env python3
"""Quét bí mật — chạy TRƯỚC MỖI commit (PLAYBOOK P10 bước 3).

Quét 2 lớp:
  1. Cây làm việc (file track + chưa track, loại node_modules/dist) — mọi mẫu phải 0 hit
     trong CODE/DATA của dự án (packages/, apps/, *.md ở gốc).
  2. TOÀN BỘ lịch sử git (git grep trên mọi commit) — phát hiện key từng vào lịch sử
     (bài học đợt 10: quét trước commit từng chỉ quét file mới của đợt nên bỏ sót file cũ).

Mẫu: Google API key `AIza…` (39 ký tự) · OAuth client ID `…apps.googleusercontent.com` ·
khóa riêng/service account (`BEGIN (RSA )?PRIVATE KEY`, `"type": "service_account"`) ·
token/mật khẩu chữ thường trong code (`password|secret|token|api_key` kèm `=`/`:`).

Quy tắc xếp loại:
  · Hit trong `docs/tham-khao/raw/**` (trang web đã lưu nguyên văn) → LIỆT KÊ, không lỗi
    (nhận diện công khai của CHỦ TRANG gốc — xem HANDBOOK §7 "Dữ liệu & trích dẫn" và SOURCES §0).
  · Hit ở chỗ khác → LỖI (thoát 1) — phải bỏ khỏi commit (không `git add` file đó).

Chạy:  python3 -I packages/engine/scripts/quet-bi-mat.py
"""
import os
import re
import subprocess
import sys

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))

CAC_MAU = [
    ('Google API key AIza', re.compile(r'AIza[0-9A-Za-z_\-]{35}')),
    ('OAuth client ID Google', re.compile(r'\d{4,}-[0-9a-z]{32}\.apps\.googleusercontent\.com')),
    ('Khóa riêng / service account', re.compile(r'BEGIN (?:RSA )?PRIVATE KEY|"type"\s*:\s*"service_account"')),
    ('Token/mật khẩu trong code', re.compile(r'(?i)\b(password|passwd|secret|api[_-]?key|token)\b\s*[:=]\s*["\']?[^\s"\']{8,}')),
]
LOAI_TRAI_PHEP = ('/raw/',)  # thư mục bằng chứng nguyên văn — hit ở đây chỉ liệt kê


def goi_git(*args):
    return subprocess.run(['git', '-C', GOC, *args], capture_output=True, text=True).stdout


def main():
    loi = []
    liet_ke_raw = []

    # 1) cây làm việc (kể cả chưa track, loại node_modules/dist/.git)
    ket_qua = subprocess.run(['grep', '-rnI', '-e', 'AIza', '-e', 'googleusercontent.com',
                              '-e', 'PRIVATE KEY', '-e', 'service_account', '-e', 'api_key',
                              '-e', 'password', '-e', 'secret', '.', GOC],
                             capture_output=True, text=True,
                             env={**os.environ, 'GREP_OPTIONS': ''})
    bo_qua = ('/node_modules/', '/dist/', '/.git/', '__pycache__')
    for dong in ket_qua.stdout.split('\n'):
        if not dong:
            continue
        duong = dong.split(':', 1)[0]
        dd = duong.replace(GOC + '/', '').lstrip('./')
        if any(x in '/' + dd for x in bo_qua) or dd.startswith('node_modules/'):
            continue
        if any(dd.startswith('docs/tham-khao/' + x.strip('/')) or ('/' + x.strip('/') + '/') in '/' + dd for x in LOAI_TRAI_PHEP):
            for ten, mau in CAC_MAU:
                if mau.search(dong):
                    liet_ke_raw.append((dd, ten))
                    break
            continue
        if dd == 'packages/engine/scripts/quet-bi-mat.py':
            continue   # chính script quét — docstring nhắc mẫu để ghi chú, không phải bí mật
        for ten, mau in CAC_MAU:
            if mau.search(dong):
                # tài liệu (.md) nhắc MẪU (đang trong backtick làm ví dụ) thì bỏ qua
                if dd.endswith('.md') and ('AIza[0-9A-Za-z' in dong or 'apps\\.googleusercontent' in dong or 'PRIVATE KEY' in dong):
                    break
                loi.append((dd, ten, dong[:130]))
                break

    # 2) toàn lịch sử git
    cac_commit = goi_git('rev-list', '--all').split()
    da_bao = set()
    for ten, mau in CAC_MAU:
        for commit in cac_commit:
            ket = goi_git('grep', '-nI', '-E', mau.pattern, commit)
            for dong in ket.split('\n'):
                if not dong:
                    continue
                sha, duong = dong.split(':', 1)[0], dong.split(':', 2)[1]
                if any(x in '/' + duong for x in LOAI_TRAI_PHEP):
                    continue
                if (sha[:8], duong) in da_bao:
                    continue
                da_bao.add((sha[:8], duong))
                # script quét/tài liệu nhắc mẫu làm ví dụ thì bỏ qua
                if duong == 'packages/engine/scripts/quet-bi-mat.py' or (duong.endswith('.md') and ('AIza[0-9A-Za-z' in dong or 'apps\\.googleusercontent' in dong)):
                    continue
                loi.append((duong + f' @ {sha[:8]}', ten, dong.split(':', 2)[2][:110]))

    print(f'Quét {len(cac_commit)} commit × {len(CAC_MAU)} mẫu + cây làm việc.')
    if liet_ke_raw:
        print(f'\n— {len(liet_ke_raw)} hit trong raw/ (bên thứ ba, GIỮ NGUYÊN theo phương án A):')
        da = sorted(set(liet_ke_raw))
        for dd, ten in da[:12]:
            print(f'   · {dd} — {ten}')
        if len(da) > 12:
            print(f'   … và {len(da) - 12} dòng nữa')
    if loi:
        print(f'\nLỖI: {len(loi)} — có bí mật NGOÀI raw/ (bỏ khỏi commit hoặc đổi key!):')
        for dd, ten, ctx in loi[:20]:
            print(f'   ✗ {dd} — {ten}\n     {ctx}')
        return 1
    print('SẠCH: không có bí mật nào trong code/data của dự án và toàn lịch sử git.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
