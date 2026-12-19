# Firmware kickoff (for a fresh session, planned 2026-12-13)

Scott, 2026-12-12: "lets plan on getting the firmware started tommorow in a diff session".
Nothing in firmware is written yet. Start here, then read the files named below.

## What already exists

- **Plan:** `docs/plans/2026-12-09-tonie-rocket-build.md` Tasks 2–4 (scaffold + host-tested
  behavior library, WAV parser tested against the real clip, hardware glue). Pin map at line ~671,
  pin constants at ~700. Written 2026-12-09, **before** the changes listed below: check each task
  against them before building.
- **Sound:** `sounds/firmware/launch.wav` (27.0 s, 22.05 kHz mono 16-bit, approved). The flame
  lights at "lift off", about 4.7–5.6 s in (`sounds/README.md`).
- **Flame effect, bench-proven 2026-12-13:** `tools/led-test/src/main.cpp` holds a heat model
  (yellow root → red tips, per-LED sine "licks") and a launch timeline synced to `launch.wav`:
  idle to 5.0 s, ignite over 1 s, full to 23 s, fade to idle by 27 s. Run on run C (22 LEDs, cap
  90/255) with the WAV played on the laptop; **Scott: "It's going to be very cool… some tuning to
  do… fantastic."** Tuning not done yet (ignite point, burst brightness, fade). Port the model,
  don't restart it; the browser preview used the same math. Measured currents in `docs/measurements.md`.
- **Countdown on the flame (idea, 2026-12-13, not decided):** the LEDs are enough for a blocky
  3×5 digit (columns 19 mm apart, LEDs 6.9 mm down each; R2…L2 give ~76 × 115 mm), but the cover is
  built to blur (18 mm gap + 4 mm gyroid), so digits will likely smear; Scott: "with the diff it
  might not matter". A step-down (3 → 2 → 1 bands) or three pulses on the voice cues needs no
  legibility. Untested either way; judge by eye once the flame is lit. Cue times for "3, 2, 1" in
  `launch.wav`: 0.22 / 1.50 / 2.64 s, "zero" 3.34 s (`sounds/README.md`). **Bench test built 2026-12-13** (`tools/led-test`, needs all 107 LEDs
  wired): keys `3` `2` `1` hold a count, `k` steps through digits narrow (R1/C/L1) / digits wide
  (R2/C/L2, dark columns between strokes) / steps / pulses, `j` plays 3-2-1 on 1 s beats then the
  launch from ignition. Positions come from `src/led_map.h`, generated from `cad/flame/led_map.csv` by
  `gen_led_map.py` (re-run it if the map changes). Digits checked off-board in the front view (not
  mirrored); not yet seen lit.
- **Idle glow candidate (2026-12-13):** pale sky blue #22343B breathing, dithered (spec Behavior
  section; the BREATHE branch of `tools/led-test/src/main.cpp`). At low levels WS2812B 8-bit steps show:
  keep the per-LED error-diffusion dither and a fast frame rate for any dim fade.
- **Launch tuned on the left side + centre (Scott, 2026-12-15; `tools/led-test`, `pio run -e left-centre`):**
  the fire comes up the CENTRE run; white venting and the roar's white stay on the side runs (weighted
  by |x|, smooth 10-45 mm, so the right mirrors it); centre colour starts ~2/3 of the way up (orange from
  ~75 mm below the plate). "Just about there"; recheck once the right side is lit, maybe a bit more.
  **After the launch: no more flame, fade into the sky-blue breathing** (starts at its floor).
- **Launch on the whole flame, 2026-12-16 (Scott: "pretty darn close to perfect", tune again later;
  `pio run -e full`):** roar centre warmer and brighter: pale root skipped (`CENTRE_WARM` 0.15), color stops
  pulled up further (`CENTRE_UP` 0.85, was 0.55), 40% brighter (`CENTRE_GAIN` 0.40); the bottom 4 LEDs of
  L1 and R1 ramp into the same warm treatment (no steam white, orange-red, `spreadOf()`). All in the roar
  (10-23 s) only.
- **LED map:** `cad/flame/led_map.csv`, 107 WS2812B (111 until 2026-12-15, when L1 and L2 lost one LED each at the bottom; R1 and R2 one each 2026-12-16) in chain order L1 L2 L3 R1 R2 R3 C T with
  each LED's position, made by `cad/flame/strip_layout.py`. The firmware paints the yellow-root →
  red-tip gradient and the flicker from these positions (white backer, clear shell: the colour
  comes from the LEDs).
