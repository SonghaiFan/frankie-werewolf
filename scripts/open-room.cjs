const { spawn } = require("node:child_process");
const { closeSync, existsSync, mkdtempSync, openSync } = require("node:fs");
const { isIPv4 } = require("node:net");
const { tmpdir } = require("node:os");
const { join, resolve } = require("node:path");
const { setTimeout: delay } = require("node:timers/promises");
const { parseArgs } = require("node:util");
const QRCode = require("qrcode");
const presets = require("../client/src/gamePresets.json");

const root = resolve(__dirname, "..");

async function readService(endpoint) {
  let response;
  try {
    response = await fetch(endpoint, { signal: AbortSignal.timeout(750) });
  } catch (error) {
    if (error.cause?.code === "ECONNREFUSED") return null;
    throw error;
  }
  const service = response.ok ? await response.json().catch(() => null) : null;
  if (service?.werewolfRooms !== 1) {
    throw new Error(`Port ${new URL(endpoint).port} is already in use. Choose another --port.`);
  }
  return service;
}

async function startService(port, endpoint, logPath) {
  const existing = await readService(endpoint);
  if (existing) return existing;

  const log = openSync(logPath, "w", 0o600);
  const child = spawn(process.execPath, [join(root, "server/server.js")], {
    cwd: root,
    detached: true,
    env: { ...process.env, WEREWOLF_ROOM_PORT: String(port) },
    stdio: ["ignore", log, log],
  });
  closeSync(log);
  child.unref();

  const deadline = Date.now() + 5000;
  while (Date.now() < deadline) {
    const service = await readService(endpoint);
    if (service) return service;
    await delay(100);
  }
  throw new Error(`The room service did not start. Check ${logPath}`);
}

async function main() {
  const { values } = parseArgs({
    options: {
      players: { type: "string", default: "9" },
      port: { type: "string", default: "3030" },
      host: { type: "string" },
      help: { type: "boolean" },
    },
  });
  if (values.help) {
    console.log("npm run room -- [--players 6|9|12] [--port 3030] [--host LAN_IPV4]");
    return;
  }

  const players = Number(values.players);
  const port = Number(values.port);
  if (!Object.hasOwn(presets, players)) throw new Error("Choose 6, 9 or 12 players.");
  if (!Number.isInteger(port) || port < 1024 || port > 65535) {
    throw new Error("Choose a port between 1024 and 65535.");
  }
  if (!existsSync(join(root, "client/dist/index.html"))) {
    throw new Error("Build the app first with npm run build --prefix client.");
  }

  const output = mkdtempSync(join(tmpdir(), "frankie-werewolf-"));
  const endpoint = `http://127.0.0.1:${port}/_local/rooms`;
  const { lanHost } = await startService(port, endpoint, join(output, "server.log"));
  const host = values.host ?? lanHost;
  if (!isIPv4(host) || host.startsWith("127.") || host === "0.0.0.0") {
    throw new Error("A LAN IPv4 address is required. Connect to Wi-Fi or pass --host.");
  }

  const response = await fetch(endpoint, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ players }),
    signal: AbortSignal.timeout(3000),
  });
  if (!response.ok) throw new Error(`Could not reserve a room (HTTP ${response.status}).`);
  const { roomId, expiresAt } = await response.json();
  const joinUrl = `http://${host}:${port}/?room=${roomId}`;
  const qrPath = join(output, "join.png");
  await QRCode.toFile(qrPath, joinUrl, { width: 420, errorCorrectionLevel: "M" });
  console.log(JSON.stringify({ roomId, players, joinUrl, qrPath, expiresAt: new Date(expiresAt).toISOString() }));
}

main().catch((error) => {
  console.error(error.message);
  process.exitCode = 1;
});
