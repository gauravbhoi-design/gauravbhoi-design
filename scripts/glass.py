"""Draw the liquid-glass panels and the README from profile.json.

Usage: python3 scripts/glass.py            (run from the profile repo folder)

Writes assets/header-glass.svg, assets/bento-stack.svg, assets/project-glass-N.svg and README.md.

GitHub strips <style>, <script> and CSS such as backdrop-filter from a README, so the glass is
drawn inside each SVG instead: blurred colour orbs, the same orbs blurred harder inside the card
(the "frost"), a white film, a top sheen, an inner glow and a 1px edge that fades from bright
top-left to dim bottom-right. Each SVG carries its own dark backdrop, so it reads the same on
GitHub's dark (#0d1117) and light (#ffffff) pages.
"""
import base64
import html
import json
import pathlib
import textwrap

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS_DIR = pathlib.Path(__file__).resolve().parent / "fonts"

INDIGO, CYAN, VIOLET, PINK = "#6366f1", "#22d3ee", "#a855f7", "#ec4899"
MONO = 'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-weight="600"'


def esc(s):
    return html.escape(str(s), quote=True)


def b64(name):
    return base64.b64encode((FONTS_DIR / name).read_bytes()).decode()


FONTS = f"""<style>
@font-face{{font-family:SG;font-weight:700;src:url(data:font/woff2;base64,{b64("space-grotesk-latin-700-normal.woff2")}) format('woff2')}}
@font-face{{font-family:SG;font-weight:500;src:url(data:font/woff2;base64,{b64("space-grotesk-latin-500-normal.woff2")}) format('woff2')}}
@font-face{{font-family:IN;font-weight:500;src:url(data:font/woff2;base64,{b64("inter-latin-500-normal.woff2")}) format('woff2')}}
.sg{{font-family:SG,'Segoe UI',Helvetica,Arial,sans-serif;font-weight:700}}
.sg5{{font-family:SG,'Segoe UI',Helvetica,Arial,sans-serif;font-weight:500}}
.in{{font-family:IN,'Segoe UI',Helvetica,Arial,sans-serif;font-weight:500}}
</style>"""

# Shared paint: backdrop, blurs, the specular edge, the sheen and the shadow.
DEFS = """<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1030"/><stop offset=".5" stop-color="#150c3d"/><stop offset="1" stop-color="#05131f"/></linearGradient>
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity=".6"/><stop offset=".45" stop-color="#ffffff" stop-opacity=".2"/><stop offset="1" stop-color="#ffffff" stop-opacity=".1"/></linearGradient>
<linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity=".2"/><stop offset=".5" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
<filter id="soft" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="34"/></filter>
<filter id="frost" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="56"/></filter>
<filter id="glow" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="5"/></filter>
<filter id="shadow" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="12" stdDeviation="14" flood-color="#020617" flood-opacity=".55"/></filter>"""


def orb(cx, cy, r, color, dx=0, dy=0, dur=0, opacity=.85):
    move = (f'<animateTransform attributeName="transform" type="translate" values="0 0;{dx} {dy};0 0" dur="{dur}s" '
            f'repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>') if dur else ""
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}" opacity="{opacity}">{move}</circle>'


def glass(x, y, w, h, key, rx=22):
    """One frosted panel. Needs <g id="orbs"> in defs. Returns (defs, markup)."""
    defs = f'<clipPath id="c{key}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/></clipPath>'
    body = (
        # shadow under the pane
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="#050818" fill-opacity=".5" filter="url(#shadow)"/>'
        f'<g clip-path="url(#c{key})">'
        # frost: the orbs again, blurred harder and nudged, as if seen through the glass
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#0c1034"/>'
        f'<use href="#orbs" filter="url(#frost)" transform="translate(10 -6)"/>'
        # the pane itself, then the sheen on its top half
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#ffffff" fill-opacity=".15"/>'
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#sheen)"/>'
        # inner glow
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="none" stroke="#ffffff" stroke-opacity=".35" stroke-width="5" filter="url(#glow)"/>'
        f'</g>'
        # 1px specular edge
        f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="{rx - .5}" fill="none" stroke="url(#edge)" stroke-width="1"/>'
    )
    return defs, body


