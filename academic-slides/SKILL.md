---
name: academic-slides
description: Làm slide học thuật (báo cáo nghiên cứu, seminar, họp nhóm, bảo vệ luận văn, báo cáo hội nghị) theo template của AiRA Lab — nền trắng, logo HUST và AiRA Lab ở góc trên bên phải, một màu nhấn, kết thúc bằng slide cảm ơn. Mặc định xuất PDF bằng LaTeX Beamer (viết .tex rồi biên dịch); chỉ làm PowerPoint (.pptx) khi người dùng yêu cầu. Dùng skill này mỗi khi người dùng nhờ làm slide, deck, bài trình bày, presentation, "slide báo cáo", hoặc muốn chuyển bài báo / báo cáo / kết quả mô phỏng thành slide, kể cả khi họ không nhắc tới PowerPoint, LaTeX hay template.
disable-model-invocation: true
---

# Slide học thuật theo template của AiRA Lab

Mục tiêu: người nghe nắm được câu chuyện trong khoảng 15 phút, và nhìn là biết slide của nhóm.
Vì vậy mọi slide dùng chung một phong cách lấy từ template, và mỗi slide chỉ nói một ý.

## Mặc định: LaTeX Beamer → PDF (tiết kiệm token nhất)

**Làm PDF từ LaTeX Beamer, trừ khi người dùng nói rõ cần PowerPoint** (người khác cần sửa trong
PowerPoint, hoặc cần nhúng video/GIF chạy trực tiếp). Không hỏi định dạng; chỉ hỏi nếu yêu cầu
nhắc tới PowerPoint/pptx hay "cả hai". Lý do: một file `.tex` ngắn hơn nhiều so với code python-pptx
đặt từng ô theo tọa độ, LaTeX tự xếp chữ và công thức, và kiểm tra chỉ cần xem một ảnh ghép các
trang (`pdftoppm -r 40 -png` rồi ghép thành một ảnh).

| | PDF từ Beamer (mặc định) | PowerPoint (`.pptx`, chỉ khi được yêu cầu) |
|---|---|---|
| Công cụ | `scripts/new_talk.sh`, `assets/beamer/beamerthemeAiRA.sty`, `scripts/check_beamer.py` | `scripts/slides_lib.py` (python-pptx), `scripts/check_deck.py` |
| Công thức | LaTeX trực tiếp | Office Math sửa được (`equation()`, cần pandoc) |
| Video/GIF | poster frame + `\href` tới file | nhúng chạy trực tiếp |

Số liệu vẫn đọc từ file kết quả: chép vào `.tex` kèm chú thích `% nguồn: ...`, hoặc sinh `.tex`
bằng một script nhỏ khi có nhiều số. Làm **cả hai** bản thì dựng pptx rồi sinh `.tex` từ **cùng**
số liệu và file hình.

Cần XeLaTeX + latexmk (`texlive-xetex texlive-latex-extra texlive-lang-other latexmk`, hoặc
Overleaf với XeLaTeX). Máy không có TeX thì nói rõ, đưa lệnh cài/biên dịch, không tự tìm cách khác.

## Tuân thủ template là bắt buộc (không ngoại lệ)

Slide không theo template là lỗi lớn nhất của skill này, nên:

1. **Luôn bắt đầu bằng `bash ~/.claude/skills/academic-slides/scripts/new_talk.sh slides <ten-file>`**:
   lệnh chép đúng theme và hai logo vào thư mục slide và tạo `.tex` từ `example.tex`. Không tự
   viết preamble, không tự tạo theme/màu/font, không dùng `\usetheme` khác, `\definecolor`,
   `\setbeamercolor`, `\setbeamerfont`, `\setmainfont`. Chỉ `\usepackage` các gói toán/hình/bảng.
2. Mọi frame dùng khối của theme: `\begin{frame}{Tiêu đề}{Eyebrow}`, `\source`, `takeaway`, `card`,
   `\keynumber`, `\thanksframe`. Cần thêm kiểu mới thì hỏi người dùng, không tự vẽ.
3. Thiếu `assets/` (cài skill không đủ file) hoặc `new_talk.sh` báo lỗi thì **dừng và báo người
   dùng** (clone lại repo skill); không làm tạm bằng theme khác, vì slide ra sẽ sai template.
