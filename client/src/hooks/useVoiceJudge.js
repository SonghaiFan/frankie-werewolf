import { useEffect } from "react";
import judgeClips from "../audio/judgeClips.json";

const deathPrefix = "昨晚死亡的是";
// Unlock Safari's media element on the host's first click using a silent WAV.
const silence = "data:audio/wav;base64,UklGRiwAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQgAAACAgICAgICAgA==";

function recordedParts(text) {
  if (Object.hasOwn(judgeClips, text)) return [text];

  const parts = (text.match(/[^。]+。?|。/g) ?? []).flatMap((sentence) => {
    const line = sentence.trim();
    if (!line.startsWith(deathPrefix)) return [line];

    const seats = line.slice(deathPrefix.length).replace(/。$/, "").trim();
    return [deathPrefix, ...seats.split(/[,，、]\s*/)];
  });

  return parts.length && parts.every((part) => Object.hasOwn(judgeClips, part))
    ? parts
    : [];
}

export function useVoiceJudge(socket, { hostId } = {}, myId, onSpeakingChange) {
  useEffect(() => {
    if (typeof window === "undefined" || !socket || !hostId || hostId !== myId) return;

    const audio = new Audio();
    const speech = window.speechSynthesis;
    let active = true;
    let speaking = false;
    let finishCurrent;
    let queue = Promise.resolve();
    let pendingCues = 0;

    const speak = (text) => new Promise((resolve) => {
      if (!active || !speech || !window.SpeechSynthesisUtterance) {
        resolve();
        return;
      }
      const utterance = new window.SpeechSynthesisUtterance(text);
      const zhVoice = speech.getVoices().find(
        (voice) => voice.lang.includes("zh") || voice.lang.includes("CN")
      );
      if (zhVoice) utterance.voice = zhVoice;
      utterance.lang = "zh-CN";
      utterance.rate = 0.9;
      utterance.pitch = 0.8;
      finishCurrent = () => {
        speaking = false;
        resolve();
      };
      utterance.onend = finishCurrent;
      utterance.onerror = finishCurrent;
      speaking = true;
      speech.speak(utterance);
    });

    const play = (part) => new Promise((resolve, reject) => {
      finishCurrent = resolve;
      audio.onended = resolve;
      audio.onerror = reject;
      audio.src = `${import.meta.env.BASE_URL}audio/judge/${judgeClips[part]}`;
      audio.play().catch(reject);
    });

    const primeAudio = () => {
      if (audio.paused && !finishCurrent) {
        audio.src = silence;
        audio.play().catch(() => {});
      }
    };

    const onVoiceCue = ({ text }) => {
      if (!text) return;
      pendingCues++;
      if (pendingCues === 1) onSpeakingChange?.(true);
      queue = queue.then(async () => {
        if (!active) return;
        const parts = recordedParts(text);
        if (!parts.length) {
          await speak(text);
          return;
        }

        for (const [index, part] of parts.entries()) {
          if (!active) return;
          try {
            await play(part);
          } catch {
            await speak(index === 0 ? text : parts.slice(index).join(" "));
            return;
          } finally {
            audio.onended = null;
            audio.onerror = null;
          }
        }
      }).catch((error) => console.warn("Judge audio could not be played", error))
        .finally(() => {
          finishCurrent = undefined;
          pendingCues--;
          if (active && pendingCues === 0) onSpeakingChange?.(false);
        });
    };

    speech?.getVoices();
    document.addEventListener("click", primeAudio, { capture: true, once: true });
    socket.on("voice_cue", onVoiceCue);
    return () => {
      active = false;
      socket.off("voice_cue", onVoiceCue);
      document.removeEventListener("click", primeAudio, true);
      audio.pause();
      audio.onended = null;
      audio.onerror = null;
      audio.removeAttribute("src");
      audio.load();
      if (speaking) speech.cancel();
      finishCurrent?.();
      if (pendingCues) onSpeakingChange?.(false);
    };
  }, [socket, hostId, myId, onSpeakingChange]);
}
