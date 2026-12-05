#!/usr/bin/env python3
"""Generate themed, animated section cards for the GitHub profile README.
Same theme as card.svg: navy + orange, monospace, dot-matrix text, pixel face, scan lines.
Run:  python generate_sections.py     -> writes ./assets/*.svg   (standard library only)
"""
import html, json, os

T = 10
EASE = "0.22 0.61 0.36 1"
W = 876
HEAD = 84
OR = "#ff7a2f"
MONO = "'JetBrains Mono','SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"
esc = html.escape
HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = json.load(open(os.path.join(HERE, "icons.json")))

# ---------------------------------------------------------------- helpers
def _kt(ts): return ";".join(f"{t:.4f}".rstrip("0").rstrip(".") for t in ts)

def anim(attr, values, times, ease=False, discrete=False, dur=T):
    mode = ""
    if discrete: mode = ' calcMode="discrete"'
    elif ease: mode = f' calcMode="spline" keySplines="{";".join([EASE] * (len(values) - 1))}"'
    return (f'<animate attributeName="{attr}" values="{";".join(map(str, values))}" '
            f'keyTimes="{_kt(times)}" dur="{dur}s" repeatCount="indefinite"{mode}/>')

def move(values, times, ease=False):
    mode = f' calcMode="spline" keySplines="{";".join([EASE] * (len(values) - 1))}"' if ease else ""
    return (f'<animateTransform attributeName="transform" type="translate" values="{";".join(values)}" '
            f'keyTimes="{_kt(times)}" dur="{T}s" repeatCount="indefinite"{mode}/>')

def fade_group(inner):
    return f'<g opacity="0">{anim("opacity", [0, 1, 1, 0, 0], [0, 0.03, 0.95, 0.99, 1])}{inner}</g>'

COMMON_DEFS = f'''
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#070d1f"/><stop offset="1" stop-color="#050912"/></linearGradient>
<pattern id="grid" width="26" height="26" patternUnits="userSpaceOnUse"><path d="M26 0H0V26" fill="none" stroke="#0e1731" stroke-width="1"/></pattern>
<pattern id="dots" width="3" height="3" patternUnits="userSpaceOnUse"><rect width="2" height="2" fill="#f2f6ff"/></pattern>
<pattern id="dotsS" width="2.4" height="2.4" patternUnits="userSpaceOnUse"><rect width="1.6" height="1.6" fill="#f2f6ff"/></pattern>
<pattern id="px" width="4.5" height="4.5" patternUnits="userSpaceOnUse"><circle cx="2.25" cy="2.25" r="1.45" fill="#e08c8c"/></pattern>
<pattern id="pxS" width="3.2" height="3.2" patternUnits="userSpaceOnUse"><circle cx="1.6" cy="1.6" r="1.0" fill="#e08c8c"/></pattern>
<filter id="glow" x="-10%" y="-400%" width="120%" height="900%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
'''

