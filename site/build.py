# -*- coding: utf-8 -*-
#!/usr/bin/env python3
"""Independent bilingual Werewolf Local landing page generator."""
import argparse
import html
import json
import re
import shutil
from pathlib import Path

H = html.escape


def build(repo, out):
    cfg = json.loads((repo / "site/project.json").read_text())
    cs = json.loads((repo / "site/content.json").read_text())
    out.mkdir(parents=True, exist_ok=True)
    media = out / "media"
    media.mkdir(exist_ok=True)

    shutil.copy(repo / "site/style.css", out / "style.css")
    for src, dest in [
        ("docs/readme/banner.png", "banner.png"),
        ("docs/readme/assets/frankie.svg", "signature.svg"),
    ]:
        shutil.copy(repo / src, media / dest)
    for name in ["home", "setup", "host", "player"]:
        shutil.copy(repo / f"site/assets/{name}-current.png", media / f"{name}.png")

    (out / ".nojekyll").touch()

    for lang, c in cs.items():
        zh = lang == "zh"
        pre = "../" if zh else "./"
        dest = out / "zh" if zh else out
        dest.mkdir(exist_ok=True)

        features_html = "".join(
            f"<article><h3>{H(title)}</h3><p>{H(body)}</p></article>"
            for title, body in c["features"]
        )
        galleries_html = "".join(
            f'<figure><a href="{pre}media/{name}.png">'
            f'<img src="{pre}media/{name}.png" alt="{H(cap)}" loading="lazy">'
            f"</a><figcaption>{H(cap)}</figcaption></figure>"
            for name, cap in zip(["home", "setup", "host", "player"], c["captions"])
        )
        steps_html = "".join(
            f"<li><h3>{H(title)}</h3><p>{H(body)}</p></li>"
            for title, body in c["setup_steps"]
        )
        headline_html = "<br>".join(H(line) for line in c["headline"].split("\n"))
        canonical = cfg["pages_url"] + ("zh/" if zh else "")

        page = (
            f'<!doctype html><html lang="{"zh-CN" if zh else "en"}"><head>'
            f'<meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{H(c["title"])}</title>'
            f'<meta name="description" content="{H(c["intro"])}">'
            f'<meta name="theme-color" content="#09090b">'
            f'<link rel="stylesheet" href="{pre}style.css">'
            f'<link rel="canonical" href="{canonical}">'
            f'<link rel="alternate" hreflang="en" href="{cfg["pages_url"]}">'
            f'<link rel="alternate" hreflang="zh-CN" href="{cfg["pages_url"]}zh/">'
            f'<meta property="og:type" content="website">'
            f'<meta property="og:title" content="Werewolf Local">'
            f'<meta property="og:description" content="{H(c["intro"])}">'
            f'<meta property="og:url" content="{canonical}">'
            f'<meta property="og:image" content="{cfg["pages_url"]}media/banner.png">'
            f"</head><body>"
            f'<a class="skip" href="#main">{H(c["skip"])}</a>'
            f'<header class="shell">'
            f'<a class="brand" href="{pre}">WEREWOLF <span>LOCAL</span></a>'
            f'<nav aria-label="{"页面导航" if zh else "Page navigation"}">'
            f'<a href="#features">{H(c["nav"][0])}</a>'
            f'<a href="#screens">{H(c["nav"][1])}</a>'
            f'<a href="#start">{H(c["nav"][2])}</a>'
            f'<a href="{pre}" lang="en" {"aria-current=\"page\"" if not zh else ""}>EN</a>'
            f'<a href="{pre}zh/" lang="zh-CN" {"aria-current=\"page\"" if zh else ""}>中文</a>'
            f"</nav></header>"
            f'<main class="shell" id="main">'
            f'<section class="hero">'
            f"<div><h1>{headline_html}</h1>"
            f'<p class="lead">{H(c["intro"])}</p>'
            f'<a class="button" href="#start">{H(c["open"])} ↓</a></div>'
            f'<figure class="hero-screen">'
            f'<img src="{pre}media/setup.png" width="1468" height="1247" alt="{H(c["captions"][1])}" fetchpriority="high">'
            f"</figure></section>"
            f'<section class="section" id="features">'
            f'<h2>{H(c["features_title"])}</h2>'
            f'<p class="lead narrow">{H(c["features_lead"])}</p>'
            f'<div class="features">{features_html}</div>'
            f"</section>"
            f'<section class="section" id="screens">'
            f'<h2>{H(c["gallery_title"])}</h2>'
            f'<div class="gallery">{galleries_html}</div>'
            f"</section>"
            f'<section class="section runtime" id="start">'
            f'<div><h2>{H(c["run_title"])}</h2>'
            f'<p>{H(c["run"])}</p>'
            f'<ol class="steps">{steps_html}</ol>'
            f'<a class="button" href="https://github.com/{cfg["repository"]}">{H(c["setup_cta"])} ↗</a>'
            f"</div></section>"
            f"</main>"
            f'<footer class="shell">'
            f'<img src="{pre}media/signature.svg" width="90" height="38" alt="Frankie">'
            f'<span>{H(c["footer"])}</span>'
            f'<a href="https://github.com/{cfg["repository"]}" style="margin-left:auto">{H(c["source"])} ↗</a>'
            f"</footer></body></html>"
        )
        (dest / "index.html").write_text(page)
    print(out)


