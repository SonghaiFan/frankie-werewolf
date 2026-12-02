# -*- coding: utf-8 -*-
"""Chinese editorial introduction; root and legacy /zh/ share one canonical."""
from pathlib import Path
import hashlib, json, shutil

def redesign(repo, out):
    cfg=json.loads((repo/'site/landing.json').read_text())
    css=(repo/'site/landing.css').read_bytes()
    cssname='story.'+hashlib.sha256(css).hexdigest()[:10]+'.css'
    (out/cssname).write_bytes(css)
    (out/'media').mkdir(exist_ok=True)
    shutil.copy(repo/'site/assets'/cfg['hero'],out/'media'/cfg['hero'])
    source=cfg['repository']+'/blob/main/'
    for legacy in (False,True):
        prefix='../' if legacy else './'
        target=out/'zh/index.html' if legacy else out/'index.html'
        target.parent.mkdir(exist_ok=True)
        target.write_text(f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>狼人杀 · 同桌的另一种默契 | Werewolf Local</title><meta name="description" content="一台本地服务器、几部手机，与同桌的人。看看狼人杀如何协调阶段、信息与法官的声音。"><link rel="canonical" href="{cfg['canonical']}"><meta property="og:title" content="狼人杀 · 同桌的另一种默契"><meta property="og:description" content="讨论发生在桌边，流程交给本地服务器。"><meta property="og:url" content="{cfg['canonical']}"><meta property="og:image" content="{cfg['canonical']}media/banner.png"><meta name="theme-color" content="#101115"><link rel="icon" href="{prefix}favicon.svg"><link rel="apple-touch-icon" href="{prefix}apple-touch-icon.png"><link rel="stylesheet" href="{prefix}{cssname}"></head>
<body><a class="skip" href="#main">跳到正文</a><header><a class="brand" href="{prefix}"><img src="{prefix}favicon.svg" width="32" height="32" alt="">狼人杀<span>Werewolf Local</span></a><nav aria-label="页面导航"><a href="#game">桌边幕后</a><a href="#start">本地运行</a></nav></header>
<main id="main"><section class="opening"><div class="opening-copy"><p class="eyebrow">同桌的另一种默契</p><h1>天黑请闭眼。<br><span>故事，从桌边开始。</span></h1><p class="intro">一台本地服务器，几部手机，与同桌的人。<br>把阶段与行动交给程序，把猜疑与辩解留在现场。</p><div class="entries"><a class="primary" href="#start">本地运行 <span aria-hidden="true">↗</span></a><a href="{cfg['repository']}">查看源码 ↗</a></div><p class="small">这里是介绍页。游戏需要自行运行本地服务。</p></div>
<figure class="opening-visual" id="screens"><img src="{prefix}media/{cfg['hero']}" width="1100" height="760" fetchpriority="high" alt="真实应用的本地演示房间：房主查看已加入的玩家与等待状态"><figcaption>真实应用界面 · 本地演示房间，非完整多人对局记录</figcaption></figure></section>
<section class="chapter" id="game"><p class="number">一 / 共同的时间</p><div class="chapter-content"><h2>一桌人的时间，<br>如何对齐？</h2><p>狼人杀里，大家可以对同一句话有不同理解，却必须知道：现在轮到谁，什么时候投票，昨夜的行动何时结算。</p><p>在这里，房间的阶段、轮次与玩家状态保存在服务端的同一个游戏对象里。手机提交行动，再接收更新。房主也是玩家；真正记住这一局走到哪里的，是本地服务器。</p>
<figure class="phase-figure" id="use"><ol class="phase-track"><li><span>夜晚</span><strong>按角色依次行动</strong><small>顺序由本局角色生成</small></li><li><span>天亮</span><strong>公布与讨论</strong><small>结算后进入发言顺序</small></li><li><span>白天</span><strong>投票与出局</strong><small>平票、遗言可能另走分支</small></li><li><span>下一轮</span><strong>再入夜，或结束</strong><small>按当前局势继续推进</small></li></ol><figcaption>源码流程的简化示意；省略猎人等中断与细分阶段。</figcaption></figure>
<p class="reference">顺序的依据：<a href="{source}server/game/GameFlow.js">阶段定义 ↗</a> · <a href="{source}server/game/utils/nightFlow.js">夜晚顺序 ↗</a></p></div></section>
<section class="chapter information"><p class="number">二 / 不同的视角</p><div class="chapter-content"><h2>同一局，<br>不是同一份信息。</h2><p>同步并不意味着把同一份数据发给每一个人。服务器先把连接对应到玩家，再为每位玩家生成各自的状态。</p><div class="message-map" aria-label="状态消息分流示意"><div class="origin"><span>本地服务器</span><code>getPlayerState(pid)</code></div><div class="destinations"><p><strong>桌面的共同进度</strong><span>阶段、轮次、玩家状态、发言顺序</span></p><p><strong>每位玩家的视角</strong><span>自己的身份、可用行动与角色相关信息</span></p></div></div><p>这份视角还会随游戏改变：狼人能识别狼队友；死亡玩家在遗言或猎人行动等例外之外可以看到全部身份；对局结束后，身份公开。</p><p class="aside">身份的可见范围，跟着玩家角色与当前阶段一起变化。</p><p class="reference">读一份真实的数据视图：<a href="{source}server/game/utils/stateView.js">玩家状态生成 ↗</a> · <a href="{source}server/server.js">消息发送 ↗</a></p></div></section>
<section class="chapter voice" id="roles"><p class="number">三 / 一个法官的声音</p><div class="chapter-content"><blockquote>“天黑，请闭眼。”</blockquote><h2>消息发给一桌人，<br>声音只从一处响起。</h2><p>服务端向房间发送中文语音提示。每个客户端都能收到消息，但只有房主的浏览器执行朗读，避免每一部手机同时开口。</p><p>这不是预录的法官音频：客户端调用浏览器语音合成，指定中文，并从设备已有的声音中寻找中文声线。听到的音色取决于设备与浏览器。</p><p class="reference">声音的依据：<a href="{source}client/src/hooks/useVoiceJudge.js">浏览器朗读逻辑 ↗</a> · <a href="{source}server/game/voiceMessages.js">中文提示词 ↗</a></p></div></section>
<section class="chapter running" id="start"><p class="number">把这一局带到桌边</p><div class="chapter-content"><h2>从本地开始。</h2><p>在电脑上获取源码并安装依赖，再启动前后端。其他设备需要访问这台电脑的局域网地址；手机里的 localhost 指向手机自己。</p><pre><code>npm ci\nnpm start</code></pre><p>电脑与服务需要持续运行，防火墙和访客网络隔离也会影响连接。房间保存在进程内存里，这不是云端存档或公共在线匹配服务。</p><div class="entries"><a class="primary" href="{cfg['repository']}">获取源码 ↗</a><a href="{source}site/GUIDE.md">运行与维护说明 ↗</a></div><p class="reference" id="lineup">继续读：<a href="https://socket.io/docs/v4/rooms/">Socket.IO 房间机制 ↗</a> · <a href="https://developer.mozilla.org/en-US/docs/Web/API/SpeechSynthesis">浏览器语音合成 ↗</a></p></div></section></main>
<footer><a href="https://songhaifan.github.io/frankie/">Frankie 项目系列 ↗</a><p>讨论发生在桌边。程序负责记住顺序。</p><img src="{prefix}media/signature.svg" width="90" height="38" alt="Frankie"></footer></body></html>''')
