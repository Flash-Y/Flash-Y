"""Generates dark-gray liquid-glass SVGs for the Flash-Y GitHub profile:
  assets/ascii-title.svg   ASCII name banner (focus-in once, then living ASCII)
  assets/header.svg        wavy-line name banner (optional)
  assets/profile-card.svg  avatar card with electric energy ring
  assets/contrib-bars.svg  weekly contribution BAR graph (last year)
  assets/skills.svg        languages & tech line
  assets/repo-<name>.svg   one glass card per featured repo
"""
import os, json, base64, textwrap, urllib.request
from xml.sax.saxutils import escape

USER = os.environ.get("GH_USER", "Flash-Y")
TOKEN = os.environ["GH_TOKEN"]
REPOS = ["KAFE", "Prop-s", "Note"]
SKILLS = ["JavaScript", "React + Vite", "Python", "Node.js"]

def gql(query, variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json",
                 "User-Agent": "flashy-readme"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)["data"]

USER_Q = """query($login:String!){user(login:$login){
  name login bio avatarUrl followers{totalCount}
  repositories(ownerAffiliations:OWNER){totalCount}
  contributionsCollection{contributionCalendar{totalContributions
    weeks{contributionDays{date contributionCount}}}}}}"""

def repos_q():
    parts = "".join(
        f'r{i}:repository(owner:$login,name:"{n}"){{name description stargazerCount forkCount primaryLanguage{{name color}}}}'
        for i, n in enumerate(REPOS))
    return f"query($login:String!){{{parts}}}"

def avatar_b64(url):
    url += ("&" if "?" in url else "?") + "s=260"
    req = urllib.request.Request(url, headers={"User-Agent": "flashy-readme"})
    with urllib.request.urlopen(req) as r:
        return f"data:{r.headers.get_content_type()};base64," + base64.b64encode(r.read()).decode()

DEFS = """
<linearGradient id="neon" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#F4F5F9"/><stop offset=".5" stop-color="#B9BCC9"/><stop offset="1" stop-color="#6E7384"/>
</linearGradient>
<linearGradient id="neonV" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#ECEEF5"/><stop offset=".5" stop-color="#9DA1B0"/><stop offset="1" stop-color="#4B4F5E"/>
</linearGradient>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#25262c"/><stop offset=".5" stop-color="#18191d"/><stop offset="1" stop-color="#0f1013"/>
</linearGradient>
<linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#fff" stop-opacity=".10"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
</linearGradient>
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#fff" stop-opacity=".5"/><stop offset=".5" stop-color="#fff" stop-opacity=".1"/>
  <stop offset="1" stop-color="#fff" stop-opacity=".35"/>
</linearGradient>
<linearGradient id="shimmer" gradientUnits="userSpaceOnUse" x1="-300" y1="0" x2="0" y2="0">
  <stop offset="0" stop-color="#8B90A0"/><stop offset=".5" stop-color="#FFFFFF"/><stop offset="1" stop-color="#8B90A0"/>
  <animate attributeName="x1" values="-300;700;-300" dur="6s" repeatCount="indefinite"/>
  <animate attributeName="x2" values="0;1000;0" dur="6s" repeatCount="indefinite"/>
</linearGradient>
<filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
  <feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
"""
FONT = "font-family:'Segoe UI',Helvetica,Arial,sans-serif;"

