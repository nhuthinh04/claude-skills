#!/usr/bin/env python3
"""Worked examples of slide figures drawn by script (academic-slides skill, slidefig.py).

Copy the function closest to your message into <deck>_figs.py next to the .tex, feed it your own data,
and run it from the slide folder:  python3 <deck>_figs.py  ->  figures/*.pdf (+ _preview.png).
The data here is made up: a figure drawn from made-up data is captioned \\figillus on the slide.

  fig_relations     "there are N kinds of X"      one panel per kind, colour-coded, explanation underneath
  fig_threshold     "why this cut-off"            histogram of the real values, cut line, share beyond it
  fig_before_after  "what this step does"         the same data before and after, side by side
  fig_pipeline      "how raw data becomes input"  objects -> representation, shared key below
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path += [HERE, os.path.join(HERE, "..", "..", "scripts")]   # deck folder, or inside the skill
import slidefig as sf  # noqa: E402


def fig_relations(path="figures/fig_relations.pdf"):
    kinds = [("cạnh kề", "gray", ["hai phần tử liền nhau", "trong cùng một chuỗi"]),
             ("cạnh tắt", "blue", ["bỏ qua phần tử ở giữa,", "nối hai đầu"]),
             ("cạnh rẽ nhánh", "orange", ["chuỗi đối diện", "chuyển sang nhánh khác"]),
             ("cạnh lân cận", "purple", ["khoảng cách d < r,", "thêm vào lúc chạy"])]
    fig, cv = sf.canvas(142, 40)
    for p, (name, color, words) in zip(sf.panels(142, 4, gap=3), kinds):
        sf.heading(cv, p.cx, 37, name, color)
        a, b = p.cx - 8, p.cx + 8
        dy = 3 if name == "cạnh lân cận" else 0
        for x, y, lab in ((a, 25 + dy, "a"), (b, 25 - dy, "b")):
            sf.capsule(cv, x, y, 5.5, 11)
            sf.node(cv, x, y + 2.5, r=1.4, color="blue")
            sf.node(cv, x, y - 2.5, r=1.4, color="gray")
            sf.text(cv, x, y + 6.8, lab, color="ink")
        if name == "cạnh lân cận":
            sf.line(cv, (a + 2.8, 26.8), (b - 2.8, 23.2), color, lw=1.6, dashed=True)
            sf.text(cv, p.cx + 1, 27, "d", color=color)
        elif name == "cạnh tắt":
            sf.node(cv, p.cx, 25, r=1.2, color="gray", fill=False)
            sf.arrow(cv, (a + 2.8, 28), (b - 2.8, 28), color, lw=1.6, bend=-0.45)
        else:
            sf.line(cv, (a + 2.8, 25), (b - 2.8, 25), color, lw=2.2)
            if name == "cạnh rẽ nhánh":
                sf.arrow(cv, (b + 2.8, 22.5), (b + 7.5, 18.5), color, lw=1.0, bend=-0.3)
        sf.explain(cv, p.cx, 14.5, words)
    return sf.save(fig, path)


def fig_threshold(path="figures/fig_threshold.pdf"):
    rng = np.random.default_rng(0)
    values = np.concatenate([rng.normal(-0.65, 0.11, 6000), rng.uniform(-0.12, 0.02, 90)])
    cut = -0.1
    share = 100 * np.mean(values > cut)
    fig, _ = sf.canvas(68, 40)
    ax = sf.data_axes(fig, 10, 8, 55, 29)
    bins = np.linspace(-1.05, 0.05, 56)
    ax.hist(values[values <= cut], bins=bins, color=sf.col("gray"))
    ax.hist(values[values > cut], bins=bins, color=sf.col("orange"))
    ax.set_yscale("log")
    ax.set_xlabel("năng lượng (đơn vị mô phỏng)")
    ax.set_ylabel("số mẫu")
    sf.threshold(ax, cut, f"ngưỡng −0,1\n{share:.1f} % bị loại".replace(".", ","))
    ax.set_xlim(-1.05, 0.42)
    return sf.save(fig, path)


def fig_before_after(path="figures/fig_before_after.pdf"):
    rng = np.random.default_rng(1)
    s = np.linspace(-1, 1, 60)
    base = np.c_[s, 0.22 * np.sin(3.2 * s)]
    fig, cv = sf.canvas(68, 40)
    colors = ["blue", "green", "orange", "purple"]
    for k, color in enumerate(colors * 2):
        noisy = base + rng.normal(0, 0.02, base.shape)
        th = rng.uniform(0, np.pi)
        rot = noisy @ np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
        cv.plot(16 + 12 * rot[:, 0], 22 + 12 * rot[:, 1], ".", ms=1.4, color=sf.col(color))
        cv.plot(52 + 12 * noisy[:, 0], 22 + 12 * noisy[:, 1], ".", ms=1.4, color=sf.col(color))
    sf.arrow(cv, (30.5, 22), (37.5, 22), "muted", lw=1.0, head=7)
    sf.explain(cv, 16, 7.5, ["trước: mỗi mẫu", "xoay một hướng"])
    sf.explain(cv, 52, 7.5, ["sau căn chỉnh:", "so sánh được"])
    return sf.save(fig, path)


def fig_pipeline(path="figures/fig_pipeline.pdf"):
    fig, cv = sf.canvas(142, 38)
    left, right = sf.panels(142, 2, gap=18)
    sf.heading(cv, left.cx, 35, "dữ liệu thô: 16 phần tử", "gray")
    sf.heading(cv, right.cx, 35, "đồ thị: 8 nút, mỗi nút là một cặp", "blue")
    xs = left.x + 6 + np.arange(8) * 7.0
    for x in xs:
        sf.node(cv, x, 25, r=1.5, color="blue")
        sf.node(cv, x, 16, r=1.5, color="gray")
        sf.line(cv, (x, 23.4), (x, 17.6), "gray", lw=0.7, dashed=True)
    for x0, x1 in zip(xs[:-1], xs[1:]):
        sf.arrow(cv, (x0 + 1.5, 25), (x1 - 1.5, 25), "blue", head=3.5)
        sf.arrow(cv, (x1 - 1.5, 16), (x0 + 1.5, 16), "gray", head=3.5)
    sf.arrow(cv, (left.x1 + 3, 20.5), (right.x - 3, 20.5), "muted", lw=1.2, head=8)
    gx = right.x + 6 + np.arange(8) * 7.0
    for i, x in enumerate(gx):
        if i:
            sf.line(cv, (gx[i - 1], 20.5), (x, 20.5), "gray", lw=1.8)
    sf.line(cv, (gx[1], 20.5), (gx[6], 20.5), "gray", lw=1.8)
    sf.arrow(cv, (gx[1], 22), (gx[6], 22), "orange", lw=1.0, bend=-0.28)
    for i, x in enumerate(gx):
        sf.node(cv, x, 20.5, r=1.9, color="blue")
    sf.ring(cv, gx[3], 20.5, r=3.1)
    sf.text(cv, gx[3], 14.8, "một nút", va="top")
    sf.legend(fig, cv, 4, [("dot", "blue", "phần tử / nút"), ("dash", "gray", "ghép cặp"),
                           ("line", "gray", "cạnh kề"), ("line", "orange", "cạnh tắt")])
    return sf.save(fig, path)


if __name__ == "__main__":
    for make in (fig_relations, fig_threshold, fig_before_after, fig_pipeline):
        make()
