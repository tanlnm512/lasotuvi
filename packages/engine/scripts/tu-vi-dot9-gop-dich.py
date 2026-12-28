#!/usr/bin/env python3
"""Đợt 9 A-2 — gộp các lô dịch của flash vào file nghiên cứu tu-vi-dot9-sach2-con-lai.json.

Đọc mọi lô /tmp/tu-binh-briefs/lot9-dich/lo-NN-dich.json (NN = 01…10):
  · cùng số phần tử và cùng thứ tự id với lô nguồn;
  · `dich` không rỗng, KHÔNG có chữ Hán ngoài ngoặc vuông `[nguyên văn: …]`;
  · ghi `dich` + `ghiChu` (nếu lô có — CÙNG KHÓA VỚI ĐỢT 8B, bản TS gắn `ghiChu` của data vào kết quả hiển thị) vào đúng đoạn.
Nội dung lô đã được phiên chính đọc duyệt → luôn ghi theo bản mới nhất của lô.
Sau khi đủ 1334/1334 đoạn có dich, in tổng kết và thoát 0; thiếu thì liệt kê lô còn thiếu (thoát 1 — lúc đó chưa chạy bước gộp vào data).
Tự kiểm cuối: mỗi ghi chú của lô nằm ở đúng đoạn, số ghi chú của file nghiên cứu = số ghi chú của lô.

Chạy:  python3 -I packages/engine/scripts/tu-vi-dot9-gop-dich.py
"""
import glob
import json
import os
import re
import sys

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
F_NGHIEN_CUU = os.path.join(GOC, 'docs', 'tham-khao', 'tu-vi-dot9-sach2-con-lai.json')
THU_MUC_LO = '/tmp/tu-binh-briefs/lot9-dich'


def main():
    r = json.load(open(F_NGHIEN_CUU, encoding='utf-8'))
    doan = {x['id']: x for x in r['doan']}
    da = [x for x in r['doan'] if x.get('dich')]
    so_dich_truoc = len(da)
    cac_lo = sorted(glob.glob(os.path.join(THU_MUC_LO, 'lo-*-dich.json')))
    if not cac_lo:
        print('chưa có lô nào')
        sys.exit(1)
    cho_duyet = []
    for f in cac_lo:
        nn = re.search(r'lo-(\d+)-dich', os.path.basename(f)).group(1)
        nguon = json.load(open(os.path.join(THU_MUC_LO, f'lo-{nn}-nguon.json'), encoding='utf-8'))
        ra_ = json.load(open(f, encoding='utf-8'))
        assert len(nguon) == len(ra_), (nn, 'lệch số lượng')
        for n_, b_ in zip(nguon, ra_):
            assert n_['id'] == b_['id'], (nn, n_['id'], b_['id'])
            d_ = b_.get('dich')
            assert isinstance(d_, str) and d_.strip(), (b_['id'], 'dich rỗng')
            khong = re.sub(r'\[[^\]]*\]', '', d_)
            assert not re.search(r'[\u3400-\u9fff]', khong), (b_['id'], 'còn chữ Hán ngoài ngoặc vuông')
            g_ = b_.get('ghiChu')
            cho_duyet.append((b_['id'], d_, g_ if isinstance(g_, str) and g_.strip() else None))
    bo_qua = 0
    for id_, dich, ghi in cho_duyet:
        if id_ not in doan:
            bo_qua += 1       # bản ghi là bản mẫu Wikisource đã bị loại khỏi file nghiên cứu
            continue
        x = doan[id_]
        x['dich'] = dich     # nội dung lô đã được phiên chính đọc duyệt — luôn ghi theo bản mới nhất
        # Phải gắn ghi chú TRONG vòng lặp, đúng đoạn của nó. Đợt 9 từng để khối này thụt lề ra ngoài vòng lặp:
        # chỉ lô 01 có ghi chú, 239 ghi chú của lô 02–10 bị mất mà audit không thấy (data và file nghiên cứu cùng thiếu).
        x.pop('dichGhiChu', None)      # khóa đặt nhầm tên ở lần chạy trước — ghi chú phải là `ghiChu` như đợt 8B
        if ghi:
            x['ghiChu'] = ghi
        else:
            x.pop('ghiChu', None)      # lô mới nhất không còn ghi chú thì gỡ (chạy lại được)
    if bo_qua:
        print(f'bỏ qua {bo_qua} bản ghi bản mẫu Wikisource (missing image / PD-old)')
    json.dump(r, open(F_NGHIEN_CUU, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # tự kiểm: mỗi ghi chú của lô nằm ở đúng đoạn; số ghi chú của file nghiên cứu = số ghi chú của lô
    so_ghi_lo = sum(1 for _, _, g_ in cho_duyet if g_)
    for id_, dich, ghi in cho_duyet:
        if id_ in doan:
            assert doan[id_].get('dich') == dich and doan[id_].get('ghiChu') == ghi, (id_, 'dich/ghi chú lệch đoạn')
    so_ghi_sau = sum(1 for x in r['doan'] if x.get('ghiChu'))
    assert so_ghi_sau == so_ghi_lo, f'số ghi chú trong file nghiên cứu ({so_ghi_sau}) khác số ghi chú của lô ({so_ghi_lo})'
    assert not any('dichGhiChu' in x for x in r['doan']), 'còn khóa dichGhiChu (đặt nhầm tên — phải là ghiChu)'
    so_dich_sau = sum(1 for x in r['doan'] if x.get('dich'))
    print(f'đã gộp {len(cho_duyet)} dich + {so_ghi_sau} ghiChu từ {len(cac_lo)} lô · trước {so_dich_truoc} → sau {so_dich_sau}/{len(r["doan"])} đoạn')
    if so_dich_sau < len(r['doan']):
        thieu = [x['id'] for x in r['doan'] if not x.get('dich')]
        print(f'CÒN THIẾU {len(thieu)} đoạn — chưa chạy bước gộp vào data')
        sys.exit(1)
    print('ĐỦ 100% — có thể chạy bo-sung-tu-vi-dot9-sach2.py')


if __name__ == '__main__':
    main()
