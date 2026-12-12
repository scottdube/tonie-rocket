# Carrier board in KiCad

The schematic is GENERATED: edit `gen_sch.py`, not the sheet.

```
cd kicad
python3 gen_sch.py                       # writes carrier/carrier.kicad_sch (+ .kicad_pro the first time)
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
$K sch erc --severity-all -o carrier/erc.rpt carrier/carrier.kicad_sch
$K sch export netlist --format kicadsexpr -o carrier/carrier.net carrier/carrier.kicad_sch
python3 check_netlist.py                 # KiCad's netlist vs what gen_sch.py meant, pin by pin
$K sch export pdf -o carrier/carrier.pdf carrier/carrier.kicad_sch
```

Close KiCad before regenerating (check for `~*.lck` in `carrier/`).

- Pattern is copied from `~/code/deskhack/kicad/gen_sch.py`: symbols are lifted from the
  installed KiCad 10 libraries and embedded, every pin gets a short stub and a net label.
- Derived library symbols (`extends`) are not handled: AO3400A is placed as its parent
  `Q_NMOS_GSD`, 74AHCT1G125 as `74LVC1G125` (same pinout), with the Value set to the real part.
- `check_netlist.py` is the real test. ERC passing does not prove the pins landed where
  intended (see `docs/TRAPS.md`, rotation entry).

State 2026-12-12: rev 0.1 schematic, ERC 0 errors 0 warnings, netlist matches intent
(21 nets + 4 deliberate no-connects: XIAO D6, D7, 3V3, amp GAIN). No PCB yet.

LM2596 module = `carrier:LM2596_Module_THT` (from sln-geo-aux-heat, built; 17.75 × 40.5).

Before layout:
- socket rows: stock 1.70 mm pads are fine for JLCPCB;
- outline round ~96, 4 x M3 at 56 x 36 with ~6.5 keepouts, 12 mm NPTH at the centre,
  XIAO off the centre (right-angle USB-C allowed), no copper under the XIAO antenna end.
