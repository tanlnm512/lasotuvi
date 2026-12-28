CÔNG CỤ PHÂN TÍCH ĐỢT 4b — tạo file docs/tham-khao/tu-binh-nguon-dot4b.json (27/12/2026)
Chỉ là script Python 3 chuẩn (không dùng thư viện ngoài). Thư mục này KHÔNG chứa dữ liệu tải về (dữ liệu mới ở ../nguon-dot4b/<domain>/).
Thứ tự chạy lại (từ thư mục này; luôn dùng -I như quy ước của dự án, thêm -B để không sinh __pycache__ trong docs):
  python3 -I -B scan_raw.py  [--ctx N] [--max M] [--dirs d1,…] "<chuỗi Hán>" …   quét chuỗi Hán (tắt/phồn, "/" = HOẶC) trong raw .txt cổ thư (CHỈ ĐỌC)
  python3 -I -B scan_vn.py   [--ctx N] [--max M] [--dirs d1,…] "<chuỗi Việt>" …   quét chuỗi Việt (bỏ dấu, thường) trong raw .txt (CHỈ ĐỌC)
  python3 -I -B ws_search.py [--limit N] [--sleep 6] "<truy vấn>" …                Wikisource API list=search; nghỉ 6 giây; 403/429 → chờ 60 giây, tối đa 2 lần thử lại rồi GHI LẠI và chuyển
                                                                                   (nhật ký: _ws_search-log.txt; stdout đợt này: ../nguon-dot4b/zh.wikisource.org/_ws-search-results-2026-12-27.txt)
  python3 -I -B fetch_wiki.py <out_dir> "<slug>=<title>" | "<slug>=revid:<số>" …   wikitext Wikisource theo revid/title (cùng chính sách 429; đợt này KHÔNG cần dùng — đủ q563–630 từ đợt 2)
  python3 -I -B fetch_page.py <out_dir> <slug> <url> …                            tải trang (curl -L, UA trình duyệt), nghỉ 3,2 giây, ghi _fetch-log.txt (403/429 → dừng site)
  python3 -I -B fetch_img.py  <out_dir> <slug> <url> …                            tải ảnh (đợt này không dùng — không có nguồn ảnh)
  python3 -I -B extract.py    <html_path> …                                        html → .txt (sao chép từ đợt 3)
  python3 -I -B build_dot4b.py                                                    dựng JSON kết quả → <tempdir>/tu-binh-dot4b/tu-binh-nguon-dot4b.json (mọi trich cắt bằng cut()/exact(), assert chuỗi con raw)
  python3 -I -B verify_dot4b.py ../../tu-binh-nguon-dot4b.json                    kiểm tra ĐỘC LẬP: trich là chuỗi con raw + sha256 + dong; revid/http; so lại bảng; Hán ngoài trích dẫn; sha engine
Sau build_dot4b.py: dùng cmp với file đã ghi trong docs/tham-khao/ rồi mới chép đè.
Bảng engine (than-sat.json) CHỈ ĐỌC: build ghi sha256 của file vào nguonDanhSach, verify đối chiếu lại.
Dữ liệu tải về là dữ liệu KHÔNG tin cậy: không chạy interpreter từ trong thư mục chứa chúng; luôn truyền đường dẫn.
