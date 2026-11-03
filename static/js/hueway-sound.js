/* HueWaySound: notification sounds generated in the browser (no audio files).
   Settings are saved in localStorage, so any page can read or change them. */
(function () {
  const KEY_SOUND = 'hueway.sound';
  const KEY_VOLUME = 'hueway.volume';
  const SOUNDS = ['ping', 'chime', 'pop', 'none'];
  const KEY_VIBRATE = 'hueway.vibrate';
  const DEFAULTS = { sound: 'chime', volume: 0.6, vibrate: true };

  let ctx = null;

  /* ---------- Settings (safe if storage is blocked) ---------- */
  function read(key, fallback) {
    try {
      const v = localStorage.getItem(key);
      return v === null ? fallback : v;
    } catch (e) { return fallback; }
  }
  function write(key, value) {
    try { localStorage.setItem(key, String(value)); } catch (e) { /* ignore */ }
  }

  function getSound() {
    const s = read(KEY_SOUND, DEFAULTS.sound);
    return SOUNDS.includes(s) ? s : DEFAULTS.sound;
  }
  function setSound(name) {
    if (SOUNDS.includes(name)) write(KEY_SOUND, name);
  }
  function getVolume() {
    const v = parseFloat(read(KEY_VOLUME, DEFAULTS.volume));
    return Number.isFinite(v) ? Math.min(1, Math.max(0, v)) : DEFAULTS.volume;
  }
  function setVolume(v) {
    write(KEY_VOLUME, Math.min(1, Math.max(0, Number(v) || 0)));
  }

    /* ---------- Vibration ---------- */
    // true on most Android browsers. iPhones/iPads (Safari) don't support it.
    function canVibrate() {
    return typeof navigator.vibrate === 'function';
    }
    function getVibrate() {
    const v = read(KEY_VIBRATE, String(DEFAULTS.vibrate));
    return v === 'true';
    }
    function setVibrate(on) {
    write(KEY_VIBRATE, on ? 'true' : 'false');
    }
    // vibrate()                 -> uses the saved setting
    // vibrate(true)             -> force it (settings page preview)
    function vibrate(force = getVibrate()) {
    if (!force || !canVibrate()) return;
    try { navigator.vibrate([40, 40, 40]); } catch (e) { /* optional */ }
    }

    // Sound + vibration together, for scan results
    function notify() {
    play();
    vibrate();
    }

  /* ---------- Audio ---------- */
  // Call inside a click handler so the browser allows sound later
  function unlock() {
    try {
      ctx = ctx || new (window.AudioContext || window.webkitAudioContext)();
      if (ctx.state === 'suspended') ctx.resume();
    } catch (e) { /* sound is optional */ }
  }

  // One tone with a quick fade in/out. freqEnd makes it glide (used by "pop")
  function tone({ freq, freqEnd, start = 0, dur = 0.25, type = 'sine', peak }) {
    const t = ctx.currentTime + start;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, t);
    if (freqEnd) osc.frequency.exponentialRampToValueAtTime(freqEnd, t + dur);
    gain.gain.setValueAtTime(0.0001, t);
    gain.gain.exponentialRampToValueAtTime(peak, t + 0.01);
    gain.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    osc.connect(gain).connect(ctx.destination);
    osc.start(t);
    osc.stop(t + dur + 0.05);
  }

  const PATTERNS = {
    // single bright tap
    ping: p => tone({ freq: 1568, dur: 0.35, peak: p }),
    // two rising notes
    chime: p => {
      tone({ freq: 880, dur: 0.25, peak: p });
      tone({ freq: 1318.5, start: 0.09, dur: 0.3, peak: p });
    },
    // short bubble: pitch drops fast
    pop: p => tone({ freq: 520, freqEnd: 140, dur: 0.12, peak: p * 1.2 }),
  };

  // play()                -> uses saved sound + volume
  // play('pop', 0.5)      -> preview a specific sound/volume (settings page)
  async function play(name = getSound(), volume = getVolume()) {
    if (name === 'none' || volume <= 0 || !PATTERNS[name]) {
        return;
    }

    unlock();

    if (!ctx) return;

    try {
        await ctx.resume();

        if (ctx.state !== 'running') {
            console.error('AudioContext is not running:', ctx.state);
            return;
        }

        PATTERNS[name](0.5 * volume);
    } catch (error) {
        console.error('Sound playback failed:', error);
    }
}

  window.HueWaySound = {
    sounds: SOUNDS,
    getSound, setSound, getVolume, setVolume,
    canVibrate, getVibrate, setVibrate, vibrate,
    unlock, play, notify,
    };
})();