---
name: academic-slides
description: Tạo slide PowerPoint (.pptx) cho báo cáo nghiên cứu, seminar, họp nhóm, bảo vệ luận văn hay báo cáo hội nghị theo phong cách học thuật tối giản, dựa trên template của nhóm (template/lab_template.pptx). Dùng skill này mỗi khi người dùng nhờ làm slide, bộ slide, bài trình bày, presentation, deck, "slide báo cáo", hoặc muốn biến bài báo / báo cáo / kết quả mô phỏng thành slide, kể cả khi họ không nhắc tới PowerPoint hay template.
---

# Slide học thuật theo template của nhóm

Mục tiêu: một bộ slide mà người nghe nắm được câu chuyện trong 15 phút, và nhìn vào là biết ngay
đây là slide của nhóm. Vì vậy mọi slide dùng chung một ngôn ngữ thiết kế lấy từ template, và mỗi
slide chỉ nói một điều.

## Template thực sự là gì

`template/lab_template.pptx` (thư mục `template/` ở gốc repo, số ít) là một **deck mẫu đã thiết kế
xong** gồm 12 slide, không phải template trống. Toàn bộ slide của nó nằm trên layout **Blank** và
được dựng bằng ô văn bản, thẻ bo góc và bảng, theo một bộ quy ước cố định; các layout Office mặc
định (Title and Content, ...) không được dùng và có sẵn màu/font khác. Do đó:

- Mở template, **xóa 12 slide mẫu** (giữ master, theme và logo ở góc phải trên), rồi thêm slide mới
  trên layout **Blank**. Không dùng placeholder của các layout khác.
- Không tự chọn màu hay font. Dùng đúng bộ token dưới đây; `scripts/slides_lib.py` đã mã hóa chúng.

| Thành phần | Quy ước |
|---|---|
| Font | Arial toàn bộ |
| Tiêu đề slide | 34 pt đậm, màu `1B1F24`, tối đa 1–2 dòng, ở y = 61 pt |
| Eyebrow (nhãn mục) | 12 pt đậm, in hoa, giãn chữ, màu nhấn `B5501E`, ví dụ `03 · KẾT QUẢ`, ở y = 40 pt |
| Nội dung | 16–20 pt, màu `4A505C`; lề trái/phải 54 pt; vùng nội dung y = 140 → 490 pt |
| Chân trang | 11 pt màu `6B717C`: nguồn hoặc ghi chú ở trái, số slide ở phải, y = 500 pt |
| Thẻ | nền `F3F3F0`, bo góc, không viền, không bóng |
| Ô thông điệp chính | nền `FBEDE3`, chữ đậm `1B1F24` |
| Bảng | đầu bảng nền `ECECE7`, đường kẻ ngang `DCDCD6`, không kẻ dọc, dòng của mình tô `FBEDE3` chữ nhấn |
| Màu nhấn | duy nhất `B5501E`, dùng ít: nhãn mục, con số then chốt, dòng nổi bật |

## Quy tắc nội dung (và lý do)

1. **Tiêu đề là một câu kết luận ngắn** ("Thêm ràng buộc vật lý giảm sai số 40%"), không phải nhãn
   chủ đề ("Kết quả"). Người nghe đọc tiêu đề trước; nếu chỉ đọc tiêu đề của cả deck, họ phải hiểu
   được toàn bộ lập luận.
2. **Mỗi slide một ý.** Có hai ý thì tách thành hai slide.
3. **Tối đa 5 gạch đầu dòng, mỗi dòng dưới 12 từ.** Slide không phải bài đọc; phần giải thích để ở
   ghi chú diễn giả (`notes()`), ưu tiên hình, bảng, công thức thay cho chữ.
4. **Đen/xám trên nền trắng, một màu nhấn.** Không gradient, không hình trang trí, không clip-art.
5. **Mọi hình có chú thích và nguồn**: `Hình N. Điều hình cho thấy (đơn vị, điều kiện). Nguồn: ...`;
   hình cũng có alt text. Số liệu luôn có đơn vị; đầu cột bảng ghi đơn vị và chiều tốt hơn (↑/↓).
6. **Không hiệu ứng chuyển slide.** Kết quả mô phỏng dạng GIF: khi người dùng muốn xem chuyển động
   (mặc định cho báo cáo kết quả mô phỏng) thì nhúng thẳng file GIF bằng `figure()` — PowerPoint
   phát ảnh động khi trình chiếu — kèm đồ thị bên cạnh; ghi "(ảnh động)" trong chú thích. Nếu slide
   sẽ in hoặc xuất PDF thì dùng 2–4 khung hình tĩnh thay thế.
9. **Thiên về hình, ít chữ.** Slide kết quả = hình/GIF + một chú thích có con số chính; phần diễn
   giải để ở ghi chú diễn giả. Với báo cáo cho nhóm, mở đầu chỉ 2–3 slide bối cảnh/mô hình/phương
   trình rồi vào kết quả. Chỉ đưa kết quả người dùng nhắc tới; kết quả họ chưa muốn (ví dụ phần
   giải tích) thì bỏ ra.
10. **Trang tiêu đề không ghi người trình bày hay đơn vị nếu người dùng không yêu cầu.** Nhãn trên
   cùng ghi đúng tên buổi họp và ngày theo cách người dùng viết (ví dụ `ORIGAMI TECHNOLOGY MEETING · 26/12/10`).
7. **Một công thức chính mỗi slide**, định nghĩa từng ký hiệu ngay cạnh. Dùng `equation()` (render
   bằng matplotlib mathtext, không cần LaTeX).
