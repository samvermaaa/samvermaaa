"""Bake Roboto Condensed (SIL OFL) into outline data, so the SVGs need no font at render time.
Usage: python tools/bake_glyphs.py <RobotoCondensed[wght].ttf>   (needs fonttools, uharfbuzz)"""
import io, json, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.varLib.instancer import instantiateVariableFont
import uharfbuzz as hb
CHARS = [chr(c) for c in range(32, 127)] + list("“”‘’–×")
out = {}
for name, wt in (("thin", 250), ("text", 430), ("bold", 700)):
    f = instantiateVariableFont(TTFont(sys.argv[1]), {"wght": wt}); buf = io.BytesIO(); f.save(buf); cmap, gs, k = f.getBestCmap(), f.getGlyphSet(), 1000/f["head"].unitsPerEm
    font = hb.Font(hb.Face(buf.getvalue())); glyphs = {}; kern = {}
    for c in CHARS:
        g = gs[cmap[ord(c)]]; p = SVGPathPen(gs, ntos=lambda v: str(round(v)))
        g.draw(TransformPen(p, (k, 0, 0, -k, 0, 0))); glyphs[c] = [round(g.width*k), p.getCommands()]
    def adv(s):
        b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(font, b, {"kern": True, "liga": False, "calt": False})
        return sum(p.x_advance for p in b.glyph_positions)
    one = {c: adv(c) for c in glyphs}
    for a in glyphs:
        for c in glyphs:
            d = round((adv(a+c)-one[a]-one[c])*k)
            if abs(d) > 3: kern[a+c] = d
    out[name] = {"glyphs": glyphs, "kern": kern}; print(name, len(glyphs), len(kern))
json.dump(out, open("src/glyphs.json", "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
