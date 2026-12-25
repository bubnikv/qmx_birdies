"""Run qmx_birdie_check's analysis on the slow-sweep recordings (nearest recorded dial), to test it on real radio data without the radio."""
import sys, numpy as np, qmx_birdie_check as c
class Replay:
    fw="replay"; api="file"; flags=0; tol=400
    def __init__(s,b): s.d=np.load(f"data/work/long0_{b}.npz"); s.M=s.d["meta"]; s.hi=s.d["hi"]; s.lo=s.d["lo"]
    def tune(s,dial): s.i=1+np.argmin(abs(s.M[1:,1]-(dial-12000.7))); return s.M[s.i,1],int(s.M[s.i,2])
    def grab(s,settle=0): v=(s.hi[s.i].astype(np.int32)<<8)|s.lo[s.i]; return (v[:,0]+1j*v[:,1])/8388608
b=sys.argv[1]; c.run(Replay(b),[b])
