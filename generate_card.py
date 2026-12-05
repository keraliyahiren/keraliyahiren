#!/usr/bin/env python3
"""Generate an animated GitHub profile card (card.svg) from REAL GitHub stats.

Usage
  python generate_card.py --user keraliyahiren --out card.svg          # live data (needs GITHUB_TOKEN)
  python generate_card.py --offline --repos 7 --stars 0 --contributions 89 --followers 1 \
         --langs "Jupyter Notebook,TypeScript,PHP"                      # manual snapshot
Only the Python standard library is used.
"""
import argparse, datetime, html, json, os, sys, urllib.request
from collections import Counter

T = 10  # loop length in seconds
EASE = "0.22 0.61 0.36 1"
CX, CY, R = 690, 222, 165
MONO = "'JetBrains Mono','SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"

QUERY = """query($login:String!){user(login:$login){
  followers{totalCount}
  repositories(ownerAffiliations:OWNER,privacy:PUBLIC,first:100){
    totalCount nodes{isFork stargazerCount primaryLanguage{name}}}
  contributionsCollection{contributionCalendar{totalContributions}}}}"""


def fetch(login, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-card"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data or not data.get("data", {}).get("user"):
        sys.exit(f"GitHub API error: {data.get('errors') or 'user not found'}")
    u = data["data"]["user"]
    own = [n for n in u["repositories"]["nodes"] if not n["isFork"]]
    langs = Counter(n["primaryLanguage"]["name"] for n in own if n["primaryLanguage"])
    return dict(
        repos=u["repositories"]["totalCount"],
        stars=sum(n["stargazerCount"] for n in own),
        contributions=u["contributionsCollection"]["contributionCalendar"]["totalContributions"],
        followers=u["followers"]["totalCount"],
        langs=[l for l, _ in langs.most_common(3)])


# ---------- SMIL helpers ----------
def _kt(times): return ";".join(f"{t:g}" for t in times)

def anim(attr, values, times, ease=False, discrete=False, dur=T):
    mode = ""
    if discrete: mode = ' calcMode="discrete"'
    elif ease: mode = f' calcMode="spline" keySplines="{";".join([EASE] * (len(values) - 1))}"'
    return (f'<animate attributeName="{attr}" values="{";".join(map(str, values))}" '
            f'keyTimes="{_kt(times)}" dur="{dur}s" repeatCount="indefinite"{mode}/>')

def move(values, times, ease=False):
    mode = f' calcMode="spline" keySplines="{";".join([EASE] * (len(values) - 1))}"' if ease else ""
    return (f'<animateTransform attributeName="transform" type="translate" '
            f'values="{";".join(values)}" keyTimes="{_kt(times)}" dur="{T}s" repeatCount="indefinite"{mode}/>')


def odometer(value, x, ytop, idx0, size=34, cell_h=40):
    """Rolling digits. Returns (defs, body, digits_used)."""
    defs, body = [], []
    adv = size * 0.6
    for k, ch in enumerate(str(value)):
        d, i = int(ch), idx0 + k
        cx = x + k * adv
        defs.append(f'<clipPath id="dc{i}"><rect x="{cx-1:.1f}" y="{ytop}" width="{adv+2:.1f}" height="{cell_h}"/></clipPath>')
        rows = "".join(f'<text x="{cx:.1f}" y="{ytop + 31 + r * cell_h}">{r % 10}</text>' for r in range(20))
        ts = 0.16 + i * 0.018
        te = ts + 0.22
        tgt = (10 + d) * cell_h
        body.append(f'<g clip-path="url(#dc{i})"><g>{move(["0 0", "0 0", f"0 -{tgt}", f"0 -{tgt}"], [0, ts, te, 1], ease=True)}{rows}</g></g>')
    return "".join(defs), "".join(body), len(str(value))


def build(s, stamp):
    esc = html.escape
    langs = " / ".join(s["langs"]) if s["langs"] else "Python"
    # --- timeline (fractions of T) ---
    FADE_IN, SCAN_END, FADE_OUT = 0.03, 0.22, 0.95

    # name typing
    widths = [0, 55, 105, 156, 206, 262, 262]
    typed_t = [0, 0.08, 0.11, 0.14, 0.17, 0.20, 1]
    name_clip = f'<rect x="40" y="110" height="100" width="0">{anim("width", widths, typed_t, discrete=True)}</rect>'
    adv = 84 * 0.6
    cur_x = [44 + n * adv for n in (0, 1, 2, 3, 4, 5, 5)]
    cursor = (f'<rect y="126" width="7" height="66" fill="#f07a35" x="44">'
              f'{anim("x", [f"{v:.1f}" for v in cur_x], typed_t, discrete=True)}'
              f'<animate attributeName="opacity" values="1;0" keyTimes="0;0.5" dur="0.9s" calcMode="discrete" repeatCount="indefinite"/></rect>')

    # face
    face_clip = (f'<rect x="{CX-R-10}" y="{CY-R}" width="{2*R+20}" height="0">'
                 f'{anim("height", [0, 0, 2*R, 2*R], [0, FADE_IN, SCAN_END, 1])}</rect>')
    scan = (f'<g opacity="0">{anim("opacity", [0, 1, 1, 0, 0], [0, FADE_IN, SCAN_END, 0.25, 1])}'
            f'<g>{move([f"0 {CY-R}", f"0 {CY-R}", f"0 {CY+R}", f"0 {CY+R}"], [0, FADE_IN, SCAN_END, 1])}'
            f'<rect x="{CX-R+6}" y="-1" width="{2*R-12}" height="2.5" rx="1" fill="#ff8a3d" filter="url(#glow)"/></g></g>')

    ex1, ex2, ey, ew, eh = 627, 721, 116, 46, 88
    blink_t = [0, 0.52, 0.535, 0.55, 0.74, 0.755, 0.77, 1]
    def eye(x):
        hs = [eh, eh, 6, eh, eh, 6, eh, eh]
        ys = [ey, ey, ey + eh // 2 - 3, ey, ey, ey + eh // 2 - 3, ey, ey]
        return (f'<rect x="{x}" y="{ey}" width="{ew}" height="{eh}" fill="url(#px)">'
                f'{anim("height", hs, blink_t)}{anim("y", ys, blink_t)}</rect>')
    mouth = (f'<rect x="583" y="253" width="90" height="48" fill="url(#px)"/>'
             f'<rect x="721" y="253" width="90" height="48" fill="url(#px)"/>')
    # mouth "talks" while the name is being typed
    mouth = mouth.replace('height="48" fill="url(#px)"/>',
        f'height="48" fill="url(#px)">{anim("height", [48, 48, 30, 48, 34, 48, 48], [0, 0.08, 0.11, 0.14, 0.17, 0.20, 1])}</rect>')

    # stats
    cols = [("REPOSITORIES", s["repos"], 44), ("STARS", s["stars"], 250),
            ("CONTRIBUTIONS", s["contributions"], 456), ("FOLLOWERS", s["followers"], 662)]
    defs_o, body_o, labels, idx = [], [], [], 0
    for name, val, x in cols:
        d, b, n = odometer(val, x, 428, idx)
        defs_o.append(d); body_o.append(b); idx += n
        labels.append(f'<text x="{x}" y="418" font-size="10" letter-spacing="2.5" fill="#7f8bad">{name}</text>'
                      f'<circle cx="{x+150}" cy="414" r="3" fill="#ff7a2f"><animate attributeName="opacity" values=".25;1;.25" dur="2s" repeatCount="indefinite"/></circle>')

    rings = (
        f'<circle cx="{CX}" cy="{CY}" r="{R}" fill="none" stroke="#252c4d" stroke-width="1"/>'
        f'<circle cx="{CX}" cy="{CY}" r="{R}" fill="none" stroke="#ff7a2f" stroke-width="2" stroke-linecap="round" stroke-dasharray="150 890" opacity=".9">'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {CX} {CY}" to="360 {CX} {CY}" dur="14s" repeatCount="indefinite"/></circle>'
        f'<circle cx="{CX}" cy="{CY}" r="{R-14}" fill="none" stroke="#6c63c9" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="70 60 20 60 12 700" opacity=".55">'
        f'<animateTransform attributeName="transform" type="rotate" from="360 {CX} {CY}" to="0 {CX} {CY}" dur="22s" repeatCount="indefinite"/></circle>'
        f'<circle cx="{CX}" cy="{CY}" r="{R+12}" fill="none" stroke="#1b2242" stroke-width="1" stroke-dasharray="2 8"/>')

    fade = anim("opacity", [0, 1, 1, 0, 0], [0, FADE_IN, FADE_OUT, 0.99, 1])

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 876 506" width="876" height="506" role="img" aria-label="Animated GitHub profile card for @keraliyahiren">
<title>Hiren Keraliya - live GitHub identity card</title>
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#070d1f"/><stop offset="1" stop-color="#050912"/></linearGradient>
<radialGradient id="glowbg" cx="{CX/876:.3f}" cy="{CY/506:.3f}" r="0.42"><stop offset="0" stop-color="#ff6a1f" stop-opacity=".22"/><stop offset="1" stop-color="#ff6a1f" stop-opacity="0"/></radialGradient>
<pattern id="grid" width="26" height="26" patternUnits="userSpaceOnUse"><path d="M26 0H0V26" fill="none" stroke="#0e1731" stroke-width="1"/></pattern>
<pattern id="dots" width="3" height="3" patternUnits="userSpaceOnUse"><rect width="2" height="2" fill="#f2f6ff"/></pattern>
<pattern id="px" width="4.5" height="4.5" patternUnits="userSpaceOnUse"><circle cx="2.25" cy="2.25" r="1.45" fill="#e08c8c"/></pattern>
<filter id="glow" x="-5%" y="-400%" width="110%" height="900%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<clipPath id="card"><rect width="876" height="506" rx="18"/></clipPath>
<clipPath id="nameClip">{name_clip}</clipPath>
<clipPath id="faceClip">{face_clip}</clipPath>
{"".join(defs_o)}
</defs>
<g clip-path="url(#card)" font-family="{MONO}">
<rect width="876" height="506" fill="url(#bg)"/>
<rect width="876" height="506" fill="url(#grid)"/>
<rect width="876" height="506" fill="url(#glowbg)"/>
<rect x=".5" y=".5" width="875" height="505" rx="18" fill="none" stroke="#18224a"/>
<g opacity="0">{fade}
  <text x="44" y="48" font-size="11" letter-spacing="3.5" fill="#9aa6c8">LIVING IDENTITY / DATA SCIENCE</text>
  <text x="832" y="48" font-size="12" text-anchor="end" fill="#c9d3f0">@keraliyahiren</text>
  {rings}
  <g clip-path="url(#faceClip)">
    <rect x="{CX-R+22}" y="{CY-R+22}" width="{2*R-44}" height="{2*R-44}" rx="{R-22}" fill="#2a1520" opacity=".22"/>
    {eye(ex1)}{eye(ex2)}{mouth}
  </g>
  {scan}
  <text x="44" y="108" font-size="11" letter-spacing="4.5" fill="#f07a35">HELLO, WORLD. I'M</text>
  <g clip-path="url(#nameClip)">
    <text x="44" y="190" font-size="84" font-weight="700" fill="#ffffff" opacity=".12">Hiren</text>
    <text x="44" y="190" font-size="84" font-weight="700" fill="url(#dots)">Hiren</text>
  </g>
  {cursor}
  <text x="44" y="330" font-size="16" font-weight="700" fill="#ffffff">{esc(langs)}</text>
  <text x="44" y="354" font-size="11" fill="#8a96b8">Data Scientist · Machine Learning · Healthcare &amp; Agriculture</text>
  <line x1="44" x2="832" y1="392" y2="392" stroke="#1d2a55" stroke-width="1"/>
  {"".join(labels)}
  <g font-size="34" font-weight="700" fill="#ffffff">{"".join(body_o)}</g>
  <text x="832" y="488" font-size="9" letter-spacing="2" text-anchor="end" fill="#4d5a82">{esc(stamp)}</text>
</g>
</g>
</svg>
'''


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--user", default="keraliyahiren")
    p.add_argument("--out", default="card.svg")
    p.add_argument("--offline", action="store_true")
    p.add_argument("--repos", type=int, default=7)
    p.add_argument("--stars", type=int, default=0)
    p.add_argument("--contributions", type=int, default=89)
    p.add_argument("--followers", type=int, default=1)
    p.add_argument("--langs", default="Jupyter Notebook,TypeScript,PHP")
    a = p.parse_args()
    today = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    if a.offline:
        s = dict(repos=a.repos, stars=a.stars, contributions=a.contributions,
                 followers=a.followers, langs=[l.strip() for l in a.langs.split(",") if l.strip()])
        stamp = f"SNAPSHOT {today}"
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_STATS_TOKEN")
        if not token: sys.exit("Set GITHUB_TOKEN (or use --offline).")
        s = fetch(a.user, token)
        stamp = f"LIVE DATA / UPDATED {today}"
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(build(s, stamp))
    print("wrote", a.out, s)

if __name__ == "__main__":
    main()
