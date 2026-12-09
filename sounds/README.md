# Sounds

`nasa/`: eight launch clips downloaded 2026-12-09 from https://www.nasa.gov/historical-sounds/
(NASA-produced audio, public domain). `index.html` plays each with its whisper transcript.
Scott picks by ear (Claude can't hear); then trimmed into countdown / roar / taper clips for firmware.

## Firmware clip (picked by Scott 2026-12-09, revised same day)

`firmware/launch.wav` is the single launch clip on the XIAO: 27.0 s, 22.05 kHz mono 16-bit, 1.19 MB, -17.3 LUFS, -1.5 dBFS peak.

- 0–10.99 s: the whole STS-26 clip: "Three, two, one, zero, and lift off! / Lift off! Americans return to space as Discovery clears the tower." Fades out 10.2–10.99 s.
- The STS-131 launch nats come in at 8.0 s ("…as Discovery clears the tower") with a 3 s fade-in, run to 27 s, and end in a 4 s fade-out (the taper).
- **Flame cue: "lift off" lands at about 4.7–5.6 s** (mlx_whisper word times); the firmware lights the flame there.

Why it's one file: the first cut stopped at "lift off!" (5.85 s) and Scott said it clipped too much, because the second line is the historical one, and he wanted the roar to come in slowly under the end of that sentence. A crossfade that long is simpler baked into the file than mixed in firmware.

Each source was loudnorm'd to -16 LUFS on its own, mixed without auto-normalising, then limited.
