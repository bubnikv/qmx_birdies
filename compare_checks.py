"""Compare qmx_birdie_check result files taken before and after a hardware change.
  python compare_checks.py before1.json before2.json after.json
The first two (unchanged radio, power-cycled in between) show the normal scatter; the last is the changed radio."""
import sys, json, numpy as np
def lines(fn):
    R=json.load(open(fn))["bands"]; return {(b,i):10*np.log10(10**(l[2]/10)+10**(l[3]/10)) for b,B in R.items() for i,l in enumerate(B["lines"])}, {b:B["skirt"] for b,B in R.items()}, {x[0]:x[1:] for B in R.values() for x in B.get("supply",[])}
if len(sys.argv)<3: sys.exit(__doc__)
F=[lines(f) for f in sys.argv[1:]]; ref,sk,su=F[0]
for f,(L,S,U) in zip(sys.argv[2:],F[1:]):
    print(f"\n{f} minus {sys.argv[1]}"); al=[]
    for b in S:
        k=[x for x in ref if x[0]==b and x in L and ref[x]>-110]; d=np.array([L[x]-ref[x] for x in k]); al+=list(d)
        if len(d): print(f"  {b:4s} birdies {np.median(d):+5.1f} dB median, {d.min():+.1f} to {d.max():+.1f} ({len(d)} lines); noise near centre {S[b]-sk[b]:+.1f} dB")
    print(f"  ALL  birdies {np.median(al):+.1f} dB median, half of the lines within {np.quantile(al,.25):+.1f} to {np.quantile(al,.75):+.1f}")

    for k in sorted(su):
        if k in U and su[k][2]>10: print(f"  supply line {su[k][0]:.4f} MHz {U[k][1]-su[k][1]:+.1f} dB"+("" if U[k][2]>10 else " or more: no longer visible"))
