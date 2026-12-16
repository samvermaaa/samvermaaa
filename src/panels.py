"""Draws every fixed panel into assets/.  python src/panels.py"""
import random, math
from kit import *

def fire(length, spread, seed, cy=0):
    """Pixel flame pointing left from (0,0): {colour: path}."""
    r = random.Random(seed); out = {}
    for i in range(length):
        t = i/length; half = (1.5+spread*t**.8)*(1 if t < .78 else (1-t)/.22)
        half += r.uniform(-1.1, 1.1)*(t*1.6); y0 = cy+t*t*2
        for j in range(math.floor(y0-half), math.ceil(y0+half)+1):
            k = abs(j-y0)/max(half, .5)
            if k > 1 or (t > .7 and r.random() < (t-.7)*2.2): continue
            c = CREAM if k < .34 and t < .62 else GOLD if k < .66 and t < .85 else EMBER if k < .9 or t < .3 else "#ff3d4f"
            out.setdefault(c, []).append(f"M{-i} {j}h1v1h-1z")
    return out
def flame(x, y, px, length, spread, cls="burn"):
    fr = "".join(f'<g class="f f{n}">'+"".join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in fire(length, spread, n+5).items())+"</g>" for n in range(3))
    return f'<g transform="translate({x} {y}) scale({px})" shape-rendering="crispEdges"><g class="{cls}">{fr}</g></g>'
FLICK = ("@keyframes fl{0%,33%{opacity:1}33.4%,100%{opacity:0}}.f{animation:fl .36s step-end infinite}.f1{animation-delay:-.12s}.f2{animation-delay:-.24s}"
         "@media(prefers-reduced-motion:reduce){.f1,.f2{display:none}}")
CYC = "9s"
HEROCSS = FLICK+f"""@keyframes burn{{0%,52%{{transform:scale(0)}}58%{{transform:scale(1.04,1)}}62%,84%{{transform:scale(1)}}89%{{transform:scale(1,.25);opacity:1}}90%,100%{{transform:scale(0);opacity:0}}}}
.burn{{animation:burn {CYC} infinite}}@keyframes heat{{0%,55%{{opacity:0}}64%,84%{{opacity:1}}100%{{opacity:0}}}}.heat{{animation:heat {CYC} infinite}}
@keyframes tw{{0%,100%{{opacity:1}}50%{{opacity:.15}}}}.s0{{animation:tw 3.1s infinite}}.s1{{animation:tw 4.3s -1s infinite}}.s2{{animation:tw 5.2s -2s infinite}}
@keyframes br{{0%,45%,90%,100%{{transform:translateY(0)}}50%{{transform:translateY(-1px)}}56%,86%{{transform:translateY(1px)}}}}"""

