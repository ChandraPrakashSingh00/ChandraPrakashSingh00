#!/usr/bin/env python3
"""
Builds every animated SVG used by README.md, in a dark and a light version.

Change the text in PROFILE / PROJECTS or the colours in THEMES (built from the
LIME / WHITE / BLACK / GRAY brand palette), then run:

    python tools/build_assets.py

It also restyles dark_mode.svg / light_mode.svg (the live stats card that
today.py updates) without touching the numbers today.py writes into it, and
rewrites the project grid in README.md between <!-- projects:start --> and
<!-- projects:end --> so the links always match PROJECTS.
"""
import math
import pathlib
import random
import re
import sys
from xml.sax.saxutils import escape

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from logo import LOGO_H, LOGO_INK, LOGO_LIME, LOGO_W  # noqa: E402  the "< cps coder />" artwork

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets'

# --------------------------------------------------------------------------- #
#  Content
# --------------------------------------------------------------------------- #
PROFILE = dict(
    name='Chandra Prakash Singh',
    prompt='chandra@singh',
    github='chandraprakashsingh00',
    linkedin='chandraprakashsingh00',   # linkedin.com/in/<this>
    instagram='chandraprakashsingh00',  # instagram.com/<this>
    website='chandradev.in',            # shown text; link is https://www.chandradev.in
    role='Full Stack Developer',
    typing=['MERN apps', 'REST APIs', 'clean interfaces', 'things that ship'],
    chips=['React', 'Node.js', 'Express', 'MongoDB', 'REST APIs'],
)

# pills shown under the skill icons (things skillicons.dev has no icon for)
STACK_EXTRA = ['MERN Stack', 'REST APIs']

# right-hand side of the live stats card (dark_mode.svg / light_mode.svg)
# None = empty line, 'contact' = the "- Contact ---" divider, value None = filled in by today.py
CARD_ROWS = [
    (['OS'], 'Windows 11'),
    (['Uptime'], None),
    (['Role'], PROFILE['role']),
    (['Stack'], 'MERN (MongoDB, Express, React, Node)'),
    (['IDE'], 'VS Code'),
    None,
    (['Languages', 'Programming'], 'JavaScript, TypeScript'),
    (['Languages', 'Web'], 'HTML, CSS'),
    (['Languages', 'Real'], 'English, Hindi'),
    (['Frontend'], 'React, Redux, Tailwind CSS'),
    (['Backend'], 'Node.js, Express, MongoDB, REST APIs'),
    None,
    (['Tools'], 'Git, GitHub, Postman, Figma'),
    None,
    'contact',
    (['Website'], PROFILE['website']),
    (['GitHub'], PROFILE['github']),
    (['LinkedIn'], PROFILE['linkedin']),
    (['Instagram'], PROFILE['instagram']),
]

BUILD_CARDS = [
    dict(icon='browser', title='Frontend', tag='skeleton',
         lines=['Responsive, fast and accessible', 'UIs with React and Tailwind.'],
         chips=['React', 'Redux', 'Tailwind', 'Figma']),
    dict(icon='server', title='Backend', tag='status',
         lines=['REST APIs, auth and databases', 'with Node, Express and MongoDB.'],
         chips=['Node.js', 'Express', 'REST APIs']),
    dict(icon='rocket', title='Deploy & Automate', tag='progress',
         lines=['Git workflows, CI/CD pipelines', 'and shipping to production.'],
         chips=['Git', 'GitHub', 'Postman']),
]

PIPELINE = [
    ('clock', 'Every hour', 'cron schedule'),
    ('gear', 'GitHub Actions', 'workflow runs'),
    ('code', 'today.py', 'GraphQL API'),
    ('chart', 'SVG cards', 'stats refreshed'),
    ('check', 'Auto commit', 'README updated'),
]

HEADERS = {
    'profile': ('01', 'Live Profile', 'AUTO-UPDATED EVERY HOUR'),
    'projects': ('02', 'Featured Projects', 'TAP ANY CARD TO OPEN IT'),
    'build': ('03', 'What I Build', 'FRONTEND  ·  BACKEND  ·  DEPLOY'),
    'stack': ('04', 'Tech Stack', 'LANGUAGES  ·  FRAMEWORKS  ·  TOOLS'),
    'automation': ('05', 'How This Profile Works', 'GITHUB ACTIONS  ·  PYTHON  ·  SVG'),
}

# Featured project cards, two per row in this order.
#   repo  = repository name under github.com/<PROFILE['github']>/  (the "Source on GitHub" bar links here)
#   live  = deployed URL; the card opens it and shows a LIVE pill. None = the card opens the repo instead.
#   desc  = one line, keep it under ~52 characters so it fits the card
#   icon  = a key of ICONS
PROJECTS = [
    dict(slug='menuo', repo='Menuo-Digital-menus-QR-codes-for-restaurants',
         live='https://menuo-five.vercel.app',
         title='Menuo', kicker='SaaS · Restaurants',
         desc='Digital menus & QR codes for restaurants.',
         stack='React · Express · MongoDB', icon='qr'),
    dict(slug='datapulse', repo='DataPulse--Dashboard-UI',
         live='https://data-pulse-dashboard-ui.vercel.app',
         title='DataPulse Analytics', kicker='Dashboard · TypeScript',
         desc='SaaS analytics dashboard with interactive charts.',
         stack='React · TypeScript · Recharts', icon='pulse'),
    dict(slug='heat-stress', repo='UTCI_Based-Heat-Stress-Risk-Index_Foracst-Project---Mern-Stack',
         live='https://hsrif.com',
         title='Heat Stress Risk Forecast', kicker='Research · IIT Roorkee',
         desc='UTCI-based heat stress forecasting platform.',
         stack='MongoDB · Express · React · Node', icon='thermo'),
    dict(slug='shelf-ui', repo='Shelf-UI',
         live='https://www.shelfui.chandradev.in',
         title='Shelf UI', kicker='Design system · npm',
         desc='Accessible, themeable React component library.',
         stack='React · JavaScript · CSS tokens', icon='layers'),
    dict(slug='bluemart', repo='Premium-E-Commerce-Platform', live=None,
         title='BlueMart E-Commerce', kicker='E-commerce · Full stack',
         desc='React storefront, admin panel & Razorpay payments.',
         stack='React · Node · MongoDB', icon='bag'),
    dict(slug='swachh-bharat', repo='Swachh-Bharat-Portal', live=None,
         title='Swachh Bharat Portal', kicker='Civic tech · Full stack',
         desc='Complaint tracking, eco store & admin dashboard.',
         stack='React · Express · MongoDB', icon='leaf'),
    dict(slug='quickblog', repo='QuickBlog-Appliaction-Mern-Stack', live=None,
         title='QuickBlog', kicker='Blogging · MERN',
         desc='Blog platform with JWT auth & admin dashboard.',
         stack='MERN · JWT · Tailwind', icon='pen'),
    dict(slug='ems', repo='EMS-Mern-Stack-Peoject', live=None,
         title='Employee Management', kicker='HR · MERN',
         desc='Employees, task assignment & role-based access.',
         stack='MERN · JWT · Tailwind', icon='users'),
]

# text above the project cards; pill style is 'brand' (lime), 'outline' or 'inverse'
PROJECTS_BANNER = dict(
    title='Real-World Web Apps & SaaS Platforms',
    lines=['E-commerce, restaurant SaaS, analytics dashboards, climate research,',
           'civic portals and a React component library — built end-to-end.'],
    pills=[('FULL-STACK APPS', 'brand'), ('SAAS & DASHBOARDS', 'outline'), ('TAP CARDS BELOW', 'inverse')],
)

# --------------------------------------------------------------------------- #
#  Design tokens
# --------------------------------------------------------------------------- #
SANS = "'Segoe UI', Inter, -apple-system, BlinkMacSystemFont, Roboto, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', 'Fira Code', Consolas, 'SF Mono', Menlo, monospace"

# brand palette; every colour below is one of these or a neutral step between them
LIME = '#B8FF00'    # Neon Lime
WHITE = '#FFFFFF'   # Pure White
BLACK = '#080808'   # Deep Black
GRAY = '#242424'    # Dark Gray

# Lime is never used for text or thin lines on a light background (it is unreadable there):
# in the light theme it only appears as a fill, with black on top, or on black.
#   brand    = lime fills (tiles, pills, bars)     ink      = accent text, icons and thin lines
#   on_brand = what is drawn on top of a lime fill  g1-g3    = decorative gradient (line, glint, line)
THEMES = {
    'dark': dict(
        bg=BLACK, surface='#0F0F0F', surface2='#161616', border=GRAY,
        text=WHITE, muted='#A3A3A3', dim='#6B6B6B',
        dots=WHITE, dots_op=0.045,
        brand=LIME, ink=LIME, on_brand=BLACK,
        g1=LIME, g2=WHITE, g3=LIME,
        name1=WHITE, name2=LIME,                      # hero name shimmer
        glow1=LIME, glow2=LIME, glow_op=0.13,
        tile_bg='#161616', tile_border=GRAY, tile_ink=LIME,   # icon tiles and pipeline nodes
        badge_bg='#0F0F0F', badge_border=GRAY,                # the dark plate behind the logo
        chip_bg='#121212', chip_text='#E6E6E6',
        num_bg='#161616', num_border=GRAY, num_text=None,     # None = lime/white shimmer
        type=LIME, type_bg=None,                              # typed words in the hero
        tint_hi=.09, tint_lo=0, ghost=.08,                    # project card wash and big faint icon
        live_bg_op=.12, live_border_op=.4, live_text=LIME,
        dot_off='#333333',
        shadow='#000000', shadow_op=0.6,
        # stats card text colours
        key=LIME, key_weight=400, value='#EDEDED', cc='#363636', add=LIME, dele='#8C8C8C',
    ),
    'light': dict(
        bg='#FAFAFA', surface=WHITE, surface2='#F2F2F2', border='#E3E3E3',
        text=BLACK, muted='#575757', dim='#8C8C8C',
        dots=BLACK, dots_op=0.06,
        brand=LIME, ink=BLACK, on_brand=BLACK,
        g1=BLACK, g2=LIME, g3=BLACK,
        name1=BLACK, name2='#5A5A5A',
        glow1=LIME, glow2=LIME, glow_op=0.30,
        tile_bg=BLACK, tile_border=BLACK, tile_ink=LIME,
        badge_bg=BLACK, badge_border=BLACK,
        chip_bg='#F2F2F2', chip_text=GRAY,
        num_bg=LIME, num_border=LIME, num_text=BLACK,
        type=BLACK, type_bg=LIME,                             # black text on a lime highlighter
        tint_hi=.16, tint_lo=0, ghost=.05,
        live_bg_op=1, live_border_op=0, live_text=BLACK,
        dot_off='#D4D4D4',
        shadow='#000000', shadow_op=0.12,
        key=BLACK, key_weight=700, value='#474747', cc='#C9C9C9', add=BLACK, dele='#8C8C8C',
    ),
}

