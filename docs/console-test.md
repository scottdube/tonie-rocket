# LAUNCH console bench test

Written 2026-12-17, when the backlight hood (v38) was printed and the VEML7700 arrived. Run it with the
harness soldered and **before the console is sealed** (hood glued behind LAUNCH, binder glued on top):
after that, a bad joint means cutting something open. Sketch: `tools/console-test` (builds clean, PlatformIO,
same platform as the flame tests). **Not yet run on hardware.** Harness and assembly order:
`docs/wiring/console-wiring.svg`.

## Order (Scott, 2026-12-17)

Test in stages, because the sensor's wires can't go up until the console is part built:

1. **Lights first** (tests 2, 3 and 7, plus 4 if the switch is wired). No sensor yet: boot says
   `no VEML7700`, which is expected, and the backlight runs at a fixed level.
2. Lights pass, then glue the hood and assemble.
3. Then the sensor: the 5 V check (section 0) before SDA/SCL go to the XIAO, then tests 1, 5, 6 and 8.

Two things from the wiring diagram that this order has to keep:
- The sensor's +5V/GND taps come off the backlight strip's free OUT end (diagram step 2), and that end
  sits in the hood's corner bay. Solder the taps before the hood is glued: long, and with the ends taped
  apart, because they're live during the light test. The 5 V check only needs the sensor, a 5 V supply
  and a meter, so doing it now tells you whether the taps are needed at all.
- The sensor's 4 wires go up the Ø5 hole before the CRT carrier goes in (diagram step 6), even if
  they're not soldered to the sensor yet.

## 0. Before anything touches the XIAO: the sensor's 5 V check

The harness takes the sensor's VIN off the backlight strip's +5V. That is safe only if this board's
SDA/SCL pull-ups go to its own 3.3 V regulator, not to VIN (`carrier-board.md`, J10). Check the real board:

1. VIN to 5 V and GND to GND, nothing on SDA or SCL.
2. Meter SDA to GND, then SCL to GND.
   - **~3.3 V:** the pull-ups are on the 3.3 V side. Sharing 5 V is fine, wire it as drawn.
   - **~5 V:** the pull-ups are on VIN. Feed VIN from 3V3 instead (the 7th wire, the orange dashed one
     on the diagram) and leave the strip tap off.
3. Write the reading down here.

While you're at it, measure the board (length × width × thickness, and the chip's height above the board).
The binder's pocket (26.5 × 19) and spacer were sized from the listing, so check them against the real board.

## 1. Bench wiring

**On the carrier:** plug the harness into J7 and J10 and you're done. U1 and R2 are already on the data line.

**Bare XIAO (carrier not milled yet):** the harness's carrier ends go to the XIAO's pins:

| Harness wire | XIAO | Note |
|---|---|---|
| BTN (yellow) | D0 | switch NO; C goes to GND |
| DIN (green) | D1 through a 330 Ω | the carrier's R2 |
| GND (black) | GND | |
| +5V (red) | 5V | USB powers it: 8 pixels at the test levels ~0.1 A, a launch flash ~0.35 A |
| SDA (blue) | D6 | |
| 3V3 (7th wire, 12-17) | 3V3 | to the sensor's VIN, never to its 3Vo |
| SCL (white; no purple on hand, Scott 12-17) | D7 | |

A bare XIAO drives the strip at 3.3 V where the carrier's U1 gives 5 V. A short strip usually takes 3.3 V
fine (the flame tests did). If the first pixel flickers or shows wrong colors on the bench, it's the 3.3 V
level, not the joint.

## 2. Flash

```
cd tools/console-test
pio run -t upload
pio device monitor
```

## 3. Tests (pass = all of these)

