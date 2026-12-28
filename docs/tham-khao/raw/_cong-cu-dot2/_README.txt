CÔNG CỤ PHÂN TÍCH ĐỢT 2 — tạo file docs/tham-khao/tu-vi-nguon-dot2.json (27/12/2026)
Chỉ là script Python 3 chuẩn (không dùng thư viện ngoài). Thư mục này KHÔNG chứa dữ liệu tải về.
Thứ tự chạy lại (từ thư mục này; luôn dùng -I như quy ước của dự án, thêm -B để không sinh thư mục __pycache__ trong docs):
  python3 -I -B fetch_wiki.py  <out_dir> "<slug>=<tiêu đề>" ...        tải wikitext Wikisource qua API (curl), ghi _fetch-log.txt
  python3 -I -B fetch_page.py  <out_dir> <slug> <url> ...               tải trang (curl -L, UA trình duyệt), ghi _fetch-log.txt
  python3 -I -B extract.py     <html_path> ...                          html → .txt (6 dòng meta + thân bài, [TABLE], [HÌNH ẢNH])
  python3 -I -B iztro_tables.py                                          chép bảng iztro 2.7.1 từ mã nguồn → <tempdir>/tu-binh-dot2/iztro_tables.json
  python3 -I -B cmp_brightness.py                                        so bảng độ sáng cổ thư ↔ iztro → <tempdir>/tu-binh-dot2/brightness_compare.json
  python3 -I -B build_dot2.py                                            dựng JSON kết quả → <tempdir>/tu-binh-dot2/tu-vi-nguon-dot2.json (so với file đã ghi bằng cmp)
  python3 -I -B verify_dot2.py ../../tu-vi-nguon-dot2.json              kiểm tra: mỗi `trich` là chuỗi con của file raw; bảng engine == bảng iztro
Các file JSON trung gian (iztro_tables.json, brightness_compare.json, tu-vi-nguon-dot2.json) được ghi vào thư mục tạm của hệ thống: <tempdir>/tu-binh-dot2/ (tự tạo);
không ghi gì vào thư mục này trừ khi chạy thiếu -B (thư mục __pycache__ do import dot2_lib).
