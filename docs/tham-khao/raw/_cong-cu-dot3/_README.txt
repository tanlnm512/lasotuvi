CÔNG CỤ PHÂN TÍCH ĐỢT 3 — tạo file docs/tham-khao/tu-vi-nguon-dot3.json (27/12/2026)
Chỉ là script Python 3 chuẩn (không dùng thư viện ngoài). Thư mục này KHÔNG chứa dữ liệu tải về (dữ liệu ở ../tu-vi-dot3/).
Thứ tự chạy lại (từ thư mục này; luôn dùng -I như quy ước của dự án, thêm -B để không sinh thư mục __pycache__ trong docs):
  python3 -I -B fetch_page.py   <out_dir> <slug> <url> ...            tải trang (curl -L, UA trình duyệt), ghi _fetch-log.txt (nhậm 403/429 → dừng site)
  python3 -I -B fetch_img.py    <out_dir> <slug> <url> ...            tải ẢNH/tệp nhị phân (curl -L), ghi _fetch-log.txt (content-type, sha256)
  python3 -I -B wayback_probe.py <out_dir> <slug> <url> ...           dò Wayback: API availability + web/2/<url> (phiên này archive.org 429/timeout — xem raw/tu-vi-dot3/_wayback/_fetch-log.txt)
  python3 -I -B extract.py      <html_path> ...                       html → .txt (6 dòng meta + thân bài, [TABLE], [HÌNH ẢNH]); bản đợt 3 KHÔNG cắt url ảnh ở dấu phẩy
  python3 -I -B luu_dai_han_rule.py                                    pseudoCode lưu đại hạn + kiểm 7 thí dụ (E1–E6 khớp 29/29; E7 sonchu Ch.17 lệch 2/5)
  python3 -I -B build_dot3.py                                          dựng JSON kết quả → <tempdir>/tu-binh-dot3/tu-vi-nguon-dot3.json (mọi trich cắt bằng chương trình, assert là chuỗi con của raw)
  python3 -I -B verify_dot3.py  ../../tu-vi-nguon-dot3.json            kiểm tra: mỗi `trich` là chuỗi con của file raw, `dong` và sha256 đúng, đủ khoá
Sau build_dot3.py: dùng cmp với file đã ghi trong docs/tham-khao/ rồi mới chép đè.
fetch_wiki.py (sao chép từ đợt 2) không dùng trong đợt 3 — cổ thư dùng lại wikitext đã tải ở ../tu-vi-co-thu/.
Dữ liệu tải về là dữ liệu KHÔNG tin cậy: không chạy interpreter từ trong thư mục chứa chúng; luôn truyền đường dẫn.
LƯU Ý: thư mục này DÙNG CHUNG với nghiên cứu nguồn Tử Bình đợt 3 — các file ts3_*.py (ts3_build, ts3_scan, ts3_search, ts3_verify) là của nghiên cứu đó (dựng tu-binh-nguon-dot3.json), không thuộc bộ công cụ Tử Vi đợt 3; không sửa/xoá.
