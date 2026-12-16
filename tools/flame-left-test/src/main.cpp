// Partial-flame test, XIAO ESP32-S3, data on D2: the LEFT side and the CENTRE wired, the right not.
//
// Why a separate sketch: in the finished flame the chain is L1 L2 L3 R1 R2 R3 C T (109 LEDs), and
// C is fed from R3's end through the bus board. With R1-R3 not wired, data leaving L3 comes back
// up the channel to pad L3<, which the board joins (copper T1) to R1's top pad and stops there.
// So C gets nothing unless you JUMP it:
//
//   JUMPER (temporary): R1's top data pad (x -19.3, top row, right of centre seen from the front)
//   -> pad C (x -0.3, row C, just right of the feed pad F). About 19 mm. Take it OFF before R1's
//   data wire goes onto that R1 pad.
//
// With the jumper the chain is L1(17) L2(16) L3(8) C(22) T(3) = 66 LEDs, indices 0..65 here;
// positions come from the full map (C and T start at RUNS[6], RUNS[7] in led_map.h).
// No jumper? Key x switches to "C fed alone": move the feed data wire from pad F to pad C, and the
// chain is C(22) T(3) only. The left side then stays dark (it gets no data).
//
// Serial keys (115200):
//   s = segments: each run its own color, its FIRST LED white (shows where data enters and which way)
//   w = walk: one LED steps down the chain, 150 ms each; serial prints index, run and LED in run.
//       Where the walk vanishes is the bad joint (that LED's DIN or the one before's DOUT).
//   f = flame (the classic idle flicker, painted from the real LED positions)
//   r g b = hold red, green, blue (one color channel each: a dead channel = a bad data or 5V joint)
//   W = hold white (heaviest load: watch the far LEDs for yellowing = voltage drop)
//   o = off   + / - = brightness cap up / down by 10   x = toggle jumpered / C-alone   ? = help
#include <Arduino.h>
#include <Adafruit_NeoPixel.h>
#include "led_map.h"

constexpr uint8_t DATA_PIN = D2;

struct Run { const char *name; uint16_t mapStart, n; uint8_t r, g, b; };
// mapStart = index of the run's first LED in led_map.h (chain L1 L2 L3 R1 R2 R3 C T).
const Run JUMPERED[] = {{"L1", 0, 17, 255, 0, 0}, {"L2", 17, 16, 0, 255, 0}, {"L3", 33, 8, 0, 0, 255},
                        {"C", RUNS[6].start, 22, 255, 160, 0}, {"T", RUNS[7].start, 3, 255, 0, 255}};
const Run C_ALONE[] = {{"C", RUNS[6].start, 22, 255, 160, 0}, {"T", RUNS[7].start, 3, 255, 0, 255}};
constexpr uint16_t MAX_LEDS = 66;

bool cAlone = false;
const Run *runs = JUMPERED;
uint8_t nRuns = 5;
uint16_t nLeds = 66;
uint16_t mapIdx[MAX_LEDS];          // chain index here -> index in led_map.h
uint8_t runOf[MAX_LEDS], posInRun[MAX_LEDS];

Adafruit_NeoPixel strip(MAX_LEDS, DATA_PIN, NEO_GRB + NEO_KHZ800);

// Default cap 40 of 255: 66 LEDs all white at 40 is ~0.6 A; one color ~0.2 A. A USB port is
// good for ~0.5 A, so keep W short on USB power or feed the 5V from a bench supply.
uint8_t cap = 40;
enum Mode { SEGMENTS, WALK, FLAME, HOLD, OFF } mode = SEGMENTS;
uint8_t holdR, holdG, holdB;
uint16_t walkI = 0;
uint32_t lastStep = 0;
float ph0[MAX_LEDS], ph1[MAX_LEDS], spd[MAX_LEDS];

