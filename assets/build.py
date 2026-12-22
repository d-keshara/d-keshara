"""Builds the SVG cards for the profile README.

Card style inspired by readme-aura (github.com/collectioneur/readme-aura, MIT): dark rounded
cards with slow-drifting light behind them. Written from scratch in Python, recoloured to the
D. Kezara blues, with a radar sweep for WebWarden.

Font: Archivo (SIL Open Font License), subset per card and embedded as base64, because README
images can't load web fonts. Run from the repo root: python assets/build.py
"""
import base64
import io
import math
import random
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
FONTS = HERE / "fonts"

BG = "#07080C"
EDGE = "rgba(96,128,255,0.20)"
WHITE = "#F4F6FF"
SOFT = "#A9B4D4"
ICE = "#9DB8FF"
CHIP_BG = "rgba(61,99,255,0.13)"
CHIP_EDGE = "rgba(120,148,255,0.34)"
CHIP_TEXT = "#D3DCFF"

# Aura colours: cobalt, electric blue, indigo, cyan, ice.
AURA = [
    (61, 99, 255, 0.55),
    (47, 123, 245, 0.45),
    (79, 70, 229, 0.42),
    (34, 211, 238, 0.26),
    (147, 197, 253, 0.20),
]


# ---------- fonts and text ----------

def embed(font_file: str, text: str) -> str:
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


def width(text: str, size: float, font_file: str = "archivo-text.woff2", bold: float = 1.0) -> float:
    font = TTFont(FONTS / font_file)
    cmap, hmtx = font.getBestCmap(), font["hmtx"]
    return sum(hmtx[cmap[ord(c)]][0] for c in text) * size / font["head"].unitsPerEm * bold


def fonts(text: str, wide: str = "") -> str:
    css = [f'@font-face {{ font-family: "AT"; font-weight: 400 700; src: url(data:font/woff2;base64,{embed("archivo-text.woff2", text)}) format("woff2"); }}']
    if wide:
        css.append(f'@font-face {{ font-family: "AW"; font-weight: 500 800; src: url(data:font/woff2;base64,{embed("archivo-wide.woff2", wide)}) format("woff2"); }}')
    return "\n".join(css)


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")


BASE_CSS = """
.t { font-family: "AT", "Segoe UI", Arial, sans-serif; }
.w { font-family: "AW", "Segoe UI", Arial, sans-serif; font-weight: 800; }
@keyframes drift { 0%, 100% { transform: translate(0, 0); } 50% { transform: translate(var(--dx), var(--dy)); } }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }
"""


# ---------- building blocks ----------

def aura(w: int, h: int, seed: int, count: int = 6) -> tuple[str, str]:
    """Drifting radial glows rising from the bottom edge. Returns (defs, shapes)."""
    rnd = random.Random(seed)
    defs, shapes = [], []
    for i in range(count):
        r, g, b, a = AURA[(i + seed) % len(AURA)]
        gid = f"a{seed}_{i}"
        defs.append(
            f'<radialGradient id="{gid}"><stop offset="0" stop-color="rgb({r},{g},{b})" stop-opacity="{a}"/>'
            f'<stop offset=".45" stop-color="rgb({r},{g},{b})" stop-opacity="{a * 0.4:.2f}"/>'
            f'<stop offset=".72" stop-color="rgb({r},{g},{b})" stop-opacity="0"/></radialGradient>'
        )
        cx = rnd.uniform(0.05, 0.95) * w
        cy = h * rnd.uniform(0.85, 1.25)
        rx = rnd.uniform(0.22, 0.38) * w
        ry = rnd.uniform(0.55, 0.95) * h
        dx = rnd.choice([-1, 1]) * rnd.uniform(0.12, 0.30) * w
        dy = rnd.uniform(-0.08, 0.08) * h
        dur = rnd.uniform(9, 16)
        shapes.append(
            f'<ellipse cx="{cx:.0f}" cy="{cy:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="url(#{gid})" '
            f'style="--dx:{dx:.0f}px;--dy:{dy:.0f}px;animation:drift {dur:.1f}s ease-in-out {-rnd.uniform(0, dur):.1f}s infinite"/>'
        )
    return "".join(defs), "".join(shapes)