def card_bg(w, h, r=22):
    return (f'<rect width="{w}" height="{h}" rx="{r}" fill="url(#bg)"/>'
            f'<rect width="{w}" height="{h}" rx="{r}" fill="url(#sheen)"/>'
            f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r-1}" fill="none" stroke="url(#edge)" stroke-width="1.5"/>')

def header_svg(name):
    import random
    W, H = 900, 240
    rnd = random.Random(11)
    xs = list(range(-150, 1051, 150))
    def path(ys):
        P = list(zip(xs, ys))
        d = f"M{P[0][0]} {P[0][1]:.1f}"
        for i in range(len(P) - 1):
            p0 = P[i-1] if i else P[i]; p1 = P[i]; p2 = P[i+1]
            p3 = P[i+2] if i + 2 < len(P) else P[i+1]
            c1 = (p1[0] + (p2[0]-p0[0])/6, p1[1] + (p2[1]-p0[1])/6)
            c2 = (p2[0] - (p3[0]-p1[0])/6, p2[1] - (p3[1]-p1[1])/6)
            d += f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]} {p2[1]:.1f}"
        return d
    lines = ""
    n = 15
    for i in range(n):
        base = 22 + (H - 44) * i / (n - 1) + rnd.uniform(-8, 8)
        amp = rnd.uniform(14, 40)
        frames = [[base + rnd.uniform(-amp, amp) for _ in xs] for _ in range(3)]
        d = [path(f) for f in frames]
        sw = rnd.choice([0.8, 1.0, 1.3, 1.8, 2.4, 3.2])
        op = rnd.uniform(.5, .95)
        dur = rnd.uniform(11, 19)
        begin = -rnd.uniform(0, dur)
        lines += (f'<path d="{d[0]}" fill="none" stroke="#fff" stroke-opacity="{op:.2f}" stroke-width="{sw}" stroke-linecap="round">'
                  f'<animate attributeName="d" dur="{dur:.1f}s" begin="{begin:.1f}s" repeatCount="indefinite" calcMode="spline" '
                  f'keyTimes="0;.33;.66;1" keySplines=".45 0 .55 1;.45 0 .55 1;.45 0 .55 1" values="{d[0]};{d[1]};{d[2]};{d[0]}"/></path>')
    css = "text{font-family:'Fira Code','JetBrains Mono',Consolas,'Courier New',monospace;}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{DEFS}
<clipPath id="cc"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<radialGradient id="calm" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#0f1013" stop-opacity=".92"/><stop offset=".6" stop-color="#0f1013" stop-opacity=".6"/><stop offset="1" stop-color="#0f1013" stop-opacity="0"/></radialGradient>
<filter id="nb" x="-15%" y="-50%" width="130%" height="200%">
  <feGaussianBlur stdDeviation="0"><animate attributeName="stdDeviation" dur="9s" repeatCount="indefinite" keyTimes="0;.17;.88;1" values="9;0;0;9"/></feGaussianBlur>
