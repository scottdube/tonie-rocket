#!/usr/bin/env python3
"""Pin-by-pin check: every pad's net in carrier.kicad_pcb must equal carrier.net.

Reads the saved board file itself (not pcbnew's view of it), so a placement or
rotation slip that put a net on the wrong pad shows up here even when DRC is clean
(the schematic once swapped pins through a rotation error and still passed ERC).

  python3 check_pcb.py [carrier/carrier.kicad_pcb] [carrier/carrier.net]
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sexp  # noqa: E402

PCB = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "carrier", "carrier.kicad_pcb")
NET = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "carrier", "carrier.net")


def s(v):
    return v.strip('"') if isinstance(v, str) else v


def netlist():
    t = sexp.parse(open(NET).read())
    comps = {}
    for c in sexp.find(sexp.first(t, "components"), "comp"):
        comps[s(sexp.first(c, "ref")[1])] = s(sexp.first(c, "footprint")[1])
    pads = {}
    for n in sexp.find(sexp.first(t, "nets"), "net"):
        name = s(sexp.first(n, "name")[1])
        for node in sexp.find(n, "node"):
            pads[(s(sexp.first(node, "ref")[1]), s(sexp.first(node, "pin")[1]))] = name
    return comps, pads


def board():
    t = sexp.parse(open(PCB).read())
    fps = {}
    pads = {}
    for fp in sexp.find(t, "footprint"):
        lib = s(fp[1])
        ref = None
        for p in sexp.find(fp, "property"):
            if s(p[1]) == "Reference":
                ref = s(p[2])
        fps[ref] = lib
        for pad in sexp.find(fp, "pad"):
            num = s(pad[1])
            if num == "":
                continue                      # NPTH mounting hole
            n = sexp.first(pad, "net")
            name = s(n[-1]) if n else ""
            if (ref, num) in pads and pads[(ref, num)] != name:
                pads[(ref, num)] = "CONFLICT"
            pads[(ref, num)] = name
    return fps, pads


def main():
    ncomps, npads = netlist()
    bfps, bpads = board()
    bad = []
    for ref in sorted(set(ncomps) | set(bfps)):
        if ref not in bfps:
            bad.append("missing on board: %s" % ref)
        elif ref not in ncomps:
            bad.append("on board, not in netlist: %s" % ref)
        elif ncomps[ref] != bfps[ref]:
            bad.append("%s footprint %s != netlist %s" % (ref, bfps[ref], ncomps[ref]))
    checked = 0
    for key in sorted(set(npads) | set(bpads)):
        want = npads.get(key)
        got = bpads.get(key)
        if want is None:
            if got:
                bad.append("%s.%s has net %s, netlist has no connection" % (key[0], key[1], got))
            continue
        if want.startswith("unconnected-") and got in (want, ""):
            checked += 1
            continue
        if got != want:
            bad.append("%s.%s: board %r, netlist %r" % (key[0], key[1], got, want))
        else:
            checked += 1
    print("components: netlist %d, board %d" % (len(ncomps), len(bfps)))
    print("pads checked against carrier.net: %d of %d netlist pads" % (checked, len(npads)))
    for b in bad:
        print("MISMATCH", b)
    print("RESULT:", "PASS" if not bad else "FAIL (%d)" % len(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
