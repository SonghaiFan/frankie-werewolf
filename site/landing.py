# -*- coding: utf-8 -*-
"""Chinese product landing; root and legacy /zh/ share one canonical."""
from html import escape as H
import hashlib, json, shutil

PLAYER_JS = """<script>
document.querySelectorAll('[data-demo]').forEach(function(fig){
  var img=fig.querySelector('img'),btn=fig.querySelector('button'),label=btn.querySelector('.label');
  btn.hidden=false;
  btn.addEventListener('click',function(){
    var on=btn.getAttribute('aria-pressed')!=='true';
    img.src=on?fig.dataset.clip:fig.dataset.still;
    btn.setAttribute('aria-pressed',String(on));
    label.textContent=on?'停止':'播放';
  });
});
</script>"""


def _demo(d, prefix):
    still = f"{prefix}media/{d['still']}"
    clip = f"{prefix}media/{d['clip']}"
    w, h = d['width'], d['height']
    return (
        f'<figure class="demo demo-{d["device"]}" id="{d["id"]}" data-demo data-still="{still}" data-clip="{clip}">'
        f'<div class="frame" style="aspect-ratio:{w}/{h}"><img src="{still}" width="{w}" height="{h}" loading="lazy" alt="{H(d["alt"])}"></div>'
        f'<figcaption><div class="demo-caption"><strong>{H(d["label"])}</strong>'
        f'<button type="button" class="play" aria-pressed="false" hidden>'
        f'<span class="icon" aria-hidden="true"></span><span class="label">播放</span>'
        f'<span class="visually-hidden">：{H(d["label"])}，{H(d["title"])}演示（约 {d["seconds"]} 秒）</span></button></div>'
        f'<span>{H(d["caption"])}</span>'
        f'<noscript> <a href="{clip}">打开动图 ↗</a></noscript></figcaption></figure>'
    )


