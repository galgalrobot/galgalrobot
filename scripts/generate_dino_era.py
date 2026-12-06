#!/usr/bin/env python3
"""공룡시대 테마 픽셀 SVG 생성기.

GitHub GraphQL API로 연도별 기여 수를 가져와 assets/dino-era.svg를 만든다.
연도마다 거북이 한 마리가 생기고, 그 해 기여 수로 레벨이 정해진다.

사용법: GITHUB_TOKEN=... python3 scripts/generate_dino_era.py [username]
"""
import datetime as dt
import json
import os
import random
import sys
import urllib.request

USER = sys.argv[1] if len(sys.argv) > 1 else "galgalrobot"
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "dino-era.svg")
W, H = 800, 400
HORIZON, SHORE = 250, 305

# ---------------------------------------------------------------- data

def gql(query, variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}",
                 "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as r:
        body = json.load(r)
    if "errors" in body:
        raise SystemExit(body["errors"])
    return body["data"]


def contributions_by_year(user):
    created = gql("query($u:String!){user(login:$u){createdAt}}", {"u": user})["user"]["createdAt"]
    now = dt.datetime.now(dt.timezone.utc)
    years = {}
    q = """query($u:String!,$f:DateTime!,$t:DateTime!){user(login:$u){
      contributionsCollection(from:$f,to:$t){contributionCalendar{totalContributions}}}}"""
    for y in range(int(created[:4]), now.year + 1):
        f = f"{y}-01-01T00:00:00Z"
        t = now.strftime("%Y-%m-%dT%H:%M:%SZ") if y == now.year else f"{y}-12-31T23:59:59Z"
        c = gql(q, {"u": user, "f": f, "t": t})["user"]["contributionsCollection"]
        years[y] = c["contributionCalendar"]["totalContributions"]
    return years

# ---------------------------------------------------------------- pixel helpers

def rects(rows, palette, scale, ox=0, oy=0):
    """Turn a list of strings into merged <rect> runs."""
    out = []
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            ch = row[x]
            if ch == "." or ch not in palette:
                x += 1
                continue
            start = x
            while x < len(row) and row[x] == ch:
                x += 1
            out.append(f'<rect x="{ox + start * scale}" y="{oy + y * scale}" '
                       f'width="{(x - start) * scale}" height="{scale}" fill="{palette[ch]}"/>')
    return "".join(out)


def size(rows, scale):
    return max(len(r) for r in rows) * scale, len(rows) * scale


