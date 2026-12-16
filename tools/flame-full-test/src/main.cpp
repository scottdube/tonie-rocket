// Full-flame test, XIAO ESP32-S3, data on D2: all 8 runs wired, chain L1 L2 L3 R1 R2 R3 C T.
// Same keys as tools/flame-left-test (which passed on the left side 2026-12-15), for the whole flame.
// The runs and their counts come from led_map.h (generated from cad/flame/led_map.csv):
// L1 17, L2 16, L3 8, R1 17, R2 16, R3 8, C 22, T 3 = 107 since 2026-12-16 (R1 and R2 trimmed;
// R2's count came from this test's first run: its 17th yellow landed on R3's first LED).
// A run counted wrong: fix it with the keys below, and every run after it lines up again.
//
// Serial keys (115200):
//   s = segments (starts here): each run its own color, its FIRST LED white (where data enters and
//       which way it runs). A wrong count shows as the colors and the white LED shifting into the next run.
//   n = next run alone: only that run lit, first LED white, LAST LED dim white (count it)
//   w = walk: one LED steps down the chain, 150 ms each; serial prints index, run and LED in run.
//       Where the walk vanishes is the bad joint (that LED's DIN or the one before's DOUT).
//   f = flame (the classic idle flicker, painted from the real LED positions)
//   r g b = hold red, green, blue (one channel each: a dead channel = a bad 5V, GND or data joint)
//   W = hold white (heaviest load: watch the far LEDs for yellowing = voltage drop)
//   o = off   + / - = brightness cap up / down by 10   ? = help
//   1..8 = pick a run, then [ / ] = one LED fewer / more in it (fixes a miscount without a reflash;
//       put the real count into cad/flame/strip_layout.py TRIM afterwards)
#include <Arduino.h>
#include <Adafruit_NeoPixel.h>
#include "led_map.h"

constexpr uint8_t DATA_PIN = D2;
constexpr uint16_t MAX_LEDS = MAP_LEDS + 8;   // room for a run longer than the map says

// Colors per run, in RUNS order (L1 L2 L3 R1 R2 R3 C T); first LED of each is white.
const uint8_t COLOR[MAP_RUNS][3] = {{255, 0, 0}, {0, 255, 0}, {0, 0, 255}, {0, 255, 255},
                                    {255, 255, 0}, {140, 0, 255}, {255, 90, 0}, {255, 0, 120}};
const char *COLOR_NAME[MAP_RUNS] = {"red", "green", "blue", "cyan", "yellow", "purple", "amber", "pink"};

uint16_t runN[MAP_RUNS];             // LEDs in each run on the bench (starts at the map's counts)
uint16_t nLeds = 0;
uint16_t mapIdx[MAX_LEDS];           // chain index -> index in led_map.h (for the flame positions)
uint8_t runOf[MAX_LEDS];
uint16_t posInRun[MAX_LEDS];

Adafruit_NeoPixel strip(MAX_LEDS, DATA_PIN, NEO_GRB + NEO_KHZ800);

// Cap 40 of 255: 108 LEDs all white is ~1 A, one color ~0.35 A. More than a USB port gives:
// feed the flame's 5V from the bench supply (limit well above 1 A), XIAO on USB for data only.
uint8_t cap = 40;
enum Mode { SEGMENTS, SINGLE, WALK, FLAME, HOLD, OFF } mode = SEGMENTS;
uint8_t holdR, holdG, holdB;
uint8_t pick = 0, single = 0;
uint16_t walkI = 0;
uint32_t lastStep = 0;
float ph0[MAX_LEDS], ph1[MAX_LEDS], spd[MAX_LEDS];

