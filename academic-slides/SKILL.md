---
name: academic-slides
description: Làm slide học thuật (báo cáo nghiên cứu, seminar, họp nhóm, bảo vệ luận văn, báo cáo hội nghị) theo template của AiRA Lab — nền trắng, logo HUST và AiRA Lab ở góc trên bên phải, một màu nhấn, kết thúc bằng slide cảm ơn. Xuất ra PowerPoint (.pptx, dùng python-pptx) hoặc PDF bằng LaTeX Beamer. Dùng skill này mỗi khi người dùng nhờ làm slide, deck, bài trình bày, presentation, "slide báo cáo", hoặc muốn chuyển bài báo / báo cáo / kết quả mô phỏng thành slide, kể cả khi họ không nhắc tới PowerPoint, LaTeX hay template.
---

# Slide học thuật theo template của AiRA Lab

Mục tiêu: người nghe nắm được câu chuyện trong khoảng 15 phút, và nhìn là biết slide của nhóm.
Vì vậy mọi slide dùng chung một phong cách lấy từ template, và mỗi slide chỉ nói một ý.

## Chọn cách làm: PowerPoint hay LaTeX Beamer

| | PowerPoint (`.pptx`) | LaTeX Beamer (`.pdf`) |
|---|---|---|
| Nên dùng khi | Người khác cần sửa tiếp trong PowerPoint; cần nhúng video/GIF chạy trực tiếp | Nhiều công thức; người dùng quen LaTeX hoặc muốn PDF; slide sẽ in |
| Công cụ | `scripts/slides_lib.py` (python-pptx) | `assets/beamer/beamerthemeAiRA.sty` |
| Công thức | Ảnh render bằng matplotlib mathtext (`equation()`) | Viết LaTeX trực tiếp, ký hiệu chuẩn nhất |
| Kiểm tra | `scripts/check_deck.py` | Biên dịch bằng `latexmk -xelatex`, xem lại từng trang PDF |

Người dùng không nói gì thì hỏi một câu ngắn; nếu deck có nhiều công thức thì gợi ý Beamer.

## Template

- **PowerPoint**: `assets/lab_template.pptx`. Slide master nền trắng, logo HUST và logo AiRA Lab ở
  góc trên bên phải, không có slide mẫu. Nếu dự án có `template/lab_template.pptx` thì file đó được
  ưu tiên. Mọi slide dựng trên layout **Blank** bằng text box, đường kẻ mảnh và bảng; không dùng
  placeholder của các layout Office khác, vì chúng mang màu và font khác.
- **Beamer**: chép cả thư mục `assets/beamer/` (theme + hai logo + `example.tex`) vào thư mục slide
  rồi bắt đầu từ `example.tex`. Theme vẽ lại đúng bố cục của file pptx: khổ 16:9, logo ở cùng vị
  trí, cùng bảng màu và cỡ chữ tương ứng.

Không tự chọn màu hay font. Dùng đúng các giá trị sau (cả hai cách đều đã cài sẵn):

| Thành phần | Quy ước |
|---|---|
| Font | Arial (Beamer: Arial nếu máy có, nếu không thì Liberation Sans / TeX Gyre Heros) |
| Tiêu đề slide | 34 pt đậm, màu `1B2430`, một dòng, không chạy xuống dưới logo; bên dưới là một đường kẻ mảnh `D3DAE2` |
| Nhãn mục (tùy chọn, phía trên tiêu đề) | 13 pt thường, màu `6B7685`, chữ thường, không đánh số, ví dụ `Kết quả`; phần lớn slide không cần |
| Nội dung | 16–20 pt, màu `3E4856`; lề trái/phải 54 pt; vùng nội dung y = 140 → 490 pt |
| Footer | 11 pt, màu `6B7685`: nguồn hoặc ghi chú bên trái, số trang bên phải |
| Cột ý (`cards`) | cột chữ thường dưới một đường kẻ màu nhấn, không nền, không bo góc |
| Takeaway | chữ đậm `1B2430` cạnh một vạch dọc màu nhấn, không nền; tối đa 2–3 lần trong cả bài |
| Bảng | header nền `E8EDF2`, kẻ ngang `D3DAE2`, không kẻ dọc; dòng kết quả của mình nền `EAF1F8`, chữ màu nhấn |
| Màu nhấn | chỉ một màu lạnh: xanh nước biển `1F5A96`; dùng ít: bullet, con số quan trọng, dòng cần làm nổi bật |
| Màu trong đồ thị | gam lạnh trước (`PLOT_COLORS`: xanh dương, xanh ngọc, tím, xám, đen); đỏ chỉ để chỉ ra lỗi/cảnh báo; không dùng cam |

