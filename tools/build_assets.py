#!/usr/bin/env python3
"""
Builds every animated SVG used by README.md, in a dark and a light version.

Change the text in PROFILE or the colours in THEMES, then run:

    python tools/build_assets.py

It also restyles dark_mode.svg / light_mode.svg (the live stats card that
today.py updates) without touching the numbers today.py writes into it.
"""
import math
import pathlib
import re
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets'

# --------------------------------------------------------------------------- #
#  Content
# --------------------------------------------------------------------------- #
PROFILE = dict(
    name='Chandra Prakash Singh',
    initials='CPS',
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
    'build': ('02', 'What I Build', 'FRONTEND  ·  BACKEND  ·  DEPLOY'),
    'stack': ('03', 'Tech Stack', 'LANGUAGES  ·  FRAMEWORKS  ·  TOOLS'),
    'automation': ('04', 'How This Profile Works', 'GITHUB ACTIONS  ·  PYTHON  ·  SVG'),
}

# --------------------------------------------------------------------------- #
#  Design tokens
# --------------------------------------------------------------------------- #
SANS = "'Segoe UI', Inter, -apple-system, BlinkMacSystemFont, Roboto, 'Helvetica Neue', Arial, sans-serif"
MONO = "'JetBrains Mono', 'Cascadia Code', 'Fira Code', Consolas, 'SF Mono', Menlo, monospace"

BRAND = '#086FFD'

THEMES = {
    'dark': dict(
        bg='#060B16', surface='#0B1322', surface2='#101A2F', border='#1B2A45',
        text='#EEF4FF', muted='#94A3C0', dim='#5F6E8A',
        dots='#FFFFFF', dots_op=0.05,
        g1='#4CC9FF', g2=BRAND, g3='#7B61FF',
        accent='#3D8BFF', type='#4CC9FF',
        glow1=BRAND, glow2='#7B61FF', glow_op=0.32,
        ok='#34D399', chip_bg='#0E1A31', chip_text='#D6E4FF',
        shadow='#000000', shadow_op=0.55,
        # stats card text colours
        key='#4D9BFF', value='#DCE7FF', cc='#33415C', add='#34D399', dele='#F87171',
    ),
    'light': dict(
        bg='#F6F9FF', surface='#FFFFFF', surface2='#EEF4FF', border='#DBE5F6',
        text='#0B1324', muted='#4A5873', dim='#8592AB',
        dots='#0B3A8A', dots_op=0.07,
        g1='#0EA5E9', g2=BRAND, g3='#6D4AFF',
        accent=BRAND, type=BRAND,
        glow1='#7DB4FF', glow2='#A5B4FC', glow_op=0.35,
        ok='#059669', chip_bg='#EAF2FF', chip_text='#0A4BB0',
        shadow='#1E3A8A', shadow_op=0.18,
        key='#0858D6', value='#1E293B', cc='#B5C2D8', add='#059669', dele='#DC2626',
    ),
}

# the code window in the hero stays dark in both themes
CODE = dict(bg='#0A1120', bar='#0F192C', border='#1E2D4A', text='#E6EEFF', kw='#C792EA',
            key='#4CC9FF', str='#A5E3A0', num='#FFB86C', punc='#7A88A8', comment='#55637F',
            cursor='#4CC9FF')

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


def sunset(gid, t, x1='0', y1='0', x2='1', y2='0'):
    return (f'<linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
            f'<stop offset="0" stop-color="{t["g1"]}"/><stop offset=".5" stop-color="{t["g2"]}"/>'
            f'<stop offset="1" stop-color="{t["g3"]}"/></linearGradient>')


def shimmer(gid, t, x1, x2, dur=8):
    """A gradient that keeps sliding sideways (seamless loop)."""
    period = x2 - x1
    return (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="0" x2="{x2}" y2="0" '
            f'spreadMethod="repeat"><stop offset="0" stop-color="{t["g1"]}"/>'
            f'<stop offset=".33" stop-color="{t["g2"]}"/><stop offset=".66" stop-color="{t["g3"]}"/>'
            f'<stop offset="1" stop-color="{t["g1"]}"/>'
            f'<animateTransform attributeName="gradientTransform" type="translate" from="0 0" '
            f'to="{period} 0" dur="{dur}s" repeatCount="indefinite"/></linearGradient>')


def glow(gid, color, op):
    return (f'<radialGradient id="{gid}"><stop offset="0" stop-color="{color}" stop-opacity="{op}"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')


