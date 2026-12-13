// WS2812B solder-joint test. Lights NUM_LEDS LEDs one color at a time.
// A good joint: every color shows cleanly. Red only / green only missing, or
// flicker when the wire is wiggled, points at the DIN or a power joint.
#include <Arduino.h>
#include <Adafruit_NeoPixel.h>

constexpr uint8_t DATA_PIN = D2;   // flame data pin on the carrier board
constexpr uint16_t NUM_LEDS = 22;  // run C of the flame; extra count is harmless
constexpr uint8_t BRIGHTNESS = 40; // of 255: plenty to see, ~10 mA a color per LED

Adafruit_NeoPixel strip(NUM_LEDS, DATA_PIN, NEO_GRB + NEO_KHZ800);

struct Step { const char *name; uint8_t r, g, b; };
const Step steps[] = {
  {"red", 255, 0, 0}, {"green", 0, 255, 0}, {"blue", 0, 0, 255},
  {"white", 255, 255, 255}, {"off", 0, 0, 0},
};

void setup() {
  Serial.begin(115200);
  strip.begin();
  strip.setBrightness(BRIGHTNESS);
  strip.clear();
  strip.show();
}

void loop() {
  for (const Step &s : steps) {
    strip.fill(strip.Color(s.r, s.g, s.b));
    strip.show();
    Serial.println(s.name);
    delay(1000);
  }
}