void buildChain() {
  runs = cAlone ? C_ALONE : JUMPERED;
  nRuns = cAlone ? 2 : 5;
  nLeds = 0;
  for (uint8_t k = 0; k < nRuns; k++)
    for (uint16_t j = 0; j < runs[k].n; j++) {
      mapIdx[nLeds] = runs[k].mapStart + j; runOf[nLeds] = k; posInRun[nLeds] = j; nLeds++;
    }
  strip.clear(); strip.show();      // blank all 66 so nothing stale stays lit past the chain
  Serial.printf("chain: %s, %u LEDs:", cAlone ? "C fed alone (feed data on pad C)" : "jumpered (R1 pad -> C pad)", nLeds);
  for (uint8_t k = 0; k < nRuns; k++) Serial.printf(" %s %u", runs[k].name, runs[k].n);
  Serial.println();
}

uint32_t scaled(uint8_t r, uint8_t g, uint8_t b, float a = 1.0f) {
  float s = cap / 255.0f * a;
  return strip.Color(r * s, g * s, b * s);
}

void drawSegments() {
  strip.clear();
  for (uint16_t i = 0; i < nLeds; i++) {
    const Run &R = runs[runOf[i]];
    strip.setPixelColor(i, posInRun[i] == 0 ? scaled(255, 255, 255) : scaled(R.r, R.g, R.b));
  }
  strip.show();
}

void drawHold(uint8_t r, uint8_t g, uint8_t b) {
  strip.clear();
  strip.fill(scaled(r, g, b), 0, nLeds);
  strip.show();
}

void stepWalk() {
  strip.clear();
  const Run &R = runs[runOf[walkI]];
  strip.setPixelColor(walkI, scaled(R.r, R.g, R.b));
  if (walkI > 0) strip.setPixelColor(walkI - 1, scaled(R.r, R.g, R.b, 0.15f));   // short tail
  strip.show();
  Serial.printf("  %2u  %s %u of %u\n", walkI, R.name, posInRun[walkI] + 1, R.n);
  walkI = (walkI + 1) % nLeds;
  if (walkI == 0) Serial.println("-- walk wraps --");
}

// Same heat ramp and flicker as tools/led-test's classic look; distance = how far below the plate.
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
  float lvl = cap / 255.0f * 0.55f * 2.2f;   // at cap 40 = tools/led-test's idle level at its cap 90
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
  Serial.println("\nPartial flame test: s segments, w walk, f flame, r g b W hold, o off, "
                 "+/- cap, x jumpered/C-alone, ? help");
  Serial.println("Segments: L1 red, L2 green, L3 blue, C amber, T magenta; first LED of each run white.");
  Serial.printf("cap %u\n", cap);
}

void redraw() {
  switch (mode) {
    case SEGMENTS: drawSegments(); break;
    case HOLD:     drawHold(holdR, holdG, holdB); break;
    case OFF:      strip.clear(); strip.show(); break;
    default: break;                  // WALK and FLAME redraw themselves in loop()
  }
}

void setup() {
  Serial.begin(115200);
  strip.begin();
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
      case 'w': mode = WALK; walkI = 0; Serial.println("walk:"); break;
      case 'f': mode = FLAME; Serial.println("flame"); break;
      case 'r': mode = HOLD; holdR = 255; holdG = 0; holdB = 0; Serial.println("red"); break;
      case 'g': mode = HOLD; holdR = 0; holdG = 255; holdB = 0; Serial.println("green"); break;
      case 'b': mode = HOLD; holdR = 0; holdG = 0; holdB = 255; Serial.println("blue"); break;
      case 'W': mode = HOLD; holdR = holdG = holdB = 255; Serial.println("white (heaviest load)"); break;
      case 'o': mode = OFF; Serial.println("off"); break;
      case '+': cap = min(255, cap + 10); Serial.printf("cap %u\n", cap); break;
      case '-': cap = max(10, cap - 10); Serial.printf("cap %u\n", cap); break;
      case 'x': cAlone = !cAlone; buildChain(); break;
      case '?': help(); break;
      default: continue;
    }
    redraw();
  }
  uint32_t now = millis();
  if (mode == WALK && now - lastStep >= 150) { lastStep = now; stepWalk(); }
  if (mode == FLAME && now - lastStep >= 20) { lastStep = now; drawFlame(now / 1000.0f); }
}