def chips(items: list[str], x: float, y: float, size: float = 15, gap: float = 8, max_x: float = 10_000) -> tuple[str, float]:
    """Pill chips laid out left to right, wrapping at max_x. Returns (svg, bottom y)."""
    out, cx, cy, h = [], x, y, size * 2.05
    for it in items:
        w = width(it, size, bold=1.05) + size * 1.7
        if cx + w > max_x:
            cx, cy = x, cy + h + gap
        out.append(
            f'<rect x="{cx:.0f}" y="{cy:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{h / 2:.0f}" fill="{CHIP_BG}" stroke="{CHIP_EDGE}"/>'
            f'<text class="t" x="{cx + w / 2:.0f}" y="{cy + h / 2 + size * 0.36:.0f}" text-anchor="middle" font-size="{size}" font-weight="600" fill="{CHIP_TEXT}">{esc(it)}</text>'
        )
        cx += w + gap
    return "".join(out), cy + h


def card(w: int, h: int, label: str, body: str, defs: str = "", glow: str = "", css: str = "", font_css: str = "") -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(label)}">
<defs><clipPath id="c"><rect width="{w}" height="{h}" rx="22"/></clipPath>{defs}</defs>
<style>{font_css}{BASE_CSS}{css}</style>
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{BG}"/>{glow}</g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="21.5" fill="none" stroke="{EDGE}"/>
{body}
</svg>
"""


# ---------- cards ----------

def hero() -> str:
    W, H = 1000, 270
    name = "Dhananjana Keshara"
    line = "Cybersecurity student at SLIIT. Founder of D. Kezara."
    tags = ["Application security", "Full-stack", "Business systems", "Sri Lanka"]
    photo = base64.b64encode((HERE / "avatar.jpg").read_bytes()).decode()
    d, g = aura(W, H, seed=3, count=8)
    tag_svg, _ = chips(tags, 236, 168, size=15)
    css = """
