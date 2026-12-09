# Sounds

`nasa/`: eight launch clips downloaded 2026-12-09 from https://www.nasa.gov/historical-sounds/
(NASA-produced audio, public domain). `index.html` plays each with its whisper transcript.
Scott picks by ear (Claude can't hear); then trimmed into countdown / roar / taper clips for firmware.

## Firmware clips (picked by Scott 2026-12-09)

`firmware/` holds what goes on the XIAO, 22.05 kHz mono 16-bit WAV, loudness-normalised (one-pass loudnorm, target -16 LUFS):

| File | Source | Cut |
|---|---|---|
| `countdown.wav` (5.85 s, 252 KB) | STS-26 liftoff | 0–5.85 s: "Three, two, one, zero, and lift off!" Cut between "off!" (ends 5.56 s) and the second "Lift" (6.10 s), word times from mlx_whisper. 0.25 s fade, because the engine noise runs under the voice and there is no silence to cut in. |
| `roar.wav` (19.0 s, 819 KB) | STS-131 launch nats | Whole clip, 0.3 s fade in, 4 s fade out (the taper is built in, not a separate clip). |

Measured: countdown -17.5 LUFS / -3.6 dBFS peak, roar -19.1 LUFS / -11.3 dBFS peak. Total 1.07 MB, which fits the XIAO S3's 8 MB flash in LittleFS. Quiet mode is a gain setting in firmware, not separate files.