FONT = {
    "A": [".XXX.", "X...X", "X...X", "XXXXX", "X...X", "X...X", "X...X"],
    "B": ["XXXX.", "X...X", "X...X", "XXXX.", "X...X", "X...X", "XXXX."],
    "C": [".XXX.", "X...X", "X....", "X....", "X....", "X...X", ".XXX."],
    "D": ["XXXX.", "X...X", "X...X", "X...X", "X...X", "X...X", "XXXX."],
    "E": ["XXXXX", "X....", "X....", "XXXX.", "X....", "X....", "XXXXX"],
    "F": ["XXXXX", "X....", "X....", "XXXX.", "X....", "X....", "X...."],
    "G": [".XXX.", "X...X", "X....", "X.XXX", "X...X", "X...X", ".XXXX"],
    "H": ["X...X", "X...X", "X...X", "XXXXX", "X...X", "X...X", "X...X"],
    "I": [".XXX.", "..X..", "..X..", "..X..", "..X..", "..X..", ".XXX."],
    "J": ["..XXX", "...X.", "...X.", "...X.", "...X.", "X..X.", ".XX.."],
    "K": ["X...X", "X..X.", "X.X..", "XX...", "X.X..", "X..X.", "X...X"],
    "L": ["X....", "X....", "X....", "X....", "X....", "X....", "XXXXX"],
    "M": ["X...X", "XX.XX", "X.X.X", "X.X.X", "X...X", "X...X", "X...X"],
    "N": ["X...X", "X...X", "XX..X", "X.X.X", "X..XX", "X...X", "X...X"],
    "O": [".XXX.", "X...X", "X...X", "X...X", "X...X", "X...X", ".XXX."],
    "P": ["XXXX.", "X...X", "X...X", "XXXX.", "X....", "X....", "X...."],
    "Q": [".XXX.", "X...X", "X...X", "X...X", "X.X.X", "X..X.", ".XX.X"],
    "R": ["XXXX.", "X...X", "X...X", "XXXX.", "X.X..", "X..X.", "X...X"],
    "S": [".XXXX", "X....", "X....", ".XXX.", "....X", "....X", "XXXX."],
    "T": ["XXXXX", "..X..", "..X..", "..X..", "..X..", "..X..", "..X.."],
    "U": ["X...X", "X...X", "X...X", "X...X", "X...X", "X...X", ".XXX."],
    "V": ["X...X", "X...X", "X...X", "X...X", "X...X", ".X.X.", "..X.."],
    "W": ["X...X", "X...X", "X...X", "X.X.X", "X.X.X", "XX.XX", "X...X"],
    "X": ["X...X", "X...X", ".X.X.", "..X..", ".X.X.", "X...X", "X...X"],
    "Y": ["X...X", "X...X", ".X.X.", "..X..", "..X..", "..X..", "..X.."],
    "Z": ["XXXXX", "....X", "...X.", "..X..", ".X...", "X....", "XXXXX"],
    "0": [".XXX.", "X...X", "X..XX", "X.X.X", "XX..X", "X...X", ".XXX."],
    "1": ["..X..", ".XX..", "..X..", "..X..", "..X..", "..X..", ".XXX."],
    "2": [".XXX.", "X...X", "....X", "...X.", "..X..", ".X...", "XXXXX"],
    "3": ["XXXXX", "...X.", "..X..", "...X.", "....X", "X...X", ".XXX."],
    "4": ["...X.", "..XX.", ".X.X.", "X..X.", "XXXXX", "...X.", "...X."],
    "5": ["XXXXX", "X....", "XXXX.", "....X", "....X", "X...X", ".XXX."],
    "6": ["..XX.", ".X...", "X....", "XXXX.", "X...X", "X...X", ".XXX."],
    "7": ["XXXXX", "....X", "...X.", "..X..", ".X...", ".X...", ".X..."],
    "8": [".XXX.", "X...X", "X...X", ".XXX.", "X...X", "X...X", ".XXX."],
    "9": [".XXX.", "X...X", "X...X", ".XXXX", "....X", "...X.", ".XX.."],
    "-": [".....", ".....", ".....", ".XXX.", ".....", ".....", "....."],
    "'": ["..X..", "..X..", ".....", ".....", ".....", ".....", "....."],
    " ": ["....."] * 7,
}


def text(s, x, y, scale, color, shadow=None):
    rows = ["" for _ in range(7)]
    for ch in s.upper():
        g = FONT.get(ch, FONT[" "])
        for i in range(7):
            rows[i] += g[i] + "."
    out = ""
    if shadow:
        out += rects(rows, {"X": shadow}, scale, x + scale, y + scale)
    return out + rects(rows, {"X": color}, scale, x, y)


def text_width(s, scale):
    return len(s) * 6 * scale - scale

# ---------------------------------------------------------------- sprites

TURTLE_BODY = [
    "........SSSSSS",
    "......SSppSSppSS",
    ".....SpppSSSSpppS",
    "....SSSSSppppSSSSS..KKK",
    "....SppSSppppSSppS.KKEK",
    "..KSSSSSSSSSSSSSSSSKKKK",
    "...BBBBBBBBBBBBBBBBKKk",
]
TURTLE_LEGS_A = ["....KK..KK.....KK..KK", "...kK...Kk....kK...Kk"]
TURTLE_LEGS_B = [".....KK..KK...KK..KK.", ".....Kk..kK...Kk..kK."]
TURTLE_PAL = {"S": "#2e7d4f", "p": "#7ed6a0", "K": "#a8d97f", "k": "#6fa24f",
              "E": "#1b1b1b", "B": "#e9d8a6"}

