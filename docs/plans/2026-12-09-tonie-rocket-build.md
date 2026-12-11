# Tonie Rocket Shelf: Build Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. Tasks marked **[SCOTT]** are hands-on shop or house work: the agent prepares files and checklists, Scott does them and reports measured values, and the agent records those values in the repo.

**Goal:** A flat plasma-cut steel rocket wall shelf for my grandson's original Toniebox and about 20 Tonies, with a printed launch deck and flame that light up and play the NASA launch clip when the button is pressed. It runs offline from one 9 V wall wart.

**Architecture:** The steel (one 14 ga silhouette plate with brake-formed shelves, plug-welded from the back) carries all the load. Printed parts carry the electronics and everything a child touches most. The firmware is one Arduino sketch on a XIAO ESP32-S3. All of its behavior sits in a pure C++ library tested on the host (`pio test -e native`); `main.cpp` only connects that library to the pins, the WS2812B flame and the I2S amp. The single launch clip is embedded in flash.

**Tech Stack:** PlatformIO (`~/.platformio/penv/bin/pio`), espressif32 6.x (Arduino core 2.0.x), Unity for host tests, Adafruit NeoPixel, ESP-IDF legacy I2S driver, Fusion 360 for CAD, H2D for prints, CrossFire PRO with Powermax45 XP, SWAG press brake, BB-4816M magnetic brake, PrimeWeld MIG180.

**Spec:** `docs/specs/2026-12-09-tonie-rocket-design.md` (read it first). Sound: `sounds/README.md`.

## Global Constraints

- Self-sufficient: no Wi-Fi, no app, no Home Assistant. The firmware never includes `WiFi.h` or `BluetoothSerial.h`, so the radio stays off.
- One 9 V wall wart for everything. The Toniebox leg is never behind the buck converter or the polyfuse, so a fault in the rocket can't stop the box charging.
- WS2812B flame brightness is capped in firmware (`FLAME_MAX_BRIGHTNESS = 120`). Total 5 V draw stays under about 1 A.
- Sound clip: `sounds/firmware/launch.wav`, 22050 Hz, mono, 16-bit, 27.0 s. The flame cue for liftoff is at **5.0 s**.
- Behavior: a press starts a launch. Holding for 2 s gives the nightlight (dim amber, silent, off after 30 min; a press ends it). Presses during a launch are ignored. Switch positions: Off / Quiet / Loud.
- No sharp steel edge anywhere a child can reach. It must not be possible to lift the shelf off the wall.
- Paint, not powder coat: self-etching primer, then 2K urethane aerosol, wearing a respirator.
- Measure, don't model. Every dimension marked *measured* comes from calipers on the real object, recorded in `docs/measurements.md` with the date.
- US spelling. Commit at every task, and say in the message why the obvious alternative was rejected.

## Corrections to the spec found while planning (applied in Task 0)

