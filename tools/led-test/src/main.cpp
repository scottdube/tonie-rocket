// WS2812B bench test for the flame runs, on the XIAO ESP32-S3 (data on D2).
// Starts in FLAME mode (the idle flicker from the browser preview, run C's 22 LEDs).
// Serial commands (115200), one character:
//   f = flame idle   l = launch, synced to launch.wav (27 s; ignites at 5 s)
//   r g b w = hold red, green, blue, white   o = off   c = cycle colors (1 s each)
//   a = diffusion coupon: warm orange, every LED   e = warm orange, every other LED
//       (stands in for 60/m; cad/coupon/README.md)
//   + / - = brightness cap up / down by 10
//   #RRGGBB = hold any color (hex, scaled by cap), e.g. #87CEEB sky blue
//   p = breathe the last '#' color (idle-look test: slow swell, never fully off)
//   m = toggle SQUEEZE: the whole flame, root to tip, on the first SQ_LEDS LEDs (the 8-LED
//       coupon piece), instead of run C's real spacing (which shows only the root on 8)
// Countdown test (NEEDS ALL 111 LEDs WIRED in led_map.csv order; positions from src/led_map.h):
//   3 / 2 / 1 = hold that count in the current style   k = next style:
//       digits narrow (strokes on R1 / C / L1, 38 mm wide), digits wide (R2 / C / L2, 76 mm,
//       dark columns between strokes), steps (3 / 2 / 1 bands of the flame), pulses (whole flame)
//   j = play 3, 2, 1 one second apart in the current style, then the launch from ignition
//   '#' also sets the countdown color (default amber #FFA030)
// The flame modes above still drive only the first 22 LEDs (run C on the bench chain).
#include <Arduino.h>
#include <Adafruit_NeoPixel.h>
#include "led_map.h"

constexpr uint8_t DATA_PIN = D2;   // flame data pin on the carrier board
constexpr uint16_t NUM_LEDS = 22;  // run C
// Distance of each run C LED below the plate edge, mm (cad/flame/led_map.csv rows 86-107).
const float Y_MM[NUM_LEDS] = {24, 31, 38, 45, 52, 59, 66, 73, 80, 87, 94,
                              101, 108, 115, 122, 129, 136, 143, 149, 156, 163, 170};
constexpr float FLAME_LEN = 220.0f; // plate edge to flame tip
constexpr float LAUNCH_IGNITE_S = 5.0f; // "lift off" in launch.wav
constexpr uint16_t SQ_LEDS = 8;     // LEDs on the coupon piece
bool squeeze = false;

Adafruit_NeoPixel strip(MAP_LEDS, DATA_PIN, NEO_GRB + NEO_KHZ800);  // whole chain; flame modes use 0..NUM_LEDS-1

enum Mode { FLAME, LAUNCH, HOLD, CYCLE, BREATHE, COUNT, COUNTRUN };
uint32_t holdColor = 0x22343B;     // last '#' color, for BREATHE
constexpr float BREATH_S = 5.0f, BREATH_FLOOR = 0.35f;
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
  for (uint16_t i = 0; i < MAP_LEDS; i++) {
    float x = LED_X[i], y = LED_Y[i];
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
  strip.show();
}

void setup() {
  Serial.begin(115200);
  strip.begin();
  strip.setBrightness(255);         // scaling is done here, by `cap`
  randomSeed(esp_random());
  for (uint16_t i = 0; i < NUM_LEDS; i++) {
    ph0[i] = random(0, 628) / 100.0f;
    ph1[i] = random(0, 628) / 100.0f;
    spd[i] = 0.7f + random(0, 60) / 100.0f;
  }
}

