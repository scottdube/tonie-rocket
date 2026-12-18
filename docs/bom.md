# Tonie Rocket: bill of materials

Written 2026-12-10. Built at SLN, so "have" means **at SLN** unless it says LRD. Stock read
from InvenTree the same day (name searches: PETG, translucent, clear, filament, WS2812,
heat-set/insert, polyfuse/PTC, buck, arcade, slide switch, toggle, barrel, 5.5, edge trim).
InvenTree part **#1555 / BO-0024** has only the four owned lines (XIAO, amp, speaker, strip);
everything else is here. Its part note (the old shopping list) predates the 9 V supply and the
clear-flame choice. **Prices live in a private costed sheet, not in this public repo** (2026-12-18;
its link is in the private `~/code/docs/projects.md` row). Add a row there for every buy.

## Steel

| Item | Qty | Status |
|---|---|---|
| 14 ga (1.9 mm) mild steel, plate 366 × 945 | 1 sheet | Shop remnant? Not tracked. Plate needs the CrossFire PRO bed (48.25 × 33.3 in); 945 mm = 37.2 in fits the long axis |
| 20 ga mild steel, 5 half-moon shelves 234 × 123.4 flat (2026-12-12); 16 ga + top bracket 177.6 × 115 flat + deck with gantry sides 385 × 162 flat (2026-12-11) | ~0.20 m² | Shop remnant? Not tracked |
| MIG wire / gas | | Shop stock |

## Finish

| Item | Qty | Status |
|---|---|---|
| Self-etching primer, aerosol | 1–2 | Buy |
| 2K urethane aerosol, white (e.g. SprayMax 2K) | 2 | Buy |
| 2K urethane aerosol, red (nose, fins) | 1 | Buy |
| 2K urethane aerosol, black (5 shelves + gantry deck, Scott 2026-12-13) | 1–2 | Buy |
| Silver for the porthole ring | 1 | Buy (or paint pen) |
| Rubber U-channel edge trim for 1.9 mm, dark grey | ~3 m (perimeter not measured) | Buy |

## Prints (Bambu H2D)

| Item | Qty | Status |
|---|---|---|
| PETG clear (Bambu PETG Translucent, Clear): flame shell | 1 kg | Buy. Only black PETG in stock |
| PETG white (PETG HF White, same profile as the black HF): flame backer, deck housing | 1 kg | Buy |
| Launch console: PETG red body + white LAUNCH inlay (H2D second nozzle); raceway + 2 covers; drill jig | | Print. 3MFs `cad/out/launch-*.3mf` (2026-12-12) |

## Electronics

