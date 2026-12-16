#!/usr/bin/env python3
"""Generate the tonie-rocket carrier board schematic as a KiCad 10 project.

Usage:
    python3 gen_sch.py [outdir]              # default: ./carrier       (V1, JLCPCB 2-layer)
    python3 gen_sch.py carrier-mill --mill   # single-sided milled variant (same circuit:
                                             # U1 = 74AHCT125N DIP-14, sockets on 1.78 pads,
                                             # JP1 = a 2-pin header instead of a solder jumper)

Pattern from ~/code/deskhack/kicad/gen_sch.py: symbol definitions are lifted
from the installed KiCad libraries and embedded in the .kicad_sch, so the file
opens standalone. Every pin gets a short stub and a net label (no long wires),
so connectivity is exactly the NETS written here and ERC checks it.

Source of truth for what is on the board: ../docs/carrier-board.md
(decisions of 2026-12-12: LM2596 module on headers, 1.1 A PTC on the 9 V side,
3.5 mm screw terminals, XIAO + amp on sockets, Toniebox split on the board).
"""
import math
import os
import sys
import uuid as uuidlib

import sexp

HERE = os.path.dirname(os.path.abspath(__file__))

LIB = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols"
NS = uuidlib.UUID("7a1e5c00-0000-4000-8000-746f6e696521")
SHEET = "7a1e5c00-0000-4000-8000-000000000001"
MILL = "--mill" in sys.argv
PROJECT = "carrier-mill" if MILL else "carrier"

_n = [0]


def uid():
    """Deterministic UUIDs so regenerating gives a clean diff."""
    _n[0] += 1
    return str(uuidlib.uuid5(NS, str(_n[0])))


# ---------------------------------------------------------------- symbols

_cache = {}


def libsym(lib, name):
    if (lib, name) not in _cache:
        tree = sexp.parse(open(f"{LIB}/{lib}.kicad_sym").read())
        for s in sexp.find(tree, "symbol"):
            if s[1] == f'"{name}"':
                if sexp.find(s, "extends"):
                    raise ValueError(f"{lib}:{name} is a derived symbol; use its parent")
                _cache[(lib, name)] = s
                break
        else:
            raise KeyError(f"{lib}:{name}")
    return _cache[(lib, name)]


def pins_of(lib, name, unit=None):
    """{number: (x, y, angle)} in symbol space. Angle points from the
    connection point toward the body, as KiCad stores it.  unit: only that unit's
    pins (sub-symbols are NAME_<unit>_<style>; unit 0 is common to all units)."""
    out = {}
    for sub in sexp.find(libsym(lib, name), "symbol"):
        if unit is not None and sub[1].strip('"').split("_")[-2] not in ("0", str(unit)):
            continue
        for p in sexp.find(sub, "pin"):
            at = sexp.first(p, "at")
            num = sexp.first(p, "number")[1].strip('"')
            out[num] = (float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0)
    if not out and name != "MountingHole":
        raise ValueError(f"{lib}:{name} has no pins")
    return out


def xform(px, py, x, y, rot, mirror):
    """Symbol-space vector -> sheet offset (sheet Y runs down)."""
    if mirror == "y":
        px = -px
    if rot == 0:
        dx, dy = px, -py
    elif rot == 90:   # KiCad rotates CCW on screen; verified by netlist export
        dx, dy = -py, -px
    elif rot == 180:
        dx, dy = -px, py
    elif rot == 270:
        dx, dy = py, px
    else:
        raise ValueError(rot)
    return dx, dy


# ---------------------------------------------------------------- emitters

items = []
used = {}
GRID = 2.54


def snap(v):
    return round(round(v / 1.27) * 1.27, 4)


class Part:
    def __init__(self, ref, pins):
        self.ref = ref
        self.pins = pins  # num -> ((x, y), (ox, oy)) sheet point + outward unit