4. Trước khi báo xong phải chạy `python ~/.claude/skills/academic-slides/scripts/check_beamer.py
   slides/<file>.tex --build` và sửa mọi `ERROR`. Kiểm tra này bắt: theme khác, màu/font tự chọn,
   theme/logo bị sửa, quá 5 bullet, thiếu `\thanksframe`, biên dịch lỗi, Overfull.
5. Nếu dự án có `.claude/skills/academic-slides` riêng (bản cũ), nó che bản trong `~/.claude/skills`;
   thấy vậy thì báo người dùng và dùng bản ở `~/.claude/skills`.

## Template

- **PowerPoint**: `assets/lab_template.pptx`. Slide master nền trắng, logo HUST và logo AiRA Lab ở
  góc trên bên phải, không có slide mẫu. Nếu dự án có `template/lab_template.pptx` thì file đó được
  ưu tiên. Mọi slide dựng trên layout **Blank** bằng text box, card bo góc và bảng; không dùng
  placeholder của các layout Office khác, vì chúng mang màu và font khác.
- **Beamer**: chép cả thư mục `assets/beamer/` (theme + hai logo + `example.tex`) vào thư mục slide
  rồi bắt đầu từ `example.tex`. Theme vẽ lại đúng bố cục của file pptx: khổ 16:9, logo ở cùng vị
  trí, cùng bảng màu và cỡ chữ tương ứng.

Không tự chọn màu hay font. Dùng đúng các giá trị sau (cả hai cách đều đã cài sẵn):

| Thành phần | Quy ước |
|---|---|
| Font | Arial (Beamer: Arial nếu máy có, nếu không thì Liberation Sans / TeX Gyre Heros) |
| Tiêu đề slide | 30 pt đậm, màu `1B1F24`, một dòng (khoảng 42 ký tự), không chạy xuống dưới logo |
| Eyebrow (nhãn mục phía trên tiêu đề) | 12 pt đậm, in hoa, giãn chữ, màu nhấn `1F5A96`, ví dụ `03 · KẾT QUẢ` |
| Nội dung | 16–20 pt, màu `4A505C`; lề trái/phải 54 pt; vùng nội dung y = 140 → 490 pt |
| Footer | 11 pt, màu `6B717C`: nguồn hoặc ghi chú bên trái, số trang bên phải |
| Card | nền `F3F5F8`, bo góc, không viền, không đổ bóng |
| Takeaway (ô thông điệp chính) | nền `D3E2F1` (đậm hơn nền card một bậc, để ô kết luận không lẫn với card), chữ đậm `1B1F24` |
| Bảng | header nền `E8EDF2`, kẻ ngang `D3DAE2`, không kẻ dọc; dòng kết quả của mình nền `EAF1F8`, chữ màu nhấn |
| Màu nhấn | chỉ một màu `1F5A96`, dùng ít: eyebrow, con số quan trọng, dòng cần làm nổi bật |

## Hình ảnh, video và công thức: ưu tiên nguồn thật

Slide khoa học phải cho thấy đúng thứ đã làm hoặc đã đọc, nên:

1. **Ảnh do AI tạo chỉ là lựa chọn cuối cùng, dùng ít và chỉ khi thật cần** (xem mục "Ảnh do AI
   tạo" bên dưới). Mô hình tạo ảnh hay bịa chi tiết (chữ, nhãn, ký hiệu, cấu tạo, hiện tượng vật lý
   sai), nên ảnh kết quả, đồ thị, số liệu, công thức và sơ đồ có chữ thì **không bao giờ** tạo bằng AI.
2. Lấy hình theo thứ tự ưu tiên:
   - **Hình và video kết quả có sẵn trong thư mục dự án** (`outputs/`, `results/`, `figures/`,
     file `.png/.pdf/.gif/.mp4`). Footer ghi tên người báo cáo; thư mục kết quả ghi trong notes (quy tắc 5).
   - **Hình trong bài báo đang trình bày hoặc bài tham khảo**: cắt trực tiếp từ PDF (ví dụ
     `pdftoppm -r 300 -f N -l N` rồi crop, hoặc PyMuPDF), giữ nguyên nội dung, ghi
     `Nguồn: Tác giả et al., Tạp chí` (xem quy tắc 5).
   - **Hình vẽ bằng script** từ dữ liệu thật hoặc sơ đồ đơn giản: matplotlib cho đồ thị, TikZ hoặc
     matplotlib patches cho sơ đồ khối. Lưu script cạnh file slide để vẽ lại được.
   - **Hình tìm trên mạng** (trang của tác giả, bài báo, Wikimedia Commons, trang nhà sản xuất...):
     lấy hình gốc, ghi `Nguồn: Tác giả/đơn vị, nơi đăng` và để link trong speaker notes; ưu tiên hình
     có giấy phép dùng lại.
   - **Ảnh do AI tạo**: chỉ khi các nguồn trên không có hình phù hợp (xem bên dưới).