def _sync_brand_assets(repo, out):
    public = repo / "client/public"
    for filename in [
        "favicon.svg",
        "apple-touch-icon.png",
        "frankie-werewolf-lockup.svg",
        "frankie-werewolf-lockup-dark.svg",
    ]:
        shutil.copyfile(public / filename, out / filename)
    for page in out.rglob("*.html"):
        prefix = "../" * (len(page.relative_to(out).parts) - 1)
        content = page.read_text()
        content = re.sub(
            r'<link[^>]+rel=["\'](?:icon|apple-touch-icon)["\'][^>]*>', "", content
        )
        links = (
            f'<link rel="icon" type="image/svg+xml" href="{prefix}favicon.svg">'
            f'<link rel="apple-touch-icon" href="{prefix}apple-touch-icon.png">'
        )
        content = content.replace("</head>", links + "</head>")
        page.write_text(content)


_build_content = build


def build(repo, out):
    _build_content(repo, out)
    _sync_brand_assets(repo, out)


def _add_family_navigation(repo, out):
    series = out / "series"
    series.mkdir(exist_ok=True)
    for icon in (repo / ".github/brand/series").glob("*.svg"):
        shutil.copyfile(icon, series / icon.name)
    for page in out.rglob("*.html"):
        prefix = "../" * (len(page.relative_to(out).parts) - 1)
        nav = '<nav aria-label="Frankie projects" style="display:flex;flex-wrap:wrap;justify-content:center;gap:4px;padding:28px 20px;max-width:100%;border-top:1px solid #8883"><a href="https://songhaifan.github.io/frankie-brain/" title="Frankie Brain" style="display:inline-flex;padding:6px"><img src="{prefix}series/brain.svg" width="28" height="28" alt="Frankie Brain" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-cards/" title="Frankie Cards" style="display:inline-flex;padding:6px"><img src="{prefix}series/cards.svg" width="28" height="28" alt="Frankie Cards" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-dictionary/" title="Blue Dictionary" style="display:inline-flex;padding:6px"><img src="{prefix}series/dictionary.svg" width="28" height="28" alt="Blue Dictionary" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-generative-art/" title="Frankie Generative Art Gallery" style="display:inline-flex;padding:6px"><img src="{prefix}series/generative-art.svg" width="28" height="28" alt="Frankie Generative Art Gallery" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-goal/" title="Frankie Goal" style="display:inline-flex;padding:6px"><img src="{prefix}series/goal.svg" width="28" height="28" alt="Frankie Goal" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-guitar/" title="Frankie Guitar" style="display:inline-flex;padding:6px"><img src="{prefix}series/guitar.svg" width="28" height="28" alt="Frankie Guitar" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-list/" title="Frank’s Life List" style="display:inline-flex;padding:6px"><img src="{prefix}series/list.svg" width="28" height="28" alt="Frank’s Life List" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-mbti/" title="Frankie MBTI" style="display:inline-flex;padding:6px"><img src="{prefix}series/mbti.svg" width="28" height="28" alt="Frankie MBTI" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-onitama/" title="Frankie Onitama" style="display:inline-flex;padding:6px"><img src="{prefix}series/onitama.svg" width="28" height="28" alt="Frankie Onitama" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-poker/" title="Frankie Poker" style="display:inline-flex;padding:6px"><img src="{prefix}series/poker.svg" width="28" height="28" alt="Frankie Poker" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-stocks/" title="Frankie Stocks" style="display:inline-flex;padding:6px"><img src="{prefix}series/stocks.svg" width="28" height="28" alt="Frankie Stocks" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-tarot/" title="Frankie Tarot" style="display:inline-flex;padding:6px"><img src="{prefix}series/tarot.svg" width="28" height="28" alt="Frankie Tarot" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-tarot-api/" title="Frankie Tarot API" style="display:inline-flex;padding:6px"><img src="{prefix}series/tarot-api.svg" width="28" height="28" alt="Frankie Tarot API" style="object-fit:contain;border:0;max-width:none"></a></nav>'
        nav = nav.replace("{prefix}", prefix)
        content = page.read_text().replace("</body>", nav + "</body>")
        page.write_text(content)


_build_native_intro = build


def build(repo, out):
    _build_native_intro(repo, out)
    _add_family_navigation(repo, out)

# Compose the public landing after source-derived demonstrations are built.
_original_build = build
def build(repo, out, *args, **kwargs):
    _original_build(repo, out, *args, **kwargs)
    from landing import redesign
    redesign(repo, out)
    _add_family_navigation(repo, out)

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--out',default='_site');a=ap.parse_args();build(Path(__file__).resolve().parents[1],Path(a.out).resolve())
