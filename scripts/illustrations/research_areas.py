"""Research-area card illustrations for the Mourad Oussalah Research Group site.

Run:  python3 scripts/illustrations/research_areas.py
Out:  public/illustrations/areas/<slug>.svg  (one per homepage research-area card)

Domain model (research area -> entities -> visual primitives), left to right:

  nlp          document  -> tokens with attention arcs -> encoder trapezoid -> embedding
               column -> answer bubble with a "factually consistent" check badge
  social       users (avatar nodes) linked in a network, posts as speech bubbles,
               one flagged harmful post (pink, warning), moderation shield, and a
               public-response sparkline with a crisis spike
  health       wearable (watch with heart), clinical note, medical scan with a
               saliency blob, ECG trace with one highlighted beat
  vision       satellite with a sensing cone over an isometric terrain grid,
               segmentation mask outline, tracked object box with its trajectory,
               and a stack of optical / SAR / mask frames
  environment  snow-capped mountains feeding a river, water-level gauge, town
               with a crisis alert pin, and a data cube (time-stacked heatmap)
  recsys       user + preference vector -> user-item rating matrix (missing cells
               hollow, one predicted cell pink) -> ranked list, chat bubble for
               conversational recommendation
  fusion       three sensor tiles (signal, image, radar) -> fusion node (+) ->
               prior Gaussians and a sharper fused posterior, plus a belief /
               plausibility interval bar (evidence theory)
  learning     two-class scatter with a decision boundary -> small neural net ->
               tree ensemble -> sum node

Colours follow the site theme: ocean-blue primary and pink accent. Blue carries
data and models; pink marks the one thing each scene is about (the fused result,
the flagged post, the predicted item, ...). Text is kept out of the pictures so
they read at card size; the card title and blurb carry the words.
"""

import math as _m
import os
import random
import sys
import traceback

W, H = 480, 260

# Site palette (src/styles/global.css)
P700, P600, P500, P400, P300, P200, P100, P50 = (
    "#124d80", "#155e9c", "#1f73b8", "#4090d1", "#79b5e2", "#aed3ef", "#d6e9f7", "#eef6fc")
A600, A500, A400, A300, A100 = "#b92d85", "#d6409f", "#e65bad", "#ef8bc8", "#fbdcef"
INK, MUTED, LINE = "#1e293b", "#94a3b8", "#cbd5e1"
FONT = "Inter,'Helvetica Neue',Arial,sans-serif"
MATH = "'Times New Roman','DejaVu Serif',serif"

OUT = []


def add(s):
    OUT.append(s)


def mix(h, f):  # f>0 toward white, f<0 toward black
    r = [int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    r = [c + (255 - c) * f for c in r] if f >= 0 else [c * (1 + f) for c in r]
    return "#%02X%02X%02X" % tuple(int(max(0, min(255, c))) for c in r)


DEFS = (
    "<defs>"
    '<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f5f9fd"/>'
    '<stop offset="1" stop-color="#e4f0fa"/></linearGradient>'
    '<pattern id="dots" width="16" height="16" patternUnits="userSpaceOnUse">'
    '<circle cx="2" cy="2" r="1" fill="#c9dff1"/></pattern>'
    '<marker id="arr" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5" markerHeight="5" '
    'orient="auto-start-reverse"><path d="M0,0.8 L10,5 L0,9.2 z" fill="#7b8ba1"/></marker>'
    '<marker id="arrp" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5" markerHeight="5" '
    f'orient="auto-start-reverse"><path d="M0,0.8 L10,5 L0,9.2 z" fill="{A500}"/></marker>'
    '<filter id="shadow" x="-20%" y="-20%" width="150%" height="150%"><feDropShadow dx="1.5" dy="2.5" '
    'stdDeviation="2.2" flood-color="#0d3a61" flood-opacity="0.16"/></filter>'
    f'<radialGradient id="blob"><stop offset="0" stop-color="{A500}" stop-opacity=".85"/>'
    f'<stop offset=".55" stop-color="{A300}" stop-opacity=".45"/><stop offset="1" stop-color="{A300}" stop-opacity="0"/></radialGradient>'
    f'<radialGradient id="post"><stop offset="0" stop-color="{A500}" stop-opacity=".9"/>'
    f'<stop offset="1" stop-color="{A100}" stop-opacity="0"/></radialGradient>'
    f'<linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{P300}" stop-opacity=".35"/>'
    f'<stop offset="1" stop-color="{P300}" stop-opacity=".05"/></linearGradient>'
    f'<linearGradient id="river" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{P300}"/>'
    f'<stop offset="1" stop-color="{P500}"/></linearGradient>'
    "</defs>"
)


# ---------------------------------------------------------------- primitives
def text(x, y, s, size=14, anchor="start", fill=INK, weight="normal", font=FONT, italic=False):
    st = ' font-style="italic"' if italic else ""
    add(f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}"{st}>{s}</text>')


def path(d, stroke, w=2, marker=None, dash=None, fill="none", extra=""):
    m = f' marker-end="url(#{marker})"' if marker else ""
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round" '
        f'stroke-linecap="round"{m}{ds} {extra}/>')