def dots_pattern(pid, t):
    return (f'<pattern id="{pid}" width="22" height="22" patternUnits="userSpaceOnUse">'
            f'<circle cx="2" cy="2" r="1.1" fill="{t["dots"]}" fill-opacity="{t["dots_op"]}"/></pattern>')


def logo_tile(x, y, size, t, gid, font):
    r = size * 0.28
    return (f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="{r:.1f}" fill="url(#{gid})"/>'
            f'<rect x="{x}" y="{y}" width="{size}" height="{size / 2:.1f}" rx="{r:.1f}" fill="#fff" fill-opacity=".12"/>'
            f'<text x="{x + size / 2:.1f}" y="{y + size / 2 + font * 0.36:.1f}" text-anchor="middle" class="sans" '
            f'font-size="{font}" font-weight="800" letter-spacing=".5" fill="#fff">{esc(PROFILE["initials"])}</text>')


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
        sunset('tile', t, '0', '0', '1', '1'), shimmer('nameFill', t, 48, 600, 9),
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
    body.append(f'<g class="in1">{logo_tile(48, 38, 48, t, "tile", 15)}'
                f'<text x="110" y="58" class="mono" font-size="13.5" fill="{t["text"]}">@{esc(P["github"])}</text>'
                f'<text x="110" y="79" class="sans" font-size="13" fill="{t["muted"]}">{esc(P["role"])}  ·  '
                f'<tspan fill="{t["accent"]}">{esc(P["website"])}</tspan></text></g>')
    body.append(f'<g class="in2"><text x="48" y="142" class="sans wave" font-size="22">👋</text>'
                f'<text x="82" y="141" class="sans" font-size="20" fill="{t["muted"]}">Hi there, I\'m</text></g>')
    body.append(f'<g class="in3"><text x="46" y="192" class="sans" font-size="44" font-weight="800" '
                f'letter-spacing="-.5" fill="url(#nameFill)">{esc(P["name"])}</text></g>')

    # typing line
    fs, cw, base = 18, 10.8, 233
    x0 = 48 + 10 * cw
    total, events = typing_frames(P['typing'])
    line = [f'<g class="in4">',
            f'<text x="48" y="{base}" class="mono" font-size="{fs}" fill="{t["accent"]}" textLength="{cw:.1f}" '
            f'lengthAdjust="spacing">&gt;</text>',
            f'<text x="{48 + 2 * cw:.1f}" y="{base}" class="mono" font-size="{fs}" fill="{t["text"]}" '
            f'textLength="{7 * cw:.1f}" lengthAdjust="spacing">I build</text>']
    for i, word in enumerate(P['typing']):
        pairs = [(tm, k * cw) for tm, wi, k in events if wi == i]
        defs.append(f'<clipPath id="tw{i}"><rect x="{x0:.1f}" y="{base - 22}" width="0" height="32">'
                    f'{discrete("width", total, pairs, 0)}</rect></clipPath>')
        line.append(f'<text x="{x0:.1f}" y="{base}" class="mono" font-size="{fs}" font-weight="600" '
                    f'fill="{t["type"]}" textLength="{len(word) * cw:.1f}" lengthAdjust="spacing" '
                    f'clip-path="url(#tw{i})">{esc(word)}</text>')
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
    for k, col in enumerate(('#FF5F57', '#FEBC2E', '#28C840')):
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
    defs = sunset('hl', t) + shimmer('numFill', t, 0, 40, 6) + \
        (f'<linearGradient id="hlFade" x1="0" x2="1"><stop offset="0" stop-color="{t["g1"]}" stop-opacity="0"/>'
         f'<stop offset=".5" stop-color="{t["g2"]}"/><stop offset="1" stop-color="{t["g3"]}" stop-opacity="0"/></linearGradient>')
    css = """.slide{animation:slide 7s linear infinite}
@keyframes slide{from{transform:translateX(-220px)}to{transform:translateX(1000px)}}
.in{animation:rise .7s ease-out both}"""
    body = f"""<g class="in">
<rect x=".5" y="8.5" width="44" height="26" rx="13" fill="{t["surface2"]}" stroke="{t["border"]}"/>
<text x="22.5" y="26" text-anchor="middle" class="mono" font-size="12.5" font-weight="700" fill="url(#numFill)">{num}</text>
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
    defs = [sunset('accent', t), shimmer('bar', t, 0, 318, 5)]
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
             f'<rect x="{x + 22}" y="{y + 24}" width="48" height="48" rx="13" fill="{t["surface2"]}" stroke="{t["border"]}"/>'
             f'{icon(card["icon"], x + 46, y + 48, 1.05, t["accent"])}</g>']
        # small live detail in the top-right corner
        rx, ry = x + cw - 22, y + 40
        if card['tag'] == 'skeleton':
            for k, bw in enumerate((58, 40, 50)):
                g.append(f'<rect class="sk" style="animation-delay:{k * 0.2:.1f}s" x="{rx - bw}" y="{ry - 10 + k * 10}" '
                         f'width="{bw}" height="5" rx="2.5" fill="{t["border"]}"/>')
        elif card['tag'] == 'status':
            g.append(f'<circle class="ping" cx="{rx - 64}" cy="{ry}" r="3.5" fill="{t["ok"]}"/>'
                     f'<circle cx="{rx - 64}" cy="{ry}" r="3.5" fill="{t["ok"]}"/>'
                     f'<text x="{rx}" y="{ry + 4}" text-anchor="end" class="mono" font-size="11.5" fill="{t["ok"]}">200 OK</text>')
        else:
            g.append(f'<rect x="{rx - 70}" y="{ry - 3}" width="70" height="6" rx="3" fill="{t["border"]}"/>'
                     f'<rect class="fill" x="{rx - 70}" y="{ry - 3}" width="70" height="6" rx="3" fill="url(#accent)"/>')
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
    defs = sunset('accent', t)
    body = []
    for label, w in zip(STACK_EXTRA, widths):
        body.append(f'<g><rect x="{x:.1f}" y="7" width="{w:.1f}" height="{ph}" rx="{ph / 2}" fill="{t["chip_bg"]}" '
                    f'stroke="{t["border"]}"/><circle cx="{x + 16:.1f}" cy="{7 + ph / 2}" r="4" fill="url(#accent)"/>'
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
    defs = [sunset('accent', t), f'<radialGradient id="pk"><stop offset="0" stop-color="{t["g1"]}"/>'
            f'<stop offset=".5" stop-color="{t["g2"]}" stop-opacity=".6"/><stop offset="1" stop-color="{t["g2"]}" stop-opacity="0"/></radialGradient>']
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
                     f'<circle cx="{x}" cy="{cy}" r="{r}" fill="none" stroke="{t["accent"]}" stroke-width="2" opacity="0">'
                     f'<animate attributeName="r" dur="{dur}s" repeatCount="indefinite" keyTimes="0;{arrive:.3f};{a2:.3f};1" '
                     f'values="{r};{r};{r + 14};{r + 14}"/>'
                     f'<animate attributeName="opacity" dur="{dur}s" repeatCount="indefinite" keyTimes="0;{arrive:.3f};{a2:.3f};1" '
                     f'values="0;.8;0;0"/></circle>'
                     f'<circle cx="{x}" cy="{cy}" r="{r}" fill="{t["surface2"]}" stroke="{t["border"]}" stroke-width="1.5"/>'
                     f'{icon(ic, x, cy, 1.05, t["accent"])}'
                     f'<text x="{x}" y="{cy + 62}" text-anchor="middle" class="sans" font-size="15" font-weight="700" '
                     f'fill="{t["text"]}">{esc(title)}</text>'
                     f'<text x="{x}" y="{cy + 82}" text-anchor="middle" class="mono" font-size="11" '
                     f'fill="{t["dim"]}">{esc(sub)}</text></g>')
    body.append(f'<circle r="11" fill="url(#pk)"><animateMotion dur="{dur}s" repeatCount="indefinite" '
                f'path="M{x_start} {cy}H{x_end}"/></circle>')
    body.append(f'<circle r="3.5" fill="{t["g1"]}"><animateMotion dur="{dur}s" repeatCount="indefinite" '
                f'path="M{x_start} {cy}H{x_end}"/></circle>')
    return svg(W, H, 'How this profile updates itself every hour', '\n'.join(body), ''.join(defs), css)


# --------------------------------------------------------------------------- #
#  Footer
# --------------------------------------------------------------------------- #
def footer(t):
    W, H = 1000, 134
    wl, amp, cy = 125, 7, 26
    d = f'M-250 {cy}' + ''.join(f'q{wl / 4} {-amp * 2} {wl / 2} 0t{wl / 2} 0' for _ in range(12))
    defs = (sunset('accent', t) + sunset('tile', t, '0', '0', '1', '1') +
            f'<linearGradient id="edge" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            f'<stop offset=".2" stop-color="#fff"/><stop offset=".8" stop-color="#fff"/>'
            f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<mask id="waveMask"><path class="wv" d="{d}" fill="none" stroke="#fff" stroke-width="2.2"/></mask>'
            f'<mask id="edgeMask"><rect width="{W}" height="60" fill="url(#edge)"/></mask>')
    css = """.wv{animation:flow 5s linear infinite}
