# 狼人杀介绍页维护

本页是独立的中文静态介绍，不自动连接、创建或加入房间。根路径 `/` 是中文规范地址；旧 `/zh/` 保留相同正文，canonical 指向根路径。没有英文营销版或语言切换。

## 来源与构建

- `landing.py`：最终编辑页结构与中文正文。旧 `build.py` 继续准备品牌和素材，最后调用本文件覆盖正文。
- `landing.css`：排版、留白、系统明暗主题、手机适配及键盘焦点。
- `landing.json`：公开品牌、单张首图、规范地址、源码仓库。
- `RESEARCH.md`：逐条主张的源文件、官方文档、确认与未知。
- `DESIGN.md`：页面设计边界。
- `content.json/style.css/demo.js`：旧构建资料，最终页面不加载角色模拟或旧互动脚本。

```sh
python3 site/build.py
python3 -m http.server 8365 --directory _site --bind 127.0.0.1
```

构建为 CSS 生成内容哈希文件名，避免缓存旧样式。核对根路径与 `/zh/`，1440、390、320px，明暗主题、减少动态、键盘焦点、源码链接与图片资源。不要仅通过源 HTML 推断视觉正常。

## 单张真实应用画面

正文只使用 `site/assets/host-current.png`。它是既有真实应用的本地演示截图，不代表完整多人对局或真实 Wi-Fi 测试。来源细节见 `ASSET-INVENTORY.md`。不得用个人房间、身份、网络地址或持续会话标识替换。图标来自 `client/public/favicon.svg`，手写签名保留原素材。

旧截图和 `demo-recorded.gif` 保留为资料，不进入最终正文。没有角色选择、阵容模拟、画廊或 GIF 控件。若替换首图，需要重新检查截图内容与图注。

## 核对行为

- 服务端房间和 Socket.IO 消息：`server/server.js`。
- 阶段、夜晚顺序、白天分支：`server/game/GameFlow.js`、`utils/nightFlow.js`、`managers/DayManager.js`。
- 各玩家收到什么：`server/game/utils/stateView.js`。狼人互知；死亡玩家除遗言和猎人等例外可见全部身份；结束后公开。不能把这称为完整安全保证。
- 中文语音：`client/src/hooks/useVoiceJudge.js` 与 `server/game/voiceMessages.js`。房间广播提示，仅房主浏览器执行语音合成；设备声音不同，不是预录音频。
- 不把房主界面操作入口写成服务端已完成权限认证，不承诺公网联机、延迟或设备兼容。

## 运行真实游戏

在源码目录安装依赖并启动：

```sh
npm ci
npm start
```

浏览器访问 Vite 输出的前端地址。其他设备使用电脑的局域网地址，不能使用手机自己的 `localhost`。后端从 3000 寻找空闲端口，Vite 通过 `.port` 使用代理。电脑和前后端进程需要持续运行；检查防火墙与访客网络隔离。

构建客户端后，也可由 Express 提供静态文件和 Socket.IO：

```sh
npm run build --prefix client
npm run server
```

Pages 仅承载介绍；房间保存在进程内存，非云存档。本次编辑只涉及介绍页，没有修改游戏代码或联网对局。
