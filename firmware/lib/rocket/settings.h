// What the settings page can change, with the limits the rocket enforces whatever the page sends.
// Page design: the "Rocket settings page mockup" canvas (docs/firmware-kickoff.md). Values are
// percentages so the page needs no knowledge of LED caps or audio gain.
#pragma once
#include <stddef.h>
#include <stdint.h>

namespace rocket {

// Bump when the struct changes; append new fields only, and teach loadBlob the old size.
constexpr uint8_t kSettingsVersion = 2;   // 2 (12-19): + nightConsole, appended; a v1 blob migrates

struct Settings {
  uint8_t version = kSettingsVersion;
  uint8_t flame = 70;       // % launch flame; 70 % = cap 90, the look approved on the bench 12-16
  uint8_t glow = 70;        // % sky-blue breathing between launches; 70 % = the same cap 90
  uint8_t sign = 50;        // % CRT + LAUNCH sign; 50 % = the bench levels (sign 10, CRT 20-40)
  uint8_t quiet = 15;       // % of full scale: placeholders until set by ear on the Dayton
  uint8_t loud = 50;
  uint8_t nightOn = 0;      // spec: the nightlight is off unless turned on here
  uint8_t nightColor = 0;   // NightColor
  uint8_t nightLevel = 20;  // %
  uint8_t nightMin = 30;    // 15, 30 or 60
  uint8_t nightConsole = 50;  // % CRT + LAUNCH sign while the nightlight is on (Scott 12-19: its own
                              // control in the Nightlight group); 50 % = CRT 8, sign 10; 0 = dark
};

enum class NightColor : uint8_t { Amber, Sky, Warm };

constexpr uint8_t kCapAt100 = 128;   // LED cap at 100 %; the current limit still applies on top
uint8_t capFromPct(uint8_t pct);                 // 70 -> 90
uint8_t scaleSign(uint8_t level, uint8_t pct);   // level at 50 % is unchanged; clamped at 255
uint32_t nightRgb(uint8_t color);                // 0xRRGGBB at full scale

// Sets one value by its page name, clamped; Loud stays at least 5 above Quiet the way the page's
// sliders push against each other. Returns false for an unknown name.
bool setSetting(Settings& s, const char* key, int value);
void sanitize(Settings& s);   // after loading from flash: anything out of range is pulled back
bool sameSettings(const Settings& a, const Settings& b);
// Loads a saved blob of `len` bytes: this version, or an older one whose fields are a prefix of
// this struct (new fields keep their defaults). Anything else gives defaults. Always sanitized.
Settings loadBlob(const uint8_t* blob, size_t len);

}  // namespace rocket