# the code window in the hero (and the phone frame) stays dark in both themes
CODE = dict(bg='#0C0C0C', bar='#141414', border=GRAY, text=WHITE, kw=LIME,
            key=WHITE, str=LIME, num=WHITE, punc='#6B6B6B', comment='#5C5C5C',
            cursor=LIME, dots=('#333333', '#333333', LIME))

BASE_CSS = f"""
.sans{{font-family:{SANS}}}
.mono{{font-family:{MONO}}}
.pre{{white-space:pre}}
@keyframes blink{{0%,49%{{opacity:1}}50%,100%{{opacity:0}}}}
@keyframes rise{{from{{transform:translateY(6px)}}to{{transform:none}}}}  /* motion only: content never starts hidden */
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes bob{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-5px)}}}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
.cursor{{animation:blink 1.05s step-end infinite}}
@media (prefers-reduced-motion: reduce){{*{{animation:none!important}}}}
"""


def esc(s):
    return escape(s, {'"': '&quot;'})


def svg(w, h, label, body, defs='', css=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{esc(label)}">\n<title>{esc(label)}</title>\n'
            f'<defs>{defs}</defs>\n<style>{BASE_CSS}{css}</style>\n{body}\n</svg>\n')


def grad(t):
    return t['g1'], t['g2'], t['g3']


def sunset(gid, t, x1='0', y1='0', x2='1', y2='0', colors=None):
    c1, c2, c3 = colors or grad(t)
    return (f'<linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
            f'<stop offset="0" stop-color="{c1}"/><stop offset=".5" stop-color="{c2}"/>'
            f'<stop offset="1" stop-color="{c3}"/></linearGradient>')


def shimmer(gid, t, x1, x2, dur=8, colors=None):
    """A gradient that keeps sliding sideways (seamless loop)."""
    c1, c2, c3 = colors or grad(t)
    period = x2 - x1
    return (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="0" x2="{x2}" y2="0" '
            f'spreadMethod="repeat"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset=".33" stop-color="{c2}"/><stop offset=".66" stop-color="{c3}"/>'
            f'<stop offset="1" stop-color="{c1}"/>'
            f'<animateTransform attributeName="gradientTransform" type="translate" from="0 0" '
            f'to="{period} 0" dur="{dur}s" repeatCount="indefinite"/></linearGradient>')


def glow(gid, color, op):
    return (f'<radialGradient id="{gid}"><stop offset="0" stop-color="{color}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')


def dots_pattern(pid, t):
    return (f'<pattern id="{pid}" width="22" height="22" patternUnits="userSpaceOnUse">'
            f'<circle cx="2" cy="2" r="1.1" fill="{t["dots"]}" fill-opacity="{t["dots_op"]}"/></pattern>')


def logo(x, y, w):
    """The "< cps coder />" wordmark, w wide, top-left at x, y. Always white + lime: put it on something dark."""
    s = w / LOGO_W
    return (f'<g transform="translate({x:.2f} {y:.2f}) scale({s:.5f})">'
            f'<path fill="{WHITE}" fill-rule="evenodd" d="{LOGO_INK}"/>'
            f'<path fill="{LIME}" fill-rule="evenodd" d="{LOGO_LIME}"/></g>')


def logo_size(h):
    """Plate size for a logo plate h tall: (plate width, logo width, logo height)."""
    lh = h * 0.44
    lw = lh * LOGO_W / LOGO_H
    return lw + (h - lh) * 1.15, lw, lh


def logo_plate(x, y, h, t):
    """The logo on its dark rounded plate (h tall); returns (svg, plate width)."""
    pw, lw, lh = logo_size(h)
    return (f'<rect x="{x + .5:.1f}" y="{y + .5:.1f}" width="{pw - 1:.1f}" height="{h - 1:.1f}" rx="{h * .3:.1f}" '
            f'fill="{t["badge_bg"]}" stroke="{t["badge_border"]}"/>'
            f'{logo(x + (pw - lw) / 2, y + (h - lh) / 2, lw)}'), pw


def chip(x, y, label, t, fs=11, h=24, cw=6.9, cls=''):
    w = len(label) * cw + 20
    return (f'<g class="{cls}"><rect x="{x}" y="{y}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{t["chip_bg"]}" '
            f'stroke="{t["border"]}"/><text x="{x + w / 2:.1f}" y="{y + h / 2 + fs * 0.36:.1f}" text-anchor="middle" '
            f'class="mono" font-size="{fs}" fill="{t["chip_text"]}">{esc(label)}</text></g>'), w


# ---- icons: 24x24 stroke drawings ---------------------------------------- #
def cog_path(cx=12, cy=12, r_out=9.5, r_in=7.2, teeth=8):
    pts = []
    for k in range(teeth):
        a = 2 * math.pi * k / teeth
        for da, r in ((-0.22, r_in), (-0.13, r_out), (0.13, r_out), (0.22, r_in)):
            pts.append((cx + r * math.cos(a + da), cy + r * math.sin(a + da)))
    return 'M' + 'L'.join(f'{x:.2f} {y:.2f}' for x, y in pts) + 'Z'


ICONS = {
    'browser': '<rect x="2.5" y="4" width="19" height="16" rx="2.5"/><path d="M2.5 8.5h19"/>'
               '<path d="M10 12.5l-2 2 2 2M14 12.5l2 2-2 2"/>',
    'server': '<rect x="3" y="3.5" width="18" height="7" rx="2"/><rect x="3" y="13.5" width="18" height="7" rx="2"/>'
              '<path d="M7 7h.01M7 17h.01M11 7h6M11 17h6"/>',
    'rocket': '<path d="M12 2.5c3.2 2.2 5 6 5 10l-1.8 3.5H8.8L7 12.5c0-4 1.8-7.8 5-10z"/><circle cx="12" cy="9.5" r="1.8"/>'
              '<path d="M7 12.5l-3 3.2 3.6 1M17 12.5l3 3.2-3.6 1"/>'
              '<path class="flame" d="M10.2 18.5l1.8 3.5 1.8-3.5"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.2 2"/>',
    'gear': f'<g class="spin"><path d="{cog_path()}"/><circle cx="12" cy="12" r="3"/></g>',
    'code': '<path d="M8.5 7.5L4 12l4.5 4.5M15.5 7.5L20 12l-4.5 4.5M13.5 5.5l-3 13"/>',
    'chart': '<rect x="3" y="4" width="18" height="16" rx="2.5"/><path d="M8 16v-4M12 16V8.5M16 16v-6"/>',
    'check': '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l2.7 2.7L16.2 9.5"/>',
    # project icons
    'bag': '<path d="M5 8h14l-1.2 12.1a1.6 1.6 0 0 1-1.6 1.4H7.8a1.6 1.6 0 0 1-1.6-1.4z"/><path d="M9 10.5V7a3 3 0 0 1 6 0v3.5"/>',
    'qr': '<rect x="3.5" y="3.5" width="6.5" height="6.5" rx="1.3"/><rect x="14" y="3.5" width="6.5" height="6.5" rx="1.3"/>'
          '<rect x="3.5" y="14" width="6.5" height="6.5" rx="1.3"/><path d="M14 14h2.5v2.5H14zM18 18h2.5v2.5H18zM14 20.5h1M20.5 14v1"/>',
    'pulse': '<path d="M2.5 12h4l2.5-6.5 5 13 2.5-6.5h5"/>',
    'thermo': '<path d="M14 14.6V5a2 2 0 0 0-4 0v9.6a4 4 0 1 0 4 0z"/><path d="M12 9v8"/>',
    'layers': '<path d="M12 3l9 4.5-9 4.5-9-4.5z"/><path d="M3 12l9 4.5 9-4.5"/><path d="M3 16.5l9 4.5 9-4.5"/>',
    'leaf': '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.5 19 2c1 2 2 4.2 2 8 0 5.5-4.8 10-10 10z"/>'
            '<path d="M2 21c0-3 1.9-5.4 5.1-6C9.5 14.5 12 13 13 12"/>',
    'pen': '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>',
    'users': '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/>'
             '<path d="M22 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/>',
    'arrow': '<path d="M7 17L17 7M8.5 7H17v8.5"/>',
}


