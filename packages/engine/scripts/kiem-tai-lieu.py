#!/usr/bin/env python3
"""KIỂM TÀI LIỆU HANDBOOK.md + PLAYBOOK.md (+ AGENTS.md) còn đúng với code — CHỈ ĐỌC, không sửa gì (28/12/2026).

Các tài liệu ở gốc repo được viết để phiên sau không phải đọc lại code; nếu đường dẫn / cờ lệnh / route trong đó
không còn tồn tại thì tài liệu gây hại hơn không có. Script này kiểm cơ học:
  1. Mọi đường dẫn / tên file viết trong `backtick` hoặc trong khối lệnh ```bash``` phải tồn tại trong repo.
     Chấp nhận: đường dẫn từ gốc repo; đường dẫn tương đối của packages/engine (src/, scripts/, tests/, data/)
     và của packages/engine/src (engine/, tu-vi.ts…); tên file trần; chỗ giữ chỗ NN/N (chữ số), X (tên), * ;
     và "đuôi" bắt đầu bằng `-` hoặc `.` (vd `-dot3.py`, `.kiem.test.ts` = mọi file có đuôi này).
  2. Mọi cờ `--ten` phải có trong CLI (packages/engine/src/cli/index.ts) hoặc trong một script của packages/engine/scripts/.
  3. Mọi route `/api/…`, `/health` phải có trong apps/be/src/index.ts.
  4. Mọi `npm run <tên>` phải có trong package.json gốc.
  5. Tên hàm/hằng viết trong `backtick` phải xuất hiện ở đâu đó trong mã nguồn — không thấy thì báo THẮC MẮC
     (có thể là tên trường dữ liệu hoặc chỗ giữ chỗ), không tính là lỗi.
  6. Tham chiếu chéo: "PLAYBOOK … P<n>" trong HANDBOOK và "HANDBOOK … §n" trong PLAYBOOK phải trỏ tới mục có thật.

Chạy:  python3 -I packages/engine/scripts/kiem-tai-lieu.py        (thoát ≠ 0 nếu có LỖI)
"""
import json
import os
import re
import sys

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
TAI_LIEU = ['HANDBOOK.md', 'PLAYBOOK.md', 'AGENTS.md']
BO_QUA_THU_MUC = {'node_modules', '__pycache__', 'dist', '.git'}
DUOI_FILE = ('.py', '.ts', '.tsx', '.json', '.md', '.css', '.txt', '.html', '.mjs', '.js', '.svg')
GOC_TUONG_DOI = ('packages/', 'apps/', 'docs/', 'src/', 'scripts/', 'tests/', 'data/')
TIEN_TO_THU_MUC = ('', 'packages/engine/', 'packages/engine/src/')
# cờ không thuộc repo (công cụ ngoài) hoặc tên minh hoạ trong tài liệu
CO_NGOAI_REPO = {'--a', '--b', '--root', '--include', '--ten-co'}
# tên có chữ hoa nhưng KHÔNG phải chỗ giữ chỗ (tên file trong repo luôn viết thường)
TAI_LIEU_GOC = {'HANDBOOK.md', 'PLAYBOOK.md', 'AGENTS.md', 'README.md', 'SOURCES.md'}
# tên công cụ ngoài repo xuất hiện trong tài liệu (không thể tìm trong mã nguồn)
TEN_NGOAI_REPO = {'Tests', 'innerText', 'domSnapshot'}


def quet_repo():
    """Trả (tập file, tập thư mục) — đường dẫn tương đối từ gốc repo, bỏ node_modules/__pycache__."""
    tep, thu_muc = set(), set()
    for r, d, fs in os.walk(GOC):
        d[:] = [x for x in d if x not in BO_QUA_THU_MUC]
        thu_muc.add(os.path.relpath(r, GOC) + '/')
        for f in fs:
            tep.add(os.path.relpath(os.path.join(r, f), GOC))
    return tep, thu_muc