- **Board:** `kicad/README.md` and `docs/carrier-board.md` (J7 console SW/GND/LED+/LED−, J8 flame
  +5V/DIN/GND, J9 switch Quiet/GND/Loud). XIAO ESP32-S3 + MAX98357A on sockets.
- **Two boards, two pin maps (2026-12-13).** The one-sided MILL board (`kicad/carrier-mill/`, likely
  the one built, cut at SLN) has D3 = LOUD, D4 = QUIET, D8 = I2S LRC, D9 = I2S BCLK, and J7 wired as
  BTN, DIN, GND, +5V. V1 (JLCPCB) keeps D3 QUIET, D4 LOUD, D8 BCLK, D9 LRC. Unchanged on both: D0 BTN,
  D2 flame data, D5 AMP SD, D10 DIN. **D1 differs since 2026-12-16:** on the mill board it is the
  CONSOLE WS2812B data (through U1 gate D): one chain, CRT strip 2–3 pixels (count it on the bench; was 4) then LAUNCH backlight **5** (Scott 12-17; was 6), so
  the screen and the sign can do different things (Scott wanted them not blinking in unison). Start
  the CRT at pure green 40/255 (diffusion test 12-16: a glow, not a bright spot). V1 keeps D1 = LED gate. Make the pins a per-board config (table in
  `docs/carrier-board.md`, "Mill version laid out"), not constants.

## v1 scope (started 2026-12-19, Scott: "start the v1 firmware now")

Code in `firmware/` (PlatformIO project at the repo root, `platformio.ini`), as the 12-09 plan's
Tasks 2-4 laid out, updated for everything below. **In v1:** launch on the RELEASE of a press, with
`launch.wav` and the flame look tuned on the bench (ported from `tools/led-test`, not restarted);
sky-blue breathing idle (dithered); nightlight on a 2 s LAUNCH hold; momentary sound switch stepping
Off/Quiet/Loud on release with a chirp, saved in NVS; console chain (CRT + LAUNCH backlight 10/255,
not in unison); a firmware LED current limit (estimated from the 12-13 per-channel readings) under
the brightness cap; pins per board (`-D BOARD_MILL` default, `-D BOARD_V1`). **After v1, same
session if time allows:** the 10 min power-up hotspot with OTA upload, because once it hangs at the
house, a firmware without it can only be updated over USB inside the bell. **Later:** settings page,
auto dimming, countdown styles, all-off.

**Hotspot + OTA built and flashed 12-19** (open network, Scott). **Settings page built the same day
(Scott: "Build it now")**, ported from the mockup canvas: `firmware/src/settings_page.h` (page),
`hotspot.h` (`/api/*`), `firmware/lib/rocket/settings.{h,cpp}` (values, limits, host-tested). On
the page: Test launch with countdown phase and Stop; Flame, Sky-blue glow, Button and LAUNCH sign
(%); Loud and Quiet (%) with Play (2.5 s of the roar at that level, whatever the switch says);
Nightlight on/off, Amber / Sky blue / Warm white, flame level, **Button and LAUNCH sign level
while the nightlight is on** (Scott 12-19: the console gets its own control inside the Nightlight
group; 50 % = CRT 8 + sign 10, 0 = dark; settings v2, a saved v1 blob carries over), 15 / 30 / 60 min; Save, Undo, Reset to
defaults (page-only until Save); firmware upload. Dragging shows the change on the rocket at once
(Flame and Nightlight show a 3 s preview on the idle flame); unsaved changes are dropped when the
last phone leaves. Saved as one blob in NVS (`cfg`, versioned: a blob of another version loads
defaults). **Defaults keep the bench look** (Flame and glow 70 % = cap 90, sign 50 % = sign 10 /
CRT 20-40), Quiet 15 / Loud 50 still placeholders, **nightlight OFF by default as the spec says**:
turn it on on the page before the 2 s hold does anything. Left out until the firmware does them:
Dim in a dark room, Countdown style. Checked in a browser against a stand-in for the API (every
control, the Loud/Quiet limit, Save, launch phases, Stop); not yet used from a phone on the rocket.

## Changed since the 12-09 plan (decide or carry forward)

1. **LED count 109 (was 111 until 2026-12-15), not ~20.** Spec line ~262 still says "~20, under ~1 A". A brightness cap of
   ~600 mA was proposed on 12-12 and **not decided**. Power is injected at three points (L1, R1, C)
   from the bus board in the flame.