def redesign(repo, out):
    cfg = json.loads((repo / 'site/landing.json').read_text())
    css = (repo / 'site/landing.css').read_bytes()
    cssname = 'story.' + hashlib.sha256(css).hexdigest()[:10] + '.css'
    (out / cssname).write_bytes(css)
    (out / 'media').mkdir(exist_ok=True)
    files = {cfg['hero']} | {d[k] for d in cfg['demos'] for k in ('still', 'clip')}
    for name in files:
        shutil.copy(repo / 'site/assets' / name, out / 'media' / name)
    repo_url = cfg['repository']
    source = repo_url + '/blob/main/'
    for legacy in (False, True):
        prefix = '../' if legacy else './'
        target = out / 'zh/index.html' if legacy else out / 'index.html'
        target.parent.mkdir(exist_ok=True)
        demos = ''.join(_demo(d, prefix) for d in cfg['demos'])
        target.write_text(f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>本地狼人杀 · 聚会面杀，全员上桌 | Werewolf Local</title><meta name="description" content="为线下聚会准备的狼人杀。无需真人法官，App 自动播报并推进对局，房主也能一起玩。连上同一个 Wi-Fi，用手机浏览器加入。"><link rel="canonical" href="{cfg['canonical']}"><meta property="og:type" content="website"><meta property="og:title" content="本地狼人杀 · 聚会面杀，全员上桌"><meta property="og:description" content="无需真人法官。App 自动播报并推进对局，房主也能一起玩。"><meta property="og:url" content="{cfg['canonical']}"><meta property="og:image" content="{cfg['canonical']}media/banner.png"><meta name="theme-color" content="#0b0b0f"><link rel="icon" type="image/svg+xml" href="{prefix}favicon.svg"><link rel="apple-touch-icon" href="{prefix}apple-touch-icon.png"><link rel="stylesheet" href="{prefix}{cssname}"></head>
<body><a class="skip" href="#main">跳到正文</a>
<header class="wrap"><a class="brand" href="{prefix}"><img src="{prefix}favicon.svg" width="30" height="30" alt="">本地狼人杀</a><a class="gh" href="{repo_url}">GitHub <span aria-hidden="true">↗</span></a></header>
<main id="main">
<section class="hero wrap"><div class="hero-copy"><h1>聚会面杀。<br>全员上桌。</h1><p class="lead">无需真人法官。App 自动播报并推进对局，房主也能一起玩。连上同一个 Wi-Fi，用手机加入。</p><div class="actions"><a class="btn" href="#start">本地运行</a><a class="link" href="#screens">观看演示 <span aria-hidden="true">↓</span></a></div></div>
<figure class="hero-shot"><img src="{prefix}media/{cfg['hero']}" width="900" height="563" fetchpriority="high" alt="真实应用的标准 9 人局，全部玩家已入座，房主可以开始游戏"></figure></section>

<section class="demos wrap" id="screens" aria-labelledby="demos-title"><h2 id="demos-title"><span id="game">标准 9 人局</span></h2><p class="lineup">3 狼、3 村民、预言家、女巫、猎人。</p><div class="demo-grid">{demos}</div></section>

<section class="run wrap" id="start" aria-labelledby="run-title"><div class="run-head"><h2 id="run-title">一张二维码，全员用手机</h2><p>现场电脑需要 Node.js 22.12+ 和 npm。先连好同一个 Wi-Fi。</p></div>
<ol class="steps">
<li><h3>获取源码</h3><pre><code>git clone {repo_url}.git
cd frankie-werewolf</code></pre><p>也可以在 GitHub 下载 ZIP 解压。</p></li>
<li><h3>生成入座码</h3><pre><code>npm ci
npm run build --prefix client
npm run room -- --players 9</code></pre><p>终端输出二维码图片和加入链接。也可选 6 人或 12 人局。</p></li>
<li><h3>全员扫码</h3><p>大家扫同一张码，填昵称加入。第一个成功入座的人自动成为房主，其他玩家点「准备」。</p></li>
<li><h3>在手机上开局</h3><p>满员后，房主在手机上点「开始游戏」。App 从房主手机播报提示，房主照常上桌。</p></li>
</ol>
<h3>开局前确认</h3>
<ul class="note run-notes"><li>二维码生成后 30 分钟内须有人首次入座，超时就重新开房。</li><li>让电脑保持唤醒，服务保持运行。服务重启会清空房间。</li><li>房主手机保持页面在前台并打开声音。需要刷新时，用原来的标签页返回。</li><li>扫码连不上时，先确认所有人和电脑在同一个 Wi-Fi，再检查访客网络隔离、防火墙或 VPN。</li></ul>
<p class="note">也可以让能在现场电脑执行命令的 AI 智能体开房并返回二维码，或运行 <code>npm start</code> 后在手机浏览器里直接建房。</p>
<div class="actions"><a class="btn" href="{repo_url}">获取源码 <span aria-hidden="true">↗</span></a><a class="link" href="{source}README.md#用-ai-开房">安装开房 Skill <span aria-hidden="true">↗</span></a></div></section>

<section class="about wrap" id="use" aria-labelledby="about-title"><h2 id="about-title">桌边讨论，流程交给程序</h2><div class="facts">
<article id="roles"><h3>让 App 当法官</h3><p>「天黑请闭眼」、角色行动和结算提示由房主设备自动播报。房主照常拿身份牌、发言和投票。</p><a href="{source}client/src/hooks/useVoiceJudge.js">语音播报逻辑 ↗</a></article>
<article><h3>本地服务器推进流程</h3><p>阶段、轮次与玩家状态保存在电脑上的同一个游戏对象里；手机只提交行动、接收更新。</p><a href="{source}server/game/GameFlow.js">阶段定义 ↗</a></article>
<article id="lineup"><h3>每人只看自己的视角</h3><p>服务器为每位玩家单独生成状态：自己的身份与可用行动。狼人能互认，对局结束后身份公开。</p><a href="{source}server/game/utils/stateView.js">玩家状态生成 ↗</a></article>
</div></section>
</main>
<footer class="wrap"><a href="https://songhaifan.github.io/frankie/">Frankie 项目系列 ↗</a><p>讨论发生在桌边。程序负责记住顺序。</p><img src="{prefix}media/signature.svg" width="90" height="38" alt="Frankie"></footer>
{PLAYER_JS}</body></html>''')
