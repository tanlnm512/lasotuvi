// Đợt 11 (28/12/2026) — khuyến nghị của một đoạn luận theo tone + nhóm chủ đề.
//
// METHOD-HEURISTIC — các câu dưới đây là MẪU CỐ ĐỊNH do người lập bảng đặt tay, KHÔNG trích
// từ cổ thư nào (không phải bản dịch tham khảo): hàm chỉ CHỌN câu từ bảng theo tone
// (cát/hung/trung) và nhóm chủ đề dò từ khóa trong chuDe (tài lộc / tình duyên / sự nghiệp /
// sức khỏe / chung), không sinh câu tự do, không suy luận từ nguyên văn Hán.
// Mỗi chuỗi trả ra là tiếng Việt thuần — hàm còn LỌC BỎ bất kỳ chuỗi còn chứa chữ Hán trước
// khi trả (phòng hộ cho lúc bảng được sửa sau này); bảng rỗng cục bộ thì lùi về ô 'chung'.
// Thuần tất định: không Date, không ngẫu nhiên — cùng đầu vào luôn cho cùng đầu ra.

export type ToneKhuyenNghi = 'cat' | 'hung' | 'trung';

/** Nhóm chủ đề khuyến nghị — dò từ khóa trong chuDe, không dò được thì 'chung' */
export type NhomChuDeKhuyenNghi = 'tai-loc' | 'tinh-duyen' | 'su-nghiep' | 'suc-khoe' | 'chung';

/** Từ khóa dò nhóm chủ đề: duyệt theo thứ tự mảng, chuDe trùng nhiều nhóm thì lấy nhóm đầu tiên */
const TU_KHOA_NHOM: Array<{ nhom: NhomChuDeKhuyenNghi; tuKhoa: string[] }> = [
  {
    nhom: 'tai-loc',
    tuKhoa: ['tài lộc', 'tài vận', 'tài phúc', 'tài khí', 'tài sản', 'tiền tài', 'của cải', 'phú quý', 'lộc'],
  },
  {
    nhom: 'tinh-duyen',
    tuKhoa: ['tình duyên', 'hôn nhân', 'vợ chồng', 'tình cảm', 'đào hoa', 'gia đạo', 'duyên'],
  },
  {
    nhom: 'su-nghiep',
    tuKhoa: ['sự nghiệp', 'công danh', 'quan lộ', 'công việc', 'thăng tiến', 'thi cử', 'học hành', 'nghiệp'],
  },
  {
    nhom: 'suc-khoe',
    tuKhoa: ['sức khỏe', 'khỏe mạnh', 'khỏe', 'bệnh', 'tật'],
  },
];

/**
 * Bảng mẫu câu cố định: 3 tone × 5 nhóm chủ đề, mỗi ô 2 câu (hàm trả 2–4 câu nên cắt tối đa 4).
 * Quy ước đầu câu: cát → "Nên tận dụng…", hung → "Nên thận trọng…/Nên tránh…", trung → "Giữ thế…".
 */