FISH = [
    "....oooo....",
    "F..oOOOOoo..",
    "FFoOOOOOOOo.",
    "FFOOOOOOOEOo",
    "FFoOOOOOOOO.",
    "F..oOOOOOo..",
    "....oooo....",
]
FISH_PALS = [
    {"O": "#ff8a3d", "o": "#ffc27a", "F": "#e8602c", "E": "#1b1b1b"},
    {"O": "#4fc3f7", "o": "#b3e5fc", "F": "#0288d1", "E": "#1b1b1b"},
    {"O": "#ffd54f", "o": "#fff3b0", "F": "#f0a500", "E": "#1b1b1b"},
    {"O": "#f48fb1", "o": "#fde1ec", "F": "#d0588a", "E": "#1b1b1b"},
]

BRACHIO = [
    "..........................DDD...",
    ".........................DDDDD..",
    ".........................DDDDDD.",
    "........................DD......",
    ".......................DD.......",
    "......................DD........",
    ".....................DD.........",
    "....................DD..........",
    "...................DDD..........",
    "..........DDDDDDDDDDDD..........",
    "........DDDDDDDDDDDDDD..........",
    ".......DDDDDDDDDDDDDDDD.........",
    "......DDDDDDDDDDDDDDDDD.........",
    "...DDDDDDDDDDDDDDDDDDDD.........",
    "DDDD..DDDDDDDDDDDDDDDD..........",
    "......DDD..DD....DD..DDD........",
    "......DDD..DD....DD..DDD........",
    "......DDD..DD....DD..DDD........",
    "......DDD..DD....DD..DDD........",
]

PTERO = [
    "P...............P",
    "PP.............PP",
    ".PPP.........PPP.",
    "..PPPP.....PPPP..",
    "....PPPPPPPPP....",
    "......PPPPPHHHB..",
    ".......PP........",
]

PALM = [
    "..LLL...LLL..",
    ".LLLLL.LLLLL.",
    "LL..LLLLL..LL",
    "L...LLTLL...L",
    "......T......",
    "......T......",
    ".....TT......",
    ".....T.......",
    ".....TT......",
    "......T......",
    "......T......",
]

# ---------------------------------------------------------------- scene parts

def walker(uid, sprite_svg, w, h, x1, x2, y, dur, begin, label=None, flip_start=False):
    """Sprite walking back and forth between x1 and x2, flipping at each end."""
    first, second = ("-1,1", "1,1") if flip_start else ("1,1", "-1,1")
    a, b = (x2, x1) if flip_start else (x1, x2)
    lab = ""
    if label:
        lw = text_width(label, 2)
        lab = text(label, int(w / 2 - lw / 2), -18, 2, "#ffffff", "#3b2a1e")
    return (
        f'<g transform="translate({a},{y})"><animateTransform attributeName="transform" type="translate" '
        f'values="{a},{y};{b},{y};{a},{y}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>'
        f'<g transform="translate({w / 2},0)"><g transform="scale({first})">'
        f'<animateTransform attributeName="transform" type="scale" values="{first};{second}" '
        f'keyTimes="0;0.5" calcMode="discrete" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>'
        f'<g transform="translate({-w / 2},0)">{sprite_svg}</g></g></g>{lab}</g>'
    )


def turtle_svg(scale):
    body = rects(TURTLE_BODY, TURTLE_PAL, scale)
    off = len(TURTLE_BODY) * scale
    legs_a = rects(TURTLE_LEGS_A, TURTLE_PAL, scale, 0, off)
    legs_b = rects(TURTLE_LEGS_B, TURTLE_PAL, scale, 0, off)
    return (body
            + f'<g>{legs_a}<animate attributeName="opacity" values="1;0" dur="0.6s" calcMode="discrete" repeatCount="indefinite"/></g>'
            + f'<g opacity="0">{legs_b}<animate attributeName="opacity" values="0;1" dur="0.6s" calcMode="discrete" repeatCount="indefinite"/></g>')


