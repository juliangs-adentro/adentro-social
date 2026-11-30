#!/usr/bin/env python3
"""Adentro VA social cards: teal and gold, Fraunces + Figtree.

Usage:
  python3 kit/make_card.py spec.json            # one card or a list of cards
Spec (one object, or a list of objects):
  {
    "out": "2026-12-07/jeremy-square.png",   # path, relative to the repo root
    "size": "square",        # square 1080x1080 | landscape 1200x627 | google 1200x900 | story 1080x1920
    "kind": "headline",      # headline | quote
    "kicker": "Client story",              # small gold label at the top (optional)
    "text": "You didn't start your business to do *admin.*",   # *words* = gold italic
    "attribution": "Jeremy Pang, Founder, School of Wok",       # quote cards
    "footer": "Back office & bespoke systems"                   # optional; adentro.co.uk always shown
  }
Needs: pip install playwright && python3 -m playwright install chromium (if not already present).
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = (ROOT / "kit" / "fonts").as_uri()
SIZES = {"square": (1080, 1080), "landscape": (1200, 627), "google": (1200, 900), "story": (1080, 1920)}
TEAL, GOLD, INK, MUTED, RING = "#0d2b2b", "#d9a441", "#f4efe6", "#b9c6c3", "#2c4a48"


def rich(text):
    t = html.escape(text, quote=False)
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", t)


def fit(kind, text, w, h):
    n = len(text)
    base = min(w, h)
    if kind == "quote":
        size = base * (0.062 if n < 120 else 0.052 if n < 200 else 0.044 if n < 300 else 0.038)
    else:
        size = base * (0.115 if n < 50 else 0.095 if n < 80 else 0.075)
    return round(size)


def page(spec):
    w, h = SIZES[spec.get("size", "square")]
    kind = spec.get("kind", "headline")
    text = spec["text"]
    fs = fit(kind, text, w, h)
    pad = round(min(w, h) * 0.078)
    small = max(16, round(min(w, h) * 0.02))
    kicker = html.escape(spec.get("kicker", ""))
    footer = html.escape(spec.get("footer", "Back office & bespoke systems"))
    attrib = html.escape(spec.get("attribution", ""))
    q_open = "&#8220;" if kind == "quote" else ""
    q_close = "&#8221;" if kind == "quote" else ""
    style_text = "font-style:italic;" if kind == "quote" else ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:'Fraunces';font-weight:100 900;src:url({FONTS}/fraunces-opsz-normal.woff2)}}
@font-face{{font-family:'Fraunces';font-style:italic;font-weight:100 900;src:url({FONTS}/fraunces-opsz-italic.woff2)}}
@font-face{{font-family:'Figtree';font-weight:400;src:url({FONTS}/figtree-400.woff2)}}
@font-face{{font-family:'Figtree';font-weight:600;src:url({FONTS}/figtree-600.woff2)}}
body{{margin:0}}
.c{{width:{w}px;height:{h}px;box-sizing:border-box;padding:{pad}px;background:{TEAL};color:{INK};position:relative;overflow:hidden;display:flex;flex-direction:column;justify-content:space-between}}
.c:before{{content:'';position:absolute;right:-{round(w*0.22)}px;top:-{round(w*0.22)}px;width:{round(w*0.62)}px;height:{round(w*0.62)}px;border-radius:50%;border:1.5px solid {RING}}}
.k{{font-family:Figtree,sans-serif;font-weight:600;font-size:{small}px;letter-spacing:.18em;text-transform:uppercase;color:{GOLD};min-height:1em}}
.t{{font-family:Fraunces,serif;font-weight:300;font-size:{fs}px;line-height:{1.22 if kind=='quote' else 1.05};letter-spacing:-.015em;{style_text}position:relative}}
.t em{{font-style:italic;color:{GOLD}}}
.a{{margin-top:{round(fs*0.7)}px;font-family:Figtree,sans-serif;font-weight:600;font-size:{round(small*1.15)}px;color:{MUTED}}}
.f{{font-family:Figtree,sans-serif;font-weight:600;font-size:{small}px;letter-spacing:.14em;text-transform:uppercase;color:{MUTED};display:flex;justify-content:space-between;gap:24px}}
.f b{{color:{INK};font-weight:600}}
</style></head><body><div class="c">
<div class="k">{kicker}</div>
<div><div class="t">{q_open}{rich(text)}{q_close}</div>{f'<div class="a">{attrib}</div>' if attrib else ''}</div>
<div class="f"><span>{footer}</span><b>adentro.co.uk</b></div>
</div></body></html>"""


def main():
    specs = json.loads(Path(sys.argv[1]).read_text())
    if isinstance(specs, dict):
        specs = [specs]
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for s in specs:
            w, h = SIZES[s.get("size", "square")]
            out = ROOT / s["out"]
            out.parent.mkdir(parents=True, exist_ok=True)
            tmp = ROOT / "kit" / ".card.html"
            tmp.write_text(page(s))
            pg = b.new_context(viewport={"width": w, "height": h}).new_page()
            pg.goto(tmp.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
            over = pg.evaluate("document.querySelector('.c').scrollHeight > document.querySelector('.c').clientHeight")
            pg.screenshot(path=str(out))
            print(("WARNING text overflows: " if over else "ok ") + str(out.relative_to(ROOT)))
            pg.close(); tmp.unlink()
        b.close()


if __name__ == "__main__":
    main()
