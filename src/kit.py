"""Small SVG kit: outlined text and one quiet entrance. Standard library only.
Every colour is sampled from the profile picture."""
import json, os, html
HERE = os.path.dirname(os.path.abspath(__file__))
GLYPHS = json.load(open(os.path.join(HERE, "glyphs.json"), encoding="utf8"))
# headset, the face's seams and shadow, the face, its lit edge, the eyes
BLACK, SEAM, SHADE, FACE, LIT, EYE = "#01030d", "#28471d", "#476533", "#86a86c", "#97ad7e", "#f5fb8d"

def width(s, size, style="text"):
    g = GLYPHS[style]; k = size/1000
    return sum(g["glyphs"][c][0] for c in s)*k + sum(g["kern"].get(a+b, 0) for a, b in zip(s, s[1:]))*k
def text(x, y, s, size, fill=FACE, style="text", anchor="start"):
    s = str(s); g = GLYPHS[style]; k = size/1000
    x -= {"end": 1, "middle": .5}.get(anchor, 0)*width(s, size, style); out, pen = "", 0
    for i, c in enumerate(s):
        adv, d = g["glyphs"][c]
        if d: out += f'<path transform="translate({pen})" d="{d}"/>'
        pen += adv + g["kern"].get(s[i:i+2], 0)
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.4f})" fill="{fill}">{out}</g>'
def wrap(s, size, maxw):
    lines, cur = [], ""
    for w in s.split():
        t = (cur+" "+w).strip()
        if width(t, size) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    return lines+[cur]
def path(d, fill, extra=""): return f'<path d="{d}" fill="{fill}" {extra}/>'
def glow(x, y, r): return f'<circle class="glow" cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="url(#g)"/>'

# Marks arrive once, left to right, and stay. Only the glow behind the best result keeps breathing.
CSS = ("@keyframes t{from{opacity:0;transform:scaleY(.4)}}.t{transform-box:fill-box;transform-origin:center;animation:t .5s cubic-bezier(.23,1,.32,1) backwards}"
  "@keyframes glow{50%{opacity:.45}}.glow{animation:glow 6s ease-in-out infinite}"
  "@keyframes hi{from{clip-path:inset(0 100% 0 0)}}.hi{animation:hi 1.4s cubic-bezier(.77,0,.175,1) .2s backwards}"
  "@media(prefers-reduced-motion:reduce){*{animation:none!important}}")
def svg(W, H, body, title, rule):
    t = html.escape(title)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice" role="img" aria-label="{t}"><title>{t}</title><style>{CSS}</style>'
      f'<defs><radialGradient id="g"><stop offset="0" stop-color="{EYE}" stop-opacity=".34"/><stop offset="1" stop-color="{EYE}" stop-opacity="0"/></radialGradient></defs>'
      f'<rect x="-9" y="-9" width="{W+18}" height="{H+18}" fill="{BLACK}"/>{body}'+(f'<rect width="{W}" height="1.5" fill="{SEAM}"/>' if rule else "")+"</svg>")
def save(name, s):
    open(os.path.join(HERE, "..", "assets", name), "w", encoding="utf8", newline="\n").write(s); print(name, len(s)//1024, "KB")
