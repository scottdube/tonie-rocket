// WS2812B bench test for the flame runs, on the XIAO ESP32-S3 (data on D2).
// Starts in FLAME mode (the idle flicker from the browser preview, run C's 22 LEDs + the 3 tip LEDs).
// Serial commands (115200), one character:
//   f = flame idle   l = launch, synced to launch.wav (27 s; ignites at 5 s), ends in sky-blue breathing
//   v = next idle look (6: classic, ember, crackle, licks, rocket, breathing)
//   d = demo: every idle look for 10 s in turn (any f / v stops it)
//   r g b w = hold red, green, blue, white   o = off   c = cycle colors (1 s each)
//   a = diffusion coupon: warm orange, every LED   e = warm orange, every other LED
//       (stands in for 60/m; cad/coupon/README.md)
//   + / - = brightness cap up / down by 10
//   i = Wi-Fi status and IP (bench_net.h: keys and uploads over the shop Wi-Fi)
//   z = toggle warm colors on the bottom 4 LEDs of L1 and R1 in the launch roar (-e full)
//   y / Y = launch roar centre brightness -/+ 0.1, u / U = its colors pulled up -/+ 0.1
//   x = CRT green diffusion test (2026-12-16): only the bottom 3 LEDs of run C (R1 on -e left-r1), pure green (the
//       WS2812B green die is ~520-525 nm like the 5 mm green LEDs #762), everything else dark;
//       + / - change its level live. '#RRGGBB' then x tries another green.
//   #RRGGBB = hold any color (hex, scaled by cap), e.g. #87CEEB sky blue
//   p = breathe the last '#' color (idle-look test: slow swell, never fully off)
//   m = toggle SQUEEZE: the whole flame, root to tip, on the first SQ_LEDS LEDs (the 8-LED
//       coupon piece), instead of run C's real spacing (which shows only the root on 8)
// Countdown test (NEEDS ALL 107 LEDs WIRED (-e full) in led_map.csv order; positions from src/led_map.h):
//   3 / 2 / 1 = hold that count in the current style   k = next style:
//       digits narrow (strokes on R1 / C / L1, 38 mm wide), digits wide (R2 / C / L2, 76 mm,
//       dark columns between strokes), steps (3 / 2 / 1 bands of the flame), pulses (whole flame)
//   j = play 3, 2, 1 one second apart in the current style, then the launch from ignition
//   '#' also sets the countdown color (default amber #FFA030)
// The flame modes above still drive only the first 25 LEDs (run C + tip on the bench chain).
#include <Arduino.h>
#include <Adafruit_NeoPixel.h>
#include "led_map.h"

constexpr uint8_t DATA_PIN = D2;   // flame data pin on the carrier board
// Which LEDs are on the chain, as runs of led_map.h indices (chain order L1 L2 L3 R1 R2 R3 C T).
#if defined(CHAIN_LEFT_R1)
// Left side + R1 wired, jumper R1 -> C removed (Scott 2026-12-16): L1 L2 L3 R1 = 58 LEDs, the
// centre gets no data until R2 R3 are in. Build: pio run -e left-r1
const uint16_t CHAIN_RUNS[][2] = {{0, 58}};
constexpr uint16_t NUM_LEDS = 58;
#elif defined(CHAIN_FULL)
// The whole flame, all 8 runs (2026-12-16): 108 LEDs in map order. Build: pio run -e full
const uint16_t CHAIN_RUNS[][2] = {{0, MAP_LEDS}};
constexpr uint16_t NUM_LEDS = MAP_LEDS;
#elif defined(CHAIN_LEFT_CENTRE)
// Left side + centre wired, right side not, temporary jumper R1's top pad -> pad C
// (tools/flame-left-test explains it): L1 L2 L3 then C T = 66 LEDs. Build: pio run -e left-centre
const uint16_t CHAIN_RUNS[][2] = {{0, 41}, {RUNS[6].start, 25}};   // (first led_map index, count)
constexpr uint16_t NUM_LEDS = 66;
#else
// Bench chain: run C (22) + the 3 tip LEDs T, chained on its DOUT.
const uint16_t CHAIN_RUNS[][2] = {{RUNS[6].start, 25}};   // C + T
constexpr uint16_t NUM_LEDS = 25;
#endif
uint16_t mapIdx[NUM_LEDS];          // chain index -> led_map.h index
float Y_MM[NUM_LEDS];               // distance of each LED below the plate edge, mm (from LED_Y)
float X_MM[NUM_LEDS];               // across the flame, mm (0 = centre run C)
void buildChain() {
  uint16_t j = 0;
  for (auto &r : CHAIN_RUNS)
    for (uint16_t k = 0; k < r[1]; k++) { mapIdx[j] = r[0] + k; Y_MM[j] = -LED_Y[r[0] + k]; X_MM[j] = LED_X[r[0] + k]; j++; }
}
// Length the looks are scaled to. Not the real tip (~228): chosen so the last tip LED sits at
// the same fraction (0.773) the last LED of the old 22-LED map did, so every look keeps the
// shape Scott saw on 12-13/14 and the tip LEDs show its dim red end instead of staying dark.
constexpr float FLAME_LEN = 273.5f;
constexpr float LAUNCH_IGNITE_S = 5.0f; // "lift off" in launch.wav
constexpr uint16_t SQ_LEDS = 8;     // LEDs on the coupon piece
bool squeeze = false;