.ring { transform-origin: 124px 135px; animation: spin 10s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
"""
    body = f"""
<defs>
<linearGradient id="ringg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3D63FF"/><stop offset=".55" stop-color="#22D3EE"/><stop offset="1" stop-color="#3D63FF" stop-opacity=".1"/></linearGradient>
<clipPath id="av"><circle cx="124" cy="135" r="62"/></clipPath>
</defs>
<circle class="ring" cx="124" cy="135" r="70" fill="none" stroke="url(#ringg)" stroke-width="4"/>
<image href="data:image/jpeg;base64,{photo}" x="62" y="73" width="124" height="124" clip-path="url(#av)"/>
<text class="w" x="234" y="112" font-size="46" fill="{WHITE}" letter-spacing="-1">{esc(name)}</text>
<text class="t" x="236" y="146" font-size="19" fill="{SOFT}">{esc(line)}</text>
{tag_svg}
"""
    return card(W, H, f"{name}. {line}", body, d, g, css, fonts(line + "".join(tags), name))


def webwarden() -> str:
    W, H = 640, 320
    title, kicker = "WebWarden", "Now building"
    lines = ["A website security scanner that finds", "problems and explains every fix."]
    tags = ["Python", "FastAPI", "Playwright"]
    d, g = aura(W, H, seed=11, count=5)
    tag_svg, _ = chips(tags, 40, 214, size=14)
    cx, cy, r = 500, 160, 112
    rings = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r * k:.0f}" fill="none" stroke="rgba(120,148,255,.22)"/>' for k in (0.33, 0.66, 1))
    cross = f'<path d="M{cx - r},{cy} H{cx + r} M{cx},{cy - r} V{cy + r}" stroke="rgba(120,148,255,.16)"/>'
    # Blips light up as the sweep (4 s per turn, clockwise from 12 o'clock) passes their angle.
    blips = []
    for ang, dist in ((40, 0.72), (155, 0.45), (250, 0.85), (310, 0.55)):
        bx = cx + math.sin(math.radians(ang)) * r * dist
        by = cy - math.cos(math.radians(ang)) * r * dist
        blips.append(f'<circle class="blip" cx="{bx:.0f}" cy="{by:.0f}" r="4.5" fill="#7FA2FF" style="animation-delay:{4 * ang / 360:.2f}s"/>')
    css = f"""
.sweep {{ transform-origin: {cx}px {cy}px; animation: spin 4s linear infinite; }}
.blip {{ opacity: 0; animation: blip 4s linear infinite; }}
@keyframes spin {{ to {{ transform: rotate(360deg); }} }}
@keyframes blip {{ 0% {{ opacity: 1; }} 60% {{ opacity: .15; }} 100% {{ opacity: 0; }} }}
"""
    body = f"""
<defs>
<linearGradient id="sw" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3D63FF" stop-opacity="0"/><stop offset="1" stop-color="#3D63FF" stop-opacity=".55"/></linearGradient>
<clipPath id="disc"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>
</defs>
{rings}{cross}
<g clip-path="url(#disc)"><path class="sweep" d="M{cx},{cy} L{cx - r},{cy - r * 1.2} L{cx},{cy - r * 1.2} Z" fill="url(#sw)"/></g>
<path class="sweep" d="M{cx},{cy} V{cy - r}" stroke="#7FA2FF" stroke-width="2"/>
{''.join(blips)}
<text class="t" x="40" y="62" font-size="16" fill="{SOFT}">{esc(kicker)}</text>
<text class="w" x="38" y="112" font-size="42" fill="{WHITE}" letter-spacing="-.5">{esc(title)}</text>
<text class="t" x="40" y="156" font-size="18" fill="{SOFT}">{esc(lines[0])}</text>
<text class="t" x="40" y="182" font-size="18" fill="{SOFT}">{esc(lines[1])}</text>
{tag_svg}
"""
    return card(W, H, f"{title}: {' '.join(lines)}", body, d, g, css, fonts(kicker + "".join(lines) + "".join(tags), title))


def studio() -> str:
    W, H = 340, 320
    kicker, title = "My studio", "D. Kezara"
    lines = ["Websites and business", "systems for Sri Lankan", "businesses."]
    link = "dkezara.com"
    d, g = aura(W, H, seed=7, count=4)
    body = f"""
<text class="t" x="36" y="62" font-size="16" fill="{SOFT}">{esc(kicker)}</text>
<text class="w" x="34" y="112" font-size="38" fill="{WHITE}" letter-spacing="-.5">{esc(title)}</text>
{''.join(f'<text class="t" x="36" y="{156 + i * 26}" font-size="18" fill="{SOFT}">{esc(l)}</text>' for i, l in enumerate(lines))}
<text class="t" x="36" y="278" font-size="17" font-weight="700" fill="{ICE}">{esc(link)}</text>
"""
    return card(W, H, f"{title}: {' '.join(lines)}", body, d, g, "", fonts(kicker + "".join(lines) + link, title))


PROJECTS = [
    ("fitlife", 21, "Gym system", "FitLife Club", ["Website and management system for the", "owner, front desk, trainers and members."], ["TypeScript", "Supabase"], "Live demo"),
    ("threads", 23, "Online shop", "Lanka Threads", ["Clothing shop with checkout, order", "tracking and a full back office."], ["TypeScript", "Supabase"], "Live demo"),
    ("autocare", 29, "SLIIT group project", "AutoCare", ["Vehicle service and fuel station", "management system."], ["Java", "Spring Boot", "Next.js"], "Live app"),
    ("velora", 31, "Salon booking", "Velora", ["Salon website with live online", "booking and an owner dashboard."], ["JavaScript", "Vite"], "Live demo"),
]


def project(seed: int, kind: str, title: str, lines: list[str], tags: list[str], action: str) -> str:
    W, H = 490, 260
    d, g = aura(W, H, seed=seed, count=4)
    tag_svg, _ = chips(tags, 34, 196, size=13)
    body = f"""
<text class="t" x="34" y="52" font-size="15" fill="{SOFT}">{esc(kind)}</text>
<text class="w" x="33" y="96" font-size="32" fill="{WHITE}" letter-spacing="-.5">{esc(title)}</text>
<text class="t" x="34" y="138" font-size="16.5" fill="{SOFT}">{esc(lines[0])}</text>
<text class="t" x="34" y="162" font-size="16.5" fill="{SOFT}">{esc(lines[1])}</text>
{tag_svg}
<text class="t" x="{W - 34}" y="219" text-anchor="end" font-size="15" font-weight="700" fill="{ICE}">{esc(action)}</text>
"""
    return card(W, H, f"{title}: {' '.join(lines)}", body, d, g, "", fonts(kind + "".join(lines) + "".join(tags) + action, title))


STACK = ["Python", "Java", "TypeScript", "JavaScript", "SQL", "Spring Boot", "FastAPI", "React", "Next.js",
         "Astro", "Playwright", "PostgreSQL", "MySQL", "Supabase", "Firebase", "Redis", "Cloudflare",
         "Docker", "GitHub Actions", "Netlify"]


def stack() -> str:
    W, H = 1000, 220
    d, g = aura(W, H, seed=17, count=7)
    tag_svg, _ = chips(STACK, 40, 84, size=15, gap=10, max_x=W - 40)
    body = f"""
<text class="t" x="40" y="58" font-size="16" fill="{SOFT}">Tools I build with</text>
{tag_svg}
"""
    return card(W, H, "Tools: " + ", ".join(STACK), body, d, g, "", fonts("Tools I build with" + "".join(STACK)))


ICONS = {
    "globe": '<circle cx="0" cy="0" r="9" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M-9,0 H9 M0,-9 C-5,-4 -5,4 0,9 C5,4 5,-4 0,-9" fill="none" stroke="currentColor" stroke-width="1.6"/>',
    "in": '<rect x="-9" y="-9" width="18" height="18" rx="4" fill="currentColor"/><path d="M-5,-1 V5 M-5,-4.5 V-4 M-1,5 V-1 M-1,1.5 C-1,-1 4,-2 4,1.5 V5" stroke="#07080C" stroke-width="2.2" stroke-linecap="round" fill="none"/>',
    "mail": '<rect x="-9.5" y="-7" width="19" height="14" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M-9,-5.5 L0,1.5 L9,-5.5" fill="none" stroke="currentColor" stroke-width="1.8"/>',
    "studio": '<path d="M0,-9.5 L8.5,-5 V5 L0,9.5 L-8.5,5 V-5 Z" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M-3.5,-3.5 V3.5 M-3.5,-3.5 H0.5 C4,-3.5 4,3.5 0.5,3.5 H-3.5" fill="none" stroke="currentColor" stroke-width="1.6"/>',
}


def pill(text: str, icon: str) -> str:
    size = 16
    W, H = int(width(text, size, bold=1.06) + 82), 54
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(text)}">
<defs><linearGradient id="pg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3D63FF" stop-opacity=".22"/><stop offset="1" stop-color="#22D3EE" stop-opacity=".10"/></linearGradient></defs>
<style>{fonts(text)}{BASE_CSS}</style>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="{(H - 1) / 2}" fill="{BG}"/>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="{(H - 1) / 2}" fill="url(#pg)" stroke="{CHIP_EDGE}"/>
<g transform="translate(32,27)" color="{CHIP_TEXT}">{ICONS[icon]}</g>
<text class="t" x="54" y="{H / 2 + 6}" font-size="{size}" font-weight="600" fill="{WHITE}">{esc(text)}</text>
</svg>
"""


LINKS = [("Portfolio", "globe"), ("LinkedIn", "in"), ("Email", "mail"), ("D. Kezara", "studio")]


def write(name: str, svg: str) -> None:
    (HERE / name).write_text(svg, encoding="utf-8")
    print(f"{name:24} {len(svg) // 1024} KB")


if __name__ == "__main__":
    write("hero.svg", hero())
    write("webwarden.svg", webwarden())
    write("studio.svg", studio())
    for slug, seed, kind, title, lines, tags, action in PROJECTS:
        write(f"project-{slug}.svg", project(seed, kind, title, lines, tags, action))
    write("stack.svg", stack())
    for text, icon in LINKS:
        write(f"link-{icon}.svg", pill(text, icon))
