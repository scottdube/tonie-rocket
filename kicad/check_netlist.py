"""Compare KiCad's exported netlist with gen_sch.py's intent.

    python3 check_netlist.py                 # carrier/carrier.net (V1)
    python3 check_netlist.py carrier-mill    # carrier-mill/carrier-mill.net
"""
import sys
import sexp
D = sys.argv[1] if len(sys.argv) > 1 else 'carrier'
t = sexp.parse(open(f'{D}/{D}.net').read())
t = t[0] if t and t[0] != 'export' and isinstance(t[0], list) else t
nets = {}
for n in sexp.find(sexp.first(t, 'nets'), 'net'):
    name = sexp.first(n, 'name')[1].strip('"').lstrip('/')
    nets[name] = sorted(f"{sexp.first(x,'ref')[1].strip(chr(34))}.{sexp.first(x,'pin')[1].strip(chr(34))}"
                        for x in sexp.find(n, 'node'))
intent = {}
for line in open(f'{D}/netlist-intent.txt'):
    k, v = line.split(':', 1)
    intent[k] = sorted(x for x in v.split() if x != 'PWR_FLAG')
bad = 0
for k, v in intent.items():
    got = [x for x in nets.get(k, []) if not x.startswith('#')]
    if got != v:
        bad += 1
        print("MISMATCH", k, v, got)
nc = sorted(k for k in nets if k.startswith('unconnected'))
extra = [k for k in nets if k not in intent and not k.startswith('unconnected')]
print(f"nets {len(nets)}, intent {len(intent)}, mismatches {bad}, extra {extra}")
print("no-connect:", ", ".join(nc))
sys.exit(1 if bad or extra else 0)
