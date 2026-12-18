"""Illustrations for the People page, drawn from the real roster.

Run:  python3 scripts/illustrations/people.py
Out:  public/illustrations/people/team.svg          banner under the page header
      public/illustrations/people/<group-slug>.svg  small orbit beside each group heading

Re-run after adding or removing people: counts come from src/content/people/*.md
(current members only), so the picture always matches the roster.

Domain model:
  group leader (Faculty)   centre node, pink ring
  each other group         one elliptical orbit, in roster order (postdocs nearest,
                           then doctoral researchers, project researchers, research
                           assistants); one avatar node per current member, sized
                           by seniority
  supervision              thin curved links from the centre to every member
  collaboration            dashed links between members on neighbouring orbits
  research areas           eight small glyph tiles around the network (the same
                           areas as the research cards), linked to nearby members
  group mini-orbit         the same orbits in miniature; the group's own orbit and
                           its member dots are pink
"""

import glob
import math as _m
import os
import random
import re
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import research_areas as ra  # noqa: E402
from research_areas import (  # noqa: E402
    A100, A300, A400, A500, A600, MUTED, P100, P200, P300, P400, P500, P600, P700,
    add, avatar, circle, mix, path, poly, rrect, text,
)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GROUP_ORDER = ["Faculty", "Postdoctoral Researchers", "Doctoral Researchers", "Project Researchers",
               "Research Assistants", "Staff", "Affiliates"]


def slugify(group):
    return re.sub(r"[^a-z0-9]+", "-", group.lower()).strip("-")


def read_roster():
    counts = {}
    files = sorted(glob.glob(os.path.join(ROOT, "src", "content", "people", "*.md")))
    if not files:
        raise FileNotFoundError("no people files in src/content/people")
    for f in files:
        fm = open(f, encoding="utf-8").read().split("---")[1]
        g = re.search(r'^group:\s*"?([^"\n]+)"?', fm, re.M)
        st = re.search(r'^status:\s*"?(\w+)', fm, re.M)
        if not g or not st:
            raise ValueError(f"{os.path.basename(f)}: missing group or status")
        if st.group(1) == "current":
            counts[g.group(1).strip()] = counts.get(g.group(1).strip(), 0) + 1
    groups = [(g, counts[g]) for g in GROUP_ORDER if counts.get(g)]
    if not groups or groups[0][0] != "Faculty":
        raise ValueError(f"expected Faculty first, got {groups}")
    print("roster:", ", ".join(f"{g} {n}" for g, n in groups), f"(total {sum(counts.values())})")
    return groups


