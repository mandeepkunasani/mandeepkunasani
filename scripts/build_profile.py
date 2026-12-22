#!/usr/bin/env python3
"""Builds the SVG cards used by the profile README.

Static cards: banner, project spotlight, experience timeline.
Live cards (most used languages, contribution streak) come from the GitHub
GraphQL API when GITHUB_TOKEN is set; the daily GitHub Action does this.

Designed and developed by Mandeep Kunasani.
"""
import base64
import datetime as dt
import html
import json
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "generated")
LOGIN = os.environ.get("GH_LOGIN", "mandeepkunasani")

# GitHub dark palette with a crimson accent
BG = "#0d1117"
CARD = "#161b22"
LINE = "#30363d"
TEXT = "#e6edf3"
MUTED = "#8b949e"
RED = "#dc2626"
RED2 = "#f87171"
GREEN = "#3fb950"
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Consolas, 'Liberation Mono', monospace"

ROLES = ["AI / ML Developer", "Full-Stack Developer", "Research: AI for data-center cooling"]

# when, role, org, note, status ("upcoming" | "certified" | "")
EXPERIENCE = [
    ("Jan 2027", "Web Development Intern", "Persevex", "Selected for the January 2027 batch", "upcoming"),
    ("Jun - Jul 2026", "Def-Space Tech Intern", "BSERC", "Generative AI, cyber security, drones, robotics, AI dashboards", "certified"),
    ("Jun - Jul 2026", "Website Design & Development Intern", "iStudio", "Website design and development", "certified"),
    ("May - Jun 2026", "App Development Intern", "ScholarX", "Built a cross-platform notes app and a location-based app", "certified"),
    ("Feb - Jun 2026", "Data Science Intern", "iStudio", "Data science training and internship", "certified"),
    ("Jan - Apr 2025", "Data Science Intern", "1Stop.ai x Personifwy", "Industrial program and project-based internship", "certified"),
    ("Feb - May 2026", "Data Science with Python", "Skillumni", "Training and internship program", ""),
    ("May - Jun 2026", "Data Science Intern", "Decode Labs", "Remote projects with mentor-led sessions", "certified"),
    ("Jun - Jul 2026", "Full Stack Development Intern", "CodeAlpha", "Virtual, project-based full stack work", "certified"),
]


def esc(s):
    return html.escape(str(s), quote=True)


def tw(text, size=13.0, bold=False):
    w = 0.0
    for ch in text:
        if ch.isupper() or ch in "MW@%&":
            w += 0.66
        elif ch in "il.,:;|!'I1 ()":
            w += 0.30
        elif ch.isdigit():
            w += 0.56
        else:
            w += 0.53
    return w * size * (1.05 if bold else 1.0)


def photo_uri():
    with open(os.path.join(ROOT, "assets", "photo.jpg"), "rb") as fh:
        return "data:image/jpeg;base64," + base64.b64encode(fh.read()).decode()


def write(name, svg):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
        fh.write(svg)
    print("wrote", name, len(svg), "bytes")


