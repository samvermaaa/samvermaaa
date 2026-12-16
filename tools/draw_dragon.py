"""Draws the pixel dragon from shapes and writes src/sprites.json. Needs Pillow.  python tools/draw_dragon.py [preview.png]"""
import json, math, sys
from PIL import Image, ImageDraw
W, H = 88, 66
INK="#2a0007"; OX="#5a000e"; GAR="#8e0015"; SC="#b6001c"; HOT="#d8213a"; LIT="#ff5a5f"
CREAM="#fffaca"; BLUSH="#fad7dc"; ROSE="#e893a0"; GOLD="#ffd27a"; EMBER="#ff7a45"

class Art:
    def __init__(s): s.px = {}
    def mask(s, fn):
        im = Image.new("1", (W, H)); fn(ImageDraw.Draw(im)); d = im.load()
        return {(x, y) for x in range(W) for y in range(H) if d[x, y]}
    def part(s, m, base=SC, hi=HOT, lo=GAR, edge=INK, top=None, depth=2, outline=True):
        for (x, y) in m:
            c = base
            if any((x+i, y+i) not in m or (x, y+i) not in m for i in range(1, depth+1)): c = lo
            if (x-1, y-1) not in m or (x, y-1) not in m or (x, y-2) not in m: c = hi
            if top and (x, y-1) not in m: c = top
            s.px[x, y] = c
        if outline:
            for (x, y) in m:
                for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    if (x+dx, y+dy) not in m: s.px[x+dx, y+dy] = edge
    def dots(s, pts, c):
        for p in pts: s.px[p] = c
    def sticker(s, c=CREAM):
        k = set(s.px)
        for (x, y) in k:
            for dx in (-1,0,1):
                for dy in (-1,0,1):
                    if (dx == 0 or dy == 0) and (x+dx, y+dy) not in k: s.px[x+dx, y+dy] = c

def bez(p, n=60):
    out = []
    for i in range(n+1):
        t = i/n; q = list(p)
        while len(q) > 1: q = [((1-t)*a[0]+t*b[0], (1-t)*a[1]+t*b[1]) for a, b in zip(q, q[1:])]
        out.append(q[0])
    return out
def tube(p, r0, r1, bulge=0):
    pts = bez(p)
    def fn(d):
        for i, (x, y) in enumerate(pts):
            t = i/(len(pts)-1); r = r0+(r1-r0)*t+bulge*math.sin(math.pi*t); d.ellipse((x-r, y-r, x+r, y+r), fill=1)
    return fn
def poly(*p): return lambda d: d.polygon(p, fill=1)
def ell(cx, cy, rx, ry): return lambda d: d.ellipse((cx-rx, cy-ry, cx+rx, cy+ry), fill=1)

def wing(a, sx, sy, tips, memb, bone, elbow):
    """Bat wing: membrane scalloped between finger tips, bones on top."""
    pts = [(sx, sy), elbow]
    for i, t in enumerate(tips):
        pts.append(t)
        if i < len(tips)-1:
            n = tips[i+1]; mx, my = (t[0]+n[0])/2, (t[1]+n[1])/2
            pts += bez([t, (mx+(elbow[0]-mx)*.38, my+(elbow[1]-my)*.38), n], 8)[1:-1]
    m = a.mask(poly(*pts)); a.part(m, *memb, depth=3)
    for t in tips[1:]:
        b = a.mask(lambda d, t=t: d.line([elbow, t], fill=1, width=1)); a.dots([p for p in b if p in m], OX if memb[0] == GAR else INK)
    for seg in ([(sx, sy), elbow], [elbow, tips[0]]):
        b = a.mask(lambda d, g=seg: d.line(g, fill=1, width=3)); a.part(b, *bone, depth=1)
    a.dots([(elbow[0], elbow[1]-2), (elbow[0], elbow[1]-3), (elbow[0]-1, elbow[1]-2)], CREAM)

def spikes(a, pts, size=3):
    for (x, y, nx, ny) in pts:
        tx, ty = -ny, nx
        a.part(a.mask(poly((x-tx*1.8, y-ty*1.8), (x+tx*1.8, y+ty*1.8), (x+nx*size, y+ny*size))), GOLD, CREAM, EMBER, depth=1)

