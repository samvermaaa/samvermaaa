"""Small SVG kit: outlined text, pixel digits, sprites and panels. Standard library only."""
import json, os, html
HERE = os.path.dirname(os.path.abspath(__file__))
GLYPHS = json.load(open(os.path.join(HERE, "glyphs.json"), encoding="utf8"))
SPRITES = json.load(open(os.path.join(HERE, "sprites.json"), encoding="utf8"))
# Scarlet Social Club's palette
INK, OX, GARNET, SCARLET, CREAM, BLUSH = "#2a0007", "#5a000e", "#8e0015", "#b6001c", "#fffaca", "#fad7dc"
GOLD, EMBER, ROSE = "#ffd27a", "#ff7a45", "#e893a0"

def width(s, size, style="text"):
    g = GLYPHS[style]; k = size/1000
    return sum(g["glyphs"][c][0] for c in s)*k + sum(g["kern"].get(a+b, 0) for a, b in zip(s, s[1:]))*k

def text(x, y, s, size, fill=CREAM, style="text", anchor="start", extra=""):
    g = GLYPHS[style]; w = width(s, size, style); k = size/1000
    if anchor == "end": x -= w
    if anchor == "middle": x -= w/2
    out, pen = [], 0
    for i, c in enumerate(s):
        adv, d = g["glyphs"][c]
        if d: out.append(f'<path transform="translate({pen})" d="{d}"/>')
        pen += adv + (g["kern"].get(s[i:i+2], 0))
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.4f})" fill="{fill}" {extra}>{"".join(out)}</g>'

def wrap(s, size, maxw, style="text"):
    lines, cur = [], ""
    for w in s.split():
        t = (cur+" "+w).strip()
        if width(t, size, style) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    return lines+[cur]

def para(x, y, s, size, maxw, fill=CREAM, style="text", lead=1.32, anchor="start"):
    ls = wrap(s, size, maxw, style)
    return "".join(text(x, y+i*size*lead, l, size, fill, style, anchor) for i, l in enumerate(ls)), y+len(ls)*size*lead

D = {"0": "XXXXXX XX..XX XX..XX XX..XX XX..XX XX..XX XX..XX XX..XX XXXXXX", "1": ".XX XXX XXX .XX .XX .XX .XX .XX .XX",
 "2": "XXXXXX XXXXXX ....XX ....XX XXXXXX XX.... XX.... XXXXXX XXXXXX", "3": "XXXXXX XXXXXX ....XX ....XX .XXXXX ....XX ....XX XXXXXX XXXXXX",
 "4": "XX..XX XX..XX XX..XX XX..XX XXXXXX XXXXXX ....XX ....XX ....XX", "5": "XXXXXX XXXXXX XX.... XX.... XXXXXX ....XX ....XX XXXXXX XXXXXX",
 "6": "XXXXXX XXXXXX XX.... XX.... XXXXXX XX..XX XX..XX XXXXXX XXXXXX", "7": "XXXXXX XXXXXX ....XX ....XX ...XX. ...XX. ..XX.. ..XX.. ..XX..",
 "8": "XXXXXX XX..XX XX..XX XX..XX XXXXXX XX..XX XX..XX XX..XX XXXXXX", "9": "XXXXXX XXXXXX XX..XX XX..XX XXXXXX ....XX ....XX XXXXXX XXXXXX",
 ".": ".. .. .. .. .. .. .. XX XX", "+": "...... ...... ..XX.. ..XX.. XXXXXX XXXXXX ..XX.. ..XX.. ......", "x": "...... ...... ...... XX..XX .XXXX. ..XX.. .XXXX. XX..XX ......", "%": "XX...X XX..XX ...XX. ...XX. ..XX.. .XX... .XX... XX..XX X...XX"}
def digits(x, y, s, px, fill=CREAM, shadow=None, anchor="start"):
    """Pixel numerals, 9 px tall; x,y is the top left. Returns (svg, width)."""
    d, pen = "", 0
    for c in str(s):
        rows = D[c].split()
        for j, r in enumerate(rows):
            for i, v in enumerate(r):
                if v == "X": d += f"M{pen+i} {j}h1v1h-1z"
        pen += len(rows[0])+1
    w = (pen-1)*px
    if anchor == "middle": x -= w/2
    if anchor == "end": x -= w
    sh = f'<path transform="translate(.5 .5)" d="{d}" fill="{shadow}"/>' if shadow else ""
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({px})" shape-rendering="crispEdges">{sh}<path d="{d}" fill="{fill}"/></g>', w

def sprite(name, x, y, px, cls="", flip=0):
    t = f"translate({x+(flip*px if flip else 0)} {y}) scale({-px if flip else px} {px})"
    return f'<g transform="{t}"><g class="{cls}" shape-rendering="crispEdges">'+"".join(f'<path fill="{c}" d="{d}"/>' for c, d in SPRITES[name].items())+"</g></g>"

def pixels(rows, x, y, px, colours):
    out = {}
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c in colours: out.setdefault(colours[c], []).append(f"M{i} {j}h1v1h-1z")
    return f'<g transform="translate({x} {y}) scale({px})" shape-rendering="crispEdges">'+"".join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in out.items())+"</g>"

def notch(w, h, s=7):
    """Rectangle with stepped, pixel-cut corners."""
    a, b = s, 2*s
    return (f"M{b} 0H{w-b}V{a}H{w-a}V{b}H{w}V{h-b}H{w-a}V{h-a}H{w-b}V{h}H{b}V{h-a}H{a}V{h-b}H0V{b}H{a}V{a}H{b}z")

def svg(w, h, body, title, bg=SCARLET, css="", defs="", fill_bg=True):
    bgp = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if fill_bg else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{html.escape(title)}">'
            f'<title>{html.escape(title)}</title><style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'<defs><clipPath id="c"><path d="{notch(w, h)}"/></clipPath>{defs}</defs><g clip-path="url(#c)">{bgp}{body}</g></svg>')

def save(name, s):
    p = os.path.join(HERE, "..", "assets", name)
    open(p, "w", encoding="utf8", newline="\n").write(s); print(name, len(s)//1024, "KB")
