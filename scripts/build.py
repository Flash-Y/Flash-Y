import json, os, random, urllib.request
from html import escape
from pathlib import Path
from PIL import Image, ImageEnhance

USER = "Flash-Y"
A = Path(__file__).resolve().parent.parent / "assets"
BG, PANEL, LINE, TEXT, DIM, PINK = "#262626", "#333333", "#454545", "#d6d4d0", "#8f8d89", "#d8a0a4"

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

def save(name, w, h, body, css="", bg=BG):
    (A / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="Helvetica,Arial,sans-serif">'
        f'<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
        f'<rect width="{w}" height="{h}" rx="12" fill="{bg}"/>{body}</svg>')

user = api(f"https://api.github.com/users/{USER}") or {}
repos = api(f"https://api.github.com/users/{USER}/repos?per_page=100") or []
q = 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}}}'
g = api("https://api.github.com/graphql", {"query": q, "variables": {"u": USER}}) if os.getenv("GH_TOKEN") else None
cal = g["data"]["user"]["contributionsCollection"]["contributionCalendar"] if g and g.get("data") else None

# profile card: name and stats left, ASCII portrait bleeding off the right
INK, SOFT = "#2a2230", "#5d5263"
im = Image.open(A / "avatar-cut.png").convert("RGBA").resize((112, 94))
b = ""
for y in range(94):
    row = ""
    for x in range(112):
        r, gr, bl, al = im.getpixel((x, y))
        if al < 128: continue
        lum = (r * 3 + gr * 6 + bl) / 2550
        ch = "@%#MW8ZOXzcx+=-;:"[min(16, int(lum * 17))]
        row += f'<tspan x="{464 + x * 3.0:.1f}" fill="#{int(r*.7):02x}{int(gr*.68):02x}{int(bl*.72):02x}">{ch}</tspan>'
    b += f'<text class="r" style="animation-delay:{y * .025:.2f}s" y="{9 + y * 3.65:.1f}" font-family="monospace" font-size="4.6" font-weight="bold">{row}</text>'
import base64, io
buf = io.BytesIO()
Image.open(A / "avatar-cut.png").convert("RGBA").resize((672, 672)).save(buf, "PNG", optimize=True)
uri = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
b = f'<image class="h" href="{uri}" x="464" y="6" width="336" height="343" preserveAspectRatio="none" opacity=".45"/>' + b
b += t(38, 46, "\u2726", 24, "#9a5f72") + t(70, 45, "@" + USER, 15, SOFT)
b += t(36, 118, "Flash-Y", 58, INK, 'font-family="Georgia,serif"') + t(38, 147, "Web and app developer", 15, INK)
b += f'<path d="M38 180H436" stroke="#b3a6ae"/>'
stats = [(user.get("public_repos", 4), "REPOS"), (user.get("followers", 4), "FOLLOWERS"), (cal["totalContributions"] if cal else "-", "CONTRIBUTIONS / YR")]
for x, (v, k) in zip((38, 140, 272), stats):
    b += t(x, 228, v, 26, INK) + t(x, 250, k, 11, SOFT, 'letter-spacing="1"')
save("profile-card.svg", 800, 350, b, css=".h{animation:r 1.2s 1.4s both}.r{animation:r .5s both}@keyframes r{from{opacity:0}}", bg="#dbd3d5")

# scrolling skills with logos
icons = json.loads((Path(__file__).parent / "icons.json").read_text())
skills = list(icons)
W = len(skills) * 140
C = "#8f8d89"
one = "".join(f'<g transform="translate({i*140+10} 14)"><path d="{icons[n][0]}" fill="{C}"/>' + t(34, 18, n, 15, C) + "</g>" for i, n in enumerate(skills))
save("skills.svg", 800, 52, f'<g class="m">{one}<g transform="translate({W})">{one}</g></g>',
     f".m{{animation:m 22s linear infinite}}@keyframes m{{to{{transform:translateX(-{W}px)}}}}", bg="none")
for num, slug, label in [("01", "skills", "SKILLS"), ("02", "about", "ABOUT ME"), ("03", "projects", "PROJECTS"), ("04", "activity", "ACTIVITY"), ("05", "connect", "CONNECT")]:
    save(f"h-{slug}.svg", 800, 34, f'<text x="0" y="23" font-size="17" font-weight="bold" letter-spacing="2" font-family="monospace" fill="#8f8d89"><tspan fill="#d8a0a4">{num} / </tspan>{label}</text>', bg="none")

rows = [("Background", ["I like web development and building apps", "and web applications."]),
        ("Web and apps", ["I work with JavaScript, React, Vite, HTML,", "CSS and Python."]),
        ("Games", ["I\u2019m learning Godot and GDScript."]),
        ("Hobbies", ["3D design and video editing."]),
        ("Up next", ["I want to learn backend development."])]
mono = 'font-family="monospace"'
b = f'<path d="M0 34H850" stroke="{LINE}"/>' + t(425, 22, "flash-y\\~\\codes\\readme.md", 13, TEXT, mono + ' text-anchor="middle" font-weight="bold"')
b += "".join(f'<circle cx="{776+i*26}" cy="18" r="9" fill="{LINE}"/>' + t(776 + i * 26, 22, c, 12, TEXT, 'text-anchor="middle"') for i, c in enumerate("\u2013\u25a1\u00d7"))
b += (f'<text x="25" y="66" font-size="14" {mono} font-weight="bold"><tspan fill="#a9cf7e">flash-y@linux</tspan><tspan fill="{TEXT}">:</tspan>'
      f'<tspan fill="#8fb4e8">~/codes</tspan><tspan fill="{TEXT}">$</tspan></text>')
todo = [(237, 66, "cat readme.md", TEXT)]
y = 96
for k, ls in rows:
    todo.append((25, y, k, PINK))
    for line in ls:
        todo.append((180, y, line, TEXT)); y += 21
    y += 12
total = sum(len(x[2]) for x in todo) * .035 + 4
css, at = "", .5
for i, (x, ty, s_, col) in enumerate(todo):
    n, w = len(s_), len(s_) * 8.4
    p, q = at / total * 100, (at + n * .035) / total * 100
    at += n * .035
    last = i == len(todo) - 1
    b += (f'<clipPath id="c{i}"><rect class="w{i}" x="{x}" y="{ty-15}" width="{w:.0f}" height="21"/></clipPath>'
          + t(x, ty, s_, 14, col, f'{mono} textLength="{w:.0f}" clip-path="url(#c{i})"' + (' font-weight="bold"' if col == PINK else ''))
          + f'<g class="u{i}" opacity="{int(last)}"><rect class="{"k" if last else ""}" x="{x+w+2:.0f}" y="{ty-13}" width="9" height="17" fill="{TEXT}"/></g>')
    css += (f".w{i}{{transform-box:fill-box;animation:w{i} {total:.1f}s infinite}}@keyframes w{i}{{0%,{p:.2f}%{{transform:scaleX(0);animation-timing-function:steps({n})}}{q:.2f}%,100%{{transform:scaleX(1)}}}}"
            f".u{i}{{animation:u{i} {total:.1f}s infinite}}@keyframes u{i}{{0%{{opacity:0;transform:translateX(-{w:.0f}px)}}{p:.2f}%{{opacity:1;transform:translateX(-{w:.0f}px);animation-timing-function:steps({n})}}"
            f"{q:.2f}%{{opacity:{int(last)};transform:none}}100%{{opacity:{int(last)};transform:none}}}}")
save("about.svg", 850, y + 8, b, css + ".k{animation:k 1s steps(1) infinite}@keyframes k{50%{opacity:0}}")

