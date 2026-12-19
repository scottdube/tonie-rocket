// The flame and console looks, as pure math (no Arduino), so the host tests can run them.
// PORTED from tools/led-test/src/main.cpp (drawLaunch, BREATHE, roarColor, heatColor) as Scott
// approved it on the whole flame on 2026-12-16 ("pretty darn close to perfect"): change the look
// there first, on the bench, then bring it here. Everything is computed at full scale (0-255)
// and the caller multiplies by the brightness cap, which the bench sketch did inline: every term
// was linear in its `cap / 255`.
#pragma once
#include <stddef.h>
#include <stdint.h>

namespace rocket {

constexpr uint16_t kMaxLeds = 128;
constexpr float kFlameLen = 273.5f;      // led-test FLAME_LEN: keeps the 12-13 shape on the tip LEDs
constexpr uint32_t kSky = 0x22343B;      // pale sky blue idle (Scott 2026-12-13)
constexpr float kBreathS = 5.0f, kBreathFloor = 0.35f;
constexpr uint32_t kNightAmber = 0xFFA030;
constexpr float kNightLevel = 0.25f;     // of the cap
// Centre-of-flame roar tuning, Scott 2026-12-16 (led-test keys y / u).
constexpr float kCentreUp = 0.85f, kCentreWarm = 0.15f, kCentreGain = 0.40f;

class Flame {
 public:
  // ledX / ledY: led_map.h (mm; +x = viewer's left, y = 0 at the plate edge, negative down).
  // spreadBottoms: chain index of the bottom LED of L1 and of R1 (the warm-spread runs).
  void begin(const float* ledX, const float* ledY, uint16_t n, const uint16_t* spreadBottoms,
             uint8_t nSpread, uint32_t seed);
  uint16_t size() const { return n_; }

  // Each fills out[n * 3] with RGB at full scale (0-255).
  void launch(float t, float lt, float* out) const;   // t = clock s, lt = s since launch start
  void breathe(float tb, float* out) const;           // tb = s since the breath began (at its floor)
  void nightlight(float* out) const;

 private:
  float spreadOf(uint16_t i) const;
  void roarColor(uint16_t i, float d, float t, float& r, float& g, float& b, float colorUp,
                 float warm) const;
  uint16_t n_ = 0;
  float d_[kMaxLeds], x_[kMaxLeds], ph0_[kMaxLeds], ph1_[kMaxLeds], spd_[kMaxLeds];
  uint16_t spreadBottom_[4];
  uint8_t nSpread_ = 0;
};

float smooth01(float e0, float e1, float x);
void heatColor(float h, float& r, float& g, float& b);
float breatheLevel(float tb);   // kBreathFloor..1, squared swell

// Per-LED error-diffusion dither (Scott 2026-12-13: undithered, the dim breathing stepped).
class Dither {
 public:
  void begin(uint16_t n, uint32_t seed);
  // in: n * 3 floats already scaled to 0-255 output; out: n * 3 bytes.
  void apply(const float* in, uint8_t* out, uint16_t n);

 private:
  float err_[kMaxLeds * 3];
};

// The LAUNCH console chain: CRT screen (green) and the LAUNCH backlight (white). Levels 0-255.
// Not in unison (Scott 2026-12-16): the backlight stays steady at its settled 10/255 (12-17),
// the CRT breathes on a 6 s cycle (the flame's is 5 s) and blinks through the countdown.
enum class Mode : uint8_t;
struct ConsoleLevels { uint8_t crt; uint8_t backlight; };
constexpr uint8_t kBacklight = 10;
constexpr uint8_t kCrtLo = 20, kCrtHi = 40, kCrtLaunch = 70, kCrtNight = 8;
ConsoleLevels consoleLevels(Mode mode, uint32_t tMode, uint32_t now);

}  // namespace rocket
