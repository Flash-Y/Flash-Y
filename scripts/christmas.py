"""
Christmas ASCII scene built around your own tree art.

  python christmas_scene.py                  -> play the animation in the terminal
  python christmas_scene.py --svg            -> write christmas.svg (for your GitHub README)
  python christmas_scene.py --svg out.svg    -> write the SVG to a custom path
  python christmas_scene.py --seed 7         -> repeat a specific random layout
"""
import os
import sys
import time
import math
import html
import random
import shutil

# ----------------------------------------------------------------- your tree
ART = r"""
   *    *  ()   *   *
*        * /\         *
      *   /i\\    *  *
    *     o/\\  *      *
 *       ///\i\    *
     *   /*/o\\  *    *
   *    /i//\*\      *
        /o/*\\i\   *
  *    //i//o\\\\     *
    * /*////\\\\i\*
 *    //o//i\\*\\\   *
   * /i///*/\\\\\o\   *
  *    *   ||     *  *  *
"""
ROWS = ART.strip("\n").split("\n")
SH = len(ROWS)                      # sprite height
SW = max(len(r) for r in ROWS)      # sprite width
CX = SW / 2                         # sprite centre column

# ------------------------------------------------------------------ settings
W, H = 100, 34          # scene size in characters
FPS = 24                # frames per second (must be > 0)
GROW_SPEED = 0.35       # rows grown per frame (higher = faster growth)
TREE_DELAY = 24         # frames between one tree starting and the next
HORIZON = 22            # row where the snowy hills start
MIN_LEFT = 12           # keep the left side free for the snowman
MESSAGE = "~ Merry Christmas! ~"

PALETTE = {  # name: (terminal colour, svg colour)
    "green": ("\033[92m", "#3fb950"),
    "red": ("\033[91m", "#ff5555"),
    "yellow": ("\033[93m", "#ffd33d"),
    "white": ("\033[97m", "#e6edf3"),
    "brown": ("\033[33m", "#b08968"),
    "pink": ("\033[95m", "#ff79c6"),
    "cyan": ("\033[96m", "#79c0ff"),
}
RESET = "\033[0m"
USE_COLOR = "NO_COLOR" not in os.environ
TREE_COLORS = {"/": "green", "\\": "green", "(": "green", ")": "green",
               "|": "brown", "o": "red", "i": "pink", "@": "red", "*": "yellow"}


def tree_color(ch):
    return TREE_COLORS.get(ch, "yellow")


# ------------------------------------------------------------------- drawing
def put(canvas, x, y, ch, color=None):
    if 0 <= x < W and 0 <= y < H:
        canvas[y][x] = (ch, color)


def put_text(canvas, x, y, text, color=None):
    for k, ch in enumerate(text):
        if ch != " ":
            put(canvas, x + k, y, ch, color)


def parse_sprite():
    """Turn the ASCII art into cells: [column, row, char, kind]."""
    cells = []
    for r, line in enumerate(ROWS):
        lo, hi = line.find("/"), line.rfind("\\")
        for k, ch in enumerate(line):
            if ch == " ":
                continue
            if lo != -1 and hi > lo and lo < k < hi and ch in "io*":
                kind = "orn"      # ornament inside the tree (twinkles)
            elif ch == "*":
                kind = "star"     # star around the tree (twinkles)
            else:
                kind = "fixed"
            cells.append([k, r, ch, kind])
    return cells


class Tree:
    def __init__(self, left, base_y):
        self.left, self.base_y = left, base_y
        self.cells = parse_sprite()

    def twinkle(self):
        for c in self.cells:
            if c[3] == "orn" and random.random() < 0.12:
                c[2] = random.choice("io*")
            elif c[3] == "star" and random.random() < 0.08:
                c[2] = random.choice("*.+")

    def draw(self, canvas, progress):
        """progress = rows grown from the ground (a float, so growth is smooth)."""
        whole = int(progress)
        frac = progress - whole
        for dx, row, ch, kind in self.cells:
            from_bottom = SH - 1 - row
            if from_bottom < whole:
                visible = True
            elif from_bottom == whole and frac > 0:
                # the newest row wipes in from the centre outwards
                visible = abs(dx - (CX - 0.5)) <= frac * CX
            else:
                visible = False
            if visible:
                put(canvas, self.left + dx, self.base_y - from_bottom, ch, tree_color(ch))
        if progress >= SH:
            cx = self.left + int(CX)
            put_text(canvas, cx - 6, self.base_y + 1, "[#]", "red")
            put_text(canvas, cx + 4, self.base_y + 1, "[=]", "cyan")


def make_background():
    bg = [[(" ", None)] * W for _ in range(H)]
    for i, line in enumerate([" .-'-. ", "(     )", " `-.-' "]):
        put_text(bg, W - 12, 2 + i, line, "yellow")
    for x in range(W):
        hill = HORIZON + int(round(1.5 * math.sin(x / 7.0)))
        put(bg, x, hill, "~", "white")
        for y in range(hill + 1, H):
            if random.random() < 0.07:
                put(bg, x, y, random.choice(".,"), "white")
    for i, line in enumerate(["   _   ", "  (.)  ", " ( : ) ", "(  :  )"]):
        put_text(bg, 2, H - 6 + i, line, "white")
    return bg


