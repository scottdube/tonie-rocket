// LAUNCH console bench test, XIAO ESP32-S3. Run it before the console is sealed (docs/console-test.md).
//   D0 = CRT button (#748 wired NO: C -> GND, NO -> D0; INPUT_PULLUP, pressed = LOW)
//   D1 = console WS2812B data: CRT strip (2 or 3 px) first, then the LAUNCH backlight (5 px)
//   D6 = SDA, D7 = SCL: VEML7700 at 0x10 (the breakout has its own pull-ups)
//
// On boot: I2C bus clear + scan, sensor ID check, one walk down the chain, then CONSOLE mode.
// Works with no serial monitor: in CONSOLE mode the CRT glows green, the backlight follows the room
// light (cover the binder with a hand: it dims), and a press runs a 3 s launch flash.
//
// Serial keys (115200):
//   a = CONSOLE mode (start): CRT green 40/255, backlight dimmed by the sensor, a press = launch flash;
//       prints lux, backlight level and button once a second
//   w = walk: one pixel steps down the chain (400 ms); serial names each one. CRT pixels green, LAUNCH
//       white, past the end red. Count the CRT pixels here, then set 2 or 3.
//   2 / 3 = CRT strip has 2 or 3 pixels (default 3)
//   r g b = every pixel one channel (a dead channel = a bad 5V, GND or data joint)
//   W = every pixel white at the cap (heaviest load)
//   o = off   + / - = brightness cap up / down by 10 (walk and holds)
//   In CONSOLE mode + / - set the LAUNCH backlight by hand instead (steps 120 80 60 40 30 20 15 10 6 3);
//   A = back to the sensor's level. For judging light leaking round the sign at lower levels.
//   x = cross-talk: lux with all LEDs off vs all white at the cap. Once sealed it should barely move.
//   i = scan I2C and look for the sensor again
//   ? = help
#include <Arduino.h>
#include <Wire.h>
#include <Adafruit_NeoPixel.h>

constexpr uint8_t BTN_PIN = D0, DATA_PIN = D1, SDA_PIN = D6, SCL_PIN = D7;
constexpr uint8_t LAUNCH_PX = 5;          // backlight, cut to 5 (Scott 2026-12-17)
constexpr uint8_t MAX_PX = 12;            // room past the end, so an uncut pixel shows up in the walk
constexpr uint8_t CRT_GREEN = 40;         // the 12-16 diffusion test: a glow, not a spot
constexpr uint8_t VEML = 0x10;

Adafruit_NeoPixel strip(MAX_PX, DATA_PIN, NEO_GRB + NEO_KHZ800);
uint8_t crtPx = 3;
uint8_t cap = 60;                         // 8 px all white at 60 is ~0.12 A: fine off USB

enum Mode { CONSOLE, WALK, HOLD, OFF } mode = CONSOLE;
uint8_t holdR, holdG, holdB;
uint8_t walkI = 0;
bool bootWalk = true;
uint32_t lastStep = 0, lastPrint = 0, lastShow = 0;

// ---------- button ----------
bool btnDown = false, btnRaw = false;
uint32_t btnChangedAt = 0, btnDownAt = 0, presses = 0;
uint32_t launchUntil = 0;
int16_t manualBl = -1;                   // CONSOLE mode: -1 = follow the sensor, else a fixed level
const uint8_t BL_STEPS[] = {120, 80, 60, 40, 30, 20, 15, 10, 6, 3};
constexpr uint8_t N_BL = sizeof(BL_STEPS);

// ---------- VEML7700 ----------
// ALS_CONF (reg 0): gain bits 12:11 (00 x1, 01 x2, 10 x1/8, 11 x1/4), IT bits 9:6 (0000 = 100 ms,
// 0011 = 800 ms), bit 0 = shut down. Resolution 0.0036 lx/count at x2 / 800 ms, scaled from there
// (Vishay app note; the older datasheet says 0.0042: lux here is good to ~15 %, plenty for dimming).
struct Range { uint16_t conf; float gain; uint16_t itMs; const char *name; };
const Range RANGES[] = {
  {(0b10 << 11) | (0b0000 << 6), 0.125f, 100, "x1/8 100ms"},   // bright rooms, daylight
  {(0b00 << 11) | (0b0000 << 6), 1.0f,   100, "x1 100ms"},
  {(0b01 << 11) | (0b0000 << 6), 2.0f,   100, "x2 100ms"},
  {(0b01 << 11) | (0b0011 << 6), 2.0f,   800, "x2 800ms"},     // a dark bedroom
};
constexpr uint8_t N_RANGES = sizeof(RANGES) / sizeof(RANGES[0]);
bool sensorOk = false;
uint8_t range = 1;
uint32_t nextRead = 0;
bool discardNext = true;
uint16_t raw = 0;
float lux = -1, heldLux = -1;

