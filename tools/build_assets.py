# Generates every SVG asset for the Minghui2003 profile (pink pixel theme).
# Usage (from the repo root):  python tools/build_assets.py . tools/jakarta-font-face.css
import os, sys, math, html

HERE = os.path.dirname(os.path.abspath(__file__))
if __name__ == '__main__' and len(sys.argv) > 2:
    OUT, FONT_PATH = sys.argv[1], sys.argv[2]
else:  # imported (e.g. by tools/city.py)
    OUT, FONT_PATH = os.path.dirname(HERE), os.path.join(HERE, 'jakarta-font-face.css')
FONT_CSS = open(FONT_PATH, encoding='utf-8-sig').read().strip()

# ---------- tokens ----------
BG, STROKE = '#1c1118', '#3b2531'
BAY, BAYS = '#24161f', '#3a2430'
TILE = '#26171f'
TEXT, BODY, MUTED, FAINT = '#fff4f8', '#dcc2cf', '#a08593', '#4a3040'
PINK, ROSE, BLUSH, LAV, PEACH, MINT = '#ff8fb8', '#f06292', '#ffc2d9', '#c9a7f5', '#ffc4a8', '#9fe3c9'
THEME = 'cny'   # 'pink' = normal look, 'xmas' = Christmas, 'cny' = Chinese New Year
if THEME == 'cny':   # red + gold everywhere (accents keep their roles: PINK main, LAV gold, MINT jade)
    BG, STROKE, BAY, BAYS, TILE = '#1e0a0c', '#5c1f24', '#2a1013', '#4a1a1e', '#2c1115'
    TEXT, BODY, MUTED, FAINT = '#fff6e8', '#f2d3c0', '#c09080', '#5a2626'
    PINK, ROSE, BLUSH, LAV, PEACH, MINT = '#ff6b5e', '#e8323c', '#ffc9a8', '#ffd166', '#ffb15c', '#7fd1a8'
SANS = "'Jakarta', -apple-system, 'Segoe UI', Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

def esc(s): return html.escape(s, quote=False)
def save(name, s):
    os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
    with open(os.path.join(OUT, 'assets', name), 'w', encoding='utf-8', newline='\n') as f:
        f.write(s)
    print(name, len(s))

# ---------- shared helpers ----------
def step_kf(name, values, hold=0.68):
    """Hold each value, then ease to the next; last frame returns to values[0] position (duplicate)."""
    n = len(values) - 1
    seg = 100.0 / n
    out = ['@keyframes %s {' % name]
    for i in range(n):
        a = seg * i
        out.append(' %.1f%% { transform: %s; }' % (a, values[i]))
        out.append(' %.1f%% { transform: %s; animation-timing-function: cubic-bezier(.4,0,.2,1); }' % (a + seg * hold, values[i]))
    out.append(' 100%% { transform: %s; } }' % values[n])
    return ''.join(out)

def roll(cls, n, pitch):
    return step_kf(cls + '-kf', ['translateY(%dpx)' % (-pitch * i) for i in range(n + 1)])

def anim(cls, kf, dur, delay):
    return '.%s { animation: %s %.1fs %.1fs infinite; }' % (cls, kf, dur, delay)

def pixels(grid, palette, px, ox=0, oy=0):
    """grid: list of strings; merges horizontal runs into rects."""
    out = []
    for y, row in enumerate(grid):
        x = 0
        while x < len(row):
            c = row[x]
            if c in palette:
                x2 = x
                while x2 + 1 < len(row) and row[x2 + 1] == c: x2 += 1
                out.append('<rect x="%g" y="%g" width="%g" height="%g" fill="%s"/>' % (ox + x * px, oy + y * px, (x2 - x + 1) * px, px, palette[c]))
                x = x2 + 1
            else:
                x += 1
    return ''.join(out)

PIXEL_HEART = ['.##.##.', '#######', '#######', '.#####.', '..###..', '...#...']

# =====================================================================
# 1. PIXEL GIRL SPRITE (30 x 36 grid) - glasses, long wavy hair,
#    pink kebaya nyonya with floral embroidery + kerongsang, batik sarong
# =====================================================================
W, H, OX = 30, 36, 2
g = [['.'] * W for _ in range(H)]
def put(x, y, c):
    x += OX
    if 0 <= x < W and 0 <= y < H: g[y][x] = c
def span(y, a, b, c):
    for x in range(a, b + 1): put(x, y, c)

# hair crown with a centre part
for y, (a, b) in {0: (8, 16), 1: (6, 18), 2: (5, 19), 3: (4, 20)}.items(): span(y, a, b, 'K')
for y in range(4, 9): span(y, 3, 21, 'K')
for x, y in [(10, 1), (9, 2), (8, 3), (7, 4), (14, 1), (15, 2), (16, 3), (17, 4)]: put(x, y, 'k')
put(12, 0, 'k'); put(12, 1, 'k')
# long hair behind, wavy brown ends
for y in range(9, 30):
    wl = 1 if y >= 13 else 3
    wr = 23 if y >= 13 else 21
    if y >= 13 and y % 4 == 0: wl += 1
    if y >= 13 and y % 4 == 2: wr -= 1
    c = 'h' if y >= 21 else 'K'
    span(y, wl, 5, c); span(y, 19, wr, c)
for x, y in [(2, 22), (3, 24), (2, 26), (3, 28), (21, 22), (22, 24), (21, 26), (22, 28), (4, 18), (20, 18)]: put(x, y, 'H')
# face
span(6, 8, 16, 'S'); span(7, 6, 18, 'S')
for y in range(8, 17): span(y, 5, 19, 'S')
span(17, 6, 18, 'S'); span(18, 8, 16, 'S')
for x, y in [(5, 16), (19, 16), (6, 17), (18, 17), (8, 18), (16, 18)]: put(x, y, 's')
# round glasses
for x0 in (7, 14):
    span(9, x0 + 1, x0 + 2, 'G'); span(13, x0 + 1, x0 + 2, 'G')
    for y in (10, 11, 12): put(x0, y, 'G'); put(x0 + 3, y, 'G')
span(10, 11, 13, 'G')
# cheeks, closed smile, hoops
for x in (6, 18): put(x, 14, 'C')
put(10, 15, 'M'); put(14, 15, 'M'); span(16, 11, 13, 'M')
for x in (4, 20): put(x, 15, 'O'); put(x, 16, 'O')
span(19, 10, 14, 's')

# --- kebaya nyonya (pink, sheer look, embroidered front + hem) ---
span(20, 6, 18, 'B')
for y in range(21, 29): span(y, 5, 19, 'B')
for y in range(21, 24): span(y, 19, 21, 'B')        # her left shoulder / sleeve stub (waving arm attaches)
# subtle fabric shading
for y in range(21, 29): put(5, y, 'b'); put(19, y, 'b')
# deep V neckline in skin, embroidered border
span(20, 10, 14, 's'); span(21, 11, 13, 's'); put(12, 22, 's')
FL = ['F', 'R', 'V']
for i, (x, y) in enumerate([(9, 20), (10, 21), (10, 22), (11, 23), (15, 20), (14, 21), (14, 22), (13, 23)]): put(x, y, FL[i % 3])
# front opening: embroidered panels either side of the centre
for y in range(24, 29):
    put(11, y, FL[y % 3]); put(13, y, FL[(y + 1) % 3]); put(12, y, 'B')
    if y % 2 == 0: put(10, y, 'b'); put(14, y, 'b')
# kerongsang (gold brooches) down the centre
for y in (23, 25, 27): put(12, y, 'Y')
# floral sprigs on the body
for x, y in [(8, 25), (16, 25)]: put(x, y, 'R')
for x, y in [(7, 25), (17, 25)]: put(x, y, 'V')
# embroidered scalloped hem with the pointed front
span(27, 5, 19, 'B')
for x in (6, 9, 15, 18): put(x, 27, 'F')
span(28, 5, 19, 'F')
for x in (6, 9, 12, 15, 18): put(x, 28, 'R')
for x in (7, 10, 14, 17): put(x, 28, 'V')
span(29, 9, 15, 'F'); put(10, 29, 'R'); put(12, 29, 'V'); put(14, 29, 'R')
put(11, 30, 'F'); put(13, 30, 'F'); put(12, 30, 'R')

# --- batik sarong (teal with purple + pink florals) ---
for y, (a, b) in {29: (6, 18), 30: (7, 17), 31: (7, 17), 32: (7, 17), 33: (8, 16), 34: (8, 16)}.items():
    for x in range(a, b + 1):
        if g[y][x + OX] in ('F', 'R', 'V'): continue
        c = 'A'
        if (x + 2 * y) % 7 == 0: c = 'U'
        elif (3 * x + y) % 11 == 0: c = 'N'
        elif (x - y) % 7 == 0: c = 'a'
        put(x, y, c)
# wrap fold (diagonal pleat)
for x, y in [(14, 31), (15, 32), (15, 33), (16, 34)]: put(x, y, 'a')
# feet + shoes
span(35, 8, 10, 'D'); span(35, 14, 16, 'D')

# her right arm: long sleeve down the side, embroidered cuff, black bracelet
for y in range(21, 29): span(y, 3, 4, 'B')
put(3, 28, 'F'); put(4, 28, 'R')
put(3, 29, 'D'); put(4, 29, 'D')
span(30, 3, 4, 'S'); put(3, 31, 's')
# hair in front of the shoulders
for y in range(20, 27):
    c = 'h' if y >= 22 else 'K'
    put(5, y, c); put(19, y, c)
put(6, 20, 'K'); put(18, 20, 'K')
base = [''.join(r) for r in g]

def blank(): return [['.'] * W for _ in range(H)]
eo = blank()
for x0 in (8, 15):
    for y in (10, 11, 12):
        eo[y][x0 + OX] = eo[y][x0 + 1 + OX] = 'E'
    eo[10][x0 + OX] = 'W'
eye_open = [''.join(r) for r in eo]
ec = blank()
for x0 in (8, 15):
    ec[12][x0 + OX] = ec[12][x0 + 1 + OX] = 'E'
eye_closed = [''.join(r) for r in ec]

# waving arm (her left): long pink sleeve + embroidered cuff, two frames
def arm(sleeve, cuff, skin):
    a = blank()
    for x, y in sleeve: a[y][x + OX] = 'B'
    for x, y in cuff: a[y][x + OX] = 'F'
    for x, y in skin: a[y][x + OX] = 'S'
    return [''.join(r) for r in a]
hand_a = [(x, y) for x in (22, 23, 24) for y in (13, 14, 15)] + [(22, 12), (24, 12), (21, 14)]
arm_a = arm([(22, 22), (22, 21), (22, 20), (23, 19), (23, 18), (22, 19)], [(23, 17), (22, 16), (23, 16)], hand_a)
hand_b = [(x, y) for x in (24, 25, 26) for y in (13, 14, 15)] + [(24, 12), (26, 12), (23, 14)]
arm_b = arm([(22, 22), (22, 21), (23, 20), (24, 19), (24, 18), (23, 19)], [(25, 17), (24, 16), (25, 16)], hand_b)

SPR_PAL = {'K': '#4a2e3a', 'k': '#7a4c5e', 'h': '#6e3f36', 'H': '#94584a', 'S': '#ffe3d6', 's': '#f2c2b1',
           'C': '#ff9ec0', 'M': '#e0587e', 'G': '#a8705e', 'O': '#ffd38a',
           'B': '#f4a9c4', 'b': '#dc87a5', 'F': '#ff9a4d', 'R': '#e8485f', 'V': '#6dbf6a', 'Y': '#ffd166',
           'A': '#5fb3ae', 'a': '#3d8a88', 'U': '#9a7fd1', 'N': '#f28bb0',
           'D': '#1e141a', 'E': '#2a1820', 'W': '#ffffff'}