| # | Do | Pass |
|---|---|---|
| 1 | Watch the boot lines | `VEML7700 OK (ID 0x..81)` and `button reads up at boot`. A press read at boot = wired to NC or BTN shorted to GND. No sensor: SDA/SCL swapped is the usual cause |
| 2 | Boot walk (or `w`) | Pixels light one at a time: green on the CRT strip, white on LAUNCH, nothing past the end. **Count the CRT pixels:** if pixel 3 (green) lights nothing, the CRT strip has 2, so press `2`. A red pixel lighting = an extra pixel on a strip |
| 3 | `r`, `g`, `b`, then `W` | Every pixel shows each color. A pixel that loses a color or turns yellow in `W` = a bad 5V or GND joint |
| 4 | Press the CRT button 20 times (`a` mode) | Exactly 20 `PRESS` lines, one per press, each with its `release`. Two per press = contact bounce longer than 25 ms |
| 5 | Room light (`a` mode prints once a second) | A sensible lux (a lit room is roughly 50–500). Hand over the sensor: lux drops and the backlight dims. Phone flashlight on it: lux rises, backlight brightens. The range switches without errors |
| 6 | Press in `a` mode | 3 s launch: CRT flashing, backlight full, the line says `LAUNCH (lux held)`, then back to the glow |
| 7 | Wiggle each lead and the raceway bundle in `a` mode | No flicker, the sensor never drops out (`! sensor stopped answering`), no stray `PRESS` |
| 8 | `x` (cross-talk) | On the open bench the LEDs will add light: that is expected. Repeat once the hood and binder are on and the console is closed: it should read about 0 lx added |

The backlight's dim curve here (0.3 lx → 6/255 up to 300 lx → 120/255) is only for this test. The real one
isn't designed yet (`firmware-kickoff.md`, auto dimming).

## Results