bool vemlWrite(uint8_t reg, uint16_t v) {
  Wire.beginTransmission(VEML);
  Wire.write(reg); Wire.write(v & 0xFF); Wire.write(v >> 8);
  return Wire.endTransmission() == 0;
}

bool vemlRead(uint8_t reg, uint16_t &v) {
  Wire.beginTransmission(VEML);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(VEML, (uint8_t)2) != 2) return false;
  v = Wire.read(); v |= Wire.read() << 8;
  return true;
}

float resolution(uint8_t r) { return 0.0036f * (800.0f / RANGES[r].itMs) * (2.0f / RANGES[r].gain); }

void setRange(uint8_t r) {
  range = r;
  if (!vemlWrite(0x00, RANGES[r].conf)) { sensorOk = false; Serial.println("! sensor stopped answering"); return; }
  discardNext = true;                     // the first reading after a change spans both settings
  nextRead = millis() + RANGES[r].itMs + 20;
}

// SDA/SCL are the S3's UART0 pins: the ROM prints on TX (= SDA) at boot, which can leave the sensor
// mid-byte. Clock SCL nine times and send a STOP before Wire takes the pins.
void busClear() {
  pinMode(SDA_PIN, INPUT_PULLUP);
  pinMode(SCL_PIN, OUTPUT_OPEN_DRAIN);
  digitalWrite(SCL_PIN, HIGH);
  for (int i = 0; i < 9; i++) {
    digitalWrite(SCL_PIN, LOW); delayMicroseconds(5);
    digitalWrite(SCL_PIN, HIGH); delayMicroseconds(5);
  }
  pinMode(SDA_PIN, OUTPUT_OPEN_DRAIN);
  digitalWrite(SDA_PIN, LOW); delayMicroseconds(5);
  digitalWrite(SDA_PIN, HIGH); delayMicroseconds(5);   // STOP: SDA rises while SCL is high
  pinMode(SDA_PIN, INPUT); pinMode(SCL_PIN, INPUT);
}

void findSensor() {
  Serial.print("I2C scan (SDA D6, SCL D7):");
  int found = 0;
  for (uint8_t a = 1; a < 127; a++) {
    Wire.beginTransmission(a);
    if (Wire.endTransmission() == 0) { Serial.printf(" 0x%02X", a); found++; }
  }
  Serial.println(found ? "" : " nothing");
  uint16_t id = 0;
  sensorOk = vemlRead(0x07, id) && (id & 0xFF) == 0x81;
  if (sensorOk) {
    Serial.printf("VEML7700 OK (ID 0x%04X)\n", id);
    setRange(1);
  } else if (found) {
    Serial.printf("! something answers but not a VEML7700 at 0x10 (ID read 0x%04X)\n", id);
  } else {
    Serial.println("! no VEML7700: check VIN, GND, SDA -> D6, SCL -> D7 (SDA/SCL swapped is the usual one)."
                   " The rest of the test runs without it.");
  }
}

// Non-blocking: read once per integration time, step the range to keep the count in the middle.
void pollSensor() {
  if (!sensorOk || millis() < nextRead) return;
  uint16_t v;
  if (!vemlRead(0x04, v)) { sensorOk = false; Serial.println("! sensor stopped answering (press i to retry)"); return; }
  nextRead = millis() + RANGES[range].itMs + 20;
  if (discardNext) { discardNext = false; return; }
  raw = v;
  float l = raw * resolution(range);
  if (RANGES[range].gain < 1.0f)          // low-gain non-linearity above ~1000 lx (Vishay's correction)
    l = (((6.0135e-13f * l - 9.3924e-9f) * l + 8.1488e-5f) * l + 1.0023f) * l;
  lux = l;
  if (raw > 40000 && range > 0) setRange(range - 1);
  else if (raw < 200 && range < N_RANGES - 1) setRange(range + 1);
}

float readLuxSettled() {                  // blocking, for the cross-talk test only
  uint32_t until = millis() + 2 * (RANGES[range].itMs + 20) + 50;
  while (millis() < until) { pollSensor(); delay(5); }
  // two fresh readings in a row: wait for one more
  float before = lux; uint32_t t = millis() + RANGES[range].itMs + 60;
  while (millis() < t) { pollSensor(); delay(5); }
  return lux >= 0 ? lux : before;
}

