"""Generate the profile README and local SVG assets from config/profile.json."""

import json
from html import escape
from urllib.parse import urlparse

import artwork
from activity import SNAPSHOT, render
from design import ANIMATED, ROOT
from design import PROFILE as cfg

HOME = "https://github.com/" + cfg["username"]


def picture(name, alt, url=None, badge=False):
    width = "" if badge else ' width="100%"'
    still = ""
    if name in ANIMATED:
        for mode in ("dark", "light"):
            still += (
                f'<source media="(prefers-reduced-motion: reduce) and (prefers-color-scheme: {mode})" '
                f'srcset="assets/{name}-still-{mode}.svg">'
            )
    out = (
        f'<picture>{still}<source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
        f'<source media="(prefers-color-scheme: light)" srcset="assets/{name}-light.svg">'
        f'<img alt="{escape(alt)}" src="assets/{name}-light.svg"{width}></picture>'
    )
    return link(url, out) if url else out


def link(url, html):
    if urlparse(url).scheme not in ("https", "mailto"):
        raise ValueError("Contact and project URLs must use https or mailto")
    return f'<a href="{escape(url)}">{html}</a>'


def sections():
    yield "image", picture("banners/hero", cfg["name"] + " — " + cfg["tagline"])
    yield "image", picture("animations/intro", cfg["intro"][0])
    yield "heading", "About me"
    yield "p", escape(cfg["about"])
    for field in ("education", "location", "goal"):
        if cfg.get(field):
            yield "p", escape(cfg[field])
    yield "heading", "Selected projects"
    for item in cfg["projects"]:
        label = " ".join([item["name"] + ".", *item["description"], item["stack"]])
        yield "image", picture("projects/" + item["repo"], label, HOME + "/" + item["repo"])
        if item.get("demo"):
            yield "p", link(item["demo"], "Open the " + escape(item["name"]) + " demo ↗")
    yield "p", link(HOME + "?tab=repositories", "View all repositories →")
    yield "heading", "Technical toolkit"
    for title, tools in cfg["tools"].items():
        yield "sub", escape(title)
        yield (
            "icons",
            " ".join(picture("icons/" + key, label, badge=True) for key, label in tools.items()),
        )
    yield "heading", "Recent work"
    for project, source, detail in cfg["focus"]:
        repo, file = source.split("/", 1)
        yield "p", link(f"{HOME}/{repo}/blob/main/{file}", escape(project)) + " · " + escape(detail)
    yield "heading", "GitHub activity"
    yield (
        "image",
        picture(
            "stats/dashboard",
            "Public repository count, active days and active days by weekday over the past 365 days",
            HOME,
        ),
    )
    yield (
        "image",
        picture(
            "animations/snake", "A snake traces active dates on my GitHub contribution calendar", HOME
        ),
    )
    yield "heading", "Connect"
    contacts = [picture("icons/github", "GitHub", HOME, True)]
    for key, url in cfg["contact"].items():
        if url:
            if key == "Email" and not url.startswith("mailto:"):
                url = "mailto:" + url
            contacts.append(link(url, escape(key)))
    yield "icons", " · ".join(contacts)
    yield "image", picture("footer/footer", "Thanks for stopping by. Harsh Kumar, @" + cfg["username"])


def build():
    artwork.draw()
    render(json.loads(SNAPSHOT.read_text()))
    prefixes = {"heading": "## ", "sub": "### "}
    blocks = (prefixes.get(kind, "") + value for kind, value in sections())
    (ROOT / "README.md").write_text("\n\n".join(blocks) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
