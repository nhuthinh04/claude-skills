# Reviewing the content of a report

`check_report.py` covers the form. This list covers what it cannot see. Read the finished PDF from the first to the
last page, not the sources, and note page numbers.

## 1. Requirements
List each requirement of the lecturer in their own words. For each: where it is met (page), partly met, or missing.

## 2. Formulas and numbers
- Recompute every worked example by hand or in a short script, from the inputs printed in the report, without using
  the project's own code. The printed result must follow from the printed inputs.
- Check units on both sides, and limits (zero load, very thick, very thin).
- Check each formula against its source: same definition of symbols (radius or diameter, half or full width), same
  boundary conditions.
- State the assumptions (linear, thin, steady, isotropic...) and check with numbers that the case meets them.
- Percentages: of what? "Tăng 86%" is "gấp 1,86 lần", not "gấp 0,86 lần"; a rise
  of 25% is undone by a fall of 20%.

## 3. Consistency
- Search each key number in the whole PDF (`pdftotext -layout`): overview, results, tables, figures, conclusion and
  slides must agree, including the last digit. If two runs or meshes give different digits, say which one is used.
- One name per thing. Same symbol, same meaning. Figures show the final design, not an older one.
- The conclusion answers the goals of chapter 1, and claims nothing that the chapters do not show.

## 4. Simulation
- Is it compared with theory or published data on a case where that is possible? Is the mesh or step converged?
- Do boundary conditions and materials match the real object? What was left out, and how large is its effect?
- Values at sharp corners grow as the mesh gets finer: do not present them as exact.
- Simulated is not measured. Compare with published work only like with like (range, size, measured or simulated).

## 5. Sources
- Open each cited paper at the cited claim. Is the number there, for the same conditions?
- Agreement with a source after fitting a parameter to it is not an independent check. Say so.
- State disagreements with the literature openly, with what was tried to explain them.

## 6. Can it be made, and what can go wrong
Dimensions against process limits, tolerances, order of steps, missing parameters, safety.

## 7. Honest wording
(Strength of claims and the language pass: `writing.md`, parts 2 and 5.)
- Who did the work, what came from a paper, what an AI tool did.
- Remove claims such as "lần đầu tiên", "tốt nhất", "tối ưu" unless they are shown.

## 8. Questions to expect
Write the 3-5 hardest questions, each with a short answer that names the page, the number and the weak point.

## Reporting
Sort the findings: wrong (changes a conclusion), inconsistent, unclear, cosmetic. For each: page, what it says, what it
should say, why. Say what was recomputed or rerun and what was only read.