</filter>
<style>{css}</style></defs>
{card_bg(W,H)}
<g clip-path="url(#cc)">{lines}
<ellipse cx="{W/2}" cy="{H/2-6}" rx="330" ry="80" fill="url(#calm)"/></g>
<text x="{W/2}" y="{H/2+22}" text-anchor="middle" font-size="76" font-weight="700" letter-spacing="10" fill="#fff" stroke="#fff" stroke-width="1.4" filter="url(#nb)">{escape(name.upper())}
<animate attributeName="fill-opacity" dur="9s" repeatCount="indefinite" keyTimes="0;.3;.42;.88;1" values="1;1;0;0;1"/>
<animate attributeName="stroke-opacity" dur="9s" repeatCount="indefinite" keyTimes="0;.3;.42;.88;1" values="0;0;1;1;0"/></text>
<text x="{W/2}" y="{H/2+58}" text-anchor="middle" font-size="12" letter-spacing="7" fill="#9AA0AE">FRONTEND + BACKEND DEVELOPER</text>
</svg>"""

def profile_card(u, total):
    W, H = 900, 280
    name = escape(u["name"] or u["login"])
    bio = escape((u["bio"] or "Frontend + Backend developer")[:80])
    css = "text{" + FONT + "}" + """
    @keyframes spin{to{transform:rotate(360deg)}}
    @keyframes spinR{to{transform:rotate(-360deg)}}
    @keyframes pulse{0%,100%{opacity:.18}50%{opacity:.5}}
    @keyframes twinkle{0%,100%{opacity:0;transform:scale(.4)}50%{opacity:1;transform:scale(1)}}
    @keyframes rise{from{opacity:0;transform:translateX(-18px)}to{opacity:1;transform:none}}
    .r1{transform-origin:150px 140px;animation:spin 18s linear infinite}
    .r2{transform-origin:150px 140px;animation:spinR 26s linear infinite}
    .r3{transform-origin:150px 140px;animation:spin 40s linear infinite}
    .aura{animation:pulse 4s ease-in-out infinite}
    .sp{transform-box:fill-box;transform-origin:center;animation:twinkle 3s ease-in-out infinite}
    .t{animation:rise .9s ease-out both}
    """
    sparks = "".join(
        f'<path class="sp" style="animation-delay:{d}s" fill="#DCDFEA" d="M{x} {y-7}L{x+2} {y-2}L{x+7} {y}L{x+2} {y+2}L{x} {y+7}L{x-2} {y+2}L{x-7} {y}L{x-2} {y-2}Z"/>'
        for x, y, d in [(60, 60, 0), (250, 50, 1), (240, 235, 2), (50, 220, 1.5), (820, 50, .6), (850, 230, 2.2)])
    stats = [("Repos", u["repositories"]["totalCount"]), ("Followers", u["followers"]["totalCount"]),
             ("Contributions / yr", total)]
    stat_svg = ""
    for i, (k, v) in enumerate(stats):
        x = 330 + i * 190
        stat_svg += (f'<g class="t" style="animation-delay:{.6+i*.15}s">'
                     f'<rect x="{x}" y="190" width="170" height="62" rx="14" fill="#fff" fill-opacity=".05" stroke="#fff" stroke-opacity=".22"/>'
                     f'<rect x="{x}" y="190" width="170" height="30" rx="14" fill="url(#sheen)"/>'
                     f'<text x="{x+85}" y="219" text-anchor="middle" font-size="22" font-weight="700" fill="url(#neon)">{v}</text>'
                     f'<text x="{x+85}" y="240" text-anchor="middle" font-size="11" fill="#9AA0AE" letter-spacing="1">{k.upper()}</text></g>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{DEFS}
<clipPath id="c"><circle cx="150" cy="140" r="74"/></clipPath>
<linearGradient id="ice" x1="0" y1="0" x2="1" y2="1">
  <stop offset="0" stop-color="#FFFFFF"/><stop offset=".55" stop-color="#CFCBFF"/><stop offset="1" stop-color="#8F88E8"/>
</linearGradient>
<filter id="elec" filterUnits="userSpaceOnUse" x="10" y="0" width="280" height="280">
  <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="1" result="n">
    <animate attributeName="seed" values="1;2;3;4;5;6;7;8;9" dur="1s" repeatCount="indefinite" calcMode="discrete"/>
  </feTurbulence>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="15" xChannelSelector="R" yChannelSelector="G" result="d"/>
  <feGaussianBlur in="d" stdDeviation="1.3" result="b"/>
  <feMerge><feMergeNode in="b"/><feMergeNode in="d"/></feMerge>
</filter>
<filter id="smoke" filterUnits="userSpaceOnUse" x="10" y="0" width="280" height="280">
  <feGaussianBlur stdDeviation="9"/>
</filter>
<style>{css}</style></defs>
{card_bg(W,H)}
<circle class="aura" cx="150" cy="140" r="98" fill="none" stroke="#A9A3FF" stroke-width="18" filter="url(#smoke)"/>
<g filter="url(#elec)">
  <g class="r1"><circle cx="150" cy="140" r="94" fill="none" stroke="url(#ice)" stroke-width="2.6" stroke-linecap="round" stroke-dasharray="110 34 24 52 150 28"/></g>
  <g class="r2"><circle cx="150" cy="140" r="103" fill="none" stroke="#CFCBFF" stroke-opacity=".8" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="70 70 36 90"/></g>
  <g class="r3"><circle cx="150" cy="140" r="86" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="1.2" stroke-linecap="round" stroke-dasharray="26 120 14 80"/></g>
</g>
<circle cx="150" cy="140" r="78" fill="#0f1013"/>
<image href="{avatar_b64(u['avatarUrl'])}" x="76" y="66" width="148" height="148" clip-path="url(#c)" preserveAspectRatio="xMidYMid slice"/>
<circle cx="150" cy="140" r="74" fill="url(#sheen)"/>
<circle cx="150" cy="140" r="76" fill="none" stroke="#E3E4EC" stroke-opacity=".7" stroke-width="2"/>
{sparks}
<text class="t" x="330" y="95" font-size="44" font-weight="800" fill="url(#shimmer)">{name}</text>
<text class="t" style="animation-delay:.2s" x="332" y="125" font-size="17" fill="#C4C8D4">@{escape(u['login'])}</text>
<text class="t" style="animation-delay:.4s" x="332" y="160" font-size="15" fill="#9AA0AE">{bio}</text>
{stat_svg}
</svg>"""

