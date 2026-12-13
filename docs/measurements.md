# Measurements (calipers on the real thing)

| What | Value | Date | Notes |
|---|---|---|---|
| Toniebox (v1) W × D × H | **[vendor] 4.7 in cube (≈119 mm), ≈21 oz (≈595 g)** | 2026-12-11 | tonies factsheet pasted by Scott; vendor-stated, not calipered. Matches the spec's 120 cube assumption |
| Charger base W × D × H | raised boss **Ø52 mm** (Scott, 2026-12-10), **boss height 16.2 mm** above the flange (Scott, 2026-12-11); **flange Ø90 × 10 mm high** (Scott, 2026-12-11, photo `toniebox-charger-base-side.jpg`). Base overall 26.2 mm, plug top ~36.8 above the table | 2026-12-10 | Photos `toniebox-charger-base.jpg`, `toniebox-base-and-adapter-ruler.jpg` (ruler is below the base, so perspective makes photo scaling read the boss ~58: use calipers, not the photo). Round, two steps: wide flange disc + Ø52 boss. **The center contact is a 5.5 mm barrel PLUG pointing up** into the Toniebox (that is the "5.5 mm barrel"). Cord hardwired at the base and hardwired into the wall wart: **base + cord + wall wart are one piece, no connector between** (corrects the 'joint between two cords' reading of f76979c, which was wrong). Plug 5.5 × 2.1, 10.55 high: see the pin row. Boss height above the flange: **16.2 mm** (Scott, 2026-12-11; the 2026-12-10 estimate was ~20). The deck boss must not be taller than the box's recess, so model it as a parameter and check before printing |
| Charger base pin: OD / ID / height above seat | OD **5.5 mm**, ID **2.1** (0.090" gauge no-go); **10.55 mm** plug height above the boss top (Scott, confirmed) | 2026-12-10 | Scott. It is a barrel plug pointing up; ID = gauge its center hole |
| Base continuity: cord barrel center ↔ pin center | | | Ω; anything but ~0 = keep the base |
| Base continuity: cord barrel sleeve ↔ pin sleeve | | | Ω |
| Adapter label: V / A / polarity | **9.0 V DC, 1.5 A, center-positive** | 2026-12-09 | photo `docs/reference/adapter-label.jpg`. tonies "Toy Transformer", model DYS819-090150W-1, P/N DYS819-090150-20326, UL E515166, date code 2421. Polarity read from the zoomed symbol: ⊖ on the outer C, ⊕ on the center dot. **Gate (9 V, center +, ≥1 A) PASSES.** |
| Tonie figure: tallest H | **[vendor] "2 to 3 inches" (51–76 mm)** | 2026-12-11 | tonies factsheet; the bay math assumes ~80, so 76 fits. Caliper the tallest of my grandson's ~20 |
| Tonie figure: base diameter | | | |
| Tonie count today | | | |
| Wall: stud center from room corner / outlet | | | |

## Power budget (from the label)

The adapter gives 1.5 A in total, and the Toniebox and the rocket share it. The plan caps the rocket at
<1 A at 9 V (bench test, Task 6). That leaves ≥0.5 A for the Toniebox only if the
box charges at ≤0.5 A at 9 V. **The Toniebox's own charging draw has not been measured.**
Measure it with an inline USB/barrel meter while it charges from flat. If box + rocket at peak would exceed
1.5 A, lower `FLAME_MAX_BRIGHTNESS` (or the Loud gain) until it fits. A worn-out adapter
would otherwise sag during a Loud launch while the box charges.

## Flame run C lit on the bench (2026-12-13)

Run C soldered into the backer (19 of its 22 LEDs; the last 3 not yet wired), driven by
`tools/led-test` on a XIAO ESP32-S3: D2 → 330–470 Ω → DIN, strip on the bench supply at
4.6 V / 0.5 A limit, grounds common, XIAO on USB only. **Scott: all colors cycle** (red,
green, blue, white). 4.6 V because the XIAO's 3.3 V data is marginal against WS2812B
V_IH = 0.7 × VDD at 5.0 V; the board's AHCT125 buffer removes that. **Supply current, 19 LEDs at brightness 40/255, 4.6 V (Scott's reading): 60 mA
(lowest single color) to 125 mA (white).** That is 6.6 mA per LED on white at 40/255. Scaled
linearly to 255 it would be ~42 mA per LED, so ~4.7 A for all 111 on full white: an extrapolation,
not a measurement. The reading includes the LEDs' idle draw, which was not measured (the "off"
step's current would give it). Firmware caps brightness well below that anyway.
