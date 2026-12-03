# 介绍页维护

GitHub Pages 上的中文静态介绍页，不连接、创建或加入房间。根路径 `/` 为规范地址；旧 `/zh/` 输出相同内容，canonical 指向根路径。

## 文件

- `build.py`：构建入口。复制图标、签名与 `docs/readme/banner.png`（分享预览图），调用 `landing.py`，并在页尾放置系列导航占位。
- `landing.py`：页面结构、中文文案，以及生成的 `llms.txt`。改运行方式时两处一起改。
- `landing.css`：样式；构建时输出带内容哈希的文件名，避免缓存旧样式。
- `landing.json`：两段演示（静帧 + GIF、尺寸、图注、替代文本）、规范地址、仓库地址。
- `assets/`：演示素材，只放页面实际使用的文件。
- `project.json`：Frankie 系列共用的项目元数据，供系列站点读取，页面本身不使用。
- `DESIGN.md`：设计规则。`RESEARCH.md`：页面主张与源码依据。

```sh
python3 site/build.py
python3 -m http.server 8365 --directory _site --bind 127.0.0.1
```

核对 `/`、`/zh/`、`/llms.txt`，宽度 1440、390、320px，减少动态与键盘焦点。

## 部署

`.github/workflows/pages.yml` 在 `main` 上相关文件变动时（及每日定时）构建 `_site`。共享的 series-footer action 会把页尾的 `<nav aria-label="Frankie projects">` 占位替换为系列统一页脚，因此构建必须恰好输出一个该占位。

## 演示素材

`standard-table.gif/png`（900×563，约 5.5 秒，房主在桌面浏览器点击开始游戏）与 `player-mobile.gif/png`（390×844，约 6 秒，2 号玩家查看狼人身份并提交首夜行动）。两段来自同一场本机运行的 9 个浏览器客户端试玩，标准预设：3 狼、3 村民、预言家、女巫、猎人；手机画面是浏览器手机尺寸视口录屏。

GIF 自动循环；系统开启减少动态时显示 PNG 静帧。替换素材时同步更新 `landing.json` 的尺寸、图注与替代文本。
