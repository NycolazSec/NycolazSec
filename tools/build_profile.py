#!/usr/bin/env python3
"""Build the SVG cards of the profile README into assets/.

    python3 tools/build_profile.py

The header, the typing line and the footer need nothing. The stats, the
streak, the languages and the project cards read the public GitHub API with
GITHUB_TOKEN (or `gh auth token` when it is unset). The workflow in
.github/workflows/profile.yml runs this every day and commits the cards.
Standard library only.
"""

import datetime
import json
import os
import subprocess
import sys
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

LOGIN = "NycolazSec"
PINNED = ["tcpcat", "KubePilot-Panel", "tcpcat-action", "tcpcat-scripts"]
TYPING = [
    "Software engineer · network security",
    "Self-taught since the Covid era",
    "Building tcpcat: know what your servers expose",
    "Go · Python · Linux · Kubernetes",
]

OUT = Path(__file__).resolve().parent.parent / "assets"

# Tokyo Night.
BG = "#1a1b27"
BORDER = "#2f334d"
TITLE = "#70a5fd"
ICON = "#bf91f3"
TEXT = "#a9b1d6"
VALUE = "#38bdae"
MUTED = "#565f89"
SANS = "'Segoe UI', Ubuntu, -apple-system, system-ui, BlinkMacSystemFont, Helvetica, Arial, sans-serif"
MONO = "ui-monospace, 'SF Mono', Menlo, Consolas, 'DejaVu Sans Mono', monospace"


def svg(w, h, body, title, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" font-family="{SANS}"><title>{escape(title)}</title>{defs}{body}</svg>\n')


def text(x, y, s, size, fill=TEXT, weight=400, anchor="start", mono=False, extra=""):
    fam = MONO if mono else SANS
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}"{extra}>{escape(str(s))}</text>')


def card(w, h, body, title):
    frame = f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{BG}" stroke="{BORDER}"/>'
    return svg(w, h, frame + body, title)


def number(n):
    return f"{n / 1000:.1f}k" if n >= 10000 else f"{n:,}"


# Icons in a 16x16 box, drawn with strokes.
def icon(name, x, y, color=ICON):
    g = f'<g transform="translate({x} {y})" fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
    shapes = {
        "star": '<path d="M8 1.5 L9.9 5.6 L14.3 6.1 L11 9.1 L11.9 13.5 L8 11.3 L4.1 13.5 L5 9.1 L1.7 6.1 L6.1 5.6 Z"/>',
        "commit": '<circle cx="8" cy="8" r="3"/><path d="M1 8 H5 M11 8 H15"/>',
        "pr": '<circle cx="4" cy="3.5" r="1.8"/><circle cx="4" cy="12.5" r="1.8"/><circle cx="12" cy="12.5" r="1.8"/><path d="M4 5.3 V10.7"/><path d="M12 10.7 V6 C12 4.5 11 3.5 9.5 3.5 H7 M8.5 2 L7 3.5 L8.5 5"/>',
        "issue": '<circle cx="8" cy="8" r="6.5"/><circle cx="8" cy="8" r="1.2" fill="%s"/>' % color,
        "repo": '<path d="M3 2.5 H12.5 V13.5 H4.5 C3.7 13.5 3 12.8 3 12 Z"/><path d="M3 11 H12.5"/><path d="M6 2.5 V7"/>',
        "fork": '<circle cx="4" cy="3" r="1.7"/><circle cx="12" cy="3" r="1.7"/><circle cx="8" cy="13" r="1.7"/><path d="M4 4.7 V6 C4 7.5 5 8 6.5 8 H9.5 C11 8 12 7.5 12 6 V4.7 M8 8 V11.3"/>',
        "people": '<circle cx="6" cy="5" r="2.5"/><path d="M1.5 14 C1.5 10.5 3.5 9 6 9 C8.5 9 10.5 10.5 10.5 14"/><path d="M10.5 2.8 A2.4 2.4 0 0 1 10.5 7.4 M12 9.3 C13.6 9.9 14.5 11.5 14.5 14"/>',
        "flame": '<path d="M8 1.5 C8.5 4 11.5 5.5 11.5 9.5 C11.5 12 9.9 14.5 8 14.5 C6.1 14.5 4.5 12 4.5 9.5 C4.5 7.5 5.5 6.5 6.5 5.5 C6.5 7 7 8 8 8.5 C8.5 6.5 8 3.5 8 1.5 Z"/>',
    }
    return g + shapes[name] + "</g>"