def contrib_bars(cal):
    weeks = cal["weeks"]
    counts = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    W, H, L, R, T, B = 900, 300, 44, 44, 92, 56
    ch = H - T - B
    n = len(counts); slot = (W - L - R) / n; bw = slot * 0.66
    mx = max(counts) or 1
    css = "text{" + FONT + "}" + """
    @keyframes grow{from{transform:scaleY(0);opacity:0}to{transform:scaleY(1);opacity:1}}
    @keyframes fade{from{opacity:0}to{opacity:1}}
    .b{transform-box:fill-box;transform-origin:bottom;animation:grow .9s cubic-bezier(.2,.8,.2,1) both}
    .f{animation:fade 1.2s ease-out both}
    """
    bars, labels, prev = "", "", None
    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    for i, (c, w) in enumerate(zip(counts, weeks)):
        h = max(4, c / mx * ch) if c else 4
        x = L + i * slot + (slot - bw) / 2
        y = T + ch - h
        op = 1 if c else .25
        bars += (f'<rect class="b" style="animation-delay:{i*0.018:.3f}s" x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" '
                 f'height="{h:.1f}" rx="{min(3,bw/2):.1f}" fill="url(#neonV)" opacity="{op}"><title>{c} contributions</title></rect>')
        month = w["contributionDays"][0]["date"][5:7]
        if month != prev:
            labels += f'<text x="{x:.1f}" y="{H-24}" font-size="11" fill="#9AA0AE">{months[int(month)-1]}</text>'
            prev = month
    grid = "".join(f'<line x1="{L}" x2="{W-R}" y1="{T+ch*k/4:.1f}" y2="{T+ch*k/4:.1f}" stroke="#fff" stroke-opacity=".08" stroke-dasharray="3 5"/>' for k in range(5))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{DEFS}<style>{css}</style></defs>
{card_bg(W,H)}
<text class="f" x="{L}" y="46" font-size="22" font-weight="700" fill="url(#neon)">Contribution Activity</text>
<text class="f" x="{L}" y="68" font-size="12" fill="#9AA0AE">Weekly commits, PRs, issues &amp; reviews over the last year</text>
<text class="f" x="{W-R}" y="46" text-anchor="end" font-size="26" font-weight="800" fill="url(#neon)">{cal['totalContributions']}</text>
<text class="f" x="{W-R}" y="66" text-anchor="end" font-size="11" fill="#9AA0AE" letter-spacing="1">TOTAL · PEAK WEEK {max(counts)}</text>
{grid}{bars}{labels}
</svg>"""

def skills_svg():
    W, H = 900, 120
    css = "text{" + FONT + "}"
    parts = ""
    for i, s in enumerate(SKILLS):
        if i:
            parts += '<tspan dx="16" font-weight="300" fill="#8B90A0">||</tspan>'
        parts += f'<tspan dx="{16 if i else 0}">{escape(s)}</tspan>'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{DEFS}
<clipPath id="cc"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<radialGradient id="b1"><stop offset="0" stop-color="#B9B4FF" stop-opacity=".16"/><stop offset="1" stop-color="#B9B4FF" stop-opacity="0"/></radialGradient>
<radialGradient id="b2"><stop offset="0" stop-color="#fff" stop-opacity=".09"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<style>{css}</style></defs>
{card_bg(W,H)}
<g clip-path="url(#cc)"><circle cx="130" cy="10" r="150" fill="url(#b1)"/><circle cx="800" cy="130" r="170" fill="url(#b2)"/></g>
<text x="{W/2}" y="40" text-anchor="middle" font-size="12" font-weight="700" letter-spacing="3" fill="#9AA0AE">LANGUAGES &amp; TECH</text>
<text x="{W/2}" y="82" text-anchor="middle" font-size="22" font-weight="600" fill="#ECEEF4">{parts}</text>
</svg>"""