def make_stars(n=50):
    stars = []
    while len(stars) < n:
        x, y = random.randint(0, W - 1), random.randint(0, HORIZON - 6)
        if W - 14 <= x <= W - 4 and y <= 6:      # keep the moon clear
            continue
        stars.append([x, y, random.choice(".*+'")])
    return stars


def make_trees():
    """Three trees at random spots: spread out sideways, at random depths."""
    slack = max(0, (W - SW - 1) - MIN_LEFT - 2 * (SW + 1))
    u = sorted(random.uniform(0, slack) for _ in range(3))
    lefts = [int(MIN_LEFT + k * (SW + 1) + u[k]) for k in range(3)]
    trees = [Tree(l, random.randint(HORIZON + 4, H - 3)) for l in lefts]
    order = [0, 1, 2]
    random.shuffle(order)       # order[n] = index of the tree that appears n-th
    return trees, order


# ------------------------------------------------------------------ terminal
def scene_frames():
    bg = make_background()
    trees, order = make_trees()
    start = {idx: n * TREE_DELAY for n, idx in enumerate(order)}
    grown = max(start.values()) + int(SH / GROW_SPEED) + 1
    stars = make_stars()
    flakes = [[random.uniform(0, W), random.uniform(0, H),
               random.uniform(0.08, 0.3), random.choice(".*,'")] for _ in range(80)]
    back_to_front = sorted(range(3), key=lambda i: trees[i].base_y)

    for f in range(grown + FPS * 8):
        canvas = [row[:] for row in bg]
        for s in stars:
            if random.random() < 0.04:
                s[2] = random.choice(".*+'")
            put(canvas, s[0], s[1], s[2], "yellow")
        for fl in flakes:
            fl[1] += fl[2]
            fl[0] += random.uniform(-0.3, 0.3)
            if fl[1] >= H:
                fl[0], fl[1] = random.uniform(0, W), 0
            put(canvas, int(fl[0]) % W, int(fl[1]), fl[3], "white")
        for i in back_to_front:
            p = (f - start[i]) * GROW_SPEED
            if p > 0:
                if p >= SH and f % 3 == 0:
                    trees[i].twinkle()
                trees[i].draw(canvas, min(p, SH))
        if f >= grown:
            for k, ch in enumerate(MESSAGE):  # opaque, so stars don't show between words
                put(canvas, (W - len(MESSAGE)) // 2 + k, 1, ch, "yellow")
        yield canvas


def render(canvas):
    lines = []
    for row in canvas:
        out, cur = [], None
        for ch, color in row:
            color = color if USE_COLOR else None
            if color != cur:
                out.append(PALETTE[color][0] if color else RESET)
                cur = color
            out.append(ch)
        if cur:
            out.append(RESET)
        lines.append("".join(out))
    return "\033[H" + "\n".join(lines)


def run_terminal():
    cols, rows = shutil.get_terminal_size()
    if cols < W or rows < H + 1:
        print(f"Please enlarge your terminal to at least {W}x{H + 1} "
              f"(it is {cols}x{rows} right now).")
        return
    os.system("")  # enables ANSI escape codes on Windows 10+
    os.system("cls" if os.name == "nt" else "clear")
    sys.stdout.write("\033[?25l")  # hide cursor
    try:
        for canvas in scene_frames():
            sys.stdout.write(render(canvas))
            sys.stdout.flush()
            time.sleep(1 / FPS)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\033[?25h\n")  # show cursor again


# ----------------------------------------------------------------------- svg
def write_svg(path):
    """Animated SVG: GitHub shows these in a README via <img src="christmas.svg">."""
    CW, CHH = 9.6, 18.0
    LOOP, ROW_DT = 20.0, 0.14        # seconds per loop, seconds per tree row
    width, height = W * CW, H * CHH
    bg = make_background()
    trees, order = make_trees()
    keyframes = {}

    def tx(col):
        return (col + 0.5) * CW

    def ty(row):
        return (row + 1) * CHH - 5

    def appear(t0):
        name = "a%d" % round(t0 * 100)
        if name not in keyframes:
            a, b = t0 / LOOP * 100, (t0 + 0.25) / LOOP * 100
            keyframes[name] = (
                "@keyframes %s{0%%,%.2f%%{opacity:0;transform:scaleX(.15)}"
                "%.2f%%,92%%{opacity:1;transform:scaleX(1)}"
                "97%%,100%%{opacity:0;transform:scaleX(1)}}" % (name, a, b))
        return name

    def glyph(ch, col, row, color, cls="", style=""):
        c = f' class="{cls}"' if cls else ""
        s = f' style="{style}"' if style else ""
        return (f'<text x="{tx(col):.1f}" y="{ty(row):.1f}" '
                f'fill="{PALETTE[color][1]}"{c}{s}>{html.escape(ch)}</text>')

    def group(inner, t0, origin_x, y):
        return (f'<g class="r" style="animation-name:{appear(t0)};'
                f'transform-origin:{origin_x:.1f}px {y:.1f}px">{inner}</g>')

    def blink_style():
        return f"animation-duration:{random.uniform(1.2, 3.2):.1f}s;" \
               f"animation-delay:-{random.uniform(0, 3):.1f}s"

    out = []
    # background (moon, hills, snowman)
    out.append("<g>" + "".join(glyph(ch, x, y, color)
                               for y, row in enumerate(bg)
                               for x, (ch, color) in enumerate(row) if ch != " ") + "</g>")
    # twinkling sky stars
    out.append("<g>" + "".join(glyph(s[2], s[0], s[1], "yellow", "st", blink_style())
                               for s in make_stars()) + "</g>")
    # falling snow
    flakes = []
    for _ in range(70):
        style = (f"animation-duration:{random.uniform(6, 14):.1f}s;"
                 f"animation-delay:-{random.uniform(0, 14):.1f}s")
        flakes.append(f'<text class="fl{random.randint(0, 2)}" x="{random.uniform(0, width):.0f}" '
                      f'y="0" fill="{PALETTE["white"][1]}" style="{style}">'
                      f'{html.escape(random.choice(".*,"))}</text>')
    out.append("<g>" + "".join(flakes) + "</g>")

    # trees, back to front; each starts a little after the previous one
    for idx in sorted(range(3), key=lambda i: trees[i].base_y):
        tree = trees[idx]
        t_tree = 1.0 + order.index(idx) * 1.1
        for r in range(SH):
            from_bottom = SH - 1 - r
            y_row = tree.base_y - from_bottom
            glyphs = []
            for dx, row, ch, kind in tree.cells:
                if row != r:
                    continue
                cls = {"orn": "tw", "star": "st"}.get(kind, "")
                glyphs.append(glyph(ch, tree.left + dx, y_row, tree_color(ch),
                                    cls, blink_style() if cls else ""))
            out.append(group("".join(glyphs), t_tree + from_bottom * ROW_DT,
                             tx(tree.left + CX - 0.5), ty(y_row)))
        cx = tree.left + int(CX)
        presents = "".join(glyph(ch, cx - 6 + k, tree.base_y + 1, "red") for k, ch in enumerate("[#]"))
        presents += "".join(glyph(ch, cx + 4 + k, tree.base_y + 1, "cyan") for k, ch in enumerate("[=]"))
        out.append(group(presents, t_tree + SH * ROW_DT + 0.1, tx(cx), ty(tree.base_y + 1)))

    # greeting once every tree is up
    t_msg = 1.0 + 2 * 1.1 + SH * ROW_DT + 0.8
    out.append(group(
        f'<text x="{width / 2:.1f}" y="{ty(1) + 2:.1f}" font-size="22" '
        f'fill="{PALETTE["yellow"][1]}">{html.escape(MESSAGE)}</text>',
        t_msg, width / 2, ty(1)))

    fall_to = height + 40
    css = (
        f".r{{opacity:0;animation-duration:{LOOP}s;animation-iteration-count:infinite;"
        "animation-timing-function:ease-out}"
        ".tw,.st{animation-iteration-count:infinite;animation-timing-function:ease-in-out}"
        ".tw{animation-name:tw}.st{animation-name:st}"
        "@keyframes tw{0%,100%{fill:#ff5555}33%{fill:#ffd33d}66%{fill:#79c0ff}}"
        "@keyframes st{0%,100%{fill:#ffd33d}50%{fill:#30363d}}"
        ".fl0,.fl1,.fl2{opacity:.85;animation-iteration-count:infinite;animation-timing-function:linear}"
        ".fl0{animation-name:f0}.fl1{animation-name:f1}.fl2{animation-name:f2}"
        f"@keyframes f0{{from{{transform:translate(0,-20px)}}to{{transform:translate(25px,{fall_to:.0f}px)}}}}"
        f"@keyframes f1{{from{{transform:translate(0,-20px)}}to{{transform:translate(-20px,{fall_to:.0f}px)}}}}"
        f"@keyframes f2{{from{{transform:translate(0,-20px)}}to{{transform:translate(5px,{fall_to:.0f}px)}}}}"
        + "".join(keyframes.values()))

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} {height:.0f}" '
        f'width="{width:.0f}" height="{height:.0f}" text-anchor="middle" font-size="16" '
        f'font-weight="bold" font-family="\'Courier New\',Courier,monospace">'
        f"<title>Christmas ASCII scene</title><style>{css}</style>"
        f'<rect width="100%" height="100%" rx="12" fill="#0d1117"/>'
        + "".join(out) + "</svg>")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(svg)
    print(f"Wrote {path} ({len(svg) // 1024} KB)")


# ---------------------------------------------------------------------- main
if __name__ == "__main__":
    args = sys.argv[1:]
    if "--seed" in args:
        random.seed(int(args[args.index("--seed") + 1]))
    if "--svg" in args:
        i = args.index("--svg")
        target = args[i + 1] if i + 1 < len(args) and not args[i + 1].startswith("--") else "christmas.svg"
        write_svg(target)
    else:
        run_terminal()
