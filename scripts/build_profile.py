#!/usr/bin/env python3
"""Builds every SVG used by the profile README.

Static cards (hero, intro chat, tech stack, experience, projects, footer) are
drawn from the content in this file. Live cards (GitHub stats, languages,
streak, 3D contribution skyline) are drawn from the GitHub GraphQL API when
GITHUB_TOKEN is set (the daily GitHub Action does this).

Designed and developed by Mandeep Kunasani.
"""
import base64
import datetime as dt
import html
import json
import math
import os
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "generated")
LOGIN = os.environ.get("GH_LOGIN", "mandeepkunasani")

# ---------------------------------------------------------------- palette
BG0, BG1 = "#0a0f1f", "#121a35"
CARD = "#10172e"
LINE = "#202b4d"
TEXT = "#eef1fb"
MUTED = "#8b96b8"
ORANGE = "#ff8a3d"
AMBER = "#ffc24b"
GREEN = "#3ddc97"
BLUE = "#5b8cff"
PINK = "#ff6fae"
PURPLE = "#a78bfa"
SANS = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', 'SFMono-Regular', Consolas, 'Liberation Mono', monospace"

# ---------------------------------------------------------------- content
ROLES = [
    "AI / ML Engineer in the making",
    "Full-Stack Developer",
    "Bioinformatics & Legal Tech Builder",
    "Researcher: AI for data-center cooling",
]

EXPERIENCE = [
    ("Jun - Jul 2026", "Web Development Intern", "Yinolite Solution", "Built and maintained web pages", ORANGE),
    ("Jun - Jul 2026", "Full Stack Development Intern", "CodeAlpha (virtual)", "Full stack development program", AMBER),
    ("Feb - May 2026", "Data Science Intern", "iStudio", "COVID-19 data analysis and visualization", GREEN),
    ("Mar - Apr 2025", "Data Science Intern", "1Stop.ai (IIT program)", "Hate speech detection with ML and NLP", BLUE),
]

TECH = [
    ("LANGUAGES", ORANGE, ["Python", "Java", "C", "C++", "JavaScript", "SQL"]),
    ("WEB & BACKEND", AMBER, ["HTML", "CSS", "React", "FastAPI", "Streamlit", "PostgreSQL", "MySQL"]),
    ("ML & DATA", GREEN, ["Machine Learning", "NLP", "YOLO", "LSTM Forecasting", "Data Visualization"]),
    ("TOOLS", BLUE, ["Git", "GitHub", "PyCharm", "IntelliJ IDEA", "Render"]),
]

# slug, name, line 1, line 2, stack, accent
PROJECTS = [
    ("margadarsi-one", "Margadarsi One", "School ERP with role-based portals and", "live GPS bus tracking, built for a real school.",
     ["FastAPI", "React", "PostgreSQL", "Leaflet"], ORANGE),
    ("aquasmart", "AquaSmart", "AI + IoT aquaculture platform: water-quality", "alerts, aerator control and a farmer network.",
     ["React", "FastAPI", "ESP32", "ML"], GREEN),
    ("workspace-pro", "WorkSpace Pro", "Team workspace SaaS with projects, roles", "and subscription billing.",
     ["React", "Express", "Prisma", "Razorpay"], BLUE),
    ("foodde", "FoodDE", "Food label analyser that reads a label and", "explains ingredients and nutrition with AI.",
     ["React", "FastAPI", "Gemini"], AMBER),
    ("linknova", "LinkNova", "URL shortener and link analytics SaaS", "with click tracking dashboards.",
     ["React", "Express", "PostgreSQL", "Redis"], PINK),
    ("connectsphere", "ConnectSphere", "Real-time chat and calls platform", "with rooms, presence and media.",
     ["React", "Socket.IO", "PostgreSQL", "Redis"], PURPLE),
    ("eduinsight", "EduInsight AI", "Student performance prediction and at-risk", "classification, with clustering and HMMs.",
     ["React", "FastAPI", "scikit-learn"], GREEN),
    ("smartvision", "SmartVision+", "College attendance with real-time face", "recognition and three role portals.",
     ["Python", "YOLO", "Face Recognition"], ORANGE),
]


def tw(text, size=13.5, bold=True):
    """Rough text width for the sans stack, so chips fit their labels."""
    w = 0.0
    for ch in text:
        if ch.isupper() or ch in "MW@%&":
            w += 0.68
        elif ch in "il.,:;|!'I1 ":
            w += 0.30
        elif ch.isdigit():
            w += 0.58
        else:
            w += 0.55
    return w * size * (1.06 if bold else 1.0)


def esc(s):
    return html.escape(str(s), quote=True)


def photo_uri(size=None):
    path = os.path.join(ROOT, "assets", "photo.jpg")
    with open(path, "rb") as fh:
        raw = fh.read()
    return "data:image/jpeg;base64," + base64.b64encode(raw).decode()


def write(name, svg):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
        fh.write(svg)
    print("wrote", name, len(svg), "bytes")


