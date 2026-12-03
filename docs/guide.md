# Werewolf Local — project guide

[← README](../README.md)

A Werewolf party game for one room. A computer on the party Wi-Fi runs the game server; everyone, including the host, plays in their phone browser. The app is the judge: it announces each phase and moves the game forward.

Run commands from the repository root.

## Run a game

Requires Node.js 22.12+. **The computer and every phone must be on the same Wi-Fi network.**

```sh
npm ci
npm run build --prefix client
npm run room -- --players 9   # 6, 9 or 12
```

`npm run room` starts (or reuses) the server and prints JSON with `qrPath`, `joinUrl`, `roomId` and `expiresAt`. Everyone scans the same QR code. The first player to join becomes the host; the others tap Ready, and the host taps Start once the table is full.

An AI agent with a terminal on the party computer can do this for you via [the Skill](../skills/frankie-werewolf/SKILL.md).

### Host settings

In the waiting room the host can open **Settings** and change:

- the player-count preset (6, 9 or 12; only before others join),
- the number of wolves,
- special roles: seer, witch, guard, hunter,
- the win condition: wipeout or side kill.

Seats not covered by wolves or special roles are villagers. Presets live in `client/src/gamePresets.json`.

### Before you start

- Someone must join within 30 minutes of the QR code being generated.
- Keep the computer awake and the server running. Rooms live in memory, so a restart clears them.
- Keep the host's page in the foreground with sound on: judge prompts and ambience play from the host's phone. Rejoin from the same browser tab after a refresh.
- If phones cannot connect, check guest-network isolation, the firewall and VPNs. Use `--host <Wi-Fi IPv4>` when the computer has several network interfaces.

## How it works

- **Server** — `server/server.js` (Express + Socket.IO) keeps rooms in an in-memory `Map`. Each player receives their own view of the game from `server/game/utils/stateView.js`: their role and actions, wolves see each other, and all roles are revealed at the end.
- **Game flow** — `server/game/GameFlow.js`, `utils/nightFlow.js` and `managers/DayManager.js` drive night actions in role-priority order, then day discussion, votes, tie speeches, last words and hunter shots. Role rules are in `server/game/roles/`.
- **Judge voice** — the server emits cues (`server/game/voiceMessages.js`); the host's browser plays recorded Mandarin clips (`client/public/audio/judge/`, indexed by `client/src/audio/judgeClips.json`) and falls back to speech synthesis when a clip is missing. `scripts/generate-judge-audio.cjs` regenerates the clips.
- **Client** — React 19, Vite 7, Tailwind CSS 4, i18next. The game screen switches to a light theme by day and a dark theme at night.

## Development

| Command | Purpose |
| --- | --- |
| `npm start` | Server (nodemon) and Vite dev server together; open the Vite Network URL on a phone |
| `npm run server` / `npm run client` | Either half on its own |
| `npm run lint --prefix client` | ESLint |
| `npm run build --prefix client` | Production client in `client/dist` |

In development the server picks a free port from 3000 and writes it to `.port`; Vite proxies Socket.IO to it. After changing game flow, play a full local round with several browser windows.

## Other docs

- [Introduction page](../site/GUIDE.md) — the GitHub Pages site and `llms.txt`.
- [Branding](branding.md) — icons and lockups.
- [README artwork](readme/README.md) — the banner used for link previews.
