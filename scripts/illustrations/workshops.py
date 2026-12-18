"""Banner illustrations for the Workshops page (one per workshop).

Run:  python3 scripts/illustrations/workshops.py
Out:  public/illustrations/workshops/<event-slug>.svg
Use:  set `illustration: /illustrations/workshops/<event-slug>.svg` in the event's Markdown.

Reuses the primitives and site palette of research_areas.py, so the banners
match the research-area cards.

Domain model for HydroImaging 2026 ("Mining Imaging Data for Hydrological and
Environmental Modelling"), left to right in three stages:

  (1) Imaging data   satellite and UAV acquire imagery -> a stack of co-registered
                     layers (optical, SAR speckle, multispectral, DEM contours)
                     drawn as isometric slabs
  (2) Learning       a frozen foundation-model encoder (trapezoid + snowflake) maps
                     the stack to a latent scene cube (isometric tiled cube)
  (3) Modelling      a snow-fed catchment with its river, a discharge hydrograph
                     whose flood peak is marked in pink, and a snow-cover map

Stages are joined by fat block arrows; pink marks the outcome each stage is
about (the fused stack's mask layer, the flood peak, the mapped snow line).
"""

import math as _m
import os
import random
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import research_areas as ra  # noqa: E402
from research_areas import (  # noqa: E402
    A100, A300, A400, A500, LINE, MUTED, P50, P100, P200, P300, P400, P500, P600, P700,
    add, circle, mix, path, poly, rrect, text, trapezoid,
)

W, H = 960, 280


def background():
    rrect(0, 0, W, H, "url(#bg)", r=0)
    rrect(0, 0, W, H, "url(#dots)", r=0, extra='opacity=".7"')


def fat_arrow(x, yc, w=46, h=40):
    y = yc - h / 2
    poly([(x, y + h * .3), (x + w * .55, y + h * .3), (x + w * .55, y), (x + w, yc),
          (x + w * .55, y + h), (x + w * .55, y + h * .7), (x, y + h * .7)], P100, P400, 2.2)


def snowflake(cx, cy, r, col, w=1.8):
    for a in range(0, 180, 60):
        dx, dy = r * _m.cos(_m.radians(a)), r * _m.sin(_m.radians(a))
        path(f"M{cx - dx:.1f},{cy - dy:.1f} L{cx + dx:.1f},{cy + dy:.1f}", col, w)


def satellite(sx, sy, s=1.0):
    add(f'<g transform="translate({sx} {sy}) rotate(-24) scale({s})">')
    rrect(-46, -9, 30, 18, P300, P600, 1.6, 2)
    rrect(16, -9, 30, 18, P300, P600, 1.6, 2)
    for k in (1, 2):
        path(f"M{-46 + k * 10},-9 v18 M{16 + k * 10},-9 v18", P600, 1)
    path("M-16,0 h32", P600, 2)
    rrect(-10, -13, 20, 26, "white", P600, 2, 4, 'filter="url(#shadow)"')
    circle(0, 13, 4, A400)
    add("</g>")


def drone(cx, cy):
    for dx in (-24, 24):
        path(f"M{cx},{cy} L{cx + dx},{cy - 8}", P600, 2.4)
        add(f'<ellipse cx="{cx + dx}" cy="{cy - 11}" rx="13" ry="3.2" fill="{P200}" stroke="{P600}" stroke-width="1.4"/>')
    rrect(cx - 13, cy - 6, 26, 13, "white", P600, 2, 5, 'filter="url(#shadow)"')
    circle(cx, cy + 9, 3.6, A400)


def slab(cx, cy, n, a, b, fill_fn, edge):
    """Isometric n x n slab whose top face is coloured by fill_fn(i, j)."""
    def iso(i, j):
        return (cx + (i - j) * a, cy + (i + j) * b)
    L, B, R = iso(0, n), iso(n, n), iso(n, 0)
    poly([L, B, (B[0], B[1] + 6), (L[0], L[1] + 6)], mix(edge, .25), "white", .6)
    poly([B, R, (R[0], R[1] + 6), (B[0], B[1] + 6)], mix(edge, -.1), "white", .6)
    for i in range(n):
        for j in range(n):
            p = [iso(i, j), iso(i + 1, j), iso(i + 1, j + 1), iso(i, j + 1)]
            poly(p, fill_fn(i, j), "white", .5, 'stroke-opacity=".5"')
    return iso


