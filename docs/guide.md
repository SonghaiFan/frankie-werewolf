# Werewolf Local / Project guide

[← README](../README.md)

Complete setup, behavior and technical notes. Unless stated otherwise, run commands from the repository root.

A local-network Werewolf party game. A computer runs the service while the host and guests play in their phone browsers.

## Features

- Host and join rooms on the same local network.
- Use player presets, day/night presentation and Chinese judge announcements.
- Connect the React client to the Socket.IO game server.

## Getting started

```sh
npm ci
npm run build --prefix client
npm run room -- --players 9
```

Use Node.js 22.12 or newer. The command prints a QR image path and a join link. Everyone joins from the same Wi-Fi. The first player to submit a nickname and join becomes the host. The host starts the game and hears the judge prompts on their phone. See the [README](../README.md#本地运行) for setup and troubleshooting.

## Project notes

### 🌍 English

**Werewolf Local** is a minimalist, modern party game designed specifically for local network play. Forget about online matchmaking lag—just gather your friends on the same WiFi, scan a QR code, and start hunting the wolf.

#### ✨ Key Features
- **Zero-Config Local Play**: Run the room service on a laptop, and let everyone play from their mobile browser.
- **Dynamic Theming**: The UI automatically switches between **Day (Light Mode)** and **Night (Dark Mode)** based on the game phase.
- **Modern Aesthetics**: Premium minimalist design with glassmorphism, smooth transitions, and a cool landing page glitch effect.
- **Optimized for Mobile**: Responsive player grid and control panel designed for one-handed play.
- **Standard Presets**: Built-in support for 6P (Newbie), 9P (Common), and 12P (Standard) configurations with balance-tuned rules.
- **Voice Announcements**: Built-in judge voice (Chinese) to guide the game flow.

#### Quick Start

Follow [Getting started](#getting-started) to generate a room QR and join from your phone.

---

<a name="中文"></a>

### 🇨🇳 中文

**Werewolf Local** 是一款专为局域网设计的极简现代狼人杀。告别繁琐的网络匹配和延迟，只需所有人在同一个 WiFi 下，扫码即可开局，享受最纯粹的面杀体验。

#### ✨ 核心特性
- **零配置开局**：电脑在后台运行服务，全员用手机扫码入座。首位成功入座的人担任房主。
- **昼夜动态主题**：UI 会根据游戏进程自动切换 **白天（亮色模式）** 与 **夜晚（深色模式）**。
- **移动端优化**：专为单手操作设计的玩家矩阵和控制面板。
- **标准预设配置**：内置 6人（新人局）、9人（标准局）、12人（进阶局）预设方案，平衡性经过精心调整。
- **语音广播**：内置中文法官语音，指引游戏进程，解放上帝。

#### 快速启动

见 [README 的本地运行指南](../README.md#本地运行)。

---

#### 🛠 Tech Stack / 技术栈
- **Frontend**: React, Vite, Tailwind CSS, Framer Motion
- **Backend**: Node.js, Express, Socket.io
- **Icons**: Custom SVG Set

#### 📜 License
MIT License. Feel free to use and modify for your own local parties!

## Development

```sh
npm run build --prefix client
```

Check room creation, phone joining and the day/night flow against the local server.

Banner sources and update instructions: [README artwork](readme/README.md).
