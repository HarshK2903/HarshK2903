"""Original vector artwork for the profile. All motion is CSS local to each SVG."""

from html import escape
from math import cos, sin, tau

from design import (
    ICONS,
    PROFILE,
    THEMES,
    dot,
    palette,
    path,
    rect,
    save,
    split,
    svg,
    text,
)


def gradients(p):
    return f'''
<linearGradient id="base" x1=".28" y1="1" x2="1" y2="0">
 <stop stop-color="{p["hero"]}"/><stop offset=".58" stop-color="{p["sea"]}"/><stop offset="1" stop-color="{p["sky"]}"/>
</linearGradient>
<linearGradient id="ink" gradientUnits="userSpaceOnUse" x1="-52" y1="-38" x2="54" y2="30">
 <stop stop-color="{p["cyan"]}"/><stop offset=".5" stop-color="{p["blue"]}"/><stop offset="1" stop-color="{p["violet"]}"/>
</linearGradient>
<radialGradient id="aura">
 <stop stop-color="{p["blue"]}" stop-opacity=".26"/><stop offset="1" stop-color="{p["blue"]}" stop-opacity="0"/>
</radialGradient>
<pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse">{dot(9, 9, 1, p["blue"], 0.32)}</pattern>'''


def monogram(p):
    rings = ""
    for i, color in enumerate(["cyan", "blue", "violet"]):
        r = 90 + i * 15
        rings += f'<circle r="{r}" fill="none" stroke="{p["blue"]}" opacity=".32"/>'
        rings += f'<g class="orbit" style="animation-duration:{36 + 19 * i}s"><g transform="rotate({-132 + 98 * i})">'
        rings += (
            dot(r, 0, 9, p[color], 0.2) + dot(r, 0, 4, p[color]) + dot(r, 0, 1.7, p["hero"]) + "</g></g>"
        )
    ticks = ""
    for i in range(64):
        t = i * tau / 64
        end = 103 if i % 4 == 0 else 99
        ticks += f"M{96 * cos(t):.1f} {96 * sin(t):.1f}L{end * cos(t):.1f} {end * sin(t):.1f}"
    mark = path("M-49 -34V34M-49 0H-6M-6 -34V34M-6 0H13L47 -34M13 0L47 34", "url(#ink)", 10)
    for x in (-49, -6, 47):
        for y in (-34, 34):
            mark += dot(x, y, 2, p["hero"])
    return rings + path(ticks, p["blue"], 1, 'opacity=".6"') + dot(0, 0, 83, p["hero"], 0.94) + mark