3. **Hình minh họa giải thích, vẽ bằng script, được phép và nên dùng** khi một slide khó hiểu nếu
   chỉ có chữ: sơ đồ quy trình (ví dụ dữ liệu → xử lý → chỉ số), hình tấm/miền tính với điều kiện
   biên và tải, so sánh hai cách làm, trục thời gian. Vẽ bằng matplotlib (patches, mũi tên) hoặc
   TikZ, ở đúng cỡ trên slide, chữ ≥ 13 pt, màu theo quy ước của bài; ảnh nhỏ bên trong (ví dụ một
   thiết kế) lấy từ kết quả thật. Caption ghi rõ `Hình minh họa` và nguồn của dữ liệu dùng trong
   đó; lưu script cạnh file slide. Không vẽ thứ trông như kết quả mà không có dữ liệu.
   Không tìm được hình kết quả phù hợp thì để khung trống ghi `[Hình: nội dung cần có]` và nêu
   trong báo cáo cuối, không tự tạo hình kết quả thay thế.
   **Ảnh do AI tạo.** Chỉ dùng khi đã tìm trong dự án, tài liệu tham khảo và trên mạng mà không có
   hình phù hợp, và slide thật sự cần một hình để hiểu (ví dụ ảnh bối cảnh ứng dụng: cánh máy bay
   composite, một con robot, một công trình). Mỗi bài trình bày chỉ vài ảnh như vậy. Khi dùng:
   - chỉ cho hình bối cảnh/khái niệm; không cho kết quả, dữ liệu, đồ thị, công thức, sơ đồ có chữ;
   - nhìn kỹ ảnh trước khi dùng: bỏ ảnh có chữ vô nghĩa, nhãn sai, cấu tạo hay hiện tượng sai;
   - footer ghi `Hình minh họa (AI tạo)`, prompt và công cụ ghi trong speaker notes;
   - nêu trong báo cáo cuối slide nào dùng ảnh AI để người dùng duyệt hoặc thay bằng ảnh thật.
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
   - **Cỡ hình đồng đều giữa các slide**, không quá to, không quá nhỏ: hình chiếm khoảng một nửa
     đến hai phần ba vùng nội dung, chừa chỗ cho chữ. Dùng hai bố cục chuẩn của `slides_lib`:
     `FIG_WIDE` (hình rộng hết khổ, cao ≈ 245 pt, bên dưới là caption rồi một ô kết luận một dòng)
     và `FIG_LEFT` (hình bên trái rộng 520 pt, bên phải `TEXT_RIGHT` cho 2–3 bullet hoặc ô kết
     luận). Khi vẽ lại từ dữ liệu, tạo figure đúng cỡ của bố cục (ví dụ `plot_figure(852, 245)`).
     `check_deck.py` cảnh báo hình chiếm quá nhiều chỗ hoặc to/nhỏ khác hẳn các slide còn lại.
   - Màu trên hình **giữ đúng màu của figure gốc trong bài** (ví dụ DPNN xanh dương, FEM cam),
     không đổi theo màu nhấn của slide, để người nghe thấy cùng một màu cho cùng một phương pháp ở
     slide và trong bài. Dùng màu **gọi được tên** (`PLOT_COLORS`), mỗi màu một ý nghĩa, để caption
     và lời nói nhắc được: "đường xanh dương là DPNN".
6. **Công thức phải đúng ký hiệu và có nguồn.** Chép từ bài báo hoặc manuscript, giữ đúng ký hiệu
   của nguồn (chữ nghiêng cho biến, chữ đứng cho chỉ số mô tả như $V_\mathrm{f}$, vector/ma trận
   in đậm như nguồn). Định nghĩa mọi ký hiệu ngay trên slide. Không tự viết công thức "cho hợp lý";
   chỗ nào không chắc thì đánh dấu `[kiểm tra]` và báo người dùng.
   **Công thức phải sửa được**: trong pptx, `equation(slide, latex, png)` tạo phương trình
   PowerPoint thật (Office Math, bấm vào là sửa được trong Equation Editor) từ chuỗi LaTeX, và
   `math_text(slide, lines, png)` viết các dòng định nghĩa ký hiệu có công thức nội dòng `$...$`,
   cũng sửa được. Hai hàm cần pandoc (`apt install pandoc` hoặc `pip install pypandoc_binary`);
   file PNG chỉ là ảnh dự phòng cho trình xem không hỗ trợ Office Math (LibreOffice, ảnh preview).
   Không chèn công thức dưới dạng ảnh. Trong Beamer, viết LaTeX trực tiếp.