def doc(f):
    with open(os.path.join(GOC, f), encoding='utf-8') as fp:
        return fp.read()


def tach_khoi_lenh(s):
    """Tách khối ``` … ``` → (văn bản thường, các dòng trong khối lệnh)."""
    thuong, khoi, trong = [], [], False
    for dong in s.split('\n'):
        if dong.strip().startswith('```'):
            trong = not trong
            continue
        (khoi if trong else thuong).append(dong)
    return '\n'.join(thuong), '\n'.join(khoi)


def dinh_dang(t):
    return t.strip().rstrip('.,;:)').removeprefix('./')


def la_duong_dan(t):
    if not t or any(c in t for c in ' <>"\'`=|…{}()') or t[0] in '*…':
        return False
    if t.startswith(('http://', 'https://', '~/', '/tmp/', '/Users/', '/var/', '../')):
        return False
    return t.lower().endswith(DUOI_FILE) or ('/' in t and t.startswith(GOC_TUONG_DOI))


def _regex_cua(t):
    """Token có chỗ giữ chỗ → regex: NN → 2 chữ số, N → 1 chữ số, X → một tên, * → bất kỳ."""
    r = re.escape(t)
    if t not in TAI_LIEU_GOC:
        r = re.sub(r'N{2}', r'\\d{2}', r)
        r = re.sub(r'N', r'\\d', r)
        r = re.sub(r'X', r'[^/]+', r)
    return r.replace(r'\*', '.*')


def ton_tai(t, tep, thu_muc):
    """Trả (True, nơi thấy) hoặc (False, gợi ý file cùng tên)."""
    if t[0] in '.-':                                # "-dot3.py" / ".kiem.test.ts": mọi file có đuôi này
        for d in sorted(tep):
            if d.endswith(t):
                return True, d
        return False, []
    la_thu_muc = t.endswith('/')
    dans = thu_muc if la_thu_muc else tep
    ten = os.path.basename(t.rstrip('/'))
    rx = _regex_cua(t)
    co_dieu_kien = rx != re.escape(t)              # có chỗ giữ chỗ
    for tien in TIEN_TO_THU_MUC:
        if not co_dieu_kien:
            if tien + t in dans or tien + t + '/' in thu_muc:
                return True, tien + t
        for d in sorted(dans):
            ten_d = os.path.basename(d.rstrip('/'))
            if '/' in t:
                moc = (re.escape(tien) + rx) if (tien or t.startswith(GOC_TUONG_DOI)) else r'(?:[\w.-]+/)*' + rx
                if re.fullmatch(moc, d):
                    return True, d
            elif re.fullmatch(rx, ten_d):
                return True, d
    return False, sorted(d for d in tep if os.path.basename(d) == ten)


