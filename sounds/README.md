# Sounds

`nasa/`: eight launch clips downloaded 2026-12-09 from https://www.nasa.gov/historical-sounds/
(NASA-produced audio, public domain). `index.html` plays each with its whisper transcript.
Scott picks by ear (Claude can't hear); then trimmed into countdown / roar / taper clips for firmware.

## Firmware clip (picked by Scott 2026-12-09, revised same day)

`firmware/launch.wav` is the single launch clip on the XIAO: 27.0 s, 22.05 kHz mono 16-bit, 1.19 MB, -17.3 LUFS, -1.5 dBFS peak.

- 0–10.99 s: the whole STS-26 clip: "Three, two, one, zero, and lift off! / Lift off! Americans return to space as Discovery clears the tower." Fades out 10.2–10.99 s.
- The STS-131 launch nats come in at 8.0 s ("…as Discovery clears the tower") with a 3 s fade-in, run to 27 s, and end in a 4 s fade-out (the taper).
- **Flame cue: "lift off" lands at about 4.7–5.6 s** (mlx_whisper word times); the firmware lights the flame there.
- **Countdown cues (measured 2026-12-13, speech-band envelope, 20 ms windows, ±0.05 s):** "three" starts
  **0.22 s** (loudest 0.50), "two" **1.50 s** (loudest 1.64), "one" **2.64 s** (loudest 2.84), "zero"
  **3.34 s** (loudest 3.44), each word over by ~0.35–0.65 s. The beats are not even (1.28, 1.14, 0.70 s
  apart). Whisper's word starts (0.00 / 0.62 / 2.10 / 3.12) run early because it snaps a word's start
  back to the end of the previous one; use the envelope numbers. The clip's background sits only ~15 dB
  under the voice, so a plain loudness threshold misses words: the envelope was taken after a
  first difference (cuts rumble) and a 3.5 kHz low-pass. Scott has not checked these by ear.

Why it's one file: the first cut stopped at "lift off!" (5.85 s) and Scott said it clipped too much, because the second line is the historical one, and he wanted the roar to come in slowly under the end of that sentence. A crossfade that long is simpler baked into the file than mixed in firmware.

Each source was loudnorm'd to -16 LUFS on its own, mixed without auto-normalising, then limited.
