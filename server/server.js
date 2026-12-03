const express = require("express");
const http = require("http");
const { Server } = require("socket.io");
const path = require("path");
const fs = require("fs");
const cors = require("cors");
const os = require("os");
const { randomBytes, randomUUID } = require("node:crypto");
const { WerewolfGame, PHASES } = require("./game");
const presets = require("../client/src/gamePresets.json");

// Helper to get Local LAN IP
function getLocalExternalIP() {
  const interfaces = os.networkInterfaces();
  const candidates = [];
  for (const name of Object.keys(interfaces)) {
    for (const iface of interfaces[name]) {
      // Skip internal (non-127.0.0.1) and non-ipv4
      if ("IPv4" !== iface.family || iface.internal) {
        continue;
      }
      candidates.push(iface.address);
    }
  }

  // Filter out 169.254 (Link-Local) unless it's the only one
  const workable = candidates.filter((ip) => !ip.startsWith("169.254"));
  const list = workable.length > 0 ? workable : candidates;

  // Prioritize common LAN subnets
  const best =
    list.find((ip) => ip.startsWith("192.168")) ||
    list.find((ip) => ip.startsWith("10.")) ||
    list.find((ip) => ip.startsWith("172.")) ||
    list[0] ||
    "127.0.0.1";

  return best;
}
const SERVER_IP = getLocalExternalIP();
console.log(`[System] Detected Local Server IP: ${SERVER_IP}`);

const app = express();
const roomPort = process.env.WEREWOLF_ROOM_PORT;
const games = new Map();
const reservations = new Map();
const reservationLifetime = 30 * 60 * 1000;

function nextRoomId() {
  let id;
  do {
    id = randomBytes(3).toString("hex").toUpperCase();
  } while (games.has(id) || reservations.has(id));
  return id;
}

if (roomPort) {
  app.use("/_local/rooms", (req, res, next) => {
    if (req.socket.remoteAddress !== "127.0.0.1" ||
        req.hostname !== "127.0.0.1" || req.headers.origin) {
      return res.sendStatus(403);
    }
    next();
  });
  app.get("/_local/rooms", (_req, res) => res.json({ werewolfRooms: 1, lanHost: SERVER_IP }));
  app.post("/_local/rooms", express.json({ limit: "1kb" }), (req, res) => {
    const players = req.body?.players;
    if (!Number.isInteger(players) || !Object.hasOwn(presets, players)) {
      return res.status(400).json({ error: "Choose 6, 9 or 12 players." });
    }
    const now = Date.now();
    for (const [id, pending] of reservations) {
      if (pending.expiresAt <= now) reservations.delete(id);
    }
    const roomId = nextRoomId();
    const expiresAt = now + reservationLifetime;
    reservations.set(roomId, { players, expiresAt });
    res.status(201).json({ roomId, expiresAt });
  });
}
app.use(cors());

// Serve static files from the client build folder
app.use(express.static(path.join(__dirname, "../client/dist")));

const server = http.createServer(app);

const io = new Server(server, {
  cors: {
    origin: "*",
    methods: ["GET", "POST"],
  },
});

function broadcastState(game) {
  io.sockets.adapter.rooms.get(game.id)?.forEach((socketId) => {
    const socket = io.sockets.sockets.get(socketId);
    const pid = game.socketToPid.get(socketId);
    if (socket && pid) socket.emit("game_state", game.getPlayerState(pid));
  });
}

function createGame(roomId, hostId, config) {
  return new WerewolfGame(
    roomId,
    hostId,
    (text) => io.to(roomId).emit("voice_cue", { text }),
    broadcastState,
    config
  );
}

function joinReservedGame(socket, game, name, pid, reconnectToken) {
  let playerId = game.socketToPid.get(socket.id);
  if (!playerId && pid) {
    if (!reconnectToken || game.reconnectTokens.get(pid) !== reconnectToken) {
      return socket.emit("error", "Invalid PID");
    }
    const previousSocket = game.players[pid].socketId;
    game.socketToPid.delete(previousSocket);
    io.sockets.sockets.get(previousSocket)?.leave(game.id);
    game.reconnectPlayer(socket.id, pid);
    playerId = pid;
  }
  if (!playerId) {
    if (game.phase !== PHASES.WAITING) return socket.emit("error", "Game already in progress");
    if (Object.keys(game.players).length >= game.expectedPlayers) {
      return socket.emit("error", "Room is full");
    }
    if (typeof name !== "string" || !name.trim()) {
      return socket.emit("error", "Please enter your name");
    }
    playerId = randomUUID();
    game.addPlayer(socket.id, name.trim(), playerId);
    if (!game.hostId) game.hostId = playerId;
    game.reconnectTokens.set(playerId, randomBytes(32).toString("base64url"));
  }
  socket.join(game.id);
  socket.emit("joined_success", {
    roomId: game.id,
    pid: playerId,
    reconnectToken: game.reconnectTokens.get(playerId),
  });
  broadcastState(game);
}