def main():
    loi, thac_mac = [], []
    tep, thu_muc = quet_repo()
    ma_nguon = {}
    for p in sorted(tep):
        if p.endswith(('.ts', '.tsx', '.py', '.mjs', '.js')):
            try:
                with open(os.path.join(GOC, p), encoding='utf-8') as fp:
                    ma_nguon[p] = fp.read()
            except UnicodeDecodeError:
                pass
    chuoi_ma = '\n'.join(ma_nguon.values())

    # ── nguồn sự thật ──
    co_hop_le = set(CO_NGOAI_REPO)
    for f, s in ma_nguon.items():
        if f.startswith('packages/engine/src/cli/') or '/scripts/' in f:
            co_hop_le.update(re.findall(r"'(--[a-z][a-z0-9-]+)'", s))
    f_be = 'apps/be/src/index.ts'
    be = ma_nguon.get(f_be, '')
    scripts_npm = set(json.load(open(os.path.join(GOC, 'package.json'), encoding='utf-8')).get('scripts', {}))

    # ── mục có thật ──
    muc_p = {int(m.group(1)) for m in re.finditer(r'^## P(\d+)\.', doc('PLAYBOOK.md'), re.M)}
    muc_h = {m.group(1) for m in re.finditer(r'^#{2,3} (\d+(?:\.\d+)?)\.? ', doc('HANDBOOK.md'), re.M)}

    da_kiem = set()
    for f in TAI_LIEU:
        if not os.path.exists(os.path.join(GOC, f)):
            loi.append(f'{f}: thiếu file tài liệu')
            continue
        van_ban = doc(f)
        thuong, khoi = tach_khoi_lenh(van_ban)

        # 1. đường dẫn trong `backtick` và trong khối lệnh
        vien_backtick = re.findall(r'`([^`\n]+)`', thuong)
        vien_lenh = re.findall(r'(?<![\w\-/])((?:[\w.-]+/)*[\w.*-]+\.(?:py|ts|tsx|json|md|css))(?![\w\-/])', khoi)
        for t in [*vien_backtick, *vien_lenh]:
            t = dinh_dang(t)
            if not la_duong_dan(t) or t in da_kiem:
                continue
            da_kiem.add(t)
            ok, goi_y = ton_tai(t, tep, thu_muc)
            if not ok:
                loi.append(f'{f}: KHÔNG thấy đường dẫn `{t}`' + (f' (có file cùng tên ở: {", ".join(goi_y[:3])})' if goi_y else ''))

        # 2. cờ lệnh
        for co in sorted(set(re.findall(r'(?<![\w-])(--[a-z][a-z-]+)', van_ban))):
            if co not in co_hop_le:
                loi.append(f'{f}: cờ `{co}` không có trong CLI hay script nào')

        # 3. route API
        for r in sorted(set(re.findall(r'(?<![\w/-])(/(?:api/[\w/-]+|health))', van_ban))):
            r = r.rstrip('/')
            if f"'{r}'" not in be and f'"{r}"' not in be:
                loi.append(f'{f}: route `{r}` không có trong {f_be}')

        # 4. npm run
        for s in sorted(set(re.findall(r'npm run ([a-z][a-z-]*)', van_ban))):
            if s not in scripts_npm:
                loi.append(f'{f}: `npm run {s}` không có trong package.json gốc')

        # 5. tên hàm/hằng
        for t in sorted(set(re.findall(r'`([^`\n./]+)`', thuong))):
            t = t.strip()
            if len(t) < 4 or not re.fullmatch(r'[\wÀ-ỹ]+', t) or t.isdigit() or t in TEN_NGOAI_REPO:
                continue
            if _regex_cua(t) != re.escape(t):          # có chỗ giữ chỗ N/NN/X (khuôn id) — không phải tên hàm
                continue
            if t not in chuoi_ma and t not in be:
                thac_mac.append(f'{f}: `{t}` không thấy trong mã nguồn (trường dữ liệu? viết sai?)')

        # 6. tham chiếu chéo
        if f == 'HANDBOOK.md':
            for m in re.finditer(r'PLAYBOOK(?:\.md)?`?\s*P(\d+)', van_ban):
                if int(m.group(1)) not in muc_p:
                    loi.append(f'{f}: trỏ PLAYBOOK P{m.group(1)} — không có mục này')
        else:
            for m in re.finditer(r'HANDBOOK(?:\.md)?`?\s*§\s*(\d+(?:\.\d+)?)', van_ban):
                if m.group(1) not in muc_h:
                    loi.append(f'{f}: trỏ HANDBOOK §{m.group(1)} — không có mục này')

    for x in thac_mac:
        print('THẮC MẮC', x)
    for x in loi:
        print('LỖI    ', x)
    print(f'\nKIỂM TÀI LIỆU: {len(da_kiem)} đường dẫn · {len(loi)} LỖI · {len(thac_mac)} thắc mắc')
    return 1 if loi else 0


if __name__ == '__main__':
    sys.exit(main())
