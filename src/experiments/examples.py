"""Recordings for the worked examples in docs/BIRDIES.md and the sample files in data/samples/. Dummy load, receive only.
  python src/experiments/examples.py rec     about 2 minutes, writes data/work/examples.npz
Each dial with the LO of the firmware, then with a better LO close by."""
import os, sys; sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # shared modules in src/
import time, numpy as np
FS=48007.4837; SEC=20
#    name, dial, registers for PL or None
J=[("ft8_firmware",14074100,None),("ft8_better",14074500,(48,27,0,1)),("bad_firmware",14298200,None),("bad_better",14297714,(56,32,0,1)),("bad_centre",14297700,None),("supply_40m",7100000,None),("noiseband_15m",21315000,None),("ft8_round",14074000,None)]
if __name__=="__main__":
    from qmx import QMX
    R=[];Z=[]
    with QMX() as q:
        for n,d,pl in J:
            r=q.tune(d)
            if pl: r=q.set_pl(*pl)
            z=q.grab(int(SEC*FS),.3)
            if q.pll()!=r: raise SystemExit("registers changed")
            R.append(r); Z.append(z); print(n,d,r,flush=True)
        print("audio flags",q.flags)
    np.savez("data/work/examples.npz",name=[j[0] for j in J],dial=[j[1] for j in J],reg=np.array(R),iq=np.array(Z)); print("EXDONE",time.ctime())
