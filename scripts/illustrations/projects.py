"""Banner illustrations for the Projects section of the Research page.

Run:  python3 scripts/illustrations/projects.py
Out:  public/illustrations/projects/<project-slug>.svg
Use:  set `illustration: /illustrations/projects/<project-slug>.svg` in the project's Markdown.

Reuses the primitives of research_areas.py and workshops.py, so the banners
match the research-area cards and the workshop banners.

Domain model for DIWA (Digital Waters Flagship: digital twins of real-world
water systems), left to right in three stages:

  (1) Real water system  an isometric catchment (snow, land, lake) observed by a
                         satellite, a water-quality buoy and a river gauge
  (2) Digital twin       the same catchment mirrored as a translucent model grid
                         with simulated state columns (water storage, quality);
                         the hotspot cell is pink. Two curved arrows form the
                         twin loop: observations flow in (blue), decisions flow
                         back (pink)
  (3) Decision support   scenario projections fanning out (the chosen one in
                         pink) and a water-quality gauge with a check

The members' contributions sit on these stages: snow and hydrology mapping from
satellite data (stage 1 to 2), machine learning for inland water quality (the
buoy and quality columns), and AI-supported digital twins for environmental
decision-making (stage 2 to 3).
"""

import math as _m
import os
import random
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import research_areas as ra  # noqa: E402
from research_areas import (  # noqa: E402
    A100, A300, A400, A500, A600, LINE, MUTED, P50, P100, P200, P300, P400, P500, P600, P700,
    add, circle, mix, path, poly, rrect,
)
from workshops import background, fat_arrow, satellite, slab, snowflake, stage_label  # noqa: E402

W, H = 960, 280


def catchment_cell(i, j, n):
    """Land cover of the toy catchment: snow in the far corner, a lake, a river."""
    if i + j <= 3:
        return "snow"
    if (i - 5.2) ** 2 + (j - 5.0) ** 2 < 3.2:
        return "lake"
    if abs(i - j) <= .5 and 3 < i + j < 8:
        return "river"
    return "land"


def prism(x, y, w, d, h, col):
    """Small isometric column standing on (x, y): a simulated state value."""
    poly([(x, y), (x + w, y + d), (x + w, y + d - h), (x, y - h)], mix(col, -.12), "white", .6)
    poly([(x + w, y + d), (x + 2 * w, y), (x + 2 * w, y - h), (x + w, y + d - h)], mix(col, -.3), "white", .6)
    poly([(x, y - h), (x + w, y - h - d), (x + 2 * w, y - h), (x + w, y - h + d)], mix(col, .25), "white", .6)


