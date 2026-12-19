#include "flame.h"
#include <math.h>
#include "rocket_logic.h"

namespace rocket {

static inline float clampf(float v, float lo, float hi) { return v < lo ? lo : v > hi ? hi : v; }
static inline float minf(float a, float b) { return a < b ? a : b; }
static inline float maxf(float a, float b) { return a > b ? a : b; }

float smooth01(float e0, float e1, float x) {
  float u = clampf((x - e0) / (e1 - e0), 0.0f, 1.0f);
  return u * u * (3 - 2 * u);
}

// Heat 0..1.2 -> fire color: black, red, orange, yellow, near white.
void heatColor(float h, float& r, float& g, float& b) {
  h = clampf(h, 0.0f, 1.2f);
  if (h < 0.35f)      { r = 255 * h / 0.35f; g = 0; b = 0; }
  else if (h < 0.75f) { r = 255; g = 150 * (h - 0.35f) / 0.4f; b = 0; }
  else                { r = 255; g = 150 + 90 * minf(1.0f, (h - 0.75f) / 0.45f);
                        b = 90 * maxf(0.0f, (h - 0.9f) / 0.3f); }
}

float breatheLevel(float tb) {
  float w = 0.5f - 0.5f * cosf(2 * (float)M_PI * tb / kBreathS);   // 0..1, smooth
  return kBreathFloor + (1 - kBreathFloor) * w * w;               // lingers dim, swells briefly
}

static uint32_t lcg(uint32_t& s) { s = s * 1664525u + 1013904223u; return s >> 8; }

void Flame::begin(const float* ledX, const float* ledY, uint16_t n, const uint16_t* spreadBottoms,
                  uint8_t nSpread, uint32_t seed) {
  n_ = n > kMaxLeds ? kMaxLeds : n;
  for (uint16_t i = 0; i < n_; i++) {
    d_[i] = -ledY[i] / kFlameLen;   // 0 at the plate edge .. ~1 at the tip
    x_[i] = ledX[i];
    ph0_[i] = (lcg(seed) % 628) / 100.0f;
    ph1_[i] = (lcg(seed) % 628) / 100.0f;
    spd_[i] = 0.7f + (lcg(seed) % 60) / 100.0f;
  }
  nSpread_ = nSpread > 4 ? 4 : nSpread;
  for (uint8_t k = 0; k < nSpread_; k++) spreadBottom_[k] = spreadBottoms[k];
}

// Scott 2026-12-16: the bottom 4 LEDs of L1 and R1 ramp into the centre's warm roar.
float Flame::spreadOf(uint16_t i) const {
  const int kN = 4;
  for (uint8_t k = 0; k < nSpread_; k++) {
    int fromBottom = (int)spreadBottom_[k] - (int)i;
    if (fromBottom >= 0 && fromBottom < kN) return 1.0f - fromBottom / (float)kN;
  }
  return 0;
}

void Flame::roarColor(uint16_t i, float d, float t, float& r, float& g, float& b, float colorUp,
                      float warm) const {
  const float st[][4] = {{0.00f, 255, 235, 150}, {0.22f, 255, 200, 40}, {0.48f, 255, 115, 0},
                         {0.75f, 230, 35, 0},    {1.00f, 140, 5, 0}};
  float tongue = 0;                               // two tongues racing down, 0.9 s apart
  for (int n = 0; n < 2; n++) {
    float pos = fmodf(t * 1.1f + n * 0.5f, 1.0f) * 1.2f - 0.1f;
    float z = (d / 0.9f - pos) / 0.08f;
    tongue += expf(-z * z);
  }
  float u = d / 0.9f * colorUp + warm + 0.07f * sinf(t * 29 * spd_[i] + ph0_[i]) - 0.18f * tongue;
  u = clampf(u, 0.0f, 1.0f);
  r = g = b = 0;
  for (int k = 0; k < 4; k++)
    if (u <= st[k + 1][0]) {
      float f = (u - st[k][0]) / (st[k + 1][0] - st[k][0]);
      r = st[k][1] + f * (st[k + 1][1] - st[k][1]);
      g = st[k][2] + f * (st[k + 1][2] - st[k][2]);
      b = st[k][3] + f * (st[k + 1][3] - st[k][3]);
      break;
    }
  float a = 0.80f + 0.12f * sinf(t * 21 * spd_[i] + ph1_[i]) + 0.15f * tongue;
  r *= a; g *= a; b *= a;
}

// The launch, synced to launch.wav: white venting that flashes on each spoken count, the orange
// flame lighting at "one" and filling the flame through lift-off, the roar from 10 s (fire up the
// centre, steam white on the sides), then a 4 s fade into the sky blue at its breathing floor.
void Flame::launch(float t, float lt, float* out) const {
  const float sky[3] = {(kSky >> 16) * kBreathFloor, ((kSky >> 8) & 0xFF) * kBreathFloor,
                        (kSky & 0xFF) * kBreathFloor};
  const float C3 = 0.22f, C2 = 1.50f, C1 = 2.64f, C0 = 3.34f, LIFT = 4.7f;
  float vent = 0.30f + 0.15f * smooth01(C3, C3 + 0.3f, lt) + 0.20f * smooth01(C2, C2 + 0.3f, lt) +
               0.20f * smooth01(C1, C1 + 0.3f, lt);
  vent *= 1 - 0.80f * smooth01(C0, LIFT + 2.5f, lt);
  float flash = 0;
  const float cue[3] = {C3, C2, C1}, amt[3] = {0.25f, 0.35f, 0.45f};
  for (int n = 0; n < 3; n++) if (lt >= cue[n]) flash += amt[n] * expf(-(lt - cue[n]) / 0.25f);
  float grow = 0.6f * smooth01(C1, LIFT, lt) + 0.4f * smooth01(LIFT, LIFT + 1.8f, lt);
  float idleGain = 1 - smooth01(0, 0.4f, lt);
  float fade = smooth01(23.0f, 27.0f, lt);
  float roar = smooth01(10.0f, 11.5f, lt);
  for (uint16_t i = 0; i < n_; i++) {
    float d = d_[i], o[3];
    float side = smooth01(10, 45, fabsf(x_[i]));
    float bil = 0.70f + 0.20f * sinf(t * 3.0f * spd_[i] + ph0_[i] - d * 10) +
                0.10f * sinf(t * 13.0f * spd_[i] + ph1_[i]);
    float w = clampf((vent * bil + flash) * (0.2f + 0.8f * side), 0.0f, 1.0f);
    float h = 0;
    if (grow > 0) {
      float reach = (0.05f + 1.05f * grow) * (1.0f - 0.55f * side);
      float lick = 0.5f + 0.5f * sinf(t * (4 + 5 * grow) * spd_[i] + ph0_[i] - d * 9) * sinf(t * 2.3f + ph1_[i]);
      h = (1.15f - d / reach) * (0.75f + 0.35f * lick) + 0.25f * grow - 0.15f * (1 - side);
      if (h < 0.05f) h = 0;
    }
    float fr, fg, fb;
    heatColor(h, fr, fg, fb);
    float fa = minf(1.0f, h * 1.1f) * (0.6f + 0.4f * grow) * (1.0f - 0.5f * side);
    const float W[3] = {235, 240, 255}, F[3] = {fr * fa, fg * fa, fb * fa};
    for (int c = 0; c < 3; c++) o[c] = F[c] * (1 - w * 0.6f) + W[c] * w + sky[c] * idleGain;
    if (roar > 0) {
      float rr, rg, rb;
      float sp = spreadOf(i);
      float rside = side * (1 - sp);
      roarColor(i, d, t, rr, rg, rb, (1.0f + kCentreUp * (1 - rside)) * (1 - sp) + 1.25f * sp,
                kCentreWarm * (1 - rside));
      float cg = 1 + kCentreGain * (1 - rside);
      rr *= cg; rg *= cg; rb *= cg;
      float wh = 0.65f * rside * (0.75f + 0.25f * bil);
      rr += (235 * 0.85f - rr) * wh; rg += (240 * 0.85f - rg) * wh; rb += (255 * 0.85f - rb) * wh;
      o[0] = o[0] * (1 - roar) + rr * roar;
      o[1] = o[1] * (1 - roar) + rg * roar;
      o[2] = o[2] * (1 - roar) + rb * roar;
    }
    for (int c = 0; c < 3; c++) out[i * 3 + c] = clampf(o[c] * (1 - fade) + sky[c] * fade, 0.0f, 255.0f);
  }
}

void Flame::breathe(float tb, float* out) const {
  float lvl = breatheLevel(tb);
  for (uint16_t i = 0; i < n_; i++) {
    out[i * 3 + 0] = (kSky >> 16) * lvl;
    out[i * 3 + 1] = ((kSky >> 8) & 0xFF) * lvl;
    out[i * 3 + 2] = (kSky & 0xFF) * lvl;
  }
}

void Flame::nightlight(float* out) const {
  for (uint16_t i = 0; i < n_; i++) {
    out[i * 3 + 0] = (kNightAmber >> 16) * kNightLevel;
    out[i * 3 + 1] = ((kNightAmber >> 8) & 0xFF) * kNightLevel;
    out[i * 3 + 2] = (kNightAmber & 0xFF) * kNightLevel;
  }
}

void Dither::begin(uint16_t n, uint32_t seed) {
  if (n > kMaxLeds) n = kMaxLeds;
  for (uint16_t i = 0; i < n * 3; i++) err_[i] = (lcg(seed) % 1000) / 1000.0f - 0.5f;
}

void Dither::apply(const float* in, uint8_t* out, uint16_t n) {
  if (n > kMaxLeds) n = kMaxLeds;
  for (uint16_t i = 0; i < n * 3; i++) {
    float v = in[i] + err_[i];
    int q = (int)lroundf(v);
    if (q < 0) q = 0;
    if (q > 255) q = 255;
    err_[i] = v - q;
    out[i] = (uint8_t)q;
  }
}

ConsoleLevels consoleLevels(Mode mode, uint32_t tMode, uint32_t now) {
  ConsoleLevels c{kCrtLo, kBacklight};
  float w = 0.5f - 0.5f * cosf(2 * (float)M_PI * (now % 6000) / 6000.0f);
  uint8_t idleCrt = (uint8_t)(kCrtLo + (kCrtHi - kCrtLo) * w + 0.5f);
  switch (mode) {
    case Mode::Idle: c.crt = idleCrt; break;
    case Mode::Launch:
      if (tMode < kLiftoffMs) c.crt = (tMode / 250) % 2 ? kCrtLo / 2 : kCrtLaunch;   // blinks to "lift off"
      else if (tMode < 23000) c.crt = kCrtLaunch;
      else {                                                    // eases back with the flame's fade
        float f = smooth01(23000, kLaunchEndMs, tMode);
        c.crt = (uint8_t)(kCrtLaunch + (idleCrt - (float)kCrtLaunch) * f + 0.5f);
      }
      break;
    case Mode::Nightlight: c.crt = kCrtNight; break;
  }
  return c;
}

}  // namespace rocket
