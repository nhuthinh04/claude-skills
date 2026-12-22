"""Check a figure PDF against the house rules and render a PNG preview to look at.

    python check_figure.py figure3.pdf [more.pdf ...] [--width 183] [--max-height 220] [--no-preview]

Checks: page width = 183 mm (±0.3), height <= max, every font embedded and Arial (no Type 3). The house rules
that need the live figure (grid, titles, key position, palette) are checked by figkit's Canvas.save.
Needs poppler-utils (pdfinfo, pdffonts, pdftoppm).
"""
import argparse
import re
import subprocess
import sys

PT2MM = 25.4 / 72.0


def _run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stdout


def check_pdf(path, width_mm=183.0, max_height_mm=220.0, preview=True, quiet=False):
    ok, msgs = True, []
    info = _run(['pdfinfo', path])
    m = re.search(r'Page size:\s+([\d.]+) x ([\d.]+) pts', info)
    if not m:
        return False, [f'cannot read page size of {path}']
    w, h = float(m.group(1)) * PT2MM, float(m.group(2)) * PT2MM
    if abs(w - width_mm) > 0.3:
        ok = False; msgs.append(f'width {w:.1f} mm != {width_mm:.0f} mm')
    if h > max_height_mm + 0.3:
        ok = False; msgs.append(f'height {h:.1f} mm > {max_height_mm:.0f} mm')
    fonts = _run(['pdffonts', path]).splitlines()[2:]
    names = []
    for line in fonts:
        parts = line.split()
        if not parts:
            continue
        name = parts[0]
        names.append(name)
        if 'Type 3' in line:
            ok = False; msgs.append(f'Type 3 font {name} (set pdf.fonttype=42)')
        if 'arial' not in name.lower():
            ok = False; msgs.append(f'non-Arial font {name}')
        cols = line.split()
        # columns: name type [encoding] emb sub uni object ID
        if ' no ' in f' {" ".join(cols[-5:-2])} ':
            ok = False; msgs.append(f'font {name} not embedded')
    creator = re.search(r'Creator:\s+(.*)', info)
    if not (creator and creator.group(1).strip() == 'figkit'):
        msgs.append('note: not saved by figkit Canvas.save - grid, titles, key position and palette were NOT checked')
    png = None
    if preview:
        stem = path[:-4] if path.lower().endswith('.pdf') else path
        subprocess.run(['pdftoppm', '-png', '-r', '200', '-singlefile', path, stem + '_preview'])
        png = stem + '_preview.png'
    if not quiet:
        status = 'OK ' if ok else 'FAIL'
        print(f'[check] {status} {path}: {w:.1f} x {h:.1f} mm, fonts={sorted(set(names))}'
              + (f', preview={png}' if png else ''))
        for s in msgs:
            print(f'        - {s}')
    return ok, msgs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pdfs', nargs='+')
    ap.add_argument('--width', type=float, default=183.0)
    ap.add_argument('--max-height', type=float, default=220.0)
    ap.add_argument('--no-preview', action='store_true')
    a = ap.parse_args()
    bad = 0
    for p in a.pdfs:
        ok, _ = check_pdf(p, a.width, a.max_height, preview=not a.no_preview)
        bad += not ok
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