io.on("connection", (socket) => {
  console.log("User connected:", socket.id);
  // Broadcast server IP config to new connection
  socket.emit("server_config", { ip: SERVER_IP });

  // Send latest room for quick join
  const roomIds = Array.from(games.keys());
  const latestRoomId = roomIds[roomIds.length - 1]; // Last created is at the end of Map keys array
  if (latestRoomId) {
    socket.emit("latest_room", { roomId: latestRoomId });
  }

  socket.on("create_game", ({ name, config, pid }) => {
    const roomId = nextRoomId();
    const effectivePid = pid || socket.id;
    const game = createGame(roomId, effectivePid, config);

    game.addPlayer(socket.id, name, effectivePid);
    games.set(roomId, game);

    socket.join(roomId);
    // Send back PID so client can save it
    socket.emit("game_created", { roomId, pid: effectivePid });
    broadcastState(game);
    console.log(`Game created: ${roomId} by ${name} (PID: ${effectivePid})`);
  });

  socket.on("join_game", ({ roomId, name, pid, reconnectToken }) => {
    let game = games.get(roomId);
    const pending = reservations.get(roomId);
    if (pending && pending.expiresAt <= Date.now()) reservations.delete(roomId);
    if (!game && reservations.has(roomId)) {
      if (pid || typeof name !== "string" || !name.trim()) {
        return socket.emit("error", "Please enter your name");
      }
      game = createGame(roomId, null, presets[pending.players]);
      game.expectedPlayers = pending.players;
      game.reconnectTokens = new Map();
      games.set(roomId, game);
      reservations.delete(roomId);
    }
    if (game?.reconnectTokens) {
      return joinReservedGame(socket, game, name, pid, reconnectToken);
    }
    const effectivePid = pid || socket.id;

    if (!game) {
      socket.emit("error", "Room not found");
      return;
    }

    // Rejoin Logic
    if (game.players[effectivePid]) {
      const success = game.reconnectPlayer(socket.id, effectivePid);
      if (success) {
        socket.join(roomId);
        socket.emit("joined_success", { roomId, pid: effectivePid });
        broadcastState(game);
        console.log(
          `User ${name} reconnected to room ${roomId} (PID: ${effectivePid})`
        );
        return;
      }
    }

    if (game.phase !== "WAITING") {
      socket.emit("error", "Game already in progress");
      return;
    }

    game.addPlayer(socket.id, name, effectivePid);
    socket.join(roomId);
    socket.emit("joined_success", { roomId, pid: effectivePid });

    broadcastState(game);
    console.log(`User ${name} joined room ${roomId}`);
  });

  socket.on("request_game_state", ({ roomId }) => {
    const game = games.get(roomId);
    const pid = game?.socketToPid.get(socket.id);
    if (pid) socket.emit("game_state", game.getPlayerState(pid));
  });

  socket.on("player_ready", ({ roomId }) => {
    const game = games.get(roomId);
    if (!game) return;

    const pid = game.socketToPid.get(socket.id);
    if (pid) {
      game.handlePlayerReady(pid);
      broadcastState(game);
    }
  });

  socket.on("start_game", ({ roomId, config }) => {
    const game = games.get(roomId);
    if (!game) return;

    if (game.socketToPid.get(socket.id) !== game.hostId) return;
    if (game.expectedPlayers && Object.keys(game.players).length !== game.expectedPlayers) return;
    game.startGame(config);
    broadcastState(game);
  });

  socket.on("play_again", ({ roomId }) => {
    const game = games.get(roomId);
    if (!game) return;
    if (game.socketToPid.get(socket.id) !== game.hostId) return;

    game.reset();
    broadcastState(game);
  });

  socket.on("wolf_propose", ({ roomId, targetId }) => {
    const game = games.get(roomId);
    if (!game) return;

    const pid = game.socketToPid.get(socket.id);
    if (pid) {
      game.handleWolfPropose(pid, targetId);
      broadcastState(game);
    }
  });

  socket.on("night_action", ({ roomId, action }) => {
    const game = games.get(roomId);
    if (!game) return;

    const pid = game.socketToPid.get(socket.id);
    if (pid) {
      const result = game.handleNightAction(pid, action);
      if (result && typeof result === "object" && result.role) {
        // Seer check result
        socket.emit("seer_result", {
          targetId: action.targetId,
          role: result.role,
        });
      }
      broadcastState(game);
    }
  });

  socket.on("resolve_phase", ({ roomId }) => {
    const game = games.get(roomId);
    if (!game) return;

    game.resolveNight();
    broadcastState(game);
  });

  socket.on("end_speech", ({ roomId }) => {
    const game = games.get(roomId);
    if (game) {
      const pid = game.socketToPid.get(socket.id);
      if (pid) {
        game.handleEndSpeech(pid);
        broadcastState(game);
      }
    }
  });

  socket.on("day_vote", ({ roomId, targetId }) => {
    const game = games.get(roomId);
    if (!game) return;

    const pid = game.socketToPid.get(socket.id);
    if (pid) {
      game.handleDayVote(pid, targetId);
      broadcastState(game);
    }
  });

  socket.on("disconnect", () => {
    console.log("User disconnected:", socket.id);
    for (const [roomId, game] of games.entries()) {
      const pid = game.socketToPid.get(socket.id);
      if (pid && game.players[pid]) {
        const player = game.players[pid];
        player.previousStatus = player.status; // Backup status
        player.status = "disconnected";
        game.addLog(`Player ${player.name} disconnected.`);

        // Do NOT remove player logic. Just mark disconnected.
        // Cleanup logic could be a timeout if needed, but for accidental refresh, keep it.
        // However, we must ensure socketToPid is cleaned up to prevent leaks?
        // Actually no, if they never come back we have a zombie player.
        // For a Local LAN game, this is acceptable.

        // Note: If game has not started (WAITING), we MIGHT want to remove them?
        if (game.phase === "WAITING") {
          // For waiting room, if they leave, we remove them to free up the "seat" visualization?
          // But if they just refreshed, they want their seat back.
          // Let's keep them even in WAITING for 1 min? Too complex.
          // User Request: "accidently exit room and rejoin" - implies they want to be back.
          // So we keep them.
        }

        broadcastState(game);
      }
    }
  });
});
function listenOnPort(serverInstance, portToTry) {
  return new Promise((resolve, reject) => {
    function onError(err) {
      if (!roomPort && err.code === "EADDRINUSE") {
        console.log(`Port ${portToTry} is in use, trying ${portToTry + 1}...`);
        resolve(listenOnPort(serverInstance, portToTry + 1));
      } else {
        reject(err);
      }
    }

    serverInstance.once("error", onError);
    serverInstance.listen(portToTry, "0.0.0.0", () => {
      serverInstance.removeListener("error", onError);
      resolve(portToTry);
    });
  });
}

const PORT = Number(roomPort || process.env.PORT || 3000);
listenOnPort(server, PORT)
  .then((actualPort) => {
    console.log(`Server running on port ${actualPort}`);
    if (roomPort) return;
    const portFilePath = path.join(__dirname, "../.port");
    try {
      fs.writeFileSync(portFilePath, actualPort.toString());

      const cleanup = () => {
        try {
          if (fs.existsSync(portFilePath)) {
            fs.unlinkSync(portFilePath);
          }
        } catch (e) {}
        process.exit(0);
      };

      process.on("exit", cleanup);
      process.on("SIGINT", cleanup);
      process.on("SIGTERM", cleanup);
      process.on("SIGUSR1", cleanup);
      process.on("SIGUSR2", cleanup);
      process.on("uncaughtException", (err) => {
        console.error("Uncaught exception:", err);
        cleanup();
      });
    } catch (err) {
      console.error("Failed to write .port file:", err);
    }
  })
  .catch((err) => {
    console.error("Failed to start server:", err);
    process.exitCode = 1;
  });
