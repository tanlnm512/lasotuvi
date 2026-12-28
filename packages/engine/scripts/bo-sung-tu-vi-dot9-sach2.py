#!/usr/bin/env python3
"""Đợt 9 A-2 — gộp phần còn lại đã dịch của 《紫微斗數》續道藏本 vào data/tu-vi/luan-giai-dot8-dao.json.

Điều kiện: mọi 1334 đoạn của docs/tham-khao/tu-vi-dot9-sach2-con-lai.json đã có dich (tu-vi-dot9-gop-dich.py in ĐỦ 100%).
Mỗi đoạn vào data với:
  · nhom: 'D.thamKhao' (論次序 · 推論生歲掌法 · 太乙金井局 — tham khảo) | 'D.han' (精粹限歌斷 · 限數斷歌 · ○運限定論 · 骨肉三局賦);
  · trich nguyên văn đúng dòng bản thảo (đối chiếu lại từng đoạn, kèm assert) + dich của lô đã duyệt + ghiChu nếu có
    (nguyên văn khó đọc, cách hiểu tạm — CÙNG KHÓA `ghiChu` VỚI ĐỢT 8B: bản TS gắn ghiChu của data vào kết quả hiển thị);
  · tenMucViet theo bảng dưới; KHÔNG suy thêm nội dung.
Engine hiển thị phần này là THAM KHẢO (không tính): nhóm `sach2` trong kết quả dot8-dao, xếp theo tenMuc giữ thứ tự sách.
Chạy lại được: xoá các đoạn dz9_ cũ rồi nạp lại; `source` / `note` của data gỡ phần đợt 9 của lần chạy trước rồi nối MỘT lần.

Chạy:  python3 -I packages/engine/scripts/bo-sung-tu-vi-dot9-sach2.py
"""
import hashlib
import json
import os
import re
import sys

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
F_NC = os.path.join(GOC, 'docs', 'tham-khao', 'tu-vi-dot9-sach2-con-lai.json')
F_DL = os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'luan-giai-dot8-dao.json')
F_RAW_KHOI = 'raw/tu-vi-co-thu/zi-wei-dou-shu.wiki.txt'

TEN_MUC_VIET = {
    '論次序': 'Luận thứ tự luận số',
    '推論生歲掌法': 'Phép suy năm sinh trên bàn tay',
    '精粹限歌斷': 'Ca luận hạn (mở đầu)',
    '限數斷歌': 'Ca đoán số hạn',
    '○運限定論': 'Luận vận hạn',
    '太乙金井局陰陽玄妙論': 'Luận Thái Ất Kim Tỉnh cục (bảng hình không có văn giải)',
    '骨肉三局賦': 'Phú Cốt Nhục Tam Cục',
}
NHOM_MUC = {'論次序': 'D.thamKhao', '推論生歲掌法': 'D.thamKhao', '太乙金井局陰陽玄妙論': 'D.thamKhao',
            '精粹限歌斷': 'D.han', '限數斷歌': 'D.han', '○運限定論': 'D.han', '骨肉三局賦': 'D.han'}
# Phần đợt 9 nối vào `source` / `note` của data. Dấu hiệu đầu dùng để gỡ phần của lần chạy trước (chạy lại không nhân đôi).
DAU_NGUON_9 = ' · ĐỢT 9 ('
DAU_GHI_CHU_9 = ' Đợt 9:'
GHI_NGUON_9 = (DAU_NGUON_9 + '28/12/2026): phần còn lại của sách (dòng 11–74, 335–3111 — 論次序 / 推論生歲掌法 / 精粹限歌斷 / 限數斷歌 / '
               '○運限定論 / 太乙金井局 / 骨肉三局賦), cắt máy scripts/tu-vi-dot9-cat-con-lai.py → file nghiên cứu tu-vi-dot9-sach2-con-lai.json, '
               'dịch theo lô (bộ kiểm duyệt: tu-vi-dot9-gop-dich.py, chính sách trich đúng dòng bản thảo như đợt 8). Nhóm mới: D.thamKhao (tham khảo) / D.han (ca luận hạn) — '
               'engine hiển thị THAM KHẢO, không tính.')


