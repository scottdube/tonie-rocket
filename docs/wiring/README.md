# Bench wiring

## LAUNCH console (`console-wiring.svg` / `.png`, 2026-12-17)

**Before the CRT carrier goes in: press the 2 M3 nylocks into the mount pad's hex pockets (drop of glue).**
The carrier covers one pocket once installed (Scott, 12-17; `docs/TRAPS.md`).

Wiring and assembly order for the console as of Launch Button v38 (CRT button, WS2812B strips, binder
sensor) on the mill carrier. Scott: very tight inside, so the order matters; one 5 V wire shared by the
LEDs and the light sensor.

- **7 wires up the raceway** (BTN, DIN, GND, +5V from J7; SDA, SCL, 3V3 from J10), 26 AWG; J10 GND unused.
  SCL is white (Scott 12-17, no purple left).
- **No splices:** GND lands on the switch's C lug and a jumper goes from C to the CRT strip; the sensor's
  +5V and GND are taken off the backlight strip's free OUT end (the last pixel's DO stays empty).
- **The sensor runs on 3V3 (measured, Scott 2026-12-17):** with VIN at 5 V and nothing on SDA/SCL, SDA read
  almost 5 V to GND and 1.6 V to the board's 3Vo pin, so its pull-ups go to VIN, as the listing suggested.
  So VIN comes from J10 3V3 on a 7th wire; the backlight's +5V OUT pad stays empty and only the GND tap is
  used. VIN is the board's regulator INPUT, so 3.3 V there backfeeds nothing; never put anything on 3Vo
  (the regulator's output), which is what would backfeed it (Scott's concern).
  **Why "3.3 or 5 V" boards still need 3V3 here** (checked 2026-12-17 against Adafruit's VEML7700 guide,
  learn.adafruit.com/adafruit-veml7700, the design this board copies): the board has a regulator and a
  level shifter, and Adafruit says to give VIN the same voltage as the microcontroller's logic (5 V for an
  Uno, 3V for a Feather). The host-side pull-ups go to VIN, which is how a 5 V micro gets 5 V logic. So
  "3.3 or 5 V" means VIN = the host's logic level, not a jumper. Adafruit's board has no voltage jumper.
  This BTFO board (16.35 × 16.72) is not Adafruit's layout (25.4 × 17.8) and has no paperwork of its own,
  but it behaved the same way on the meter, and has no jumpers (Scott looked, 12-17).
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
