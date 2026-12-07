#!/usr/bin/env python3
"""Build the SVG cards of the profile README into assets/.

Run from the repository root:  python3 tools/build_assets.py
Standard library only. Edit the texts below, run it, commit assets/.
"""

from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets"

BG = "#0D1117"
CARD = "#161B22"
BORDER = "#30363D"
TEXT = "#E6EDF3"
MUTED = "#8B949E"
DIM = "#1C2430"
CYAN = "#22D3EE"
GREEN = "#3FB950"
MONO = "ui-monospace, 'SF Mono', 'Cascadia Code', Menlo, Consolas, monospace"
SANS = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"

DEFS = f"""<defs>
<linearGradient id="sig" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#A5F3FC"/><stop offset="0.5" stop-color="{CYAN}"/><stop offset="1" stop-color="#34D399"/></linearGradient>
<linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>
<radialGradient id="glow" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="{CYAN}" stop-opacity="0.16"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r="1.1" fill="{DIM}"/></pattern>
</defs>"""


def svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" font-family="{SANS}"><title>{escape(title)}</title>{DEFS}{body}</svg>\n')


def text(x, y, s, size, fill=TEXT, weight=400, mono=False, anchor="start", extra=""):
    fam = MONO if mono else SANS
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}" text-anchor="{anchor}"{extra}>{escape(s)}</text>')


def chip_width(s, size=13):
    return round(len(s) * size * 0.6 + 22)


def chips(x, y, labels, size=13, accent=False):
    """A row of monospace chips starting at (x, y); returns (svg, end_x)."""
    out = []
    for label in labels:
        w = chip_width(label, size)
        stroke = CYAN if accent else BORDER
        color = CYAN if accent else "#C9D1D9"
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{size + 13}" rx="{(size + 13) / 2}" '
                   f'fill="{BG}" stroke="{stroke}" stroke-opacity="{0.55 if accent else 1}" stroke-width="1.2"/>')
        out.append(text(x + w / 2, y + size + 3, label, size, color, 500, True, "middle"))
        x += w + 8
    return "".join(out), x


# Small line icons, drawn in a 24x24 box at (x, y).
def icon(name, x, y, color=CYAN, scale=1.0):
    g = f'<g transform="translate({x} {y}) scale({scale})" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
    paths = {
        "radar": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><path d="M12 12 L19 6"/><circle cx="16" cy="15" r="1.2" fill="%s"/>' % color,
        "code": '<path d="M8 7 L3 12 L8 17"/><path d="M16 7 L21 12 L16 17"/><path d="M13.5 5 L10.5 19"/>',
        "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12 H21"/><path d="M12 3 C15.5 6 15.5 18 12 21 C8.5 18 8.5 6 12 3"/>',
        "chat": '<path d="M4 5 H20 V16 H11 L6.5 20 V16 H4 Z"/><path d="M8.5 10.5 H8.6 M12 10.5 H12.1 M15.5 10.5 H15.6"/>',
        "cube": '<path d="M12 3 L20 7.5 V16.5 L12 21 L4 16.5 V7.5 Z"/><path d="M4 7.5 L12 12 L20 7.5"/><path d="M12 12 V21"/>',
        "shield": '<path d="M12 3 L19.5 6 V11.5 C19.5 16 16.5 19.5 12 21 C7.5 19.5 4.5 16 4.5 11.5 V6 Z"/><path d="M8.5 12 L11 14.5 L15.5 9.5"/>',
        "puzzle": '<path d="M5 8 H9 C9 5 13 5 13 8 H17 V12 C20 12 20 16 17 16 V20 H5 Z"/>',
        "bot": '<rect x="4.5" y="8" width="15" height="11" rx="3"/><path d="M12 8 V4.5"/><circle cx="12" cy="4" r="1"/><path d="M9 13 H9.1 M15 13 H15.1"/>',
    }
    return g + paths[name] + "</g>"