## Quy tắc nội dung (và lý do)

1. **Tiêu đề là một câu kết luận ngắn** ("Thêm ràng buộc vật lý giảm sai số 40%"), không phải tên
   chủ đề ("Kết quả"). Người nghe đọc tiêu đề trước; chỉ đọc các tiêu đề cũng phải hiểu được mạch
   của cả bài.
2. **Mỗi slide một ý.** Có hai ý thì tách thành hai slide.
3. **Tối đa 5 bullet, mỗi bullet dưới 12 từ.** Slide không phải bài đọc: phần giải thích dài đưa
   vào speaker notes (`notes()`); ưu tiên hình, bảng, công thức thay cho chữ.
   Nhưng **slide nào cũng có một ít chữ nói lên điều slide muốn nói**: 1–3 dòng ngắn (bullet bên
   cạnh hình, hoặc một câu kết luận). Slide chỉ có hình và caption thì người xem lại slide sau buổi
   họp không biết cần nhìn vào đâu.
4. **Chữ đen/xám trên nền trắng, một màu nhấn** (màu trong đồ thị dữ liệu theo mục 5 ở trên). Không gradient, không hình trang trí, không
   clip-art.
5. **Hình nào cũng có caption và nguồn**: `Hình N. Hình cho thấy điều gì (đơn vị, điều kiện).`,
   kèm alt text. Dòng footer `Nguồn: ...` **ngắn gọn, chỉ ghi tên**, không đường dẫn, không số mục:
   - Kết quả của chính người báo cáo (thư mục kết quả của dự án): `Nguồn: Nguyen Van A`.
   - Lấy từ bản thảo đang viết: `Nguồn: Nguyen Van A et al., Manuscript` (tác giả đầu của bản thảo).
   - Lấy từ bài đã đăng: tác giả đầu và tạp chí, `Nguồn: Zang et al., Nature`.
   - Hình minh họa vẽ từ dữ liệu của mình: `Hình minh họa · Nguồn: Nguyen Van A`.
   Tên viết kiểu tiếng Anh, không dấu (`Nguyen Van A`), giống cách ghi trên bài báo.
   Chưa biết tên thì để `[Tên người trình bày]` / `[Tác giả]` và nêu trong báo cáo cuối, không đoán
   tên từ email, tài khoản hay thư mục. Thư mục kết quả, file và script vẽ ghi trong speaker notes
   (`Dữ liệu: ...`) để còn truy lại được. Số liệu luôn có đơn vị; header của bảng ghi đơn vị và chiều tốt hơn
   (↑/↓).
6. **Không dùng hiệu ứng chuyển slide hay animation**, trừ khi người dùng yêu cầu.
7. **Ưu tiên hình, chữ vừa đủ.** Slide kết quả gồm hình hoặc video, một câu caption có con số
   chính, và kết luận của slide **đặt trong khung** (`takeaway()`, nền màu nhấn nhạt).
   Với báo cáo nhóm, phần mở đầu chỉ 2–3 slide (bối cảnh, mô hình, phương trình) rồi vào kết quả.
   Chỉ đưa những kết quả người dùng nhắc tới.
8. **Mỗi slide tối đa một công thức chính**, căn giữa (pptx: `equation(..., x=(960 − w)/2, w ≈
   500–700, h ≈ 60–70)`), các ký hiệu định nghĩa ngay bên dưới bằng `math_text()`.
   **Cỡ chữ công thức 22–26 pt, không quá 28 pt** (luôn nhỏ hơn tiêu đề 30 pt); `equation()` từ
   chối cỡ lớn hơn và `check_deck.py` báo lỗi. Ký hiệu định nghĩa 16 pt. Trong Beamer, công thức
   dùng cỡ chữ thân bài (không bọc `\Large`, `\huge`).
