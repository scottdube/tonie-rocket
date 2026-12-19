// Behavior of the rocket, with no hardware in it, so it runs in host tests (firmware/test).
// Decisions behind each rule: docs/firmware-kickoff.md and the spec's Behavior section.
#pragma once
#include <stddef.h>
#include <stdint.h>

namespace rocket {

enum class Mode : uint8_t { Idle, Launch, Nightlight };
enum class Sound : uint8_t { Off, Quiet, Loud };

// Timeline of sounds/firmware/launch.wav (sounds/README.md), ms after the launch starts.
constexpr uint32_t kLiftoffMs = 5000;      // "lift off" spoken at ~4.7-5.6 s
constexpr uint32_t kLaunchEndMs = 27000;   // the clip is 27.0 s

constexpr uint32_t kDebounceMs = 30;
constexpr uint32_t kHoldMs = 2000;                          // LAUNCH held this long = nightlight
constexpr uint32_t kNightlightMs = 30UL * 60UL * 1000UL;    // spec: off after 30 min

// ---- LAUNCH button ------------------------------------------------------------------
// A launch fires on the RELEASE of a press shorter than kHoldMs, not on the press edge:
// otherwise every hold would launch before it was known to be a hold (decided 2026-12-19).
struct ButtonOut {
  Mode mode = Mode::Idle;
  uint32_t t = 0;             // ms since this mode began
  bool startLaunch = false;   // one-shot
};

class Controller {
 public:
  bool nightlightEnabled = true;          // from the settings page
  uint32_t nightlightMs = kNightlightMs;  // from the settings page (15, 30 or 60 min)
  ButtonOut tick(bool pressedRaw, uint32_t now);
  // From the settings page: Test launch acts like a tap (the next tick reports startLaunch);
  // Stop ends a launch or a nightlight at once.
  void startLaunch(uint32_t now);
  void stop(uint32_t now);
  Mode mode() const { return mode_; }

 private:
  Mode mode_ = Mode::Idle;
  uint32_t modeStart_ = 0;
  bool stable_ = false, lastRaw_ = false;
  uint32_t rawChangedAt_ = 0;
  bool pressArmed_ = false;   // a press that began outside a launch and is not used yet
  uint32_t pressStart_ = 0;
  bool pendingStart_ = false;
};

// ---- Sound switch: momentary (ON)-OFF-(ON) toggle -----------------------------------
// A short flick steps the level on its RELEASE, so a hold can mean something else without
// stepping the volume first. A hold fires once, while still held.
enum class SwitchEvent : uint8_t { None, StepUp, StepDown, HoldUp, HoldDown };
constexpr uint32_t kFlickMaxMs = 1000;     // released before this = a step
constexpr uint32_t kSwitchHoldMs = 3000;   // held this long = HoldUp / HoldDown

class SoundSwitch {
 public:
  SwitchEvent tick(bool upRaw, bool downRaw, uint32_t now);

 private:
  struct Pin {
    bool stable = false, lastRaw = false, holdFired = false;
    uint32_t changedAt = 0, downAt = 0;
  };
  // Returns +1 on a flick released, 2 when the hold fires, 0 otherwise.
  static int step(Pin& p, bool raw, uint32_t now);
  Pin up_, down_;
};

Sound stepSound(Sound s, int dir);   // Off <-> Quiet <-> Loud, clamped at both ends

// ---- Hotspot (decided 2026-12-19) ---------------------------------------------------------
// On by itself for 10 min after power-up; a 3 s hold of the sound switch UP brings it back for
// another 10 min; never off while a phone is connected (the 10 min count from the last one leaving).
constexpr uint32_t kHotspotMs = 10UL * 60UL * 1000UL;

class HotspotTimer {
 public:
  void begin(uint32_t now) { on_ = true; since_ = now; }
  void request(uint32_t now) { on_ = true; since_ = now; }
  // Returns whether the hotspot should be up now.
  bool tick(uint32_t now, uint8_t clients) {
    if (!on_) return false;
    if (clients > 0) { since_ = now; return true; }
    if (now - since_ >= kHotspotMs) on_ = false;
    return on_;
  }

 private:
  bool on_ = false;
  uint32_t since_ = 0;
};

// ---- Volume --------------------------------------------------------------------------
// Quiet and Loud are percentages of full scale, set by ear (later on the settings page),
// always under the firmware's hard ceiling.
constexpr uint8_t kGainCeilPct = 100;
struct Levels { uint8_t quietPct = 15; uint8_t loudPct = 50; };
uint16_t gainQ8(Sound s, const Levels& lv);           // 256 = full scale
int16_t applyGain(int16_t sample, uint16_t gainQ8);   // saturating

// ---- LED current limit ----------------------------------------------------------------
// Estimated from the 2026-12-13 bench readings (docs/measurements.md): ~1.0 mA per dark LED,
// and 41 mA per channel at value 40 over a run of 19-22 LEDs, i.e. up to 0.054 mA per unit
// per LED. The larger figure is used so the estimate errs high.
constexpr float kMaPerUnit = 0.054f;
constexpr float kMaIdlePerLed = 1.0f;
float estimateMa(const uint8_t* rgb, size_t leds);
// Scale factor (<= 1) that brings a frame of `leds` LEDs whose channel values sum to `sum`
// under budgetMa.
float limitScale(uint32_t sum, size_t leds, float budgetMa);

}  // namespace rocket