def comp(lib, name, ref, value, x, y, rot=0, mirror=None, footprint="",
         ref_off=(0, -5.08), val_off=(0, 5.08), fields=(), unit=None):
    used[(lib, name)] = True
    raw = pins_of(lib, name, unit)
    body = [f'\t(symbol\n\t\t(lib_id "{lib}:{name}")\n\t\t(at {x} {y} {rot})']
    if mirror:
        body.append(f"\t\t(mirror {mirror})")
    body.append(
        f"\t\t(unit {unit or 1})\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n"
        f"\t\t(on_board yes)\n\t\t(dnp no)\n\t\t(uuid \"{uid()}\")"
    )
    props = [
        ("Reference", ref, ref_off, False),
        ("Value", value, val_off, False),
        ("Footprint", footprint, (0, 0), True),
        ("Datasheet", "~", (0, 0), True),
    ] + [(k, v, (0, 0), True) for k, v in fields]
    for pname, pval, off, hide in props:
        h = "\n\t\t\t\t(hide yes)" if hide else ""
        body.append(
            f'\t\t(property "{pname}" "{pval}"\n'
            f"\t\t\t(at {round(x + off[0], 4)} {round(y + off[1], 4)} {rot if rot in (90, 270) else 0})\n"
            f"\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n"
            f"\t\t\t\t){h}\n\t\t\t)\n\t\t)"
        )
    for num in sorted(raw, key=lambda s: (len(s), s)):
        body.append(f'\t\t(pin "{num}"\n\t\t\t(uuid "{uid()}")\n\t\t)')
    body.append(
        f'\t\t(instances\n\t\t\t(project "{PROJECT}"\n\t\t\t\t(path "/{SHEET}"\n'
        f'\t\t\t\t\t(reference "{ref}")\n\t\t\t\t\t(unit {unit or 1})\n'
        f"\t\t\t\t)\n\t\t\t)\n\t\t)"
    )
    body.append("\t)")
    items.append("\n".join(body))
    pins = {}
    for num, (px, py, ang) in raw.items():
        dx, dy = xform(px, py, x, y, rot, mirror)
        pt = (round(x + dx, 4), round(y + dy, 4))
        # outward = opposite of the body-ward angle
        ux, uy = math.cos(math.radians(ang + 180)), math.sin(math.radians(ang + 180))
        ox, oy = xform(ux, uy, 0, 0, rot, mirror)
        pins[num] = (pt, (round(ox), round(oy)))
    return Part(ref, pins)


def wire(a, b):
    items.append(
        f"\t(wire\n\t\t(pts\n\t\t\t(xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})\n"
        f"\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n"
        f'\t\t(uuid "{uid()}")\n\t)'
    )


def label(text, at, out):
    """Net label at a stub end; text runs away from the part."""
    ox, oy = out
    if ox > 0:
        rot, just = 0, "left bottom"
    elif ox < 0:
        rot, just = 0, "right bottom"
    elif oy < 0:
        rot, just = 90, "left bottom"
    else:
        rot, just = 270, "right bottom"
    items.append(
        f'\t(label "{text}"\n\t\t(at {at[0]} {at[1]} {rot})\n\t\t(effects\n'
        f"\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n"
        f"\t\t\t(justify {just})\n\t\t)\n"
        f'\t\t(uuid "{uid()}")\n\t)'
    )


def noconn(at):
    items.append(f'\t(no_connect\n\t\t(at {at[0]} {at[1]})\n\t\t(uuid "{uid()}")\n\t)')


def note(text, at, size=1.27):
    esc = text.replace('"', "'").replace("\n", "\\n")
    items.append(
        f'\t(text "{esc}"\n\t\t(exclude_from_sim no)\n'
        f"\t\t(at {at[0]} {at[1]} 0)\n\t\t(effects\n\t\t\t(font\n"
        f"\t\t\t\t(size {size} {size})\n\t\t\t)\n\t\t\t(justify left top)\n"
        f'\t\t)\n\t\t(uuid "{uid()}")\n\t)'
    )


NETS = {}  # net -> list of "REF.pin", for the printed netlist check


def tie(part, pin, net, stub=GRID * 2):
    """Stub out from a pin and label it. net=None -> no-connect flag."""
    pt, (ox, oy) = part.pins[pin]
    if net is None:
        noconn(pt)
        return
    end = (round(pt[0] + ox * stub, 4), round(pt[1] + oy * stub, 4))
    wire(pt, end)
    label(net, end, (ox, oy))
    NETS.setdefault(net, []).append(f"{part.ref}.{pin}")


# ---------------------------------------------------------------- footprints

TB = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_PT-1,5-{n}-3.5-H_1x0{n}_P3.50mm_Horizontal"
R0805 = "Resistor_SMD:R_0805_2012Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
if MILL:
    # milled board: THT from SLN stock (EAONE 1/4 W kit, BOJACK ceramics).  On one copper
    # layer a 10.16 mm resistor is also a free crossing: copper passes between its pads.
    R0805 = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal"
    C0805 = "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm"