9. **Không bịa số liệu, tên tác giả hay nguồn.** Thiếu thông tin thì để `[Tên]`, `[Ngày]` và nêu
   trong báo cáo cuối. Số liệu phải đọc từ file kết quả, không lấy từ trí nhớ.
    **Kết luận không mạnh hơn bằng chứng.** Nếu dự án có bảng kết luận (claim registry, ví dụ
    `CLAIMS.md`: mỗi kết luận kèm trạng thái, số liệu, file nguồn, giới hạn) thì tiêu đề, takeaway
    và con số trên slide lấy từ đó, giữ nguyên phạm vi và điều kiện của nó; kết luận ghi "chưa xác
    lập" hay "bác bỏ" không được trình bày như kết quả. Không có bảng thì tự kiểm: mỗi tiêu đề
    dạng kết luận phải chỉ ra được file kết quả nào chứng minh nó. Cụ thể:
    - Phân biệt rõ "đã kiểm chứng" với "dự kiến / đang chạy / chưa kiểm chứng" (ghi thẳng trên
      slide, ví dụ `(dự kiến)`).
    - So sánh hai phương pháp chỉ khi cùng thước đo và cùng điều kiện đánh giá; so thời gian thì
      ghi phần cứng của từng bên.
    - Một seed, một case hay một lần chạy thì nói là một; có thống kê nhiều lần chạy thì dùng
      thống kê (trung bình ± độ lệch chuẩn, khoảng min–max).
10. **Giữ kết quả âm và giới hạn.** Case thất bại, kết quả kém hơn baseline và giới hạn của phương
    pháp được trình bày như kết quả (ít nhất một slide hoặc một khung ở slide kết luận), không bị
    lược đi để câu chuyện đẹp hơn. Người nghe tin phần tích cực hơn khi thấy phần tiêu cực được
    nói thẳng.
11. **Được tự lấy thêm hình/số liệu trong dự án** khi người dùng chỉ đưa vài ý, với điều kiện mỗi
    mục lấy thêm có đường dẫn nguồn và được liệt kê riêng trong báo cáo cuối để người dùng duyệt.
12. **Trang tiêu đề** ghi tên buổi họp và ngày đúng như người dùng viết (ví dụ
    `ORIGAMI TECHNOLOGY MEETING · 26/12/10`), và tên người trình bày kèm đơn vị
    (`presenter="Nguyen Van A · AiRA Lab, Đại học Bách khoa Hà Nội"`). Ba thông tin này hỏi người
    dùng ở bước 1 của quy trình; không đoán tên từ email, tên tài khoản hay tên thư mục.
13. **Slide cuối luôn là slide cảm ơn** (`thanks_slide()` / `\thanksframe`): "Cảm ơn thầy cô và các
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

1. **Hỏi người dùng trước khi làm slide** (một lần, gộp trong một câu hỏi), trừ những mục họ đã
   cho trong yêu cầu:
   - **tiêu đề buổi họp** (ví dụ `ORIGAMI TECHNOLOGY MEETING`, `Họp nhóm AiRA Lab`),
   - **ngày** trình bày,
   - **tên người trình bày** (viết không dấu kiểu tiếng Anh, ví dụ `Nguyen Van A`); nếu deck dùng
     bản thảo thì hỏi luôn tên tác giả đầu của bản thảo,
   - (định dạng mặc định là pdf từ LaTeX; chỉ hỏi nếu họ nhắc tới PowerPoint.)
   Chưa có các thông tin này thì chưa dựng file: chúng nằm trên trang tiêu đề và trong dòng `Nguồn`
   của gần như mọi slide. Người dùng muốn để trống thì dùng `[Tên buổi họp]`, `[Ngày]`,
   `[Tên người trình bày]` và nhắc lại trong báo cáo cuối.
   Đồng thời **đọc đầu vào**: dàn ý, bài báo, báo cáo, số liệu, hình có sẵn. Với kết quả mô phỏng
   hoặc thí nghiệm, tự tìm hình, video và bảng trong thư mục kết quả trước khi hỏi. Có bảng kết
   luận (`CLAIMS.md` hoặc tương tự) thì đọc nó trước tiên (quy tắc 9).
2. **Đề xuất dàn ý và chờ người dùng duyệt.** Mỗi dòng gồm số thứ tự, tiêu đề dạng câu kết luận, và
   thứ sẽ đặt trên slide (hình nào, lấy từ đâu; bảng nào; công thức nào). Chưa dựng file trước khi
   duyệt: sửa dàn ý nhanh hơn nhiều so với sửa slide.