def repo_card(r, idx):
    W, H = 290, 160
    name = escape(r["name"])
    desc = r.get("description") or "No description yet."
    lines = textwrap.wrap(desc, 32)
    if len(lines) > 2:
        lines = lines[:2]; lines[1] = lines[1][:29].rstrip() + "…"
    lang = (r.get("primaryLanguage") or {}).get("name", "")
    css = "text{" + FONT + "}"
    desc_svg = "".join(f'<text x="24" y="{82+i*20}" font-size="13" fill="#C9CCD6">{escape(l)}</text>' for i, l in enumerate(lines))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{DEFS}<style>{css}</style></defs>
{card_bg(W,H,20)}
<text x="24" y="44" font-size="22" font-weight="800" fill="url(#neon)">{name}</text>
<line x1="24" y1="58" x2="266" y2="58" stroke="#fff" stroke-opacity=".22" stroke-width="1.5" stroke-linecap="round"/>
{desc_svg}
<text x="24" y="138" font-size="12" fill="#9AA0AE">{escape(lang)}</text>
<text x="266" y="138" text-anchor="end" font-size="12" fill="#9AA0AE">\u2605 {r['stargazerCount']}   \u2442 {r['forkCount']}</text>
</svg>"""

# ---------- ASCII title (focus-in once, then living ASCII) ----------
FONT7 = {
    "F": "#####|#....|#....|####.|#....|#....|#....", "L": "#....|#....|#....|#....|#....|#....|#####",
    "A": ".###.|#...#|#...#|#####|#...#|#...#|#...#", "S": ".###.|#...#|#....|.###.|....#|#...#|.###.",
    "H": "#...#|#...#|#...#|#####|#...#|#...#|#...#", "-": ".....|.....|.....|.###.|.....|.....|.....",
    "Y": "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..", " ": ".....|.....|.....|.....|.....|.....|.....",
    "K": "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#", "R": "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
    "I": "#####|..#..|..#..|..#..|..#..|..#..|#####", "M": "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#",
    "N": "#...#|##..#|#.#.#|#.#.#|#..##|#...#|#...#", "E": "#####|#....|#....|####.|#....|#....|#####",
    "O": ".###.|#...#|#...#|#...#|#...#|#...#|.###.", "T": "#####|..#..|..#..|..#..|..#..|..#..|..#..",
    "G": ".###.|#...#|#....|#.###|#...#|#...#|.####", "D": "####.|#...#|#...#|#...#|#...#|#...#|####.",
    "B": "####.|#...#|#...#|####.|#...#|#...#|####.", "C": ".###.|#...#|#....|#....|#....|#...#|.###.",
    "P": "####.|#...#|#...#|####.|#....|#....|#....", "U": "#...#|#...#|#...#|#...#|#...#|#...#|.###.",
    "W": "#...#|#...#|#...#|#.#.#|#.#.#|##.##|#...#", "V": "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
    "X": "#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#", "Z": "#####|....#|...#.|..#..|.#...|#....|#####",
    "J": "..###|...#.|...#.|...#.|#..#.|#..#.|.##..", "Q": ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#",
    "0": ".###.|#...#|#..##|#.#.#|##..#|#...#|.###.", "1": "..#..|.##..|..#..|..#..|..#..|..#..|.###.",
    "2": ".###.|#...#|....#|...#.|..#..|.#...|#####", "3": "####.|....#|....#|.###.|....#|....#|####.",
    "4": "...#.|..##.|.#.#.|#..#.|#####|...#.|...#.", "5": "#####|#....|####.|....#|....#|#...#|.###.",
    "6": ".###.|#....|#....|####.|#...#|#...#|.###.", "7": "#####|....#|...#.|..#..|.#...|.#...|.#...",
    "8": ".###.|#...#|#...#|.###.|#...#|#...#|.###.", "9": ".###.|#...#|#...#|.####|....#|....#|.###.",
}
GLYPHS = {k: v.split("|") for k, v in FONT7.items()}

def ascii_grid(name, cols=124, rows=20):
    import random
    word = name.upper()
    sx = 3 if len(word) * 17 - 2 <= cols - 4 else (2 if len(word) * 12 - 2 <= cols - 4 else 1)
    sy = 2
    gap = 2 if sx > 1 else 1
    cw = 5 * sx + gap
    w, h = len(word) * cw - gap, 7 * sy
    body = set()
    for k, c in enumerate(word):
        gl = GLYPHS.get(c, GLYPHS[" "])
        for j in range(7):
            for i in range(5):
                if gl[j][i] == "#":
                    for a in range(sy):
                        for b in range(sx):
                            body.add((k * cw + i * sx + b, j * sy + a))
    x0, y0 = (cols - w) // 2, (rows - 2 - h) // 2 + 1
    body = {(x + x0, y + y0) for x, y in body}
    shadow = {(x + 1, y + 1) for x, y in body} - body
    rnd = random.Random(5)
    layers = []
    for li in range(6):
        grid = [[" "] * cols for _ in range(rows)]
        for (x, y) in body:
            grid[y][x] = "@" if (li == 0 or rnd.random() > .18) else rnd.choice("#8&%$")
        layers.append(["".join(r) for r in grid])
    sh = [[" "] * cols for _ in range(rows)]
    for (x, y) in shadow:
        if 0 <= x < cols and 0 <= y < rows: sh[y][x] = "."
    return layers, ["".join(r) for r in sh]

def ascii_title_svg(name):
    COLS, ROWS, W, CHH = 124, 20, 900, 13
    H = ROWS * CHH
    layers, shadow = ascii_grid(name, COLS, ROWS)
    def rows_svg(rows, fill):
        out = ""
        for r, line in enumerate(rows):
            if line.strip():
                out += (f'<text class="a" x="0" y="{r*CHH+CHH-3}" textLength="{W}" lengthAdjust="spacing" '
                        f'xml:space="preserve" fill="{fill}">{escape(line)}</text>')
        return out
    n = len(layers)
    kt = ";".join(f"{j/n:.4f}" for j in range(n))
    lay = ""
    for k, rows in enumerate(layers):
        vals = ";".join("1" if j == k else "0" for j in range(n))
        lay += (f'<g opacity="{1 if k == 0 else 0}"><animate attributeName="opacity" dur="2.4s" repeatCount="indefinite" '
                f'calcMode="discrete" keyTimes="{kt}" values="{vals}"/>{rows_svg(rows, "url(#sw)")}</g>')
    lines = "".join(f'<line x1="0" x2="{W}" y1="{r*CHH+CHH/2}" y2="{r*CHH+CHH/2}" stroke="#fff" stroke-opacity=".07" stroke-dasharray="2 3"/>'
                    for r in range(0, ROWS, 2))
    css = "text{font-family:'DejaVu Sans Mono','Fira Code',Consolas,'Courier New',monospace;} .a{font-size:12px;white-space:pre}"
    label = escape(name.upper()) + "  ONLINE "
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>{DEFS}
<clipPath id="cc"><rect width="{W}" height="{H}" rx="22"/></clipPath>
<linearGradient id="sw" gradientUnits="userSpaceOnUse" x1="-300" y1="0" x2="0" y2="0">
  <stop offset="0" stop-color="#A9ACBA"/><stop offset=".5" stop-color="#FFFFFF"/><stop offset="1" stop-color="#A9ACBA"/>
  <animate attributeName="x1" values="-300;1000;-300" dur="7s" repeatCount="indefinite"/>
  <animate attributeName="x2" values="0;1300;0" dur="7s" repeatCount="indefinite"/>
</linearGradient>
<linearGradient id="scan" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".08"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
</linearGradient>
<filter id="focus" x="-5%" y="-10%" width="110%" height="120%">
  <feGaussianBlur stdDeviation="0"><animate attributeName="stdDeviation" values="12;0" dur="2s" begin="0s" fill="freeze" calcMode="spline" keyTimes="0;1" keySplines=".2 .6 .3 1"/></feGaussianBlur>
</filter>
<style>{css}</style></defs>
{card_bg(W,H)}
<g clip-path="url(#cc)">
{lines}
<g filter="url(#focus)" opacity="0">
  <animate attributeName="opacity" values="0;1" dur="1.2s" begin="0s" fill="freeze"/>
  {rows_svg(shadow, "#555A69")}
  {lay}
</g>
<rect x="0" y="-30" width="{W}" height="30" fill="url(#scan)"><animateTransform attributeName="transform" type="translate" values="0 0;0 {H+30}" dur="6s" repeatCount="indefinite"/></rect>
</g>
<text x="20" y="{H-10}" font-size="11" letter-spacing="1.5" fill="#8B90A0">{label}<tspan fill="#C9CCD6">▮<animate attributeName="fill-opacity" values="1;0" dur="1s" calcMode="discrete" repeatCount="indefinite"/></tspan></text>
</svg>"""


if __name__ == "__main__":
    u = gql(USER_Q, {"login": USER})["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    rd = gql(repos_q(), {"login": USER})
    os.makedirs("assets", exist_ok=True)
    def w(p, s): open(p, "w", encoding="utf-8").write(s)
    w("assets/header.svg", header_svg(u["name"] or u["login"]))
    w("assets/ascii-title.svg", ascii_title_svg(u["name"] or u["login"]))
    w("assets/profile-card.svg", profile_card(u, cal["totalContributions"]))
    w("assets/contrib-bars.svg", contrib_bars(cal))
    w("assets/skills.svg", skills_svg())
    for i, n in enumerate(REPOS):
        r = rd.get(f"r{i}") or {"name": n, "description": None, "stargazerCount": 0, "forkCount": 0}
        w(f"assets/repo-{n.lower()}.svg", repo_card(r, i))
    print("done")