| Item | Qty | Status |
|---|---|---|
| Seeed XIAO ESP32-S3 | 1 | **Have**, SLN B3-R3C4, allocated to BO-0024 |
| MAX98357 I2S amp (#22) | 1 | **Have at SLN** (Scott 2026-12-12): take it from the voice-assistant build. InvenTree still shows #22 only at LRD (RB-04 ×1, F1-R2C6 ×2) |
| Speaker: **Dayton DMA45-4** (#52), **chosen by Scott 2026-12-12** in place of the 3 W 8 Ω ~40 mm (#185) | 1 | **Ordered 2026-12-12** for the rocket (Amazon; InvenTree's "last ordered 2026-04-13" is the voice-assistant one). Dayton spec sheet 295-580: 4 Ω, Re 3.7 Ω, 10 W RMS, 82 dB @ 2.83 V/1 m, Fs 151 Hz, 150–20 kHz, Vas 0.085 L. **Square 46 × 46 frame, 4 × Ø3.3 holes on a Ø50.2 circle, body Ø40.0, 26.1 deep behind the flange. The drawing's 3.0 is NOT the flange: it is a ring round the cone standing 3.0 proud of the flange's front face, Ø36 (both measured by Scott 12-18)** (Scott spotted it 12-18; TRAPS). Bell Floor v4 (12-18) seats it on a raised collar with M3 inserts from the top (`cad/README.md`, BellFloor); the v34 46.6 pocket is gone. On the MAX98357A at 5 V a 4 Ω load gets more power than 8 Ω and draws about 0.8 A on peaks, so **check the 5 V buck rating** |
| WS2812B strip (#328 is the 144/m) | ~20–40 LEDs | **Buy**, 0 in stock. Density depends on the diffusion coupon: 60/m vs 144/m |
| **24 mm illuminated push button, 5 V LED, with micro switch** (Fayelume, 5 pcs) | 1 (+4 spare) | **BOUGHT** by Scott, Amazon, 2026-12-12, $10.59 for 5. Console hole Ø24.2. **Dimmed in firmware** (Scott 2026-12-12: "we'll need to dim this button's light"): PWM from a XIAO pin through the N-MOSFET below, LED fed from the 5 V rail; soft glow idle, full on press, follows Off/Quiet/Loud. Measure its LED current and whether the 5 V LED has its own resistor before wiring |
| **Sound switch, Off / Quiet / Loud** | 1 | **Buy**. Spec says SP3T slide; panel-mount ones are scarce. Equivalent: a mini toggle **ON-OFF-ON** (SPDT, center off): center = Off, ends = Quiet / Loud, two GPIOs. **InvenTree re-read 2026-12-18:** the only center-off maintained toggle is **#1481 C&K 7105 SPDT ON-OFF-ON** (4, PC pins, keyed bushing), and it is at **LRD** (F1-R4C3), not SLN; the 12-10 check missed it. At SLN: no 3-position slide (the only slide, #700, is a 2-position SparkFun PCB switch); #824 KNLN is ON-OFF-(ON) momentary (no); #744 C&K ON-ON, #745 momentary, #743/#825 SPST. Unread: #746 ALCO MTL-106D locking (B3-R1C5) and #742 blue sub-mini (B3-R1C4) have no throw pattern recorded: look at them before buying **On the bench 2026-12-18 (photo):** a C&K 7101 (ON-ON, no center) and a momentary marked **MOM / OFF / MOM, 3 A 250 VAC / 5 A 125 VAC**, no maker mark: (ON)-OFF-(ON), springs back to center off. Proposed: use the momentary, Off/Quiet/Loud latched in firmware (flick up = louder, down = quieter, chirp at the new level, saved in flash); same J9/D3/D4 wiring. **Decided 2026-12-18 (Scott: "Yeah"): the momentary, state restored from flash at power-up.** Both have tab lock washers. **Momentary bushing measured 0.227" (5.77 mm, Scott, calipers):** reads as an M6 thread, so panel hole Ø6.4 (a 1/4" drill). The bell floor's 10 × 4 slide slot + 2 × Ø2.2 does not fit it |
| 9 V 3 A wall supply, center +, UL listed; **plug size does not matter** (Scott 2026-12-17: the 9 V 3 A ones come 5.5 × 2.5): its cord ends on the carrier's 9 V terminal, and the Toniebox is fed by the #1201 5.5 × 2.1 pigtail off the board, never by this plug | 1 | **Ordered 2026-12-17** (Scott), 5.5 × 2.5 |
| Upward 5.5 × 2.1 barrel plug in the deck's Ø52 boss (the deck replaces my grandson's base) | 1 | **Have**: male plug pigtails #1201 (16, SLN B0-R1C3). The Toniebox takes 2.1 (gauged 2026-12-10), not the 2.5 the listings said |
| Barrel jack / splitter in the deck box | 1 | Have 5.5 × 2.1 panel jacks (#1263); match whatever the supply is. A 5.5 × 2.5 plug will not go into a 2.1 jack, and a 2.1 plug in a 2.5 jack is loose and intermittent, so with a 2.5 supply: cut the plug off and land the cord on the 9 V terminal, or use a 2.5 female pigtail |
| 9 → 5 V buck (LM2596 module, #28) | 1 | **Have**, SLN A3-R7C2 (13). InvenTree (read 2026-12-12) records Vin 3–40 V, Vout 1.5–35 V by trimpot, no current rating. Scott read one board 2026-12-12: chip **LM2596S-ADJ** (standard 40 V part), inductor **470 = 47 µH**, no current printed; the listing rates it **3 A** (Scott). The LM2596 chip is a 3 A part, and these boards usually manage about 2 A without a heatsink. Worst case on 5 V at launch: LEDs ≤1 A (firmware cap) + amp ~0.8 A at full volume into the 4 Ω Dayton + XIAO ~0.1 A ≈ 1.9 A, for the ~5 s cue: inside the buck. One module in that drawer came off a project with its trimpot moved: **set 5.0 V on a meter before wiring.** Measure the real draw once the board is wired |
| LAUNCH backlight: white LED 2 × 5 × 7 mm diffused rectangular (#760) | 3 | **Have**, SLN B3-R2C2 (75). In the printed hood behind the letters, wired in parallel with the button's LED (same MOSFET, so the sign follows the button: Scott 2026-12-12, no separate control) |
| 150 Ω resistor, one per backlight LED (5 V; #760 **measured 2.70 V at 18 mA**, Scott's bench supply 2026-12-12 → ~15 mA each) | 3 | Check the resistor kit |
| Fuse F1, 9 V side (was "resettable, 5 V side") | 1 | **Bought 2026-12-12:** uxcell T2A 250 V slow-blow square micro fuse, radial, 10 pc. Not resettable. Sits ahead of the buck on the carrier |
| N-MOSFET for the button LED | 1 | **Have**: AO3400A SOT-23 (#872, SLN RB-12, 20) or 2N7002 (#871, RB-12, 50); both SMD. Through-hole fallback: 2N3904 TO-92 + 1 k base resistor (#641, kit in L2-D4), plenty for a ~20 mA LED |
| Hookup wire, JST/Dupont connectors | | Shop stock |

## Hardware

| Item | Qty | Status |
|---|---|---|
| M4 heat-set insert, M4 × 8.1 (#861): flame tab, Ø5.6 × 9 holes | 2 | **Have**, SLN AT-D1 |
| M4 button-head screw, through the plate into the tab | 2 | **Have**: M4 × 10 button head SS (#995, SLN B1-R2C3, 90): 1.9 plate + 8.1 into the insert, hole is 9 deep. M4 × 8 (#994) also fits |
| M4 × 10 button head, shelves and deck bolted to the plate (3 per shelf × 5 + 2 on the deck; the deck's third fastener is the stud screw; fifth shelf 2026-12-12) | 17 | **Have**: #995 (SLN B1-R2C3, 90; same as the flame screws, 19 in all) |
| M4 nylon-insert lock nut, wall side of the plate | 17 | **Buy** (none in InvenTree 2026-12-11; order list #15, Scott). Fallback on hand: plain M4 hex nut #990 (SLN B1-R2C1, 76) + blue threadlocker |
| #8 × 2½" pan head wood screw, deck flange + plate into the stud at (0, 69) | 1 | Check stock (½" drywall assumed) |
| Spacer Ø14 × 14, Ø5 bore, behind the plate at (0, 69) so the stud screw doesn't bow the plate | 1 | Print (PETG) |
| M3 heat-set insert, M3 × 5.7 (#858): shell bosses, Ø4.0 × 6 holes | 3 | **Have**, SLN AT-D1 |
| M3 screw, counterbored, backer to shell | 3 | **Buy M3 × 8** (pan or socket head, head under Ø6.5 × 3.5). Stock starts at M3 × 10 pan head (#983, SLN B1, 100): 2.5 mm under the counterbore + 10 = 7.5 into a 6 mm hole, bottoms out. Or grind 2 mm off three M3 × 10 |
| M3 heat-set insert, M3 × 5.7 (#858): bell (4 deck ears, 4 board posts, 3 floor bosses), Ø4.0 holes | 11 | **Have**, SLN AT-D1 (check the count covers 3 + 11 = 14) |
| M3 heat-set insert, M3 × 5.7 (#858): speaker collar on the Bell Floor (v4, 12-18), Ø4.0 × 7 holes | 4 | **Have**, SLN AT-D1 (insert total now 20) |
| M3 pan or button head, down through the speaker flange into the collar inserts | 4 | Check stock: length = flange thickness (measure) + 5–6, so M3 × 6 or × 8; replaces the M3 × 8 + nut from below |
| M3 × 8 button head, down through the steel deck into the bell | 4 | Buy or check stock (1.9 deck + 5.7 insert) |
| M3 × 8 flat (countersunk) head, bell floor into the floor bosses | 3 | Buy or check stock (90° countersink Ø6.5) |
| M3 × 6 pan head, perfboard onto the bell posts | 4 | Buy or check stock |
| M3 × 8 pan head + M3 nut, speaker frame to the bell floor (head under the floor, nut on the flange: 1.5 floor + 3 flange) | 4 | Buy or check stock (#983 is M3 × 10: also fits) |
| M3 heat-set insert, M3 × 5.7 (#858): launch console cover bosses, Ø4.0 × 7 holes | 2 | **Have**, SLN AT-D1 (brings the M3 insert total to 16) |
| M3 × 8 flat (countersunk) head, launch console bottom cover into the bosses | 2 | Buy or check stock (same as the bell floor screws: 5 in all) |
| M3 × 12 button head, raceway + gantry + console pad (head inside the raceway, driver through the Ø6.4 access holes) | 2 | Buy or check stock |
| M3 hex nut, captured in the console pad's hex pockets | 2 | **Plain M3 nuts (Scott 12-18: no nylocks on hand).** 5.5 AF like a nylock, ~2.4 thick vs ~4, so the screw tip runs ~1.6 further toward the CRT carrier. Blue threadlocker on the screw in place of the nylon |
| Perfboard 40 × 60 | 1 | Check stock |
| ~~5.5 × 2.1 male barrel plug, long barrel~~ | 0 | **Not needed** (Scott, 2026-12-13): the #1201 pigtail's barrel is the same length as the OEM base's pin, so its molding sits flush with the boss top |
| Wall screws for the top bracket (into the stud) | 2 | Keyhole heads Ø10, slots 5 wide: a #10 / M5 pan or washer head under 10 mm, shank under 5 mm |
| Deck screw through the deck flange into the stud | 1 | Length set by the standoff + stud |
| SnapToggle BB (#1050), only if the studs don't line up | 2–3 | **Have**, 17 at SLN/Triage, not claimed |

## Not ours to buy

Toniebox and charger base: my grandson's. His original 9 V adapter becomes the spare.
