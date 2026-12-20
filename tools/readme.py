"""Writes README.md from the panels.  python tools/readme.py
The panels sit in one paragraph with align="top", so they stack with no gap."""
import re
G = "https://github.com/samvermaaa/"
def pic(n, repo):
    alt = re.search(r"<title>(.*?)</title>", open(f"assets/{n}.svg", encoding="utf8").read())[1].replace('"', "&quot;")
    return f'<a href="{G}{repo}"><picture><source media="(max-width: 900px)" srcset="assets/{n}-mobile.svg"><img src="assets/{n}.svg" width="100%" align="top" alt="{alt}"></picture></a>'
rows = "".join(pic(*r) for r in (("codeagent", "CodeAgent"), ("audio", "dlgenaiproject"), ("freight", "spotter-freight-rate-ml"), ("banking", "Retail-Banking-Analytics-Platform"), ("leaf", "leaf-super-resolution-cgan")))
open("README.md", "w", encoding="utf8", newline="\n").write(f"""<p>{rows}</p>

- [FounderOS]({G}FounderOS) writes and sends sales emails, follows up, and stops when someone replies.
- [Movie sentiment]({G}movie-sentiment-classification) sorts review phrases into negative, neutral and positive.
- [NYC taxi fares]({G}nyc-taxi-fare-prediction) compares seven models at predicting a fare.

[Try CodeAgent live](https://codeagent-app.vercel.app)
""")
