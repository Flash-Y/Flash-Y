import json, os, random, urllib.request
from html import escape
from pathlib import Path
from PIL import Image, ImageEnhance

USER = "Flash-Y"
A = Path(__file__).resolve().parent.parent / "assets"
BG, PANEL, LINE, TEXT, DIM, PINK = "#0d1117", "#161b22", "#30363d", "#e6edf3", "#8b949e", "#f2a7b5"

def api(url, body=None):
    head = {"User-Agent": USER}
    if os.getenv("GH_TOKEN"): head["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    req = urllib.request.Request(url, json.dumps(body).encode() if body else None, head)
    try:
        return json.load(urllib.request.urlopen(req, timeout=20))
    except Exception as e:
        print("skipped", url, e)

def t(x, y, s, size=14, fill=TEXT, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{escape(str(s))}</text>'

def save(name, w, h, body, css=""):
    (A / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="ui-monospace,Consolas,monospace">'
        f'<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
        f'<rect width="{w}" height="{h}" rx="12" fill="{BG}" stroke="{LINE}"/>{body}</svg>')

user = api(f"https://api.github.com/users/{USER}") or {}
repos = api(f"https://api.github.com/users/{USER}/repos?per_page=100") or []
q = 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}'
g = api("https://api.github.com/graphql", {"query": q, "variables": {"u": USER}}) if os.getenv("GH_TOKEN") else None
cal = g["data"]["user"]["contributionsCollection"]["contributionCalendar"] if g and g.get("data") else None

# profile card with colored ASCII portrait
im = Image.open(A / "avatar.jpg").convert("RGB").crop((60, 0, 680, 620)).resize((112, 74))
im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.3)).enhance(1.35)
b = ""
for y in range(74):
    row = ""
    for x in range(112):
        # fade the background so the face stands out
        d = ((x - 56) / 52) ** 2 + ((y - 40) / 46) ** 2
        f = 1 if d < .75 else max(.15, 1 - (d - .75) * 2.2)
        r, gr, bl = im.getpixel((x, y))
        if max(r, gr, bl) < 130: r, gr, bl = r + 25, gr + 15, bl + 45
        row += f'<tspan x="{24+x*3.8:.1f}" fill="#{int(r*f):02x}{int(gr*f):02x}{int(min(bl,255)*f):02x}">{"#" if (x+y)%2 else "@"}</tspan>'
    b += f'<text y="{24 + y * 5.1:.1f}" font-size="6.2" font-weight="bold">{row}</text>'
b += t(480, 80, "Flash-Y", 40, PINK, 'font-weight="bold"') + t(480, 110, "I build apps and web applications", 15)
rows = [("Into", "Web development"), ("Learning", "Godot and GDScript"), ("Next", "Backend"), ("Off-screen", "3D design, video editing")]
if user:
    rows += [("Repos", user["public_repos"]), ("Followers", user["followers"]), ("Stars", sum(r["stargazers_count"] for r in repos))]
if cal: rows.append(("Contributions", cal["totalContributions"]))
for i, (k, v) in enumerate(rows):
    y = 154 + i * 29
    b += t(480, y, k, 14, DIM) + t(610, y, v)
save("profile-card.svg", 900, 420, b)

# scrolling skills
skills = ["JavaScript", "React", "Python", "GDScript", "HTML", "CSS", "Vite"]
chips, x = "", 0
for s in skills:
    w = len(s) * 10 + 36
    chips += f'<rect x="{x}" y="14" width="{w}" height="36" rx="18" fill="{PANEL}" stroke="{LINE}"/>' + t(x + 18, 37, s, 16, PINK)
    x += w + 16
save("skills.svg", 900, 64, f'<g class="m">{chips}<g transform="translate({x})">{chips}</g><g transform="translate({x*2})">{chips}</g></g>',
     f'.m{{animation:m 20s linear infinite}}@keyframes m{{to{{transform:translateX(-{x}px)}}}}')

# terminal
lines = [("$ whoami", PINK), ("I like web development and building apps.", TEXT), ("$ cat learning.txt", PINK),
         ("Godot and GDScript. Backend is what I want to learn next.", TEXT), ("$ ls hobbies/", PINK), ("3d-design/   video-editing/", TEXT)]
b = "".join(f'<circle cx="{24+i*20}" cy="22" r="6" fill="{c}"/>' for i, c in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]))
b += "".join(t(24, 66 + i * 30, s, 16, c, f'class="l" style="animation-delay:{i*.6}s"') for i, (s, c) in enumerate(lines))
save("about.svg", 900, 240, b, ".l{animation:f .4s both}@keyframes f{from{opacity:0}}")

# project cards
for slug, a, c, tech in [("KAFE", "Coffee shop", "website", "HTML, CSS, JavaScript"), ("Note", "Notes app", "add and delete notes", "React, Vite"), ("Prop-s", "Job card UI", "practicing props", "React, Vite")]:
    save(f"repo-{slug}.svg", 290, 140, t(20, 38, slug, 20, PINK, 'font-weight="bold"') + t(20, 68, a) + t(20, 88, c) + t(20, 118, tech, 12, DIM))

# contribution grid
weeks = cal["weeks"] if cal else [{"contributionDays": [{"contributionCount": 0}] * 7}] * 53
b = ""
for i, wk in enumerate(weeks[-53:]):
    for j, d in enumerate(wk["contributionDays"]):
        n = d["contributionCount"]
        c = PANEL if not n else ["#5c3341", "#94506a", "#c9718c", PINK][min(3, n // 3)]
        b += f'<rect x="{19+i*16.3:.1f}" y="{18+j*16}" width="13" height="13" rx="3" fill="{c}"/>'
save("contrib.svg", 900, 146, b)

# footer: falling petals, no text
random.seed(4)
b = ""
for i in range(34):
    b += (f'<g transform="translate({random.randint(10,890)})"><path class="p" d="M0 0q9-7 14 2q-6 9-14-2z" fill="{PINK}" opacity="{random.uniform(.35,.9):.2f}" '
          f'style="animation-duration:{random.uniform(5,11):.1f}s;animation-delay:-{random.uniform(0,11):.1f}s"/></g>')
save("footer.svg", 900, 200, b, ".p{animation:d linear infinite}@keyframes d{from{transform:translate(0,-20px) rotate(0)}to{transform:translate(50px,220px) rotate(360deg)}}")