def frame(W, H, label, orbs, panes, content, rx=20):
    """Whole SVG: backdrop + orbs, then the panes, then the text."""
    pane_defs = "".join(d for d, _ in panes)
    pane_body = "".join(b for _, b in panes)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(label)}">'
            f'{FONTS}<defs>{DEFS}<clipPath id="all"><rect width="{W}" height="{H}" rx="{rx}"/></clipPath>'
            f'<g id="orbs">{orbs}</g>{pane_defs}</defs>'
            f'<g clip-path="url(#all)"><rect width="{W}" height="{H}" fill="url(#bg)"/><use href="#orbs" filter="url(#soft)"/>'
            f'{pane_body}{content}</g>'
            f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="{rx - .5}" fill="none" stroke="#ffffff" stroke-opacity=".1"/></svg>')


def fit(text, size, max_w, em=.56):
    return round(min(size, max_w / max(1, len(text) * em)), 1)


def header(p):
    W, H = 850, 220
    orbs = (orb(130, 30, 130, INDIGO, 50, 30, 14) + orb(720, 200, 140, CYAN, -60, -24, 17, .7)
            + orb(430, 250, 110, VIOLET, 40, -40, 12) + orb(800, 10, 70, PINK, -30, 24, 15, .6))
    pane = glass(26, 24, 798, 172, "h", 24)
    user = "@" + p["username"]
    pw = round(len(user) * 7.5 + 44)
    # two glass beads on the right: the "liquid" part
    beads = ""
    for i, (cx, cy, r, dur) in enumerate([(716, 104, 46, 7), (772, 142, 22, 5)]):
        beads += (f'<g><circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#bead)" stroke="url(#edge)" stroke-width="1"/>'
                  f'<ellipse cx="{cx - r * .32}" cy="{cy - r * .42}" rx="{r * .36}" ry="{r * .2}" fill="#ffffff" fill-opacity=".7" filter="url(#spec)" transform="rotate(-28 {cx - r * .32} {cy - r * .42})"/>'
                  f'<path d="M{cx - r * .62} {cy + r * .5} A{r * .8} {r * .8} 0 0 0 {cx + r * .62} {cy + r * .5}" fill="none" stroke="#ffffff" stroke-opacity=".35" stroke-width="1.5" stroke-linecap="round"/>'
                  f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {-5 + i * 9};0 0" dur="{dur}s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/></g>')
    extra = ('<radialGradient id="bead" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#ffffff" stop-opacity=".45"/>'
             '<stop offset=".55" stop-color="#ffffff" stop-opacity=".1"/><stop offset="1" stop-color="#ffffff" stop-opacity=".22"/></radialGradient>'
             '<filter id="spec" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.2"/></filter>')
    name = p["name"]
    content = (
        f'<defs>{extra}</defs>'
        f'<text x="62" y="66" {MONO} font-size="11.5" letter-spacing="2.4" fill="#ffffff" fill-opacity=".7">HELLO, I AM</text>'
        f'<text x="60" y="112" class="sg" font-size="{fit(name, 46, 560, .58)}" letter-spacing="-1" fill="#ffffff">{esc(name)}</text>'
        f'<text x="62" y="141" class="in" font-size="{fit(p["tagline"], 17, 560, .52)}" fill="#e2e8ff" fill-opacity=".92">{esc(p["tagline"])}</text>'
        f'<rect x="62" y="156" width="{pw}" height="24" rx="12" fill="#ffffff" fill-opacity=".12" stroke="#ffffff" stroke-opacity=".28"/>'
        f'<circle cx="77" cy="168" r="4" fill="{CYAN}"><animate attributeName="opacity" values="1;.35;1" dur="2s" repeatCount="indefinite"/></circle>'
        f'<text x="89" y="172.5" {MONO} font-size="12" fill="#ffffff" fill-opacity=".9">{esc(user)}</text>'
        f'{beads}')
    return frame(W, H, f'{name}. {p["tagline"]}.', orbs, [pane], content)


def bento(p):
    W, H = 850, 430
    orbs = (orb(90, 70, 170, INDIGO, 30, 24, 18) + orb(470, 400, 190, VIOLET, -30, -20, 21, .8)
            + orb(790, 60, 160, CYAN, -24, 30, 16, .7) + orb(690, 420, 120, PINK, 20, -24, 19, .55))
    panes = [glass(24, 24, 490, 382, "a"), glass(530, 24, 296, 214, "b"), glass(530, 254, 296, 152, "c")]
    stack = p["stack"][:8]
    badges = ""
    for i, s in enumerate(stack):
        x, y = 48 + (i % 2) * 225, 116 + (i // 2) * 68
        badges += (f'<rect x="{x}" y="{y}" width="209" height="54" rx="16" fill="#ffffff" fill-opacity=".1" stroke="url(#edge)"/>'
                   f'<rect x="{x + 10}" y="{y + 10}" width="34" height="34" rx="10" fill="{s["color"]}"/>'
                   f'<rect x="{x + 10}" y="{y + 10}" width="34" height="17" rx="10" fill="#ffffff" fill-opacity=".16"/>'
                   f'<text x="{x + 27}" y="{y + 32}" text-anchor="middle" class="sg" font-size="{13 if len(s["mark"]) < 3 else 11}" fill="{s["ink"]}">{esc(s["mark"])}</text>'
                   f'<text x="{x + 58}" y="{y + 33}" class="in" font-size="16.5" fill="#ffffff">{esc(s["name"])}</text>')
    f, pf = p["focus"], p["portfolio"]
    points = "".join(
        f'<circle cx="558" cy="{125 + i * 28}" r="3" fill="{c}"/><text x="572" y="{130 + i * 28}" class="in" font-size="{fit(t, 13.5, 230, .52)}" fill="#e2e8ff">{esc(t)}</text>'
        for i, (t, c) in enumerate(zip(f["points"][:3], (CYAN, VIOLET, PINK))))
    content = (
        f'<text x="48" y="60" {MONO} font-size="11.5" letter-spacing="2.2" fill="#ffffff" fill-opacity=".7">TECH STACK</text>'
        f'<text x="48" y="92" class="sg" font-size="23" letter-spacing="-.4" fill="#ffffff">What I build with</text>{badges}'
        f'<text x="554" y="60" {MONO} font-size="11.5" letter-spacing="2.2" fill="#ffffff" fill-opacity=".7">CURRENT FOCUS</text>'
        f'<circle cx="796" cy="56" r="5" fill="#4ade80"><animate attributeName="r" values="4;6.5;4" dur="1.8s" repeatCount="indefinite"/></circle>'
        f'<text x="554" y="94" class="sg" font-size="{fit(f["title"], 23, 248, .56)}" letter-spacing="-.4" fill="#ffffff">{esc(f["title"])}</text>{points}'
        f'<text x="554" y="290" {MONO} font-size="11.5" letter-spacing="2.2" fill="#ffffff" fill-opacity=".7">LIVE PORTFOLIO</text>'
        f'<text x="554" y="324" class="sg" font-size="{fit(pf["host"], 21, 248, .56)}" letter-spacing="-.3" fill="#ffffff">{esc(pf["host"])}</text>'
        f'<text x="554" y="348" class="sg5" font-size="16" fill="{CYAN}">{esc(pf["domain"])}</text>'
        f'<text x="554" y="382" class="in" font-size="13" fill="#e2e8ff" fill-opacity=".85">{esc(pf["note"])}</text>')
    label = ("Tech stack: " + ", ".join(s["name"] for s in stack) + f'. Current focus: {f["title"]}: ' + "; ".join(f["points"])
             + f'. Live portfolio: {pf["host"]}{pf["domain"]}.')
    return frame(W, H, label, orbs, panes, content), label


def project(pr, i):
    W, H = 420, 170
    a, b = [(INDIGO, CYAN), (VIOLET, PINK), (CYAN, VIOLET), (PINK, INDIGO)][i % 4]
    orbs = orb(60, 20, 110, a, 30, 20, 15) + orb(380, 170, 120, b, -30, -20, 18, .7)
    pane = glass(10, 10, 400, 150, "p", 20)
    lines = textwrap.wrap(pr["description"], 48)
    if len(lines) > 2:
        lines = [lines[0], textwrap.shorten(" ".join(lines[1:]), 48, placeholder="...")]
    desc = "".join(f'<text x="32" y="{82 + k * 21}" class="in" font-size="14" fill="#e2e8ff" fill-opacity=".92">{esc(t)}</text>' for k, t in enumerate(lines))
    content = (
        f'<text x="32" y="52" class="sg" font-size="{fit(pr["repo"], 22, 350, .58)}" letter-spacing="-.3" fill="#ffffff">{esc(pr["repo"])}</text>{desc}'
        f'<circle cx="38" cy="137" r="5.5" fill="{pr.get("language_color", "#94a3b8")}" stroke="#ffffff" stroke-opacity=".5"/>'
        f'<text x="51" y="142" class="in" font-size="13.5" fill="#ffffff">{esc(pr.get("language", ""))}</text>'
        f'<text x="388" y="142" text-anchor="end" {MONO} font-size="12.5" fill="#ffffff" fill-opacity=".8">open repo -&gt;</text>')
    return frame(W, H, f'{pr["repo"]}: {pr["description"]}', orbs, [pane], content, rx=18)


def badge(link):
    logo = f'&logo={link["logo"]}&logoColor=white' if link.get("logo") else ""
    src = f'https://img.shields.io/badge/{link["label"].replace("-", "--").replace(" ", "_")}-{link["color"]}?style=for-the-badge{logo}'
    return f'  <a href="{esc(link["url"])}"><img src="{src}" alt="{esc(link["label"])}"></a>'


def main():
    p = json.loads((ROOT / "profile.json").read_text())
    user = p["username"]
    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)
    (assets / "header-glass.svg").write_text(header(p))
    bento_svg, bento_label = bento(p)
    (assets / "bento-stack.svg").write_text(bento_svg)
    projects = p.get("projects", [])[:4]
    for i, pr in enumerate(projects):
        (assets / f"project-glass-{i + 1}.svg").write_text(project(pr, i))

    links = [l for l in p.get("links", []) if l.get("url")]  # a link with no URL yet is left out
    md = [f'<p align="center">\n  <img src="assets/header-glass.svg" width="100%" alt="{esc(p["name"])}. {esc(p["tagline"])}.">\n</p>']
    if links:
        md.append('<p align="center">\n' + "\n".join(badge(l) for l in links) + "\n</p>")
    md.append(f'<p align="center">\n  <img src="assets/bento-stack.svg" width="100%" alt="{esc(bento_label)}">\n</p>')
    if projects:
        md.append('<h3 align="center">Featured projects</h3>')
        md.append('<p align="center">\n' + "\n".join(
            f'  <a href="https://github.com/{user}/{pr["repo"]}"><img src="assets/project-glass-{i + 1}.svg" width="49%" alt="{esc(pr["repo"])}: {esc(pr["description"])}"></a>'
            for i, pr in enumerate(projects)) + "\n</p>")
    md.append(f'<p align="center">\n  <img src="profile/city-3d.svg" width="100%" alt="{esc(user)}\'s last 12 months of contributions as an animated 3D city, one building per day, with commits, pull requests, stars, forks, repos, best streak and top languages. Updated daily.">\n</p>')
    md.append(f'<p align="center">\n  <img src="profile/fish.svg" width="100%" alt="Fish tank: a fish swims through the empty days of {esc(user)}\'s contribution graph and eats the food in them, while every day with contributions stays. Updated daily.">\n</p>')
    (ROOT / "README.md").write_text("\n\n".join(md) + "\n")
    print(f"wrote README.md and {len(list(assets.glob('*.svg')))} glass panels")


if __name__ == "__main__":
    main()