def main():
    nc = json.load(open(F_NC, encoding='utf-8'))
    thieu = [x['id'] for x in nc['doan'] if not x.get('dich')]
    if thieu:
        print(f'còn {len(thieu)} đoạn chưa dịch (vd. {thieu[:5]}) — chạy tu-vi-dot9-gop-dich.py cho đủ trước')
        sys.exit(1)
    dl = json.load(open(F_DL, encoding='utf-8'))
    raw = open(os.path.join(GOC, 'docs', 'tham-khao', F_RAW_KHOI), encoding='utf-8').read()
    dong_raw = raw.split('\n')
    sha_raw = hashlib.sha256(raw.encode('utf-8')).hexdigest()
    assert sha_raw == nc['nguon']['dz']['sha256'], 'bản thảo đã đổi — chạy lại tu-vi-dot9-cat-con-lai.py'

    da_truoc = len(dl['doan'])
    # chạy lại được: xoá các đoạn dz9_ cũ (nếu có) rồi nạp lại từ file nghiên cứu
    for k_ in [k for k in dl['doan'] if k.startswith('dz9_')]:
        del dl['doan'][k_]
    vt_goc = {k: i for i, k in enumerate(dl['doan'])}     # thứ tự gốc của 43 đoạn cũ (= thứ tự sách của đợt 8B) — phải giữ nguyên
    for x in nc['doan']:
        assert x['id'] not in dl['doan'], (x['id'], 'trùng id')
        # đối chiếu lại: trich phải là nối các dòng khai báo của chính bản thảo
        gh = re.sub(r'\s+', '', ''.join(dong_raw[k - 1] for k in x['dòng']))
        assert re.sub(r'\s+', '', x['trich']) == gh, (x['id'], 'trich lệch bản thảo')
        assert x['raw'] == F_RAW_KHOI and x['sha256'] == sha_raw
        dich = x['dich']
        khong = re.sub(r'\[[^\]]*\]', '', dich)
        assert not re.search(r'[\u3400-\u9fff]', khong), (x['id'], 'dịch còn chữ Hán ngoài ngoặc vuông')
        dl['doan'][x['id']] = {
            'nhom': NHOM_MUC[x['tenMuc']],
            'tenMuc': x['tenMuc'],
            'tenMucViet': TEN_MUC_VIET[x['tenMuc']],
            'nguonTrich': x['nguonTrich'],
            'dong': x['dong'],
            'dòng': x['dòng'],
            'sha256': x['sha256'],
            'raw': x['raw'],
            'trich': x['trich'],
            'dich': dich,
            **({'ghiChu': x['ghiChu']} if x.get('ghiChu') else {}),
        }
    # thứ tự: 43 đoạn cũ GIỮ ĐÚNG thứ tự gốc trong file (thứ tự sách), các đoạn dz9_ mới thêm sau cùng theo id
    # (thứ tự cắt = thứ tự sách); dz9_ đúng SỐ (dz9_g_999 phải đứng trước dz9_g_1000 — sort chuỗi thường làm lệch).
    # Không sort chuỗi toàn bộ: sẽ xáo các đoạn cũ (dz_m_丑… đứng trước dz_m_子) ra khỏi thứ tự sách.
    def _khoa_id(kv):
        id_ = kv[0]
        m_ = re.fullmatch(r'dz9_([a-g])_(\d+)', id_)
        if m_ is None:
            assert not id_.startswith('dz9_'), (id_, 'id dz9_ lạ')
            return (False, vt_goc.get(id_, 0), '', 0, id_)
        return (True, 0, m_.group(1), int(m_.group(2)), id_)

    dl['doan'] = dict(sorted(dl['doan'].items(), key=_khoa_id))
    dl.setdefault('mauChuDe', {})
    dl['mauChuDe']['sach2'] = '{muc} — phần còn lại của sách (tham khảo)'
    # nguồn / ghi chú của data: gỡ phần đợt 9 của lần chạy trước rồi nối MỘT lần — chạy lại không nhân đôi.
    # (Đợt 9 từng chạy 4 lần → chuỗi đợt 9 lặp 4 lần trong source/note mà không lớp kiểm nào thấy.)
    so_ghi = sum(1 for x in nc['doan'] if x.get('ghiChu'))
    dl['source'] = dl['source'].split(DAU_NGUON_9)[0] + GHI_NGUON_9
    dl['note'] = str(dl.get('note', '')).split(DAU_GHI_CHU_9)[0].rstrip() + (
        f" Đợt 9: {len(nc['doan'])} đoạn tham khảo (đã bỏ 2 bản mẫu Wikisource), {so_ghi} đoạn có ghiChu (nguyên văn khó đọc, "
        'cách hiểu tạm — ghi khi dịch theo lô); 太乙金井局 là bảng hình không có văn giải trong bản thảo — không tính.')
    json.dump(dl, open(F_DL, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"ghi {os.path.relpath(F_DL, GOC)}: {da_truoc} → {len(dl['doan'])} đoạn "
          f"(thamKhao mới {sum(1 for x in nc['doan'] if NHOM_MUC[x['tenMuc']] == 'D.thamKhao')}, hạn mới {sum(1 for x in nc['doan'] if NHOM_MUC[x['tenMuc']] == 'D.han')}), "
          f"{so_ghi} ghiChu")


if __name__ == '__main__':
    main()
