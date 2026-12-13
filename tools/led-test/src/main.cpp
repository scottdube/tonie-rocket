// WS2812B solder-joint and current test.
// Starts in CYCLE mode: red, green, blue, white, off, one second each.
// Send one character over serial (115200) to HOLD a color for a meter reading:
//   r g b w = red, green, blue, white   o = off   c = back to cycling
// Each command prints what is now showing.
#include <Arduino.h>
#include <Adafruit_NeoPixel.h>

constexpr uint8_t DATA_PIN = D2;   // flame data pin on the carrier board
constexpr uint16_t NUM_LEDS = 22;  // run C of the flame; extra count is harmless
constexpr uint8_t BRIGHTNESS = 40; // of 255

Adafruit_NeoPixel strip(NUM_LEDS, DATA_PIN, NEO_GRB + NEO_KHZ800);

struct Step { char key; const char *name; uint8_t r, g, b; };
const Step steps[] = {
  {'r', "red", 255, 0, 0}, {'g', "green", 0, 255, 0}, {'b', "blue", 0, 0, 255},
  {'w', "white", 255, 255, 255}, {'o', "off", 0, 0, 0},
};
constexpr size_t N_STEPS = sizeof(steps) / sizeof(steps[0]);

bool cycling = true;
size_t idx = 0;
uint32_t lastChange = 0;

void show(const Step &s, const char *mode) {
  strip.fill(strip.Color(s.r, s.g, s.b));
  strip.show();
  Serial.printf("%s %s\n", mode, s.name);
}

void setup() {
  Serial.begin(115200);
  strip.begin();
  strip.setBrightness(BRIGHTNESS);
  show(steps[0], "cycle");
  lastChange = millis();
}

void loop() {
  while (Serial.available()) {
    char k = tolower(Serial.read());
    if (k == 'c') { cycling = true; lastChange = 0; continue; }
    for (size_t i = 0; i < N_STEPS; i++) {
      if (steps[i].key == k) { cycling = false; idx = i; show(steps[i], "HOLD"); }
    }
  }
  if (cycling && millis() - lastChange >= 1000) {
    idx = (idx + 1) % N_STEPS;
    show(steps[idx], "cycle");
    lastChange = millis();
  }
}
