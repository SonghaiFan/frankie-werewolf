# 设计意图

中文介绍页。少即是多，留白，极简（参照 tasteskill.dev 的克制规则），对 AI 智能体友好。

- 与 App 同一套深色：底色 `#09090b`、面板 `#18181b`、文字 `#fafafa`、次要 `#a1a1aa`，唯一强调色为 App 的 indigo `#6366f1`，只用于「复制」按钮。不用渐变、阴影、玻璃、分隔线、编号或卡片套卡片。
- 首屏只有：标题、一句说明、一段可复制的 AI 指令（让智能体按 `skills/frankie-werewolf/SKILL.md` 开房并返回二维码），两条提示（电脑和手机须连同一个 Wi-Fi；房主可在 Settings 调整配置），以及折叠的「自己运行」命令。
- 其下两段真实录屏（房主 · 桌面、玩家 · 手机）自动循环播放；系统开启减少动态时改为静帧（`<picture>` + `prefers-reduced-motion`）。
- AI 友好：根目录输出纯文本 `/llms.txt`（运行步骤、`npm run room` 输出字段、Skill 原始链接），`<head>` 带 `rel=alternate` 指向它，以及 `SoftwareApplication` JSON-LD。
- 间距只取 4 8 12 16 24 32 48 64 96 128；段与段之间靠留白分隔。
- `/` 与旧 `/zh/` 输出同样内容，canonical 到根路径。旧锚点 `game/use/screens/roles/start/lineup` 保留。

所有行为主张见 `RESEARCH.md`。不承诺安全、零延迟或所有设备可用。
