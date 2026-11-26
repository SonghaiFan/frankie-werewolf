#!/usr/bin/env python3
"""Independent bilingual Werewolf intro, using actual preset and icon sources."""
import argparse,html,json,re,shutil
from pathlib import Path
H=html.escape
ROLES=['WOLF','VILLAGER','SEER','WITCH','GUARD','HUNTER']
def build(repo,out):
 cfg=json.loads((repo/'site/project.json').read_text());cs=json.loads((repo/'site/content.json').read_text());out.mkdir(parents=True,exist_ok=True);media=out/'media';media.mkdir(exist_ok=True)
 for f in ['style.css','demo.js']:shutil.copy(repo/'site'/f,out/f)
 for src,dest in [('docs/readme/banner.png','banner.png'),('docs/readme/assets/frankie.svg','signature.svg')]:shutil.copy(repo/src,media/dest)
 for name in ['home','setup','host','player']:shutil.copy(repo/f'site/assets/{name}-current.png',media/f'{name}.png')
 raw=(repo/'client/src/components/RoleIcons.jsx').read_text()
 for role in ROLES:
  m=re.search(r'\b'+role+r': \(\s*(<svg.*?</svg>)\s*\)',raw,re.S);assert m,role
  svg=m.group(1)
  for a,b in [('strokeWidth','stroke-width'),('strokeLinecap','stroke-linecap'),('strokeLinejoin','stroke-linejoin')]:svg=svg.replace(a,b)
  svg=svg.replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" ')
  (media/(role.lower()+'.svg')).write_text(svg)
 settings=(repo/'client/src/components/GameSettings.jsx').read_text();presets={}
 for number,fields in re.findall(r'if \(num === (\d+)\) setGameConfig\(\{ ([^}]+) \}\)',settings):
  f=dict(re.findall(r'(\w+): (\w+)',fields));n=int(number);counts={r:0 for r in ROLES};counts['WOLF']=int(f['wolves'])
  for r in ['SEER','WITCH','GUARD','HUNTER']:counts[r]=int(f[r.lower()]=='true')
  counts['VILLAGER']=n-sum(counts.values());assert counts['VILLAGER']>=0;presets[number]=counts
 assert set(presets)=={'6','9','12'}
 (out/'.nojekyll').touch()
 for lang,c in cs.items():
  zh=lang=='zh';pre='../' if zh else './';dest=out/'zh' if zh else out;dest.mkdir(exist_ok=True)
  articles=lambda xs:''.join('<article><h3>'+H(a)+'</h3><p>'+H(b)+'</p></article>' for a,b in xs)
  labels={r:c['roles'][r][0] for r in ROLES}
  initial=''.join(f'<div class="role-count"><img src="{pre}media/{r.lower()}.svg" width="24" height="24" alt=""><strong>{presets["6"][r]}</strong><span>{H(labels[r])}</span></div>' for r in ROLES if presets['6'][r])
  rolelist=''.join(f'<details><summary><img src="{pre}media/{r.lower()}.svg" width="24" height="24" alt="">{H(a)}</summary><p>{H(b)}</p></details>' for r,(a,b) in c['roles'].items())
  galleries=''.join(f'<figure><a href="{pre}media/{name}.png"><img src="{pre}media/{name}.png" alt="{H(cap)}" loading="lazy"></a><figcaption>{H(cap)}</figcaption></figure>' for name,cap in zip(['home','setup','host','player'],c['captions']))
  data=json.dumps({'presets':presets,'labels':labels,'prefix':pre},ensure_ascii=False).replace('<',chr(92)+'u003c')
  page=f'''<!doctype html><html lang="{'zh-CN' if zh else 'en'}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Werewolf Local | {'局域网面杀' if zh else 'A local Wi-Fi table'}</title><meta name="description" content="{H(c['intro'])}"><meta name="theme-color" content="#09090b"><link rel="stylesheet" href="{pre}style.css"><link rel="canonical" href="{cfg['pages_url']+('zh/' if zh else '')}"><link rel="alternate" hreflang="en" href="{cfg['pages_url']}"><link rel="alternate" hreflang="zh-CN" href="{cfg['pages_url']}zh/"><meta property="og:type" content="website"><meta property="og:title" content="Werewolf Local"><meta property="og:description" content="{H(c['intro'])}"><meta property="og:url" content="{cfg['pages_url']+('zh/' if zh else '')}"><meta property="og:image" content="{cfg['pages_url']}media/banner.png"></head><body><a class="skip" href="#main">{H(c['skip'])}</a><header class="shell"><a class="brand" href="{pre}">WEREWOLF <span>LOCAL</span></a><nav aria-label="{'页面导航' if zh else 'Page navigation'}"><a href="#game">{c['nav'][0]}</a><a href="#use">{c['nav'][1]}</a><a href="#screens">{c['nav'][2]}</a><a href="{pre}" lang="en" {'aria-current="page"' if not zh else ''}>EN</a><a href="{pre}zh/" lang="zh-CN" {'aria-current="page"' if zh else ''}>中文</a></nav></header><main class="shell" id="main"><section class="hero"><div><h1>{'<br>'.join(H(t) for t in c['headline'].split(chr(10)))}</h1><p class="lead">{H(c['intro'])}</p><a class="button" href="#start">{H(c['open'])} ↓</a></div><figure class="hero-screen"><img src="{pre}media/setup.png" width="1468" height="1247" alt="{H(c['captions'][1])}" fetchpriority="high"></figure></section>
<section class="section" id="game"><h2>{H(c['concept_title'])}</h2><p class="lead narrow">{H(c['concept'])}</p><div class="features">{articles(c['features'])}</div></section>
<section class="section lineup"><div><h2>{H(c['demo_title'])}</h2><p>{H(c['demo_note'])}</p><div class="preset-controls" aria-label="{H(c['lineup'])}">{''.join(f'<button data-preset="{n}" aria-pressed="{str(n==6).lower()}" type="button">{n} {H(c["preset"])}</button>' for n in [6,9,12])}</div></div><div id="lineup" class="counts" aria-live="polite">{initial}</div></section>
<section class="section roles"><div><h2>{H(c['roles_title'])}</h2><div class="role-list">{rolelist}</div></div><div class="flow"><h2>{H(c['flow_title'])}</h2><ol>{''.join('<li><h3>'+H(a)+'</h3><p>'+H(b)+'</p></li>' for a,b in c['flow'])}</ol></div></section>
<section class="section notes"><div><h2>{H(c['win_title'])}</h2><p>{H(c['win'])}</p></div><div><h2>{H(c['voice_title'])}</h2><p>{H(c['voice'])}</p></div></section>
<section class="section" id="use"><h2>{H(c['workflow_title'])}</h2><ol class="steps">{''.join('<li><h3>'+H(a)+'</h3><p>'+H(b)+'</p></li>' for a,b in c['steps'])}</ol></section>
<section class="section" id="screens"><h2>{H(c['gallery_title'])}</h2><div class="gallery">{galleries}</div></section>
<section class="section"><h2>{H(c['storage_title'])}</h2><div class="storage">{articles(c['storage'])}</div></section>
<section class="section runtime" id="start"><div><h2>{H(c['run_title'])}</h2><p>{H(c['run'])}</p><p>{H(c['production'])}</p></div><div><pre><code>npm ci\nnpm start</code></pre><p><a href="https://github.com/{cfg['repository']}/blob/main/site/GUIDE.md">{H(c['guide'])} ↗</a></p><a href="https://github.com/{cfg['repository']}">{H(c['source'])} ↗</a></div></section></main><footer class="shell"><img src="{pre}media/signature.svg" width="90" height="38" alt="Frankie"><span>{H(c['footer'])}</span></footer><script id="demo-data" type="application/json">{data}</script><script src="{pre}demo.js" defer></script></body></html>'''
  (dest/'index.html').write_text(page)
 print(out)