def sky(w, h, moon, stars, seed=3):
    """Banded pixel sky with dithered edges, stars and a moon (cx, cy, r)."""
    px = 5; r = random.Random(seed); o = ""
    bands = [("#3d0009", 0), ("#4c000c", .16), (OX, .32), ("#720011", .5), (GARNET, .68), ("#a30019", .86)]
    for c, t in bands:
        y = round(t*h/px)*px; o += f'<rect y="{y}" width="{w}" height="{h-y}" fill="{c}"/>'
        if t: o += f'<path fill="{c}" d="'+"".join(f"M{x} {y-px}h{px}v{px}h-{px}z" for x in range(0, w, px*2))+"".join(f"M{x} {y-3*px}h{px}v{px}h-{px}z" for x in range(px, w, px*4))+'"/>'
    for i in range(stars):
        x, y, s = r.randrange(2, w//px-2)*px, r.randrange(2, int(h*.55/px))*px, px
        if math.hypot(x-moon[0], y-moon[1]) < moon[2]+20: continue
        big = i % 6 == 0
        d = f"M{x-s} {y}h{3*s}v{s}h-{3*s}zM{x} {y-s}h{s}v{3*s}h-{s}z" if big else f"M{x} {y}h{s}v{s}h-{s}z"
        o += f'<path class="s{i%3}" d="{d}" fill="{CREAM if big else ROSE}"/>'
    cx, cy, R = moon; q = 6; d = {BLUSH: "", "#f3bcc5": ""}
    craters = [(-.35, -.3, .2), (.3, .35, .26), (-.1, .55, .13), (.45, -.35, .12)]
    for j in range(-R//q, R//q+1):
        for i in range(-R//q, R//q+1):
            if (i*q)**2+(j*q)**2 <= R*R:
                c = any(math.hypot(i*q/R-a, j*q/R-b) < e for a, b, e in craters)
                d["#f3bcc5" if c else BLUSH] += f"M{cx+i*q} {cy+j*q}h{q}v{q}h-{q}z"
    o += '<g shape-rendering="crispEdges">'+"".join(f'<path fill="{c}" d="{p}"/>' for c, p in d.items())+"</g>"
    return o

TAG = "I build AI systems and check that they hold up on messy, real data."
def name(x, y, s, size):
    return text(x+5, y+6, s, size, INK, "display", extra='opacity=".55"')+text(x, y, s, size, CREAM, "display")+text(x, y, s, size, "url(#h)", "display", extra='class="heat"')
def heat(): return f'<linearGradient id="h" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="-680" y2="0"><stop offset="0" stop-color="{CREAM}"/><stop offset=".45" stop-color="{GOLD}"/><stop offset="1" stop-color="{EMBER}"/></linearGradient>'

def hero():
    W, H = 1000, 500; size = 900/width("Sam Verma", 1000, "display")*1000; x = 50; y = 412
    px = 3.5; perch = y-.478*size; dx = 660; dy = perch-63*px
    b = sky(W, H, (800, 150, 124), 44)+name(x, y, "Sam Verma", size)
    b += flame(dx+15*px, dy+26.5*px, px, 86, 10)+sprite("awake", dx, dy, px)
    b += text(x+6, 466, TAG, 27.5, CREAM)
    save("hero.svg", svg(W, H, b, "Sam Verma. "+TAG, css=HEROCSS, defs=heat()))
    W, H = 400, 560; s2 = 352/width("Verma", 1000, "display")*1000; px = 2.6
    y1, y2 = 318, 442; perch = y1-.485*s2; dx = 24+width("S", s2, "display")+4; dy = perch-63*px
    b = sky(W, H, (255, 130, 96), 34, 8)+name(24, y1, "Sam", s2)+name(24, y2, "Verma", s2)
    b += flame(dx+15*px, dy+26.5*px, px, 46, 8)+sprite("awake", dx, dy, px)
    b += para(26, 486, TAG, 20, 350)[0]
    save("hero-mobile.svg", svg(W, H, b, "Sam Verma. "+TAG, css=HEROCSS, defs=heat()))

def cells(x, y, n, cols, px, gap, fill, off=None, on=None):
    on = n if on is None else on; g = px+gap
    mk = lambda r: "".join(f"M{x+(i%cols)*g:.1f} {y+(i//cols)*g:.1f}h{px}v{px}h-{px}z" for i in r)
    return f'<path shape-rendering="crispEdges" fill="{fill}" d="{mk(range(on))}"/>'+(f'<path shape-rendering="crispEdges" fill="{off}" d="{mk(range(on, n))}"/>' if off else "")

IMPACT_ALT = ("50+ startup pitch decks tagged and scored by my NLP pipelines at Xlides, used in production. 100+ clients I scoped and delivered automation tooling for. "
  "CodeAgent retrieval quality (MRR@10) went from 0.24 to 0.80 on 50 labelled questions. Scarlet Social Club's website scores 100 for accessibility, best practices and SEO on mobile Lighthouse.")
def impact():
    T = OX; N = SCARLET
    def decks(x, y, w, f):
        d, dw = digits(x, y, "50+", 8, N); c = cells(x+dw+28, y, 50, 10, 12, 3, N)
        return d+c+para(x, y+84+f*1.3, "pitch decks tagged and scored by my NLP pipelines at Xlides, used in production. Each square is a deck.", f, w, T)[0]
    def clients(x, y, w, f):
        d, dw = digits(x, y, "100+", 8, N); c = cells(x+dw+28, y, 100, 20 if w > 360 else 14, 8 if w > 360 else 7, 2 if w > 360 else 2, GARNET)
        return d+c+para(x, y+84+f*1.3, "clients I scoped and delivered automation tooling for, end to end. Each square is a client.", f, w, T)[0]
    def mrr(x, y, w, f):
        o = ""; L = min(w, 400)-96
        for i, (v, c, l) in enumerate(((.24, ROSE, "v1"), (.80, N, "now"))):
            yy = y+i*40; o += text(x, yy+22, l, f, T)+f'<rect x="{x+44}" y="{yy}" width="{L*v:.0f}" height="28" fill="{c}"/>'
            o += digits(x+44+L*v+10, yy+2, f"{v:.2f}", 2.7, T)[0]
        return o+para(x, y+84+f*1.3, "retrieval quality (MRR@10) in CodeAgent, on 50 hand-labelled questions over three repos.", f, w, T)[0]
    def lh(x, y, w, f):
        o = ""
        for i, l in enumerate(("Accessibility", "Best practices", "SEO")):
            xx = x+[0, 150, 310][i] if w > 360 else x+[0, 122, 244][i]; px = 4.6 if w > 360 else 4
            o += digits(xx, y, "100", px, N)[0]+text(xx, y+(68 if w > 360 else 62), l, f-1 if w > 360 else f-2.4, T, "bold")
        return o+para(x, y+84+f*1.3, "Lighthouse mobile scores for the Scarlet Social Club site I built, measured 5 Dec 2026.", f, w, T)[0]
    W, H = 1000, 470; f = 20.5
    b = decks(50, 48, 420, f)+clients(535, 48, 420, f)+mrr(50, 274, 420, f)+lh(535, 274, 420, f)
    save("impact.svg", svg(W, H, b, IMPACT_ALT, bg=CREAM))
    W, H = 400, 850; f = 18.5
    b = decks(26, 32, 350, f)+clients(26, 240, 350, f)+mrr(26, 448, 350, f)+lh(26, 650, 350, f)
    save("impact-mobile.svg", svg(W, H, b, IMPACT_ALT, bg=CREAM))

def island(x, y, w, px=5, seed=1):
    """Floating rock: cream grass top, tapering pixel underside."""
    r = random.Random(seed); n = max(3, round(w/px)); o = {GOLD: "", EMBER: "", SCARLET: "", GARNET: ""}
    dep = [2+round(min(i, n-1-i)*.55+r.random()*1.6) for i in range(n)]
    for i in range(n):
        dep[i] = min(dep[i], 8)
        for j in range(dep[i]+2):
            c = GOLD if j == 0 else EMBER if j == 1 and r.random() < .6 else SCARLET if j < 2+dep[i]*.5 else GARNET
            o[c] += f"M{x+i*px:.1f} {y+j*px}h{px}v{px}h-{px}z"
    return '<g shape-rendering="crispEdges">'+"".join(f'<path fill="{c}" d="{d}"/>' for c, d in o.items())+"</g>"
def ground(x, y, w, h, c, hi, fade=200, px=5, seed=1, right=True):
    """Layer whose right end breaks up into pixels, because only the year is known."""
    r = random.Random(seed); d = f'<rect x="{x}" y="{y}" width="{w-fade}" height="{h}" fill="{c}"/><rect x="{x}" y="{y}" width="{w-fade}" height="{px}" fill="{hi}"/>' if fade else f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/><rect x="{x}" y="{y}" width="{w}" height="{px}" fill="{hi}"/>'
    if fade:
        p = "".join(f"M{x+w-fade+i*px} {y+j*px}h{px}v{px}h-{px}z" for i in range(fade//px) for j in range(h//px) if r.random() > (i*px/fade)**1.1)
        d += f'<path shape-rendering="crispEdges" fill="{c}" d="{p}"/>'
    return d
XP_ALT = ("Timeline. B.Sc. (Hons.) Statistics, Hindu College, University of Delhi, 2023 to 2026. B.S. Data Science and Programming, IIT Madras, 2023 to present. "
  "Business Development Intern, Bajaj Finance, July to August 2024. Research Analyst, Navyuvak Entrepreneurs, October to December 2024. "
  "AI/Data Systems Contributor, Xlides, February 2025 to January 2026.")
FLAP = "@keyframes a{0%,50%{opacity:1}50.1%,100%{opacity:0}}@keyframes b{0%,50%{opacity:0}50.1%,100%{opacity:1}}.a{animation:a .7s infinite}.b{opacity:0;animation:b .7s infinite}"
def flyer(px): return sprite("fly0", 0, 0, px, "a")+sprite("fly1", 0, 0, px, "b")
def timeline():
    W, H = 1000, 520; x0, m = 60, 18.6; X = lambda k: x0+k*m
    css = FLAP+"@keyframes go{0%{transform:translate(-160px,84px)}30%{transform:translate(230px,56px)}42%{transform:translate(400px,44px)}62%{transform:translate(570px,28px)}100%{transform:translate(1040px,-50px)}}.go{transform:translate(570px,28px);animation:go 15s linear infinite}@keyframes tw{0%,100%{opacity:.9}50%{opacity:.15}}.s0{animation:tw 3.1s infinite}.s1{animation:tw 4.3s infinite}.s2{animation:tw 5.2s infinite}"
    r = random.Random(4); b = ""
    for i in range(34): b += f'<rect class="s{i%3}" x="{r.randrange(4, 196)*5}" y="{r.randrange(2, 27)*5}" width="5" height="5" fill="{ROSE}" opacity=".8"/>'
    for i, yr in enumerate((2023, 2024, 2025, 2026)):
        b += f'<rect x="{X(i*12)}" y="382" width="5" height="102" fill="{CREAM}" opacity=".0"/>'+digits(X(i*12), 484, yr, 2.3, GOLD)[0]
    b += f'<g class="go">{flyer(3.1)}</g>'
    b += island(X(18), 318, 2*m, seed=2)+island(X(21), 246, 3*m, seed=5)+island(X(25), 176, 12*m, seed=9)
    def lab(x, y, a, c, d, an="start"): return text(x, y, a, 27, CREAM, "bold", an)+text(x, y+26, c, 20, BLUSH, "text", an)+text(x, y+50, d, 20, GOLD, "text", an)
    b += lab(X(18)-16, 306, "Bajaj Finance", "Business development intern", "Jul to Aug 2024", "end")
    b += lab(X(21)-16, 214, "Navyuvak Entrepreneurs", "Research analyst", "Oct to Dec 2024", "end")
    b += lab(X(37)+18, 178, "Xlides", "AI and data systems", "Feb 2025 to Jan 2026")
    g = lambda x, y, a, c: text(x, y, a, 21, CREAM, "bold")+text(x+width(a, 21, "bold")+14, y, c, 19.5, BLUSH)
    b += ground(x0, 384, int(47*m), 45, SCARLET, EMBER, 0)+g(x0+18, 414, "B.S. Data Science and Programming", "IIT Madras, 2023 to present")
    b += ground(x0, 429, int(47*m), 45, GARNET, GARNET, 180, seed=3)+g(x0+18, 459, "B.Sc. (Hons.) Statistics", "Hindu College, Delhi University, 2023 to 2026")
    save("timeline.svg", svg(W, H, b, XP_ALT, bg="#4c000c", css=css))
    W, H = 400, 720
    css2 = FLAP+"@keyframes go{0%{transform:translate(-120px,60px)}45%{transform:translate(150px,14px)}100%{transform:translate(420px,-30px)}}.go{transform:translate(220px,14px);animation:go 12s linear infinite}@keyframes tw{0%,100%{opacity:.9}50%{opacity:.15}}.s0{animation:tw 3.1s infinite}.s1{animation:tw 4.3s infinite}.s2{animation:tw 5.2s infinite}"
    b = ""
    for i in range(20): b += f'<rect class="s{i%3}" x="{r.randrange(2, 78)*5}" y="{r.randrange(2, 21)*5}" width="5" height="5" fill="{ROSE}" opacity=".8"/>'
    b += f'<g class="go">{flyer(2.4)}</g>'
    def lab2(x, y, a, c, d): return text(x, y, a, 25, CREAM, "bold")+text(x, y+26, c, 18.5, BLUSH)+text(x, y+50, d, 18.5, GOLD)
    k = 11.5
    b += lab2(26, 150, "Xlides", "AI and data systems", "Feb 2025 to Jan 2026")+island(230, 176, 12*k, seed=9)
    b += lab2(26, 280, "Navyuvak Entrepreneurs", "Research analyst", "Oct to Dec 2024")+island(230, 306, 3*k+5, seed=5)
    b += lab2(26, 410, "Bajaj Finance", "Business development intern", "Jul to Aug 2024")+island(318, 436, 2*k+5, seed=2)
    b += ground(0, 520, 400, 100, SCARLET, EMBER, 0)+ground(0, 620, 400, 100, GARNET, GARNET, 0)
    b += text(26, 556, "B.S. Data Science", 22, CREAM, "bold")+text(26, 581, "IIT Madras", 18.5, BLUSH)+text(26, 605, "2023 to present", 18.5, GOLD)
    b += text(26, 654, "B.Sc. (Hons.) Statistics", 22, CREAM, "bold")+text(26, 679, "Hindu College, Delhi University", 18.5, BLUSH)+text(26, 703, "2023 to 2026", 18.5, GOLD)
    save("timeline-mobile.svg", svg(W, H, b, XP_ALT, bg="#4c000c", css=css2))

Q = "It looked fine on clean data. Then it met the real world. I build for the second part."
def quote():
    W, H = 1000, 250
    ls = ["It looked fine on clean data. Then it met", "the real world. I build for the second part."]
    s = 46; b = "".join(text(500, 112+i*62, l, s, CREAM, "italic", "middle") for i, l in enumerate(ls))
    r = random.Random(6)   # clean rows on the left breaking up towards the right edge
    def noise(w, y, n):
        d = ""
        for i in range(w//10):
            t = i*10/w
            for j in range(n):
                if r.random() > max(0, t-.35)*1.35: d += f"M{i*10+r.uniform(-1, 1)*max(0, t-.35)*16:.0f} {y+j*10+r.uniform(-1, 1)*max(0, t-.35)*16:.0f}h7v7h-7z"
        return f'<path fill="{GARNET}" d="{d}"/>'
    save("quote.svg", svg(W, H, noise(W, 14, 3)+noise(W, 210, 3)+b, Q+" Sam Verma"))
    W, H = 400, 330; ls = wrap(Q, 37, 350, "italic")
    b = "".join(text(26, 92+i*46, l, 37, CREAM, "italic") for i, l in enumerate(ls))
    save("quote-mobile.svg", svg(W, H, noise(W, 14, 3)+noise(W, 292, 3)+b, Q+" Sam Verma"))

ICON = {
 "code": """
....xx....xx....
...xx......xx...
..xx...gg...xx..
.xx....gg....xx.
xx....gg......xx
xx....gg......xx
.xx..gg......xx.
..xx.gg.....xx..
...xx......xx...
....xx....xx....""",
 "wave": """
.......xx.......
...gg..xx.......
...gg..xx..gg...
.x.gg..xx..gg...
.x.gg.gxx..gg.x.
.x.gg.gxx..gg.x.
.x.gg..xx..gg...
...gg..xx..gg...
...gg..xx.......
.......xx.......""",
 "truck": """
xxxxxxxxxx......
xxxxxxxxxx......
xxxxxxxxxx.ggg..
xxxxxxxxxx.g..g.
xxxxxxxxxx.g..gg
xxxxxxxxxx.ggggg
xxxxxxxxxx.ggggg
xx...xxxxxxg...g
..xxx.......xxx.
..xxx.......xxx.""",
 "leaf": """
..........xxxxx.
.......xxxxxxxg.
.....xxxxxxxgxx.
....xxxxxxxgxxx.
...xxxxxxxgxxx..
...xxxxgxgxxxx..
...xxxxxgxxxx...
...xxxxgxxxx....
..g.gxgxxx......
.gg.............""",
 "bank": """
.......xx.......
.....xxxxxx.....
...xxxxxxxxxx...
.xxxxxxxxxxxxxx.
................
..gg...gg...gg..
..gg...gg...gg..
..gg...gg...gg..
................
.xxxxxxxxxxxxxx."""}
PROJECTS = [
 ("codeagent", "CodeAgent", "code", "Answers questions about a codebase and cites the exact lines.", "97%", "of citations check out", SCARLET),
 ("audio", "AST Audio Classifier", "wave", "Names the genre of noisy song mashups, trained on clean stems.", "0.80", "macro F1, 10 genres", "#a30019"),
 ("freight", "Freight Rate Model", "truck", "Prices loads two months ahead, even in cities it never saw.", "2.2%", "average backtest error", GARNET),
 ("leaf", "Leaf Super-Resolution", "leaf", "Rebuilds blurred crop photos with a GAN built from scratch.", "4x", "upscale, 32 to 128 px", "#720011"),
 ("banking", "Retail Banking Analytics", "bank", "Finds who leaves a bank, and who says yes to a campaign.", "0.84", "ROC-AUC on churn", OX)]
def projects():
    for slug, nm, ic, d, v, l, bg in PROJECTS:
        rows = ICON[ic].strip("\n").split("\n"); t = f"{nm}. {d} {v} {l}."
        W, H = 1000, 136
        b = pixels(rows, 34, 38, 6, {"x": CREAM, "g": GOLD})+text(162, 65, nm, 42, CREAM, "display")+text(162, 102, d, 20.5, BLUSH)
        dg, w = digits(966, 30, v, 5, GOLD, anchor="end"); b += dg
        b += text(966, 102, l, 18.5, CREAM, anchor="end")
        assert 162+width(d, 20.5)+20 < 966-width(l, 18.5), slug
        save(f"project-{slug}.svg", svg(W, H, b, t, bg=bg))
        W = 400; f = 18.5; p, y = para(26, 118, d, f, 350, BLUSH); H = int(y+62)
        b = pixels(rows, 26, 28, 3.4, {"x": CREAM, "g": GOLD})+text(94, 58, nm, min(34, 280/width(nm, 1, "display")), CREAM, "display")+p
        dg, w = digits(26, y+4, v, 3.4, GOLD); b += dg+text(26+w+14, y+28, l, f, CREAM)
        save(f"project-{slug}-mobile.svg", svg(W, H, b, t, bg=bg))

def buttons():
    for slug, t in (("website", "Website"), ("linkedin", "LinkedIn")):
        w = round(width(t, 27, "bold")+64)
        save(f"link-{slug}.svg", svg(w, 62, text(w/2, 40, t, 27, CREAM, "bold", "middle"), t, bg=SCARLET))

if __name__ == "__main__":
    hero(); impact(); timeline(); quote(); projects(); buttons()
