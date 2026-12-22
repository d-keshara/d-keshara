"""Builds header-light.svg and header-dark.svg for the GitHub profile README.

Fonts are embedded as base64 so GitHub shows them exactly (images can't load web fonts).
Instrument Serif and Inter Tight are both SIL Open Font License fonts, the same pair as
portfolio.dkezara.com. Run: python assets/build_header.py
"""
import base64
from pathlib import Path

HERE = Path(__file__).parent


def font(name: str) -> str:
    return base64.b64encode((HERE / name).read_bytes()).decode()


SERIF = font("instrument-serif-400.woff2")
SANS = font("inter-tight-var.woff2")

THEMES = {
    "light": {"ink": "#141413", "muted": "#5F5E59", "live": "#1F9D55"},
    "dark": {"ink": "#F2F0EB", "muted": "#A19C92", "live": "#3DDC84"},
}

TEMPLATE = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 690 270" width="690" height="270" role="img" aria-labelledby="t d">
<title id="t">Dhananjana Keshara</title>
<desc id="d">Cybersecurity undergraduate at SLIIT, Sri Lanka. Builds websites and business systems as D. Kezara. Open to software engineering and web development internships.</desc>
<style>
@font-face {{ font-family: "IS"; src: url(data:font/woff2;base64,{serif}) format("woff2"); }}
@font-face {{ font-family: "IT"; font-weight: 100 900; src: url(data:font/woff2;base64,{sans}) format("woff2"); }}
.name {{ font-family: "IS", Georgia, serif; font-size: 92px; fill: {ink}; letter-spacing: -1px; }}
.line {{ font-family: "IT", "Segoe UI", Arial, sans-serif; font-size: 27px; font-weight: 420; fill: {muted}; }}
.status {{ font-family: "IT", "Segoe UI", Arial, sans-serif; font-size: 21px; font-weight: 560; fill: {ink}; }}
.pulse {{ transform-origin: 9px 241px; animation: pulse 2.4s ease-out infinite; }}
@keyframes pulse {{ 0% {{ transform: scale(1); opacity: .55; }} 80%, 100% {{ transform: scale(2.6); opacity: 0; }} }}
@media (prefers-reduced-motion: reduce) {{ .pulse {{ animation: none; opacity: 0; }} }}
</style>
<text class="name" x="0" y="96">Dhananjana Keshara</text>
<text class="line" x="2" y="150">Cybersecurity undergraduate at SLIIT, Sri Lanka.</text>
<text class="line" x="2" y="188">I build websites and business systems as D. Kezara.</text>
<circle class="pulse" cx="9" cy="241" r="6" fill="{live}"/>
<circle cx="9" cy="241" r="6" fill="{live}"/>
<text class="status" x="28" y="248">Open to software engineering and web development internships</text>
</svg>
"""

for theme, colors in THEMES.items():
    svg = TEMPLATE.format(serif=SERIF, sans=SANS, **colors)
    (HERE / f"header-{theme}.svg").write_text(svg, encoding="utf-8")
    print(f"header-{theme}.svg", len(svg) // 1024, "KB")