def build(years):
    rng = random.Random(7)
    total = sum(years.values())
    p = []
    p.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" shape-rendering="crispEdges">')
    p.append('<defs>'
             '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fbe3b8"/><stop offset="1" stop-color="#f4a77a"/></linearGradient>'
             '<linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3fb6d9"/><stop offset="1" stop-color="#18608e"/></linearGradient>'
             f'<clipPath id="card"><rect width="{W}" height="{H}" rx="14"/></clipPath></defs>')
    p.append('<g clip-path="url(#card)">')
    p.append(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')

    # sun
    cx, cy, r, c = 470, 80, 36, 6
    sun = []
    for gy in range(cy - r, cy + r, c):
        for gx in range(cx - r, cx + r, c):
            if (gx + c / 2 - cx) ** 2 + (gy + c / 2 - cy) ** 2 <= r * r:
                sun.append(f'<rect x="{gx}" y="{gy}" width="{c}" height="{c}"/>')
    p.append(f'<g fill="#fff4c4" opacity="0.9">{"".join(sun)}</g>')

    # distant mountains
    for mx, mw, mh in [(-40, 260, 70), (180, 300, 50), (360, 220, 40)]:
        for i in range(0, mh, 8):
            w_ = mw * (mh - i) / mh
            p.append(f'<rect x="{mx + (mw - w_) / 2:.0f}" y="{HORIZON - i - 8}" width="{w_:.0f}" height="8" fill="#e09574"/>')

    # volcano
    vx, top = 640, 118
    for y in range(top, HORIZON, 8):
        w_ = 52 + (y - top) / (HORIZON - top) * 210
        p.append(f'<rect x="{vx - w_ / 2:.0f}" y="{y}" width="{w_:.0f}" height="8" fill="#7a4a3a"/>')
        p.append(f'<rect x="{vx:.0f}" y="{y}" width="{w_ / 2:.0f}" height="8" fill="#5e372b"/>')
    p.append(f'<g><rect x="{vx - 24}" y="{top - 6}" width="48" height="8" fill="#ff6b2c"/>'
             f'<rect x="{vx - 14}" y="{top + 2}" width="8" height="46" fill="#ff8a3d"/>'
             f'<rect x="{vx + 8}" y="{top + 2}" width="6" height="28" fill="#ff6b2c"/>'
             '<animate attributeName="opacity" values="1;0.65;1" dur="2.4s" repeatCount="indefinite"/></g>')
    for i in range(5):
        s = 14 + i * 3
        p.append(f'<rect x="{vx - s / 2}" y="{top - 14}" width="{s}" height="{s}" fill="#b9aaa2" opacity="0">'
                 f'<animate attributeName="y" values="{top - 14};{top - 110}" dur="6s" begin="{i * 1.2}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="x" values="{vx - s / 2};{vx - s / 2 - 40}" dur="6s" begin="{i * 1.2}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="0.75;0" dur="6s" begin="{i * 1.2}s" repeatCount="indefinite"/></rect>')

    # brachiosaurs walking on the horizon
    for scale, color, op, x1, x2, dur, beg in [(3, "#a85a3c", 0.55, 120, 420, 60, 0), (4, "#8c4a32", 0.75, 520, 250, 80, -20)]:
        bw, bh = size(BRACHIO, scale)
        spr = rects(BRACHIO, {"D": color}, scale)
        p.append(f'<g opacity="{op}">' + walker(f"b{scale}", spr, bw, bh, x1, x2, HORIZON - bh, dur, beg,
                                               flip_start=x1 > x2) + '</g>')

    # pterodactyl
    pw, ph = size(PTERO, 3)
    ptero = rects(PTERO, {"P": "#6d4c41", "H": "#8d6e63", "B": "#ffb74d"}, 3)
    p.append(f'<g transform="translate(-80,70)"><animateTransform attributeName="transform" type="translate" values="-80,70;880,40" dur="18s" repeatCount="indefinite"/>'
             f'<g transform="translate(0,{ph / 2})"><g><animateTransform attributeName="transform" type="scale" values="1,1;1,0.55;1,1" dur="0.8s" repeatCount="indefinite"/>'
             f'<g transform="translate(0,{-ph / 2})">{ptero}</g></g></g></g>')

    # beach
    p.append(f'<rect y="{HORIZON}" width="{W}" height="{SHORE - HORIZON}" fill="#d8b779"/>')
    p.append(f'<rect y="{HORIZON}" width="{W}" height="8" fill="#7cb342"/>')
    for _ in range(40):
        x, y = rng.randrange(0, W, 4), rng.randrange(HORIZON + 12, SHORE - 4, 4)
        p.append(f'<rect x="{x}" y="{y}" width="4" height="4" fill="#c49e5e"/>')

    # palms
    for px_, sc in [(300, 5), (730, 6)]:
        pw_, ph_ = size(PALM, sc)
        p.append(rects(PALM, {"L": "#3f8f3f", "T": "#8a5a2b"}, sc, px_, HORIZON - ph_ + 6))

    # sea
    p.append(f'<rect y="{SHORE}" width="{W}" height="{H - SHORE}" fill="url(#sea)"/>')
    p.append(f'<rect y="{SHORE}" width="{W}" height="4" fill="#a6e6f5"/>')
    for i in range(10):
        x, y = rng.randrange(0, W, 8), rng.randrange(SHORE + 10, H - 30, 4)
        p.append(f'<rect x="{x}" y="{y}" width="24" height="3" fill="#bfefff" opacity="0.5">'
                 f'<animate attributeName="x" values="{x};{x + 30};{x}" dur="{4 + i % 3}s" repeatCount="indefinite"/></rect>')
    # seaweed
    for sx in [60, 210, 380, 520, 690]:
        h_ = rng.choice([28, 36, 44])
        p.append(f'<g transform="translate({sx},{H})"><g>'
                 f'<animateTransform attributeName="transform" type="skewX" values="-8;8;-8" dur="{3 + sx % 3}s" repeatCount="indefinite"/>'
                 f'<rect x="0" y="{-h_}" width="6" height="{h_}" fill="#2e8b57"/><rect x="6" y="{-h_ + 10}" width="6" height="{h_ - 10}" fill="#3cb371"/></g></g>')
    # bubbles
    for i in range(6):
        bx = rng.randrange(40, W - 40, 4)
        p.append(f'<rect x="{bx}" y="{H}" width="4" height="4" fill="#e0f7ff" opacity="0.8">'
                 f'<animate attributeName="y" values="{H - 6};{SHORE + 4}" dur="{5 + i}s" begin="{i * 0.9}s" repeatCount="indefinite"/></rect>')

    # fish
    fw, fh = size(FISH, 3)
    for i in range(6):
        spr = rects(FISH, FISH_PALS[i % len(FISH_PALS)], 3)
        y = SHORE + 8 + (i * 9) % 36
        x1, x2 = rng.randrange(0, 200), rng.randrange(520, W - fw)
        p.append(walker(f"f{i}", spr, fw, fh, x1, x2, y, rng.randrange(10, 20), -rng.randrange(0, 10), flip_start=i % 2 == 1))

    # turtles: one per year with contributions, level from that year's count
    tw, th = size(TURTLE_BODY + TURTLE_LEGS_A, 4)
    active = [(y, c) for y, c in sorted(years.items()) if c > 0][-6:]
    lanes = [6, 16, 10, 18, 4, 12]
    for i, (year, count) in enumerate(active):
        lvl = max(1, count // 20)
        # each turtle gets its own horizontal zone so labels never collide
        zone = W / len(active)
        x1 = int(zone * i + 8)
        x2 = int(zone * (i + 1) - tw - 8)
        if x2 <= x1:
            x2 = x1 + 1
        p.append(walker(f"t{i}", turtle_svg(4), tw, th, x1, x2, HORIZON + lanes[i], 16 + i * 3,
                        -i * 4, label=f"'{year % 100:02d} LV{lvl}", flip_start=i % 2 == 1))

    # text
    p.append(text(USER, 24, 22, 5, "#2b1d14", "#fff3d6"))
    stat = f"TOTAL CONTRIBUTIONS {total}"
    p.append(text(stat, 24, H - 34, 3, "#ffffff", "#0d3b57"))

    p.append("</g></svg>")
    return "".join(p)


if __name__ == "__main__":
    years = contributions_by_year(USER)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write(build(years))
    print(f"wrote {OUT}: {years}")
