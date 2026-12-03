const fs = require("node:fs/promises");
const path = require("node:path");
const { execFile } = require("node:child_process");
const { promisify } = require("node:util");
const { setTimeout: delay } = require("node:timers/promises");
const { PHASES, ROLES } = require("../server/game/constants");
const messages = require("../server/game/voiceMessages");

const run = promisify(execFile);
const output = path.resolve(__dirname, "../client/public/audio/judge");
const manifest = path.resolve(__dirname, "../client/src/audio/judgeClips.json");
const model = "google/gemini-3.8-flash-tts";
const voice = "Algenib";

const entries = [];
function add(id, text, delivery, spoken = text) {
  entries.push({ id, text, spoken, delivery });
}

const neutral = "Speak steadily and clearly at a natural pace.";
const night = "Lower your voice slightly. Speak quietly and deliberately, with a hint of suspense, keeping the words clear.";
const result = "Speak clearly with a solemn, impartial tone.";

add("confirm-role", messages.GAME_START_CONFIRM, neutral);
add("night-start", messages.NIGHT_START_CLOSE_EYES, `${night} Make a brief pause after 天黑.`, "天黑，请闭眼。");
add("daybreak", messages[PHASES.DAY_ANNOUNCE], "Sound calm and alert, with a brief pause after 天亮了。");
add("discussion", messages[PHASES.DAY_DISCUSSION], neutral);
add("vote", messages[PHASES.DAY_VOTE], neutral);
add("pk-speech", messages[PHASES.DAY_PK_SPEECH], neutral);
add("pk-vote", messages[PHASES.DAY_PK_VOTE], neutral);
add("last-words", messages[PHASES.DAY_LEAVE_SPEECH], result);
add("hunter-decide", messages[PHASES.DAY_HUNTER_DECIDE], neutral);
add("vote-tie", messages.DAY_VOTE_TIE, neutral);
add("pk-tie", messages.DAY_PK_TIE, neutral);
add("peaceful-night", messages.DEATH_PEACEFUL(), result);
add("villagers-win", messages.WINNER_VILLAGERS, result);
add("werewolves-win", messages.WINNER_WEREWOLVES, result);

for (const [role, id] of [[ROLES.GUARD, "guard"], [ROLES.WOLF, "wolves"], [ROLES.WITCH, "witch"], [ROLES.SEER, "seer"]]) {
  const name = messages.ROLE_NAMES[role];
  add(`${id}-open`, messages.OPEN_EYES(name), night, `${name}，请睁眼。`);
  // The seer is always last when present, so the game goes directly to daybreak.
  if (role !== ROLES.SEER) {
    add(`${id}-close`, messages.CLOSE_EYES(name), night, `${name}，请闭眼。`);
  }
}

const deathPrefix = messages.DEATH_ANNOUNCE("").replace(/。$/, "").trim();
add("deaths", deathPrefix, "Read as the introduction to a list. Keep the ending open, as if a seat number follows immediately.");

const seatNames = ["一", "二", "三", "四", "五", "六", "七", "八", "九", "十", "十一", "十二"];
for (const [index, name] of seatNames.entries()) {
  const seat = index + 1;
  add(`speaker-${seat}`, messages.NEXT_SPEAKER(seat), neutral, messages.NEXT_SPEAKER(name));
  add(`banish-${seat}`, messages.BANISH_LEAVE_SPEECH(seat), result, messages.BANISH_LEAVE_SPEECH(name));
  add(`hunter-shot-${seat}`, messages.HUNTER_SHOT(seat), result, messages.HUNTER_SHOT(name).replaceAll(" ", ""));
  add(`seat-${seat}`, `${seat}号玩家`, "Speak as one item in a list. Say the number clearly and keep the delivery neutral.", `${name}号玩家`);
}

async function requestAudio(entry, key) {
  const payload = {
    model,
    voice,
    input: entry.spoken,
    response_format: "wav",
    instructions: `Speak standard Mandarin Chinese as the calm, low-voiced moderator of a Werewolf game. ${entry.delivery} Dry studio voice without music or sound effects.`,
  };

  for (let attempt = 0; attempt < 3; attempt++) {
    const response = await fetch("https://openrouter.ai/api/v1/audio/speech", {
      method: "POST",
      headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
      body: JSON.stringify(payload),
      signal: AbortSignal.timeout(60_000),
    });

    if (response.ok && response.headers.get("content-type")?.startsWith("audio/")) {
      return Buffer.from(await response.arrayBuffer());
    }
    await response.body?.cancel();
    if (attempt === 2 || (response.status !== 429 && response.status < 500)) {
      throw new Error(`Unexpected OpenRouter response (HTTP ${response.status})`);
    }
    await delay(1000 * 2 ** attempt);
  }
}

async function generate(entry, key) {
  const target = path.join(output, `${entry.id}.mp3`);
  if ((await fs.stat(target).catch(() => null))?.size > 0) return;

  const wav = `${target}.wav`;
  const mp3 = `${target}.tmp.mp3`;
  try {
    await fs.writeFile(wav, await requestAudio(entry, key));
    await run("ffmpeg", ["-v", "error", "-y", "-i", wav, "-codec:a", "libmp3lame", "-b:a", "48k", mp3]);
    await fs.rename(mp3, target);
    console.log(entry.id);
  } finally {
    await Promise.all([fs.rm(wav, { force: true }), fs.rm(mp3, { force: true })]);
  }
}

async function main() {
  const keyFile = process.argv[2];
  const key = keyFile ? (await fs.readFile(keyFile, "utf8")).trim() : process.env.OPENROUTER_API_KEY;
  if (!key) throw new Error("Set OPENROUTER_API_KEY or pass the path to a key file.");
  await fs.mkdir(output, { recursive: true });
  await fs.mkdir(path.dirname(manifest), { recursive: true });

  const pending = entries.values();
  const errors = [];
  await Promise.all(Array.from({ length: 4 }, async () => {
    for (const entry of pending) {
      try {
        await generate(entry, key);
      } catch (error) {
        errors.push(`${entry.id}: ${error.message}`);
      }
    }
  }));
  if (errors.length) throw new Error(errors.join("\n"));

  const clips = Object.fromEntries(entries.map(({ id, text }) => [text, `${id}.mp3`]));
  await fs.writeFile(manifest, `${JSON.stringify(clips, null, 2)}\n`);
}

main().catch((error) => {
  console.error(error.message);
  process.exitCode = 1;
});