def waves(p, footer=False):
    lines = ""
    for i in range(36):
        t = i / 35
        if footer:
            d = f"M-60 {48 + t * 69:.1f}C165 {202 - t * 130:.1f} 518 {64 + t * 95:.1f} 872 {12 + t * 88:.1f}"
        else:
            d = f"M200 280C420 {275 - t * 106:.1f} 465 {63 + t * 236:.1f} 642 {109 + t * 41:.1f}S785 {103 - t * 162:.1f} 875 {98 - t * 70:.1f}"
        lines += path(d, p[["violet", "blue", "cyan"][i // 12]], 0.85)
    return f'<g opacity=".35" class="tide">{lines}</g>'


MOTION = """
.orbit{animation:spin 45s linear infinite}
.tide{animation:drift 18s ease-in-out infinite alternate}
.halo{animation:glide 16s ease-in-out infinite alternate}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes drift{from{transform:translate(0,4px)}to{transform:translate(34px,-11px)}}
@keyframes glide{to{transform:translate(-192px,68px);opacity:.35}}
"""


def hero(p):
    defs = gradients(p) + '<clipPath id="frame"><rect width="800" height="240" rx="18"/></clipPath>'
    content = '<g clip-path="url(#frame)">' + rect(0, 0, 800, 240, 0, "url(#base)")
    content += '<g class="halo">' + dot(660, 65, 260, "url(#aura)") + "</g>"
    content += rect(392, 0, 410, 240, 0, "url(#dots)") + waves(p)
    content += '<g transform="translate(644 120)">' + monogram(p) + "</g></g>"
    content += rect(0.5, 0.5, 799, 239, 18, "none", p["edge"])
    content += path("M37 47l9 -9 9 9", p["cyan"], 2.7) + path("M37 55l9 -9 9 9", p["blue"], 2.7)
    content += text(68, 54, "@" + PROFILE["username"], 24, p["cyan"], 700, True)
    content += text(33, 132, PROFILE["name"], 67, p["fg"], 700)
    wide = text(37, 175, PROFILE["tagline"], 22, p["body"])
    for i, color in enumerate(["cyan", "blue", "violet"]):
        wide += path(f"M{38 + i * 26} 203h17", p[color], 3.5)
    compact = text(37, 177, PROFILE["mobile_tagline"][0], 32, p["body"]) + text(
        37, 213, PROFILE["mobile_tagline"][1], 32, p["body"]
    )
    return svg(
        PROFILE["name"] + " — " + PROFILE["tagline"],
        800,
        240,
        content + split(wide, compact),
        MOTION,
        defs,
    )


def intro(p):
    phrases = PROFILE["intro"]
    if not phrases or any(not 1 <= len(line) <= 41 for line in phrases):
        raise ValueError("Use 1 to 41 characters per typing line")
    css = ".line{opacity:0}.cursor{animation:blink 1.2s ease-in-out infinite alternate}@keyframes blink{to{opacity:.12}}"
    groups = ""
    # One fixed-width character per step. Each phrase rests before the next reveal.
    for i, phrase in enumerate(phrases):
        n = len(phrase)
        span = 100 / len(phrases)
        css += f"""
@keyframes type{i}{{
  0%{{opacity:1;transform:translateX(-{n * 18}px)}}
  {span * 0.38}% , {span * 0.86}%{{opacity:1;transform:translateX(0)}}
  {span * 0.995}%{{opacity:1;transform:translateX(-{n * 18}px)}}
  {span}%,100%{{opacity:0;transform:translateX(-{n * 18}px)}}
}}
.l{i}{{animation:type{i} {len(phrases) * 8}s steps({n},end) {-8 * (len(phrases) - i)}s infinite}}
"""
        # Keep text stationary, slide a clipping edge and caret.
        groups += (
            f'<clipPath id="reveal{i}"><rect class="l{i}" width="{n * 18}" height="54"/></clipPath>'
        )
        groups += f'<g clip-path="url(#reveal{i})"><text y="37" font-family="monospace" font-size="29" textLength="{18 * n}" lengthAdjust="spacingAndGlyphs" fill="{p["blue"]}">{escape(phrase)}</text></g>'
        groups += f'<g class="l{i} line"><g class="cursor">{rect(n * 18 + 3, 11, 3, 32, 1, p["violet"])}</g></g>'
    css += "@media(prefers-reduced-motion:reduce){.still{display:inline!important}}.still{display:none}"
    content = text(4, 37, ">", 32, p["cyan"], 700, True) + '<g transform="translate(40 0)">'
    content += (
        '<g class="motion">'
        + groups
        + '</g><g class="still">'
        + text(0, 37, phrases[0], 29, p["blue"], 400, True)
        + "</g></g>"
    )
    css += "@media(min-width:551px){.typing{transform:translateY(7px) scale(.74)}}"
    return svg(phrases[0], 800, 54, '<g class="typing">' + content + "</g>", css)


def diagram(kind, p):
    a, b, c = p["cyan"], p["blue"], p["violet"]

    def line(d, color=b, w=2):
        return path(d, color, w)

    g = dot(0, 0, 98, "url(#aura)", 0.72)
    if kind == "seats":
        for i in (2, 1, 0):
            y = 20 * i - 20
            g += f'<path d="M-60 {y}l60 -28 60 28 -60 28Z" fill="{p["card"]}" stroke="{[a, b, c][i]}" stroke-width="2"/>'
            g += dot(0, y + 28, 3, [a, b, c][i])
        for x in range(-2, 3):
            for y in range(-2, 3):
                g += dot(9 * (x + y), -20 + 4.4 * (x - y), 2.6, a if x == y else b)
    elif kind == "limit":
        for i in range(-2, 3):
            g += line(f"M-58 {21 * i}H-30L-6 {8 * i}H16", b, 1.6)
            for x in (-69, -58, -47):
                g += dot(x, 21 * i, 3, [a, b, c][i % 3])
        g += rect(13, -36, 13, 72, 6, c)
        for i in (-1, 0, 1):
            g += line(f"M26 {8 * i}H60", a, 1.7) + dot(60, 8 * i, 3, a)
    elif kind == "scan":
        g += rect(-35, -49, 70, 98, 7, p["card"], b)
        g += line("M-54 -29v-15h13M41 -44h13v15M-54 29v15h13M41 44h13V29", c, 2.6)
        g += line("M-21 -30H3M-21 -19H17M-21 -8H11", b, 3)
        g += line("M-59 4H59", a, 3) + line("M-10 25l8 8 16 -17", a, 4)
    elif kind == "pages":
        for i in (2, 1, 0):
            g += rect(-48 + i * 13, -33 - i * 9, 68, 83, 6, p["card"], [b, c, a][i])
        g += line("M-32 -14H-4M-32 -2H5M-32 10H-12M-32 22H-3", b, 3)
        g += f'<path d="M34 -11Q35 11 57 12Q35 14 34 35Q32 14 11 12Q32 11 34 -11" fill="{c}"/>'
    elif kind == "route":
        g += line("M-58 40H22a19 19 0 0 0 0 -38H-22a19 19 0 0 1 0 -38H56", b, 3)
        for x, y, tint in [(-58, 40, a), (0, 2, c), (56, -36, a)]:
            g += dot(x, y, 14, tint, 0.16) + dot(x, y, 7, tint) + dot(x, y, 3, p["card"])
        g += line("M-10 33l7 7 -7 7M7 -43l7 7 -7 7", a, 3)
    else:
        raise ValueError(kind)
    return g


def project(p, item, number):
    accent = p[["cyan", "violet", "blue"][(number - 1) % 3]]
    shade = p["sea" if number % 2 else "sky"]
    defs = (
        gradients(p)
        + f'<linearGradient id="panel" x1=".58" x2="1" y2=".2"><stop stop-color="{p["card"]}"/><stop offset="1" stop-color="{shade}" stop-opacity=".64"/></linearGradient>'
    )
    base = rect(0.6, 0.6, 798.8, 198.8, 16, "url(#panel)", p["edge"])
    base += path("M755 39l17 -17M758 22h14v14", p["body"], 2.3)
    base += '<g transform="translate(683 105)">' + diagram(item["symbol"], p) + "</g>"
    wide = text(26, 34, f"{number:02}  /  " + item["category"].upper(), 14, accent, 700, True)
    wide += text(25, 75, item["name"], 34, p["fg"], 700)
    small = text(26, 53, f"{number:02}", 32, accent, 700, True) + text(
        88, 54, item["name"], 46, p["fg"], 700
    )
    for i in range(2):
        wide += text(26, 110 + 26 * i, item["description"][i], 19, p["body"])
        small += text(26, 99 + i * 36, item["compact"][i], 34, p["body"])
    wide += text(26, 174, item["stack"], 17, p["blue"], 400, True)
    small += text(26, 178, item["short"], 30, p["blue"], 400, True)
    return svg(item["name"] + " — " + item["category"], 800, 200, base + split(wide, small), defs=defs)


def badge(p, key, label):
    w = 56 + len(label) * 9 + (12 if key in ("mongodb", "postgresql") else 0)
    color = (
        p["cyan"]
        if key in ("go", "react", "docker", "fastapi", "tailwindcss")
        else p["violet"]
        if key in ("javascript", "redis", "nestjs", "vite", "git")
        else p["blue"]
    )
    body = rect(0.5, 0.5, w - 1, 39, 9, p["card"], p["edge"])
    body += f'<path transform="translate(10 9) scale(.92)" fill="{color}" d="{ICONS[key]}"/>'
    body += text(41, 25, label, 15, p["fg"], 600)
    return svg(label, w, 40, body)


def footer(p):
    content = (
        rect(0, 0, 800, 112, 14, "url(#base)") + '<g clip-path="url(#bottom)">' + waves(p, True) + "</g>"
    )
    content += text(400, 53, "Thanks for stopping by.", 32, p["fg"], 700, anchor="middle")
    content += text(400, 87, "HARSH KUMAR   /   @HarshK2903", 20, p["cyan"], 700, True, "middle")
    return svg(
        "Thanks for stopping by.",
        800,
        112,
        content,
        MOTION,
        gradients(p) + '<clipPath id="bottom"><rect width="800" height="112" rx="14"/></clipPath>',
    )


def draw():
    for theme in THEMES:
        p = palette(theme)
        for name, fn in [("banners/hero", hero), ("animations/intro", intro), ("footer/footer", footer)]:
            save(name, theme, fn(p))
        for i, item in enumerate(PROFILE["projects"], 1):
            save("projects/" + item["repo"], theme, project(p, item, i))
        for group in [*PROFILE["tools"].values(), {"github": "GitHub"}]:
            for key, label in group.items():
                save("icons/" + key, theme, badge(p, key, label))
