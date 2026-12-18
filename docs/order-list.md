# Tonie Rocket: order list (2026-12-10)

Everything marked Buy in `bom.md`, written as search lines for an Amazon list. Claude could not
make the list or read prices: amazon.com is refused "due to safety restrictions" in both the
built-in browser and Claude in Chrome (2026-12-10). No prices verified. Nothing bought.

**Order first** (the diffusion coupon waits on these):
1. Bambu Lab PETG Translucent, Clear, 1 kg (or any clear PETG 1.75 mm)
2. WS2812B strip, 5 V, **144 LEDs/m, 1 m, IP30** (not waterproof), white PCB

**Rest of the build:**
3. Bambu Lab PETG HF, White, 1 kg
4. ~~60 mm arcade button~~ **BOUGHT 2026-12-12 (Scott):** Fayelume 24 mm 5 V LED illuminated push button, 5 pcs, $10.59
5. ~~Mini toggle ON-OFF-ON, SPDT, center off, 6 mm (1/4") bushing~~ **Not needed (2026-12-18):** a MOM-OFF-MOM toggle on hand, latched in firmware (`docs/bom.md`)
6. **ORDERED 2026-12-17.** 9 V 3 A wall supply, center positive, UL listed; 5.5 × 2.5 is fine (only the Toniebox pigtail must be 2.1, `docs/bom.md`)
7. ~~Fuse~~ **BOUGHT 2026-12-12 (Scott):** uxcell 10 pc square micro fuse, **T2A 250 V slow-blow**, radial leads (392/TR5-style, same family as stock #494). This is F1, on the 9 V side ahead of the buck. Not resettable: a blown one is desoldered and replaced. (A 1.1 A PTC was in the carrier doc; no radial PTC arrives in time, and 2 A slow-blow is what was ordered.)
   Was 1.5 A; raised 2026-12-12 (Scott) because the launch peak on 5 V is ~1.9 A with the Dayton.
8. ~~MAX98357A I2S amp breakout~~ **not needed (2026-12-12):** Scott has one at SLN from the voice-assistant build
9. ~~Speaker 3 W 8 Ω ~40 mm~~ **not needed (2026-12-12):** using Scott's Dayton DMA45-4
10. Self-etching primer aerosol, ×2
11. SprayMax 2K gloss, white ×2, red ×1, black ×1–2 (shelves + deck black, Scott 2026-12-13) (2K colors may only come from SprayMax dealers)
12. Silver oil-based paint pen (porthole ring)
13. Rubber U-channel edge trim for 1.5–2 mm sheet, ~3 m, black/dark grey

14. M3 × 8 screws, pan or socket head, ×3 (small pack). Stock starts at M3 × 10, which
    bottoms out in the shell's insert holes.
15. M4 × 0.7 nylon-insert lock nuts (nylock), zinc or stainless, ×17 (a 25 pack; 17 since the fifth shelf, 2026-12-12).
    For the shelf and deck bolts (2026-12-11); InvenTree has none, only plain M4 hex nuts.

16. M3 × 12 button head ×2 and M3 nylock ×2 (launch console, 2026-12-12), unless in stock.

17. **Light sensor for auto dim (optional, 2026-12-15):** BTFO "2pcs VEML7700 Ambient Light Sensors
    Module", **$8.99 for 2** (Scott's screenshot of the live listing, 12-15; Prime, sold by PARKTION).
    Adafruit 4162-style board (pins VIN, GND, 3Vo, SCL, SDA; silk misprinted "UEML 7700"). Not bought
    as of 12-15. **Arrived 2026-12-17** (Scott; PO-0332). Power VIN from 3.3 V, not 5 V (see `firmware-kickoff.md`).

Checked in InvenTree 2026-12-10, no need to buy: MOSFET (AO3400A / 2N7002), M4 × 10 button heads.
