# Bench wiring

## LAUNCH console (`console-wiring.svg` / `.png`, 2026-12-17)

Wiring and assembly order for the console as of Launch Button v38 (CRT button, WS2812B strips, binder
sensor) on the mill carrier. Scott: very tight inside, so the order matters; one 5 V wire shared by the
LEDs and the light sensor.

- **6 wires up the raceway** (BTN, DIN, GND, +5V from J7; SDA, SCL from J10), 26 AWG; J10 GND unused.
- **No splices:** GND lands on the switch's C lug and a jumper goes from C to the CRT strip; the sensor's
  +5V and GND are taken off the backlight strip's free OUT end (the last pixel's DO stays empty).
- **The sensor's 5 V is not settled.** `carrier-board.md` says 3V3 only, from the listing (pull-ups on VIN
  would put 5 V on the ESP32's I2C pins). Check the real board first: VIN at 5 V, nothing on SDA/SCL, meter
  SDA to GND. ~3.3 V = share 5 V as drawn; ~5 V = a 7th wire from J10 3V3 to VIN and no strip tap.
- **Backlight hood (Scott, 2026-12-17; hood v38):** wire the strip, stick it by its own tape to the inside of
  the hood's back wall, LEDs toward the letters, leads straight back off the pads into the open corner bays
  (never bent at the pad), dry fit, then glue the hood behind LAUNCH; hot glue or caulk in the bays if light
  leaks. (The first version of this step laid the strip in a window in the hood's top; that hood is gone.) Rejected: gluing the empty hood first and
  fitting the strip inside the console (my first draft): the back-corner clearance would only show up after
  the glue, and the strip goes in blind.
- **Bench test before sealing:** `docs/console-test.md` (sketch `tools/console-test`).
- **Order rule:** the harness is soldered and tested before the CRT stack goes in, and the sensor leads go
  up the Ø5 hole before the carrier can hide it. The order comes from the CAD notes, not a dry fit; the
  carrier's install path into the console is still unmeasured.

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
