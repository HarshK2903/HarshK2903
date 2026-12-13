"""Fetch one validated calendar for the dashboard and the animated snake."""

import argparse
import json
import os
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from urllib.request import Request, urlopen

from design import PROFILE, ROOT, THEMES, palette, rect, save, split, svg, text

USER = PROFILE["username"]
SNAPSHOT = ROOT / "assets/stats/calendar.json"
QUERY = """
query Activity($login:String!) {
  user(login:$login) {
    login
    repositories(first:1, privacy:PUBLIC, ownerAffiliations:[OWNER]) { totalCount }
    contributionsCollection {
      contributionCalendar { weeks { contributionDays { date contributionLevel } } }
    }
  }
}
"""
LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]


class Calendar(HTMLParser):
    """Extract dated squares from the public, signed-out contribution calendar."""

    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag == "td" and "data-date" in data:
            day = date.fromisoformat(data["data-date"])
            if day in self.days:
                raise ValueError("Duplicate date in public calendar")
            self.days[day] = int(data["data-level"])


def request(url, token=None):
    headers = {"User-Agent": "HarshK2903-profile"}
    body = None
    if token:
        headers.update({"Authorization": "Bearer " + token, "Content-Type": "application/json"})
        body = json.dumps({"query": QUERY, "variables": {"login": USER}}).encode()
    with urlopen(Request(url, data=body, headers=headers), timeout=35) as response:
        return response.read().decode()


def collect():
    token = os.getenv("GITHUB_TOKEN")
    if token:
        result = json.loads(request("https://api.github.com/graphql", token))
        if result.get("errors"):
            raise RuntimeError(
                "GitHub GraphQL refused the activity query. Check API access and rate limits."
            )
        user = result["data"]["user"]
        weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
        days = {
            date.fromisoformat(d["date"]): LEVELS.index(d["contributionLevel"])
            for w in weeks
            for d in w["contributionDays"]
        }
        repos = user["repositories"]["totalCount"]
    else:
        user = json.loads(request(f"https://api.github.com/users/{USER}"))
        parser = Calendar()
        parser.feed(request(f"https://github.com/users/{USER}/contributions"))
        days, repos = parser.days, user["public_repos"]
    if user["login"] != USER or not days:
        raise ValueError("Missing calendar or unexpected GitHub account")
    today = datetime.now(timezone.utc).date()
    end = max(days)
    if abs((today - end).days) > 1:
        raise ValueError("Stale calendar")
    # A fixed rolling window keeps both API paths comparable in leap years.
    dates = [end - timedelta(days=i) for i in reversed(range(365))]
    return {
        "user": USER,
        "through": end.isoformat(),
        "public_repos": repos,
        "levels": "".join(str(days[d]) for d in dates),
    }


def unpack(data):
    levels = data["levels"]
    if (
        data["user"] != USER
        or type(data["public_repos"]) is not int
        or data["public_repos"] < 0
        or len(levels) != 365
        or set(levels) - set("01234")
    ):
        raise ValueError("Invalid dashboard snapshot")
    end = date.fromisoformat(data["through"])
    start = end - timedelta(days=364)
    return [(start + timedelta(days=i), int(n)) for i, n in enumerate(levels)]


def dashboard(p, data, days):
    active = [d for d, level in days if level]
    counts = [sum(d.weekday() == i for d in active) for i in range(7)]
    body = rect(1, 1, 798, 182, 16, p["card"], p["edge"])
    for x, number, title, color in [
        (30, data["public_repos"], "Public repos", "cyan"),
        (278, len(active), "Active days", "violet"),
    ]:
        body += text(x, 85, str(number), 61, p[color], 700)
        body += text(x, 128, title, 29, p["fg"], 600)
    body += split(
        text(31, 161, "365 days through " + data["through"], 22, p["body"], 400, True),
        text(31, 166, "365 days to " + data["through"], 30, p["body"], 400, True),
    )
    for i, n in enumerate(counts):
        x = 515 + i * 39
        h = round(73 * n / max(1, max(counts)))
        body += rect(x, 120 - h, 22, h, 5, p["blue"])
        body += text(x + 11, 110 - h, str(n), 24, p["body"], 600, True, "middle")
        body += text(x + 11, 155, "MTWTFSS"[i], 25, p["body"], 600, True, "middle")
    title = f"{data['public_repos']} public repos. {len(active)} active days over 365 days ending {data['through']}. Active days by weekday, Monday to Sunday: {counts}."
    return svg(title, 800, 184, body)