def frame(w, h, body, defs="", style=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG0}"/><stop offset="1" stop-color="{BG1}"/></linearGradient>
<pattern id="grid" width="26" height="26" patternUnits="userSpaceOnUse"><path d="M26 0H0V26" fill="none" stroke="#ffffff" stroke-opacity="0.035"/></pattern>
{defs}
</defs>
<style>
text{{font-family:{SANS};}} .mono{{font-family:{MONO};}}
{style}
</style>
<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="18" fill="url(#bg)" stroke="{LINE}"/>
<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="18" fill="url(#grid)"/>
{body}
</svg>
"""


def window_bar(w, label, right=""):
    r = f'<text x="{w-24}" y="30" text-anchor="end" class="mono" font-size="12" fill="{MUTED}">{esc(right)}</text>' if right else ""
    return f"""<circle cx="26" cy="26" r="5.5" fill="#ff5f57"/><circle cx="44" cy="26" r="5.5" fill="#febc2e"/><circle cx="62" cy="26" r="5.5" fill="#28c840"/>
<text x="82" y="30" class="mono" font-size="12" fill="{MUTED}">{esc(label)}</text>{r}
<line x1="18" y1="46" x2="{w-18}" y2="46" stroke="{LINE}"/>"""


# ---------------------------------------------------------------- hero
def hero(stats):
    w, h = 1000, 400
    cx, cy, r = 205, 222, 112
    defs = f"""<radialGradient id="glow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{ORANGE}" stop-opacity="0.35"/><stop offset="1" stop-color="{ORANGE}" stop-opacity="0"/></radialGradient>
<linearGradient id="ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{ORANGE}"/><stop offset="0.55" stop-color="{AMBER}"/><stop offset="1" stop-color="{GREEN}"/></linearGradient>
<linearGradient id="name" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#ffd2ad"/></linearGradient>
<clipPath id="pc"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>"""
    style = f"""