**2026-12-17, lights stage (bare XIAO on USB, harness wired to the sensor leads, sensor not connected):**
- The first try showed only a pulsing yellow light: the XIAO still held an older sketch and DIN was on D2
  (the flame's pin) from the flame tests. Flashed the console test and moved DIN to **D1**.
- Boot: no sensor (expected), button reads up.
- Test 2 walk: **3 green (CRT) + 5 white (LAUNCH)**, chain = 8, matches the sketch default.
- Test 3: all 8 clean through red, green, blue, white (Scott).
- Test 7 wiggle (leads at the pads, raceway bundle, strips on white): no flicker (Scott). **Lights stage passes.**
- Test 4 button, first run: Scott pressed 20, the log has **10** (one held through the restart, so the boot line
  said "pressed at boot"; then 9 in ~25 s, each once, held 0.2–0.3 s, no doubles; then nothing for the last
  ~2.5 min of a 3 min window, reading "up" throughout = NO wiring correct). Not settled whether the other 10
  fell outside the window or stopped registering. **Rerun it** (10 presses, a flash each) before sealing.
- SCL wire is **white**, not purple (Scott 12-17: only blue and white left). Diagram updated.
- **Section 0, the 5 V check: FAILED** (Scott 12-17). VIN at 5 V, SDA/SCL open: SDA to GND almost 5 V, SDA
  to 3Vo 1.6 V. The pull-ups go to VIN, so VIN takes 3V3 (7th wire from J10 3V3 / XIAO 3V3), not the strip's
  +5V. Board measured 16.35 × 16.72 (binder pocket to be resized, `cad/README.md`).
- VIN on the XIAO's 3V3: SDA reads 3.3 V (Scott). SDA → D6, SCL → D7.
- **Test 1: pass.** Scan finds 0x10, `VEML7700 OK (ID 0xC481)`, button up at boot.
- **Test 5: pass** (90 s log). Open bench ~1160 lx (bright shop light, sensor loose beside the lit strips);
  hand over it 16 lx, cupped 2–6 lx, backlight followed 120 → 40–72; phone flashlight 13,000–17,400 lx
  (x1/8 range). The range stepped through all four settings without an error.
  Seen: a big sudden change gives one or two capped readings (raw 65535, e.g. 1887 lx at x1) while the
  range steps one setting per reading. Harmless here; the real firmware should jump straight to the least
  sensitive range on a 65535 reading.
- Button during these runs: 4 presses, each once, held 0.25–0.38 s, launch shown with `LAUNCH (lux held)`
  and the lux frozen through it (test 6 by the log; the flash itself not yet confirmed by eye). The 10-press
  rerun is still to do.
- **Binder over the sensor (same bench light):** ~791 lx vs ~1160 bare, so the window passes ~68 %.
  Hand/cupped 0.17–0.23 lx (backlight 6), phone flashlight 6000–8000 lx. Late in the run it read ~1178 at
  x1/8: either the binder was lifted (matches the bare 1160) or the x1/8 and x1 ranges disagree by ~40 %;
  ask before trusting the low-gain scale.
- Test 8 cross-talk on the open bench, binder on: LEDs added 0.5 lx to 1178 (0 %). The room was far too
  bright for this to mean much; repeat in a dark room.
- **Light pollution round the LAUNCH sign (Scott, by eye, backlight at the test's 120/255):** a dirty glow
  round the letters and light under the front where the bottom cover's hook goes in. Likely path: the
  hood's own hook notch (33 wide × 2.6, bottom wall, letter side) opens the hood right behind the letters.
  **The bottom cover WAS on** (Scott corrected me: I had assumed it off), so light gets past the installed
  hook: the 0.3 gap round the hook leg, or through the hook itself. Sketch now has a hand-set backlight
  (CONSOLE mode `+`/`-`, `A` = back to the sensor) to judge it at lower levels; first held at 40.
  **Stepped down by eye (Scott, room ~320 lx, bottom cover on, CRT at its green 40 throughout):** 40 still
  leaking, 30 better but still there, 20 tried, **~5 "might work"** (held at 6, the nearest step). So the
  backlight wants about 1/20 of the test curve's top (120), and the real dimming range sits far lower than
  the test's 6–120. **Then 10: "I think 10 will work"** (Scott): a slight underline of light where the
  cover hook goes, which he accepts. **Settled for now: LAUNCH backlight 10/255** in a ~320 lx room.
  Photo `docs/reference/console-lit-backlight-10.jpg` (Scott, 12-17, backlight 10, cover on, binder on;
  metadata stripped): letters white and crisp; a lighter red band round the word where the hood sits behind
  the face, and a bright red line under the word at the hook. CRT green even, "looks good" (Scott). Photos
  don't show this console as the eye sees it (cad/README, coupon notes), so judge by eye, not by this.
  Possible fixes if the underline bothers him later (none chosen): black tape or foil over the notch round
  the hook, or a hood revision that closes the notch with a baffle the hook slides behind.
- **Test 4 rerun: pass, 10 of 10** (Scott 12-17, console assembled, screw back in): each press counted
  once, held 0.22–0.29 s, no doubles. The first run's missing 10 are put down to presses outside its window.
- **Test 6: pass** by eye: every press gave the launch flash (Scott).
- After hot-gluing the sensor board to the console top: rescan finds it (ID 0xC481), ~570 lx steady, no
  dropouts logged while it was glued.
- The binder seats flat on its pins over the glued board (Scott). With it on, the live reading fell from ~570 to
  ~150 and then ~60 while Scott was handling it; not a settled figure (the loose-binder test earlier gave ~68 %).
- **Bottom cover screwed on (Scott 12-17): "went like butter".** The hook underline stays at 10/255 and
  Scott likes it ("kind of straight ... almost like we planned it"): keep it, no fix.
- Console-to-gantry nylocks: the installed carrier covers one hex pocket (TRAPS). Scott will try seating
  the nut with tweezers on 12-18 before pulling the carrier.
- **Test 8 cross-talk, dark (Scott 12-17 evening, console closed, binder glued, cover on): PASS.**
  - Under a box over the whole console: **0.00 lx, raw 0 at x2 / 800 ms** (resolution ~0.004 lx), both with
    the normal glow (CRT 40 + backlight 10) and with all 8 px white at cap 60. Lifting a box edge an inch did
    not move it; box fully off read ~2 lx (the shop had gone dark), so the sensor was live and the zero real.
  - Open shop at ~1.3 lx, drifting (dusk): all 8 white at 60 added **0.17 lx (13 %)**, light bounced off the
    bench and room, since under the box it was 0. The normal glow is ~1/5 of that light (~0.03 lx). Firmware:
    give the night dimming some hysteresis so it can't chase its own reflection.
- **Binder glued on (Scott, later 12-17):** ~550 lx with it off (reading taken while the glue was going on),
  **~313 lx steady with it glued on: the window passes ~57 %** (loose-binder test earlier: ~68 %).
- Bench test complete 12-17. (Binder resize dropped, Scott 12-17: sensor and binder hot-glued, `cad/README.md`.)
