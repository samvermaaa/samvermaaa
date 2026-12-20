"""Draws one panel per repo into assets/.  python src/panels.py
Every number is copied from that repo's README."""
from kit import *

def rows(x, y, w, m, data, n, gap, fmt=str):
    """Comparison strips. data: (label, value, share of the strip lit); the last row is the best result."""
    b = ""; step = w/n
    for j, (label, v, lit) in enumerate(data):
        best = j == len(data)-1; Y = y+j*gap; h = 24 if best else 14; k = round(n*lit)
        b += text(x, Y-22, label, 17, LIT if best else FACE)
        if best: b += glow(x+k*step, Y, 46)
        b += path("".join(f"M{x+i*step:.1f} {Y-4}h1.6v8h-1.6z" for i in range(k, n)), SHADE)
        for i in range(k):
            c = EYE if best else FACE
            b += f'<path class="t" style="animation-delay:{.1*j+i*.012:.2f}s" d="M{x+i*step:.1f} {Y-h/2}h{2.6 if best else 2}v{h}h-{2.6 if best else 2}z" fill="{c}"/>'
        b += text(x+w+(72 if m else 92), Y+(11 if best else 8), v, 34 if best else 24, EYE if best else FACE, "text", "end")
    return b

def leafv(u, v):
    """A drawn leaf on the unit square: brightness 0..1."""
    x, y = u-.5, v-.5; a, c = (x-y)*.7071, (x+y)*.7071      # a runs along the midrib, up to the right
    w = .27*max(0, 1-(a/.6)**2)**.8
    if abs(c) > w: return 0 if not (a < -.5 and a > -.6 and abs(c) < .02) else .45
    if abs(c) < .018: return 1
    vein = abs((a+abs(c)*.8)*6 % 1-.5); return .85 if vein < .11 else .26+.2*(c < 0)+.22*(1-abs(c)/w)
def leaf(x, y, w, m):
    S = 140 if m else 170; x2 = x+w+(72 if m else 92)-S; b = glow(x2+S/2, y+S/2, S*.5)
    def grid(gx, n, cls=""):
        c = S/n; out = {}; gap = .5 if n > 20 else 1.2
        for j in range(n):
            for i in range(n):
                v = sum(leafv((i+(a+.5)/5)/n, (j+(e+.5)/5)/n) for a in range(5) for e in range(5))/25; t = min(round(v*5), 4 if n < 20 else 5)
                if t: out.setdefault(t, []).append(f"M{gx+i*c:.1f} {y+j*c:.1f}h{c-gap:.1f}v{c-gap:.1f}h{gap-c:.1f}z")
        return f'<g class="{cls}">'+"".join(path("".join(d), ("", SEAM, SHADE, "#6c8d58", LIT, EYE)[t]) for t, d in sorted(out.items()))+"</g>"
    b += grid(x, 12)+grid(x2, 48, "hi")
    return b+text(x, y+S+26, "32 px in", 17)+text(x2, y+S+26, "128 px out", 17, EYE)+text(x, y+S+50, "Illustration, not model output", 15)

P = [  # file, name, what it does, what is measured, graph, alt text
 ("codeagent", "CodeAgent", "Answers questions about a codebase and cites the exact lines.", "Right file in the first ten results, on 50 test questions",
  lambda *a: rows(*a, [("First version", "40%", .4), ("Now", "98%", .98)], 50, 74), 2, "The right file is in the first ten results for 98% of 50 test questions, up from 40% in the first version."),
 ("audio", "Music genre classifier", "Names the genre of noisy song mashups.", "Validation F1 score, out of 1",
  lambda *a: rows(*a, [("CNN from scratch", "0.25", .2472), ("GRU from scratch", "0.41", .4109), ("Fine-tuned audio transformer", "0.88", .8762)], 50, 68), 3, "Validation F1: CNN 0.25, GRU 0.41, fine-tuned audio transformer 0.88."),
 ("freight", "Freight rate model", "Prices truck loads two months ahead.", "Average error in backtests, lower is better",
  lambda *a: rows(*a, [("All columns", "2.9%", 2.88/3), ("Without the market index", "2.4%", 2.44/3), ("Lanes and market, final", "2.2%", 2.2/3)], 50, 68), 3, "Average backtest error: 2.9% with all columns, 2.4% without the market index, 2.2% for the final model."),
 ("banking", "Retail banking analytics", "Finds which clients say yes to a bank's offer.", "Share of clients who said yes",
  lambda *a: rows(*a, [("Never contacted before", "9%", .093), ("Contacted before", "64%", .638)], 50, 74), 2, "64% of clients contacted before said yes to the offer, against 9% of those never contacted."),
 ("leaf", "Leaf super-resolution", "Rebuilds degraded crop photos at four times the size.", "A conditional GAN trained from scratch", leaf, 0, "Rebuilds crop photos from 32 to 128 pixels with a conditional GAN. The leaf shown is an illustration, not model output."),
]
def panel(i, m):
    f, name, what, measure, graph, n, alt = P[i]; W = 390 if m else 880; x0 = 24 if m else 44; gap = 74 if n == 2 else 68
    y = 54 if m else 62; b = text(x0, y, name, 30 if m else 32, LIT); y += 32
    for l in wrap(what, 18, 342 if m else 290): b += text(x0, y, l, 18); y += 25
    gx, gw = (x0, 270) if m else (400, 344)
    if m: y += 12
    else: y += 12; gy = 62
    for l in wrap(measure, 16, 342 if m else 290): b += text(x0, y, l, 16, FACE, "text"); y += 22
    if m: gy = y+(44 if n else 14)
    else: gy = 74 if n else 36
    H = gy+((n-1)*gap+(62 if n == 2 else 54) if n else (140 if m else 170)+82)
    return svg(W, round(H), b+graph(gx, gy, gw, m), f"{name}. {alt}", i > 0)
if __name__ == "__main__":
    for i, p in enumerate(P):
        save(p[0]+".svg", panel(i, False)); save(p[0]+"-mobile.svg", panel(i, True))