def _sync_brand_assets(repo, out):
    import shutil, re
    public = repo / "client/public"
    for filename in ["favicon.svg", "apple-touch-icon.png", "frankie-werewolf-lockup.svg", "frankie-werewolf-lockup-dark.svg"]:
        shutil.copyfile(public / filename, out / filename)
    for page in out.rglob("*.html"):
        prefix = "../" * (len(page.relative_to(out).parts) - 1)
        content = page.read_text()
        content = re.sub(r'<link[^>]+rel=["\'](?:icon|apple-touch-icon)["\'][^>]*>', '', content)
        links = f'<link rel="icon" type="image/svg+xml" href="{prefix}favicon.svg"><link rel="apple-touch-icon" href="{prefix}apple-touch-icon.png">'
        content = content.replace("</head>", links + "</head>")
        page.write_text(content)

_build_content = build
def build(repo, out):
    _build_content(repo, out)
    _sync_brand_assets(repo, out)


def _add_family_navigation(repo, out):
    import shutil
    series = out / "series"
    series.mkdir(exist_ok=True)
    for icon in (repo / ".github/brand/series").glob("*.svg"):
        shutil.copyfile(icon, series / icon.name)
    for page in out.rglob("*.html"):
        prefix = "../" * (len(page.relative_to(out).parts) - 1)
        nav = '<nav aria-label="Frankie projects" style="display:flex;flex-wrap:wrap;justify-content:center;gap:4px;padding:28px 20px;max-width:100%;border-top:1px solid #8883"><a href="https://songhaifan.github.io/frankie-brain/" title="Frankie Brain" style="display:inline-flex;padding:6px"><img src="{prefix}series/brain.svg" width="28" height="28" alt="Frankie Brain" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-brain-ios/" title="Frankie Brain · iOS" style="display:inline-flex;padding:6px"><img src="{prefix}series/brain-ios.svg" width="28" height="28" alt="Frankie Brain · iOS" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-cards/" title="Frankie Cards" style="display:inline-flex;padding:6px"><img src="{prefix}series/cards.svg" width="28" height="28" alt="Frankie Cards" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-dictionary/" title="Blue Dictionary" style="display:inline-flex;padding:6px"><img src="{prefix}series/dictionary.svg" width="28" height="28" alt="Blue Dictionary" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-generative-art/" title="Frankie Generative Art Gallery" style="display:inline-flex;padding:6px"><img src="{prefix}series/generative-art.svg" width="28" height="28" alt="Frankie Generative Art Gallery" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-goal/" title="Frankie Goal" style="display:inline-flex;padding:6px"><img src="{prefix}series/goal.svg" width="28" height="28" alt="Frankie Goal" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-guitar/" title="Frankie Guitar" style="display:inline-flex;padding:6px"><img src="{prefix}series/guitar.svg" width="28" height="28" alt="Frankie Guitar" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-list/" title="Frank’s Life List" style="display:inline-flex;padding:6px"><img src="{prefix}series/list.svg" width="28" height="28" alt="Frank’s Life List" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-mbti/" title="Frankie MBTI" style="display:inline-flex;padding:6px"><img src="{prefix}series/mbti.svg" width="28" height="28" alt="Frankie MBTI" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-onitama/" title="Frankie Onitama" style="display:inline-flex;padding:6px"><img src="{prefix}series/onitama.svg" width="28" height="28" alt="Frankie Onitama" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-poker/" title="Frankie Poker" style="display:inline-flex;padding:6px"><img src="{prefix}series/poker.svg" width="28" height="28" alt="Frankie Poker" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-stocks/" title="Frankie Stocks" style="display:inline-flex;padding:6px"><img src="{prefix}series/stocks.svg" width="28" height="28" alt="Frankie Stocks" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-tarot/" title="Frankie Tarot" style="display:inline-flex;padding:6px"><img src="{prefix}series/tarot.svg" width="28" height="28" alt="Frankie Tarot" style="object-fit:contain;border:0;max-width:none"></a><a href="https://songhaifan.github.io/frankie-tarot-api/" title="Frankie Tarot API" style="display:inline-flex;padding:6px"><img src="{prefix}series/tarot-api.svg" width="28" height="28" alt="Frankie Tarot API" style="object-fit:contain;border:0;max-width:none"></a></nav>'
        nav = nav.replace("{prefix}", prefix)
        content = page.read_text().replace("</body>", nav + "</body>")
        page.write_text(content)

_build_native_intro = build
def build(repo, out):
    _build_native_intro(repo, out)
    _add_family_navigation(repo, out)

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--out',default='_site');a=ap.parse_args();build(Path(__file__).resolve().parents[1],Path(a.out).resolve())