1. **The height table adds up to 1015 mm (40"), not 36".** The zones are 150 + 170 + 3×115 + 100 + 250.
2. **The 170 mm deck bay is too short.** The box is 120 mm, plus a seat of about 15 mm, plus a Tonie of about 80 mm on top, plus about 20 mm of hand room: about **235 mm**. That pushes the total toward 41". Task 1 settles height against capacity once Tonies are measured, and Scott makes that call.
3. **No hems.** The BB-4816M caps narrow lips at 20 ga, and the SWAG press brake stops at 110°. The shelf front lip becomes a 15 mm 90° up-flange with its edge ground, covered by the same rubber U-channel as the perimeter.
4. **The deck housing hangs under the steel deck shelf.** The 60 mm button needs a front face of about 75 mm. Putting that under the shelf keeps the Toniebox on steel and saves about 75 mm of height. The box sits on a thin printed seat (charger pocket or barrel pin) screwed to the top of the shelf.
5. Spec text still says "USB-C". Power is the 9 V barrel. The behavior timings are replaced by the clip's real timeline (countdown 0–5 s, full flame 5–23 s, taper 23–27 s).
6. The CrossFire PRO cuts 48.25" × 33.3", so the full-height plate cuts in one piece (checked in the shop-equipment reference).

---

### Task 0: Fold planning corrections into the spec

**Files:**
- Modify: `docs/specs/2026-12-09-tonie-rocket-design.md`

- [ ] **Step 1:** Make these edits to the spec:
  - Hard requirement 1: replace "Plug in USB-C and it works" with "Plug in the one 9 V wall wart and it works".
  - Form section, after the table: "Zones sum to ~1015 mm before the bay correction; the final stack is set in plan Task 1 from measured Tonies."
  - Launch deck: "Hangs under the steel deck shelf; a printed seat on top of the shelf holds the charger base or barrel pin." Replace "USB-C jack at the back" with "9 V barrel lead in at the back".
  - Steel/Shelves: replace "hemmed upturned front lip" with "15 mm 90° up-flange, edge ground and covered with the U-channel guard (no hem: BB-4816M narrow-lip cap is 20 ga, SWAG max 110°)".
  - Behavior/Press: replace it with "Countdown 0–5 s (button blinks, small flicker, 'Three, two, one, zero, and lift off!'), full flame + roar 5–23 s, taper 23–27 s, off. Timeline = `sounds/firmware/launch.wav`."
  - Open items: strike "Sound clips: source or record" (done; see `sounds/README.md`).
- [ ] **Step 2:** Commit with the message "Spec: fold in planning corrections (height sum, bay, no hem, under-deck housing)".

---

### Task 1: [SCOTT] Measure at my grandson's and decide the stack (GATE for Tasks 6–11 and all buying)

**Files:**
- Create: `docs/measurements.md`

- [ ] **Step 1:** Create `docs/measurements.md` with this table. Fill in every blank from Scott's report, in mm, with the date.

```markdown
# Measurements (calipers on the real thing)

| What | Value | Date | Notes |
|---|---|---|---|
| Toniebox (v1) W × D × H | | | spec assumed 120 cube |
| Charger base W × D × H | | | |
| Charger base pin: OD / ID / height above seat | | | |
| Base continuity: cord barrel center ↔ pin center | | | Ω; anything but ~0 = keep the base |
| Base continuity: cord barrel sleeve ↔ pin sleeve | | | Ω |
| Adapter label: V / A / polarity | | | photo in docs/reference/ |
| Tonie figure: tallest H | | | |
| Tonie figure: base diameter | | | |
| Tonie count today | | | |
| Wall: stud center from room corner / outlet | | | |
```

- [ ] **Step 2:** Scott measures and photographs the adapter label. Save the photo as `docs/reference/adapter-label.jpg`.
- [ ] **Step 3:** Compute the stack and show Scott the options:

```
Bay       = BoxH + SeatH(15 if pin, base H if base kept) + TonieH + 20
Pitch     = TonieH + 15
PerRow    = floor((BodyW 254 - 20) / (TonieBase + 5))
Plate     = Housing 80 + Bay + 3*Pitch + Hang(TonieH + 15) + Nose 200..250
Overall   = Plate + Flame 150
Capacity  = 3*PerRow + PerRow (hanging)
```

  Show three rows: 3 shelves, 2 shelves, and 3 shelves with the nose shortened to 200. Scott picks one. Record the choice and the overall height in `docs/measurements.md`.
- [ ] **Step 4:** Gate: the adapter label reads 9 V, center-positive, at 1 A or more. If it says anything else, stop and re-plan the power section with Scott before ordering.
- [ ] **Step 5:** Commit with the message "Measurements from my grandson's + chosen stack".

---

### Task 2: Firmware scaffold + behavior library (host-tested)

**Files:**
- Create: `platformio.ini`
- Create: `firmware/lib/rocket/rocket_logic.h`
- Create: `firmware/lib/rocket/rocket_logic.cpp`
- Test: `firmware/test/test_logic/test_logic.cpp`

**Interfaces:**
- Produces: namespace `rocket`, which provides:
  - `enum class Mode {Idle, Launch, Nightlight}` and `enum class Sound {Off, Quiet, Loud}`
  - `struct Output {Mode mode; uint8_t flame; bool flicker; uint8_t buttonLed; bool startAudio;}`
  - `class Controller { Output tick(bool pressedRaw, uint32_t now); }`
  - `uint8_t flameLevel(uint32_t t)`
  - `uint8_t breathe(uint32_t now)`
  - `Sound soundFromPins(bool quietLow, bool loudLow)`
  - `uint16_t gainQ8(Sound)`
  - `int16_t applyGain(int16_t, uint16_t)`
  - constants `kLiftoffMs`, `kLaunchEndMs`, `kNightlightLevel`

- [ ] **Step 1: Write `platformio.ini`**

```ini
; Tonie rocket controller. `pio run` builds firmware; `pio test -e native` runs host tests.
[platformio]
default_envs = xiao
src_dir = firmware/src
lib_dir = firmware/lib
test_dir = firmware/test

; Seeed XIAO ESP32-S3 (same module as the orbs). Arduino core pinned to 2.0.x by
; espressif32 6.x: main.cpp uses the 2.x LEDC + legacy I2S APIs that 3.x changed.
[env:xiao]
platform = espressif32@^6.9.0
board = seeed_xiao_esp32s3
framework = arduino
board_upload.flash_size = 8MB
board_build.partitions = default_8MB.csv
board_build.embed_files = sounds/firmware/launch.wav
lib_deps = adafruit/Adafruit NeoPixel@^1.12.3
monitor_speed = 115200

[env:native]
platform = native
test_framework = unity
build_flags = -std=c++17 -Wall -Wextra
```

- [ ] **Step 2: Write the failing tests** in `firmware/test/test_logic/test_logic.cpp`

```cpp
#include <unity.h>
#include "rocket_logic.h"

using namespace rocket;

// Drives the controller in 5 ms ticks, like loop() does.
struct Sim {
  Controller c;
  uint32_t now;
  int starts = 0;
  Output last;
  explicit Sim(uint32_t start = 1000) : now(start) {}
  void run(bool raw, uint32_t ms) {
    for (uint32_t i = 0; i < ms; i += 5) {
      last = c.tick(raw, now);
      if (last.startAudio) starts++;
      now += 5;
    }
  }
  void tap() { run(false, 100); run(true, 200); run(false, 100); }
};

void setUp() {}
void tearDown() {}

void test_short_press_starts_launch() {
  Sim s; s.tap();
  TEST_ASSERT_EQUAL(Mode::Launch, s.last.mode);
  TEST_ASSERT_EQUAL(1, s.starts);
}

void test_hold_2s_enters_nightlight_without_launch() {
  Sim s; s.run(false, 100); s.run(true, 2100);
  TEST_ASSERT_EQUAL(Mode::Nightlight, s.last.mode);
  s.run(false, 100);
  TEST_ASSERT_EQUAL(Mode::Nightlight, s.last.mode);
  TEST_ASSERT_EQUAL(0, s.starts);
  TEST_ASSERT_EQUAL(kNightlightLevel, s.last.flame);
}

void test_press_during_launch_ignored() {
  Sim s; s.tap();
  s.run(true, 200); s.run(false, 100);
  TEST_ASSERT_EQUAL(1, s.starts);
}

void test_press_held_across_launch_end_does_nothing() {
  Sim s; s.tap();
  s.run(true, 28000);            // pressed during launch, still held after it ends
  s.run(false, 100);
  TEST_ASSERT_EQUAL(Mode::Idle, s.last.mode);
  TEST_ASSERT_EQUAL(1, s.starts);
}

void test_launch_ends_after_clip() {
  Sim s; s.tap();
  s.run(false, 26500);
  TEST_ASSERT_EQUAL(Mode::Launch, s.last.mode);
  s.run(false, 1000);
  TEST_ASSERT_EQUAL(Mode::Idle, s.last.mode);
}

void test_nightlight_times_out_at_30_min() {
  Sim s; s.run(false, 100); s.run(true, 2100); s.run(false, 100);
  s.run(false, 29UL * 60UL * 1000UL);
  TEST_ASSERT_EQUAL(Mode::Nightlight, s.last.mode);
  s.run(false, 61UL * 1000UL);
  TEST_ASSERT_EQUAL(Mode::Idle, s.last.mode);
}

void test_press_ends_nightlight() {
  Sim s; s.run(false, 100); s.run(true, 2100); s.run(false, 100);
  s.tap();
  TEST_ASSERT_EQUAL(Mode::Idle, s.last.mode);
  TEST_ASSERT_EQUAL(0, s.starts);
}

void test_bounce_shorter_than_debounce_ignored() {
  Sim s; s.run(false, 100); s.run(true, 10); s.run(false, 100);
  TEST_ASSERT_EQUAL(Mode::Idle, s.last.mode);
  TEST_ASSERT_EQUAL(0, s.starts);
}

void test_launch_survives_millis_wrap() {
  Sim s(0xFFFFFFFFu - 1000u); s.tap();
  s.run(false, 5000);
  TEST_ASSERT_EQUAL(Mode::Launch, s.last.mode);
  s.run(false, 23000);
  TEST_ASSERT_EQUAL(Mode::Idle, s.last.mode);
}

void test_flame_timeline() {
  TEST_ASSERT_EQUAL_UINT8(40, flameLevel(0));
  TEST_ASSERT_EQUAL_UINT8(40, flameLevel(4999));
  TEST_ASSERT_EQUAL_UINT8(147, flameLevel(5250));   // halfway up the 500 ms ramp
  TEST_ASSERT_EQUAL_UINT8(255, flameLevel(5500));
  TEST_ASSERT_EQUAL_UINT8(255, flameLevel(22999));
  TEST_ASSERT_EQUAL_UINT8(128, flameLevel(25000));  // halfway down the taper
  TEST_ASSERT_EQUAL_UINT8(0, flameLevel(27000));
}

void test_button_led_blinks_in_countdown_then_solid() {
  Sim s; s.tap();                          // launch begins mid-tap
  s.run(false, 1000);
  bool sawOff = false, sawOn = false;
  for (int i = 0; i < 100; i++) { s.run(false, 5); sawOff |= s.last.buttonLed == 0; sawOn |= s.last.buttonLed == 255; }
  TEST_ASSERT_TRUE(sawOff && sawOn);
  s.run(false, 5000);                      // past liftoff
  TEST_ASSERT_EQUAL_UINT8(255, s.last.buttonLed);
}

void test_breathe() {
  TEST_ASSERT_EQUAL_UINT8(10, breathe(0));
  TEST_ASSERT_EQUAL_UINT8(65, breathe(1000));
  TEST_ASSERT_EQUAL_UINT8(120, breathe(2000));
  TEST_ASSERT_EQUAL_UINT8(10, breathe(4000));
}

void test_sound_switch_and_gain() {
  TEST_ASSERT_EQUAL(Sound::Off, soundFromPins(false, false));
  TEST_ASSERT_EQUAL(Sound::Quiet, soundFromPins(true, false));
  TEST_ASSERT_EQUAL(Sound::Loud, soundFromPins(false, true));
  TEST_ASSERT_EQUAL_UINT16(0, gainQ8(Sound::Off));
  TEST_ASSERT_EQUAL_UINT16(64, gainQ8(Sound::Quiet));
  TEST_ASSERT_EQUAL_UINT16(256, gainQ8(Sound::Loud));
  TEST_ASSERT_EQUAL_INT16(250, applyGain(1000, 64));
  TEST_ASSERT_EQUAL_INT16(-32768, applyGain(-32768, 256));
  TEST_ASSERT_EQUAL_INT16(0, applyGain(12345, 0));
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_short_press_starts_launch);
  RUN_TEST(test_hold_2s_enters_nightlight_without_launch);
  RUN_TEST(test_press_during_launch_ignored);
  RUN_TEST(test_press_held_across_launch_end_does_nothing);
  RUN_TEST(test_launch_ends_after_clip);
  RUN_TEST(test_nightlight_times_out_at_30_min);
  RUN_TEST(test_press_ends_nightlight);
  RUN_TEST(test_bounce_shorter_than_debounce_ignored);
  RUN_TEST(test_launch_survives_millis_wrap);
  RUN_TEST(test_flame_timeline);
  RUN_TEST(test_button_led_blinks_in_countdown_then_solid);
  RUN_TEST(test_breathe);
  RUN_TEST(test_sound_switch_and_gain);
  return UNITY_END();
}
```

- [ ] **Step 3: Run it and check that it fails**

Run: `~/.platformio/penv/bin/pio test -e native -f test_logic`
Expected: a compile FAIL with `rocket_logic.h: No such file or directory`.

- [ ] **Step 4: Write `firmware/lib/rocket/rocket_logic.h`**

```cpp
#pragma once
#include <stddef.h>
#include <stdint.h>

namespace rocket {

enum class Mode : uint8_t { Idle, Launch, Nightlight };
enum class Sound : uint8_t { Off, Quiet, Loud };

// Timeline of sounds/firmware/launch.wav (sounds/README.md), ms after launch start.
constexpr uint32_t kLiftoffMs = 5000;      // "lift off" spoken at ~4.7-5.6 s
constexpr uint32_t kRampMs = 500;          // flame climbs to full over this
constexpr uint32_t kTaperStartMs = 23000;  // roar's 4 s fade-out starts
constexpr uint32_t kLaunchEndMs = 27000;   // clip is 27.0 s
constexpr uint8_t kCountdownFlame = 40;    // small flicker before liftoff
constexpr uint8_t kNightlightLevel = 30;   // dim amber

constexpr uint32_t kDebounceMs = 30;
constexpr uint32_t kHoldMs = 2000;
constexpr uint32_t kNightlightMs = 30UL * 60UL * 1000UL;

struct Output {
  Mode mode = Mode::Idle;
  uint8_t flame = 0;        // 0-255, before the firmware brightness cap
  bool flicker = false;     // render the flame with random flicker
  uint8_t buttonLed = 0;    // 0-255
  bool startAudio = false;  // one-shot: start launch.wav this tick
};

uint8_t flameLevel(uint32_t t);
uint8_t breathe(uint32_t now);
Sound soundFromPins(bool quietLow, bool loudLow);
uint16_t gainQ8(Sound s);
int16_t applyGain(int16_t sample, uint16_t gainQ8);

class Controller {
 public:
  // pressedRaw: true while the button is physically down. now: millis().
  Output tick(bool pressedRaw, uint32_t now);

 private:
  bool debounce(bool raw, uint32_t now);
  Mode mode_ = Mode::Idle;
  uint32_t modeStart_ = 0;
  bool stable_ = false;
  bool lastRaw_ = false;
  uint32_t rawChangedAt_ = 0;
  bool pressArmed_ = false;  // press began outside a launch and is not yet used
  uint32_t pressStart_ = 0;
};

}  // namespace rocket
```

- [ ] **Step 5: Write `firmware/lib/rocket/rocket_logic.cpp`**

```cpp
#include "rocket_logic.h"

namespace rocket {

uint8_t flameLevel(uint32_t t) {
  if (t < kLiftoffMs) return kCountdownFlame;
  if (t < kLiftoffMs + kRampMs)
    return kCountdownFlame + (uint32_t)(255 - kCountdownFlame) * (t - kLiftoffMs) / kRampMs;
  if (t < kTaperStartMs) return 255;
  if (t < kLaunchEndMs)
    return 255 - (uint32_t)255 * (t - kTaperStartMs) / (kLaunchEndMs - kTaperStartMs);
  return 0;
}

uint8_t breathe(uint32_t now) {
  const uint32_t period = 4000, half = period / 2, lo = 10, hi = 120;
  uint32_t p = now % period;
  uint32_t up = p < half ? p : period - p;
  return lo + (hi - lo) * up / half;
}

Sound soundFromPins(bool quietLow, bool loudLow) {
  if (loudLow) return Sound::Loud;
  if (quietLow) return Sound::Quiet;
  return Sound::Off;
}

uint16_t gainQ8(Sound s) {
  switch (s) {
    case Sound::Loud: return 256;
    case Sound::Quiet: return 64;
    default: return 0;
  }
}

int16_t applyGain(int16_t sample, uint16_t g) {
  return (int16_t)(((int32_t)sample * g) / 256);
}

bool Controller::debounce(bool raw, uint32_t now) {
  if (raw != lastRaw_) {
    lastRaw_ = raw;
    rawChangedAt_ = now;
  } else if (raw != stable_ && now - rawChangedAt_ >= kDebounceMs) {
    stable_ = raw;
  }
  return stable_;
}

Output Controller::tick(bool pressedRaw, uint32_t now) {
  bool wasDown = stable_;
  bool down = debounce(pressedRaw, now);
  Output o;

  if (down && !wasDown) {
    pressArmed_ = (mode_ != Mode::Launch);
    pressStart_ = now;
  }
  if (down && pressArmed_ && mode_ == Mode::Idle && now - pressStart_ >= kHoldMs) {
    mode_ = Mode::Nightlight;  // fires while still held, so the release does nothing
    modeStart_ = now;
    pressArmed_ = false;
  }
  if (!down && wasDown && pressArmed_) {
    pressArmed_ = false;
    if (mode_ == Mode::Idle) {
      mode_ = Mode::Launch;
      modeStart_ = now;
      o.startAudio = true;
    } else if (mode_ == Mode::Nightlight) {
      mode_ = Mode::Idle;
      modeStart_ = now;
    }
  }

  uint32_t t = now - modeStart_;
  if ((mode_ == Mode::Launch && t >= kLaunchEndMs) ||
      (mode_ == Mode::Nightlight && t >= kNightlightMs)) {
    mode_ = Mode::Idle;
    modeStart_ = now;
    t = 0;
  }

  o.mode = mode_;
  switch (mode_) {
    case Mode::Idle:
      o.buttonLed = breathe(now);
      break;
    case Mode::Launch:
      o.flame = flameLevel(t);
      o.flicker = true;
      o.buttonLed = (t < kLiftoffMs && (t / 250) % 2) ? 0 : 255;
      break;
    case Mode::Nightlight:
      o.flame = kNightlightLevel;
      break;
  }
  return o;
}

}  // namespace rocket
```

- [ ] **Step 6: Run the tests and check they pass**

Run: `~/.platformio/penv/bin/pio test -e native -f test_logic`
Expected: `13 Tests 0 Failures 0 Ignored`, PASSED.

- [ ] **Step 7: Commit** with `git add platformio.ini firmware && git commit` and the message "Firmware: behavior library + host tests (launch on release, so a 2 s hold can mean nightlight without a stray launch)".

---

### Task 3: WAV parser (host-tested against the real clip)

**Files:**
- Create: `firmware/lib/rocket/wav.h`
- Create: `firmware/lib/rocket/wav.cpp`
- Test: `firmware/test/test_wav/test_wav.cpp`

**Interfaces:**
- Produces: `struct rocket::WavInfo {uint32_t sampleRate; uint16_t channels; uint16_t bits; const uint8_t* data; uint32_t dataLen;}` and `bool rocket::parseWav(const uint8_t* buf, size_t len, WavInfo& out)`.

The header is not assumed to be 44 bytes: ffmpeg writes a LIST chunk ahead of `data`.

- [ ] **Step 1: Write the failing tests** in `firmware/test/test_wav/test_wav.cpp`

```cpp
#include <unity.h>
#include <stdio.h>
#include <vector>
#include "wav.h"

using namespace rocket;

static std::vector<uint8_t> makeWav(bool withList, uint32_t samples) {
  std::vector<uint8_t> v;
  auto tag = [&](const char* s) { v.insert(v.end(), s, s + 4); };
  auto u32 = [&](uint32_t x) { for (int i = 0; i < 4; i++) v.push_back(x >> (8 * i)); };
  auto u16 = [&](uint16_t x) { v.push_back(x); v.push_back(x >> 8); };
  tag("RIFF"); u32(0); tag("WAVE");
  tag("fmt "); u32(16); u16(1); u16(1); u32(22050); u32(44100); u16(2); u16(16);
  if (withList) { tag("LIST"); u32(5); tag("INFO"); v.push_back('x'); v.push_back(0); }  // odd size + pad byte
  tag("data"); u32(samples * 2);
  for (uint32_t i = 0; i < samples; i++) u16((uint16_t)i);
  return v;
}

void setUp() {}
void tearDown() {}

void test_plain_header() {
  auto w = makeWav(false, 100); WavInfo i{};
  TEST_ASSERT_TRUE(parseWav(w.data(), w.size(), i));
  TEST_ASSERT_EQUAL_UINT32(22050, i.sampleRate);
  TEST_ASSERT_EQUAL_UINT16(1, i.channels);
  TEST_ASSERT_EQUAL_UINT16(16, i.bits);
  TEST_ASSERT_EQUAL_UINT32(200, i.dataLen);
  TEST_ASSERT_EQUAL_PTR(w.data() + 44, i.data);
}

void test_skips_odd_sized_list_chunk() {
  auto w = makeWav(true, 100); WavInfo i{};
  TEST_ASSERT_TRUE(parseWav(w.data(), w.size(), i));
  TEST_ASSERT_EQUAL_PTR(w.data() + 44 + 14, i.data);  // 8 header + 5 + 1 pad
  TEST_ASSERT_EQUAL_UINT8(1, i.data[2]);              // second sample, low byte
}

void test_truncated_data_is_clamped() {
  auto w = makeWav(false, 100); w.resize(w.size() - 50); WavInfo i{};
  TEST_ASSERT_TRUE(parseWav(w.data(), w.size(), i));
  TEST_ASSERT_EQUAL_UINT32(150, i.dataLen);
}

void test_rejects_non_riff() {
  auto w = makeWav(false, 10); w[0] = 'X'; WavInfo i{};
  TEST_ASSERT_FALSE(parseWav(w.data(), w.size(), i));
}

void test_rejects_non_pcm() {
  auto w = makeWav(false, 10); w[20] = 3; WavInfo i{};  // format 3 = float
  TEST_ASSERT_FALSE(parseWav(w.data(), w.size(), i));
}

void test_real_launch_clip() {
  FILE* f = fopen("sounds/firmware/launch.wav", "rb");  // pio test runs from the project root
  TEST_ASSERT_NOT_NULL_MESSAGE(f, "run pio test from ~/code/tonie-rocket");
  std::vector<uint8_t> buf(2 * 1024 * 1024);
  size_t n = fread(buf.data(), 1, buf.size(), f); fclose(f);
  WavInfo i{};
  TEST_ASSERT_TRUE(parseWav(buf.data(), n, i));
  TEST_ASSERT_EQUAL_UINT32(22050, i.sampleRate);
  TEST_ASSERT_EQUAL_UINT16(1, i.channels);
  TEST_ASSERT_EQUAL_UINT16(16, i.bits);
  float seconds = i.dataLen / 2.0f / 22050.0f;
  TEST_ASSERT_FLOAT_WITHIN(0.1f, 27.0f, seconds);  // must match kLaunchEndMs
}

int main() {
  UNITY_BEGIN();
  RUN_TEST(test_plain_header);
  RUN_TEST(test_skips_odd_sized_list_chunk);
  RUN_TEST(test_truncated_data_is_clamped);
  RUN_TEST(test_rejects_non_riff);
  RUN_TEST(test_rejects_non_pcm);
  RUN_TEST(test_real_launch_clip);
  return UNITY_END();
}
```

- [ ] **Step 2: Run it and check that it fails**

Run: `~/.platformio/penv/bin/pio test -e native -f test_wav`
Expected: a compile FAIL with `wav.h: No such file or directory`.

- [ ] **Step 3: Write `firmware/lib/rocket/wav.h`**

```cpp
#pragma once
#include <stddef.h>
#include <stdint.h>

namespace rocket {

struct WavInfo {
  uint32_t sampleRate;
  uint16_t channels;
  uint16_t bits;
  const uint8_t* data;  // first sample; may be unaligned, read with memcpy
  uint32_t dataLen;     // bytes, clamped to what the buffer actually holds
};

// PCM RIFF/WAVE only. Walks chunks, so LIST/INFO before "data" is fine.
bool parseWav(const uint8_t* buf, size_t len, WavInfo& out);

}  // namespace rocket
```

- [ ] **Step 4: Write `firmware/lib/rocket/wav.cpp`**

```cpp
#include "wav.h"
#include <string.h>

namespace rocket {

static uint32_t le32(const uint8_t* p) {
  return p[0] | p[1] << 8 | p[2] << 16 | (uint32_t)p[3] << 24;
}
static uint16_t le16(const uint8_t* p) { return p[0] | p[1] << 8; }

bool parseWav(const uint8_t* buf, size_t len, WavInfo& out) {
  if (len < 12 || memcmp(buf, "RIFF", 4) != 0 || memcmp(buf + 8, "WAVE", 4) != 0) return false;
  bool haveFmt = false;
  size_t pos = 12;
  while (pos + 8 <= len) {
    const uint8_t* id = buf + pos;
    uint32_t size = le32(buf + pos + 4);
    const uint8_t* body = buf + pos + 8;
    size_t avail = len - pos - 8;
    if (memcmp(id, "fmt ", 4) == 0) {
      if (size < 16 || avail < 16) return false;
      if (le16(body) != 1) return false;  // PCM only
      out.channels = le16(body + 2);
      out.sampleRate = le32(body + 4);
      out.bits = le16(body + 14);
      haveFmt = true;
    } else if (memcmp(id, "data", 4) == 0) {
      if (!haveFmt) return false;
      out.data = body;
      out.dataLen = size < avail ? size : (uint32_t)avail;
      return true;
    }
    pos += 8 + (size_t)size + (size & 1);
  }
  return false;
}

}  // namespace rocket
```

- [ ] **Step 5: Run the tests and check they pass**

Run: `~/.platformio/penv/bin/pio test -e native`
Expected: both suites pass, `19 Tests 0 Failures`.

- [ ] **Step 6: Commit** with the message "Firmware: WAV chunk walker, tested on the real clip (ffmpeg's LIST chunk breaks a fixed 44-byte skip)".

---

### Task 4: Hardware glue + wiring doc (firmware builds; bench test needs parts)

**Files:**
- Create: `firmware/src/main.cpp`
- Create: `docs/wiring.md`

**Interfaces:**
- Consumes: everything in `rocket_logic.h` and `wav.h` from Tasks 2–3.

- [ ] **Step 1: Write `docs/wiring.md`**

```markdown
# Wiring

## Power (one 9 V wall wart, center +)
9 V barrel in (panel jack at deck back)
├── Leg 1: straight to the Toniebox (barrel pin in the seat, or jumper to the kept charger base). No fuse or buck in this leg.
└── Leg 2: 1.1 A hold polyfuse → 9→5 V 3 A buck → 5 V rail
    ├── XIAO 5V pin (and GND)
    ├── WS2812B 5V/GND (1000 µF across, at the strip)
    ├── MAX98357 VIN/GND
    └── arcade button LED + (5 V LED version)

## XIAO ESP32-S3 pins
| Pin | To | Notes |
|---|---|---|
| D0 | arcade switch NO | other side GND; internal pull-up |
| D1 | AO3400 gate (100 Ω), 100 kΩ gate→GND | drain → button LED −, LED + → 5 V |
| D2 | WS2812B DIN via 330 Ω | if LED 1 flickers on the bench, add a 74AHCT1G125 (measure first) |
| D3 | SP3T "Quiet" throw | common → GND; internal pull-up |
| D4 | SP3T "Loud" throw | Off throw unconnected |
| D8 | MAX98357 BCLK | |
| D9 | MAX98357 LRC | |
| D10 | MAX98357 DIN | GAIN pin left floating (9 dB); SD pin to VIN via the board's own resistor (L+R mix) |
| D5 | spare | wire to amp SD if there is hiss at idle |
```

- [ ] **Step 2: Write `firmware/src/main.cpp`**

```cpp
// Tonie rocket controller (spec: docs/specs/2026-12-09-tonie-rocket-design.md).
// Runs offline at my grandson's: WiFi.h is never included, so the radio stays off.
// All behavior lives in firmware/lib/rocket (host-tested); this file is pins only.
#include <Arduino.h>
#include <Adafruit_NeoPixel.h>
#include <driver/i2s.h>
#include <string.h>
#include "rocket_logic.h"
#include "wav.h"

using namespace rocket;

constexpr int PIN_BUTTON = D0;
constexpr int PIN_BUTTON_LED = D1;
constexpr int PIN_FLAME = D2;
constexpr int PIN_SND_QUIET = D3;
constexpr int PIN_SND_LOUD = D4;
constexpr int PIN_I2S_BCLK = D8;
constexpr int PIN_I2S_LRC = D9;
constexpr int PIN_I2S_DIN = D10;

constexpr int FLAME_LEDS = 20;
constexpr uint8_t FLAME_MAX_BRIGHTNESS = 120;  // 20 LEDs stay well under 1 A
constexpr int LEDC_CH = 0;

extern const uint8_t launch_wav_start[] asm("_binary_sounds_firmware_launch_wav_start");
extern const uint8_t launch_wav_end[] asm("_binary_sounds_firmware_launch_wav_end");

Adafruit_NeoPixel flame(FLAME_LEDS, PIN_FLAME, NEO_GRB + NEO_KHZ800);
Controller controller;
WavInfo wav;
TaskHandle_t audioTask = nullptr;
volatile bool audioPlaying = false;
volatile uint16_t audioGain = 0;

static void audioLoop(void*) {
  static int16_t frames[256 * 2];
  for (;;) {
    ulTaskNotifyTake(pdTRUE, portMAX_DELAY);  // wait for a launch
    audioPlaying = true;
    uint32_t n = wav.dataLen / 2;
    for (uint32_t i = 0; i < n; i += 256) {
      uint32_t k = n - i < 256 ? n - i : 256;
      for (uint32_t j = 0; j < k; j++) {
        int16_t s;
        memcpy(&s, wav.data + 2 * (i + j), 2);  // embedded data may be unaligned
        int16_t v = applyGain(s, audioGain);    // switch is read live, mid-launch too
        frames[2 * j] = v;
        frames[2 * j + 1] = v;                  // same sample both channels
      }
      size_t written;
      i2s_write(I2S_NUM_0, frames, k * 4, &written, portMAX_DELAY);
    }
    i2s_zero_dma_buffer(I2S_NUM_0);
    audioPlaying = false;
  }
}

static void setupI2S() {
  i2s_config_t cfg = {};
  cfg.mode = (i2s_mode_t)(I2S_MODE_MASTER | I2S_MODE_TX);
  cfg.sample_rate = wav.sampleRate;
  cfg.bits_per_sample = I2S_BITS_PER_SAMPLE_16BIT;
  cfg.channel_format = I2S_CHANNEL_FMT_RIGHT_LEFT;
  cfg.communication_format = I2S_COMM_FORMAT_STAND_I2S;
  cfg.dma_buf_count = 8;
  cfg.dma_buf_len = 256;
  cfg.tx_desc_auto_clear = true;
  i2s_driver_install(I2S_NUM_0, &cfg, 0, nullptr);
  i2s_pin_config_t pins = {};
  pins.mck_io_num = I2S_PIN_NO_CHANGE;
  pins.bck_io_num = PIN_I2S_BCLK;
  pins.ws_io_num = PIN_I2S_LRC;
  pins.data_out_num = PIN_I2S_DIN;
  pins.data_in_num = I2S_PIN_NO_CHANGE;
  i2s_set_pin(I2S_NUM_0, &pins);
}

static void renderFlame(const Output& o) {
  for (int i = 0; i < FLAME_LEDS; i++) {
    // LED 0 is at the deck (root): yellow; the tip runs to orange-red.
    uint8_t r = 255;
    uint8_t g = o.mode == Mode::Nightlight ? 90 : 200 - (170 * i) / (FLAME_LEDS - 1);
    uint32_t level = o.flame;
    if (o.flicker && level) level = level * (180 + random(76)) / 255;
    flame.setPixelColor(i, r * level / 255, g * level / 255, 0);
  }
  flame.show();
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  pinMode(PIN_SND_QUIET, INPUT_PULLUP);
  pinMode(PIN_SND_LOUD, INPUT_PULLUP);
  ledcSetup(LEDC_CH, 5000, 8);
  ledcAttachPin(PIN_BUTTON_LED, LEDC_CH);
  flame.begin();
  flame.setBrightness(FLAME_MAX_BRIGHTNESS);
  flame.show();
  if (!parseWav(launch_wav_start, launch_wav_end - launch_wav_start, wav)) {
    Serial.println("launch.wav did not parse");
    for (;;) { ledcWrite(LEDC_CH, (millis() / 100) % 2 ? 255 : 0); delay(10); }  // fast blink = fault
  }
  Serial.printf("launch.wav %u Hz %u ch %u bit, %u bytes\n", wav.sampleRate, wav.channels, wav.bits, wav.dataLen);
  setupI2S();
  xTaskCreatePinnedToCore(audioLoop, "audio", 4096, nullptr, 5, &audioTask, 0);
}

void loop() {
  static Mode lastMode = Mode::Idle;
  audioGain = gainQ8(soundFromPins(!digitalRead(PIN_SND_QUIET), !digitalRead(PIN_SND_LOUD)));
  Output o = controller.tick(!digitalRead(PIN_BUTTON), millis());
  if (o.startAudio && !audioPlaying) xTaskNotifyGive(audioTask);
  if (o.mode != lastMode) { Serial.printf("mode %d at %lu ms\n", (int)o.mode, millis()); lastMode = o.mode; }
  ledcWrite(LEDC_CH, o.buttonLed);
  renderFlame(o);
  delay(5);
}
```

- [ ] **Step 3: Build for the XIAO**

Run: `~/.platformio/penv/bin/pio run -e xiao`
Expected: SUCCESS. Flash use reported under the 3.3 MB app slot (about 1.2 MB of that is the clip). Paste the RAM and Flash lines into the commit message.

- [ ] **Step 4: Run the host tests again** (`pio test -e native`). Expected: 19 pass.
- [ ] **Step 5: Commit** with the message "Firmware: pin glue + wiring (clip embedded in the app image rather than LittleFS: one upload, nothing to forget)".

---

### Task 5: [SCOTT] Buy parts (needs Scott's yes on the list and total; only after the Task 1 gate)

**Files:**
- Modify: InvenTree part #1555 note (shopping list), through a new `shop-inventory/scripts/tonie_rocket_buylist.py`

- [ ] **Step 1:** Present this list with live prices. Any price not checked live gets +40% and is marked as an estimate.
  - 9 V 3 A barrel supply, 5.5×2.5, center +, UL listed
  - 9→5 V 3 A buck module
  - 1.1 A hold polyfuse
  - panel barrel jack, plus a barrel plug or pigtail for leg 1
  - WS2812B strip, 60 LED/m, at least 0.5 m (#328 has 0 in stock)
  - 60 mm arcade button with a **5 V** LED
  - SP3T mini slide switch
  - AO3400 MOSFET, 330 Ω, 100 Ω, 100 kΩ, 1000 µF 10 V
  - MAX98357 board + 40 mm speaker **for SLN** (the stock ones are at LRD)
  - 14 ga sheet ≥ 400×1100 mm and 16 ga for the shelves, if SLN stock is short (check InvenTree first)
  - self-etching primer, SprayMax 2K white + red, silver
  - rubber U-channel edge trim for about 1.6–2 mm edges, about 4 m
  - lags and washers, SnapToggles (fallback)
  - translucent and yellow/orange PETG, if low
- [ ] **Step 2:** Run the duplicate check against InvenTree before creating any part, as `shop-inventory/CLAUDE.md` requires.
- [ ] **Step 3:** After Scott says yes, place the orders and receive them through the engine (`receive_po.py`) when they arrive. Commit.

---

### Task 6: [SCOTT] Bench test the electronics (SLN, before any enclosure)

- [ ] **Step 1:** Wire per `docs/wiring.md` on the bench from a 9 V supply. Put a meter in series on the 9 V input.
- [ ] **Step 2:** `pio run -e xiao -t upload`, then `pio device monitor`. Expected on boot: `launch.wav 22050 Hz 1 ch 16 bit, 1191…` bytes.
- [ ] **Step 3:** Check each item and record PASS or FAIL in `docs/bench-test.md`:
  - The idle button LED breathes.
  - A tap gives the countdown voice with the button blinking and a small flicker. At "lift off" the flame jumps to full. The roar fades, and the log reads `mode 0` at about 27 s.
  - Pressing during the launch does nothing.
  - A 2 s hold gives dim amber with no sound. A tap ends it.
  - The switch works: Off is silent, Quiet is clearly quieter than Loud, and moving it mid-launch takes effect.
  - Peak 9 V current during a Loud launch is recorded. It must stay under 1 A at 9 V; otherwise lower `FLAME_MAX_BRIGHTNESS`.
  - Idle hiss: if it's audible at 30 cm, wire D5 to amp SD and gate it. That's a firmware change with a test.
  - LED 1 flicker: if present, add the level shifter.
- [ ] **Step 4:** Commit `docs/bench-test.md`.

---

### Task 7: CAD: silhouette plate + shelves (Fusion, parametric)

**Files:**
- Create: `cad/build_steel.py` (Fusion script, same pattern as `~/code/docs/tube-bin/build/build_bin.py`: user parameters first, then end with `def run(context): pass`)
- Create: `cad/out/plate.dxf`, `cad/out/shelf_*.dxf`
- Fusion doc: `Tonie Rocket`, tagged `sln/tonieRocket`

- [ ] **Step 1:** Set up user parameters, taking every value from `docs/measurements.md` and the stack chosen in Task 1: `BodyW 254`, `FinSpan 355`, `PlateT 1.9`, `ShelfT 1.5`, `HousingH 80`, `Bay`, `Pitch`, `NShelves`, `Hang`, `NoseH`, `ShelfD 75`, `DeckD 140`, `BackFlange 25`, `Lip 15`, `PlugD 4`, `PlugPitch 40`.
- [ ] **Step 2:** Draw the plate:
  - Straight body sides, with an ogive nose profile traced over `docs/reference/grok-render-v2-flat.webp` scaled to `BodyW`.
  - Fins flanking the housing and box zone.
  - A porthole of 80 mm diameter, centered in the nose.
  - A row of `PlugD` holes on each shelf's back-flange centerline at `PlugPitch`, starting 15 mm from each end.
  - ~~Two keyholes~~ dropped 2026-12-10: the rear (top standoff) bracket holds the top instead.
  - One 5 mm hole through the deck shelf back flange on the centerline.
  - All outside corners radius ≥ 6 mm, so the edge trim follows them.
- [ ] **Step 3:** Shelf flat patterns:
  - Tonie shelf width is `BodyW − 20`.
  - Bends: back flange up, front lip up, and 15 mm end returns with corner relief.
  - Use the bend deduction **measured** in Task 8 Step 1, not a K-factor guess.
- [ ] **Step 4:** Check the overlay: render the front view beside the Grok render and show Scott both. Check that the overall height matches Task 1.
- [ ] **Step 5:** Export the DXFs, save the doc, and commit.

---

### Task 8: [SCOTT] Cut, form, weld (SLN)

- [ ] **Step 1: Test bend first.** Bend a 16 ga strip 100 mm wide, with a 25 mm flange, 90° on the SWAG. Measure the flat length that results and record the bend deduction in `docs/measurements.md`. Then go back to Task 7 Step 3.
- [ ] **Step 2:** Plasma-cut the plate and the shelf blanks on the CrossFire PRO. Use the Powermax45 XP cut chart for 14 ga and 16 ga, and check that the desiccant is blue first. Grind the perimeter round and break every edge.
- [ ] **Step 3:** Form the shelves. Dry-fit each one with clamps and check that a Tonie sits square with the measured clearance.
- [ ] **Step 4:** Plug weld from the back through every hole. Check that the plate is flat to the wall within 2 mm over its length, and straighten it if not.
- [ ] **Step 5:** Hang 5 kg from the deck shelf lip for 1 minute. It must show no visible deflection. Record the result.

---

### Task 9: CAD + print: deck housing, seat, flame (H2D)

**Files:**
- Create: `cad/build_prints.py`, `cad/out/*.3mf`

- [ ] **Step 1: Housing.** Hangs under the deck shelf, about `BodyW − 20` wide × `DeckD` deep × `HousingH` tall. The 60 mm button is on the front face. Add the speaker grille, the switch slot on the underside, the barrel jack at the back, the XIAO, amp and buck mounts inside, and the flame screw bosses underneath. Round the front edges (R ≥ 5 mm). Screw it to the steel through 2 or more M4 holes in the deck shelf.
- [ ] **Step 2: Seat** on top of the shelf:
  - If Task 1 found the base **passive**, make an upward barrel plug in a round seat with a lead-in, at the measured pin height.
  - Otherwise, make a charger-base pocket from MakerWorld 1018178. Scott downloads that 3MF; it is personal use only and must not be published.
- [ ] **Step 3: Flame.** About 150 mm long, translucent PETG with an inner diffuser, yellow root to orange tips (two-color on the H2D). It has a slot for a 20-LED strip spine and screws to the housing.
- [ ] **Step 4:** Print a fit coupon first: button hole, jack hole and seat. Scott checks the fit, then print the full parts. Commit the 3MFs and record the settings.

---

### Task 10: [SCOTT] Finish paint

- [ ] **Step 1:** Degrease, scuff and apply self-etching primer.
- [ ] **Step 2:** Spray 2K white overall. Mask, then spray the nose and fins red, and the porthole ring silver. Wear a respirator (2K contains isocyanate).
- [ ] **Step 3:** Cure per the can, then push on the U-channel all the way around the perimeter and along every shelf lip.

---

### Task 11: [SCOTT] Integrate + acceptance test

- [ ] **Step 1:** Assemble the housing, flame and electronics on the steel. Run the whole Task 6 checklist again in the final assembly.
- [ ] **Step 2:** Put the Toniebox on the seat. Check that it charges (its LED shows charging) and that a Tonie plays while the rocket launches.
- [ ] **Step 3:** Run 3 launches back to back on Loud, then feel the buck converter and amp. They must be warm at most, not hot.
- [ ] **Step 4:** Do the toddler pass: run a hand over every reachable edge and find nothing sharp. Yank the button hard and the housing doesn't move.
- [ ] **Step 5:** Record the results in `docs/bench-test.md` and commit. Update `CLAUDE.md` state to "built".

---

### Task 12: [SCOTT] Install at my grandson's

- [ ] **Step 1:** Find the stud. Mark the top bracket's two screws on the stud, 60 mm apart vertically, from a paper print of `cad/out/top-bracket-flat.dxf` (keyhole heads at plate y 580 and 640).
- [ ] **Step 2:** Drive lags into the stud, hang the rocket, and drive the screw through the deck-shelf back into the stud. If the studs don't line up, use SnapToggles.
- [ ] **Step 3:** Run the cord down the wall, then set the switch to Quiet as delivered.
- [ ] **Step 4:** Push up on the rocket from below: it must not lift off. Record the install in `CLAUDE.md`, and move InvenTree part #1555 to deployed per `deploy_po.py` practice.