@keyframes flow{to{transform:translateX(-250px)}}
.in{animation:rise .8s ease-out both .2s}"""
    P = PROFILE
    body = f"""<g mask="url(#edgeMask)"><rect width="{W}" height="60" fill="url(#accent)" mask="url(#waveMask)"/></g>
<g class="in">
{logo_tile(484, 46, 32, t, 'tile', 10.5)}
<text x="500" y="102" text-anchor="middle" class="sans" font-size="13.5" fill="{t["muted"]}">Designed &amp; built by <tspan fill="{t["text"]}" font-weight="700">{esc(P["name"])}</tspan></text>
<text x="500" y="121" text-anchor="middle" class="mono" font-size="11" fill="{t["dim"]}">{esc(P["website"])}  ·  @{esc(P["github"])}  ·  LinkedIn  ·  Instagram</text>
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
BADGE_COLOR = BRAND

BADGE_GLYPHS = {
    'website': ('<g fill="none" stroke="#fff" stroke-width="2.2"><circle cx="12" cy="12" r="9.5"/>'
                '<path d="M2.5 12h19M12 2.5c2.8 2.6 4.2 5.8 4.2 9.5s-1.4 6.9-4.2 9.5c-2.8-2.6-4.2-5.8-4.2-9.5s1.4-6.9 4.2-9.5z"/></g>'),
    'github': f'<path fill="#fff" d="{OCTICON}"/>',
    'linkedin': ('<rect x="2" y="2" width="20" height="20" rx="3.5" fill="#fff"/>'
                 '<rect x="6" y="10" width="3" height="8" fill="#555"/><circle cx="7.5" cy="6.8" r="1.8" fill="#555"/>'
                 '<path d="M11.5 10h2.8v1.3c.5-.9 1.6-1.5 2.9-1.5 2.2 0 2.8 1.4 2.8 3.4V18h-3v-4.2c0-1-.3-1.6-1.2-1.6s-1.3.7-1.3 1.6V18h-3z" fill="#555"/>'),
    'instagram': ('<rect x="3" y="3" width="18" height="18" rx="5.5" fill="none" stroke="#fff" stroke-width="2.3"/>'
                  '<circle cx="12" cy="12" r="4.3" fill="none" stroke="#fff" stroke-width="2.3"/>'
                  '<circle cx="17.3" cy="6.7" r="1.4" fill="#fff"/>'),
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
<g clip-path="url(#r)"><rect width="{lw:.1f}" height="20" fill="#555"/><rect x="{lw:.1f}" width="{vw:.1f}" height="20" fill="{BADGE_COLOR}"/><rect width="{w:.1f}" height="20" fill="url(#s)"/></g>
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
.key {{fill: {t['key']};}}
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

    defs = (f'<defs id="card-defs">{sunset("cardTile", t, "0", "0", "1", "1")}{glow("cardGlow", t["glow1"], t["glow_op"])}'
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
    avatar = (f'<!--avatar:start--><g id="avatar">'
              f'<circle cx="200" cy="200" r="138" fill="none" stroke="{t["border"]}" stroke-width="1.5"/>'
              f'<g class="orbit"><circle cx="200" cy="200" r="138" fill="none" stroke="{t["g2"]}" stroke-width="2" '
              f'stroke-dasharray="2 12" stroke-linecap="round" opacity=".7"/>'
              f'<circle cx="200" cy="62" r="6" fill="{t["g1"]}"/></g>'
              f'<g class="orbit2"><circle cx="200" cy="200" r="112" fill="none" stroke="{t["border"]}" stroke-dasharray="40 14"/>'
              f'<circle cx="312" cy="200" r="4.5" fill="{t["g3"]}"/></g>'
              f'<rect x="122" y="122" width="156" height="156" rx="42" fill="url(#cardTile)"/>'
              f'<rect x="122" y="122" width="156" height="78" rx="42" fill="#fff" fill-opacity=".12"/>'
              f'<text x="200" y="220" text-anchor="middle" class="sans" font-size="54" font-weight="800" '
              f'letter-spacing="1" fill="#fff">{esc(P["initials"])}</text>'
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
    print('built:', *out, sep='\n  ')


if __name__ == '__main__':
    main()