def icon(name, cx, cy, scale, color, width=1.8):
    s = 12 * scale
    return (f'<g transform="translate({cx - s:.1f} {cy - s:.1f}) scale({scale})" fill="none" stroke="{color}" '
            f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')


# --------------------------------------------------------------------------- #
#  Hero banner
# --------------------------------------------------------------------------- #
def typing_frames(words, slot=4.0, type_dt=0.085, erase_dt=0.04, pad=0.25, hold_pad=0.55):
    total = slot * len(words)
    events = []  # (time, word index, visible chars)
    for i, w in enumerate(words):
        s = i * slot + pad
        events += [(s + k * type_dt, i, k) for k in range(1, len(w) + 1)]
        e = (i + 1) * slot - hold_pad - len(w) * erase_dt
        events += [(e + (len(w) - k) * erase_dt, i, k) for k in range(len(w) - 1, -1, -1)]
    return total, sorted(events)


def discrete(attr, total, pairs, start_value):
    kt, vals = ['0'], [str(start_value)]
    for time, value in pairs:
        kt.append(f'{time / total:.5f}')
        vals.append(f'{value:.1f}')
    return (f'<animate attributeName="{attr}" dur="{total:.2f}s" repeatCount="indefinite" calcMode="discrete" '
            f'keyTimes="{";".join(kt)}" values="{";".join(vals)}"/>')


def hero(t, theme):
    W, H = 1000, 300
    P = PROFILE
    defs = [
        f'<clipPath id="frame"><rect width="{W}" height="{H}" rx="22"/></clipPath>',
        dots_pattern('dots', t), glow('glowA', t['glow1'], t['glow_op']), glow('glowB', t['glow2'], t['glow_op']),
        shimmer('nameFill', t, 48, 600, 9, (t['name1'], t['name2'], t['name1'])),
        f'<filter id="shadow" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="14" '
        f'stdDeviation="18" flood-color="{t["shadow"]}" flood-opacity="{t["shadow_op"]}"/></filter>',
    ]
    css = """
.blobA{animation:driftA 16s ease-in-out infinite alternate}
.blobB{animation:driftB 19s ease-in-out infinite alternate}
@keyframes driftA{to{transform:translate(90px,40px)}}
@keyframes driftB{to{transform:translate(-110px,-30px)}}
.in1{animation:rise .8s ease-out both .1s}.in2{animation:rise .8s ease-out both .3s}
.in3{animation:rise .8s ease-out both .5s}.in4{animation:rise .8s ease-out both .7s}
.win{animation:rise 1s ease-out both .4s}
.float{animation:bob 6s ease-in-out infinite 1.4s}
.wave{transform-box:fill-box;transform-origin:70% 75%;animation:wave 2.6s ease-in-out infinite 1s}
@keyframes wave{0%,60%,100%{transform:rotate(0)}10%,30%{transform:rotate(16deg)}20%{transform:rotate(-8deg)}40%{transform:rotate(-4deg)}50%{transform:rotate(10deg)}}
"""
    body = [f'<g clip-path="url(#frame)">',
            f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>',
            f'<circle class="blobA" cx="170" cy="30" r="320" fill="url(#glowA)"/>',
            f'<circle class="blobB" cx="860" cy="300" r="340" fill="url(#glowB)"/>',
            f'<rect width="{W}" height="{H}" fill="url(#dots)"/>',
            '</g>',
            f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="21.5" fill="none" stroke="{t["border"]}"/>']

    # left column ----------------------------------------------------------
    plate, pw = logo_plate(48, 38, 48, t)
    tx = 48 + pw + 16
    body.append(f'<g class="in1">{plate}'
                f'<text x="{tx:.1f}" y="58" class="mono" font-size="13.5" fill="{t["text"]}">@{esc(P["github"])}</text>'
                f'<text x="{tx:.1f}" y="79" class="sans" font-size="13" fill="{t["muted"]}">{esc(P["role"])}  ·  '
                f'<tspan fill="{t["ink"]}" font-weight="600">{esc(P["website"])}</tspan></text></g>')
    body.append(f'<g class="in2"><text x="48" y="142" class="sans wave" font-size="22">👋</text>'
                f'<text x="82" y="141" class="sans" font-size="20" fill="{t["muted"]}">Hi there, I\'m</text></g>')
    body.append(f'<g class="in3"><text x="46" y="192" class="sans" font-size="44" font-weight="800" '
                f'letter-spacing="-.5" fill="url(#nameFill)">{esc(P["name"])}</text></g>')

    # typing line
    fs, cw, base = 18, 10.8, 233
    x0 = 48 + 10 * cw
    total, events = typing_frames(P['typing'])
    line = [f'<g class="in4">',
            f'<text x="48" y="{base}" class="mono" font-size="{fs}" fill="{t["ink"]}" textLength="{cw:.1f}" '
            f'lengthAdjust="spacing">&gt;</text>',
            f'<text x="{48 + 2 * cw:.1f}" y="{base}" class="mono" font-size="{fs}" fill="{t["text"]}" '
            f'textLength="{7 * cw:.1f}" lengthAdjust="spacing">I build</text>']
    pad = 5 if t['type_bg'] else 0   # room around the word for the highlighter
    for i, word in enumerate(P['typing']):
        pairs = [(tm, k * cw + (2 * pad if k else 0)) for tm, wi, k in events if wi == i]
        defs.append(f'<clipPath id="tw{i}"><rect x="{x0 - pad:.1f}" y="{base - 22}" width="0" height="32">'
                    f'{discrete("width", total, pairs, 0)}</rect></clipPath>')
        mark = (f'<rect x="{x0 - pad:.1f}" y="{base - 18}" width="{len(word) * cw + 2 * pad:.1f}" height="25" rx="4" '
                f'fill="{t["type_bg"]}"/>' if t['type_bg'] else '')
        line.append(f'<g clip-path="url(#tw{i})">{mark}<text x="{x0:.1f}" y="{base}" class="mono" font-size="{fs}" '
                    f'font-weight="600" fill="{t["type"]}" textLength="{len(word) * cw:.1f}" lengthAdjust="spacing">'
                    f'{esc(word)}</text></g>')
    line.append(f'<rect class="cursor" x="{x0 + 2:.1f}" y="{base - 16}" width="10" height="21" rx="1.5" '
                f'fill="{t["type"]}">{discrete("x", total, [(tm, x0 + 2 + k * cw) for tm, _, k in events], x0 + 2)}'
                f'</rect></g>')
    body += line

    # chips
    x = 48
    for i, label in enumerate(P['chips']):
        c, w = chip(x, 258, label, t)
        body.append(c.replace('class=""', f'class="" style="animation:rise .7s ease-out both {0.9 + i * 0.12:.2f}s"'))
        x += w + 8

    # right column: code window --------------------------------------------
    wx, wy, ww, wh = 616, 36, 348, 228
    ccw, cfs, lh = 7.5, 12.5, 21
    name = esc(P['name'])
    code = [
        (0, [('const ', 'kw'), ('developer', 'text'), (' = {', 'punc')]),
        (2, [('name', 'key'), (': ', 'punc'), (f'"{name}"', 'str'), (',', 'punc')]),
        (2, [('role', 'key'), (': ', 'punc'), (f'"{esc(P["role"])}"', 'str'), (',', 'punc')]),
        (2, [('stack', 'key'), (': ', 'punc'), ('"MERN"', 'str'), (',', 'punc')]),
        (2, [('tools', 'key'), (': [', 'punc'), ('"Git"', 'str'), (', ', 'punc'), ('"Postman"', 'str'),
             (', ', 'punc'), ('"Figma"', 'str'), ('],', 'punc')]),
        (2, [('website', 'key'), (': ', 'punc'), (f'"{esc(P["website"])}"', 'str'), (',', 'punc')]),
        (0, [('};', 'punc')]),
        (0, [('// always building something new', 'comment')]),
    ]
    T2 = 12.0
    win = [f'<g class="win"><g class="float"><g filter="url(#shadow)">'
           f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" rx="14" fill="{CODE["bg"]}" stroke="{CODE["border"]}"/></g>',
           f'<path d="M{wx + 14} {wy + .5}h{ww - 28}a13.5 13.5 0 0 1 13.5 13.5v20.5h-{ww - 1}v-20.5a13.5 13.5 0 0 1 13.5-13.5z" '
           f'fill="{CODE["bar"]}"/>',
           f'<path d="M{wx + .5} {wy + 34.5}h{ww - 1}" stroke="{CODE["border"]}"/>']
    for k, col in enumerate(CODE['dots']):
        win.append(f'<circle cx="{wx + 20 + k * 17}" cy="{wy + 17.5}" r="5.5" fill="{col}"/>')
    win.append(f'<text x="{wx + ww / 2}" y="{wy + 21.5}" text-anchor="middle" class="mono" font-size="11" '
               f'fill="{CODE["comment"]}">developer.ts</text>')
    win.append(f'<g><animate attributeName="opacity" dur="{T2}s" repeatCount="indefinite" '
               f'keyTimes="0;.9;.94;1" values="1;1;0;0"/>')
    for n, (indent, toks) in enumerate(code):
        y = wy + 60 + n * lh
        text_len = sum(len(re.sub(r'&\w+;', '_', s)) for s, _ in toks)
        start = (0.5 + n * 0.85) / T2
        end = start + text_len * 0.03 / T2
        width = (indent + text_len) * ccw + (16 if n == len(code) - 1 else 4)
        cx = wx + 46
        defs.append(f'<clipPath id="cl{n}"><rect x="{cx}" y="{y - 15}" width="0" height="20">'
                    f'<animate attributeName="width" dur="{T2}s" repeatCount="indefinite" '
                    f'keyTimes="0;{start:.4f};{end:.4f};.95;1" values="0;0;{width:.1f};{width:.1f};0"/></rect></clipPath>')
        win.append(f'<text x="{wx + 30}" y="{y}" text-anchor="end" class="mono" font-size="{cfs}" '
                   f'fill="{CODE["comment"]}" fill-opacity=".7">{n + 1}</text>')
        spans = ''.join(f'<tspan fill="{CODE[c]}">{s}</tspan>' for s, c in toks)
        win.append(f'<g clip-path="url(#cl{n})"><text x="{cx + indent * ccw:.1f}" y="{y}" class="mono pre" '
                   f'font-size="{cfs}" textLength="{text_len * ccw:.1f}" lengthAdjust="spacing">{spans}</text>')
        if n == len(code) - 1:
            win.append(f'<rect class="cursor" x="{cx + text_len * ccw + 4:.1f}" y="{y - 11}" width="7.5" height="14" '
                       f'rx="1" fill="{CODE["cursor"]}"/>')
        win.append('</g>')
    win.append('</g></g></g>')
    body += win
    return svg(W, H, f'{P["name"]} — {P["role"]}', '\n'.join(body), ''.join(defs), css)


# --------------------------------------------------------------------------- #
#  Section headers
# --------------------------------------------------------------------------- #
def header(t, num, title, sub):
    W, H = 1000, 48
    defs = shimmer('numFill', t, 0, 40, 6, (t['ink'], t['text'], t['ink'])) + \
        (f'<linearGradient id="hlFade" x1="0" x2="1"><stop offset="0" stop-color="{t["ink"]}" stop-opacity="0"/>'
         f'<stop offset=".5" stop-color="{t["ink"]}"/><stop offset="1" stop-color="{t["ink"]}" stop-opacity="0"/></linearGradient>')
    css = """.slide{animation:slide 7s linear infinite}
@keyframes slide{from{transform:translateX(-220px)}to{transform:translateX(1000px)}}
.in{animation:rise .7s ease-out both}"""
    num_fill = t['num_text'] or 'url(#numFill)'
    body = f"""<g class="in">
<rect x=".5" y="8.5" width="44" height="26" rx="13" fill="{t["num_bg"]}" stroke="{t["num_border"]}"/>
<text x="22.5" y="26" text-anchor="middle" class="mono" font-size="12.5" font-weight="700" fill="{num_fill}">{num}</text>
<text x="58" y="28" class="sans" font-size="19" font-weight="700" fill="{t["text"]}">{esc(title)}</text>
<text x="1000" y="27" text-anchor="end" class="mono" font-size="10.5" letter-spacing="1.3" fill="{t["dim"]}">{esc(sub)}</text>
</g>
<rect x="0" y="45" width="1000" height="1" fill="{t["border"]}"/>
<rect class="slide" x="0" y="44.5" width="220" height="2" rx="1" fill="url(#hlFade)"/>"""
    return svg(W, H, f'{num}. {title}', body, defs, css)


# --------------------------------------------------------------------------- #
#  "What I build" cards
# --------------------------------------------------------------------------- #
def build(t):
    W, H = 1000, 238
    cw, ch, gap = 318, 226, 22
    defs = [shimmer('bar', t, 0, 318, 5)]
    css = """.card{animation:rise .8s ease-out both}
.ico{animation:bob 4s ease-in-out infinite}
.sk{animation:pulse 1.6s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:.35}50%{opacity:1}}
.ping{transform-box:fill-box;transform-origin:center;animation:ping 1.8s ease-out infinite}
@keyframes ping{from{transform:scale(1);opacity:.7}to{transform:scale(3);opacity:0}}
.flame{animation:flick .35s ease-in-out infinite alternate}
@keyframes flick{from{opacity:.4}to{opacity:1}}
.fill{transform-box:fill-box;transform-origin:left;animation:load 2.8s ease-in-out infinite}
@keyframes load{0%{transform:scaleX(0)}70%,100%{transform:scaleX(1)}}"""
    body = []
    for i, card in enumerate(BUILD_CARDS):
        x, y = 1 + i * (cw + gap), 3
        defs.append(f'<clipPath id="cc{i}"><rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="18"/></clipPath>')
        g = [f'<g class="card" style="animation-delay:{0.15 + i * 0.15:.2f}s">',
             f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="18" fill="{t["surface"]}" stroke="{t["border"]}"/>',
             f'<g clip-path="url(#cc{i})"><rect x="{x}" y="{y}" width="{cw}" height="3" fill="url(#bar)"/></g>',
             f'<g class="ico" style="animation-delay:{i * 0.6:.1f}s">'
             f'<rect x="{x + 22.5}" y="{y + 24.5}" width="47" height="47" rx="13" fill="{t["tile_bg"]}" '
             f'stroke="{t["tile_border"]}"/>'
             f'{icon(card["icon"], x + 46, y + 48, 1.05, t["tile_ink"])}</g>']
        # small live detail in the top-right corner
        rx, ry = x + cw - 22, y + 40
        if card['tag'] == 'skeleton':
            for k, bw in enumerate((58, 40, 50)):
                g.append(f'<rect class="sk" style="animation-delay:{k * 0.2:.1f}s" x="{rx - bw}" y="{ry - 10 + k * 10}" '
                         f'width="{bw}" height="5" rx="2.5" fill="{t["border"]}"/>')
        elif card['tag'] == 'status':
            g.append(f'<circle class="ping" cx="{rx - 64}" cy="{ry}" r="3.5" fill="{t["brand"]}"/>'
                     f'<circle cx="{rx - 64}" cy="{ry}" r="3.5" fill="{t["brand"]}"/>'
                     f'<text x="{rx}" y="{ry + 4}" text-anchor="end" class="mono" font-size="11.5" font-weight="700" '
                     f'fill="{t["ink"]}">200 OK</text>')
        else:
            g.append(f'<rect x="{rx - 70}" y="{ry - 3}" width="70" height="6" rx="3" fill="{t["border"]}"/>'
                     f'<rect class="fill" x="{rx - 70}" y="{ry - 3}" width="70" height="6" rx="3" fill="{t["brand"]}"/>')
        g.append(f'<text x="{x + 22}" y="{y + 106}" class="sans" font-size="19" font-weight="700" '
                 f'fill="{t["text"]}">{esc(card["title"])}</text>')
        for k, ln in enumerate(card['lines']):
            g.append(f'<text x="{x + 22}" y="{y + 132 + k * 20}" class="sans" font-size="13.5" '
                     f'fill="{t["muted"]}">{esc(ln)}</text>')
        cx = x + 22
        for label in card['chips']:
            c, w = chip(cx, y + 180, label, t)
            g.append(c)
            cx += w + 7
        g.append('</g>')
        body += g
    return svg(W, H, 'What I build: frontend, backend, deploy and automate', '\n'.join(body), ''.join(defs), css)


def stack_extra(t):
    """Pills under the skill icons, centred."""
    W, H, fs, cw, ph = 1000, 44, 13, 7.6, 30
    widths = [len(x) * cw + 40 for x in STACK_EXTRA]
    x = (W - (sum(widths) + 12 * (len(widths) - 1))) / 2
    defs = ''
    body = []
    for label, w in zip(STACK_EXTRA, widths):
        body.append(f'<g><rect x="{x:.1f}" y="7" width="{w:.1f}" height="{ph}" rx="{ph / 2}" fill="{t["chip_bg"]}" '
                    f'stroke="{t["border"]}"/><circle cx="{x + 16:.1f}" cy="{7 + ph / 2}" r="4" fill="{t["brand"]}" '
                    f'stroke="{t["ink"]}" stroke-opacity=".35"/>'
                    f'<text x="{x + 28:.1f}" y="{7 + ph / 2 + fs * 0.36:.1f}" class="mono" font-size="{fs}" '
                    f'font-weight="600" fill="{t["chip_text"]}" textLength="{len(label) * cw:.1f}" '
                    f'lengthAdjust="spacing">{esc(label)}</text></g>')
        x += w + 12
    return svg(W, H, 'Also: ' + ', '.join(STACK_EXTRA), '\n'.join(body), defs)


# --------------------------------------------------------------------------- #
#  "How this profile works" pipeline
# --------------------------------------------------------------------------- #
def automation(t):
    W, H = 1000, 196
    xs = [110 + i * 195 for i in range(len(PIPELINE))]
    cy, r = 76, 30
    x_start, x_end = xs[0] + r, xs[-1] - r
    dur = 5.0
    defs = [sunset('accent', t), f'<radialGradient id="pk"><stop offset="0" stop-color="{t["brand"]}"/>'
            f'<stop offset=".5" stop-color="{t["brand"]}" stop-opacity=".55"/>'
            f'<stop offset="1" stop-color="{t["brand"]}" stop-opacity="0"/></radialGradient>']
    css = f""".flow{{animation:dash 1.2s linear infinite}}
@keyframes dash{{to{{stroke-dashoffset:-20}}}}
.spin{{transform-box:fill-box;transform-origin:center;animation:spin 6s linear infinite}}
.node{{animation:rise .7s ease-out both}}"""
    body = [f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="{t["surface"]}" stroke="{t["border"]}"/>',
            f'<path d="M{x_start} {cy}H{x_end}" stroke="{t["border"]}" stroke-width="2"/>',
            f'<path class="flow" d="M{x_start} {cy}H{x_end}" stroke="url(#accent)" stroke-width="2" '
            f'stroke-dasharray="2 8" stroke-linecap="round" opacity=".9"/>']
    for i, (ic, title, sub) in enumerate(PIPELINE):
        x = xs[i]
        arrive = 0 if i == 0 else min(0.985, (x - r - x_start) / (x_end - x_start))
        a2 = min(arrive + 0.14, 0.999)
        body.append(f'<g class="node" style="animation-delay:{0.1 + i * 0.12:.2f}s">'
                     f'<circle cx="{x}" cy="{cy}" r="{r}" fill="none" stroke="{t["ink"]}" stroke-width="2" opacity="0">'
                     f'<animate attributeName="r" dur="{dur}s" repeatCount="indefinite" keyTimes="0;{arrive:.3f};{a2:.3f};1" '
                     f'values="{r};{r};{r + 14};{r + 14}"/>'
                     f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" keyTimes="0;{arrive:.3f};{a2:.3f};1" '
                     f'values="0;.8;0;0"/></circle>'
                     f'<circle cx="{x}" cy="{cy}" r="{r}" fill="{t["tile_bg"]}" stroke="{t["tile_border"]}" stroke-width="1.5"/>'
                     f'{icon(ic, x, cy, 1.05, t["tile_ink"])}'
                     f'<text x="{x}" y="{cy + 62}" text-anchor="middle" class="sans" font-size="15" font-weight="700" '
                     f'fill="{t["text"]}">{esc(title)}</text>'
                     f'<text x="{x}" y="{cy + 82}" text-anchor="middle" class="mono" font-size="11" '
                     f'fill="{t["dim"]}">{esc(sub)}</text></g>')
    body.append(f'<circle r="11" fill="url(#pk)"><animateMotion dur="{dur}s" repeatCount="indefinite" '
                f'path="M{x_start} {cy}H{x_end}"/></circle>')
    body.append(f'<circle r="3.5" fill="{t["text"]}"><animateMotion dur="{dur}s" repeatCount="indefinite" '
                f'path="M{x_start} {cy}H{x_end}"/></circle>')
    return svg(W, H, 'How this profile updates itself every hour', '\n'.join(body), ''.join(defs), css)


# --------------------------------------------------------------------------- #
#  Featured projects: a banner, then per project a card and a "source" bar
# --------------------------------------------------------------------------- #
CARD_W, CARD_H, SOURCE_H = 490, 112, 36   # two cards per row, each shown at 49% width

PING_CSS = """.ping{transform-box:fill-box;transform-origin:center;animation:ping 1.8s ease-out infinite}
@keyframes ping{from{transform:scale(1);opacity:.7}to{transform:scale(3);opacity:0}}
.nudge{animation:nudge 2.6s ease-in-out infinite}
@keyframes nudge{0%,100%{transform:none}50%{transform:translate(2px,-2px)}}"""


def repo_url(p):
    return f'https://github.com/{PROFILE["github"]}/{p["repo"]}'


def card_href(p):
    return p['live'] or repo_url(p)


def card_alt(p):
    return f'{p["title"]}: {p["desc"]} (opens the {"live site" if p["live"] else "source code"})'


def check_projects():
    slugs = [p['slug'] for p in PROJECTS]
    assert len(slugs) == len(set(slugs)), 'project slugs must be unique'
    for p in PROJECTS:
        assert p['icon'] in ICONS, f'unknown icon {p["icon"]!r} for {p["slug"]}'
        assert len(p['desc']) <= 54, f'description too long for the card: {p["slug"]}'
        assert len(p['title']) <= 28, f'title too long for the card: {p["slug"]}'


def project_card(t, theme, p):
    W, H = CARD_W, CARD_H
    ink, brand = t['ink'], t['brand']
    defs = (f'<clipPath id="clip"><rect width="{W}" height="{H}" rx="14"/></clipPath>'
            f'<linearGradient id="tint" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{brand}" stop-opacity="{t["tint_hi"]}"/>'
            f'<stop offset=".6" stop-color="{brand}" stop-opacity="{t["tint_lo"]}"/></linearGradient>'
            f'<linearGradient id="bar" x1="0" x2="1"><stop offset="0" stop-color="{brand}"/>'
            f'<stop offset=".7" stop-color="{brand}"/><stop offset="1" stop-color="{brand}" stop-opacity="0"/>'
            f'</linearGradient>')
    # no entrance animation on the card itself: it fills the whole SVG, so moving it would crop an edge
    css = PING_CSS + """
.ghost{animation:bob 7s ease-in-out infinite}"""
    gx, gy = W - 66, H - 18
    body = ['<g>',
            f'<g clip-path="url(#clip)"><rect width="{W}" height="{H}" fill="{t["surface"]}"/>'
            f'<rect width="{W}" height="{H}" fill="url(#tint)"/>'
            f'<g class="ghost" opacity="{t["ghost"]}"><g transform="rotate(-14 {gx} {gy})">'
            f'{icon(p["icon"], gx, gy, 3.4, ink, 1.7)}</g></g>'
            f'<rect x="20" y="0" width="104" height="3" fill="url(#bar)"/></g>',
            f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="13.5" fill="none" stroke="{t["border"]}"/>']

    # icon tile: lime with a black icon, in both themes
    tx, ty, ts = 20, 35, 46
    body.append(f'<rect x="{tx}" y="{ty}" width="{ts}" height="{ts}" rx="12" fill="{brand}"/>'
                f'{icon(p["icon"], tx + ts / 2, ty + ts / 2, .9, t["on_brand"], 2)}')

    # text
    x = 86
    body.append(f'<text x="{x}" y="41" class="mono" font-size="9.5" font-weight="700" letter-spacing="1.4" '
                f'fill="{ink}">{esc(p["kicker"].upper())}</text>'
                f'<text x="{x}" y="65" class="sans" font-size="17.5" font-weight="700" '
                f'fill="{t["text"]}">{esc(p["title"])}</text>'
                f'<text x="{x}" y="88" class="sans" font-size="12.5" fill="{t["muted"]}">{esc(p["desc"])}</text>')

    # LIVE / SOURCE pill and arrow
    live = bool(p['live'])
    px, py, ph = W - 46 - (58 if live else 74), 14, 19
    cy = py + ph / 2
    if live:
        pw, label, color = 58, 'LIVE', t['live_text']
        body.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="{ph / 2}" fill="{brand}" '
                    f'fill-opacity="{t["live_bg_op"]}" stroke="{brand}" stroke-opacity="{t["live_border_op"]}"/>')
    else:
        pw, label, color = 74, 'SOURCE', t['muted']
        body.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="{ph / 2}" fill="{color}" fill-opacity=".1" '
                    f'stroke="{color}" stroke-opacity=".3"/>')
    if live:
        body.append(f'<circle class="ping" cx="{px + 12}" cy="{cy}" r="3" fill="{color}"/>'
                    f'<circle cx="{px + 12}" cy="{cy}" r="3" fill="{color}"/>')
    else:
        body.append(f'<circle cx="{px + 12}" cy="{cy}" r="2.6" fill="none" stroke="{color}" stroke-width="1.4"/>')
    body.append(f'<text x="{px + 21}" y="{cy + 3.4:.1f}" class="mono" font-size="9.5" font-weight="700" '
                f'letter-spacing="1.2" fill="{color}">{label}</text>'
                f'<g class="nudge">{icon("arrow", W - 25, cy, .62, ink, 2.2)}</g>')
    body.append('</g>')
    return svg(W, H, card_alt(p), '\n'.join(body), defs, css)


def project_source(t, theme, p):
    """Slim bar under each card that links to the repository."""
    W, H = CARD_W, SOURCE_H
    ink = t['ink']
    body = (f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="10" fill="{t["surface"]}" stroke="{t["border"]}"/>\n'
            f'<g transform="translate(14 {H / 2 - 8:g}) scale(.6667)"><path fill="{ink}" d="{OCTICON}"/></g>\n'
            f'<text x="38" y="{H / 2 + 4.3:.1f}" class="sans" font-size="12.5" font-weight="600" '
            f'fill="{t["text"]}">Source on GitHub</text>\n'
            f'<text x="{W - 40}" y="{H / 2 + 3.8:.1f}" text-anchor="end" class="mono" font-size="10.5" '
            f'fill="{t["dim"]}">{esc(p["stack"])}</text>\n'
            f'<g class="nudge">{icon("arrow", W - 22, H / 2, .55, ink, 2.2)}</g>')
    return svg(W, H, f'Source code of {p["title"]} on GitHub', body, '', PING_CSS)


def qr_modules(n, seed=7):
    """Random-looking but fixed QR modules, leaving the three finder corners empty."""
    rng = random.Random(seed)

    def finder(r, c):
        return (r < 4 and c < 4) or (r < 4 and c >= n - 4) or (r >= n - 4 and c < 4)
    return [(r, c) for r in range(n) for c in range(n) if not finder(r, c) and rng.random() < .5]


def projects_banner(t):
    W, H = 1000, 280
    B = PROJECTS_BANNER
    n_live = sum(1 for p in PROJECTS if p['live'])
    brand, ink, on_brand = t['brand'], t['ink'], t['on_brand']
    defs = [f'<clipPath id="frame"><rect width="{W}" height="{H}" rx="20"/></clipPath>',
            dots_pattern('dots', t), glow('glowA', t['glow1'], t['glow_op']), glow('glowB', t['glow2'], t['glow_op']),
            f'<linearGradient id="barFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{brand}"/>'
            f'<stop offset="1" stop-color="{brand}" stop-opacity=".45"/></linearGradient>',
            f'<filter id="shadow" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="10" '
            f'stdDeviation="12" flood-color="{t["shadow"]}" flood-opacity="{t["shadow_op"]}"/></filter>']
    # pill styles: (fill, stroke, text)
    pill_style = {'brand': (brand, brand, on_brand),
                  'outline': (t['surface'], t['border'], t['text']),
                  'inverse': (t['text'], t['text'], t['bg'])}
    css = PING_CSS + """
.blobA{animation:driftA 16s ease-in-out infinite alternate}
.blobB{animation:driftB 19s ease-in-out infinite alternate}
@keyframes driftA{to{transform:translate(60px,30px)}}
@keyframes driftB{to{transform:translate(-90px,-30px)}}
.float{animation:bob 6s ease-in-out infinite}
.grow{transform-box:fill-box;transform-origin:50% 100%;animation:grow 3.2s ease-in-out infinite}
@keyframes grow{0%,100%{transform:scaleY(1)}50%{transform:scaleY(.55)}}
.scan{animation:scan 2.2s ease-in-out infinite alternate}
@keyframes scan{from{transform:translateY(0)}to{transform:translateY(40px)}}
.drop{animation:drop 1.6s ease-in-out infinite}
@keyframes drop{0%,100%{transform:translateY(-1.5px)}50%{transform:translateY(2px)}}
.in1{animation:rise .8s ease-out both .1s}.in2{animation:rise .8s ease-out both .25s}
.in3{animation:rise .8s ease-out both .4s}.in4{animation:rise .8s ease-out both .55s}"""
    body = ['<g clip-path="url(#frame)">',
            f'<rect width="{W}" height="{H}" fill="{t["bg"]}"/>',
            '<circle class="blobA" cx="170" cy="140" r="260" fill="url(#glowA)"/>',
            '<circle class="blobB" cx="880" cy="290" r="300" fill="url(#glowB)"/>',
            f'<rect width="{W}" height="{H}" fill="url(#dots)"/>',
            f'<g opacity=".07"><g transform="rotate(-12 935 196)">{icon("code", 935, 196, 5.6, t["text"], 1.5)}</g></g>',
            '</g>',
            f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="19.5" fill="none" stroke="{t["border"]}"/>']

    # illustration: browser window with a dashboard ----------------------------
    bx, by, bw, bh = 44, 54, 228, 154
    g = ['<g class="float">',
         f'<g filter="url(#shadow)"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="12" fill="{t["surface"]}" '
         f'stroke="{t["border"]}"/></g>',
         f'<path d="M{bx + 12} {by + .5}h{bw - 24}a11.5 11.5 0 0 1 11.5 11.5v13h-{bw - 1}v-13a11.5 11.5 0 0 1 '
         f'11.5-11.5z" fill="{t["surface2"]}"/>',
         f'<path d="M{bx + .5} {by + 25.5}h{bw - 1}" stroke="{t["border"]}"/>',
         f'<rect x="{bx + 62}" y="{by + 8}" width="110" height="10" rx="5" fill="{t["bg"]}" stroke="{t["border"]}"/>',
         f'<rect x="{bx + 10}" y="{by + 34}" width="38" height="{bh - 44}" rx="7" fill="{t["surface2"]}"/>']
    for k, col in enumerate((t['dot_off'], t['dot_off'], brand)):
        g.append(f'<circle cx="{bx + 14 + k * 11}" cy="{by + 13}" r="3.3" fill="{col}"/>')
    for k in range(5):
        g.append(f'<rect x="{bx + 17}" y="{by + 44 + k * 13}" width="24" height="5" rx="2.5" '
                 f'fill="{brand if k == 0 else t["border"]}"/>')
    for k, (vw, col) in enumerate(((28, brand), (22, t['text']), (32, t['dim']))):
        kx = bx + 56 + k * 56
        g.append(f'<rect x="{kx}" y="{by + 34}" width="48" height="28" rx="6" fill="{t["surface2"]}" stroke="{t["border"]}"/>'
                 f'<rect x="{kx + 7}" y="{by + 41}" width="18" height="4" rx="2" fill="{t["dim"]}" fill-opacity=".6"/>'
                 f'<rect x="{kx + 7}" y="{by + 50}" width="{vw}" height="6" rx="3" fill="{col}"/>')
    base = by + bh - 12
    for k, bar_h in enumerate((30, 46, 36, 60, 44, 70, 54)):
        g.append(f'<rect class="grow" style="animation-delay:{k * .18:.2f}s" x="{bx + 58 + k * 22}" y="{base - bar_h}" '
                 f'width="14" height="{bar_h}" rx="3" fill="url(#barFill)"/>')
    g.append('</g>')
    body += g

    # illustration: phone with a QR menu --------------------------------------
    px, py, pw, ph = 226, 100, 96, 164
    n, cs = 11, 3.8
    qs = n * cs
    qx, qy = px + (pw - qs) / 2, py + 26
    dark_ink = BLACK
    g = ['<g class="float" style="animation-delay:-2.5s">',
         f'<g filter="url(#shadow)"><rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="18" fill="{CODE["bg"]}" '
         f'stroke="{CODE["border"]}" stroke-width="1.5"/></g>',
         f'<rect x="{px + 5}" y="{py + 5}" width="{pw - 10}" height="{ph - 10}" rx="14" fill="{t["surface"]}"/>',
         f'<rect x="{px + pw / 2 - 13:g}" y="{py + 11}" width="26" height="5" rx="2.5" fill="{t["border"]}"/>',
         f'<rect x="{qx - 5:.1f}" y="{qy - 5}" width="{qs + 10:.1f}" height="{qs + 10:.1f}" rx="7" fill="{WHITE}" '
         f'stroke="{t["border"]}"/>']
    for r0, c0 in ((0, 0), (0, n - 3), (n - 3, 0)):
        g.append(f'<rect x="{qx + c0 * cs + .8:.1f}" y="{qy + r0 * cs + .8:.1f}" width="{3 * cs - 1.6:.1f}" '
                 f'height="{3 * cs - 1.6:.1f}" rx="2" fill="none" stroke="{dark_ink}" stroke-width="1.6"/>'
                 f'<rect x="{qx + (c0 + 1) * cs + .4:.1f}" y="{qy + (r0 + 1) * cs + .4:.1f}" width="{cs - .8:.1f}" '
                 f'height="{cs - .8:.1f}" rx=".8" fill="{dark_ink}"/>')
    g.append(''.join(f'<rect x="{qx + c * cs + .3:.1f}" y="{qy + r * cs + .3:.1f}" width="{cs - .6:.1f}" '
                     f'height="{cs - .6:.1f}" rx=".6" fill="{dark_ink}"/>' for r, c in qr_modules(n)))
    g.append(f'<rect class="scan" x="{qx - 3:.1f}" y="{qy - 1.5}" width="{qs + 6:.1f}" height="3" rx="1.5" fill="{brand}" '
             f'stroke="{BLACK}" stroke-opacity=".25" stroke-width=".6"/>')
    ty = qy + qs
    g.append(f'<rect x="{px + 14}" y="{ty + 12:.1f}" width="46" height="6" rx="3" fill="{t["text"]}" fill-opacity=".85"/>'
             f'<rect x="{px + 14}" y="{ty + 22:.1f}" width="30" height="4" rx="2" fill="{t["dim"]}" fill-opacity=".7"/>')
    for k, col in enumerate((brand, t['text'], t['dim'])):
        ry = ty + 36 + k * 17
        g.append(f'<circle cx="{px + 19}" cy="{ry + 4:.1f}" r="5" fill="{col}"/>'
                 f'<rect x="{px + 29}" y="{ry:.1f}" width="34" height="4" rx="2" fill="{t["muted"]}" fill-opacity=".55"/>'
                 f'<rect x="{px + 29}" y="{ry + 7:.1f}" width="22" height="3" rx="1.5" fill="{t["dim"]}" fill-opacity=".5"/>'
                 f'<rect x="{px + pw - 28}" y="{ry + 1:.1f}" width="14" height="7" rx="3.5" fill="{brand}"/>')
    g.append('</g>')
    body += g

    # floating "200 OK" chip and "Deployed" toast -----------------------------
    body.append('<g class="float" style="animation-delay:-3.6s">'
                f'<g filter="url(#shadow)"><rect x="196" y="24" width="82" height="26" rx="13" fill="{t["surface"]}" '
                f'stroke="{t["border"]}"/></g>'
                f'<circle class="ping" cx="211" cy="37" r="3.5" fill="{brand}"/><circle cx="211" cy="37" r="3.5" fill="{brand}"/>'
                f'<text x="222" y="41.2" class="mono" font-size="11.5" font-weight="700" fill="{ink}">200 OK</text></g>')
    body.append('<g class="float" style="animation-delay:-1.2s">'
                f'<g filter="url(#shadow)"><rect x="26" y="222" width="156" height="38" rx="19" fill="{t["surface"]}" '
                f'stroke="{t["border"]}"/></g>'
                f'<circle cx="46" cy="241" r="10" fill="{brand}"/>'
                f'<path d="M41.5 241.3l3 3 5.5-6" fill="none" stroke="{on_brand}" stroke-width="2.2" stroke-linecap="round" '
                'stroke-linejoin="round"/>'
                f'<text x="64" y="238" class="sans" font-size="13" font-weight="700" fill="{t["text"]}">Deployed</text>'
                f'<text x="64" y="251.5" class="mono" font-size="9.5" fill="{t["dim"]}">production · live</text></g>')

    # text column -------------------------------------------------------------
    x = 366
    kicker = f'{len(PROJECTS)} PROJECTS  •  {n_live} LIVE DEPLOYMENTS'
    body.append(f'<g class="in1"><circle class="ping" cx="{x + 5}" cy="76" r="4" fill="{brand}"/>'
                f'<circle cx="{x + 5}" cy="76" r="4" fill="{brand}"/>'
                f'<text x="{x + 18}" y="80" class="mono pre" font-size="11.5" font-weight="700" letter-spacing="1.5" '
                f'fill="{ink}">{esc(kicker)}</text></g>')
    body.append(f'<g class="in2"><text x="{x}" y="121" class="sans" font-size="27" font-weight="800" '
                f'letter-spacing="-.3" fill="{t["text"]}">{esc(B["title"])}</text></g>')
    body.append('<g class="in3">' + ''.join(
        f'<text x="{x}" y="{156 + k * 23}" class="sans" font-size="15" fill="{t["muted"]}">{esc(line)}</text>'
        for k, line in enumerate(B['lines'])) + '</g>')
    pills, pxx = ['<g class="in4">'], x
    for i, (label, style) in enumerate(B['pills']):
        fill, stroke, fg = pill_style[style]
        last = i == len(B['pills']) - 1
        w = len(label) * 7.8 + 34 + (18 if last else 0)
        pills.append(f'<rect x="{pxx + .5:.1f}" y="200.5" width="{w - 1:.1f}" height="33" rx="16.5" fill="{fill}" '
                     f'stroke="{stroke}"/>'
                     f'<text x="{pxx + (w - (18 if last else 0)) / 2:.1f}" y="221.1" text-anchor="middle" class="mono" '
                     f'font-size="11.5" font-weight="700" letter-spacing=".9" fill="{fg}">{esc(label)}</text>')
        if last:   # little arrow pointing at the cards
            ax = pxx + w - 24
            pills.append(f'<g class="drop"><path d="M{ax:.1f} 211.5v10M{ax - 4:.1f} 218l4 4 4-4" fill="none" '
                         f'stroke="{fg}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></g>')
        pxx += w + 12
    pills.append('</g>')
    body += pills
    label = f'Featured projects: {len(PROJECTS)} projects, {n_live} live deployments. {B["title"]}'
    return svg(W, H, label, '\n'.join(body), ''.join(defs), css)


def picture(base, alt, width):
    """README <picture> that swaps the dark/light SVG with the viewer's theme."""
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{base}-dark.svg">'
            f'<source media="(prefers-color-scheme: light)" srcset="assets/{base}-light.svg">'
            f'<img alt="{esc(alt)}" src="assets/{base}-dark.svg" width="{width}" /></picture>')


def readme_projects():
    """The card grid for README.md: two cards per row, each with its source bar underneath."""
    rows = []
    for i in range(0, len(PROJECTS), 2):
        pair = PROJECTS[i:i + 2]
        cards = [f'  <a href="{esc(card_href(p))}">{picture("projects/" + p["slug"], card_alt(p), "49%")}</a>'
                 for p in pair]
        sources = [f'  <a href="{esc(repo_url(p))}">'
                   f'{picture("projects/" + p["slug"] + "-source", "Source code of " + p["title"] + " on GitHub", "49%")}</a>'
                   for p in pair]
        rows.append('<p align="center">\n' + '\n'.join(cards) + '\n  <br/>\n' + '\n'.join(sources) + '\n</p>')
    return '\n'.join(rows)


def update_readme():
    path = ROOT / 'README.md'
    s = path.read_text(encoding='utf-8')
    block = '<!-- projects:start -->\n' + readme_projects() + '\n<!-- projects:end -->'
    s, n = re.subn(r'<!-- projects:start -->.*?<!-- projects:end -->', lambda _: block, s, count=1, flags=re.S)
    assert n == 1, 'README.md has no <!-- projects:start --> ... <!-- projects:end --> block'
    path.write_text(s, encoding='utf-8')


# --------------------------------------------------------------------------- #
#  Footer
# --------------------------------------------------------------------------- #
def footer(t):
    W, H = 1000, 134
    wl, amp, cy = 125, 7, 26
    d = f'M-250 {cy}' + ''.join(f'q{wl / 4} {-amp * 2} {wl / 2} 0t{wl / 2} 0' for _ in range(12))
    defs = (sunset('accent', t) +
            f'<linearGradient id="edge" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            f'<stop offset=".2" stop-color="#fff"/><stop offset=".8" stop-color="#fff"/>'
            f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<mask id="waveMask"><path class="wv" d="{d}" fill="none" stroke="#fff" stroke-width="2.2"/></mask>'
            f'<mask id="edgeMask"><rect width="{W}" height="60" fill="url(#edge)"/></mask>')
    css = """.wv{animation:flow 5s linear infinite}
@keyframes flow{to{transform:translateX(-250px)}}
.in{animation:rise .8s ease-out both .2s}"""
    P = PROFILE
    plate_h = 40
    plate, _ = logo_plate(W / 2 - logo_size(plate_h)[0] / 2, 42, plate_h, t)
    body = f"""<g mask="url(#edgeMask)"><rect width="{W}" height="60" fill="url(#accent)" mask="url(#waveMask)"/></g>
<g class="in">
{plate}
<text x="500" y="104" text-anchor="middle" class="sans" font-size="13.5" fill="{t["muted"]}">Designed &amp; built by <tspan fill="{t["text"]}" font-weight="700">{esc(P["name"])}</tspan></text>
<text x="500" y="123" text-anchor="middle" class="mono" font-size="11" fill="{t["dim"]}">{esc(P["website"])}  ·  @{esc(P["github"])}  ·  LinkedIn  ·  Instagram</text>
</g>"""
    return svg(W, H, f'Designed and built by {P["name"]}', body, defs, css)


# --------------------------------------------------------------------------- #
#  GitHub badge (matches the flat "VISITS" counter next to it)
# --------------------------------------------------------------------------- #
OCTICON = ('M12 2C6.48 2 2 6.58 2 12.23c0 4.52 2.87 8.35 6.84 9.7.5.1.68-.22.68-.49 0-.24-.01-.88-.01-1.72-2.78.62-3.37-1.37'
           '-3.37-1.37-.45-1.18-1.11-1.49-1.11-1.49-.91-.64.07-.62.07-.62 1 .07 1.53 1.05 1.53 1.05.9 1.56 2.35 1.11 2.92.85'
           '.09-.66.35-1.11.63-1.37-2.22-.26-4.56-1.14-4.56-5.06 0-1.12.39-2.03 1.03-2.75-.1-.26-.45-1.3.1-2.71 0 0 .84-.27 '
           '2.75 1.05a9.36 9.36 0 0 1 5 0c1.91-1.32 2.75-1.05 2.75-1.05.55 1.41.2 2.45.1 2.71.64.72 1.03 1.63 1.03 2.75 0 '
           '3.93-2.34 4.8-4.57 5.05.36.32.68.94.68 1.9 0 1.37-.01 2.48-.01 2.81 0 .27.18.59.69.49A10.22 10.22 0 0 0 22 '
           '12.23C22 6.58 17.52 2 12 2z')
# icon side / value side. The VISITS counter (komarev.com) can only colour its value side, so README.md
# passes it color=080808 to match BADGE_VALUE; its label side is fixed by the service.
BADGE_ICON_BG, BADGE_GLYPH, BADGE_VALUE = GRAY, LIME, BLACK

BADGE_GLYPHS = {
    'website': (f'<g fill="none" stroke="{BADGE_GLYPH}" stroke-width="2.2"><circle cx="12" cy="12" r="9.5"/>'
                '<path d="M2.5 12h19M12 2.5c2.8 2.6 4.2 5.8 4.2 9.5s-1.4 6.9-4.2 9.5c-2.8-2.6-4.2-5.8-4.2-9.5s1.4-6.9 4.2-9.5z"/></g>'),
    'github': f'<path fill="{BADGE_GLYPH}" d="{OCTICON}"/>',
    'linkedin': (f'<rect x="2" y="2" width="20" height="20" rx="3.5" fill="{BADGE_GLYPH}"/>'
                 f'<rect x="6" y="10" width="3" height="8" fill="{BADGE_ICON_BG}"/>'
                 f'<circle cx="7.5" cy="6.8" r="1.8" fill="{BADGE_ICON_BG}"/>'
                 '<path d="M11.5 10h2.8v1.3c.5-.9 1.6-1.5 2.9-1.5 2.2 0 2.8 1.4 2.8 3.4V18h-3v-4.2c0-1-.3-1.6-1.2-1.6s-1.3.7-1.3 1.6V18h-3z" '
                 f'fill="{BADGE_ICON_BG}"/>'),
    'instagram': (f'<rect x="3" y="3" width="18" height="18" rx="5.5" fill="none" stroke="{BADGE_GLYPH}" stroke-width="2.3"/>'
                  f'<circle cx="12" cy="12" r="4.3" fill="none" stroke="{BADGE_GLYPH}" stroke-width="2.3"/>'
                  f'<circle cx="17.3" cy="6.7" r="1.4" fill="{BADGE_GLYPH}"/>'),
}


def badge(kind, label, value):
    """Flat 20px badge that matches the VISITS counter next to it."""
    lt, vt = len(label) * 6.4, len(value) * 6.3   # text widths, forced with textLength
    lw = 22 + lt + 7 if label else 22               # no label = icon-only left part
    vw = vt + 12
    w = lw + vw
    font = 'DejaVu Sans,Verdana,Geneva,sans-serif'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.1f} 20" width="{w:.1f}" height="20" role="img" aria-label="{label + ': ' if label else ''}{value}">