def awake(mouth=True):
    a = Art()
    wing(a, 47, 33, [(61, 1), (74, 6), (80, 17), (76, 29)], (OX, GAR, INK), (GAR, SC, OX), (51, 12))     # far wing
    tail = [(58, 52), (74, 64), (86, 56), (82, 44), (76, 40)]
    a.part(a.mask(poly((72, 42), (80, 42), (81, 33), (75, 36), (69, 33))), GOLD, CREAM, EMBER, depth=1)
    a.part(a.mask(tube(tail, 5.5, 1.2)))
    a.part(a.mask(tube([(44, 47), (45, 56), (44, 60)], 3, 2.2)), GAR, SC, OX)                               # far front leg
    a.part(a.mask(ell(50, 45, 12, 14)))                                                                      # body
    neck = [(44, 44), (32, 40), (44, 26), (30, 20)]
    bp = bez(neck)
    sp = []
    for i in (14, 24, 34, 44):
        (x, y), (u, v) = bp[i], bp[i+1]; dx, dy = u-x, v-y; n = math.hypot(dx, dy); nx, ny = -dy/n, dx/n
        if nx < 0: nx, ny = -nx, -ny
        r = 7.6-3.4*i/60; sp.append((x+nx*r, y+ny*r, nx, ny))
    spikes(a, sp, 4)
    m = a.mask(tube(neck, 8.5, 4.6)); a.part(m)
    # belly plates run down the front of the neck and chest
    pl = a.mask(tube([(39, 52), (31, 41), (40, 29), (30, 23)], 4.2, 1.6)); pl = {p for p in pl if p in m or p in a.mask(ell(50, 45, 12, 14))}
    for (x, y) in pl: a.px[x, y] = ROSE if (y + (x//4)) % 4 == 0 else (CREAM if (x-1, y) not in pl else BLUSH)
    a.part(a.mask(tube([(41, 48), (38, 55), (38, 60)], 3.6, 2.5)))                                           # near front leg
    a.part(a.mask(lambda d: d.rectangle((32, 60, 40, 62), fill=1))); a.dots([(32, 62), (35, 62), (38, 62)], CREAM)
    a.part(a.mask(ell(57, 50, 8.5, 9)), depth=3)                                                             # thigh
    a.part(a.mask(lambda d: d.rectangle((48, 59, 60, 62), fill=1))); a.dots([(48, 62), (51, 62), (54, 62)], CREAM)
    for (x, y) in [(58, 44), (61, 47), (56, 47), (59, 50), (54, 40), (57, 38), (51, 37), (63, 52)]: a.dots([(x, y), (x+1, y)], LIT)
    # near wing, raised behind the shoulder
    wing(a, 50, 40, [(70, 7), (83, 15), (85, 28), (76, 40), (64, 43)], (GAR, SC, OX), (SC, LIT, GAR), (56, 19))
    # head
    a.part(a.mask(poly((34, 12), (42, 5), (48, 4), (43, 9), (38, 16))), GOLD, CREAM, EMBER, depth=1)        # horn
    a.part(a.mask(poly((36, 18), (44, 15), (41, 20), (45, 23), (37, 24))), GAR, SC, OX, depth=1)             # ear fin
    if mouth:
        a.part(a.mask(poly((33, 24), (24, 24), (16, 29), (18, 31), (27, 30), (34, 28))), GAR, SC, OX, depth=1)  # jaw
        a.dots([(x, 24) for x in range(17, 27)] + [(x, 25) for x in range(19, 25)], INK)
    a.part(a.mask(poly((36, 12), (28, 11), (22, 15), (14, 17), (11, 20), (13, 23), (24, 23), (32, 26), (38, 24), (39, 17))), depth=2)
    a.dots([(14, 19), (15, 19)], INK); a.dots([(14, 18), (15, 18), (21, 16), (22, 15)], LIT)
    a.dots([(15, 24), (19, 24), (23, 24)], CREAM); a.dots([(15, 25), (19, 25)], CREAM)
    a.dots([(x, y) for x in range(25, 31) for y in range(15, 19)], INK)
    a.dots([(x, y) for x in range(26, 30) for y in range(16, 19)], GOLD); a.dots([(27, 16), (27, 17), (27, 18)], INK); a.dots([(26, 16)], CREAM)
    a.dots([(24, 14), (25, 14), (26, 14), (27, 13), (28, 13), (29, 13), (30, 13)], INK)                       # brow
    a.sticker(); return a

def asleep():
    a = Art()
    a.part(a.mask(ell(50, 48, 22, 14)), depth=3)
    sp = []
    for t in (205, 225, 245, 265, 290, 312):
        r = math.radians(t); sp.append((50+22*math.cos(r), 48+14*math.sin(r), math.cos(r), math.sin(r)))
    spikes(a, sp, 4)
    a.part(a.mask(ell(50, 48, 22, 14)), depth=3)
    wing(a, 42, 44, [(66, 30), (74, 41), (70, 52), (58, 56)], (GAR, SC, OX), (SC, LIT, GAR), (50, 33))
    a.part(a.mask(tube([(68, 54), (74, 64), (50, 64), (30, 62), (18, 62)], 5, 1.2)))
    a.part(a.mask(poly((19, 59), (19, 65), (9, 62))), GOLD, CREAM, EMBER, depth=1)
    a.part(a.mask(poly((30, 42), (38, 34), (44, 34), (39, 39), (36, 46))), GOLD, CREAM, EMBER, depth=1)
    a.part(a.mask(poly((34, 42), (26, 42), (20, 47), (12, 49), (10, 53), (12, 57), (30, 58), (38, 54), (39, 47))), depth=2)
    a.dots([(13, 51), (14, 51)], INK); a.dots([(23, 49), (24, 50), (25, 50), (26, 50), (27, 50), (28, 49)], INK)
    a.dots([(x, 55) for x in range(13, 27)], INK)
    for (x, y) in [(34, 50), (36, 52), (33, 46)]: a.dots([(x, y)], LIT)
    a.sticker(); return a

def fly(up):
    """Small dragon in flight, facing right. up=True: wing raised."""
    a = Art()
    a.part(a.mask(poly((1, 21), (7, 18), (6, 24))), GOLD, CREAM, EMBER, depth=1)
    a.part(a.mask(tube([(6, 21), (12, 26), (19, 22)], 1, 2.4)), depth=1)
    a.part(a.mask(ell(24, 21, 8, 4.6)))
    a.dots([(x, 25) for x in range(21, 28)] + [(x, 24) for x in range(22, 29)], BLUSH)
    a.part(a.mask(tube([(29, 20), (34, 19), (36, 14)], 3.4, 2.4)), depth=1)
    a.part(a.mask(poly((32, 10), (26, 8), (34, 7))), GOLD, CREAM, EMBER, depth=1)
    a.part(a.mask(poly((32, 8), (38, 8), (45, 12), (45, 14), (38, 16), (33, 15))), depth=1)
    a.dots([(37, 10), (37, 11)], INK); a.dots([(36, 10)], GOLD); a.dots([(44, 12)], INK)
    if up: wing(a, 26, 18, [(18, 0), (8, 3), (12, 11), (18, 18)], (GAR, SC, OX), (SC, LIT, GAR), (27, 7))
    else:  wing(a, 26, 19, [(16, 36), (9, 31), (12, 25), (17, 20)], (GAR, SC, OX), (SC, LIT, GAR), (25, 30))
    a.sticker(); return a

def runs(a):
    """Merge same-colour pixels into horizontal runs: {colour: 'M..h..v1h-..z'}"""
    out = {}
    for y in sorted({p[1] for p in a.px}):
        x = min(p[0] for p in a.px) - 1
        while x < 120:
            c = a.px.get((x, y))
            if not c: x += 1; continue
            n = 1
            while a.px.get((x+n, y)) == c: n += 1
            out.setdefault(c, []).append(f"M{x} {y}h{n}v1h-{n}z"); x += n
    return {c: "".join(v) for c, v in out.items()}

sp = {"awake": awake(), "asleep": asleep(), "fly0": fly(True), "fly1": fly(False)}
json.dump({k: runs(v) for k, v in sp.items()}, open("src/sprites.json", "w"), separators=(",", ":"))
if len(sys.argv) > 1:
    im = Image.new("RGB", (W*2, H+42), "#8e0015")
    for k, (ox, oy) in {"awake": (0, 0), "asleep": (W, 0), "fly0": (4, H+2), "fly1": (60, H+2)}.items():
        for (x, y), c in sp[k].px.items():
            if 0 <= x+ox < W*2 and 0 <= y+oy < H+42: im.putpixel((x+ox, y+oy), tuple(int(c[i:i+2], 16) for i in (1, 3, 5)))
    im.resize((W*16, (H+42)*8), 0).save(sys.argv[1])