# =====================================================================
# CHRISTMAS LAYER for the banner (set XMAS = False to turn it off)
# =====================================================================
XMAS = THEME == 'xmas'
CNY = THEME == 'cny'

def xmas_layers(PX, SX, SY):
    """Returns (css, back, hat, front) SVG fragments."""
    import random
    rnd = random.Random(25)
    css = '''
  .sf { animation-name: fall; animation-timing-function: linear; animation-iteration-count: infinite; }
  @keyframes fall { from { transform: translateY(-24px); } to { transform: translateY(344px); } }
  .sw { animation: sway 3.2s ease-in-out infinite alternate; }
  .sw2 { animation-duration: 4.4s; animation-delay: -1.6s; }
  @keyframes sway { from { transform: translateX(-7px); } to { transform: translateX(7px); } }
  .bl0 { animation: bl 1.6s steps(1, end) infinite; }
  .bl1 { animation: bl 1.6s steps(1, end) -.8s infinite; }
  @keyframes bl { 0% { opacity: 1; } 50% { opacity: .25; } }
  .glow0 { animation: bl 1.6s steps(1, end) infinite; } .glow1 { animation: bl 1.6s steps(1, end) -.8s infinite; }
  .star { animation: star 2.4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
  @keyframes star { 0%, 100% { transform: scale(1); opacity: 1; } 50% { transform: scale(.75); opacity: .7; } }
  .orn0 { animation: bl 1.2s steps(1, end) infinite; } .orn1 { animation: bl 1.2s steps(1, end) -.6s infinite; }
  .hx1 { animation: hx1 9.6s steps(1, end) infinite; } .hx2 { animation: hx2 9.6s steps(1, end) infinite; }
  @keyframes hx1 { 0% { opacity: 1; } 50% { opacity: 0; } }
  @keyframes hx2 { 0% { opacity: 0; } 50% { opacity: 1; } }'''
    # --- fairy lights along the top edge ---
    lights = ''
    cols = [ROSE, '#ffd166', MINT, '#8fb8ff', PEACH]
    k = 0
    for i in range(8):
        x0, x1 = i * 150, (i + 1) * 150
        lights += '<path d="M%d 6 Q %d 34 %d 6" fill="none" stroke="#5a3a4a" stroke-width="1.5"/>' % (x0, (x0 + x1) / 2, x1)
        for t in (0.18, 0.5, 0.82):
            x = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * (x0 + x1) / 2 + t * t * x1
            y = (1 - t) ** 2 * 6 + 2 * (1 - t) * t * 34 + t * t * 6
            c = cols[k % len(cols)]
            cl = 'bl%d' % (k % 2)
            lights += ('<g class="%s"><circle cx="%.1f" cy="%.1f" r="7" fill="%s" fill-opacity=".22"/>' % (cl, x, y + 5, c) +
                       '<rect x="%.1f" y="%.1f" width="4" height="3" fill="#7a5a68"/>' % (x - 2, y - 1) +
                       '<rect x="%.1f" y="%.1f" width="6" height="7" rx="2" fill="%s"/></g>' % (x - 3, y + 2, c))
            k += 1
    # --- snowy ground ---
    ground = ('<path d="M0 304 C 120 292, 220 312, 360 300 S 600 290, 760 302 S 980 288, 1060 296 S 1160 306, 1200 298 L1200 320 L0 320 Z" fill="#fbeef4" fill-opacity=".92"/>'
              '<path d="M0 312 C 160 304, 300 318, 480 310 S 820 304, 1000 312 S 1140 308, 1200 310 L1200 320 L0 320 Z" fill="#ffffff" fill-opacity=".6"/>')
    # --- pixel christmas tree ---
    tree = ['......#......', '.....###.....', '....#####....', '.....###.....', '....#####....', '...#######...',
            '....#####....', '...#######...', '..#########..', '...#######...', '..#########..', '.###########.',
            '#############', '.....TTT.....', '.....TTT.....']
    TP, TX, TY = 6, 852, 210
    tsvg = '<g shape-rendering="crispEdges">' + pixels(tree, {'#': '#3f8f5a', 'T': '#7a4a36'}, TP, TX, TY)
    # garland highlights
    for x, y in [(6, 2), (5, 5), (8, 7), (3, 8), (6, 10), (9, 10), (2, 11), (11, 12), (4, 12)]:
        tsvg += '<rect x="%d" y="%d" width="%d" height="%d" fill="#6dbf6a"/>' % (TX + x * TP, TY + y * TP, TP, TP)
    orns = [(5, 2, ROSE), (7, 4, '#ffd166'), (4, 6, '#8fb8ff'), (8, 6, ROSE), (5, 8, '#ffd166'), (9, 8, MINT),
            (3, 10, ROSE), (7, 10, '#8fb8ff'), (10, 11, '#ffd166'), (5, 12, PINK), (1, 12, '#ffd166'), (8, 12, ROSE)]
    for i, (x, y, c) in enumerate(orns):
        tsvg += '<rect class="orn%d" x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % (i % 2, TX + x * TP + 1, TY + y * TP + 1, TP - 2, TP - 2, c)
    star = pixels(['..#..', '#####', '.###.', '##.##'], {'#': '#ffd166'}, 4, TX + 6 * TP + 3 - 10, TY - 16)
    tsvg += '<g class="star">%s</g></g>' % star
    # --- gift box ---
    gift = ['.#.#.', '..#..', '#####', '##R##', '##R##', '##R##']
    gsvg = '<g shape-rendering="crispEdges">' + pixels(gift, {'#': PINK, 'R': '#ffd166'}, 5, 800, 270) + \
           pixels(['.#.#.', '..#..'], {'#': '#ffd166'}, 5, 800, 270) + '</g>'
    gsvg += '<g shape-rendering="crispEdges">' + pixels(['####', '#RR#', '####'], {'#': MINT, 'R': '#ffffff'}, 5, 828, 280) + '</g>'
    # --- santa hat (sprite coords, rows above the hair) ---
    hat_cells = []
    def hrow(y, a, b, c):
        for x in range(a, b + 1): hat_cells.append((x, y, c))
    hrow(-6, 14, 16, 'r'); hrow(-5, 12, 17, 'r'); hrow(-4, 10, 17, 'r'); hrow(-3, 9, 17, 'r'); hrow(-2, 8, 16, 'r')
    hrow(-4, 18, 19, 'r'); hrow(-3, 18, 20, 'r'); hrow(-2, 19, 20, 'r')
    hrow(-1, 6, 18, 'w'); hrow(0, 6, 18, 'w')
    for x, y in [(15, -6), (16, -5), (17, -4), (17, -3), (16, -2)]: hat_cells.append((x, y, 'd'))
    for x, y in [(20, -1), (21, -1), (20, 0), (21, 0), (21, 1), (22, 0)]: hat_cells.append((x, y, 'w'))
    hc = {'r': '#e8485f', 'd': '#b8304a', 'w': '#fff6fa'}
    hat = ''.join('<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % ((x + 2) * PX, y * PX, PX, PX, hc[c]) for x, y, c in hat_cells)
    # --- falling snow ---
    snow = ''
    for i in range(48):
        x = rnd.uniform(10, 1190)
        d = rnd.uniform(7, 15)
        dl = -rnd.uniform(0, d)
        big = rnd.random() < 0.3
        op = rnd.uniform(.5, .95)
        if big:
            flake = ('<rect x="%.1f" y="0" width="2" height="6" fill="#fff"/><rect x="%.1f" y="2" width="6" height="2" fill="#fff"/>' % (x + 2, x))
        else:
            s = rnd.choice([2, 3, 3, 4])
            flake = '<rect x="%.1f" y="0" width="%d" height="%d" fill="#fff"/>' % (x, s, s)
        snow += ('<g class="sf" style="animation-duration:%.1fs;animation-delay:%.1fs" opacity="%.2f"><g class="sw%s">%s</g></g>'
                 % (d, dl, op, ' sw2' if i % 2 else '', flake))
    back = lights + ground + tsvg + gsvg
    front = '<g shape-rendering="crispEdges">' + snow + '</g>'
    return css, back, hat, front

# =====================================================================
# CHINESE NEW YEAR LAYER (set THEME = 'pink' to go back to the normal look)
# =====================================================================
GOLD, RED, JADE = '#ffd166', '#e8323c', '#7fd1a8'
CJK = "'Noto Sans SC', 'PingFang SC', 'Microsoft YaHei', 'Hiragino Sans GB', sans-serif"

def lantern_px(cx, top, s, body_rows=4, cls=''):
    """Classic red CNY lantern (gold caps + tassel), cx = centre x, top = y of the string top."""
    out = '<g class="%s">' % cls if cls else '<g>'
    out += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (cx - s / 2, top, s, s * 2, GOLD)
    y = top + 2 * s
    out += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (cx - 2.5 * s, y, 5 * s, s, GOLD)
    y += s
    for r in range(body_rows):
        wdt = 7 if 0 < r < body_rows - 1 else 6
        out += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (cx - wdt * s / 2, y, wdt * s, s, RED)
        out += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#ff6b5e"/>' % (cx - wdt * s / 2 + s, y, s, s)
        out += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#b81d2a"/>' % (cx - s / 2, y, s, s)
        y += s
    out += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (cx - 2.5 * s, y, 5 * s, s, GOLD)
    y += s
    out += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (cx - s / 2, y, s, s, GOLD)
    out += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (cx - 1.5 * s, y + s, 3 * s, s * 2, GOLD)
    return out + '</g>'

def cny_layers(PX, SX, SY):
    """Returns (css, back, overlay-in-sprite, front)."""
    import random
    rnd = random.Random(2027)
    css = '''
  .sf { animation-name: fall; animation-timing-function: linear; animation-iteration-count: infinite; }
  @keyframes fall { from { transform: translateY(-24px); } to { transform: translateY(344px); } }
  .sw { animation: sway 3.2s ease-in-out infinite alternate; } .sw2 { animation-duration: 4.4s; animation-delay: -1.6s; }
  @keyframes sway { from { transform: translateX(-8px) rotate(-20deg); } to { transform: translateX(8px) rotate(20deg); } }
  .swing { animation: swing 2.6s ease-in-out infinite alternate; }
  .swing2 { animation-duration: 3.1s; animation-delay: -1.2s; } .swing3 { animation-duration: 2.2s; animation-delay: -.7s; }
  @keyframes swing { from { transform: rotate(-7deg); } to { transform: rotate(7deg); } }
  .hold { animation: hold 1.8s ease-in-out infinite alternate; transform-origin: %.1fpx %.1fpx; }
  @keyframes hold { from { transform: rotate(-9deg); } to { transform: rotate(9deg); } }
  .fw { animation: fw 3.6s ease-out infinite; transform-box: fill-box; transform-origin: center; opacity: 0; }
  @keyframes fw { 0%% { transform: scale(.1); opacity: 1; } 55%% { transform: scale(1); opacity: .9; } 100%% { transform: scale(1.15); opacity: 0; } }
  .fc { animation: fc .5s steps(1, end) infinite; } .fc1 { animation-delay: -.25s; }
  @keyframes fc { 50%% { opacity: .35; } }
  .glowL { animation: glowL 2.4s ease-in-out infinite alternate; }
  @keyframes glowL { from { opacity: .35; } to { opacity: .8; } }
  .hx1 { animation: hx1 9.6s steps(1, end) infinite; } .hx2 { animation: hx2 9.6s steps(1, end) infinite; }
  @keyframes hx1 { 0%% { opacity: 1; } 50%% { opacity: 0; } }
  @keyframes hx2 { 0%% { opacity: 0; } 50%% { opacity: 1; } }''' % (0.5 * PX + 1 * PX, 26 * PX)
    back = ''
    # --- hanging lanterns along the top edge, swinging from their strings ---
    for i, (x, ln, s) in enumerate([(36, 30, 5), (520, 18, 4), (612, 40, 5), (700, 14, 4), (1168, 34, 5)]):
        back += ('<g class="swing swing%d" style="transform-origin:%dpx 0px">' % (1 + i % 3, x) +
                 '<line x1="%d" y1="0" x2="%d" y2="%d" stroke="%s" stroke-width="1.5"/>' % (x, x, ln, GOLD) +
                 '<circle class="glowL" cx="%d" cy="%.1f" r="%d" fill="#ff6b3d" fill-opacity=".25"/>' % (x, ln + 6.5 * s, 7 * s) +
                 lantern_px(x, ln, s) + '</g>')
    # --- firecracker string at the right edge ---
    fx = 1120
    fc = '<line x1="%d" y1="0" x2="%d" y2="150" stroke="%s" stroke-width="1.5"/>' % (fx, fx, GOLD)
    for k in range(9):
        y = 12 + k * 15
        side = -1 if k % 2 else 1
        fc += '<g class="fc fc%d"><rect x="%d" y="%d" width="10" height="5" rx="1" fill="%s"/><rect x="%d" y="%d" width="2" height="5" fill="%s"/></g>' % (
            k % 2, fx + (2 if side > 0 else -12), y, RED, fx + (10 if side > 0 else -12), y, GOLD)
    fc += '<g class="fc"><rect x="%d" y="152" width="4" height="4" fill="#fff3b0"/><rect x="%d" y="156" width="2" height="2" fill="%s"/></g>' % (fx - 2, fx + 3, GOLD)
    back += '<g class="swing swing2" style="transform-origin:%dpx 0px" shape-rendering="crispEdges">%s</g>' % (fx, fc)
    # --- fireworks ---
    def burst(cx, cy, r, col, delay):
        rays = ''
        for a in range(0, 360, 30):
            x2, y2 = cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))
            rays += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2" stroke-linecap="round" stroke-dasharray="3 4"/>' % (cx, cy, x2, y2, col)
            rays += '<rect x="%.1f" y="%.1f" width="3" height="3" fill="%s"/>' % (x2 - 1.5, y2 - 1.5, col)
        return '<g class="fw" style="animation-delay:%.1fs">%s</g>' % (delay, rays)
    back += burst(860, 190, 34, GOLD, 0) + burst(1150, 250, 26, '#ff6b5e', 1.3) + burst(470, 60, 22, GOLD, 2.2) + burst(700, 296, 16, '#ffb15c', 3.0)
    # --- 福 diamond sign ---
    back += ('<g transform="translate(812 262) rotate(45)"><rect x="-26" y="-26" width="52" height="52" rx="4" fill="%s" stroke="%s" stroke-width="2"/></g>' % (RED, GOLD) +
             '<text x="812" y="274" text-anchor="middle" style="font-family:%s;font-weight:900;font-size:34px;fill:%s">福</text>' % (CJK, GOLD))
    # --- mandarin oranges by her feet ---
    oranges = ''
    for ox, oy in [(898, 278), (918, 284), (906, 266)]:
        oranges += pixels(['.###.', '#####', '#####', '#####', '.###.'], {'#': '#ff9a1f'}, 4, ox, oy)
        oranges += '<rect x="%d" y="%d" width="4" height="4" fill="#ffc46b"/>' % (ox + 4, oy + 4)
        oranges += '<rect x="%d" y="%d" width="8" height="4" fill="%s"/>' % (ox + 8, oy - 4, JADE)
    back += '<g shape-rendering="crispEdges">%s</g>' % oranges
    # --- the lantern she holds on a little stick (sprite coords, OX = 2) ---
    def sp(x, y, w=1, h=1, c=GOLD): return '<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % ((x + 2) * PX, y * PX, w * PX, h * PX, c)
    stick = sp(2, 29) + sp(1, 28) + sp(0, 27) + sp(-1, 26)
    held = ('<g class="hold">' + sp(-1, 27) + sp(-3, 28, 5) +
            ''.join(sp(-4, y, 7, 1, RED) + sp(-3, y, 1, 1, '#ff6b5e') + sp(-1, y, 1, 1, '#b81d2a') for y in (29, 30, 31, 32)) +
            sp(-3, 33, 5) + sp(-1, 34) + sp(-2, 35, 3) + '</g>')
    overlay = stick + held
    # --- falling gold coins + plum blossom petals ---
    front = ''
    for i in range(44):
        x = rnd.uniform(10, 1190); d = rnd.uniform(7, 15); dl = -rnd.uniform(0, d); op = rnd.uniform(.55, .95)
        if i % 3 == 0:   # gold coin with a square hole
            f = '<rect x="%.1f" y="0" width="6" height="6" rx="1" fill="%s"/><rect x="%.1f" y="2" width="2" height="2" fill="#8a5a10"/>' % (x, GOLD, x + 2)
        else:            # plum blossom petal
            s = rnd.choice([3, 4])
            f = '<rect x="%.1f" y="0" width="%d" height="%d" rx="1.5" fill="%s"/>' % (x, s, s, rnd.choice(['#ff9eb5', '#ffc2d1', '#ff6b8a']))
        front += '<g class="sf" style="animation-duration:%.1fs;animation-delay:%.1fs" opacity="%.2f"><g class="sw%s">%s</g></g>' % (d, dl, op, ' sw2' if i % 2 else '', f)
    return css, back, overlay, '<g shape-rendering="crispEdges">' + front + '</g>'