.spin{{transform-origin:{cx}px {cy}px;animation:spin 22s linear infinite}}
.spinr{{transform-origin:{cx}px {cy}px;animation:spin 14s linear infinite reverse}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
.bob{{animation:bob 4s ease-in-out infinite}} .bob2{{animation:bob 5s ease-in-out infinite .8s}} .bob3{{animation:bob 4.5s ease-in-out infinite 1.6s}}
@keyframes bob{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-8px)}}}}
.in{{opacity:0;animation:in .8s ease forwards}} .d1{{animation-delay:.15s}} .d2{{animation-delay:.35s}} .d3{{animation-delay:.55s}} .d4{{animation-delay:.75s}} .d5{{animation-delay:.95s}}
@keyframes in{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
.pulse{{animation:pulse 2s ease-in-out infinite}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
"""
    body = [window_bar(w, "mandeepkunasani / README.md", "github.com/mandeepkunasani")]
    body.append(f'<circle cx="{cx}" cy="{cy}" r="190" fill="url(#glow)"/>')
    body.append(f'<circle cx="{cx}" cy="{cy}" r="{r+2}" fill="#0d1430" stroke="{LINE}"/>')
    body.append(f'<image href="{photo_uri()}" x="{cx-r}" y="{cy-r}" width="{2*r}" height="{2*r}" clip-path="url(#pc)" preserveAspectRatio="xMidYMid slice"/>')
    body.append(f'<g class="spin"><circle cx="{cx}" cy="{cy}" r="{r+13}" fill="none" stroke="url(#ring)" stroke-width="3" stroke-dasharray="7 11" stroke-linecap="round"/></g>')
    dots = "".join(
        f'<circle cx="{cx + (r+28)*math.cos(math.radians(a)):.1f}" cy="{cy + (r+28)*math.sin(math.radians(a)):.1f}" r="{s}" fill="{c}"/>'
        for a, s, c in [(20, 5, ORANGE), (140, 4, AMBER), (255, 4.5, GREEN), (320, 3, BLUE)])
    body.append(f'<g class="spinr"><circle cx="{cx}" cy="{cy}" r="{r+28}" fill="none" stroke="#ffffff" stroke-opacity=".07"/>{dots}</g>')
    chips = [("&lt;/&gt;", 70, 120, ORANGE, "bob"), ("AI", 318, 150, GREEN, "bob2"), ("{ }", 300, 330, AMBER, "bob3")]
    for t, x, y, c, k in chips:
        body.append(f'<g class="{k}"><rect x="{x-22}" y="{y-16}" width="44" height="30" rx="9" fill="{CARD}" stroke="{c}" stroke-opacity=".7"/>'
                    f'<text x="{x}" y="{y+4}" text-anchor="middle" class="mono" font-size="13" font-weight="700" fill="{c}">{t}</text></g>')

    x0 = 400
    body.append(f'<g class="in d1"><text x="{x0}" y="108" class="mono" font-size="13" letter-spacing="2" fill="{ORANGE}">// HELLO WORLD, I\'M</text></g>')
    body.append(f'<g class="in d2"><text x="{x0-3}" y="162" font-size="52" font-weight="800" fill="url(#name)" letter-spacing="-1">Mandeep Kunasani</text></g>')

    # typing roles (SMIL so it loops everywhere GitHub renders SVG)
    period, n = 3.6, len(ROLES)
    total = period * n
    cw = 11.4  # mono 19px char width
    ty = 202
    typing = []
    for i, role in enumerate(ROLES):
        width = len(role) * cw + 2
        a = i * period / total
        keys = [0, a, a + 1.3 / total, a + 2.9 / total, a + 3.35 / total, 1]
        vals = [0, 0, width, width, 0, 0]
        k2, v2 = [], []
        for k, v in zip(keys, vals):
            if k2 and abs(k - k2[-1]) < 1e-9:
                k2[-1], v2[-1] = k, v
                continue
            k2.append(k); v2.append(v)
        kt = ";".join(f"{k:.4f}" for k in k2)
        vv = ";".join(f"{v:.1f}" for v in v2)
        xv = ";".join(f"{x0 + v + 3:.1f}" for v in v2)
        op_vals = ";".join("1" if (a <= k < a + 3.4 / total) else "0" for k in k2)
        typing.append(f"""<clipPath id="tc{i}"><rect x="{x0}" y="{ty-22}" width="0" height="30"><animate attributeName="width" values="{vv}" keyTimes="{kt}" dur="{total}s" repeatCount="indefinite"/></rect></clipPath>
<text x="{x0}" y="{ty}" class="mono" font-size="19" fill="{AMBER}" clip-path="url(#tc{i})">{esc(role)}</text>
<rect x="{x0}" y="{ty-18}" width="10" height="22" fill="{ORANGE}" opacity="0"><animate attributeName="x" values="{xv}" keyTimes="{kt}" dur="{total}s" repeatCount="indefinite"/><animate attributeName="opacity" values="{op_vals}" keyTimes="{kt}" calcMode="discrete" dur="{total}s" repeatCount="indefinite"/></rect>""")
    body.append('<g class="in d3">' + "".join(typing) + "</g>")

    facts = [
        (ORANGE, "B.Tech CSE at SRM Institute of Science and Technology, Chennai (2028)"),
        (GREEN, "Abstract accepted at ITherm 2027: AI-driven liquid cooling for data centers"),
        (BLUE, "Working across AI/ML, bioinformatics, legal tech and web development"),
    ]
    fy = 240
    for i, (c, t) in enumerate(facts):
        body.append(f'<g class="in d4"><rect x="{x0}" y="{fy + i*26 - 10}" width="10" height="10" rx="3" fill="{c}"/>'
                    f'<text x="{x0+20}" y="{fy + i*26}" font-size="14.5" fill="{TEXT}" fill-opacity=".86">{esc(t)}</text></g>')

    tiles = [("8.7", "CGPA / 10"), ("4", "INTERNSHIPS"), (str(stats.get("live", 14)), "LIVE APPS"),
             (str(stats.get("repos", "40+")), "PUBLIC REPOS")]
    tx = x0
    for i, (v, l) in enumerate(tiles):
        bx = tx + i * 140
        body.append(f'<g class="in d5"><rect x="{bx}" y="328" width="128" height="50" rx="12" fill="{CARD}" stroke="{LINE}"/>'
                    f'<text x="{bx+14}" y="353" font-size="22" font-weight="800" fill="{AMBER}">{esc(v)}</text>'
                    f'<text x="{bx+14}" y="369" class="mono" font-size="9.5" letter-spacing="1" fill="{MUTED}">{esc(l)}</text></g>')
    body.append(f'<circle cx="{w-34}" cy="356" r="5" fill="{GREEN}" class="pulse"/>')
    return frame(w, h, "\n".join(body), defs, style)


# ---------------------------------------------------------------- chat intro
def wrap(text, maxch):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        if len(cur) + len(wd) + (1 if cur else 0) > maxch:
            lines.append(cur); cur = wd
        else:
            cur = (cur + " " + wd).strip()
    if cur:
        lines.append(cur)
    return lines


def intro():
    w = 1000
    msgs = [
        ("you", "Hey Mandeep! Quick intro?"),
        ("me", "Hi! I'm a B.Tech CSE student at SRM IST, Chennai, graduating in 2028."),
        ("me", "I build AI/ML systems and full-stack apps, and I enjoy bioinformatics and legal tech problems too."),
        ("you", "What are you working on right now?"),
        ("me", "Research on workload-aware predictive liquid cooling for AI data centers (ITherm 2027, abstract accepted), and live apps like a school ERP with GPS bus tracking."),
        ("you", "How can I reach you?"),
        ("me", "Email or LinkedIn, links are right below. I usually reply faster than my CI pipeline."),
    ]
    y = 78
    parts, t = [], 0.5
    fs, lh, cw = 15, 21, 7.7
    for who, text in msgs:
        lines = wrap(text, 62)
        bw = max(len(l) for l in lines) * cw + 34
        bh = len(lines) * lh + 18
        if who == "me":
            # typing dots first
            parts.append(f'<g class="ty" style="animation-delay:{t:.2f}s"><rect x="40" y="{y}" width="64" height="34" rx="17" fill="#18213f"/>'
                         + "".join(f'<circle cx="{58+i*14}" cy="{y+17}" r="4" fill="{MUTED}" class="dot" style="animation-delay:{i*0.15:.2f}s"/>' for i in range(3))
                         + "</g>")
            t += 0.75
            x = 40
            fill, tc = "#18213f", TEXT
        else:
            x = w - 40 - bw
            fill, tc = "url(#ob)", "#1a0f05"
        tx = x + 17
        fw = ' font-weight="600"' if who == "you" else ""
        txt = "".join(f'<text x="{tx}" y="{y + 26 + i*lh}" font-size="{fs}" fill="{tc}"{fw}>{esc(l)}</text>' for i, l in enumerate(lines))
        tail = (f'<path d="M{x+2} {y+bh-14} q-10 14 -14 14 q14 0 22 -6z" fill="{fill}"/>' if who == "me"
                else f'<path d="M{x+bw-2} {y+bh-14} q10 14 14 14 q-14 0 -22 -6z" fill="{ORANGE}"/>')
        parts.append(f'<g class="b" style="animation-delay:{t:.2f}s">{tail}<rect x="{x}" y="{y}" width="{bw:.0f}" height="{bh}" rx="16" fill="{fill}"/>{txt}</g>')
        t += 0.85
        y += bh + 14
    h = y + 22
    head = f"""<circle cx="36" cy="27" r="13" fill="#0d1430"/><clipPath id="av"><circle cx="36" cy="27" r="12"/></clipPath>
<image href="{photo_uri()}" x="24" y="15" width="24" height="24" clip-path="url(#av)"/>
<text x="58" y="25" font-size="14" font-weight="700" fill="{TEXT}">Mandeep Kunasani</text>
<circle cx="63" cy="36" r="3.5" fill="{GREEN}" class="pulse"/><text x="72" y="40" class="mono" font-size="11" fill="{GREEN}">online · usually replies in a commit</text>
<text x="{w-24}" y="31" text-anchor="end" class="mono" font-size="12" letter-spacing="2" fill="{MUTED}">ABOUT ME</text>
<line x1="18" y1="52" x2="{w-18}" y2="52" stroke="{LINE}"/>"""
    defs = f'<linearGradient id="ob" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{AMBER}"/><stop offset="1" stop-color="{ORANGE}"/></linearGradient>'
    style = """.b{opacity:0;animation:pop .5s cubic-bezier(.2,.9,.3,1.25) forwards}
@keyframes pop{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
.ty{opacity:0;animation:ty .75s ease both}
@keyframes ty{0%{opacity:0}15%{opacity:1}85%{opacity:1}100%{opacity:0}}
.dot{animation:dot .6s ease-in-out infinite alternate}
@keyframes dot{to{opacity:.25}}
.pulse{animation:pulse 2s ease-in-out infinite}@keyframes pulse{50%{opacity:.3}}"""
    return frame(w, h, head + "\n" + "\n".join(parts), defs, style)


# ---------------------------------------------------------------- tech stack
def tech():
    w = 1000
    parts = [f'<text x="32" y="44" class="mono" font-size="12" letter-spacing="2" fill="{ORANGE}">LANGUAGES &amp; TOOLS</text>',
             f'<text x="32" y="76" font-size="26" font-weight="800" fill="{TEXT}">Tech Stack</text>']
    y, k = 112, 0
    for label, color, items in TECH:
        parts.append(f'<text x="32" y="{y+20}" class="mono" font-size="11" letter-spacing="1.5" fill="{MUTED}">{esc(label)}</text>')
        x = 190
        for it in items:
            cw = tw(it, 13.5) + 34
            parts.append(f'<g class="c" style="animation-delay:{0.08*k:.2f}s">'
                         f'<rect x="{x}" y="{y+5}" width="{cw:.0f}" height="30" rx="9" fill="{color}" fill-opacity=".28"/>'
                         f'<rect x="{x}" y="{y}" width="{cw:.0f}" height="30" rx="9" fill="{CARD}" stroke="{color}" stroke-opacity=".55"/>'
                         f'<circle cx="{x+13}" cy="{y+15}" r="3.5" fill="{color}"/>'
                         f'<text x="{x+23}" y="{y+20}" font-size="13.5" font-weight="600" fill="{TEXT}">{esc(it)}</text></g>')
            x += cw + 10
            k += 1
        y += 50
    style = """.c{opacity:0;animation:up .5s ease forwards}
@keyframes up{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}"""
    return frame(w, y + 14, "\n".join(parts), "", style)


# ---------------------------------------------------------------- experience timeline
def experience():
    w = 1000
    parts = [f'<text x="32" y="44" class="mono" font-size="12" letter-spacing="2" fill="{ORANGE}">WHERE I\'VE WORKED</text>',
             f'<text x="32" y="76" font-size="26" font-weight="800" fill="{TEXT}">Experience &amp; Research</text>']
    items = list(EXPERIENCE) + [("2027", "Research Author", "ITherm 2027 (abstract ITherm27-323)", "Workload-aware predictive control of liquid cooling", PINK)]
    items = [items[-1]] + items[:-1]
    top, step = 118, 62
    h = top + step * len(items) + 6
    parts.append(f'<line x1="200" y1="{top-6}" x2="200" y2="{top + step*(len(items)-1) + 8}" stroke="{LINE}" stroke-width="2"/>')
    parts.append(f'<line x1="200" y1="{top-6}" x2="200" y2="{top + step*(len(items)-1) + 8}" stroke="url(#tl)" stroke-width="2" class="draw"/>')
    for i, (when, role, org, note, c) in enumerate(items):
        y = top + i * step
        parts.append(f'<g class="e" style="animation-delay:{0.25 + i*0.22:.2f}s">'
                     f'<text x="176" y="{y+6}" text-anchor="end" class="mono" font-size="12" fill="{MUTED}">{esc(when)}</text>'
                     f'<circle cx="200" cy="{y+2}" r="9" fill="{BG0}" stroke="{c}" stroke-width="2.5"/><circle cx="200" cy="{y+2}" r="3.5" fill="{c}"/>'
                     f'<text x="226" y="{y+2}" font-size="16.5" font-weight="700" fill="{TEXT}">{esc(role)}'
                     f'<tspan fill="{c}" font-weight="600">  ·  {esc(org)}</tspan></text>'
                     f'<text x="226" y="{y+24}" font-size="13.5" fill="{MUTED}">{esc(note)}</text></g>')
    defs = f'<linearGradient id="tl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PINK}"/><stop offset=".5" stop-color="{ORANGE}"/><stop offset="1" stop-color="{BLUE}"/></linearGradient>'
    style = """.e{opacity:0;animation:up .6s ease forwards}
@keyframes up{from{opacity:0;transform:translateX(-10px)}to{opacity:1;transform:none}}
.draw{stroke-dasharray:400;stroke-dashoffset:400;animation:dr 1.6s ease forwards .2s}
@keyframes dr{to{stroke-dashoffset:0}}"""
    return frame(w, h, "\n".join(parts), defs, style)


# ---------------------------------------------------------------- project card
def project_card(i, slug, name, l1, l2, stack, color):
    w, h = 490, 178
    parts = [f'<rect x="18" y="0.5" width="{w-36}" height="3" rx="1.5" fill="{color}"/>',
             f'<text x="26" y="44" class="mono" font-size="13" font-weight="700" fill="{color}">{i:02d}</text>',
             f'<text x="56" y="45" font-size="21" font-weight="800" fill="{TEXT}">{esc(name)}</text>',
             f'<rect x="{w-90}" y="25" width="66" height="24" rx="12" fill="{GREEN}" fill-opacity=".12" stroke="{GREEN}" stroke-opacity=".5"/>',
             f'<circle cx="{w-75}" cy="37" r="4" fill="{GREEN}" class="pulse"/>',
             f'<text x="{w-65}" y="41.5" class="mono" font-size="11" font-weight="700" fill="{GREEN}">LIVE</text>',
             f'<text x="26" y="80" font-size="14" fill="{TEXT}" fill-opacity=".82">{esc(l1)}</text>',
             f'<text x="26" y="101" font-size="14" fill="{TEXT}" fill-opacity=".82">{esc(l2)}</text>']
    x = 26
    for s in stack:
        cw = len(s) * 7.1 + 22
        parts.append(f'<rect x="{x}" y="128" width="{cw:.0f}" height="26" rx="8" fill="{color}" fill-opacity=".12" stroke="{color}" stroke-opacity=".4"/>'
                     f'<text x="{x + cw/2:.1f}" y="145.5" text-anchor="middle" class="mono" font-size="11.5" fill="{color}">{esc(s)}</text>')
        x += cw + 8
    parts.append(f'<text x="{w-24}" y="146" text-anchor="end" font-size="18" fill="{MUTED}">&#8599;</text>')
    style = ".pulse{animation:pulse 1.8s ease-in-out infinite}@keyframes pulse{50%{opacity:.25}}"
    return frame(w, h, "\n".join(parts), "", style)


# ---------------------------------------------------------------- footer
def footer():
    w, h = 1000, 150
    waves = []
    for c, op, dur, y, amp in [(BLUE, .22, 17, 84, 10), (ORANGE, .35, 12, 98, 12), (ORANGE, .92, 9, 112, 9)]:
        d = f"M0 {y} " + " ".join(f"Q {x+62} {y-amp if (x//125)%2==0 else y+amp} {x+125} {y}" for x in range(0, 2000, 125)) + f" V {h} H 0 Z"
        waves.append(f'<path d="{d}" fill="{c}" fill-opacity="{op}"><animateTransform attributeName="transform" type="translate" values="0 0;-500 0;0 0" dur="{dur}s" repeatCount="indefinite"/></path>')
    body = (f'<clipPath id="fc"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="17"/></clipPath><g clip-path="url(#fc)">' + "".join(waves) + "</g>"
            f'<text x="{w/2}" y="50" text-anchor="middle" font-size="20" font-weight="800" fill="{TEXT}">Thanks for stopping by. Let\'s build something together.</text>'
            f'<text x="{w/2}" y="138" text-anchor="middle" class="mono" font-size="12" font-weight="700" fill="#1a0f05">Designed &amp; developed by Mandeep Kunasani</text>')
    return frame(w, h, body)


# ---------------------------------------------------------------- live data
QUERY = """query($login:String!){user(login:$login){
 followers{totalCount}
 pullRequests{totalCount} issues{totalCount}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC,orderBy:{field:PUSHED_AT,direction:DESC}){
  totalCount nodes{name stargazerCount forkCount
   languages(first:8,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}
 contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions
  contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
}}"""


def fetch():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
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
    repos = [n for n in u["repositories"]["nodes"] if n["name"].lower() != LOGIN.lower()]
    langs = {}
    for n in repos:
        for e in n["languages"]["edges"]:
            nm = e["node"]["name"]
            langs.setdefault(nm, [0, e["node"]["color"] or "#888888"])
            langs[nm][0] += e["size"]
    days = [d for wk in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in wk["contributionDays"]]
    cc = u["contributionsCollection"]
    return {
        "repos": u["repositories"]["totalCount"] - (1 if any(n["name"].lower() == LOGIN.lower() for n in u["repositories"]["nodes"]) else 0),
        "stars": sum(n["stargazerCount"] for n in repos),
        "followers": u["followers"]["totalCount"],
        "commits": cc["totalCommitContributions"],
        "prs": u["pullRequests"]["totalCount"],
        "issues": u["issues"]["totalCount"],
        "total": cc["contributionCalendar"]["totalContributions"],
        "langs": langs,
        "days": days,
        "updated": dt.datetime.utcnow().strftime("%d %b %Y"),
    }


def streaks(days):
    counts = [(d["date"], d["contributionCount"]) for d in days]
    longest = cur = 0
    lstart = lend = cstart = None
    run_start = None
    for date, c in counts:
        if c > 0:
            if cur == 0:
                run_start = date
            cur += 1
            if cur > longest:
                longest, lstart, lend = cur, run_start, date
        else:
            cur = 0
    # current streak: allow today to be empty
    current, i = 0, len(counts) - 1
    if i >= 0 and counts[i][1] == 0:
        i -= 1
    cend = counts[i][0] if i >= 0 else None
    while i >= 0 and counts[i][1] > 0:
        current += 1
        cstart = counts[i][0]
        i -= 1
    return current, cstart, cend, longest, lstart, lend


def fmt(d):
    if not d:
        return "-"
    return dt.date.fromisoformat(d).strftime("%d %b %Y")


def stats3d(s):
    w, h = 490, 320
    items = [("Commits", s["commits"], AMBER), ("Contribs", s["total"], ORANGE), ("Repos", s["repos"], GREEN),
             ("PRs", s["prs"], PINK), ("Issues", s["issues"], PURPLE), ("Stars", s["stars"], BLUE)]
    mx = max(1, max(v for _, v, _ in items))
    parts = [f'<text x="26" y="40" class="mono" font-size="11" letter-spacing="2" fill="{ORANGE}">GITHUB STATS</text>',
             f'<text x="26" y="66" font-size="20" font-weight="800" fill="{TEXT}">Mandeep\'s GitHub Stats</text>',
             f'<path d="M40 268 L440 268 L470 252 L70 252 Z" fill="#ffffff" fill-opacity=".04" stroke="{LINE}"/>']
    base, bw, dx, dy = 262, 40, 16, 9
    for i, (lab, v, c) in enumerate(items):
        x = 58 + i * 66
        hgt = 8 + 150 * math.sqrt(v / mx)
        top = base - hgt
        g = (f'<polygon points="{x+bw},{base} {x+bw+dx},{base-dy} {x+bw+dx},{top-dy} {x+bw},{top}" fill="{c}" fill-opacity=".55"/>'
             f'<rect x="{x}" y="{top:.1f}" width="{bw}" height="{hgt:.1f}" fill="{c}"/>'
             f'<polygon points="{x},{top:.1f} {x+dx},{top-dy:.1f} {x+bw+dx},{top-dy:.1f} {x+bw},{top:.1f}" fill="{c}"/>'
             f'<polygon points="{x},{top:.1f} {x+dx},{top-dy:.1f} {x+bw+dx},{top-dy:.1f} {x+bw},{top:.1f}" fill="#ffffff" fill-opacity=".38"/>'
             f'<rect x="{x}" y="{top:.1f}" width="{bw}" height="{hgt:.1f}" fill="url(#shine)"/>')
        parts.append(f'<g class="bar" style="animation-delay:{0.12*i:.2f}s">{g}</g>')
        parts.append(f'<text x="{x+bw/2+dx/2}" y="{top-dy-8:.1f}" text-anchor="middle" font-size="14" font-weight="800" fill="{TEXT}" class="fade" style="animation-delay:{0.6+0.12*i:.2f}s">{v}</text>')
        parts.append(f'<text x="{x+bw/2}" y="290" text-anchor="middle" class="mono" font-size="11" fill="{MUTED}">{lab}</text>')
    parts.append(f'<text x="{w-22}" y="40" text-anchor="end" class="mono" font-size="10" fill="{MUTED}">last 12 months · {esc(s["updated"])}</text>')
    defs = '<linearGradient id="shine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".18"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".15"/></linearGradient>'
    style = """.bar{transform-box:fill-box;transform-origin:50% 100%;transform:scaleY(0);animation:grow 1s cubic-bezier(.2,.8,.2,1) forwards}
@keyframes grow{to{transform:scaleY(1)}}
.fade{opacity:0;animation:f .5s ease forwards}@keyframes f{to{opacity:1}}"""
    return frame(w, h, "\n".join(parts), defs, style)


def languages(s):
    w, h = 490, 320
    langs = sorted(s["langs"].items(), key=lambda kv: -kv[1][0])
    total = sum(v[0] for _, v in langs) or 1
    top = langs[:7]
    other = total - sum(v[0] for _, v in top)
    rows = [(n, v[0] / total, v[1]) for n, v in top]
    if other > 0:
        rows.append(("Other", other / total, "#6b7280"))
    cx, cy, r = 140, 190, 78
    circ = 2 * math.pi * r
    parts = [f'<text x="26" y="40" class="mono" font-size="11" letter-spacing="2" fill="{ORANGE}">MOST USED LANGUAGES</text>',
             f'<text x="26" y="66" font-size="20" font-weight="800" fill="{TEXT}">Languages</text>']
    ring = []
    # depth layers
    for layer in range(10, 0, -1):
        off = 0
        for name, p, c in rows:
            ln = p * circ
            ring.append(f'<circle cx="0" cy="{layer*1.9:.1f}" r="{r}" fill="none" stroke="{c}" stroke-opacity=".9" stroke-width="30" '
                        f'stroke-dasharray="{ln:.2f} {circ:.2f}" stroke-dashoffset="{-off:.2f}" transform="rotate(-90 0 {layer*1.9:.1f})" filter="url(#dk)"/>')
            off += ln
    off = 0
    for i, (name, p, c) in enumerate(rows):
        ln = p * circ
        ring.append(f'<circle cx="0" cy="0" r="{r}" fill="none" stroke="{c}" stroke-width="30" stroke-dasharray="{ln:.2f} {circ:.2f}" '
                    f'stroke-dashoffset="{-off:.2f}" transform="rotate(-90)"/>')
        off += ln
    parts.append(f'<g transform="translate({cx} {cy}) scale(1 .62)"><g class="spin">{"".join(ring)}</g></g>')
    parts.append(f'<text x="{cx}" y="{cy+2}" text-anchor="middle" font-size="22" font-weight="800" fill="{TEXT}">{len(langs)}</text>'
                 f'<text x="{cx}" y="{cy+18}" text-anchor="middle" class="mono" font-size="10" fill="{MUTED}">languages</text>')
    for i, (name, p, c) in enumerate(rows):
        y = 104 + i * 25
        parts.append(f'<g class="lg" style="animation-delay:{0.1*i:.2f}s"><rect x="268" y="{y-10}" width="12" height="12" rx="3" fill="{c}"/>'
                     f'<text x="290" y="{y}" font-size="13.5" fill="{TEXT}">{esc(name)}</text>'
                     f'<text x="{w-26}" y="{y}" text-anchor="end" class="mono" font-size="12" fill="{MUTED}">{p*100:.1f}%</text></g>')
    defs = '<filter id="dk"><feColorMatrix type="matrix" values=".55 0 0 0 0  0 .55 0 0 0  0 0 .55 0 0  0 0 0 1 0"/></filter>'
    style = """.spin{opacity:0;animation:pop 1s ease forwards}
@keyframes pop{from{opacity:0;transform:scale(.6)}to{opacity:1;transform:none}}
.lg{opacity:0;animation:up .5s ease forwards}@keyframes up{from{opacity:0;transform:translateX(8px)}to{opacity:1;transform:none}}"""
    return frame(w, h, "\n".join(parts), defs, style)


def streak(s):
    w, h = 1000, 190
    cur, cs, ce, lon, ls, le = streaks(s["days"])
    first = s["days"][0]["date"] if s["days"] else None
    cols = [(f"{s['total']}", "Total Contributions", f"{fmt(first)} - Present", AMBER),
            (f"{cur}", "Current Streak", f"{fmt(cs)} - {fmt(ce)}" if cur else "Start a new one today", ORANGE),
            (f"{lon}", "Longest Streak", f"{fmt(ls)} - {fmt(le)}" if lon else "-", GREEN)]
    parts = []
    for i, (v, lab, sub, c) in enumerate(cols):
        x = 166 + i * 334
        if i == 1:
            parts.append(f'<circle cx="{x}" cy="88" r="44" fill="none" stroke="{LINE}" stroke-width="6"/>'
                         f'<circle cx="{x}" cy="88" r="44" fill="none" stroke="{ORANGE}" stroke-width="6" stroke-linecap="round" class="ring" transform="rotate(-90 {x} 88)"/>'
                         f'<path class="flame" d="M{x} 30 c8 8 12 14 6 22 c-4 -4 -9 -4 -12 0 c-6 -8 -2 -15 6 -22z" fill="{AMBER}" stroke="{ORANGE}" stroke-width="2"/>'
                         f'<text x="{x}" y="98" text-anchor="middle" font-size="30" font-weight="800" fill="{TEXT}">{v}</text>'
                         f'<text x="{x}" y="156" text-anchor="middle" font-size="15" font-weight="700" fill="{ORANGE}">{lab}</text>'
                         f'<text x="{x}" y="176" text-anchor="middle" class="mono" font-size="11" fill="{MUTED}">{esc(sub)}</text>')
        else:
            parts.append(f'<text x="{x}" y="96" text-anchor="middle" font-size="34" font-weight="800" fill="{c}">{v}</text>'
                         f'<text x="{x}" y="140" text-anchor="middle" font-size="15" font-weight="700" fill="{TEXT}">{lab}</text>'
                         f'<text x="{x}" y="162" text-anchor="middle" class="mono" font-size="11" fill="{MUTED}">{esc(sub)}</text>')
    parts.append(f'<line x1="333" y1="36" x2="333" y2="160" stroke="{LINE}"/><line x1="667" y1="36" x2="667" y2="160" stroke="{LINE}"/>')
    style = f""".ring{{stroke-dasharray:277;stroke-dashoffset:277;animation:r 1.4s ease forwards .3s}}@keyframes r{{to{{stroke-dashoffset:{277 - 277*min(1, cur/ max(1, lon)):.0f}}}}}
.flame{{transform-box:fill-box;transform-origin:50% 100%;animation:fl 1.2s ease-in-out infinite alternate}}
@keyframes fl{{from{{transform:scale(1,1)}}to{{transform:scale(.9,1.12)}}}}"""
    return frame(w, h, "\n".join(parts), "", style)


def skyline(s):
    days = s["days"]
    w, h = 1000, 330
    s_ = 15.5
    ox, oy = 52, 238
    mx = max([d["contributionCount"] for d in days] + [1])

    def colr(c):
        if c == 0:
            return "#1c2547"
        q = c / mx
        return "#2f7d5b" if q < .25 else GREEN if q < .5 else AMBER if q < .75 else ORANGE

    weeks = [days[i:i + 7] for i in range(0, len(days), 7)]
    # pad first week so weekday lines up
    if days:
        first_wd = (dt.date.fromisoformat(days[0]["date"]).weekday() + 1) % 7  # Sunday=0
    else:
        first_wd = 0
    cells = []
    for idx, d in enumerate(days):
        pos = idx + first_wd
        cells.append((pos // 7, pos % 7, d))
    by_week = {}
    for wk, wd, d in cells:
        by_week.setdefault(wk, []).append((wd, d))
    parts = [f'<text x="30" y="44" class="mono" font-size="11" letter-spacing="2" fill="{ORANGE}">CONTRIBUTION SKYLINE</text>',
             f'<text x="30" y="72" font-size="21" font-weight="800" fill="{TEXT}">{s["total"]} contributions in the last year</text>']
    bwid, depth_x, depth_y = s_ * .78, s_ * .55, s_ * .5
    months_done = set()
    for wk in sorted(by_week):
        col = []
        for wd, d in sorted(by_week[wk], key=lambda t: t[0]):
            c = d["contributionCount"]
            x = ox + wk * s_ + (6 - wd) * depth_x
            y = oy - 30 + wd * depth_y
            hh = 2 if c == 0 else 5 + 70 * (c / mx) ** .6
            fc = colr(c)
            top = y - hh
            poly_top = f'{x:.1f},{top:.1f} {x+bwid:.1f},{top:.1f} {x+bwid-depth_x:.1f},{top+depth_y:.1f} {x-depth_x:.1f},{top+depth_y:.1f}'
            if c == 0:
                col.append(f'<polygon points="{poly_top}" fill="{fc}"/>')
            else:
                col.append(f'<polygon points="{x-depth_x:.1f},{top+depth_y:.1f} {x+bwid-depth_x:.1f},{top+depth_y:.1f} {x+bwid-depth_x:.1f},{y+depth_y:.1f} {x-depth_x:.1f},{y+depth_y:.1f}" fill="{fc}" filter="url(#dk)"/>'
                           f'<polygon points="{x+bwid:.1f},{top:.1f} {x+bwid-depth_x:.1f},{top+depth_y:.1f} {x+bwid-depth_x:.1f},{y+depth_y:.1f} {x+bwid:.1f},{y:.1f}" fill="{fc}" filter="url(#dk2)"/>'
                           f'<polygon points="{poly_top}" fill="{fc}"/>')
            day = dt.date.fromisoformat(d["date"])
            if wd == 0 and day.day <= 7 and (day.year, day.month) not in months_done:
                months_done.add((day.year, day.month))
                parts.append(f'<text x="{x - 6*depth_x + 8:.1f}" y="{oy + 6*depth_y - 2:.1f}" class="mono" font-size="10" fill="{MUTED}">{day.strftime("%b")}</text>')
        # rows back-to-front: weekday 0 is back row (drawn first)
        parts.append(f'<g class="wk" style="animation-delay:{wk*0.018:.3f}s">{"".join(col)}</g>')
    lx = w - 200
    parts.append(f'<text x="{lx}" y="300" class="mono" font-size="10" fill="{MUTED}">less</text>')
    for i, c in enumerate(["#1c2547", "#2f7d5b", GREEN, AMBER, ORANGE]):
        parts.append(f'<rect x="{lx+34+i*16}" y="291" width="12" height="12" rx="2" fill="{c}"/>')
    parts.append(f'<text x="{lx+120}" y="300" class="mono" font-size="10" fill="{MUTED}">more</text>')
    parts.append(f'<rect x="-120" y="80" width="90" height="190" fill="url(#scan)" class="scan"/>')
    parts.append(f'<text x="30" y="300" class="mono" font-size="10" fill="{MUTED}">updated {esc(s["updated"])} · refreshed daily by GitHub Actions</text>')
    defs = ('<filter id="dk"><feColorMatrix type="matrix" values=".62 0 0 0 0  0 .62 0 0 0  0 0 .62 0 0  0 0 0 1 0"/></filter>'
            '<filter id="dk2"><feColorMatrix type="matrix" values=".42 0 0 0 0  0 .42 0 0 0  0 0 .42 0 0  0 0 0 1 0"/></filter>'
            '<linearGradient id="scan" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    style = """.wk{transform-box:fill-box;transform-origin:50% 100%;transform:scaleY(0);animation:g .7s cubic-bezier(.2,.8,.2,1) forwards}
@keyframes g{to{transform:scaleY(1)}}
.scan{animation:sc 6s linear infinite 1.5s}@keyframes sc{from{transform:translateX(0)}to{transform:translateX(1150px)}}"""
    return frame(w, h, "\n".join(parts), defs, style)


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

    write("hero.svg", hero({"repos": data["repos"] if data else "40+", "live": 14}))
    write("intro.svg", intro())
    write("tech.svg", tech())
    write("experience.svg", experience())
    for i, p in enumerate(PROJECTS, 1):
        write(f"project-{p[0]}.svg", project_card(i, *p))
    write("footer.svg", footer())
    if data:
        write("stats.svg", stats3d(data))
        write("languages.svg", languages(data))
        write("streak.svg", streak(data))
        write("skyline.svg", skyline(data))
    if "--require-live" in sys.argv and not data:
        raise SystemExit("no live data")


if __name__ == "__main__":
    main()
