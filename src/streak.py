"""Draws assets/streak.svg and streak-mobile.svg from real commits.  python src/streak.py
Counts commits on the default branch of my public, non-fork repos, by date in India.
SKIP lists repos left out of the count."""
import json, os, sys, urllib.error, urllib.request
from datetime import datetime, timedelta, timezone, date
from kit import *
from panels import flame, FLICK

USER = "samvermaaa"
AUTHORS = {"samvermaaa", "23f3003600-stack"}   # second one: IIT Madras student account
SKIP = {"demo"}
IST = timezone(timedelta(hours=5, minutes=30))

def api(path):
    h = {"User-Agent": "profile-streak", "Accept": "application/vnd.github+json"}
    if os.environ.get("GITHUB_TOKEN"): h["Authorization"] = "Bearer "+os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request("https://api.github.com"+path, headers=h), timeout=30) as r: return json.load(r)

def commit_days(since):
    days, page = {}, 1
    repos = []
    while True:
        j = api(f"/users/{USER}/repos?per_page=100&page={page}"); repos += j; page += 1
        if len(j) < 100: break
    for r in repos:
        if r["fork"] or r["name"] in SKIP: continue
        page = 1
        while True:
            try: j = api(f"/repos/{USER}/{r['name']}/commits?per_page=100&page={page}&since={since.isoformat()}T00:00:00Z")
            except urllib.error.HTTPError as e:
                if e.code == 409: break   # empty repo
                raise
            for c in j:
                if (c["author"] or {}).get("login") in AUTHORS:
                    d = datetime.fromisoformat(c["commit"]["author"]["date"].replace("Z", "+00:00")).astimezone(IST).date()
                    days[d] = days.get(d, 0)+1
            page += 1
            if len(j) < 100: break
    return days

def stats(days, today):
    """current: run ending today, or yesterday if today has no commit yet. longest: best run in the window."""
    cur, d = 0, today if days.get(today) else today-timedelta(1)
    while days.get(d): cur += 1; d -= timedelta(1)
    best = run = 0; prev = None
    for d in sorted(days):
        run = run+1 if prev and d-prev == timedelta(1) else 1
        best, prev = max(best, run), d
    return cur, best, len(days)

FL = """..g....
..gg...
.ggo.g.
.gooogg
ggorrog
gorrrog
gorcrog
.orccr.
..rcc..""".split("\n")
def week(x, y, days, today, step, px):
    o = ""
    for i in range(7):
        d = today-timedelta(6-i); cx = x+i*step; on = days.get(d)
        o += pixels(FL, cx, y, px, {"g": EMBER, "o": "#ff3d4f", "r": SCARLET, "c": GOLD} if on else dict.fromkeys("gorc", "#f0bcc4"))
        o += text(cx+3.5*px, y+9*px+24, "MTWTFSS"[d.weekday()], 18, SCARLET if d == today else OX, "bold", "middle")
    return o

def render(days, today):
    cur, best, active = stats(days, today); alive = cur > 0
    css = FLICK+("@keyframes burn{0%,30%{transform:scale(0)}38%,80%{transform:scale(1)}90%,100%{transform:scale(1,0)}}.burn{animation:burn 5s infinite}" if alive else "")
    css += "@keyframes z{0%{opacity:0;transform:translate(0,8px)}30%{opacity:1}100%{opacity:0;transform:translate(-14px,-26px)}}.z{animation:z 4s infinite}.z2{animation-delay:-1.3s}.z3{animation-delay:-2.6s}@keyframes br{50%{transform:translateY(.6px)}}.br{animation:br 4s ease-in-out infinite}"
    unit = "day streak"; state = "The fire is lit." if alive else "Asleep until the next commit."
    alt = f"Dragon streak tracker. Current streak: {cur} days. Longest: {best} days. Active days in the past year: {active}. Updated {today:%d %b %Y}."
    def dragon(x, y, px):
        if alive: return flame(x+15*px, y+26.5*px, px, 24, 6)+sprite("awake", x, y, px)
        z = ["XXXXX", "...X.", "..X..", ".X...", "XXXXX"]
        zz = "".join(f'<g class="z z{i+1}">{pixels(z, x+(10-i*7)*px, y+(36-i*10)*px, px*(1-.16*(2-i)), {"X": SCARLET})}</g>' for i in range(3))
        return sprite("asleep", x, y, px, "br")+zz
    small = f"Commits to my public repos in the past year, updated {today.day} {today:%b %Y}"
    floor = lambda W, y, h: f'<rect y="{y}" width="{W}" height="{h}" fill="{ROSE}"/><rect y="{y}" width="{W}" height="5" fill="#d9707f"/>'
    pair = lambda x, y, v, l, f: (lambda n, w: n+text(x+w+12, y+25, l, f, OX))(*digits(x, y, v, 3.4, SCARLET))
    W, H = 1000, 370
    n, w = digits(470, 44, cur, 12, SCARLET, ROSE)
    b = floor(W, 312, 58)+(dragon(84, 60, 4) if alive else dragon(46, 12, 4.6))+n+text(470+w+26, 96, unit, 50, OX, "display")+text(470+w+28, 134, state, 22, GARNET)
    b += week(470, 182, days, today, 46, 4.4)+pair(806, 184, best, "longest", 21)+pair(806, 228, active, "days active", 21)
    b += text(34, 349, small, 19.5, OX)
    save("streak.svg", svg(W, H, b, alt, bg=BLUSH, css=css))
    W, H = 400, 610; n, w = digits(26, 262, cur, 9.5, SCARLET, ROSE)
    b = floor(W, 206, 22)+dragon(96 if alive else 52, 16 if alive else 24, 3)+n
    b += text(26+w+20, 306, unit, 42, OX, "display")+text(26+w+21, 340, state, 18.5, GARNET)
    b += week(26, 378, days, today, 51, 4.6)+pair(26, 482, best, "longest", 19.5)+pair(196, 482, active, "days active", 19.5)
    b += floor(W, 540, 70)+text(26, 568, "Public repos, past year,", 18.5, OX)+text(26, 593, f"updated {today.day} {today:%b %Y}", 18.5, OX)
    save("streak-mobile.svg", svg(W, H, b, alt, bg=BLUSH, css=css))

if __name__ == "__main__":
    today = datetime.now(IST).date(); days = commit_days(today-timedelta(365))
    if not days: sys.exit("No commits found; keeping the old card.")
    print({str(k): v for k, v in sorted(days.items())}); print("current, longest, active:", stats(days, today))
    render(days, today)
