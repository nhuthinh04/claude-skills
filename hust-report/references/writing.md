# Argument and wording

How to plan, write and edit the text of a report. `SKILL.md` covers the form and `review.md` the technical check.
Use what fits the report: these are aids for judgement, not a list of banned words.

## 1. Plan the argument
For each section of the outline note, in one line each:
- the question it answers for a reader who knows the field but not this project;
- what the reader must already know, and where the report says it;
- the evidence: source, calculation, drawing, code, measurement. Nothing available = `[điền]` or a smaller claim.

| Section | Order that usually works |
|---|---|
| Overview | need → problem → goals that can be checked → scope. Do not open with a parts list |
| Theory | idea → principle → formula with symbols, units, assumptions → what it is used for here |
| Design | requirement → options really considered → choice and reason → what it gives up |
| Worked calculation | given data → formula → numbers put in → result → check of unit and order of size |
| Algorithm, software | input, output → steps → odd cases → short code extract only where it explains something |
| Test | question → set-up and method → result → what it means → where it stops being valid |
| Conclusion | each goal answered → limits → next steps. No new claims |

Each chapter has its own job: explain a principle once, in full, and refer back to it with `\ref`.

**Reasons for a choice.** Write "nhóm đã so sánh A và B" only if that happened. If the reason was worked out afterwards, say
what makes the choice suitable ("A phù hợp vì...") and do not invent a history.

## 2. Say as much as the evidence allows

| To claim | You need | Not enough |
|---|---|---|
| it is designed | drawing, calculation, specification | an idea in the plan |
| it is built | the object or the code that runs | a file or function name, a TODO |
| it was run | log or result file of that version | a test that exists |
| it performs so well | raw data, method, number of samples, something to compare with | one good run |
| A causes B | a test where only A changes, or theory | A and B seen together |

- Keep apart: designed, calculated, simulated, measured, planned. The same number means something else in each.
- "Chưa kiểm chứng" is not "sai" and not "đạt". Say which one it is.
- The digits on a display are its resolution, not its accuracy. A rated value is not a measured one.
- A percentage names its whole: "30/36 mẫu (83%)", and what happened to the other 6.
- An explanation that was not tested is marked as one: "có thể do...", with the check that would settle it.
- Bad results that touch a conclusion stay in the report. Debugging history that changes nothing stays out.

## 3. Paragraphs and sentences
- One paragraph, one point. Start from what the reader already knows and end on the new thing.
- After a figure or table, say what follows from it, not what is drawn in it:
  - weak: "Hình 3 gồm cảm biến, vi điều khiển và máy tính nối với nhau."
  - better: "Vi điều khiển tự tính kết quả nên đường truyền chỉ cần 5% tốc độ cổng (Hình 3)."
- Do not read a table aloud. Name the row that matters and why.
- Prose for reasoning; bullets for items that are really parallel.
- **Bold is for headings only.** No bold or italics for emphasis in paragraphs, lists or table cells, and no paragraph or item that
  opens with a bold label and a full stop:
  - not: "\textbf{Đế kính có lỗ thông.} Nếu hàn kín với hốc chân không, màng luôn chịu áp suất khí quyển."
  - list item: plain label, colon, lower case: "Đế kính có lỗ thông: nếu hàn kín với hốc chân không, màng luôn chịu áp suất khí quyển."
  - paragraph: put the label into an ordinary opening sentence ("Với màng tròn, ..."). Do not turn every paragraph into "label: text".
  - a part that needs a title gets a real `\subsubsection`.
- Replace praise by the fact: "nhanh, mạnh mẽ" → the time, the load, the comparison. No fact: delete it.
- Delete openings that would suit any report ("trong thời đại công nghệ 4.0", "đóng vai trò quan trọng").
- The report describes finished work. Instructions to oneself ("cần chọn điện trở phù hợp") become what was chosen.
- No working language in the text: branch names, task numbers, "phiên", "agent", "pass test". Say what was checked and the outcome.
- Never pad: no extra formulas, unit conversions, spacing or larger pictures to reach a page count.

## 4. Terms
- Take Vietnamese terms from the course slides or textbook, definitions from standards, and figures from data sheets.
- First use: Vietnamese term with the original in brackets. No accepted Vietnamese term: keep the original, do not coin one.
- Check every place before replacing a term; the same word can mean two things.
- Captions, axis names, text inside drawings and headings use the same terms as the body.

## 5. Language pass
Do it after the technical review, as a separate pass: it changes wording, never numbers, formulas, code or sources.
A technical mistake found here is reported, not quietly reworded.

1. **Reverse outline.** From the PDF, write one line per paragraph: what it really says. Compare with the plan. Look for
   paragraphs without a point, steps missing between two paragraphs, the same explanation twice, goals without a result.
2. **Structure before words.** Move, merge or cut first; then sentences; then terms.
3. **One remark, whole report.** When the user or lecturer marks a fault, find its cause and look for the same fault
   everywhere. Repair only what is wrong: a good paragraph is not rewritten, an approved layout is not changed.
4. **Compare old and new.** Did "có thể" turn into "đã"? Did a condition, a "không", a unit or a source disappear? Are the
   user's earlier requests still met?
5. Rebuild and look at the pages again. Notes about the editing go to the user, never into the report.

## Origin
Several ideas (argument plan, reverse outline, one-remark-whole-report, comparison after editing) were prompted by reading
[Report_Language_Lab](https://github.com/LongPhamBa/Report_Language_Lab). It states no licence, so nothing is copied from it.