def poly(pts, fill, stroke="none", w=1.5, extra=""):
    add(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="{fill}" stroke="{stroke}" '
        f'stroke-width="{w}" stroke-linejoin="round" {extra}/>')


def rrect(x, y, w, h, fill, stroke="none", sw=2, r=8, extra=""):
    add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" '
        f'stroke="{stroke}" stroke-width="{sw}" {extra}/>')


def circle(cx, cy, r, fill, stroke="none", sw=2, extra=""):
    add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')


def card(x, y, w, h, r=10, stroke=P200):
    rrect(x, y, w, h, "white", stroke, 1.6, r, 'filter="url(#shadow)"')


def lines(x, y, widths, gap=10, col=P200, w=4):
    for i, ww in enumerate(widths):
        path(f"M{x},{y + i * gap} h{ww}", col if not isinstance(col, list) else col[i], w)


def flow(d, pink=False):
    path(d, A500 if pink else "#7b8ba1", 1.8, "arrp" if pink else "arr")


def trapezoid(x1, x2, yc, hl, hr, fill, stroke):
    poly([(x1, yc - hl / 2), (x2, yc - hr / 2), (x2, yc + hr / 2), (x1, yc + hl / 2)], fill, stroke, 2,
         'filter="url(#shadow)"')


def vec_column(x, ytop, base, n=6, cell=11, w=14, d=(7, -6)):
    dx, dy = d
    hh = n * cell
    poly([(x, ytop), (x + dx, ytop + dy), (x + w + dx, ytop + dy), (x + w, ytop)], mix(base, .55), base, 1.2)
    poly([(x + w, ytop), (x + w + dx, ytop + dy), (x + w + dx, ytop + hh + dy), (x + w, ytop + hh)],
         mix(base, -.25), base, 1.2)
    for k in range(n):
        add(f'<rect x="{x}" y="{ytop + k * cell:.1f}" width="{w}" height="{cell:.1f}" '
            f'fill="{mix(base, k / (n + 1.5))}" stroke="white"/>')


def node(cx, cy, kind, col, r=12):
    circle(cx, cy, r, "white", col, 2.2)
    k = r * .55
    if kind == "plus":
        path(f"M{cx - k},{cy} L{cx + k},{cy} M{cx},{cy - k} L{cx},{cy + k}", col, 2.4)
    elif kind == "times":
        path(f"M{cx - k},{cy - k} l{2 * k},{2 * k} m0,{-2 * k} l{-2 * k},{2 * k}", col, 2.2)
    else:
        text(cx, cy + 6, "Σ", 17, "middle", col, "bold", MATH)


