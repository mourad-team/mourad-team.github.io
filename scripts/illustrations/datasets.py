"""Banner illustrations for the Datasets page (one per dataset).

Run:  python3 scripts/illustrations/datasets.py
Out:  public/illustrations/datasets/<dataset-slug>.svg
Use:  set `illustration: /illustrations/datasets/<dataset-slug>.svg` in the dataset's Markdown.

Reuses the primitives of research_areas.py and workshops.py, so the banners
match the research-area cards, the workshop banners and the project banners.
Each banner reads left to right in three stages: where the data comes from,
how the dataset is built, and what it is used for.

Domain model for HYDRO-DATASET (Nordic snow hydrology, SMHI stations, 2015-2024):

  (1) Station network   an isometric snowy landscape with weather stations
                        (posts with a snow-depth sensor) spread over it
  (2) Harmonisation     four daily series (snow depth, air temperature,
                        precipitation, discharge) stack into a NetCDF cube:
                        Tier 0 (observations), then Tier 1 with the derived
                        snow parameters as an extra pink layer on top
  (3) Benchmarking      a season of snow water equivalent (accumulation, peak
                        in pink, melt-out) and model skill bars with a check

Domain model for AquaNord-SE (Swedish inland water quality, 2000-2025):

  (1) Modalities        a satellite over a lake (Earth observation), a weather
                        cloud (reanalysis), a sampling buoy (in-situ chemistry)
                        and the lake's catchment outline (static descriptors)
  (2) Station-date key  five coloured modality columns joined row by row on one
                        key column (pink key) into a single table
  (3) Evaluation        an elongated country with monitoring stations and the
                        latitudinal split line (pink, 61N), plus a time axis
                        split into training years and test years (pink)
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


# ---------------------------------------------------------------- shared pieces
def station(x, y, col=P600, s=1.0):
    """Weather station: a post with a snow-depth sensor arm and a small base."""
    path(f"M{x},{y} v{-26 * s:.1f}", col, 1.8)
    path(f"M{x},{y - 24 * s:.1f} h{9 * s:.1f}", col, 1.6)
    rrect(x + 7 * s, y - 27 * s, 6 * s, 5 * s, "white", col, 1.2, 1.5)
    path(f"M{x + 10 * s:.1f},{y - 21 * s:.1f} v{8 * s:.1f}", P300, 1, dash="2 2")
    poly([(x - 4 * s, y), (x + 4 * s, y), (x + 2 * s, y - 4 * s), (x - 2 * s, y - 4 * s)], col)


def iso_box(x, y, w, d, h, top, left, right, stroke="white"):
    """Isometric box with its front-bottom corner at (x, y): w along +x, d along -x."""
    a, b = .87, .5
    A = (x, y)
    Bp = (x + w * a, y - w * b)
    Dp = (x - d * a, y - d * b)
    Cp = (Bp[0] - d * a, Bp[1] - d * b)
    up = lambda p: (p[0], p[1] - h)  # noqa: E731
    poly([Dp, A, up(A), up(Dp)], left, stroke, .8)
    poly([A, Bp, up(Bp), up(A)], right, stroke, .8)
    poly([up(A), up(Bp), up(Cp), up(Dp)], top, stroke, .8)
    return A, Bp, Cp, Dp


def mini_chart(x, y, w, h, fn, col, fill=None, n=32):
    pts = [(x + w * k / n, y + h - h * fn(k / n)) for k in range(n + 1)]
    d = "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts)
    if fill:
        path(d + f" L{x + w:.1f},{y + h:.1f} L{x:.1f},{y + h:.1f} Z", "none", 0, fill=fill)
    path(d, col, 1.8)
    return pts


# ---------------------------------------------------------------- HYDRO-DATASET
def scene_hydro():
    random.seed(11)
    n, a, b = 8, 15, 7.5

    # ---------------- (1) Nordic station network
    def land(i, j):
        if i + j <= 6 or random.random() < .25:
            return random.choice(["#ffffff", "#ffffff", P50])
        if abs(i - j + 1) <= .5 and i + j > 6:
            return random.choice([P400, P500])
        return random.choice([P100, P200, P200])

    iso = slab(140, 92, n, a, b, land, P300)
    sites = [(1.5, 1.2), (3.6, 1.0), (1.0, 4.0), (5.6, 2.4), (3.0, 3.6), (6.5, 5.2), (4.4, 6.0), (2.0, 6.6)]
    for i, j in sorted(sites, key=lambda s: s[0] + s[1]):
        x, y = iso(i, j)
        station(x, y, P600, .8)
    snowflake(58, 66, 7, P400, 1.6)
    snowflake(236, 58, 5, P300, 1.4)
    snowflake(210, 92, 4, P300, 1.2)
    stage_label(30, 256, 1)

    fat_arrow(262, 150)

    # ---------------- (2) harmonisation into a NetCDF cube
    sx, sy, sw, sh = 322, 50, 112, 34
    series = [
        (lambda t: .15 + .75 * max(0, _m.sin(_m.pi * min(1, t * 1.35))) ** .8, P500, P100),  # snow depth
        (lambda t: .5 + .38 * _m.sin(2 * _m.pi * (t - .2)) + .05 * _m.sin(t * 40), A400, None),  # air temp
        (lambda t: .1 + .7 * random.random() ** 3, P400, None),  # precipitation
        (lambda t: .12 + .78 * _m.exp(-((t - .74) / .1) ** 2) + .06 * t, P600, P50),  # discharge
    ]
    for k, (fn, col, fill) in enumerate(series):
        y = sy + k * (sh + 8)
        rrect(sx, y, sw, sh, "white", P200, 1.3, 7, 'filter="url(#shadow)"')
        if k == 2:  # precipitation as bars
            for m in range(16):
                hgt = (sh - 12) * fn(m / 16)
                rrect(sx + 8 + m * 6.2, y + sh - 6 - hgt, 3.6, hgt, col, r=1)
        else:
            mini_chart(sx + 8, y + 6, sw - 16, sh - 12, fn, col, fill)
        path(f"M{sx + sw + 4},{y + sh / 2} C{sx + sw + 26},{y + sh / 2} {sx + sw + 22},{150} {sx + sw + 44},{150}",
             LINE, 1.4)
    path(f"M{sx + sw + 44},150 h8", "#7b8ba1", 1.8, marker="arr")

    # Tier 0 cube (observations) and Tier 1 (+ derived snow parameters, pink)
    cx, cy = 534, 214
    layers = [P300, P400, P500, P600]
    for k, col in enumerate(layers):
        iso_box(cx, cy - k * 17, 74, 56, 15, mix(col, .15), mix(col, .3), mix(col, -.1))
    iso_box(cx, cy - 4 * 17 - 4, 74, 56, 13, A300, A100, A400)
    # grid lines on the top face: station x day
    A_, Bp, Cp, Dp = (cx, cy - 4 * 17 - 4 - 13), None, None, None
    a_, b_ = .87, .5
    for t in (1 / 3, 2 / 3):
        x0, y0 = cx + 74 * a_ * t, cy - 85 - 74 * b_ * t
        path(f"M{x0:.1f},{y0:.1f} l{-56 * a_:.1f},{-56 * b_:.1f}", "white", 1, extra='opacity=".8"')
        x0, y0 = cx - 56 * a_ * t, cy - 85 - 56 * b_ * t
        path(f"M{x0:.1f},{y0:.1f} l{74 * a_:.1f},{-74 * b_:.1f}", "white", 1, extra='opacity=".8"')
    snowflake(cx + 6, cy - 112, 6, A600, 1.6)
    stage_label(352, 256, 2)

    fat_arrow(650, 150)

    # ---------------- (3) benchmarking
    gx, gy, gw, gh = 712, 34, 224, 120
    rrect(gx, gy, gw, gh, "white", P200, 1.6, 12, 'filter="url(#shadow)"')
    x0, y0 = gx + 16, gy + gh - 16
    path(f"M{x0},{y0} h{gw - 28}", MUTED, 1.4, marker="arr")
    path(f"M{x0},{y0} v{-gh + 30}", MUTED, 1.4, marker="arr")

    def swe(t):  # one hydrological winter: slow accumulation, sharp melt
        if t < .68:
            return .85 * (t / .68) ** 1.25
        return max(0, .85 * (1 - ((t - .68) / .2) ** 1.6))

    pts = mini_chart(x0 + 4, gy + 22, gw - 40, gh - 42, swe, P500, P100, n=48)
    px, py = min(pts, key=lambda p: p[1])
    path(f"M{px:.1f},{py:.1f} V{y0}", A300, 1.2, dash="3 3")
    circle(px, py, 4.2, A500, "white", 1.6)
    # melt-out day
    mx = next(p for p in pts if p[0] > px and p[1] >= y0 - .5)[0] if any(p[0] > px and p[1] >= y0 - .5 for p in pts) else px + 40
    circle(mx, y0, 3, P600)

    bx, by, bw, bh = 712, 166, 224, 74
    rrect(bx, by, bw, bh, "white", P200, 1.6, 12, 'filter="url(#shadow)"')
    for k, (v, col) in enumerate([(.45, P200), (.6, P300), (.72, P400), (.66, P300), (.88, A400)]):
        hgt = (bh - 22) * v
        rrect(bx + 18 + k * 26, by + bh - 11 - hgt, 16, hgt, col, r=3)
    path(f"M{bx + 12},{by + bh - 11} h{150}", LINE, 1.2)
    circle(bx + 194, by + bh / 2, 17, A500, "white", 2)
    path(f"M{bx + 186},{by + bh / 2} l5.5,5.5 l10,-11", "white", 3)
    stage_label(732, 256, 3)


# ---------------------------------------------------------------- AquaNord-SE
def scene_aquanord():
    random.seed(7)

    # ---------------- (1) four modalities around one lake
    rrect(24, 30, 236, 206, "white", P200, 1.6, 14, 'filter="url(#shadow)"')
    add('<clipPath id="lk"><rect x="25" y="31" width="234" height="204" rx="13"/></clipPath><g clip-path="url(#lk)">')
    rrect(25, 31, 234, 204, P50, r=13)
    # catchment outline (static descriptors)
    path("M48,150 C52,110 96,92 138,96 C190,100 236,122 240,160 C244,204 196,226 140,224 "
         "C86,222 44,196 48,150 Z", P300, 1.6, dash="6 4", fill=mix(P100, .4))
    # rivers feeding the lake
    path("M74,120 C92,136 104,146 118,156", P400, 2.4)
    path("M220,134 C204,146 190,152 176,160", P400, 2.4)
    # lake
    path("M104,170 C104,146 150,140 178,152 C204,164 196,196 160,200 C126,204 104,194 104,170 Z",
         "white", 1.2, fill="url(#river)")
    for wx, wy in ((116, 186), (134, 186), (178, 184)):
        path(f"M{wx},{wy} q4,-3 8,0 q4,3 8,0", "white", 1.2, extra='opacity=".8"')
    # buoy with a sampling bottle (in-situ chemistry)
    bx, by = 160, 168
    poly([(bx - 6, by), (bx + 6, by), (bx + 4, by - 11), (bx - 4, by - 11)], A400, A600, 1.2)
    path(f"M{bx},{by - 11} v-10", A600, 1.6)
    circle(bx, by - 23, 3, A500)
    rrect(bx + 16, by - 38, 12, 20, "white", A500, 1.4, 3)
    rrect(bx + 16, by - 28, 12, 10, A300, r=2)
    path(f"M{bx + 22},{by - 38} v-4", A500, 1.6)
    add("</g>")
    # satellite with its cone (Earth observation)
    satellite(70, 50, .78)
    poly([(76, 62), (110, 160), (190, 160), (86, 66)], "url(#cone)")
    # weather cloud (reanalysis)
    cx, cy = 206, 58
    for dx, dy, r in [(-18, 4, 12), (0, -4, 16), (18, 4, 12)]:
        circle(cx + dx, cy + dy, r, "white", P300, 1.4)
    rrect(cx - 30, cy + 2, 60, 14, "white", r=6)
    path(f"M{cx - 30},{cy + 16} h60", P300, 1.4)
    for k in range(4):
        path(f"M{cx - 18 + k * 12},{cy + 22} l-3,8", P400, 1.6)
    stage_label(30, 256, 1)

    fat_arrow(276, 140)

    # ---------------- (2) join on the station-date key
    tx, ty = 342, 40
    rows, rh = 8, 20
    mods = [(A300, 38), (P300, 34), (P500, 44), (P200, 30), (mix(P400, .2), 32)]  # in-situ, met, sat, static, derived
    # key column
    kx = tx
    rrect(kx, ty, 30, rows * rh, A100, A300, 1.4, 6)
    for r in range(rows):
        circle(kx + 15, ty + rh * r + rh / 2, 3.2, A500 if r != 3 else A600)
    # key icon above
    circle(kx + 9, ty - 14, 6, "white", A500, 2)
    path(f"M{kx + 15},{ty - 14} h13 m-4,0 v5 m-5,-5 v4", A500, 2)
    x = kx + 40
    for m, (col, wid) in enumerate(mods):
        rrect(x, ty, wid, rows * rh, "white", P200, 1.3, 6, 'filter="url(#shadow)"')
        for r in range(rows):
            miss = random.random() < (.18 if m in (0, 2) else .05)
            fill = "none" if miss else mix(col, random.uniform(-.05, .35))
            stroke = LINE if miss else "none"
            rrect(x + 4, ty + rh * r + 4, wid - 8, rh - 8, fill, stroke, 1, 3)
        x += wid + 8
    # highlighted joined row
    rrect(kx - 4, ty + rh * 3 + 1, x - kx - 4, rh - 2, "none", A500, 1.8, 5)
    stage_label(352, 256, 2)

    fat_arrow(618, 140)

    # ---------------- (3) evaluation protocols
    # elongated country with stations and a latitudinal split line
    mx, my, mw, mh = 680, 26, 112, 214
    rrect(mx, my, mw, mh, "white", P200, 1.6, 12, 'filter="url(#shadow)"')
    country = ("M752,40 C766,46 770,62 762,78 C756,92 766,104 758,118 C750,134 754,150 744,166 "
               "C736,182 742,198 730,212 C720,224 704,228 700,216 C696,202 706,190 704,176 "
               "C702,160 712,146 714,130 C716,112 724,98 728,80 C732,62 738,46 752,40 Z")
    path(country, P400, 1.6, fill=P100)
    pts = [(748, 58), (742, 74), (750, 92), (736, 104), (744, 116), (726, 132), (738, 144), (722, 158),
           (732, 170), (716, 184), (726, 194), (712, 204), (720, 210), (730, 182), (744, 132)]
    split_y = 126
    for x, y in pts:
        circle(x, y, 2.8, P600 if y > split_y else A500)
    path(f"M{mx + 8},{split_y} h{mw - 16}", A500, 1.8, dash="6 4")

    # time axis: training years then test years
    tx2, ty2, tw2 = 808, 40, 128
    rrect(tx2, ty2 - 14, tw2, 100, "white", P200, 1.6, 12, 'filter="url(#shadow)"')
    seg = (tw2 - 28) / 26
    for k in range(26):
        col = A400 if k >= 21 else P300 + ""
        rrect(tx2 + 14 + k * seg, ty2 + 30, seg - 1.2, 18, col if k >= 21 else mix(P300, .15 * (k % 2)), r=1)
    path(f"M{tx2 + 14},{ty2 + 58} h{tw2 - 28}", MUTED, 1.4, marker="arr")
    for k in (0, 21):
        path(f"M{tx2 + 14 + k * seg:.1f},{ty2 + 54} v8", MUTED, 1.2)
    # spatial folds: groups of stations
    fx, fy, fw = 808, 140, 128
    rrect(fx, fy, fw, 100, "white", P200, 1.6, 12, 'filter="url(#shadow)"')
    for g in range(5):
        col = A400 if g == 2 else [P200, P300, P400, P300, P200][g]
        for r in range(3):
            circle(fx + 22 + g * 21, fy + 28 + r * 22, 6, col, "white", 1.4)
    circle(fx + fw - 4, fy + 96, 15, A500, "white", 2)
    path(f"M{fx + fw - 12},{fy + 96} l5.5,5.5 l10,-11", "white", 3)
    stage_label(700, 256, 3)


SCENES = {"hydro-dataset": scene_hydro, "aquanord-se": scene_aquanord}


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
    out_dir = os.path.join(root, "public", "illustrations", "datasets")
    os.makedirs(out_dir, exist_ok=True)
    for slug in SCENES:
        p, n = build(slug, out_dir)
        print(f"{slug:20s} {n:4d} elements -> {os.path.relpath(p, root)}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # debugging block: report what failed and where
        print(f"[datasets] {type(e).__name__}: {e}", file=sys.stderr)
        traceback.print_exc()
        sys.exit(1)
