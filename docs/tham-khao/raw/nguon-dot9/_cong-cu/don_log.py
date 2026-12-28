#!/usr/bin/env python3
# Đợt 9 (R1) — dọn ../_fetch-log.txt:
#   · bỏ dòng của file không còn tồn tại;  · với file bị ghi nhiều dòng (trích lại .txt) chỉ giữ dòng khớp sha256 hiện tại;
#   · in danh sách file của R1 (mọi thư mục trừ thư mục của R2) chưa có dòng log, và dòng log có sha không khớp.
# Chạy: python3 -I -B don_log.py            (KHÔNG đụng file dữ liệu; chỉ ghi lại _fetch-log.txt)
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _log  # noqa: E402

THU_MUC_R2 = {'10return.com', 'ctcwri.org', 'raw.githubusercontent.com', '_cong-cu'}


def main():
    if not os.path.isfile(_log.LOG):
        print('chưa có log')
        return
    L = [l for l in open(_log.LOG, encoding='utf-8').read().split('\n') if l.strip()]
    theo_file = {}
    for l in L:
        p = dict(x.split('=', 1) for x in l.split('\t') if '=' in x[:40] and x.startswith(('url=', 'file=', 'http=', 'sha256=', 'ngay_tai=')))
        f = p.get('file')
        if f:
            theo_file.setdefault(f, []).append(l)
    giu, bo = [], []
    for f, ds in theo_file.items():
        duong = os.path.join(_log.TK, f)
        if not os.path.isfile(duong):
            bo += ds
            continue
        sha = _log.sha256_file(duong)
        dung = [l for l in ds if ('\tsha256=' + sha + '\t') in l]
        if dung:
            giu.append(dung[-1])
            bo += [l for l in ds if l != dung[-1]]
        else:
            giu.append(ds[-1])
            bo += ds[:-1]
            print('CẢNH BÁO sha không khớp (giữ dòng cuối):', f)
    # giữ thứ tự gốc theo dòng giữ lại
    tap = set(giu)
    moi = [l for l in L if l in tap]
    with open(_log.LOG, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(moi) + ('\n' if moi else ''))
    print(f'log: giữ {len(moi)} dòng · bỏ {len(bo)} dòng (trùng/file đã xoá)')
    for l in bo:
        print('  -', l.split('\t')[1] if '\t' in l else l)
    da_log = set(theo_file)
    thieu = []
    for goc, ds_t, ds_f in os.walk(_log.NGUON9):
        ten = os.path.relpath(goc, _log.NGUON9)
        if ten.split(os.sep)[0] in THU_MUC_R2 or ten == '.':
            continue
        for f in ds_f:
            if f.startswith('_') or f.endswith('.__h__'):
                continue
            rel = 'raw/nguon-dot9/' + os.path.relpath(os.path.join(goc, f), _log.NGUON9).replace(os.sep, '/')
            if rel not in da_log:
                thieu.append(rel)
    print('file R1 chưa có log:', thieu or 'không')


if __name__ == '__main__':
    main()