Adafruit_NeoPixel strip(MAP_LEDS, DATA_PIN, NEO_GRB + NEO_KHZ800);  // whole chain; flame modes use 0..NUM_LEDS-1

enum Mode { FLAME, LAUNCH, HOLD, CYCLE, BREATHE, COUNT, COUNTRUN, CRT };
uint32_t crtColor = 0x00FF00;      // CRT test color; '#' changes it
#ifdef CHAIN_LEFT_R1
const uint16_t CRT_MAP[3] = {(uint16_t)(RUNS[4].start - 3), (uint16_t)(RUNS[4].start - 2), (uint16_t)(RUNS[4].start - 1)};   // R1's bottom 3
#else
const uint16_t CRT_MAP[3] = {(uint16_t)(RUNS[7].start - 3), (uint16_t)(RUNS[7].start - 2), (uint16_t)(RUNS[7].start - 1)};   // run C's bottom 3 (above the tip T)
#endif
uint32_t holdColor = 0x22343B;     // last '#' color, for BREATHE
constexpr float BREATH_S = 5.0f, BREATH_FLOOR = 0.35f;
constexpr uint32_t SKY = 0x22343B;  // pale sky blue idle (12-13); the launch ends in it (12-15)
float breathT0 = 0;                 // breath phase origin: a breath starts at its floor here
Mode mode = FLAME;
uint8_t cap = 90;                   // brightness cap, of 255 (same default as the preview)
uint32_t launchStart = 0, lastCycle = 0;
size_t cycleIdx = 0;
float ph0[NUM_LEDS], ph1[NUM_LEDS], spd[NUM_LEDS];

struct Step { char key; const char *name; uint8_t r, g, b; };
const Step steps[] = {
  {'r', "red", 255, 0, 0}, {'g', "green", 0, 255, 0}, {'b', "blue", 0, 0, 255},
  {'w', "white", 255, 255, 255}, {'o', "off", 0, 0, 0},
};
constexpr size_t N_STEPS = sizeof(steps) / sizeof(steps[0]);

void fillScaled(uint8_t r, uint8_t g, uint8_t b) {   // first NUM_LEDS only, rest dark
  strip.clear();
  strip.fill(strip.Color(r * cap / 255, g * cap / 255, b * cap / 255), 0, NUM_LEDS);
  strip.show();
}

// ---- Countdown test ------------------------------------------------------------------
enum CStyle { DIGITS_NARROW, DIGITS_WIDE, STEPS, PULSES, N_STYLES };
const char *STYLE_NAME[N_STYLES] = {"digits narrow (R1/C/L1)", "digits wide (R2/C/L2)",
                                    "steps (bands)", "pulses"};
CStyle cstyle = DIGITS_NARROW;
uint32_t cdColor = 0xFFA030;        // amber
uint8_t holdCount = 3;
uint32_t countStart = 0;
// Digit box in flame-local mm. +x is the viewer's LEFT, so the "right" strokes sit at -W/2.
constexpr float D_TOP = -30, D_BOT = -130, D_MID = (D_TOP + D_BOT) / 2;
constexpr float D_HW = 4.5f;        // half stroke width: 1-2 LEDs of a column (pitch 6.94)
// Band edges for STEPS (the plate edge is y 0, the tip ~ -215).
constexpr float BAND1 = -65, BAND2 = -110;

