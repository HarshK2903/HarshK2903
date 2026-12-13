"""Dependency-free release checks. Run from any directory with Python 3.10+."""

import json
import re
from html.parser import HTMLParser
from xml.etree import ElementTree as ET

from activity import SNAPSHOT, dashboard, route, snake, unpack
from design import PROFILE, ROOT, THEMES, palette


def require(ok, message):
    if not ok:
        raise ValueError(message)


class Markup(HTMLParser):
    def __init__(self, base):
        super().__init__()
        self.base = base
        self.images = set()
        self.links = []
        self.count = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and not attrs["href"].endswith(".html"):
            self.links.append(attrs["href"])
        if tag == "img":
            self.count += 1
            require(attrs.get("alt", "").strip(), "Missing alt text")
        if tag in ("img", "source"):
            f = (self.base / attrs.get("src", attrs.get("srcset", ""))).resolve()
            require(f.is_relative_to(ROOT / "assets") and f.is_file(), f"Invalid image path {f}")
            self.images.add(f)


def contrast(a, b):
    def luminance(color):
        channels = [int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        rgb = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in channels]
        return sum(v * w for v, w in zip(rgb, (0.2126, 0.7152, 0.0722)))

    x, y = sorted(map(luminance, [a, b]))
    return (y + 0.05) / (x + 0.05)


def check():
    readme = (ROOT / "README.md").read_text()
    require(not re.search(r"<(script|iframe|style|object)\b", readme, re.I), "Unsupported README HTML")
    md = Markup(ROOT)
    md.feed(readme)
    for item in PROFILE["projects"]:
        require(
            f"https://github.com/{PROFILE['username']}/{item['repo']}" in md.links, "Missing project"
        )
    assets = set((ROOT / "assets").rglob("*.svg"))
    require(md.images == assets, f"Unreferenced assets: {assets - md.images}")
    for f in assets:
        xml = f.read_text()
        root = ET.fromstring(xml)
        require(
            root.tag == "{http://www.w3.org/2000/svg}svg"
            and root.get("viewBox")
            and root.get("aria-label"),
            str(f),
        )
        require(
            not re.search(r"(?:<script|<foreignObject|href=|@import|onload=)", xml, re.I),
            f"External or active content in {f}",
        )
        ids = [node.get("id") for node in root.iter() if node.get("id")]
        require(
            len(set(ids)) == len(ids) and set(re.findall(r"url\(#([^)]+)\)", xml)) <= set(ids),
            f"Broken identifier in {f}",
        )
        require(f.stat().st_size < 100_000, f"Oversized {f}")
    data = json.loads(SNAPSHOT.read_text())
    days = unpack(data)
    first = (days[0][0].weekday() + 1) % 7
    points = {divmod(i + first, 7): v for i, (_, v) in enumerate(days)}
    track = route(points)
    visited = set()
    for (x, y), (u, v) in zip(track, track[1:]):
        require(x == u or y == v, "Diagonal snake segment")
        visited.update(
            (i, j) for i in range(min(x, u), max(x, u) + 1) for j in range(min(y, v), max(y, v) + 1)
        )
    require(all(k in visited for k, v in points.items() if v), "Missed active day")
    for theme in THEMES:
        p = palette(theme)
        for ink in ["fg", "body", "cyan", "violet", "blue"]:
            for ground in ["card", "hero", "bg"]:
                require(contrast(p[ink], p[ground]) >= 4.5, f"Low contrast {theme} {ink}/{ground}")
        for name, value in [
            ("stats/dashboard", dashboard(p, data, days)),
            ("animations/snake", snake(p, days)),
        ]:
            require((ROOT / f"assets/{name}-{theme}.svg").read_text() == value, f"Stale {name}")
    print(
        f"OK | {len(assets)} SVGs | {md.count} pictures | {len(set(md.links))} destinations | {len(days)} calendar days"
    )


if __name__ == "__main__":
    check()