# ---------------------------------------------------------------- area glyphs
def glyph(kind, cx, cy, s=1.0):
    """Tiny pictogram of a research area inside a 44x44 tile centred on (cx, cy)."""
    rrect(cx - 22, cy - 22, 44, 44, "white", P200, 1.4, 10, 'filter="url(#shadow)"')
    k = s
    if kind == "nlp":
        for i, w in enumerate((22, 18, 24, 14)):
            path(f"M{cx - 12},{cy - 9 + i * 6} h{w * k}", A400 if i == 2 else P300, 3)
    elif kind == "social":
        pts = [(cx - 10, cy + 6), (cx, cy - 8), (cx + 10, cy + 6)]
        path(f"M{pts[0][0]},{pts[0][1]} L{pts[1][0]},{pts[1][1]} L{pts[2][0]},{pts[2][1]} Z", P300, 1.6)
        for i, (x, y) in enumerate(pts):
            circle(x, y, 4.2, A400 if i == 2 else P500)
    elif kind == "health":
        path(f"M{cx},{cy + 10} C{cx - 15},{cy} {cx - 11},{cy - 11} {cx},{cy - 4} "
             f"C{cx + 11},{cy - 11} {cx + 15},{cy} {cx},{cy + 10} Z", A400, 1, fill=A400)
        path(f"M{cx - 12},{cy + 1} h6 l3,-5 l4,9 l3,-4 h8", "white", 1.6)
    elif kind == "vision":
        path(f"M{cx - 14},{cy} Q{cx},{cy - 13} {cx + 14},{cy} Q{cx},{cy + 13} {cx - 14},{cy} Z", P500, 2,
             fill=P100)
        circle(cx, cy, 5, P600)
        circle(cx + 1.5, cy - 1.5, 1.5, "white")
    elif kind == "environment":
        path(f"M{cx},{cy - 13} C{cx + 9},{cy - 2} {cx + 10},{cy + 4} {cx + 9},{cy + 6} "
             f"A9.5,9.5 0 0 1 {cx - 9},{cy + 6} C{cx - 10},{cy + 4} {cx - 9},{cy - 2} {cx},{cy - 13} Z",
             P500, 1, fill=P400)
        path(f"M{cx - 4},{cy + 4} q3,3 7,0", "white", 1.6)
    elif kind == "recsys":
        for i in range(3):
            for j in range(3):
                c = A400 if (i, j) == (1, 2) else [P100, P200, P300][(i + j) % 3]
                rrect(cx - 13 + i * 9, cy - 13 + j * 9, 8, 8, c, r=1.5)
    elif kind == "fusion":
        for mu, sg, amp, col in ((-6, 5, 9, P300), (6, 5, 8, P300), (0, 3, 16, A400)):
            pts = [(cx - 15 + t, cy + 10 - amp * _m.exp(-((t - 15 - mu) / sg) ** 2 / 2)) for t in range(0, 31, 2)]
            path("M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts), col, 1.8)
        path(f"M{cx - 15},{cy + 10} h30", MUTED, 1.2)
    elif kind == "learning":
        L = [(cx - 12, [cy - 8, cy, cy + 8]), (cx, [cy - 10, cy - 3, cy + 4, cy + 11]), (cx + 12, [cy - 4, cy + 4])]
        for (x1, a), (x2, b) in zip(L, L[1:]):
            for y1 in a:
                for y2 in b:
                    path(f"M{x1},{y1} L{x2},{y2}", P200, .8)
        for li, (x, ys) in enumerate(L):
            for y in ys:
                circle(x, y, 2.6, A400 if li == 2 and y == ys[0] else P500)


AREAS = ["nlp", "social", "health", "vision", "environment", "recsys", "fusion", "learning"]


# ---------------------------------------------------------------- banner
def orbit_radii(k):
    """Ellipse radii for orbit k (1-based)."""
    return 112 + (k - 1) * 64, 46 + (k - 1) * 21


def scene_team(groups):
    random.seed(8)
    cx, cy = 480, 136
    orbits = groups[1:]
    sizes = [13, 11, 10, 9.5, 9, 9]

    # orbits
    for k in range(1, len(orbits) + 1):
        rx, ry = orbit_radii(k)
        add(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{P200}" '
            f'stroke-width="1.6" stroke-dasharray="5 6"/>')

    # node positions
    nodes = []  # (x, y, orbit, size)
    for k, (g, n) in enumerate(orbits, start=1):
        rx, ry = orbit_radii(k)
        off = [.35, 1.1, .15, .8, .5][(k - 1) % 5]
        for i in range(n):
            t = off + 2 * _m.pi * i / n
            nodes.append((cx + rx * _m.cos(t), cy + ry * _m.sin(t), k, sizes[k - 1]))

    # supervision links (behind), collaboration links between neighbouring orbits
    for x, y, k, s in nodes:
        mx, my = (cx + x) / 2, (cy + y) / 2 - 14
        path(f"M{cx},{cy} Q{mx:.1f},{my:.1f} {x:.1f},{y:.1f}", P300, 1.1, extra='opacity=".55"')
    for i, (x1, y1, k1, _) in enumerate(nodes):
        near = sorted((j for j, (x2, y2, k2, _) in enumerate(nodes) if abs(k2 - k1) == 1),
                      key=lambda j: (nodes[j][0] - x1) ** 2 + (nodes[j][1] - y1) ** 2)[:1]
        for j in near:
            if j > i or nodes[j][2] != k1 + 1:
                x2, y2 = nodes[j][0], nodes[j][1]
                path(f"M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}", A300, 1.3, dash="3 4")

    # area tiles around the network, linked to the nearest member
    spots = [(58, 70), (58, 150), (58, 230), (164, 40),
             (796, 40), (902, 70), (902, 150), (902, 230)]
    used = set()
    for (gx, gy), kind in zip(spots, AREAS):
        free = [q for q in range(len(nodes)) if q not in used] or list(range(len(nodes)))
        j = min(free, key=lambda q: (nodes[q][0] - gx) ** 2 + (nodes[q][1] - gy) ** 2)
        used.add(j)
        x, y = nodes[j][0], nodes[j][1]
        path(f"M{gx:.1f},{gy:.1f} C{(gx + x) / 2:.1f},{gy:.1f} {(gx + x) / 2:.1f},{y:.1f} {x:.1f},{y:.1f}",
             P200, 1.3, dash="2 4")
    for (gx, gy), kind in zip(spots, AREAS):
        glyph(kind, gx, gy)

    # members, back to front so lower nodes overlap upper ones
    palette = [P600, P500, P400, P400, P300, P300]
    for x, y, k, s in sorted(nodes, key=lambda q: q[1]):
        circle(x, y, s + 3.5, "white", "none", 0, 'filter="url(#shadow)"')
        avatar(x, y, s, palette[k - 1])

    # group leader
    circle(cx, cy, 30, A100, A500, 2.4, 'filter="url(#shadow)"')
    avatar(cx, cy, 22, A500)
    add(f'<ellipse cx="{cx}" cy="{cy}" rx="40" ry="40" fill="none" stroke="{A300}" stroke-width="1.4" '
        f'stroke-dasharray="2 5"/>')


def scene_mini(groups, highlight):
    """Small orbit glyph (160 x 64) with one group's orbit highlighted."""
    cx, cy = 80, 32
    orbits = groups[1:]
    for k, (g, n) in enumerate(orbits, start=1):
        rx, ry = 22 + (k - 1) * 17, 8 + (k - 1) * 6.2
        on = g == highlight
        add(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{A400 if on else P200}" '
            f'stroke-width="{2 if on else 1.3}"{"" if on else " stroke-dasharray=\"3 3\""}/>')
    for k, (g, n) in enumerate(orbits, start=1):
        rx, ry = 22 + (k - 1) * 17, 8 + (k - 1) * 6.2
        on = g == highlight
        off = [.35, 1.1, .15, .8, .5][(k - 1) % 5]
        for i in range(n):
            t = off + 2 * _m.pi * i / n
            circle(cx + rx * _m.cos(t), cy + ry * _m.sin(t), 4 if on else 2.6, A500 if on else P300,
                   "white", 1.2 if on else .8)
    lead = highlight == "Faculty"
    circle(cx, cy, 7 if lead else 5.5, A500 if lead else P500, "white", 1.6)


def write(name, body, w, h, out_dir, bg=True):
    ra.OUT.clear()
    if bg:
        background_wh(w, h)
    body()
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
           f'role="img" aria-hidden="true">' + ra.DEFS + "\n".join(ra.OUT) + "</svg>")
    import xml.dom.minidom
    xml.dom.minidom.parseString(svg)  # raises on malformed markup
    if "nan" in svg:
        raise ValueError(f"{name}: NaN in output")
    p = os.path.join(out_dir, f"{name}.svg")
    with open(p, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"{name:26s} {len(ra.OUT):4d} elements -> {os.path.relpath(p, ROOT)}")


def background_wh(w, h):
    rrect(0, 0, w, h, "url(#bg)", r=0)
    rrect(0, 0, w, h, "url(#dots)", r=0, extra='opacity=".7"')


def main():
    groups = read_roster()
    out_dir = os.path.join(ROOT, "public", "illustrations", "people")
    os.makedirs(out_dir, exist_ok=True)
    write("team", lambda: scene_team(groups), 960, 280, out_dir)
    for g, _ in groups:
        write(slugify(g), lambda g=g: scene_mini(groups, g), 160, 64, out_dir, bg=False)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # debugging block: report what failed and where
        print(f"[people] {type(e).__name__}: {e}", file=sys.stderr)
        traceback.print_exc()
        sys.exit(1)
