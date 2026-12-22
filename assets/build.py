"""Builds every SVG panel used by the profile README.

Fonts: Archivo (SIL Open Font License), cut into three static/variable instances and
subset to the characters each panel uses, then embedded as base64 (README images can't
load web fonts). Run from the repo root: python assets/build.py
"""
import base64
import io
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
FONTS = HERE / "fonts"

CARBON = "#090B0F"
GRID = "#1A1F27"
BONE = "#ECE8E1"
STEEL = "#7D8794"
COBALT = "#3D63FF"


# ---------- fonts ----------

def embed(font_file: str, text: str) -> str:
    """Subset a font to the given text and return it base64-encoded as woff2."""
    font = TTFont(FONTS / font_file)
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["kern", "liga"]
    sub = subset.Subsetter(opts)
    sub.populate(text=text + " ")
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


def advance(font_file: str, text: str, size: float) -> float:
    """Width of text in px at the font's default instance (good enough for layout)."""
    font = TTFont(FONTS / font_file)
    cmap, hmtx = font.getBestCmap(), font["hmtx"]
    upm = font["head"].unitsPerEm
    return sum(hmtx[cmap[ord(c)]][0] for c in text) * size / upm


def font_css(display: str, body: str, wide: str = "") -> str:
    css = [
        f'@font-face {{ font-family: "AD"; src: url(data:font/woff2;base64,{embed("archivo-display.woff2", display)}) format("woff2"); }}',
        f'@font-face {{ font-family: "AT"; font-weight: 400 700; src: url(data:font/woff2;base64,{embed("archivo-text.woff2", body)}) format("woff2"); }}',
    ]
    if wide:
        css.append(f'@font-face {{ font-family: "AW"; font-weight: 500 800; src: url(data:font/woff2;base64,{embed("archivo-wide.woff2", wide)}) format("woff2"); }}')
    return "\n".join(css)


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;")


def brackets(w: int, h: int, inset: int = 22, arm: int = 30, cls: str = "") -> str:
    """Targeting-frame corners."""
    i, a = inset, arm
    paths = [
        f"M{i},{i + a} V{i} H{i + a}",
        f"M{w - i - a},{i} H{w - i} V{i + a}",
        f"M{w - i},{h - i - a} V{h - i} H{w - i - a}",
        f"M{i + a},{h - i} H{i} V{h - i - a}",
    ]
    d = " ".join(paths)
    return f'<path class="{cls}" d="{d}" fill="none" stroke="{COBALT}" stroke-width="3" stroke-linecap="square"/>'


def grid(w: int, h: int, step: int = 40) -> str:
    lines = [f'<path d="M{x},0 V{h}"/>' for x in range(step, w, step)]
    lines += [f'<path d="M0,{y} H{w}"/>' for y in range(step, h, step)]
    return f'<g stroke="{GRID}" stroke-width="1" opacity=".55">{"".join(lines)}</g>'


# ---------- header ----------

