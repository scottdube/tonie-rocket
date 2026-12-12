# Bench wiring

## LAUNCH backlight mockup (`launch-mockup-wiring.svg`, 2026-12-12)

This is for the printed mockup (Fusion doc `Tonie Rocket LAU Mockup`; test list in `cad/README.md`).
- 3 × white #760 LEDs, each with its own 150 Ω resistor, fed from the XIAO's 5V pin (laptop USB).
- **Stage A:** jumper LED− to GND for steady full brightness.
- **Stage B:** a 2N3904 (1 kΩ base resistor) from D1 (GPIO2) replaces the jumper, to find how dim the sign
  can go and still read as lit. The carrier board does this same switching with an AO3400A.

Stage B sketch (Arduino-ESP32 core 3.x). It fades up and down and prints the duty, so the lowest
value that still reads as lit can be noted:

```cpp
const int PIN = D1;                 // GPIO2
void setup() { Serial.begin(115200); ledcAttach(PIN, 5000, 8); }
void loop() {
  for (int d = 0; d <= 255; d += 5) { ledcWrite(PIN, d); Serial.println(d); delay(150); }
  for (int d = 255; d >= 0; d -= 5) { ledcWrite(PIN, d); Serial.println(d); delay(150); }
}
```

Record the lowest duty that still reads as lit (dim room and daylight) in `cad/README.md` next to the test.
