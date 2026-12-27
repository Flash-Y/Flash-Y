import json, os, random, urllib.request
from html import escape
from pathlib import Path
from PIL import Image, ImageEnhance

USER = "Flash-Y"
A = Path(__file__).resolve().parent.parent / "assets"
BG, PANEL, LINE, TEXT, DIM, PINK = "#08070a", "#17141c", "#2c2733", "#e4dfe6", "#8d8694", "#e8a3b4"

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
INK, SOFT = TEXT, DIM
im = Image.open(A / "avatar-cut.png").convert("RGBA").resize((112, 94))
b = ""
for y in range(94):
    row = ""
    for x in range(112):
        r, gr, bl, al = im.getpixel((x, y))
        if al < 128: continue
        lum = (r * 3 + gr * 6 + bl) / 2550
        ch = "@%#MW8ZOXzcx+=-;:"[min(16, int(lum * 17))]
        row += f'<tspan x="{464 + x * 3.0:.1f}" fill="#{min(255,r+25):02x}{min(255,gr+12):02x}{min(255,bl+40):02x}">{ch}</tspan>'
    b += f'<text class="r" style="animation-delay:{y * .025:.2f}s" y="{9 + y * 3.65:.1f}" font-family="monospace" font-size="4.6" font-weight="bold">{row}</text>'
import base64, io
buf = io.BytesIO()
Image.open(A / "avatar-cut.png").convert("RGBA").resize((672, 672)).save(buf, "PNG", optimize=True)
uri = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
b = f'<image class="h" href="{uri}" x="464" y="6" width="336" height="343" preserveAspectRatio="none" opacity=".62"/>' + b
b += t(38, 46, "\u2726", 24, PINK) + t(70, 45, "@" + USER, 15, SOFT)
b += t(36, 118, "Flash-Y", 58, INK) + t(38, 147, "Web and app developer", 15, INK)
b += f'<path d="M38 180H436" stroke="{LINE}"/>'
stats = [(user.get("public_repos", 4), "REPOS"), (user.get("followers", 4), "FOLLOWERS"), (cal["totalContributions"] if cal else "-", "CONTRIBUTIONS / YR")]
for x, (v, k) in zip((38, 140, 272), stats):
    b += t(x, 228, v, 26, INK) + t(x, 250, k, 11, SOFT, 'letter-spacing="1"')
save("profile-card.svg", 800, 350, b, css=".h{animation:r 1.2s 1.4s both}.r{animation:r .5s both}@keyframes r{from{opacity:0;transform:none}}")

# scrolling skills with logos
icons = json.loads((Path(__file__).parent / "icons.json").read_text())
skills = list(icons)
W = len(skills) * 140
def strip(names, y):
    one = ""
    for i, n in enumerate(names):
        d, c = icons[n]
        one += (f'<g transform="translate({i*140+10} {y})"><g class="i" style="animation-delay:-{i*.35:.2f}s"><path transform="scale(1.1)" d="{d}" fill="{c}"/></g>'
                + t(36, 19, n, 15) + "</g>")
    return f'{one}<g transform="translate({W})">{one}</g>'
save("skills.svg", 800, 100, f'<g class="m">{strip(skills, 14)}</g><g class="n">{strip(skills[::-1], 60)}</g>',
     f".m{{animation:m 22s linear infinite}}.n{{animation:m 22s linear infinite reverse}}@keyframes m{{to{{transform:translateX(-{W}px)}}}}"
     ".i{animation:i 2.4s ease-in-out infinite}@keyframes i{50%{transform:translateY(-4px)}}")

# terminal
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

# project cards
info = {r["name"]: r for r in repos}
for slug, a, c, lang in [("KAFE", "A coffee shop", "website.", "HTML"), ("Note", "Add and delete", "quick notes.", "JavaScript"), ("Prop-s", "A job card UI", "made with React.", "JavaScript")]:
    r = info.get(slug, {})
    body = f'<rect x="1" y="1" width="258" height="158" rx="14" fill="none" stroke="{LINE}"/>' + t(18, 36, slug, 20, TEXT, 'font-weight="bold"') + t(236, 36, "\u2197", 20, DIM)
    body += t(18, 72, a, 16, TEXT) + t(18, 94, c, 16, TEXT) + t(18, 138, lang, 13, DIM, 'font-family="monospace"')
    body += t(242, 138, f'\u2605 {r.get("stargazers_count", 0)}  forks {r.get("forks_count", 0)}', 12, DIM, 'text-anchor="end"')
    save(f"repo-{slug}.svg", 260, 160, body)