def scene_diwa():
    random.seed(5)
    n, a, b = 8, 17, 8.5

    # ---------------- (1) real water system
    satellite(66, 46, .9)
    poly([(70, 60), (60, 140), (260, 140), (82, 66)], "url(#cone)")
    path("M70,60 L60,140 M82,66 L260,140", P300, 1.3, dash="4 4")

    def real(i, j):
        k = catchment_cell(i, j, n)
        if k == "snow":
            return random.choice(["#ffffff", P50])
        if k in ("lake", "river"):
            return random.choice([P500, P600])
        return random.choice([P100, P200, P200, P300])

    iso = slab(164, 98, n, a, b, real, P400)
    # buoy on the lake
    bx, by = iso(5.2, 5.0)
    path(f"M{bx - 14},{by + 4} q7,-4 14,0 q7,4 14,0", "white", 1.6)
    poly([(bx - 6, by), (bx + 6, by), (bx + 4, by - 12), (bx - 4, by - 12)], A400, A600, 1.2)
    path(f"M{bx},{by - 12} v-12", A600, 1.6)
    circle(bx, by - 26, 3, A500)
    for r in (7, 12):
        path(f"M{bx - r * .7},{by - 26 - r * .7} A{r},{r} 0 0 1 {bx + r * .7},{by - 26 - r * .7}", A300, 1.4)
    # river gauge at the outlet
    gx, gy = iso(3.2, 2.7)
    rrect(gx - 3, gy - 30, 7, 30, "white", P600, 1.3, 2)
    for k in range(3):
        path(f"M{gx - 3},{gy - 25 + k * 8} h5", P600, 1.1)
    snowflake(*iso(1.6, .3), 6, P500, 1.6)
    stage_label(30, 256, 1)

    # ---------------- twin loop arrows
    path("M302,104 C336,70 392,70 426,104", P400, 2.4, marker="arr")
    path("M426,196 C392,230 336,230 302,196", A500, 2.4, marker="arrp")
    for k, col in enumerate((P300, P400, P500)):
        circle(354 + k * 10, 79, 2.6, col)
    for k, col in enumerate((A300, A400, A500)):
        circle(374 - k * 10, 221, 2.6, col)

    # ---------------- (2) digital twin
    def twin(i, j):
        k = catchment_cell(i, j, n)
        if k in ("lake", "river"):
            return mix(P300, .45)
        if k == "snow":
            return "#ffffff"
        return mix(P100, .4)

    tiso = slab(564, 98, n, a, b, twin, P300)
    # wireframe overlay
    for i in range(n + 1):
        x1, y1 = tiso(i, 0)
        x2, y2 = tiso(i, n)
        path(f"M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}", P400, .9, extra='opacity=".6"')
        x1, y1 = tiso(0, i)
        x2, y2 = tiso(n, i)
        path(f"M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}", P400, .9, extra='opacity=".6"')
    # simulated state columns, drawn back to front
    cols = [(1.5, 4.5, 18, P400), (2.5, 5.5, 26, P500), (3.5, 2.5, 14, P300), (4.5, 6.5, 22, P500),
            (5.5, 3.5, 30, P600), (5.6, 5.4, 40, A400), (6.5, 4.5, 20, P400), (6.5, 6.6, 16, P300)]
    for ci, cj, h, col in sorted(cols, key=lambda c: c[0] + c[1]):
        x, y = tiso(ci, cj)
        prism(x - 8, y, 8, 4, h * 1.15, col)
    # hotspot ring on the twin lake
    hx, hy = tiso(5.2, 5.0)
    add(f'<ellipse cx="{hx:.1f}" cy="{hy + 4:.1f}" rx="30" ry="15" fill="none" stroke="{A500}" '
        f'stroke-width="1.8" stroke-dasharray="5 4"/>')
    stage_label(440, 256, 2)

    fat_arrow(706, 140)

    # ---------------- (3) decision support
    cx, cy, cw, ch = 764, 34, 172, 118
    rrect(cx, cy, cw, ch, "white", P200, 1.6, 12, 'filter="url(#shadow)"')
    x0, y0, x1 = cx + 16, cy + ch - 18, cx + cw - 14
    path(f"M{x0},{y0} h{x1 - x0}", MUTED, 1.4, marker="arr")
    path(f"M{x0},{y0} v{-ch + 34}", MUTED, 1.4, marker="arr")
    xm = x0 + (x1 - x0) * .42
    hist = [(x0 + 2, y0 - 30), (x0 + 18, y0 - 38), (x0 + 34, y0 - 34), (x0 + 50, y0 - 44), (xm, y0 - 46)]
    path("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in hist), P600, 2.2)
    path(f"M{xm:.1f},{y0} v{-ch + 40}", LINE, 1.2, dash="3 3")
    for end, col, dash, w in [(-80, P300, "5 4", 1.8), (-58, A500, None, 2.6), (-22, P300, "5 4", 1.8)]:
        path(f"M{xm:.1f},{y0 - 46} C{xm + 30:.1f},{y0 - 46} {x1 - 40},{y0 + end * .7} {x1 - 6},{y0 + end}",
             col, w, dash=dash)
    circle(x1 - 6, y0 - 58, 3.6, A500, "white", 1.4)
    # water-quality gauge
    gx, gy, r = 812, 222, 34
    rrect(764, 166, 172, 74, "white", P200, 1.6, 12, 'filter="url(#shadow)"')
    for k, col in enumerate((A300, mix(P300, .2), P400)):
        a0, a1 = _m.pi * (1 - k / 3), _m.pi * (1 - (k + 1) / 3)
        path(f"M{gx + r * _m.cos(a0):.1f},{gy - r * _m.sin(a0):.1f} "
             f"A{r},{r} 0 0 1 {gx + r * _m.cos(a1):.1f},{gy - r * _m.sin(a1):.1f}", col, 8,
             extra='opacity=".95"')
    ang = _m.pi * .26
    path(f"M{gx},{gy} L{gx + (r - 6) * _m.cos(ang):.1f},{gy - (r - 6) * _m.sin(ang):.1f}", P700, 2.6)
    circle(gx, gy, 4, P700)
    # check badge
    circle(896, 202, 16, A500, "white", 2)
    path("M888,202 l5.5,5.5 l10,-11", "white", 3)
    stage_label(784, 256, 3)


SCENES = {"diwa": scene_diwa}


def build(slug, out_dir):
    ra.OUT.clear()
    background()
    SCENES[slug]()
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
           f'role="img" aria-hidden="true">' + ra.DEFS + "\n".join(ra.OUT) + "</svg>")
    import xml.dom.minidom
    xml.dom.minidom.parseString(svg)  # raises on malformed markup (e.g. a duplicate attribute)
    if svg.count("<svg") != 1 or "nan" in svg:
        raise ValueError(f"{slug}: malformed SVG output")
    p = os.path.join(out_dir, f"{slug}.svg")
    with open(p, "w", encoding="utf-8") as f:
        f.write(svg)
    return p, len(ra.OUT)


def main():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    out_dir = os.path.join(root, "public", "illustrations", "projects")
    os.makedirs(out_dir, exist_ok=True)
    for slug in SCENES:
        p, n = build(slug, out_dir)
        print(f"{slug:20s} {n:4d} elements -> {os.path.relpath(p, root)}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # debugging block: report what failed and where
        print(f"[projects] {type(e).__name__}: {e}", file=sys.stderr)
        traceback.print_exc()
        sys.exit(1)
