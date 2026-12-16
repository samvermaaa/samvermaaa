"""Bake Newsreader (SIL OFL) into outline data, so the SVGs need no font at render time.
Usage: python tools/bake_glyphs.py <newsreader.woff2> <newsreader-italic.woff2>   (needs fonttools, brotli, uharfbuzz)"""
import io, json, sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import uharfbuzz as hb

CHARS = [chr(c) for c in range(32, 127)] + list("“”‘’–…×")
STYLES = {"display": (1, 72, 600), "text": (1, 14, 500), "bold": (1, 14, 700), "italic": (2, 40, 500)}
out = {}
for name, (arg, opsz, wght) in STYLES.items():
    f = TTFont(sys.argv[arg]); f = instantiateVariableFont(f, {"opsz": opsz, "wght": wght})
    f.flavor = None; b = io.BytesIO(); f.save(b)
    upm, cmap, gs = f["head"].unitsPerEm, f.getBestCmap(), f.getGlyphSet()
    k = 1000 / upm; glyphs = {}
    for c in CHARS:
        if ord(c) not in cmap: print(name, "missing", c); continue
        g = gs[cmap[ord(c)]]; p = SVGPathPen(gs, ntos=lambda v: str(round(v)))
        g.draw(TransformPen(p, (k, 0, 0, -k, 0, 0)))
        glyphs[c] = [round(g.width * k), p.getCommands()]
    face = hb.Face(b.getvalue()); font = hb.Font(face); kern = {}
    def adv(s):
        buf = hb.Buffer(); buf.add_str(s); buf.guess_segment_properties()
        hb.shape(font, buf, {"kern": True, "liga": False, "calt": False}); return sum(p.x_advance for p in buf.glyph_positions)
    one = {c: adv(c) for c in glyphs}
    for a in glyphs:
        for c in glyphs:
            d = round((adv(a + c) - one[a] - one[c]) * k)
            if abs(d) > 3: kern[a + c] = d
    out[name] = {"glyphs": glyphs, "kern": kern}; print(name, len(glyphs), "glyphs", len(kern), "kerns")
json.dump(out, open("src/glyphs.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
