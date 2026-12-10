# Measurements (calipers on the real thing)

| What | Value | Date | Notes |
|---|---|---|---|
| Toniebox (v1) W × D × H | | | spec assumed 120 cube |
| Charger base W × D × H | | | Photo 2026-12-10 `docs/reference/toniebox-charger-base.jpg` (identity only, no scale): round, two steps (wide flange disc + smaller raised disc), contact pin at the center, cord **hardwired**, leaving the side of the lower disc through a molded strain relief. Need: flange Ø + thickness, raised disc Ø + height, strain-relief width, cord length, and what is on the cord's far end (plug or socket, 2.1 or 2.5 pin). **Barrel OD 5.5 mm (Scott, 2026-12-10)**; the cord's other end is the 110 V wall wart (Scott, same day). The adapter photo shows its cord hardwired into the wall wart (molded strain relief), and the base photo shows the base cord hardwired too, so the 5.5 barrel must be a **joint between the two cords** (reading of the photos, not seen). Open: which side has the plug, and the pin size (gauge the plug's hole) |
| Charger base pin: OD / ID / height above seat | | | |
| Base continuity: cord barrel center ↔ pin center | | | Ω; anything but ~0 = keep the base |
| Base continuity: cord barrel sleeve ↔ pin sleeve | | | Ω |
| Adapter label: V / A / polarity | **9.0 V DC, 1.5 A, center-positive** | 2026-12-09 | photo `docs/reference/adapter-label.jpg`. tonies "Toy Transformer", model DYS819-090150W-1, P/N DYS819-090150-20326, UL E515166, date code 2421. Polarity read from the zoomed symbol: ⊖ on the outer C, ⊕ on the center dot. **Gate (9 V, center +, ≥1 A) PASSES.** |
| Tonie figure: tallest H | | | |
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