// ---------- LEDs ----------
// Test dimming curve only (the real one is not designed): 0.3 lx -> 6/255, 300 lx and up -> 120/255,
// straight on a log scale. No sensor: a fixed 60.
uint8_t backlightLevel(float l) {
  if (l < 0) return 60;
  float t = (log10f(max(l, 0.3f)) - log10f(0.3f)) / (log10f(300.0f) - log10f(0.3f));
  t = constrain(t, 0.0f, 1.0f);
  return (uint8_t)(6 + t * (120 - 6));
}

uint8_t chainLen() { return crtPx + LAUNCH_PX; }

void paintAll(uint8_t r, uint8_t g, uint8_t b) {
  for (uint8_t i = 0; i < MAX_PX; i++) strip.setPixelColor(i, r, g, b);
}

void paintConsole() {
  strip.clear();
  uint32_t now = millis();
  bool launching = now < launchUntil;
  uint8_t crt = CRT_GREEN, bl = manualBl >= 0 ? manualBl : backlightLevel(launching ? heldLux : lux);
  if (launching) {                        // flash: CRT pulses 4 Hz, backlight full
    crt = ((now / 125) & 1) ? 255 : CRT_GREEN;
    bl = 255;
  }
  for (uint8_t i = 0; i < crtPx; i++) strip.setPixelColor(i, 0, crt, 0);
  for (uint8_t i = crtPx; i < chainLen(); i++) strip.setPixelColor(i, bl, bl, bl);
}

void describePixel(uint8_t i) {
  if (i < crtPx) Serial.printf("pixel %u = CRT %u of %u (green)\n", i + 1, i + 1, crtPx);
  else if (i < chainLen()) Serial.printf("pixel %u = LAUNCH %u of %u (white)\n", i + 1, i - crtPx + 1, LAUNCH_PX);
  else Serial.printf("pixel %u = past the end (red): lit means an extra pixel on the strip\n", i + 1);
}

void paintWalk() {
  strip.clear();
  if (walkI < crtPx) strip.setPixelColor(walkI, 0, cap, 0);
  else if (walkI < chainLen()) strip.setPixelColor(walkI, cap, cap, cap);
  else strip.setPixelColor(walkI, cap, 0, 0);
}

// ---------- serial ----------
void help() {
  Serial.println("\nLAUNCH console test. Keys: a console | w walk | 2 3 CRT pixels | r g b W hold | o off |"
                 " + - cap | x cross-talk | i sensor scan | ? help");
  Serial.printf("chain: CRT %u + LAUNCH %u = %u px, cap %u, sensor %s\n", crtPx, LAUNCH_PX, chainLen(), cap,
                sensorOk ? "OK" : "missing");
}

void crossTalk() {
  if (!sensorOk) { Serial.println("! no sensor"); return; }
  Serial.println("cross-talk: LEDs off ...");
  strip.clear(); strip.show();
  float off = readLuxSettled();
  Serial.printf("  off %.2f lx; all white at cap %u ...\n", off, cap);
  paintAll(cap, cap, cap); strip.show();
  float on = readLuxSettled();
  strip.clear(); strip.show();
  float d = on - off;
  Serial.printf("  on %.2f lx: the LEDs add %.2f lx (%.0f %%). Sealed console: should be ~0. Open on the bench it"
                " will move.\n", on, d, off > 0.01f ? 100.0f * d / off : 0.0f);
}

// dir +1 = dimmer, -1 = brighter, through BL_STEPS; starts from the level showing now
void stepBl(int dir) {
  int cur = manualBl >= 0 ? manualBl : backlightLevel(lux);
  int next = dir > 0 ? BL_STEPS[N_BL - 1] : BL_STEPS[0];
  if (dir > 0) { for (uint8_t i = 0; i < N_BL; i++) if (BL_STEPS[i] < cur) { next = BL_STEPS[i]; break; } }   // next dimmer
  else { for (int i = N_BL - 1; i >= 0; i--) if (BL_STEPS[i] > cur) { next = BL_STEPS[i]; break; } }       // next brighter
  manualBl = next;
  Serial.printf("backlight held at %d/255 (A = back to the sensor)\n", manualBl);
}