void loop() {
  while (Serial.available()) {
    char k = tolower(Serial.read());
    if (k == 'f') { mode = FLAME; Serial.println("flame"); }
    else if (k == 'l') { mode = LAUNCH; launchStart = millis(); Serial.println("launch"); }
    else if (k == '#') {               // hold an arbitrary color: '#' + 6 hex digits
      char hex[7] = {0};
      if (Serial.readBytes(hex, 6) == 6) {
        uint32_t c = strtoul(hex, nullptr, 16);
        holdColor = c; cdColor = c;
        mode = HOLD; fillScaled(c >> 16, (c >> 8) & 0xFF, c & 0xFF);
        Serial.printf("HOLD #%s (cap %u)\n", hex, cap);
      }
    }
    else if (k == 'p') { mode = BREATHE; Serial.printf("breathe %06X\n", (unsigned)holdColor); }
    else if (k == 'm') { squeeze = !squeeze; Serial.printf("squeeze %s\n", squeeze ? "on" : "off"); }
    else if (k == 'c') { mode = CYCLE; lastCycle = 0; Serial.println("cycle"); }
    else if (k >= '1' && k <= '3') {
      holdCount = k - '0'; mode = COUNT; drawCount(holdCount, 1);
      Serial.printf("count %u, %s (cap %u)\n", holdCount, STYLE_NAME[cstyle], cap);
    }
    else if (k == 'k') {
      cstyle = CStyle((cstyle + 1) % N_STYLES);
      if (mode == COUNT) drawCount(holdCount, 1);
      Serial.printf("style %s\n", STYLE_NAME[cstyle]);
    }
    else if (k == 'j') { mode = COUNTRUN; countStart = millis(); Serial.printf("countdown, %s\n", STYLE_NAME[cstyle]); }
    else if (k == 'a' || k == 'e') {   // coupon test: fixed warm orange, all or every other
      mode = HOLD;
      strip.clear();
      for (uint16_t i = 0; i < NUM_LEDS; i += (k == 'a' ? 1 : 2))
        strip.setPixelColor(i, strip.Color(255 * cap / 255, 100 * cap / 255, 0));
      strip.show();
      Serial.printf("HOLD orange %s (cap %u)\n", k == 'a' ? "all" : "every other", cap);
    }
    else if (k == '+' || k == '-') {
      cap = constrain(cap + (k == '+' ? 10 : -10), 10, 255);
      Serial.printf("cap %u\n", cap);
    } else {
      for (size_t i = 0; i < N_STEPS; i++)
        if (steps[i].key == k) {
          mode = HOLD; fillScaled(steps[i].r, steps[i].g, steps[i].b);
          Serial.printf("HOLD %s (cap %u)\n", steps[i].name, cap);
        }
    }
  }
  uint32_t now = millis();
  float t = now / 1000.0f;
  if (mode == FLAME) drawFlame(t, 0);
  else if (mode == LAUNCH) {
    // Synced to sounds/firmware/launch.wav (27.0 s): countdown, "lift off" at ~4.7-5.6 s,
    // roar from 8 s, 4 s fade-out ending at 27 s (sounds/README.md).
    constexpr float IGNITE = LAUNCH_IGNITE_S, RAMP = 1.0f, FADE_START = 23.0f, END = 27.0f;
    float lt = (now - launchStart) / 1000.0f, boost;
    if (lt < IGNITE) boost = 0;
    else if (lt < IGNITE + RAMP) boost = (lt - IGNITE) / RAMP;
    else if (lt < FADE_START) boost = 1;
    else if (lt < END) boost = 1 - (lt - FADE_START) / (END - FADE_START);
    else { boost = 0; mode = FLAME; Serial.println("flame"); }
    drawFlame(t, boost);
  } else if (mode == COUNTRUN) {
    // 3, 2, 1 on 1 s beats: a digit / band frame shows for 0.8 s with 0.2 s dark between, so
    // each change reads as new; a pulse flashes and decays. Then the launch from ignition.
    float ct = (now - countStart) / 1000.0f;
    if (ct >= 3.0f) {
      mode = LAUNCH;
      launchStart = now - (uint32_t)(LAUNCH_IGNITE_S * 1000);   // skip the launch's pre-roll
      Serial.println("launch (from ignition)");
    } else {
      uint8_t n = 3 - (uint8_t)ct;
      float tb = ct - floorf(ct);
      float lvl = cstyle == PULSES ? expf(-tb / 0.25f) : (tb < 0.8f ? 1.0f : 0.0f);
      drawCount(n, lvl);
    }
  } else if (mode == BREATHE) {
    strip.clear();                  // the countdown may have lit LEDs past run C
    float w = 0.5f - 0.5f * cosf(2 * PI * t / BREATH_S);   // 0..1, smooth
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
    Serial.printf("cycle %s\n", s.name);
    cycleIdx = (cycleIdx + 1) % N_STEPS;
    lastCycle = now;
  }
  // Resend a held frame every 200 ms, so a dropped or garbled frame (loose ground on the
  // bench) heals itself instead of staying latched until the next key.
  static uint32_t lastHold = 0;
  if ((mode == HOLD || mode == COUNT) && now - lastHold >= 200) { strip.show(); lastHold = now; }
  delay(mode == BREATHE ? 1 : 16);  // ~60 fps; BREATHE runs fast so the dither is invisible
}
