# "Contribution City": turns the last year of GitHub contributions into a 3D pink
# isometric skyline, with the pixel-art me walking past it. Pure CSS, no JavaScript.
#
# Usage:  python tools/city.py <github-user> <output.svg>
# Uses GITHUB_TOKEN (GraphQL) when set, otherwise reads the public contributions page.
import os, sys, re, json, math, datetime, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_assets as B   # shared tokens, font, sprite and pixel helpers

USER = sys.argv[1] if len(sys.argv) > 1 else 'Minghui2003'
OUT_PATH = sys.argv[2] if len(sys.argv) > 2 else 'dist/city.svg'

# ---------------------------------------------------------------- data
def fetch_graphql(token):
    q = {'query': 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{'
                  'totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}',
         'variables': {'u': USER}}
    req = urllib.request.Request('https://api.github.com/graphql', data=json.dumps(q).encode(),
                                 headers={'Authorization': 'bearer ' + token, 'User-Agent': 'contribution-city'})
    cal = json.load(urllib.request.urlopen(req, timeout=30))['data']['user']['contributionsCollection']['contributionCalendar']
    lv = {'NONE': 0, 'FIRST_QUARTILE': 1, 'SECOND_QUARTILE': 2, 'THIRD_QUARTILE': 3, 'FOURTH_QUARTILE': 4}
    weeks = [[(d['date'], d['contributionCount'], lv[d['contributionLevel']]) for d in w['contributionDays']] for w in cal['weeks']]
    return weeks, cal['totalContributions']

def fetch_public():
    req = urllib.request.Request('https://github.com/users/%s/contributions' % USER, headers={'User-Agent': 'contribution-city'})
    page = urllib.request.urlopen(req, timeout=30).read().decode('utf-8')
    cells = {}
    for m in re.finditer(r'<td[^>]*data-date="([\d-]+)"[^>]*id="([^"]+)"[^>]*data-level="(\d)"', page):
        cells[m.group(2)] = [m.group(1), 0, int(m.group(3))]
    for m in re.finditer(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', page):
        n = re.match(r'(\d+) contribution', m.group(2))
        if m.group(1) in cells and n: cells[m.group(1)][1] = int(n.group(1))
    days = sorted(tuple(v) for v in cells.values())
    if not days: raise SystemExit('could not read the contributions page')
    weeks, cur = [], []
    for d in days:
        wd = (datetime.date.fromisoformat(d[0]).weekday() + 1) % 7   # Sunday = 0
        if wd == 0 and cur: weeks.append(cur); cur = []
        cur.append(d)
    if cur: weeks.append(cur)
    return weeks, sum(d[1] for d in days)

token = os.environ.get('GITHUB_TOKEN')
try:
    weeks, total = fetch_graphql(token) if token else fetch_public()
except Exception as e:
    if not token: raise
    print('GraphQL failed (%s), reading the public page instead' % e)
    weeks, total = fetch_public()
weeks = weeks[-53:]
days = [d for w in weeks for d in w]

# ---------------------------------------------------------------- stats
def streaks(days):
    best = cur = run = 0
    for _, c, _ in days:
        run = run + 1 if c > 0 else 0
        best = max(best, run)
    # count back from today; a today with no commits yet doesn't break the streak
    tail = days[:-1] if days and days[-1][1] == 0 else days
    for _, c, _ in reversed(tail):
        if c == 0: break
        cur += 1
    return best, cur
best_streak, cur_streak = streaks(days)
top = max(days, key=lambda d: d[1]) if days else ('', 0, 0)
wd_tot = [0] * 7
for d in days: wd_tot[(datetime.date.fromisoformat(d[0]).weekday() + 1) % 7] += d[1]
WD = ['Sundays', 'Mondays', 'Tuesdays', 'Wednesdays', 'Thursdays', 'Fridays', 'Saturdays']
busiest = WD[wd_tot.index(max(wd_tot))] if any(wd_tot) else '—'
active_days = sum(1 for d in days if d[1] > 0)
maxc = max(1, top[1])

# ---------------------------------------------------------------- geometry
W, H = 1200, 420
OX, OY = 500, 318           # screen position of week 0 / Sunday
U = (10.0, -1.9)            # one week along the street
V = (6.6, 4.4)              # one weekday towards the viewer
def P(w, d, h=0.0):
    return (OX + w * U[0] + d * V[0], OY + w * U[1] + d * V[1] - h)

TOPS = ['#4a2226', '#8a2530', '#c8343c', '#ff6b3d', '#ffd166'] if B.CNY else ['#46303d', '#7a3560', '#b8487f', '#f06292', '#ffb3cf']
def shade(hexc, k):
    r, g, b = (int(hexc[i:i + 2], 16) for i in (1, 3, 5))
    return '#%02x%02x%02x' % (int(r * k), int(g * k), int(b * k))
def poly(pts, fill, extra=''):
    return '<polygon points="%s" fill="%s"%s/>' % (' '.join('%.1f,%.1f' % p for p in pts), fill, extra)

towers, css_delay = [], []
top_tower = None
g = 0.1
order = sorted(((wi, di) for wi, w in enumerate(weeks) for di, _ in enumerate(w)), key=lambda t: (-t[0], t[1]))
for wi, di in order:
    date, c, lvl = weeks[wi][di]
    di_pos = (datetime.date.fromisoformat(date).weekday() + 1) % 7
    h = 3 if c == 0 else 12 + 92 * math.sqrt(c / maxc)
    col = TOPS[lvl if c else 0]
    w0, w1, d0, d1 = wi + g, wi + 1 - g, di_pos + g, di_pos + 1 - g
    A, Bp, C, D = P(w0, d0, h), P(w1, d0, h), P(w1, d1, h), P(w0, d1, h)
    A0, D0, C0 = P(w0, d0), P(w0, d1), P(w1, d1)
    s = poly([D, C, C0, D0], shade(col, .70)) + poly([A, D, D0, A0], shade(col, .52)) + poly([A, Bp, C, D], col)
    if c and lvl >= 2:   # lit windows on the front face
        for k in range(int(h // 14)):
            fx, fy = (D[0] + C[0]) / 2 - 1.5, D[1] + 7 + k * 13
            s += '<rect class="win w%d" x="%.1f" y="%.1f" width="3" height="4" fill="#ffd8a8"/>' % ((wi + k) % 3, fx + (wi % 2) * 1.5, fy)
    towers.append('<g class="tw" style="animation-delay:%.2fs">%s</g>' % (0.25 + wi * 0.03, s))
    if c == maxc and c > 0 and top_tower is None:
        top_tower = ((A[0] + C[0]) / 2, (A[1] + C[1]) / 2)

# street the walker uses, in front of Saturday's row
street_a, street_b = P(-6, 8.6), P(58, 8.6)
ground = poly([P(-1, -0.6), P(54, -0.6), P(54, 7.6), P(-1, 7.6)], '#24161f', ' stroke="#3b2531"')
road = poly([P(-8, 7.8), P(60, 7.8), P(60, 9.5), P(-8, 9.5)], '#2b1a25')
dashes = ''.join(poly([P(x, 8.48), P(x + 1.2, 8.48), P(x + 1.2, 8.62), P(x, 8.62)], '#6b4459') for x in range(-7, 59, 3))

beacon = ''
if top_tower:
    x, y = top_tower
    beacon = ('<circle class="ping" cx="%.1f" cy="%.1f" r="22" fill="none" stroke="%s" stroke-width="1.5"/>' % (x, y, B.PINK) +
              '<circle class="ping p2" cx="%.1f" cy="%.1f" r="22" fill="none" stroke="%s" stroke-width="1.5"/>' % (x, y, B.PINK) +
              '<rect x="%.1f" y="%.1f" width="4" height="10" fill="%s"/>' % (x - 2, y - 10, B.BLUSH) +
              '<rect class="blink" x="%.1f" y="%.1f" width="6" height="6" fill="%s"/>' % (x - 3, y - 16, B.PINK))

# ---------------------------------------------------------------- horizon skyline (KL nod)
import random
rnd = random.Random(7)
SIL, SIL_W = '#2c1b26', '#5a3a4a'
skyline = ''
for w in range(-6, 58, 2):
    bx, by = P(w, -1.2)
    if 24 <= w <= 34 or 40 <= w <= 43: continue      # leave room for the landmarks
    h = rnd.randint(18, 58); bw = rnd.randint(12, 18)
    skyline += '<rect x="%.1f" y="%.1f" width="%d" height="%d" fill="%s"/>' % (bx, by - h, bw, h + 40, SIL)
    for k in range(rnd.randint(0, 3)):
        skyline += '<rect class="win w%d" x="%.1f" y="%.1f" width="2" height="3" fill="%s"/>' % (k % 3, bx + 3 + rnd.randint(0, bw - 6), by - h + 5 + rnd.randint(0, max(1, h - 12)), SIL_W)
def twin(x, base_y, s):
    # stepped twin towers with a skybridge, drawn in pixels
    t = ['...#...', '...#...', '..###..', '..###..', '.#####.', '.#####.', '.#####.', '#######', '#######', '#######',
         '#######', '#######', '#######', '#######', '#######', '#######', '#######', '#######', '#######', '#######']
    out = B.pixels(t, {'#': SIL}, s, x, base_y - len(t) * s) + B.pixels(t, {'#': SIL}, s, x + 12 * s, base_y - len(t) * s)
    out += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (x + 7 * s, base_y - 11 * s, 5 * s, s, SIL)
    for i in range(6):
        out += '<rect class="win w%d" x="%.1f" y="%.1f" width="2" height="2" fill="%s"/>' % (i % 3, x + (2 + (i % 3)) * s + (12 * s if i > 2 else 0), base_y - (14 - i % 3 * 3) * s, '#7a4a62')
    return out
tx, ty = P(27, -1.2)
skyline += twin(tx, ty + 30, 4.2)
kx, ky = P(41, -1.2)
skyline += ('<rect x="%.1f" y="%.1f" width="4" height="%d" fill="%s"/>' % (kx + 6, ky - 70, 110, SIL) +
            '<rect x="%.1f" y="%.1f" width="16" height="10" rx="4" fill="%s"/>' % (kx, ky - 70, SIL) +
            '<rect x="%.1f" y="%.1f" width="2" height="18" fill="%s"/>' % (kx + 7, ky - 88, SIL) +
            '<rect class="blink" x="%.1f" y="%.1f" width="3" height="3" fill="%s"/>' % (kx + 6.5, ky - 91, B.ROSE))

# ---------------------------------------------------------------- walker (pixel me)
PX = 2.6
hat = ''
x_css, snow = '', ''
if B.XMAS:
    x_css, _, hat, snow = B.xmas_layers(PX, 0, 0)
elif B.CNY:
    x_css, _, hat, snow = B.cny_layers(PX, 0, 0)
walker = ('<g class="bob">' + hat + B.pixels(B.base, B.SPR_PAL, PX) +
          '<g class="eo">' + B.pixels(B.eye_open, B.SPR_PAL, PX) + '</g>' +
          '<g class="ec">' + B.pixels(B.eye_closed, B.SPR_PAL, PX) + '</g>' +
          '<g class="wa">' + B.pixels(B.arm_a, B.SPR_PAL, PX) + '</g>' +
          '<g class="wb">' + B.pixels(B.arm_b, B.SPR_PAL, PX) + '</g></g>')
SW, SH = 30 * PX, 36 * PX
walk_css = '@keyframes walk { from { transform: translate(%.1fpx, %.1fpx); } to { transform: translate(%.1fpx, %.1fpx); } }' % (
    street_a[0] - SW / 2, street_a[1] - SH, street_b[0] - SW / 2, street_b[1] - SH)

# ---------------------------------------------------------------- sky
moon = B.pixels(['..####..', '.###..#.', '####....', '###.....', '###.....', '####....', '.###..#.', '..####..'],
                {'#': '#ffe6b8'}, 5, 1112, 40)
stars = ''.join('<rect class="st s%d" x="%d" y="%d" width="%d" height="%d" fill="#fff"/>' % (i % 3, x, y, s, s)
                for i, (x, y, s) in enumerate([(640, 46, 2), (720, 92, 3), (812, 40, 2), (905, 78, 2), (990, 52, 3),
                                                (1060, 110, 2), (1170, 128, 2), (560, 120, 2), (860, 130, 2)]))

cny_sky = ''
if B.CNY:
    for i, (x, ln, sz) in enumerate([(600, 26, 4), (760, 14, 5), (930, 32, 4), (1100, 18, 5)]):
        cny_sky += ('<g class="swing swing%d" style="transform-origin:%dpx 0px">' % (1 + i % 3, x) +
                    '<line x1="%d" y1="0" x2="%d" y2="%d" stroke="%s" stroke-width="1.5"/>' % (x, x, ln, B.GOLD) +
                    '<circle class="glowL" cx="%d" cy="%.1f" r="%d" fill="#ff6b3d" fill-opacity=".22"/>' % (x, ln + 6.5 * sz, 7 * sz) +
                    B.lantern_px(x, ln, sz) + '</g>')
    for cx, cy, r, d in [(680, 110, 30, 0), (1010, 80, 24, 1.4), (1150, 150, 20, 2.6)]:
        rays = ''.join('<line x1="%d" y1="%d" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2" stroke-dasharray="3 4" stroke-linecap="round"/>' % (
            cx, cy, cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)), B.GOLD if a % 60 else '#ff6b5e') for a in range(0, 360, 30))
        cny_sky += '<g class="fw" style="animation-delay:%.1fs">%s</g>' % (d, rays)

# ---------------------------------------------------------------- stats panel
def tile(x, y, label, value, sub, col):
    return ('<g transform="translate(%d %d)"><rect width="206" height="74" rx="16" fill="%s" stroke="%s"/>' % (x, y, B.TILE, B.STROKE) +
            '<text class="lab" x="16" y="24">%s</text>' % B.esc(label) +
            '<text class="val" x="16" y="56" style="fill:%s">%s</text>' % (col, B.esc(value)) +
            '<text class="lab2" x="190" y="56" text-anchor="end">%s</text></g>' % B.esc(sub))
fmt = lambda iso: datetime.date.fromisoformat(iso).strftime('%d %b').lstrip('0') if iso else ''
panel = (
    '<g shape-rendering="crispEdges">' + B.pixels(B.PIXEL_HEART, {'#': B.PINK}, 2, 38, 45) + '</g>'
    '<text class="k" x="60" y="56">CONTRIBUTION CITY · LAST 12 MONTHS</text>'
    '<text class="big" x="40" y="118">%d<tspan class="bigs" dx="10">contributions</tspan></text>' % total +
    '<text class="p" x="40" y="148">Every commit raises a tower. Rebuilt every day.</text>' +
    tile(40, 172, 'LONGEST STREAK', '%d day%s' % (best_streak, '' if best_streak == 1 else 's'), 'in a row', B.PINK) +
    tile(258, 172, 'CURRENT STREAK', '%d day%s' % (cur_streak, '' if cur_streak == 1 else 's'), 'keep going', B.PEACH) +
    tile(40, 258, 'BEST DAY', '%d' % top[1], fmt(top[0]), B.LAV) +
    tile(258, 258, 'ACTIVE DAYS', '%d' % active_days, 'busiest: ' + busiest[:3], B.MINT))
legend = '<text class="lab2" x="40" y="370">less</text>' + ''.join(
    '<rect x="%d" y="360" width="12" height="12" rx="3" fill="%s"/>' % (74 + i * 16, c) for i, c in enumerate(TOPS)) + \
    '<text class="lab2" x="158" y="370">more</text>' + \
    '<text class="lab2" x="40" y="394">updated %s · by GitHub Actions</text>' % datetime.date.today().strftime('%d %b %Y').lstrip('0')

svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img" aria-label="Contribution City: %d contributions in the last year, shown as a 3D pink skyline. Longest streak %d days, best day %d contributions.">
<style>
  %s
  text { font-family: %s; }
  .k { font-weight: 700; font-size: 12px; fill: %s; letter-spacing: 2.4px; }
  .big { font-weight: 800; font-size: 48px; fill: %s; letter-spacing: -1.6px; }
  .bigs { font-size: 22px; font-weight: 700; fill: %s; letter-spacing: -.4px; }
  .p { font-size: 16px; fill: %s; }
  .lab { font-weight: 700; font-size: 10.5px; fill: %s; letter-spacing: 1.6px; }
  .lab2 { font-weight: 600; font-size: 11px; fill: %s; }
  .val { font-weight: 800; font-size: 26px; letter-spacing: -.6px; }
  .tw { animation: grow .9s cubic-bezier(.2,.9,.25,1.15) backwards; transform-box: fill-box; transform-origin: 50%% 100%%; }
  @keyframes grow { from { transform: scaleY(0); opacity: 0; } to { transform: scaleY(1); opacity: 1; } }
  .win { animation: win 3.2s steps(1, end) infinite; }
  .w1 { animation-delay: -1.1s; } .w2 { animation-delay: -2.2s; }
  @keyframes win { 0%% { opacity: 1; } 70%% { opacity: .35; } }
  .ping { animation: ping 2.4s ease-out infinite; transform-box: fill-box; transform-origin: center; } .p2 { animation-delay: 1.2s; }
  @keyframes ping { 0%% { transform: scale(.15); opacity: .9; } 100%% { transform: scale(1); opacity: 0; } }
  .blink { animation: blink 1.2s steps(1, end) infinite; } @keyframes blink { 50%% { opacity: .2; } }
  .st { animation: blink 2.6s steps(1, end) infinite; } .s1 { animation-delay: -.9s; } .s2 { animation-delay: -1.7s; }
  .walker { animation: walk 26s linear infinite; }
  %s
  .bob { animation: bob .7s steps(1, end) infinite; } @keyframes bob { 0%% { transform: translateY(0); } 50%% { transform: translateY(-3px); } }
  .wa { animation: wa .7s steps(1, end) infinite; } .wb { animation: wb .7s steps(1, end) infinite; }
  @keyframes wa { 0%% { opacity: 1; } 50%% { opacity: 0; } } @keyframes wb { 0%% { opacity: 0; } 50%% { opacity: 1; } }
  .eo { animation: eo 4.2s steps(1, end) infinite; } .ec { animation: ec 4.2s steps(1, end) infinite; }
  @keyframes eo { 0%% { opacity: 1; } 90%% { opacity: 0; } 94%% { opacity: 1; } } @keyframes ec { 0%% { opacity: 0; } 90%% { opacity: 1; } 94%% { opacity: 0; } }
  %s
</style>
<defs>
  <radialGradient id="sky" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(880 200) scale(460 260)">
    <stop offset="0" stop-color="%s" stop-opacity=".30"/><stop offset=".6" stop-color="%s" stop-opacity=".08"/><stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>
  <radialGradient id="moon" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(1132 60) scale(70 70)">
    <stop offset="0" stop-color="#ffe6b8" stop-opacity=".35"/><stop offset="1" stop-color="#ffe6b8" stop-opacity="0"/></radialGradient>
  <clipPath id="frame"><rect width="%d" height="%d" rx="26"/></clipPath>
</defs>
<g clip-path="url(#frame)">
<rect width="%d" height="%d" fill="%s"/>
<rect width="%d" height="%d" fill="url(#sky)"/>
<circle cx="1132" cy="60" r="70" fill="url(#moon)"/>
<g shape-rendering="crispEdges">%s%s</g>
<g shape-rendering="crispEdges">%s</g>
%s
%s%s
<g stroke-linejoin="round">%s</g>
%s
<g class="walker" shape-rendering="crispEdges">%s</g>
%s
%s
%s
</g>
<rect x=".5" y=".5" width="%d" height="%d" rx="26" fill="none" stroke="%s"/>
<rect x="8.5" y="8.5" width="%d" height="%d" rx="20" fill="none" stroke="%s" stroke-opacity=".18" stroke-dasharray="3 6"/>
</svg>''' % (W, H, W, H, total, best_streak, top[1],
             B.FONT_CSS, B.SANS, B.MUTED, B.TEXT, B.PINK, B.BODY, B.MUTED, B.MUTED,
             walk_css, x_css,
             B.ROSE, B.LAV, B.LAV, W, H,
             W, H, B.BG, W, H, (cny_sky if B.CNY else moon), stars, skyline,
             ground, road, dashes, ''.join(towers), beacon, walker, snow, panel, legend,
             W - 1, H - 1, B.STROKE, W - 17, H - 17, B.PINK)

os.makedirs(os.path.dirname(OUT_PATH) or '.', exist_ok=True)
with open(OUT_PATH, 'w', encoding='utf-8', newline='\n') as f: f.write(svg)
print('%s  %d bytes · %d days · total %d · best %d · streak %d/%d' % (OUT_PATH, len(svg), len(days), total, top[1], best_streak, cur_streak))
