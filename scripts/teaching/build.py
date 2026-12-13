"""Build the QLY802 lecture decks: inline engine.css, the deck file and engine.js
into one self-contained page per session, teaching/lectures/buoi-0N.html.
Run from the repository root: python3 scripts/teaching/build.py"""
import pathlib, sys

HERE = pathlib.Path(__file__).parent
ROOT = HERE.parent.parent
OUT = ROOT / "teaching" / "lectures"
OUT.mkdir(parents=True, exist_ok=True)

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>QLY802 · Session {n}</title>
<link rel="icon" href="../../assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,400;6..72,600&family=Be+Vietnam+Pro:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet">
<style>
{css}
</style>
</head>
<body>
<div class="sky" id="skyA"></div><div class="sky" id="skyB"></div>
<div id="hud"><span class="c"></span><span class="s"></span></div>
<a id="back" href="../../teaching.html"></a>
<div id="stage"></div>
<div id="nav"></div><div id="pg"></div><div id="hint"></div>
<div id="lang" role="group" aria-label="Language / Ngôn ngữ"><button type="button" data-l="vi">VI</button><button type="button" data-l="en">EN</button></div>
<div id="tip"></div>
<script>
window.FIG = {{}};
{deck}
</script>
<script>
{engine}
</script>
</body>
</html>
"""

def main(which):
    css = (HERE / "engine.css").read_text(encoding="utf-8")
    eng = (HERE / "engine.js").read_text(encoding="utf-8")
    for f in sorted((HERE / "decks").glob("s0*.js")):
        n = int(f.stem[1:])
        if which and n not in which:
            continue
        deck = f.read_text(encoding="utf-8")
        html = TEMPLATE.format(n=n, css=css, deck=deck, engine=eng)
        out = OUT / f"buoi-{n:02d}.html"
        out.write_text(html, encoding="utf-8")
        print(out.relative_to(ROOT), f"{len(html)/1024:.0f} KB")

if __name__ == "__main__":
    main({int(a) for a in sys.argv[1:]})