def frame(w, h, body, defs="", style="", border=RED):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG}"/><stop offset="1" stop-color="#121821"/></linearGradient>
{defs}
</defs>
<style>
text{{font-family:{SANS};}} .mono{{font-family:{MONO};}}
.in{{opacity:0;animation:in .7s ease forwards}}
@keyframes in{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
{style}
</style>
<rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="14" fill="url(#bg)" stroke="{border}" stroke-opacity=".55" stroke-width="1.5"/>
{body}
</svg>
"""


def title(x, y, label, color=RED2, size=18):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="700" fill="{color}">{esc(label)}</text>'


# ---------------------------------------------------------------- banner
def banner(stats):
    w, h = 1000, 320
    cx, cy, r = 170, 160, 98
    defs = f"""<radialGradient id="glow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{RED}" stop-opacity="0.32"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient>
<radialGradient id="glow2" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{RED}" stop-opacity="0.14"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient>
<clipPath id="pc"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>
<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#ffffff" fill-opacity=".05"/></pattern>"""
    style = f""".ring{{transform-origin:{cx}px {cy}px;animation:spin 30s linear infinite}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
.d1{{animation-delay:.1s}} .d2{{animation-delay:.3s}} .d3{{animation-delay:.5s}} .d4{{animation-delay:.7s}} .d5{{animation-delay:.9s}}
.pulse{{animation:pu 2s ease-in-out infinite}}@keyframes pu{{50%{{opacity:.3}}}}"""
    b = [f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="13" fill="url(#dots)"/>',
         f'<circle cx="{w-120}" cy="40" r="230" fill="url(#glow2)"/>',
         f'<circle cx="{cx}" cy="{cy}" r="160" fill="url(#glow)"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{r+3}" fill="{BG}" stroke="{RED}" stroke-width="2.5"/>',
         f'<image href="{photo_uri()}" x="{cx-r}" y="{cy-r}" width="{2*r}" height="{2*r}" clip-path="url(#pc)" preserveAspectRatio="xMidYMid slice"/>',
         f'<g class="ring"><circle cx="{cx}" cy="{cy}" r="{r+14}" fill="none" stroke="{RED2}" stroke-opacity=".55" stroke-width="1.5" stroke-dasharray="3 9" stroke-linecap="round"/>'
         f'<circle cx="{cx + r + 14}" cy="{cy}" r="4" fill="{RED}"/></g>']
    x0 = 330
    b.append(f'<g class="in d1"><text x="{x0}" y="78" class="mono" font-size="12.5" letter-spacing="2.5" fill="{RED2}">HI THERE, I\'M</text></g>')
    b.append(f'<g class="in d2"><text x="{x0-2}" y="128" font-size="48" font-weight="800" fill="{TEXT}" letter-spacing="-1">Mandeep Kunasani</text></g>')
    # typing line (SMIL, loops)
    period = 3.6
    total = period * len(ROLES)
    cw, ty = 10.8, 166
    parts = []
    for i, role in enumerate(ROLES):
        width = len(role) * cw + 2
        a = i * period / total
        keys = [0, a, a + 1.2 / total, a + 2.9 / total, a + 3.3 / total, 1]
        vals = [0, 0, width, width, 0, 0]
        k2, v2 = [], []
        for k, v in zip(keys, vals):
            if k2 and abs(k - k2[-1]) < 1e-9:
                k2[-1], v2[-1] = k, v
                continue
            k2.append(k)
            v2.append(v)
        kt = ";".join(f"{k:.4f}" for k in k2)
        vv = ";".join(f"{v:.1f}" for v in v2)
        parts.append(f'<clipPath id="tc{i}"><rect x="{x0}" y="{ty-20}" width="0" height="28"><animate attributeName="width" values="{vv}" keyTimes="{kt}" dur="{total}s" repeatCount="indefinite"/></rect></clipPath>'
                     f'<text x="{x0}" y="{ty}" class="mono" font-size="18" fill="{RED2}" clip-path="url(#tc{i})">{esc(role)}</text>')
    b.append(f'<g class="in d3"><text x="{x0}" y="{ty}" class="mono" font-size="18" fill="{MUTED}">&gt;</text><g transform="translate(18 0)">{"".join(parts)}</g></g>')
    b.append(f'<g class="in d4"><text x="{x0}" y="204" font-size="15" fill="{TEXT}" fill-opacity=".82">B.Tech CSE · SRM Institute of Science and Technology, Chennai · Class of 2028</text></g>')
    tiles = [("8.7", "CGPA"), ("8", "INTERNSHIPS"), ("14", "LIVE APPS"), (str(stats.get("repos", "40+")), "PUBLIC REPOS")]
    for i, (v, l) in enumerate(tiles):
        bx = x0 + i * 152
        b.append(f'<g class="in d5"><rect x="{bx}" y="232" width="140" height="56" rx="10" fill="{CARD}" stroke="{LINE}"/>'
                 f'<rect x="{bx}" y="232" width="3" height="56" rx="1.5" fill="{RED}"/>'
                 f'<text x="{bx+16}" y="261" font-size="22" font-weight="800" fill="{TEXT}">{esc(v)}</text>'
                 f'<text x="{bx+16}" y="278" class="mono" font-size="9.5" letter-spacing="1.2" fill="{MUTED}">{esc(l)}</text></g>')
    b.append(f'<circle cx="{w-32}" cy="32" r="5" fill="{GREEN}" class="pulse"/>'
             f'<text x="{w-44}" y="36" text-anchor="end" class="mono" font-size="11" fill="{MUTED}">open to internships</text>')
    return frame(w, h, "\n".join(b), defs, style)


# ---------------------------------------------------------------- spotlight
def spotlight():
    w, h = 1000, 250
    b = [f'<text x="32" y="44" class="mono" font-size="11.5" letter-spacing="2" fill="{RED2}">FEATURED PROJECT SPOTLIGHT</text>',
         f'<text x="32" y="82" font-size="30" font-weight="800" fill="{TEXT}">Margadarsi One</text>',
         f'<text x="32" y="108" font-size="15" fill="{MUTED}">School ERP with live GPS bus tracking, built for a real school in Andhra Pradesh</text>']
    pts = ["Separate portals for admin, director, teachers, accounts, parents and students",
           "Live bus tracking on OpenStreetMap for parents and staff",
           "Fees, attendance and admissions in one place, with an AI help chatbot"]
    for i, p in enumerate(pts):
        y = 142 + i * 25
        b.append(f'<g class="in" style="animation-delay:{.2 + i*.15:.2f}s"><rect x="32" y="{y-9}" width="8" height="8" rx="2" fill="{RED}"/>'
                 f'<text x="50" y="{y}" font-size="14" fill="{TEXT}" fill-opacity=".88">{esc(p)}</text></g>')
    x = 32
    for s in ["FastAPI", "React", "TypeScript", "PostgreSQL", "Redis", "Leaflet"]:
        cw = tw(s, 12, True) + 22
        b.append(f'<rect x="{x}" y="208" width="{cw:.0f}" height="24" rx="12" fill="{RED}" fill-opacity=".12" stroke="{RED}" stroke-opacity=".5"/>'
                 f'<text x="{x + cw/2:.1f}" y="224" text-anchor="middle" font-size="12" font-weight="600" fill="{RED2}">{esc(s)}</text>')
        x += cw + 8
    b.append(f'<rect x="{w-122}" y="28" width="92" height="26" rx="13" fill="{GREEN}" fill-opacity=".12" stroke="{GREEN}" stroke-opacity=".5"/>'
             f'<circle cx="{w-104}" cy="41" r="4" fill="{GREEN}" class="pulse"/>'
             f'<text x="{w-92}" y="45.5" class="mono" font-size="11.5" font-weight="700" fill="{GREEN}">LIVE NOW</text>')
    mx, my = 712, 74
    route = f"M{mx+92} {my+86} C {mx+120} {my+50}, {mx+150} {my+92}, {mx+180} {my+60} S {mx+222} {my+70}, {mx+236} {my+52}"
    mock = [f'<rect x="{mx}" y="{my}" width="256" height="150" rx="10" fill="{CARD}" stroke="{LINE}"/>',
            f'<circle cx="{mx+14}" cy="{my+13}" r="3.5" fill="#ff5f57"/><circle cx="{mx+26}" cy="{my+13}" r="3.5" fill="#febc2e"/><circle cx="{mx+38}" cy="{my+13}" r="3.5" fill="#28c840"/>',
            f'<line x1="{mx}" y1="{my+26}" x2="{mx+256}" y2="{my+26}" stroke="{LINE}"/>',
            f'<rect x="{mx+12}" y="{my+38}" width="60" height="100" rx="6" fill="{BG}"/>']
    mock += [f'<rect x="{mx+20}" y="{my+48+i*16}" width="{44 - (i % 2)*12}" height="6" rx="3" fill="{MUTED}" fill-opacity=".35"/>' for i in range(5)]
    mock += [f'<rect x="{mx+82}" y="{my+38}" width="162" height="62" rx="6" fill="#0f2a1f"/>',
             f'<path d="{route}" fill="none" stroke="{GREEN}" stroke-width="2" stroke-dasharray="4 4"/>',
             f'<circle r="5" fill="{RED}"><animateMotion dur="6s" repeatCount="indefinite" path="{route}"/></circle>']
    mock += [f'<rect x="{mx+82 + i*56}" y="{my+108}" width="50" height="30" rx="6" fill="{BG}"/><rect x="{mx+90 + i*56}" y="{my+116}" width="26" height="6" rx="3" fill="{RED2}" fill-opacity=".6"/>' for i in range(3)]
    b.append('<g class="in" style="animation-delay:.3s">' + "".join(mock) + "</g>")
    style = ".pulse{animation:pu 1.8s ease-in-out infinite}@keyframes pu{50%{opacity:.3}}"
    return frame(w, h, "\n".join(b), "", style)


# ---------------------------------------------------------------- experience
def experience():
    w = 1000
    top, step = 100, 54
    n = len(EXPERIENCE)
    h = top + step * n - 10
    b = [f'<text x="32" y="44" class="mono" font-size="11.5" letter-spacing="2" fill="{RED2}">EXPERIENCE</text>',
         f'<text x="32" y="72" font-size="22" font-weight="800" fill="{TEXT}">Internships</text>',
         f'<line x1="176" y1="{top-4}" x2="176" y2="{top + step*(n-1) + 6}" stroke="{LINE}" stroke-width="2"/>',
         f'<line x1="176" y1="{top-4}" x2="176" y2="{top + step*(n-1) + 6}" stroke="{RED}" stroke-width="2" class="draw"/>']
    for i, (when, role, org, note, status) in enumerate(EXPERIENCE):
        y = top + i * step
        c = GREEN if status == "upcoming" else RED
        pcls = ' class="pulse"' if status == "upcoming" else ""
        dot = (f'<circle cx="176" cy="{y-4}" r="8" fill="{BG}" stroke="{c}" stroke-width="2.5"/>'
               f'<circle cx="176" cy="{y-4}" r="3" fill="{c}"{pcls}/>')
        tag = ""
        if status:
            label = "UPCOMING" if status == "upcoming" else "CERTIFIED"
            tc = GREEN if status == "upcoming" else RED2
            tw_ = tw(label, 9.5, True) + 22
            tag = (f'<rect x="{w-32-tw_:.0f}" y="{y-14}" width="{tw_:.0f}" height="20" rx="10" fill="{tc}" fill-opacity=".12" stroke="{tc}" stroke-opacity=".5"/>'
                   f'<text x="{w-32-tw_/2:.0f}" y="{y}" text-anchor="middle" class="mono" font-size="9.5" font-weight="700" fill="{tc}">{label}</text>')
        b.append(f'<g class="in" style="animation-delay:{.15 + i*.12:.2f}s">'
                 f'<text x="152" y="{y}" text-anchor="end" class="mono" font-size="11.5" fill="{MUTED}">{esc(when)}</text>{dot}'
                 f'<text x="200" y="{y}" font-size="15.5" font-weight="700" fill="{TEXT}">{esc(role)}'
                 f'<tspan font-size="14.5" font-weight="600" fill="{RED2}">  @ {esc(org)}</tspan></text>{tag}'
                 f'<text x="200" y="{y+20}" font-size="13" fill="{MUTED}">{esc(note)}</text></g>')
    style = """.draw{stroke-dasharray:600;stroke-dashoffset:600;animation:dr 1.8s ease forwards .2s}@keyframes dr{to{stroke-dashoffset:0}}
.pulse{animation:pu 1.8s ease-in-out infinite}@keyframes pu{50%{opacity:.3}}"""
    return frame(w, h, "\n".join(b), "", style)


# ---------------------------------------------------------------- live data
QUERY = """query($login:String!){user(login:$login){
 repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:PUSHED_AT,direction:DESC}){
  totalCount nodes{name stargazerCount
   languages(first:8,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
}}"""


def fetch():
    token = os.environ.get("GITHUB_TOKEN")
    if not token or not os.environ.get("GITHUB_ACTIONS"):
        return None
    req = urllib.request.Request("https://api.github.com/graphql",
                                 data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
                                 headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                                          "User-Agent": "profile-readme-builder"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit("GraphQL error: " + json.dumps(data["errors"])[:500])
    u = data["data"]["user"]
    nodes = u["repositories"]["nodes"]
    repos = [n for n in nodes if n["name"].lower() != LOGIN.lower()]
    langs = {}
    for n in repos:
        for e in n["languages"]["edges"]:
            nm = e["node"]["name"]
            langs.setdefault(nm, [0, e["node"]["color"] or "#888888"])
            langs[nm][0] += e["size"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    return {
        "repos": u["repositories"]["totalCount"] - (len(nodes) - len(repos)),
        "stars": sum(n["stargazerCount"] for n in repos),
        "total": cal["totalContributions"],
        "langs": langs,
        "days": [d for wk in cal["weeks"] for d in wk["contributionDays"]],
        "updated": dt.datetime.utcnow().strftime("%d %b %Y"),
    }


def streaks(days):
    counts = [(d["date"], d["contributionCount"]) for d in days]
    longest = cur = 0
    lstart = lend = run_start = None
    for date, c in counts:
        if c > 0:
            if cur == 0:
                run_start = date
            cur += 1
            if cur > longest:
                longest, lstart, lend = cur, run_start, date
        else:
            cur = 0
    current, cstart, i = 0, None, len(counts) - 1
    if i >= 0 and counts[i][1] == 0:
        i -= 1
    cend = counts[i][0] if i >= 0 else None
    while i >= 0 and counts[i][1] > 0:
        current += 1
        cstart = counts[i][0]
        i -= 1
    return current, cstart, cend, longest, lstart, lend


def fmt(d):
    return dt.date.fromisoformat(d).strftime("%b %d") if d else "-"


def languages(s):
    w, h = 1000, 170
    langs = sorted(s["langs"].items(), key=lambda kv: -kv[1][0])
    total = sum(v[0] for _, v in langs) or 1
    rows = [(n, v[0] / total, v[1]) for n, v in langs[:8]]
    b = [title(32, 46, "Most Used Languages"),
         f'<text x="{w-32}" y="46" text-anchor="end" class="mono" font-size="11" fill="{MUTED}">across public repos · {esc(s["updated"])}</text>',
         f'<clipPath id="bar"><rect x="32" y="64" width="{w-64}" height="12" rx="6"/></clipPath>',
         f'<rect x="32" y="64" width="{w-64}" height="12" rx="6" fill="{LINE}"/>']
    x, segs = 32.0, []
    for n, p, c in rows:
        sw = p * (w - 64)
        segs.append(f'<rect x="{x:.1f}" y="64" width="{sw:.1f}" height="12" fill="{c}"/>')
        x += sw
    b.append(f'<g clip-path="url(#bar)"><g class="grow">{"".join(segs)}</g></g>')
    for i, (n, p, c) in enumerate(rows):
        col, row = i % 4, i // 4
        lx, ly = 32 + col * 236, 112 + row * 30
        b.append(f'<g class="in" style="animation-delay:{.3 + i*.07:.2f}s"><circle cx="{lx+6}" cy="{ly-4}" r="5.5" fill="{c}"/>'
                 f'<text x="{lx+20}" y="{ly}" font-size="13.5" fill="{TEXT}">{esc(n)}</text>'
                 f'<text x="{lx+20 + tw(n, 13.5) + 8:.0f}" y="{ly}" class="mono" font-size="12" fill="{MUTED}">{p*100:.1f}%</text></g>')
    style = ".grow{transform-box:fill-box;transform-origin:0 50%;transform:scaleX(0);animation:g 1.2s cubic-bezier(.2,.8,.2,1) forwards}@keyframes g{to{transform:scaleX(1)}}"
    return frame(w, h, "\n".join(b), "", style)


def streak(s):
    w, h = 1000, 190
    cur, cs, ce, lon, ls, le = streaks(s["days"])
    first = s["days"][0]["date"] if s["days"] else None
    b = []
    cols = [(166, str(s["total"]), "Total Contributions", f"{fmt(first)} - Present"),
            (500, str(cur), "Current Streak", f"{fmt(cs)} - {fmt(ce)}" if cur else "Starts with the next commit"),
            (834, str(lon), "Longest Streak", f"{fmt(ls)} - {fmt(le)}" if lon else "-")]
    for x, v, lab, sub in cols:
        if lab == "Current Streak":
            frac = min(1.0, cur / max(1, lon)) if lon else 0
            to = 264 - 264 * max(frac, .08)
            b.append(f'<circle cx="{x}" cy="84" r="42" fill="none" stroke="{LINE}" stroke-width="5"/>'
                     f'<circle cx="{x}" cy="84" r="42" fill="none" stroke="{RED}" stroke-width="5" stroke-linecap="round" transform="rotate(-90 {x} 84)" '
                     f'stroke-dasharray="264" stroke-dashoffset="{to:.0f}" class="ring"/>'
                     f'<path class="flame" d="M{x} 28 c7 7 11 13 5 20 c-3 -4 -8 -4 -10 0 c-6 -7 -2 -13 5 -20z" fill="{RED2}" stroke="{RED}" stroke-width="1.5"/>'
                     f'<text x="{x}" y="94" text-anchor="middle" font-size="28" font-weight="800" fill="{TEXT}">{v}</text>'
                     f'<text x="{x}" y="150" text-anchor="middle" font-size="14.5" font-weight="700" fill="{RED2}">{lab}</text>'
                     f'<text x="{x}" y="170" text-anchor="middle" class="mono" font-size="11" fill="{MUTED}">{esc(sub)}</text>')
        else:
            b.append(f'<text x="{x}" y="96" text-anchor="middle" font-size="32" font-weight="800" fill="{TEXT}">{v}</text>'
                     f'<text x="{x}" y="138" text-anchor="middle" font-size="14.5" font-weight="700" fill="{RED2}">{lab}</text>'
                     f'<text x="{x}" y="160" text-anchor="middle" class="mono" font-size="11" fill="{MUTED}">{esc(sub)}</text>')
    b.append(f'<line x1="333" y1="36" x2="333" y2="160" stroke="{LINE}"/><line x1="667" y1="36" x2="667" y2="160" stroke="{LINE}"/>')
    style = (".ring{animation:r 1.4s ease both .3s}@keyframes r{from{stroke-dashoffset:264}}"
             ".flame{transform-box:fill-box;transform-origin:50% 100%;animation:fl 1.1s ease-in-out infinite alternate}"
             "@keyframes fl{to{transform:scale(.9,1.12)}}")
    return frame(w, h, "\n".join(b), "", style)


# ---------------------------------------------------------------- main
def main():
    data = None
    try:
        data = fetch()
    except Exception as exc:  # keep the static cards even if the API call fails
        print("live data unavailable:", exc, file=sys.stderr)
    cache = os.path.join(OUT, "data.json")
    if data:
        os.makedirs(OUT, exist_ok=True)
        with open(cache, "w") as fh:
            json.dump(data, fh)
    elif os.path.exists(cache):
        with open(cache) as fh:
            data = json.load(fh)
    write("banner.svg", banner({"repos": data["repos"] if data else "40+"}))
    write("spotlight.svg", spotlight())
    write("experience.svg", experience())
    if data:
        write("languages.svg", languages(data))
        write("streak.svg", streak(data))
    if "--require-live" in sys.argv and not data:
        raise SystemExit("no live data")


if __name__ == "__main__":
    main()