def banner():
    w, h = 1000, 340
    b = [f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>',
         f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18" fill="url(#grid)" opacity="0.6"/>',
         f'<circle cx="26" cy="24" r="6" fill="#F85149"/><circle cx="46" cy="24" r="6" fill="#D29922"/><circle cx="66" cy="24" r="6" fill="{GREEN}"/>',
         text(88, 29, "~/nycolazsec — profile.sh", 13, MUTED, mono=True),
         f'<circle cx="928" cy="24" r="4.5" fill="{GREEN}"/>',
         text(938, 29, "main", 13, GREEN, mono=True),
         f'<line x1="1" y1="46" x2="{w - 1}" y2="46" stroke="{BORDER}" stroke-width="1"/>',
         text(48, 104, "$ whoami", 20, CYAN, 600, True),
         f'<rect x="152" y="87" width="11" height="22" rx="2" fill="{CYAN}"><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" repeatCount="indefinite"/></rect>',
         text(46, 170, "NycolazSec", 58, TEXT, 800),
         text(48, 210, "Network security · Open source", 27, "url(#sig)", 700),
         text(48, 245, "Go — Linux — eBPF — Kubernetes", 16, MUTED, mono=True),
         f'<text x="48" y="284" font-family="{MONO}" font-size="15" fill="{MUTED}">→ building <tspan fill="{CYAN}" font-weight="600">tcpcat</tspan>: know what your servers expose</text>']
    # The radar: rings, a sweeping beam and a few "open ports".
    cx, cy, r = 848, 192, 108
    radar = [f'<circle cx="{cx}" cy="{cy}" r="{r + 26}" fill="url(#glow)"/>']
    for rr in (r, r * 0.68, r * 0.36):
        radar.append(f'<circle cx="{cx}" cy="{cy}" r="{rr:.1f}" fill="none" stroke="{CYAN}" stroke-opacity="0.28" stroke-width="1.2"/>')
    radar.append(f'<path d="M{cx - r} {cy} H{cx + r} M{cx} {cy - r} V{cy + r}" stroke="{CYAN}" stroke-opacity="0.16" stroke-width="1"/>')
    radar.append(f'<g><path d="M{cx} {cy} L{cx + r} {cy} A{r} {r} 0 0 0 {cx + r * 0.866:.1f} {cy - r * 0.5:.1f} Z" fill="{CYAN}" fill-opacity="0.22"/>'
                 f'<line x1="{cx}" y1="{cy}" x2="{cx + r}" y2="{cy}" stroke="{CYAN}" stroke-width="2"/>'
                 f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="-360 {cx} {cy}" dur="4s" repeatCount="indefinite"/></g>')
    for i, (dx, dy) in enumerate(((52, -40), (-63, 28), (21, 70))):
        radar.append(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="4.5" fill="{GREEN}"><animate attributeName="opacity" values="1;0.25;1" dur="2s" begin="{i * 0.6}s" repeatCount="indefinite"/></circle>')
    radar.append(text(cx, cy + r + 24, "203.0.113.0/24 · 3 open", 12, MUTED, mono=True, anchor="middle"))
    return svg(w, h, "".join(b + radar),
               "NycolazSec: network security and open source. Go, Linux, eBPF, Kubernetes. Building tcpcat.")


def button(icon_name, label, sub):
    w, h = 214, 48
    body = (f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="11" fill="{CARD}" stroke="{BORDER}" stroke-width="1.3"/>'
            + icon(icon_name, 14, 12)
            + text(48, 22, label, 15, TEXT, 700)
            + text(48, 38, sub, 12, MUTED, mono=True))
    return svg(w, h, body, f"{label}: {sub}")


def status():
    w, h = 1000, 92
    body = [f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.3"/>',
            f'<rect x="1" y="1" width="6" height="{h - 2}" rx="3" fill="url(#sig)"/>',
            f'<circle cx="34" cy="31" r="5" fill="{GREEN}"><animate attributeName="opacity" values="1;0.3;1" dur="1.6s" repeatCount="indefinite"/></circle>',
            text(48, 36, "NOW", 14, GREEN, 700, True),
            text(92, 36, "Building tcpcat in the open, under AGPL-3.0.", 17, TEXT, 600),
            text(28, 66, "First contributions welcome: teach its AI a service you run, translate it, or pick a good first issue.", 14, MUTED),
            text(972, 36, "contribute →", 14, CYAN, 600, True, "end")]
    return svg(w, h, "".join(body), "Now: building tcpcat in the open. First contributions welcome.")


def section(label):
    w, h = 1000, 54
    body = (text(4, 34, "//", 20, MUTED, 600, True)
            + text(34, 34, label, 20, TEXT, 700, True)
            + f'<rect x="{50 + len(label) * 12}" y="27" width="{940 - len(label) * 12}" height="2" rx="1" fill="url(#fade)" opacity="0.7"/>')
    return svg(w, h, body, f"Section: {label}")


def wrap(s, width):
    lines, line = [], ""
    for word in s.split():
        if line and len(line) + 1 + len(word) > width:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    return lines + [line]


def featured():
    w, h = 1000, 206
    body = [f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="{CARD}" stroke="{CYAN}" stroke-opacity="0.45" stroke-width="1.5"/>',
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="16" fill="url(#grid)" opacity="0.35"/>',
            f'<rect x="24" y="24" width="48" height="48" rx="12" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>',
            icon("radar", 34, 34, scale=1.17),
            text(88, 56, "tcpcat", 28, TEXT, 800),
            text(190, 56, "Know what your servers expose.", 19, "url(#sig)", 700)]
    c, _ = chips(800, 36, ["Go", "AGPL-3.0"])
    body.append(c)
    desc = ("Scans your servers from the outside, the way an attacker would. Its offline AI explains each open "
            "port: what it is, whether it belongs on the internet, and how to close it. It checks exposure "
            "rules in CI and keeps proof of each fix.")
    for i, line in enumerate(wrap(desc, 122)):
        body.append(text(26, 104 + i * 23, line, 15, "#C9D1D9"))
    c, _ = chips(26, 154, ["TCP · UDP · AF_XDP", "offline AI", "MCP server", "Homebrew", "BlackArch", "Docker"], accent=True)
    body.append(c)
    return svg(w, h, "".join(body), "tcpcat: know what your servers expose.")


def card(icon_name, name, lang, desc, tags):
    w, h = 480, 212
    body = [f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.5"/>',
            f'<rect x="20" y="20" width="40" height="40" rx="10" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>',
            icon(icon_name, 28, 28),
            text(74, 47, name, 21, TEXT, 700)]
    c, _ = chips(w - 20 - chip_width(lang, 12), 28, [lang], size=12)
    body.append(c)
    for i, line in enumerate(wrap(desc, 58)[:3]):
        body.append(text(24, 96 + i * 22, line, 15, MUTED))
    c, _ = chips(24, 166, tags, size=12)
    body.append(c)
    return svg(w, h, "".join(body), f"{name}: {desc}")


def stack():
    rows = [("core", ["Go", "Linux", "Kubernetes · k3s", "Docker", "Python", "Bash"]),
            ("network", ["TCP/IP", "eBPF · AF_XDP", "raw sockets", "nftables", "TLS"]),
            ("also", ["C", "React", "Flask", "WebAssembly", "GitHub Actions"])]
    w, h = 1000, 40 + 48 * len(rows)
    body = [f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="{CARD}" stroke="{BORDER}" stroke-width="1.3"/>']
    for i, (label, items) in enumerate(rows):
        y = 26 + i * 48
        body.append(text(28, y + 19, label, 14, CYAN if i == 0 else MUTED, 600, True))
        c, _ = chips(130, y, items, size=14, accent=(i == 0))
        body.append(c)
    return svg(w, h, "".join(body), "Stack. Core: Go, Linux, Kubernetes, Docker, Python, Bash. Network: TCP/IP, eBPF, AF_XDP, raw sockets, nftables, TLS. Also: C, React, Flask, WebAssembly, GitHub Actions.")


def footer():
    w, h = 1000, 110
    body = [f'<rect x="{w / 2 - 260}" y="40" width="520" height="1.5" fill="url(#fade)" opacity="0.6"/>',
            text(w / 2, 28, "$ exit 0", 14, MUTED, 500, True, "middle"),
            text(w / 2, 76, "Scan only what you own. Close what you don't need.", 20, "url(#sig)", 700, anchor="middle"),
            text(w / 2, 100, "see you in the commit history", 13, MUTED, mono=True, anchor="middle")]
    return svg(w, h, "".join(body), "Scan only what you own. Close what you don't need.")


def main():
    OUT.mkdir(exist_ok=True)
    files = {
        "banner.svg": banner(),
        "btn-github.svg": button("code", "GitHub", "NycolazSec"),
        "btn-website.svg": button("globe", "Website", "tcpcat.io"),
        "btn-discord.svg": button("chat", "Discord", "TCPCAT #network"),
        "status.svg": status(),
        "title-projects.svg": section("projects"),
        "title-stack.svg": section("stack"),
        "title-activity.svg": section("activity"),
        "stack.svg": stack(),
        "project-tcpcat.svg": featured(),
        "project-kubepilot-panel.svg": card(
            "cube", "KubePilot Panel", "Go",
            "A homemade game server panel for Kubernetes, an alternative to Pterodactyl: every server is a StatefulSet.",
            ["React", "k3s", "Minecraft"]),
        "project-tcpcat-action.svg": card(
            "shield", "tcpcat-action", "Action",
            "Check network segmentation from GitHub Actions with tcpcat. Violations go to code scanning as SARIF.",
            ["CI", "SARIF", "segmentation"]),
        "project-tcpcat-scripts.svg": card(
            "puzzle", "tcpcat-scripts", "Go",
            "The community hub of sandboxed WebAssembly detection modules (dissectors) for tcpcat.",
            ["WASM", "sandbox", "dissectors"]),
        "project-kubepilot.svg": card(
            "bot", "KubePilot", "Python",
            "An out-of-band Discord bot to manage K3s clusters through interactive embeds.",
            ["Discord", "k3s", "DevSecOps"]),
        "footer.svg": footer(),
    }
    for name, content in files.items():
        (OUT / name).write_text(content, encoding="utf-8")
    print(f"wrote {len(files)} files to {OUT}")


if __name__ == "__main__":
    main()