<title>{label + ': ' if label else ''}{value}</title>
<linearGradient id="s" x2="0" y2="100%"><stop offset="0" stop-color="#bbb" stop-opacity=".1"/><stop offset="1" stop-opacity=".1"/></linearGradient>
<clipPath id="r"><rect width="{w:.1f}" height="20" rx="3" fill="#fff"/></clipPath>
<g clip-path="url(#r)"><rect width="{lw:.1f}" height="20" fill="{BADGE_ICON_BG}"/><rect x="{lw:.1f}" width="{vw:.1f}" height="20" fill="{BADGE_VALUE}"/><rect width="{w:.1f}" height="20" fill="url(#s)"/></g>
<g transform="translate(5 3.5) scale(.54)">{BADGE_GLYPHS[kind]}</g>
<g fill="#fff" font-family="{font}" font-size="11">
{f'<text x="22" y="15" fill="#010101" fill-opacity=".3" textLength="{lt:.1f}">{label}</text><text x="22" y="14" textLength="{lt:.1f}">{label}</text>' if label else ''}
<text x="{lw + 6:.1f}" y="15" fill="#010101" fill-opacity=".3" textLength="{vt:.1f}">{value}</text><text x="{lw + 6:.1f}" y="14" textLength="{vt:.1f}">{value}</text>
</g></svg>
"""


# --------------------------------------------------------------------------- #
#  Live stats card (dark_mode.svg / light_mode.svg) — restyle only
# --------------------------------------------------------------------------- #
def restyle_card(path, t):
    s = path.read_text(encoding='utf-8')
    style = f"""<style>