def latent_cube(cx, ty, a, n=7):
    c = a * _m.cos(_m.radians(30))
    L, Cc = (cx - c, ty + a / 2), (cx, ty + a)
    blues = [P700, P600, P500, P400, P300, P200]

    def face(P, U, V, f):
        for i in range(n):
            for j in range(n):
                p = (P[0] + U[0] * i / n + V[0] * j / n, P[1] + U[1] * i / n + V[1] * j / n)
                col = A400 if random.random() < .06 else random.choice(blues)
                poly([p, (p[0] + U[0] / n, p[1] + U[1] / n), (p[0] + U[0] / n + V[0] / n, p[1] + U[1] / n + V[1] / n),
                      (p[0] + V[0] / n, p[1] + V[1] / n)], mix(col, f), "white", .5, 'stroke-opacity=".5"')

    face(L, (c, -a / 2), (c, a / 2), .12)
    face(L, (c, a / 2), (0, a), 0)
    face(Cc, (c, -a / 2), (0, a), -.18)


def stage_label(x, y, num):
    circle(x, y, 11, "white", P400, 1.6)
    text(x, y + 4.5, str(num), 12.5, "middle", P600, "bold")


def scene_hydroimaging():
    random.seed(21)
    # ---------------- (1) imaging data
    satellite(70, 52, 1.0)
    drone(190, 44)
    poly([(76, 66), (60, 150), (210, 150), (88, 72)], "url(#cone)")
    poly([(186, 56), (150, 150), (230, 150)], "url(#cone)")
    path("M76,66 L60,150 M88,72 L210,150", P300, 1.3, dash="4 4")
    path("M186,56 L150,150 M194,56 L230,150", P300, 1.3, dash="4 4")

    n, a, b = 7, 11, 5.5
    layers = []
    # bottom to top: DEM contours, multispectral, SAR, optical; plus mask outline on top
    def dem(i, j):
        v = (i * .6 + j * .9) % 3
        return [P100, P200, "#ffffff"][int(v)]

    def msi(i, j):
        return [A100, mix(A300, .3), P100, P200][(i + 2 * j) % 4]

    def sar(i, j):
        return mix("#475569", .3 + random.random() * .65)

    def opt(i, j):
        if abs(i - j - 1) <= 1 and i + j > 3:
            return random.choice([P500, P600])
        if i + j <= 3:
            return "#ffffff"
        return random.choice([P200, P100, P300])

    for k, (fn, edge) in enumerate([(dem, P300), (msi, A300), (sar, "#64748b"), (opt, P400)]):
        iso = slab(140, 162 - k * 17, n, a, b, fn, edge)
        layers.append(iso)
    top = layers[-1]
    edge = [top(2, 1), top(7, 6), top(7, 7), top(6, 7), top(1, 2)]
    poly(edge, A400 + "22", A500, 1.8, 'stroke-dasharray="5 3"')
    stage_label(30, 254, 1)
    path("M48,254 h12", LINE, 1.4)
    for k in range(4):
        rrect(66 + k * 18, 248, 12, 12, [P400, "#94a3b8", A300, P200][k], r=3)

    fat_arrow(250, 150)

    # ---------------- (2) learning: frozen encoder -> latent cube
    trapezoid(308, 398, 150, 150, 80, P100, P500)
    for k, yy in enumerate((110, 130, 150, 170, 190)):
        for j in range(4):
            circle(326 + j * 17, yy, 3.2, P400 if (j + k) % 3 else A400)
    rrect(372, 62, 30, 30, "white", P400, 1.4, 8, 'filter="url(#shadow)"')
    snowflake(387, 77, 9, P500, 2)
    path("M402,150 h16", "#7b8ba1", 1.8, marker="arr")
    latent_cube(468, 96, 64, n=7)
    stage_label(352, 254, 2)

    fat_arrow(538, 150)

    # ---------------- (3) hydrological and environmental modelling
    # catchment
    rrect(600, 40, 190, 196, "white", P200, 1.6, 14, 'filter="url(#shadow)"')
    add('<clipPath id="cv"><rect x="601" y="41" width="188" height="194" rx="13"/></clipPath><g clip-path="url(#cv)">')
    rrect(601, 41, 188, 194, P50, r=13)
    poly([(590, 170), (650, 84), (712, 170)], P300)
    poly([(650, 84), (667, 108), (658, 104), (650, 114), (641, 104), (633, 108)], "white")
    poly([(650, 170), (724, 62), (800, 170)], P400)
    poly([(724, 62), (746, 94), (735, 89), (724, 100), (713, 89), (702, 94)], "white")
    path("M600,166 C660,160 740,172 800,164 L800,240 L600,240 Z", "none", 0, fill=P100)
    path("M720,140 C712,170 664,178 676,204 C686,224 742,220 800,236", "url(#river)", 9)
    path("M720,140 C712,170 664,178 676,204 C686,224 742,220 800,236", "white", 1.2, dash="5 9", extra='opacity=".7"')
    # snow line in pink
    path("M610,128 C640,120 660,134 690,118 C716,104 744,120 780,108", A500, 2, dash="6 4")
    add("</g>")
    # gauge at outlet
    rrect(756, 196, 8, 34, "white", P600, 1.4, 2)
    for k in range(3):
        path(f"M756,{201 + k * 9} h6", P600, 1.2)

    # hydrograph
    gx, gy, gw, gh = 808, 40, 128, 100
    rrect(gx, gy, gw, gh, "white", P200, 1.6, 12, 'filter="url(#shadow)"')
    path(f"M{gx + 14},{gy + gh - 16} h{gw - 26}", MUTED, 1.4, marker="arr")
    path(f"M{gx + 14},{gy + gh - 16} v{-gh + 32}", MUTED, 1.4, marker="arr")
    pts = []
    for k in range(41):
        t = k / 40
        q = .18 + .1 * _m.sin(t * 9) * .3 + .72 * _m.exp(-((t - .58) / .09) ** 2)
        pts.append((gx + 16 + t * (gw - 34), gy + gh - 18 - q * (gh - 40)))
    path("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f" L{pts[-1][0]:.1f},{gy + gh - 16} "
         f"L{pts[0][0]:.1f},{gy + gh - 16} Z", "none", 0, fill=P100)
    path("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts), P500, 2)
    px, py = min(pts, key=lambda p: p[1])
    path(f"M{gx + 16},{py:.1f} h{gw - 34}", A300, 1.2, dash="3 3")
    circle(px, py, 4, A500, "white", 1.6)
    # rain bars on top axis
    for k, hgt in enumerate([4, 9, 14, 8, 3, 0, 5, 2]):
        if hgt:
            rrect(gx + 30 + k * 9, gy + 12, 5, hgt, P300, r=1.5)

    # snow-cover map
    mx, my, mw, mh = 808, 150, 128, 86
    rrect(mx, my, mw, mh, "white", P200, 1.6, 12, 'filter="url(#shadow)"')
    g = 9
    cw, ch = (mw - 20) / g, (mh - 20) / 6
    for i in range(g):
        for j in range(6):
            v = 1 / (1 + _m.exp(-2.2 * (2.6 - j + 1.3 * _m.sin(i * .75 + .4))))
            col = "#ffffff" if v > .55 else mix(P400, .25 + (1 - v) * .2)
            if .42 < v < .62:
                col = A300
            add(f'<rect x="{mx + 10 + i * cw:.1f}" y="{my + 10 + j * ch:.1f}" width="{cw + .3:.1f}" '
                f'height="{ch + .3:.1f}" fill="{col}" stroke="{P100}" stroke-width=".5"/>')
    rrect(mx + 10, my + 10, mw - 20, mh - 20, "none", P300, 1.2, 3)
    snowflake(mx + mw - 18, my + 20, 6, P500, 1.6)
    stage_label(620, 254, 3)


SCENES = {"hydroimaging-2026": scene_hydroimaging}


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
    out_dir = os.path.join(root, "public", "illustrations", "workshops")
    os.makedirs(out_dir, exist_ok=True)
    for slug in SCENES:
        p, n = build(slug, out_dir)
        print(f"{slug:20s} {n:4d} elements -> {os.path.relpath(p, root)}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # debugging block: report what failed and where
        print(f"[workshops] {type(e).__name__}: {e}", file=sys.stderr)
        traceback.print_exc()
        sys.exit(1)
