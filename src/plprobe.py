import time
from qmx import QMX
def go(q,N,a,b,c):
    q.dirty=True; q.s.reset_input_buffer(); q.cmd(f"PL{N}|{a}|{b}|{c}"); time.sleep(.15); r=q.pll(); print("ok  " if r[1:]==(N,a,b,c) else "NO  ",f"{N}|{a}|{b}|{c}",len(f"PL{N}|{a}|{b}|{c};"),"radio",r[1:],flush=True)
with QMX() as q:
    r=q.tune(10120000); print(r); q.normal=r[1:]
    for b,c in((964829,999983),(964828,999983),(247,256),(96482,99998),(900000,999983),(720000,999983),(500000,999983),(964829,999983)): go(q,84,33,b,c)
    q.tune(7100000)
    for b,c in((722656,999983),(964829,999983),(5,256)): go(q,126,35,b,c)
