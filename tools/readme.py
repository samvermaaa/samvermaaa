"""Writes README.md from the panels' alt texts.  python tools/readme.py"""
import re, sys, html
sys.path.insert(0, "src"); from panels import PROJECTS
def pic(n, link):
    alt = re.search(r"<title>(.*?)</title>", open(f"assets/{n}.svg", encoding="utf8").read())[1].replace('"', "&quot;")
    if n == "streak": alt = "A dragon that breathes fire while my commit streak is alive and sleeps when it is not, with my current streak, longest streak and active days"
    p = f'<picture><source media="(max-width: 900px)" srcset="assets/{n}-mobile.svg"><img src="assets/{n}.svg" width="100%" alt="{alt}"></picture>'
    return f'<a href="{link}">{p}</a>'
G = "https://github.com/samvermaaa/"
L = {"codeagent": G+"CodeAgent", "audio": "https://huggingface.co/spaces/samverma/AST_audio_classification_model", "freight": G+"spotter-freight-rate-ml", "leaf": G+"leaf-super-resolution-cgan", "banking": G+"Retail-Banking-Analytics-Platform"}
SITE, LI = "https://sam-verma-portfolio.vercel.app", "https://www.linkedin.com/in/sam-verma-55425a287"
btn = lambda n, u, t: f'<a href="{u}"><img src="assets/link-{n}.svg" height="46" alt="{t}"></a>'
out = f"""{pic("hero", SITE)}

<p align="center">
{btn("website", SITE, "My website")} {btn("linkedin", LI, "My LinkedIn")}
</p>

### Streak

{pic("streak", "https://github.com/samvermaaa?tab=repositories")}

### Impact

{pic("impact", SITE)}

### AI projects

""" + "\n\n".join(pic("project-"+p[0], L[p[0]]) for p in PROJECTS) + f"""

Try them live: [CodeAgent](https://codeagent-app.vercel.app) and the [audio classifier](https://huggingface.co/spaces/samverma/AST_audio_classification_model) ([code]({G}dlgenaiproject)).

### Experience

{pic("timeline", LI)}

{pic("quote", SITE)}

I also design and build websites: [Scarlet Social Club](https://scarletsocialclub.in), [Drift Studios](https://www.driftstudios.co) and [Xlides](https://xlides.com).
"""
open("README.md", "w", encoding="utf8", newline="\n").write(out)
