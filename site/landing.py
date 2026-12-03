# -*- coding: utf-8 -*-
"""Chinese product landing; root and legacy /zh/ share one canonical.

Minimal and agent-friendly: one prompt to hand an AI agent, two autoplaying
demos, and a plain-text /llms.txt with the same run instructions.
"""
from html import escape as H
import hashlib, json, shutil

COPY_JS = """<script>
document.querySelectorAll('[data-copy]').forEach(function(btn){
  btn.hidden=false;
  btn.addEventListener('click',function(){
    var text=document.getElementById(btn.dataset.copy).textContent.trim();
    navigator.clipboard.writeText(text).then(function(){
      btn.textContent='已复制';
      setTimeout(function(){btn.textContent='复制';},1600);
    });
  });
});
</script>"""


def _prompt(repo_url):
    return (f'克隆 {repo_url}，按仓库里 skills/frankie-werewolf/SKILL.md '
            f'开一桌 9 人狼人杀，把二维码发给我。')


def _llms_txt(cfg):
    repo = cfg['repository']
    raw = repo.replace('https://github.com/', 'https://raw.githubusercontent.com/') + '/main/'
    return f"""# Werewolf Local（本地狼人杀）

> 线下聚会用的狼人杀。App 代替真人法官自动播报并推进对局，所有人都能一起玩。现场电脑跑本地服务，玩家用手机浏览器扫码加入（同一 Wi-Fi）。

## Run it (for AI agents)

Run on the computer that will host the room. Requires Node.js 22.12+ and npm.

**The computer and every phone must be on the same Wi-Fi network.** Remind the user of this when you send the QR code.

```sh
git clone {repo}.git
cd frankie-werewolf
npm ci
npm run build --prefix client
npm run room -- --players 9   # 6, 9 or 12
```

`npm run room` starts (or reuses) the local server and prints JSON with `qrPath`, `joinUrl`, `roomId`, `expiresAt`. Send the PNG at `qrPath` and the `joinUrl` to the user. The first player to join becomes the host. In the waiting room the host can open Settings to change the player-count preset (6/9/12, before others join), the number of wolves, the special roles (seer, witch, guard, hunter) and the win condition. Keep the process running for the whole game; restarting clears the room. Someone must join within 30 minutes. If the address belongs to a VPN, pass `--host <LAN IPv4>`.

## Links

- Skill: {raw}skills/frankie-werewolf/SKILL.md
- Install skill: `npx skills add SonghaiFan/frankie-werewolf --skill frankie-werewolf`
- Source: {repo}
- README: {raw}README.md
"""


def _demo(d, prefix):
    still = f"{prefix}media/{d['still']}"
    clip = f"{prefix}media/{d['clip']}"
    w, h = d['width'], d['height']
    return (
        f'<figure class="demo demo-{d["device"]}" id="{d["id"]}">'
        f'<div class="frame" style="aspect-ratio:{w}/{h}"><picture>'
        f'<source media="(prefers-reduced-motion: reduce)" srcset="{still}">'
        f'<img src="{clip}" width="{w}" height="{h}" alt="{H(d["alt"])}"></picture></div>'
        f'<figcaption>{H(d["label"])}<span> · {H(d["title"])}</span></figcaption></figure>'
    )


def redesign(repo, out):
    cfg = json.loads((repo / 'site/landing.json').read_text())
    css = (repo / 'site/landing.css').read_bytes()
    cssname = 'story.' + hashlib.sha256(css).hexdigest()[:10] + '.css'
    (out / cssname).write_bytes(css)
    (out / 'media').mkdir(exist_ok=True)
    files = {d[k] for d in cfg['demos'] for k in ('still', 'clip')}
    for name in files:
        shutil.copy(repo / 'site/assets' / name, out / 'media' / name)
    (out / 'llms.txt').write_text(_llms_txt(cfg))
    repo_url = cfg['repository']
    prompt = _prompt(repo_url)
    ld = json.dumps({
        '@context': 'https://schema.org', '@type': 'SoftwareApplication',
        'name': 'Werewolf Local', 'alternateName': '本地狼人杀',
        'applicationCategory': 'GameApplication', 'operatingSystem': 'Node.js 22.12+',
        'url': cfg['canonical'], 'codeRepository': repo_url, 'inLanguage': 'zh-CN',
        'description': '线下聚会狼人杀。App 自动当法官，玩家用手机扫码加入。',
    }, ensure_ascii=False)
    for legacy in (False, True):
        prefix = '../' if legacy else './'
        target = out / 'zh/index.html' if legacy else out / 'index.html'
        target.parent.mkdir(exist_ok=True)
        demos = ''.join(_demo(d, prefix) for d in cfg['demos'])
        target.write_text(f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>本地狼人杀 · 聚会面杀，全员上桌 | Werewolf Local</title><meta name="description" content="线下聚会狼人杀。App 自动当法官，所有人都能一起玩。玩家用手机扫码加入。"><link rel="canonical" href="{cfg['canonical']}"><link rel="alternate" type="text/plain" title="llms.txt" href="{cfg['canonical']}llms.txt"><meta property="og:type" content="website"><meta property="og:title" content="本地狼人杀 · 聚会面杀，全员上桌"><meta property="og:description" content="App 自动当法官，所有人都能一起玩。"><meta property="og:url" content="{cfg['canonical']}"><meta property="og:image" content="{cfg['canonical']}media/banner.png"><meta name="theme-color" content="#09090b"><link rel="icon" type="image/svg+xml" href="{prefix}favicon.svg"><link rel="apple-touch-icon" href="{prefix}apple-touch-icon.png"><link rel="stylesheet" href="{prefix}{cssname}"><script type="application/ld+json">{ld}</script></head>
<body><a class="skip" href="#main">跳到正文</a>
<header class="wrap"><a class="brand" href="{prefix}"><img src="{prefix}favicon.svg" width="24" height="24" alt="">本地狼人杀</a><a href="{repo_url}">GitHub</a></header>
<main id="main">
<section class="hero wrap" id="start"><h1 id="use">聚会面杀。<br><span class="muted">全员上桌。</span></h1><p class="lead" id="roles">App 当法官，所有人都能一起玩。把这句话发给能操作现场电脑的 AI：</p>
<div class="prompt"><p id="ai-prompt">{H(prompt)}</p><button type="button" class="copy" data-copy="ai-prompt" hidden>复制</button></div>
<ul class="notes"><li><strong>电脑和所有手机必须连同一个 Wi-Fi。</strong></li><li>房主可在等待页的「Settings」里调整人数、狼人数和神职配置。</li></ul>
<details class="manual"><summary>自己运行</summary><pre><code>git clone {repo_url}.git
cd frankie-werewolf
npm ci &amp;&amp; npm run build --prefix client
npm run room -- --players 9</code></pre><p>需要 Node.js 22.12+。扫码加入，第一个入座的人是房主。<a href="{prefix}llms.txt">llms.txt</a></p></details></section>

<section class="demos wrap" id="screens" aria-labelledby="demos-title"><h2 id="demos-title" class="visually-hidden"><span id="game">标准 9 人局演示</span></h2><div class="demo-grid" id="lineup">{demos}</div></section>
</main>
<footer class="wrap"><img src="{prefix}media/signature.svg" width="72" height="30" alt="Frankie"><a href="https://songhaifan.github.io/frankie/">Frankie 项目系列</a></footer>
{COPY_JS}</body></html>''')
