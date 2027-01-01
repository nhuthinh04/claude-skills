#!/usr/bin/env python3
"""so_lieu.json -> so_lieu.tex: every number in the report comes from a result file.

    python make_numbers.py <report_dir> [--check]      --check: only tell whether so_lieu.tex is up to date

so_lieu.json maps a name to where its value lives; print it in the text with \\SL{name}:
  "do_nhay": {"file": "../ket_qua/C.json", "key": "S", "digits": 2}
  "sai_so":  {"file": "../ket_qua/hoi_tu.csv", "column": "loi", "row": -1, "scale": 100, "digits": 1}
  "w_max":   {"file": "../ket_qua/C.npz", "key": "w", "index": [6], "scale": 1e6, "digits": 2, "sign": true}
  "gioi_han": {"value": 375, "digits": 0, "source": "3000 MPa / 8, yêu cầu của thầy"}
Paths are relative to the report folder. key may be dotted ("bridge.S", "runs.0.S"). "value" needs a source.
Text values are printed as they are. Decimal comma; "point": true keeps the point (English reports).
"""
import csv, json, math, os, re, sys


def get(d, e):
    if "value" in e:
        if not e.get("source"):
            raise ValueError("a typed-in value needs a source")
        return e["value"]
    p = os.path.join(d, e["file"])
    if p.endswith(".csv"):
        with open(p, encoding="utf-8-sig", newline="") as f:
            x = list(csv.DictReader(f))[e.get("row", 0)][e["column"]]
        try:
            return float(x)
        except ValueError:
            return x
    if p.endswith(".npz"):
        import numpy as np
        x = np.load(p)[e["key"]]
    else:
        with open(p, encoding="utf-8") as f:
            x = json.load(f)
        for k in str(e["key"]).split(".") if "key" in e else []:
            x = x[int(k)] if isinstance(x, list) else x[k]
    for i in e.get("index", []):
        x = x[i]
    return x


def fmt(x, e):
    if isinstance(x, str):
        return x
    x = float(x) * e.get("scale", 1)
    if not math.isfinite(x):
        raise ValueError(f"value is {x}")
    s = f"{abs(x):.{e.get('digits', 2)}f}"
    neg = x < 0 and float(s) != 0
    if not e.get("point"):
        s = s.replace(".", ",")
    return ("\\ensuremath{-}" if neg else "+" if e.get("sign") and float(s.replace(",", ".")) else "") + s


def text(d):
    with open(os.path.join(d, "so_lieu.json"), encoding="utf-8") as f:
        spec = json.load(f)
    out, bad = ["% Do make_numbers.py sinh ra từ so_lieu.json. Không sửa tay.\n"], []
    for k, e in sorted(spec.items()):
        try:
            if not re.fullmatch(r"[\w.\-]+", k, re.A):
                raise ValueError("use only a-z, 0-9, _ . - in the name")
            out.append(f"\\expandafter\\def\\csname sl@{k}\\endcsname{{{fmt(get(d, e), e)}}}\n")
        except Exception as x:
            bad.append(f"{k}: {type(x).__name__}: {x}")
    if bad:
        raise SystemExit("ERROR: so_lieu.json\n  " + "\n  ".join(bad))
    return "".join(out)


def fresh(d):
    p = os.path.join(d, "so_lieu.tex")
    return os.path.exists(p) and open(p, encoding="utf-8").read() == text(d)


def build(d):
    t = text(d)
    with open(os.path.join(d, "so_lieu.tex"), "w", encoding="utf-8") as f:
        f.write(t)
    return t.count("\\csname")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--check"]
    if len(a) != 1 or a[0].startswith("-"):
        sys.exit(__doc__)
    if "--check" in sys.argv:
        ok = fresh(a[0])
        print("so_lieu.tex is up to date" if ok else "so_lieu.tex is OUT OF DATE: run make_numbers.py")
        sys.exit(not ok)
    print(f"{build(a[0])} numbers -> {a[0]}/so_lieu.tex")
