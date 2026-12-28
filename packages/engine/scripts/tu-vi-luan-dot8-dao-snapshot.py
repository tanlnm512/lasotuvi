#!/usr/bin/env python3
"""Đợt 8B — ghi "đáp án" oracle cho test so sánh bản TypeScript của luận giải theo giờ sinh (《紫微斗數》續道藏本).

Dùng lại đúng ChartInput của 11 mẫu trong tests/fixtures/luan-giai-dot7/bo-mau.json (không cần dựng lá số: oracle chỉ đọc giờ sinh),
chạy tu-vi-luan-dot8-dao-oracle.py, ghi tests/fixtures/luan-giai-dot8-dao/<ten>.oracle.json kèm sha256 của data.
Test (tests/luan-giai-tu-vi-dot8-dao.kiem.test.ts) so kết quả src/engine/luan-giai-tu-vi-dot8-dao.ts với file này.

Chạy:  python3 -I packages/engine/scripts/tu-vi-luan-dot8-dao-snapshot.py
"""
import hashlib
import importlib.util
import json
import os

GOC = '/Users/tanle/Projects/tu-binh'
THU_MUC_MAU = os.path.join(GOC, 'packages', 'engine', 'tests', 'fixtures', 'luan-giai-dot7')
THU_MUC = os.path.join(GOC, 'packages', 'engine', 'tests', 'fixtures', 'luan-giai-dot8-dao')
DATA = os.path.join(GOC, 'packages', 'engine', 'data', 'tu-vi', 'luan-giai-dot8-dao.json')


def _nạp(name, file_name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(GOC, 'packages', 'engine', 'scripts', file_name))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    oracle = _nạp('oracle_dot8dao', 'tu-vi-luan-dot8-dao-oracle.py')
    bo = json.load(open(os.path.join(THU_MUC_MAU, 'bo-mau.json'), encoding='utf-8'))['mau']
    os.makedirs(THU_MUC, exist_ok=True)
    sha = hashlib.sha256(open(DATA, 'rb').read()).hexdigest()
    for m in bo:
        lsv = {'input': m['input']}
        kq = oracle.chay(lsv)
        ten_file = os.path.join(THU_MUC, m['ten'] + '.oracle.json')
        json.dump({'ten': m['ten'], 'input': m['input'], 'sha256Data': sha, 'ketQua': kq}, open(ten_file, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        open(ten_file, 'a', encoding='utf-8').write('\n')
        print(f"{m['ten']:16s} giờ {kq['gioSinh']:2d} → {kq['chiGio']:5s} · thoiKe {[x['id'] for x in kq['thoiKe']]} · menhTinhGio {len(kq['menhTinhGio'])} đoạn")
    print(f'đã ghi {len(bo)} file oracle · sha256 data {sha[:12]}…')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