def gaussians(x, y, w, h, specs, sw=2):
    for mu, sg, amp, col in specs:
        pts = [(x + w * k / 60, y + h - h * amp * _m.exp(-((k / 60 - mu) / sg) ** 2 / 2)) for k in range(61)]
        path("M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts), col, sw, fill=col + "30")


def avatar(cx, cy, r, col, ring="white"):
    circle(cx, cy, r, mix(col, .78), col, 2)
    circle(cx, cy - r * .25, r * .32, col)
    path(f"M{cx - r * .55},{cy + r * .62} q{r * .55},{-r * .75} {r * 1.1},0", col, 2.2, fill=col)


def bubble(x, y, w, h, fill, stroke, tail="left", r=9):
    rrect(x, y, w, h, fill, stroke, 1.6, r, 'filter="url(#shadow)"')
    if tail == "left":
        poly([(x + 10, y + h - 1), (x + 4, y + h + 9), (x + 20, y + h - 1)], fill, "none")
        path(f"M{x + 10},{y + h} L{x + 4},{y + h + 9} L{x + 20},{y + h}", stroke, 1.6)
    else:
        poly([(x + w - 10, y + h - 1), (x + w - 4, y + h + 9), (x + w - 20, y + h - 1)], fill, "none")
        path(f"M{x + w - 10},{y + h} L{x + w - 4},{y + h + 9} L{x + w - 20},{y + h}", stroke, 1.6)


def check_badge(cx, cy, r=11, col=A500):
    circle(cx, cy, r, col, "white", 2)
    path(f"M{cx - r * .45},{cy + r * .02} l{r * .32},{r * .32} l{r * .6},{-r * .64}", "white", 2.4)


def background():
    rrect(0, 0, W, H, "url(#bg)", r=0)
    rrect(0, 0, W, H, "url(#dots)", r=0, extra='opacity=".7"')


# ---------------------------------------------------------------- scenes
def scene_nlp():
    # document
    card(26, 46, 104, 150)
    rrect(26, 46, 104, 24, P100, r=10)
    rrect(26, 60, 104, 10, P100, r=0)
    lines(40, 58, [52], col=P500, w=5)
    lines(40, 88, [76, 68, 80, 54, 72, 62, 78, 46], gap=12, col=[P200, P200, A300, P200, P200, P300, P200, P200])
    # tokens with attention arcs
    toks = [P300, P400, A400, P300, P500, P200]
    x0, ty, s = 160, 214, 16
    xs = [x0 + i * (s + 5) for i in range(len(toks))]
    for (i, j, h, c) in [(0, 2, 22, A400), (2, 4, 18, A400), (1, 5, 30, P300), (3, 4, 10, P300)]:
        a, b = xs[i] + s / 2, xs[j] + s / 2
        path(f"M{a},{ty - 3} C{a},{ty - h - 6} {b},{ty - h - 6} {b},{ty - 3}", c, 1.6)
    for x, c in zip(xs, toks):
        rrect(x, ty, s, s, c, mix(c, -.35), 1.2, 4)
    flow("M132,121 C146,121 148,121 160,121")
    # encoder
    trapezoid(165, 262, 118, 128, 70, P100, P500)
    for k, yy in enumerate((84, 102, 120, 138, 156)):
        for j in range(4):
            circle(186 + j * 18, yy - 0, 3.2, P400 if (j + k) % 3 else A400)
    flow("M235,212 C255,205 262,180 262,160")
    flow("M266,118 h14")
    vec_column(284, 86, P500, n=6, cell=11)
    flow("M312,118 h14", pink=True)
    # answer bubble
    bubble(330, 64, 124, 92, "white", P300, tail="left")
    lines(346, 88, [84, 92, 70, 60], gap=14, col=[P300, P200, P200, A300])
    check_badge(448, 66, 12)
    # sparkles: the generated answer
    for (cx, cy, r) in [(414, 196, 11), (440, 220, 6)]:
        k = r * .28
        poly([(cx, cy - r), (cx + k, cy - k), (cx + r, cy), (cx + k, cy + k), (cx, cy + r), (cx - k, cy + k),
              (cx - r, cy), (cx - k, cy - k)], A400)


def scene_social():
    random.seed(4)
    nodes = [(70, 92), (126, 58), (150, 142), (78, 190), (208, 92), (220, 186), (268, 136)]
    edges = [(0, 1), (0, 2), (1, 2), (2, 3), (1, 4), (2, 4), (2, 5), (4, 6), (5, 6), (3, 5)]
    for i, j in edges:
        (a, b), (c, d) = nodes[i], nodes[j]
        path(f"M{a},{b} L{c},{d}", P200, 2.2)
    # spreading path toward flagged user in pink dashed
    for i, j in [(2, 4), (4, 6)]:
        (a, b), (c, d) = nodes[i], nodes[j]
        path(f"M{a},{b} L{c},{d}", A300, 2.4, dash="5 4")
    for k, (x, y) in enumerate(nodes):
        avatar(x, y, 15, A500 if k == 6 else (P600 if k in (2, 4) else P400))
    # posts
    bubble(92, 18, 58, 28, "white", P300, tail="left")
    lines(102, 28, [38, 26], gap=9, col=P200, w=3.5)
    bubble(228, 44, 64, 30, "white", P300, tail="left")
    lines(238, 55, [44, 30], gap=9, col=P200, w=3.5)
    bubble(284, 160, 70, 34, A100, A500, tail="left")
    # warning triangle in flagged post
    poly([(300, 186), (310, 168), (320, 186)], A500)
    path("M310,174 v6", "white", 2.2)
    circle(310, 183, 1.3, "white")
    lines(326, 174, [20, 14], gap=9, col=A300, w=3.5)
    # moderation shield
    sx, sy = 392, 58
    path(f"M{sx},{sy} l30,10 v22 c0,22 -16,34 -30,40 c-14,-6 -30,-18 -30,-40 v-22 z", P600, 2.2, fill=P100,
         extra='filter="url(#shadow)"')
    path(f"M{sx - 11},{sy + 36} l8,8 l15,-16", P600, 3)
    # public-response sparkline
    card(372, 150, 90, 74, r=8)
    pts = [(382, 206), (392, 204), (402, 200), (412, 202), (420, 192), (428, 166), (436, 184), (446, 196), (454, 198)]
    path("M" + " L".join(f"{a},{b}" for a, b in pts) + " L454,214 L382,214 Z", "none", 0, fill=A100)
    path("M" + " L".join(f"{a},{b}" for a, b in pts), A500, 2.2)
    circle(428, 166, 3.4, A500, "white", 1.5)
    path("M382,214 h72", LINE, 1.4)


def scene_health():
    # wearable
    rrect(64, 30, 46, 40, P200, r=10)
    rrect(64, 190, 46, 40, P200, r=10)
    rrect(46, 66, 82, 128, "white", P500, 2.4, 22, 'filter="url(#shadow)"')
    rrect(56, 78, 62, 104, P700, r=14)
    hx, hy = 87, 116
    path(f"M{hx},{hy + 16} C{hx - 22},{hy} {hx - 16},{hy - 16} {hx},{hy - 6} "
         f"C{hx + 16},{hy - 16} {hx + 22},{hy} {hx},{hy + 16} Z", A400, 1, fill=A400)
    path("M64,156 h10 l5,-8 l6,16 l5,-8 h22", P300, 2)
    rrect(128, 120, 6, 18, P300, r=3)
    # clinical note
    card(166, 30, 116, 78)
    rrect(166, 30, 6, 78, A400, r=3)
    lines(182, 50, [70, 86, 56, 76], gap=13, col=[P300, P200, A300, P200])
    # scan with saliency
    card(322, 26, 128, 116)
    rrect(330, 34, 112, 100, P700, r=6)
    add('<ellipse cx="386" cy="84" rx="40" ry="44" fill="#1f5f96" stroke="#79b5e2" stroke-width="1.6"/>')
    path("M386,42 C380,64 392,100 386,128", "#79b5e2", 1.4)
    path("M356,70 C368,76 372,92 360,104 M416,70 C404,76 400,92 412,104", "#4f8fc6", 1.4)
    add('<ellipse cx="402" cy="72" rx="20" ry="16" fill="url(#blob)"/>')
    rrect(388, 60, 28, 24, "none", A400, 1.8, 3, 'stroke-dasharray="4 3"')
    # ECG trace with a highlighted beat
    base = 204
    d = f"M150,{base}"
    xs = list(range(150, 460, 62))
    for i, x in enumerate(xs[:-1]):
        d += f" L{x + 18},{base} l5,-6 l5,6 l6,0 l4,10 l6,-46 l6,48 l4,-12 l6,0 l8,-8 l8,8"
    path(d + " L460,204", P500, 2.2)
    hx = xs[2]
    path(f"M{hx + 28},{base} l6,0 l4,10 l6,-46 l6,48 l4,-12", A500, 3)
    rrect(hx + 24, base - 44, 34, 62, "none", A300, 1.5, 6, 'stroke-dasharray="4 3"')
    path("M150,236 h310", LINE, 1.2, dash="2 5")


def iso(cx, cy, i, j, a=14, b=7):
    return (cx + (i - j) * a, cy + (i + j) * b)


def scene_vision():
    random.seed(11)
    cx, cy, n = 232, 120, 9
    # sensing cone from satellite
    poly([(92, 74), (cx - 4, cy + 8), (cx + 120, cy + 70), (112, 86)], "url(#cone)")
    path(f"M92,74 L{cx - 4},{cy + 8} M112,86 L{cx + 120},{cy + 70}", P300, 1.4, dash="4 4")
    # terrain tiles
    water = {(i, j) for i in range(n) for j in range(n) if abs(i - j - 1) <= 1 and i + j > 3}
    snow = {(i, j) for i in range(n) for j in range(n) if i + j <= 3}
    for i in range(n):
        for j in range(n):
            p = [iso(cx, cy, i, j), iso(cx, cy, i + 1, j), iso(cx, cy, i + 1, j + 1), iso(cx, cy, i, j + 1)]
            if (i, j) in water:
                c = random.choice([P500, P600, P500])
            elif (i, j) in snow:
                c = random.choice(["#ffffff", P50])
            else:
                c = random.choice([P200, P100, P300, P200])
            poly(p, c, "white", .8)
    # sides of the slab
    L, B, R = iso(cx, cy, 0, n), iso(cx, cy, n, n), iso(cx, cy, n, 0)
    poly([L, B, (B[0], B[1] + 10), (L[0], L[1] + 10)], mix(P300, -.1), "white", .8)
    poly([B, R, (R[0], R[1] + 10), (B[0], B[1] + 10)], mix(P400, -.15), "white", .8)
    # segmentation mask outline around the water body
    edge = [iso(cx, cy, 2, 1), iso(cx, cy, 9, 8), iso(cx, cy, 9, 9), iso(cx, cy, 8, 9), iso(cx, cy, 1, 2)]
    poly(edge, A400 + "22", A500, 2, 'stroke-dasharray="6 4"')
    # tracked object with trajectory
    trk = [iso(cx, cy, 8.4, 1.2), iso(cx, cy, 7.4, 1.6), iso(cx, cy, 6.6, 2.4)]
    path("M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in trk), A500, 2, dash="2 4")
    ox, oy = iso(cx, cy, 6.4, 2.6)
    rrect(ox - 11, oy - 11, 22, 18, "none", A500, 2.2, 3)
    circle(ox, oy - 2, 4, A500)
    # satellite
    sx, sy = 100, 74
    add(f'<g transform="rotate(-28 {sx} {sy})">')
    rrect(sx - 46, sy - 9, 30, 18, P300, P600, 1.6, 2)
    rrect(sx + 16, sy - 9, 30, 18, P300, P600, 1.6, 2)
    for k in (1, 2):
        path(f"M{sx - 46 + k * 10},{sy - 9} v18 M{sx + 16 + k * 10},{sy - 9} v18", P600, 1)
    path(f"M{sx - 16},{sy} h32", P600, 2)
    rrect(sx - 10, sy - 13, 20, 26, "white", P600, 2, 4, 'filter="url(#shadow)"')
    circle(sx, sy + 13, 4, A400)
    add("</g>")
    # frame stack: mask (back), SAR (middle), optical (front)
    fx, fy = 384, 40
    for k, kind in enumerate(("mask", "sar", "opt")):
        x, y = fx + (2 - k) * 14, fy + (2 - k) * 14
        rrect(x, y, 64, 64, "white", P400, 1.6, 6, 'filter="url(#shadow)"')
        if kind == "mask":
            rrect(x + 5, y + 5, 54, 54, "#ffffff", r=4)
            path(f"M{x + 40},{y + 5} C{x + 52},{y + 22} {x + 46},{y + 44} {x + 59},{y + 59} L{x + 59},{y + 5} Z",
                 "none", 0, fill=A300)
        elif kind == "sar":
            for i in range(7):
                for j in range(7):
                    v = random.random()
                    add(f'<rect x="{x + 5 + i * 7.7:.1f}" y="{y + 5 + j * 7.7:.1f}" width="7.8" height="7.8" '
                        f'fill="{mix("#475569", .25 + v * .7)}"/>')
        else:
            rrect(x + 5, y + 5, 54, 54, P200, r=4)
            path(f"M{x + 5},{y + 40} C{x + 22},{y + 28} {x + 34},{y + 52} {x + 59},{y + 36} L{x + 59},{y + 59} "
                 f"L{x + 5},{y + 59} Z", "none", 0, fill=P500)
            poly([(x + 10, y + 30), (x + 24, y + 12), (x + 38, y + 30)], "white", P300, 1)


def scene_environment():
    # mountains
    poly([(-10, 190), (70, 70), (150, 190)], P300)
    poly([(70, 70), (92, 103), (80, 98), (70, 110), (58, 97), (48, 103)], "white")
    poly([(80, 190), (180, 48), (290, 190)], P400)
    poly([(180, 48), (208, 88), (194, 82), (182, 96), (168, 82), (152, 88)], "white")
    poly([(220, 190), (280, 100), (340, 190)], P300)
    poly([(280, 100), (296, 124), (286, 120), (276, 128), (266, 122)], "white")
    # ground
    path("M0,188 C120,178 300,196 480,186 L480,260 L0,260 Z", "none", 0, fill=P100)
    # river
    path("M182,150 C170,186 120,196 140,222 C156,244 240,236 300,260", "url(#river)", 13)
    path("M182,150 C170,186 120,196 140,222 C156,244 240,236 300,260", "white", 1.4, dash="6 10",
         extra='opacity=".7"')
    # snowflake
    sx, sy, r = 116, 36, 11
    for a in range(0, 180, 60):
        dx, dy = r * _m.cos(_m.radians(a)), r * _m.sin(_m.radians(a))
        path(f"M{sx - dx:.1f},{sy - dy:.1f} L{sx + dx:.1f},{sy + dy:.1f}", P500, 2)
    # water-level gauge
    gx = 236
    rrect(gx, 196, 10, 52, "white", P600, 1.6, 2)
    for k in range(5):
        path(f"M{gx},{200 + k * 9} h{6 if k % 2 else 10}", P600, 1.4)
    path(f"M{gx - 16},{230} q8,-5 16,0 q8,5 16,0", P500, 2)
    # town with alert pin
    for (hx, hw, hh) in [(330, 26, 26), (360, 22, 34), (386, 28, 22)]:
        rrect(hx, 222 - hh, hw, hh, "white", P600, 1.6, 2)
        poly([(hx - 3, 222 - hh), (hx + hw / 2, 222 - hh - 12), (hx + hw + 3, 222 - hh)], P600)
        rrect(hx + hw / 2 - 4, 222 - hh + 8, 8, 8, P200, r=1)
    path("M320,222 h104", P600, 1.6)
    px, py = 372, 156
    path(f"M{px},{py + 22} C{px - 16},{py + 2} {px - 16},{py - 16} {px},{py - 16} "
         f"C{px + 16},{py - 16} {px + 16},{py + 2} {px},{py + 22} Z", A500, 1, fill=A500, extra='filter="url(#shadow)"')
    path(f"M{px},{py - 9} v10", "white", 2.6)
    circle(px, py + 6, 1.7, "white")
    # signal arcs from gauge to pin
    path(f"M250,196 C280,160 320,150 350,156", A300, 1.6, dash="3 4", marker="arrp")
    # data cube with heatmap front
    x, y, s, dx, dy = 392, 44, 56, 20, -14
    poly([(x, y), (x + dx, y + dy), (x + s + dx, y + dy), (x + s, y)], mix(P400, .65), P600, 1.2)
    poly([(x + s, y), (x + s + dx, y + dy), (x + s + dx, y + s + dy), (x + s, y + s)], mix(P400, .35), P600, 1.2)
    for k in range(1, 5):
        f = k / 5
        path(f"M{x + f * dx:.1f},{y + f * dy:.1f} l{s},0 M{x + s + f * dx:.1f},{y + f * dy:.1f} l0,{s}",
             mix(P400, .15), .9)
    random.seed(7)
    g = 7
    for i in range(g):
        for j in range(g):
            v = _m.exp(-((i - 2) ** 2 + (j - 4.5) ** 2) / 7)
            col = A400 if v > .75 else mix(P500, .85 - v * .85)
            add(f'<rect x="{x + i * s / g:.1f}" y="{y + j * s / g:.1f}" width="{s / g + .3:.1f}" '
                f'height="{s / g + .3:.1f}" fill="{col}"/>')
    rrect(x, y, s, s, "none", P600, 1.6, 0)
    path(f"M{x - 8},{y + s + 8} l{dx + 6},{dy - 4}", MUTED, 1.4, marker="arr")
    text(x - 12, y + s + 4, "t", 13, "end", MUTED, italic=True, font=MATH)


def scene_recsys():
    # user + preference vector
    avatar(50, 118, 24, P600)
    vec_column(84, 88, A500, n=6, cell=10, w=12)
    flow("M108,118 h20")
    # rating matrix
    random.seed(3)
    mx, my, cs, rows, cols = 134, 50, 22, 7, 6
    rrect(mx - 8, my - 8, cols * cs + 16, rows * cs + 16, "white", P200, 1.6, 10, 'filter="url(#shadow)"')
    pred = (4, 2)
    for r in range(rows):
        for c in range(cols):
            x, y = mx + c * cs, my + r * cs
            if (r, c) == pred:
                rrect(x + 2, y + 2, cs - 4, cs - 4, A400, A600, 1.6, 4)
            elif random.random() < .34:
                rrect(x + 2.5, y + 2.5, cs - 5, cs - 5, "white", P300, 1.3, 4, 'stroke-dasharray="3 2"')
            else:
                rrect(x + 2, y + 2, cs - 4, cs - 4, random.choice([P100, P200, P300, P400, P500]), r=4)
    flow(f"M{mx + cols * cs + 14},{my + pred[0] * cs + cs / 2} C310,{my + pred[0] * cs + cs / 2} 300,78 318,78",
         pink=True)
    # ranked list
    for k in range(3):
        y = 52 + k * 58
        top = k == 0
        rrect(322, y, 136, 48, "white", A500 if top else P200, 2 if top else 1.4, 9, 'filter="url(#shadow)"')
        rrect(330, y + 8, 32, 32, A100 if top else P100, r=6)
        poly([(338, y + 34), (346, y + 22), (354, y + 34)], A400 if top else P400)
        lines(372, y + 17, [60, 40], gap=12, col=[P300, P200], w=4)
        for st in range(5):
            filled = st < (5 - k)
            cx, cy, rr = 418 + st * 8, y + 30, 3.3
            circle(cx, cy, rr, (A500 if top else P400) if filled else "white", P300 if not filled else "none", 1)
    # conversational bubble
    bubble(170, 214, 112, 30, "white", P300, tail="left")
    lines(184, 225, [74, 50], gap=9, col=[P300, P200], w=3.5)
    bubble(52, 166, 54, 26, A100, A400, tail="right")
    lines(62, 176, [30, 20], gap=8, col=A300, w=3.2)


def scene_fusion():
    # three sensors
    ys = (52, 122, 192)
    for k, y in enumerate(ys):
        card(26, y - 26, 70, 52, r=9)
    path("M34,52 C44,34 50,70 58,52 S72,36 80,52 S86,60 90,50", P500, 2)
    random.seed(2)
    for i in range(5):
        for j in range(4):
            rrect(36 + i * 10, 106 + j * 8.5, 9, 7.5, random.choice([P100, P200, P300, P400]), r=1.5)
    cx, cy = 60, 210
    for rr in (10, 18, 26):
        path(f"M{cx - rr * .8},{cy - rr * .6} A{rr},{rr} 0 0 1 {cx + rr * .8},{cy - rr * .6}", P500, 2)
    circle(cx, cy - 2, 3.5, P600)
    # converging flows
    for y in ys:
        flow(f"M98,{y} C140,{y} 150,122 186,122")
    node(200, 122, "plus", A500, r=15)
    flow("M216,122 h26", pink=True)
    # Gaussians on axes
    ax, ay, aw, ah = 250, 40, 206, 120
    path(f"M{ax},{ay + ah} h{aw}", MUTED, 1.6, marker="arr")
    path(f"M{ax},{ay + ah} v{-ah}", MUTED, 1.6, marker="arr")
    gaussians(ax + 6, ay + 10, aw - 14, ah - 12, [(.32, .14, .5, P400), (.62, .16, .45, P300)])
    gaussians(ax + 6, ay + 10, aw - 14, ah - 12, [(.49, .065, .95, A500)], sw=2.6)
    # belief / plausibility interval
    by = 196
    path(f"M{ax},{by + 8} h{aw - 6}", LINE, 1.4)
    rrect(ax + 40, by, 128, 16, P200, P400, 1.4, 8)
    rrect(ax + 78, by + 3, 52, 10, A500, r=5)
    for xx in (ax + 40, ax + 168):
        path(f"M{xx},{by - 6} v28", P500, 1.6)
    text(ax + 40, by + 38, "Bel", 13, "middle", P600, italic=True, font=MATH)
    text(ax + 168, by + 38, "Pl", 13, "middle", P600, italic=True, font=MATH)


def scene_learning():
    random.seed(9)
    # scatter
    card(22, 40, 150, 180, r=10)
    pts_a = [(40, 70), (56, 92), (44, 118), (70, 66), (62, 136), (84, 84), (48, 160), (90, 110)]
    pts_b = [(120, 178), (140, 150), (150, 196), (110, 204), (156, 128), (132, 112), (100, 188), (150, 170)]
    path("M58,210 C90,160 110,120 160,56", P600, 2, dash="6 5")
    for x, y in pts_a:
        circle(x, y, 5.5, P400, "white", 1.4)
    for x, y in pts_b:
        poly([(x, y - 6.5), (x + 6.5, y + 5), (x - 6.5, y + 5)], A400, "white", 1.2)
    flow("M176,130 h18")
    # neural net
    layers = [(212, [86, 112, 138, 164]), (252, [74, 102, 130, 158, 186]), (292, [104, 136, 168])]
    for (x1, ys1), (x2, ys2) in zip(layers, layers[1:]):
        for a in ys1:
            for b in ys2:
                path(f"M{x1},{a} L{x2},{b}", P200, 1.1)
    for li, (x, ys) in enumerate(layers):
        for k, y in enumerate(ys):
            circle(x, y, 8, A400 if (li == 2 and k == 0) else (P500 if li == 1 else P300), "white", 1.8)
    flow("M306,130 h18")
    # tree ensemble -> sum
    for t, oy in enumerate((44, 106, 168)):
        ox = 366
        kids = [(ox - 16, oy + 20), (ox + 16, oy + 20)]
        leaves = [(ox - 24, oy + 40), (ox - 8, oy + 40), (ox + 8, oy + 40), (ox + 24, oy + 40)]
        for k in kids:
            path(f"M{ox},{oy} L{k[0]},{k[1]}", P400, 1.6)
        for i, lf in enumerate(leaves):
            k = kids[i // 2]
            path(f"M{k[0]},{k[1]} L{lf[0]},{lf[1]}", P400, 1.6)
        circle(ox, oy, 6, P600)
        for k in kids:
            circle(*k, 5, P400)
        for i, lf in enumerate(leaves):
            rrect(lf[0] - 4.5, lf[1] - 4.5, 9, 9, A400 if (i + t) % 3 == 0 else P200, r=2)
        yc = oy + 22
        path(f"M{ox + 34},{yc} C{ox + 60},{yc} {ox + 58},130 {ox + 72},130", MUTED, 1.6, marker="arr")
    node(452, 130, "sum", A500, r=13)


SCENES = {
    "nlp": scene_nlp,
    "social": scene_social,
    "health": scene_health,
    "vision": scene_vision,
    "environment": scene_environment,
    "recsys": scene_recsys,
    "fusion": scene_fusion,
    "learning": scene_learning,
}


def build(slug, out_dir):
    OUT.clear()
    background()
    SCENES[slug]()
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
           f'role="img" aria-hidden="true">' + DEFS + "\n".join(OUT) + "</svg>")
    import xml.dom.minidom
    xml.dom.minidom.parseString(svg)  # raises on malformed markup (e.g. a duplicate attribute)
    if svg.count("<svg") != 1 or "nan" in svg:
        raise ValueError(f"{slug}: malformed SVG output")
    p = os.path.join(out_dir, f"{slug}.svg")
    with open(p, "w", encoding="utf-8") as f:
        f.write(svg)
    return p, len(OUT)


def main():
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    out_dir = os.path.join(root, "public", "illustrations", "areas")
    os.makedirs(out_dir, exist_ok=True)
    for slug in SCENES:
        p, n = build(slug, out_dir)
        print(f"{slug:12s} {n:4d} elements -> {os.path.relpath(p, root)}")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # debugging block: report what failed and where
        print(f"[research_areas] {type(e).__name__}: {e}", file=sys.stderr)
        traceback.print_exc()
        sys.exit(1)