3. **Dựng file** `slides/YYYY-MM-DD_ten-bao-cao.tex` (mặc định; `.pptx` chỉ khi được yêu cầu) (ngày hôm nay, tên không dấu,
   nối bằng gạch ngang).

   **PowerPoint** (cần `python-pptx`, `pillow`, `matplotlib`; thiếu thì tạo venv và `pip install`):
   ```python
   import os, sys
   sys.path.insert(0, os.path.expanduser("~/.claude/skills/academic-slides/scripts"))
   from slides_lib import *
   prs = open_deck()            # template của dự án nếu có, không thì assets/lab_template.pptx
   title_slide(prs, tag="HỌP NHÓM · [Ngày]", title="...", authors="...", affiliation="...",
               presenter="[Tên người trình bày] · AiRA Lab, Đại học Bách khoa Hà Nội")
   s = content_slide(prs, "03 · KẾT QUẢ", "Câu kết luận",
                     "Nguồn: [Tên người trình bày]")
   figure(s, "results/fig.png", caption="Hình 1. ...", alt="...")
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
   `\begin{frame}{Câu kết luận}{03 · Kết quả}` (đối số thứ hai là eyebrow) và `\source{...}` cho
   footer. Các khối có sẵn: `takeaway`, `card`, `\keynumber`, bảng `booktabs` (tô dòng của mình
   bằng `\rowcolor{airaTint}`), `\thanksframe` ở cuối. Hình chèn bằng `\includegraphics` từ file
   có sẵn hoặc file do script vẽ.
4. **Kiểm tra.**
   - pptx: `python ~/.claude/skills/academic-slides/scripts/check_deck.py <file.pptx>`. Sửa mọi
     `ERROR` (layout, font/màu ngoài bảng màu, hiệu ứng, quá 5 bullet hoặc bullet từ 12 từ trở lên,
     hình thiếu caption/alt text, thiếu footer nguồn, tiêu đề chạy xuống dưới logo) và cân nhắc từng
     `WARN` (slide quá nhiều chữ, tiêu đề dài, ô tràn xuống footer, slide cuối không phải slide cảm
     ơn). Có LibreOffice thì xuất ra ảnh để xem bố cục; không có thì nói rõ là chưa xem trực quan.
   - Beamer: `latexmk -xelatex <file.tex>`, sửa mọi lỗi và cảnh báo `Overfull`, rồi xem các trang
     PDF trên một ảnh ghép (ví dụ `pdftoppm -r 40 -png talk.pdf p` rồi ghép 4×4 bằng PIL), chỉ mở
     riêng trang nào trông có vấn đề.
   - Kiểm tra nội dung (cả hai định dạng): đối chiếu từng con số trên slide với file nguồn ghi
     trong notes; đọc lại các tiêu đề và takeaway, câu nào mạnh hơn bằng chứng (hoặc mạnh hơn
     dòng tương ứng trong bảng kết luận) thì sửa câu, không sửa số. Kiểm tra bố cục đạt không có
     nghĩa là nội dung đúng: báo cáo hai việc này riêng.
5. **Báo cáo ngắn** cho người dùng: số slide, đường dẫn file, những điểm cần họ quyết định (chỗ còn
   `[...]`, hình chưa có, số liệu hay công thức cần xác nhận, slide bị lược, các mục đã tự lấy thêm).

## Lưu ý

- Chữ phải nằm gọn trong ô; text box không tự co. Ô tiêu đề mặc định chỉ đủ **một dòng**: ở 30 pt
  bề rộng 754 pt chứa khoảng 40–45 ký tự, nên rút gọn câu chứ không giảm cỡ chữ. `check_deck.py` đo
  chữ bằng font Arial thật và báo `ERROR` khi tiêu đề không vừa. Chữ thân bài không nhỏ hơn 14 pt
  (caption 12 pt).
- Arial thiếu một số ký tự toán (gạch ngang trên V̄, chỉ số dưới ₀, chỉ số trên ˢ): trong text box
  thì viết lại câu bằng chữ, còn ký hiệu thì viết bằng `math_text()` (Office Math, font Cambria Math).
- Slide kết luận chỉ nhắc lại các kết quả đã trình bày, không thêm khẳng định mới; hạn chế của
  nghiên cứu nói thẳng, đặt cạnh hướng tiếp theo.