def route(points):
    """Visit active cells one week at a time, moving only horizontally or vertically."""
    x, y = -2, 3
    track = [(x, y)]
    for col in sorted({k[0] for k, v in points.items() if v}):
        rows = sorted(r for (c, r), v in points.items() if c == col and v)
        if abs(rows[-1] - y) < abs(rows[0] - y):
            rows.reverse()
        # Approach from the preceding column, then sweep the active rows.
        for tx, ty in [(col - 1, y), (col - 1, rows[0]), (col, rows[0]), (col, rows[-1])]:
            if (tx, ty) != (x, y):
                track.append((tx, ty))
            x, y = tx, ty
    return track + [(55, y)]


def snake(p, days):
    offset = (days[0][0].weekday() + 1) % 7
    points = {divmod(i + offset, 7): v for i, (_, v) in enumerate(days)}
    colors = [
        ("#202D43" if p["bg"] == "#0D1117" else "#E7EDF7"),
        p["blue"],
        p["violet"],
        p["cyan"],
        p["fg"],
    ]
    track = route(points)
    distance = [0]
    for (x, y), (u, v) in zip(track, track[1:]):
        distance.append(distance[-1] + abs(u - x) + abs(v - y))
    speed = 0.165
    period = (distance[-1] + 18) * speed
    frames = []
    for (x, y), length in zip(track, distance):
        frames.append(
            f"{100 * length * speed / period:.3f}%{{transform:translate({10 + 15 * x}px,{12 + 15 * y}px)}}"
        )
    css = "@keyframes travel{" + "".join(frames) + "100%{transform:translate(850px,57px)}}"
    css += f".segment{{animation:travel {period:.3f}s linear infinite;transform:translate(-30px,0)}}"
    body = ""
    for (x, y), level in points.items():
        body += rect(4 + 15 * x, 6 + 15 * y, 12, 12, 3, colors[level])
    body += '<g class="motion">'
    for j in reversed(range(9)):
        size = 14 - j * 0.8
        fill = [p["fg"], p["cyan"], p["blue"], p["violet"]][min(3, (j + 2) // 3)]
        body += (
            f'<g class="segment" style="animation-delay:{j * speed:.3f}s" opacity="{1 - j * 0.06:.2f}">'
        )
        body += rect(-size / 2, -size / 2, size, size, 4, fill, p["bg"])
        if j == 0:
            body += rect(1, -4, 2.5, 2.5, 1, p["bg"]) + rect(1, 1.5, 2.5, 2.5, 1, p["bg"])
        body += "</g>"
    body += "</g>"
    return svg(f"{USER} contribution calendar, {days[0][0]} to {days[-1][0]}", 800, 115, body, css)


def render(data):
    days = unpack(data)
    for theme in THEMES:
        p = palette(theme)
        save("stats/dashboard", theme, dashboard(p, data, days))
        save("animations/snake", theme, snake(p, days))
    print(
        f"{USER} through {data['through']} | {data['public_repos']} public repositories | {sum(bool(v) for _, v in days)} active days"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true", help="Rebuild using the saved calendar")
    args = parser.parse_args()
    data = json.loads(SNAPSHOT.read_text()) if args.offline else collect()
    render(data)
    if not args.offline:
        SNAPSHOT.write_text(json.dumps(data, indent=2) + "\n")