@font-face {{
src: local('Consolas'), local('Consolas Bold');
font-family: 'ConsolasFallback';
font-display: swap;
-webkit-size-adjust: 109%;
size-adjust: 109%;
}}
.key {{fill: {t['key']}; font-weight: {t['key_weight']};}}
.value {{fill: {t['value']};}}
.addColor {{fill: {t['add']};}}
.delColor {{fill: {t['dele']};}}
.cc {{fill: {t['cc']};}}
text, tspan {{white-space: pre;}}
.sans {{font-family: {SANS};}}
.orbit {{transform-box: view-box; transform-origin: 200px 200px; animation: spin 24s linear infinite;}}
.orbit2 {{transform-box: view-box; transform-origin: 200px 200px; animation: spin 14s linear infinite reverse;}}
.cursor {{animation: blink 1.05s step-end infinite;}}
@keyframes spin {{to {{transform: rotate(360deg);}}}}
@keyframes blink {{0%, 49% {{opacity: 1;}} 50%, 100% {{opacity: 0;}}}}
@media (prefers-reduced-motion: reduce) {{* {{animation: none !important;}}}}
</style>"""
    s, n = re.subn(r'<style>.*?</style>', lambda _: style, s, count=1, flags=re.S)
    assert n == 1, 'style block not found'

    defs = (f'<defs id="card-defs">{glow("cardGlow", t["glow1"], t["glow_op"])}'
            f'{glow("cardGlow2", t["glow2"], t["glow_op"])}{dots_pattern("cardDots", t)}'
            f'<clipPath id="cardClip"><rect width="1005" height="540" rx="18"/></clipPath></defs>')
    background = (f'<g id="card-bg">{defs}<g clip-path="url(#cardClip)"><rect width="1005" height="540" fill="{t["bg"]}"/>'
                  f'<circle cx="200" cy="200" r="260" fill="url(#cardGlow)"/>'
                  f'<circle cx="980" cy="560" r="300" fill="url(#cardGlow2)"/>'
                  f'<rect width="1005" height="540" fill="url(#cardDots)"/></g>'
                  f'<rect x=".5" y=".5" width="1004" height="539" rx="17.5" fill="none" stroke="{t["border"]}"/></g>')
    if '<g id="card-bg">' in s:
        s = re.sub(r'<g id="card-bg">.*?<!--card-bg:end-->', lambda _: background + '<!--card-bg:end-->', s, count=1, flags=re.S)
    else:
        s, n = re.subn(r'<rect width="1005px" height="540px"[^>]*/>', lambda _: background + '<!--card-bg:end-->', s, count=1)
        assert n == 1, 'card background not found'

    P = PROFILE
    plate_h = 58      # wide enough to read, small enough to sit inside the r=112 ring
    plate, _ = logo_plate(200 - logo_size(plate_h)[0] / 2, 200 - plate_h / 2, plate_h, t)
    avatar = (f'<!--avatar:start--><g id="avatar">'
              f'<circle cx="200" cy="200" r="138" fill="none" stroke="{t["border"]}" stroke-width="1.5"/>'
              f'<g class="orbit"><circle cx="200" cy="200" r="138" fill="none" stroke="{t["ink"]}" stroke-width="2" '
              f'stroke-dasharray="2 12" stroke-linecap="round" opacity=".7"/>'
              f'<circle cx="200" cy="62" r="6" fill="{t["brand"]}" stroke="{t["ink"]}" stroke-opacity=".25"/></g>'
              f'<g class="orbit2"><circle cx="200" cy="200" r="112" fill="none" stroke="{t["border"]}" stroke-dasharray="40 14"/>'
              f'<circle cx="312" cy="200" r="4.5" fill="{t["text"]}"/></g>'
              f'{plate}'
              f'<text x="200" y="378" text-anchor="middle" class="sans" font-size="20" font-weight="700" '
              f'fill="{t["text"]}">{esc(P["name"])}</text>'
              f'<text x="200" y="402" text-anchor="middle" class="sans" font-size="14" '
              f'fill="{t["muted"]}">{esc(P["role"])}</text>'
              f'</g><!--avatar:end-->')
    if '<!--avatar:start-->' in s:
        s = re.sub(r'<!--avatar:start-->.*?<!--avatar:end-->', lambda _: avatar, s, count=1, flags=re.S)
    else:
        s, n = re.subn(r'<g>\n<circle cx="200" cy="200" r="122".*?</g>', lambda _: avatar, s, count=1, flags=re.S)
        assert n == 1, 'avatar block not found'

    # plain text colour of the two <text> blocks
    s = re.sub(r'(<text x="(?:390|30)" y="(?:42|456)" fill=")[^"]+(")', rf'\g<1>{t["text"]}\g<2>', s)
    # rebuild the right-hand info block from CARD_ROWS (keeps today.py's uptime value)
    m = re.search(r'<text x="390" y="42"[^>]*>\n.*?\n</text>', s, re.S)
    assert m, 'info block not found'
    uptime = re.search(r'id="uptime_data">([^<]*)<', s).group(1)
    s = s[:m.start()] + card_info(t, uptime) + s[m.end():]
    path.write_text(s, encoding='utf-8')


CARD_WIDTH = 61   # every info line is this many monospace characters wide


def card_info(t, uptime):
    rows = [None] + CARD_ROWS        # first row is the prompt header
    step = min(26, (424 - 42) // (len(rows) - 1))
    lines = []
    for i, row in enumerate(rows):
        y = 42 + i * step
        if i == 0:
            p = PROFILE['prompt']
            lines.append(f'<tspan x="390" y="{y}">{esc(p)}</tspan> ' + '—' * (CARD_WIDTH - len(p) - 1))
        elif row is None:
            lines.append(f'<tspan x="390" y="{y}" class="cc">. </tspan>')
        elif row == 'contact':
            lines.append(f'<tspan x="390" y="{y}">- Contact</tspan> -' + '—' * (CARD_WIDTH - 11))
        else:
            keys, value = row
            el_id = None
            if value is None:
                el_id, value = 'uptime_data', uptime
            used = 2 + len('.'.join(keys)) + 1 + 2 + len(value)
            dots = CARD_WIDTH - used
            assert dots >= 1, f'card line too long: {keys} {value}'
            key_html = '.'.join(f'<tspan class="key">{esc(k)}</tspan>' for k in keys)
            dots_id = f' id="{el_id}_dots"' if el_id else ''
            val_id = f' id="{el_id}"' if el_id else ''
            lines.append(f'<tspan x="390" y="{y}" class="cc">. </tspan>{key_html}:'
                         f'<tspan class="cc"{dots_id}> {"." * dots} </tspan>'
                         f'<tspan class="value"{val_id}>{esc(value)}</tspan>')
    return f'<text x="390" y="42" fill="{t["text"]}">\n' + '\n'.join(lines) + '\n</text>'


# --------------------------------------------------------------------------- #
def main():
    check_projects()
    out = []

    def write(rel, content):
        p = ASSETS / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding='utf-8')
        out.append(str(p.relative_to(ROOT)))

    for theme, t in THEMES.items():
        write(f'hero-{theme}.svg', hero(t, theme))
        for key, (num, title, sub) in HEADERS.items():
            write(f'headers/{key}-{theme}.svg', header(t, num, title, sub))
        write(f'projects-{theme}.svg', projects_banner(t))
        for p in PROJECTS:
            write(f'projects/{p["slug"]}-{theme}.svg', project_card(t, theme, p))
            write(f'projects/{p["slug"]}-source-{theme}.svg', project_source(t, theme, p))
        write(f'build-{theme}.svg', build(t))
        write(f'stack-extra-{theme}.svg', stack_extra(t))
        write(f'automation-{theme}.svg', automation(t))
        write(f'footer-{theme}.svg', footer(t))
        restyle_card(ROOT / f'{theme}_mode.svg', t)
        out.append(f'{theme}_mode.svg (restyled)')
    write('badges/website.svg', badge('website', '', PROFILE['website']))
    write('badges/github.svg', badge('github', '', 'GitHub'))
    write('badges/linkedin.svg', badge('linkedin', '', 'LinkedIn'))
    write('badges/instagram.svg', badge('instagram', '', 'Instagram'))

    # drop cards of projects that were removed from PROJECTS
    built = set(out)
    for old in sorted((ASSETS / 'projects').glob('*.svg')):
        if str(old.relative_to(ROOT)) not in built:
            old.unlink()
            out.append(f'{old.relative_to(ROOT)} (removed)')

    update_readme()
    out.append('README.md (project grid)')
    print('built:', *out, sep='\n  ')


if __name__ == '__main__':
    main()