# =====================================================================
# 2. BANNER (1200 x 320)
# =====================================================================
def banner():
    lines = ['mechanical engineering @ UKM', 'IoT, robotics & edge-AI builder',
             'national champion, ASEAN DSE 2026', ('gong xi fa cai, happy 2027!' if CNY else 'backpack, camera, curious mind')]
    CW, T, X, Y = 19.2, 16.0, 100, 244     # 32px mono = 0.6em per char
    css = []
    clips, texts, carets = [], [], []
    for i, s in enumerate(lines):
        n = len(s); w = n * CW
        a = 25.0 * i
        css.append('#c%d { animation: t%d %.1fs infinite; }' % (i, i, T))
        css.append('@keyframes t%d { 0%% { width: 0; } %.2f%% { width: 0; animation-timing-function: steps(%d, end); } %.2f%% { width: %.1fpx; } %.2f%% { width: %.1fpx; animation-timing-function: steps(%d, end); } %.2f%% { width: 0; } 100%% { width: 0; } }'
                   % (i, a, n, a + 10.5, w + 4, a + 20, w + 4, n, a + 24.5))
        css.append('#k%d { animation: m%d %.1fs infinite, v%d %.1fs steps(1, end) infinite; opacity: 0; }' % (i, i, T, i, T))
        css.append('@keyframes m%d { 0%% { transform: translateX(0); } %.2f%% { transform: translateX(0); animation-timing-function: steps(%d, end); } %.2f%% { transform: translateX(%.1fpx); } %.2f%% { transform: translateX(%.1fpx); animation-timing-function: steps(%d, end); } %.2f%% { transform: translateX(0); } 100%% { transform: translateX(0); } }'
                   % (i, a, n, a + 10.5, w, a + 20, w, n, a + 24.5))
        css.append('@keyframes v%d { 0%% { opacity: 0; } %.2f%% { opacity: 1; } %.2f%% { opacity: 0; } 100%% { opacity: 0; } }' % (i, a, a + 24.5))
        clips.append('<clipPath id="cl%d"><rect id="c%d" x="%d" y="%d" height="46" width="0"/></clipPath>' % (i, i, X - 2, Y - 36))
        texts.append('<text class="typed" x="%d" y="%d" textLength="%.1f" lengthAdjust="spacing" clip-path="url(#cl%d)">%s</text>' % (X, Y, w, i, esc(s)))
        carets.append('<g id="k%d"><rect class="caret" x="%d" y="%d" width="15" height="34" rx="1"/></g>' % (i, X + 1, Y - 28))

    PX, SX, SY = 7, 948, (48 if XMAS else 34)
    x_css, x_back, x_hat, x_front = xmas_layers(PX, SX, SY) if XMAS else (cny_layers(PX, SX, SY) if CNY else ('', '', '', ''))
    sprite = (
        '<g class="bob">'
        + pixels(base, SPR_PAL, PX)
        + x_hat
        + '<g class="eo">' + pixels(eye_open, SPR_PAL, PX) + '</g>'
        + '<g class="ec">' + pixels(eye_closed, SPR_PAL, PX) + '</g>'
        + '<g class="wa">' + pixels(arm_a, SPR_PAL, PX) + '</g>'
        + '<g class="wb">' + pixels(arm_b, SPR_PAL, PX) + '</g>'
        + '</g>')
    # pixel speech bubble, stepped corners
    bx, by, bw, bh, p = (742, 58, 196, 60, 6) if (XMAS or CNY) else (770, 58, 168, 60, 6)
    bubble = (
        '<g class="pop">'
        '<rect x="%d" y="%d" width="%d" height="%d" fill="#120a10"/>' % (bx + p, by - p, bw - 2 * p, bh + 2 * p) +
        '<rect x="%d" y="%d" width="%d" height="%d" fill="#120a10"/>' % (bx, by, bw, bh) +
        '<rect x="%d" y="%d" width="%d" height="%d" fill="#fff0f6"/>' % (bx + p, by, bw - 2 * p, bh) +
        '<rect x="%d" y="%d" width="%d" height="%d" fill="#fff0f6"/>' % (bx, by + p, bw, bh - 2 * p) +
        # tail toward her face
        '<rect x="%d" y="%d" width="18" height="6" fill="#fff0f6"/>' % (bx + bw - 6, by + 30) +
        '<rect x="%d" y="%d" width="12" height="6" fill="#fff0f6"/>' % (bx + bw + 6, by + 36) +
        '<rect x="%d" y="%d" width="6" height="6" fill="#fff0f6"/>' % (bx + bw + 18, by + 42) +
        (('<text class="hello hx1" x="%d" y="%d" text-anchor="middle">Hello!</text>' % (bx + bw // 2 - 12, by + 40) +
          ('<text class="hello hx2" x="%d" y="%d" text-anchor="middle" style="font-size:21px">Merry Xmas!</text>' % (bx + bw // 2 - 14, by + 38) if XMAS else
          '<text class="hello hx2" x="%d" y="%d" text-anchor="middle" style="font-family:%s;font-size:25px;font-weight:900">新年快乐!</text>' % (bx + bw // 2 - 14, by + 40, CJK))) if (XMAS or CNY) else
         '<text class="hello" x="%d" y="%d" text-anchor="middle">Hello!</text>' % (bx + bw // 2 - 8, by + 40)) +
        pixels(PIXEL_HEART, {'#': ROSE}, 3, bx + bw - 40, by + 21) +
        '</g>')
    sparks = ''
    for i, (x, y, s, c) in enumerate([(930, 60, 3, PEACH), (1180, 120, 3, LAV), (1150, 40, 2, BLUSH), (905, 230, 2, MINT), (1172, 250, 3, PINK), (720, 40, 2, LAV)]):
        sparks += ('<g class="tw tw%d" transform="translate(%d %d)">' % (i, x, y) +
                   '<rect x="%g" y="%g" width="%g" height="%g" fill="%s"/>' % (-s / 2, -1.5 * s, s, 3 * s, c) +
                   '<rect x="%g" y="%g" width="%g" height="%g" fill="%s"/>' % (-1.5 * s, -s / 2, 3 * s, s, c) + '</g>')
    tw_css = ''.join('.tw%d { animation-delay: %.1fs; }' % (i, d) for i, d in enumerate([0, .9, 1.7, .4, 2.3, 1.2]))
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="320" viewBox="0 0 1200 320" role="img" aria-label="Hi there, I'm Wong Ming Hui: mechanical engineering student at UKM, building IoT, robotics and edge-AI projects">
<style>
  %s
  .bg-glow { animation: glow 7s ease-in-out infinite alternate; transform-origin: 1040px 150px; }
  @keyframes glow { from { opacity: .6; transform: scale(1); } to { opacity: 1; transform: scale(1.1); } }
  .dots { animation: drift 20s linear infinite; }
  @keyframes drift { from { transform: translate(0, 0); } to { transform: translate(-24px, -24px); } }
  .hi { font: 700 20px %s; fill: %s; letter-spacing: 3px; }
  .name { font-family: %s; font-weight: 800; font-size: 76px; letter-spacing: -2.4px; fill: %s; }
  .name tspan { fill: %s; }
  .typed { font: 500 32px %s; fill: %s; }
  .prompt { font: 700 32px %s; fill: %s; }
  .caret { fill: %s; animation: blink 1s steps(1) infinite; }
  @keyframes blink { 50%% { opacity: 0; } }
  .hello { font-family: %s; font-weight: 800; font-size: 26px; fill: %s; letter-spacing: -.5px; }
  .in { opacity: 0; animation: rise .9s cubic-bezier(.2,.8,.2,1) forwards; }
  .d1 { animation-delay: .1s; } .d2 { animation-delay: .35s; } .d3 { animation-delay: .6s; } .d4 { animation-delay: .5s; }
  @keyframes rise { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
  .bob { animation: bob 1.4s steps(1, end) infinite; }
  @keyframes bob { 0%% { transform: translateY(0); } 50%% { transform: translateY(-7px); } }
  .shadow { animation: shad 1.4s steps(1, end) infinite; transform-box: fill-box; transform-origin: center; }
  @keyframes shad { 0%% { transform: scaleX(1); opacity: .5; } 50%% { transform: scaleX(.86); opacity: .32; } }
  .wa { animation: wa .7s steps(1, end) infinite; }
  .wb { animation: wb .7s steps(1, end) infinite; }
  @keyframes wa { 0%% { opacity: 1; } 50%% { opacity: 0; } }
  @keyframes wb { 0%% { opacity: 0; } 50%% { opacity: 1; } }
  .eo { animation: eo 4.2s steps(1, end) infinite; }
  .ec { animation: ec 4.2s steps(1, end) infinite; }
  @keyframes eo { 0%% { opacity: 1; } 90%% { opacity: 0; } 94%% { opacity: 1; } }
  @keyframes ec { 0%% { opacity: 0; } 90%% { opacity: 1; } 94%% { opacity: 0; } }
  .pop { animation: pop 4.8s infinite; transform-box: fill-box; transform-origin: 100%% 70%%; }
  @keyframes pop { 0%% { transform: scale(0); } 6%% { transform: scale(1.12); } 10%% { transform: scale(1); } 84%% { transform: scale(1); } 90%% { transform: scale(0); } 100%% { transform: scale(0); } }
  .tw { animation: tw 3s steps(3, end) infinite; opacity: 0; }
  @keyframes tw { 0%% { opacity: 0; } 30%% { opacity: 1; } 60%% { opacity: .35; } 100%% { opacity: 0; } }
  %s
  %s
  %s
</style>
<defs>
  <pattern id="dot" width="24" height="24" patternUnits="userSpaceOnUse"><rect x="1" y="1" width="2" height="2" fill="%s" fill-opacity=".14"/></pattern>
  <radialGradient id="g1" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(1040 150) scale(330 260)">
    <stop offset="0" stop-color="%s" stop-opacity=".42"/><stop offset=".5" stop-color="%s" stop-opacity=".14"/><stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>
  <radialGradient id="g2" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(60 320) scale(460 230)">
    <stop offset="0" stop-color="%s" stop-opacity=".30"/><stop offset=".55" stop-color="%s" stop-opacity=".10"/><stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>
  <clipPath id="frame"><rect width="1200" height="320" rx="28"/></clipPath>
  %s
</defs>
<g clip-path="url(#frame)">
<rect width="1200" height="320" fill="%s"/>
<g class="dots"><rect x="0" y="0" width="1240" height="360" fill="url(#dot)"/></g>
<rect class="bg-glow" width="1200" height="320" fill="url(#g1)"/>
<rect width="1200" height="320" fill="url(#g2)"/>
<circle cx="1056" cy="168" r="122" fill="none" stroke="%s" stroke-opacity=".25" stroke-dasharray="4 8"/>
%s
%s
<g class="in d1"><text class="hi" x="100" y="94">HI THERE, I&#8217;M</text></g>
<g class="in d2"><text class="name" x="94" y="172">Wong Ming Hui<tspan>.</tspan></text></g>
<g class="in d3">
  <text class="prompt" x="68" y="%d">&#8250;</text>
  %s
  %s
</g>
<g class="in d4">
  <ellipse class="shadow" cx="%d" cy="%d" rx="70" ry="9" fill="#000"/>
  <g transform="translate(%d %d)" shape-rendering="crispEdges">%s</g>
  <g shape-rendering="crispEdges">%s</g>
</g>
%s
</g>
<rect x=".5" y=".5" width="1199" height="319" rx="28" fill="none" stroke="%s"/>
</svg>''' % (FONT_CSS, MONO, PINK, SANS, TEXT, PINK, MONO, BODY, MONO, PINK, PINK, SANS, ROSE,
             '\n  '.join(css), tw_css, x_css, BLUSH, PINK, ROSE, ROSE, PEACH, LAV, PEACH, ''.join(clips), BG, PINK, sparks, x_back,
             Y, ''.join(texts), ''.join(carets), SX + 14 * PX, SY + 36 * PX + 6, SX, SY, sprite, bubble, x_front, STROKE)
    save('banner.svg', svg)

# =====================================================================
# 3. DIVIDER (1200 x 16)
# =====================================================================
def divider():
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="16" viewBox="0 0 1200 16" aria-hidden="true">
<style>.r { animation: run 9s cubic-bezier(.45,0,.55,1) infinite; } @keyframes run { from { transform: translateX(-560px); } to { transform: translateX(1200px); } }</style>
<defs>
  <pattern id="pd" width="10" height="16" patternUnits="userSpaceOnUse"><rect x="0" y="7" width="4" height="2" fill="%s" fill-opacity=".45"/></pattern>
  <linearGradient id="l" x1="0" x2="1">
    <stop offset="0" stop-color="%s" stop-opacity="0"/><stop offset=".25" stop-color="%s" stop-opacity=".7"/>
    <stop offset=".6" stop-color="%s"/><stop offset=".9" stop-color="%s"/><stop offset="1" stop-color="%s" stop-opacity="0"/>
  </linearGradient>
</defs>
<rect width="1200" height="16" fill="url(#pd)"/>
<g class="r" shape-rendering="crispEdges">
  <rect x="0" y="6" width="500" height="4" fill="url(#l)"/>
  %s
</g>
</svg>''' % (FAINT, PEACH, PEACH, PINK, LAV, LAV, pixels(PIXEL_HEART, {'#': PINK}, 2, 498, 2))
    save('divider.svg', svg)

# =====================================================================
# 4. PROJECT CARDS (1200 x 240)
# =====================================================================
def tags_svg(tags, right=712):
    widths = [int(len(t) * 6.9 + 26) for t in tags]
    x = right - (sum(widths) + 8 * (len(tags) - 1))
    out = '<g transform="translate(%d 38)">' % x
    for t, w in zip(tags, widths):
        out += '<rect x="0" y="0" width="%d" height="24" rx="12" fill="%s" stroke="%s"/><text class="tag" x="%g" y="16" text-anchor="middle">%s</text>' % (w, TILE, STROKE, w / 2, esc(t))
        out = out.replace('<rect x="0"', '<rect x="0"', 1)
        out += ''
        x_shift = w + 8
        out += '<g transform="translate(%d 0)">' % x_shift
    out += '</g>' * len(tags) + '</g>'
    return out

def card(fname, accent, kicker, t1, t2, d1, d2, footer, tags, head, right, extra_css, aria):
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="240" viewBox="0 0 1200 240" role="img" aria-label="%s">
<style>
  %s
  text { font-family: %s; }
  .k { font-weight: 700; font-size: 12px; fill: %s; letter-spacing: 2.4px; }
  .t { font-weight: 800; font-size: 42px; fill: %s; letter-spacing: -1.4px; }
  .t tspan { fill: %s; }
  .p { font-weight: 400; font-size: 17px; fill: %s; }
  .u { font-weight: 700; font-size: 15px; fill: %s; }
  .tag { font-weight: 600; font-size: 11.5px; fill: %s; }
  .num { font-weight: 800; font-size: 38px; fill: %s; letter-spacing: -1.2px; font-variant-numeric: tabular-nums; }
  .sub { font-weight: 600; font-size: 12px; fill: %s; font-variant-numeric: tabular-nums; }
  .ax { font-weight: 600; font-size: 10px; fill: %s; }
  .pill { font-weight: 700; font-size: 11.5px; letter-spacing: 1px; }
  .live { animation: pulse 2.2s ease-out infinite; transform-box: fill-box; transform-origin: center; }
  @keyframes pulse { 0%% { opacity: .75; transform: scale(1); } 100%% { opacity: 0; transform: scale(2.6); } }
  %s
</style>
<defs>
  <linearGradient id="edge" x1="0" x2="1"><stop offset="0" stop-color="%s" stop-opacity="0"/><stop offset=".5" stop-color="%s" stop-opacity=".9"/><stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient>
  <clipPath id="vclip"><rect x="0" y="0" width="150" height="44"/></clipPath>
  <clipPath id="sclip"><rect x="0" y="0" width="150" height="18"/></clipPath>
  <clipPath id="pclip"><rect x="0" y="0" width="110" height="22" rx="11"/></clipPath>
  <clipPath id="bay"><rect width="204" height="124" rx="14"/></clipPath>
</defs>
<rect x=".5" y=".5" width="1199" height="239" rx="26" fill="%s" stroke="%s"/>
<rect x="8.5" y="8.5" width="1183" height="223" rx="20" fill="none" stroke="%s" stroke-opacity=".18" stroke-dasharray="3 6"/>
<rect x="120" y="0" width="520" height="2" fill="url(#edge)"/>
<g transform="translate(40 0)">
  <g shape-rendering="crispEdges">%s</g><g class="live" shape-rendering="crispEdges">%s</g>
  <text class="k" x="22" y="55">%s</text>
  %s
  <text class="t" x="0" y="112">%s <tspan>%s</tspan></text>
  <text class="p" x="0" y="150">%s</text>
  <text class="p" x="0" y="176">%s</text>
  <text class="u" x="0" y="206">%s</text>
</g>
<line x1="752" y1="40" x2="752" y2="204" stroke="%s" stroke-dasharray="2 5"/>
<g transform="translate(792 0)">
  <text class="k" x="0" y="55">%s</text>
  %s
</g>
</svg>''' % (esc(aria), FONT_CSS, SANS, MUTED, TEXT, accent, BODY, accent, BODY, TEXT, MUTED, MUTED, extra_css,
             accent, accent, accent, BG, STROKE, accent,
             pixels(PIXEL_HEART, {'#': accent}, 2, -2, 45), pixels(PIXEL_HEART, {'#': accent}, 2, -2, 45),
             esc(kicker), tags_svg(tags), esc(t1), esc(t2), esc(d1), esc(d2), esc(footer), STROKE, esc(head), right)
    save(fname, svg)

def metric_block(values, subs, accent, bar_note, pill_labels=None, pill_static=None):
    v = ''.join('<text class="num" x="0" y="%d">%s</text>' % (36 + 48 * i, esc(s)) for i, s in enumerate(values + values[:1]))
    s = ''.join('<text class="sub" x="0" y="%d">%s</text>' % (14 + 20 * i, esc(t)) for i, t in enumerate(subs + subs[:1]))
    out = ('<g transform="translate(0 78)" clip-path="url(#vclip)"><g class="rval">%s</g></g>' % v +
           '<g transform="translate(0 132)" clip-path="url(#sclip)"><g class="rsub">%s</g></g>' % s +
           '<rect x="0" y="162" width="136" height="6" rx="3" fill="%s"/>' % FAINT +
           '<rect class="bar" x="0" y="162" width="136" height="6" rx="3" fill="%s"/>' % accent)
    if pill_labels:
        pl = ''.join('<text class="pill" x="55" y="%d" text-anchor="middle" fill="%s">%s</text>' % (15 + 22 * i, c, esc(t)) for i, (t, c) in enumerate(pill_labels + pill_labels[:1]))
        out += ('<g transform="translate(0 178)"><rect width="110" height="22" rx="11" fill="%s" fill-opacity=".14"/>' % accent +
                '<g clip-path="url(#pclip)"><g class="rpill">%s</g></g></g>' % pl)
    else:
        out += ('<rect x="0" y="178" width="110" height="22" rx="11" fill="%s" fill-opacity=".14"/>' % accent +
                '<text class="pill" x="55" y="193" text-anchor="middle" fill="%s">%s</text>' % (accent, esc(pill_static)))
    return out

def sync_css(prefix, dur, delay, n, extra):
    """standard rolling css for value/sub/pill + bar(scaleX) + any extra (cls, values) pairs."""
    css = [roll('rval', n, 48), anim('rval', 'rval-kf', dur, delay),
           roll('rsub', n, 20), anim('rsub', 'rsub-kf', dur, delay),
           roll('rpill', n, 22), anim('rpill', 'rpill-kf', dur, delay)]
    for cls, vals, origin in extra:
        css.append(step_kf(cls + '-kf', vals + vals[:1]))
        css.append(anim(cls, cls + '-kf', dur, delay))
        if origin: css.append('.%s { transform-origin: %s; transform-box: %s; }' % (cls, origin[0], origin[1]))
    return '\n  '.join(css)

# ---------- BEACON ----------
def beacon():
    A = PEACH
    depths = [0.4, 1.3, 0.9, 1.8]
    vals = ['%.1f m' % d for d in depths]
    subs = ['Zone A · risk 0.21', 'Zone C · risk 0.74', 'Zone B · risk 0.48', 'Zone D · risk 0.93']
    pills = [('LOW', MINT), ('HIGH', PINK), ('MEDIUM', PEACH), ('CRITICAL', ROSE)]
    dur, delay = 12.4, 0.0
    css = sync_css('b', dur, delay, 4, [
        ('bar', ['scaleX(%.3f)' % (d / 2.0) for d in depths], ('0 0', 'view-box')),
        ('water', ['scaleY(%.3f)' % (d / 2.0) for d in depths], ('50% 100%', 'fill-box')),
        ('hot', ['translate(%d, %d)' % p for p in [(30, 36), (112, 64), (60, 90), (96, 26)]], None),
    ])
    css += '''
  .ping { animation: ping 2.6s ease-out infinite; transform-box: fill-box; transform-origin: center; }
  .ping2 { animation-delay: 1.3s; }
  @keyframes ping { 0% { transform: scale(.2); opacity: .9; } 100% { transform: scale(1); opacity: 0; } }
  .pkt { animation: pkt 4.2s linear infinite; }
  @keyframes pkt { 0% { transform: translate(30px, 36px); } 25% { transform: translate(64px, 62px); } 50% { transform: translate(112px, 64px); } 75% { transform: translate(96px, 26px); } 100% { transform: translate(30px, 36px); } }
  .pkt2 { animation: pkt2 3.4s linear infinite; }
  @keyframes pkt2 { 0% { transform: translate(64px, 62px); } 50% { transform: translate(60px, 90px); } 100% { transform: translate(64px, 62px); } }
  .wave { animation: wave 3s linear infinite; }
  @keyframes wave { from { transform: translateX(0); } to { transform: translateX(-16px); } }'''
    nodes = [(30, 36), (96, 26), (112, 64), (60, 90)]
    links = ''.join('<line x1="64" y1="62" x2="%d" y2="%d" stroke="%s" stroke-opacity=".55" stroke-dasharray="2 3"/>' % (x, y, A) for x, y in nodes)
    links += '<polyline points="30,36 96,26 112,64 60,90 30,36" fill="none" stroke="%s" stroke-opacity=".25"/>' % A
    grid = ''.join('<line x1="%d" y1="0" x2="%d" y2="124" stroke="#2e1d28"/>' % (x, x) for x in range(16, 140, 16))
    grid += ''.join('<line x1="0" y1="%d" x2="140" y2="%d" stroke="#2e1d28"/>' % (y, y) for y in range(16, 124, 16))
    river = '<path d="M-4 104 C 30 86, 52 118, 86 100 S 130 76, 142 84 L142 124 L-4 124 Z" fill="%s" fill-opacity=".16"/>' % LAV
    nodesvg = ''.join('<rect x="%d" y="%d" width="6" height="6" fill="%s"/>' % (x - 3, y - 3, A) for x, y in nodes)
    waves = ''.join('<rect x="%d" y="0" width="8" height="3" fill="%s"/>' % (x, LAV) for x in range(0, 64, 16))
    bay = ('<g transform="translate(164 76)"><rect width="204" height="124" rx="14" fill="%s" stroke="%s"/>' % (BAY, BAYS) +
           '<g clip-path="url(#bay)">' + grid + river + links +
           '<g class="hot"><rect x="-9" y="-9" width="18" height="18" fill="none" stroke="%s" stroke-width="1.5" shape-rendering="crispEdges"/></g>' % ROSE +
           '<circle class="ping" cx="64" cy="62" r="34" fill="none" stroke="%s" stroke-width="1.5"/>' % A +
           '<circle class="ping ping2" cx="64" cy="62" r="34" fill="none" stroke="%s" stroke-width="1.5"/>' % A +
           '<g shape-rendering="crispEdges">' + nodesvg +
           '<rect x="59" y="57" width="10" height="10" fill="%s"/><rect x="62" y="60" width="4" height="4" fill="%s"/>' % (A, BG) +
           '<g class="pkt"><rect x="-2" y="-2" width="4" height="4" fill="#fff"/></g>' +
           '<g class="pkt2"><rect x="-2" y="-2" width="4" height="4" fill="%s"/></g></g>' % MINT +
           # depth gauge
           '<line x1="146" y1="10" x2="146" y2="114" stroke="%s"/>' % BAYS +
           '<rect x="158" y="14" width="30" height="96" rx="6" fill="#1a0f16" stroke="%s"/>' % BAYS +
           '<clipPath id="gclip"><rect x="159" y="15" width="28" height="94" rx="5"/></clipPath>' +
           '<g clip-path="url(#gclip)"><g class="water"><rect x="159" y="15" width="28" height="94" fill="%s" fill-opacity=".55"/></g></g>' % LAV +
           '<line x1="154" y1="38" x2="158" y2="38" stroke="%s"/><line x1="154" y1="62" x2="158" y2="62" stroke="%s"/><line x1="154" y1="86" x2="158" y2="86" stroke="%s"/>' % (MUTED, MUTED, MUTED) +
           '<text class="ax" x="173" y="10" text-anchor="middle" style="font-size:9px">2 m</text>' +
           '</g></g>')
    right = metric_block(vals, subs, A, '', pill_labels=pills) + bay
    card('project-beacon.svg', A, 'NATIONAL CHAMPION · REGIONAL RUNNER-UP', 'BEACON', 'Crisis AI',
         'Offline mesh network + edge-AI pipeline for flood crisis dispatch:',
         'U-Net depth segmentation, XGBoost risk scoring, live command map.',
         'beacon-relief.vercel.app · built with Joe →', ['U-Net', 'XGBoost', 'Edge AI'],
         'FLOOD INTEL · LIVE', right, css,
         'BEACON Crisis AI: National Champion and Regional 1st Runner-Up of ASEAN Data Science Explorers 2026. An offline mesh network and edge-AI pipeline for flood crisis dispatch with U-Net depth segmentation, XGBoost risk scoring and a live command map.')

# ---------- FUZZY ----------
def fuzzy():
    A = PINK
    angles = [28.4, 9.6, 21.7, 16.2]
    vals = ['%.1f°' % a for a in angles]
    subs = ['8 m · 40 km/h', '35 m · 60 km/h', '15 m · 90 km/h', '22 m · 50 km/h']
    dur, delay = 8.6, -2.3
    css = sync_css('f', dur, delay, 4, [
        ('bar', ['scaleX(%.3f)' % (a / 45) for a in angles], ('0 0', 'view-box')),
        ('cog', ['translateX(%.1fpx)' % (18 + a / 45 * 168) for a in angles], None),
        ('car', ['translateY(%.1fpx)' % (a / 45 * 34) for a in angles], None),
    ])
    css += '''
  .lane { animation: lane 1.1s linear infinite; }
  @keyframes lane { from { transform: translateX(0); } to { transform: translateX(-20px); } }'''
    car = pixels(['.####.', '######', '#.##.#', '######', '.#..#.'], {'#': A}, 3, -9, -7)
    obstacle = pixels(['####', '#..#', '####'], {'#': PEACH}, 3, 150, 16)
    lanes = ''.join('<rect x="%d" y="34" width="10" height="2" fill="%s"/>' % (x, MUTED) for x in range(0, 240, 20))
    bay = ('<g transform="translate(164 76)"><rect width="204" height="124" rx="14" fill="%s" stroke="%s"/>' % (BAY, BAYS) +
           '<g clip-path="url(#bay)">' +
           '<rect x="0" y="10" width="204" height="52" fill="#1a0f16"/>' +
           '<line x1="0" y1="10" x2="204" y2="10" stroke="%s"/><line x1="0" y1="62" x2="204" y2="62" stroke="%s"/>' % (BAYS, BAYS) +
           '<g class="lane" shape-rendering="crispEdges">%s</g>' % lanes +
           '<g shape-rendering="crispEdges">%s</g>' % obstacle +
           '<g transform="translate(44 23)"><g class="car" shape-rendering="crispEdges">%s</g></g>' % car +
           # membership plot
           '<line x1="18" y1="110" x2="186" y2="110" stroke="%s"/>' % BAYS +
           '<path d="M18 110 L60 74 L102 110" fill="none" stroke="%s" stroke-width="1.2" stroke-dasharray="3 2.5"/>' % FAINT +
           '<path d="M102 110 L144 74 L186 110" fill="none" stroke="%s" stroke-width="1.2" stroke-dasharray="3 2.5"/>' % FAINT +
           '<path d="M38 110 L62 86 L120 86 L144 110 Z" fill="%s" fill-opacity=".22" stroke="%s" stroke-width="1.6" stroke-linejoin="round"/>' % (A, A) +
           '<g class="cog"><line x1="0" y1="70" x2="0" y2="110" stroke="#fff" stroke-opacity=".85" stroke-width="1.2" stroke-dasharray="2 2"/>' +
           '<rect x="-4" y="88" width="8" height="8" fill="%s" stroke="%s" stroke-width="1.5"/></g>' % (A, BG) +
           '<text class="ax" x="18" y="122" style="font-size:9px">0°</text><text class="ax" x="186" y="122" text-anchor="end" style="font-size:9px">45°</text>' +
           '</g></g>')
    right = metric_block(vals, subs, A, '', pill_static='STEER ANGLE') + bay
    card('project-fuzzy.svg', A, 'AI IN MANUFACTURING · KKMM4843', 'Fuzzy', 'Steering',
         'Mamdani fuzzy controller that picks a steering angle from',
         'obstacle distance and speed, with 12 rules and centroid output.',
         'minghui2003.github.io/Fuzzy_Steering_A202101 →', ['Mamdani FIS', 'Python', 'Live sim'],
         'MAMDANI FIS · CENTROID', right, css,
         'Fuzzy Steering: a Mamdani fuzzy inference controller that picks a steering angle from obstacle distance and vehicle speed, with an interactive simulator.')

# ---------- QUANTUM ----------
def quantum():
    A = LAV
    probs = [0.50, 0.85, 0.15, 0.97]
    thetas = [math.degrees(2 * math.asin(math.sqrt(p))) for p in probs]
    vals = ['%.2f' % p for p in probs]
    subs = ['θ = %.0f° · P(|1⟩)' % t for t in thetas]
    dur, delay = 10.2, -4.7
    css = sync_css('q', dur, delay, 4, [
        ('bar', ['scaleX(%.3f)' % p for p in probs], ('0 0', 'view-box')),
        ('vec', ['rotate(%.1fdeg)' % t for t in thetas], None),
    ])
    css += '''
  .spin { animation: spin 6s linear infinite; transform-box: fill-box; transform-origin: center; }
  @keyframes spin { 0% { transform: scaleX(1); } 50% { transform: scaleX(.2); } 100% { transform: scaleX(1); } }
  .qp { animation: qp 2.8s linear infinite; }
  @keyframes qp { from { transform: translateX(0); } to { transform: translateX(62px); } }
  .qp2 { animation-delay: -1.4s; }'''
    cx, cy, r = 66, 60, 42
    sphere = ('<circle cx="%d" cy="%d" r="%d" fill="%s" fill-opacity=".06" stroke="%s" stroke-width="1.4"/>' % (cx, cy, r, A, A) +
              '<ellipse cx="%d" cy="%d" rx="%d" ry="11" fill="none" stroke="%s" stroke-opacity=".5" stroke-dasharray="3 3"/>' % (cx, cy, r, A) +
              '<ellipse class="spin" cx="%d" cy="%d" rx="11" ry="%d" fill="none" stroke="%s" stroke-opacity=".3"/>' % (cx, cy, r, A) +
              '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-dasharray="2 3"/>' % (cx, cy - r - 6, cx, cy + r + 6, MUTED) +
              '<text class="ax" x="%d" y="%d" text-anchor="middle">0</text>' % (cx + 10, cy - r - 2) +
              '<text class="ax" x="%d" y="%d" text-anchor="middle">1</text>' % (cx + 10, cy + r + 10) +
              '<g transform="translate(%d %d)"><g class="vec"><line x1="0" y1="0" x2="0" y2="-38" stroke="#fff" stroke-width="2"/>' % (cx, cy) +
              '<rect x="-4" y="-42" width="8" height="8" fill="%s" stroke="%s" stroke-width="1.5" shape-rendering="crispEdges"/></g>' % (A, BG) +
              '<rect x="-3" y="-3" width="6" height="6" fill="%s"/></g>' % A)
    wires = ''
    for y in (38, 84):
        wires += '<line x1="130" y1="%d" x2="194" y2="%d" stroke="%s"/>' % (y, y, MUTED)
    gates = ('<rect x="138" y="30" width="16" height="16" rx="3" fill="%s" stroke="%s"/><text class="ax" x="146" y="42" text-anchor="middle" style="fill:%s">H</text>' % (BAY, A, A) +
             '<rect x="138" y="76" width="16" height="16" rx="3" fill="%s" stroke="%s"/><text class="ax" x="146" y="88" text-anchor="middle" style="fill:%s">R</text>' % (BAY, A, A) +
             '<line x1="166" y1="38" x2="166" y2="84" stroke="%s"/><circle cx="166" cy="38" r="3" fill="%s"/><circle cx="166" cy="84" r="6" fill="none" stroke="%s"/>' % (A, A, A) +
             '<rect x="176" y="76" width="16" height="16" rx="3" fill="%s" stroke="%s"/><path d="M179 88 a5 5 0 0 1 10 0" fill="none" stroke="%s"/>' % (BAY, PINK, PINK))
    pulses = ('<g class="qp"><rect x="128" y="36" width="4" height="4" fill="#fff"/></g>' +
              '<g class="qp qp2"><rect x="128" y="82" width="4" height="4" fill="%s"/></g>' % PINK)
    bay = ('<g transform="translate(164 76)"><rect width="204" height="124" rx="14" fill="%s" stroke="%s"/>' % (BAY, BAYS) +
           '<g clip-path="url(#bay)">' + sphere + wires + pulses + gates +
           '<text class="ax" x="162" y="112" text-anchor="middle">q0 · q1</text>' + '</g></g>')
    right = metric_block(vals, subs, A, '', pill_static='IBM QPU RUN') + bay
    card('project-quantum.svg', A, 'FINAL YEAR PROJECT · 2026', 'Quantum', 'FYP',
         'Ten specialist AI agents research, build circuits and run',
         'real quantum calculations on IBM hardware, then write it up.',
         'mingsquantum.mhinstra11.workers.dev →', ['IBM Quantum', 'AI agents', 'FYP'],
         'QUBIT STATE · BLOCH', right, css,
         'Quantum FYP: ten specialist AI agents research, build circuits and run real quantum calculations on IBM quantum hardware, then write up the results.')

# ---------- UR5e ----------
def ik2(dx, dy, l1, l2):
    """2-link IK in y-down coords, elbow-up solution. Returns (t1, t2) degrees, clockwise-positive."""
    d2 = dx * dx + dy * dy
    c2 = max(-1.0, min(1.0, (d2 - l1 * l1 - l2 * l2) / (2 * l1 * l2)))
    best = None
    for s in (1, -1):
        t2 = s * math.acos(c2)
        t1 = math.atan2(dy, dx) - math.atan2(l2 * math.sin(t2), l1 + l2 * math.cos(t2))
        ey = l1 * math.sin(t1)
        if best is None or ey < best[2]: best = (t1, t2, ey)
    return math.degrees(best[0]), math.degrees(best[1])

def ur5e():
    A = MINT
    cycles = [13.03, 7.52, 7.18, 7.51]
    vals = ['%.2f s' % c for c in cycles]
    subs = ['E1 baseline · 1.5 rad/s', 'E2 medium · 2.5 rad/s', 'E2 fast · 3.0 rad/s', 'E3 twist ±30°']
    pills = [('REFERENCE', LAV), ('PASS', MINT), ('PASS', MINT), ('PASS', MINT)]
    dur, delay = 9.4, -3.1
    css = sync_css('u', dur, delay, 4, [
        ('bar', ['scaleX(%.3f)' % (c / 14.0) for c in cycles], ('0 0', 'view-box')),
    ])
    # arm geometry inside the bay
    SX, SY, L1, L2, TOOL = 102, 52, 40, 38, 12
    pick, place = (40, 88), (164, 88)
    def pose(x, y):
        t1, t2 = ik2(x - SX, (y - TOOL) - SY, L1, L2)
        if t1 < 90: t1 += 360   # keep the shoulder swinging over the top, never through the floor
        return t1, t2, -(t1 + t2)
    P = [  # (percent, target)
        (0, (pick[0], pick[1])), (12, (pick[0], pick[1])), (24, (pick[0], pick[1] - 22)),
        (50, (place[0], place[1] - 22)), (60, (place[0], place[1])), (70, (place[0], place[1])),
        (82, (place[0], place[1] - 22)), (100, (pick[0], pick[1]))]
    poses = [(pc, pose(*t)) for pc, t in P]
    def kf(name, idx):
        return '@keyframes %s {' % name + ''.join(' %d%% { transform: rotate(%.1fdeg); }' % (pc, p[idx]) for pc, p in poses) + ' }'
    T = 4.0
    css += '''
  .j1 { animation: j1 %.1fs ease-in-out infinite; } .j2 { animation: j2 %.1fs ease-in-out infinite; } .j3 { animation: j3 %.1fs ease-in-out infinite; }
  %s
  %s
  %s
  .held { animation: held %.1fs steps(1, end) infinite; }
  @keyframes held { 0%% { opacity: 0; } 12%% { opacity: 1; } 62%% { opacity: 0; } }
  .inc { animation: inc %.1fs linear infinite; }
  @keyframes inc { 0%% { transform: translateX(0); opacity: 1; } 12%% { transform: translateX(0); opacity: 0; } 70%% { transform: translateX(-34px); opacity: 0; } 71%% { transform: translateX(-34px); opacity: 1; } 100%% { transform: translateX(0); opacity: 1; } }
  .belt { animation: belt .8s linear infinite; }
  @keyframes belt { from { transform: translateX(0); } to { transform: translateX(8px); } }
  .lamp { animation: lamp %.1fs steps(1, end) infinite; }
  @keyframes lamp { 0%% { fill: %s; } 12%% { fill: %s; } 70%% { fill: %s; } }''' % (
        T, T, T, kf('j1', 0), kf('j2', 1), kf('j3', 2), T, T, T, MUTED, A, MUTED)
    # six layup slots that fill one per robot cycle
    slots = ''
    G = 6 * T
    for i in range(6):
        on = (i * T + 0.62 * T) / G * 100
        css += '\n  .s%d { animation: s%d %.1fs steps(1, end) infinite; } @keyframes s%d { 0%% { opacity: 0; } %.2f%% { opacity: 1; } 99%% { opacity: 1; } 100%% { opacity: 0; } }' % (i, i, G, i, on)
        col, row = i % 3, i // 3
        slots += '<rect x="%d" y="%d" width="12" height="6" fill="%s" stroke="%s" stroke-opacity=".5"/>' % (146 + col * 14, 100 + row * 8, BAY, MUTED)
        slots += '<rect class="s%d" x="%d" y="%d" width="12" height="6" fill="%s"/>' % (i, 146 + col * 14, 100 + row * 8, LAV)
    cell = '<rect x="-6" y="0" width="12" height="4" fill="%s"/><line x1="-2" y1="0" x2="-2" y2="4" stroke="#fff" stroke-opacity=".5"/>' % LAV
    belt = ''.join('<rect x="%d" y="92" width="4" height="2" fill="%s"/>' % (x, MUTED) for x in range(-8, 80, 8))
    arm = ('<g transform="translate(%d %d)">' % (SX, SY) +
           '<g class="j1"><rect x="0" y="-4" width="%d" height="8" rx="4" fill="%s"/><circle r="6" fill="#e9eef2" stroke="%s" stroke-width="2"/>' % (L1, '#cfd8de', A) +
           '<g transform="translate(%d 0)"><g class="j2"><rect x="0" y="-3.5" width="%d" height="7" rx="3.5" fill="#e9eef2"/><circle r="5" fill="#e9eef2" stroke="%s" stroke-width="2"/>' % (L1, L2, A) +
           '<g transform="translate(%d 0)"><g class="j3"><circle r="4" fill="#cfd8de" stroke="%s" stroke-width="1.5"/>' % (L2, A) +
           '<rect x="-2" y="0" width="4" height="%d" fill="#cfd8de"/><rect x="-5" y="%d" width="10" height="2" fill="%s"/>' % (TOOL - 2, TOOL - 2, A) +
           '<g class="held" transform="translate(0 %d)">%s</g>' % (TOOL, cell) +
           '</g></g></g></g></g></g>')
    bay = ('<g transform="translate(164 76)"><rect width="204" height="124" rx="14" fill="%s" stroke="%s"/>' % (BAY, BAYS) +
           '<g clip-path="url(#bay)">' +
           # infeed conveyor
           '<rect x="0" y="92" width="72" height="6" fill="#1a0f16" stroke="%s"/>' % BAYS +
           '<g class="belt">%s</g>' % belt +
           '<g class="inc" transform="translate(%d %d)">%s</g>' % (pick[0], pick[1], cell) +
           '<circle class="lamp" cx="8" cy="86" r="2.5"/>' +
           # robot pedestal
           '<rect x="94" y="%d" width="16" height="%d" fill="#2e1d28" stroke="%s"/>' % (SY, 112 - SY, BAYS) +
           '<rect x="88" y="110" width="28" height="4" fill="%s"/>' % BAYS +
           # layup table (glass) with 2 x 3 grid
           '<rect x="140" y="94" width="58" height="24" rx="3" fill="%s" fill-opacity=".06" stroke="%s" stroke-opacity=".5"/>' % (A, A) +
           slots + arm +
           '<text class="ax" x="8" y="114" style="font-size:9px">INFEED</text><text class="ax" x="196" y="16" text-anchor="end" style="font-size:9px">GLASS 2×3</text>' +
           '</g></g>')
    right = metric_block(vals, subs, A, '', pill_labels=pills) + bay
    card('project-ur5e.svg', A, 'MANUFACTURING AUTOMATION · KKMM4833', 'UR5e', 'Solar Layup',
         'A UR5e cobot picks half-cut solar cells and lays them in a 2 × 3 grid,',
         'driven by our own D-H kinematics in MATLAB, simulated in Webots.',
         'github.com/Minghui2003/-UR5e-simulation →', ['MATLAB', 'Webots', 'D-H IK'],
         'CYCLE TIME · PER CELL', right, css,
         'UR5e Solar Layup: a UR5e cobot picks half-cut solar cells from a conveyor and lays them on module glass in a 2 by 3 grid, driven by custom D-H kinematics in MATLAB and simulated in Webots. Cycle time cut from 13.03 s to 7.52 s per cell.')

# ---------- PCB DRILLING (ACO / PSO / GA) ----------
def drilling():
    import random
    A = LAV
    lens = [1044.19, 896.42, 804.35, 794.85]
    vals = ['%.0f' % v for v in lens]
    subs = ['mm · nearest neighbour', 'mm · genetic algorithm', 'mm · particle swarm', 'mm · ant colony (best)']
    pills = [('7.7 MIN LATE', ROSE), ('0.2 MIN EARLY', PEACH), ('5.1 MIN EARLY', MINT), ('OPTIMUM', A)]
    dur, delay = 10.6, -1.7
    css = sync_css('d', dur, delay, 4, [('bar', ['scaleX(%.3f)' % (v / 1100) for v in lens], ('0 0', 'view-box'))])
    # 20 holes on a board, toured with nearest neighbour + 2-opt (looks like the optimised route)
    rnd = random.Random(20)
    holes = [(rnd.uniform(16, 188), rnd.uniform(14, 110)) for _ in range(20)]
    home = (10, 116)
    pts = [home] + holes
    def dist(a, b): return math.hypot(a[0] - b[0], a[1] - b[1])
    tour, left = [0], set(range(1, 21))
    while left:
        nxt = min(left, key=lambda j: dist(pts[tour[-1]], pts[j])); tour.append(nxt); left.remove(nxt)
    tour.append(0)
    improved = True
    while improved:
        improved = False
        for i in range(1, len(tour) - 2):
            for j in range(i + 1, len(tour) - 1):
                a, b, c, d = pts[tour[i - 1]], pts[tour[i]], pts[tour[j]], pts[tour[j + 1]]
                if dist(a, c) + dist(b, d) < dist(a, b) + dist(c, d) - 1e-9:
                    tour[i:j + 1] = reversed(tour[i:j + 1]); improved = True
    route = [pts[k] for k in tour]
    seg = [dist(route[k], route[k + 1]) for k in range(len(route) - 1)]
    L = sum(seg)
    T = 7.0
    # drill head follows the route (88% of the cycle), then pauses at home
    kf, acc = ['0%% { transform: translate(%.1fpx, %.1fpx); }' % route[0]], 0
    hole_css = ''
    for k, s in enumerate(seg):
        acc += s
        pc = acc / L * 88
        kf.append('%.2f%% { transform: translate(%.1fpx, %.1fpx); }' % ((pc,) + route[k + 1]))
        if k + 1 < len(route) - 1:
            hole_css += '.h%d { animation: h%d %.1fs steps(1, end) infinite; } @keyframes h%d { 0%% { opacity: 0; } %.2f%% { opacity: 1; } 96%% { opacity: 0; } }\n  ' % (k, k, T, k, pc)
    kf.append('100%% { transform: translate(%.1fpx, %.1fpx); }' % route[0])
    css += '''
  .head { animation: head %.1fs linear infinite; }
  @keyframes head { %s }
  .trail { stroke-dasharray: %.1f; animation: trail %.1fs linear infinite; }
  @keyframes trail { 0%% { stroke-dashoffset: %.1f; } 88%% { stroke-dashoffset: 0; } 96%% { stroke-dashoffset: 0; opacity: 1; } 100%% { stroke-dashoffset: 0; opacity: 0; } }
  %s''' % (T, ' '.join(kf), L, T, L, hole_css)
    traces = ''.join('<path d="M%d 0 V30 H%d V124" fill="none" stroke="%s" stroke-opacity=".18"/>' % (x, x + 14, A) for x in (30, 92, 150))
    poly_pts = ' '.join('%.1f,%.1f' % p for p in route)
    holes_svg = ''
    for k, pi in enumerate(tour[1:-1]):
        x, y = pts[pi]
        holes_svg += '<circle cx="%.1f" cy="%.1f" r="3.2" fill="#1a0c0e" stroke="%s" stroke-opacity=".6"/>' % (x, y, MUTED)
        holes_svg += '<circle class="h%d" cx="%.1f" cy="%.1f" r="3.2" fill="%s"/>' % (k, x, y, A)
    bay = ('<g transform="translate(164 76)"><rect width="204" height="124" rx="14" fill="#13261c" stroke="%s"/>' % BAYS +
           '<g clip-path="url(#bay)">' + traces +
           '<rect x="4" y="110" width="12" height="12" rx="2" fill="none" stroke="%s"/><text class="ax" x="20" y="120" style="font-size:9px">H</text>' % A +
           '<polyline class="trail" points="%s" fill="none" stroke="%s" stroke-width="1.8" stroke-linejoin="round"/>' % (poly_pts, A) +
           holes_svg +
           '<g class="head"><circle r="6" fill="none" stroke="#fff" stroke-width="1.4"/><line x1="-9" y1="0" x2="9" y2="0" stroke="#fff" stroke-width="1"/><line x1="0" y1="-9" x2="0" y2="9" stroke="#fff" stroke-width="1"/></g>' +
           '<text class="ax" x="196" y="14" text-anchor="end" style="font-size:9px">20 HOLES</text></g></g>')
    right = metric_block(vals, subs, A, '', pill_labels=pills) + bay
    card('project-drilling.svg', A, 'AI IN MANUFACTURING · ROUTE OPTIMISATION', 'PCB', 'Drilling',
         'ACO, PSO and GA race a nearest-neighbour baseline for the shortest',
         'route through 20 holes: 480 boards done 5.61 min before the deadline.',
         'minghui2003.github.io/PCB_Drilling_ACO_PSO_GA_A202101 →', ['ACO', 'PSO', 'GA'],
         'ROUTE LENGTH · 20 HOLES', right, css,
         'PCB Drilling: ant colony, particle swarm and genetic algorithm find the shortest drilling route through 20 holes. ACO reaches the optimum 794.85 mm, so 480 boards finish 5.61 minutes early.')

# ---------- PSO TRAY LOADING ----------
def pso():
    import random
    A = MINT
    vals = ['0.048', '0.269', '0.852', '82.2%']
    subs = ['mm · PSO worst error', 'mm · SA worst error', 'ms · PSO mean solve', 'lower error than SA']
    pills = [('PSO', A), ('SA', PEACH), ('UNDER 20 MS', A), ('PSO WINS', LAV)]
    dur, delay = 9.8, -6.2
    css = sync_css('p', dur, delay, 4, [('bar', ['scaleX(%.3f)' % v for v in (0.05, 0.27, 0.85 / 1.2, 0.822)], ('0 0', 'view-box'))])
    rnd = random.Random(9)
    SL = 1.3                      # seconds per slot
    G = 9 * SL
    cells = [(70 + c * 34, 16 + r * 34) for r in range(3) for c in range(3)]
    centres = [(x + 15, y + 15) for x, y in cells]
    tk = ' '.join('%.2f%% { transform: translate(%.1fpx, %.1fpx); }' % (i / 9 * 100, cx, cy) for i, (cx, cy) in enumerate(centres))
    css += '''
  .tgt { animation: tgt %.1fs steps(1, end) infinite; }
  @keyframes tgt { %s }''' % (G, tk)
    parts = ''
    for i in range(14):
        dx, dy = rnd.uniform(-60, 60), rnd.uniform(-40, 40)
        css += '\n  .q%d { animation: q%d %.1fs cubic-bezier(.2,.7,.2,1) infinite; } @keyframes q%d { 0%% { transform: translate(%.1fpx, %.1fpx); opacity: .2; } 70%% { transform: translate(%.1fpx, %.1fpx); opacity: 1; } 100%% { transform: translate(0, 0); opacity: .9; } }' % (
            i, i, SL, i, dx, dy, dx * .08, dy * .08)
        col = A if i % 4 else LAV
        parts += '<g class="q%d"><rect x="-2" y="-2" width="4" height="4" fill="%s"/></g>' % (i, col)
    slots = ''
    for i, (x, y) in enumerate(cells):
        on = (i + 0.85) / 9 * 100
        css += '\n  .t%d { animation: t%d %.1fs steps(1, end) infinite; } @keyframes t%d { 0%% { opacity: 0; } %.2f%% { opacity: 1; } 99%% { opacity: 1; } 100%% { opacity: 0; } }' % (i, i, G, i, on)
        slots += '<rect x="%d" y="%d" width="30" height="30" rx="5" fill="#1a0c0e" stroke="%s"/>' % (x, y, BAYS)
        slots += '<g class="t%d"><rect x="%d" y="%d" width="22" height="14" rx="2" fill="%s" fill-opacity=".85"/><rect x="%d" y="%d" width="22" height="2" fill="#fff" fill-opacity=".5"/></g>' % (i, x + 4, y + 8, A, x + 4, y + 8)
    # little 3-joint arm silhouette on the left, pointing at the tray
    arm = ('<rect x="14" y="100" width="22" height="10" rx="3" fill="%s"/>' % BAYS +
           '<line x1="25" y1="100" x2="34" y2="58" stroke="#e9eef2" stroke-width="6" stroke-linecap="round"/>' +
           '<line x1="34" y1="58" x2="60" y2="40" stroke="#e9eef2" stroke-width="5" stroke-linecap="round"/>' +
           '<circle cx="34" cy="58" r="4" fill="%s"/><circle cx="25" cy="100" r="4" fill="%s"/>' % (A, A))
    bay = ('<g transform="translate(164 76)"><rect width="204" height="124" rx="14" fill="%s" stroke="%s"/>' % (BAY, BAYS) +
           '<g clip-path="url(#bay)">' + arm + slots +
           '<g class="tgt">' + parts + '<circle r="7" fill="none" stroke="#fff" stroke-width="1.2" stroke-dasharray="2 2"/></g>' +
           '<text class="ax" x="196" y="122" text-anchor="end" style="font-size:9px">3 × 3 TRAY</text></g></g>')
    right = metric_block(vals, subs, A, '', pill_labels=pills) + bay
    card('project-pso.svg', A, 'AI IN MANUFACTURING · GROUP 09', 'PSO', 'Tray Loading',
         'A particle swarm solves inverse kinematics every 20 ms so a 3-joint arm',
         'loads a 3 × 3 tray: worst error 0.048 mm, 82.2% lower than SA.',
         'minghui2003.github.io/Group9_PSO_IK →', ['PSO', 'SA', '3-DOF IK'],
         'SWARM IK · 400 MM/S', right, css,
         'PSO Tray Loading: particle swarm optimisation solves inverse kinematics for a 3-joint robot arm loading a 3 by 3 tray. Worst error 0.048 mm at 400 mm/s, 82.2 percent lower than simulated annealing.')

# =====================================================================
# 5. TOOLKIT (1200 x 500)
# =====================================================================
ICON = {
 'python': "M11.858 0c-.978.005-1.913.088-2.736.234C6.7.662 6.26 1.558 6.26 3.21v2.182h5.725v.727H4.111c-1.664 0-3.121 1-3.577 2.903-.526 2.181-.549 3.542 0 5.82.407 1.694 1.379 2.902 3.043 2.902h1.969v-2.616c0-1.89 1.635-3.557 3.576-3.557h5.72c1.591 0 2.862-1.31 2.862-2.91v-5.45c0-1.553-1.309-2.718-2.863-2.977A18 18 0 0 0 11.858 0M8.762 1.755c.591 0 1.074.491 1.074 1.095 0 .601-.483 1.087-1.074 1.087A1.08 1.08 0 0 1 7.688 2.85c0-.604.48-1.095 1.074-1.095m9.656 4.364v2.543c0 1.971-1.671 3.630-3.577 3.630H9.122c-1.566 0-2.862 1.340-2.862 2.910v5.452c0 1.551 1.349 2.464 2.862 2.910 1.813.532 3.55.628 5.72 0 1.44-.418 2.862-1.258 2.862-2.910V18.47h-5.719v-.727h8.582c1.664 0 2.284-1.160 2.862-2.903.598-1.793.573-3.518 0-5.819-.41-1.656-1.196-2.903-2.862-2.903zm-3.216 13.807a1.08 1.08 0 0 1 1.074 1.088c0 .604-.48 1.094-1.074 1.094-.592 0-1.075-.49-1.075-1.094 0-.601.483-1.088 1.075-1.088",
 'arduino': "M18.087 6.146c-.3 0-.607.017-.907.069-2.532.367-4.23 2.239-5.18 3.674-.95-1.435-2.648-3.307-5.18-3.674a6.49 6.49 0 0 0-.907-.069C2.648 6.146 0 8.77 0 12s2.656 5.854 5.913 5.854c.3 0 .607-.017.916-.069 2.531-.376 4.23-2.247 5.180-3.683.949 1.436 2.647 3.307 5.180 3.683.299.043.607.069.915.069C21.344 17.854 24 15.23 24 12s-2.656-5.854-5.913-5.854zM6.53 15.734a3.837 3.837 0 0 1-.625.043c-2.148 0-3.889-1.7-3.889-3.777 0-2.085 1.749-3.777 3.898-3.777.208 0 .416.017.624.043 2.39.35 3.847 2.768 4.347 3.734-.508.974-1.974 3.384-4.355 3.734zm11.558.043c-.208 0-.416-.017-.624-.043-2.39-.35-3.856-2.768-4.347-3.734.491-.966 1.957-3.384 4.347-3.734.208-.026.416-.043.624-.043 2.149 0 3.89 1.7 3.89 3.777 0 2.085-1.75 3.777-3.89 3.777zm1.65-4.404v1.134h-1.205v1.182h-1.156v-1.182H16.17v-1.134h1.206V10.19h1.156v1.183h1.206zM4.246 12.498H7.82v-1.125H4.245v1.125z",
 'inventor': "m.129 20.202 14.7-9.136h7.625c.235 0 .445.188.445.445 0 .21-.092.305-.21.375l-7.222 4.323c-.47.283-.633.845-.633 1.265l-.008 2.725H24V4.362a.561.561 0 0 0-.585-.562h-8.752L0 12.893V20.2h.129z",
 'esp32': "M12.926 19.324a7.6 7.6 0 00-2.983-6.754 7.44 7.44 0 00-3.828-1.554.697.697 0 01-.606-.731.674.674 0 01.743-.617 8.97 8.97 0 018 9.805 7.828 7.828 0 01-.298 1.542l1.989.56a11.039 11.039 0 001.714-.651 12.159 12.159 0 00.217-2.343A12.57 12.57 0 007.212 6.171a5.53 5.53 0 00-2 0 4.354 4.354 0 00-2.16 1.337 4.274 4.274 0 001.909 6.856 9.896 9.896 0 001.074.195 4.011 4.011 0 013.337 3.954 3.965 3.965 0 01-.64 2.16l1.371.88a10.182 10.182 0 002.057.342 7.52 7.52 0 00.754-2.628m.16 4.73A13.073 13.073 0 01.001 10.983 12.982 12.982 0 013.830 1.737l.743.697a12.067 12.067 0 000 17.141 12.067 12.067 0 0017.141 0l.697.697a12.97 12.97 0 01-9.336 3.726M24 10.993A10.993 10.993 0 0012.949 0c-.389 0-.766 0-1.143.057l-.252.732a18.912 18.912 0 0111.588 11.576l.731-.263c0-.366.069-.732.069-1.143m-1.269 5.165A17.53 17.53 0 007.818 1.27a11.119 11.119 0 00-2.457 1.77v1.635A13.919 13.919 0 0119.268 18.57h1.634a11.713 11.713 0 001.771-2.446M7.92 17.884a1.691 1.691 0 11-1.69-1.691 1.691 1.691 0 011.69 1.691",
}
PIX = {
 'plane':  ['...##...', '...##...', '..####..', '########', '########', '...##...', '..####..', '...##...'],
 'camera': ['..##....', '########', '#..##..#', '#.#..#.#', '#.#..#.#', '#..##..#', '########', '........'],
 'mic':    ['..####..', '..####..', '..####..', '#.####.#', '#..##..#', '.#....#.', '...##...', '..####..'],
 'star':   ['...##...', '...##...', '########', '.######.', '..####..', '.##..##.', '##....##', '........'],
 'trophy': ['########', '#.####.#', '#.####.#', '.######.', '..####..', '...##...', '..####..', '.######.'],
 'heart':  ['.##..##.', '########', '########', '########', '.######.', '..####..', '...##...', '........'],
 'print':  ['########', '#......#', '#..##..#', '#..##..#', '#.####.#', '#.####.#', '########', '........'],
 'wifi':   ['.######.', '#......#', '..####..', '.#....#.', '...##...', '...##...', '........', '........'],
 'send':   ['......##', '....####', '..######', '########', '..######', '...#.###', '...#..##', '........'],
 'chart':  ['......##', '......##', '...##.##', '...##.##', '##.##.##', '##.##.##', '########', '........'],
 'mesh':   ['#...#...', '##..##..', '#.#.#.#.', '#..##..#', '#...#..#', '#..#.#.#', '#.#...##', '########'],
}
PANELS = [
 ('ENGINEERING · CAD & SIM', 'Modelling, simulation and making', PINK,
  [('SolidWorks', 'mono', 'SW'), ('SpaceClaim', 'mono', 'SC'), ('ANSYS', 'mono', 'An'), ('Inventor', 'path', 'inventor'), ('FEA', 'pix', 'mesh'), ('3D printing', 'pix', 'print')]),
 ('IOT · EMBEDDED', 'Sensors, boards and the cloud', PEACH,
  [('Arduino', 'path', 'arduino'), ('ESP32', 'path', 'esp32'), ('C / C++', 'mono', 'C++'), ('ESP-NOW', 'pix', 'wifi'), ('ThingsSentral', 'mono', 'TS'), ('Telegram Bot', 'pix', 'send')]),
 ('DATA · AI', 'Models, dashboards and code', LAV,
  [('Python', 'path', 'python'), ('U-Net', 'mono', 'UN'), ('XGBoost', 'mono', 'XG'), ('Power BI', 'pix', 'chart'), ('MATLAB', 'mono', 'M'), ('Edge AI', 'mono', 'AI')]),
 ('OFF THE SCREEN', 'Where my feet wander', MINT,
  [('Travel', 'pix', 'plane'), ('Photography', 'pix', 'camera'), ('Speaking', 'pix', 'mic'), ('Leadership', 'pix', 'star'), ('Competitions', 'pix', 'trophy'), ('Community', 'pix', 'heart')]),
]
def toolkit():
    tiles = []
    k = 0
    body = ''
    for pi, (title, subtitle, col, items) in enumerate(PANELS):
        px = 24 + (pi % 2) * 588
        py = 24 + (pi // 2) * 236
        body += '<g transform="translate(%d %d)">' % (px, py)
        body += '<rect width="564" height="220" rx="22" fill="%s" fill-opacity=".045" stroke="%s" stroke-opacity=".28"/>' % (col, col)
        body += pixels(PIXEL_HEART, {'#': col}, 2, 24, 26)
        body += '<text class="gt" x="44" y="38" style="fill:%s">%s</text>' % (col, esc(title))
        body += '<text class="gs" x="24" y="62">%s</text>' % esc(subtitle)
        for ti, (name, kind, ref) in enumerate(items):
            k += 1
            tx, ty = 24 + ti * 88, 86
            inner = '<rect width="76" height="76" rx="20" fill="%s" stroke="%s"/>' % (TILE, STROKE)
            if kind == 'path':
                inner += '<path transform="translate(22 22) scale(1.333)" d="%s" fill="%s"/>' % (ICON[ref], col)
            elif kind == 'pix':
                inner += '<g shape-rendering="crispEdges">%s</g>' % pixels(PIX[ref], {'#': col}, 4, 22, 22)
            else:
                fs = 22 if len(ref) <= 2 else 18
                inner += '<text x="38" y="%d" text-anchor="middle" class="mono" style="font-size:%dpx;fill:%s">%s</text>' % (38 + fs * 0.36, fs, col, esc(ref))
            inner += '<text x="38" y="98" text-anchor="middle" class="nm">%s</text>' % esc(name)
            body += '<g class="tile" style="animation-delay:%.3fs" transform="translate(%d %d)">%s</g>' % (k * 0.04, tx, ty, inner)
        body += '</g>'
    svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="504" viewBox="0 0 1200 504" role="img" aria-label="Toolkit">
<style>
  %s
  text { font-family: %s; }
  .gt { font: 700 13px %s; letter-spacing: 2.5px; }
  .gs { font-family: %s; font-weight: 400; font-size: 15px; fill: %s; }
  .nm { font-family: %s; font-weight: 600; font-size: 12.5px; fill: %s; }
  .mono { font-family: %s; font-weight: 800; letter-spacing: -.5px; }
  .tile { opacity: 0; animation: in .6s cubic-bezier(.2,.8,.2,1) forwards; }
  @keyframes in { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; } }
</style>
<rect x=".5" y=".5" width="1199" height="503" rx="26" fill="%s" stroke="%s"/>
%s
</svg>''' % (FONT_CSS, SANS, MONO, SANS, BODY, SANS, TEXT, SANS, BG, STROKE, body)
    # tiles animate translate inside a translated g: use a wrapper so transform attr is not overridden
    svg = svg.replace('class="tile" style="animation-delay:', 'class="tilew" style="animation-delay:')
    svg = svg.replace('.tile { opacity', '.tilew > g, .tilew { opacity').replace('.tilew > g, .tilew { opacity: 0; animation: in .6s', '.tilew { opacity: 0; animation: in .6s')
    svg = svg.replace('from { opacity: 0; transform: translateY(6px); } to { opacity: 1; }', 'from { opacity: 0; } to { opacity: 1; }')
    save('toolkit.svg', svg)

if __name__ == '__main__':
    banner(); divider(); beacon(); drilling(); pso(); quantum(); ur5e(); toolkit()
