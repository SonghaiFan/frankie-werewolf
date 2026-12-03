<h1 align="center"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/brand/icon-dark.svg"><img src=".github/brand/icon-light.svg" width="56" height="56" alt=""></picture><br>本地狼人杀</h1>

<p align="center"><b>聚会面杀，全员上桌。</b><br>App 当法官，所有人都能一起玩。</p>

<p align="center"><a href="https://songhaifan.github.io/frankie-werewolf/">开房指南</a> · <a href="https://songhaifan.github.io/frankie-werewolf/llms.txt">llms.txt</a> · <a href="docs/guide.md">项目指南</a></p>

<p align="center"><img src="site/assets/standard-table.gif" width="70%" alt="房主在桌面浏览器中满桌开局">&nbsp;<img src="site/assets/player-mobile.gif" width="20.2%" alt="手机玩家查看身份并提交首夜行动"></p>

> [!IMPORTANT]
> 电脑和所有手机必须连同一个 Wi-Fi。

## 用 AI 开房

把这句话发给能操作现场电脑的 AI 智能体：

```text
克隆 https://github.com/SonghaiFan/frankie-werewolf，按仓库里 skills/frankie-werewolf/SKILL.md 开一桌 9 人狼人杀，把二维码发给我。
```

或先安装 Skill，之后直接说「开一桌 9 人狼人杀」：

```sh
npx skills add SonghaiFan/frankie-werewolf --skill frankie-werewolf
```

## 自己运行

现场电脑需要 Node.js 22.12+。

```sh
git clone https://github.com/SonghaiFan/frankie-werewolf.git
cd frankie-werewolf
npm ci && npm run build --prefix client
npm run room -- --players 9   # 6、9 或 12
```

终端输出二维码和加入链接。大家扫同一张码，第一个入座的人是房主；满员后房主点「开始游戏」，提示从房主手机播报。

房主可在等待页打开「Settings」调整配置：人数预设（6、9、12，需在其他人入座前选）、狼人数、神职（预言家、女巫、守卫、猎人）和胜利条件。

<details>
<summary>开局前确认</summary>

- 二维码生成后 30 分钟内须有人首次入座，超时重新开房。
- 电脑保持唤醒、服务持续运行。服务重启会清空房间。
- 房主手机保持页面在前台并打开声音。刷新时用原来的标签页返回。
- 连不上时，检查访客 Wi-Fi 隔离、防火墙和 VPN。多网卡时用 `--host <电脑的 Wi-Fi IPv4>` 指定地址。
- 也可运行 `npm start`，用 Vite 输出的 Network 地址在手机上直接建房，创建者即房主。

</details>

## 技术栈与目录结构

服务端使用 **Express 4** 与 **Socket.IO 4** 维护内存房间状态；客户端使用 **React 19**、**Vite 7**、**Tailwind CSS 4**、**i18next** 与 **qrcode.react**。

- `server/` — Express 与 Socket.IO 服务端入口（`server.js`）
- `server/game/` — 角色定义、游戏流程状态机与昼夜阶段管理器（`WerewolfGame.js`、`GameFlow.js`、`managers/`）
- `client/src/` — React 前端页面、房主配置面板、玩家操作视图与多语言文案
- `docs/` — [项目指南](docs/guide.md)与视觉素材维护文档

## 开发与测试

| 命令 | 说明 |
| --- | --- |
| `npm start` / `npm run dev` | 并行启动后端（`nodemon`）与 Vite 前端开发服务器 |
| `npm run room -- --players 9` | 启动已构建的局域网 App，生成首位玩家可认领的房间二维码 |
| `npm run server` | 仅启动 Express / Socket.IO 后端服务 |
| `npm run client` | 仅启动 `client/` 下的 Vite 开发服务器 |
| `npm run lint --prefix client` | 运行客户端 ESLint 检查 |
| `npm run build --prefix client` | 构建客户端生产产物至 `client/dist` |

