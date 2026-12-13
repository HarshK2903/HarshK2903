"""Shared SVG primitives. Each image owns its fonts, palette and motion rules."""

import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILE = json.loads((ROOT / "config/profile.json").read_text())
ICONS = json.loads((ROOT / "config/icons.json").read_text())
THEMES = {
    "dark": "0D1117 F0F6FC C4CDDC 303E55 63E8F9 81ADFF B69CFF 101A2B 0B152B 172D59 261E54",
    "light": "FFFFFF 101B33 394960 CFDDED 006F90 2056C5 673EC3 F9FBFF F4F8FF DFEDFF E8E2FF",
}


def palette(theme):
    return dict(
        zip(
            "bg fg body edge cyan blue violet card hero sea sky".split(),
            ["#" + h for h in THEMES[theme].split()],
            strict=True,
        )
    )


def text(x, y, label, size, color, weight=400, mono=False, anchor="start"):
    family = (
        "SFMono-Regular,Consolas,Liberation Mono,monospace"
        if mono
        else "Arial,Liberation Sans,sans-serif"
    )
    return (
        f'<text x="{x}" y="{y}" fill="{color}" font-family="{family}" font-size="{size}" '
        f'font-weight="{weight}" text-anchor="{anchor}">{escape(label)}</text>'
    )


def path(d, stroke, width=1, extra=""):
    return f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{width}" {extra}/>'


def dot(x, y, radius, color, opacity=1):
    return f'<circle cx="{x}" cy="{y}" r="{radius}" fill="{color}" opacity="{opacity}"/>'


def rect(x, y, w, h, r, color, edge="none"):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}" stroke="{edge}"/>'


def split(wide, compact):
    return f'<g class="wide">{wide}</g><g class="small">{compact}</g>'


def svg(title, width, height, content, css="", defs=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}" stroke-linecap="round" stroke-linejoin="round">
<title>{escape(title)}</title>
<defs>{defs}</defs>
<style>
.small{{display:none}}
@media(max-width:550px){{.small{{display:inline}}.wide{{display:none}}}}
{css}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.motion{{display:none!important}}}}
</style>
{content}
</svg>
'''


ANIMATED = {"banners/hero", "animations/intro", "animations/snake", "footer/footer"}


def save(name, theme, content):
    target = ROOT / f"assets/{name}-{theme}.svg"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    if name in ANIMATED:
        # Some browsers do not propagate reduced motion into SVG image documents.
        rules = (
            "*{animation:none!important}.motion{display:none!important}.still{display:inline!important}"
        )
        save(name + "-still", theme, content.replace("</style>", rules + "</style>"))