void buildChain() {
  nLeds = 0;
  for (uint8_t k = 0; k < MAP_RUNS; k++)
    for (uint16_t j = 0; j < runN[k] && nLeds < MAX_LEDS; j++) {
      mapIdx[nLeds] = RUNS[k].start + min<uint16_t>(j, RUNS[k].n - 1);   // extra LEDs reuse the last position
      runOf[nLeds] = k; posInRun[nLeds] = j; nLeds++;
    }
  strip.clear(); strip.show();
  Serial.printf("chain %u LEDs:", nLeds);
  for (uint8_t k = 0; k < MAP_RUNS; k++)
    Serial.printf(" %s %u%s", RUNS[k].name, runN[k], runN[k] != RUNS[k].n ? "*" : "");
  Serial.println(nLeds != MAP_LEDS ? "   (* = differs from led_map.csv)" : "");
}

uint32_t scaled(uint8_t r, uint8_t g, uint8_t b, float a = 1.0f) {
  float s = cap / 255.0f * a;
  return strip.Color(r * s, g * s, b * s);
}

void drawSegments() {
  strip.clear();
  for (uint16_t i = 0; i < nLeds; i++) {
    const uint8_t *c = COLOR[runOf[i]];
    strip.setPixelColor(i, posInRun[i] == 0 ? scaled(255, 255, 255) : scaled(c[0], c[1], c[2]));
  }
  strip.show();
}

void drawSingle() {
  strip.clear();
  const uint8_t *c = COLOR[single];
  for (uint16_t i = 0; i < nLeds; i++) {
    if (runOf[i] != single) continue;
    uint32_t px = posInRun[i] == 0 ? scaled(255, 255, 255)
                : posInRun[i] == runN[single] - 1 ? scaled(255, 255, 255, 0.25f)
                : scaled(c[0], c[1], c[2]);
    strip.setPixelColor(i, px);
  }
  strip.show();
}

void drawHold(uint8_t r, uint8_t g, uint8_t b) {
  strip.clear();
  strip.fill(scaled(r, g, b), 0, nLeds);
  strip.show();
}

void stepWalk() {
  if (walkI >= nLeds) walkI = 0;
  strip.clear();
  const uint8_t *c = COLOR[runOf[walkI]];
  strip.setPixelColor(walkI, scaled(c[0], c[1], c[2]));
  if (walkI > 0) strip.setPixelColor(walkI - 1, scaled(c[0], c[1], c[2], 0.15f));   // short tail
  strip.show();
  Serial.printf("  %3u  %s %u of %u\n", walkI, RUNS[runOf[walkI]].name, posInRun[walkI] + 1, runN[runOf[walkI]]);
  walkI = (walkI + 1) % nLeds;
  if (walkI == 0) Serial.println("-- walk wraps --");
}

// Same heat ramp and flicker as tools/flame-left-test; distance = how far below the plate.
constexpr float FLAME_LEN = 273.5f;
void heatColor(float h, float &r, float &g, float &b) {
  h = constrain(h, 0.0f, 1.2f);
  if (h < 0.35f)      { r = 255 * h / 0.35f; g = 0; b = 0; }
  else if (h < 0.75f) { r = 255; g = 150 * (h - 0.35f) / 0.4f; b = 0; }
  else                { r = 255; g = 150 + 90 * min(1.0f, (h - 0.75f) / 0.45f);
                        b = 90 * max(0.0f, (h - 0.9f) / 0.3f); }
}
void drawFlame(float t) {
  strip.clear();
  float lvl = cap / 255.0f * 0.55f * 2.2f;
  for (uint16_t i = 0; i < nLeds; i++) {
    float d = -LED_Y[mapIdx[i]] / FLAME_LEN;
    float lick = 0.5f + 0.5f * sinf(t * 3.1f * spd[i] + ph0[i] - d * 9) * sinf(t * 1.7f + ph1[i]);
    float h = (1.15f - d / 0.8f) * (0.75f + 0.35f * lick);
    if (h < 0.05f) h = 0;
    float r, g, b;
    heatColor(h, r, g, b);
    float a = min(1.0f, min(1.0f, h * 1.1f) * lvl);
    strip.setPixelColor(i, strip.Color(r * a, g * a, b * a));
  }
  strip.show();
}