# contribution grid
weeks = cal["weeks"] if cal else [{"contributionDays": [{"contributionCount": 0}] * 7}] * 53
b = t(14, 22, f'{cal["totalContributions"] if cal else "-"} contributions in the last year', 13, TEXT)
last = ""
for i, wk in enumerate(weeks[-53:]):
    x = 44 + i * 14.1
    date = wk["contributionDays"][0].get("date")
    if date and date[5:7] != last:
        last = date[5:7]
        if i < 50: b += t(x, 46, "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()[int(last) - 1], 11, DIM)
    for j, d in enumerate(wk["contributionDays"]):
        n = d["contributionCount"]
        c = PANEL if not n else ["#4a3560", "#7a548c", "#b9779f", PINK][min(3, n // 3)]
        b += f'<rect x="{x:.1f}" y="{54+j*14}" width="11" height="11" rx="2.5" fill="{c}"/>'
b += "".join(t(10, 77 + i * 28, d, 11, DIM) for i, d in enumerate(["Mon", "Wed", "Fri"]))
b += t(650, 172, "Less", 11, DIM) + t(765, 172, "More", 11, DIM) + "".join(f'<rect x="{682+i*15}" y="162" width="11" height="11" rx="2.5" fill="{c}"/>' for i, c in enumerate([PANEL, "#4a3560", "#7a548c", "#b9779f", PINK]))
save("contrib.svg", 800, 184, b)

# footer: ASCII lilies that grow, bloom and fall on a loop, no text
CY = "16s"
def mono(x, y, txt, size=9, op=1):
    return t(x, y, txt, size, "currentColor", f'text-anchor="middle" font-family="monospace" font-weight="bold" opacity="{op}" style="white-space:pre"')

css = "svg{color:#d6d4d0}@media (prefers-color-scheme:light){svg{color:#353239}}"
css += f".v{{stroke-dasharray:1;animation:v {CY} ease-out infinite}}@keyframes v{{0%{{stroke-dashoffset:1}}30%,88%{{stroke-dashoffset:0;opacity:.5}}100%{{opacity:0}}}}"
b = ""
for d in ("M0 166C90 90 190 170 270 108S390 70 432 96", "M900 166C810 90 710 170 630 108S510 70 468 96"):
    b += f'<path class="v" pathLength="1" d="{d}" fill="none" stroke="currentColor" stroke-width="1.5" opacity=".5"/>'

petal = mono(0, -25, ".@@@.", 8) + mono(0, -19, "@@@@@@", 8) + mono(0, -13, "%#%#%", 8, .85) + mono(0, -7, "*+*", 8, .7)
spots = [(62,122,.8),(150,126,1.05),(262,108,.85),(352,84,1.15),(450,96,1.35),(548,84,1.15),(638,108,.85),(750,126,1.05),(838,122,.8)]
for i, (x, y, size) in enumerate(spots):
    start = 6 + min(i, 8 - i) * 5  # outer flowers open first, centre last
    flower = "".join(f'<g transform="rotate({a})">{petal}</g>' for a in range(0, 360, 72))
    flower = f'<g style="color:{["#b9a4e3", "#e6b3c2", "#d6d4d0"][min(i, 8 - i) % 3]}">{flower}</g><circle r="6" fill="#e8c66a"/>'
    css += (f".f{i}{{animation:f{i} {CY} ease-in-out infinite}}@keyframes f{i}{{0%,{start}%{{transform:scale(0) rotate(-70deg);opacity:0}}"
            f"{start+5}%{{transform:scale(.45) rotate(-30deg);opacity:1}}{start+16}%{{transform:scale(1.08) rotate(4deg)}}"
            f"{start+20}%,82%{{transform:none;opacity:1}}100%{{transform:translateY(70px) rotate(60deg) scale(.8);opacity:0}}}}")
    b += f'<g transform="translate({x} {y}) scale({size})"><g class="f{i}">{flower}</g></g>'
random.seed(7)
css += f".p{{opacity:0;animation:p {CY} linear infinite}}@keyframes p{{0%,58%{{opacity:0}}64%{{opacity:.7}}100%{{transform:translate(30px,110px) rotate(280deg);opacity:0}}}}"
for i in range(16):
    x, y, _ = spots[i % 9]
    b += f'<g transform="translate({x + random.randint(-25,25)} {y})"><g class="p" style="animation-delay:{random.uniform(0,3):.1f}s">{mono(0, 0, random.choice("*,v\'"), 13)}</g></g>'
save("footer.svg", 900, 180, b, css, bg="none")