def svg(title, h, defs, body, glow_x=0.82, glow_y=0.4):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-label="{esc(title)}">
<title>{esc(title)}</title>
<defs>{COMMON_DEFS}
<radialGradient id="glowbg" cx="{glow_x}" cy="{glow_y}" r="0.45"><stop offset="0" stop-color="#ff6a1f" stop-opacity=".16"/><stop offset="1" stop-color="#ff6a1f" stop-opacity="0"/></radialGradient>
<clipPath id="card"><rect width="{W}" height="{h}" rx="16"/></clipPath>
{defs}</defs>
<g clip-path="url(#card)" font-family="{MONO}">
<rect width="{W}" height="{h}" fill="url(#bg)"/><rect width="{W}" height="{h}" fill="url(#grid)"/><rect width="{W}" height="{h}" fill="url(#glowbg)"/>
<rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="16" fill="none" stroke="#18224a"/>
{body}
</g></svg>
'''

def typed(uid, x, y, size, text, t0, t1, weight=700, cursor=True):
    """Dot-matrix text typed letter by letter. Returns (defs, body)."""
    n, adv = len(text), size * 0.6
    ts = [t0 + i * (t1 - t0) / n for i in range(n)]
    widths = [0] + [round(4 + (i + 1) * adv, 1) for i in range(n)] + [round(4 + n * adv, 1)]
    kt = [0] + ts + [1]
    d = (f'<clipPath id="{uid}"><rect x="{x-4}" y="{y-size}" height="{size*1.35:.0f}" width="0">'
         f'{anim("width", widths, kt, discrete=True)}</rect></clipPath>')
    pat = "dots" if size >= 60 else "dotsS"
    t = esc(text)
    b = (f'<g clip-path="url(#{uid})"><text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="#fff" opacity=".12">{t}</text>'
         f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="url(#{pat})">{t}</text></g>')
    if cursor:
        cxs = [f"{x + k * adv:.1f}" for k in [0] + list(range(1, n + 1)) + [n]]
        b += (f'<rect y="{y - size*0.76:.1f}" width="{max(4, size*0.1):.1f}" height="{size*0.78:.1f}" fill="{OR}" x="{x}">'
              f'{anim("x", cxs, kt, discrete=True)}'
              f'<animate attributeName="opacity" values="1;0" keyTimes="0;0.5" dur="0.9s" calcMode="discrete" repeatCount="indefinite"/></rect>')
    return d, b, round(n * adv + 4)

def line_reveal(uid, x, y, h, w, ts, te):
    d = (f'<clipPath id="{uid}"><rect x="{x-2}" y="{y-h+4}" height="{h+4}" width="0">'
         f'{anim("width", [0, 0, round(w), round(w)], [0, ts, te, 1])}</rect></clipPath>')
    return d

def ring(cx, cy, R, s1=14, s2=22):
    c1, c2 = 2 * 3.1416 * R, 2 * 3.1416 * (R - 12)
    a = [0.38 * (R - 12), 0.33 * (R - 12), 0.1 * (R - 12), 0.33 * (R - 12), 0.06 * (R - 12)]
    dash2 = " ".join(f"{v:.0f}" for v in a) + f" {max(10, c2 - sum(a)):.0f}"
    return (f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="#252c4d"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{OR}" stroke-width="2" stroke-linecap="round" stroke-dasharray="{0.9*R:.0f} {c1-0.9*R:.0f}" opacity=".9">'
            f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="{s1}s" repeatCount="indefinite"/></circle>'
            f'<circle cx="{cx}" cy="{cy}" r="{R-12}" fill="none" stroke="#6c63c9" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="{dash2}" opacity=".55">'
            f'<animateTransform attributeName="transform" type="rotate" from="360 {cx} {cy}" to="0 {cx} {cy}" dur="{s2}s" repeatCount="indefinite"/></circle>'
            f'<circle cx="{cx}" cy="{cy}" r="{R+10}" fill="none" stroke="#1b2242" stroke-dasharray="2 8"/>')

def face(cx, cy, k):
    """Pixel face from the main card, scaled by k, blinking eyes."""
    pat = "px" if k >= 0.8 else "pxS"
    ox = lambda rx: cx + (rx - 7) * k
    oy = lambda ry: cy + (ry + 13.5) * k
    ew, eh = 46 * k, 88 * k
    bt = [0, 0.52, 0.535, 0.55, 0.74, 0.755, 0.77, 1]
    def eye(rx):
        ey = oy(-106)
        hs = [eh, eh, 4, eh, eh, 4, eh, eh]
        ys = [ey, ey, ey + eh / 2 - 2, ey, ey, ey + eh / 2 - 2, ey, ey]
        return (f'<rect x="{ox(rx):.1f}" y="{ey:.1f}" width="{ew:.1f}" height="{eh:.1f}" fill="url(#{pat})">'
                f'{anim("height", [f"{v:.1f}" for v in hs], bt)}{anim("y", [f"{v:.1f}" for v in ys], bt)}</rect>')
    mh = 48 * k
    mt = [0, 0.08, 0.11, 0.14, 0.17, 0.20, 1]
    def mouth(rx):
        hs = [mh, mh, mh * .62, mh, mh * .72, mh, mh]
        return (f'<rect x="{ox(rx):.1f}" y="{oy(31):.1f}" width="{90*k:.1f}" height="{mh:.1f}" fill="url(#{pat})">'
                f'{anim("height", [f"{v:.1f}" for v in hs], mt)}</rect>')
    return eye(-63) + eye(31) + mouth(-107) + mouth(31)

def pulse_dot(x, y, r=3.5, dur=2):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{OR}"><animate attributeName="opacity" values=".25;1;.25" dur="{dur}s" repeatCount="indefinite"/></circle>')

def packet_line(x1, x2, y, dur=3.2):
    return (f'<line x1="{x1}" x2="{x2}" y1="{y}" y2="{y}" stroke="#1d2a55" stroke-width="1.5" stroke-dasharray="3 5"/>'
            f'<rect y="{y-1.5}" width="46" height="3" rx="1.5" fill="{OR}" filter="url(#glow)" x="{x1}">'
            f'<animate attributeName="x" values="{x1};{x2-46}" dur="{dur}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.85;1" dur="{dur}s" repeatCount="indefinite"/></rect>')

def header(n, title, tag):
    d, b, tw = typed("hd", 30, 68, 38, title, 0.04, 0.16)
    line = packet_line(30 + tw + 26, 846, 56)
    body = fade_group(
        f'<text x="30" y="28" font-size="11" letter-spacing="3.5" fill="{OR}">SECTION {n:02d}</text>'
        f'<text x="846" y="28" font-size="11" letter-spacing="3.5" text-anchor="end" fill="#9aa6c8">{esc(tag)}</text>'
        f'{b}{line}')
    return d, body

def wrap_section(n, title, tag, h_body, body_defs, body_inner, name, label, **kw):
    hd, hb = header(n, title, tag)
    body = hb + f'<g transform="translate(0,{HEAD})">{fade_group(body_inner)}</g>' if body_inner else hb
    h = HEAD + h_body if body_inner else HEAD
    return svg(label, h, hd + body_defs, body, **kw)

# ---------------------------------------------------------------- sections
C_KW, C_STR, C_NAME, C_DIM, C_TXT, C_FN = OR, "#f2a6a6", "#ffffff", "#7f8bad", "#c9d3f0", "#8f9bff"

def about():
    lines = [
        [("class ", C_KW), ("DataScientist", C_NAME), (":", C_TXT)],
        [("    name = ", C_TXT), ('"Hiren Keraliya"', C_STR)],
        [("    role = ", C_TXT), ('"Data Scientist"', C_STR)],
        [("    background = ", C_TXT), ('["Data Science", "Full-Stack Web Dev"]', C_STR)],
        [("    focus = ", C_TXT), ('["Machine Learning", "Healthcare", "Agriculture"]', C_STR)],
        [("    philosophy = ", C_TXT), ('"Accurate, practical, easy to understand."', C_STR)],
        [("    status = ", C_TXT), ('"Open to full-time opportunities"', C_STR)],
        [("", C_TXT)],
        [("    ", C_TXT), ("def ", C_KW), ("what_i_do", C_FN), ("(self):", C_TXT)],
        [("        ", C_TXT), ("return ", C_KW), ('"Clean > Analyze > Model > Decide"', C_STR)],
    ]
    fs, adv, x0, y0, lh = 13, 7.8, 74, 88, 22
    defs, body = "", ""
    for i, segs in enumerate(lines):
        txt = "".join(s for s, _ in segs)
        y = y0 + i * lh
        body += f'<text x="62" y="{y}" font-size="11" text-anchor="end" fill="#3d4a73">{i+1:02d}</text>'
        if not txt.strip(): continue
        ts = 0.07 + i * 0.05
        defs += line_reveal(f"ln{i}", x0, y, 16, len(txt) * adv + 6, ts, ts + 0.04)
        tsp = "".join(f'<tspan fill="{c}">{esc(s)}</tspan>' for s, c in segs)
        body += f'<g clip-path="url(#ln{i})"><text x="{x0}" y="{y}" font-size="{fs}" xml:space="preserve">{tsp}</text></g>'
    last = lines[-1]; lw = sum(len(s) for s, _ in last)
    body += (f'<g opacity="0">{anim("opacity", [0, 0, 1, 1], [0, 0.56, 0.561, 1])}'
             f'<rect x="{x0 + lw*adv + 3:.1f}" y="{y0 + 9*lh - 12}" width="8" height="15" fill="{OR}">'
             f'<animate attributeName="opacity" values="1;0" keyTimes="0;0.5" dur="0.9s" calcMode="discrete" repeatCount="indefinite"/></rect></g>')
    win = (f'<rect x="30" y="16" width="575" height="298" rx="12" fill="#050913" stroke="#18224a"/>'
           f'<line x1="30" x2="605" y1="50" y2="50" stroke="#18224a"/>'
           f'<circle cx="52" cy="33" r="5" fill="{OR}"/><circle cx="70" cy="33" r="5" fill="#2a3355"/><circle cx="88" cy="33" r="5" fill="#2a3355"/>'
           f'<text x="317" y="37" font-size="11" letter-spacing="2" text-anchor="middle" fill="#7f8bad">profile.py</text>')
    cx, cy, R = 740, 150, 92
    panel = (ring(cx, cy, R) + face(cx, cy, 0.52) +
             f'<text x="{cx}" y="{cy+R+34}" font-size="11" letter-spacing="3" text-anchor="middle" fill="#c9d3f0">OPEN TO WORK</text>'
             + pulse_dot(cx - 76, cy + R + 30))
    return wrap_section(1, "About Me", "SYS.ABOUT", 330, defs, win + body + panel, "about", "About Hiren Keraliya - profile.py")

def stack():
    tiles = [("Python", "siPython"), ("NumPy", "siNumpy"), ("Pandas", "siPandas"), ("Scikit-learn", "siScikitlearn"), ("Jupyter", "siJupyter"),
             ("SQL", None), ("MySQL", "siMysql"), ("Git", "siGit"), ("GitHub", "siGithub")]
    tw, th, gap = 140, 96, 28
    rows = [tiles[:5], tiles[5:]]
    body, idx = "", 0
    for r, row in enumerate(rows):
        total = len(row) * tw + (len(row) - 1) * gap
        x0, y = (W - total) / 2, 16 + r * (th + 18)
        for j, (name, key) in enumerate(row):
            x = x0 + j * (tw + gap)
            a = 0.10 + idx * 0.075
            border = anim("stroke", ["#1d2a55", "#1d2a55", OR, "#1d2a55", "#1d2a55"], [0, a, a + 0.035, a + 0.11, 1])
            if key:
                ic = f'<path d="{ICONS[key]["path"]}" fill="#cfd8f5"/>'
            else:
                ic = ('<g fill="none" stroke="#cfd8f5" stroke-width="1.6"><ellipse cx="12" cy="6" rx="8" ry="3"/>'
                      '<path d="M4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6"/><path d="M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/></g>')
            body += (f'<g><rect x="{x:.1f}" y="{y}" width="{tw}" height="{th}" rx="10" fill="#060b18" stroke="#1d2a55" stroke-width="1.3">{border}</rect>'
                     f'<g transform="translate({x+tw/2-18:.1f},{y+16}) scale(1.5)">{ic}</g>'
                     f'<text x="{x+tw/2:.1f}" y="{y+80}" font-size="12" font-weight="700" letter-spacing="1" text-anchor="middle" fill="#fff">{esc(name)}</text></g>')
            idx += 1
    y = 258
    body += f'<text x="30" y="{y}" font-size="11" letter-spacing="3.5" fill="{OR}">CAPABILITIES</text><line x1="150" x2="846" y1="{y-4}" y2="{y-4}" stroke="#1d2a55" stroke-dasharray="3 5"/>'
    caps = [("MACHINE LEARNING", "Classification · Regression · Forecasting · Model Evaluation"),
            ("DATA WORK", "Cleaning · Preprocessing · EDA · Feature Engineering"),
            ("VISUALIZATION", "Dashboards · Matplotlib · Seaborn"),
            ("DATABASES", "SQL · MySQL"),
            ("WEB", "Full-Stack Web Development")]
    for i, (lab, items) in enumerate(caps):
        yy = y + 32 + i * 28
        t = 0.45 + i * 0.05
        body += (f'<g opacity="0">{anim("opacity", [0, 0, 1, 1], [0, t, t + 0.03, 1])}'
                 f'<text x="30" y="{yy}" font-size="11" letter-spacing="2" fill="#7f8bad">{lab}</text>'
                 f'<text x="230" y="{yy}" font-size="13" fill="#e6ecff">{esc(items)}</text></g>')
    return wrap_section(2, "Tech Stack", "SYS.STACK", 420, "", body, "stack", "Tech stack and capabilities")

def workflow():
    steps = [("COLLECT", "raw data"), ("CLEAN", "preprocess"), ("EXPLORE", "EDA"), ("MODEL", "scikit-learn"),
             ("EVALUATE", "metrics"), ("REPORT", "dashboards"), ("DECIDE", "business action")]
    x1, x2, y = 70, 806, 70
    t0, t1 = 0.12, 0.80
    body = f'<line x1="{x1}" x2="{x2}" y1="{y}" y2="{y}" stroke="#1d2a55" stroke-width="2" stroke-dasharray="3 5"/>'
    body += (f'<rect x="{x1}" y="{y-1}" height="2" width="0" fill="{OR}">{anim("width", [0, 0, x2-x1, x2-x1], [0, t0, t1, 1])}</rect>'
             f'<circle r="5" fill="{OR}" filter="url(#glow)" cx="0" cy="0">'
             f'<animateMotion path="M{x1},{y} H{x2}" dur="{T}s" repeatCount="indefinite" calcMode="linear" keyPoints="0;0;1;1" keyTimes="0;{t0};{t1};1"/>'
             f'{anim("opacity", [0, 0, 1, 1, 0, 0], [0, t0 - 0.001, t0, t1, t1 + 0.01, 1])}</circle>')
    for i, (lab, sub) in enumerate(steps):
        x = x1 + i * (x2 - x1) / 6
        ti = t0 + (i / 6) * (t1 - t0)
        st = anim("stroke", ["#1d2a55", OR, OR], [0, ti, 1], discrete=True)
        body += (f'<circle cx="{x:.1f}" cy="{y}" r="27" fill="#060b18" stroke="#1d2a55" stroke-width="2">{st}</circle>'
                 f'<text x="{x:.1f}" y="{y+5}" font-size="15" font-weight="700" text-anchor="middle" fill="#fff">{i+1:02d}</text>'
                 f'<text x="{x:.1f}" y="{y+56}" font-size="11" font-weight="700" letter-spacing="2" text-anchor="middle" fill="#e6ecff">{lab}</text>'
                 f'<text x="{x:.1f}" y="{y+74}" font-size="10" text-anchor="middle" fill="#7f8bad">{esc(sub)}</text>')
    return wrap_section(3, "My Workflow", "SYS.PIPELINE", 175, "", body, "workflow", "Data science workflow from collect to decide")

def projects_header():
    return wrap_section(4, "Projects", "SYS.PROJECTS", 0, "", "", "projects", "Featured projects")

def stats_header():
    return wrap_section(5, "GitHub Stats", "SYS.STATS", 0, "", "", "stats", "GitHub stats")

def looking():
    items = ["Full-time Data Scientist roles", "Teams building intelligent, data-driven products",
             "Healthcare and Agriculture problems", "Growing further in Machine Learning and AI"]
    defs, body = "", ""
    for i, t in enumerate(items):
        y = 62 + i * 44
        ts = 0.08 + i * 0.07
        defs += line_reveal(f"lk{i}", 58, y, 22, len(t) * 10.2 + 6, ts, ts + 0.055)
        body += (f'<text x="30" y="{y}" font-size="17" font-weight="700" fill="{OR}">&gt;</text>'
                 f'<g clip-path="url(#lk{i})"><text x="58" y="{y}" font-size="17" fill="#fff">{esc(t)}</text></g>')
    cx, cy, R = 735, 100, 82
    panel = (ring(cx, cy, R, 16, 26) +
             f'<text x="{cx}" y="{cy-6}" font-size="14" font-weight="700" letter-spacing="2" text-anchor="middle" fill="#fff">DATA</text>'
             f'<text x="{cx}" y="{cy+14}" font-size="14" font-weight="700" letter-spacing="2" text-anchor="middle" fill="#fff">SCIENTIST</text>'
             f'<text x="{cx}" y="{cy+34}" font-size="10" letter-spacing="3" text-anchor="middle" fill="#7f8bad">FULL-TIME</text>'
             + pulse_dot(cx, cy - 30) +
             f'<text x="{cx}" y="{cy+R+34}" font-size="11" letter-spacing="3" text-anchor="middle" fill="#c9d3f0">OPEN TO WORK</text>')
    return wrap_section(6, "Open To Work", "SYS.STATUS", 230, defs, body + panel, "looking", "What I am looking for", glow_x=0.84, glow_y=0.45)

def connect():
    d, b, tw = typed("cn", 38, 104, 64, "Let's connect", 0.05, 0.25)
    sub = "Have a data problem? Let's turn it into a decision."
    d += line_reveal("cs", 40, 146, 20, len(sub) * 9.6 + 6, 0.28, 0.42)
    body = (b + f'<g clip-path="url(#cs)"><text x="40" y="146" font-size="16" fill="#c9d3f0">{esc(sub)}</text></g>'
            f'<g opacity="0">{anim("opacity", [0, 0, 1, 1], [0, 0.44, 0.47, 1])}'
            f'<text x="40" y="178" font-size="12" letter-spacing="1.5" fill="#7f8bad">Python · SQL · Machine Learning · Healthcare · Agriculture</text></g>'
            + packet_line(40, 836, 214, 3.6))
    cx, cy, R = 740, 108, 86
    body += ring(cx, cy, R) + face(cx, cy, 0.5)
    return wrap_section(7, "Contact", "SYS.CONTACT", 240, d, body, "connect", "Contact and call to action")

if __name__ == "__main__":
    out = os.path.join(HERE, "assets")
    os.makedirs(out, exist_ok=True)
    for name, fn in [("about", about), ("stack", stack), ("workflow", workflow), ("projects", projects_header),
                     ("stats", stats_header), ("looking", looking), ("connect", connect)]:
        open(os.path.join(out, f"{name}.svg"), "w", encoding="utf-8").write(fn())
        print("wrote", f"assets/{name}.svg")
