---
name: frankie-werewolf
description: Open a Frankie Werewolf room for an in-person party and return the QR code so the first player to join becomes the host. Use when someone asks to open a local Werewolf table, 「开一桌狼人杀」, or 「生成面杀房间二维码」.
---

# Frankie Werewolf

Run on the computer that will serve the room on the players' Wi-Fi. Find the Frankie Werewolf checkout containing `scripts/open-room.cjs`. If you are on another machine, run the workflow through a terminal on the party computer.

Use Node.js 22.12 or newer. Run `npm ci` when dependencies are missing and `npm run build --prefix client` before the first launch or after pulling updates.

```sh
npm run room -- --players 9
```

Use the requested preset (6, 9, or 12). Default to 9 when the user leaves the choice open. The command starts or reuses the local service and prints JSON with `qrPath`, `joinUrl`, `roomId`, and `expiresAt`. Attach the PNG at `qrPath` and give `joinUrl` for players opening it on the same phone. Keep the service running for the party. If the reported address belongs to a VPN or another network, use `--host` with the computer's IPv4 address on the party Wi-Fi.

Remind the group that the computer and every phone must be on the same Wi-Fi network. Tell them that the first person to submit a nickname and join becomes the host, and that the host can open Settings in the waiting room to change the wolf count, special roles (seer, witch, guard, hunter) and win condition. Everyone uses the same QR. Guests tap ready and the host taps start after the table fills. The host's phone plays the judge prompts while the host plays. Hand off after delivering the QR and link.