const BANG_MAU: Record<ToneKhuyenNghi, Record<NhomChuDeKhuyenNghi, readonly string[]>> = {
  cat: {
    'tai-loc': [
      'Nên tận dụng giai đoạn tài lộc thuận để tích lũy và giữ chắc thành quả đã làm ra.',
      'Nên tận dụng cơ hội về tiền của khi nó xuất hiện, nhưng chỉ dâng mức mình gánh nổi nếu trượt.',
    ],
    'tinh-duyen': [
      'Nên tận dụng thời điểm thuận để vun đắp tình cảm và nói rõ ý mình với người hợp duyên.',
      'Nên tận dụng giai đoạn êm ấm này để dành nhiều thời gian cho gia đình và người thương.',
    ],
    'su-nghiep': [
      'Nên tận dụng thuận lợi về công danh để mở rộng việc, đề xuất ý tưởng và nhận nhiệm vụ mới.',
      'Nên tận dụng giai đoạn được tin dùng để học thêm kỹ năng và nghe lời khuyên người đi trước.',
    ],
    'suc-khoe': [
      'Nên tận dụng thời điểm khỏe mạnh để lập thói quen vận động và ăn ngủ điều độ.',
      'Nên tận dụng nền sức khỏe ổn định này để đi khám định kỳ, giữ sức bền cho giai đoạn sau.',
    ],
    chung: [
      'Nên tận dụng thời điểm thuận lợi này để củng cố việc đang làm và chuẩn bị bước kế tiếp.',
      'Nên tận dụng cơ hội xuất hiện quanh mình, chọn việc đúng với sức và hoàn cảnh của mình.',
    ],
  },
  hung: {
    'tai-loc': [
      'Nên thận trọng với tiền bạc trong giai đoạn này, hạn chế cho mượn và bảo lãnh.',
      'Nên tránh hùn hạp lớn hay đầu tư mù mờ khi chưa xem kỹ giấy tờ.',
    ],
    'tinh-duyen': [
      'Nên thận trọng lời ăn tiếng nói với người thương, tránh để chuyện nhỏ tranh cãi lớn dần lên.',
      'Nên tránh quyết định hôn nhân vội vàng khi chưa hiểu rõ lòng người và hoàn cảnh hai bên.',
    ],
    'su-nghiep': [
      'Nên thận trọng với giấy tờ, hợp đồng và lời hứa trong công việc ở giai đoạn này.',
      'Nên tránh đổi việc hay khởi sự lớn khi dòng vận chưa thuận, chờ thời điểm tốt hơn.',
    ],
    'suc-khoe': [
      'Nên thận trọng khi đi lại xa và làm việc dễ gặp tai nạn, chậm mà chắc hơn nhanh mà trễ.',
      'Nên tránh thức khuya và làm việc quá sức, người mệt kéo dài thì đi khám sớm.',
    ],
    chung: [
      'Nên thận trọng với các quyết định lớn của giai đoạn này, hỏi thêm người có kinh nghiệm.',
      'Nên tránh tranh chấp, lời qua tiếng lại và những việc mạo hiểm không cần thiết.',
    ],
  },
  trung: {
    'tai-loc': [
      'Giữ thế chi tiêu vừa phải, thu chi cân đối để tài lộc không xáo trộn.',
      'Giữ nhịp tích lũy đều đặn, chưa nên mở rộng đầu tư khi chưa rõ thuận hay trở.',
    ],
    'tinh-duyen': [
      'Giữ thế bình ổn trong tình duyên, chưa vội quyết nhanh khi tình cảm chưa rõ.',
      'Giữ nhịp quan hệ hiện tại, quan sát thêm một thời gian rồi mới tính chuyện lâu dài.',
    ],
    'su-nghiep': [
      'Giữ thế làm đều tay, hoàn thành tốt việc đang giao trước khi mở thêm việc mới.',
      'Giữ quan hệ tốt với đồng nghiệp, ghi nhận cơ hội nhưng chưa vội đổi hướng.',
    ],
    'suc-khoe': [
      'Giữ thế ngủ đủ, ăn uống điều độ và vận động nhẹ đều mỗi tuần.',
      'Giữ nhịp làm việc vừa sức, theo dõi sức khỏe thêm một thời gian nữa.',
    ],
    chung: [
      'Giữ thế ổn định, làm đều tay và chờ thêm tín hiệu rõ ràng trước khi quyết việc lớn.',
      'Giữ việc hiện tại cho lành, quan sát thêm một thời gian rồi mới đổi hướng.',
    ],
  },
};

/** Khối chữ Hán (radicals, CJK punctuation + unified ideographs, compatibility ideographs) — loại khỏi chuỗi trả ra */
const CO_CHU_HAN = /[\u2E80-\u9FFF\uF900-\uFAFF]/;

/** Lọc bỏ câu còn chứa chữ Hán (bảng mẫu phải thuần tiếng Việt — phòng hộ khi sửa bảng) */
function locKhongChuHan(cau: readonly string[]): string[] {
  return cau.filter((c) => !CO_CHU_HAN.test(c));
}

/** Dò nhóm chủ đề từ khóa trong chuDe; không khớp nhóm nào thì 'chung' */
function nhomCuaChuDe(chuDe: string): NhomChuDeKhuyenNghi {
  const chu = (chuDe ?? '').toLowerCase();
  for (const { nhom, tuKhoa } of TU_KHOA_NHOM) {
    if (tuKhoa.some((t) => chu.includes(t))) return nhom;
  }
  return 'chung';
}

/**
 * 2–4 câu khuyến nghị TIẾNG VIỆT cho một đoạn luận: chọn từ bảng mẫu cố định theo
 * `tone` + nhóm chủ đề suy từ `chuDe` (tone lạ lùi về 'trung'). Thuần tất định.
 */
export function khuyenNghiCuaDoan(tone: ToneKhuyenNghi, chuDe: string): string[] {
  const bang = BANG_MAU[tone] ?? BANG_MAU.trung;
  const nhom = nhomCuaChuDe(chuDe);
  const sach = locKhongChuHan(bang[nhom]);
  // Ô nhóm bị rỗng/hỏng → lùi về ô 'chung' của cùng tone; luôn cắt tối đa 4 câu
  return (sach.length >= 2 ? sach : locKhongChuHan(bang.chung)).slice(0, 4);
}