void handleKey(char c) {
  switch (c) {
    case 'a': mode = CONSOLE; Serial.println("CONSOLE mode"); break;
    case 'w': mode = WALK; walkI = 0; lastStep = 0; Serial.println("walk"); break;
    case '2': case '3': crtPx = c - '0'; Serial.printf("CRT strip = %u px, chain %u\n", crtPx, chainLen()); break;
    case 'r': mode = HOLD; holdR = cap; holdG = holdB = 0; Serial.println("red"); break;
    case 'g': mode = HOLD; holdG = cap; holdR = holdB = 0; Serial.println("green"); break;
    case 'b': mode = HOLD; holdB = cap; holdR = holdG = 0; Serial.println("blue"); break;
    case 'W': mode = HOLD; holdR = holdG = holdB = cap; Serial.println("white"); break;
    case 'o': mode = OFF; Serial.println("off"); break;
    case '+': if (mode == CONSOLE) { stepBl(-1); break; }
              cap = min(255, cap + 10); Serial.printf("cap %u\n", cap);
              if (mode == HOLD) { if (holdR) holdR = cap; if (holdG) holdG = cap; if (holdB) holdB = cap; } break;
    case '-': if (mode == CONSOLE) { stepBl(+1); break; }
              cap = max(10, cap - 10); Serial.printf("cap %u\n", cap);
              if (mode == HOLD) { if (holdR) holdR = cap; if (holdG) holdG = cap; if (holdB) holdB = cap; } break;
    case 'A': manualBl = -1; Serial.println("backlight follows the sensor"); break;
    case 'x': crossTalk(); break;
    case 'i': findSensor(); break;
    case '?': help(); break;
    default: break;
  }
}

// ---------- main ----------
void setup() {
  pinMode(BTN_PIN, INPUT_PULLUP);
  strip.begin(); strip.clear(); strip.show();
  Serial.begin(115200);
  uint32_t t0 = millis();
  while (!Serial && millis() - t0 < 3000) delay(10);   // give the monitor a moment, never hang without it
  busClear();
  Wire.begin(SDA_PIN, SCL_PIN, 100000);
  Serial.println("\n=== LAUNCH console test ===");
  findSensor();
  btnRaw = btnDown = digitalRead(BTN_PIN) == LOW;
  if (btnDown)
    Serial.println("! button reads PRESSED at boot: wired to NC, or BTN shorted to GND (it is wired NO)");
  else
    Serial.println("button reads up at boot (good)");
  help();
  Serial.println("boot walk: watch each pixel light in turn");
  mode = WALK;
}

void loop() {
  uint32_t now = millis();
  while (Serial.available()) handleKey(Serial.read());

  // button, 25 ms debounce
  bool r = digitalRead(BTN_PIN) == LOW;
  if (r != btnRaw) { btnRaw = r; btnChangedAt = now; }
  if (btnRaw != btnDown && now - btnChangedAt > 25) {
    btnDown = btnRaw;
    if (btnDown) {
      presses++; btnDownAt = now;
      Serial.printf("PRESS #%lu\n", (unsigned long)presses);
      if (mode == CONSOLE && now >= launchUntil) { heldLux = lux; launchUntil = now + 3000; }  // hold the dim level
    } else {
      Serial.printf("release (held %lu ms)\n", (unsigned long)(now - btnDownAt));
    }
  }

  if (now >= launchUntil) pollSensor();   // the real firmware ignores the sensor during a launch too

  switch (mode) {
    case CONSOLE: paintConsole(); break;
    case WALK:
      if (now - lastStep >= 400) {
        lastStep = now;
        if (walkI >= MAX_PX) {
          walkI = 0;
          if (bootWalk) { bootWalk = false; mode = CONSOLE; Serial.println("CONSOLE mode (press the button)"); break; }
        }
        describePixel(walkI);
        paintWalk();
        walkI++;
      }
      break;
    case HOLD: strip.clear(); for (uint8_t i = 0; i < chainLen(); i++) strip.setPixelColor(i, holdR, holdG, holdB); break;
    case OFF: strip.clear(); break;
  }
  if (now - lastShow >= 20) { lastShow = now; strip.show(); }

  if (mode == CONSOLE && now - lastPrint >= 1000) {
    lastPrint = now;
    if (sensorOk && lux >= 0)
      Serial.printf("lux %8.2f (raw %5u, %s)  backlight %3u/255%s  button %s  presses %lu\n", lux, raw,
                    RANGES[range].name, manualBl >= 0 ? manualBl : backlightLevel(now < launchUntil ? heldLux : lux),
                    now < launchUntil ? " LAUNCH (lux held)" : "", btnDown ? "DOWN" : "up", (unsigned long)presses);
    else
      Serial.printf("lux  --  (%s)  backlight %3u/255  button %s  presses %lu\n",
                    sensorOk ? "waiting" : "no sensor", backlightLevel(-1), btnDown ? "DOWN" : "up",
                    (unsigned long)presses);
  }
}