void help() {
  Serial.println("\nFull flame test: s segments, n next run alone, w walk, f flame, r g b W hold, o off,"
                 " +/- cap, 1..8 pick run then [ ] count, ? help");
  Serial.print("Segments:");
  for (uint8_t k = 0; k < MAP_RUNS; k++) Serial.printf(" %s %s,", RUNS[k].name, COLOR_NAME[k]);
  Serial.println(" first LED of each run white.");
  Serial.printf("cap %u\n", cap);
}

void redraw() {
  switch (mode) {
    case SEGMENTS: drawSegments(); break;
    case SINGLE:   drawSingle(); break;
    case HOLD:     drawHold(holdR, holdG, holdB); break;
    case OFF:      strip.clear(); strip.show(); break;
    default: break;                  // WALK and FLAME redraw themselves in loop()
  }
}

void setup() {
  Serial.begin(115200);
  strip.begin();
  for (uint8_t k = 0; k < MAP_RUNS; k++) runN[k] = RUNS[k].n;
  for (uint16_t i = 0; i < MAX_LEDS; i++) {
    ph0[i] = random(0, 628) / 100.0f; ph1[i] = random(0, 628) / 100.0f; spd[i] = 0.7f + random(0, 60) / 100.0f;
  }
  delay(1500);                       // let USB serial come up
  buildChain();
  help();
  redraw();
}

void loop() {
  while (Serial.available()) {
    char c = Serial.read();
    switch (c) {
      case 's': mode = SEGMENTS; Serial.println("segments"); break;
      case 'n': if (mode == SINGLE) single = (single + 1) % MAP_RUNS; mode = SINGLE;
                Serial.printf("run %s alone, %u LEDs (first white, last dim white)\n", RUNS[single].name, runN[single]); break;
      case 'w': mode = WALK; walkI = 0; Serial.println("walk:"); break;
      case 'f': mode = FLAME; Serial.println("flame"); break;
      case 'r': mode = HOLD; holdR = 255; holdG = 0; holdB = 0; Serial.println("red"); break;
      case 'g': mode = HOLD; holdR = 0; holdG = 255; holdB = 0; Serial.println("green"); break;
      case 'b': mode = HOLD; holdR = 0; holdG = 0; holdB = 255; Serial.println("blue"); break;
      case 'W': mode = HOLD; holdR = holdG = holdB = 255; Serial.println("white (heaviest load)"); break;
      case 'o': mode = OFF; Serial.println("off"); break;
      case '+': cap = min(255, cap + 10); Serial.printf("cap %u\n", cap); break;
      case '-': cap = max(10, cap - 10); Serial.printf("cap %u\n", cap); break;
      case '1': case '2': case '3': case '4': case '5': case '6': case '7': case '8':
        pick = c - '1'; Serial.printf("picked %s (%u LEDs): [ fewer, ] more\n", RUNS[pick].name, runN[pick]); break;
      case '[': if (runN[pick] > 1) runN[pick]--; buildChain(); break;
      case ']': if (nLeds < MAX_LEDS) runN[pick]++; buildChain(); break;
      case '?': help(); break;
      default: continue;
    }
    redraw();
  }
  uint32_t now = millis();
  if (mode == WALK && now - lastStep >= 150) { lastStep = now; stepWalk(); }
  if (mode == FLAME && now - lastStep >= 20) { lastStep = now; drawFlame(now / 1000.0f); }
  // Resend a still picture every 200 ms: drawn once, it stayed dark when the flame's 5V came up after
  // the XIAO (2026-12-16: segments dark at boot, the flame fine because it redraws every frame).
  static uint32_t lastHold = 0;
  if ((mode == SEGMENTS || mode == SINGLE || mode == HOLD) && now - lastHold >= 200) { lastHold = now; redraw(); }
}