8. Không bịa số liệu, tên tác giả hay nguồn. Thiếu thông tin thì để `[Tên]`, `[Ngày]` và nêu trong
   báo cáo cuối để người dùng điền.
11. **Được tự lấy thêm hình/số liệu từ repo** khi người dùng chỉ đưa vài ý (tìm trong thư mục
   `outputs/`, báo cáo `.md`, GIF/PNG kết quả). Điều kiện: mỗi hình hay số lấy thêm phải có nguồn
   (đường dẫn) trong chú thích hoặc chân trang, và báo cáo cuối liệt kê riêng các mục đã tự thêm
   để người dùng duyệt hoặc xóa. Số liệu phải đọc từ file kết quả, không suy ra từ trí nhớ.
12. **Công thức nhỏ gọn, cân đối.** `equation()` co ảnh theo hộp (w, h) chứ không theo `size`:
   đặt hộp hẹp (w ≈ 500–680 pt, h ≈ 34–40 pt), căn giữa (x = (960 − w)/2), để công thức không
   tràn cả bề ngang slide; chừa khoảng trắng đều hai bên.

## Cấu trúc câu chuyện (12–15 slide cho 15 phút; khoảng một phút mỗi slide)

1. Tiêu đề, tác giả, đơn vị (`title_slide`)
2. Bối cảnh và vấn đề (1–2 slide)
3. Khoảng trống nghiên cứu: điều gì còn thiếu, vì sao quan trọng
4. Mục tiêu và đóng góp (ba đóng góp, mỗi cái một câu)
5. Phương pháp: **một sơ đồ và một công thức chính**
6. Kết quả: mỗi kết quả chính một slide; slide nào cũng trả lời "vậy thì sao?" ngay trong tiêu đề
7. Kết luận và hướng tiếp theo (take-away, hạn chế, việc sau)
8. Cảm ơn và câu hỏi

Số slide thay đổi theo thời lượng: ~1 slide/phút; bảo vệ luận văn 30–45 phút thì mở rộng mục 5–6
chứ không nhồi thêm chữ vào từng slide.

## Quy trình

1. **Đọc đầu vào** (dàn ý, bài báo, báo cáo, số liệu, hình có sẵn). Nếu là kết quả mô phỏng/thí
   nghiệm, tự tìm hình và bảng trong thư mục kết quả trước khi hỏi người dùng.
2. **Đề xuất dàn ý theo cấu trúc trên và chờ người dùng duyệt**: mỗi dòng gồm số thứ tự, *tiêu đề
   dạng câu kết luận* và thứ sẽ đặt trên slide (hình nào, bảng nào). Chưa dựng file trước khi duyệt:
   sửa dàn ý rẻ hơn nhiều so với sửa slide.
3. **Dựng file** `slides/YYYY-MM-DD_ten-bao-cao.pptx` (ngày hôm nay, tên không dấu, nối bằng gạch
   ngang) bằng `scripts/slides_lib.py`:
   ```python
   import sys; sys.path.insert(0, ".claude/skills/academic-slides/scripts")
   from slides_lib import *
   prs = open_deck()   # tự tìm template/lab_template.pptx, bỏ slide mẫu
   title_slide(prs, tag="BÁO CÁO NGHIÊN CỨU · 2026", title="...", authors="...", affiliation="...",
               presenter="Người trình bày: [Tên] · [Ngày]")
   s = content_slide(prs, "03 · KẾT QUẢ", "Câu kết luận", "Nguồn · ghi chú")
   cards(s, [(head, body), ...])   # hoặc bullets / table / figure / equation / takeaway / big_number
   notes(s, "Lời diễn giả ...")
   save(prs, "slides/2026-01-31_ten-bao-cao.pptx")
   ```
   Cần `python-pptx`, `pillow`, `matplotlib`; nếu thiếu thì tạo venv rồi `pip install` các gói đó.
   Các khối nội dung và tham số có trong docstring của `slides_lib.py`; mở file đó khi cần bố cục
   khác (hai cột hình + chữ: dùng `figure(..., x=, w=)` bên cạnh `bullets(..., w=)`).
4. **Kiểm tra**: `python .claude/skills/academic-slides/scripts/check_deck.py <file.pptx>`.
   Sửa mọi `ERROR` (layout, font/màu ngoài bảng, hiệu ứng, quá 5 gạch đầu dòng hoặc dòng ≥ 12 từ,
   hình thiếu chú thích/alt, thiếu chân trang nguồn) và cân nhắc từng `WARN` (slide chật, tiêu đề
   dài, ô vượt vùng nội dung). Nếu máy có LibreOffice thì xuất ảnh ra để xem bố cục trực tiếp;
   nếu không, nói rõ là chưa xem trực quan được.
5. **Báo cáo ngắn** cho người dùng: số slide, đường dẫn file, các điểm cần quyết định (chỗ còn để
   `[...]`, hình chưa có, số liệu cần xác nhận, slide nào bị lược).

## Lưu ý

- Chữ nằm lọt trong ô là việc của người dựng: ô chữ không tự co. Tiêu đề dài hơn 2 dòng ở 34 pt
  thì rút gọn câu chứ không giảm cỡ chữ. Cỡ chữ thân bài không nhỏ hơn 14 pt (chú thích hình 12 pt).
- Slide kết luận lấy đúng các kết quả đã trình bày, không đưa thêm khẳng định mới; hạn chế của
  nghiên cứu nói thẳng, đặt cạnh hướng tiếp theo.