# ---------------------------------------------------------------- static cards

def wave(w, h, flip=False):
    """The waving gradient band of the header and the footer."""
    if flip:
        back = f"M0 {h} V{h * 0.42:.0f} C{w * 0.25:.0f} {h * 0.12:.0f} {w * 0.5:.0f} {h * 0.62:.0f} {w * 0.75:.0f} {h * 0.32:.0f} C{w * 0.88:.0f} {h * 0.18:.0f} {w * 0.95:.0f} {h * 0.22:.0f} {w} {h * 0.3:.0f} V{h} Z"
        front = f"M0 {h} V{h * 0.6:.0f} C{w * 0.3:.0f} {h * 0.35:.0f} {w * 0.55:.0f} {h * 0.8:.0f} {w * 0.8:.0f} {h * 0.5:.0f} C{w * 0.9:.0f} {h * 0.38:.0f} {w * 0.96:.0f} {h * 0.42:.0f} {w} {h * 0.48:.0f} V{h} Z"
    else:
        back = f"M0 0 H{w} V{h * 0.7:.0f} C{w * 0.75:.0f} {h * 0.98:.0f} {w * 0.5:.0f} {h * 0.5:.0f} {w * 0.25:.0f} {h * 0.84:.0f} C{w * 0.12:.0f} {h:.0f} {w * 0.05:.0f} {h * 0.9:.0f} 0 {h * 0.8:.0f} Z"
        front = f"M0 0 H{w} V{h * 0.6:.0f} C{w * 0.72:.0f} {h * 0.86:.0f} {w * 0.45:.0f} {h * 0.42:.0f} {w * 0.2:.0f} {h * 0.74:.0f} C{w * 0.1:.0f} {h * 0.86:.0f} {w * 0.04:.0f} {h * 0.8:.0f} 0 {h * 0.7:.0f} Z"
    defs = (f'<defs><linearGradient id="wave" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0" stop-color="{TITLE}"/><stop offset="0.55" stop-color="{ICON}"/>'
            f'<stop offset="1" stop-color="{VALUE}"/></linearGradient></defs>')
    return defs, (f'<path d="{back}" fill="url(#wave)" opacity="0.35"/>'
                  f'<path d="{front}" fill="url(#wave)"/>')


def header():
    w, h = 1000, 230
    defs, band = wave(w, h)
    body = (band
            + text(w / 2, 96, "Hey World! I'm NycolazSec", 50, "#ffffff", 800, "middle")
            + text(w / 2, 136, "Network security · Open source", 21, "#ffffff", 600, "middle",
                   extra=' opacity="0.9"'))
    return svg(w, h, body, "Hey World! I'm NycolazSec. Network security, open source.", defs)


def footer():
    w, h = 1000, 120
    defs, band = wave(w, h, flip=True)
    return svg(w, h, band, "Footer", defs)


def typing():
    """Each line types itself, stays, then erases, in turn."""
    size, slot = 22, 4.0
    w, h = 720, 46
    n = len(TYPING)
    total = slot * n
    defs, body = ["<defs>"], []
    for i, line in enumerate(TYPING):
        lw = round(len(line) * size * 0.6)
        x0 = round((w - lw) / 2)
        a = i / n
        times = [a, a + 0.4 / n, a + 0.75 / n, a + 0.9 / n]
        widths = [0, lw + 4, lw + 4, 0]
        if a > 0:
            times, widths = [0.0] + times, [0] + widths
        times, widths = times + [1.0], widths + [0]
        kt = ";".join(f"{t:.4f}" for t in times)
        defs.append(f'<clipPath id="c{i}"><rect x="{x0}" y="0" width="0" height="{h}">'
                    f'<animate attributeName="width" values="{";".join(map(str, widths))}" keyTimes="{kt}" '
                    f'dur="{total}s" repeatCount="indefinite"/></rect></clipPath>')
        body.append(f'<g clip-path="url(#c{i})">'
                    + text(x0, 31, line, size, TITLE, 600, mono=True,
                           extra=f' textLength="{lw}" lengthAdjust="spacingAndGlyphs"') + "</g>")
        on = [0, 1, 0] if a > 0 else [1, 0]
        on_t = [0, a, a + 0.9 / n] if a > 0 else [0, 0.9 / n]
        body.append(f'<rect x="{x0}" y="10" width="3" height="26" fill="{ICON}" opacity="0">'
                    f'<animate attributeName="x" values="{";".join(str(x0 + v) for v in widths)}" keyTimes="{kt}" '
                    f'dur="{total}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="{";".join(map(str, on))}" '
                    f'keyTimes="{";".join(f"{t:.4f}" for t in on_t)}" calcMode="discrete" '
                    f'dur="{total}s" repeatCount="indefinite"/></rect>')
    defs.append("</defs>")
    return svg(w, h, "".join(body), " / ".join(TYPING), "".join(defs))


