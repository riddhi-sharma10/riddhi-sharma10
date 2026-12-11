"""Build a GitHub profile README and its SVG cards from profile.json.

Usage:
    python build.py                 # writes README.md and assets/ one folder up
    python build.py --out some/dir  # writes them somewhere else

No third-party packages are needed.
"""
import argparse, html, json, os, textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
esc = lambda s: html.escape(str(s), quote=False)

THEMES = {
    "light": dict(card="#f6f8fa", stroke="#d0d7de", fg="#1f2328", mute="#656d76", acc="#4a6fa5", chip="#ffffff"),
    "dark": dict(card="#161b22", stroke="#30363d", fg="#e6edf3", mute="#8b949e", acc="#8aa7d1", chip="#0d1117"),
}
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"


def wrap(w, h, body, t):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<style>
.fg{{fill:{t["fg"]};font-family:{SANS}}} .mu{{fill:{t["mute"]};font-family:{SANS}}} .mo{{fill:{t["mute"]};font-family:{MONO}}} .ac{{fill:{t["acc"]};font-family:{MONO}}} .fgm{{fill:{t["fg"]};font-family:{MONO}}}
.card{{fill:{t["card"]};stroke:{t["stroke"]};stroke-width:1}} .ln{{stroke:{t["stroke"]};stroke-width:1}}
.ic{{stroke:{t["acc"]};stroke-width:1.6;fill:none;stroke-linecap:round;stroke-linejoin:round}}
.in{{opacity:0;animation:r .7s cubic-bezier(.2,.7,.2,1) forwards}} @keyframes r{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
.dr{{stroke:{t["acc"]};stroke-width:2;stroke-dasharray:120;stroke-dashoffset:120;animation:d 1.1s .5s ease forwards}} @keyframes d{{to{{stroke-dashoffset:0}}}}
@media (prefers-reduced-motion:reduce){{.in{{animation:none;opacity:1}}.dr{{animation:none;stroke-dashoffset:0}}}}
</style><g class="in">{body}</g></svg>'''


class Builder:
    def __init__(self, cfg, out):
        self.cfg, self.out = cfg, out
        os.makedirs(os.path.join(out, "assets"), exist_ok=True)

    def save(self, name, fn):
        for mode, t in THEMES.items():
            with open(os.path.join(self.out, "assets", f"{name}-{mode}.svg"), "w", encoding="utf8") as f:
                f.write(fn(t))

    # ---- header ----
    def header(self):
        c = self.cfg
        tl = c["tagline"]
        def fn(t):
            rows = "".join(
                f'<text class="mo" x="560" y="{84+i*19}" font-size="11">{esc(k)}</text>'
                f'<text class="fgm" x="790" y="{84+i*19}" font-size="11" text-anchor="end" font-weight="600">{esc(v)}</text>'
                for i, (k, v) in enumerate(c["about"][:5]))
            b = f'''<rect class="card" x=".5" y=".5" width="839" height="199" rx="12"/>
<text class="mu" x="40" y="62" font-size="15">{esc(c["greeting"])}</text>
<text class="fg" x="38" y="116" font-size="52" font-weight="700" letter-spacing="-1.5">{esc(c["name"])}</text>
<line class="dr" x1="40" y1="132" x2="160" y2="132"/>
<text class="mu" x="40" y="162" font-size="16">{esc(tl["prefix"])}<tspan font-weight="600" style="fill:{t["fg"]}">{esc(tl["bold1"])}</tspan>{esc(tl["middle"])}<tspan font-weight="600" style="fill:{t["fg"]}">{esc(tl["bold2"])}</tspan></text>
<text class="mo" x="40" y="184" font-size="11.5">{esc(c["subline"])}</text>
<rect x="540" y="30" width="256" height="140" rx="8" fill="{t["chip"]}" stroke="{t["stroke"]}"/>
<text class="mo" x="560" y="54" font-size="10.5">about me</text><line class="ln" x1="560" y1="62" x2="776" y2="62"/>
{rows}'''
            return wrap(840, 200, b, t)
        self.save("header", fn)

    # ---- link pills ----
    ICONS = {
        "linkedin": '<rect class="ic" x="0" y="0" width="16" height="16" rx="3"/><path class="ic" d="M4.5 7v5M4.5 4.5v.1M8 12V7m0 2.2c0-1.4 1-2.2 2.2-2.2s1.8.8 1.8 2.2V12"/>',
        "email": '<rect class="ic" x="0" y="2" width="16" height="12" rx="2"/><path class="ic" d="M1 4l7 5 7-5"/>',
        "github": '<circle class="ic" cx="8" cy="8" r="7"/><path class="ic" d="M5.5 14v-2.3c-1.8.5-2.3-.8-2.3-.8M10.5 14v-2.3c0-.8.1-1.3-.5-1.8 2-.2 3-1 3-2.8 0-.7-.3-1.3-.7-1.8.1-.6.1-1.3-.2-1.9 0 0-.8 0-1.9.8a6 6 0 00-3.4 0C5.7 3.4 4.9 3.4 4.9 3.4c-.3.6-.3 1.3-.2 1.9-.4.5-.7 1.1-.7 1.8 0 1.8 1 2.6 3 2.8-.4.4-.5.9-.5 1.5"/>',
        "leetcode": '<path class="ic" d="M5.5 4L1.5 8l4 4M10.5 4l4 4-4 4M9 2.5l-2 11"/>',
        "website": '<circle class="ic" cx="8" cy="8" r="7"/><path class="ic" d="M1 8h14M8 1c2.2 2 2.2 12 0 14M8 1c-2.2 2-2.2 12 0 14"/>',
    }

    def pills(self):
        for i, l in enumerate(self.cfg["links"]):
            label = l["label"]; w = int(len(label) * 8.2 + 62)
            icon = self.ICONS.get(l["type"], self.ICONS["website"])
            def fn(t, label=label, w=w, icon=icon):
                b = f'<rect class="card" x=".5" y=".5" width="{w-1}" height="39" rx="20"/><g transform="translate(18,12)">{icon}</g><text class="fg" x="44" y="25" font-size="14" font-weight="600">{esc(label)}</text>'
                return wrap(w, 40, b, t)
            self.save(f"link-{i}", fn)

    # ---- cards ----
    ARROW = '<path class="ic" d="M0 6h11M6.5 1.5L11 6l-4.5 4.5"/>'
    LOCK = '<rect class="ic" x="0" y="5" width="10" height="7" rx="1.5"/><path class="ic" d="M2.2 5V3.4a2.8 2.8 0 015.6 0V5"/>'

    def card_svg(self, t, title, desc, tags, corner, meta):
        lines = textwrap.wrap(desc, 58)[:3]
        ds = "".join(f'<text class="mu" x="22" y="{62+i*17}" font-size="12.5">{esc(l)}</text>' for i, l in enumerate(lines))
        x = 22; tg = ""
        for tag in tags:
            w = int(len(tag) * 6.5 + 18)
            tg += f'<rect x="{x}" y="100" width="{w}" height="20" rx="10" fill="none" stroke="{t["acc"]}" stroke-opacity=".7"/><text class="ac" x="{x+w/2}" y="114" font-size="10.5" text-anchor="middle">{esc(tag)}</text>'
            x += w + 6
        b = (f'<rect class="card" x=".5" y=".5" width="409" height="131" rx="10"/>'
             f'<text class="fg" x="22" y="38" font-size="15" font-weight="600">{esc(title)}</text>{corner}{ds}{tg}{meta}')
        return wrap(410, 132, b, t)

    def projects(self):
        for p in self.cfg.get("projects", []):
            private = not p.get("url")
            corner = (f'<g transform="translate(374,28)">{self.LOCK}</g>' if private else f'<g transform="translate(372,28)">{self.ARROW}</g>')
            meta = f'<text class="mo" x="388" y="114" font-size="10.5" text-anchor="end">{"private repo" if private else "public repo"}</text>'
            self.save("proj-" + p["id"], lambda t, p=p, corner=corner, meta=meta: self.card_svg(t, p["title"], p["description"], p["tags"], corner, meta))

    def highlights(self):
        for h in self.cfg.get("highlights", []):
            corner = f'<text class="mo" x="388" y="38" font-size="10.5" text-anchor="end">{esc(h.get("kind",""))}</text>'
            self.save("hl-" + h["id"], lambda t, h=h, corner=corner: self.card_svg(t, h["title"], h["description"], h["tags"], corner, ""))

    # ---- experience ----
    def experience(self):
        e = self.cfg.get("experience")
        if not e: return
        n = len(e["bullets"]); H = 108 + (n - 1) * 26 + 30
        def fn(t):
            bl = "".join(f'<line x1="40" y1="{108+i*26-4}" x2="48" y2="{108+i*26-4}" stroke="{t["acc"]}" stroke-width="2"/><text class="mu" x="58" y="{108+i*26}" font-size="13.5">{esc(s)}</text>' for i, s in enumerate(e["bullets"]))
            b = f'''<rect class="card" x=".5" y=".5" width="839" height="{H-1}" rx="12"/>
<text class="fg" x="40" y="46" font-size="18" font-weight="600">{esc(e["title"])}</text>
<text class="mu" x="40" y="68" font-size="14">{esc(e["organisation"])}</text>
<text class="ac" x="800" y="46" font-size="12" text-anchor="end">{esc(e["period"])}</text>
<line class="ln" x1="40" y1="82" x2="800" y2="82"/>{bl}'''
            return wrap(840, H, b, t)
        self.save("experience", fn)

    # ---- stack ----
    def stack(self):
        cats = self.cfg.get("stack", [])
        if not cats: return
        def fn(t):
            out = ""; y = 26
            for c, items in cats:
                out += f'<text class="mo" x="28" y="{y+19}" font-size="12">{esc(c)}</text>'; x = 150
                for it in items:
                    w = int(len(it) * 7.3 + 22)
                    out += f'<rect x="{x}" y="{y}" width="{w}" height="28" rx="14" fill="{t["chip"]}" stroke="{t["stroke"]}"/><text class="fgm" x="{x+w/2}" y="{y+18.5}" font-size="12" text-anchor="middle">{esc(it)}</text>'
                    x += w + 8
                y += 40
            H = y + 8
            return wrap(840, H, f'<rect class="card" x=".5" y=".5" width="839" height="{H-1}" rx="12"/>{out}', t)
        self.save("stack", fn)

    # ---- README ----
    @staticmethod
    def pic(name, alt, extra=""):
        return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
                f'<img alt="{html.escape(alt)}" src="assets/{name}-light.svg" {extra}></picture>')

    @staticmethod
    def grid(items):
        return "\n\n".join(items[i] + ("&nbsp;" + items[i + 1] if i + 1 < len(items) else "") for i in range(0, len(items), 2))

    def readme(self):
        c = self.cfg; pic = self.pic
        parts = [pic("header", c["alt_text"], 'width="100%"'), ""]
        pills = []
        for i, l in enumerate(c["links"]):
            pills.append(f'<a href="{l["url"]}">{pic(f"link-{i}", l["label"])}</a>')
        parts += ["&nbsp;\n".join(pills), "", "<br>", ""]
        if c.get("projects"):
            cards = []
            for p in c["projects"]:
                img = pic("proj-" + p["id"], p["title"], 'width="49%"')
                cards.append(f'<a href="{p["url"]}">{img}</a>' if p.get("url") else img)
            parts += ["### projects", "", self.grid(cards), "", "<br>", ""]
        if c.get("experience"):
            e = c["experience"]
            parts += ["### experience", "", pic("experience", f'{e["title"]}, {e["organisation"]}', 'width="100%"'), "", "<br>", ""]
        if c.get("highlights"):
            parts += ["### highlights", "", self.grid([pic("hl-" + h["id"], h["title"], 'width="49%"') for h in c["highlights"]]), "", "<br>", ""]
        if c.get("stack"):
            parts += ["### stack", "", pic("stack", "Technology stack", 'width="100%"'), ""]
        with open(os.path.join(self.out, "README.md"), "w", encoding="utf8") as f:
            f.write("\n".join(parts))

    def run(self):
        self.header(); self.pills(); self.projects(); self.highlights(); self.experience(); self.stack(); self.readme()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=os.path.join(HERE, "profile.json"))
    ap.add_argument("--out", default=os.path.dirname(HERE))
    a = ap.parse_args()
    with open(a.config, encoding="utf8") as f:
        cfg = json.load(f)
    Builder(cfg, a.out).run()
    print("Built README.md and assets/ in", a.out)