改动核心流程后，请在本地联调建房、手机扫码加入与完整昼夜结算流程，详见 [项目指南](docs/guide.md)。

## 参与贡献

1. Fork 本仓库并从 `main` 创建功能或修复分支。
2. 完成修改后运行 `npm run lint --prefix client` 与 `npm run build --prefix client`，并在本地验证对局流程。
3. 提交 Pull Request，说明改动内容与验证步骤。

## 许可证

原创代码采用 [MIT License](LICENSE)。部分第三方素材保留各自许可，详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

---

<!-- series-footer:start -->

<p align="center">
<a href="https://github.com/SonghaiFan/frankie-dictionary"><picture data-monochrome="frankie-dictionary"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-dictionary-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-dictionary.png" width="32" height="32" alt="Blue Dictionary" title="Blue Dictionary" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-mbti"><picture data-monochrome="frankie-mbti"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-mbti-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-mbti.png" width="32" height="32" alt="Frankie MBTI" title="Frankie MBTI" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-cards"><picture data-monochrome="frankie-cards"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-cards-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-cards.png" width="32" height="32" alt="Frankie Cards" title="Frankie Cards" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-onitama"><picture data-monochrome="frankie-onitama"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-onitama-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-onitama.png" width="32" height="32" alt="Frankie Onitama" title="Frankie Onitama" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-tarot"><picture data-monochrome="frankie-tarot"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-tarot-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-tarot.png" width="32" height="32" alt="Frankie Tarot" title="Frankie Tarot" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-owspace-api"><picture data-monochrome="frankie-owspace-api"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-owspace-api-badge-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-owspace-api-badge.png" width="32" height="32" alt="OWSPACE Archive" title="OWSPACE Archive · API" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-poker"><picture data-monochrome="frankie-poker"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-poker-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-poker.png" width="32" height="32" alt="Frankie Poker" title="Frankie Poker" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-werewolf"><picture data-monochrome="frankie-werewolf"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-werewolf-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-werewolf.png" width="32" height="32" alt="Werewolf Local" title="Werewolf Local" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-guitar"><picture data-monochrome="frankie-guitar"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-guitar-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-guitar.png" width="32" height="32" alt="Frankie Guitar" title="Frankie Guitar" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-generative-art"><picture data-monochrome="frankie-generative-art"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-generative-art-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-generative-art.png" width="32" height="32" alt="Frankie Generative Art Gallery" title="Frankie Generative Art Gallery" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-brain"><picture data-monochrome="frankie-brain"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-brain-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-brain.png" width="32" height="32" alt="Frankie Brain" title="Frankie Brain" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-list"><picture data-monochrome="frankie-list"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-list-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-list.png" width="32" height="32" alt="Frank’s Life List" title="Frank’s Life List" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-stocks"><picture data-monochrome="frankie-stocks"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-stocks-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-stocks.png" width="32" height="32" alt="Frankie Stocks" title="Frankie Stocks" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-tarot-api"><picture data-monochrome="frankie-tarot-api"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-tarot-api-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-tarot-api.png" width="32" height="32" alt="Frankie Tarot API" title="Frankie Tarot · API" /></picture></a>&nbsp;
  <a href="https://github.com/SonghaiFan/frankie-goal"><picture data-monochrome="frankie-goal"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-goal-dark.png"><img src="https://raw.githubusercontent.com/SonghaiFan/SonghaiFan/main/assets/series/frankie-goal.png" width="32" height="32" alt="Frankie Goal" title="Frankie Goal" /></picture></a>
</p>

<p align="center"><sub>Frankie series · Made by <a href="https://github.com/SonghaiFan">Songhai Fan</a></sub></p>

<!-- series-footer:end -->

<p align="right"><picture><source media="(prefers-color-scheme: dark)" srcset=".github/brand/signature-dark.svg"><img src=".github/brand/signature-light.svg" width="90" alt="Frankie"></picture></p>