def header() -> str:
    W, H = 1280, 630
    first, last = "DHANANJANA", "KESHARA"
    name_size = 186
    tag = ["Builder learning to", "think like an attacker."]
    rows = [
        ("Studying", "Cybersecurity", "at SLIIT, Sri Lanka"),
        ("Running", "D. Kezara", "web and systems studio"),
        ("Shipped", "9 projects", "4 with live demos"),
        ("Building", "WebWarden", "website security scanner"),
    ]
    body_text = "".join(tag) + "".join("".join(r) for r in rows)
    css_fonts = font_css(first + last, body_text)

    x0 = 64
    y1, y2 = 228, 398
    last_w = advance("archivo-display.woff2", last, name_size)
    tag_x = x0 + last_w + 44
    col_w = (W - 2 * x0) / 4

    row_svg = []
    for i, (label, value, detail) in enumerate(rows):
        x = x0 + i * col_w
        row_svg.append(
            f'<g class="row" style="animation-delay:{1.45 + i * 0.06:.2f}s">'
            f'<text class="label" x="{x:.0f}" y="490">{esc(label)}</text>'
            f'<text class="value" x="{x:.0f}" y="526">{esc(value)}</text>'
            f'<text class="detail" x="{x:.0f}" y="554">{esc(detail)}</text></g>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">Dhananjana Keshara</title>
<desc id="d">Builder learning to think like an attacker. Studying cybersecurity at SLIIT, Sri Lanka. Running D. Kezara, a web and systems studio. 9 projects shipped, 4 with live demos. Building WebWarden, a website security scanner.</desc>
<defs>
<linearGradient id="glow" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{COBALT}" stop-opacity="0"/><stop offset="1" stop-color="{COBALT}" stop-opacity=".28"/></linearGradient>
<mask id="reveal"><rect class="sweep-mask" x="0" y="0" width="{W}" height="{H}" fill="#fff"/></mask>
</defs>
<style>
{css_fonts}
.name {{ font-family: "AD", "Arial Narrow", Impact, sans-serif; font-size: {name_size}px; fill: {BONE}; letter-spacing: -2px; }}
.tag {{ font-family: "AT", "Segoe UI", Arial, sans-serif; font-size: 30px; font-weight: 600; fill: {BONE}; }}
.label {{ font-family: "AT", "Segoe UI", Arial, sans-serif; font-size: 17px; font-weight: 400; fill: {STEEL}; }}
.value {{ font-family: "AT", "Segoe UI", Arial, sans-serif; font-size: 27px; font-weight: 700; fill: {BONE}; }}
.detail {{ font-family: "AT", "Segoe UI", Arial, sans-serif; font-size: 17px; font-weight: 400; fill: {STEEL}; }}
/* One sequence: the frame locks on, a beam sweeps down revealing the name, details land as it passes. */
.frame {{ transform-origin: 640px 315px; animation: lock .5s cubic-bezier(.2,.8,.2,1) both; }}
.sweep-mask {{ transform-origin: 0 0; animation: grow 1.5s linear .25s both; }}
.beam {{ animation: beam 1.5s linear .25s both; }}
.tagline {{ animation: land .5s cubic-bezier(.2,.8,.2,1) 1.1s both; }}
.rule {{ transform-origin: {x0}px 0; animation: draw .6s cubic-bezier(.65,0,.35,1) 1.3s both; }}
.row {{ animation: land .5s cubic-bezier(.2,.8,.2,1) both; }}
.watch {{ animation: watch 9s linear 3.5s infinite; opacity: 0; }}
@keyframes lock {{ from {{ opacity: 0; transform: scale(1.04); }} to {{ opacity: 1; transform: none; }} }}
@keyframes grow {{ from {{ transform: scaleY(0); }} to {{ transform: scaleY(1); }} }}
@keyframes beam {{ 0% {{ transform: translateY(0); opacity: 1; }} 90% {{ opacity: 1; }} 100% {{ transform: translateY({H}px); opacity: 0; }} }}
@keyframes land {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: none; }} }}
@keyframes draw {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
@keyframes watch {{ 0% {{ transform: translateY(0); opacity: 0; }} 3% {{ opacity: .5; }} 22% {{ transform: translateY({H}px); opacity: .5; }} 23%, 100% {{ transform: translateY({H}px); opacity: 0; }} }}
@media (prefers-reduced-motion: reduce) {{ .frame, .sweep-mask, .tagline, .rule, .row {{ animation: none; }} .beam, .watch {{ display: none; }} }}
</style>
<rect width="{W}" height="{H}" fill="{CARBON}"/>
{grid(W, H)}
<g class="frame">{brackets(W, H)}</g>
<g mask="url(#reveal)">
<text class="name" x="{x0 - 6}" y="{y1}">{first}</text>
<text class="name" x="{x0 - 6}" y="{y2}">{last}</text>
</g>
<g class="tagline">
<text class="tag" x="{tag_x:.0f}" y="{y2 - 52}">{esc(tag[0])}</text>
<text class="tag" x="{tag_x:.0f}" y="{y2 - 12}">{esc(tag[1])}</text>
</g>
<rect class="rule" x="{x0}" y="440" width="{W - 2 * x0}" height="1.5" fill="{STEEL}" opacity=".45"/>
{"".join(row_svg)}
<g class="beam"><rect x="0" y="-90" width="{W}" height="90" fill="url(#glow)"/><rect x="0" y="-2" width="{W}" height="2" fill="{COBALT}"/></g>
<g class="watch"><rect x="0" y="-60" width="{W}" height="60" fill="url(#glow)"/><rect x="0" y="-1" width="{W}" height="1.5" fill="{COBALT}"/></g>
</svg>
"""


# ---------- project panels ----------

PROJECTS = [
    ("webwarden", "Security tool", "WEBWARDEN", ["Scans a website for security problems", "and bugs, then explains every fix."], "Python  /  FastAPI  /  Playwright", "Read the overview"),
    ("fitlife", "Gym system", "FITLIFE CLUB", ["Website and management system for the", "owner, front desk, trainers and members."], "TypeScript  /  Supabase", "Open live demo"),
    ("threads", "Online shop", "LANKA THREADS", ["Clothing shop with checkout, order", "tracking and a full back office."], "TypeScript  /  Supabase", "Open live demo"),
    ("autocare", "Group project, SLIIT", "AUTOCARE", ["Vehicle service and fuel station", "management for a six-person team."], "Java  /  Spring Boot  /  Next.js", "Open live app"),
]


def panel(kind: str, title: str, lines: list[str], stack: str, action: str) -> str:
    W, H = 640, 340
    body = kind + "".join(lines) + stack + action
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(title.title())}: {esc(' '.join(lines))}">
<style>
{font_css(title, body)}
.kind {{ font-family: "AT", "Segoe UI", Arial, sans-serif; font-size: 18px; font-weight: 400; fill: {STEEL}; }}
.title {{ font-family: "AD", "Arial Narrow", Impact, sans-serif; font-size: 84px; fill: {BONE}; letter-spacing: -1px; }}
.line {{ font-family: "AT", "Segoe UI", Arial, sans-serif; font-size: 21px; font-weight: 400; fill: #B9BDC4; }}
.stack {{ font-family: "AT", "Segoe UI", Arial, sans-serif; font-size: 16px; font-weight: 600; fill: {STEEL}; }}
.action {{ font-family: "AT", "Segoe UI", Arial, sans-serif; font-size: 18px; font-weight: 700; fill: {COBALT}; }}
</style>
<rect width="{W}" height="{H}" fill="{CARBON}"/>
{grid(W, H)}
{brackets(W, H, inset=16, arm=22)}
<text class="kind" x="44" y="72">{esc(kind)}</text>
<text class="title" x="40" y="156">{esc(title)}</text>
<text class="line" x="44" y="204">{esc(lines[0])}</text>
<text class="line" x="44" y="234">{esc(lines[1])}</text>
<rect x="44" y="262" width="{W - 88}" height="1" fill="{STEEL}" opacity=".35"/>
<text class="stack" x="44" y="296">{esc(stack)}</text>
<text class="action" x="{W - 44}" y="296" text-anchor="end">{esc(action)}</text>
</svg>
"""


# ---------- stack ----------

STACK = [
    ("Languages", ["Python", "Java", "TypeScript", "JavaScript", "SQL"]),
    ("Frameworks", ["Spring Boot", "FastAPI", "React, Next.js", "Astro", "Playwright"]),
    ("Data", ["PostgreSQL", "MySQL", "Supabase", "Firebase", "Redis"]),
    ("Ship", ["Cloudflare", "Docker", "GitHub Actions", "Git", "Netlify"]),
]


def stack() -> str:
    W, H = 1280, 330
    text = "".join(h + "".join(items) for h, items in STACK)
    col = (W - 128) / 4
    cols = []
    for i, (head, items) in enumerate(STACK):
        x = 64 + i * col
        cols.append(f'<text class="head" x="{x:.0f}" y="84">{esc(head)}</text>')
        cols += [f'<text class="item" x="{x:.0f}" y="{132 + j * 38}">{esc(it)}</text>' for j, it in enumerate(items)]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Tools: {esc('; '.join(h + ': ' + ', '.join(i) for h, i in STACK))}">
<style>
{font_css("", text)}
.head {{ font-family: "AT", "Segoe UI", Arial, sans-serif; font-size: 18px; font-weight: 400; fill: {STEEL}; }}
.item {{ font-family: "AT", "Segoe UI", Arial, sans-serif; font-size: 25px; font-weight: 600; fill: {BONE}; }}
</style>
<rect width="{W}" height="{H}" fill="{CARBON}"/>
{grid(W, H)}
{brackets(W, H, inset=16, arm=22)}
<rect x="64" y="100" width="{W - 128}" height="1" fill="{STEEL}" opacity=".35"/>
{"".join(cols)}
</svg>
"""


def write(name: str, svg: str) -> None:
    (HERE / name).write_text(svg, encoding="utf-8")
    print(f"{name:22} {len(svg) // 1024} KB")


if __name__ == "__main__":
    write("header.svg", header())
    for slug, kind, title, lines, stk, action in PROJECTS:
        write(f"project-{slug}.svg", panel(kind, title, lines, stk, action))
    write("stack.svg", stack())
