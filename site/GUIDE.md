# 狼人杀介绍页维护

本页是独立的中文静态介绍，不自动连接、创建或加入房间。根路径 `/` 是中文规范地址；旧 `/zh/` 保留相同正文，canonical 指向根路径。没有英文营销版或语言切换。

## 来源与构建

- `landing.py`：最终编辑页结构与中文正文。旧 `build.py` 继续准备品牌和素材，最后调用本文件覆盖正文。
- `landing.css`：排版、留白、深色主题、手机适配及键盘焦点。
- `landing.json`：首图、两段演示（静帧 + GIF、图注、替代文本）、规范地址、源码仓库。
- `RESEARCH.md`：逐条主张的源文件、官方文档、确认与未知。
- `DESIGN.md`：页面设计边界。
- `content.json/style.css/demo.js`：旧构建资料，最终页面不加载角色模拟或旧互动脚本。

```sh
python3 site/build.py
python3 -m http.server 8365 --directory _site --bind 127.0.0.1
```

构建为 CSS 生成内容哈希文件名，避免缓存旧样式。核对根路径与 `/zh/`，1440、390、320px，减少动态、键盘焦点、源码链接与图片资源。不要仅通过源 HTML 推断视觉正常。

## 真实应用画面与演示

首图为 `site/assets/standard-table.png`。演示区使用 `standard-table.gif/png`（900×563，约 5.5 秒，房主在桌面浏览器中点击开始游戏）与 `player-mobile.gif/png`（390×844 竖屏，约 6 秒，非房主 2 号查看自己的狼人身份，选择并提交首夜行动，流程进入女巫阶段）。两段素材来自同一场在本机运行的 9 个浏览器客户端试玩，使用内置标准预设，共 3 狼、3 村民及预言家、女巫、猎人；手机画面是浏览器中的手机尺寸视口录屏，不是实体手机拍摄。素材覆盖开局与首夜，没有录到整局结束。`landing.json` 为每段演示记录真实 `width`/`height` 与 `device`，构建时据此输出图片尺寸与外框宽高比，不裁切。图标来自 `client/public/favicon.svg`，手写签名保留原素材。

演示默认显示 PNG 静帧，按钮（`aria-pressed`）切换为 GIF 播放或停止；无脚本时显示静帧并提供 GIF 链接。旧截图和 `demo-recorded.gif` 保留为资料（旧 `first-night` 桌面素材已移出），不进入正文。替换素材时同步检查图注与替代文本。

## 核对行为

- 服务端房间和 Socket.IO 消息：`server/server.js`。
- 阶段、夜晚顺序、白天分支：`server/game/GameFlow.js`、`utils/nightFlow.js`、`managers/DayManager.js`。
- 各玩家收到什么：`server/game/utils/stateView.js`。狼人互知；死亡玩家除遗言和猎人等例外可见全部身份；结束后公开。不能把这称为完整安全保证。
- 中文语音：`client/src/hooks/useVoiceJudge.js` 与 `server/game/voiceMessages.js`。服务端广播提示，房主浏览器播放本地普通话音频，缺少录音或播放失败时回退到语音合成。
- 不把房主界面操作入口写成服务端已完成权限认证，不承诺公网联机、延迟或设备兼容。

## 运行真实游戏

在源码目录安装依赖并启动：

```sh
npm ci
npm run build --prefix client
npm run room -- --players 9
```

现场电脑与手机连同一个 Wi-Fi。开房命令输出二维码和局域网地址，首位成功入座的玩家成为房主。首次入座需要在生成二维码后 30 分钟内完成。对局期间让电脑和服务保持运行，房主手机保持页面在前台并打开声音。

开发时运行 `npm start`，手机打开 Vite 输出的 Network 地址。后端从 3000 寻找空闲端口，Vite 通过 `.port` 使用代理。

Pages 托管公开介绍与操作指南。对局在现场电脑运行，房间保存在进程内存，重启服务会清空房间。