2. **OTA via the rocket's own on-demand hotspot** (carrier schematic decision, 12-12). Spec line 14
   still says "Wi-Fi disabled in firmware"; there is no Wi-Fi at my grandson's house.
   **Decided (Scott 2026-12-19): the hotspot comes on by itself for 10 min after power-up, then
   turns off.** Chosen over always-on (visible to the neighbours all day, ~0.1 A constant in the
   bell [ESTIMATE], and Wi-Fi bursts on the shared 5 V are an untested buzz risk for the amp) and
   over gesture-only (nothing to remember for the first setup). **Also decided (Scott 12-19, "Yes,
   all three"):** holding the sound switch UP ~3 s brings it back for another 10 min; it never shuts
   off while a phone is connected (the 10 min counts from the last client leaving); and it ~~has a password~~
   **is OPEN, no password: Scott reversed that the same day ("get rid of the password") after his
   phone asked for it.** Cost accepted: anyone in range while it is up can load firmware; exposure is
   limited to the 10 min after power-up or a switch hold. A physical-presence gate (uploads only right
   after a switch hold) is the fix if that ever matters; not built. This repo is PUBLIC: the password goes in a
   gitignored header like `tools/led-test/src/wifi_secrets.h`, never in a committed file. Bench check
   once the Dayton plays: any amp buzz with the hotspot up.
   **Built 2026-12-19, not yet run on hardware** (`firmware/src/hotspot.h`): SSID `Rocket-XXXX` (last
   MAC bytes), open (no password since 12-19; the gitignored
   `hotspot_secrets.h` is gone), captive portal (DNS answers every name with
   192.168.4.1), a plain status + firmware-upload page (the designed settings page replaces it later),
   uploads refused during a launch. From a laptop on the hotspot: `pio run -e mill-ota -t upload`.
3. **The button is the printed CRT** (2026-12-16; the Fayelume 24 mm LED button was dropped for
   poor quality): a green "screen" plunger on a roller-lever microswitch (D0), **wired NO to GND
   (2026-12-17): `pinMode(D0, INPUT_PULLUP)`, pressed = LOW; no pull-up on the board** (why NO:
   `docs/carrier-board.md`, LAUNCH console row), lit by a 4-pixel
   WS2812B strip; the LAUNCH backlight is a **5-pixel** strip (12-17; was 6) after it on the same data line (D1, mill
   board). Was: Fayelume LED PWM-dimmed from D1 through the AO3400, backlight wired across it.
4. **Speaker is the Dayton DMA45-4, 4 Ω.** Open: the 9→5 V buck must take ~0.8 A peaks; Quiet/Loud
   levels are set in firmware.
5. **Sound switch is a MOMENTARY (ON)-OFF-(ON) toggle, not a 3-position latching one** (Scott
   2026-12-18; the only latching center-off toggle is at LRD, `docs/bom.md`). Off / Quiet / Loud is a
   state held in firmware: flick up = one step louder, flick down = one step quieter, act on the
   press edge (debounced; holding it does nothing more), play a short chirp at the new level (none at
   Off), button glow follows the state. **Saved in NVS and restored at power-up** (Scott "Yeah",
   12-18). Same wiring as before: center to GND, outer pins to D3/D4 with INPUT_PULLUP; which flick
   reaches which pin is set by how it is mounted, so map it in firmware after the first test.
6. **Volume caps on both ends** (Scott 2026-12-18): **Loud has a ceiling** (never louder than a set
   maximum) and **Quiet has a floor** (never so quiet it can't be heard), so the switch only ever
   picks between two known-good levels. Both caps are settings on the hotspot page (below), saved in
   NVS, and sit under the firmware's hard ceiling. Starting values set by ear through the Dayton
   (`docs/todo.md`, "Quiet / Loud volume levels").

## Scott's firmware ideas (2026-12-15)

Scott: "the brightness and the volume limits should be able to be set in the rocket web portal".

- **Settings page on the rocket's own hotspot** (the same on-demand hotspot as OTA, item 2): set the
  **brightness limit** (flame cap, item 1; maybe idle glow and button LED too) and the **volume
  limits** (the Quiet and Loud levels, item 4). Saved in flash (NVS), so they survive power-off.
- The firmware keeps a hard ceiling the page cannot exceed (supply/buck current for LEDs,
  ~0.8 A speaker peaks); the page sets values under it.
- **Test launch button on the page** (Scott 2026-12-15): runs a full launch at the levels just set,
  so they can be judged by eye and ear before saving.
- **Nightlight by config, not assumed** (Scott 2026-12-15): an on/off setting on the page, off
  unless turned on; color, level and the 30 min timeout there too. Spec Behavior section amended.
- **Finished-looking UI** (Scott 2026-12-15: "much more finished looking than we did with the info
  orb"). The orb page (`hot-info-orbs/firmware/src/core/settings/SettingsPage.cpp`) is browser
  defaults: white page, gray fieldsets, plain inputs, HTML assembled from C++ strings. For the rocket:
  - Design it as a real page first (a mockup Scott approves), then put it in firmware; keep it as
    its own HTML/CSS/JS file in the repo, gzipped into flash at build, not C++ string concatenation.
  - Rocket's own look: its colors (white fuselage, red nose/fins, black shelves, the sky-blue idle),
    a rocket silhouette header, big phone-sized controls, sliders that show their value, the test
    launch as the main button. Few settings, so one screen, no navigation bar.
  - Live feedback: dragging the brightness slider changes the flame while you drag.
  - **Nothing from the internet:** the phone is on the rocket's hotspot, so no web fonts or CDN
    scripts; everything inline. Captive portal, so the page opens itself when the phone joins.
- Not designed yet: which values exactly.
- **Mockup v1 (2026-12-19, NOT yet approved):** private Claude design canvas "Rocket settings page
  mockup" (artifact `70b04026-1f3c-47f2-b250-e1e3d9c1315c`), one interactive phone screen: test
  launch on top, brightness (flame / sky-blue glow / button + LAUNCH sign), sound (switch level read
  only, Loud ceiling + Quiet floor with Play), nightlight (off by default; color, level, 15/30/60 min),
  dim in a dark room, countdown style, Save / Undo, firmware update, hotspot note. **Reset to
  defaults** (Scott 12-19) asks to confirm, then puts the defaults on the page as unsaved changes
  (Save writes them, Undo goes back), so a mis-tap costs nothing. Firmware: defaults are compiled
  in; "reset" = erase the settings NVS namespace and reload. Dark ground, red
  test button, sky-blue accents, system font only (the real page loads nothing from the internet).
  **Nightlight starts with a long press on LAUNCH: decided, Scott 2026-12-19 ("legit"),** as the
  spec's 2 s hold had it, when the nightlight is turned on in settings (off: the hold does nothing);
  a press ends it. Consequence for the firmware: **a launch fires on the RELEASE of a short press
  (< 2 s), not the press edge**, or every hold would launch first (presses during a launch are
  ignored). The lag is the length of a tap; judge it on the bench. A toddler who holds it gets the
  nightlight instead of a launch, which is harmless. Everything else stays off LAUNCH (switch map below).
- **All off until the next launch (idea, Scott 2026-12-19, not decided):** a long press or a
  multi-press of the LAUNCH button turns everything off, light and sound: flame dark (no idle
  breathing, no nightlight), CRT screen and LAUNCH backlight dark, no chirps. The next normal press
  wakes it and runs a launch. To settle with Scott:
  - **Long press or multi-press.** Long press is also the candidate for starting the OTA hotspot
    (item 2), so one gesture each, or the hotspot moves to something rarer (e.g. held at power-up).
  - **Toddler-proofing:** a 3½-year-old mashing or holding the button is normal use, so the gesture
    must not fire by accident (e.g. ≥ 3 s hold, or 5 quick presses), and a press during a launch
    must not cut the launch short.
  - Confirmation it took (e.g. the flame fades down rather than snapping off), and whether "off"
    survives a power cut (saved in NVS) or power-up always comes back on.
- **Sound switch as the grown-ups' control (idea, Scott 2026-12-19, not decided):** the momentary
  toggle (item 5) can carry the modes too. It sits in the bell floor pointing down (Bell Floor v2,
  `cad/README.md`), out of the toddler's eye line, so LAUNCH carries only launch (press) and nightlight (2 s hold,
  decided 12-19, above) and nothing he could hit by accident. **Needs one change to item 5:** step the volume on the RELEASE
  of a short flick (< ~1 s), not the press edge, or every hold steps the volume and chirps before
  it is recognized. Proposed map (Claude, 12-19; Scott to confirm):
  | Gesture | Does |
  |---|---|
  | short flick up / down | volume step (item 5) |
  | hold down ~3 s | all off until the next launch (idea above) |
  | hold up ~3 s | hotspot back on for 10 min: settings page + OTA (item 2; it also starts by itself at power-up) |
  | hold either way + press LAUNCH | test modes (countdown styles, demo launch, silent launch) |
  | held at power-up | recovery hotspot, even if the normal firmware path misbehaves |
  Moving the hotspot here clears the long-press clash on LAUNCH.
- **Auto dimming (idea, Scott 2026-12-15, not decided):** dim by time of day or by a light sensor.
  - *Time:* no Wi-Fi there, so no NTP. The page can set the clock from the phone's time on each
    visit; the ESP32 keeps it within seconds a day while powered, but a power cut loses it (fall back
    to undimmed). An RTC module (DS3231 + cell) fixes that at the cost of a part and two pins.
  - *Light sensor:* follows the real room (naps, curtains, bedtime that moves), no clock, survives
    power cuts. Must not see its own flame. **Scott 2026-12-15:** auto dim is defeated, or only
    partly applied, during a launch, so the bright flame never feeds back (sample and hold the
    level before a launch, ignore the sensor until it ends); placement away from the flame handles
    the idle glow and nightlight. That replaces the blank-frame read proposed earlier the same day. **Pins:** D6 and D7 are GPIO43/44,
    no ADC on the S3. **Settled 2026-12-15 (Scott: "add the sensor terminal to the mill carrier"):
    I2C on the mill board, J10 LIGHT = SDA (D6), SCL (D7), GND, 3V3** (`docs/carrier-board.md`, mill
    pin map). The V1 (JLCPCB) board still has D6/D7/3V3 unconnected. Firmware: `Wire.begin(D6, D7)`
    (GPIO43, 44); they are UART0 TX/RX, so the ROM may chatter on SDA at boot: start with a bus
    clear (9 SCL pulses) and treat a missing sensor as "no auto dim", never a fault. **Bench-tested 2026-12-17**
    (`tools/console-test`, `docs/console-test.md`): VIN must be 3V3 (the board's pull-ups go to VIN); auto-ranging
    one step per reading gives a capped reading or two on a sudden change, so on raw 65535 jump to the least
    sensitive range. **LAUNCH backlight level (Scott by eye, 12-17, bench, ~320 lx room): 10/255 settled** (5 also fine; 10
    leaves a slight underline at the cover-hook notch he accepts); 20–40 leaks a dirty glow round the letters and under the front. The test curve's 6–120 is far too bright.
  - **Parts (2026-12-15).** On hand: nothing usable (InvenTree: the SparkFun kit's LDR #711 is at 0;
    #57 is a slotted IR interrupter). Options, prices unverified (+40%, estimates):
    1. **I2C sensor on D6 (SDA) / D7 (SCL), no pin swap:** VEML7700 breakout (reads down to very dark
       rooms, eye-matched; ~$7 est.) or BH1750 / GY-302 (cheaper, ~$4 est., weaker in the dark).
       Board: a 4-way terminal (3V3, GND, SDA, SCL) plus traces from D6, D7 and 3V3 (all three are
       no-connects now); the breakout carries its own pull-ups.
    2. **Analog, with the switch moved to D6/D7:** ALS-PT19 or TEMT6000 breakout, or a GL5528 LDR +
       10 k divider (~$1 est.). 3 wires (3V3, signal, GND) into a freed ADC pin (D3 or D4).
    Either way: a harness run to the sensor and a printed window/mount facing the room, not the flame.
  - **Candidate part (Scott, 2026-12-15):** BTFO VEML7700 2-pack, $8.99 (order-list item 17), an
    Adafruit 4162-style board. **Feed VIN 3.3 V, not 5 V:** if it copies Adafruit's level shifters,
    as the layout suggests, the SDA/SCL pull-ups on the host side go to VIN, and 5 V on them would
    reach the ESP32's pins, which are not 5 V tolerant. Measure the board for the mount when it arrives.
  - **Where it goes, Scott's idea 2026-12-15 (preferred; Scott has it mostly modeled, shaped like a
    3-ring binder; which Fusion doc not recorded yet):** on TOP of the LAUNCH console
    in its own small extension enclosure, so the console body stands between the sensor and the
    button LED and LAUNCH backlight: no light-tight pocket needed. Same 4 wires down through the
    console into the raceway. To design: the box (VEML7700 board ~25 × 18, measure it), a window
    or open top facing the room, how it fixes to the console top (screws into the top or a slide-on
    cap), and that it reads as part of the console (a "sensor pod" on the desk).
  - **Pod shape decided (Scott, 2026-12-15 evening): a closed 3-ring BINDER** lying on the console top, like
    the flight-plan binders on Mission Control consoles (NASA photo S69-34314 showed one). Its own
    component (launch parts doc), set at a slight angle in plan so it looks put down, **glued** to the top
    (no screws or inserts), wires through one hole from the console up into the binder's pocket. Spine to
    the room reads **NASA** in plain letters (no meatball/worm logo in this public repo: protected
    insignia); sensor looks up through a clear "label window" in the front cover. Rejected the same
    evening: sun-sensor hood, warning-light lens, guarded switch (Scott "not sold"). Flat top available:
    50 × 34.5 (≈45 × 32 inside the r2.5 rounds). **It may hang over (Scott: "hanging over is what sells
    it"), "just enough to break the lines".**
  - **Modeled 2026-12-15 (Launch Button v12, Assy v56; tabs dropped v13 / Assy v57):** 40 × 36 × 9.5 (real-binder proportions at ~2×),
    spine across the console facing the room, turned 6°, overhangs the console's back edge ~7 mm
    (clear of everything in the Assy, checked v56); the wire hole
    (Ø5) sits under the part on the flat. Sensor pocket 26.5 × 19 × 8.3 deep from the base, board size
    from the listing until the VEML7700 arrives (PO-0332, placed 12-15): measure it then. Prints base
    down, so the 2 locating pins (Ø2 × 2) are on the CONSOLE top and the binder has Ø2.4 holes
    (Scott: "depending on print orientation the pins could come out of the console top"). A loose
    3.5 mm U spacer under the board holds the sensor up at the window (v14; height = pocket − VEML7700
    3.0 package − 1.6 board − 0.2), `launch-binder-spacer.3mf`. Detail: `cad/README.md`, Launch console section.
  - **Earlier proposal (2026-12-15, superseded by the line above; its fit check kept):** under the flat top of
    the LAUNCH console, looking up through a small window. The bell sits between it and the flame,
    and the raceway already runs from the console into the bell, so it is 4 more wires on a path that
    exists. Needs a light-tight pocket from the window to the sensor, because the button LED and the
    LAUNCH backlight live in the same console. A hand over it at a press doesn't matter (the reading
    is held through a launch; average it over minutes). Runner-up: behind the nose porthole (far from
    the flame, a natural "eye"), but ~0.8 m of I2C up the back of the plate. Rejected: the bell floor
    (looks down at the flame) and the deck top (the Toniebox's own light ring).
  - **Fit checked 2026-12-15 (Launch Button doc v10, read only, nothing changed):** console frame
    x −170.8..−120.8, y 54 (bottom) .. 114 (top, normal +y), z −143 (apron) .. −88 (back wall).
    Flat top runs z −122.5 → −88, 3.5 shell, so the inside under it is y 110.5 down, x −124.3..−167.3
    (43 wide), z −91.5 back to the slope (~27 deep). Button hole Ø24.2 centred (−145.8, 90.9, −130.5),
    axis (0, −0.423, 0.906) into the console. With the listing-photo sizes (thread Ø24 ~30 long, nut
    Ø32 × 8) the button's top edge is y ~100.6 at z −113 (nut), ~94.6 at z −110, ~89 at its end
    (z ~−98). **The board fits** long side along x (x −133.1..−158.5), short side z −92..−110, chip up
    under the top: chip top y ~110, board bottom ~105.4, **~10 mm over the button at the board's front
    edge**; the Ø8 cover-screw bosses at z −95.5 are only 7.5 tall (y ~55–62), no conflict. Not
    checked by interference: the button isn't modeled; its length is measured (29 mm below the bezel
    incl. tabs, Scott 2026-12-15, vs ~30 from the photo, so ~0.4 mm more room here), the rest from the photo.
  - **Window (Scott asked 12-15 whether clear PETG is too diffuse): no.** An ambient sensor wants the
    total light, not an image; diffusion even helps its angle response. A thin window (0.6–1 mm) loses
    some light, but a fixed loss is a scale factor the page's dim levels absorb, and the VEML7700
    resolves ~0.004 lx. What matters: keep the clear piece from light-piping the button LED/backlight
    (it must not reach into the console cavity; the collar round the chip seals it), and the red top
    itself bleeds light (mockup finding), which only adds room light. Clear in a red console is a
    third filament on the H2D, so likely a separate clear plug pressed into a Ø4–5 hole.

## Not for this session

PCB order, flame print (2026-12-13 is also flame print day), cover-snap coupon.
