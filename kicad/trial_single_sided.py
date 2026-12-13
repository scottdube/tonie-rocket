"""Single-sided feasibility trial: same placement, one copper layer, no vias, mill rules."""
import os, sys
sys.argv = [sys.argv[0], os.environ.get("OUT", "/tmp/trial_single_sided.kicad_pcb")]
sys.path.insert(0, "/Users/scottdube/code/tonie-rocket/kicad")
os.environ["NOPOUR"] = "1"
import gridroute
gridroute.CLR = float(os.environ.get("CLR", "0.45"))
_add = gridroute.Router.add_pad
def add_pad(self, key, net, x, y, kind, size, layers, shape_args):
    return _add(self, key, net, x, y, kind, size, (1,), shape_args)
gridroute.Router.add_pad = add_pad
gridroute.Router._nopad = lambda self: bytearray(b"\x01" * (self.N * self.N))
import gen_pcb
SIG = float(os.environ.get("SIG", "0.6"))
gen_pcb.SIG_W = SIG
skip_gnd = os.environ.get("SKIPGND") == "1"
plan = []
for net, w, keys, pref in gen_pcb.ROUTE_PLAN:
    if skip_gnd and net == "/GND":
        continue
    plan.append((net, SIG if w < 0.5 else max(w, 0.6) if w < 1 else w, keys, 1))
if os.environ.get("SIGFIRST")=="1":
    plan = [p for p in plan if p[1] < 1.0] + [p for p in plan if p[1] >= 1.0]
gen_pcb.ROUTE_PLAN = plan
gen_pcb.main()
