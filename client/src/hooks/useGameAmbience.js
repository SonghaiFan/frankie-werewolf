import { useCallback, useEffect, useRef } from "react";

const backgroundLevel = 0.55;
const duckedLevel = 0.2;
const transitionSeconds = 0.25;

export function useGameAmbience(phase, isHost) {
  const player = useRef(null);
  const scene = phase.startsWith("NIGHT_") ? "night"
    : phase.startsWith("DAY_") ? "day"
    : null;

  useEffect(() => {
    if (!isHost || !window.AudioContext) return;

    const buffers = new Map();
    const loading = new AbortController();
    let context;
    let volume;
    let track;
    let scene;
    let ducked = false;
    let revision = 0;

    function loadBuffer(name) {
      if (!buffers.has(name)) {
        const url = `${import.meta.env.BASE_URL}audio/ambience/${name}.mp3`;
        const buffer = fetch(url, { signal: loading.signal })
          .then((response) => {
            if (!response.ok) throw new Error(`Could not load ${name} ambience`);
            return response.arrayBuffer();
          })
          .then((data) => context.decodeAudioData(data))
          .catch((error) => {
            buffers.delete(name);
            throw error;
          });
        buffers.set(name, buffer);
      }
      return buffers.get(name);
    }

    async function playScene() {
      const request = ++revision;
      if (context?.state !== "running") return;

      const now = context.currentTime;
      if (track) {
        track.gain.gain.cancelScheduledValues(now);
        track.gain.gain.setTargetAtTime(0, now, transitionSeconds / 4);
        track.source.stop(now + transitionSeconds);
        track = undefined;
      }
      if (!scene) return;

      try {
        const buffer = await loadBuffer(scene);
        if (request !== revision) return;

        const source = context.createBufferSource();
        const gain = context.createGain();
        const start = context.currentTime;
        source.buffer = buffer;
        source.loop = true;
        source.connect(gain);
        gain.connect(volume);
        gain.gain.setValueAtTime(0, start);
        gain.gain.linearRampToValueAtTime(1, start + transitionSeconds);
        source.onended = () => {
          source.disconnect();
          gain.disconnect();
        };
        source.start();
        track = { source, gain, scene };
      } catch (error) {
        if (!loading.signal.aborted) console.warn("Ambience could not be played", error);
      }
    }

    player.current = {
      setScene(next) {
        scene = next;
        void playScene();
      },
      setDucked(speaking) {
        ducked = speaking;
        volume?.gain.setTargetAtTime(
          ducked ? duckedLevel : backgroundLevel,
          context.currentTime,
          0.05
        );
      },
    };

    const unlock = () => {
      if (context?.state === "running") return;
      if (!context) {
        context = new window.AudioContext();
        volume = context.createGain();
        volume.gain.value = ducked ? duckedLevel : backgroundLevel;
        volume.connect(context.destination);
      }
      context.resume().then(() => {
        if (!loading.signal.aborted && track?.scene !== scene) void playScene();
      }).catch(() => {});
    };
    document.addEventListener("click", unlock, true);

    return () => {
      revision++;
      loading.abort();
      player.current = null;
      document.removeEventListener("click", unlock, true);
      context?.close().catch(() => {});
    };
  }, [isHost]);

  useEffect(() => {
    player.current?.setScene(scene);
  }, [isHost, scene]);

  return useCallback((speaking) => player.current?.setDucked(speaking), []);
}