float segDist(float px, float py, float ax, float ay, float bx, float by) {
  float dx = bx - ax, dy = by - ay;
  float u = constrain(((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy), 0.0f, 1.0f);
  float ex = px - (ax + u * dx), ey = py - (ay + u * dy);
  return sqrtf(ex * ex + ey * ey);
}

bool digitLit(uint8_t n, float x, float y, float w) {
  if (n == 1) return segDist(x, y, 0, D_TOP, 0, D_BOT) < D_HW;   // one centre bar
  float L = w / 2, R = -w / 2;      // viewer's left / right
  // Seven segments a..g: top, top-right, bottom-right, bottom, bottom-left, top-left, middle.
  const float seg[7][4] = {{R, D_TOP, L, D_TOP}, {R, D_TOP, R, D_MID}, {R, D_MID, R, D_BOT},
                           {R, D_BOT, L, D_BOT}, {L, D_MID, L, D_BOT}, {L, D_TOP, L, D_MID},
                           {R, D_MID, L, D_MID}};
  const uint8_t ON2 = 0b1011011, ON3 = 0b1001111;   // bit k = segment k (a = bit 0)
  uint8_t on = n == 2 ? ON2 : n == 3 ? ON3 : 0;
  for (int k = 0; k < 7; k++)
    if ((on >> k & 1) && segDist(x, y, seg[k][0], seg[k][1], seg[k][2], seg[k][3]) < D_HW)
      return true;
  return false;
}

// Draw count n (1..3) at level 0..1 in the current style.
void drawCount(uint8_t n, float level) {
  float a = cap / 255.0f * level;
  uint32_t c = strip.Color((cdColor >> 16) * a, ((cdColor >> 8) & 0xFF) * a, (cdColor & 0xFF) * a);
  strip.clear();
#if defined(CHAIN_LEFT_CENTRE) || defined(CHAIN_LEFT_R1)
  for (uint16_t i = 0; i < NUM_LEDS; i++) {
    float x = LED_X[mapIdx[i]], y = LED_Y[mapIdx[i]];
#else
  for (uint16_t i = 0; i < MAP_LEDS; i++) {   // assumes the whole flame wired in map order
    float x = LED_X[i], y = LED_Y[i];
#endif
    bool lit;
    switch (cstyle) {
      case DIGITS_NARROW: lit = digitLit(n, x, y, 38); break;
      case DIGITS_WIDE:   lit = digitLit(n, x, y, 76); break;
      case STEPS:         lit = y > BAND1 || (n >= 2 && y > BAND2) || n >= 3; break;
      default:            lit = true; break;   // PULSES: the whole flame
    }
    if (lit) strip.setPixelColor(i, c);
  }
  strip.show();
}

// Heat 0..1.2 -> fire color: black, red, orange, yellow, near white.
void heatColor(float h, float &r, float &g, float &b) {
  h = constrain(h, 0.0f, 1.2f);
  if (h < 0.35f)      { r = 255 * h / 0.35f; g = 0; b = 0; }
  else if (h < 0.75f) { r = 255; g = 150 * (h - 0.35f) / 0.4f; b = 0; }
  else                { r = 255; g = 150 + 90 * min(1.0f, (h - 0.75f) / 0.45f);
                        b = 90 * max(0.0f, (h - 0.9f) / 0.3f); }
}

bool noShow = false;                // true: draw into the strip buffer without sending it
void drawFlame(float t, float boost) {
  strip.clear();                    // the countdown may have lit LEDs past run C
  float reach = 0.8f + 0.45f * boost;
  float lvl = cap / 255.0f * (0.55f + 0.45f * boost);
  for (uint16_t i = 0; i < NUM_LEDS; i++) {
    if (squeeze && i >= SQ_LEDS) { strip.setPixelColor(i, 0); continue; }
    // Squeezed: LED 0 at run C's first position, the last one at 200 mm (near the tip).
    float d = (squeeze ? Y_MM[0] + i * (200.0f - Y_MM[0]) / (SQ_LEDS - 1) : Y_MM[i]) / FLAME_LEN;
    float lick = 0.5f + 0.5f * sinf(t * (3.1f + boost * 4) * spd[i] + ph0[i] - d * 9) *
                               sinf(t * 1.7f + ph1[i]);
    float h = (1.15f - d / reach) * (0.75f + 0.35f * lick) + boost * 0.25f;
    if (h < 0.05f) h = 0;
    float r, g, b;
    heatColor(h, r, g, b);
    float a = min(1.0f, h * 1.1f) * lvl;
    strip.setPixelColor(i, strip.Color(r * a, g * a, b * a));
  }
  if (!noShow) strip.show();
}

// ---- Idle look variants (key v = next, d = demo: each look 10 s in turn) --------------
enum Look { L_CLASSIC, L_EMBER, L_CRACKLE, L_LICKS, L_ROCKET, L_BREATHE, N_LOOKS };
const char *LOOK_NAME[N_LOOKS] = {
  "1 classic (today's flicker)", "2 ember (slow, deep orange, calm)",
  "3 crackle (classic + yellow sparks popping)", "4 licks (bright tongues running up to the tip)",
  "5 rocket (blue-white root, yellow, orange tip, fast shimmer)", "6 breathing (flame grows and shrinks, 6 s)"};
Look look = L_CLASSIC;
bool demo = false;
uint32_t demoSince = 0;
constexpr uint32_t DEMO_MS = 10000;
float spark[NUM_LEDS];
struct Blob { float y, v, s; bool on; } blobs[4];
uint32_t nextBlob = 0;
float frand() { return random(0, 10000) / 10000.0f; }

float ledD(uint16_t i) {            // 0 at the plate edge .. 1 at the flame tip
  return (squeeze ? Y_MM[0] + i * (200.0f - Y_MM[0]) / (SQ_LEDS - 1) : Y_MM[i]) / FLAME_LEN;
}

// Piecewise-linear palette for the rocket look: root blue-white -> white -> yellow -> orange -> red.
void rocketColor(float u, float &r, float &g, float &b) {
  const float st[][4] = {{0.00f, 140, 170, 255}, {0.18f, 255, 250, 235}, {0.38f, 255, 210, 90},
                         {0.62f, 255, 120, 15},  {0.85f, 190, 25, 0},    {1.00f, 0, 0, 0}};
  u = constrain(u, 0.0f, 1.0f);
  for (int k = 0; k < 5; k++)
    if (u <= st[k + 1][0]) {
      float f = (u - st[k][0]) / (st[k + 1][0] - st[k][0]);
      r = st[k][1] + f * (st[k + 1][1] - st[k][1]);
      g = st[k][2] + f * (st[k + 1][2] - st[k][2]);
      b = st[k][3] + f * (st[k + 1][3] - st[k][3]);
      return;
    }
  r = g = b = 0;
}

// boost 0 = idle, 1 = full launch roar (same scale drawFlame uses).
void drawLook(float t, float boost = 0) {
  if (look == L_CLASSIC) { drawFlame(t, boost); return; }
  strip.clear();
  float lvl = cap / 255.0f * (0.55f + 0.45f * boost);
  uint32_t now = millis();
  if (look == L_LICKS && now >= nextBlob) {         // spawn a tongue at the root
    for (Blob &bl : blobs) if (!bl.on) { bl = {Y_MM[0], 90 + 70 * frand(), 0.5f + 0.4f * frand(), true}; break; }
    nextBlob = now + 250 + random(0, 550);
  }
  if (look == L_LICKS)
    for (Blob &bl : blobs) if (bl.on) { bl.y += bl.v * 0.016f; if (bl.y > FLAME_LEN) bl.on = false; }
  if (look == L_CRACKLE && frand() < 0.12f) spark[random(0, squeeze ? SQ_LEDS : NUM_LEDS * 2 / 3)] = 1;
  float breath = 0.5f - 0.5f * cosf(2 * PI * t / 6.0f);           // 0..1 over 6 s
  float jitter = 0.06f * sinf(t * 23) * sinf(t * 7.3f);            // rocket length shimmer
  for (uint16_t i = 0; i < NUM_LEDS; i++) {
    if (squeeze && i >= SQ_LEDS) continue;
    float d = ledD(i), r, g, b, a;
    if (look == L_ROCKET) {
      // Launch: the white-hot core stretches down the flame and the shimmer speeds up.
      float u = d / (0.82f + 0.4f * boost + jitter * (1 + boost)) +
                0.05f * sinf(t * (31 + 30 * boost) * spd[i] + ph0[i]);
      rocketColor(u, r, g, b);
      a = lvl * (0.85f + 0.15f * sinf(t * (17 + 20 * boost) * spd[i] + ph1[i]));
    } else {
      float sp = (look == L_EMBER ? 0.45f : look == L_CRACKLE ? 1.4f : 1.0f) * (1 + 1.3f * boost);
      float reach = (look == L_BREATHE ? 0.55f + 0.45f * breath : look == L_EMBER ? 0.72f : 0.8f) + 0.45f * boost;
      float lick = 0.5f + 0.5f * sinf(t * 3.1f * sp * spd[i] + ph0[i] - d * 9) * sinf(t * 1.7f * sp + ph1[i]);
      float flick = look == L_EMBER ? 0.15f : look == L_LICKS ? 0.12f : 0.35f;
      float h = (1.15f - d / reach) * (0.75f + flick * lick);
      if (look == L_EMBER) h *= 0.8f;                    // never reaches yellow-white
      if (look == L_LICKS) {
        h *= 0.75f;
        for (Blob &bl : blobs) if (bl.on) {
          float z = (Y_MM[i] - bl.y) / 14.0f;
          h += bl.s * (1 - bl.y / FLAME_LEN * 0.8f) * expf(-z * z);
        }
      }
      if (look == L_CRACKLE) { h += 0.7f * spark[i]; spark[i] *= 0.82f; }
      h += boost * 0.25f;
      if (h < 0.05f) h = 0;
      heatColor(h, r, g, b);
      a = min(1.0f, h * 1.1f) * lvl;
    }
    strip.setPixelColor(i, strip.Color(r * a, g * a, b * a));
  }
  if (!noShow) strip.show();
}

// ---- Launch sequence (Scott 2026-12-14, second pass) ------------------------------------
// No flame before "one". From the start the whole flame is white venting (coolant and
// propellant) that billows, flashes a little on each spoken count and gets heavier count by
// count. At "one" the orange flame lights at the root and grows; through "zero" and lift-off
// it intensifies and fills the flame, the white thinning to streaks. Count times are the
// spoken words in launch.wav (sounds/README.md): three 0.22, two 1.50, one 2.64, zero 3.34,
// lift-off ~4.7-5.6. Roar to 23 s, crossfade back to the idle look by 27 s.
float smooth01(float e0, float e1, float x) {
  float u = constrain((x - e0) / (e1 - e0), 0.0f, 1.0f);
  return u * u * (3 - 2 * u);
}

// The roar, 10-23 s (Scott: more color, "more exciting", flame up to the rocket): the whole
// flame lit root to tip, pale yellow at the root through yellow and orange to red, fast
// shimmer, bright tongues running down it. Later, with the outer runs wired, white goes on
// the outer edges (not done: the bench chain is run C only).
void roarColor(uint16_t i, float d, float t, float &r, float &g, float &b, float colorUp = 1.0f, float warm = 0) {
  const float st[][4] = {{0.00f, 255, 235, 150}, {0.22f, 255, 200, 40}, {0.48f, 255, 115, 0},
                         {0.75f, 230, 35, 0},    {1.00f, 140, 5, 0}};
  float tongue = 0;                               // two tongues racing down, 0.9 s apart
  for (int n = 0; n < 2; n++) {
    float pos = fmodf(t * 1.1f + n * 0.5f, 1.0f) * 1.2f - 0.1f;
    float z = (d / 0.9f - pos) / 0.08f;
    tongue += expf(-z * z);
  }
  // colorUp > 1 pulls the orange and red stops up toward the nozzle (centre run, 2026-12-15).
  // warm > 0 skips the pale root, so the centre starts at yellow (Scott 2026-12-16).
  float u = d / 0.9f * colorUp + warm + 0.07f * sinf(t * 29 * spd[i] + ph0[i]) - 0.18f * tongue;
  u = constrain(u, 0.0f, 1.0f);
  for (int k = 0; k < 4; k++)
    if (u <= st[k + 1][0]) {
      float f = (u - st[k][0]) / (st[k + 1][0] - st[k][0]);
      r = st[k][1] + f * (st[k + 1][1] - st[k][1]);
      g = st[k][2] + f * (st[k + 1][2] - st[k][2]);
      b = st[k][3] + f * (st[k + 1][3] - st[k][3]);
      break;
    }
  float a = 0.80f + 0.12f * sinf(t * 21 * spd[i] + ph1[i]) + 0.15f * tongue;
  r *= a; g *= a; b *= a;
}

// Centre-of-flame roar tuning (side = 0): colors pulled up, root less pale, brighter. Live keys
// c / C = gain -/+ 0.1, u / U = color-up -/+ 0.1 (Scott 2026-12-16: was 0.55 up, 0 warm, 0 gain).
float CENTRE_UP = 0.85f, CENTRE_WARM = 0.15f, CENTRE_GAIN = 0.40f;
// Scott 2026-12-16: try the warm colors on the bottom LEDs of L1 and R1 too. z toggles it (A/B).
// SPREAD_N bottom LEDs of each, ramping in toward the bottom: no steam white, orange to red, brighter.
bool spreadL1R1 = true;
constexpr uint8_t SPREAD_N = 4;
float spreadOf(uint16_t i) {
#ifdef CHAIN_FULL
  if (!spreadL1R1) return 0;
  for (int r : {0, 3}) {                       // RUNS[0] = L1, RUNS[3] = R1
    int from_bottom = (int)(RUNS[r].start + RUNS[r].n - 1) - (int)i;
    if (from_bottom >= 0 && from_bottom < SPREAD_N) return 1.0f - from_bottom / (float)SPREAD_N;
  }
#endif
  return 0;
}

void drawLaunch(float t, float lt) {
  // What the launch starts from and ends in: the sky blue at its breathing floor (Scott
  // 2026-12-15: after the launch, no more flame, back to the blue). Was the idle flame look.
  float idle[NUM_LEDS][3];
  const float sky[3] = {(SKY >> 16) * cap / 255.0f * BREATH_FLOOR,
                        ((SKY >> 8) & 0xFF) * cap / 255.0f * BREATH_FLOOR,
                        (SKY & 0xFF) * cap / 255.0f * BREATH_FLOOR};
  for (uint16_t i = 0; i < NUM_LEDS; i++)
    for (int c = 0; c < 3; c++) idle[i][c] = sky[c];
  const float C3 = 0.22f, C2 = 1.50f, C1 = 2.64f, C0 = 3.34f, LIFT = 4.7f;
  const float k = cap / 255.0f;
  // Venting level: steps up at each count; after "zero" the flame takes over and it thins.
  float vent = 0.30f + 0.15f * smooth01(C3, C3 + 0.3f, lt) + 0.20f * smooth01(C2, C2 + 0.3f, lt) +
               0.20f * smooth01(C1, C1 + 0.3f, lt);
  vent *= 1 - 0.80f * smooth01(C0, LIFT + 2.5f, lt);              // white -> streaks by ~7 s
  // A short flash on each spoken count, heavier each time.
  float flash = 0;
  const float cue[3] = {C3, C2, C1}, amt[3] = {0.25f, 0.35f, 0.45f};
  for (int n = 0; n < 3; n++) if (lt >= cue[n]) flash += amt[n] * expf(-(lt - cue[n]) / 0.25f);
  // Flame: lights at "one", grows to the tip by ~6.5 s; lift-off adds the last push.
  float grow = 0.6f * smooth01(C1, LIFT, lt) + 0.4f * smooth01(LIFT, LIFT + 1.8f, lt);
  float idleGain = 1 - smooth01(0, 0.4f, lt);                      // idle gone in 0.4 s
  float fade = smooth01(23.0f, 27.0f, lt);                          // back to idle
  float roar = smooth01(10.0f, 11.5f, lt);                          // first 10 s untouched
  for (uint16_t i = 0; i < NUM_LEDS; i++) {
    if (squeeze && i >= SQ_LEDS) { strip.setPixelColor(i, 0); continue; }
    float d = ledD(i), out[3];
    // Scott 2026-12-15: the fire comes up the CENTRE, the white venting and the other colors stay
    // out on the sides. side = 0 on C/T, ~0.15 on L1/R1, ~0.9 on L2/R2, 1 on L3/R3.
    float side = squeeze ? 0 : smooth01(10, 45, fabsf(X_MM[i]));
    // Billowing cloud rolling down the flame, plus a faster small flicker.
    float bil = 0.70f + 0.20f * sinf(t * 3.0f * spd[i] + ph0[i] - d * 10) +
                0.10f * sinf(t * 13.0f * spd[i] + ph1[i]);
    float w = constrain((vent * bil + flash) * (0.2f + 0.8f * side), 0.0f, 1.0f);
    float h = 0;
    if (grow > 0) {
      float reach = (0.05f + 1.05f * grow) * (1.0f - 0.55f * side);   // sides stay short
      float lick = 0.5f + 0.5f * sinf(t * (4 + 5 * grow) * spd[i] + ph0[i] - d * 9) * sinf(t * 2.3f + ph1[i]);
      h = (1.15f - d / reach) * (0.75f + 0.35f * lick) + 0.25f * grow - 0.15f * (1 - side);  // centre: less pale
      if (h < 0.05f) h = 0;
    }
    float fr, fg, fb;
    heatColor(h, fr, fg, fb);
    float fa = min(1.0f, h * 1.1f) * k * (0.6f + 0.4f * grow) * (1.0f - 0.5f * side);
    const float W[3] = {235, 240, 255}, F[3] = {fr * fa, fg * fa, fb * fa};  // cool steam white
    for (int c = 0; c < 3; c++) {
      float v = F[c] * (1 - w * 0.6f) + W[c] * k * w + idle[i][c] * idleGain;
      out[c] = v;
    }
    if (roar > 0) {
      float rr, rg, rb;
      // Scott 2026-12-15: color ~2/3 of the way up the centre (was ~1/2): orange from ~75 mm
      // below the plate instead of ~120.
      // Scott 2026-12-16 (first look at all 8 runs): centre brighter and more orange, yellow, red.
      float sp = spreadOf(i);
      float rside = side * (1 - sp);
      // On the spread LEDs, color-up eases back so they sit on orange-red, not the deep red below C's yellow.
      roarColor(i, d, t, rr, rg, rb, (1.0f + CENTRE_UP * (1 - rside)) * (1 - sp) + 1.25f * sp, CENTRE_WARM * (1 - rside));
      float cg = 1 + CENTRE_GAIN * (1 - rside);
      rr *= cg; rg *= cg; rb *= cg;
      float wh = 0.65f * rside * (0.75f + 0.25f * bil);   // sides go to billowing steam white
      rr += (235 * 0.85f - rr) * wh; rg += (240 * 0.85f - rg) * wh; rb += (255 * 0.85f - rb) * wh;
      out[0] = out[0] * (1 - roar) + rr * k * roar;
      out[1] = out[1] * (1 - roar) + rg * k * roar;
      out[2] = out[2] * (1 - roar) + rb * k * roar;
    }
    for (int c = 0; c < 3; c++)
      out[c] = constrain(out[c] * (1 - fade) + idle[i][c] * fade, 0.0f, 255.0f);
    strip.setPixelColor(i, strip.Color(out[0], out[1], out[2]));
  }
  strip.show();
}

// ---- Console: everything printed goes to USB serial and, during a network request, back to the
// caller too. Keys come from USB serial or from the network (bench_net.h), through one queue.
struct Tee : Print {
  String cap_;                       // what the current network request printed
  bool capturing = false;
  size_t write(uint8_t c) override {
    Serial.write(c);
    if (capturing && cap_.length() < 2048) cap_ += (char)c;
    return 1;
  }
  size_t write(const uint8_t *b, size_t n) override { for (size_t i = 0; i < n; i++) write(b[i]); return n; }
} con;
String inq;                          // keys waiting to be handled
int nextKey(uint32_t waitMs = 0) {   // next queued key; waits for USB serial up to waitMs ('#' + 6 hex)
  uint32_t t0 = millis();
  while (!inq.length()) {
    if (Serial.available()) { inq += (char)Serial.read(); break; }
    if (millis() - t0 >= waitMs) return -1;
    delay(1);
  }
  char c = inq[0]; inq.remove(0, 1); return c;
}
void handleKey(char raw);
#include "bench_net.h"

void setup() {
  Serial.begin(115200);
  buildChain();
  strip.begin();
  strip.setBrightness(255);         // scaling is done here, by `cap`
  randomSeed(esp_random());
  for (uint16_t i = 0; i < NUM_LEDS; i++) {
    ph0[i] = random(0, 628) / 100.0f;
    ph1[i] = random(0, 628) / 100.0f;
    spd[i] = 0.7f + random(0, 60) / 100.0f;
  }
  netBegin();
}

void handleKey(char raw) {
    char k = tolower(raw);
    if (k == 'f') { mode = FLAME; demo = false; con.printf("flame, look %s\n", LOOK_NAME[look]); }
    else if (k == 'v') { look = Look((look + 1) % N_LOOKS); mode = FLAME; demo = false; con.printf("look %s\n", LOOK_NAME[look]); }
    else if (k == 'd') { demo = true; demoSince = millis(); look = L_CLASSIC; mode = FLAME; con.printf("demo: look %s\n", LOOK_NAME[look]); }
    else if (k == 'l') { mode = LAUNCH; launchStart = millis(); con.println("launch"); }
    else if (k == '#') {               // hold an arbitrary color: '#' + 6 hex digits
      char hex[7] = {0};
      int got = 0;
      for (int c; got < 6 && (c = nextKey(1000)) >= 0; ) hex[got++] = c;
      if (got == 6) {
        uint32_t c = strtoul(hex, nullptr, 16);
        holdColor = c; cdColor = c; crtColor = c;
        mode = HOLD; fillScaled(c >> 16, (c >> 8) & 0xFF, c & 0xFF);
        con.printf("HOLD #%s (cap %u)\n", hex, cap);
      }
    }
    else if (k == 'p') { mode = BREATHE; breathT0 = millis() / 1000.0f; con.printf("breathe %06X\n", (unsigned)holdColor); }
    else if (k == 'x') { mode = CRT; con.printf("CRT test #%06X on LEDs %u %u %u (cap %u)\n", (unsigned)crtColor, CRT_MAP[0], CRT_MAP[1], CRT_MAP[2], cap); }
    else if (k == 'm') { squeeze = !squeeze; con.printf("squeeze %s\n", squeeze ? "on" : "off"); }
    else if (k == 'c') { mode = CYCLE; lastCycle = 0; con.println("cycle"); }
    else if (k >= '1' && k <= '3') {
      holdCount = k - '0'; mode = COUNT; drawCount(holdCount, 1);
      con.printf("count %u, %s (cap %u)\n", holdCount, STYLE_NAME[cstyle], cap);
    }
    else if (k == 'k') {
      cstyle = CStyle((cstyle + 1) % N_STYLES);
      if (mode == COUNT) drawCount(holdCount, 1);
      con.printf("style %s\n", STYLE_NAME[cstyle]);
    }
    else if (k == 'j') { mode = COUNTRUN; countStart = millis(); con.printf("countdown, %s\n", STYLE_NAME[cstyle]); }
    else if (k == 'a' || k == 'e') {   // coupon test: fixed warm orange, all or every other
      mode = HOLD;
      strip.clear();
      for (uint16_t i = 0; i < NUM_LEDS; i += (k == 'a' ? 1 : 2))
        strip.setPixelColor(i, strip.Color(255 * cap / 255, 100 * cap / 255, 0));
      strip.show();
      con.printf("HOLD orange %s (cap %u)\n", k == 'a' ? "all" : "every other", cap);
    }
    else if (k == 'i') {               // network status (bench_net.h)
#ifdef BENCH_NET
      con.printf("wifi %s (status %d), ip %s, rssi %d\n", WiFi.status() == WL_CONNECTED ? "up" : "down",
                 (int)WiFi.status(), WiFi.localIP().toString().c_str(), WiFi.RSSI());
      con.printf("  disconnects %d, last reason %d, events %s\n", discCount, lastDiscReason, wifiEvents.c_str());
      if (raw == 'I') {                // scan: is the shop SSID seen, and how strong
        bool up = WiFi.status() == WL_CONNECTED;
        if (!up) WiFi.disconnect();    // a scan fails (-2) while it keeps retrying the connect
        int n = WiFi.scanNetworks();
        for (int j = 0; j < n; j++)    // 2.4 GHz only: the ESP32-S3 has no 5 GHz radio
          con.printf("  %s '%s' ch %d rssi %d enc %d %s\n", WiFi.SSID(j) == WIFI_SSID ? "MATCH" : "     ",
                     WiFi.SSID(j).c_str(), WiFi.channel(j), WiFi.RSSI(j), (int)WiFi.encryptionType(j),
                     WiFi.BSSIDstr(j).c_str());
        if (!up) WiFi.begin(WIFI_SSID, WIFI_PASS);
        con.printf("  %d networks in the scan\n", n);
      }
#else
      con.println("no wifi in this build (no src/wifi_secrets.h)");
#endif
    }
    else if (k == 'z') { spreadL1R1 = !spreadL1R1; con.printf("L1/R1 bottom warm %s\n", spreadL1R1 ? "ON" : "OFF"); }
    else if (k == 'y' || k == 'u') {   // raw, not k: Y / U go up (tolower had made them go down)
      if (k == 'y') CENTRE_GAIN = constrain(CENTRE_GAIN + (raw == 'Y' ? 0.1f : -0.1f), 0.0f, 2.0f);
      else CENTRE_UP = constrain(CENTRE_UP + (raw == 'U' ? 0.1f : -0.1f), 0.0f, 2.0f);
      con.printf("centre gain %.1f, color-up %.2f, warm %.2f\n", CENTRE_GAIN, CENTRE_UP, CENTRE_WARM);
    }
    else if (k == '+' || k == '-') {
      cap = constrain(cap + (k == '+' ? 10 : -10), 10, 255);
      con.printf("cap %u\n", cap);
    } else {
      for (size_t i = 0; i < N_STEPS; i++)
        if (steps[i].key == k) {
          mode = HOLD; fillScaled(steps[i].r, steps[i].g, steps[i].b);
          con.printf("HOLD %s (cap %u)\n", steps[i].name, cap);
        }
    }
}

void loop() {
  while (Serial.available()) inq += (char)Serial.read();
  for (int c; (c = nextKey()) >= 0; ) handleKey(c);
  netLoop();
  uint32_t now = millis();
  float t = now / 1000.0f;
  if (mode == CRT) {               // redrawn every frame so + / - act at once
    strip.clear();
    for (uint16_t i = 0; i < NUM_LEDS; i++)
      for (uint16_t m : CRT_MAP)
        if (mapIdx[i] == m)
          strip.setPixelColor(i, strip.Color((crtColor >> 16) * cap / 255, ((crtColor >> 8) & 0xFF) * cap / 255,
                                             (crtColor & 0xFF) * cap / 255));
    strip.show();
  }
  if (mode == FLAME) {
    if (demo && now - demoSince >= DEMO_MS) {
      look = Look((look + 1) % N_LOOKS); demoSince = now;
      con.printf("demo: look %s\n", LOOK_NAME[look]);
    }
    drawLook(t);
  }
  else if (mode == LAUNCH) {
    // Synced to sounds/firmware/launch.wav (27.0 s): countdown, "lift off" at ~4.7-5.6 s,
    // roar from 8 s, 4 s fade-out ending at 27 s (sounds/README.md).
    float lt = (now - launchStart) / 1000.0f;
    if (lt >= 27.0f) {           // hand over to the sky-blue breathing, starting at its floor
      mode = BREATHE; holdColor = SKY; breathT0 = t;
      con.printf("breathe %06X\n", (unsigned)holdColor);
    }
    else drawLaunch(t, lt);     // white burst at ignition, then the orange flame grows
  } else if (mode == COUNTRUN) {
    // 3, 2, 1 on 1 s beats: a digit / band frame shows for 0.8 s with 0.2 s dark between, so
    // each change reads as new; a pulse flashes and decays. Then the launch from ignition.
    float ct = (now - countStart) / 1000.0f;
    if (ct >= 3.0f) {
      mode = LAUNCH;
      launchStart = now - (uint32_t)(LAUNCH_IGNITE_S * 1000);   // skip the launch's pre-roll
      con.println("launch (from ignition)");
    } else {
      uint8_t n = 3 - (uint8_t)ct;
      float tb = ct - floorf(ct);
      float lvl = cstyle == PULSES ? expf(-tb / 0.25f) : (tb < 0.8f ? 1.0f : 0.0f);
      drawCount(n, lvl);
    }
  } else if (mode == BREATHE) {
    strip.clear();                  // the countdown may have lit LEDs past run C
    float w = 0.5f - 0.5f * cosf(2 * PI * (t - breathT0) / BREATH_S);   // 0..1, smooth
    float lvl = BREATH_FLOOR + (1 - BREATH_FLOOR) * w * w;  // squared: lingers dim, swells briefly
    // At this dimness each channel has only ~4-12 steps of 255, which showed as visible jumps.
    // Dither: carry each LED's rounding error into the next frame (frames run ~400/s here),
    // and start every LED's error at a different value so their steps fall at different
    // moments; the diffuser blends them into a smooth fade.
    static float err[NUM_LEDS][3];
    static bool seeded = false;
    if (!seeded) {
      for (auto &e : err) for (float &c : e) c = random(0, 1000) / 1000.0f - 0.5f;
      seeded = true;
    }
    const float tgt[3] = {(holdColor >> 16) * cap / 255.0f * lvl,
                          ((holdColor >> 8) & 0xFF) * cap / 255.0f * lvl,
                          (holdColor & 0xFF) * cap / 255.0f * lvl};
    for (uint16_t i = 0; i < NUM_LEDS; i++) {
      uint8_t out[3];
      for (int c = 0; c < 3; c++) {
        float v = tgt[c] + err[i][c];
        int q = constrain((int)lroundf(v), 0, 255);
        err[i][c] = v - q;
        out[c] = q;
      }
      strip.setPixelColor(i, strip.Color(out[0], out[1], out[2]));
    }
    strip.show();
  } else if (mode == CYCLE && now - lastCycle >= 1000) {
    const Step &s = steps[cycleIdx];
    fillScaled(s.r, s.g, s.b);
    con.printf("cycle %s\n", s.name);
    cycleIdx = (cycleIdx + 1) % N_STEPS;
    lastCycle = now;
  }
  // Resend a held frame every 200 ms, so a dropped or garbled frame (loose ground on the
  // bench) heals itself instead of staying latched until the next key.
  static uint32_t lastHold = 0;
  if ((mode == HOLD || mode == COUNT) && now - lastHold >= 200) { strip.show(); lastHold = now; }
  delay(mode == BREATHE ? 1 : 16);  // ~60 fps; BREATHE runs fast so the dither is invisible
}
