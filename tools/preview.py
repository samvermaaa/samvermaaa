"""Renders README.md through GitHub's own Markdown API into preview/light.html and dark.html."""
import json, os, urllib.request
md = open("README.md", encoding="utf8").read()
rq = urllib.request.Request("https://api.github.com/markdown", json.dumps({"text": md, "mode": "gfm", "context": "samvermaaa/CodeAgent"}).encode(), {"User-Agent": "x", "Content-Type": "application/json"})
body = urllib.request.urlopen(rq).read().decode(); os.makedirs("preview", exist_ok=True)
for t, bg, fg, br, a in (("light", "#fff", "#1f2328", "#d1d9e0", "#0969da"), ("dark", "#0d1117", "#f0f6fc", "#3d444d", "#4493f8")):
    open(f"preview/{t}.html", "w", encoding="utf8").write(f'''<!doctype html><meta charset=utf8><meta name=viewport content="width=device-width"><base href="../"><style>body{{margin:0;background:{bg};color:{fg};font:16px/1.5 -apple-system,"Segoe UI",sans-serif}}
main{{max-width:846px;margin:24px auto;border:1px solid {br};border-radius:6px;padding:24px}}@media(max-width:900px){{main{{margin:8px;padding:16px}}}}img{{max-width:100%;box-sizing:content-box}}a{{color:{a}}}p{{margin:0 0 16px}}h3{{font-size:1.25em;margin:24px 0 16px;line-height:1.25}}</style><main>{body}</main>''')
fr = "".join(f'<figure><figcaption>{l}</figcaption><iframe src="{t}.html" width="{w}"></iframe></figure>' for l, t, w in (("Dark", "dark", 930), ("Light", "light", 930), ("Phone, dark", "dark", 390), ("Phone, light", "light", 390)))
open("preview/index.html", "w", encoding="utf8").write("<!doctype html><title>Profile preview</title><style>body{margin:24px;display:flex;gap:24px;background:#666;color:#fff;font:600 16px system-ui}figure{margin:0}iframe{border:0;height:5300px;margin-top:8px}</style>"+fr)