SOCK7 = ("carrier:PinSocket_1x07_P2.54mm_Vertical_Pad1.78" if MILL   # milled: 1.78 pads
         else "Connector_PinSocket_2.54mm:PinSocket_1x07_P2.54mm_Vertical")
HDR2 = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal"   # mill JP1: unfitted 0R position under the XIAO (a header would hit the module above it)


def terminal(ref, value, x, y, n, nets):
    j = comp("Connector_Generic", f"Conn_01x0{n}", ref, value, x, y,
             mirror="y", footprint=TB.format(n=n),
             ref_off=(0, -2.54 * (n // 2) - 5.08), val_off=(0, 2.54 * n + 2.54))
    for i, net in enumerate(nets, 1):
        tie(j, str(i), net)
    return j


def resistor(ref, value, x, y, a, b, rot=90, fp=R0805):
    offs = ((0, -2.54), (0, 2.54)) if rot == 90 else ((2.54, -1.27), (2.54, 1.27))
    r = comp("Device", "R", ref, value, x, y, rot=rot, footprint=fp,
             ref_off=offs[0], val_off=offs[1])
    tie(r, "1", a)
    tie(r, "2", b)
    return r


def cap(ref, value, x, y, a, b, polar=False, fp=C0805):
    c = comp("Device", "C_Polarized" if polar else "C", ref, value, x, y,
             footprint=fp, ref_off=(3.81, -1.27), val_off=(3.81, 1.27))
    tie(c, "1", a)
    tie(c, "2", b)
    return c


_flags = [0]


def flag(x, y, net):
    _flags[0] += 1
    f = comp("power", "PWR_FLAG", f"#FLG0{_flags[0]}",
             "PWR_FLAG", x, y, ref_off=(0, -6), val_off=(0, -3.81))
    pt, _ = f.pins["1"]
    end = (pt[0], round(pt[1] + GRID * 2, 4))
    wire(pt, end)
    label(net, end, (0, 1))
    NETS.setdefault(net, []).append("PWR_FLAG")


# ---------------------------------------------------------------- circuit

def build():
    note("TONIE ROCKET CARRIER BOARD  (round, hangs face-down under the bell on 4 x M3 posts, 56 x 36)\n"
         "Decisions 2026-12-12 (docs/carrier-board.md): XIAO ESP32-S3 + MAX98357A + LM2596 buck all\n"
         "plug in (sockets / headers) so each can be swapped. 9 V in; the Toniebox leg is NOT fused;\n"
         "the rocket side has a 1.1 A PTC ahead of the buck. Wires land on 3.5 mm screw terminals.\n"
         "Speaker wires go to the amp breakout's own terminal, not this board.",
         (25.4, 15.24), size=1.8)

    # ---------------- power: 9 V in, Toniebox out, fuse, buck module
    note("POWER", (25.4, 40.64), size=2.5)
    terminal("J1", "9V IN (wall wart)", 38.1, 55.88, 2, ["+9V_IN", "GND"])
    terminal("J2", "TONIEBOX OUT (#1201 pigtail, via the center hole)", 38.1, 76.2, 2,
             ["GND", "+9V_IN"] if MILL else ["+9V_IN", "GND"])   # mill: entry turned to the hole
    note("J2 is upstream of F1 on purpose: a rocket fault must not stop charging.",
         (25.4, 86.36))
    # mill: the fuse Scott bought 12-12 (uxcell T2A slow-blow, square TE5 body, radial 5.08),
    # through-hole on the component face; V1 (JLCPCB) keeps the 1812 PTC.
    f1 = comp("Device", "Fuse" if MILL else "Polyfuse", "F1",
              "T2A slow-blow TE5" if MILL else "1.1A hold PTC 1812", 76.2, 55.88,
              rot=90, footprint=("Fuse:Fuse_Littelfuse_395Series" if MILL
                                 else "Fuse:Fuse_1812_4532Metric_Pad1.30x3.40mm_HandSolder"),
              ref_off=(0, -3.81), val_off=(0, 3.81))
    tie(f1, "1", "+9V_IN")
    tie(f1, "2", "+9V")
    jb = comp("Connector_Generic", "Conn_01x04", "J3", "LM2596 module #28 (blue), set 5.0 V",
              116.84, 63.5, footprint="carrier:LM2596_Module_THT",
              ref_off=(0, -7.62), val_off=(0, 10.16))
    for pin, net in zip("1234", ["+9V", "GND", "+5V", "GND"]):
        tie(jb, pin, net)
    for i, silk in enumerate(["IN+", "IN-", "OUT+", "OUT-"]):
        pt, _ = jb.pins[str(i + 1)]
        note(silk, (round(pt[0] + 7.6, 4), round(pt[1] - 0.6, 4)), size=1.0)
    note("J3 = the module itself, pins straight into its 4 corner pads.\n"
         "Footprint from sln-geo-aux-heat (built, milled): 17.75 x 40.5 mm, 1.0 drill,\n"
         "IN+/OUT+ on the right seen from the component side. Pad 1 = IN+.\n"
         "Set the module to 5.0 V on the bench BEFORE it goes on the board.",
         (101.6, 83.82))
    flag(147.32, 50.8, "+9V")
    flag(157.48, 50.8, "+5V")
    flag(167.64, 50.8, "GND")

    # ---------------- XIAO ESP32-S3 as two socket rows
    note("CONTROLLER  XIAO ESP32-S3 on 2 x 1x7 sockets",
         (25.4, 109.22), size=2.5)
    left = ["D0", "D1", "D2", "D3", "D4", "D5", "D6"]
    right = ["5V", "GND", "3V3", "D10", "D9", "D8", "D7"]
    xnet = {"D0": "BTN_IO", "D1": "LED_GATE_IO", "D2": "FLAME_IO", "D3": "QUIET_IO",
            "D4": "LOUD_IO", "D5": "AMP_SD_IO", "D6": None,
            "5V": "+5V", "GND": "GND", "3V3": None,
            "D10": "I2S_DIN", "D9": "I2S_LRC", "D8": "I2S_BCLK", "D7": None}
    if MILL:
        # milled board: LRC and BCLK swapped (ESP32-S3 routes I2S to any GPIO), so the
        # three lines reach the amp (LRC, BCLK, DIN top down) without crossing
        xnet.update({"D9": "I2S_BCLK", "D8": "I2S_LRC"})
        # and QUIET/LOUD swapped (D3 LOUD, D4 QUIET) so both reach the switch terminal
        # without crossing: LOUD_IO takes the outer track to the outer terminal pin
        xnet.update({"D3": "LOUD_IO", "D4": "QUIET_IO"})
        # light sensor (2026-12-15, Scott): VEML7700 breakout on I2C, D6 = SDA, D7 = SCL
        # (GPIO43/44, no ADC on either, I2C goes through the GPIO matrix), powered from the
        # XIAO's 3V3: the breakout pulls SDA/SCL up to its VIN, and the S3 pins are not 5 V tolerant
        xnet.update({"D6": "SDA", "D7": "SCL", "3V3": "+3V3"})
        # console strips (2026-12-16, Scott): the CRT screen (4) and the LAUNCH sign (6) are
        # WS2812B pixels on one chain, so D1 is a data line through U1 gate D, not a MOSFET gate
        xnet.update({"D1": "CON_IO"})
    for ref, x, names, mirror in (("J4", 50.8, left, None), ("J5", 101.6, right, "y")):
        j = comp("Connector_Generic", "Conn_01x07", ref,
                 "XIAO left row D0-D6" if ref == "J4" else "XIAO right row 5V..D7",
                 x, 132.08, mirror=mirror, footprint=SOCK7,
                 ref_off=(0, -12.7), val_off=(0, 12.7))
        for i, silk in enumerate(names, 1):
            tie(j, str(i), xnet[silk])
            pt, (ox, _) = j.pins[str(i)]
            note(silk, (round(pt[0] - ox * 6.6, 4) if ox < 0 else round(pt[0] - 6.0, 4),
                        round(pt[1] - 1.9, 4)), size=1.0)
    cap("C1", "220uF 10V", 127.0, 127.0, "+5V", "GND", polar=True,
        fp="Capacitor_THT:CP_Radial_D6.3mm_P2.50mm")
    cap("C2", "100nF", 139.7, 127.0, "+5V", "GND")
    note("C1 + C2 within a few mm of the XIAO 5V pin (C2 closest).\n"
         "OTA by the rocket's own hotspot (on demand): NO copper or pour under the\n"
         "XIAO's antenna end. GPIO: D0=G1 D1=G2 D2=G3 D3=G4 D4=G5 D5=G6 D8=G7 D9=G8 D10=G9.\n"
         + ("D6=G43 SDA, D7=G44 SCL, 3V3 out to J10 (light sensor)." if MILL else "Unused: D6, D7, 3V3."),
         (114.3, 152.4))

    # ---------------- audio
    note("AUDIO  MAX98357A on a 1x7 socket",
         (190.5, 40.64), size=2.5)
    amp_pins = ["LRC", "BCLK", "DIN", "GAIN", "SD", "GND", "Vin"]
    anet = {"LRC": "I2S_LRC", "BCLK": "I2S_BCLK", "DIN": "I2S_DIN", "GAIN": None,
            "SD": "AMP_SD", "GND": "GND", "Vin": "+5V"}
    ja = comp("Connector_Generic", "Conn_01x07", "J6", "MAX98357A breakout", 228.6, 66.04,
              mirror="y", footprint=SOCK7, ref_off=(0, -12.7), val_off=(0, 12.7))
    for i, silk in enumerate(amp_pins, 1):
        tie(ja, str(i), anet[silk])
        pt, _ = ja.pins[str(i)]
        note(silk, (round(pt[0] + 1.5, 4), round(pt[1] - 1.9, 4)), size=1.0)
    # milled: the solder jumper's 0.3 mm gap is under the mill's 0.4 floor -> 2-pin header
    jp = comp("Jumper", "SolderJumper_2_Open", "JP1", "SD to D5 (open)", 205.74, 93.98,
              footprint=HDR2 if MILL else "Jumper:SolderJumper-2_P1.3mm_Open_Pad1.0x1.5mm",
              ref_off=(0, -3.81), val_off=(0, 3.81))
    tie(jp, "1", "AMP_SD_IO")
    tie(jp, "2", "AMP_SD")
    note("GAIN floating = 9 dB. SD left to the breakout's own pull-up (L+R mix, always on).\n"
         "JP1 lets D5 gate SD if there is idle hiss; that also needs firmware (a GPIO high\n"
         "on SD selects the LEFT channel, not the mix).",
         (190.5, 101.6))

    # ---------------- LAUNCH console: button + LED driver
    note("LAUNCH CONSOLE",
         (190.5, 116.84), size=2.5)
    terminal("J7", "CONSOLE", 205.74, 132.08, 4,
             ["BTN", "CON_DIN", "GND", "+5V"] if MILL else ["BTN", "GND", "+5V", "LED_K"])
    resistor("R1", "1k", 243.84, 129.54, "BTN_IO", "BTN")
    if MILL:
        # 2026-12-16: no LED switch.  The console carries a WS2812B chain (CRT 4 + LAUNCH 6),
        # driven 5 V by U1 gate D (pins 12 A, 11 Y, 13 OE#) and R2 in series like R4 on the flame.
        resistor("R2", "330R", 243.84, 144.78, "CON_5V", "CON_DIN")
        note("R1 in series on the button input (D0 internal pull-up; switch to GND).\n"
             "D1 -> U1 gate D -> R2 -> J7.2: WS2812B data for the console chain\n"
             "(CRT screen 4 pixels, then LAUNCH sign 6). Strip 5V/GND from J7.4/J7.3.",
             (190.5, 172.72))
    q = None if MILL else comp("Transistor_FET", "Q_NMOS_GSD", "Q1", "AO3400A", 289.56, 147.32,
             footprint="Package_TO_SOT_SMD:SOT-23", ref_off=(7.62, -1.27), val_off=(7.62, 1.27))
    if not MILL:
        tie(q, "1", "LED_GATE")
        tie(q, "2", "GND")
        tie(q, "3", "LED_K")
        resistor("R2", "100R", 243.84, 144.78, "LED_GATE_IO", "LED_GATE")
        resistor("R3", "100k", 266.7, 162.56, "LED_GATE", "GND", rot=0)
        note("R1 in series on the button input (D0 internal pull-up; switch to GND).\n"
             "Q1 low-side switch, PWM from D1 for the breathe; ~60 mA total.\n"
             "Button LED + 3 backlight LEDs in parallel; their 150R stay at the hood.",
             (190.5, 172.72))

    # ---------------- flame strip
    note("FLAME  WS2812B strip", (304.8, 40.64), size=2.5)
    if MILL:
        # 74AHCT125N DIP-14 (TI SN74AHCT125N; Bridgold 10-pack on Amazon B08R6BCSYC).
        # Placed as its parent 74LS125 (74AHCT125 extends it; same pinout).
        dip = "Package_DIP:DIP-14_W7.62mm"
        # Gate C drives the flame (milled layout: its A/Y pins face the XIAO and J8), gate D
        # the console chain (since 2026-12-16); A, B are tied to +5V (OE# high = output Hi-Z,
        # A high), so GND pins are 7, 10, 13.
        pos = {1: (330.2, 63.5), 2: (391.16, 50.8), 3: (391.16, 71.12), 4: (391.16, 91.44)}
        for k in (1, 2, 3, 4):
            x, y = pos[k]
            ug = comp("74xx", "74LS125", "U1", "74AHCT125N", x, y, footprint=dip,
                      ref_off=(0, -7.62), val_off=(0, 7.62), unit=k)
            oe, a, yy = {1: ("1", "2", "3"), 2: ("4", "5", "6"), 3: ("10", "9", "8"),
                         4: ("13", "12", "11")}[k]
            if k == 3:
                tie(ug, oe, "GND")      # OE#: always enabled
                tie(ug, a, "FLAME_IO")
                tie(ug, yy, "FLAME_5V")
            elif k == 4:                # console chain (2026-12-16)
                tie(ug, oe, "GND")
                tie(ug, a, "CON_IO")
                tie(ug, yy, "CON_5V")
            else:
                tie(ug, oe, "+5V")
                tie(ug, a, "+5V")
                tie(ug, yy, None)
        up = comp("74xx", "74LS125", "U1", "74AHCT125N", 360.68, 30.48, footprint=dip,
                  ref_off=(5.08, -7.62), val_off=(5.08, 7.62), unit=5)
        tie(up, "14", "+5V")
        tie(up, "7", "GND")
    else:
        u = comp("74xGxx", "74LVC1G125", "U1", "74AHCT1G125", 330.2, 63.5,
                 footprint="Package_TO_SOT_SMD:SOT-23-5", ref_off=(0, -10.16), val_off=(0, 10.16))
        tie(u, "1", "GND")          # OE#, active low: always enabled
        tie(u, "2", "FLAME_IO")
        tie(u, "3", "GND")
        tie(u, "4", "FLAME_5V")
        tie(u, "5", "+5V")
    cap("C3", "100nF", 360.68, 50.8, "+5V", "GND")
    resistor("R4", "330R", 363.22, 76.2, "FLAME_5V", "FLAME_DIN", rot=90,
             **({"fp": "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical"}
                if MILL else {}))                  # mill: standing, fits between J8 and U1
    terminal("J8", "FLAME", 335.28, 101.6, 3,
             ["+5V", "FLAME_DIN", "GND"])
    cap("C4", "1000uF 10V", 360.68, 101.6, "+5V", "GND", polar=True,
        fp="Capacitor_THT:CP_Radial_D10.0mm_P5.00mm")
    note(("74AHCT125N (DIP-14) is in the 74LS125 symbol (same pinout); gate C flame, D console; A, B to +5V (Hi-Z).\n"
          if MILL else
          "74AHCT1G125 is in the LVC1G125 symbol (same pinout: 1 OE#, 2 A, 3 GND, 4 Y, 5 VCC).\n")
         + "C4 at J8. The 74AHCT input reads 3.3 V as high (VIH 2.0 V).",
         (304.8, 121.92))

    # ---------------- sound switch
    note("SOUND SWITCH  Off / Quiet / Loud", (304.8, 134.62), size=2.5)
    terminal("J9", "SWITCH (2 = common)", 320.04, 152.4, 3,
             ["QUIET", "GND", "LOUD"])
    resistor("R5", "1k", 355.6, 149.86, "QUIET_IO", "QUIET")
    resistor("R6", "1k", 355.6, 160.02, "LOUD_IO", "LOUD")
    note("D3/D4 internal pull-ups; Off = neither throw connected.", (304.8, 170.18))

    # ---------------- light sensor (mill board only, 2026-12-15)
    if MILL:
        note("LIGHT SENSOR  VEML7700 breakout, I2C", (304.8, 182.88), size=2.5)
        terminal("J10", "LIGHT SENSOR", 320.04, 200.66, 4, ["SDA", "SCL", "GND", "+3V3"])
        note("Pin order = the breakout's VIN GND SCL SDA reversed, so the cable runs straight.\n"
             "VIN from 3V3 ONLY: the breakout's pull-ups go to VIN and the S3 pins are not 5 V tolerant.\n"
             "No pull-ups here: the breakout has them (10k to VIN).",
             (304.8, 213.36))

    # ---------------- milled board: 0R links (the crossings), from the router's links.json
    if MILL and "--links" in sys.argv:
        import json
        links = json.load(open(os.path.join(HERE, "carrier-mill", "links.json")))
        note("0R LINKS  crossings on the one-sided board (gen_pcb_mill.py -> links.json);\n"
             "both pins on one net.  1/4 W axial 0R (EAONE #605), rated ~2 A (unverified).",
             (127.0, 175.26))
        for k, d in enumerate(links):
            net = d["net"].lstrip("/")
            resistor(d["ref"], "0R link", 132.08 + 22.86 * (k % 6), 190.5 + 12.7 * (k // 6),
                     net, net, fp=d["footprint"])

    # ---------------- mechanical
    note("MECHANICAL", (25.4, 175.26), size=2.5)
    for i, x in enumerate((38.1, 53.34, 68.58, 83.82), 1):
        comp("Mechanical", "MountingHole", f"H{i}", "M3 post", x, 190.5,
             footprint="MountingHole:MountingHole_3.2mm_M3", ref_off=(0, -3.81),
             val_off=(0, 3.81))
    note("H1-H4: the bell's posts at (+-28, +-18) from the bell axis = 56 x 36 pattern, M3.\n"
         "Add a ~6.5 mm keepout round each (stock footprint has none).\n"
         "Board centre = bell axis: a 12 mm NPTH cutout there for the Toniebox pigtail\n"
         "(plug molding is 10.1 mm dia x 29 long; bell plate and charger boss are 12 mm too).\n"
         "Outline: round, about 96 mm (the LM2596 module sets it). XIAO off the centre so\n"
         "its USB-C plug misses the 12 mm hole; a right-angle USB-C adapter is allowed.",
         (101.6, 182.88))


# ---------------------------------------------------------------- output

def write(outdir):
    build()
    libs = []
    for (lib, name) in used:
        blk = sexp.dump(libsym(lib, name), indent=2)
        libs.append(blk.replace(f'(symbol "{name}"', f'(symbol "{lib}:{name}"', 1))

    doc = [
        "(kicad_sch",
        "\t(version 20260306)",
        '\t(generator "eeschema")',
        '\t(generator_version "10.0")',
        f'\t(uuid "{SHEET}")',
        '\t(paper "A3")',
        "\t(title_block",
        '\t\t(title "Tonie Rocket carrier board' + (' (single-sided, milled)' if MILL else '') + '")',
        '\t\t(rev "' + ('0.1-mill' if MILL else '0.1') + '")',
        '\t\t(comment 1 "Generated by kicad/gen_sch.py; edit the script, not the sheet")',
        "\t)",
        "\t(lib_symbols",
        "\n".join(libs),
        "\t)",
        "\n".join(items),
        "\t(sheet_instances",
        '\t\t(path "/"',
        '\t\t\t(page "1")',
        "\t\t)",
        "\t)",
        "\t(embedded_fonts no)",
        ")",
    ]
    os.makedirs(outdir, exist_ok=True)
    with open(f"{outdir}/{PROJECT}.kicad_sch", "w") as f:
        f.write("\n".join(doc) + "\n")
    pro = f"{outdir}/{PROJECT}.kicad_pro"
    if not os.path.exists(pro):
        with open(pro, "w") as f:
            f.write('{\n  "board": {},\n  "boards": [],\n  "libraries": '
                    '{"pinned_footprint_libs": [], "pinned_symbol_libs": []},\n'
                    f'  "meta": {{"filename": "{PROJECT}.kicad_pro", "version": 3}},\n'
                    '  "net_settings": {"classes": [{"name": "Default", '
                    '"clearance": 0.2, "track_width": 0.25}]},\n'
                    '  "sheets": [["' + SHEET + '", "Root"]],\n'
                    '  "text_variables": {}\n}\n')
    with open(f"{outdir}/netlist-intent.txt", "w") as f:
        for net in sorted(NETS):
            f.write(f"{net}: {' '.join(NETS[net])}\n")
    print(f"wrote {outdir}/{PROJECT}.kicad_sch ({len(NETS)} nets)")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    write(args[0] if args else ("carrier-mill" if MILL else "carrier"))
