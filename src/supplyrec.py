"""Nine supply lines only (~35 s).  python supplyrec.py <name> -> data/supply_lines_<name>.json, compared with earlier states"""
import json, sys, os
from qmx_birdie_check import Radio, supply, SUPPLY
q=Radio()
try: R={b:supply(q,b) for b in SUPPLY}; fl=q.flags
finally: q.close()
json.dump(R,open(f"data/supply_lines_{sys.argv[1]}.json","w"))
S={x[0]:x[2] for B in json.load(open("data/check_antenna_shorted.json"))["bands"].values() for x in B["supply"]}; D={x[0]:x[2] for v in json.load(open("data/supply_lines_dummy_load.json")).values() for x in v}
print("MHz | dBFS dummy | short-dummy | this-dummy  flags",fl)
for v in R.values():
    for k,f,l,n in v: print(f"{f:.4f} {D[k]:7.1f} {S[k]-D[k]:+5.1f} {l-D[k]:+5.1f}")