# ---------------------------------------------------------------- live cards

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, PULL_REQUEST, ISSUE, REPOSITORY]) { totalCount }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
      nodes {
        name description stargazerCount forkCount
        primaryLanguage { name color }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name color } } }
      }
    }
  }
}
"""


def token():
    if os.environ.get("GITHUB_TOKEN"):
        return os.environ["GITHUB_TOKEN"]
    return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token()}", "Content-Type": "application/json",
                 "User-Agent": "profile-cards"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        sys.exit(f"GitHub API: {data['errors']}")
    return data["data"]["user"]


def stats_card(u):
    repos = u["repositories"]["nodes"]
    total = u["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    rows = [("star", "Stars earned", sum(r["stargazerCount"] for r in repos)),
            ("commit", "Commits (last year)", u["contributionsCollection"]["totalCommitContributions"]),
            ("pr", "Pull requests", u["pullRequests"]["totalCount"]),
            ("issue", "Issues", u["issues"]["totalCount"]),
            ("repo", "Contributed to (last year)", u["repositoriesContributedTo"]["totalCount"])]
    w, h = 495, 195
    body = [text(25, 35, f"{LOGIN}'s GitHub stats", 18, TITLE, 600)]
    for i, (ic, label, val) in enumerate(rows):
        y = 62 + i * 25
        body.append(icon(ic, 25, y - 12))
        body.append(text(50, y + 1, f"{label}:", 14, TEXT, 600))
        body.append(text(262, y + 1, number(val), 14, VALUE, 700))
    cx, cy, r = 400, 108, 46
    circ = 2 * 3.14159 * r
    body.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{TITLE}" stroke-opacity="0.2" stroke-width="6"/>')
    body.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{TITLE}" stroke-width="6" stroke-linecap="round" '
                f'stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ:.1f}" transform="rotate(-90 {cx} {cy})">'
                f'<animate attributeName="stroke-dashoffset" from="{circ:.1f}" to="{circ * 0.12:.1f}" dur="1.2s" fill="freeze"/></circle>')
    body.append(text(cx, cy + 4, number(total), 22, VALUE, 800, "middle"))
    body.append(text(cx, cy + 22, "contributions", 10, TEXT, 600, "middle"))
    return card(w, h, "".join(body), f"{LOGIN}'s GitHub stats")


def langs_card(u):
    sizes = {}
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            name = e["node"]["name"]
            sizes.setdefault(name, [0, e["node"]["color"] or MUTED])[0] += e["size"]
    top = sorted(sizes.items(), key=lambda kv: -kv[1][0])[:8]
    whole = sum(v[0] for _, v in top) or 1
    w, h = 495, 195
    body = [text(25, 35, "Most used languages", 18, TITLE, 600)]
    body.append('<clipPath id="bar"><rect x="25" y="52" width="445" height="9" rx="4.5"/></clipPath><g clip-path="url(#bar)">')
    x = 25.0
    for _, (size, color) in top:
        bw = 445 * size / whole
        body.append(f'<rect x="{x:.1f}" y="52" width="{bw + 0.5:.1f}" height="9" fill="{color}"/>')
        x += bw
    body.append("</g>")
    for i, (name, (size, color)) in enumerate(top):
        col, row = i % 2, i // 2
        lx, ly = 25 + col * 225, 92 + row * 26
        body.append(f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{color}"/>')
        body.append(text(lx + 17, ly + 1, name, 13, TEXT, 600))
        body.append(text(lx + 200, ly + 1, f"{100 * size / whole:.1f}%", 12, MUTED, 600, "end"))
    return card(w, h, "".join(body), "Most used languages")


def streak_card(u):
    days = [d for wk in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in wk["contributionDays"]]
    days.sort(key=lambda d: d["date"])
    today = days[-1]["date"]
    longest, run, start, best = 0, 0, None, (None, None)
    for d in days:
        if d["contributionCount"] > 0:
            run += 1
            start = start or d["date"]
            if run > longest:
                longest, best = run, (start, d["date"])
        else:
            run, start = 0, None
    current, i = 0, len(days) - 1
    if days[i]["contributionCount"] == 0:  # today may not have started yet
        i -= 1
    cur_end = days[i]["date"] if i >= 0 else today
    while i >= 0 and days[i]["contributionCount"] > 0:
        current, i = current + 1, i - 1
    cur_start = days[i + 1]["date"] if current else cur_end
    total = u["contributionsCollection"]["contributionCalendar"]["totalContributions"]

    def fmt(d):
        return datetime.date.fromisoformat(d).strftime("%b %-d, %Y") if d else "-"

    w, h = 495, 195
    body = [f'<line x1="165" y1="35" x2="165" y2="160" stroke="{BORDER}"/>',
            f'<line x1="330" y1="35" x2="330" y2="160" stroke="{BORDER}"/>',
            text(82, 92, number(total), 28, VALUE, 700, "middle"),
            text(82, 124, "Contributions", 14, TEXT, 600, "middle"),
            text(82, 146, "last 365 days", 11, MUTED, 400, "middle"),
            f'<circle cx="247" cy="82" r="40" fill="none" stroke="{TITLE}" stroke-width="5"/>',
            f'<rect x="235" y="30" width="24" height="18" fill="{BG}"/>',
            icon("flame", 239, 29, ICON),
            text(247, 92, current, 28, "#ffffff", 700, "middle"),
            text(247, 146, "Current streak", 14, TITLE, 700, "middle"),
            text(247, 166, f"{fmt(cur_start)} - {fmt(cur_end)}" if current else "-", 11, MUTED, 400, "middle"),
            text(412, 92, longest, 28, VALUE, 700, "middle"),
            text(412, 124, "Longest streak", 14, TEXT, 600, "middle"),
            text(412, 146, f"{fmt(best[0])} - {fmt(best[1])}" if longest else "-", 11, MUTED, 400, "middle")]
    return card(w, h, "".join(body), "Contribution streak")


def wrap(s, width):
    lines, line = [], ""
    for word in (s or "").split():
        if line and len(line) + 1 + len(word) > width:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    return lines + [line] if line else lines


def pin_card(repo):
    w, h = 495, 150
    body = [icon("repo", 25, 22, TEXT), text(48, 35, repo["name"], 18, TITLE, 600)]
    lines = wrap(repo["description"], int(440 / (14 * 0.53)))
    if len(lines) > 3:
        lines = lines[:3]
        lines[-1] = lines[-1].rstrip(".,;:") + "…"
    for i, line in enumerate(lines):
        body.append(text(25, 64 + i * 20, line, 14, TEXT))
    x = 25
    lang = repo["primaryLanguage"]
    if lang:
        body.append(f'<circle cx="{x + 6}" cy="127" r="6" fill="{lang["color"] or MUTED}"/>')
        body.append(text(x + 18, 132, lang["name"], 13, TEXT, 600))
        x += 40 + len(lang["name"]) * 8
    body.append(icon("star", x, 119, TEXT))
    body.append(text(x + 22, 132, number(repo["stargazerCount"]), 13, TEXT, 600))
    x += 70
    body.append(icon("fork", x, 119, TEXT))
    body.append(text(x + 22, 132, number(repo["forkCount"]), 13, TEXT, 600))
    return card(w, h, "".join(body), f"{repo['name']}: {repo['description'] or ''}")


def main():
    OUT.mkdir(exist_ok=True)
    files = {"header.svg": header(), "footer.svg": footer(), "typing.svg": typing()}
    if "--static" not in sys.argv:
        u = fetch()
        by_name = {r["name"]: r for r in u["repositories"]["nodes"]}
        files["stats.svg"] = stats_card(u)
        files["languages.svg"] = langs_card(u)
        files["streak.svg"] = streak_card(u)
        for name in PINNED:
            if name in by_name:
                files[f"pin-{name.lower()}.svg"] = pin_card(by_name[name])
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8")
    print(f"wrote {len(files)} files to {OUT}")


if __name__ == "__main__":
    main()
