#!/usr/bin/env python3
"""Create a report folder from the HUST LaTeX template.

    python new_report.py <dir> [--kind btl|doan|luanvan] [--who sv|hv] [--size 13] [--spacing 1.2]
                               [--chapters 4] [--members 3]

Writes the .tex files, hustreport.sty, the logo, so_lieu.json (numbers) and yeu_cau.json (limits for
check_report.py). Never overwrites: stops if <dir> already holds a main.tex.
"""
import argparse, json, os, shutil, sys

SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(SK, "assets", "latex")
# kind: title on the cover, default person, pages switched on in main.tex
KINDS = {"btl": ("BÁO CÁO BÀI TẬP LỚN", "sv", {"PHAN_CONG"}),
         "doan": ("ĐỒ ÁN TỐT NGHIỆP", "sv", {"NHAN_XET", "CAM_DOAN", "TOM_TAT", "VIET_TAT"}),
         "luanvan": ("LUẬN VĂN THẠC SĨ", "hv", {"CAM_DOAN", "TOM_TAT", "VIET_TAT"})}
PAGES = ("PHAN_CONG", "NHAN_XET", "CAM_DOAN", "TOM_TAT", "VIET_TAT")
WHO = {"sv": ("Sinh viên", "MSSV"), "hv": ("Học viên", "MSHV")}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dir")
    ap.add_argument("--kind", choices=KINDS, default="btl")
    ap.add_argument("--who", choices=WHO, help="default: sv, or hv for luanvan")
    ap.add_argument("--size", type=float, default=13, help="body size in pt")
    ap.add_argument("--spacing", type=float, default=1.2, help="line spacing factor; 1.0 = none")
    ap.add_argument("--chapters", type=int, default=4)
    ap.add_argument("--members", type=int, help="default: 3 for btl, else 1")
    a = ap.parse_args()
    title, who, on = KINDS[a.kind]
    who = WHO[a.who or who]
    members = a.members or (3 if a.kind == "btl" else 1)
    if a.chapters < 2 or members < 1:
        ap.error("need at least 2 chapters and 1 member")
    if os.path.exists(os.path.join(a.dir, "main.tex")):
        sys.exit(f"ERROR: {a.dir}/main.tex exists; nothing written")
    for f in ("main.tex", "hustreport.sty", "hinh/hust_logo.png", "IEEEtran.bst"):
        if not os.path.isfile(os.path.join(A, f)):
            sys.exit(f"ERROR: {A}/{f} is missing - the skill install is incomplete (re-clone it)")
    clash = [f for f in os.listdir(A) if os.path.isfile(os.path.join(a.dir, f))]
    if clash:
        sys.exit(f"ERROR: {a.dir} already holds {', '.join(clash)}; nothing written")

    os.makedirs(os.path.join(a.dir, "hinh"), exist_ok=True)
    fill = {"CO": f"{a.size:g}", "GIAN": f"{a.spacing:g}", "LOAI": title, "GOI": who[0], "MASO": who[1],
            "HOCPHAN": "[điền]" if a.kind == "btl" else "",
            "NHOM": "NHÓM [điền]" if members > 1 else "",
            "THANHVIEN": "%\n  " + "%\n  ".join([r"\nguoi{[Họ và tên: điền]}{[điền]}"] * members),
            "CHUONG": "\n".join(rf"\input{{Chapter {i}}}" for i in range(1, a.chapters + 1)),
            **{p: "" if p in on else "%" for p in PAGES}}
    for f in sorted(os.listdir(A)):
        src = os.path.join(A, f)
        if os.path.isdir(src) or f.startswith("chuong_mau") or f == "ORIGIN.md":
            continue
        if f in ("main.tex", "thong_tin.tex"):
            s = open(src, encoding="utf-8").read()
            for k, v in fill.items():
                s = s.replace(f"@{k}@", v)
            open(os.path.join(a.dir, f), "w", encoding="utf-8").write(s)
        else:
            shutil.copyfile(src, os.path.join(a.dir, f))
    shutil.copyfile(os.path.join(A, "hinh", "hust_logo.png"), os.path.join(a.dir, "hinh", "hust_logo.png"))
    for i in range(1, a.chapters + 1):
        t = f"chuong_mau_{i}.tex" if i < 3 else "chuong_mau.tex"
        s = open(os.path.join(A, t), encoding="utf-8").read().replace("@SO@", str(i))
        open(os.path.join(a.dir, f"Chapter {i}.tex"), "w", encoding="utf-8").write(s)
    json.dump({"co_chu": a.size, "goi": who[0].lower(),
               "ten_tep": "bao_cao", "trang_tong": [None, None], "trang_chuong": {str(i): [None, None] for i in range(1, a.chapters + 1)},
               "tai_lieu": [None, None], "sach_toi_thieu": 0, "chu_hinh_toi_thieu": 7},
              open(os.path.join(a.dir, "yeu_cau.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.path.insert(0, os.path.join(SK, "scripts"))
    import make_numbers
    make_numbers.build(a.dir)
    print(f"created {a.dir}/main.tex ({title}, {who[0].lower()}, {a.size:g} pt, spacing {a.spacing:g})")
    print("next: fill thong_tin.tex, put the lecturer's limits in yeu_cau.json, then run check_report.py --build")


if __name__ == "__main__":
    main()