## Tránh cảm giác "slide do AI làm"

Người nghe nhận ra deck làm theo khuôn khi mọi slide dùng cùng một thủ thuật. Những dấu hiệu cần tránh,
và cách làm thay:

- **Nhãn mục đánh số trên mọi slide** (`01 · BỐI CẢNH`, in hoa, giãn chữ): bỏ; chỉ ghi tên phần
  bằng chữ thường khi bài dài và người nghe cần biết đang ở phần nào.
- **Cùng một bố cục lặp lại** (ba ô bằng nhau, ô "thông điệp chính" tô màu, bullet dạng
  `Đầu đề: nội dung` trên mọi slide): bố cục đi theo nội dung. Slide kết quả là hình lớn; slide so
  sánh là bảng; slide phương pháp là sơ đồ hoặc công thức. Takeaway chỉ ở 2–3 slide quan trọng.
- **Tiêu đề cùng một khuôn `X: Y`**: viết thành câu bình thường, như khi nói ("Tấm dị hướng 4 lớp,
  DPNN kém FEM 1–22 %").
- **Văn sáo rỗng**: không dùng "đột phá", "toàn diện", "mạnh mẽ", "vượt trội", "không chỉ … mà còn";
  nói con số và điều kiện. Không in đậm rải rác, không dùng icon hay emoji trang trí.
- **Mọi thứ đều tròn trịa**: giữ số liệu đúng độ chính xác của kết quả (+2.45 %, không phải "khoảng
  2–3 %"), nêu cả case kém, nêu hạn chế.
- **Nhiều chữ hơn hình**: một slide kết quả nên có hình chiếm phần lớn diện tích, chữ chỉ là caption.

`check_deck.py` cảnh báo khi takeaway, cột ý, tiêu đề `X: Y`, nhãn mục đánh số hoặc bullet
`Đầu đề:` xuất hiện trên quá nhiều slide.

## Hình ảnh, video và công thức: chỉ dùng nguồn thật

Slide khoa học phải cho thấy đúng thứ đã làm hoặc đã đọc, nên:

1. **Không dùng ảnh do mô hình AI tạo ra** (ảnh minh họa, sơ đồ "cho đẹp", ảnh kết quả giả lập).
2. Lấy hình theo thứ tự ưu tiên:
   - **Hình và video kết quả có sẵn trong thư mục dự án** (`outputs/`, `results/`, `figures/`,
     file `.png/.pdf/.gif/.mp4`). Ghi đường dẫn trong caption hoặc footer.
   - **Hình trong bài báo đang trình bày hoặc bài tham khảo**: cắt trực tiếp từ PDF (ví dụ
     `pdftoppm -r 300 -f N -l N` rồi crop, hoặc PyMuPDF), giữ nguyên nội dung, ghi
     `Nguồn: Tác giả et al., năm, Fig. N`.
   - **Hình vẽ bằng script** từ dữ liệu thật hoặc sơ đồ đơn giản: matplotlib cho đồ thị, TikZ hoặc
     matplotlib patches cho sơ đồ khối. Lưu script cạnh file slide để vẽ lại được.
3. Không tìm được hình phù hợp thì để khung trống ghi `[Hình: nội dung cần có]` và nêu trong báo
   cáo cuối, không tự tạo hình thay thế.
4. **Video kết quả**: pptx dùng `video(slide, "x.mp4", poster="frame.png", ...)`; poster là một
   khung hình có sẵn hoặc trích bằng `ffmpeg -i x.mp4 -frames:v 1 frame.png`. GIF thì nhúng bằng
   `figure()`, PowerPoint sẽ phát khi trình chiếu. Beamer không phát video ổn định trên mọi trình
   đọc PDF: đặt poster frame và chèn link tới file video bằng `\href`.
5. **Hình kết quả phải đọc được từ cuối phòng.** Figure của bài báo được vẽ cho khổ 183 mm với chữ
   5–7 pt; đặt nguyên figure nhiều panel lên slide thì chữ còn khoảng 4–6 pt và các ảnh nhỏ như tem.
   Vì vậy:
   - **Chọn kết quả nổi bật**: 1–4 case nói đúng ý của tiêu đề (ví dụ case tốt nhất, case kém nhất,
     case minh họa khác biệt rõ nhất). Số liệu của các case còn lại đưa vào caption hoặc notes.
   - **Ưu tiên vẽ lại từ dữ liệu ở đúng cỡ trên slide**: `fig = plot_figure(w, h)` tạo figure đúng
     w × h pt, `plot_axes(fig, x, y, w, h)` đặt trục; chữ 13–14 pt, đường 2 pt, marker 7 pt; rồi
     `figure(slide, png, w=w, h=h)` đặt hình 1:1. Ghi số chính (sai số, ΔJ, ...) ngay dưới mỗi ảnh ở
     cỡ 12–14 pt thay cho các dòng chữ nhỏ của bài báo. Lưu script vẽ cạnh file slide.
   - Không vẽ lại được (hình của bài tham khảo, ảnh thí nghiệm) thì **cắt đúng một panel** bằng
     `crop_pdf(pdf, page, box, out)` rồi phóng to; nếu chữ trong panel vẫn nhỏ hơn ~11 pt thì cắt bỏ
     phần chữ đó và viết lại bằng text box.
   - Chỉ đặt nguyên figure khi đó là sơ đồ (tổng quan, kiến trúc) và chữ vẫn đọc được ở cỡ slide.
   - Màu trên hình dùng màu **gọi được tên**, gam lạnh (`PLOT_COLORS`: xanh dương, xanh ngọc, tím,
     xám, đen; đỏ chỉ cho cảnh báo), mỗi màu một ý nghĩa, để caption và lời nói nhắc được: "đường
     xanh dương là DPNN".
6. **Công thức phải đúng ký hiệu và có nguồn.** Chép từ bài báo hoặc manuscript, giữ đúng ký hiệu
   của nguồn (chữ nghiêng cho biến, chữ đứng cho chỉ số mô tả như $V_\mathrm{f}$, vector/ma trận
   in đậm như nguồn). Định nghĩa mọi ký hiệu ngay trên slide. Không tự viết công thức "cho hợp lý";
   chỗ nào không chắc thì đánh dấu `[kiểm tra]` và báo người dùng.

## Quy tắc nội dung (và lý do)

1. **Tiêu đề là một câu kết luận ngắn** ("Thêm ràng buộc vật lý giảm sai số 40%"), không phải tên
   chủ đề ("Kết quả"). Người nghe đọc tiêu đề trước; chỉ đọc các tiêu đề cũng phải hiểu được mạch
   của cả bài.
2. **Mỗi slide một ý.** Có hai ý thì tách thành hai slide.
3. **Tối đa 5 bullet, mỗi bullet dưới 12 từ.** Slide không phải bài đọc: phần giải thích đưa vào
   speaker notes (`notes()`); ưu tiên hình, bảng, công thức thay cho chữ.
4. **Chữ đen/xám trên nền trắng, một màu nhấn** (màu trong đồ thị dữ liệu theo mục 5 ở trên). Không gradient, không hình trang trí, không
   clip-art.
5. **Hình nào cũng có caption và nguồn**: `Hình N. Hình cho thấy điều gì (đơn vị, điều kiện).
   Nguồn: ...`, kèm alt text. Số liệu luôn có đơn vị; header của bảng ghi đơn vị và chiều tốt hơn
   (↑/↓).
6. **Không dùng hiệu ứng chuyển slide hay animation**, trừ khi người dùng yêu cầu.
7. **Ưu tiên hình, ít chữ.** Slide kết quả gồm hình hoặc video và một câu caption có con số chính.
   Với báo cáo nhóm, phần mở đầu chỉ 2–3 slide (bối cảnh, mô hình, phương trình) rồi vào kết quả.
   Chỉ đưa những kết quả người dùng nhắc tới.
8. **Mỗi slide tối đa một công thức chính**, đặt trong khung hẹp, căn giữa (pptx: w ≈ 500–680 pt,
   h ≈ 34–40 pt, x = (960 − w)/2), các ký hiệu định nghĩa ngay bên dưới.
9. **Không bịa số liệu, tên tác giả hay nguồn.** Thiếu thông tin thì để `[Tên]`, `[Ngày]` và nêu
   trong báo cáo cuối. Số liệu phải đọc từ file kết quả, không lấy từ trí nhớ.
10. **Được tự lấy thêm hình/số liệu trong dự án** khi người dùng chỉ đưa vài ý, với điều kiện mỗi
    mục lấy thêm có đường dẫn nguồn và được liệt kê riêng trong báo cáo cuối để người dùng duyệt.
11. **Trang tiêu đề** ghi tên buổi họp và ngày đúng như người dùng viết (ví dụ
    `ORIGAMI TECHNOLOGY MEETING · 26/12/10`), và tên người trình bày kèm đơn vị
    (`presenter="Nguyễn Văn A · AiRA Lab, Đại học Bách khoa Hà Nội"`). Không biết tên thì hỏi người
    dùng hoặc để `[Tên người trình bày]`; không đoán tên từ email, tên tài khoản hay tên thư mục.
12. **Slide cuối luôn là slide cảm ơn** (`thanks_slide()` / `\thanksframe`): "Cảm ơn thầy cô và các
    bạn đã lắng nghe!" kèm dòng "Câu hỏi và thảo luận"; email hay website chỉ thêm khi người dùng
    đưa. Báo cáo tiếng Anh thì dùng "Thank you for your attention" / "Questions".

## Cấu trúc bài trình bày (12–15 slide cho 15 phút, khoảng 1 phút mỗi slide)

1. Trang tiêu đề
2. Bối cảnh và vấn đề (1–2 slide)
3. Research gap: điều gì còn thiếu, vì sao quan trọng
4. Mục tiêu và đóng góp (tối đa ba đóng góp, mỗi đóng góp một câu)
5. Phương pháp: một sơ đồ và một công thức chính
6. Kết quả: mỗi kết quả chính một slide, tiêu đề trả lời luôn câu "vậy thì sao?"
7. Kết luận và hướng tiếp theo (take-away, hạn chế, việc sắp làm)
8. Slide cảm ơn

Thời lượng dài hơn (bảo vệ luận văn 30–45 phút) thì thêm slide ở mục 5–6, không nhồi thêm chữ.

## Quy trình

1. **Đọc đầu vào**: dàn ý, bài báo, báo cáo, số liệu, hình có sẵn. Với kết quả mô phỏng hoặc thí
   nghiệm, tự tìm hình, video và bảng trong thư mục kết quả trước khi hỏi.
2. **Đề xuất dàn ý và chờ người dùng duyệt.** Mỗi dòng gồm số thứ tự, tiêu đề dạng câu kết luận, và
   thứ sẽ đặt trên slide (hình nào, lấy từ đâu; bảng nào; công thức nào). Chưa dựng file trước khi
   duyệt: sửa dàn ý nhanh hơn nhiều so với sửa slide.
3. **Dựng file** `slides/YYYY-MM-DD_ten-bao-cao.pptx` hoặc `.tex` (ngày hôm nay, tên không dấu,
   nối bằng gạch ngang).

   **PowerPoint** (cần `python-pptx`, `pillow`, `matplotlib`; thiếu thì tạo venv và `pip install`):
   ```python
   import os, sys
   sys.path.insert(0, os.path.expanduser("~/.claude/skills/academic-slides/scripts"))
   from slides_lib import *
   prs = open_deck()            # template của dự án nếu có, không thì assets/lab_template.pptx
   title_slide(prs, tag="HỌP NHÓM · [Ngày]", title="...", authors="...", affiliation="...",
               presenter="[Tên người trình bày] · AiRA Lab, Đại học Bách khoa Hà Nội")
   s = content_slide(prs, "", "Câu kết luận", "Nguồn · ghi chú")   # nhãn mục: "" hoặc "Kết quả"
   figure(s, "results/fig.png", caption="Hình 1. ... Nguồn: results/fig.png", alt="...")
   # các khối khác: bullets, cards, table, equation, takeaway, big_number, video
   # hình kết quả vẽ lại ở đúng cỡ slide: fig = plot_figure(852, 280); ax = plot_axes(fig, 60, 30, 780, 200)
   # (màu lấy từ PLOT_COLORS); hoặc crop_pdf(...) để cắt một panel
   notes(s, "Lời nói khi trình bày ...")
   thanks_slide(prs)
   save(prs, "slides/2026-01-31_ten-bao-cao.pptx")
   ```
   Tham số của từng khối nằm trong docstring của `slides_lib.py`. Bố cục hai cột: đặt
   `figure(..., x=, w=)` cạnh `bullets(..., w=)`.

   **Beamer**: chép `assets/beamer/*` vào thư mục slide và sửa từ `example.tex`. Mỗi frame có dạng
   `\begin{frame}{Câu kết luận}` (thêm `{Kết quả}` làm nhãn mục khi cần) và `\source{...}` cho
   footer. Các khối có sẵn: `takeaway`, `card`, `\keynumber`, bảng `booktabs` (tô dòng của mình
   bằng `\rowcolor{airaTint}`), `\thanksframe` ở cuối. Hình chèn bằng `\includegraphics` từ file
   có sẵn hoặc file do script vẽ.
4. **Kiểm tra.**
   - pptx: `python ~/.claude/skills/academic-slides/scripts/check_deck.py <file.pptx>`. Sửa mọi
     `ERROR` (layout, font/màu ngoài bảng màu, hiệu ứng, quá 5 bullet hoặc bullet từ 12 từ trở lên,
     hình thiếu caption/alt text, thiếu footer nguồn, tiêu đề chạy xuống dưới logo) và cân nhắc từng
     `WARN` (slide quá nhiều chữ, tiêu đề dài, ô tràn xuống footer, slide cuối không phải slide cảm
     ơn). Có LibreOffice thì xuất ra ảnh để xem bố cục; không có thì nói rõ là chưa xem trực quan.
   - Beamer: `latexmk -xelatex <file.tex>`, sửa mọi lỗi và cảnh báo `Overfull`, rồi xem từng trang
     PDF (ví dụ `pdftoppm -r 60 -png`).
5. **Báo cáo ngắn** cho người dùng: số slide, đường dẫn file, những điểm cần họ quyết định (chỗ còn
   `[...]`, hình chưa có, số liệu hay công thức cần xác nhận, slide bị lược, các mục đã tự lấy thêm).

## Lưu ý

- Chữ phải nằm gọn trong ô; text box không tự co. Ô tiêu đề mặc định chỉ đủ **một dòng**: ở 34 pt
  bề rộng 754 pt chứa khoảng 35–40 ký tự, nên rút gọn câu chứ không giảm cỡ chữ. `check_deck.py` đo
  chữ bằng font Arial thật và báo `ERROR` khi tiêu đề không vừa. Chữ thân bài không nhỏ hơn 14 pt
  (caption 12 pt).
- Arial thiếu một số ký tự toán (gạch ngang trên V̄, chỉ số dưới ₀, chỉ số trên ˢ): trong text box
  thì viết lại câu bằng chữ, còn ký hiệu thì đưa vào ảnh mathtext (`equation()` hoặc một ảnh định
  nghĩa ký hiệu render bằng matplotlib với `mathtext.fontset="stix"`).
- Slide kết luận chỉ nhắc lại các kết quả đã trình bày, không thêm khẳng định mới; hạn chế của
  nghiên cứu nói thẳng, đặt cạnh hướng tiếp theo.
